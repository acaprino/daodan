# openGym (`opengym`)

Written by `python tests/references/case_pages.py` from the references in `examples/opengym/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/DuarteSantos8/openGym |
| commit | e4a68a94c42a3c17cbd560d66ce2e46a7048ab99 |
| licence | AGPL-3.0 |
| why | Self-hosted gym and body-weight tracker with a plain node:http JSON-file API (WebAuthn passkeys, optional password/OIDC, Web Push, AI Coach, webhooks/Strava, community library, trainers, OAuth MCP), a React 19 + Vite PWA served by nginx, native Capacitor shells for Android (with a Wear OS Kotlin/Compose watch app) and iOS (with Apple Watch/WidgetKit extensions and Swift packages), Garmin Connect IQ (Monkey C) and Zepp OS watch apps, a stdio/HTTP MCP server, a static website with Cloudflare Worker failover, and a Telegram/GitHub community routines submission service. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 99 |
| flows | 34 |
| flow steps | 215 |
| modules | 16 |
| entry points | 279 |
| routes joined to callers | 201 |
| external calls | 31 |
| stores | 17 |
| declared commands | 74 |
| proposed commands | 8 |
| environment variables | 122 |
| of which secret | 7 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| openGym | altro |  |  |  | Self-hosted gym and body-weight tracker spanning a React PWA, a plain node:http JSON-file API, native Android and iOS Capacitor shells, four smartwatch apps, an MCP server, a marketing website with Cloudflare failover, and a community routines service. | . | `[{"at": "README.md:32", "has": "## Why openGym"}, {"at": "docker-compose.yml:1", "has": "name: opengym"}]` |  |  |  |  |  |  |
| Web gateway | gateway |  | openGym | Nginx | Unprivileged nginx container serving the built React SPA and 180 px exercise media while proxying /api, /api/media, /mcp, and OAuth well-known discovery routes under one origin. | web | `[{"at": "web/Dockerfile:29", "has": "nginxinc/nginx-unprivileged:1-alpine"}, {"at": "web/nginx.conf.template:44", "has": "location ^~ ${BASE_PATH}/api/"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | openGym | Browser | React 19 + Vite single-page progressive web application using HashRouter and Zustand for offline-first workout tracking, planning, stats, AI coaching, and settings. | frontend/index.html, frontend/src, frontend/public, frontend/vite.config.js, frontend/package.json | `[{"at": "frontend/package.json:2", "has": "\"name\": \"opengym-frontend\""}, {"at": "frontend/src/App.jsx:632", "has": "HashRouter"}]` |  |  |  |  |  |  |
| Android app | applicazione |  | openGym | Android phone | Capacitor Android shell in four build flavors (sideload, play, fdroid, offline) providing native plugins for Health Connect, Wear OS/Garmin bridges, widgets, geofencing, NFC tags, and local notifications. | frontend/android/app, frontend/android/build.gradle, frontend/android/settings.gradle, frontend/android/variables.gradle, frontend/capacitor.config.json | `[{"at": "frontend/android/app/build.gradle:4", "has": "ch.duartesantos.opengym"}, {"at": "frontend/android/app/src/main/java/ch/duartesantos/opengym/MainActivity.java:15", "has": "class MainActivity extends BridgeActivity"}]` |  |  |  |  |  |  |
| Wear OS app | applicazione |  | openGym | Wear OS watch | Kotlin and Jetpack Compose for Wear OS companion watch app with active workout logging, heart rate service, Tile, and watch-face complication synced over the Wearable Data Layer. | frontend/android/wear | `[{"at": "frontend/android/wear/build.gradle:26", "has": "ch.duartesantos.opengym.wear"}, {"at": "frontend/android/wear/src/main/java/ch/duartesantos/opengym/wear/MainActivity.kt:38", "has": "class MainActivity"}]` |  |  |  |  |  |  |
| iOS app | applicazione |  | openGym | iPhone and iPad | Capacitor iOS shell with Swift native plugins for Apple Health, WatchConnectivity, Garmin Connect IQ, WidgetKit/Live Activity, Siri voice intents, Background Assets, and NFC. | frontend/ios/App/App, frontend/ios/App/OpenGymWidgets, frontend/ios/App/AnimationPacksDownloader, frontend/ios/App/CueAudioCore, frontend/ios/App/GymReminderCore, frontend/ios/App/App.xcodeproj, frontend/ios/App/Podfile | `[{"at": "frontend/ios/App/Podfile:22", "has": "target 'App'"}, {"at": "frontend/ios/App/App/MainViewController.swift:11", "has": "class MainViewController: CAPBridgeViewController"}]` |  |  |  |  |  |  |
| Apple Watch app | applicazione |  | openGym | Apple Watch | watchOS SwiftUI companion app, WatchCore shared session/codec Swift package, and WatchWidgets complications synced with the iPhone via WatchConnectivity. | frontend/ios/App/Watch, frontend/ios/App/WatchCore, frontend/ios/App/WatchWidgets | `[{"at": "frontend/ios/App/Watch/OpenGymWatchApp.swift:29", "has": "struct OpenGymWatchApp"}, {"at": "frontend/ios/App/WatchCore/Package.swift:9", "has": "name: \"WatchCore\""}]` |  |  |  |  |  |  |
| Garmin watch app | applicazione |  | openGym | Garmin watch | Garmin Connect IQ Monkey C watch app that receives cut-down workout snapshots and logs sets via Garmin Connect Mobile. | frontend/garmin | `[{"at": "frontend/garmin/manifest.xml:7", "has": "entry=\"OpenGymApp\""}, {"at": "frontend/garmin/source/App.mc:106", "has": "class OpenGymApp"}]` |  |  |  |  |  |  |
| Zepp OS watch app | applicazione |  | openGym | Zepp OS watch | Zepp OS (Amazfit) watch app, widget, settings page, and Side Service that relays workout snapshots and logged sets through the user's openGym server. | watch-zepp | `[{"at": "watch-zepp/package.json:2", "has": "\"name\": \"opengym-zepp\""}, {"at": "watch-zepp/app-side/index.js:19", "has": "AppSideService"}]` |  |  |  |  |  |  |
| API server | servizio o API |  | openGym |  | Zero-framework Node.js HTTP server handling WebAuthn passkeys, optional passwords and OIDC, revisioned profile state sync, Web Push, AI Coach jobs, integrations, community library, trainers, watch relay, and MCP OAuth. | api | `[{"at": "api/package.json:2", "has": "\"name\": \"gym-api\""}, {"at": "api/server.js:3677", "has": "http.createServer"}]` |  |  |  |  |  |  |
| Data directory | filesystem |  | openGym |  | Host-mounted DATA_DIR filesystem store holding all JSON state documents, credentials, secrets, audit logs, uploads, community library files, trainer grants, and outbox queues. | api/server.js::loadDb, api/durable.js, api/media.js, api/library/store.js, api/trainers/org-store.js, api/integrations/store.js, api/coach/config.js, api/share-log.js | `[{"at": "api/server.js:69", "has": "process.env.DATA_DIR \|\| '/data'"}, {"at": "docker-compose.yml:28", "has": "./data:/data"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | openGym |  | Optional Model Context Protocol server exposing training history reads and workout/routine write tools over local stdio or Streamable HTTP. | mcp | `[{"at": "mcp/package.json:2", "has": "\"name\": \"opengym-mcp\""}, {"at": "mcp/src/server.js:6", "has": "McpServer"}]` |  |  |  |  |  |  |
| Marketing and docs website | applicazione |  | openGym | Browser | Static HTML, CSS, and vanilla JavaScript site for opengym.ch including landing pages, self-hosting docs, generated OpenAPI reference, brand kit, deep-link helpers, and community routines pages. | website | `[{"at": "website/index.html:6", "has": "openGym"}, {"at": "website/site.js:6", "has": "GH_REPO"}]` |  |  |  |  |  |  |
| Routines submission service | servizio o API |  | openGym |  | Standalone Node.js HTTP service behind opengym.ch/routines/api/ that validates community routine submissions, tracks copy counts, moderates via Telegram bot callbacks, and commits approved routines to GitHub. | scripts/routines/service, scripts/routines/lib.mjs, routines | `[{"at": "scripts/routines/service/server.mjs:277", "has": "export function createApp"}, {"at": "scripts/routines/service/Dockerfile:16", "has": "scripts/routines/service/server.mjs"}]` |  |  |  |  |  |  |
| Site failover worker | servizio o API |  | openGym | Cloudflare Workers | Cloudflare Worker that serves a static fallback copy of opengym.ch during homelab outages and toggles the opengym.ch/* route via a minute-by-minute Cron Trigger. | cloudflare | `[{"at": "cloudflare/wrangler.jsonc:6", "has": "\"name\": \"opengym\""}, {"at": "cloudflare/worker.js:15", "has": "async fetch(request, env)"}]` |  |  |  |  |  |  |
| Exercise catalogue | filesystem |  | openGym |  | Source dataset of 6,554 exercise JSON records (compiling to 5,632 primary exercises with female variants paired), 22 locale translation files, and 13,108 licensed 180 px stills and animation clips staged into web and mobile builds. | catalogue | `[{"at": "catalogue/README.md:1", "has": "catalogue"}, {"at": "web/Dockerfile:86", "has": "COPY catalogue/media/"}]` |  |  |  |  |  |  |
| Deployment and automation | altro |  | openGym |  | GitHub Actions and GitLab CI pipelines, Docker Compose stack, Helm chart, Kubernetes manifests, Nix flake, and build/validation scripts. | .github, .gitlab, .gitlab-ci.yml, docker-compose.yml, helm, kubernetes, contrib, scripts, frontend/ios/ci, frontend/scripts, package.json | `[{"at": ".github/workflows/test.yml:13", "has": "name: Tests"}, {"at": "helm/Chart.yaml:2", "has": "name: opengym"}]` |  |  |  |  |  |  |
| Sign-in screen | schermata |  | Web app | Browser | Authentication and onboarding views for WebAuthn passkeys, optional password sign-in, OIDC SSO, device-link codes, account recovery, guest mode, and mobile first-run setup. | frontend/src/views/Login.jsx, frontend/src/views/MobileOnboarding.jsx, frontend/src/views/PermissionSteps.jsx, frontend/src/components/PasswordAuth.jsx, frontend/src/components/Passkeys.jsx, frontend/src/components/LostAccess.jsx | `[{"at": "frontend/src/views/Login.jsx:70", "has": "export default function Login"}, {"at": "frontend/src/App.jsx:397", "has": "<Login />"}]` |  |  |  |  |  |  |
| Home and workout screens | schermata |  | Web app | Browser | Primary daily training screens: today's session launch, live set/rep/weight/RPE logging, plate math, rest timer, circuit player, daily check-in, and workout completion. | frontend/src/views/Home.jsx, frontend/src/views/Workout.jsx, frontend/src/views/CheckIn.jsx, frontend/src/components/RestTimer.jsx, frontend/src/components/CircuitPlayer.jsx, frontend/src/sheets.jsx | `[{"at": "frontend/src/App.jsx:399", "has": "path=\"/home\""}, {"at": "frontend/src/App.jsx:407", "has": "path=\"/workout\""}]` | GET /#/home, GET /#/workout, GET /#/checkin |  |  |  |  |  |
| Planning and library screens | schermata |  | Web app | Browser | Screens for weekly or rotating routines, multi-week programmes, the 5,632-exercise searchable library, muscle maps, exercise YouTube videos, and the server's community sharing library. | frontend/src/views/Plan.jsx, frontend/src/views/RoutineEdit.jsx, frontend/src/views/Programmes.jsx, frontend/src/views/Library.jsx, frontend/src/views/Muscles.jsx, frontend/src/views/Community.jsx, frontend/src/components/YouTubeVideo.jsx | `[{"at": "frontend/src/App.jsx:403", "has": "path=\"/plan\""}, {"at": "frontend/src/App.jsx:410", "has": "path=\"/library\""}]` | GET /#/plan, GET /#/plan/r/:id, GET /#/plan/programmes, GET /#/library, GET /#/muscles, GET /#/community |  |  |  |  |  |
| Progress and body screens | schermata |  | Web app | Browser | Analytics and tracking screens for estimated 1RM curves, muscle recovery heatmaps, structural balance ratios, workout history, body measurements, progress photos, journal, and calculators. | frontend/src/views/Stats.jsx, frontend/src/views/History.jsx, frontend/src/views/StructuralBalance.jsx, frontend/src/views/Measurements.jsx, frontend/src/views/ProgressPhotos.jsx, frontend/src/views/Journal.jsx, frontend/src/views/Tools.jsx | `[{"at": "frontend/src/App.jsx:408", "has": "path=\"/stats\""}, {"at": "frontend/src/App.jsx:417", "has": "path=\"/measurements\""}]` | GET /#/stats, GET /#/history, GET /#/structural-balance, GET /#/measurements, GET /#/progress-photos, GET /#/journal, GET /#/tools |  |  |  |  |  |
| AI Coach screens | schermata |  | Web app | Browser | Screens for AI Coach onboarding intake, chat and workout review proposals, and on-device provider setup. | frontend/src/views/CoachChat.jsx, frontend/src/views/CoachIntake.jsx, frontend/src/views/CoachSetup.jsx | `[{"at": "frontend/src/App.jsx:427", "has": "path=\"/coach\""}, {"at": "frontend/src/views/CoachChat.jsx:53", "has": "export default"}]` | GET /#/coach, GET /#/coach/intake, GET /#/coach/setup |  |  |  |  |  |
| Settings and integrations screens | schermata |  | Web app | Browser | Configuration screens for account security, backups, WebDAV, imports/exports, webhooks, Strava, API tokens, MCP OAuth consent, watches, gym geofence reminders, modules, and trainer sharing. | frontend/src/views/Settings.jsx, frontend/src/views/Integrations.jsx, frontend/src/views/ApiTokens.jsx, frontend/src/views/Assistants.jsx, frontend/src/views/Connect.jsx, frontend/src/views/Modules.jsx, frontend/src/views/GymReminder.jsx, frontend/src/views/WatchSettings.jsx, frontend/src/views/WearSettings.jsx, frontend/src/views/GarminSettings.jsx, frontend/src/views/ZeppSettings.jsx, frontend/src/views/MyTrainer.jsx, frontend/src/views/NetworkLog.jsx, frontend/src/components/WebDavBackup.jsx, frontend/src/components/GymMap.jsx, frontend/src/components/DeleteAccount.jsx, frontend/src/components/OidcAccount.jsx | `[{"at": "frontend/src/App.jsx:419", "has": "path=\"/connect/:id\""}, {"at": "frontend/src/App.jsx:422", "has": "path=\"/settings\""}]` | GET /#/settings, GET /#/settings/:page, GET /#/connect/:id, GET /#/assistants |  |  |  |  |  |
| Admin dashboard | schermata |  | Web app | Browser | Instance administration view for user management, invite codes, audit log inspection, owner handover, OIDC checks, AI Coach provider configuration, gyms/trainers, and community moderation. | frontend/src/views/Admin.jsx, frontend/src/views/AdminCoach.jsx, frontend/src/views/AdminCommunity.jsx, frontend/src/components/AdminOidc.jsx | `[{"at": "frontend/src/App.jsx:433", "has": "path=\"/admin\""}, {"at": "frontend/src/views/Admin.jsx:413", "has": "export default"}]` | GET /#/admin |  |  |  |  |  |
| Trainer dashboard | schermata |  | Web app | Browser | Dashboard for trainers and gym leads to manage invite codes, inspect consented member progress and nutrition summaries, assign routines, and comment on workouts. | frontend/src/views/Trainer.jsx | `[{"at": "frontend/src/App.jsx:435", "has": "path=\"/trainer\""}, {"at": "frontend/src/views/Trainer.jsx:259", "has": "export default"}]` | GET /#/trainer, GET /#/trainer/m/:id |  |  |  |  |  |
| Client state store | entità |  | Web app | Browser | Zustand persisted client state (gym_state_v1 in localStorage plus mobile native file mirror) storing routines, workouts, body weight, settings, and per-field sync timestamps. | frontend/src/store/useStore.js, frontend/src/store/useUI.js, frontend/src/lib/sync-merge.js, store:localStorage/gym_state_v1 | `[{"at": "frontend/src/store/useStore.js:37", "has": "const KEY = 'gym_state_v1'"}, {"at": "frontend/src/store/useStore.js:633", "has": "nativeSave(S)"}]` |  |  |  |  |  |  |
| Service worker | funzionalità |  | Web app | Browser | PWA service worker managing build-stamped shell precaching, bounded LRU exercise media caching, offline fallbacks, and Web Push notification display. | frontend/public/sw.js, frontend/src/lib/push.js | `[{"at": "frontend/public/sw.js:7", "has": "opengym-rt-__BUILD__"}, {"at": "frontend/public/sw.js:205", "has": "addEventListener('push'"}]` |  |  |  |  |  |  |
| On-device AI Coach | funzionalità |  | Web app | Browser | Runtime-neutral Coach pipeline imported directly by the frontend so standalone phones or browsers can call LLM providers directly without a backend Coach. | frontend/src/lib/coach-local.js, api/coach/core | `[{"at": "frontend/src/lib/coach-local.js:21", "has": "runPipeline"}, {"at": "frontend/src/lib/coach-local.js:117", "has": "localAsk"}]` |  |  |  |  |  |  |
| Client API and sync bridge | funzionalità |  | Web app |  | Frontend transport and native bridge modules wrapping fetch/XHR API calls, 409 sync retries, Capacitor watch/health plugins, WebDAV backups, Hevy imports, openNutrition links, geocoding, and APK update checks. | frontend/src/lib/api.js, frontend/src/lib/coach-api.js, frontend/src/lib/integrations.js, frontend/src/lib/oidc.js, frontend/src/lib/watch-sync.js, frontend/src/lib/watch-relay.js, frontend/src/lib/health-sync.js, frontend/src/lib/webdav-run.js, frontend/src/lib/import-hevy.js, frontend/src/lib/sister-nutrition.js, frontend/src/lib/gym-places.js, frontend/src/lib/update.js, frontend/src/lib/shared-api.js, frontend/src/lib/sharing-api.js, frontend/src/lib/trainer-api.js, frontend/src/lib/api-tokens.js | `[{"at": "frontend/src/lib/api.js:60", "has": "export async function api("}, {"at": "frontend/src/lib/watch-sync.js:1137", "has": "startWatchSync"}]` |  |  |  |  |  |  |
| Auth and account routes | autenticazione |  | API server |  | Authentication, session signing, passkey management, optional password and OIDC flows, device pairing, scoped API tokens, and MCP OAuth 2.1 authorization endpoints. | api/server.js, api/password.js, api/passkeys-store.js, api/device-link.js, api/oidc, api/tokens.js, api/oauth.js | `[{"at": "api/server.js:2640", "has": "'POST /api/register/verify'"}, {"at": "api/oidc/routes.js:137", "has": "'GET /api/oidc/start'"}, {"at": "api/server.js:2468", "has": "'GET /api/oauth/authorize'"}]` | POST /api/register/options, POST /api/register/verify, POST /api/login/options, POST /api/login/verify, POST /api/login/password, GET /api/oidc/start, GET /api/oidc/callback, POST /api/pair/create, POST /api/pair/redeem, POST /api/tokens, GET /api/oauth/authorize, POST /api/oauth/token, POST /api/account/delete |  |  |  |  |  |
| State sync and media routes | servizio o API |  | API server |  | Revisioned profile document sync (with 409 conflict responses), content-addressed custom media upload/serving/GC, and Zepp OS watch relay mailbox endpoints. | api/server.js, api/sync-stamps.js, api/media.js, api/watch-relay.js | `[{"at": "api/server.js:3177", "has": "'PUT /api/data'"}, {"at": "api/server.js:2271", "has": "'PUT /api/media/{hash}'"}, {"at": "api/server.js:2951", "has": "'POST /api/watch/box'"}]` | GET /api/data, PUT /api/data, GET /api/data/rev, GET /api/token/data, PUT /api/token/data, PUT /api/media/{hash}, GET /api/media/{hash}, POST /api/media/sweep, POST /api/watch/pair, POST /api/watch/redeem, PUT /api/watch/snapshot, GET /api/watch/events, POST /api/watch/box |  |  |  |  |  |
| Push notification routes and scheduler | lavoro a orario |  | API server |  | Web Push subscription endpoints, rest-timer scheduled pushes, and a 10-second polling loop dispatching daily workout reminders, missed-day nudges, check-in reminders, and yearly wrapped alerts. | api/server.js, api/push-messages.js, api/nudge.js, api/checkin-reminder.js, api/wrapped.js | `[{"at": "api/server.js:3230", "has": "'POST /api/push/subscribe'"}, {"at": "api/server.js:656", "has": "setInterval(() => {"}]` | GET /api/push/public-key, POST /api/push/subscribe, POST /api/push/unsubscribe, POST /api/push/rest-timer, POST /api/push/rest-timer/cancel, POST /api/push/test |  |  |  |  |  |
| AI Coach service | servizio o API |  | API server |  | Server-side AI Coach HTTP routes, job queue, privilege-dropped provider runtime adapters (Claude Agent SDK, Codex CLI, ChatGPT Plan), and HTTP provider adapters (Anthropic, OpenAI, Gemini, OpenRouter, MiniMax, Ollama/compatible). | api/coach/routes.js, api/coach/jobs.js, api/coach/config.js, api/coach/handle.js, api/coach/adapters, api/coach/core, api/coach/chatgpt-plan.js, api/coach/cohort.js | `[{"at": "api/coach/routes.js:79", "has": "'POST /api/coach/plan'"}, {"at": "api/coach/jobs.js:207", "has": "export function enqueue"}]` | GET /api/coach/status, POST /api/coach/plan, POST /api/coach/review, POST /api/coach/ask, POST /api/coach/adapt, POST /api/coach/debrief, GET /api/admin/coach, POST /api/admin/coach/config, POST /api/admin/coach/connect |  |  |  |  |  |
| Coach cadence and warmup scheduler | lavoro a orario |  | API server |  | Background intervals inside the API process that enqueue scheduled weekly AI Coach reviews and periodically warm local LLM prompt caches. | api/coach/cadence.js, api/coach/warmup.js | `[{"at": "api/coach/cadence.js:24", "has": "export function startCadence"}, {"at": "api/coach/warmup.js:69", "has": "export function startWarmup"}]` |  |  |  |  |  |  |
| Integrations routes and outbox | coda |  | API server |  | Integrations management routes, iCal feed generator, sealed per-user connections, and persistent retrying outbox worker delivering signed webhooks and Strava workout uploads. | api/integrations | `[{"at": "api/integrations/routes.js:27", "has": "'GET /api/integrations'"}, {"at": "api/integrations/outbox.js:66", "has": "export function createOutbox"}]` | GET /api/integrations, POST /api/integrations/connect, POST /api/integrations/test, GET /api/integrations/oauth/start, GET /api/integrations/oauth/callback, GET /api/calendar/{token}.ics |  |  |  |  |  |
| Community library routes | servizio o API |  | API server |  | Instance-local community sharing endpoints for publishing, browsing, importing, reporting, and moderating shared exercises, plans, sounds, equipment profiles, and media. | api/library | `[{"at": "api/library/routes.js:162", "has": "'POST /api/shared'"}, {"at": "api/library/moderation.js:86", "has": "'POST /api/admin/shared/{id}'"}]` | GET /api/shared, POST /api/shared, PATCH /api/shared/{id}, DELETE /api/shared/{id}, POST /api/shared/{id}/import, POST /api/shared/{id}/report, GET /api/admin/shared, POST /api/admin/shared/{id} |  |  |  |  |  |
| Trainers and sharing routes | servizio o API |  | API server |  | Gyms, trainer-member consent grants, scoped member projections, routine assignment, workout comments, sharing inbox/undo, audit log, and optional openNutrition summary lookups. | api/trainers, api/sources/nutrition.js, api/permissions.js, api/consent.js, api/share-log.js | `[{"at": "api/trainers/routes.js:148", "has": "'POST /api/sharing/connect'"}, {"at": "api/trainers/dashboard-routes.js:223", "has": "'POST /api/trainer/assign'"}]` | GET /api/sharing, POST /api/sharing/connect, GET /api/trainer/members, GET /api/trainer/member, POST /api/trainer/assign, POST /api/trainer/ops, POST /api/trainer/comment, GET /api/admin/gyms |  |  |  |  |  |
| Admin routes and recovery socket | servizio o API |  | API server |  | Administrative HTTP API endpoints plus the local Unix-domain admin socket queried by recover.js to issue break-glass recovery codes. | api/server.js, api/admin-socket.js, api/recover.js | `[{"at": "api/server.js:3362", "has": "'GET /api/admin/users'"}, {"at": "api/admin-socket.js:52", "has": "export function startAdminSocket"}, {"at": "api/recover.js:33", "has": "askAdminSocket"}]` | GET /api/admin/users, POST /api/admin/user/disable, POST /api/admin/user/delete, POST /api/admin/user/recovery, POST /api/admin/invites/new, GET /api/admin/audit, POST /api/admin/owner |  |  |  |  |  |
| User accounts and credentials | entità |  | Data directory | Data directory | User profiles, WebAuthn passkeys, optional password hashes, OIDC links, push subscriptions, invites, API tokens, and OAuth clients stored in db.json (with db.json.bak). | store:data/db.json, api/server.js::loadDb, api/passkeys-store.js, api/tokens.js | `[{"at": "api/server.js:167", "has": "path.join(DATA, 'db.json')"}, {"at": "api/server.js:235", "has": "dbFile + '.bak'"}]` |  |  |  |  |  |  |
| Profile training state | entità |  | Data directory | Data directory | Per-user revisioned JSON document (state-<uid>.json) containing routines, logged workouts, body weight, measurements, equipment profiles, settings, and sync write IDs. | store:data/state-uid.json, api/server.js::readState | `[{"at": "api/server.js:244", "has": "'state-' + uid"}]` |  |  |  |  |  |  |
| Uploaded custom media | entità |  | Data directory | Data directory | Per-user content-addressed photos, GIFs, videos, and custom rest-timer audio files under DATA_DIR/uploads/<uid>/ with garbage-collection metadata. | store:data/uploads, api/media.js::createMediaStore | `[{"at": "api/media.js:6", "has": "DATA_DIR/uploads/<uid>"}, {"at": "api/media.js:446", "has": "export function createMediaStore"}]` |  |  |  |  |  |  |
| Watch relay mailbox | entità |  | Data directory | Data directory | Per-user relay mailbox file (watch-<uid>.json) exchanging active workout snapshots and set events between the web/phone app and Zepp OS watches. | store:data/watch-uid.json, api/watch-relay.js | `[{"at": "api/server.js:247", "has": "'watch-' + uid"}]` |  |  |  |  |  |  |
| Coach configuration and jobs | entità |  | Data directory | Data directory | Encrypted provider credentials and instance AI Coach settings in coach.json plus per-user Coach job history and pending proposals in DATA_DIR/coach/<uid>.json. | store:data/coach.json, store:data/coach, api/coach/config.js, api/coach/jobs.js | `[{"at": "api/coach/config.js:34", "has": "path.join(DATA, 'coach.json')"}, {"at": "api/coach/jobs.js:52", "has": "path.join(COACH_DIR"}]` |  |  |  |  |  |  |
| Integration connections and outbox | entità |  | Data directory | Data directory | Sealed per-user webhook and Strava OAuth connections plus the durable retrying delivery queue stored under DATA_DIR/integrations/. | store:data/integrations, api/integrations/store.js, api/integrations/outbox.js | `[{"at": "api/integrations/index.js:58", "has": "path.join(dataDir, 'integrations')"}]` |  |  |  |  |  |  |
| Shared library items | entità |  | Data directory | Data directory | Instance community library catalog (items.json, blocklist.json, and shared media blobs) stored under DATA_DIR/shared/. | store:data/shared, api/library/store.js | `[{"at": "api/library/store.js:37", "has": "path.join(dir, 'items.json')"}]` |  |  |  |  |  |  |
| Trainer grants and orgs | entità |  | Data directory | Data directory | Gyms, trainer roles, invite offers, and member consent grants in org.json plus per-member sharing access logs under DATA_DIR/share/. | store:data/org.json, store:data/share, api/trainers/org-store.js, api/share-log.js | `[{"at": "api/server.js:218", "has": "path.join(DATA, 'org.json')"}, {"at": "api/server.js:219", "has": "path.join(DATA, 'share')"}]` |  |  |  |  |  |  |
| Audit log and secrets | entità |  | Data directory | Data directory | HMAC session signing secret (secret), Web Push VAPID key pair (vapid.json), and JSON-lines security/admin activity log (audit.log). | store:data/audit.log, store:data/secret, store:data/vapid.json, api/server.js::saveDb | `[{"at": "api/server.js:160", "has": "path.join(DATA, 'secret')"}, {"at": "api/server.js:291", "has": "path.join(DATA, 'vapid.json')"}]` |  |  |  |  |  |  |
| MCP stdio server | servizio o API |  | MCP server |  | Local stdio MCP process that reads a profile directly from DATA_DIR (or via API) and writes logged workouts and routine edits back through the API. | mcp/src/index.js, mcp/src/state.js, mcp/src/server.js, mcp/src/tools.js, mcp/src/write-tools.js, mcp/src/routine-tools.js, mcp/src/api-client.js, mcp/src/labels.js | `[{"at": "mcp/src/index.js:56", "has": "StdioServerTransport"}, {"at": "mcp/src/state.js:9", "has": "OPENGYM_DATA"}]` |  |  |  |  |  |  |
| MCP HTTP server | servizio o API |  | MCP server |  | Stateless Streamable HTTP MCP container endpoint proxied at /mcp by the web gateway, forwarding every tool read and write to the API with the caller's scoped bearer token. | mcp/src/http.js, mcp/src/remote.js | `[{"at": "mcp/src/http.js:152", "has": "StreamableHTTPServerTransport"}, {"at": "mcp/src/http.js:166", "has": "MCP_PORT \|\| 3100"}]` | POST /mcp, GET /mcp/health |  |  |  |  |  |
| Community routines pages | schermata |  | Marketing and docs website | Browser | Static pages and interactive browser scripts for filtering routines, tracking copy counts, and submitting new community routines to the routines service. | website/routines | `[{"at": "website/routines/list.js:302", "has": "stats"}, {"at": "website/routines/submit.js:20", "has": "fetch(api + path"}]` |  |  |  |  |  |  |
| Routines moderation poller | lavoro a orario |  | Routines submission service |  | HTTP handler and Telegram getUpdates long-poller that validates submissions, re-encodes cover photos with cwebp, processes moderator approve/reject callbacks, and commits approved files to GitHub. | scripts/routines/service/server.mjs | `[{"at": "scripts/routines/service/server.mjs:458", "has": "getUpdates"}, {"at": "scripts/routines/service/server.mjs:516", "has": "handleSubmit"}]` | GET /routines/api/health, GET /routines/api/stats, POST /routines/api/copy, POST /routines/api/preview, POST /routines/api/submit |  |  |  |  |  |
| Pending routines store | filesystem |  | Routines submission service |  | On-disk directory of the routines service storing pending and locally approved routine submissions and copy-count totals. | store:routines-data/pending, store:routines-data/approved, store:routines-data/counts.json, scripts/routines/service/server.mjs | `[{"at": "scripts/routines/service/server.mjs:286", "has": "path.join(cfg.dataDir, 'pending')"}, {"at": "scripts/routines/service/server.mjs:299", "has": "counts.json"}]` |  |  |  |  |  |  |
| Failover health check | lavoro a orario |  | Site failover worker | Cloudflare Workers | Minute-by-minute Cloudflare Cron Trigger that probes opengym.ch four times and adds or removes the opengym.ch/* Worker route via the Cloudflare API. | cloudflare/worker.js, cloudflare/wrangler.jsonc | `[{"at": "cloudflare/wrangler.jsonc:17", "has": "* * * * *"}, {"at": "cloudflare/worker.js:44", "has": "async scheduled"}]` |  |  |  |  |  |  |
| CI test and release workflows | altro |  | Deployment and automation | Github Actions, Gitlab CI | Automated workflows running unit, integration, Android, iOS simulator, catalogue, routines, and container checks, publishing multi-arch Docker images, deploying the Pages demo, and mirroring to GitLab. | .github/workflows/test.yml, .github/workflows/ios.yml, .github/workflows/docker-publish.yml, .github/workflows/pages.yml, .github/workflows/release-check.yml, .github/workflows/mirror.yml, .github/workflows/cla.yml, .github/workflows/cla-issue.yml, .gitlab-ci.yml | `[{"at": ".github/workflows/docker-publish.yml:1", "has": "Publish Docker images"}, {"at": ".github/workflows/pages.yml:11", "has": "Deploy demo to GitHub Pages"}]` |  |  |  |  |  |  |
| Weekly audit workflow | lavoro a orario |  | Deployment and automation | Github Actions | Scheduled Monday workflow auditing npm dependencies and running frontend and API test suites under shuffled orders, extreme time zones, and shifted clocks. | .github/workflows/audit.yml | `[{"at": ".github/workflows/audit.yml:16", "has": "23 4 * * 1"}]` |  |  |  |  |  |  |
| Athlete | attore | external |  |  | Person planning routines, logging workouts, tracking body weight, syncing watches, and using the AI Coach. |  | `[{"at": "frontend/src/views/Login.jsx:143", "has": "Sign in with passkey"}]` |  | frontend/src/views/Login.jsx:143, frontend/src/views/Workout.jsx:2454 |  |  |  |  |
| Administrator | attore | external |  |  | Instance owner or admin managing users, invites, audit logs, AI Coach providers, OIDC, community moderation, gyms, and break-glass recovery. |  | `[{"at": "frontend/src/views/Admin.jsx:438", "has": "/api/admin/users"}]` |  | frontend/src/views/Admin.jsx:413, api/recover.js:5 |  |  |  |  |
| Trainer | attore | external |  |  | Coach or gym lead viewing consented member data, assigning routines, and commenting on logged workouts. |  | `[{"at": "api/trainers/dashboard-routes.js:122", "has": "'GET /api/trainer/members'"}]` |  | frontend/src/views/Trainer.jsx:259, api/trainers/dashboard-routes.js:122 |  |  |  |  |
| Site visitor | attore | external |  |  | Person browsing opengym.ch, testing the live demo, copying community routines, or submitting a routine. |  | `[{"at": "website/routines/routine.js:19", "has": "copy"}]` |  | website/index.html:6, website/routines/submit.js:20 |  |  |  |  |
| Developer | attore | external |  |  | Contributor pushing changes, tagging releases, or moderating submitted community routines in Telegram. |  | `[{"at": ".github/workflows/release-check.yml:9", "has": "tags: ['v*']"}]` |  | .github/workflows/test.yml:16, CLAUDE.md:40 |  |  |  |  |
| Browser | dispositivo | external |  |  | Desktop or mobile web browser running the React PWA, Service Worker, localStorage, WebAuthn authenticator, and static website. |  | `[{"at": "frontend/public/manifest.json:2", "has": "openGym"}]` |  | frontend/index.html:1, frontend/public/manifest.json:1, website/index.html:1 |  |  |  |  |
| Android phone | dispositivo | external |  |  | Android device hosting the Capacitor WebView, native plugins, Home Screen widget, Health Connect, and Wear/Garmin links. |  | `[{"at": "frontend/android/app/build.gradle:10", "has": "ch.duartesantos.opengym"}]` |  | frontend/android/app/build.gradle:4, frontend/capacitor.config.json:6 |  |  |  |  |
| iPhone and iPad | dispositivo | external |  |  | iOS/iPadOS device hosting the Capacitor WKWebView, WidgetKit/Live Activity extensions, Apple Health, Siri Intents, and WatchConnectivity. |  | `[{"at": "frontend/ios/App/Podfile:3", "has": "platform :ios, '15.5'"}]` |  | frontend/ios/App/Podfile:3, frontend/ios/App/App/MainViewController.swift:11 |  |  |  |  |
| Wear OS watch | dispositivo | external |  |  | Wear OS 3+ smartwatch running the Compose watch app, Tile, complication, and heart-rate sensor service. |  | `[{"at": "frontend/android/wear/build.gradle:29", "has": "ch.duartesantos.opengym"}]` |  | frontend/android/wear/build.gradle:26 |  |  |  |  |
| Apple Watch | dispositivo | external |  |  | watchOS device running the SwiftUI Apple Watch app and complications. |  | `[{"at": "frontend/ios/App/WatchCore/Package.swift:10", "has": ".watchOS(.v10)"}]` |  | frontend/ios/App/Watch/OpenGymWatchApp.swift:29 |  |  |  |  |
| Garmin watch | dispositivo | external |  |  | Garmin Connect IQ smartwatch running the Monkey C openGym watch app. |  | `[{"at": "frontend/garmin/manifest.xml:7", "has": "type=\"watch-app\""}]` |  | frontend/garmin/manifest.xml:7 |  |  |  |  |
| Zepp OS watch | dispositivo | external |  |  | Amazfit / Zepp OS 3+ smartwatch running the openGym watch app and companion Side Service. |  | `[{"at": "watch-zepp/app.json:5", "has": "\"appName\": \"openGym\""}]` |  | watch-zepp/app.json:4 |  |  |  |  |
| Nginx | gateway | external |  |  | Nginx unprivileged HTTP server executing the gateway template in the web container. |  | `[{"at": "web/Dockerfile:29", "has": "nginxinc/nginx-unprivileged:1-alpine"}]` |  | web/Dockerfile:29, web/nginx.conf.template:16 | nginx | provider | web server and reverse proxy runtime | container base image running rendered nginx.conf |
| Anthropic | servizio o API | external |  |  | Anthropic Messages API and optional Claude Agent SDK used by the server and on-device AI Coach. |  | `[{"at": "api/coach/core/providers.js:16", "has": "https://api.anthropic.com"}]` |  | api/coach/core/providers.js:16, api/coach/adapters/claude.js:33 | anthropic | provider | AI Coach language model provider | HTTPS API calls or Claude Agent SDK |
| Openai | servizio o API | external |  |  | OpenAI API, Codex CLI, and ChatGPT Plan OAuth/OIDC endpoints used by the AI Coach. |  | `[{"at": "api/coach/core/providers.js:26", "has": "https://api.openai.com"}]` |  | api/coach/core/providers.js:26, api/coach/chatgpt-plan.js:22, api/coach/adapters/codex.js:30 | openai | provider | AI Coach language model provider and ChatGPT Plan OAuth | HTTPS API calls, Codex CLI, and OAuth token exchange |
| Gemini AI | servizio o API | external |  |  | Google Gemini Generative Language API used by the server and on-device AI Coach. |  | `[{"at": "api/coach/core/providers.js:36", "has": "https://generativelanguage.googleapis.com"}]` |  | api/coach/core/providers.js:36 | geminiai | provider | AI Coach language model provider | HTTPS API calls |
| OpenRouter | servizio o API | external |  |  | OpenRouter inference API and OAuth PKCE key provisioning used by the AI Coach. |  | `[{"at": "api/coach/core/providers.js:59", "has": "https://openrouter.ai/api/v1"}]` |  | api/coach/core/providers.js:59, api/coach/core/openrouter-oauth.js:8 | openrouter | provider | AI Coach model router and PKCE key sign-in | HTTPS API calls and OAuth PKCE key exchange |
| MiniMax | servizio o API | external |  |  | MiniMax chat completions API supported by the server and on-device AI Coach. |  | `[{"at": "api/coach/core/providers.js:48", "has": "https://api.minimax.io/v1"}]` |  | api/coach/core/providers.js:48 |  | provider | AI Coach language model provider | HTTPS API calls |
| Ollama | servizio o API | external |  |  | Local or LAN OpenAI-compatible inference server (Ollama, LM Studio, vLLM) discovered and called by the AI Coach. |  | `[{"at": "api/coach/core/local-discovery.js:6", "has": "11434"}]` |  | api/coach/core/local-discovery.js:6, api/coach/warmup.js:29 | ollama | provider | local or self-hosted OpenAI-compatible model endpoint | HTTP model discovery, cache warmup, and chat completions |
| OpenID Connect provider | autenticazione | external |  |  | Self-hoster's configured OpenID Connect provider (such as Authentik, Authelia, Keycloak, or Pocket ID) enabled via OIDC_ISSUER. |  | `[{"at": "api/oidc/provider.js:46", "has": "/.well-known/openid-configuration"}]` |  | api/oidc/provider.js:46, api/oidc/routes.js:137 |  | provider | optional external single sign-on identity provider | OIDC discovery, browser redirects, and token/JWKS verification |
| Web Push service | servizio o API | external |  |  | Browser vendor push endpoints receiving VAPID-authenticated notifications from web-push for rest timers, reminders, nudges, and trainer alerts. |  | `[{"at": "api/server.js:372", "has": "webpush.sendNotification"}]` |  | api/server.js:13, api/server.js:372 |  | provider | browser push notification delivery | VAPID-signed HTTPS POST to subscription endpoints |
| Strava | servizio o API | external |  |  | Strava OAuth and v3 activities API receiving completed cardio and strength workouts when the strava integration is enabled. |  | `[{"at": "api/integrations/providers/strava.js:23", "has": "https://www.strava.com/api/v3/activities"}]` |  | api/integrations/providers/strava.js:21, api/integrations/providers/strava.js:23 |  | piattaforma di integrazione | workout activity upload destination | OAuth 2.0 token exchange and HTTPS activity POSTs |
| Outbound webhook receiver | servizio o API | external |  |  | User-supplied webhook endpoints (such as Home Assistant, n8n, Node-RED, or ntfy) notified on finished workouts, PRs, and weigh-ins. |  | `[{"at": "api/integrations/providers/webhook.js:143", "has": "deliver"}]` |  | api/integrations/providers/webhook.js:143 |  | piattaforma di integrazione | user-configured automation webhook target | HMAC-signed HTTPS POST notifications from retrying outbox |
| Hevy | servizio o API | external |  |  | Hevy public API queried directly from the client during one-off workout and routine imports. |  | `[{"at": "frontend/src/lib/import-hevy.js:17", "has": "https://api.hevyapp.com"}]` |  | frontend/src/lib/import-hevy.js:17 |  | piattaforma di integrazione | source of imported workout history and routines | one-off HTTPS API reads with user's Hevy API key |
| WebDAV server | servizio o API | external |  |  | User-configured WebDAV server (such as Nextcloud) receiving encrypted or JSON daily backup snapshots directly from the client. |  | `[{"at": "frontend/src/lib/webdav-run.js:68", "has": "export function runBackup"}]` |  | frontend/src/lib/webdav.js:37, frontend/src/lib/webdav-run.js:68 |  | piattaforma di integrazione | remote backup storage destination | scheduled daily HTTP WebDAV PUT/GET/DELETE requests |
| OpenStreetMap | servizio o API | external |  |  | OpenStreetMap tile server and Nominatim search API used by the gym reminder map picker. |  | `[{"at": "frontend/src/lib/gym-places.js:25", "has": "https://nominatim.openstreetmap.org/search"}]` |  | frontend/src/lib/gym-places.js:25, frontend/src/lib/gym-places.js:29 |  | provider | map tiles and Nominatim gym geocoding | HTTPS tile fetches and geocoding API queries |
| Photon geocoder | servizio o API | external |  |  | Komoot Photon geocoder queried alongside Nominatim when searching gym addresses. |  | `[{"at": "frontend/src/lib/gym-places.js:26", "has": "https://photon.komoot.io"}]` |  | frontend/src/lib/gym-places.js:26 |  | provider | fallback place autocomplete for gym locations | HTTPS geocoding API queries |
| Youtube | servizio o API | external |  |  | YouTube privacy-enhanced embed (youtube-nocookie.com) loaded inside exercise views after user tap. |  | `[{"at": "frontend/src/components/YouTubeVideo.jsx:24", "has": "https://www.youtube-nocookie.com/embed/"}]` |  | frontend/src/components/YouTubeVideo.jsx:24, web/Dockerfile:121 | youtube | provider | embedded exercise demonstration video player | on-tap privacy-enhanced iframe embed |
| openNutrition | servizio o API | external |  |  | Optional self-hosted openNutrition instance queried by the API for trainer member views and directly by the client device when linked in Settings. |  | `[{"at": "api/sources/nutrition.js:63", "has": "/api/v1/integration/summary"}, {"at": "frontend/src/lib/sister-nutrition.js:168", "has": "/api/v1/integration/summary"}]` |  | api/sources/nutrition.js:63, api/sources/nutrition.js:83, frontend/src/lib/sister-nutrition.js:168, frontend/src/lib/sister-nutrition.js:193 |  | piattaforma di integrazione | optional sister app providing daily nutrition summaries | server-to-server or client-direct HTTPS summary reads with scoped token |
| Apple Health | servizio o API | external |  |  | On-device Apple HealthKit store synced bidirectionally by the iOS app. |  | `[{"at": "frontend/ios/App/App/AppleHealthPlugin.swift:46", "has": "HKHealthStore"}]` |  | frontend/ios/App/App/AppleHealthPlugin.swift:46, frontend/src/lib/health-sync.js:9 |  | piattaforma di integrazione | iOS health store for workouts, body weight, and heart rate | native HealthKit API via AppleHealthPlugin |
| Health Connect | servizio o API | external |  |  | On-device Android Health Connect store synced bidirectionally by the Android app. |  | `[{"at": "frontend/android/app/src/main/java/ch/duartesantos/opengym/HealthConnectPlugin.java:139", "has": "HealthConnectClient"}]` |  | frontend/android/app/src/main/java/ch/duartesantos/opengym/HealthConnectPlugin.java:139, frontend/src/lib/health-sync.js:3 |  | piattaforma di integrazione | Android health store for workouts, body weight, and heart rate | native Android Health Connect SDK via HealthConnectPlugin |
| Garmin Connect Mobile | servizio o API | external |  |  | Garmin Connect Mobile companion app bridging workout snapshots and set logs between the phone app and Garmin watches. |  | `[{"at": "frontend/android/app/src/ciq/java/ch/duartesantos/opengym/GarminLink.java:60", "has": "ConnectIQ"}]` |  | frontend/android/app/src/ciq/java/ch/duartesantos/opengym/GarminLink.java:60, frontend/ios/App/App/GarminLink.swift:251 |  | piattaforma di integrazione | phone companion relay for Garmin watch communication | Connect IQ Mobile SDK message passing |
| Umami | servizio o API | external |  |  | Self-hosted Umami analytics script loaded on opengym.ch and optionally injected into frontend builds when VITE_UMAMI_SRC and VITE_UMAMI_ID are set. |  | `[{"at": "frontend/vite.config.js:42", "has": "VITE_UMAMI_SRC"}]` |  | frontend/vite.config.js:42, website/about.html:33 |  | provider | optional privacy-focused web analytics | script tag injected on website and opt-in public builds |
| Telegram | servizio o API | external |  |  | Telegram Bot API used by the routines submission service to send review cards and receive approve/reject callbacks. |  | `[{"at": "scripts/routines/service/server.mjs:185", "has": "https://api.telegram.org/bot"}]` |  | scripts/routines/service/server.mjs:185, scripts/routines/service/server.mjs:458 | telegram | piattaforma di integrazione | community routine moderation chat and inline buttons | Bot API HTTPS sends and getUpdates long-polling |
| GitHub | servizio o API | external |  |  | GitHub REST API and GHCR used for APK update checks, website star/release badges, approved community routine commits, and container images. |  | `[{"at": "frontend/src/lib/update.js:17", "has": "https://api.github.com/repos/"}]` |  | frontend/src/lib/update.js:17, website/site.js:6, scripts/routines/service/server.mjs:206, docker-compose.yml:7 | github | provider | source host, release metadata API, container registry, and routines inbox repo | HTTPS REST API calls and OCI image pulls |
| Discord | servizio o API | external |  |  | Discord public invite API queried by opengym.ch to display community member counts. |  | `[{"at": "website/site.js:12", "has": "https://discord.com/api/v10/invites/"}]` |  | website/site.js:12 | discord | provider | community member count badge source | unauthenticated HTTPS invite API query from website |
| Cloudflare | servizio o API | external |  |  | Cloudflare v4 Zones Workers Routes API called by the failover Worker to enable or disable the opengym.ch/* fallback route. |  | `[{"at": "cloudflare/worker.js:84", "has": "https://api.cloudflare.com/client/v4/zones/"}]` |  | cloudflare/worker.js:84 | cloudflare | provider | DNS zone and Worker route management API | HTTPS API calls with bearer token |
| Cloudflare Workers | servizio o API | external |  |  | Cloudflare Workers platform running the opengym.ch failover Worker and serving its static asset bundle during outages. |  | `[{"at": "cloudflare/wrangler.jsonc:17", "has": "crons"}]` |  | cloudflare/wrangler.jsonc:6, cloudflare/wrangler.jsonc:17 | cloudflare.workers | provider | edge runtime hosting the site failover worker and static copy | wrangler deploy and scheduled Cron Trigger |
| Github Actions | servizio o API | external |  |  | GitHub Actions executing tests, Android/iOS builds, Docker publishing, weekly audits, Pages demo deploys, and GitLab mirroring. |  | `[{"at": ".github/workflows/test.yml:36", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/test.yml:13, .github/workflows/ios.yml:5, .github/workflows/docker-publish.yml:1 | github.actions | provider | primary CI/CD workflow runner | workflow definitions triggered on push, PR, release, and schedule |
| Github Pages | servizio o API | external |  |  | GitHub Pages hosting the VITE_DEMO=1 static demo build with 180 px exercise media. |  | `[{"at": ".github/workflows/pages.yml:64", "has": "actions/deploy-pages"}]` |  | .github/workflows/pages.yml:11, .github/workflows/pages.yml:64 | github.pages | provider | static hosting for the browser-only live demo | deployment from pages.yml workflow |
| Gitlab | servizio o API | external |  |  | GitLab mirror of openGym and secondary container image registry. |  | `[{"at": ".github/workflows/mirror.yml:14", "has": "GITLAB_MIRROR_TOKEN"}]` |  | .github/workflows/mirror.yml:14, README.md:167 | gitlab | provider | mirror repository and secondary container registry | fast-forward git push mirror from GitHub Actions |
| Gitlab CI | servizio o API | external |  |  | GitLab CI pipeline testing, building Docker images, verifying the Compose stack, and publishing Pages/releases on the mirror. |  | `[{"at": ".gitlab-ci.yml:38", "has": "stages:"}]` |  | .gitlab-ci.yml:38 | gitlab.ci | provider | secondary CI/CD pipeline on the GitLab mirror | pipeline definition in .gitlab-ci.yml |
| Docker Hub | altro | external |  |  | Container registry supplying node:26-alpine, node:22.23.4-alpine, node:22-alpine, and nginxinc/nginx-unprivileged:1-alpine base images. |  | `[{"at": "api/Dockerfile:14", "has": "FROM node:26-alpine"}]` |  | api/Dockerfile:14, web/Dockerfile:29, mcp/Dockerfile:10 | docker-hub | provider | source of Node and nginx base container images | image pull during Docker builds |
| External AI assistant | servizio o API | external |  |  | External LLM assistant (such as Claude Desktop, Claude, ChatGPT, or Gemini) connecting to openGym through the stdio or HTTP MCP server. |  | `[{"at": "frontend/src/lib/assistants.js:25", "has": "claude.ai"}]` |  | mcp/src/index.js:56, mcp/src/http.js:152, api/oauth.js:111 |  | piattaforma di integrazione | MCP client querying history and logging workouts | local stdio MCP transport or HTTPS Streamable MCP with OAuth bearer token |

## 4. Flows

### Passkey registration and sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Athlete, Sign-in screen, Client API and sync bridge, Auth and account routes, User accounts and credentials, Audit log and secrets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in screen | Sign in with passkey or Create passkey button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User accounts and credentials | user and passkey credential stored or counter updated |
| returned value | Auth and account routes | signed HttpOnly session cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Sign-in screen | profile name or sign-in tap and biometric confirmation | attiva | frontend/src/views/Login.jsx:143 | Sign in with passkey |
| 2 | Sign-in screen | Client API and sync bridge | passkey registration or authentication request | chiama | frontend/src/views/Login.jsx:97 | passkeyLogin() |
| 3 | Client API and sync bridge | Auth and account routes | WebAuthn options request and signed credential assertion | chiama | frontend/src/lib/api.js:448 | /api/login/verify |
| 4 | User accounts and credentials | Auth and account routes | stored user record and public key credential | legge | api/server.js:2721 | verifyAuthenticationResponse |
| 5 | Auth and account routes | User accounts and credentials | new user, credential counter update, or passkey record | scrive | api/server.js:2649 | verifyRegistrationResponse |
| 6 | Audit log and secrets | Auth and account routes | HMAC session signing secret | legge | api/server.js:162 | const SECRET = |
| 7 | Auth and account routes | Audit log and secrets | sign-in or registration audit event | scrive | api/server.js:92 | audit( |

### Password registration and sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Athlete, Sign-in screen, Client API and sync bridge, Auth and account routes, User accounts and credentials |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in screen | Sign in with password or Password registration form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Auth and account routes | signed session cookie when PASSWORD_LOGIN is enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Sign-in screen | profile name and password credentials | attiva | frontend/src/views/Login.jsx:145 | Sign in with password |
| 2 | Sign-in screen | Client API and sync bridge | password login or register request | chiama | frontend/src/lib/api.js:469 | /api/login/password |
| 3 | Client API and sync bridge | Auth and account routes | name, password, and optional invite code | chiama | frontend/src/lib/api.js:474 | /api/register/password |
| 4 | User accounts and credentials | Auth and account routes | stored user and scrypt password hash | legge | api/server.js:1492 | verifyPassword(pw, stored) |
| 5 | Auth and account routes | User accounts and credentials | newly registered user with password hash | scrive | api/server.js:1657 | 'POST /api/register/password' |

### OpenID Connect single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Athlete, Sign-in screen, Client API and sync bridge, Auth and account routes, OpenID Connect provider, User accounts and credentials |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in screen | Sign in with SSO provider button |
| rotta | Auth and account routes | GET /api/oidc/callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User accounts and credentials | OIDC subject linked to profile and session cookie or mobile token issued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Sign-in screen | click on Sign in with SSO provider | attiva | frontend/src/views/Login.jsx:90 | ssoGo |
| 2 | Sign-in screen | Client API and sync bridge | start OIDC browser redirect | chiama | frontend/src/lib/oidc.js:2 | /api/oidc/start |
| 3 | Client API and sync bridge | Auth and account routes | OIDC authorization start request | chiama | api/oidc/routes.js:137 | 'GET /api/oidc/start' |
| 4 | Auth and account routes | OpenID Connect provider | OIDC discovery, PKCE authorization redirect, and token exchange | chiama | api/oidc/provider.js:46 | openid-configuration |
| 5 | OpenID Connect provider | Auth and account routes | authorization code and state on callback | chiama | api/oidc/routes.js:185 | 'GET /api/oidc/callback' |
| 6 | Auth and account routes | User accounts and credentials | linked or newly provisioned OIDC user account | scrive | api/oidc/routes.js:257 | saveDb(); |

### Mobile device and watch pairing

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Athlete, Settings and integrations screens, Client API and sync bridge, Auth and account routes, State sync and media routes, Zepp OS watch app, User accounts and credentials |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and integrations screens | Pair mobile app or Zepp OS watch code button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User accounts and credentials | bearer session token or watch relay token issued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Settings and integrations screens | request one-time pairing or watch code | attiva | frontend/src/components/Passkeys.jsx:272 | /api/pair/create |
| 2 | Settings and integrations screens | Client API and sync bridge | create short-lived phone or watch pairing code | chiama | frontend/src/lib/watch-relay.js:30 | /api/watch/pair |
| 3 | Client API and sync bridge | Auth and account routes | phone pairing code issuance or redemption | chiama | frontend/src/lib/api.js:351 | /api/pair/redeem |
| 4 | Client API and sync bridge | State sync and media routes | watch pairing code issuance via POST /api/watch/pair | chiama | api/server.js:2880 | 'POST /api/watch/pair' |
| 5 | Zepp OS watch app | State sync and media routes | watch pairing code redeemed for bearer watch token | chiama | watch-zepp/lib/relay-client.js:14 | /api/watch/redeem |
| 6 | State sync and media routes | User accounts and credentials | stored watch link token metadata | scrive | api/server.js:2898 | saveDb(); |

### MCP connector OAuth authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | External AI assistant, Web gateway, Auth and account routes, Settings and integrations screens, Athlete, User accounts and credentials |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Auth and account routes | GET /api/oauth/authorize |
| controllo dell'interfaccia | Settings and integrations screens | Approve button on /connect/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User accounts and credentials | scoped MCP OAuth token saved for user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External AI assistant | Web gateway | OAuth metadata discovery and dynamic client registration | chiama | web/nginx.conf.template:110 | oauth-authorization-server |
| 2 | Web gateway | Auth and account routes | forwarded OAuth authorize, registration, and token requests | chiama | api/server.js:2468 | 'GET /api/oauth/authorize' |
| 3 | Athlete | Settings and integrations screens | review scopes and click Approve on /connect/:id | attiva | frontend/src/views/Connect.jsx:37 | /api/oauth/approve |
| 4 | Settings and integrations screens | Auth and account routes | approval decision and selected token categories | chiama | api/server.js:2490 | 'POST /api/oauth/approve' |
| 5 | Auth and account routes | User accounts and credentials | registered OAuth client and issued scoped ogt_ token | scrive | api/oauth.js:261 | export function approve |
| 6 | Auth and account routes | External AI assistant | authorization code exchanged for bearer access and refresh tokens | trasferisce | api/oauth.js:299 | export function exchange |

### Workout logging and progression

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Athlete, Home and workout screens, Client state store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home and workout screens | Start workout and Finish workout actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client state store | completed workout and progressed targets persisted locally |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Home and workout screens | start session, log sets, weights, reps, RPE, and finish workout | attiva | frontend/src/views/Workout.jsx:2454 | finishWorkoutNow |
| 2 | Client state store | Home and workout screens | scheduled routine, prior weights, and progression targets | legge | frontend/src/views/Home.jsx:42 | export default |
| 3 | Home and workout screens | Client state store | completed workout record, updated progression weights, and PRs | scrive | frontend/src/store/useStore.js:734 | localStorage.setItem(KEY |

### Routine planning and exercise library browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Athlete, Planning and library screens, Exercise catalogue, Client state store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Planning and library screens | Plan, RoutineEdit, and Library controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client state store | routines and custom exercises updated in local state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Planning and library screens | search exercises, edit weekday or rotating routines, and configure programmes | attiva | frontend/src/views/Plan.jsx:139 | export default |
| 2 | Exercise catalogue | Planning and library screens | compiled exercise metadata, translations, and 180 px media stills/clips | legge | frontend/src/views/Library.jsx:27 | export default |
| 3 | Planning and library screens | Client state store | created or edited routines, custom exercises, and weekly schedule | scrive | frontend/src/store/useStore.js:734 | localStorage.setItem(KEY |

### AI Coach plan and training advice

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Athlete, AI Coach screens, Client API and sync bridge, AI Coach service, Profile training state, Coach configuration and jobs, Anthropic, Openai, Gemini AI, OpenRouter, MiniMax, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | AI Coach screens | Coach chat submit, intake form, or review button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Coach configuration and jobs | pending Coach proposal or answer recorded for approval |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | AI Coach screens | intake answers, review request, workout adapt request, or training question | attiva | frontend/src/views/CoachChat.jsx:155 | askCoach |
| 2 | AI Coach screens | Client API and sync bridge | Coach job request | chiama | frontend/src/lib/coach-api.js:117 | /api/coach/ask |
| 3 | Client API and sync bridge | AI Coach service | authenticated POST to /api/coach/* | chiama | api/coach/routes.js:122 | 'POST /api/coach/ask' |
| 4 | Profile training state | AI Coach service | training history, routines, and body-weight summary | legge | api/coach/jobs.js:114 | 'state-' + safe(uid) |
| 5 | Coach configuration and jobs | AI Coach service | decrypted provider credentials and model configuration | legge | api/coach/config.js:34 | coach.json |
| 6 | AI Coach service | Anthropic | training context prompt and structured schema | chiama | api/coach/core/providers.js:16 | https://api.anthropic.com |
| 7 | AI Coach service | Openai | training context prompt via API, Codex CLI, or ChatGPT Plan | chiama | api/coach/core/providers.js:26 | https://api.openai.com |
| 8 | AI Coach service | Gemini AI | training context prompt | chiama | api/coach/core/providers.js:36 | https://generativelanguage.googleapis.com |
| 9 | AI Coach service | OpenRouter | training context prompt | chiama | api/coach/core/providers.js:59 | https://openrouter.ai/api/v1 |
| 10 | AI Coach service | MiniMax | training context prompt | chiama | api/coach/core/providers.js:48 | https://api.minimax.io/v1 |
| 11 | AI Coach service | Ollama | training context prompt to OpenAI-compatible LAN model | chiama | api/coach/core/local-discovery.js:6 | 11434 |
| 12 | AI Coach service | Coach configuration and jobs | job transcript and pending plan proposals | scrive | api/coach/jobs.js:62 | JSON.stringify(rec) |

### On-device AI Coach request

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Athlete, AI Coach screens, On-device AI Coach, Client state store, Anthropic, Openai, Gemini AI, OpenRouter, MiniMax, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | AI Coach screens | Coach submit when configured locally without a server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | AI Coach screens | validated proposal or advice returned on device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | AI Coach screens | local AI Coach prompt on standalone device | attiva | frontend/src/views/CoachChat.jsx:155 | askCoach |
| 2 | Client state store | On-device AI Coach | local routines and workout history | legge | frontend/src/lib/coach-api.js:97 | localReview |
| 3 | AI Coach screens | On-device AI Coach | direct local pipeline invocation | chiama | frontend/src/lib/coach-local.js:21 | runPipeline |
| 4 | On-device AI Coach | Anthropic | direct HTTPS prompt with user's key | chiama | api/coach/core/providers.js:16 | https://api.anthropic.com |
| 5 | On-device AI Coach | Openai | direct HTTPS prompt with user's key | chiama | api/coach/core/providers.js:26 | https://api.openai.com |
| 6 | On-device AI Coach | Gemini AI | direct HTTPS prompt with user's key | chiama | api/coach/core/providers.js:36 | https://generativelanguage.googleapis.com |
| 7 | On-device AI Coach | OpenRouter | direct HTTPS prompt or PKCE key exchange | chiama | api/coach/core/openrouter-oauth.js:8 | https://openrouter.ai/auth |
| 8 | On-device AI Coach | MiniMax | direct HTTPS prompt with user's key | chiama | api/coach/core/providers.js:48 | https://api.minimax.io/v1 |
| 9 | On-device AI Coach | Ollama | direct LAN HTTP prompt | chiama | api/coach/core/local-discovery.js:6 | 11434 |

### Community library item publishing and import

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Athlete, Planning and library screens, Client API and sync bridge, Community library routes, Shared library items, Client state store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Planning and library screens | Publish or Import action in Community view |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Shared library items | item published or moderated |
| state change | Client state store | imported item merged into athlete's profile |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Planning and library screens | publish, browse, report, or import shared item | attiva | frontend/src/views/Community.jsx:112 | export default |
| 2 | Planning and library screens | Client API and sync bridge | community library API call | chiama | frontend/src/lib/shared-api.js:26 | 'POST', '/api/shared' |
| 3 | Client API and sync bridge | Community library routes | HTTP request to /api/shared/* | chiama | api/library/routes.js:162 | 'POST /api/shared' |
| 4 | Community library routes | Shared library items | published item metadata, media blob, or report | scrive | api/library/store.js:37 | items.json |
| 5 | Shared library items | Community library routes | approved shared catalog items | legge | api/library/routes.js:127 | 'GET /api/shared' |
| 6 | Planning and library screens | Client state store | imported exercise, routine, sound, or equipment profile | scrive | frontend/src/lib/shared-api.js:29 | '/import' |

### Trainer coaching and member consent sharing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Athlete, Trainer, Settings and integrations screens, Trainer dashboard, Client API and sync bridge, Trainers and sharing routes, Trainer grants and orgs, Profile training state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and integrations screens | Connect to trainer consent form |
| controllo dell'interfaccia | Trainer dashboard | Assign routine or comment action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Trainer grants and orgs | grant, assignment inbox item, and access log recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Settings and integrations screens | redeem trainer invite code and grant category scopes | attiva | frontend/src/lib/sharing-api.js:15 | /api/sharing/connect |
| 2 | Settings and integrations screens | Client API and sync bridge | sharing consent grant request | chiama | frontend/src/lib/sharing-api.js:12 | /api/sharing |
| 3 | Client API and sync bridge | Trainers and sharing routes | consent grant or trainer dashboard API call | chiama | api/trainers/routes.js:148 | 'POST /api/sharing/connect' |
| 4 | Trainers and sharing routes | Trainer grants and orgs | grant scopes, routine offer, and sharing audit log entry | scrive | api/server.js:218 | org.json |
| 5 | Trainer | Trainer dashboard | inspect member summary, assign routine, or post comment | attiva | frontend/src/lib/trainer-api.js:23 | /api/trainer/assign |
| 6 | Trainer dashboard | Client API and sync bridge | trainer member query or assignment | chiama | frontend/src/lib/trainer-api.js:21 | /api/trainer/member |
| 7 | Profile training state | Trainers and sharing routes | consented projection of member workouts and body stats | legge | api/trainers/dashboard-routes.js:145 | 'GET /api/trainer/member' |
| 8 | Trainer grants and orgs | Trainers and sharing routes | active grant scopes and trainer permissions | legge | api/trainers/dashboard-routes.js:223 | 'POST /api/trainer/assign' |

### Apple Watch, Wear OS, and Garmin workout sync

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Athlete, Client state store, Client API and sync bridge, Android app, Wear OS app, iOS app, Apple Watch app, Garmin Connect Mobile, Garmin watch app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Client API and sync bridge | workout state change triggers snapshot push |
| controllo dell'interfaccia | Wear OS app | set logged on Wear OS watch |
| controllo dell'interfaccia | Apple Watch app | set logged on Apple Watch |
| controllo dell'interfaccia | Garmin watch app | set logged on Garmin watch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client state store | watch-logged sets and heart-rate samples merged into workout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client state store | Client API and sync bridge | active session snapshot, rest timer, and ready routines | legge | frontend/src/lib/watch-sync.js:425 | buildSnapshot |
| 2 | Client API and sync bridge | Android app | WatchBridge plugin snapshot push | chiama | frontend/src/lib/watch-sync.js:906 | registerPlugin('WatchBridge') |
| 3 | Android app | Wear OS app | workout snapshot over Wearable Data Layer | trasferisce | frontend/android/app/src/gms/java/ch/duartesantos/opengym/WatchBridgePlugin.java:177 | putDataItem(put) |
| 4 | Client API and sync bridge | iOS app | WatchBridge plugin snapshot push | chiama | frontend/ios/App/App/MainViewController.swift:53 | WatchBridgePlugin |
| 5 | iOS app | Apple Watch app | workout snapshot and animation clips over WatchConnectivity | trasferisce | frontend/ios/App/Watch/SessionStore.swift:213 | WCSession |
| 6 | Android app | Garmin Connect Mobile | cut-down workout snapshot via Connect IQ Mobile SDK | trasferisce | frontend/android/app/src/ciq/java/ch/duartesantos/opengym/GarminLink.java:367 | ciq.sendMessage |
| 7 | iOS app | Garmin Connect Mobile | cut-down workout snapshot via Connect IQ Mobile SDK | trasferisce | frontend/ios/App/App/GarminLink.swift:251 | ciq.sendMessage |
| 8 | Garmin Connect Mobile | Garmin watch app | Connect IQ companion message payload | trasferisce | frontend/garmin/source/App.mc:116 | registerForPhoneAppMessages |
| 9 | Athlete | Wear OS app | logged set, effort, or weigh-in on wrist | attiva | frontend/android/wear/src/main/java/ch/duartesantos/opengym/wear/MainActivity.kt:38 | class MainActivity |
| 10 | Athlete | Apple Watch app | logged set, effort, or weigh-in with Digital Crown | attiva | frontend/ios/App/Watch/OpenGymWatchApp.swift:29 | struct OpenGymWatchApp |
| 11 | Athlete | Garmin watch app | logged set on wrist | attiva | frontend/garmin/source/App.mc:106 | class OpenGymApp |
| 12 | Wear OS app | Android app | queued watch set events over Wearable Data Layer | trasferisce | frontend/android/wear/src/main/java/ch/duartesantos/opengym/wear/PhoneLink.kt:103 | putDataItem(req) |
| 13 | Apple Watch app | iOS app | queued watch set events over WatchConnectivity | trasferisce | frontend/ios/App/Watch/SessionStore.swift:1458 | session.sendMessage |
| 14 | Garmin watch app | Garmin Connect Mobile | queued watch set events via Communications.transmit | trasferisce | frontend/garmin/source/App.mc:271 | Communications.transmit |
| 15 | Garmin Connect Mobile | Android app | relayed Garmin set events via Connect IQ Mobile SDK | trasferisce | frontend/android/app/src/ciq/java/ch/duartesantos/opengym/GarminLink.java:273 | registerForAppEvents |
| 16 | Garmin Connect Mobile | iOS app | relayed Garmin set events via Connect IQ Mobile SDK | trasferisce | frontend/ios/App/App/GarminLink.swift:285 | receivedMessage |
| 17 | Android app | Client API and sync bridge | drained Wear OS and Garmin watch events | trasferisce | frontend/src/lib/watch-sync.js:925 | drainWatchEvents |
| 18 | iOS app | Client API and sync bridge | drained Apple Watch and Garmin watch events | trasferisce | frontend/src/lib/watch-sync.js:925 | drainWatchEvents |
| 19 | Client API and sync bridge | Client state store | watch set ticks applied back into active workout | scrive | frontend/src/lib/watch-sync.js:941 | applyEvents(events |

### Zepp OS watch relay workout sync

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Athlete, Client state store, Client API and sync bridge, State sync and media routes, Watch relay mailbox, Zepp OS watch app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Zepp OS watch app | set logged or sync triggered on Zepp OS watch |
| rotta | State sync and media routes | POST /api/watch/box |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Watch relay mailbox | snapshot and events exchanged between server and watch |
| state change | Client state store | watch sets applied in web or phone app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client state store | Client API and sync bridge | active workout snapshot for Zepp relay | legge | frontend/src/lib/watch-relay.js:60 | /api/watch/snapshot |
| 2 | Client API and sync bridge | State sync and media routes | PUT /api/watch/snapshot and GET /api/watch/events | chiama | frontend/src/lib/watch-relay.js:65 | /api/watch/events |
| 3 | State sync and media routes | Watch relay mailbox | latest workout snapshot and event acknowledgements | scrive | api/server.js:2919 | 'PUT /api/watch/snapshot' |
| 4 | Athlete | Zepp OS watch app | log sets with crown on Zepp OS watch | attiva | watch-zepp/page/index.js:124 | Page( |
| 5 | Zepp OS watch app | State sync and media routes | Side Service POST /api/watch/box with watch events | chiama | watch-zepp/app-side/index.js:37 | boxUrl(server) |
| 6 | Watch relay mailbox | State sync and media routes | queued snapshot and pending watch events | legge | api/server.js:2951 | 'POST /api/watch/box' |
| 7 | Client API and sync bridge | Client state store | applied watch events | scrive | frontend/src/App.jsx:522 | startWatchRelay |

### MCP assistant training read and workout logging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | External AI assistant, Web gateway, MCP HTTP server, MCP stdio server, Profile training state, State sync and media routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP HTTP server | POST /mcp |
| comando | MCP stdio server | node mcp/src/index.js stdio MCP tool call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Profile training state | workouts or routines updated through the API |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External AI assistant | Web gateway | JSON-RPC MCP tool call with scoped bearer token | chiama | web/nginx.conf.template:90 | location = ${BASE_PATH}/mcp |
| 2 | Web gateway | MCP HTTP server | proxied POST /mcp request | chiama | mcp/src/http.js:152 | StreamableHTTPServerTransport |
| 3 | External AI assistant | MCP stdio server | local stdio JSON-RPC tool invocation | chiama | mcp/src/index.js:56 | StdioServerTransport |
| 4 | Profile training state | MCP stdio server | profile JSON read directly from DATA_DIR | legge | mcp/src/state.js:9 | OPENGYM_DATA |
| 5 | MCP HTTP server | State sync and media routes | scoped GET/PUT /api/token/data requests | chiama | mcp/src/api-client.js:47 | /api/token/data |
| 6 | MCP stdio server | State sync and media routes | workout log or routine write via PUT /api/data or /api/token/data | chiama | mcp/src/write-tools.js:127 | log_workout |
| 7 | State sync and media routes | Profile training state | new logged workout or updated routine persisted atomically | scrive | api/server.js:3177 | 'PUT /api/data' |

### Community routine submission and Telegram moderation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Site visitor, Developer, Community routines pages, Routines moderation poller, Pending routines store, Telegram, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Community routines pages | Submit routine form |
| messaggio | Routines moderation poller | Telegram getUpdates callback_query |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | approved community routine committed to routines-inbox branch |
| state change | Pending routines store | pending submission removed or copy count saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Community routines pages | routine link or plan file, metadata, and optional cover photo | attiva | website/routines/submit.js:20 | fetch(api + path |
| 2 | Community routines pages | Routines moderation poller | POST /routines/api/preview, /submit, and /copy requests | chiama | scripts/routines/service/server.mjs:516 | handleSubmit |
| 3 | Routines moderation poller | Pending routines store | validated pending routine JSON, re-encoded WebP cover, and copy counts | scrive | scripts/routines/service/server.mjs:392 | dirs.pending |
| 4 | Routines moderation poller | Telegram | moderation summary message and Approve/Reject inline keyboard | chiama | scripts/routines/service/server.mjs:404 | sendMessage |
| 5 | Developer | Telegram | tap Approve or Reject inline button | attiva | scripts/routines/service/server.mjs:181 | inline_keyboard |
| 6 | Telegram | Routines moderation poller | callback_query returned by getUpdates long-poll | trasferisce | scripts/routines/service/server.mjs:458 | getUpdates |
| 7 | Pending routines store | Routines moderation poller | pending routine JSON and cover image | legge | scripts/routines/service/server.mjs:412 | fs.readFileSync(file |
| 8 | Routines moderation poller | GitHub | commit approved routine and cover to routines-inbox branch | chiama | scripts/routines/service/server.mjs:233 | routines/community/ |

### Multi-device training state synchronization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, tecnico |
| nodes | Client state store, Client API and sync bridge, State sync and media routes, Profile training state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Client state store | local mutation schedules debounced pushState |
| rotta | State sync and media routes | GET /api/data and PUT /api/data |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Profile training state | server state-<uid>.json updated to next revision |
| state change | Client state store | device localStorage and native mirror synced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client state store | Client API and sync bridge | debounced local state snapshot with revision and field stamps | legge | frontend/src/store/useStore.js:881 | api('/api/data' |
| 2 | Client API and sync bridge | State sync and media routes | GET /api/data/rev, GET /api/data, and PUT /api/data | chiama | frontend/src/store/useStore.js:802 | /api/data/rev |
| 3 | Profile training state | State sync and media routes | current server revision and document for pull or 409 conflict merge | legge | api/server.js:3133 | 'GET /api/data' |
| 4 | State sync and media routes | Profile training state | validated merged profile state written atomically | scrive | api/server.js:3177 | 'PUT /api/data' |
| 5 | Client API and sync bridge | Client state store | pulled or conflict-merged state with server write ID | scrive | frontend/src/store/useStore.js:734 | localStorage.setItem(KEY |

### Custom exercise media upload and garbage collection

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, operativo |
| nodes | Athlete, Planning and library screens, Client API and sync bridge, Web gateway, State sync and media routes, Uploaded custom media |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Planning and library screens | attach media file to exercise, workout, or progress photo |
| orario | State sync and media routes | hourly mediaSweepAll garbage collection timer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Uploaded custom media | verified media stored or unreferenced media pruned after grace period |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Planning and library screens | photo, GIF, video, or custom rest-timer audio file | attiva | frontend/src/sheets.jsx:1579 | <OwnExerciseMedia ex={ex} /> |
| 2 | Planning and library screens | Client API and sync bridge | SHA-256 content-addressed media upload | chiama | frontend/src/lib/media-sync.js:199 | apiUpload('/api/media/' + h |
| 3 | Client API and sync bridge | Web gateway | streaming PUT /api/media/{hash} upload | chiama | web/nginx.conf.template:135 | location ^~ ${BASE_PATH}/api/media/ |
| 4 | Web gateway | State sync and media routes | unbuffered media stream up to MEDIA_UPLOAD_MAX | chiama | api/server.js:2271 | 'PUT /api/media/{hash}' |
| 5 | State sync and media routes | Uploaded custom media | magic-byte-verified media blob or hourly GC sweep deletion | scrive | api/server.js:2225 | setInterval(mediaSweepAll |
| 6 | Uploaded custom media | State sync and media routes | owner-scoped media bytes on GET /api/media/{hash} | legge | api/server.js:2280 | 'GET /api/media/{hash}' |

### Account deletion and full data erasure

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, funzionale |
| nodes | Athlete, Settings and integrations screens, Client API and sync bridge, Auth and account routes, User accounts and credentials, Profile training state, Watch relay mailbox, Uploaded custom media, Coach configuration and jobs, Integration connections and outbox, Trainer grants and orgs, Shared library items |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and integrations screens | Delete account confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User accounts and credentials | all account files, watch mailbox, media, Coach data, integration records, trainer grants, and shared items erased |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Settings and integrations screens | confirm account deletion | attiva | frontend/src/components/DeleteAccount.jsx:37 | DeleteAccountSheet |
| 2 | Settings and integrations screens | Client API and sync bridge | POST /api/account/delete request | chiama | frontend/src/store/useStore.js:2139 | /api/account/delete |
| 3 | Client API and sync bridge | Auth and account routes | authenticated deletion request | chiama | api/server.js:2804 | 'POST /api/account/delete' |
| 4 | Auth and account routes | User accounts and credentials | removal of user, passkeys, subscriptions, watch links, and tokens | scrive | api/server.js:1582 | db.users = db.users.filter |
| 5 | Auth and account routes | Profile training state | deletion of state-<uid>.json | scrive | api/server.js:1591 | fs.unlinkSync(stateFile(u.id)) |
| 6 | Auth and account routes | Watch relay mailbox | deletion of watch-<uid>.json | scrive | api/server.js:1592 | fs.unlinkSync(watchFile(u.id)) |
| 7 | Auth and account routes | Uploaded custom media | deletion of user uploads directory | scrive | api/server.js:1597 | MEDIA.removeUser(u.id) |
| 8 | Auth and account routes | Coach configuration and jobs | deletion of user Coach credentials and job history | scrive | api/server.js:1595 | coachJobs.removeUser(u.id) |
| 9 | Auth and account routes | Integration connections and outbox | deletion of user webhook/Strava connections | scrive | api/server.js:1599 | integrations.removeUser(u.id) |
| 10 | Auth and account routes | Trainer grants and orgs | removal of org roles/grants and sharing access log anonymization | scrive | api/server.js:1602 | org.removeUser(u.id) |
| 11 | Auth and account routes | Shared library items | withdrawal of items published by the user | scrive | api/server.js:1607 | library.removeUser(u.id) |

### Scheduled WebDAV backup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, operativo |
| nodes | Athlete, Settings and integrations screens, Client state store, Client API and sync bridge, WebDAV server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Client API and sync bridge | useDailyWebdav daily interval on boot |
| controllo dell'interfaccia | Settings and integrations screens | Back up now button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | WebDAV server | daily dated JSON backup written and pruned to 14 copies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Settings and integrations screens | WebDAV folder URL, credentials, or manual backup tap | attiva | frontend/src/components/WebDavBackup.jsx:94 | runBackup |
| 2 | Client state store | Client API and sync bridge | full profile JSON snapshot | legge | frontend/src/App.jsx:172 | useDailyWebdav |
| 3 | Settings and integrations screens | Client API and sync bridge | trigger WebDAV backup or restore | chiama | frontend/src/lib/webdav-run.js:68 | export function runBackup |
| 4 | Client API and sync bridge | WebDAV server | dated backup JSON and index file via WebDAV PUT/GET | chiama | frontend/src/lib/webdav-run.js:58 | davClient |

### Hevy workout history import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, funzionale |
| nodes | Athlete, Settings and integrations screens, Client API and sync bridge, Hevy, Client state store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and integrations screens | Import from Hevy sheet |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client state store | imported Hevy routines and workouts merged into local state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Settings and integrations screens | Hevy developer API key | attiva | frontend/src/sheets.jsx:70 | importHevyData |
| 2 | Settings and integrations screens | Client API and sync bridge | start paginated Hevy import | chiama | frontend/src/lib/import-hevy.js:56 | fetchHevyPages |
| 3 | Client API and sync bridge | Hevy | authenticated GET requests for workouts and routines | chiama | frontend/src/lib/import-hevy.js:40 | 'api-key': apiKey |
| 4 | Client API and sync bridge | Client state store | mapped openGym routines and workout history | scrive | frontend/src/sheets.jsx:70 | mergeHevyRoutines |

### Strava activity upload and webhook delivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | State sync and media routes, Integrations routes and outbox, Integration connections and outbox, Strava, Outbound webhook receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | State sync and media routes | PUT /api/data state write triggers integrations.onStateWrite |
| orario | Integrations routes and outbox | 5-second outbox retry loop |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Strava | completed workout uploaded as Strava activity |
| state change | Outbound webhook receiver | signed webhook event delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | State sync and media routes | Integrations routes and outbox | state diff detecting finished workout, PR, or weigh-in | chiama | api/server.js:523 | integrations.onStateWrite |
| 2 | Integrations routes and outbox | Integration connections and outbox | queued outbound delivery job | scrive | api/integrations/outbox.js:91 | atomicWrite(file |
| 3 | Integration connections and outbox | Integrations routes and outbox | due job and sealed OAuth tokens or webhook secret | legge | api/integrations/outbox.js:164 | setInterval(run |
| 4 | Integrations routes and outbox | Strava | OAuth token refresh and POST /api/v3/activities | chiama | api/integrations/providers/strava.js:23 | https://www.strava.com/api/v3/activities |
| 5 | Integrations routes and outbox | Outbound webhook receiver | HMAC-signed event JSON payload | chiama | api/integrations/providers/webhook.js:143 | deliver |

### Apple Health and Health Connect bidirectional sync

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati, hardware |
| nodes | Client state store, Client API and sync bridge, Android app, Health Connect, iOS app, Apple Health |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Client API and sync bridge | workout completion or foreground resume invokes syncHealth |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Health Connect | Android health records written |
| state change | Apple Health | iOS HealthKit records written |
| state change | Client state store | body weight and heart-rate samples imported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client state store | Client API and sync bridge | finished workouts and body-weight entries | legge | frontend/src/lib/health-sync.js:44 | HealthConnect |
| 2 | Client API and sync bridge | Android app | HealthConnect plugin read/write calls | chiama | frontend/android/app/src/main/java/ch/duartesantos/opengym/MainActivity.java:28 | HealthConnectPlugin |
| 3 | Android app | Health Connect | workout sessions and weight records | scrive | frontend/android/app/src/main/java/ch/duartesantos/opengym/HealthConnectPlugin.java:139 | HealthConnectClient |
| 4 | Health Connect | Android app | weigh-ins and heart-rate samples | legge | frontend/android/app/src/main/java/ch/duartesantos/opengym/HealthConnectPlugin.java:140 | HealthConnectClient |
| 5 | Client API and sync bridge | iOS app | AppleHealth plugin read/write calls | chiama | frontend/ios/App/App/MainViewController.swift:54 | AppleHealthPlugin |
| 6 | iOS app | Apple Health | HKWorkout and body-mass samples | scrive | frontend/ios/App/App/AppleHealthPlugin.swift:46 | HKHealthStore |
| 7 | Apple Health | iOS app | body-mass and heart-rate samples | legge | frontend/ios/App/App/AppleHealthPlugin.swift:74 | HKHealthStore |
| 8 | Client API and sync bridge | Client state store | imported weigh-ins and per-set heart rates | scrive | frontend/src/App.jsx:531 | syncHealth |

### Gym location lookup and geofence reminder

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | Athlete, Settings and integrations screens, Client API and sync bridge, OpenStreetMap, Photon geocoder, Android app, iOS app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and integrations screens | Gym reminder place search and save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Android app | on-device gym geofence registered |
| state change | iOS app | on-device gym geofence registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Settings and integrations screens | search gym address and pick coordinates on map | attiva | frontend/src/views/GymReminder.jsx:71 | export default |
| 2 | Settings and integrations screens | Client API and sync bridge | place search and map tile display | chiama | frontend/src/components/GymMap.jsx:42 | TILES |
| 3 | Client API and sync bridge | OpenStreetMap | Nominatim search query and Leaflet map tiles | chiama | frontend/src/lib/gym-places.js:25 | https://nominatim.openstreetmap.org/search |
| 4 | Client API and sync bridge | Photon geocoder | fallback place search query | chiama | frontend/src/lib/gym-places.js:26 | https://photon.komoot.io |
| 5 | Settings and integrations screens | Android app | register native proximity alert geofences | chiama | frontend/android/app/src/main/java/ch/duartesantos/opengym/MainActivity.java:41 | GymReminderPlugin |
| 6 | Settings and integrations screens | iOS app | register CoreLocation region monitoring geofences | chiama | frontend/ios/App/App/MainViewController.swift:51 | GymReminderPlugin |

### openNutrition daily summary fetch

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Athlete, Trainer, Settings and integrations screens, Client API and sync bridge, Trainer dashboard, Trainers and sharing routes, openNutrition |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and integrations screens | Link openNutrition card in Settings -> Integrations |
| controllo dell'interfaccia | Trainer dashboard | open member detail view |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Settings and integrations screens | daily nutrition and fasting summary cached locally on device |
| shown value | Trainer dashboard | daily nutrition summary displayed when NUTRITION_SOURCE=opennutrition |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Settings and integrations screens | link openNutrition server URL and pairing code or summary:read token | attiva | frontend/src/views/Integrations.jsx:176 | case 'opennutrition' |
| 2 | Settings and integrations screens | Client API and sync bridge | redeem openNutrition pairing code and refresh daily summary | chiama | frontend/src/lib/sister-nutrition.js:193 | /api/v1/integration/pair/redeem |
| 3 | Client API and sync bridge | openNutrition | direct GET /api/v1/integration/summary with device token | chiama | frontend/src/lib/sister-nutrition.js:168 | /api/v1/integration/summary |
| 4 | Trainer | Trainer dashboard | open member detail with nutrition scope granted | attiva | frontend/src/lib/trainer-api.js:21 | /api/trainer/member |
| 5 | Trainer dashboard | Trainers and sharing routes | GET /api/trainer/member request | chiama | api/trainers/dashboard-routes.js:145 | 'GET /api/trainer/member' |
| 6 | Trainers and sharing routes | openNutrition | GET /api/v1/integration/summary with member's read-only token | chiama | api/sources/nutrition.js:63 | /api/v1/integration/summary |

### Exercise video playback on Youtube

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Athlete, Planning and library screens, Youtube |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Planning and library screens | tap video preview thumbnail |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Planning and library screens | YouTube exercise video played inside CSP-allowed iframe |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Athlete | Planning and library screens | tap exercise demonstration video | attiva | frontend/src/components/YouTubeVideo.jsx:19 | youtube.com/watch |
| 2 | Planning and library screens | Youtube | embedded privacy-enhanced iframe load | usa | frontend/src/components/YouTubeVideo.jsx:24 | https://www.youtube-nocookie.com/embed/ |

### Android sideload update check and website stats fetch

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Site visitor, Marketing and docs website, Android app, Client API and sync bridge, GitHub, Discord, Umami |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Android app | sideload APK checks for updates |
| rotta | Marketing and docs website | GET / on opengym.ch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Android app | update banner offered with APK download URL |
| shown value | Marketing and docs website | live star, release, and Discord counts rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android app | Client API and sync bridge | check latest APK release version and checksum | chiama | frontend/src/lib/update.js:55 | checkForUpdate |
| 2 | Client API and sync bridge | GitHub | GET /repos/DuarteSantos8/openGym/releases/latest | chiama | frontend/src/lib/update.js:17 | releases/latest |
| 3 | Site visitor | Marketing and docs website | load opengym.ch page | attiva | website/index.html:6 | openGym |
| 4 | Marketing and docs website | GitHub | idle fetch of repo stars and release timeline | chiama | website/site.js:6 | https://api.github.com/repos/DuarteSantos8/openGym |
| 5 | Marketing and docs website | Discord | idle fetch of Discord invite member counts | chiama | website/site.js:12 | https://discord.com/api/v10/invites/ |
| 6 | Marketing and docs website | Umami | page view analytics script beacon | usa | website/about.html:33 | stats.duarte-santos.ch/script.js |

### Scheduled workout, check-in, nudge, and rest-timer push notifications

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Home and workout screens, Push notification routes and scheduler, User accounts and credentials, Profile training state, Audit log and secrets, Web Push service, Service worker, Athlete |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Push notification routes and scheduler | 10-second reminder/nudge/check-in/wrapped interval |
| controllo dell'interfaccia | Home and workout screens | rest timer start schedules push |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Service worker | notification displayed to athlete |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home and workout screens | Push notification routes and scheduler | rest timer duration scheduled via POST /api/push/rest-timer | chiama | frontend/src/store/useUI.js:48 | /api/push/rest-timer |
| 2 | User accounts and credentials | Push notification routes and scheduler | browser push subscriptions and last reminder dates | legge | api/server.js:661 | db.subs.some |
| 3 | Profile training state | Push notification routes and scheduler | user timezone, reminder time, schedule, and workouts | legge | api/server.js:666 | stateSummary(user.id) |
| 4 | Audit log and secrets | Push notification routes and scheduler | VAPID signing key pair | legge | api/server.js:296 | webpush.setVapidDetails |
| 5 | Push notification routes and scheduler | Web Push service | VAPID-signed encrypted push payload | chiama | api/server.js:372 | webpush.sendNotification |
| 6 | Web Push service | Service worker | browser push event | trasferisce | frontend/public/sw.js:205 | addEventListener('push' |
| 7 | Service worker | Athlete | system notification banner | trasferisce | frontend/public/sw.js:214 | showNotification |

### Administrator dashboard user, invite, audit, and Coach setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin dashboard, Admin routes and recovery socket, AI Coach service, Community library routes, User accounts and credentials, Audit log and secrets, Coach configuration and jobs, Shared library items |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin dashboard | Admin dashboard user, invite, Coach, and moderation controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User accounts and credentials | users, invites, or roles updated |
| state change | Coach configuration and jobs | Coach settings saved |
| state change | Shared library items | shared item moderation status updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin dashboard | manage users, create invites, inspect audit log, configure Coach, or moderate shared items | attiva | frontend/src/views/Admin.jsx:438 | /api/admin/users |
| 2 | Admin dashboard | Admin routes and recovery socket | admin HTTP API requests | chiama | frontend/src/views/Admin.jsx:313 | /api/admin/invites/new |
| 3 | Admin routes and recovery socket | User accounts and credentials | disable/delete user, promote role, or issue invite/recovery code | scrive | api/server.js:3537 | 'POST /api/admin/invites/new' |
| 4 | Audit log and secrets | Admin routes and recovery socket | recent audit log entries | legge | api/server.js:3570 | 'GET /api/admin/audit' |
| 5 | Admin dashboard | AI Coach service | provider credentials, model config, and connection test | chiama | frontend/src/views/AdminCoach.jsx:94 | /api/admin/coach/config |
| 6 | AI Coach service | Coach configuration and jobs | encrypted provider keys and Coach configuration | scrive | api/coach/routes.js:271 | 'POST /api/admin/coach/config' |
| 7 | Admin dashboard | Community library routes | approve, hide, or ban community items | chiama | frontend/src/lib/shared-api.js:41 | /api/admin/shared/ |
| 8 | Community library routes | Shared library items | updated moderation state | scrive | api/library/moderation.js:86 | 'POST /api/admin/shared/{id}' |

### Local server account recovery over admin socket

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Administrator, Admin routes and recovery socket, User accounts and credentials, Audit log and secrets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Admin routes and recovery socket | node api/recover.js "<profile name>" |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User accounts and credentials | one-time recovery code created and existing sessions revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin routes and recovery socket | node recover.js command querying local admin.sock | attiva | api/recover.js:33 | askAdminSocket |
| 2 | Admin routes and recovery socket | User accounts and credentials | one-time 24-hour recovery code and global session invalidation | scrive | api/server.js:3793 | startAdminSocket |
| 3 | Admin routes and recovery socket | Audit log and secrets | recovery issuance audit entry | scrive | api/admin-socket.js:52 | startAdminSocket |

### Nginx single-origin gateway and static serving

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Web gateway, Web app, Exercise catalogue, API server, MCP HTTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web gateway | incoming HTTP traffic on NGINX_PORT |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | single-origin SPA, media, and proxied API/MCP responses with CSP headers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Web gateway | HTTP/HTTPS requests for SPA, exercise media, /api, /mcp, and /.well-known | chiama | web/nginx.conf.template:17 | listen ${NGINX_PORT} |
| 2 | Web app | Web gateway | built static JS/CSS/HTML bundle copied into /usr/share/nginx/html | legge | web/Dockerfile:83 | COPY --from=build /app/frontend/dist |
| 3 | Exercise catalogue | Web gateway | 180 px exercise stills and clips served under /exercise-media/ | legge | web/nginx.conf.template:209 | /exercise-media/ |
| 4 | Web gateway | API server | proxied /api/* and /.well-known/* requests with BASE_PATH stripped | chiama | web/nginx.conf.template:63 | proxy_pass $api_upstream |
| 5 | Web gateway | MCP HTTP server | proxied POST /mcp JSON-RPC requests | chiama | web/nginx.conf.template:94 | proxy_pass $mcp_upstream/mcp |

### Service worker offline caching and media LRU

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Service worker, Web gateway |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Service worker | Service Worker install/activate and fetch interception |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | offline app boot and bounded 150 MB exercise media cache |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Service worker | install, activate, and same-origin GET fetch events | attiva | frontend/public/sw.js:267 | addEventListener('fetch' |
| 2 | Service worker | Web gateway | precached shell, hashed chunks, and exercise media fetches | chiama | frontend/public/sw.js:49 | fetch('index.html' |
| 3 | Service worker | Browser | cached shell or byte-range 206 media slice when offline or slow | trasferisce | frontend/public/sw.js:186 | slice(hit, range) |

### AI Coach weekly review cadence and cache warmup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Coach cadence and warmup scheduler, AI Coach service, Ollama, User accounts and credentials |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Coach cadence and warmup scheduler | cadence interval and warmup interval started at API boot |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | AI Coach service | due weekly reviews enqueued and local model caches kept warm |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User accounts and credentials | Coach cadence and warmup scheduler | active consented user list | legge | api/server.js:3650 | startCadence |
| 2 | Coach cadence and warmup scheduler | AI Coach service | scheduled weekly review job enqueue | chiama | api/coach/cadence.js:52 | enqueue |
| 3 | Coach cadence and warmup scheduler | Ollama | periodic prompt prefix cache warmup request | chiama | api/coach/warmup.js:29 | export async function warmOnce |

### Site failover health check on Cloudflare Workers

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Cloudflare Workers, Failover health check, Marketing and docs website, Cloudflare |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Failover health check | Cloudflare Cron Trigger * * * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cloudflare | fallback Worker route added during homelab outage and removed on recovery |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cloudflare Workers | Failover health check | every-minute Cron Trigger invocation | attiva | cloudflare/wrangler.jsonc:17 | * * * * * |
| 2 | Failover health check | Marketing and docs website | four HEAD probes 15 s apart against opengym.ch | chiama | cloudflare/worker.js:59 | failover-check |
| 3 | Failover health check | Cloudflare | POST or DELETE opengym.ch/* Worker route on state transition | chiama | cloudflare/worker.js:84 | workers/routes |

### CI test, Docker image publish, iOS simulator, and GitHub Pages demo pipeline

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI test and release workflows, Weekly audit workflow, Github Actions, Gitlab CI, Docker Hub, GitHub, Github Pages, Gitlab |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI test and release workflows | push, pull request, or release published |
| orario | Weekly audit workflow | Monday 04:23 UTC cron |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | GHCR Docker images published |
| state change | Github Pages | live browser demo deployed |
| state change | Gitlab | mirror synced and GitLab CI triggered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI test and release workflows | git push, pull request, or v* release tag | attiva | .github/workflows/test.yml:16 | pull_request: |
| 2 | CI test and release workflows | Github Actions | frontend, API, MCP, catalogue, routines, Android, iOS, and image jobs | chiama | .github/workflows/test.yml:137 | frontend: |
| 3 | Weekly audit workflow | Github Actions | Monday dependency audit and timezone/clock robustness matrix | chiama | .github/workflows/audit.yml:16 | 23 4 * * 1 |
| 4 | Docker Hub | CI test and release workflows | Node and nginx base container images | legge | api/Dockerfile:14 | FROM node:26-alpine |
| 5 | CI test and release workflows | GitHub | multi-arch opengym-{api,web,mcp} OCI images pushed to GHCR | scrive | .github/workflows/docker-publish.yml:97 | ghcr.io/ |
| 6 | CI test and release workflows | Github Pages | static VITE_DEMO=1 frontend and 180 px media artifact | scrive | .github/workflows/pages.yml:64 | actions/deploy-pages |
| 7 | CI test and release workflows | Gitlab | fast-forward repository mirror push of main and tags | scrive | .github/workflows/mirror.yml:14 | GITLAB_MIRROR_TOKEN |
| 8 | Gitlab | Gitlab CI | mirrored branch/tag triggers secondary build and scan pipeline | attiva | .gitlab-ci.yml:38 | stages: |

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
| npm-package | api | api/package.json |
| npm-package | frontend | frontend/package.json |
| npm-package | mcp | mcp/package.json |
| npm-package | watch-zepp | watch-zepp/package.json |
| gradle-project | frontend/android | frontend/android/build.gradle |
| gradle-project | frontend/android/app | frontend/android/app/build.gradle |
| gradle-project | frontend/android/wear | frontend/android/wear/build.gradle |
| xcode-target | frontend/ios/App | frontend/ios/App/App.xcodeproj/project.pbxproj |
| swift-package | frontend/ios/App/CueAudioCore | frontend/ios/App/CueAudioCore/Package.swift |
| swift-package | frontend/ios/App/GymReminderCore | frontend/ios/App/GymReminderCore/Package.swift |
| swift-package | frontend/ios/App/WatchCore | frontend/ios/App/WatchCore/Package.swift |
| helm-chart | helm | helm/Chart.yaml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | service | . | npm | package.json | package-lock.json | javascript, python, shell, dockerfile, yaml, nix | `[{"tool": "node", "version": "26", "declared_in": ".github/workflows/test.yml:31"}, {"tool": "node", "version": "22-alpine", "declared_in": "scripts/routines/service/Dockerfile:4"}, {"tool": "python", "version": "3.13-alpine", "declared_in": ".gitlab-ci.yml:948"}]` | nodejs, js-yaml, docker, docker-compose, nginx, kubernetes, nix, github-actions, gitlab-ci, telegram, github, libwebp | `{"command": "node scripts/routines/service/server.mjs", "declared_in": "scripts/routines/service/Dockerfile:16", "port": 8080}` | `{"command": "node --test scripts/routines/routines.test.mjs", "declared_in": ".github/workflows/test.yml:359", "runner": "node:test", "source": "ci"}` | yes | Repository root holding the exercise catalogue, its build scripts and the community routines submission service (scripts/routines/service/server.mjs) with Telegram moderation. |  |
| gym-api | service | api | npm | api/package.json | api/package-lock.json | javascript, yaml, dockerfile | `[{"tool": "node", "version": "26-alpine", "declared_in": "api/Dockerfile:14"}]` | nodejs, node-http, simplewebauthn, webauthn, web-push, undici, claude-agent-sdk, openai-codex, bubblewrap, openapi, oidc, oauth2, strava, anthropic, openai, gemini, openrouter, minimax, ollama, docker | `{"command": "npm start", "declared_in": "api/package.json:9", "port": 3000}` | `{"command": "npm test", "declared_in": "api/package.json:10", "runner": "node:test", "source": "project"}` | yes | Zero-framework Node.js HTTP API of openGym with JSON-file storage, WebAuthn passkeys, optional password and OIDC sign-in, Web Push, AI Coach, integrations, community library and trainers. |  |
| opengym-frontend | web | frontend | npm | frontend/package.json | frontend/package-lock.json | javascript, jsx, html, css, python, shell | `[{"tool": "node", "version": "26-alpine", "declared_in": "web/Dockerfile:10"}]` | react, react-dom, react-router-dom, zustand, vite, vitest, happy-dom, linkedom, fast-check, capacitor, leaflet, jsqr, lean-qr, pwa, service-worker, webauthn, webdav, openstreetmap, youtube, hevy, umami, nginx | `{"command": "npm run dev", "declared_in": "frontend/package.json:7", "port": null}` | `{"command": "npm test", "declared_in": "frontend/package.json:11", "runner": "vitest", "source": "project"}` | yes | React 19 and Vite progressive web app of openGym, also bundled into the Capacitor Android and iOS shells. | `{"command": "npm run build", "declared_in": "frontend/package.json:8"}` |
| opengym-mcp | service | mcp | npm | mcp/package.json | mcp/package-lock.json | javascript, dockerfile | `[{"tool": "node", "version": "22.23.4-alpine", "declared_in": "mcp/Dockerfile:10"}]` | nodejs, mcp-sdk, zod, vitest, docker | `{"command": "npm start", "declared_in": "mcp/package.json:13", "port": null}` | `{"command": "npm test", "declared_in": "mcp/package.json:14", "runner": "vitest", "source": "project"}` | yes | Model Context Protocol server of openGym, over stdio or Streamable HTTP, exposing training history reads and workout and routine writes. |  |
| opengym-zepp | desktop | watch-zepp | npm | watch-zepp/package.json | watch-zepp/package-lock.json | javascript, gettext |  | nodejs, zepp-os, zeus-cli, zml |  | `{"command": "npm test", "declared_in": "watch-zepp/package.json:10", "runner": "node:test", "source": "project"}` | yes | Zepp OS (Amazfit) watch app with widget, settings page and Side Service that relays workout snapshots and set logs. | `{"command": "npm run build", "declared_in": "watch-zepp/package.json:9"}` |
| : | workspace | frontend/android | gradle | frontend/android/build.gradle |  | groovy, shell, batchfile | `[{"tool": "gradle", "version": "8.14.3", "declared_in": "frontend/android/gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "21", "declared_in": ".github/workflows/test.yml:515"}, {"tool": "kotlin", "version": "2.2.20", "declared_in": "frontend/android/build.gradle:4"}]` | gradle, android-gradle-plugin, kotlin |  |  | no | Root Gradle project of the Android build that includes the :app and :wear subprojects. |  |
| :app | android | frontend/android/app | gradle | frontend/android/app/build.gradle |  | java, xml, groovy | `[{"tool": "java", "version": "21", "declared_in": "frontend/android/app/capacitor.build.gradle:5"}]` | android, capacitor, health-connect, google-play-asset-delivery, google-play-services-wearable, garmin-connect-iq-mobile-sdk, mlkit-barcode-scanning, junit, espresso |  | `{"command": "./gradlew --no-daemon testSideloadDebugUnitTest", "declared_in": ".github/workflows/test.yml:530", "runner": "junit", "source": "ci"}` | yes | Capacitor Android shell of openGym with native plugins for Health Connect, widgets, Wear OS and Garmin bridging, in several build flavors. |  |
| :wear | android | frontend/android/wear | gradle | frontend/android/wear/build.gradle |  | kotlin, xml, groovy | `[{"tool": "java", "version": "17", "declared_in": "frontend/android/wear/build.gradle:47"}, {"tool": "kotlin", "version": "2.2.20", "declared_in": "frontend/android/build.gradle:4"}]` | wear-os, kotlin, compose-for-wear-os, wear-tiles, wear-complications, health-services, google-play-services-wearable, kotlinx-coroutines, kotlinx-serialization, junit |  | `{"command": "./gradlew --no-daemon :wear:testDebugUnitTest", "declared_in": ".github/workflows/test.yml:530", "runner": "junit", "source": "ci"}` | yes | Wear OS companion watch app in Kotlin and Compose for Wear OS, with workout logging, tiles and complications. |  |
| App | ios | frontend/ios/App | xcode | frontend/ios/App/App.xcodeproj/project.pbxproj |  | swift, ruby, xml | `[{"tool": "swift", "version": "5.0", "declared_in": "frontend/ios/App/App.xcodeproj/project.pbxproj:623"}]` | ios, watchos, swift, swiftui, uikit, widgetkit, activitykit, healthkit, watchconnectivity, appintents, corelocation, corenfc, capacitor, cocoapods, xcuitest |  | `{"command": "xcodebuild test -workspace App.xcworkspace -scheme AppUITests", "declared_in": ".github/workflows/ios.yml:423", "runner": "xcuitest", "source": "ci"}` | yes | Capacitor iOS shell of openGym with Swift native plugins, the Apple Watch app and WidgetKit extensions. |  |
| CueAudioCore | library | frontend/ios/App/CueAudioCore | swiftpm | frontend/ios/App/CueAudioCore/Package.swift |  | swift | `[{"tool": "swift", "version": "5.9", "declared_in": "frontend/ios/App/CueAudioCore/Package.swift:1"}]` | swift, swiftpm, xctest |  | `{"command": "swift test", "declared_in": ".github/workflows/ios.yml:119", "runner": "swift test", "source": "ci"}` | no | Swift package with the audio cue logic used by the iOS app. |  |
| GymReminderCore | library | frontend/ios/App/GymReminderCore | swiftpm | frontend/ios/App/GymReminderCore/Package.swift |  | swift | `[{"tool": "swift", "version": "5.9", "declared_in": "frontend/ios/App/GymReminderCore/Package.swift:1"}]` | swift, swiftpm, xctest |  | `{"command": "swift test", "declared_in": ".github/workflows/ios.yml:115", "runner": "swift test", "source": "ci"}` | no | Swift package with the gym arrival reminder logic used by the iOS app. |  |
| WatchCore | library | frontend/ios/App/WatchCore | swiftpm | frontend/ios/App/WatchCore/Package.swift |  | swift | `[{"tool": "swift", "version": "5.9", "declared_in": "frontend/ios/App/WatchCore/Package.swift:1"}]` | swift, swiftpm, watchos, xctest |  | `{"command": "swift test", "declared_in": ".github/workflows/ios.yml:109", "runner": "swift test", "source": "ci"}` | no | Swift package with the shared workout session and codec logic of the Apple Watch app. |  |
| opengym | config | helm | helm | helm/Chart.yaml |  | yaml |  | helm, kubernetes |  |  | no | Helm chart that deploys the openGym API and web container images to Kubernetes. |  |
|  | desktop | frontend/garmin | connect-iq |  |  | monkey-c, javascript, python, shell, xml |  | garmin-connect-iq, monkey-c |  | `{"command": "node garmin/check.mjs", "declared_in": ".github/workflows/test.yml:187", "runner": "node", "source": "ci"}` | yes | Garmin Connect IQ watch app in Monkey C that receives workout snapshots and logs sets through Garmin Connect Mobile. |  |
|  | service | cloudflare | wrangler |  |  | javascript, shell, jsonc |  | cloudflare-workers, wrangler, node:test |  | `{"command": "node --test cloudflare/worker.test.mjs", "declared_in": "cloudflare/worker.test.mjs:1", "runner": "node:test", "source": "convention"}` | yes | Cloudflare Worker that serves a static fallback of opengym.ch during outages and toggles its failover route on a cron health check. | `{"command": "bash cloudflare/build.sh", "declared_in": "cloudflare/wrangler.jsonc:2"}` |
|  | web | website |  |  |  | html, css, javascript, shell |  | html, css, javascript, umami |  |  | yes | Static marketing and documentation website of opengym.ch, with the community routines pages that submit to the routines service. |  |

## 7. Edges between modules

| kind | from | to | at | note |
| --- | --- | --- | --- | --- |
| http-api-and-shared-source | opengym-frontend | gym-api | frontend/vite.config.js:118 | calls /api/* over HTTP and directly imports ../../../api/coach/core/* |
| http-api-and-shared-filesystem | opengym-mcp | gym-api | mcp/src/api-client.js:47 | calls /api/token/* and /api/data, reads DATA_DIR/state-<uid>.json, and imports api/coach/core/streak.js |
| shared-source | opengym-mcp | opengym-frontend | mcp/Dockerfile:35 | imports training helpers from frontend/src/lib/* |
| http-api | opengym-zepp | gym-api | watch-zepp/lib/relay-client.js:13 | Side Service posts watch events to /api/watch/box and redeems pairing codes at /api/watch/redeem |
| capacitor-webview-host | :app | opengym-frontend | frontend/capacitor.config.json:4 | bundles frontend/dist and exposes native plugins to WebView |
| http-api | :app | gym-api | frontend/android/app/src/main/java/ch/duartesantos/opengym/GymReminder.java:480 | native background gym reminder queries GET /api/nudge-check |
| wearable-data-layer | :wear | :app | frontend/android/wear/src/main/java/ch/duartesantos/opengym/wear/PhoneLink.kt:103 | Wear OS watch exchanges workout snapshots and set events with Android phone app |
| capacitor-webview-host | App | opengym-frontend | frontend/ios/App/App/MainViewController.swift:11 | bundles frontend/dist in WKWebView and registers Swift plugins |
| http-api | App | gym-api | frontend/ios/App/App/GymReminderPlugin.swift:255 | native background gym reminder and nudge check query GET /api/nudge-check |
| swift-source-inclusion | App | CueAudioCore | frontend/ios/App/CueAudioCore/Package.swift:3 | CueAudioLedger.swift compiled into App target |
| swift-source-inclusion | App | GymReminderCore | frontend/ios/App/GymReminderCore/Package.swift:3 | GymReminderRules.swift compiled into App target |
| swift-source-inclusion | App | WatchCore | frontend/ios/App/WatchCore/Package.swift:4 | WatchCore compiled into Apple Watch and iPhone targets via ios/ci/add-watch-app.rb |
| connect-iq-bridge | frontend/garmin | :app | frontend/android/app/src/ciq/java/ch/duartesantos/opengym/GarminLink.java:60 | Connect IQ snapshots and set logs bridged via Garmin Connect Mobile |
| connect-iq-bridge | frontend/garmin | App | frontend/ios/App/App/GarminLink.swift:21 | Connect IQ snapshots and set logs bridged via Garmin Connect Mobile |
| http-api | website | . | website/routines/submit.js:20 | routines browser and submit scripts call /routines/api/* served by scripts/routines/service/server.mjs |
| static-failover | cloudflare | website | cloudflare/build.sh:9 | bundles website/, demo/, and routines/ as static failover assets |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
| Nginx | gateway | web/Dockerfile:29, web/nginx.conf.template:16 | nginx | web/nginx.conf.template |  |
| Anthropic | servizio o API | api/coach/core/providers.js:16, api/package.json:18 | anthropic | api/coach/core/adapters/anthropic.js, api/coach/adapters/claude.js |  |
| Openai | servizio o API | api/coach/core/providers.js:26, api/coach/chatgpt-plan.js:22, api/Dockerfile:88 | openai | api/coach/core/adapters/openai.js, api/coach/adapters/codex.js, api/coach/adapters/chatgpt.js |  |
| Gemini AI | servizio o API | api/coach/core/providers.js:36 | geminiai | api/coach/core/adapters/gemini.js |  |
| OpenRouter | servizio o API | api/coach/core/providers.js:59, api/coach/core/openrouter-oauth.js:8 | openrouter | api/coach/core/adapters/openrouter.js, api/coach/core/openrouter-oauth.js |  |
| MiniMax | servizio o API | api/coach/core/providers.js:48 |  | api/coach/core/adapters/minimax.js | https://api.minimax.io/v1 |
| Ollama | servizio o API | api/coach/core/local-discovery.js:6, api/coach/warmup.js:29 | ollama | api/coach/core/adapters/compatible.js, api/coach/core/local-discovery.js, api/coach/warmup.js |  |
| OpenID Connect provider | autenticazione | api/oidc/config.js:13, api/oidc/provider.js:46 |  | api/oidc/provider.js, api/oidc/routes.js |  |
| Web Push service | servizio o API | api/package.json:15, api/server.js:13 |  | api/server.js:372, frontend/public/sw.js:205 |  |
| Strava | servizio o API | api/integrations/providers/strava.js:21 |  | api/integrations/providers/strava.js | https://www.strava.com/api/v3/activities |
| Outbound webhook receiver | servizio o API | api/integrations/providers/webhook.js:143 |  | api/integrations/providers/webhook.js |  |
| Hevy | servizio o API | frontend/src/lib/import-hevy.js:17 |  | frontend/src/lib/import-hevy.js | https://api.hevyapp.com |
| WebDAV server | servizio o API | frontend/src/lib/webdav.js:37 |  | frontend/src/lib/webdav-run.js |  |
| OpenStreetMap | servizio o API | frontend/src/lib/gym-places.js:25, frontend/src/lib/gym-places.js:29 |  | frontend/src/lib/gym-places.js, frontend/src/components/GymMap.jsx | https://nominatim.openstreetmap.org/search |
| Photon geocoder | servizio o API | frontend/src/lib/gym-places.js:26 |  | frontend/src/lib/gym-places.js | https://photon.komoot.io |
| Youtube | servizio o API | frontend/src/components/YouTubeVideo.jsx:24, web/Dockerfile:121 | youtube | frontend/src/components/YouTubeVideo.jsx | https://www.youtube-nocookie.com/embed/ |
| openNutrition | servizio o API | api/sources/nutrition.js:63, api/sources/nutrition.js:83, frontend/src/lib/sister-nutrition.js:168, frontend/src/lib/sister-nutrition.js:193 |  | api/sources/nutrition.js, frontend/src/lib/sister-nutrition.js |  |
| Health Connect | servizio o API | frontend/android/app/build.gradle:116 |  | frontend/android/app/src/main/java/ch/duartesantos/opengym/HealthConnectPlugin.java |  |
| Apple Health | servizio o API | frontend/ios/App/App/AppleHealthPlugin.swift:46 |  | frontend/ios/App/App/AppleHealthPlugin.swift |  |
| Garmin Connect Mobile | servizio o API | frontend/android/app/build.gradle:129, frontend/ios/ci/add-garmin.rb:1 |  | frontend/android/app/src/ciq/java/ch/duartesantos/opengym/GarminLink.java, frontend/ios/App/App/GarminLink.swift |  |
| Umami | servizio o API | frontend/vite.config.js:42, website/about.html:33 |  | frontend/vite.config.js, website/about.html |  |
| Telegram | servizio o API | scripts/routines/service/server.mjs:185 | telegram | scripts/routines/service/server.mjs | https://api.telegram.org |
| GitHub | servizio o API | frontend/src/lib/update.js:17, website/site.js:6, scripts/routines/service/server.mjs:206, docker-compose.yml:7 | github | frontend/src/lib/update.js, website/site.js, scripts/routines/service/server.mjs | https://api.github.com |
| Discord | servizio o API | website/site.js:12 | discord | website/site.js | https://discord.com/api/v10 |
| Cloudflare | servizio o API | cloudflare/worker.js:84 | cloudflare | cloudflare/worker.js | https://api.cloudflare.com/client/v4 |
| Cloudflare Workers | servizio o API | cloudflare/wrangler.jsonc:6 | cloudflare.workers | cloudflare/worker.js |  |
| Github Actions | servizio o API | .github/workflows/test.yml:13 | github.actions | .github/workflows/test.yml, .github/workflows/ios.yml, .github/workflows/docker-publish.yml, .github/workflows/pages.yml, .github/workflows/audit.yml |  |
| Github Pages | servizio o API | .github/workflows/pages.yml:64 | github.pages | .github/workflows/pages.yml |  |
| Gitlab | servizio o API | .github/workflows/mirror.yml:14 | gitlab | .github/workflows/mirror.yml |  |
| Gitlab CI | servizio o API | .gitlab-ci.yml:38 | gitlab.ci | .gitlab-ci.yml |  |
| Docker Hub | altro | api/Dockerfile:14, web/Dockerfile:29, mcp/Dockerfile:10 | docker-hub | api/Dockerfile, web/Dockerfile, mcp/Dockerfile |  |

## 9. Entry points

### route

| module | method | path | at | literal | handler | auth |
| --- | --- | --- | --- | --- | --- | --- |
| gym-api | POST | /api/login/password | api/server.js:1612 |  |  |  |
| gym-api | POST | /api/register/password | api/server.js:1657 |  |  |  |
| gym-api | GET | /api/account/password | api/server.js:1719 |  |  |  |
| gym-api | POST | /api/account/password | api/server.js:1732 |  |  |  |
| gym-api | DELETE | /api/account/password | api/server.js:1764 |  |  |  |
| gym-api | POST | /api/account/email | api/server.js:1791 |  |  |  |
| gym-api | DELETE | /api/account/email | api/server.js:1824 |  |  |  |
| gym-api | POST | /api/admin/user/password-reset | api/server.js:1836 |  |  |  |
| gym-api | POST | /api/login/password-reset | api/server.js:1855 |  |  |  |
| gym-api | GET | /api/account/passkeys | api/server.js:1990 |  |  |  |
| gym-api | POST | /api/account/passkeys/options | api/server.js:2001 |  |  |  |
| gym-api | POST | /api/account/passkeys/verify | api/server.js:2016 |  |  |  |
| gym-api | POST | /api/account/passkeys/rename | api/server.js:2038 |  |  |  |
| gym-api | DELETE | /api/account/passkeys | api/server.js:2055 |  |  |  |
| gym-api | POST | /api/account/device-link | api/server.js:2077 |  |  |  |
| gym-api | POST | /api/device-link/options | api/server.js:2100 |  |  |  |
| gym-api | POST | /api/device-link/verify | api/server.js:2125 |  |  |  |
| gym-api | PUT | /api/media/{hash} | api/server.js:2271 |  |  |  |
| gym-api | GET | /api/media/{hash} | api/server.js:2280 |  |  |  |
| gym-api | POST | /api/media/missing | api/server.js:2291 |  |  |  |
| gym-api | POST | /api/media/sweep | api/server.js:2304 |  |  |  |
| gym-api | GET | /.well-known/oauth-authorization-server | api/server.js:2454 |  |  |  |
| gym-api | GET | /.well-known/openid-configuration | api/server.js:2457 |  |  |  |
| gym-api | GET | /.well-known/oauth-protected-resource | api/server.js:2458 |  |  |  |
| gym-api | GET | /.well-known/oauth-protected-resource/mcp | api/server.js:2459 |  |  |  |
| gym-api | POST | /api/oauth/register | api/server.js:2460 |  |  |  |
| gym-api | GET | /api/oauth/authorize | api/server.js:2468 |  |  |  |
| gym-api | GET | /api/oauth/request | api/server.js:2483 |  |  |  |
| gym-api | POST | /api/oauth/approve | api/server.js:2490 |  |  |  |
| gym-api | POST | /api/oauth/deny | api/server.js:2509 |  |  |  |
| gym-api | POST | /api/oauth/token | api/server.js:2517 |  |  |  |
| gym-api | POST | /api/oauth/revoke | api/server.js:2530 |  |  |  |
| gym-api | GET | /api/health | api/server.js:2546 |  |  |  |
| gym-api | GET | /api/config | api/server.js:2555 |  |  |  |
| gym-api | GET | /api/me | api/server.js:2610 |  |  |  |
| gym-api | POST | /api/register/options | api/server.js:2618 |  |  |  |
| gym-api | POST | /api/register/verify | api/server.js:2640 |  |  |  |
| gym-api | POST | /api/login/options | api/server.js:2696 |  |  |  |
| gym-api | POST | /api/login/verify | api/server.js:2704 |  |  |  |
| gym-api | POST | /api/logout | api/server.js:2761 |  |  |  |
| gym-api | POST | /api/logout/all | api/server.js:2773 |  |  |  |
| gym-api | POST | /api/account/delete | api/server.js:2804 |  |  |  |
| gym-api | POST | /api/pair/create | api/server.js:2837 |  |  |  |
| gym-api | POST | /api/pair/redeem | api/server.js:2857 |  |  |  |
| gym-api | POST | /api/watch/pair | api/server.js:2880 |  |  |  |
| gym-api | POST | /api/watch/redeem | api/server.js:2887 |  |  |  |
| gym-api | GET | /api/watch/links | api/server.js:2902 |  |  |  |
| gym-api | POST | /api/watch/unlink | api/server.js:2907 |  |  |  |
| gym-api | PUT | /api/watch/snapshot | api/server.js:2919 |  |  |  |
| gym-api | GET | /api/watch/events | api/server.js:2929 |  |  |  |
| gym-api | POST | /api/watch/ack | api/server.js:2936 |  |  |  |
| gym-api | GET | /api/watch/box | api/server.js:2945 |  |  |  |
| gym-api | POST | /api/watch/box | api/server.js:2951 |  |  |  |
| gym-api | GET | /api/tokens | api/server.js:2966 |  |  |  |
| gym-api | POST | /api/tokens | api/server.js:2971 |  |  |  |
| gym-api | POST | /api/tokens/revoke | api/server.js:2983 |  |  |  |
| gym-api | GET | /api/calendar | api/server.js:3001 |  |  |  |
| gym-api | POST | /api/calendar | api/server.js:3008 |  |  |  |
| gym-api | POST | /api/calendar/revoke | api/server.js:3032 |  |  |  |
| gym-api | GET | /api/calendar/{token}.ics | api/server.js:3045 |  |  |  |
| gym-api | GET | /api/token/me | api/server.js:3063 |  |  |  |
| gym-api | GET | /api/token/data | api/server.js:3069 |  |  |  |
| gym-api | GET | /api/token/data/rev | api/server.js:3076 |  |  |  |
| gym-api | PUT | /api/token/data | api/server.js:3084 |  |  |  |
| gym-api | GET | /api/data | api/server.js:3133 |  |  |  |
| gym-api | GET | /api/data/rev | api/server.js:3147 |  |  |  |
| gym-api | GET | /api/nudge-check | api/server.js:3162 |  |  |  |
| gym-api | PUT | /api/data | api/server.js:3177 |  |  |  |
| gym-api | GET | /api/push/public-key | api/server.js:3228 |  |  |  |
| gym-api | POST | /api/push/subscribe | api/server.js:3230 |  |  |  |
| gym-api | GET | /api/push/status | api/server.js:3284 |  |  |  |
| gym-api | POST | /api/push/unsubscribe | api/server.js:3292 |  |  |  |
| gym-api | POST | /api/push/test | api/server.js:3301 |  |  |  |
| gym-api | POST | /api/push/rest-timer | api/server.js:3309 |  |  |  |
| gym-api | POST | /api/push/rest-timer/cancel | api/server.js:3325 |  |  |  |
| gym-api | POST | /api/activity | api/server.js:3336 |  |  |  |
| gym-api | GET | /api/admin/users | api/server.js:3362 |  |  |  |
| gym-api | GET | /api/admin/user | api/server.js:3391 |  |  |  |
| gym-api | POST | /api/admin/user/recovery | api/server.js:3445 |  |  |  |
| gym-api | POST | /api/admin/user/disable | api/server.js:3458 |  |  |  |
| gym-api | POST | /api/admin/user/delete | api/server.js:3479 |  |  |  |
| gym-api | POST | /api/admin/user/role | api/server.js:3498 |  |  |  |
| gym-api | POST | /api/admin/owner | api/server.js:3514 |  |  |  |
| gym-api | GET | /api/admin/invites | api/server.js:3528 |  |  |  |
| gym-api | POST | /api/admin/invites/new | api/server.js:3537 |  |  |  |
| gym-api | POST | /api/admin/invites/revoke | api/server.js:3553 |  |  |  |
| gym-api | GET | /api/admin/audit | api/server.js:3570 |  |  |  |
| gym-api | POST | /api/admin/audit/clear | api/server.js:3594 |  |  |  |
| gym-api | GET | /api/coach/disclosure | api/coach/routes.js:57 |  |  |  |
| gym-api | GET | /api/coach/status | api/coach/routes.js:72 |  |  |  |
| gym-api | POST | /api/coach/plan | api/coach/routes.js:79 |  |  |  |
| gym-api | POST | /api/coach/review | api/coach/routes.js:96 |  |  |  |
| gym-api | POST | /api/coach/debrief | api/coach/routes.js:111 |  |  |  |
| gym-api | POST | /api/coach/ask | api/coach/routes.js:122 |  |  |  |
| gym-api | POST | /api/coach/adapt | api/coach/routes.js:143 |  |  |  |
| gym-api | GET | /api/coach/cohort | api/coach/routes.js:166 |  |  |  |
| gym-api | POST | /api/coach/cohort/share | api/coach/routes.js:171 |  |  |  |
| gym-api | POST | /api/coach/pending/resolve | api/coach/routes.js:177 |  |  |  |
| gym-api | POST | /api/coach/forget | api/coach/routes.js:189 |  |  |  |
| gym-api | GET | /api/admin/coach | api/coach/routes.js:198 |  |  |  |
| gym-api | POST | /api/admin/coach/config | api/coach/routes.js:271 |  |  |  |
| gym-api | POST | /api/admin/coach/test | api/coach/routes.js:346 |  |  |  |
| gym-api | POST | /api/admin/coach/models | api/coach/routes.js:354 |  |  |  |
| gym-api | POST | /api/admin/coach/discover | api/coach/routes.js:367 |  |  |  |
| gym-api | POST | /api/admin/coach/connect | api/coach/routes.js:381 |  |  |  |
| gym-api | POST | /api/admin/coach/chatgpt/start | api/coach/routes.js:408 |  |  |  |
| gym-api | POST | /api/admin/coach/chatgpt/finish | api/coach/routes.js:420 |  |  |  |
| gym-api | POST | /api/admin/coach/disconnect | api/coach/routes.js:444 |  |  |  |
| gym-api | GET | /api/coach/account | api/coach/routes.js:466 |  |  |  |
| gym-api | GET | /api/integrations | api/integrations/routes.js:27 |  |  |  |
| gym-api | POST | /api/integrations/connect | api/integrations/routes.js:31 |  |  |  |
| gym-api | POST | /api/integrations/update | api/integrations/routes.js:39 |  |  |  |
| gym-api | POST | /api/integrations/disconnect | api/integrations/routes.js:44 |  |  |  |
| gym-api | POST | /api/integrations/test | api/integrations/routes.js:51 |  |  |  |
| gym-api | POST | /api/integrations/retry | api/integrations/routes.js:56 |  |  |  |
| gym-api | GET | /api/integrations/oauth/start | api/integrations/routes.js:61 |  |  |  |
| gym-api | GET | /api/integrations/oauth/callback | api/integrations/routes.js:77 |  |  |  |
| gym-api | GET | /api/integrations/log | api/integrations/routes.js:90 |  |  |  |
| gym-api | GET | /api/shared | api/library/routes.js:127 |  |  |  |
| gym-api | GET | /api/shared/{id} | api/library/routes.js:157 |  |  |  |
| gym-api | POST | /api/shared | api/library/routes.js:162 |  |  |  |
| gym-api | PATCH | /api/shared/{id} | api/library/routes.js:196 |  |  |  |
| gym-api | DELETE | /api/shared/{id} | api/library/routes.js:226 |  |  |  |
| gym-api | POST | /api/shared/{id}/import | api/library/routes.js:237 |  |  |  |
| gym-api | GET | /api/shared/media/{hash} | api/library/routes.js:264 |  |  |  |
| gym-api | POST | /api/shared/{id}/report | api/library/routes.js:274 |  |  |  |
| gym-api | GET | /api/admin/shared | api/library/moderation.js:64 |  |  |  |
| gym-api | POST | /api/admin/shared/{id} | api/library/moderation.js:86 |  |  |  |
| gym-api | POST | /api/admin/users/{uid}/sharing | api/library/moderation.js:111 |  |  |  |
| gym-api | GET | /api/oidc/start | api/oidc/routes.js:137 |  |  |  |
| gym-api | GET | /api/oidc/callback | api/oidc/routes.js:185 |  |  |  |
| gym-api | POST | /api/oidc/app/redeem | api/oidc/routes.js:268 |  |  |  |
| gym-api | POST | /api/oidc/link | api/oidc/routes.js:285 |  |  |  |
| gym-api | POST | /api/oidc/unlink | api/oidc/routes.js:301 |  |  |  |
| gym-api | GET | /api/admin/oidc | api/oidc/routes.js:319 |  |  |  |
| gym-api | POST | /api/admin/oidc/check | api/oidc/routes.js:324 |  |  |  |
| gym-api | GET | /api/sharing | api/trainers/routes.js:111 |  |  |  |
| gym-api | POST | /api/sharing/code | api/trainers/routes.js:130 |  |  |  |
| gym-api | POST | /api/sharing/connect | api/trainers/routes.js:148 |  |  |  |
| gym-api | POST | /api/sharing/decline | api/trainers/routes.js:171 |  |  |  |
| gym-api | POST | /api/sharing/update | api/trainers/routes.js:178 |  |  |  |
| gym-api | POST | /api/sharing/disconnect | api/trainers/routes.js:188 |  |  |  |
| gym-api | POST | /api/sharing/leave | api/trainers/routes.js:199 |  |  |  |
| gym-api | GET | /api/sharing/log | api/trainers/routes.js:210 |  |  |  |
| gym-api | GET | /api/sharing/export | api/trainers/routes.js:218 |  |  |  |
| gym-api | GET | /api/trainer | api/trainers/routes.js:226 |  |  |  |
| gym-api | POST | /api/trainer/codes | api/trainers/routes.js:245 |  |  |  |
| gym-api | POST | /api/trainer/codes/revoke | api/trainers/routes.js:255 |  |  |  |
| gym-api | POST | /api/trainer/requests/answer | api/trainers/routes.js:261 |  |  |  |
| gym-api | POST | /api/trainer/disconnect | api/trainers/routes.js:270 |  |  |  |
| gym-api | GET | /api/admin/gyms | api/trainers/routes.js:282 |  |  |  |
| gym-api | POST | /api/admin/gyms/new | api/trainers/routes.js:293 |  |  |  |
| gym-api | POST | /api/admin/gyms/update | api/trainers/routes.js:303 |  |  |  |
| gym-api | POST | /api/admin/gyms/staff | api/trainers/routes.js:314 |  |  |  |
| gym-api | POST | /api/admin/user/trainer | api/trainers/routes.js:332 |  |  |  |
| gym-api | GET | /api/trainer/members | api/trainers/dashboard-routes.js:122 |  |  |  |
| gym-api | GET | /api/trainer/member | api/trainers/dashboard-routes.js:145 |  |  |  |
| gym-api | GET | /api/trainer/member/photo | api/trainers/dashboard-routes.js:182 |  |  |  |
| gym-api | POST | /api/trainer/ops | api/trainers/dashboard-routes.js:197 |  |  |  |
| gym-api | POST | /api/trainer/assign | api/trainers/dashboard-routes.js:223 |  |  |  |
| gym-api | POST | /api/trainer/comment | api/trainers/dashboard-routes.js:275 |  |  |  |
| gym-api | POST | /api/trainer/leave-gym | api/trainers/dashboard-routes.js:293 |  |  |  |
| gym-api | GET | /api/gym | api/trainers/dashboard-routes.js:306 |  |  |  |
| gym-api | POST | /api/gym/code | api/trainers/dashboard-routes.js:334 |  |  |  |
| gym-api | POST | /api/gym/staff | api/trainers/dashboard-routes.js:344 |  |  |  |
| gym-api | GET | /api/sharing/inbox | api/trainers/dashboard-routes.js:366 |  |  |  |
| gym-api | POST | /api/sharing/inbox/seen | api/trainers/dashboard-routes.js:383 |  |  |  |
| gym-api | POST | /api/sharing/inbox/answer | api/trainers/dashboard-routes.js:390 |  |  |  |
| gym-api | POST | /api/sharing/undo | api/trainers/dashboard-routes.js:436 |  |  |  |
| gym-api | GET | /api/sharing/preview | api/trainers/dashboard-routes.js:458 |  |  |  |
| opengym-mcp | GET | /mcp/health | mcp/src/http.js:111 | '/health' | mcp/src/http.js::createMcpHandler |  |
| opengym-mcp | POST | /mcp | mcp/src/http.js:112 | p !== path | mcp/src/http.js::createMcpHandler | scoped bearer ogt_ token |
| . | GET | /routines/api/health | scripts/routines/service/server.mjs:511 | 'health' | scripts/routines/service/server.mjs::createApp |  |
| . | GET | /routines/api/stats | scripts/routines/service/server.mjs:512 | 'stats' | scripts/routines/service/server.mjs::createApp |  |
| . | POST | /routines/api/copy | scripts/routines/service/server.mjs:514 | 'copy' | scripts/routines/service/server.mjs::createApp |  |
| . | POST | /routines/api/preview | scripts/routines/service/server.mjs:515 | 'preview' | scripts/routines/service/server.mjs::createApp |  |
| . | POST | /routines/api/submit | scripts/routines/service/server.mjs:516 | 'submit' | scripts/routines/service/server.mjs::createApp |  |

### page

| module | route | template | at |
| --- | --- | --- | --- |
| opengym-frontend | / (unauthenticated) | frontend/src/views/Login.jsx | frontend/src/App.jsx:397 |
| opengym-frontend | / (mobile onboarding) | frontend/src/views/MobileOnboarding.jsx | frontend/src/App.jsx:397 |
| opengym-frontend | / (mobile permissions) | frontend/src/views/PermissionSteps.jsx | frontend/src/App.jsx:397 |
| opengym-frontend | /home | frontend/src/views/Home.jsx | frontend/src/App.jsx:399 |
| opengym-frontend | /checkin | frontend/src/views/CheckIn.jsx | frontend/src/App.jsx:402 |
| opengym-frontend | /plan | frontend/src/views/Plan.jsx | frontend/src/App.jsx:403 |
| opengym-frontend | /plan/r/:id | frontend/src/views/RoutineEdit.jsx | frontend/src/App.jsx:404 |
| opengym-frontend | /plan/programmes | frontend/src/views/Programmes.jsx | frontend/src/App.jsx:405 |
| opengym-frontend | /plan/prog/:id | frontend/src/views/Programmes.jsx | frontend/src/App.jsx:406 |
| opengym-frontend | /workout | frontend/src/views/Workout.jsx | frontend/src/App.jsx:407 |
| opengym-frontend | /stats | frontend/src/views/Stats.jsx | frontend/src/App.jsx:408 |
| opengym-frontend | /history | frontend/src/views/History.jsx | frontend/src/App.jsx:409 |
| opengym-frontend | /library | frontend/src/views/Library.jsx | frontend/src/App.jsx:410 |
| opengym-frontend | /muscles | frontend/src/views/Muscles.jsx | frontend/src/App.jsx:411 |
| opengym-frontend | /community | frontend/src/views/Community.jsx | frontend/src/App.jsx:412 |
| opengym-frontend | /structural-balance | frontend/src/views/StructuralBalance.jsx | frontend/src/App.jsx:413 |
| opengym-frontend | /tools | frontend/src/views/Tools.jsx | frontend/src/App.jsx:414 |
| opengym-frontend | /journal | frontend/src/views/Journal.jsx | frontend/src/App.jsx:415 |
| opengym-frontend | /progress-photos | frontend/src/views/ProgressPhotos.jsx | frontend/src/App.jsx:416 |
| opengym-frontend | /measurements | frontend/src/views/Measurements.jsx | frontend/src/App.jsx:417 |
| opengym-frontend | /connect/:id | frontend/src/views/Connect.jsx | frontend/src/App.jsx:419 |
| opengym-frontend | /assistants | frontend/src/views/Assistants.jsx | frontend/src/App.jsx:421 |
| opengym-frontend | /settings | frontend/src/views/Settings.jsx | frontend/src/App.jsx:422 |
| opengym-frontend | /settings/:page | frontend/src/views/Settings.jsx | frontend/src/App.jsx:423 |
| opengym-frontend | /coach | frontend/src/views/CoachChat.jsx | frontend/src/App.jsx:427 |
| opengym-frontend | /coach/intake | frontend/src/views/CoachIntake.jsx | frontend/src/App.jsx:428 |
| opengym-frontend | /coach/setup | frontend/src/views/CoachSetup.jsx | frontend/src/App.jsx:430 |
| opengym-frontend | /admin | frontend/src/views/Admin.jsx | frontend/src/App.jsx:433 |
| opengym-frontend | /trainer | frontend/src/views/Trainer.jsx | frontend/src/App.jsx:435 |
| opengym-frontend | /trainer/m/:id | frontend/src/views/Trainer.jsx | frontend/src/App.jsx:436 |
| website |  | website/index.html | website/index.html:1 |
| website |  | website/docs.html | website/docs.html:1 |
| website |  | website/about.html | website/about.html:1 |
| website |  | website/api.html | website/api.html:1 |
| website |  | website/brand.html | website/brand.html:1 |
| website |  | website/privacy.html | website/privacy.html:1 |
| website |  | website/r/index.html | website/r/index.html:1 |
| website |  | website/nfc/index.html | website/nfc/index.html:1 |
| website |  | website/openrouter/index.html | website/openrouter/index.html:1 |
| website |  | website/go/android/index.html | website/go/android/index.html:1 |
| website |  | website/go/ios/index.html | website/go/ios/index.html:1 |
| website |  | website/go/survey/index.html | website/go/survey/index.html:1 |

### mcp_tool

| name | module | at |
| --- | --- | --- |
| list_routines | opengym-mcp | mcp/src/tools.js:127 |
| get_routine | opengym-mcp | mcp/src/tools.js:152 |
| get_week_plan | opengym-mcp | mcp/src/tools.js:210 |
| list_workouts | opengym-mcp | mcp/src/tools.js:278 |
| get_workout | opengym-mcp | mcp/src/tools.js:338 |
| get_bodyweight | opengym-mcp | mcp/src/tools.js:400 |
| estimate_1rm | opengym-mcp | mcp/src/tools.js:436 |
| muscle_balance | opengym-mcp | mcp/src/tools.js:487 |
| preview_session | opengym-mcp | mcp/src/tools.js:579 |
| get_programme | opengym-mcp | mcp/src/tools.js:715 |
| search_exercises | opengym-mcp | mcp/src/tools.js:757 |
| log_workout | opengym-mcp | mcp/src/write-tools.js:127 |
| create_routine | opengym-mcp | mcp/src/routine-tools.js:90 |
| update_routine | opengym-mcp | mcp/src/routine-tools.js:112 |
| delete_routine | opengym-mcp | mcp/src/routine-tools.js:141 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| gym-api | api/server.js | api/server.js:3787 | node server.js (api/package.json:9, api/Dockerfile:66) |
| gym-api | api/recover.js | api/recover.js:33 | CLI break-glass recovery tool over admin.sock |
| opengym-frontend | frontend/src/main.jsx | frontend/src/main.jsx:1 | Vite SPA entry referenced by frontend/index.html |
| opengym-frontend | frontend/public/sw.js | frontend/public/sw.js:90 | PWA Service Worker registered by browser |
| opengym-mcp | mcp/src/index.js | mcp/src/index.js:56 | stdio MCP server (mcp/package.json:13) |
| opengym-mcp | mcp/src/http.js | mcp/src/http.js:165 | HTTP MCP container server (mcp/Dockerfile:45) |
| opengym-mcp | mcp/scripts/pair.mjs | mcp/scripts/pair.mjs:25 | CLI helper redeeming a pairing code for OPENGYM_TOKEN |
| . | scripts/routines/service/server.mjs | scripts/routines/service/server.mjs:533 | Community routines HTTP service and Telegram poller (scripts/routines/service/Dockerfile:16) |
| cloudflare | cloudflare/worker.js | cloudflare/worker.js:14 | Cloudflare Worker fetch and scheduled exports |
| :app | frontend/android/app/src/main/java/ch/duartesantos/opengym/MainActivity.java::MainActivity | frontend/android/app/src/main/java/ch/duartesantos/opengym/MainActivity.java:15 | Android Capacitor BridgeActivity |
| :wear | frontend/android/wear/src/main/java/ch/duartesantos/opengym/wear/MainActivity.kt::MainActivity | frontend/android/wear/src/main/java/ch/duartesantos/opengym/wear/MainActivity.kt:38 | Wear OS Compose main activity |
| App | frontend/ios/App/App/MainViewController.swift::MainViewController | frontend/ios/App/App/MainViewController.swift:11 | iOS Capacitor bridge view controller |
| App | frontend/ios/App/Watch/OpenGymWatchApp.swift::OpenGymWatchApp | frontend/ios/App/Watch/OpenGymWatchApp.swift:29 | watchOS SwiftUI app entry |
| frontend/garmin | frontend/garmin/source/App.mc::OpenGymApp | frontend/garmin/source/App.mc:106 | Garmin Connect IQ Monkey C watch app entry |
| opengym-zepp | watch-zepp/page/index.js | watch-zepp/page/index.js:124 | Zepp OS watch page |
| opengym-zepp | watch-zepp/app-side/index.js | watch-zepp/app-side/index.js:19 | Zepp OS phone Side Service |

### scheduled

| module | what | at | every | symbol |
| --- | --- | --- | --- | --- |
| gym-api | reminder, nudge, check-in, and wrapped push scheduler | api/server.js:656 | 10 seconds (REMINDER_TICK_MS) |  |
| gym-api | WebAuthn challenge, pairing code, watch code, and rate-limit sweeps | api/server.js:937 | 60 seconds |  |
| gym-api | audit log retention compaction | api/server.js:1158 | 1 hour |  |
| gym-api | unreferenced uploaded media garbage collection | api/server.js:2225 | 1 hour |  |
| gym-api | community library shared media sweep | api/server.js:2326 | 1 hour |  |
| gym-api | trainer offer expiration sweep | api/server.js:2400 | periodic when TRAINERS=on |  |
| gym-api | AI Coach scheduled weekly review cadence | api/coach/cadence.js:24 |  | api/coach/cadence.js::startCadence |
| gym-api | local AI Coach prompt cache warmup | api/coach/warmup.js:69 |  | api/coach/warmup.js::startWarmup |
| gym-api | integrations outbox delivery and retry loop | api/integrations/outbox.js:164 | 5 seconds | api/integrations/outbox.js::createOutbox |
| . | Telegram getUpdates long-poll and known routines reload | scripts/routines/service/server.mjs:537 |  | scripts/routines/service/server.mjs::createApp |
| cloudflare | opengym.ch homelab failover probe | cloudflare/worker.js:44 | * * * * * (every minute) | cloudflare/worker.js::failover |
| opengym-frontend | daily WebDAV backup check | frontend/src/App.jsx:172 |  | frontend/src/lib/use-daily-webdav.js::useDailyWebdav |

### event

| module | what | at | symbol |
| --- | --- | --- | --- |
| opengym-frontend | Service Worker install, activate, fetch, push, notificationclick, pushsubscriptionchange | frontend/public/sw.js:90 |  |
| gym-api | Unix admin.sock local recovery request listener | api/admin-socket.js:52 | api/admin-socket.js::startAdminSocket |
| :app | Android geofence, boot, rest alert, widget action, and workout card BroadcastReceivers | frontend/android/app/src/main/java/ch/duartesantos/opengym/GymReminderReceiver.java:1 |  |

### test

| module | at | runner | note |
| --- | --- | --- | --- |
| opengym-frontend | frontend/src/views/Workout.test.jsx:1 | vitest | representative of 893 frontend/src test files and 5 frontend/scripts tests |
| gym-api | api/test/openapi-routes.test.js:1 | node:test | representative of 131 api/test/*.test.js files |
| opengym-mcp | mcp/test/http.e2e.test.js:1 | vitest | representative of 8 mcp/test/*.test.js files |
| opengym-zepp | watch-zepp/test/relay-client.test.js:1 | node:test | representative of 4 watch-zepp/test/*.test.js files |
| :app | frontend/android/app/src/test/java/ch/duartesantos/opengym/WorkoutCardTest.java:1 | junit | representative of 19 Android :app JVM unit tests |
| :wear | frontend/android/wear/src/test/java/ch/duartesantos/opengym/wear/SyncProtocolTest.kt:1 | junit | representative of 8 Wear OS JVM unit tests |
| WatchCore | frontend/ios/App/WatchCore/Tests/WatchCoreTests/ClipCodecTests.swift:1 | swift test | representative of 20 WatchCore Swift tests |
| CueAudioCore | frontend/ios/App/CueAudioCore/Tests/CueAudioCoreTests/CueAudioLedgerTests.swift:1 | swift test |  |
| GymReminderCore | frontend/ios/App/GymReminderCore/Tests/GymReminderCoreTests/GymReminderRulesTests.swift:1 | swift test |  |
| App | frontend/ios/App/AppUITests/OpenGymUITests.swift:1 | xcuitest |  |
| frontend/garmin | frontend/garmin/source/CoreTest.mc:1 | monkeyc -t |  |
| . | scripts/routines/routines.test.mjs:1 | node:test |  |
| . | scripts/catalogue/i18n-parity.test.mjs:1 | node:test |  |
| cloudflare | cloudflare/worker.test.mjs:1 | node:test |  |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| opengym-frontend | POST | /api/admin/coach/connect | frontend/src/App.jsx:185 | api/coach/routes.js:381 |
| opengym-frontend | POST | /api/admin/coach/config | frontend/src/App.jsx:186 | api/coach/routes.js:271 |
| opengym-frontend | GET | /api/admin/oidc | frontend/src/components/AdminOidc.jsx:19 | api/oidc/routes.js:319 |
| opengym-frontend | POST | /api/admin/oidc/check | frontend/src/components/AdminOidc.jsx:23 | api/oidc/routes.js:324 |
| opengym-frontend | GET | /api/account/passkeys | frontend/src/components/DeleteAccount.jsx:48 | api/server.js:1990 |
| opengym-frontend | POST | /api/oidc/link | frontend/src/components/OidcAccount.jsx:48 | api/oidc/routes.js:285 |
| opengym-frontend | POST | /api/oidc/unlink | frontend/src/components/OidcAccount.jsx:52 | api/oidc/routes.js:301 |
| opengym-frontend | GET | /api/account/passkeys | frontend/src/components/Passkeys.jsx:64 | api/server.js:1990 |
| opengym-frontend | POST | /api/account/passkeys/rename | frontend/src/components/Passkeys.jsx:121 | api/server.js:2038 |
| opengym-frontend | DELETE | /api/account/passkeys | frontend/src/components/Passkeys.jsx:150 | api/server.js:2055 |
| opengym-frontend | POST | /api/account/passkeys/verify | frontend/src/components/Passkeys.jsx:183 | api/server.js:2016 |
| opengym-frontend | POST | /api/account/passkeys/options | frontend/src/components/Passkeys.jsx:202 | api/server.js:2001 |
| opengym-frontend | POST | /api/account/device-link | frontend/src/components/Passkeys.jsx:235 | api/server.js:2077 |
| opengym-frontend | POST | /api/pair/create | frontend/src/components/Passkeys.jsx:272 | api/server.js:2837 |
| opengym-frontend | POST | /api/device-link/options | frontend/src/components/Passkeys.jsx:322 | api/server.js:2100 |
| opengym-frontend | POST | /api/device-link/verify | frontend/src/components/Passkeys.jsx:343 | api/server.js:2125 |
| opengym-frontend | GET | /api/account/password | frontend/src/components/PasswordAuth.jsx:330 | api/server.js:1719 |
| opengym-frontend | POST | /api/account/password | frontend/src/components/PasswordAuth.jsx:365 | api/server.js:1732 |
| opengym-frontend | DELETE | /api/account/password | frontend/src/components/PasswordAuth.jsx:413 | api/server.js:1764 |
| opengym-frontend | POST | /api/account/email | frontend/src/components/PasswordAuth.jsx:459 | api/server.js:1791 |
| opengym-frontend | DELETE | /api/account/email | frontend/src/components/PasswordAuth.jsx:493 | api/server.js:1824 |
| opengym-frontend | GET | /api/media/{hash} | frontend/src/components/TrainerPhotos.jsx:27 | api/server.js:2280 |
| opengym-frontend | GET | /api/tokens | frontend/src/lib/api-tokens.js:15 | api/server.js:2966 |
| opengym-frontend | POST | /api/tokens | frontend/src/lib/api-tokens.js:16 | api/server.js:2971 |
| opengym-frontend | POST | /api/tokens/revoke | frontend/src/lib/api-tokens.js:17 | api/server.js:2983 |
| opengym-frontend | GET | /api/calendar | frontend/src/lib/api-tokens.js:46 | api/server.js:3001 |
| opengym-frontend | POST | /api/calendar | frontend/src/lib/api-tokens.js:47 | api/server.js:3008 |
| opengym-frontend | POST | /api/calendar/revoke | frontend/src/lib/api-tokens.js:48 | api/server.js:3032 |
| opengym-frontend | GET | /api/health | frontend/src/lib/api.js:275 | api/server.js:2546 |
| opengym-frontend | GET | /api/health | frontend/src/lib/api.js:296 | api/server.js:2546 |
| opengym-frontend | POST | /api/pair/redeem | frontend/src/lib/api.js:351 | api/server.js:2857 |
| opengym-frontend | POST | /api/oidc/app/redeem | frontend/src/lib/api.js:372 | api/oidc/routes.js:268 |
| opengym-frontend | GET | /api/config | frontend/src/lib/api.js:382 | api/server.js:2555 |
| opengym-frontend | POST | /api/register/options | frontend/src/lib/api.js:433 | api/server.js:2618 |
| opengym-frontend | POST | /api/register/verify | frontend/src/lib/api.js:435 | api/server.js:2640 |
| opengym-frontend | POST | /api/login/options | frontend/src/lib/api.js:443 | api/server.js:2696 |
| opengym-frontend | POST | /api/login/verify | frontend/src/lib/api.js:448 | api/server.js:2704 |
| opengym-frontend | POST | /api/login/password | frontend/src/lib/api.js:469 | api/server.js:1612 |
| opengym-frontend | POST | /api/register/password | frontend/src/lib/api.js:474 | api/server.js:1657 |
| opengym-frontend | POST | /api/login/password-reset | frontend/src/lib/api.js:477 | api/server.js:1855 |
| opengym-frontend | GET | /api/coach/status | frontend/src/lib/coach-api.js:86 | api/coach/routes.js:72 |
| opengym-frontend | POST | /api/coach/review | frontend/src/lib/coach-api.js:97 | api/coach/routes.js:96 |
| opengym-frontend | POST | /api/coach/plan | frontend/src/lib/coach-api.js:99 | api/coach/routes.js:79 |
| opengym-frontend | POST | /api/coach/plan | frontend/src/lib/coach-api.js:101 | api/coach/routes.js:79 |
| opengym-frontend | POST | /api/coach/debrief | frontend/src/lib/coach-api.js:103 | api/coach/routes.js:111 |
| opengym-frontend | POST | /api/coach/ask | frontend/src/lib/coach-api.js:117 | api/coach/routes.js:122 |
| opengym-frontend | POST | /api/coach/adapt | frontend/src/lib/coach-api.js:128 | api/coach/routes.js:143 |
| opengym-frontend | GET | /api/coach/status | frontend/src/lib/coach-api.js:148 | api/coach/routes.js:72 |
| opengym-frontend | GET | /api/coach/cohort | frontend/src/lib/coach-api.js:177 | api/coach/routes.js:166 |
| opengym-frontend | POST | /api/coach/cohort/share | frontend/src/lib/coach-api.js:178 | api/coach/routes.js:171 |
| opengym-frontend | POST | /api/coach/pending/resolve | frontend/src/lib/coach-api.js:179 | api/coach/routes.js:177 |
| opengym-frontend | POST | /api/coach/forget | frontend/src/lib/coach-api.js:180 | api/coach/routes.js:189 |
| opengym-frontend | GET | /api/coach/disclosure | frontend/src/lib/coach-api.js:181 | api/coach/routes.js:57 |
| opengym-frontend | POST | /api/media/missing | frontend/src/lib/media-sync.js:153 | api/server.js:2291 |
| opengym-frontend | GET | /api/media/{hash} | frontend/src/lib/media-sync.js:199 | api/server.js:2280 |
| opengym-frontend | GET | /api/media/{hash} | frontend/src/lib/media-sync.js:292 | api/server.js:2280 |
| opengym-frontend | POST | /api/push/subscribe | frontend/src/lib/push.js:57 | api/server.js:3230 |
| opengym-frontend | GET | /api/push/public-key | frontend/src/lib/push.js:84 | api/server.js:3228 |
| opengym-frontend | POST | /api/push/unsubscribe | frontend/src/lib/push.js:96 | api/server.js:3292 |
| opengym-frontend | GET | /api/push/public-key | frontend/src/lib/push.js:119 | api/server.js:3228 |
| opengym-frontend | GET | /api/push/status | frontend/src/lib/push.js:134 | api/server.js:3284 |
| opengym-frontend | POST | /api/push/test | frontend/src/lib/push.js:140 | api/server.js:3301 |
| opengym-frontend | GET | /api/shared | frontend/src/lib/shared-api.js:23 | api/library/routes.js:127 |
| opengym-frontend | GET | /api/shared/{id} | frontend/src/lib/shared-api.js:25 | api/library/routes.js:157 |
| opengym-frontend | POST | /api/shared | frontend/src/lib/shared-api.js:26 | api/library/routes.js:162 |
| opengym-frontend | PATCH | /api/shared/{id} | frontend/src/lib/shared-api.js:27 | api/library/routes.js:196 |
| opengym-frontend | DELETE | /api/shared/{id} | frontend/src/lib/shared-api.js:28 | api/library/routes.js:226 |
| opengym-frontend | POST | /api/shared/{id}/import | frontend/src/lib/shared-api.js:29 | api/library/routes.js:237 |
| opengym-frontend | POST | /api/shared/{id}/report | frontend/src/lib/shared-api.js:30 | api/library/routes.js:274 |
| opengym-frontend | GET | /api/shared/media/{hash} | frontend/src/lib/shared-api.js:31 | api/library/routes.js:264 |
| opengym-frontend | GET | /api/admin/shared | frontend/src/lib/shared-api.js:39 | api/library/moderation.js:64 |
| opengym-frontend | POST | /api/admin/shared/{id} | frontend/src/lib/shared-api.js:41 | api/library/moderation.js:86 |
| opengym-frontend | POST | /api/admin/users/{uid}/sharing | frontend/src/lib/shared-api.js:42 | api/library/moderation.js:111 |
| opengym-frontend | GET | /api/sharing | frontend/src/lib/sharing-api.js:12 | api/trainers/routes.js:111 |
| opengym-frontend | POST | /api/sharing/code | frontend/src/lib/sharing-api.js:13 | api/trainers/routes.js:130 |
| opengym-frontend | POST | /api/sharing/connect | frontend/src/lib/sharing-api.js:15 | api/trainers/routes.js:148 |
| opengym-frontend | POST | /api/sharing/decline | frontend/src/lib/sharing-api.js:16 | api/trainers/routes.js:171 |
| opengym-frontend | POST | /api/sharing/update | frontend/src/lib/sharing-api.js:18 | api/trainers/routes.js:178 |
| opengym-frontend | POST | /api/sharing/disconnect | frontend/src/lib/sharing-api.js:19 | api/trainers/routes.js:188 |
| opengym-frontend | POST | /api/sharing/leave | frontend/src/lib/sharing-api.js:20 | api/trainers/routes.js:199 |
| opengym-frontend | GET | /api/sharing/log | frontend/src/lib/sharing-api.js:21 | api/trainers/routes.js:210 |
| opengym-frontend | GET | /api/sharing/export | frontend/src/lib/sharing-api.js:22 | api/trainers/routes.js:218 |
| opengym-frontend | GET | /api/trainer | frontend/src/lib/trainer-api.js:17 | api/trainers/routes.js:226 |
| opengym-frontend | GET | /api/trainer/members | frontend/src/lib/trainer-api.js:18 | api/trainers/dashboard-routes.js:122 |
| opengym-frontend | GET | /api/trainer/member/photo | frontend/src/lib/trainer-api.js:20 | api/trainers/dashboard-routes.js:182 |
| opengym-frontend | GET | /api/trainer/member | frontend/src/lib/trainer-api.js:21 | api/trainers/dashboard-routes.js:145 |
| opengym-frontend | POST | /api/trainer/ops | frontend/src/lib/trainer-api.js:22 | api/trainers/dashboard-routes.js:197 |
| opengym-frontend | POST | /api/trainer/assign | frontend/src/lib/trainer-api.js:23 | api/trainers/dashboard-routes.js:223 |
| opengym-frontend | POST | /api/trainer/comment | frontend/src/lib/trainer-api.js:24 | api/trainers/dashboard-routes.js:275 |
| opengym-frontend | POST | /api/trainer/codes | frontend/src/lib/trainer-api.js:25 | api/trainers/routes.js:245 |
| opengym-frontend | POST | /api/trainer/codes/revoke | frontend/src/lib/trainer-api.js:26 | api/trainers/routes.js:255 |
| opengym-frontend | POST | /api/trainer/requests/answer | frontend/src/lib/trainer-api.js:27 | api/trainers/routes.js:261 |
| opengym-frontend | POST | /api/trainer/disconnect | frontend/src/lib/trainer-api.js:28 | api/trainers/routes.js:270 |
| opengym-frontend | POST | /api/trainer/leave-gym | frontend/src/lib/trainer-api.js:29 | api/trainers/dashboard-routes.js:293 |
| opengym-frontend | GET | /api/gym | frontend/src/lib/trainer-api.js:32 | api/trainers/dashboard-routes.js:306 |
| opengym-frontend | POST | /api/gym/code | frontend/src/lib/trainer-api.js:33 | api/trainers/dashboard-routes.js:334 |
| opengym-frontend | POST | /api/gym/staff | frontend/src/lib/trainer-api.js:34 | api/trainers/dashboard-routes.js:344 |
| opengym-frontend | GET | /api/sharing/inbox | frontend/src/lib/trainer-api.js:37 | api/trainers/dashboard-routes.js:366 |
| opengym-frontend | POST | /api/sharing/inbox/answer | frontend/src/lib/trainer-api.js:38 | api/trainers/dashboard-routes.js:390 |
| opengym-frontend | POST | /api/sharing/inbox/seen | frontend/src/lib/trainer-api.js:39 | api/trainers/dashboard-routes.js:383 |
| opengym-frontend | POST | /api/sharing/undo | frontend/src/lib/trainer-api.js:40 | api/trainers/dashboard-routes.js:436 |
| opengym-frontend | GET | /api/sharing/preview | frontend/src/lib/trainer-api.js:41 | api/trainers/dashboard-routes.js:458 |
| opengym-frontend | GET | /api/watch/links | frontend/src/lib/watch-relay.js:25 | api/server.js:2902 |
| opengym-frontend | POST | /api/watch/pair | frontend/src/lib/watch-relay.js:30 | api/server.js:2880 |
| opengym-frontend | POST | /api/watch/unlink | frontend/src/lib/watch-relay.js:34 | api/server.js:2907 |
| opengym-frontend | GET | /api/watch/events | frontend/src/lib/watch-relay.js:50 | api/server.js:2929 |
| opengym-frontend | PUT | /api/watch/snapshot | frontend/src/lib/watch-relay.js:60 | api/server.js:2919 |
| opengym-frontend | GET | /api/watch/events | frontend/src/lib/watch-relay.js:65 | api/server.js:2929 |
| opengym-frontend | POST | /api/watch/ack | frontend/src/lib/watch-relay.js:70 | api/server.js:2936 |
| opengym-frontend | GET | /api/data/rev | frontend/src/store/useStore.js:802 | api/server.js:3147 |
| opengym-frontend | PUT | /api/data | frontend/src/store/useStore.js:881 | api/server.js:3177 |
| opengym-frontend | GET | /api/data | frontend/src/store/useStore.js:1326 | api/server.js:3133 |
| opengym-frontend | GET | /api/data | frontend/src/store/useStore.js:1349 | api/server.js:3133 |
| opengym-frontend | GET | /api/data | frontend/src/store/useStore.js:1643 | api/server.js:3133 |
| opengym-frontend | GET | /api/data | frontend/src/store/useStore.js:1668 | api/server.js:3133 |
| opengym-frontend | GET | /api/config | frontend/src/store/useStore.js:1774 | api/server.js:2555 |
| opengym-frontend | GET | /api/data | frontend/src/store/useStore.js:1890 | api/server.js:3133 |
| opengym-frontend | POST | /api/logout | frontend/src/store/useStore.js:2057 | api/server.js:2761 |
| opengym-frontend | POST | /api/logout/all | frontend/src/store/useStore.js:2123 | api/server.js:2773 |
| opengym-frontend | POST | /api/account/delete | frontend/src/store/useStore.js:2139 | api/server.js:2804 |
| opengym-frontend | GET | /api/me | frontend/src/store/useStore.js:2181 | api/server.js:2610 |
| opengym-frontend | POST | /api/logout | frontend/src/store/useStore.js:2265 | api/server.js:2761 |
| opengym-frontend | GET | /api/me | frontend/src/store/useStore.js:2277 | api/server.js:2610 |
| opengym-frontend | POST | /api/push/rest-timer | frontend/src/store/useUI.js:48 | api/server.js:3309 |
| opengym-frontend | POST | /api/push/rest-timer/cancel | frontend/src/store/useUI.js:52 | api/server.js:3325 |
| opengym-frontend | GET | /api/admin/user | frontend/src/views/Admin.jsx:69 | api/server.js:3391 |
| opengym-frontend | POST | /api/admin/user/delete | frontend/src/views/Admin.jsx:91 | api/server.js:3479 |
| opengym-frontend | POST | /api/admin/user/disable | frontend/src/views/Admin.jsx:96 | api/server.js:3458 |
| opengym-frontend | POST | /api/admin/user/role | frontend/src/views/Admin.jsx:101 | api/server.js:3498 |
| opengym-frontend | POST | /api/admin/owner | frontend/src/views/Admin.jsx:108 | api/server.js:3514 |
| opengym-frontend | POST | /api/admin/user/password-reset | frontend/src/views/Admin.jsx:120 | api/server.js:1836 |
| opengym-frontend | POST | /api/admin/user/recovery | frontend/src/views/Admin.jsx:132 | api/server.js:3445 |
| opengym-frontend | POST | /api/admin/user/trainer | frontend/src/views/Admin.jsx:222 | api/trainers/routes.js:332 |
| opengym-frontend | GET | /api/admin/gyms | frontend/src/views/Admin.jsx:245 | api/trainers/routes.js:282 |
| opengym-frontend | POST | /api/admin/gyms/staff | frontend/src/views/Admin.jsx:254 | api/trainers/routes.js:314 |
| opengym-frontend | POST | /api/admin/gyms/staff | frontend/src/views/Admin.jsx:262 | api/trainers/routes.js:314 |
| opengym-frontend | POST | /api/admin/gyms/update | frontend/src/views/Admin.jsx:269 | api/trainers/routes.js:303 |
| opengym-frontend | POST | /api/admin/gyms/new | frontend/src/views/Admin.jsx:298 | api/trainers/routes.js:293 |
| opengym-frontend | POST | /api/admin/invites/new | frontend/src/views/Admin.jsx:313 | api/server.js:3537 |
| opengym-frontend | POST | /api/admin/invites/revoke | frontend/src/views/Admin.jsx:319 | api/server.js:3553 |
| opengym-frontend | GET | /api/admin/audit | frontend/src/views/Admin.jsx:362 | api/server.js:3570 |
| opengym-frontend | POST | /api/admin/audit/clear | frontend/src/views/Admin.jsx:374 | api/server.js:3594 |
| opengym-frontend | GET | /api/admin/users | frontend/src/views/Admin.jsx:438 | api/server.js:3362 |
| opengym-frontend | GET | /api/admin/invites | frontend/src/views/Admin.jsx:444 | api/server.js:3528 |
| opengym-frontend | POST | /api/admin/coach/discover | frontend/src/views/AdminCoach.jsx:80 | api/coach/routes.js:367 |
| opengym-frontend | GET | /api/admin/coach | frontend/src/views/AdminCoach.jsx:89 | api/coach/routes.js:198 |
| opengym-frontend | POST | /api/admin/coach/config | frontend/src/views/AdminCoach.jsx:94 | api/coach/routes.js:271 |
| opengym-frontend | POST | /api/admin/coach/models | frontend/src/views/AdminCoach.jsx:101 | api/coach/routes.js:354 |
| opengym-frontend | POST | /api/admin/coach/test | frontend/src/views/AdminCoach.jsx:111 | api/coach/routes.js:346 |
| opengym-frontend | POST | /api/admin/coach/disconnect | frontend/src/views/AdminCoach.jsx:128 | api/coach/routes.js:444 |
| opengym-frontend | POST | /api/admin/coach/chatgpt/start | frontend/src/views/AdminCoach.jsx:516 | api/coach/routes.js:408 |
| opengym-frontend | POST | /api/admin/coach/chatgpt/finish | frontend/src/views/AdminCoach.jsx:522 | api/coach/routes.js:420 |
| opengym-frontend | POST | /api/admin/coach/connect | frontend/src/views/AdminCoach.jsx:548 | api/coach/routes.js:381 |
| opengym-frontend | POST | /api/admin/coach/connect | frontend/src/views/AdminCoach.jsx:577 | api/coach/routes.js:381 |
| opengym-frontend | GET | /api/oauth/request | frontend/src/views/Connect.jsx:25 | api/server.js:2483 |
| opengym-frontend | POST | /api/oauth/approve | frontend/src/views/Connect.jsx:37 | api/server.js:2490 |
| opengym-frontend | POST | /api/oauth/deny | frontend/src/views/Connect.jsx:37 | api/server.js:2509 |
| opengym-frontend | GET | /api/integrations | frontend/src/views/Integrations.jsx:48 | api/integrations/routes.js:27 |
| opengym-frontend | POST | /api/integrations/connect | frontend/src/views/Integrations.jsx:388 | api/integrations/routes.js:31 |
| opengym-frontend | GET | /api/integrations/log | frontend/src/views/Integrations.jsx:449 | api/integrations/routes.js:90 |
| opengym-frontend | POST | /api/integrations/update | frontend/src/views/Integrations.jsx:453 | api/integrations/routes.js:39 |
| opengym-frontend | POST | /api/integrations/test | frontend/src/views/Integrations.jsx:455 | api/integrations/routes.js:51 |
| opengym-frontend | POST | /api/integrations/retry | frontend/src/views/Integrations.jsx:456 | api/integrations/routes.js:56 |
| opengym-frontend | POST | /api/integrations/disconnect | frontend/src/views/Integrations.jsx:461 | api/integrations/routes.js:44 |
| opengym-frontend | POST | /api/integrations/update | frontend/src/views/Integrations.jsx:472 | api/integrations/routes.js:39 |
| opengym-frontend | GET | /api/integrations/oauth/start | frontend/src/views/Integrations.jsx:510 | api/integrations/routes.js:61 |
| opengym-frontend | POST | /api/integrations/disconnect | frontend/src/views/Integrations.jsx:536 | api/integrations/routes.js:44 |
| opengym-frontend | POST | /api/integrations/update | frontend/src/views/Integrations.jsx:543 | api/integrations/routes.js:39 |
| opengym-frontend | POST | /api/integrations/update | frontend/src/views/Integrations.jsx:546 | api/integrations/routes.js:39 |
| opengym-frontend | POST | /api/integrations/test | frontend/src/views/Integrations.jsx:553 | api/integrations/routes.js:51 |
| opengym-frontend | GET | /api/integrations | frontend/src/views/Modules.jsx:42 | api/integrations/routes.js:27 |
| opengym-frontend | POST | /api/coach/forget | frontend/src/views/Settings.jsx:464 | api/coach/routes.js:189 |
| opengym-frontend | POST | /api/media/sweep | frontend/src/views/Settings.jsx:2043 | api/server.js:2304 |
| opengym-frontend | GET | /api/config | frontend/src/views/Settings.jsx:2092 | api/server.js:2555 |
| opengym-frontend | POST | /api/activity | frontend/src/views/Workout.jsx:2670 | api/server.js:3336 |
| opengym-frontend | POST | /api/activity | frontend/src/views/Workout.jsx:2689 | api/server.js:3336 |
| opengym-frontend | POST | /api/activity | frontend/src/views/Workout.jsx:2705 | api/server.js:3336 |
| opengym-frontend | POST | /api/activity | frontend/src/views/Workout.jsx:2706 | api/server.js:3336 |
| opengym-mcp | GET | /api/token/me | mcp/src/api-client.js:47 | api/server.js:3063 |
| opengym-mcp | GET | /api/token/data | mcp/src/api-client.js:47 | api/server.js:3069 |
| opengym-mcp | GET | /api/token/data/rev | mcp/src/api-client.js:47 | api/server.js:3076 |
| opengym-mcp | GET | /api/me | mcp/src/api-client.js:48 | api/server.js:2610 |
| opengym-mcp | GET | /api/data | mcp/src/api-client.js:48 | api/server.js:3133 |
| opengym-mcp | GET | /api/data/rev | mcp/src/api-client.js:48 | api/server.js:3147 |
| opengym-mcp | POST | /api/pair/redeem | mcp/scripts/pair.mjs:25 | api/server.js:2857 |
| opengym-zepp | GET | /api/watch/box | watch-zepp/lib/relay-client.js:13 | api/server.js:2945 |
| opengym-zepp | POST | /api/watch/redeem | watch-zepp/lib/relay-client.js:14 | api/server.js:2887 |
| opengym-frontend | PUT | /api/media/{hash} | frontend/src/lib/media-sync.js:199 | api/server.js:2271 |
| opengym-frontend | GET | /api/oidc/start | frontend/src/lib/oidc.js:12 | api/oidc/routes.js:137 |
| opengym-frontend | GET | /api/oidc/start | frontend/src/lib/oidc-app.js:26 | api/oidc/routes.js:137 |
| :app | GET | /api/nudge-check | frontend/android/app/src/main/java/ch/duartesantos/opengym/GymReminder.java:480 | api/server.js:3162 |
| :app | GET | /api/nudge-check | frontend/android/app/src/main/java/ch/duartesantos/opengym/NudgeCheckJob.java:77 | api/server.js:3162 |
| App | GET | /api/nudge-check | frontend/ios/App/App/GymReminderPlugin.swift:255 | api/server.js:3162 |
| App | GET | /api/nudge-check | frontend/ios/App/App/NudgeCheckPlugin.swift:104 | api/server.js:3162 |
| opengym-zepp | POST | /api/watch/box | watch-zepp/app-side/index.js:37 | api/server.js:2951 |
| opengym-mcp | PUT | /api/token/data | mcp/src/api-client.js:47 | api/server.js:3084 |
| opengym-mcp | PUT | /api/data | mcp/src/api-client.js:48 | api/server.js:3177 |
| website | GET | /routines/api/stats | website/routines/list.js:302 | scripts/routines/service/server.mjs:512 |
| website | POST | /routines/api/copy | website/routines/routine.js:19 | scripts/routines/service/server.mjs:514 |
| website | POST | /routines/api/preview | website/routines/submit.js:155 | scripts/routines/service/server.mjs:515 |
| website | POST | /routines/api/submit | website/routines/submit.js:282 | scripts/routines/service/server.mjs:516 |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| POST | /v1/messages | Anthropic | AI Coach prompt completion via Anthropic API | api/coach/core/providers.js:16 | api/coach/core/adapters/anthropic.js, api/coach/adapters/claude.js |
| POST | /v1/chat/completions | Openai | AI Coach prompt completion via OpenAI API or Codex CLI | api/coach/core/adapters/openai.js:17 | api/coach/core/adapters/openai.js, api/coach/adapters/codex.js |
| POST | /v1/responses | Openai | AI Coach streaming prompt completion via ChatGPT Plan Responses API | api/coach/adapters/chatgpt.js:87 | api/coach/adapters/chatgpt.js |
| POST | /api/accounts/oauth/token | Openai | ChatGPT Plan OAuth token exchange and JWKS discovery | api/coach/chatgpt-plan.js:24 | api/coach/routes.js:420 |
| POST | /v1beta/models | Gemini AI | AI Coach prompt completion via Gemini API | api/coach/core/providers.js:36 | api/coach/core/adapters/gemini.js |
| POST | /api/v1/chat/completions | OpenRouter | AI Coach inference via OpenRouter | api/coach/core/providers.js:59 | api/coach/core/adapters/openrouter.js |
| POST | /api/v1/auth/keys | OpenRouter | PKCE code exchange for OpenRouter API key | api/coach/core/openrouter-oauth.js:67 | frontend/src/App.jsx:183 |
| POST | /v1/chat/completions | MiniMax | AI Coach inference via MiniMax API | api/coach/core/providers.js:48 | api/coach/core/adapters/minimax.js |
| GET | /v1/models | Ollama | Local or LAN OpenAI-compatible model discovery, warmup, and chat completions | api/coach/core/local-discovery.js:32 | api/coach/warmup.js:29, api/coach/core/adapters/compatible.js |
| GET | /.well-known/openid-configuration | OpenID Connect provider | OIDC discovery, token exchange, and JWKS validation | api/oidc/provider.js:46 | api/oidc/routes.js:137, api/oidc/routes.js:185 |
| POST |  | Web Push service | VAPID-signed encrypted push notification delivery to browser endpoints | api/server.js:372 |  |
| POST | /api/v3/activities | Strava | OAuth token exchange and completed workout upload to Strava | api/integrations/providers/strava.js:23 | api/integrations/index.js |
| POST |  | Outbound webhook receiver | HMAC-SHA256 signed workout, PR, and weigh-in webhook event delivery | api/integrations/providers/webhook.js:143 |  |
| GET | /api/v1/integration/summary | openNutrition | Member daily nutrition summary fetch for trainer view | api/sources/nutrition.js:63 |  |
| GET | /api/v1/integration/summary | openNutrition | Direct device daily nutrition and fasting summary fetch (paired via POST /api/v1/integration/pair/redeem at line 193) | frontend/src/lib/sister-nutrition.js:168 |  |
| GET | /v1/workouts | Hevy | One-off Hevy workout and routine import with user API key | frontend/src/lib/import-hevy.js:40 |  |
| PUT |  | WebDAV server | Daily JSON backup upload and index management | frontend/src/lib/webdav-run.js:58 |  |
| GET | /search | OpenStreetMap | Nominatim gym geocoding and Leaflet tile fetches | frontend/src/lib/gym-places.js:25 | frontend/src/components/GymMap.jsx:42 |
| GET | /api | Photon geocoder | Fallback gym place autocomplete | frontend/src/lib/gym-places.js:26 |  |
| GET | /embed/{id} | Youtube | Privacy-enhanced exercise video embed | frontend/src/components/YouTubeVideo.jsx:24 |  |
| GET | /repos/DuarteSantos8/openGym/releases/latest | GitHub | Sideload Android APK version check | frontend/src/lib/update.js:60 |  |
| GET | /repos/DuarteSantos8/openGym | GitHub | Website repository stars and release timeline fetch | website/site.js:6 |  |
| GET | /api/v10/invites/e62jY6fwVb | Discord | Website Discord community member count fetch | website/site.js:12 |  |
| GET | /script.js | Umami | Website page-view analytics script | website/about.html:33 |  |
| POST | /bot{token}/{method} | Telegram | sendPhoto, sendMessage, answerCallbackQuery, editMessageText, and getUpdates long-poll | scripts/routines/service/server.mjs:196 |  |
| PUT | /repos/{repo}/contents/routines/community/{name} | GitHub | Commit approved community routines and covers to routines-inbox branch | scripts/routines/service/server.mjs:208 |  |
| POST | /client/v4/zones/{zone}/workers/routes | Cloudflare | Add or delete opengym.ch/* fallback route on homelab outage or recovery | cloudflare/worker.js:87 |  |
|  |  | Health Connect | Native Android workout write and weight/heart-rate read | frontend/android/app/src/main/java/ch/duartesantos/opengym/HealthConnectPlugin.java:139 |  |
|  |  | Apple Health | Native iOS HealthKit workout write and weight/heart-rate read | frontend/ios/App/App/AppleHealthPlugin.swift:46 |  |
|  |  | Garmin Connect Mobile | Connect IQ Mobile SDK snapshot push and set event receive on Android | frontend/android/app/src/ciq/java/ch/duartesantos/opengym/GarminLink.java:367 |  |
|  |  | Garmin Connect Mobile | Connect IQ Mobile SDK snapshot push and set event receive on iOS | frontend/ios/App/App/GarminLink.swift:251 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| data/db.json | atomic JSON file with .bak copy | api/server.js:167, api/server.js:235 | entità | api/server.js::saveDb | api/server.js::loadDb, mcp/src/state.js |
| data/state-uid.json | per-user atomic JSON profile document | api/server.js:244 | entità | api/server.js:3177, api/server.js:2804 | api/server.js::readState, api/server.js::readStateStrict, api/coach/jobs.js::readState, mcp/src/state.js |
| data/watch-uid.json | per-user Zepp OS watch relay mailbox JSON | api/server.js:247 | entità | api/server.js:2919, api/server.js:2951 | api/server.js:2929, api/server.js:2945, api/server.js:2951 |
| data/uploads | per-user content-addressed media blobs and .gc.json | api/media.js:6, api/media.js:446 | entità | api/media.js:723, api/media.js:582, api/media.js:840 | api/media.js:760 |
| data/coach.json | encrypted AI Coach instance configuration and provider credentials | api/coach/config.js:34 | entità | api/coach/routes.js:271, api/coach/routes.js:381, api/coach/routes.js:444 | api/coach/config.js, api/coach/routes.js:198 |
| data/coach | per-user AI Coach jobs, transcripts, and pending proposals JSON | api/coach/jobs.js:52 | entità | api/coach/jobs.js::enqueue, api/coach/jobs.js::resolvePending, api/coach/jobs.js::removeUser | api/coach/jobs.js::readUser, api/coach/jobs.js::status |
| data/integrations | sealed per-user webhook and Strava connections plus durable retrying outbox | api/integrations/index.js:58, api/integrations/store.js:78 | entità | api/integrations/outbox.js:91, api/integrations/routes.js:31 | api/integrations/outbox.js:164, api/integrations/routes.js:27 |
| data/shared | community library items.json, blocklist.json, and shared media blobs | api/library/store.js:37, api/library/store.js:38, api/library/store.js:39 | entità | api/library/routes.js:162, api/library/moderation.js:86 | api/library/routes.js:127, api/library/moderation.js:64 |
| data/org.json | gyms, trainer roles, invite offers, and member consent grants JSON | api/server.js:218 | entità | api/trainers/routes.js:148, api/trainers/routes.js:293 | api/trainers/routes.js:111, api/trainers/dashboard-routes.js:122 |
| data/share | per-member trainer and admin sharing access log JSON files | api/server.js:219, api/share-log.js:17 | entità | api/share-log.js | api/trainers/routes.js:210, api/trainers/routes.js:218 |
| data/secret | 256-bit HMAC session and encryption root secret (mode 0600) | api/server.js:160 | entità | api/server.js:161 | api/server.js:162 |
| data/vapid.json | generated Web Push VAPID key pair (mode 0600) | api/server.js:291 | entità | api/server.js:294 | api/server.js:293 |
| data/audit.log | JSON-lines security and admin activity log | api/server.js:1077 | entità | api/server.js:92, api/server.js:1158 | api/server.js:3570 |
| coach-auth | sibling volume caching Codex CLI login credentials (mode 0700, owned by coach) | api/Dockerfile:95, docker-compose.yml:33 | filesystem | api/coach/adapters/codex.js | api/coach/config.js:45 |
| localStorage/gym_state_v1 | browser localStorage profile state plus mobile Capacitor filesystem mirror | frontend/src/store/useStore.js:37 | entità | frontend/src/store/useStore.js:734, frontend/src/store/useStore.js:633 | frontend/src/store/useStore.js:371, frontend/src/store/useStore.js:679 |
| cache-api/opengym-media-v1 | Service Worker Cache Storage for app shell (opengym-rt-*) and bounded 150 MB LRU exercise media | frontend/public/sw.js:7, frontend/public/sw.js:28 | filesystem | frontend/public/sw.js:48, frontend/public/sw.js:194 | frontend/public/sw.js:179, frontend/public/sw.js:293 |
| routines-data/pending | community routines service pending and approved submissions plus counts.json | scripts/routines/service/server.mjs:286, scripts/routines/service/server.mjs:299 | filesystem | scripts/routines/service/server.mjs:392, scripts/routines/service/server.mjs:303 | scripts/routines/service/server.mjs:412, scripts/routines/service/server.mjs:301 |

## 13. Configuration

| declared_in | key | reads | value |
| --- | --- | --- | --- |
| api/server.js:68, .env.example:184 | PORT | api/server.js:3787, web/nginx.conf.template:60 | 3000 |
| api/server.js:69, .env.example:211 | DATA_DIR | api/server.js:144, api/coach/config.js:33, api/admin-socket.js:30 | /data |
| api/server.js:70, .env.example:5 | RP_ID | api/server.js:2649, api/server.js:2721 | localhost |
| api/server.js:71, .env.example:6 | ORIGIN | api/server.js:142, mcp/src/http.js:51 | http://localhost:8080 |
| api/server.js:72, .env.example:8 | RP_NAME | api/server.js:2618 | openGym |
| docker-compose.yml:47, .env.example:7 | WEB_PORT | docker-compose.yml:47 | 8080 |
| web/Dockerfile:89, .env.example:182 | NGINX_PORT | web/nginx.conf.template:17 | 80 |
| web/Dockerfile:90, .env.example:183 | BACKEND | web/nginx.conf.template:60 | api |
| web/Dockerfile:105, api/server.js:2403, mcp/src/http.js:53 | BASE_PATH | web/nginx.conf.template:13, api/server.js:2442 |  |
| api/server.js:85, .env.example:33 | FIRST_USER_ADMIN | api/server.js:89 |  |
| api/server.js:76, .env.example:40 | ADMIN_UIDS | api/server.js:199 |  |
| api/server.js:77, .env.example:47 | INVITE_ONLY | api/server.js:2555 |  |
| api/server.js:98, .env.example:55 | ALLOW_GUEST | api/server.js:2555 |  |
| api/server.js:102, .env.example:74 | PASSWORD_LOGIN | api/server.js:1612 |  |
| api/oidc/config.js:13, .env.example:91 | OIDC_ISSUER | api/oidc/provider.js:46 |  |
| api/oidc/config.js:14, .env.example:92 | OIDC_CLIENT_ID | api/oidc/routes.js:137 |  |
| api/oidc/config.js:33, .env.example:93 | OIDC_CLIENT_SECRET | api/oidc/provider.js |  |
| api/integrations/index.js:35, .env.example:324 | INTEGRATIONS | api/integrations/index.js:49 |  |
| api/integrations/providers/strava.js:130, .env.example:341 | STRAVA_CLIENT_ID | api/integrations/providers/strava.js:130 |  |
| api/integrations/providers/strava.js:131, .env.example:342 | STRAVA_CLIENT_SECRET | api/integrations/providers/strava.js:131 |  |
| api/library/config.js:20, .env.example:350 | LIBRARY | api/server.js:114 |  |
| api/server.js:105, .env.example:362 | TRAINERS | api/server.js:2400 |  |
| api/sources/nutrition.js:83, .env.example:369 | NUTRITION_SOURCE | api/server.js:2363 |  |
| api/sources/nutrition.js:83, .env.example:370 | NUTRITION_URL | api/sources/nutrition.js:63 |  |
| api/coach/config.js:46, .env.example:285 | COACH_DISABLED | api/coach/routes.js |  |
| api/server.js:1287, .env.example:390 | API_TOKENS | api/server.js:2966 |  |
| api/server.js:1288, .env.example:399 | MCP | api/server.js:2454 |  |
| mcp/src/http.js:166, mcp/Dockerfile:41 | MCP_PORT | mcp/src/http.js:166, web/nginx.conf.template:93 | 3100 |
| mcp/src/http.js:44, mcp/Dockerfile:42 | OPENGYM_API_URL | mcp/src/http.js:44 | http://api:3000 |
| mcp/src/state.js:9, mcp/src/index.js:20 | OPENGYM_DATA | mcp/src/state.js:9 |  |
| mcp/src/api-client.js:56, mcp/src/index.js:20 | OPENGYM_TOKEN | mcp/src/api-client.js:56 |  |
| cloudflare/worker.js:80, cloudflare/wrangler.jsonc:4 | CF_API_TOKEN | cloudflare/worker.js:85 |  |
| scripts/routines/service/server.mjs:36 | TELEGRAM_BOT_TOKEN | scripts/routines/service/server.mjs:281 |  |
| scripts/routines/service/server.mjs:38 | GITHUB_TOKEN | scripts/routines/service/server.mjs:282 |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | surface | also_in | from_docs | configured_in | ports | needs | in_daodan | env | note | port | port_in | runner | scope | targets | before | shell | evidence | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web app | . | docker, compose, up, -d | project | dichiarato | README.md:154 | docker compose up -d | Starts the self-hosted openGym stack (api + nginx web container) using Docker Compose. | yes | web | docs/SELF_HOSTING.md:35 | yes | docker-compose.yml:1 | `[{"service": "web", "port": 8080, "port_in": "docker-compose.yml:47"}]` | `{"files": [{"name": ".env", "at": "docker-compose.yml:17"}], "env": [{"name": "RP_ID", "at": ".env.example:5"}, {"name": "ORIGIN", "at": ".env.example:6"}, {"name": "WEB_PORT", "at": "docker-compose.yml:47"}], "tools": [{"name": "docker", "at": "README.md:154"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app | . | docker, compose, up, -d, --build | project | dichiarato | CLAUDE.md:43 | docker compose up -d --build | Builds the api and web images from local source and starts the Docker Compose stack. | yes | web | docs/SELF_HOSTING.md:41 | yes | docker-compose.yml:1 | `[{"service": "web", "port": 8080, "port_in": "docker-compose.yml:47"}]` | `{"files": [{"name": ".env", "at": "docker-compose.yml:17"}], "env": [{"name": "API_TARGET", "at": "docker-compose.yml:15"}, {"name": "WEB_PORT", "at": "docker-compose.yml:47"}], "tools": [{"name": "docker", "at": "CLAUDE.md:43"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app | . | docker, compose, up, -d, --build | project | dichiarato | mcp/Dockerfile:6 | COMPOSE_PROFILES=mcp docker compose up -d --build | Builds and starts api, web, and the optional remote Streamable HTTP MCP container together. | yes | web |  |  | docker-compose.yml:79 | `[{"service": "web", "port": 8080, "port_in": "docker-compose.yml:47"}]` | `{"files": [{"name": ".env", "at": "docker-compose.yml:17"}], "env": [{"name": "COMPOSE_PROFILES", "at": "mcp/Dockerfile:6"}, {"name": "MCP", "at": "api/server.js:1288"}, {"name": "MCP_PORT", "at": "docker-compose.yml:89"}], "tools": [{"name": "docker", "at": "mcp/Dockerfile:6"}]}` | not measured | `{"COMPOSE_PROFILES": "mcp"}` | Only web publishes a host port (8080); mcp listens internally on MCP_PORT (3100) and is reached through nginx at /mcp. |  |  |  |  |  |  |  |  |  |
| starts |  | Web app | contrib/nix | nix, run, .#opengym | project | dichiarato | docs/NIX.md:90 | nix run .#opengym | Runs the full local openGym stack (API, built frontend, and exercise media behind a local Caddy proxy) via the Nix flake. | yes | web |  | yes | contrib/nix/flake.nix:126 |  | `{"tools": [{"name": "nix", "at": "docs/NIX.md:81"}]}` | not measured |  |  | 8080 | contrib/nix/flake.nix:135 |  |  |  |  |  |  |  |
| tests |  |  | contrib/nix | nix, flake, check | project | dichiarato | docs/NIX.md:92 | nix flake check | Evaluates the NixOS module configuration and runs the Linux NixOS VM integration test. | yes |  |  | yes | contrib/nix/flake.nix:181 |  | `{"tools": [{"name": "nix", "at": "docs/NIX.md:81"}]}` | not measured |  |  |  |  | nix | integration |  |  |  |  |  |
| prepares | . |  | . | npm, ci, --no-audit, --no-fund | ci | dichiarato | .github/workflows/test.yml:249 | npm ci --no-audit --no-fund | Installs root dev dependencies (js-yaml) needed by OpenAPI doc generation scripts. |  |  |  |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/test.yml:249"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | . | node, scripts/catalogue/build.mjs, --check | ci | dichiarato | .github/workflows/test.yml:333 | node scripts/catalogue/build.mjs --check | Verifies generated exercise catalogue artifacts for frontend, API, and catalogue tooling are up to date. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  | ., opengym-frontend, gym-api |  |  |  |  |
| prepares | . |  | . | node, scripts/build-coach-assets.mjs, --check | ci | dichiarato | .github/workflows/test.yml:247 | node scripts/build-coach-assets.mjs --check | Verifies generated AI Coach exercise catalogue assets inside api/ are current. |  |  | .gitlab-ci.yml:257 |  |  |  |  | not measured |  |  |  |  |  |  | gym-api |  |  |  |  |
| prepares | . |  | . | node, scripts/build-api-docs.mjs, --check | ci | dichiarato | .github/workflows/test.yml:251 | node scripts/build-api-docs.mjs --check | Verifies website/api.html matches api/openapi.yaml. |  |  | .gitlab-ci.yml:261 |  |  |  |  | not measured |  |  |  |  |  |  | website | `[{"root": ".", "argv": ["npm", "ci", "--no-audit", "--no-fund"], "declared_in": ".github/workflows/test.yml:249"}]` |  |  |  |
| builds | . |  | . | node, scripts/routines/build.mjs, --out, $RUNNER_TEMP/routines | ci | dichiarato | .github/workflows/test.yml:357 | node scripts/routines/build.mjs --out "$RUNNER_TEMP/routines" | Builds the static community routines directory site from routines/ JSON definitions. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| builds | . |  | . | docker, build, -f, scripts/routines/service/Dockerfile, . | convention | dichiarato | scripts/routines/service/Dockerfile:4 | FROM node:22-alpine | Builds the container image for the community routines submission and Telegram moderation service. |  |  |  |  |  |  | `{"tools": [{"name": "docker", "at": "scripts/routines/service/Dockerfile:4"}]}` | not measured |  | Expects a build context containing scripts/routines/lib.mjs, scripts/routines/service/server.mjs, and catalogue-lite.json generated by `node scripts/routines/build.mjs --lite` (scripts/routines/service/README.md:80). |  |  |  |  |  |  |  |  |  |
| tests | . |  | . | node, --test, scripts/routines/routines.test.mjs | ci | dichiarato | .github/workflows/test.yml:359 | node --test scripts/routines/routines.test.mjs | Runs unit and HTTP service tests for the community routines validator, builder, and submit service. |  |  |  |  |  |  |  | not measured |  |  |  |  | node:test | unit |  |  |  |  |  |
| tests | . |  | . | node, --test, scripts/catalogue/i18n-parity.test.mjs | convention | dichiarato | scripts/catalogue/i18n-parity.test.mjs:1 | node:assert/strict | Runs the Node test verifying exercise catalogue translation parity across supported languages. |  |  |  |  |  |  |  | not measured |  |  |  |  | node:test | unit |  |  |  | scripts/catalogue/i18n-parity.test.mjs:1 |  |
| starts | . |  | . | node, scripts/routines/service/server.mjs | project | dichiarato | scripts/routines/service/Dockerfile:16 | scripts/routines/service/server.mjs | Starts the community routines submission and Telegram moderation HTTP server. |  |  |  |  |  |  | `{"env": [{"name": "PORT", "at": "scripts/routines/service/server.mjs:28"}, {"name": "DATA_DIR", "at": "scripts/routines/service/server.mjs:32"}, {"name": "CATALOGUE", "at": "scripts/routines/service/server.mjs:33"}]}` | not measured |  |  | 8080 | scripts/routines/service/Dockerfile:11 |  |  |  |  |  |  |  |
| prepares | gym-api |  | api | npm, ci, --omit=optional, --no-audit, --no-fund | ci | dichiarato | .github/workflows/test.yml:232 | npm ci --omit=optional --no-audit --no-fund | Installs gym-api runtime dependencies without the optional Claude Agent SDK. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gym-api |  | api | npm, ci, --omit=dev, --omit=optional | project | dichiarato | api/Dockerfile:52 | npm ci --omit=dev --omit=optional | Installs production dependencies for the default gym-api Docker image target. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gym-api |  | api | npm, ci, --omit=dev | project | dichiarato | api/Dockerfile:82 | npm ci --omit=dev | Installs production and optional AI Coach SDK dependencies for the coach Docker image target. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | gym-api |  | api | npm, test | project | dichiarato | api/package.json:10 | node --test test/*.test.js | Runs the full gym-api Node test suite covering HTTP routes, auth, OIDC, OAuth, Coach, sync, and stores. |  |  |  |  |  |  |  | not measured |  |  |  |  | node:test | integration |  |  |  |  |  |
| tests | gym-api |  | api | node, --test, --experimental-test-coverage, --test-coverage-exclude=test/**, --test-coverage-exclude=node_modules/**, --test-reporter=spec, --test-reporter-destination=stdout, --test-reporter=../scripts/ci/node-test-reporter.mjs, --test-reporter-destination=test-results.jsonl, --test-reporter=lcov, --test-reporter-destination=lcov.info, --test-reporter=junit, --test-reporter-destination=junit.xml, test/*.test.js | ci | dichiarato | .github/workflows/test.yml:237 | node --test --experimental-test-coverage | Runs the gym-api test suite with Node coverage, JUnit, LCOV, and JSONL reporting in CI. |  |  |  |  |  |  |  | not measured |  |  |  |  | node:test | integration |  | `[{"root": "api", "argv": ["npm", "ci", "--omit=optional", "--no-audit", "--no-fund"], "declared_in": ".github/workflows/test.yml:232"}]` |  |  |  |
| builds | gym-api |  | . | docker, build, --pull, --target, default, -t, opengym-api:default, ./api | ci | dichiarato | .gitlab-ci.yml:395 | docker build --pull --target default -t opengym-api:default ./api | Builds the default gym-api Docker image without the optional AI Coach runtime. |  |  |  |  |  |  | `{"tools": [{"name": "docker", "at": ".gitlab-ci.yml:395"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | gym-api |  | . | docker, build, --pull, --target, coach, -t, opengym-api:coach, ./api | ci | dichiarato | .gitlab-ci.yml:396 | docker build --pull --target coach   -t opengym-api:coach   ./api | Builds the AI Coach-enabled gym-api Docker image including bubblewrap and optional Agent SDK. |  |  |  |  |  |  | `{"tools": [{"name": "docker", "at": ".gitlab-ci.yml:396"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | gym-api |  | api | npm, start | project | dichiarato | api/package.json:9 | "start": "node server.js" | Starts the gym-api HTTP server locally on port 3000 (or PORT). |  |  |  |  |  |  | `{"env": [{"name": "PORT", "at": "api/server.js:68"}, {"name": "DATA_DIR", "at": "api/server.js:69"}, {"name": "RP_ID", "at": "api/server.js:70"}, {"name": "ORIGIN", "at": "api/server.js:71"}]}` | not measured |  |  | 3000 | api/server.js:68 |  |  |  |  |  |  |  |
| starts | gym-api |  | api | node, server.js | project | dichiarato | api/Dockerfile:66 | "node", "server.js" | Container entrypoint starting the gym-api HTTP server. |  |  |  |  |  |  | `{"env": [{"name": "PORT", "at": "api/Dockerfile:64"}, {"name": "DATA_DIR", "at": "api/server.js:69"}]}` | not measured |  |  | 3000 | api/Dockerfile:64 |  |  |  |  |  |  |  |
| prepares | opengym-frontend |  | frontend | npm, ci, --ignore-scripts, --no-audit, --no-fund | ci | dichiarato | .github/workflows/test.yml:152 | npm ci --ignore-scripts --no-audit --no-fund | Installs frontend npm dependencies without running lifecycle scripts in CI. |  |  | .github/workflows/test.yml:521 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | opengym-frontend |  | frontend | npm, ci, --ignore-scripts | project | dichiarato | web/Dockerfile:20 | npm ci --ignore-scripts | Installs frontend build dependencies inside the web Dockerfile build stage. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | opengym-frontend |  | frontend | npm, test | project | dichiarato | frontend/package.json:11 | vitest run && npm run check:native-localizations | Runs the Vitest unit/component test suite followed by the native localization consistency check. |  |  |  |  |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |
| tests | opengym-frontend |  | frontend | npx, vitest, run, --reporter=default, --reporter=json, --outputFile.json=test-results.json, --reporter=junit, --outputFile.junit=junit.xml, --coverage, --coverage.provider=v8, --coverage.include=src/**, --coverage.reporter=json-summary, --coverage.reporter=text-summary | ci | dichiarato | .github/workflows/test.yml:160 | npx vitest run | Runs the frontend Vitest suite with v8 coverage and JSON/JUnit reports in CI. |  |  |  |  |  |  |  | not measured |  |  |  |  | vitest | unit |  | `[{"root": "frontend", "argv": ["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund"], "declared_in": ".github/workflows/test.yml:152"}]` |  |  |  |
| tests | opengym-frontend |  | frontend | npm, run, test:watch | project | dichiarato | frontend/package.json:12 | "test:watch": "vitest" | Starts Vitest in interactive watch mode for frontend development. |  |  |  |  |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  | yes |
| tests | opengym-frontend |  | frontend | npm, run, test:fatigue-probe | ci | dichiarato | .github/workflows/test.yml:192 | npm run test:fatigue-probe | Runs the ~108k-comparison fatigue model monotonicity property probe in CI. |  |  | .gitlab-ci.yml:182 |  |  |  |  | not measured |  |  |  |  | node | unit |  |  |  |  |  |
| tests | opengym-frontend |  | frontend | npm, run, test:fatigue-probe | project | dichiarato | frontend/package.json:13 | fatigue-monotonic-probe.mjs | Runs the fatigue model monotonicity property probe declared in frontend/package.json. |  |  |  |  |  |  |  | not measured |  |  |  |  | node | unit |  |  |  |  |  |
| builds | opengym-frontend |  | frontend | npm, run, build | ci | dichiarato | .github/workflows/test.yml:167 | npm run build | Builds the production Vite web bundle into frontend/dist in CI. |  |  | .gitlab-ci.yml:166 |  |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend", "argv": ["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund"], "declared_in": ".github/workflows/test.yml:152"}]` |  |  |  |
| builds | opengym-frontend |  | frontend | npm, run, build | project | dichiarato | frontend/package.json:8 | "build": "vite build" | Builds the production Vite web bundle into frontend/dist. |  |  | web/Dockerfile:27 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | opengym-frontend |  | frontend | npm, run, build | ci | dichiarato | .github/workflows/pages.yml:45 | npm run build | Builds the static guest-only demo SPA bundle for GitHub/GitLab Pages. |  |  | .gitlab-ci.yml:816 |  |  |  | `{"env": [{"name": "VITE_DEMO", "at": ".github/workflows/pages.yml:48"}]}` | not measured | `{"VITE_DEMO": "1"}` |  |  |  |  |  |  |  |  |  |  |
| builds | opengym-frontend |  | frontend | npm, run, build:mobile | ci | dichiarato | .github/workflows/test.yml:524 | npm run build:mobile | Builds the VITE_MOBILE web bundle, stages 180 px exercise media, and runs Capacitor sync into android/ and ios/. |  |  | .gitlab-ci.yml:543, .gitlab-ci.yml:644 |  |  |  | `{"env": [{"name": "VITE_MOBILE", "at": "frontend/package.json:9"}]}` | not measured |  |  |  |  |  |  | opengym-frontend, :app, App |  |  |  |  |
| builds | opengym-frontend |  | frontend | npm, run, build:mobile | project | dichiarato | frontend/package.json:9 | VITE_MOBILE=1 vite build | Builds the Capacitor mobile bundle, checks the season clock hook, stages media, and syncs native projects. |  |  |  |  |  |  | `{"env": [{"name": "VITE_MOBILE", "at": "frontend/package.json:9"}]}` | not measured |  |  |  |  |  |  | opengym-frontend, :app, App |  |  |  |  |
| builds | opengym-frontend |  | . | docker, build, --pull, -f, web/Dockerfile, -t, opengym-web:check, . | ci | dichiarato | .gitlab-ci.yml:479 | docker build --pull -f web/Dockerfile -t opengym-web:check . | Builds the multi-stage nginx web Docker image packaging frontend/dist and exercise media. |  |  |  |  |  |  | `{"tools": [{"name": "docker", "at": ".gitlab-ci.yml:479"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | opengym-frontend | Web app | frontend | npm, run, dev | project | dichiarato | frontend/package.json:7 | "dev": "vite" | Starts the Vite development server for the React web app with /api proxying. |  | web |  |  |  |  | `{"env": [{"name": "API_TARGET", "at": "frontend/vite.config.js:10"}, {"name": "API_ORIGIN", "at": "frontend/vite.config.js:16"}]}` | not measured |  | Vite defaults to port 5173, which is not explicitly configured in frontend/vite.config.js. |  |  |  |  |  |  |  |  |  |
| starts | opengym-frontend | Web app | frontend | npm, run, preview | project | dichiarato | frontend/package.json:10 | "preview": "vite preview" | Serves the built production bundle from frontend/dist via Vite preview. |  | web |  |  |  |  |  | not measured |  | Vite preview defaults to port 4173, which is not declared in frontend/vite.config.js. |  |  |  |  |  | `[{"root": "frontend", "argv": ["npm", "run", "build"], "declared_in": "frontend/package.json:8"}]` |  |  |  |
| prepares | opengym-mcp |  | mcp | npm, ci, --no-audit, --no-fund | ci | dichiarato | .github/workflows/test.yml:285 | npm ci --no-audit --no-fund | Installs MCP server and test dependencies in CI. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | opengym-mcp |  | mcp | npm, ci, --omit=dev | project | dichiarato | mcp/Dockerfile:29 | npm ci --omit=dev | Installs production dependencies inside the MCP Docker image. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | opengym-mcp |  | mcp | npm, test | project | dichiarato | mcp/package.json:14 | "test": "vitest run" | Runs the MCP Vitest suite including end-to-end tool tests against api/server.js. |  |  |  |  |  |  |  | not measured |  |  |  |  | vitest | integration |  |  |  |  |  |
| tests | opengym-mcp |  | mcp | npx, vitest, run, --reporter=default, --reporter=json, --outputFile.json=test-results.json, --coverage, --coverage.provider=v8, --coverage.reporter=json-summary | ci | dichiarato | .github/workflows/test.yml:295 | npx vitest run | Runs the MCP Vitest suite with v8 coverage and JSON reporting in CI. |  |  |  |  |  |  |  | not measured |  |  |  |  | vitest | integration |  | `[{"root": "mcp", "argv": ["npm", "ci", "--no-audit", "--no-fund"], "declared_in": ".github/workflows/test.yml:285"}, {"root": "api", "argv": ["npm", "ci", "--no-audit", "--no-fund", "--omit=optional"], "declared_in": ".github/workflows/test.yml:290"}]` |  |  |  |
| builds | opengym-mcp |  | . | docker, build, -f, mcp/Dockerfile, . | project | dichiarato | mcp/Dockerfile:5 | docker build -f mcp/Dockerfile . | Builds the Streamable HTTP MCP container image from the repository root. |  |  |  |  |  |  | `{"tools": [{"name": "docker", "at": "mcp/Dockerfile:5"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | opengym-mcp |  | mcp | npm, start | project | dichiarato | mcp/package.json:13 | "start": "node src/index.js" | Starts the local stdio MCP server reading either a local data directory or a remote openGym API. |  |  |  |  |  |  | `{"env": [{"name": "OPENGYM_DATA", "at": "mcp/src/state.js:9"}, {"name": "OPENGYM_URL", "at": "mcp/src/api-client.js:55"}, {"name": "OPENGYM_TOKEN", "at": "mcp/src/api-client.js:56"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | opengym-mcp |  | mcp | node, src/http.js | project | dichiarato | mcp/Dockerfile:45 | "node", "src/http.js" | Starts the stateless Streamable HTTP MCP server on port 3100 (or MCP_PORT). |  |  |  |  |  |  | `{"env": [{"name": "MCP_PORT", "at": "mcp/src/http.js:166"}, {"name": "OPENGYM_API_URL", "at": "mcp/src/http.js:44"}, {"name": "ORIGIN", "at": "mcp/src/http.js:51"}]}` | not measured |  |  | 3100 | mcp/Dockerfile:41 |  |  |  |  |  |  |  |
| tests | opengym-zepp |  | watch-zepp | npm, test | project | dichiarato | watch-zepp/package.json:10 | node --test test/*.test.js | Runs the Zepp OS watch app Node unit tests for session, store, pages, and relay client. |  |  |  |  |  |  |  | not measured |  |  |  |  | node:test | unit |  |  |  |  |  |
| builds | opengym-zepp | Zepp OS watch app | watch-zepp | npm, run, build | project | dichiarato | watch-zepp/package.json:9 | "build": "zeus build" | Builds the Zepp OS watch application bundle using Zeus CLI. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | :app |  | frontend/android | ./gradlew, --no-daemon, testSideloadDebugUnitTest | ci | dichiarato | .github/workflows/test.yml:530 | testSideloadDebugUnitTest | Runs Android JVM unit tests for the :app sideload debug flavor. |  |  |  |  |  |  |  | not measured |  |  |  |  | junit | unit |  | `[{"root": "frontend", "argv": ["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund"], "declared_in": ".github/workflows/test.yml:521"}, {"root": "frontend", "argv": ["npm", "run", "build:mobile"], "declared_in": ".github/workflows/test.yml:524"}]` |  |  |  |
| builds | :app | Android app | frontend/android | ./gradlew, --no-daemon, testSideloadDebugUnitTest, assembleSideloadDebug, compilePlayDebugJavaWithJavac, assembleFdroidRelease, assembleOfflineDebug, :wear:testDebugUnitTest, :wear:compileReleaseKotlin | ci | dichiarato | .github/workflows/test.yml:530 | assembleSideloadDebug | Runs JVM tests and builds sideload, Play, F-Droid, Offline Android APKs plus Wear OS in CI. |  | android |  |  |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend", "argv": ["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund"], "declared_in": ".github/workflows/test.yml:521"}, {"root": "frontend", "argv": ["npm", "run", "build:mobile"], "declared_in": ".github/workflows/test.yml:524"}]` |  |  |  |
| builds | :app | Android app | frontend/android | ./gradlew, --no-daemon, assembleSideloadRelease | ci | dichiarato | .gitlab-ci.yml:548 | assembleSideloadRelease | Builds the unsigned sideload release APK for Android. |  | android |  |  |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend", "argv": ["npm", "run", "build:mobile"], "declared_in": ".gitlab-ci.yml:543"}]` |  |  |  |
| starts | :app | Android app | frontend | npx, cap, open, android | project | dichiarato | docs/MOBILE.md:707 | npx cap open android | Opens the Capacitor Android project in Android Studio to run on an emulator or device. |  | android |  | yes |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend", "argv": ["npm", "run", "build:mobile"], "declared_in": "docs/MOBILE.md:705"}]` |  |  | yes |
| tests | :wear |  | frontend/android | ./gradlew, --no-daemon, :wear:testDebugUnitTest | ci | dichiarato | .github/workflows/test.yml:530 | :wear:testDebugUnitTest | Runs Kotlin JVM unit tests for the Wear OS companion module. |  |  |  |  |  |  |  | not measured |  |  |  |  | junit | unit |  |  |  |  |  |
| builds | :wear | Wear OS app | frontend/android | ./gradlew, --no-daemon, :wear:compileReleaseKotlin | ci | dichiarato | .github/workflows/test.yml:530 | :wear:compileReleaseKotlin | Compiles the release Kotlin sources for the Wear OS watch app. |  | android |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | App |  | frontend | ruby, ios/ci/add-asset-downloader.rb | ci | dichiarato | .github/workflows/ios.yml:99 | ruby ios/ci/add-asset-downloader.rb | Adds the background asset downloader extension target to the iOS Xcode project. |  |  | .github/workflows/ios.yml:396, .github/workflows/ios.yml:471 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | App |  | frontend | ruby, ios/ci/add-watch-app.rb | ci | dichiarato | .github/workflows/ios.yml:102 | ruby ios/ci/add-watch-app.rb | Adds the watchOS companion app target to the iOS Xcode project. |  |  | .github/workflows/ios.yml:398, .github/workflows/ios.yml:473 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | App |  | frontend | ruby, ios/ci/add-widgets.rb | ci | dichiarato | .github/workflows/ios.yml:123 | ruby ios/ci/add-widgets.rb | Adds the WidgetKit and Live Activity extension target to the iOS Xcode project. |  |  | .github/workflows/ios.yml:401, .github/workflows/ios.yml:476 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | App |  | frontend | ruby, ios/ci/add-garmin.rb | ci | dichiarato | .github/workflows/ios.yml:127 | ruby ios/ci/add-garmin.rb | Wires the Garmin Connect IQ Mobile Swift package into the iOS Xcode project. |  |  | .github/workflows/ios.yml:405, .github/workflows/ios.yml:480 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | App |  | frontend | ruby, ios/ci/add-ui-tests.rb | ci | dichiarato | .github/workflows/ios.yml:407 | ruby ios/ci/add-ui-tests.rb | Adds the AppUITests XCUITest target to the iOS Xcode project. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | App | iOS app | frontend/ios/App | xcodebuild, -workspace, App.xcworkspace, -scheme, App, -configuration, Debug, -destination, generic/platform=iOS Simulator, -derivedDataPath, build/dd, CODE_SIGNING_ALLOWED=NO, build | ci | dichiarato | .github/workflows/ios.yml:133 | xcodebuild -workspace App.xcworkspace -scheme App -configuration Debug | Builds the unsigned iOS app (plus embedded watchOS app and extensions) for the iOS Simulator. |  | ios |  |  |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend", "argv": ["npm", "run", "build:mobile"], "declared_in": ".github/workflows/ios.yml:96"}, {"root": "frontend", "argv": ["ruby", "ios/ci/add-asset-downloader.rb"], "declared_in": ".github/workflows/ios.yml:99"}, {"root": "frontend", "argv": ["ruby", "ios/ci/add-watch-app.rb"], "declared_in": ".github/workflows/ios.yml:102"}, {"root": "frontend", "argv": ["ruby", "ios/ci/add-widgets.rb"], "declared_in": ".github/workflows/ios.yml:123"}, {"root": "frontend", "argv": ["ruby", "ios/ci/add-garmin.rb"], "declared_in": ".github/workflows/ios.yml:127"}]` |  |  |  |
| starts | App | iOS app | frontend/ios/App | xcrun, simctl, launch, --console-pty, $UDID, ch.opengym.app | ci | dichiarato | .github/workflows/ios.yml:165 | xcrun simctl launch --console-pty | Launches the iOS app in a booted iOS Simulator and streams console output. |  | ios |  |  |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend/ios/App", "argv": ["xcrun", "simctl", "install", "$UDID", "build/dd/Build/Products/Debug-iphonesimulator/App.app"], "declared_in": ".github/workflows/ios.yml:151"}]` | yes |  |  |
| starts | App | Apple Watch app | frontend/ios/App | xcrun, simctl, launch, $UDID, ch.opengym.app.watchkitapp | ci | dichiarato | .github/workflows/ios.yml:244 | xcrun simctl launch "$UDID" ch.opengym.app.watchkitapp | Launches the watchOS companion app in a booted Apple Watch Simulator. |  | ios |  |  |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend/ios/App", "argv": ["xcrun", "simctl", "install", "$UDID", "$APP"], "declared_in": ".github/workflows/ios.yml:230"}]` | yes |  |  |
| starts | App | iOS app | frontend | npx, cap, open, ios | project | dichiarato | docs/MOBILE.md:708 | npx cap open ios | Opens the Capacitor iOS workspace in Xcode on macOS to run on simulator or device. |  | ios |  | yes |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend", "argv": ["npm", "run", "build:mobile"], "declared_in": "docs/MOBILE.md:705"}]` |  |  | yes |
| tests | App | iOS app | frontend/ios/App | xcodebuild, test, -workspace, App.xcworkspace, -scheme, AppUITests, -destination, id=$UDID, -retry-tests-on-failure, -test-iterations, 3, -resultBundlePath, build/ui.xcresult, CODE_SIGNING_ALLOWED=NO | ci | dichiarato | .github/workflows/ios.yml:423 | xcodebuild test -workspace App.xcworkspace -scheme AppUITests | Runs the XCUITest UI test suite against the iOS app in a booted Simulator. |  | ios |  |  |  |  |  | not measured |  |  |  |  | xcuitest | ui |  | `[{"root": "frontend", "argv": ["ruby", "ios/ci/add-ui-tests.rb"], "declared_in": ".github/workflows/ios.yml:407"}]` | yes |  |  |
| tests | WatchCore |  | frontend/ios/App/WatchCore | swift, test | ci | dichiarato | .github/workflows/ios.yml:109 | swift test | Runs Swift Package Manager unit tests for WatchCore session logic and animation codec. |  |  |  |  |  |  |  | not measured |  |  |  |  | swift test | unit |  |  |  |  |  |
| tests | GymReminderCore |  | frontend/ios/App/GymReminderCore | swift, test | ci | dichiarato | .github/workflows/ios.yml:115 | swift test | Runs Swift Package Manager unit tests for GymReminderCore geofence and no-nag rules. |  |  |  |  |  |  |  | not measured |  |  |  |  | swift test | unit |  |  |  |  |  |
| tests | CueAudioCore |  | frontend/ios/App/CueAudioCore | swift, test | ci | dichiarato | .github/workflows/ios.yml:121 | swift test | Runs Swift Package Manager unit tests for CueAudioCore rest-alert audio session ducking. |  |  |  |  |  |  |  | not measured |  |  |  |  | swift test | unit |  |  |  |  |  |
| tests | frontend/garmin |  | frontend | node, garmin/check.mjs | ci | dichiarato | .github/workflows/test.yml:187 | node garmin/check.mjs | Runs static verification of the Garmin Connect IQ Monkey C sources, localization strings, and manifest version. |  |  |  |  |  |  |  | not measured |  |  |  |  | node | unit |  |  |  |  |  |
| builds | frontend/garmin | Garmin watch app | frontend/garmin | $SDK/bin/monkeyc, -f, monkey.jungle, -d, fr265, -y, developer_key.der, -o, bin/opengym-fr265.prg, -w | project | dichiarato | docs/GARMIN.md:388 | monkeyc" -f monkey.jungle -d fr265 | Compiles the Garmin Connect IQ watch app for a target device (fr265) using the external Connect IQ SDK. |  |  |  | yes |  |  | `{"tools": [{"name": "monkeyc", "at": "docs/GARMIN.md:388"}]}` | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| tests | frontend/garmin |  | frontend/garmin | $SDK/bin/monkeyc, -f, monkey.jungle, -d, fr265, -y, developer_key.der, -o, bin/test.prg, -t | project | dichiarato | docs/GARMIN.md:392 | bin/test.prg -t | Compiles the Garmin Connect IQ Monkey C unit test binary with -t using the Connect IQ SDK. |  |  |  | yes |  |  | `{"tools": [{"name": "monkeyc", "at": "docs/GARMIN.md:392"}]}` | not measured |  |  |  |  | monkeyc | unit |  |  | yes |  |  |
| tests | frontend/garmin |  | frontend/garmin | $SDK/bin/monkeydo, bin/test.prg, fr265, -t | project | dichiarato | docs/GARMIN.md:393 | monkeydo" bin/test.prg fr265 -t | Runs the compiled Garmin Connect IQ Monkey C unit tests in the Connect IQ simulator. |  |  |  | yes |  |  | `{"tools": [{"name": "monkeydo", "at": "docs/GARMIN.md:393"}]}` | not measured |  |  |  |  | monkeydo | unit |  | `[{"root": "frontend/garmin", "argv": ["$SDK/bin/monkeyc", "-f", "monkey.jungle", "-d", "fr265", "-y", "developer_key.der", "-o", "bin/test.prg", "-t"], "declared_in": "docs/GARMIN.md:392"}]` | yes |  |  |
| tests | cloudflare |  | . | node, --test, cloudflare/worker.test.mjs | project | dichiarato | cloudflare/worker.test.mjs:1 | node --test cloudflare/worker.test.mjs | Runs unit tests for the Cloudflare Worker failover routing and homelab health checks. |  |  |  |  |  |  |  | not measured |  |  |  |  | node:test | unit |  |  |  |  |  |
| builds | cloudflare |  | . | bash, cloudflare/build.sh | project | dichiarato | cloudflare/wrangler.jsonc:2 | cloudflare/build.sh | Builds the static fallback assets staged in dist/ for the Cloudflare Worker deployment. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | frontend/garmin |  | frontend/garmin | $SDK/bin/monkeydo, bin/opengym-fr265.prg, fr265 | project | dichiarato | docs/GARMIN.md:390 | monkeydo" bin/opengym-fr265.prg fr265 | Runs the built watch app in the Connect IQ simulator. |  | desktop |  |  |  |  |  | not measured |  |  |  |  |  |  |  | `[{"root": "frontend/garmin", "argv": ["$SDK/bin/monkeyc", "-f", "monkey.jungle", "-d", "fr265", "-y", "developer_key.der", "-o", "bin/opengym-fr265.prg", "-w"], "declared_in": "docs/GARMIN.md:388"}, {"root": "frontend/garmin", "argv": ["$SDK/bin/connectiq"], "declared_in": "docs/GARMIN.md:389"}]` |  |  |  |
| starts | opengym-zepp |  | watch-zepp | npx, zeus, preview | project | dichiarato | docs/ZEPP_OS.md:132 | npx zeus preview | Builds a preview of the watch app and shows a QR code that installs it on a watch through the Zepp app. |  | desktop |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | port | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web app | frontend | npm, run, dev | proposal | proposto | Starts the API and web frontend together locally on Node without containers. | Starts gym-api on port 3000 first and then the Vite dev server which proxies /api requests to it without Docker. | yes | web |  | `[{"root": "api", "argv": ["npm", "start"], "declared_in": "api/package.json:9"}]` | `{"env": [{"name": "DATA_DIR", "at": "api/server.js:69"}, {"name": "API_TARGET", "at": "frontend/vite.config.js:10"}, {"name": "API_ORIGIN", "at": "frontend/vite.config.js:16"}]}` | api/package.json:9, frontend/package.json:7, frontend/vite.config.js:10, frontend/vite.config.js:118 | not measured |
| debug | . |  | . | node, --inspect=9229, scripts/routines/service/server.mjs | proposal | proposto | Starts the community routines HTTP server with the V8 inspector listening on port 9229. | Node's documented --inspect flag attaches a debugger to the routines HTTP server started by the Dockerfile CMD. |  |  |  |  |  | scripts/routines/service/Dockerfile:16, scripts/routines/service/server.mjs:536 | not measured |
| debug | gym-api |  | api | node, --inspect=9229, server.js | proposal | proposto | Starts gym-api with the Node V8 inspector listening on port 9229. | Node's documented --inspect flag attaches a debugger to the server.js entrypoint declared in api/package.json. |  |  |  |  |  | api/package.json:9, api/server.js:3787 | not measured |
| debug | opengym-frontend | Web app | frontend | node, --inspect=9229, ./node_modules/vite/bin/vite.js | proposal | proposto | Runs the Vite dev server with Node V8 inspector debugging on port 9229. | Node's documented --inspect flag attaches a debugger to the Vite CLI launched by npm run dev. |  | web |  |  |  | frontend/package.json:7, frontend/vite.config.js:106 | not measured |
| debug | opengym-mcp |  | mcp | node, --inspect=9229, src/http.js | proposal | proposto | Starts the Streamable HTTP MCP server with V8 inspector debugging on port 9229. | Node's documented --inspect flag attaches a debugger to the HTTP MCP server entrypoint. |  |  |  |  |  | mcp/Dockerfile:45, mcp/src/http.js:171 | not measured |
| starts | :app | Android app | frontend | npx, cap, run, android | proposal | proposto | Builds and launches the Android Capacitor app on an emulator or connected device. | Capacitor's CLI launches the synced Android project directly on an attached device or emulator without opening Android Studio. |  | android |  | `[{"root": "frontend", "argv": ["npm", "run", "build:mobile"], "declared_in": "frontend/package.json:9"}]` |  | frontend/package.json:9, docs/MOBILE.md:707 | not measured |
| starts | cloudflare |  | . | npx, wrangler, dev, -c, cloudflare/wrangler.jsonc | proposal | proposto | Starts the Cloudflare failover Worker locally via Wrangler dev. | Wrangler's local dev subcommand runs the Worker declared in cloudflare/wrangler.jsonc. |  |  |  |  |  | cloudflare/wrangler.jsonc:3, cloudflare/wrangler.jsonc:7 | not measured |
| starts | website | Marketing and docs website | website | python3, -m, http.server, 8000 | proposal | proposto | Serves the static marketing and API documentation website locally on port 8000. | website/ holds plain static HTML, CSS, JS, and images with no build step or dev server configured. |  | web | 8000 |  |  | website/index.html:1 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | HTTP listening port for gym-api (default 3000) and the community routines submit service (default 8080). | no | gym-api, . | starts | api/server.js:68, scripts/routines/service/server.mjs:28, web/nginx.conf.template:60 | no | api/server.js:68 | `[{"where": "dockerfile", "at": "api/Dockerfile:64", "how": "literal"}, {"where": "dockerfile", "at": "scripts/routines/service/Dockerfile:11", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:21", "how": "reference"}, {"where": "template", "at": ".env.example:184", "how": "literal"}, {"where": "deployment", "at": "helm/templates/configmap.yaml:8", "how": "reference"}]` |  |
| DATA_DIR | Filesystem directory storing db.json, per-user state JSON files, media, coach data, and audit logs. | no | gym-api, . | starts | api/server.js:69, api/coach/config.js:33, api/coach/jobs.js:38, api/admin-socket.js:30, scripts/routines/service/server.mjs:32 | no | api/server.js:69 | `[{"where": "compose", "at": "docker-compose.yml:22", "how": "literal"}, {"where": "dockerfile", "at": "scripts/routines/service/Dockerfile:11", "how": "literal"}, {"where": "template", "at": ".env.example:211", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:110", "how": "literal"}]` |  |
| RP_ID | WebAuthn Relying Party hostname to which user passkeys are cryptographically bound. | no | gym-api | starts | api/server.js:70 | no | api/server.js:70 | `[{"where": "template", "at": ".env.example:5", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:111", "how": "literal"}]` |  |
| ORIGIN | Public scheme and host origin used for WebAuthn, CSRF checks, OAuth metadata, and failover health probes. | no | gym-api, opengym-mcp, cloudflare | starts | api/server.js:71, mcp/src/http.js:51, cloudflare/worker.js:79 | no | api/server.js:71 | `[{"where": "template", "at": ".env.example:6", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:92", "how": "reference"}, {"where": "deployment", "at": "helm/values.yaml:112", "how": "literal"}, {"where": "deployment", "at": "cloudflare/wrangler.jsonc:22", "how": "literal"}]` |  |
| RP_NAME | Human-readable Relying Party display name shown in browser passkey prompts. | no | gym-api | starts | api/server.js:72 | no | api/server.js:72 | `[{"where": "template", "at": ".env.example:8", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:113", "how": "literal"}]` |  |
| WEB_PORT | Host port published by the nginx web container in Docker Compose. | no |  | starts | docker-compose.yml:47 | no | docker-compose.yml:47 | `[{"where": "template", "at": ".env.example:7", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:47", "how": "reference"}]` |  |
| NGINX_PORT | Container-internal listening port for the nginx reverse proxy. | no |  | starts | web/nginx.conf.template:17 | no | web/Dockerfile:89 | `[{"where": "dockerfile", "at": "web/Dockerfile:89", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:52", "how": "reference"}, {"where": "template", "at": ".env.example:182", "how": "literal"}, {"where": "deployment", "at": "helm/templates/configmap.yaml:22", "how": "reference"}]` |  |
| BACKEND | Upstream hostname of the gym-api service reached by nginx and the MCP container. | no |  | starts | web/nginx.conf.template:60, docker-compose.yml:90 | no | web/Dockerfile:90 | `[{"where": "dockerfile", "at": "web/Dockerfile:90", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:53", "how": "reference"}, {"where": "template", "at": ".env.example:183", "how": "literal"}, {"where": "deployment", "at": "helm/templates/configmap.yaml:25", "how": "literal"}]` |  |
| RESOLVER | DNS resolver address used by nginx for dynamic upstream hostname resolution. | no |  | starts | web/nginx.conf.template:59 | no | web/Dockerfile:96 | `[{"where": "dockerfile", "at": "web/Dockerfile:96", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:56", "how": "reference"}]` |  |
| CF_CONNECTING_IP | Optional nginx header mapping to pass through CF-Connecting-IP when behind Cloudflare. | no |  | starts | web/nginx.conf.template:77 | no | web/Dockerfile:101 | `[{"where": "dockerfile", "at": "web/Dockerfile:101", "how": "empty"}, {"where": "compose", "at": "docker-compose.yml:60", "how": "reference"}, {"where": "template", "at": ".env.example:153", "how": "literal"}]` | Cloudflare client IP forwarding |
| BASE_PATH | Optional URL prefix (such as /gym) when reverse-proxying openGym under a subpath. | no | gym-api, opengym-mcp | starts | api/server.js:2403, mcp/src/http.js:53, web/nginx.conf.template:13, web/05-check-base-path.sh:12 | no | web/Dockerfile:105 | `[{"where": "dockerfile", "at": "web/Dockerfile:105", "how": "empty"}, {"where": "compose", "at": "docker-compose.yml:64", "how": "reference"}, {"where": "template", "at": ".env.example:191", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:189", "how": "empty"}]` | subpath deployment |
| MEDIA_UPLOAD_MAX | Maximum HTTP request body size allowed by nginx on /api/media/ uploads. | no |  | starts | web/nginx.conf.template:136 | no | web/Dockerfile:109 | `[{"where": "dockerfile", "at": "web/Dockerfile:109", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:67", "how": "reference"}, {"where": "template", "at": ".env.example:250", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:190", "how": "empty"}]` |  |
| CONTENT_SECURITY_POLICY | Content-Security-Policy response header emitted by nginx for web responses. | no |  | starts | web/nginx.conf.template:38 | no | web/Dockerfile:121 | `[{"where": "dockerfile", "at": "web/Dockerfile:121", "how": "literal"}]` |  |
| MCP_BACKEND | Upstream hostname for nginx to proxy /mcp requests to the MCP container. | no |  | starts | web/nginx.conf.template:93 | no | web/Dockerfile:111 | `[{"where": "dockerfile", "at": "web/Dockerfile:111", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:70", "how": "reference"}]` | remote HTTP MCP proxying |
| MCP_PORT | Listening port of the Streamable HTTP MCP server (default 3100). | no | opengym-mcp | starts | mcp/src/http.js:166, web/nginx.conf.template:93 | no | mcp/src/http.js:166 | `[{"where": "dockerfile", "at": "mcp/Dockerfile:41", "how": "literal"}, {"where": "dockerfile", "at": "web/Dockerfile:112", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:89", "how": "reference"}]` | remote HTTP MCP server |
| COMPOSE_PROFILES | Docker Compose profile selector enabling optional services such as mcp. | no |  | starts | docker-compose.yml:79 | no |  | `[{"where": "template", "at": ".env.example:398", "how": "literal"}, {"where": "docs", "at": "docs/MCP_REMOTE.md:17", "how": "literal"}]` | remote HTTP MCP container |
| API_TARGET | Upstream API URL for the Vite dev proxy (default http://127.0.0.1:3000) and Docker build target name (default or coach) in Compose. | no | opengym-frontend | starts, builds | frontend/vite.config.js:10, docker-compose.yml:15 | no | frontend/vite.config.js:10 | `[{"where": "compose", "at": "docker-compose.yml:15", "how": "reference"}, {"where": "template", "at": ".env.example:279", "how": "literal"}]` |  |
| API_ORIGIN | Origin header forwarded by the Vite dev proxy to satisfy gym-api's CSRF check. | no | opengym-frontend | starts | frontend/vite.config.js:16 | no | frontend/vite.config.js:16 |  |  |
| MEDIA_TARGET | Optional remote origin proxied by Vite for /exercise-media instead of local catalogue/media. | no | opengym-frontend | starts | frontend/vite.config.js:19 | no |  |  | external exercise media proxy in dev |
| VITE_MOBILE | Build-time flag switching the frontend bundle into the Capacitor Android/iOS mobile flavor. | no | opengym-frontend | builds | frontend/vite.config.js:89, frontend/src/lib/mobile.js:20 | no |  | `[{"where": "script", "at": "frontend/package.json:9", "how": "literal"}]` | Capacitor mobile flavor |
| VITE_DEMO | Build-time flag enabling the backend-free demo build with seeded localStorage data. | no | opengym-frontend | builds | frontend/src/lib/demo.js:12 | no |  | `[{"where": "ci", "at": ".github/workflows/pages.yml:48", "how": "literal"}, {"where": "ci", "at": ".gitlab-ci.yml:806", "how": "literal"}]` | static seeded demo build |
| VITE_SEASON_CLOCK | Build-time flag enabling the QA seasonal date hook for screenshot captures. | no | opengym-frontend | builds | frontend/vite.config.js:109 | no |  |  | seasonal screenshot QA date hook |
| APP_BUILD | Optional build identifier appended to the inlined frontend application version. | no | opengym-frontend | builds | frontend/vite.config.js:104 | no |  | `[{"where": "dockerfile", "at": "web/Dockerfile:27", "how": "reference"}]` | build metadata suffix in version string |
| VITE_UMAMI_SRC | Optional Umami script URL injected into index.html when both Umami build variables are set. | no | opengym-frontend | builds | frontend/vite.config.js:42 | no |  |  | optional Umami analytics script |
| VITE_UMAMI_ID | Optional Umami site UUID paired with VITE_UMAMI_SRC at frontend build time. | no | opengym-frontend | builds | frontend/vite.config.js:43 | no |  |  | optional Umami analytics website ID |
| FIRST_USER_ADMIN | Grants admin and owner role to the first registered user on a fresh instance. | no | gym-api | starts | api/server.js:85 | no | api/server.js:85 | `[{"where": "template", "at": ".env.example:33", "how": "literal"}]` | automatic first-user admin promotion |
| ADMIN_UIDS | Comma-separated user IDs granted administrator privileges. | no | gym-api | starts | api/server.js:76 | no | api/server.js:76 | `[{"where": "template", "at": ".env.example:40", "how": "literal"}]` | explicit admin account list |
| INVITE_ONLY | Requires an admin-issued invite code for new account registrations. | no | gym-api | starts | api/server.js:77 | no | api/server.js:77 | `[{"where": "template", "at": ".env.example:47", "how": "literal"}]` | invite-code registration gate |
| ALLOW_GUEST | Controls whether visitors can use the app locally in browser guest mode without signing in. | no | gym-api | starts | api/server.js:98 | no | api/server.js:98 | `[{"where": "template", "at": ".env.example:55", "how": "literal"}]` |  |
| DEFAULT_LANG | Default locale code for new visitors and AI Coach responses. | no | gym-api | starts | api/server.js:125, api/coach/jobs.js:392 | no | api/server.js:125 | `[{"where": "template", "at": ".env.example:64", "how": "literal"}]` | default UI and Coach language |
| PASSWORD_LOGIN | Enables optional scrypt password registration and sign-in routes alongside passkeys. | no | gym-api | starts | api/server.js:102 | no | api/server.js:102 | `[{"where": "template", "at": ".env.example:74", "how": "literal"}]` | optional username/password authentication |
| TRUST_PROXY | Trusts proxy forwarding headers for client IP extraction and rate limiting. | no | gym-api | starts | api/server.js:134 | no | api/server.js:134 | `[{"where": "compose", "at": "docker-compose.yml:26", "how": "reference"}, {"where": "template", "at": ".env.example:83", "how": "literal"}]` |  |
| SESSION_DAYS | Lifetime in days for browser session cookies (default 90). | no | gym-api | starts | api/server.js:139 | no | api/server.js:139 | `[{"where": "template", "at": ".env.example:171", "how": "literal"}]` |  |
| SESSION_SAMESITE | SameSite attribute (Lax or Strict) set on session cookies. | no | gym-api | starts | api/server.js:812 | no | api/server.js:812 | `[{"where": "template", "at": ".env.example:107", "how": "literal"}]` |  |
| OIDC_ISSUER | Discovery issuer URL of the external OpenID Connect identity provider. | no | gym-api | starts | api/oidc/config.js:13 | no |  | `[{"where": "template", "at": ".env.example:91", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_CLIENT_ID | OAuth/OIDC client identifier registered with the external identity provider. | no | gym-api | starts | api/oidc/config.js:14 | no |  | `[{"where": "template", "at": ".env.example:92", "how": "literal"}]` | OpenID Connect SSO |
| OIDC_CLIENT_SECRET | Optional OIDC client secret for confidential clients (leave empty for public PKCE clients). | yes | gym-api | starts | api/oidc/config.js:33 | no |  | `[{"where": "template", "at": ".env.example:93", "how": "empty"}]` | OpenID Connect confidential client auth |
| OIDC_LABEL | Display label shown on the SSO sign-in button. | no | gym-api | starts | api/oidc/config.js:36 | no | api/oidc/config.js:36 | `[{"where": "template", "at": ".env.example:94", "how": "literal"}]` | OpenID Connect button label |
| OIDC_SCOPES | Requested OIDC scopes (default openid profile email). | no | gym-api | starts | api/oidc/config.js:22 | no | api/oidc/config.js:22 | `[{"where": "template", "at": ".env.example:95", "how": "literal"}]` | OpenID Connect scopes |
| OIDC_GROUPS_CLAIM | Claim path in the OIDC token carrying user groups. | no | gym-api | starts | api/oidc/config.js:38 | no | api/oidc/config.js:38 | `[{"where": "template", "at": ".env.example:98", "how": "literal"}]` | OIDC group claim extraction |
| OIDC_ALLOWED_GROUPS | Comma-separated OIDC groups permitted to sign in. | no | gym-api | starts | api/oidc/config.js:39 | no |  | `[{"where": "template", "at": ".env.example:99", "how": "literal"}]` | OIDC group allowlist |
| OIDC_ROLE_MAP | Mapping from OIDC group names to openGym access and admin roles. | no | gym-api | starts | api/oidc/config.js:27 | no |  | `[{"where": "template", "at": ".env.example:100", "how": "literal"}]` | OIDC group-to-role mapping |
| OIDC_ONLY | Restricts regular users to OIDC sign-in while keeping break-glass passkeys for admins. | no | gym-api | starts | api/oidc/config.js:37 | no | api/oidc/config.js:37 | `[{"where": "template", "at": ".env.example:102", "how": "literal"}]` | OIDC-only sign-in enforcement |
| OIDC_EMAIL_LINKING | Allows linking a first OIDC login to an existing profile by verified email. | no | gym-api | starts | api/oidc/config.js:41 | no | api/oidc/config.js:41 | `[{"where": "template", "at": ".env.example:103", "how": "literal"}]` | OIDC verified-email profile linking |
| OIDC_LOGOUT | Redirects sign-out to the identity provider's end_session_endpoint. | no | gym-api | starts | api/oidc/config.js:42 | no | api/oidc/config.js:42 | `[{"where": "template", "at": ".env.example:104", "how": "literal"}]` | OIDC RP-initiated logout |
| OIDC_TOKEN_AUTH | Client authentication method (basic or post) for the OIDC token exchange. | no | gym-api | starts | api/oidc/config.js:26 | no | api/oidc/config.js:26 | `[{"where": "template", "at": ".env.example:105", "how": "literal"}]` | OIDC token endpoint auth method |
| OIDC_REDIRECT_URI | Override for the OIDC callback URI when running under a subpath. | no | gym-api | starts | api/oidc/config.js:24 | no | api/oidc/config.js:24 | `[{"where": "template", "at": ".env.example:106", "how": "empty"}]` | custom OIDC callback URL |
| AUDIT_LOG | Enables or disables writing security and administrative events to audit.log. | no | gym-api | starts | api/server.js:1077 | no | api/server.js:1077 | `[{"where": "template", "at": ".env.example:120", "how": "literal"}]` |  |
| AUDIT_MAX | Maximum number of events retained in audit.log (default 5000). | no | gym-api | starts | api/server.js:1078 | no | api/server.js:1078 | `[{"where": "template", "at": ".env.example:125", "how": "literal"}]` |  |
| AUDIT_DAYS | Retention window in days for audit.log entries (default 90). | no | gym-api | starts | api/server.js:1079 | no | api/server.js:1079 | `[{"where": "template", "at": ".env.example:126", "how": "literal"}]` |  |
| AUDIT_IP | Controls whether client IP addresses are omitted (off), masked (net), or recorded in full in audit.log. | no | gym-api | starts | api/server.js:1080 | no | api/server.js:1081 | `[{"where": "template", "at": ".env.example:132", "how": "literal"}]` |  |
| MEDIA_UPLOADS | Enables or disables user-uploaded exercise images, videos, and custom audio. | no | gym-api | starts | api/media.js:72 | no | api/media.js:72 | `[{"where": "template", "at": ".env.example:219", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:139", "how": "empty"}]` |  |
| MEDIA_QUOTA_MB | Per-user storage quota in megabytes for uploaded media. | no | gym-api | starts | api/media.js:73 | no | api/media.js:73 | `[{"where": "template", "at": ".env.example:227", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:148", "how": "empty"}]` |  |
| MEDIA_IMAGE_MAX_MB | Maximum upload size in megabytes for static images. | no | gym-api | starts | api/media.js:74 | no | api/media.js:74 | `[{"where": "template", "at": ".env.example:228", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:149", "how": "empty"}]` |  |
| MEDIA_GIF_MAX_MB | Maximum upload size in megabytes for animated GIFs. | no | gym-api | starts | api/media.js:75 | no | api/media.js:75 | `[{"where": "template", "at": ".env.example:229", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:150", "how": "empty"}]` |  |
| MEDIA_VIDEO_MAX_MB | Maximum upload size in megabytes for exercise videos. | no | gym-api | starts | api/media.js:76 | no | api/media.js:76 | `[{"where": "template", "at": ".env.example:230", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:151", "how": "empty"}]` |  |
| MEDIA_VIDEO_MAX_SEC | Maximum allowed duration in seconds for uploaded exercise videos. | no | gym-api | starts | api/media.js:77 | no | api/media.js:77 | `[{"where": "template", "at": ".env.example:231", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:152", "how": "empty"}]` |  |
| MEDIA_AUDIO_MAX_MB | Maximum upload size in megabytes for custom rest-timer WAV audio. | no | gym-api | starts | api/media.js:78 | no | api/media.js:78 | `[{"where": "template", "at": ".env.example:232", "how": "literal"}]` |  |
| MEDIA_GC_GRACE_DAYS | Grace period in days before unreferenced user media files are garbage-collected. | no | gym-api | starts | api/media.js:79 | no | api/media.js:79 | `[{"where": "template", "at": ".env.example:237", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:153", "how": "empty"}]` |  |
| MEDIA_UPLOADS_PER_HOUR | Per-user hourly rate limit on media uploads. | no | gym-api | starts | api/media.js:80 | no | api/media.js:80 | `[{"where": "template", "at": ".env.example:244", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:154", "how": "empty"}]` |  |
| MEDIA_MIN_FREE_MB | Minimum free disk space in megabytes required before accepting media uploads. | no | gym-api | starts | api/media.js:81 | no | api/media.js:81 | `[{"where": "template", "at": ".env.example:245", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:155", "how": "empty"}]` |  |
| VAPID_SUBJECT | Contact mailto: or https: subject passed to web-push VAPID details. | no | gym-api | starts | api/server.js:295 | no | api/server.js:295 | `[{"where": "template", "at": ".env.example:262", "how": "literal"}]` | Web Push VAPID contact URI |
| COACH_DISABLED | Hard kill-switch disabling the server-side AI Coach feature. | no | gym-api | starts | api/coach/config.js:46 | no | api/coach/config.js:46 | `[{"where": "template", "at": ".env.example:285", "how": "literal"}]` |  |
| COACH_CREDENTIAL_DIR | Directory storing provider CLI credentials outside DATA_DIR (default /coach-auth). | no | gym-api | starts | api/coach/config.js:45 | no | api/coach/config.js:45 |  | AI Coach CLI runtime credential storage |
| COACH_JOB_TIMEOUT_MS | Maximum execution time in milliseconds for an AI Coach generation job. | no | gym-api | starts | api/coach/jobs.js:44 | no | api/coach/jobs.js:44 | `[{"where": "template", "at": ".env.example:294", "how": "literal"}]` |  |
| COACH_EFFORT | Optional reasoning effort level passed to the Claude Agent SDK adapter. | no | gym-api | starts | api/coach/adapters/claude.js:60 | no |  | `[{"where": "template", "at": ".env.example:302", "how": "literal"}]` | Claude Agent SDK reasoning effort |
| COACH_CHATGPT_PLAN | Enables the preview ChatGPT plan OAuth sign-in flow for AI Coach. | no | gym-api | starts | api/coach/chatgpt-plan.js:37 | no | api/coach/chatgpt-plan.js:37 | `[{"where": "template", "at": ".env.example:310", "how": "literal"}]` | ChatGPT subscription OAuth preview in AI Coach |
| FIXTURE_MODE | Selects the in-repo deterministic fixture adapter when testing AI Coach flows. | no | gym-api | tests | api/coach/adapters/index.js:42, api/coach/fixture-cli.mjs:14 | no |  |  | deterministic AI Coach test fixture adapter |
| INTEGRATIONS | Comma-separated list of enabled outbound workout integrations (webhook, strava). | no | gym-api | starts | api/integrations/index.js:35 | no |  | `[{"where": "template", "at": ".env.example:324", "how": "literal"}]` | webhook and Strava workout integrations |
| INTEGRATIONS_ALLOW_LAN | Permits outbound integration webhooks to reach private LAN addresses. | no | gym-api | starts | api/integrations/index.js:47 | no | api/integrations/index.js:47 | `[{"where": "template", "at": ".env.example:333", "how": "literal"}]` | LAN webhook targets |
| ALLOWED_PRIVATE_IPS | Comma-separated CIDR ranges exempted from the SSRF private-network guard. | no | gym-api | starts | api/net-guard.js:24 | no |  |  | SSRF allowlist for specific private CIDRs |
| STRAVA_CLIENT_ID | Strava OAuth application client ID for workout uploads. | no | gym-api | starts | api/integrations/providers/strava.js:130 | no |  | `[{"where": "template", "at": ".env.example:341", "how": "empty"}]` | Strava OAuth activity sync |
| STRAVA_CLIENT_SECRET | Strava OAuth application client secret paired with STRAVA_CLIENT_ID. | yes | gym-api | starts | api/integrations/providers/strava.js:131 | no |  | `[{"where": "template", "at": ".env.example:342", "how": "empty"}]` | Strava OAuth activity sync |
| LIBRARY | Enables the instance-level community library for sharing plans, exercises, and media. | no | gym-api | starts | api/library/config.js:20 | no | api/library/config.js:20 | `[{"where": "template", "at": ".env.example:350", "how": "literal"}]` | instance community sharing library |
| SHARING | Legacy/override toggle that can switch off community library sharing even when LIBRARY=on. | no | gym-api | starts | api/library/config.js:20 | no | api/library/config.js:20 |  | community library kill-switch |
| SHARE_REVIEW | Requires administrator approval before newly shared library items become visible. | no | gym-api | starts | api/library/config.js:31 | no | api/library/config.js:31 | `[{"where": "template", "at": ".env.example:351", "how": "literal"}]` | admin review queue for shared items |
| SHARE_PERSONAL_MEDIA | Permits users to submit personal workout and progress photos to the moderated library. | no | gym-api | starts | api/library/config.js:21 | no | api/library/config.js:21 | `[{"where": "template", "at": ".env.example:352", "how": "literal"}, {"where": "deployment", "at": "helm/values.yaml:146", "how": "empty"}]` | sharing workout and progress photos |
| SHARE_TYPES | Comma-separated subset of item types permitted in the community library. | no | gym-api | starts | api/library/config.js:23 | no | api/library/config.js:23 |  | allowed community library item types |
| SHARE_QUOTA_MB | Per-user storage quota in megabytes for shared library items. | no | gym-api | starts | api/library/config.js:33 | no | api/library/config.js:33 | `[{"where": "template", "at": ".env.example:353", "how": "literal"}]` |  |
| SHARE_VIDEO_MAX_MB | Maximum video size in megabytes for shared library items. | no | gym-api | starts | api/library/config.js:34 | no | api/library/config.js:34 | `[{"where": "template", "at": ".env.example:354", "how": "literal"}]` |  |
| SHARE_AUTOHIDE_REPORTS | Number of user reports that automatically hides a shared library item. | no | gym-api | starts | api/library/config.js:40 | no | api/library/config.js:40 | `[{"where": "template", "at": ".env.example:355", "how": "literal"}]` |  |
| TRAINERS | Enables trainer roles, member invitations, and consented training-data sharing. | no | gym-api | starts | api/server.js:105 | no | api/server.js:105 | `[{"where": "template", "at": ".env.example:362", "how": "literal"}]` | trainer-member coaching and consent sharing |
| TRAINERS_LEAD_ACCESS | Controls lead-trainer visibility mode (row, mirror, or none). | no | gym-api | starts | api/server.js:108 | no | api/server.js:108 | `[{"where": "template", "at": ".env.example:363", "how": "literal"}]` |  |
| SHARE_LOG_DAYS | Retention period in days for trainer/member data-access logs. | no | gym-api | starts | api/server.js:219 | no | api/server.js:219 | `[{"where": "template", "at": ".env.example:364", "how": "literal"}]` |  |
| ADMIN_DATA_VIEW | Permits administrators to inspect member training data when explicitly opted in. | no | gym-api | starts | api/server.js:111 | no | api/server.js:111 | `[{"where": "template", "at": ".env.example:376", "how": "literal"}]` | administrator read-only access to member data |
| NUTRITION_SOURCE | Selects the external nutrition data source implementation (opennutrition). | no | gym-api | starts | api/sources/nutrition.js:83 | no |  | `[{"where": "template", "at": ".env.example:369", "how": "literal"}]` | openNutrition daily summary integration |
| NUTRITION_URL | Base URL of the sister openNutrition server instance. | no | gym-api | starts | api/sources/nutrition.js:83 | no |  | `[{"where": "template", "at": ".env.example:370", "how": "literal"}]` | openNutrition daily summary integration |
| HEVY_API_KEY | Hevy Pro API key used only when regenerating the exercise template ID map. | yes | . | prepares | scripts/build-hevy-id-map.mjs:30 | no |  | `[{"where": "template", "at": ".env.example:382", "how": "empty"}]` | regenerating Hevy exercise ID mapping |
| API_TOKENS | Enables or disables user-created scoped API tokens (ogt_). | no | gym-api | starts | api/server.js:1287 | no | api/server.js:1287 | `[{"where": "template", "at": ".env.example:390", "how": "literal"}]` |  |
| TOKEN_READS_PER_MIN | Per-token rate limit on read API calls per minute (default 120). | no | gym-api | starts | api/server.js:1293 | no | api/server.js:1293 | `[{"where": "template", "at": ".env.example:391", "how": "literal"}]` |  |
| TOKEN_WRITES_PER_HOUR | Per-token rate limit on write API calls per hour (default 60). | no | gym-api | starts | api/server.js:1294 | no | api/server.js:1294 | `[{"where": "template", "at": ".env.example:392", "how": "literal"}]` |  |
| MCP | Enables OAuth 2.1 authorization endpoints for remote MCP connectors and shows the /mcp URL in Settings. | no | gym-api | starts | api/server.js:1288 | no | api/server.js:1288 | `[{"where": "template", "at": ".env.example:399", "how": "literal"}, {"where": "docs", "at": "docs/MCP_REMOTE.md:18", "how": "literal"}]` | MCP OAuth authorization server and Settings URL display |
| ADMIN_SOCKET_DIR | Directory for the local Unix admin recovery socket (defaults to DATA_DIR). | no | gym-api | starts, tests | api/admin-socket.js:29 | no | api/admin-socket.js:30 |  |  |
| REMINDER_TICK_MS | Polling interval in milliseconds for scheduled push reminder ticks (default 10000). | no | gym-api | starts, tests | api/server.js:456 | no | api/server.js:456 |  |  |
| STATE_CACHE_TTL_MS | In-memory TTL in milliseconds for cached per-user state files. | no | gym-api | starts, tests | api/server.js:477 | no | api/server.js:477 |  |  |
| BODY_TIMEOUT_MS | Request body read timeout in milliseconds (default 300000). | no | gym-api | starts, tests | api/server.js:3660 | no | api/server.js:3660 |  |  |
| OAUTH_ANON_PER_MIN | Per-IP rate limit per minute on unauthenticated MCP OAuth client registration and authorization starts. | no | gym-api | starts, tests | api/server.js:2431 | no | api/server.js:2431 |  |  |
| OPENGYM_API_URL | Internal base URL of gym-api called by the Streamable HTTP MCP server. | no | opengym-mcp | starts | mcp/src/http.js:44 | no | mcp/src/http.js:44 | `[{"where": "dockerfile", "at": "mcp/Dockerfile:42", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:90", "how": "reference"}]` |  |
| MCP_PATH | HTTP route path served by the Streamable HTTP MCP server (default /mcp). | no | opengym-mcp | starts | mcp/src/http.js:45 | no | mcp/src/http.js:171 |  |  |
| MCP_ALLOWED_ORIGINS | Comma-separated browser Origin values accepted by the HTTP MCP server. | no | opengym-mcp | starts | mcp/src/http.js:46 | no | mcp/src/http.js:46 |  |  |
| OPENGYM_SOURCE | Forces the stdio MCP server backend mode to api or data. | no | opengym-mcp | starts | mcp/src/index.js:20 | no |  |  |  |
| OPENGYM_DATA | Path to a local openGym data directory read directly by the stdio MCP server. | no | opengym-mcp | starts | mcp/src/index.js:20, mcp/src/state.js:9 | no | mcp/src/state.js:9 |  |  |
| OPENGYM_UID | User profile ID selected by the stdio MCP server when multiple profiles exist in OPENGYM_DATA. | no | opengym-mcp | starts | mcp/src/state.js:57 | no |  |  | selecting one user profile when OPENGYM_DATA has multiple |
| OPENGYM_URL | Public base URL of an openGym instance used by the stdio MCP server. | no | opengym-mcp | starts | mcp/src/api-client.js:55, mcp/src/index.js:20 | no |  |  | remote API access and workout logging from stdio MCP |
| OPENGYM_TOKEN | Scoped ogt_ API token authenticating the stdio MCP server against OPENGYM_URL. | yes | opengym-mcp | starts | mcp/src/api-client.js:56, mcp/src/index.js:20 | no |  |  | remote API access and workout logging from stdio MCP |
| CF_API_TOKEN | Cloudflare API token allowing the failover Worker cron to toggle the opengym.ch/* route. | yes | cloudflare | starts, release | cloudflare/worker.js:80 | yes |  | `[{"where": "deployment", "at": "cloudflare/wrangler.jsonc:4", "how": "secret"}]` |  |
| ZONE_ID | Cloudflare DNS zone ID managed by the failover Worker. | no | cloudflare | starts, release | cloudflare/worker.js:80 | yes | cloudflare/wrangler.jsonc:19 | `[{"where": "deployment", "at": "cloudflare/wrangler.jsonc:19", "how": "literal"}]` |  |
| ROUTE_PATTERN | Cloudflare Worker route pattern toggled during homelab failover. | no | cloudflare | starts, release | cloudflare/worker.js:77 | no | cloudflare/wrangler.jsonc:20 | `[{"where": "deployment", "at": "cloudflare/wrangler.jsonc:20", "how": "literal"}]` |  |
| SCRIPT_NAME | Cloudflare Worker script name attached to the failover route. | no | cloudflare | starts, release | cloudflare/worker.js:78 | no | cloudflare/wrangler.jsonc:21 | `[{"where": "deployment", "at": "cloudflare/wrangler.jsonc:21", "how": "literal"}]` |  |
| SITE_BASE | URL base prefix served by the community routines submit service (default /routines/). | no | . | starts | scripts/routines/service/server.mjs:26 | no | scripts/routines/service/server.mjs:26 |  |  |
| SITE_DIR | Optional directory of built static routines site files served by the routines service. | no | . | starts | scripts/routines/service/server.mjs:31 | no | scripts/routines/service/server.mjs:31 |  | serving built static routines directory |
| CATALOGUE | Path to catalogue-lite.json used to validate routine exercise references. | no | . | starts | scripts/routines/service/server.mjs:33 | no | scripts/routines/service/Dockerfile:11 | `[{"where": "dockerfile", "at": "scripts/routines/service/Dockerfile:11", "how": "literal"}]` |  |
| ENV_LABEL | Optional environment label (such as STAGING) tagged onto Telegram notifications. | no | . | starts | scripts/routines/service/server.mjs:34 | no | scripts/routines/service/server.mjs:34 |  | staging label in Telegram moderation messages |
| PUBLIC_ORIGIN | Public site origin used in links generated by the community routines submit service. | no | . | starts | scripts/routines/service/server.mjs:35 | no | scripts/routines/service/server.mjs:35 |  |  |
| TELEGRAM_BOT_TOKEN | Telegram Bot API token used by the routines submit service to send moderation prompts. | yes | . | starts | scripts/routines/service/server.mjs:36 | no |  |  | Telegram moderation notifications and approve/reject callbacks |
| TELEGRAM_CHAT_ID | Telegram chat ID receiving routine submission moderation messages. | no | . | starts | scripts/routines/service/server.mjs:37 | no |  |  | Telegram moderation target chat |
| TELEGRAM_POLL | Set to 0 to disable Telegram long-polling in the routines submit service. | no | . | starts | scripts/routines/service/server.mjs:43 | no | scripts/routines/service/server.mjs:43 |  |  |
| GITHUB_TOKEN | GitHub API token used by the routines submit service to commit approved routines to the inbox branch. | yes | . | starts | scripts/routines/service/server.mjs:38 | no |  |  | automated GitHub branch commits for approved routines |
| GITHUB_REPO | Target GitHub repository (owner/name) receiving approved community routine commits. | no | . | starts | scripts/routines/service/server.mjs:39 | no | scripts/routines/service/server.mjs:39 |  |  |
| GITHUB_BRANCH | Staging branch name (default routines-inbox) where approved routines are committed before manual PR creation. | no | . | starts | scripts/routines/service/server.mjs:40 | no | scripts/routines/service/server.mjs:40 |  |  |
| GITHUB_BASE | Base branch (default main) from which GITHUB_BRANCH is created if it does not yet exist. | no | . | starts | scripts/routines/service/server.mjs:41 | no | scripts/routines/service/server.mjs:41 |  |  |
| CWEBP | Executable name or path of cwebp used to transcode uploaded routine cover images. | no | . | starts | scripts/routines/service/server.mjs:42 | no | scripts/routines/service/server.mjs:42 |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gym-api | Web app | certificate | Sign in with passkey | Primary WebAuthn passkey sign-in and self-registration (note guest mode via ALLOW_GUEST allows local browser use without signing in). | frontend/src/views/Login.jsx:143 | api/server.js:2721 | `{"from": "registration", "env": [], "at": "api/server.js:2640"}` | Passkey registration and sign-in, Multi-device training state synchronization, Administrator dashboard user, invite, audit, and Coach setup |  |
| gym-api | Web app | form | <form onSubmit={submit} | Optional username/email and scrypt password sign-in offered when PASSWORD_LOGIN=1 is enabled. | frontend/src/components/PasswordAuth.jsx:125 | api/server.js:1612 | `{"from": "registration", "env": [], "at": "api/server.js:1657"}` | Password registration and sign-in |  |
| gym-api | Web app | external provider | 'GET /api/oidc/start' | Optional OpenID Connect PKCE single sign-on enabled when OIDC_ISSUER and OIDC_CLIENT_ID are configured. | api/oidc/routes.js:137 | api/oidc/routes.js:117 | `{"from": "external", "env": ["OIDC_ISSUER", "OIDC_CLIENT_ID", "OIDC_CLIENT_SECRET"]}` | OpenID Connect single sign-on | OpenID Connect provider |
| gym-api | Android app | token | 'POST /api/pair/redeem' | One-time pairing code redeemed by the Android mobile app for a renewable bearer session token. | api/server.js:2857 | api/server.js:766 | `{"from": "registration", "env": [], "at": "api/server.js:2837"}` | Mobile device and watch pairing, Multi-device training state synchronization |  |
| gym-api | iOS app | token | 'POST /api/pair/redeem' | One-time pairing code redeemed by the iOS mobile app for a renewable bearer session token. | api/server.js:2857 | api/server.js:766 | `{"from": "registration", "env": [], "at": "api/server.js:2837"}` | Mobile device and watch pairing, Multi-device training state synchronization |  |
| gym-api |  | token | 'POST /api/tokens' | Scoped ogt_ personal API token (created in Settings or minted via OAuth 2.1 PKCE) authenticating external MCP clients and calendar feeds. | api/server.js:2971 | api/server.js:1316 | `{"from": "registration", "env": ["OPENGYM_TOKEN"], "at": "api/server.js:2971"}` | MCP connector OAuth authorization, MCP assistant training read and workout logging |  |
| gym-api | Zepp OS watch app | token | 'POST /api/watch/redeem' | Watch-scoped bearer token redeemed from a pairing code to sync snapshots and workout events with the Zepp OS watch app. | api/server.js:2887 | api/server.js:2945 | `{"from": "registration", "env": [], "at": "api/server.js:2880"}` | Zepp OS watch relay workout sync |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Documentation, marketing screenshots, and store metadata folders (docs/, assets/, fastlane/) are not runtime nodes. | They contain Markdown guides, README banners/screenshots, and Fastlane Android store listings rather than executable code. |
| iOS app extensions (Watch, WatchWidgets, OpenGymWidgets, AnimationPacksDownloader) and the closed-source Garmin Connect IQ Swift package are not statically declared in App.xcodeproj/project.pbxproj. | They are injected into the Xcode project during CI or release builds by Ruby scripts under frontend/ios/ci/add-*.rb. |
| Full-resolution (240 px and 360 px) exercise animations and mobile release signing keys are absent from the repository. | By licence (catalogue/media/NOTICE.md) only 180 px media are tracked in git; larger packs and release signing run on a separate release machine outside this repository. |
| Production homelab deployment orchestration for opengym.ch (nginx/Traefik configs and routines-staging compose file) lives outside this repository. | scripts/routines/service/README.md documents that live routing and secrets reside in a separate homelab repository. |
| No payment or subscription processing exists in the codebase. | openGym is self-hosted AGPL software with only static external donation links (Buy Me a Coffee, Ko-fi) in README, website, and Settings. |

### Of the graph

| what | class |
| --- | --- |
| 1,095 test files exist across 13 suites (893 frontend/src, 5 frontend/scripts, 131 api/test, 8 mcp/test, 4 watch-zepp/test, 19 Android :app, 8 Wear OS :wear, 22 iOS Swift packages, 1 XCUITest, 1 Garmin CoreTest, 1 routines, 1 catalogue, 1 cloudflare); entry_points.test lists representative entries per suite instead of all 1,095 files. | not_enumerated_by_scale |
| 12 API routes have no caller inside the repository: 8 MCP OAuth discovery/authorize/register/token/revoke routes (called by external assistants such as Claude/ChatGPT/Gemini), GET /api/calendar/{token}.ics (called by external calendar apps), GET /api/oidc/callback and GET /api/integrations/oauth/callback (called via provider browser redirects), and GET /api/coach/account (documented in OpenAPI with no frontend caller). | no_caller_in_repository |
| POST /mcp and GET /mcp/health (mcp/src/http.js) are proxied by web/nginx.conf.template and called by external MCP clients and container healthchecks rather than in-repo frontend code. | no_caller_in_repository |
| GET /routines/api/health (scripts/routines/service/server.mjs:511) is called only by scripts/routines/service/Dockerfile:15 healthcheck. | no_caller_in_repository |
| Cross-package relative imports (frontend/src importing ../../../api/coach/core/* and mcp/src importing frontend/src/lib/* and api/coach/core/*) do not appear in any package.json dependency list. | undeclared_cross_module_import |
| Dynamic route matching for BASE_PATH-prefixed /.well-known/* documents (api/server.js:2442) and nginx BASE_PATH stripping (web/nginx.conf.template:13) rewrite request paths at runtime. | dynamic_url |
| iOS extensions (Watch, WatchWidgets, OpenGymWidgets, AnimationPacksDownloader, AppUITests) and the Garmin Connect IQ Swift package are injected into App.xcodeproj at CI/build time by frontend/ios/ci/add-*.rb. | generated_build_targets |
| Client-to-native Capacitor plugin calls (WatchBridge, HealthConnect, AppleHealth, WidgetBridge, LiveActivity, GymReminder, RestAlert, NfcTags, OidcBrowser) cross JS-to-Java/Swift bridges by plugin name strings rather than static imports. | dynamic_dispatch |
| Over 70 optional environment variables tune media quotas, library caps, audit retention, OIDC claims, and Coach timeouts; config lists the primary architectural keys while commands.json enumerates the complete environment catalog. | not_enumerated_by_scale |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| :wear | No local start command is declared for the Wear OS app. | CI only tests and compiles :wear (:wear:testDebugUnitTest, :wear:compileReleaseKotlin); launching requires an Android Wear emulator or watch paired via Android Studio. | not_started |
| :wear | Wear OS app has no automated UI test suite. | Only JVM unit tests (:wear:testDebugUnitTest) exist under frontend/android/wear. | no_ui_tests |
| :wear | No command-line debug command for the Wear OS module. | Debugging runs through Android Studio / ADB JDWP rather than a declared CLI command. | no_debug |
| :app | Android app has no automated UI test suite declared in the repository. | Only JVM unit tests (testSideloadDebugUnitTest) and manual emulator scripts (scripts/android/gym-reminder-emulator.sh) exist. | no_ui_tests |
| :app | No CLI debug command for the Android app. | Native Android debugging uses Android Studio / ADB attach rather than a declared script. | no_debug |
| App | The Xcode App target itself has no unit test target. | Swift unit tests live in the three local SwiftPM libraries (WatchCore, GymReminderCore, CueAudioCore), while App runs XCUITest UI tests. | no_unit_tests |
| App | Apple Watch app has no automated UI test suite. | AppUITests (XCUITest) drives the iOS app only; watchOS simulator jobs in ios.yml capture demo screenshots rather than running UI assertions. | no_ui_tests |
| App | No CLI debug command for the iOS / watchOS Xcode app. | Debugging runs via Xcode/LLDB rather than a declared command. | no_debug |
| WatchCore | No debug start command for WatchCore. | WatchCore is a library tested via swift test. | no_debug |
| GymReminderCore | No debug start command for GymReminderCore. | GymReminderCore is a library tested via swift test. | no_debug |
| CueAudioCore | No debug start command for CueAudioCore. | CueAudioCore is a library tested via swift test. | no_debug |
| opengym-zepp | Zepp OS watch app has no automated UI tests. | Only Node unit tests under watch-zepp/test/ exist. | no_ui_tests |
| opengym-zepp | No debug command declared for the Zepp OS watch app. | Zepp OS apps are debugged inside the external Zepp Simulator / Zeus dev environment. | no_debug |
| frontend/garmin | Garmin watch app has no automated UI tests. | Only the static checker (frontend/garmin/check.mjs) and Monkey C unit test compilation are documented. | no_ui_tests |
| frontend/garmin | No debug command declared for the Garmin Connect IQ watch app. | Connect IQ debugging requires the external Garmin SDK simulator and developer key. | no_debug |
| opengym-frontend | Web app has no browser E2E/UI test suite (such as Playwright or Cypress). | Frontend tests run under Vitest with happy-dom (unit and component tests), while real UI automation only covers the iOS XCUITest suite. | no_ui_tests |
| opengym-frontend | Vite dev and preview ports are not declared in frontend/vite.config.js or frontend/package.json. | npm run dev and npm run preview rely on Vite's built-in defaults (5173 and 4173). | port_not_declared |
| cloudflare | Local Wrangler dev port is not declared in cloudflare/wrangler.jsonc. | Wrangler chooses its default local dev port when running the failover Worker locally. | port_not_declared |
| cloudflare | No debug command declared for the Cloudflare Worker. | The Worker runs in Wrangler's workerd runtime without a declared attach configuration. | no_debug |
| website | Marketing and docs website has no automated test suite. | website/ contains static HTML, CSS, JS, and images (with website/api.html checked by root scripts/build-api-docs.mjs --check). | no_tests |
| website | Marketing and docs website has no automated UI tests. | No browser test runner targets website/. | no_ui_tests |
| website | No debug command for the static marketing website. | website/ is static files with no server-side runtime. | no_debug |
| opengym-frontend | Validation and maintenance scripts outside the five command kinds: check:native-localizations, check-season-clock.mjs, bundle-size.mjs, check-locales.mjs, check-source-strings.mjs, app-icons.mjs. | These scripts lint locales, check bundle size, verify build invariants, or regenerate icons rather than test/start/build/prepare/debug. | other_kind |
| gym-api | Operational and check scripts outside the five command kinds: api/scripts/check-core-loadable.mjs and api/recover.js. | check-core-loadable.mjs verifies ESM loadability and recover.js is a local admin account recovery CLI. | other_kind |
| opengym-mcp | Static verification script outside the five command kinds: npm run check:node-loadable. | Checks that MCP modules load under bare Node without Vite transforms. | other_kind |
| . | Validation, auditing, and release scripts outside the five command kinds: scripts/catalogue/validate.mjs, scripts/catalogue/check-media.mjs, scripts/catalogue/media-hashes.mjs, scripts/routines/validate.mjs, scripts/ci/test-audit.mjs, scripts/ci/test-report.mjs, scripts/build-hevy-id-map.mjs, scripts/android/check-fdroid.sh, scripts/android/check-offline.sh, scripts/android/build-release.sh. | These scripts perform static policy checks, CI report aggregation, data regeneration, or release signing rather than core dev/test commands. | other_kind |
| opengym-zepp | Localization helper script outside the five command kinds: npm run strings (node zepp-strings.mjs). | Synchronizes Zepp OS watch translation strings. | other_kind |
| cloudflare | Deployment command outside the five command kinds: npx wrangler deploy -c cloudflare/wrangler.jsonc. | Deploys the failover Worker to Cloudflare Workers production. | other_kind |
| gym-api | Live external provider testing requires third-party accounts or keys for OIDC providers, Strava OAuth, AI Coach providers (Anthropic, OpenAI, Gemini, OpenRouter), and WebDAV backup servers. | The repository's automated tests mock these externals or use FIXTURE_MODE; real end-to-end runs need external credentials not committed to the repo. | external_account_required |
| . | Live operation of the routines submit service and Hevy ID map generator requires Telegram Bot, GitHub, and Hevy API credentials. | TELEGRAM_BOT_TOKEN, GITHUB_TOKEN, and HEVY_API_KEY are external credentials supplied at runtime. | external_account_required |
| cloudflare | Deploying or executing failover route toggles requires a real Cloudflare account and CF_API_TOKEN. | CF_API_TOKEN is stored as a Cloudflare Workers dashboard secret. | external_account_required |
| frontend/garmin | Garmin Connect IQ SDK (monkeyc, device compiler manifests) and developer_key.der live outside the repository. | Garmin's SDK is proprietary and installed separately; CI runs only the SDK-free static checker. | outside_repository |
| :app | Android release keystore, Play Store upload credentials, and full-resolution licensed Gym Visual exercise media packs live outside the repository. | Signing keys and licensed HD animations are excluded from the public checkout (docs/MOBILE.md, docs/APP_STORES.md). | outside_repository |
| App | Apple Developer signing certificates, App Store Connect / TestFlight credentials, and the closed-source Garmin Connect IQ Mobile Swift package live outside the repository. | iOS CI builds unsigned Simulator artifacts and fetches the Garmin Mobile SDK externally. | outside_repository |
| opengym-zepp | Previewing the Zepp OS watch app on a watch requires a Zepp developer account login. | docs/ZEPP_OS.md:132 says npx zeus preview needs a Zepp developer account login. | external_account_required |
