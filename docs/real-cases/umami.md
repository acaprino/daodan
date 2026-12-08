# Umami (`umami`)

Written by `python tests/references/case_pages.py` from the references in `examples/umami/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/umami-software/umami |
| commit | b18d5144dfe7342edeeca6f61d13ba3baabed9ad |
| licence | MIT |
| why | Next.js analytics app in a pnpm workspace with two library packages; most data services exist only as environment variables and client packages |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 156 |
| flows | 104 |
| flow steps | 316 |
| modules | 3 |
| entry points | 404 |
| routes joined to callers | 234 |
| external calls | 17 |
| stores | 54 |
| declared commands | 72 |
| proposed commands | 2 |
| environment variables | 95 |
| of which secret | 18 |
| logins | 12 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Umami | altro |  |  |  | An open-source web and product analytics platform: a tracker for websites, a collection server, dashboards and shared reports. | . | `[{"at": "package.json:4", "has": "web and product analytics platform"}]` |  |  |  |  |  |  |
| Account user | attore | external |  |  | A person with an Umami account who looks at websites, links, pixels and boards. |  | `[{"at": "src/app/login/LoginForm.tsx:22", "has": "useUpdateQuery('/auth/login')"}]` | src/app/login/LoginForm.tsx:22, src/app/(main)/App.tsx:55 |  |  |  |  |  |
| Administrator | attore | external |  |  | The person with the admin role, who manages users, teams, websites and the security policy. |  | `[{"at": "src/lib/auth.ts:163", "has": "user.isAdmin = user.role === ROLES.admin"}]` | src/app/(main)/admin/AdminNav.tsx:19, src/lib/auth.ts:163 |  |  |  |  |  |
| Website visitor | attore | external |  |  | A person who visits a website that carries the tracker, follows a tracked link or loads a tracking pixel. |  | `[{"at": "src/tracker/index.ts:476", "has": "fetch(endpoint"}]` | src/tracker/index.ts:476, src/app/(collect)/q/[slug]/route.ts:11 |  |  |  |  |  |
| Share viewer | attore | external |  |  | A person without an account who opens a share link. |  | `[{"at": "src/app/api/share/[slug]/route.ts:122", "has": "getShareByCode(slug)"}]` | src/app/share/ShareProvider.tsx:58, src/app/share/[slug]/layout.tsx:12, src/app/api/share/[slug]/route.ts:119 |  |  |  |  |  |
| Operator | attore | external |  |  | The person who installs, builds and runs an Umami server. |  | `[{"at": "README.md:26", "has": "Installing from Source"}]` | README.md:26, docker-compose.yml:4 |  |  |  |  |  |
| Maintainer | attore | external |  |  | A person who works on the repository and releases it. |  | `[{"at": ".github/workflows/cd.yml:7", "has": "workflow_dispatch"}]` | CONTRIBUTING.md:25, .github/workflows/cd.yml:3 |  |  |  |  |  |
| API developer | attore | external |  |  | A programmer who calls the Umami API with the published client. |  | `[{"at": "packages/api-client/README.md:8", "has": "pnpm add @umami/api-client"}]` | packages/api-client/README.md:8 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that shows the web app and the share pages and runs the tracker and the recorder. |  | `[{"at": "rollup.tracker.config.js:10", "has": "format: 'iife'"}]` | src/app/layout.tsx:3, rollup.tracker.config.js:10 |  |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server named by DATABASE_URL, required by every installation. |  | `[{"at": "docker-compose.yml:24", "has": "postgres:15-alpine"}]` | prisma/schema.prisma:8, docker-compose.yml:24, app.json:7 | postgresql | provider | main database server | SQL connection through Prisma |  |
| ClickHouse | database | external |  |  | The ClickHouse server that stores and serves the analytics data where CLICKHOUSE_URL is set. |  | `[{"at": "docker-compose.test.yml:70", "has": "clickhouse/clickhouse-server"}]` | src/lib/clickhouse.ts:38, docker-compose.test.yml:70 | clickhouse | provider | optional analytics database server | HTTP client connection |  |
| Redis | database | external |  |  | The Redis server that keeps sign-in sessions and cached records where REDIS_URL is set. |  | `[{"at": "src/lib/redis.ts:106", "has": "process.env.REDIS_URL"}]` | src/lib/redis.ts:106 | redis | provider | optional cache and session store | Redis client connection |  |
| Apache Kafka | coda | external |  |  | The Kafka brokers that receive the collected data where KAFKA_URL and KAFKA_BROKER are set. |  | `[{"at": "src/lib/kafka.ts:15", "has": "process.env.KAFKA_BROKER"}]` | src/lib/kafka.ts:15 | apache_kafka | provider | optional queue of collected analytics data | producer connection |  |
| MaxMind | servizio o API | external |  |  | The service the geolocation database is downloaded from with a licence key. |  | `[{"at": "scripts/build-geo.js:28", "has": "download.maxmind.com"}]` | scripts/build-geo.js:28 | maxmind | provider | source of the GeoLite2 city database | one download during the build |  |
| GitHub | servizio o API | external |  |  | Hosts the repository, the redistributed GeoLite2 database and the country and language name lists. |  | `[{"at": "scripts/build-geo.js:31", "has": "raw.githubusercontent.com"}]` | scripts/build-geo.js:31, scripts/download-language-names.js:13, scripts/download-country-names.js:13 | github | provider | repository host and mirror of the geolocation and language data | repository events and raw file downloads |  |
| Github Actions | servizio o API | external |  |  | Runs the repository's workflows. |  | `[{"at": ".github/workflows/ci.yml:3", "has": "on: [push, pull_request]"}]` | .github/workflows/ci.yml:3 | github.actions | provider | continuous integration and release runner | workflows started by repository events and a schedule |  |
| Docker Hub | servizio o API | external |  |  | The registry that receives umamisoftware/umami images. |  | `[{"at": ".github/workflows/cd.yml:118", "has": "Build and push to Docker Hub"}]` | .github/workflows/cd.yml:118, .github/workflows/cd-cloud.yml:24 | docker-hub | provider | registry of the released container images | image push from the release workflows |  |
| GitHub Container Registry | servizio o API | external |  |  | The ghcr.io registry of the Umami image. |  | `[{"at": ".github/workflows/cd.yml:39", "has": "registry: ghcr.io"}]` | .github/workflows/cd.yml:39, docker-compose.yml:4 |  | provider | registry of the released container images | image push from the release workflow, pull by compose |  |
| DuckDuckGo Icons | servizio o API | external |  |  | Gives the icon of a referrer's or website's domain, unless FAVICON_URL names another service. |  | `[{"at": "src/lib/constants.ts:25", "has": "icons.duckduckgo.com"}]` | src/lib/constants.ts:25, src/components/common/Favicon.tsx:16 | duckduckgo-icons | provider | source of the icons of domains | images loaded by the browser |  |
| Google Fonts | servizio o API | external |  |  | The font service next/font/google takes the interface's typeface from. |  | `[{"at": "src/app/layout.tsx:3", "has": "next/font/google"}]` | src/app/layout.tsx:3 |  | provider | source of the Inter typeface | font download by next/font during the build |  |
| Umami Cloud | servizio o API | external |  |  | The vendor's hosted service at CLOUD_URL: account sign-in, billing, the Google Ads and Search Console queries, the hosted tracker script and the public API. |  | `[{"at": "src/components/hooks/queries/useGoogleAdsQuery.ts:45", "has": "/api/integrations/google-ads/query"}]` | src/components/hooks/queries/useGoogleAdsQuery.ts:45, src/components/hooks/queries/useSearchConsoleQuery.ts:31, next.config.ts:204, src/app/(main)/App.tsx:54 |  | piattaforma di integrazione | hosted account, billing and Google integrations, and the default API of the client | redirects and API calls |  |
| Umami update service | servizio o API | external |  |  | Answers the newest version of Umami to an administrator's browser. |  | `[{"at": "src/lib/constants.ts:23", "has": "api.umami.is/v1/updates"}]` | src/lib/constants.ts:23 |  | provider | newest released version | API call from the browser |  |
| Umami telemetry | servizio o API | external |  |  | The vendor's telemetry: a call after the build and an image loaded by the web app. |  | `[{"at": "scripts/telemetry.js:9", "has": "api.umami.is/v1/telemetry"}]` | scripts/telemetry.js:9, src/lib/constants.ts:24 |  | provider | anonymous usage statistics of installations | one API call after a build and a pixel in the browser |  |
| MCP client | servizio o API | external |  |  | An assistant such as a desktop agent that calls the MCP tools. |  | `[{"at": "packages/mcp/src/stdio.ts:55", "has": "local agents"}]` | packages/mcp/README.md:81, packages/mcp/src/stdio.ts:55, src/lib/mcp/auth.ts:10 |  | piattaforma di integrazione | assistant that asks questions about the analytics | Model Context Protocol over HTTP or standard input |  |
| Vercel | servizio o API | external |  |  | A hosting target, whose Flags Explorer asks the server for its feature flags. |  | `[{"at": "vercel.json:2", "has": "openapi.vercel.sh"}]` | vercel.json:2, src/app/.well-known/vercel/flags/route.ts:6 | vercel | provider | deployment target and flags explorer | deployment configuration and a flags discovery request |  |
| Netlify | servizio o API | external |  |  | A hosting target, configured with the Next.js plugin. |  | `[{"at": "netlify.toml:5", "has": "@netlify/plugin-nextjs"}]` | netlify.toml:5 | netlify | provider | deployment target | deployment configuration |  |
| Heroku | servizio o API | external |  |  | A hosting target, described by the app manifest. |  | `[{"at": "app.json:7", "has": "heroku-postgresql"}]` | app.json:7 | heroku | provider | deployment target with a PostgreSQL add-on | deployment configuration |  |
| Geolocation database | filesystem | external |  |  | The GeoLite2-City file that the build downloads into geo/ and the server opens to place an address. |  | `[{"at": "src/lib/detect.ts:117", "has": "GeoLite2-City.mmdb"}]` | scripts/build-geo.js:35, src/lib/detect.ts:116 |  |  |  |  |  |
| Tracker script file | filesystem | external |  |  | public/script.js, built from the tracker and rewritten at the container's start with the custom collection endpoint. |  | `[{"at": "scripts/update-tracker.js:13", "has": "fs.writeFileSync"}]` | rollup.tracker.config.js:9, scripts/update-tracker.js:9 |  |  |  |  |  |
| Recorder script file | filesystem | external |  |  | public/recorder.js, the built recorder that websites load. |  | `[{"at": "rollup.recorder.config.js:10", "has": "public/recorder.js"}]` | rollup.recorder.config.js:10 |  |  |  |  |  |
| OpenAPI document | filesystem | external |  |  | public/openapi.json, the generated description of the API that the server also serves. |  | `[{"at": "scripts/generate-openapi.ts:8", "has": "openapi.json"}]` | scripts/generate-openapi.ts:8 |  |  |  |  |  |
| Web app | applicazione |  | Umami | Browser, Server | The signed-in interface: websites, reports, links, pixels, boards, settings and administration. | src/app/(main), src/app/login, src/app/logout, src/app/sso, src/app/page.tsx, src/app/layout.tsx, src/app/Providers.tsx, src/app/global.css, src/app/not-found.tsx, src/components, src/store, src/assets, src/declaration.d.ts, src/types, postcss.config.js | `[{"at": "src/app/(main)/App.tsx:112", "has": "<SideNav />"}]` |  |  |  |  |  |  |
| Sign-in token | entità |  | Web app | Browser | The token of the signed-in user, kept in the browser's local storage. | src/lib/client.ts, store:localStorage/umami.auth | `[{"at": "src/lib/constants.ts:2", "has": "AUTH_TOKEN"}]` |  |  |  |  |  |  |
| Login | schermata |  | Web app | Browser | The form with user name and password, and the two-factor step after it. | src/app/login | `[{"at": "src/app/login/page.tsx:15", "has": "Login"}]` |  |  |  |  |  |  |
| Two-factor authentication | schermata |  | Login | Browser | The second step of the sign-in: a one-time or backup code. | src/app/login/two-factor | `[{"at": "src/app/login/two-factor/page.tsx:18", "has": "Two-factor authentication"}]` |  |  |  |  |  |  |
| Single sign-on | schermata |  | Web app | Browser | The page that takes a token from its address, keeps it and goes on to a path of the app. | src/app/sso | `[{"at": "src/app/sso/SSOPage.tsx:26", "has": "setClientAuthToken(token)"}]` |  |  |  |  |  |  |
| Logout | schermata |  | Web app | Browser | The page that ends the session and goes back to the login. | src/app/logout | `[{"at": "src/app/logout/page.tsx:15", "has": "Logout"}]` |  |  |  |  |  |  |
| Dashboard | schermata |  | Web app | Browser | The user's own board, with its editor. | src/app/(main)/dashboard | `[{"at": "src/app/(main)/dashboard/page.tsx:9", "has": "Dashboard"}]` |  |  |  |  |  |  |
| Boards | schermata |  | Web app | Browser | The list of boards, a board's view, its editor and its design page. | src/app/(main)/boards | `[{"at": "src/app/(main)/boards/page.tsx:9", "has": "Boards"}]` |  |  |  |  |  |  |
| Websites | schermata |  | Web app | Browser | The list of websites with their charts, and the form that adds one. | src/app/(main)/websites/page.tsx, src/app/(main)/websites/WebsitesPage.tsx, src/app/(main)/websites/WebsitesDataTable.tsx, src/app/(main)/websites/WebsitesTable.tsx, src/app/(main)/websites/WebsiteAddForm.tsx | `[{"at": "src/app/(main)/websites/page.tsx:9", "has": "Websites"}]` |  |  |  |  |  |  |
| Website | schermata |  | Web app | Browser | The group of pages of one website, with its own side navigation. | src/app/(main)/websites/[websiteId] | `[{"at": "src/components/hooks/useWebsiteNavItems.tsx:45", "has": "overview"}]` |  |  |  |  |  |  |
| Overview | schermata |  | Website | Browser | Totals, chart and rankings of a website, with its annotations. | src/app/(main)/websites/[websiteId]/page.tsx, src/app/(main)/websites/[websiteId]/WebsiteChart.tsx, src/app/(main)/websites/[websiteId]/WebsiteMetricsBar.tsx, src/app/(main)/websites/[websiteId]/annotations | `[{"at": "src/components/hooks/useWebsiteNavItems.tsx:46", "has": "labels.overview"}]` |  |  |  |  |  |  |
| Events | schermata |  | Website | Browser | The custom events of a website, their chart and their properties. | src/app/(main)/websites/[websiteId]/events, src/app/(main)/websites/[websiteId]/event-data | `[{"at": "src/app/(main)/websites/[websiteId]/events/page.tsx:11", "has": "Events"}]` |  |  |  |  |  |  |
| Sessions | schermata |  | Website | Browser | The visitors' sessions, the profile and activity of one of them and their properties. | src/app/(main)/websites/[websiteId]/sessions, src/app/(main)/websites/[websiteId]/session-data, src/app/(main)/websites/[websiteId]/@modal/(.)sessions | `[{"at": "src/app/(main)/websites/[websiteId]/sessions/page.tsx:11", "has": "Sessions"}]` |  |  |  |  |  |  |
| Compare | schermata |  | Website | Browser | A website's numbers beside those of another period. | src/app/(main)/websites/[websiteId]/compare | `[{"at": "src/app/(main)/websites/[websiteId]/compare/page.tsx:11", "has": "Compare"}]` |  |  |  |  |  |  |
| Breakdown | schermata |  | Website | Browser | The report that crosses several fields (titled Insights in the page's metadata). | src/app/(main)/websites/[websiteId]/(reports)/breakdown | `[{"at": "src/components/hooks/useWebsiteNavItems.tsx:70", "has": "labels.breakdown"}]` |  |  |  |  |  |  |
| Goals | schermata |  | Website | Browser | The saved goals of a website with their results. | src/app/(main)/websites/[websiteId]/(reports)/goals | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/goals/page.tsx:11", "has": "Goals"}]` |  |  |  |  |  |  |
| Funnels | schermata |  | Website | Browser | The saved funnels of a website with their results. | src/app/(main)/websites/[websiteId]/(reports)/funnels | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/funnels/page.tsx:11", "has": "Funnels"}]` |  |  |  |  |  |  |
| Journeys | schermata |  | Website | Browser | The paths visitors take through a website. | src/app/(main)/websites/[websiteId]/(reports)/journeys | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/journeys/page.tsx:11", "has": "Journeys"}]` |  |  |  |  |  |  |
| Retention | schermata |  | Website | Browser | How many visitors come back. | src/app/(main)/websites/[websiteId]/(reports)/retention | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/retention/page.tsx:11", "has": "Retention"}]` |  |  |  |  |  |  |
| Replays | schermata |  | Website | Browser | The recorded and the saved session replays, and their player. | src/app/(main)/websites/[websiteId]/replays, src/app/(main)/websites/[websiteId]/@modal/(.)replays | `[{"at": "src/app/(main)/websites/[websiteId]/replays/page.tsx:11", "has": "Replays"}]` |  |  |  |  |  |  |
| Heatmaps | schermata |  | Website | Browser | Clicks and scrolls drawn over a page. | src/app/(main)/websites/[websiteId]/(reports)/heatmaps | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/heatmaps/page.tsx:11", "has": "Heatmaps"}]` |  |  |  |  |  |  |
| Segments | schermata |  | Website | Browser | Saved filters of a website. | src/app/(main)/websites/[websiteId]/segments | `[{"at": "src/app/(main)/websites/[websiteId]/segments/page.tsx:11", "has": "Segments"}]` |  |  |  |  |  |  |
| Cohorts | schermata |  | Website | Browser | Saved groups of visitors who did an action in a period. | src/app/(main)/websites/[websiteId]/cohorts | `[{"at": "src/app/(main)/websites/[websiteId]/cohorts/page.tsx:11", "has": "Cohorts"}]` |  |  |  |  |  |  |
| UTM Parameters | schermata |  | Website | Browser | The campaign parameters visitors came with. | src/app/(main)/websites/[websiteId]/(reports)/utm | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/utm/page.tsx:11", "has": "UTM Parameters"}]` |  |  |  |  |  |  |
| Revenue | schermata |  | Website | Browser | The revenue that events carried, by currency. | src/app/(main)/websites/[websiteId]/(reports)/revenue | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/revenue/page.tsx:11", "has": "Revenue"}]` |  |  |  |  |  |  |
| Attribution | schermata |  | Website | Browser | Which sources a conversion is credited to. | src/app/(main)/websites/[websiteId]/(reports)/attribution | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/attribution/page.tsx:11", "has": "Attribution"}]` |  |  |  |  |  |  |
| Real-time | schermata |  | Website | Browser | What happens on a website now. | src/app/(main)/websites/[websiteId]/realtime | `[{"at": "src/app/(main)/websites/[websiteId]/realtime/page.tsx:11", "has": "Real-time"}]` |  |  |  |  |  |  |
| Performance | schermata |  | Website | Browser | The Web Vitals of a website. | src/app/(main)/websites/[websiteId]/(reports)/performance | `[{"at": "src/app/(main)/websites/[websiteId]/(reports)/performance/page.tsx:11", "has": "Performance"}]` |  |  |  |  |  |  |
| Errors | schermata |  | Website | Browser | The browser errors of a website, grouped in issues. | src/app/(main)/websites/[websiteId]/errors | `[{"at": "src/app/(main)/websites/[websiteId]/errors/page.tsx:8", "has": "Errors"}]` |  |  |  |  |  |  |
| Searches | schermata |  | Website | Browser | The Search Console queries of a website, only in cloud mode. | src/app/(main)/websites/[websiteId]/search-console | `[{"at": "src/app/(main)/websites/[websiteId]/search-console/page.tsx:17", "has": "Searches"}]` |  |  |  |  |  |  |
| Ads | schermata |  | Website | Browser | The Google Ads numbers of a website, only in cloud mode. | src/app/(main)/websites/[websiteId]/google-ads | `[{"at": "src/app/(main)/websites/[websiteId]/google-ads/page.tsx:17", "has": "Ads"}]` |  |  |  |  |  |  |
| Website settings | schermata |  | Website | Browser | A website's details, tracking code, shares, recording, transfer, reset and deletion. | src/app/(main)/websites/[websiteId]/settings, src/app/(main)/settings/websites | `[{"at": "src/app/(main)/websites/[websiteId]/settings/page.tsx:11", "has": "Settings"}]` |  |  |  |  |  |  |
| Links | schermata |  | Web app | Browser | The tracked links, with the numbers and the editor of one. | src/app/(main)/links | `[{"at": "src/app/(main)/links/page.tsx:9", "has": "Links"}]` |  |  |  |  |  |  |
| Pixels | schermata |  | Web app | Browser | The tracking pixels, with the numbers and the editor of one. | src/app/(main)/pixels | `[{"at": "src/app/(main)/pixels/page.tsx:9", "has": "Pixels"}]` |  |  |  |  |  |  |
| Teams | schermata |  | Web app | Browser | The teams of a user: creating, joining and leaving one, its members and websites. | src/app/(main)/teams, src/app/(main)/settings/teams | `[{"at": "src/app/(main)/teams/page.tsx:9", "has": "Teams"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Web app | Browser | The user's own settings. | src/app/(main)/settings | `[{"at": "src/app/(main)/settings/SettingsNav.tsx:19", "has": "labels.settings"}]` |  |  |  |  |  |  |
| Preferences | schermata |  | Settings | Browser | Language, time zone, date range, theme and time format, kept in the browser. | src/app/(main)/settings/preferences | `[{"at": "src/app/(main)/settings/preferences/page.tsx:9", "has": "Preferences"}]` |  |  |  |  |  |  |
| Profile | schermata |  | Settings | Browser | The user's name and role. | src/app/(main)/settings/profile | `[{"at": "src/app/(main)/settings/profile/page.tsx:9", "has": "Profile"}]` |  |  |  |  |  |  |
| Security | schermata |  | Settings | Browser | The password and the two-factor authentication of the user. | src/app/(main)/settings/security, src/components/modals | `[{"at": "src/app/(main)/settings/security/page.tsx:9", "has": "Security"}]` |  |  |  |  |  |  |
| API keys | schermata |  | Settings | Browser | The user's API keys. | src/app/(main)/settings/api-keys | `[{"at": "src/app/(main)/settings/api-keys/page.tsx:9", "has": "API keys"}]` |  |  |  |  |  |  |
| Administration | schermata |  | Web app | Browser | The pages of the administrator: users, websites, teams and the two-factor policy. | src/app/(main)/admin | `[{"at": "src/app/(main)/admin/AdminNav.tsx:14", "has": "labels.manage"}]` |  |  |  |  |  |  |
| Administered users | schermata |  | Administration | Browser | All the users, with the form that adds, edits or deletes one. | src/app/(main)/admin/users | `[{"at": "src/app/(main)/admin/users/page.tsx:8", "has": "Users"}]` |  |  |  |  |  |  |
| Administered websites | schermata |  | Administration | Browser | All the websites of the installation. | src/app/(main)/admin/websites | `[{"at": "src/app/(main)/admin/websites/page.tsx:8", "has": "Websites"}]` |  |  |  |  |  |  |
| Administered teams | schermata |  | Administration | Browser | All the teams of the installation. | src/app/(main)/admin/teams | `[{"at": "src/app/(main)/admin/teams/page.tsx:8", "has": "Teams"}]` |  |  |  |  |  |  |
| Security policy | schermata |  | Administration | Browser | The switch that requires two-factor authentication of everyone. | src/app/(main)/admin/security | `[{"at": "src/app/(main)/admin/security/page.tsx:9", "has": "Security"}]` |  |  |  |  |  |  |
| Test Console | schermata |  | Web app | Browser | A page that sends test events of a website, only where ENABLE_TEST_CONSOLE is set. | src/app/(main)/console | `[{"at": "src/app/(main)/console/[websiteId]/page.tsx:21", "has": "Test Console"}]` |  |  |  |  |  |  |
| Share pages | applicazione |  | Umami | Browser, Server | The public pages of a shared website, board, link or pixel, opened without an account. | src/app/share, src/components/share | `[{"at": "src/app/share/ShareProvider.tsx:45", "has": "getSharePath"}]` |  |  |  |  |  |  |
| Shared report | schermata |  | Share pages | Browser | The page behind a share link, with only the sections the share allows. | src/app/share/[slug] | `[{"at": "src/app/share/[slug]/layout.tsx:12", "has": "ShareProvider slug={slug}"}]` |  |  |  |  |  |  |
| Tracker | funzionalità |  | Umami | Browser | The script a website loads to send page views, events, identity, Web Vitals and errors. | src/tracker, rollup.tracker.config.js, tsconfig.tracker.json, tsconfig.tracker.types.json | `[{"at": "src/tracker/index.ts:760", "has": "window.umami"}]` |  |  |  |  |  |  |
| Recorder | funzionalità |  | Umami | Browser | The script a website loads to record sessions and to send clicks and scrolls. | src/recorder, rollup.recorder.config.js | `[{"at": "src/recorder/index.js:1", "has": "rrweb"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | Umami |  | The read-only analytics tools of the Model Context Protocol, over standard input or embedded in the server. | packages/mcp | `[{"at": "packages/mcp/package.json:2", "has": "@umami/mcp"}]` |  |  |  |  |  |  |
| API client | funzionalità |  | Umami |  | The published TypeScript client of the API, generated from the OpenAPI document. | packages/api-client | `[{"at": "packages/api-client/package.json:2", "has": "@umami/api-client"}]` |  |  |  |  |  |  |
| Component package | funzionalità |  | Umami |  | The screens and hooks published as a package of their own. | src/index.ts, tsup.config.js, package.components.json | `[{"at": "tsup.config.js:4", "has": "src/index.ts"}]` |  |  |  |  |  |  |
| Translations | altro |  | Umami |  | The messages, country names and language names of every locale, served as static files. | public/intl, src/i18n | `[{"at": "src/components/hooks/useLocale.ts:25", "has": "/intl/messages/"}]` |  |  |  |  |  |  |
| Build scripts | altro |  | Umami |  | The scripts that check, generate, download, migrate and seed at build, start and development time. | scripts | `[{"at": "package.json:42", "has": "check-db"}]` |  |  |  |  |  |  |
| Demo data generator | funzionalità |  | Build scripts |  | Fills the database with two demo websites and their traffic. | scripts/seed-data.ts, scripts/seed | `[{"at": "scripts/seed/index.ts:62", "has": "prisma.session.createMany"}]` |  |  |  |  |  |  |
| Container image | altro |  | Umami |  | The container image of the server and the Docker and Podman files that run it. | Dockerfile, .dockerignore, docker, docker-compose.yml, docker-compose.test.yml, podman | `[{"at": "Dockerfile:108", "has": "start-docker.sh"}]` |  |  |  |  |  |  |
| Workflows | altro |  | Umami | Github Actions | The continuous integration, release, scan and housekeeping workflows. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "Node.js CI"}]` |  |  |  |  |  |  |
| Stale issue sweep | lavoro a orario |  | Workflows | Github Actions | The daily job that marks and closes inactive issues. | .github/workflows/stale-issues.yml | `[{"at": ".github/workflows/stale-issues.yml:4", "has": "cron"}]` |  |  |  |  |  |  |
| API test suite | altro |  | Umami |  | The integration tests of the API against a disposable stack, with an endpoint coverage check. | tests/api, playwright.api.config.ts | `[{"at": "playwright.api.config.ts:20", "has": "./tests/api"}]` |  |  |  |  |  |  |
| Browser test suite | altro |  | Umami |  | The end-to-end tests that drive the web app in a browser. | tests/e2e, playwright.config.ts | `[{"at": "playwright.config.ts:8", "has": "./tests/e2e"}]` |  |  |  |  |  |  |
| Server | servizio o API |  | Umami |  | The Next.js server: the collection endpoints, the API and the pages. | src/app/api, src/app/(collect), src/app/(compat), src/app/mcp, src/app/.well-known, src/lib, src/queries, src/permissions, src/openapi, src/instrumentation.ts, next.config.ts | `[{"at": "package.json:19", "has": "next start"}]` |  |  |  |  |  |  |
| Docker proxy | gateway |  | Server |  | The request proxy that only the container build adds: custom collection endpoint, custom script names, login switch and security headers. | docker/proxy.ts | `[{"at": "Dockerfile:34", "has": "docker/proxy.ts"}]` |  |  |  |  |  |  |
| Authentication | autenticazione |  | Server |  | Checks the session token, the API key or the share token of every request of the API. | src/lib/auth.ts, src/lib/jwt.ts, src/lib/api-key.ts, src/lib/request.ts, src/lib/password.ts, src/lib/two-factor | `[{"at": "src/lib/auth.ts:75", "has": "checkAuth"}]` |  |  |  |  |  |  |
| Permissions | funzionalità |  | Server |  | Decides what a user or a share may see and change. | src/permissions | `[{"at": "src/permissions/website.ts:14", "has": "canViewWebsite"}]` |  |  |  |  |  |  |
| Data access | funzionalità |  | Server |  | The queries that write and read the collected data in PostgreSQL or in ClickHouse. | src/queries, src/lib/prisma.ts, src/lib/clickhouse.ts, src/lib/db.ts | `[{"at": "src/lib/db.ts:26", "has": "runQuery"}]` |  |  |  |  |  |  |
| API contract | funzionalità |  | Server |  | Builds the OpenAPI document from the contracts beside the routes. | src/openapi | `[{"at": "scripts/generate-openapi.ts:4", "has": "@/openapi/document"}]` |  |  |  |  |  |  |
| Collection API | servizio o API |  | Server |  | Receives what the tracker and the servers of others send. | src/app/api/send, src/app/api/batch, src/lib/errors/collect.ts, src/lib/collection-session.ts, src/lib/detect.ts | `[{"at": "src/app/api/send/route.ts:23", "has": "export async function POST"}]` |  |  |  |  |  | POST /api/send, POST /api/batch |
| Recording API | servizio o API |  | Server |  | Gives the recorder its configuration and receives recordings and heatmap events. | src/app/api/record, src/app/api/websites/[websiteId]/recorder | `[{"at": "src/app/api/record/route.ts:107", "has": "export async function POST"}]` |  |  |  |  |  | POST /api/record, OPTIONS /api/record, GET /api/websites/{websiteId}/recorder, OPTIONS /api/websites/{websiteId}/recorder |
| Link and pixel endpoints | servizio o API |  | Server |  | The public addresses of tracked links and of tracking pixels. | src/app/(collect) | `[{"at": "src/app/(collect)/q/[slug]/route.ts:11", "has": "export async function GET"}]` |  |  |  |  |  | GET /q/{slug}, GET /p/{slug} |
| Sign-in API | servizio o API |  | Server |  | Sign-in, sign-out, session check, single sign-on token and subscription of the account. | src/app/api/auth | `[{"at": "src/app/api/auth/login/route.ts:16", "has": "export async function POST"}]` |  |  |  |  |  | POST /api/auth/login, POST /api/auth/logout, POST /api/auth/sso, GET /api/auth/subscription, POST /api/auth/verify |
| Two-factor API | servizio o API |  | Server |  | Sets up, checks and removes the second factor of a user. | src/app/api/2fa | `[{"at": "src/app/api/2fa/verify/route.ts:23", "has": "export async function POST"}]` |  |  |  |  |  | POST /api/2fa/disable, POST /api/2fa/setup/cancel, POST /api/2fa/setup/confirm, POST /api/2fa/setup/initiate, GET /api/2fa/status, POST /api/2fa/verify |
| Account API | servizio o API |  | Server |  | The signed-in user's own data, password and API keys. | src/app/api/me | `[{"at": "src/app/api/me/route.ts:5", "has": "export async function GET"}]` |  |  |  |  |  | GET /api/me, POST /api/me/password, GET /api/me/teams, GET /api/me/websites, GET /api/me/api-keys, POST /api/me/api-keys, DELETE /api/me/api-keys/{keyId} |
| Users API | servizio o API |  | Server |  | Creates, edits and deletes users, and lists their teams and websites. | src/app/api/users | `[{"at": "src/app/api/users/route.ts:11", "has": "export async function POST"}]` |  |  |  |  |  | POST /api/users, GET /api/users/{userId}, POST /api/users/{userId}, DELETE /api/users/{userId}, GET /api/users/{userId}/teams, GET /api/users/{userId}/websites |
| Administration API | servizio o API |  | Server |  | Lists everything of the installation and sets the two-factor policy. | src/app/api/admin | `[{"at": "src/app/api/admin/users/route.ts:8", "has": "export async function GET"}]` |  |  |  |  |  | GET /api/admin/users, GET /api/admin/websites, GET /api/admin/teams, POST /api/admin/2fa/global, POST /api/admin/teams/{teamId}/2fa, GET /api/admin/users/{userId}/2fa, POST /api/admin/users/{userId}/2fa, DELETE /api/admin/users/{userId}/2fa |
| Teams API | servizio o API |  | Server |  | Teams, their members and what they own. | src/app/api/teams | `[{"at": "src/app/api/teams/route.ts:32", "has": "export async function POST"}]` |  |  |  |  |  | GET /api/teams, POST /api/teams, POST /api/teams/join, GET /api/teams/{teamId}, POST /api/teams/{teamId}, DELETE /api/teams/{teamId}, GET /api/teams/{teamId}/users, POST /api/teams/{teamId}/users, GET /api/teams/{teamId}/users/{userId}, POST /api/teams/{teamId}/users/{userId}, DELETE /api/teams/{teamId}/users/{userId}, GET /api/teams/{teamId}/websites, GET /api/teams/{teamId}/boards, GET /api/teams/{teamId}/links, GET /api/teams/{teamId}/pixels |
| Websites API | servizio o API |  | Server |  | Creates, edits, resets, transfers and deletes websites. | src/app/api/websites/route.ts, src/app/api/websites/[websiteId]/route.ts, src/app/api/websites/[websiteId]/reset, src/app/api/websites/[websiteId]/transfer, src/app/api/websites/charts | `[{"at": "src/app/api/websites/route.ts:31", "has": "export async function POST"}]` |  |  |  |  |  | GET /api/websites, POST /api/websites, GET /api/websites/charts, GET /api/websites/{websiteId}, POST /api/websites/{websiteId}, DELETE /api/websites/{websiteId}, POST /api/websites/{websiteId}/reset, POST /api/websites/{websiteId}/transfer |
| Traffic API | servizio o API |  | Server |  | Totals, time series, rankings, real time and export of a website. | src/app/api/websites/[websiteId]/stats, src/app/api/websites/[websiteId]/pageviews, src/app/api/websites/[websiteId]/metrics, src/app/api/websites/[websiteId]/values, src/app/api/websites/[websiteId]/daterange, src/app/api/websites/[websiteId]/active, src/app/api/websites/[websiteId]/export, src/app/api/realtime | `[{"at": "src/app/api/websites/[websiteId]/stats/route.ts:26", "has": "getWebsiteStats"}]` |  |  |  |  |  | GET /api/websites/{websiteId}/stats, GET /api/websites/{websiteId}/pageviews, GET /api/websites/{websiteId}/metrics, GET /api/websites/{websiteId}/metrics/expanded, GET /api/websites/{websiteId}/values, GET /api/websites/{websiteId}/daterange, GET /api/websites/{websiteId}/active, GET /api/websites/{websiteId}/export, GET /api/realtime/{websiteId} |
| Events API | servizio o API |  | Server |  | The events of a website and their properties. | src/app/api/websites/[websiteId]/events, src/app/api/websites/[websiteId]/event-data, src/app/api/websites/[websiteId]/event-data-pivot | `[{"at": "src/app/api/websites/[websiteId]/events/route.ts:31", "has": "getWebsiteEvents"}]` |  |  |  |  |  | GET /api/websites/{websiteId}/events, GET /api/websites/{websiteId}/events/series, GET /api/websites/{websiteId}/events/stats, GET /api/websites/{websiteId}/event-data, GET /api/websites/{websiteId}/event-data/{eventId}, GET /api/websites/{websiteId}/event-data/events, GET /api/websites/{websiteId}/event-data/fields, GET /api/websites/{websiteId}/event-data/properties, GET /api/websites/{websiteId}/event-data/stats, GET /api/websites/{websiteId}/event-data/values, GET /api/websites/{websiteId}/event-data-pivot, GET /api/websites/{websiteId}/event-data-pivot/array-series, GET /api/websites/{websiteId}/event-data-pivot/date-series, GET /api/websites/{websiteId}/event-data-pivot/numeric-series, GET /api/websites/{websiteId}/event-data-pivot/numeric-stats, GET /api/websites/{websiteId}/event-data-pivot/property-series |
| Sessions API | servizio o API |  | Server |  | The sessions of a website, their activity and their properties. | src/app/api/websites/[websiteId]/sessions, src/app/api/websites/[websiteId]/session-data, src/app/api/websites/[websiteId]/session-data-pivot | `[{"at": "src/app/api/websites/[websiteId]/sessions/route.ts:31", "has": "getWebsiteSessions"}]` |  |  |  |  |  | GET /api/websites/{websiteId}/sessions, GET /api/websites/{websiteId}/sessions/stats, GET /api/websites/{websiteId}/sessions/weekly, GET /api/websites/{websiteId}/sessions/{sessionId}, DELETE /api/websites/{websiteId}/sessions/{sessionId}, GET /api/websites/{websiteId}/sessions/{sessionId}/activity, GET /api/websites/{websiteId}/sessions/{sessionId}/properties, GET /api/websites/{websiteId}/sessions/{sessionId}/replays, GET /api/websites/{websiteId}/session-data/array-series, GET /api/websites/{websiteId}/session-data/date-series, GET /api/websites/{websiteId}/session-data/numeric-series, GET /api/websites/{websiteId}/session-data/numeric-stats, GET /api/websites/{websiteId}/session-data/properties, GET /api/websites/{websiteId}/session-data/property-series, GET /api/websites/{websiteId}/session-data/stats, GET /api/websites/{websiteId}/session-data/values, GET /api/websites/{websiteId}/session-data-pivot |
| Reports API | servizio o API |  | Server |  | The saved goals and funnels and every computed report of a website. | src/app/api/websites/[websiteId]/goals, src/app/api/websites/[websiteId]/funnels, src/app/api/websites/[websiteId]/journeys, src/app/api/websites/[websiteId]/retention, src/app/api/websites/[websiteId]/attribution, src/app/api/websites/[websiteId]/breakdown, src/app/api/websites/[websiteId]/utm, src/app/api/websites/[websiteId]/revenue, src/app/api/websites/[websiteId]/performance | `[{"at": "src/app/api/websites/[websiteId]/goals/route.ts:30", "has": "createReport"}]` |  |  |  |  |  | GET /api/websites/{websiteId}/goals, POST /api/websites/{websiteId}/goals, GET /api/websites/{websiteId}/goals/stats, GET /api/websites/{websiteId}/goals/{goalId}, POST /api/websites/{websiteId}/goals/{goalId}, DELETE /api/websites/{websiteId}/goals/{goalId}, GET /api/websites/{websiteId}/goals/{goalId}/stats, GET /api/websites/{websiteId}/funnels, POST /api/websites/{websiteId}/funnels, GET /api/websites/{websiteId}/funnels/stats, GET /api/websites/{websiteId}/funnels/{funnelId}, POST /api/websites/{websiteId}/funnels/{funnelId}, DELETE /api/websites/{websiteId}/funnels/{funnelId}, GET /api/websites/{websiteId}/funnels/{funnelId}/stats, GET /api/websites/{websiteId}/journeys, GET /api/websites/{websiteId}/retention, GET /api/websites/{websiteId}/attribution, GET /api/websites/{websiteId}/breakdown, GET /api/websites/{websiteId}/utm/metrics, GET /api/websites/{websiteId}/revenue/chart, GET /api/websites/{websiteId}/revenue/metrics, GET /api/websites/{websiteId}/revenue/sessions, GET /api/websites/{websiteId}/revenue/stats, GET /api/websites/{websiteId}/performance/chart, GET /api/websites/{websiteId}/performance/metrics, GET /api/websites/{websiteId}/performance/stats |
| Replays and heatmaps API | servizio o API |  | Server |  | The recorded sessions, the saved ones and the heatmaps of a website. | src/app/api/websites/[websiteId]/replays, src/app/api/websites/[websiteId]/heatmaps | `[{"at": "src/app/api/websites/[websiteId]/replays/route.ts:38", "has": "getSessionReplays"}]` |  |  |  |  |  | GET /api/websites/{websiteId}/replays, GET /api/websites/{websiteId}/replays/{replayId}, GET /api/websites/{websiteId}/replays/saved, GET /api/websites/{websiteId}/replays/saved/{replayId}, POST /api/websites/{websiteId}/replays/saved/{replayId}, GET /api/websites/{websiteId}/heatmaps |
| Errors API | servizio o API |  | Server |  | The error issues of a website and their occurrences. | src/app/api/websites/[websiteId]/errors | `[{"at": "src/app/api/websites/[websiteId]/errors/route.ts:10", "has": "getErrorIssues"}]` |  |  |  |  |  | GET /api/websites/{websiteId}/errors, GET /api/websites/{websiteId}/errors/stats, GET /api/websites/{websiteId}/errors/values, GET /api/websites/{websiteId}/errors/{issueId}, PATCH /api/websites/{websiteId}/errors/{issueId}, GET /api/websites/{websiteId}/errors/{issueId}/events, GET /api/websites/{websiteId}/errors/{issueId}/events/{eventId}, GET /api/websites/{websiteId}/errors/{issueId}/values |
| Segments API | servizio o API |  | Server |  | The saved segments and cohorts of a website. | src/app/api/websites/[websiteId]/segments | `[{"at": "src/app/api/websites/[websiteId]/segments/route.ts:72", "has": "createSegment"}]` |  |  |  |  |  | GET /api/websites/{websiteId}/segments, POST /api/websites/{websiteId}/segments, GET /api/websites/{websiteId}/segments/{segmentId}, POST /api/websites/{websiteId}/segments/{segmentId}, DELETE /api/websites/{websiteId}/segments/{segmentId} |
| Annotations API | servizio o API |  | Server |  | The dated notes on a website's chart. | src/app/api/websites/[websiteId]/annotations | `[{"at": "src/app/api/websites/[websiteId]/annotations/route.ts:61", "has": "createAnnotation"}]` |  |  |  |  |  | GET /api/websites/{websiteId}/annotations, POST /api/websites/{websiteId}/annotations, GET /api/websites/{websiteId}/annotations/{annotationId}, POST /api/websites/{websiteId}/annotations/{annotationId}, DELETE /api/websites/{websiteId}/annotations/{annotationId} |
| Shares API | servizio o API |  | Server |  | Creates and edits shares and gives a share its token. | src/app/api/share, src/app/api/websites/[websiteId]/shares | `[{"at": "src/app/api/share/[slug]/route.ts:119", "has": "export async function GET"}]` |  |  |  |  |  | POST /api/share, GET /api/share/{slug}, GET /api/share/id/{shareId}, POST /api/share/id/{shareId}, DELETE /api/share/id/{shareId}, GET /api/websites/{websiteId}/shares, POST /api/websites/{websiteId}/shares |
| Boards API | servizio o API |  | Server |  | The boards and the user's dashboard. | src/app/api/boards, src/app/api/dashboard | `[{"at": "src/app/api/boards/route.ts:89", "has": "createBoard"}]` |  |  |  |  |  | GET /api/boards, POST /api/boards, GET /api/boards/{boardId}, POST /api/boards/{boardId}, DELETE /api/boards/{boardId}, POST /api/boards/{boardId}/clone, GET /api/boards/{boardId}/shares, POST /api/boards/{boardId}/shares, GET /api/dashboard, POST /api/dashboard |
| Links API | servizio o API |  | Server |  | The tracked links. | src/app/api/links | `[{"at": "src/app/api/links/route.ts:74", "has": "createLink"}]` |  |  |  |  |  | GET /api/links, POST /api/links, GET /api/links/charts, GET /api/links/{linkId}, POST /api/links/{linkId}, DELETE /api/links/{linkId}, GET /api/links/{linkId}/shares, POST /api/links/{linkId}/shares |
| Pixels API | servizio o API |  | Server |  | The tracking pixels. | src/app/api/pixels | `[{"at": "src/app/api/pixels/route.ts:70", "has": "createPixel"}]` |  |  |  |  |  | GET /api/pixels, POST /api/pixels, GET /api/pixels/charts, GET /api/pixels/{pixelId}, POST /api/pixels/{pixelId}, DELETE /api/pixels/{pixelId}, GET /api/pixels/{pixelId}/shares, POST /api/pixels/{pixelId}/shares |
| Legacy reports API | servizio o API |  | Server |  | The older report requests, reached at /api/reports through a rewrite and left out of the published contract. | src/app/(compat) | `[{"at": "next.config.ts:241", "has": "/api/reports/:path*"}]` |  |  |  |  |  | GET /compat/api/reports, POST /compat/api/reports, GET /compat/api/reports/{reportId}, POST /compat/api/reports/{reportId}, DELETE /compat/api/reports/{reportId}, POST /compat/api/reports/attribution, POST /compat/api/reports/breakdown, POST /compat/api/reports/funnel, POST /compat/api/reports/goal, POST /compat/api/reports/heatmap, POST /compat/api/reports/journey, POST /compat/api/reports/performance, POST /compat/api/reports/retention, POST /compat/api/reports/revenue, POST /compat/api/reports/utm, GET /compat/api/websites/{websiteId}/reports |
| MCP endpoint | servizio o API |  | Server |  | The MCP server over HTTP, which calls the API's handlers in the same process. | src/app/mcp, src/lib/mcp | `[{"at": "src/app/mcp/route.ts:25", "has": "createUmamiMcpHttpHandler"}]` |  |  |  |  |  | GET /mcp, POST /mcp, DELETE /mcp, OPTIONS /mcp |
| System API | servizio o API |  | Server |  | The health answer, the telemetry script and the discovery of the feature flags. | src/app/api/heartbeat, src/app/api/scripts, src/app/.well-known | `[{"at": "src/app/api/heartbeat/route.ts:1", "has": "export async function GET"}]` |  |  |  |  |  | GET /api/heartbeat, GET /api/scripts/telemetry, GET /.well-known/vercel/flags |
| Database | database |  | Umami | Postgres | The PostgreSQL database: accounts, definitions and, without ClickHouse, the collected data. | prisma, prisma.config.ts, tsconfig.prisma.json, db/postgresql, src/lib/prisma.ts | `[{"at": "prisma/schema.prisma:8", "has": "postgresql"}]` |  |  |  |  |  |  |
| Analytics database | database |  | Umami | ClickHouse | The ClickHouse database of the collected data, used where CLICKHOUSE_URL is set. | db/clickhouse, src/lib/clickhouse.ts | `[{"at": "db/clickhouse/schema.sql:2", "has": "CREATE TABLE umami.website_event"}]` |  |  |  |  |  |  |
| Cache | database |  | Umami | Redis | The Redis keys: sign-in sessions, cached records and the cloud's account data. | src/lib/redis.ts, src/lib/load.ts | `[{"at": "src/lib/redis.ts:151", "has": "UmamiRedisClient"}]` |  |  |  |  |  |  |
| Event queue | coda |  | Umami | Apache Kafka | The Kafka topics the collection writes to instead of inserting into ClickHouse. | src/lib/kafka.ts | `[{"at": "src/lib/kafka.ts:90", "has": "sendMessage"}]` |  |  |  |  |  |  |
| Sign-in session | entità |  | Cache | Cache | A signed-in session kept in Redis under an auth key. | src/lib/auth.ts::saveAuth, store:redis/auth:{key} | `[{"at": "src/lib/auth.ts:184", "has": "redis.client.set(authKey"}]` |  |  |  |  |  |  |
| Cached record | entità |  | Cache | Cache | The copy of a website, link or pixel record kept for a day. | src/lib/load.ts::fetchWebsite, store:redis/website:{id}, store:redis/link:{slug}, store:redis/pixel:{slug} | `[{"at": "src/lib/load.ts:10", "has": "website:${websiteId}"}]` |  |  |  |  |  |  |
| Cloud account | entità |  | Cache | Cache | The billing, limits and branding of a cloud account, which the cloud service writes. | src/lib/load.ts::fetchAccount, store:redis/account:{userId}, store:redis/team:{teamId}, store:redis/user:block:{accountId}, store:redis/white-label:{accountId} | `[{"at": "src/lib/load.ts:43", "has": "account:${userId}"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account with its role and password hash. | prisma/schema.prisma::User, src/queries/prisma/user.ts, store:postgresql/user | `[{"at": "prisma/schema.prisma:12", "has": "model User"}]` |  |  |  |  |  |  |
| API key | entità |  | Database | Database | A user's API key, kept as a hash. | prisma/schema.prisma::ApiKey, src/queries/prisma/apiKey.ts, store:postgresql/api_key | `[{"at": "prisma/schema.prisma:40", "has": "model ApiKey"}]` |  |  |  |  |  |  |
| Two-factor credential | entità |  | Database | Database | The second factor of a user: encrypted secret, backup codes, used codes and attempts. | prisma/schema.prisma::TwoFactorAuth, prisma/schema.prisma::TwoFactorBackupCode, prisma/schema.prisma::TwoFactorOtpUsed, prisma/schema.prisma::TwoFactorRateLimit, store:postgresql/two_factor_auth, store:postgresql/two_factor_backup_code, store:postgresql/two_factor_otp_used, store:postgresql/two_factor_rate_limit | `[{"at": "prisma/schema.prisma:483", "has": "model TwoFactorAuth"}]` |  |  |  |  |  |  |
| Application setting | entità |  | Database | Database | A setting of the installation, such as the two-factor requirement. | prisma/schema.prisma::AppSetting, store:postgresql/app_setting | `[{"at": "prisma/schema.prisma:529", "has": "model AppSetting"}]` |  |  |  |  |  |  |
| Team | entità |  | Database | Database | A group of users that owns websites, boards, links and pixels. | prisma/schema.prisma::Team, src/queries/prisma/team.ts, store:postgresql/team | `[{"at": "prisma/schema.prisma:232", "has": "model Team"}]` |  |  |  |  |  |  |
| Team member | entità |  | Database | Database | A user's role in a team. | prisma/schema.prisma::TeamUser, src/queries/prisma/teamUser.ts, store:postgresql/team_user | `[{"at": "prisma/schema.prisma:252", "has": "model TeamUser"}]` |  |  |  |  |  |  |
| Tracked website | entità |  | Database | Database | A website that is tracked, with its recording configuration. | prisma/schema.prisma::Website, src/queries/prisma/website.ts, store:postgresql/website | `[{"at": "prisma/schema.prisma:98", "has": "model Website"}]` |  |  |  |  |  |  |
| Session | entità |  | Database | Database | A visitor's session with device and place; in ClickHouse it is part of each event. | prisma/schema.prisma::Session, src/queries/sql/sessions/createSession.ts, store:postgresql/session | `[{"at": "prisma/schema.prisma:55", "has": "model Session"}]` |  |  |  |  |  |  |
| Session link | entità |  | Database | Database, Analytics database | The tie of a session to the identity the website gave. | prisma/schema.prisma::SessionLink, src/queries/sql/sessions/saveSessionLink.ts, store:session_link (PostgreSQL or ClickHouse) | `[{"at": "prisma/schema.prisma:87", "has": "model SessionLink"}]` |  |  |  |  |  |  |
| Session property | entità |  | Database | Database, Analytics database | A property of a visitor sent with identify. | prisma/schema.prisma::SessionData, src/queries/sql/sessions/saveSessionData.ts, store:session_data (PostgreSQL or ClickHouse) | `[{"at": "prisma/schema.prisma:208", "has": "model SessionData"}]` |  |  |  |  |  |  |
| Event | entità |  | Database | Database, Analytics database | A page view, custom event, link click, pixel view or Web Vitals measure. | prisma/schema.prisma::WebsiteEvent, src/queries/sql/events/saveEvent.ts, store:website_event (PostgreSQL or ClickHouse) | `[{"at": "prisma/schema.prisma:133", "has": "model WebsiteEvent"}, {"at": "db/clickhouse/schema.sql:2", "has": "website_event"}]` |  |  |  |  |  |  |
| Event property | entità |  | Database | Database, Analytics database | A property sent with an event. | prisma/schema.prisma::EventData, src/queries/sql/events/saveEventData.ts, store:event_data (PostgreSQL or ClickHouse) | `[{"at": "prisma/schema.prisma:186", "has": "model EventData"}]` |  |  |  |  |  |  |
| Revenue record | entità |  | Database | Database, Analytics database | The amount and currency an event carried. | prisma/schema.prisma::Revenue, src/queries/sql/events/saveRevenue.ts, store:revenue (PostgreSQL) and website_revenue (ClickHouse) | `[{"at": "prisma/schema.prisma:320", "has": "model Revenue"}]` |  |  |  |  |  |  |
| Session replay | entità |  | Database | Database, Analytics database | The chunks of a recorded visit. | prisma/schema.prisma::SessionReplay, src/queries/sql/replays/saveRecording.ts, store:session_replay (PostgreSQL or ClickHouse) | `[{"at": "prisma/schema.prisma:415", "has": "model SessionReplay"}]` |  |  |  |  |  |  |
| Saved replay | entità |  | Database | Database | A replay a user keeps under a name. | prisma/schema.prisma::SessionReplaySaved, src/queries/prisma/sessionReplay.ts, store:postgresql/session_replay_saved | `[{"at": "prisma/schema.prisma:439", "has": "model SessionReplaySaved"}]` |  |  |  |  |  |  |
| Heatmap event | entità |  | Database | Database, Analytics database | A click or a scroll on a page. | prisma/schema.prisma::HeatmapEvent, src/queries/sql/heatmap/saveHeatmapEvents.ts, store:heatmap_event (PostgreSQL or ClickHouse) | `[{"at": "prisma/schema.prisma:456", "has": "model HeatmapEvent"}]` |  |  |  |  |  |  |
| Error issue | entità |  | Database | Database | A group of equal errors with its status, always in PostgreSQL. | prisma/schema.prisma::ErrorIssue, store:postgresql/error_issue | `[{"at": "prisma/schema.prisma:536", "has": "model ErrorIssue"}]` |  |  |  |  |  |  |
| Error occurrence | entità |  | Database | Database, Analytics database | One error a visitor's browser met. | prisma/schema.prisma::ErrorEvent, src/queries/sql/errors/store.ts, store:error_event (PostgreSQL or ClickHouse) | `[{"at": "prisma/schema.prisma:551", "has": "model ErrorEvent"}]` |  |  |  |  |  |  |
| Error quota | entità |  | Database | Database | How many errors a website sent in the current minute. | prisma/schema.prisma::ErrorRateLimit, src/queries/sql/errors/store.ts::consumeErrorQuota, store:postgresql/error_rate_limit | `[{"at": "prisma/schema.prisma:578", "has": "model ErrorRateLimit"}]` |  |  |  |  |  |  |
| Saved report | entità |  | Database | Database | The definition of a goal, a funnel or another report. | prisma/schema.prisma::Report, src/queries/prisma/report.ts, store:postgresql/report | `[{"at": "prisma/schema.prisma:268", "has": "model Report"}]` |  |  |  |  |  |  |
| Segment | entità |  | Database | Database | A saved segment or cohort. | prisma/schema.prisma::Segment, src/queries/prisma/segment.ts, store:postgresql/segment | `[{"at": "prisma/schema.prisma:305", "has": "model Segment"}]` |  |  |  |  |  |  |
| Annotation | entità |  | Database | Database | A dated note on a website. | prisma/schema.prisma::Annotation, src/queries/prisma/annotation.ts, store:postgresql/annotation | `[{"at": "prisma/schema.prisma:289", "has": "model Annotation"}]` |  |  |  |  |  |  |
| Link | entità |  | Database | Database | A short tracked address and its destination. | prisma/schema.prisma::Link, src/queries/prisma/link.ts, store:postgresql/link | `[{"at": "prisma/schema.prisma:340", "has": "model Link"}]` |  |  |  |  |  |  |
| Pixel | entità |  | Database | Database | A tracking image with its own address. | prisma/schema.prisma::Pixel, src/queries/prisma/pixel.ts, store:postgresql/pixel | `[{"at": "prisma/schema.prisma:361", "has": "model Pixel"}]` |  |  |  |  |  |  |
| Board | entità |  | Database | Database | A composed board; the user's dashboard is a board with the user's id. | prisma/schema.prisma::Board, src/queries/prisma/board.ts, store:postgresql/board | `[{"at": "prisma/schema.prisma:381", "has": "model Board"}]` |  |  |  |  |  |  |
| Share | entità |  | Database | Database | A public link to a website, board, link or pixel and the sections it allows. | prisma/schema.prisma::Share, src/queries/prisma/share.ts, store:postgresql/share | `[{"at": "prisma/schema.prisma:401", "has": "model Share"}]` |  |  |  |  |  |  |

## 4. Flows

### Page view collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Website visitor, Tracker, Collection API, Cached record, Geolocation database, Session, Event, Data access |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tracker | A page of a tracked website is opened or its address changes. |

**Effects**

| node | what |
| --- | --- |
| Event | The page view is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website visitor | Tracker | page opened | attiva | src/tracker/index.ts:500 | if (autoPageview) track() |
| 2 | Tracker | Collection API | page view | chiama | src/tracker/index.ts:476 | fetch(endpoint |
| 3 | Cached record | Collection API | website record | legge | src/app/api/send/route.ts:79 | fetchWebsite(websiteId) |
| 4 | Geolocation database | Collection API | visitor's address | legge | src/lib/detect.ts:116 | maxmind.open |
| 5 | Collection API | Data access | session and event fields | chiama | src/app/api/send/route.ts:207 | saveEvent( |
| 6 | Data access | Session | session of the visitor | scrive | src/queries/sql/sessions/createSession.ts:25 | insert into session |
| 7 | Data access | Event | page view | scrive | src/queries/sql/events/saveEvent.ts:141 | websiteEvent.create |

### Custom event collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Website visitor, Tracker, Collection API, Data access, Event, Event property, Revenue record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tracker | A click on an element with data-umami-event, or a call of umami.track. |

**Effects**

| node | what |
| --- | --- |
| Event | The event is stored. |
| Event property | Its properties are stored. |
| Revenue record | Its revenue is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website visitor | Tracker | click on a marked element | attiva | src/tracker/index.ts:451 | addEventListener('click' |
| 2 | Tracker | Collection API | event name and properties | chiama | src/tracker/index.ts:511 | name, data |
| 3 | Collection API | Data access | event with its properties | chiama | src/app/api/send/route.ts:235 | eventName: name |
| 4 | Data access | Event | custom event | scrive | src/queries/sql/events/saveEvent.ts:141 | websiteEvent.create |
| 5 | Data access | Event property | properties of the event | scrive | src/queries/sql/events/saveEventData.ts:46 | eventData.createMany |
| 6 | Data access | Revenue record | amount and currency | scrive | src/queries/sql/events/saveRevenue.ts:28 | revenue.create |

### Visitor identification

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Tracker, Collection API, Data access, Session link, Session property |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Tracker | The website calls umami.identify. |

**Effects**

| node | what |
| --- | --- |
| Session link | The session is tied to the identity. |
| Session property | The properties are stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tracker | Collection API | identity and properties of the visitor | chiama | src/tracker/index.ts:532 | 'identify' |
| 2 | Collection API | Data access | identity and properties | chiama | src/app/api/send/route.ts:262 | saveSessionLink({ |
| 3 | Data access | Session link | session and identity | scrive | src/queries/sql/sessions/saveSessionLink.ts:34 | insert into session_link |
| 4 | Data access | Session property | properties of the visitor | scrive | src/queries/sql/sessions/saveSessionData.ts:67 | insert into session_data |

### Web Vitals collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Tracker, Collection API, Data access, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tracker | The page is hidden or left, where data-performance is set. |

**Effects**

| node | what |
| --- | --- |
| Event | The measures are stored as a performance event. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tracker | Collection API | Web Vitals of the page | chiama | src/tracker/index.ts:698 | 'performance' |
| 2 | Collection API | Data access | performance event | chiama | src/app/api/send/route.ts:302 | EVENT_TYPE.performance |
| 3 | Data access | Event | Web Vitals of the page | scrive | src/queries/sql/events/saveEvent.ts:141 | websiteEvent.create |

### Browser error collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Tracker, Collection API, Data access, Error quota, Error issue, Error occurrence |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Tracker | An error in the visitor's page, where data-errors is set. |

**Effects**

| node | what |
| --- | --- |
| Error occurrence | The error is stored under its issue. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tracker | Collection API | error with its stack | chiama | src/tracker/errors.ts:62 | fetch(options.endpoint |
| 2 | Collection API | Data access | normalised error | chiama | src/lib/errors/collect.ts:106 | saveError(payload |
| 3 | Data access | Error quota | count of the minute | scrive | src/queries/sql/errors/store.ts:12 | insert into error_rate_limit |
| 4 | Data access | Error issue | issue of the error | scrive | src/queries/sql/errors/store.ts:53 | errorIssue.createMany |
| 5 | Data access | Error occurrence | the error | scrive | src/queries/sql/errors/store.ts:54 | errorEvent.createMany |

### Analytics write to ClickHouse

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Collection API, Data access, Event queue, Analytics database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection API | POST /api/send, where CLICKHOUSE_URL is set. |

**Effects**

| node | what |
| --- | --- |
| Event queue | The message is sent, where Kafka is configured. |
| Analytics database | The row is inserted, where Kafka is not configured. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Collection API | Data access | event fields | chiama | src/app/api/send/route.ts:207 | saveEvent( |
| 2 | Data access | Event queue | event message | scrive | src/queries/sql/events/saveEvent.ts:270 | sendMessage('event' |
| 3 | Data access | Analytics database | event row | scrive | src/queries/sql/events/saveEvent.ts:272 | insert('website_event' |

### Batch collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API developer, Collection API, Data access, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection API | POST /api/batch |

**Effects**

| node | what |
| --- | --- |
| Event | Up to 500 events are stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Collection API | list of events | chiama | packages/api-client/src/generated/operations.ts:25 | /api/batch |
| 2 | Collection API | Data access | each event | chiama | src/app/api/batch/route.ts:36 | send.POST(newRequest) |
| 3 | Data access | Event | each event | scrive | src/queries/sql/events/saveEvent.ts:141 | websiteEvent.create |

### Session recording

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Website visitor, Recorder, Recording API, Tracked website, Session replay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recorder | A visitor acts on a page that loads the recorder. |

**Effects**

| node | what |
| --- | --- |
| Session replay | The chunks are stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website visitor | Recorder | what the visitor does on the page | attiva | src/recorder/index.js:451 | record({ |
| 2 | Recorder | Recording API | request of the configuration | chiama | src/recorder/index.js:694 | fetch(configEndpoint |
| 3 | Recorder | Recording API | recorded page changes | chiama | src/recorder/index.js:132 | fetch(endpoint |
| 4 | Tracked website | Recording API | recording configuration | legge | src/app/api/record/route.ts:159 | getWebsite(websiteId) |
| 5 | Recording API | Session replay | chunk of the recording | scrive | src/app/api/record/route.ts:217 | saveRecording({ |

### Heatmap collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recorder, Recording API, Heatmap event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recorder | A visitor clicks or scrolls. |

**Effects**

| node | what |
| --- | --- |
| Heatmap event | The clicks and scrolls are stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recorder | Recording API | clicks and scrolls | chiama | src/recorder/index.js:132 | fetch(endpoint |
| 2 | Recording API | Heatmap event | clicks and scrolls | scrive | src/app/api/record/route.ts:256 | saveHeatmapEvents(heatmapRows) |

### Tracked link visit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Website visitor, Link and pixel endpoints, Cached record, Link, Collection API, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Link and pixel endpoints | GET /q/{slug} |

**Effects**

| node | what |
| --- | --- |
| Collection API | A link event is collected. |
| Browser | The visitor is sent to the destination. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website visitor | Link and pixel endpoints | address of the link | chiama | src/app/(collect)/q/[slug]/route.ts:11 | export async function GET |
| 2 | Cached record | Link and pixel endpoints | link record | legge | src/app/(collect)/q/[slug]/route.ts:17 | redis.client.fetch |
| 3 | Link | Link and pixel endpoints | link record | legge | src/app/(collect)/q/[slug]/route.ts:34 | findLink({ |
| 4 | Link and pixel endpoints | Collection API | click on the link | chiama | src/app/(collect)/q/[slug]/route.ts:66 | POST(req) |
| 5 | Link and pixel endpoints | Browser | destination of the link | trasferisce | src/app/(collect)/q/[slug]/route.ts:68 | NextResponse.redirect(link.url) |

### Tracking pixel view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Website visitor, Link and pixel endpoints, Pixel, Collection API, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Link and pixel endpoints | GET /p/{slug} |

**Effects**

| node | what |
| --- | --- |
| Collection API | A pixel event is collected. |
| Browser | The image is shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website visitor | Link and pixel endpoints | address of the pixel | chiama | src/app/(collect)/p/[slug]/route.ts:12 | export async function GET |
| 2 | Pixel | Link and pixel endpoints | pixel record | legge | src/app/(collect)/p/[slug]/route.ts:35 | findPixel({ |
| 3 | Link and pixel endpoints | Collection API | view of the pixel | chiama | src/app/(collect)/p/[slug]/route.ts:62 | POST(req) |
| 4 | Link and pixel endpoints | Browser | one-pixel image | trasferisce | src/app/(collect)/p/[slug]/route.ts:64 | new NextResponse(image |

### Custom collection address

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Tracker, Docker proxy, Collection API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tracker | The tracker sends to the address of COLLECT_API_ENDPOINT. |

**Effects**

| node | what |
| --- | --- |
| Collection API | The request is served as POST /api/send. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tracker | Docker proxy | page view or event | chiama | src/tracker/index.ts:325 | __COLLECT_API_ENDPOINT__ |
| 2 | Docker proxy | Collection API | rewritten request | trasferisce | docker/proxy.ts:39 | NextResponse.rewrite(url, { headers: apiHeaders }) |

### Sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Login, Sign-in API, User, Two-factor credential, Sign-in session, Sign-in token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Sign-in session | The session is stored, where Redis is configured. |
| Sign-in token | The browser keeps the token. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Login | user name and password | usa | src/app/login/LoginForm.tsx:54 | name="username" |
| 2 | Login | Sign-in API | user name and password | chiama | src/app/login/LoginForm.tsx:22 | useUpdateQuery('/auth/login') |
| 3 | User | Sign-in API | account and password hash | legge | src/app/api/auth/login/route.ts:25 | getUserByUsername |
| 4 | Two-factor credential | Sign-in API | whether a second factor is on | legge | src/app/api/auth/login/route.ts:37 | twoFactorAuth.findUnique |
| 5 | Sign-in API | Sign-in session | session of the user | scrive | src/app/api/auth/login/route.ts:65 | saveAuth(session) |
| 6 | Login | Sign-in token | token | scrive | src/app/login/LoginForm.tsx:32 | setClientAuthToken(response.token) |

### Second factor of the sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Two-factor authentication, Two-factor API, Two-factor credential, Sign-in session, Sign-in token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Two-factor authentication | The code is submitted. |

**Effects**

| node | what |
| --- | --- |
| Sign-in token | The browser keeps the full token. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Two-factor authentication | one-time or backup code | usa | src/app/login/two-factor/LoginTwoFactorPage.tsx:65 | token, backupCode |
| 2 | Two-factor authentication | Two-factor API | code and partial token | chiama | src/components/hooks/queries/useTwoFactorVerifyMutation.ts:17 | /api/2fa/verify |
| 3 | Two-factor credential | Two-factor API | second factor of the user | legge | src/app/api/2fa/verify/route.ts:59 | twoFactorAuth.findUnique |
| 4 | Two-factor API | Sign-in session | full session | scrive | src/app/api/2fa/verify/route.ts:141 | saveAuth({ |
| 5 | Two-factor authentication | Sign-in token | full token | scrive | src/app/login/two-factor/LoginTwoFactorPage.tsx:66 | setClientAuthToken(data.token) |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Logout, Sign-in API, Sign-in session, Sign-in token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Logout | The logout page is opened. |

**Effects**

| node | what |
| --- | --- |
| Sign-in session | The session is deleted. |
| Sign-in token | The token is removed. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Logout | Sign-in API | end of the session | chiama | src/app/logout/LogoutPage.tsx:16 | post('/auth/logout') |
| 2 | Sign-in API | Sign-in session | session removed | scrive | src/app/api/auth/logout/route.ts:13 | redis.client.del(auth.authKey) |
| 3 | Logout | Sign-in token | token removed | scrive | src/app/logout/LogoutPage.tsx:20 | removeClientAuthToken() |

### Single sign-on entry

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Single sign-on, Sign-in token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Single sign-on | GET /sso with a token and a path. |

**Effects**

| node | what |
| --- | --- |
| Sign-in token | The browser keeps the token and goes to the path. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Single sign-on | Sign-in token | token of the address | scrive | src/app/sso/SSOPage.tsx:26 | setClientAuthToken(token) |

### Single sign-on token

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign-in API, User, Sign-in session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign-in API | POST /api/auth/sso |

**Effects**

| node | what |
| --- | --- |
| Sign-in session | A session is stored and its token answered. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign-in API | the signed-in user | legge | src/app/api/auth/sso/route.ts:19 | getUser(auth.user.id |
| 2 | Sign-in API | Sign-in session | session of one day | scrive | src/app/api/auth/sso/route.ts:20 | saveAuth({ |

### Session check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Web app, Sign-in API, Authentication, Sign-in session, User, Umami Cloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web app | A page of the app is opened. |

**Effects**

| node | what |
| --- | --- |
| User | The user of the session is known. |
| Umami Cloud | In cloud mode, a refused session goes to the cloud's login. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Sign-in API | token of the browser | chiama | src/components/hooks/queries/useLoginQuery.ts:13 | post('/auth/verify') |
| 2 | Sign-in API | Authentication | request | chiama | src/lib/request.ts:58 | checkAuth(request) |
| 3 | Sign-in session | Authentication | session of the token | legge | src/lib/auth.ts:108 | redis.client.get(authKey) |
| 4 | User | Authentication | account of the session | legge | src/lib/auth.ts:99 | getUser(userId |
| 5 | Web app | Umami Cloud | redirect to the cloud login | trasferisce | src/app/(main)/App.tsx:64 | process.env.cloudUrl |

### Two-factor enrolment

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Security, Two-factor API, Two-factor credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Security | The setup of the second factor is opened. |

**Effects**

| node | what |
| --- | --- |
| Two-factor credential | The second factor is on. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Security | request of a second factor | usa | src/app/(main)/settings/security/page.tsx:9 | Security |
| 2 | Security | Two-factor API | start of the enrolment | chiama | src/components/modals/TwoFactorSetupModal.tsx:69 | /2fa/setup/initiate |
| 3 | Two-factor API | Two-factor credential | encrypted secret | scrive | src/app/api/2fa/setup/initiate/route.ts:53 | twoFactorAuth.upsert |
| 4 | Security | Two-factor API | first code | chiama | src/components/modals/TwoFactorSetupModal.tsx:70 | /2fa/setup/confirm |
| 5 | Two-factor API | Two-factor credential | second factor on, backup codes | scrive | src/app/api/2fa/setup/confirm/route.ts:81 | twoFactorBackupCode.createMany |

### Two-factor removal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Security, Two-factor API, Two-factor credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Security | The second factor is turned off. |

**Effects**

| node | what |
| --- | --- |
| Two-factor credential | The credential and its codes are deleted. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Security | Two-factor API | password and code | chiama | src/components/modals/TwoFactorDisableModal.tsx:27 | /2fa/disable |
| 2 | Two-factor API | Two-factor credential | second factor removed | scrive | src/app/api/2fa/disable/route.ts:117 | twoFactorAuth.delete |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Security, Account API, User, Sign-in session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Security | The password form is submitted. |

**Effects**

| node | what |
| --- | --- |
| User | The password is replaced. |
| Sign-in session | The old session ends. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Security | old and new password | usa | src/app/(main)/settings/security/PasswordEditForm.tsx:22 | useUpdateQuery('/me/password') |
| 2 | Security | Account API | old and new password | chiama | src/app/(main)/settings/security/PasswordEditForm.tsx:22 | useUpdateQuery('/me/password') |
| 3 | Account API | User | new password hash | scrive | src/app/api/me/password/route.ts:36 | updateUser(userId |
| 4 | Account API | Sign-in session | old session removed | scrive | src/app/api/me/password/route.ts:42 | redis.client.del(auth.authKey) |

### API key creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, API keys, Account API, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API keys | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| API key | The key is stored and shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | API keys | name of the key | usa | src/app/(main)/settings/api-keys/ApiKeyAddForm.tsx:21 | useUpdateQuery('/me/api-keys') |
| 2 | API keys | Account API | name of the key | chiama | src/app/(main)/settings/api-keys/ApiKeyAddForm.tsx:21 | useUpdateQuery('/me/api-keys') |
| 3 | Account API | API key | hash and name of the key | scrive | src/app/api/me/api-keys/route.ts:39 | createApiKey({ |

### API key revocation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API keys, Account API, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API keys | The deletion is confirmed. |

**Effects**

| node | what |
| --- | --- |
| API key | The key no longer works. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API keys | Account API | key to delete | chiama | src/app/(main)/settings/api-keys/ApiKeyDeleteButton.tsx:16 | /me/api-keys/${keyId} |
| 2 | Account API | API key | key deleted | scrive | src/app/api/me/api-keys/[keyId]/route.ts:19 | deleteApiKey(keyId |

### API request with a key

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API developer, API client, Traffic API, Authentication, API key, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API client | A method of the client is called. |

**Effects**

| node | what |
| --- | --- |
| User | The request runs as the key's owner. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | API client | call of a method | usa | packages/api-client/README.md:17 | new UmamiClient( |
| 2 | API client | Traffic API | request with the key | chiama | packages/api-client/src/http.ts:179 | fetchImpl(request.url, init) |
| 3 | Traffic API | Authentication | request | chiama | src/lib/request.ts:58 | checkAuth(request) |
| 4 | API key | Authentication | key by its hash | legge | src/lib/auth.ts:44 | getApiKeyByHash(hashApiKey(token)) |
| 5 | User | Authentication | owner of the key | legge | src/lib/auth.ts:51 | getUser(apiKey.userId) |

### Website creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Websites, Websites API, Tracked website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Websites | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Tracked website | The website is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Websites | name and domain | usa | src/app/(main)/websites/WebsiteAddForm.tsx:17 | useUpdateQuery('/websites' |
| 2 | Websites | Websites API | name and domain | chiama | src/app/(main)/websites/WebsiteAddForm.tsx:17 | useUpdateQuery('/websites' |
| 3 | Websites API | Tracked website | new website | scrive | src/app/api/websites/route.ts:80 | createWebsite(data) |

### Website list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Websites, Account API, Websites API, Tracked website, Event, DuckDuckGo Icons |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Websites | The list is opened. |

**Effects**

| node | what |
| --- | --- |
| Websites | The websites are shown with their charts. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Websites | Account API | request of the websites | chiama | src/components/hooks/queries/useUserWebsitesQuery.ts:22 | /me/websites |
| 2 | Tracked website | Account API | websites of the user | legge | src/app/api/me/websites/route.ts:26 | getUserWebsites(auth.user.id |
| 3 | Websites | Websites API | request of the small charts | chiama | src/components/hooks/queries/useWebsiteListChartsQuery.ts:33 | /websites/charts |
| 4 | Event | Websites API | visits of each website | legge | src/app/api/websites/charts/route.ts:40 | getWebsiteListCharts(websiteIds |
| 5 | Websites | DuckDuckGo Icons | domain of the website | chiama | src/components/common/Favicon.tsx:16 | FAVICON_URL |

### Website change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Website settings, Websites API, Tracked website, Cached record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Website settings | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Tracked website | The website is changed. |
| Cached record | The copy is dropped. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website settings | Websites API | name, domain and recording | chiama | src/app/(main)/websites/[websiteId]/settings/WebsiteEditForm.tsx:8 | useUpdateQuery(`/websites/${websiteId}`) |
| 2 | Websites API | Tracked website | changed website | scrive | src/app/api/websites/[websiteId]/route.ts:72 | updateWebsite(websiteId |
| 3 | Websites API | Cached record | cached website removed | scrive | src/queries/prisma/website.ts:219 | redis.client.del(`website:${websiteId}`) |

### Website transfer

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Website settings, Websites API, Tracked website, Board |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Website settings | The transfer is confirmed. |

**Effects**

| node | what |
| --- | --- |
| Tracked website | The website belongs to the user or the team. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website settings | Websites API | new owner | chiama | src/app/(main)/websites/[websiteId]/settings/WebsiteTransferForm.tsx:33 | /transfer` |
| 2 | Websites API | Tracked website | website with its new owner | scrive | src/app/api/websites/[websiteId]/transfer/route.ts:30 | transferWebsite(websiteId |
| 3 | Websites API | Board | boards of the website | scrive | src/queries/prisma/website.ts:241 | tx.board.updateMany |

### Website data reset

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Website settings, Websites API, Event, Session, Tracked website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Website settings | The reset is confirmed. |

**Effects**

| node | what |
| --- | --- |
| Event | The collected data in PostgreSQL is deleted. |
| Tracked website | Older data is no longer counted. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website settings | Websites API | reset of the website | chiama | src/app/(main)/websites/[websiteId]/settings/WebsiteResetForm.tsx:16 | /reset` |
| 2 | Websites API | Event | events deleted | scrive | src/queries/prisma/website.ts:79 | tx.websiteEvent.deleteMany |
| 3 | Websites API | Session | sessions deleted | scrive | src/queries/prisma/website.ts:83 | tx.session.deleteMany |
| 4 | Websites API | Tracked website | time of the reset | scrive | src/queries/prisma/website.ts:271 | tx.website.update |

### Website deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Website settings, Websites API, Tracked website, Saved report, Segment, Annotation, Share, Cached record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Website settings | The deletion is confirmed. |

**Effects**

| node | what |
| --- | --- |
| Tracked website | The website and what belongs to it are gone. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website settings | Websites API | deletion of the website | chiama | src/app/(main)/websites/[websiteId]/settings/WebsiteDeleteForm.tsx:16 | useDeleteQuery(`/websites/${websiteId}`) |
| 2 | Websites API | Tracked website | website deleted | scrive | src/app/api/websites/[websiteId]/route.ts:125 | deleteWebsite(websiteId) |
| 3 | Websites API | Saved report | reports deleted | scrive | src/queries/prisma/website.ts:300 | tx.report.deleteMany |
| 4 | Websites API | Segment | segments deleted | scrive | src/queries/prisma/website.ts:304 | tx.segment.deleteMany |
| 5 | Websites API | Annotation | annotations deleted | scrive | src/queries/prisma/website.ts:308 | tx.annotation.deleteMany |
| 6 | Websites API | Share | shares deleted | scrive | src/queries/prisma/website.ts:312 | tx.share.deleteMany |
| 7 | Websites API | Cached record | cached website removed | scrive | src/queries/prisma/website.ts:334 | redis.client.del |

### Website overview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Overview, Traffic API, Permissions, Event, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Overview | A website is opened. |

**Effects**

| node | what |
| --- | --- |
| Overview | The numbers are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Overview | website and period | usa | src/components/hooks/useWebsiteNavItems.tsx:48 | renderPath('') |
| 2 | Overview | Traffic API | request of the totals | chiama | src/components/hooks/queries/useWebsiteStatsQuery.ts:31 | /stats` |
| 3 | Overview | Traffic API | request of the chart | chiama | src/components/hooks/queries/useWebsitePageviewsQuery.ts:25 | /pageviews` |
| 4 | Overview | Traffic API | request of the rankings | chiama | src/components/hooks/queries/useWebsiteMetricsQuery.ts:33 | /metrics` |
| 5 | Traffic API | Permissions | user or share, and section | chiama | src/app/api/websites/[websiteId]/pageviews/route.ts:24 | canViewWebsiteSection |
| 6 | Event | Traffic API | page views and events | legge | src/app/api/websites/[websiteId]/stats/route.ts:26 | getWebsiteStats(websiteId |
| 7 | Session | Traffic API | devices and places | legge | src/app/api/websites/[websiteId]/metrics/route.ts:56 | getSessionMetrics |

### Period comparison

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Compare, Traffic API, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Compare | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Compare | Both periods are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Compare | Traffic API | two periods | chiama | src/components/hooks/queries/useWebsiteStatsQuery.ts:31 | compare |
| 2 | Event | Traffic API | numbers of the other period | legge | src/app/api/websites/[websiteId]/stats/route.ts:35 | getWebsiteStats(websiteId |

### Real-time view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Real-time, Traffic API, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Real-time | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Real-time | The current activity is shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Real-time | Traffic API | request of the last minutes | chiama | src/components/hooks/queries/useRealtimeQuery.ts:10 | /realtime/${websiteId} |
| 2 | Event | Traffic API | latest activity | legge | src/app/api/realtime/[websiteId]/route.ts:44 | getRealtimeData(websiteId |

### Event exploration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Events, Events API, Event, Event property |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Events | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Events | Events and properties are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Events | Events API | request of the events | chiama | src/components/hooks/queries/useWebsiteEventsQuery.ts:28 | /events` |
| 2 | Event | Events API | events | legge | src/app/api/websites/[websiteId]/events/route.ts:31 | getWebsiteEvents(websiteId |
| 3 | Events | Events API | request of the properties | chiama | src/components/hooks/queries/useEventDataPropertiesQuery.ts:17 | /event-data/properties` |
| 4 | Event property | Events API | properties | legge | src/app/api/websites/[websiteId]/event-data/properties/route.ts:32 | getEventDataProperties(websiteId |

### Session exploration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Sessions, Sessions API, Session, Session property, Session link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sessions | The page or a session is opened. |

**Effects**

| node | what |
| --- | --- |
| Sessions | Sessions and their detail are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sessions | Sessions API | request of the sessions | chiama | src/components/hooks/queries/useWebsiteSessionsQuery.ts:23 | /sessions` |
| 2 | Session | Sessions API | sessions | legge | src/app/api/websites/[websiteId]/sessions/route.ts:31 | getWebsiteSessions(websiteId |
| 3 | Session link | Sessions API | identities of the session | legge | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts:32 | getLinkedDistinctIds |
| 4 | Session property | Sessions API | properties of the session | legge | src/app/api/websites/[websiteId]/sessions/[sessionId]/properties/route.ts:22 | getSessionData(websiteId |

### Session deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Sessions, Sessions API, Session, Event, Session replay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sessions | The deletion is confirmed; only with PostgreSQL alone. |

**Effects**

| node | what |
| --- | --- |
| Session | The session and its data are gone. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sessions | Sessions API | deletion of the session | chiama | src/app/(main)/websites/[websiteId]/sessions/SessionDeleteButton.tsx:30 | /sessions/${sessionId}` |
| 2 | Sessions API | Session | session deleted | scrive | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts:80 | deleteSession(websiteId |
| 3 | Sessions API | Event | its events deleted | scrive | src/queries/prisma/session.ts:106 | tx.websiteEvent.deleteMany |
| 4 | Sessions API | Session replay | its replays deleted | scrive | src/queries/prisma/session.ts:71 | tx.sessionReplay.deleteMany |

### Data export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Overview, Traffic API, Event, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Overview | The export button is pressed. |

**Effects**

| node | what |
| --- | --- |
| Overview | A ZIP of CSV files is saved by the browser. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Overview | Traffic API | request of the export | chiama | src/components/input/ExportButton.tsx:20 | /export` |
| 2 | Event | Traffic API | events, pages and referrers | legge | src/app/api/websites/[websiteId]/export/route.ts:33 | getPageviewMetrics |
| 3 | Session | Traffic API | browsers, systems, devices and countries | legge | src/app/api/websites/[websiteId]/export/route.ts:35 | getSessionMetrics |

### Goal definition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Goals, Reports API, Saved report |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Goals | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Saved report | The goal is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Goals | Reports API | name and parameters of the goal | chiama | src/app/(main)/websites/[websiteId]/(reports)/goals/GoalEditForm.tsx:32 | /goals${id |
| 2 | Reports API | Saved report | goal | scrive | src/app/api/websites/[websiteId]/goals/route.ts:30 | createReport({ |

### Goal result

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Goals, Reports API, Saved report, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Goals | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Goals | The result is shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Goals | Reports API | goal and period | chiama | src/components/hooks/queries/useGoalQuery.ts:12 | goals/${params.id}/stats |
| 2 | Saved report | Reports API | goal | legge | src/app/api/websites/[websiteId]/goals/[goalId]/stats/route.ts:16 | getReport(goalId) |
| 3 | Event | Reports API | events of the goal | legge | src/app/api/websites/[websiteId]/goals/[goalId]/stats/route.ts:23 | getGoal(websiteId |

### Funnel definition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Funnels, Reports API, Saved report |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Funnels | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Saved report | The funnel is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Funnels | Reports API | steps of the funnel | chiama | src/app/(main)/websites/[websiteId]/(reports)/funnels/FunnelEditForm.tsx:171 | /funnels${id |
| 2 | Reports API | Saved report | funnel | scrive | src/app/api/websites/[websiteId]/funnels/route.ts:30 | createReport({ |

### Funnel result

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Funnels, Reports API, Saved report, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Funnels | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Funnels | The result is shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Funnels | Reports API | funnel and period | chiama | src/components/hooks/queries/useFunnelQuery.ts:12 | funnels/${params.id}/stats |
| 2 | Saved report | Reports API | funnel | legge | src/app/api/websites/[websiteId]/funnels/[funnelId]/stats/route.ts:16 | getReport(funnelId) |
| 3 | Event | Reports API | events of the steps | legge | src/app/api/websites/[websiteId]/funnels/[funnelId]/stats/route.ts:23 | getFunnel(websiteId |

### Journey report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Journeys, Reports API, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Journeys | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Journeys | The paths are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Journeys | Reports API | steps and period | chiama | src/components/hooks/queries/useJourneyQuery.ts:11 | 'journeys' |
| 2 | Event | Reports API | paths of the visitors | legge | src/app/api/websites/[websiteId]/journeys/route.ts:17 | getJourney(websiteId |

### Retention report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Retention, Reports API, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Retention | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Retention | The returns are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Retention | Reports API | period | chiama | src/components/hooks/queries/useRetentionQuery.ts:10 | 'retention' |
| 2 | Event | Reports API | returns of the visitors | legge | src/app/api/websites/[websiteId]/retention/route.ts:17 | getRetention(websiteId |

### Attribution report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Attribution, Reports API, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attribution | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Attribution | The credited sources are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Attribution | Reports API | model and conversion | chiama | src/components/hooks/queries/useAttributionQuery.ts:13 | 'attribution' |
| 2 | Event | Reports API | sources of the conversions | legge | src/app/api/websites/[websiteId]/attribution/route.ts:20 | getAttribution(websiteId |

### Breakdown report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Breakdown, Reports API, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Breakdown | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Breakdown | The table is shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Breakdown | Reports API | fields and period | chiama | src/components/hooks/queries/useBreakdownQuery.ts:10 | 'breakdown' |
| 2 | Event | Reports API | numbers by the fields | legge | src/app/api/websites/[websiteId]/breakdown/route.ts:17 | getBreakdown(websiteId |

### Campaign report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | UTM Parameters, Reports API, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | UTM Parameters | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| UTM Parameters | The parameters are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | UTM Parameters | Reports API | parameter and period | chiama | src/components/hooks/queries/useUTMMetricsQuery.ts:9 | 'utm/metrics' |
| 2 | Event | Reports API | campaign parameters | legge | src/app/api/websites/[websiteId]/utm/metrics/route.ts:17 | getUTM( |

### Revenue report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Revenue, Reports API, Revenue record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Revenue | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Revenue | The revenue is shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Revenue | Reports API | currency and period | chiama | src/components/hooks/queries/useRevenueChartQuery.ts:34 | /revenue/chart` |
| 2 | Revenue record | Reports API | amounts | legge | src/app/api/websites/[websiteId]/revenue/chart/route.ts:33 | getRevenueChart(websiteId |

### Performance report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Performance, Reports API, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Performance | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Performance | The Web Vitals are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Performance | Reports API | period | chiama | src/components/hooks/queries/usePerformanceStatsQuery.ts:10 | 'performance/stats' |
| 2 | Event | Reports API | Web Vitals | legge | src/app/api/websites/[websiteId]/performance/stats/route.ts:18 | getPerformanceStats(websiteId |

### Heatmap view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Heatmaps, Replays and heatmaps API, Heatmap event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Heatmaps | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Heatmaps | The heatmap is drawn. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Heatmaps | Replays and heatmaps API | page and period | chiama | src/components/hooks/queries/useHeatmapQuery.ts:10 | 'heatmaps' |
| 2 | Heatmap event | Replays and heatmaps API | clicks and scrolls | legge | src/app/api/websites/[websiteId]/heatmaps/route.ts:17 | getHeatmap(websiteId |

### Replay playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Replays, Replays and heatmaps API, Session replay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Replays | A replay is opened. |

**Effects**

| node | what |
| --- | --- |
| Replays | The visit is played. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Replays | Replays and heatmaps API | replay | chiama | src/components/hooks/queries/useReplayQuery.ts:20 | /replays/${replayId}` |
| 2 | Session replay | Replays and heatmaps API | chunks of the recording | legge | src/app/api/websites/[websiteId]/replays/[replayId]/route.ts:94 | getReplayChunks(websiteId |

### Replay saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Replays, Replays and heatmaps API, Saved replay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Replays | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Saved replay | The replay is kept. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Replays | Replays and heatmaps API | name of the replay | chiama | src/app/(main)/websites/[websiteId]/replays/[replayId]/ReplaySaveForm.tsx:26 | /replays/saved/${replayId}` |
| 2 | Replays and heatmaps API | Saved replay | saved replay | scrive | src/app/api/websites/[websiteId]/replays/saved/[replayId]/route.ts:54 | createReplaySaved(websiteId |

### Error review

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Errors, Errors API, Error issue, Error occurrence |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Errors | The page is opened. |

**Effects**

| node | what |
| --- | --- |
| Errors | Issues and occurrences are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Errors | Errors API | filters | chiama | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:44 | /errors${path}` |
| 2 | Error issue | Errors API | issues | legge | src/app/api/websites/[websiteId]/errors/route.ts:10 | getErrorIssues(access.scope |
| 3 | Error occurrence | Errors API | occurrences | legge | src/app/api/websites/[websiteId]/errors/[issueId]/events/route.ts:13 | getErrorEvents(access.scope |

### Error issue status

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Errors, Errors API, Error issue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Errors | A status is chosen. |

**Effects**

| node | what |
| --- | --- |
| Error issue | The status is changed. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Errors | Errors API | new status | chiama | src/app/(main)/websites/[websiteId]/errors/[issueId]/ErrorIssuePage.tsx:48 | patch(`/websites/${websiteId}/errors/${issueId}` |
| 2 | Errors API | Error issue | status | scrive | src/app/api/websites/[websiteId]/errors/[issueId]/route.ts:21 | errorIssue.updateMany |

### Segment definition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Segments, Cohorts, Segments API, Segment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Segments | The form is submitted. |
| controllo dell'interfaccia | Cohorts | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Segment | The definition is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Segments | Segments API | filters of the segment | chiama | src/app/(main)/websites/[websiteId]/segments/SegmentEditForm.tsx:44 | /segments${segmentId |
| 2 | Cohorts | Segments API | action and period of the cohort | chiama | src/app/(main)/websites/[websiteId]/cohorts/CohortEditForm.tsx:44 | /segments${cohortId |
| 3 | Segments API | Segment | segment or cohort | scrive | src/app/api/websites/[websiteId]/segments/route.ts:72 | createSegment({ |

### Annotation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Overview, Annotations API, Annotation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Overview | The note is saved. |

**Effects**

| node | what |
| --- | --- |
| Annotation | The note is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Overview | Annotations API | date and note | chiama | src/app/(main)/websites/[websiteId]/annotations/AnnotationEditForm.tsx:46 | /annotations${annotation |
| 2 | Annotations API | Annotation | note | scrive | src/app/api/websites/[websiteId]/annotations/route.ts:61 | createAnnotation({ |

### Search Console queries

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Searches, Umami Cloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Searches | The page is opened, in cloud mode. |

**Effects**

| node | what |
| --- | --- |
| Searches | The queries are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Searches | Umami Cloud | website, dimension and period | chiama | src/components/hooks/queries/useSearchConsoleQuery.ts:57 | httpGet(getQueryUrl() |

### Advertising numbers

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Ads, Umami Cloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Ads | The page is opened, in cloud mode. |

**Effects**

| node | what |
| --- | --- |
| Ads | The numbers are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ads | Umami Cloud | website, dimension and period | chiama | src/components/hooks/queries/useGoogleAdsQuery.ts:71 | httpGet(getQueryUrl() |

### Board composition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Boards, Boards API, Board |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Boards | The board is saved. |

**Effects**

| node | what |
| --- | --- |
| Board | The board is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Boards | name and components | usa | src/app/(main)/boards/BoardEditForm.tsx:63 | '/boards' |
| 2 | Boards | Boards API | new or changed board | chiama | src/app/(main)/boards/BoardProvider.tsx:96 | post(`/boards/${boardData.id}` |
| 3 | Boards API | Board | board | scrive | src/app/api/boards/[boardId]/route.ts:84 | updateBoard(boardId |

### Board copy

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Boards, Boards API, Board |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Boards | The copy is confirmed. |

**Effects**

| node | what |
| --- | --- |
| Board | A copy is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Boards | Boards API | board to copy | chiama | src/app/(main)/boards/BoardCloneForm.tsx:57 | /clone` |
| 2 | Boards API | Board | copy of the board | scrive | src/app/api/boards/[boardId]/clone/route.ts:69 | createBoard({ |

### Dashboard composition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Dashboard, Boards API, Board |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | The dashboard is saved. |

**Effects**

| node | what |
| --- | --- |
| Board | The dashboard is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dashboard | Boards API | components of the dashboard | chiama | src/app/(main)/dashboard/DashboardProvider.tsx:73 | post('/dashboard' |
| 2 | Boards API | Board | board with the user's id | scrive | src/app/api/dashboard/route.ts:59 | createBoard({ |

### Website share creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Website settings, Shares API, Share |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Website settings | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Share | The share is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website settings | Shares API | name and allowed sections | chiama | src/app/(main)/websites/[websiteId]/settings/ShareEditForm.tsx:85 | /shares` |
| 2 | Shares API | Share | share with its slug | scrive | src/app/api/websites/[websiteId]/shares/route.ts:67 | createShare({ |

### Board share creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Boards, Boards API, Share |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Boards | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Share | The share is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Boards | Boards API | name of the share | chiama | src/app/(main)/boards/[boardId]/BoardShareCreateForm.tsx:35 | /boards/${boardId}/shares` |
| 2 | Boards API | Share | share of the board | scrive | src/app/api/boards/[boardId]/shares/route.ts:59 | createShare({ |

### Shared report view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Share viewer, Shared report, Shares API, Share, Cloud account, Traffic API, Authentication, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Shared report | GET /share/{slug} |

**Effects**

| node | what |
| --- | --- |
| Shared report | The allowed sections are shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Share viewer | Shared report | share link | usa | src/app/share/[slug]/layout.tsx:12 | ShareProvider slug={slug} |
| 2 | Shared report | Shares API | slug | chiama | src/components/hooks/queries/useShareTokenQuery.ts:11 | get(`/share/${slug}`) |
| 3 | Share | Shares API | share of the slug | legge | src/app/api/share/[slug]/route.ts:122 | getShareByCode(slug) |
| 4 | Cloud account | Shares API | branding of the account | legge | src/app/api/share/[slug]/route.ts:42 | white-label:${accountId} |
| 5 | Shared report | Traffic API | request with the share token | chiama | src/components/hooks/useApi.ts:23 | SHARE_TOKEN_HEADER |
| 6 | Traffic API | Authentication | request | chiama | src/lib/request.ts:58 | checkAuth(request) |
| 7 | Share | Authentication | share of the token, checked again | legge | src/lib/auth.ts:218 | getShare(token.shareId) |
| 8 | Event | Traffic API | numbers of the website | legge | src/app/api/websites/[websiteId]/stats/route.ts:26 | getWebsiteStats(websiteId |

### Link creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Links, Links API, Link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Links | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Link | The link is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Links | Links API | name, destination and slug | chiama | src/app/(main)/links/LinkEditForm.tsx:37 | '/links' |
| 2 | Links API | Link | link | scrive | src/app/api/links/route.ts:74 | createLink(data) |

### Pixel creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Pixels, Pixels API, Pixel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Pixels | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Pixel | The pixel is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Pixels | Pixels API | name and slug | chiama | src/app/(main)/pixels/PixelEditForm.tsx:35 | '/pixels' |
| 2 | Pixels API | Pixel | pixel | scrive | src/app/api/pixels/route.ts:70 | createPixel(data) |

### Team creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Teams, Teams API, Cloud account, Team |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Teams | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Team | The team is stored. |
| Cloud account | In cloud mode the team's plan is cached. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Teams | Teams API | name of the team | chiama | src/app/(main)/teams/TeamAddForm.tsx:22 | useUpdateQuery('/teams') |
| 2 | Teams API | Cloud account | plan of the team's owner | scrive | src/app/api/teams/route.ts:79 | redis.client.set( |
| 3 | Teams API | Team | team and its access code | scrive | src/app/api/teams/route.ts:69 | createTeam( |

### Team joining

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Teams, Teams API, Team, Team member |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Teams | The code is submitted. |

**Effects**

| node | what |
| --- | --- |
| Team member | The user is a member. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Teams | Teams API | access code | chiama | src/app/(main)/teams/TeamJoinForm.tsx:13 | useUpdateQuery('/teams/join') |
| 2 | Team | Teams API | team of the code | legge | src/app/api/teams/join/route.ts:20 | findTeam({ |
| 3 | Teams API | Team member | new member | scrive | src/app/api/teams/join/route.ts:37 | createTeamUser(auth.user.id |

### Team member role

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Teams, Teams API, Team member |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Teams | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| Team member | The role is changed. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Teams | Teams API | role of the member | chiama | src/app/(main)/teams/[teamId]/TeamMemberEditForm.tsx:26 | /teams/${teamId}/users/${userId}` |
| 2 | Teams API | Team member | role | scrive | src/app/api/teams/[teamId]/users/[userId]/route.ts:67 | updateTeamUser(teamUser.id |

### Team departure

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Teams, Teams API, Team member |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Teams | The departure is confirmed. |

**Effects**

| node | what |
| --- | --- |
| Team member | The membership is gone. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Teams | Teams API | member who leaves | chiama | src/app/(main)/teams/TeamLeaveForm.tsx:18 | /teams/${teamId}/users/${userId}` |
| 2 | Teams API | Team member | member removed | scrive | src/app/api/teams/[teamId]/users/[userId]/route.ts:109 | deleteTeamUser(teamId |

### Team deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Teams, Teams API, Team, Cached record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Teams | The deletion is confirmed. |

**Effects**

| node | what |
| --- | --- |
| Team | The team is gone. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Teams | Teams API | team to delete | chiama | src/app/(main)/teams/[teamId]/TeamDeleteForm.tsx:16 | useDeleteQuery(`/teams/${teamId}`) |
| 2 | Teams API | Team | team deleted | scrive | src/app/api/teams/[teamId]/route.ts:76 | deleteTeam(teamId) |
| 3 | Teams API | Cached record | cached links and pixels removed | scrive | src/queries/prisma/team.ts:212 | redis.client.del(`link:${slug}`) |

### User creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Administered users, Users API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administered users | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| User | The user is stored. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Administered users | name, password and role | usa | src/app/(main)/admin/users/UserAddForm.tsx:16 | useUpdateQuery(`/users`) |
| 2 | Administered users | Users API | name, password and role | chiama | src/app/(main)/admin/users/UserAddForm.tsx:16 | useUpdateQuery(`/users`) |
| 3 | Users API | User | new user | scrive | src/app/api/users/route.ts:37 | createUser({ |

### User change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administered users, Users API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administered users | The form is submitted. |

**Effects**

| node | what |
| --- | --- |
| User | The user is changed. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administered users | Users API | name, password and role | chiama | src/app/(main)/admin/users/[userId]/UserEditForm.tsx:19 | useUpdateQuery(`/users/${userId}`) |
| 2 | Users API | User | changed user | scrive | src/app/api/users/[userId]/route.ts:79 | updateUser(userId |

### User deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administered users, Users API, User, Tracked website, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administered users | The deletion is confirmed. |

**Effects**

| node | what |
| --- | --- |
| User | The user and what the user owns are gone. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administered users | Users API | user to delete | chiama | src/app/(main)/admin/users/UserDeleteForm.tsx:16 | useDeleteQuery(`/users/${userId}`) |
| 2 | Users API | User | user deleted | scrive | src/app/api/users/[userId]/route.ts:104 | deleteUser(userId) |
| 3 | Users API | Event | events of the user's websites deleted | scrive | src/queries/prisma/user.ts:216 | client.websiteEvent.deleteMany |
| 4 | Users API | Tracked website | websites of the user deleted | scrive | src/queries/prisma/user.ts:261 | client.website.deleteMany |

### Two-factor policy

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Security policy, Administration API, Application setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Security policy | The switch is changed. |

**Effects**

| node | what |
| --- | --- |
| Application setting | Everyone must have a second factor, or not. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Security policy | requirement of the second factor | usa | src/app/(main)/admin/security/AdminSecurityPage.tsx:11 | /admin/2fa/global |
| 2 | Security policy | Administration API | requirement of the second factor | chiama | src/app/(main)/admin/security/AdminSecurityPage.tsx:11 | /admin/2fa/global |
| 3 | Administration API | Application setting | requirement | scrive | src/app/api/admin/2fa/global/route.ts:31 | appSetting.upsert |

### Second factor reset by the administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administered users, Administration API, Two-factor credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administered users | The reset is confirmed. |

**Effects**

| node | what |
| --- | --- |
| Two-factor credential | The user has no second factor. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administered users | Administration API | user | chiama | src/app/(main)/admin/users/[userId]/UserTwoFactorSettings.tsx:47 | useDeleteQuery(`/admin/users/${userId}/2fa`) |
| 2 | Administration API | Two-factor credential | second factor removed | scrive | src/app/api/admin/users/[userId]/2fa/route.ts:78 | twoFactorAuth.deleteMany |

### Question from an assistant over HTTP

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | MCP client, MCP endpoint, Authentication, API key, MCP server, API client, Traffic API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP endpoint | POST /mcp, where MCP_ENABLED is 1. |

**Effects**

| node | what |
| --- | --- |
| Traffic API | The analytics are read as the key's owner. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | MCP endpoint | tool call with an API key | chiama | src/app/mcp/route.ts:76 | export async function POST |
| 2 | MCP endpoint | Authentication | API key | chiama | src/lib/mcp/auth.ts:26 | checkApiKeyAuth(request, token) |
| 3 | API key | Authentication | key by its hash | legge | src/lib/auth.ts:44 | getApiKeyByHash |
| 4 | MCP endpoint | MCP server | tool call | chiama | src/app/mcp/route.ts:57 | handler.fetch(request, { authInfo }) |
| 5 | MCP server | API client | read of the analytics | chiama | packages/mcp/src/tools/stats.ts:74 | client.getWebsiteStats({ |
| 6 | API client | MCP endpoint | request inside the process | chiama | src/app/mcp/route.ts:38 | createInProcessFetch() |
| 7 | MCP endpoint | Traffic API | request to the route's handler | chiama | src/lib/mcp/dispatch.ts:39 | websites/[websiteId]/stats/route |

### Question from a local assistant

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | MCP client, MCP server, API client, Traffic API, Umami Cloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | MCP server | An assistant starts umami-mcp. |

**Effects**

| node | what |
| --- | --- |
| Traffic API | The analytics of the named server are read. |
| Umami Cloud | The analytics of the hosted service are read. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | MCP server | tool call on standard input | chiama | packages/mcp/src/stdio.ts:60 | serveStdio( |
| 2 | MCP server | API client | read of the analytics | chiama | packages/mcp/src/tools/stats.ts:74 | client.getWebsiteStats({ |
| 3 | API client | Traffic API | request to the self-hosted server | chiama | packages/mcp/src/stdio.ts:44 | /api` |
| 4 | API client | Umami Cloud | request to the hosted API | chiama | packages/api-client/src/client.ts:57 | DEFAULT_BASE_URL |

### Legacy report request

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API developer, Legacy reports API, Saved report, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Legacy reports API | /api/reports and /api/websites/{websiteId}/reports, rewritten to /compat |

**Effects**

| node | what |
| --- | --- |
| Legacy reports API | The report is answered. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Legacy reports API | report request of the older API | chiama | next.config.ts:241 | /api/reports/:path* |
| 2 | Saved report | Legacy reports API | saved reports | legge | src/app/(compat)/compat/api/reports/route.ts:43 | getReports( |
| 3 | Event | Legacy reports API | events of the report | legge | src/app/(compat)/compat/api/reports/funnel/route.ts:23 | getFunnel(websiteId |

### Cloud plan limits

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Web app, Sign-in API, Cloud account, Umami Cloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web app | The app is opened in cloud mode. |

**Effects**

| node | what |
| --- | --- |
| Umami Cloud | An overdue owner is sent to the billing page. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Sign-in API | request of the subscription | chiama | src/components/hooks/useSubscription.ts:28 | /auth/subscription |
| 2 | Cloud account | Sign-in API | account and billing status | legge | src/lib/load.ts:43 | account:${userId} |
| 3 | Web app | Umami Cloud | redirect to the billing page | trasferisce | src/app/(main)/App.tsx:54 | /settings/billing |

### Update notice

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, Web app, Umami update service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web app | An administrator opens the app in production. |

**Effects**

| node | what |
| --- | --- |
| Web app | A newer version is announced. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Web app | app opened | usa | src/app/(main)/UpdateNotice.tsx:17 | user?.isAdmin |
| 2 | Web app | Umami update service | current version | chiama | src/store/version.ts:20 | fetch(`${UPDATES_URL} |

### Usage telemetry

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, System API, Umami telemetry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web app | The app is opened in production. |

**Effects**

| node | what |
| --- | --- |
| Umami telemetry | The browser loads the pixel. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | System API | request of the telemetry script | chiama | src/app/(main)/App.tsx:128 | /telemetry.js |
| 2 | System API | Umami telemetry | version, in an image address | trasferisce | src/app/api/scripts/telemetry/route.ts:18 | TELEMETRY_PIXEL |

### Self-tracking of the web app

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Tracker script file, Recorder script file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web app | The app is opened, where UMAMI_SELF_TRACK or UMAMI_SELF_RECORD is set. |

**Effects**

| node | what |
| --- | --- |
| Tracker script file | The app tracks itself. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tracker script file | Web app | tracker | legge | src/app/(main)/App.tsx:134 | /script.js |
| 2 | Recorder script file | Web app | recorder | legge | src/app/(main)/App.tsx:145 | /recorder.js |

### Language choice

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Preferences, Translations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Preferences | A language is chosen. |

**Effects**

| node | what |
| --- | --- |
| Preferences | The interface is in that language. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translations | Preferences | messages of the locale | legge | src/components/hooks/useLocale.ts:25 | /intl/messages/${locale}.json |

### Feature flag discovery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Vercel, System API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | System API | GET /.well-known/vercel/flags |

**Effects**

| node | what |
| --- | --- |
| System API | The declared flags are answered; none is declared today. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vercel | System API | request of the flags | chiama | src/app/.well-known/vercel/flags/route.ts:6 | createFlagsDiscoveryEndpoint |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Container image, System API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Container image | Every five seconds. |

**Effects**

| node | what |
| --- | --- |
| System API | The server answers that it is up. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | System API | health request | chiama | docker-compose.yml:19 | /api/heartbeat |

### Container start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Container image, Build scripts, Database, Tracker script file, Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container image | The container starts. |

**Effects**

| node | what |
| --- | --- |
| Database | The schema is up to date, with the first administrator. |
| Server | The server listens. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Container image | start of the container | attiva | README.md:89 | docker compose up -d |
| 2 | Container image | Build scripts | check and migration of the database | chiama | scripts/start-docker.sh:14 | node scripts/check-db.js |
| 3 | Build scripts | Database | pending migrations | scrive | scripts/check-db.js:76 | prisma migrate deploy |
| 4 | Build scripts | Tracker script file | custom collection endpoint | scrive | scripts/update-tracker.js:13 | fs.writeFileSync |
| 5 | Container image | Server | start of the server | attiva | scripts/start-docker.sh:21 | exec node server.js |

### Installation as a system service

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Container image, Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container image | The system service starts. |

**Effects**

| node | what |
| --- | --- |
| Server | The server runs under Podman. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Container image | installation of the service | attiva | podman/install-systemd-user-service:9 | systemctl --user enable |
| 2 | Container image | Server | start of the stack | attiva | podman/umami.service:9 | podman-compose -f podman-compose.yml up -d |

### Website record in the cache

| field | value |
| --- | --- |
| area | esercizio |
| types | dati, tecnico |
| nodes | Tracked website, Cached record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Tracked website | A website is read for collection and is not in the cache. |

**Effects**

| node | what |
| --- | --- |
| Cached record | The record is kept for a day. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tracked website | Cached record | website record | stessa informazione | src/lib/load.ts:10 | getWebsite(websiteId), 86400 |

### API contract across its copies

| field | value |
| --- | --- |
| area | esercizio |
| types | dati, devops |
| nodes | Maintainer, API contract, OpenAPI document, API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API contract | pnpm generate:api |

**Effects**

| node | what |
| --- | --- |
| API client | The generated operations follow the routes. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | API contract | generation of the document | attiva | package.json:50 | openapi:generate |
| 2 | API contract | OpenAPI document | operations of the API | stessa informazione | scripts/generate-openapi.ts:12 | writeFile(outputFile |
| 3 | OpenAPI document | API client | operations of the API | stessa informazione | scripts/generate-api-client.ts:280 | readFile(specFile |

### Geolocation data download

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Build scripts, MaxMind, GitHub, Geolocation database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build scripts | pnpm build:geo, part of the build |

**Effects**

| node | what |
| --- | --- |
| Geolocation database | The file is in geo/. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Build scripts | build of the app | attiva | README.md:59 | pnpm run build |
| 2 | MaxMind | Build scripts | GeoLite2 database | trasferisce | scripts/build-geo.js:28 | download.maxmind.com |
| 3 | GitHub | Build scripts | redistributed GeoLite2 database | trasferisce | scripts/build-geo.js:31 | node-geolite2-redist |
| 4 | Build scripts | Geolocation database | city database | scrive | scripts/build-geo.js:95 | fs.createWriteStream(filename) |

### Tracker and recorder build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Tracker, Recorder, Tracker script file, Recorder script file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Tracker | pnpm build:tracker |
| comando | Recorder | pnpm build:recorder |

**Effects**

| node | what |
| --- | --- |
| Tracker script file | The tracker is built. |
| Recorder script file | The recorder is built. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Tracker | build of the script | attiva | package.json:29 | rollup.tracker.config.js |
| 2 | Maintainer | Recorder | build of the script | attiva | package.json:32 | rollup.recorder.config.js |
| 3 | Tracker | Tracker script file | minified script | trasferisce | rollup.tracker.config.js:9 | public/script.js |
| 4 | Recorder | Recorder script file | minified script | trasferisce | rollup.recorder.config.js:10 | public/recorder.js |

### Build telemetry

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Build scripts, Umami telemetry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build scripts | pnpm build, after it |

**Effects**

| node | what |
| --- | --- |
| Umami telemetry | The build is counted, unless DISABLE_TELEMETRY is set. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Build scripts | Umami telemetry | version and platform | chiama | scripts/telemetry.js:29 | fetch(url |

### Font download

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Web app, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Web app | next build |

**Effects**

| node | what |
| --- | --- |
| Web app | The typeface is served with the app. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Google Fonts | Web app | Inter typeface | legge | src/app/layout.tsx:14 | Inter({ |

### Language data download

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Build scripts, GitHub, Translations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build scripts | pnpm build:languages |

**Effects**

| node | what |
| --- | --- |
| Translations | The name files are refreshed. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Build scripts | download of the names | attiva | package.json:34 | download:languages |
| 2 | GitHub | Build scripts | language and country names | trasferisce | scripts/download-language-names.js:13 | umpirsky/language-list |
| 3 | Build scripts | Translations | names of a locale | scrive | scripts/download-language-names.js:26 | createWriteStream(filepath) |

### Demo data

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Demo data generator, Tracked website, Session, Event, Revenue record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Demo data generator | pnpm db:seed |

**Effects**

| node | what |
| --- | --- |
| Event | Two demo websites have traffic. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Demo data generator | days to generate | attiva | package.json:69 | db:seed |
| 2 | Demo data generator | Tracked website | demo websites | scrive | scripts/seed/index.ts:144 | prisma.website.create |
| 3 | Demo data generator | Session | demo sessions | scrive | scripts/seed/index.ts:62 | prisma.session.createMany |
| 4 | Demo data generator | Event | demo events | scrive | scripts/seed/index.ts:78 | prisma.websiteEvent.createMany |
| 5 | Demo data generator | Revenue record | demo revenue | scrive | scripts/seed/index.ts:110 | prisma.revenue.createMany |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Workflows, API contract, API client, MCP server, Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | A push or a pull request. |

**Effects**

| node | what |
| --- | --- |
| Server | The app is tested and built. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Workflows | push or pull request | attiva | .github/workflows/ci.yml:3 | on: [push, pull_request] |
| 2 | Workflows | API contract | check of the contract | chiama | .github/workflows/ci.yml:34 | openapi:check --explicit |
| 3 | Workflows | API client | check of the generated client | chiama | .github/workflows/ci.yml:35 | check:api:client |
| 4 | Workflows | MCP server | build and tests of the packages | chiama | .github/workflows/ci.yml:38 | test:packages |
| 5 | Workflows | Server | unit tests and build | chiama | .github/workflows/ci.yml:39 | pnpm build |

### Release of the container image

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Workflows, Container image, GitHub Container Registry, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | A version tag is pushed, or the workflow is started by hand. |

**Effects**

| node | what |
| --- | --- |
| GitHub Container Registry | The image is published. |
| Docker Hub | The image is published. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Workflows | version tag | attiva | .github/workflows/cd.yml:6 | v*.*.* |
| 2 | Workflows | Container image | build for two platforms | chiama | .github/workflows/cd.yml:112 | linux/amd64,linux/arm64 |
| 3 | Container image | GitHub Container Registry | image | trasferisce | .github/workflows/cd.yml:108 | Build and push to GHCR |
| 4 | Container image | Docker Hub | image | trasferisce | .github/workflows/cd.yml:118 | Build and push to Docker Hub |

### Release of the cloud image

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Workflows, Container image, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | A push on the branch analytics or cloud. |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | The cloud image is published. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Workflows | push on the analytics or cloud branch | attiva | .github/workflows/cd-cloud.yml:6 | analytics |
| 2 | Workflows | Container image | build | chiama | .github/workflows/cd-cloud.yml:21 | docker-build-push |
| 3 | Container image | Docker Hub | cloud image | trasferisce | .github/workflows/cd-cloud.yml:25 | cloud-latest |

### Secret scan

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Workflows |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Workflows | A push, a pull request or a manual start. |

**Effects**

| node | what |
| --- | --- |
| Workflows | A leaked secret fails the run. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Workflows | history to scan | attiva | .github/workflows/gitleaks.yml:50 | gitleaks git --redact |

### Closing of stale issues

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Stale issue sweep, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stale issue sweep | Every day at 01:30 UTC. |

**Effects**

| node | what |
| --- | --- |
| GitHub | Inactive issues are marked and closed. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stale issue sweep | GitHub | stale label or closure | scrive | .github/workflows/stale-issues.yml:13 | actions/stale |

### API test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Build scripts, Container image, API test suite, Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build scripts | pnpm test:api |

**Effects**

| node | what |
| --- | --- |
| API test suite | Tests and endpoint coverage are reported. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Build scripts | start of the suite | attiva | package.json:63 | scripts/test-api.ts |
| 2 | Build scripts | Container image | build and start of the stack | chiama | scripts/test-api.ts:320 | run('docker' |
| 3 | Build scripts | API test suite | address of the server | chiama | scripts/test-api.ts:355 | playwright.api.config.ts |
| 4 | API test suite | Server | requests of the tests | chiama | tests/api/global-setup.ts:23 | /api/heartbeat |

### Browser test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Browser test suite, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Browser test suite | pnpm test:e2e |

**Effects**

| node | what |
| --- | --- |
| Browser test suite | The results are reported. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Browser test suite | start of the suite | attiva | package.json:59 | playwright test |
| 2 | Browser test suite | Web app | start and drive of the app | chiama | playwright.config.ts:25 | pnpm dev |

### Component package build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Build scripts, Component package |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build scripts | pnpm build:components |

**Effects**

| node | what |
| --- | --- |
| Component package | The components are bundled into dist. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Build scripts | new version of the package | attiva | package.json:27 | bump-components.js |
| 2 | Build scripts | Component package | version of the package | scrive | scripts/bump-components.js:45 | fs.writeFileSync(packageFile |

### Deployment to a hosting platform

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Server, Vercel, Netlify, Heroku |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Server | A deployment on the platform. |

**Effects**

| node | what |
| --- | --- |
| Vercel | The server runs there. |
| Netlify | The server runs there. |
| Heroku | The server runs there. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Server | choice of the platform | usa | next.config.ts:226 | standalone |
| 2 | Server | Vercel | install command | trasferisce | vercel.json:3 | installCommand |
| 3 | Server | Netlify | Next.js plugin and geolocation files | trasferisce | netlify.toml:5 | @netlify/plugin-nextjs |
| 4 | Server | Heroku | app manifest with its database | trasferisce | app.json:7 | heroku-postgresql |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | packages/api-client | packages/api-client/package.json |
| npm-package | packages/mcp | packages/mcp/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| umami | module | app | web | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, css, sql, shell | `[{"tool": "pnpm", "version": "12.3.4", "declared_in": "package.json"}, {"tool": "node", "version": "22.23.4-alpine", "declared_in": "Dockerfile"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/ci.yml"}, {"tool": "typescript", "version": "^6.0.3", "declared_in": "package.json"}]` | nextjs, react, react-dom, prisma, zod, vitest, vite, playwright, rollup, typescript, biomejs, esbuild, testinglibrary, lucideicons, pnpm, docker, docker-compose | `{"command": "next start", "declared_in": "package.json", "port": 3000}` | `{"command": "vitest run", "declared_in": "package.json"}` | Umami, a privacy-focused web analytics Next.js app with its tracker script, API and dashboard. |
| @umami/api-client | module | library |  | no | packages/api-client | pnpm | packages/api-client/package.json | pnpm-lock.yaml | typescript | `[{"tool": "typescript", "version": "^6.0.3", "declared_in": "packages/api-client/package.json"}]` | vitest, typescript, pnpm |  | `{"command": "vitest run", "declared_in": "packages/api-client/package.json"}` | TypeScript client for the Umami API, generated from the Umami OpenAPI contract. |
| @umami/mcp | module | service |  | yes | packages/mcp | pnpm | packages/mcp/package.json | pnpm-lock.yaml | typescript, javascript | `[{"tool": "node", "version": ">=20", "declared_in": "packages/mcp/package.json"}, {"tool": "typescript", "version": "^6.0.3", "declared_in": "packages/mcp/package.json"}]` | mcp, zod, vitest, typescript, pnpm | `{"command": "node dist/cli.js", "declared_in": "packages/mcp/package.json", "port": null}` | `{"command": "vitest run", "declared_in": "packages/mcp/package.json"}` | Model Context Protocol server that exposes Umami analytics to AI clients. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| dependency | umami | @umami/api-client | package.json:88 | src/app/mcp/route.ts:1 | workspace:* |
| dependency | umami | @umami/mcp | package.json:89 | src/app/mcp/route.ts:3 | workspace:* |
| codegen | umami | @umami/api-client | package.json:51 | scripts/generate-api-client.ts:300 | public/openapi.json |
| http | @umami/api-client | umami | packages/api-client/src/client.ts:57 | packages/api-client/src/http.ts:179 | the base URL given to the client |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | prisma/schema.prisma:8, docker-compose.yml:24, docker-compose.test.yml:45, app.json:7 | postgresql | src/lib/prisma.ts, scripts/check-db.js:18, scripts/seed/index.ts:273 |  |
|  | database | package.json:79, docker-compose.test.yml:70 | clickhouse | src/lib/clickhouse.ts:56 |  |
|  | database | package.json:131, src/lib/redis.ts:106 | redis | src/lib/redis.ts:17, src/lib/auth.ts:184, src/lib/load.ts:10 |  |
|  | coda | package.json:111, src/lib/kafka.ts:15 | apache_kafka | src/lib/kafka.ts:60 |  |
|  | servizio o API | scripts/build-geo.js:28 | maxmind | scripts/build-geo.js:47 |  |
|  | servizio o API | scripts/build-geo.js:31, scripts/download-country-names.js:13, scripts/download-language-names.js:13 | github | scripts/build-geo.js:47, scripts/download-language-names.js:25 |  |
|  | servizio o API | .github/workflows/ci.yml, .github/workflows/cd.yml, .github/workflows/cd-cloud.yml, .github/workflows/gitleaks.yml, .github/workflows/stale-issues.yml | github.actions |  |  |
|  | servizio o API | .github/workflows/cd.yml:118, .github/workflows/cd-cloud.yml:27 | docker-hub |  |  |
| GitHub Container Registry | servizio o API | .github/workflows/cd.yml:39, docker-compose.yml:4, podman/podman-compose.yml:6 |  |  |  |
|  | servizio o API | src/lib/constants.ts:25 | duckduckgo-icons | src/components/common/Favicon.tsx:16 |  |
| Google Fonts | servizio o API | src/app/layout.tsx:3 |  | src/app/layout.tsx:14 |  |
| Umami Cloud | servizio o API | next.config.ts:17, next.config.ts:204, packages/api-client/src/http.ts:5 |  | src/components/hooks/queries/useGoogleAdsQuery.ts:71, src/components/hooks/queries/useSearchConsoleQuery.ts:57, src/app/(main)/App.tsx:54, packages/api-client/src/client.ts:57 |  |
| Umami update service | servizio o API | src/lib/constants.ts:23 |  | src/store/version.ts:20 | https://api.umami.is/v1/updates |
| Umami telemetry | servizio o API | scripts/telemetry.js:9, src/lib/constants.ts:24 |  | scripts/telemetry.js:29, src/app/api/scripts/telemetry/route.ts:18 | https://api.umami.is/v1/telemetry |
|  | servizio o API | vercel.json:2, src/app/.well-known/vercel/flags/route.ts:6 | vercel |  |  |
|  | servizio o API | netlify.toml:5, package.json:145 | netlify |  |  |
|  | servizio o API | app.json:7 | heroku |  |  |

## 9. Entry points

### route

| module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- |
| umami | GET | /p/[slug] | src/app/(collect)/p/[slug]/route.ts::GET | src/app/(collect)/p/[slug]/route.ts:12 | GET |
| umami | GET | /q/[slug] | src/app/(collect)/q/[slug]/route.ts::GET | src/app/(collect)/q/[slug]/route.ts:11 | GET |
| umami | POST | /compat/api/reports/attribution | src/app/(compat)/compat/api/reports/attribution/route.ts::POST | src/app/(compat)/compat/api/reports/attribution/route.ts:10 | POST |
| umami | POST | /compat/api/reports/breakdown | src/app/(compat)/compat/api/reports/breakdown/route.ts::POST | src/app/(compat)/compat/api/reports/breakdown/route.ts:7 | POST |
| umami | POST | /compat/api/reports/funnel | src/app/(compat)/compat/api/reports/funnel/route.ts::POST | src/app/(compat)/compat/api/reports/funnel/route.ts:7 | POST |
| umami | POST | /compat/api/reports/goal | src/app/(compat)/compat/api/reports/goal/route.ts::POST | src/app/(compat)/compat/api/reports/goal/route.ts:7 | POST |
| umami | POST | /compat/api/reports/heatmap | src/app/(compat)/compat/api/reports/heatmap/route.ts::POST | src/app/(compat)/compat/api/reports/heatmap/route.ts:7 | POST |
| umami | POST | /compat/api/reports/journey | src/app/(compat)/compat/api/reports/journey/route.ts::POST | src/app/(compat)/compat/api/reports/journey/route.ts:7 | POST |
| umami | POST | /compat/api/reports/performance | src/app/(compat)/compat/api/reports/performance/route.ts::POST | src/app/(compat)/compat/api/reports/performance/route.ts:11 | POST |
| umami | POST | /compat/api/reports/retention | src/app/(compat)/compat/api/reports/retention/route.ts::POST | src/app/(compat)/compat/api/reports/retention/route.ts:7 | POST |
| umami | POST | /compat/api/reports/revenue | src/app/(compat)/compat/api/reports/revenue/route.ts::POST | src/app/(compat)/compat/api/reports/revenue/route.ts:13 | POST |
| umami | GET | /compat/api/reports | src/app/(compat)/compat/api/reports/route.ts::GET | src/app/(compat)/compat/api/reports/route.ts:14 | GET |
| umami | POST | /compat/api/reports | src/app/(compat)/compat/api/reports/route.ts::POST | src/app/(compat)/compat/api/reports/route.ts:59 | POST |
| umami | POST | /compat/api/reports/utm | src/app/(compat)/compat/api/reports/utm/route.ts::POST | src/app/(compat)/compat/api/reports/utm/route.ts:8 | POST |
| umami | GET | /compat/api/reports/[reportId] | src/app/(compat)/compat/api/reports/[reportId]/route.ts::GET | src/app/(compat)/compat/api/reports/[reportId]/route.ts:7 | GET |
| umami | POST | /compat/api/reports/[reportId] | src/app/(compat)/compat/api/reports/[reportId]/route.ts::POST | src/app/(compat)/compat/api/reports/[reportId]/route.ts:29 | POST |
| umami | DELETE | /compat/api/reports/[reportId] | src/app/(compat)/compat/api/reports/[reportId]/route.ts::DELETE | src/app/(compat)/compat/api/reports/[reportId]/route.ts:64 | DELETE |
| umami | GET | /compat/api/websites/[websiteId]/reports | src/app/(compat)/compat/api/websites/[websiteId]/reports/route.ts::GET | src/app/(compat)/compat/api/websites/[websiteId]/reports/route.ts:8 | GET |
| umami | GET | /.well-known/vercel/flags | src/app/.well-known/vercel/flags/route.ts::GET | src/app/.well-known/vercel/flags/route.ts:6 | GET |
| umami | POST | /api/2fa/disable | src/app/api/2fa/disable/route.ts::POST | src/app/api/2fa/disable/route.ts:16 | POST |
| umami | POST | /api/2fa/setup/cancel | src/app/api/2fa/setup/cancel/route.ts::POST | src/app/api/2fa/setup/cancel/route.ts:5 | POST |
| umami | POST | /api/2fa/setup/confirm | src/app/api/2fa/setup/confirm/route.ts::POST | src/app/api/2fa/setup/confirm/route.ts:15 | POST |
| umami | POST | /api/2fa/setup/initiate | src/app/api/2fa/setup/initiate/route.ts::POST | src/app/api/2fa/setup/initiate/route.ts:16 | POST |
| umami | GET | /api/2fa/status | src/app/api/2fa/status/route.ts::GET | src/app/api/2fa/status/route.ts:7 | GET |
| umami | POST | /api/2fa/verify | src/app/api/2fa/verify/route.ts::POST | src/app/api/2fa/verify/route.ts:23 | POST |
| umami | POST | /api/admin/2fa/global | src/app/api/admin/2fa/global/route.ts::POST | src/app/api/admin/2fa/global/route.ts:8 | POST |
| umami | GET | /api/admin/teams | src/app/api/admin/teams/route.ts::GET | src/app/api/admin/teams/route.ts:8 | GET |
| umami | POST | /api/admin/teams/[teamId]/2fa | src/app/api/admin/teams/[teamId]/2fa/route.ts::POST | src/app/api/admin/teams/[teamId]/2fa/route.ts:8 | POST |
| umami | GET | /api/admin/users | src/app/api/admin/users/route.ts::GET | src/app/api/admin/users/route.ts:8 | GET |
| umami | GET | /api/admin/users/[userId]/2fa | src/app/api/admin/users/[userId]/2fa/route.ts::GET | src/app/api/admin/users/[userId]/2fa/route.ts:9 | GET |
| umami | POST | /api/admin/users/[userId]/2fa | src/app/api/admin/users/[userId]/2fa/route.ts::POST | src/app/api/admin/users/[userId]/2fa/route.ts:31 | POST |
| umami | DELETE | /api/admin/users/[userId]/2fa | src/app/api/admin/users/[userId]/2fa/route.ts::DELETE | src/app/api/admin/users/[userId]/2fa/route.ts:60 | DELETE |
| umami | GET | /api/admin/websites | src/app/api/admin/websites/route.ts::GET | src/app/api/admin/websites/route.ts:9 | GET |
| umami | POST | /api/auth/login | src/app/api/auth/login/route.ts::POST | src/app/api/auth/login/route.ts:16 | POST |
| umami | POST | /api/auth/logout | src/app/api/auth/logout/route.ts::POST | src/app/api/auth/logout/route.ts:5 | POST |
| umami | POST | /api/auth/sso | src/app/api/auth/sso/route.ts::POST | src/app/api/auth/sso/route.ts:8 | POST |
| umami | GET | /api/auth/subscription | src/app/api/auth/subscription/route.ts::GET | src/app/api/auth/subscription/route.ts:13 | GET |
| umami | POST | /api/auth/verify | src/app/api/auth/verify/route.ts::POST | src/app/api/auth/verify/route.ts:6 | POST |
| umami | POST | /api/batch | src/app/api/batch/route.ts::POST | src/app/api/batch/route.ts:9 | POST |
| umami | GET | /api/boards | src/app/api/boards/route.ts::GET | src/app/api/boards/route.ts:15 | GET |
| umami | POST | /api/boards | src/app/api/boards/route.ts::POST | src/app/api/boards/route.ts:35 | POST |
| umami | POST | /api/boards/[boardId]/clone | src/app/api/boards/[boardId]/clone/route.ts::POST | src/app/api/boards/[boardId]/clone/route.ts:18 | POST |
| umami | GET | /api/boards/[boardId] | src/app/api/boards/[boardId]/route.ts::GET | src/app/api/boards/[boardId]/route.ts:15 | GET |
| umami | POST | /api/boards/[boardId] | src/app/api/boards/[boardId]/route.ts::POST | src/app/api/boards/[boardId]/route.ts:33 | POST |
| umami | DELETE | /api/boards/[boardId] | src/app/api/boards/[boardId]/route.ts::DELETE | src/app/api/boards/[boardId]/route.ts:92 | DELETE |
| umami | GET | /api/boards/[boardId]/shares | src/app/api/boards/[boardId]/shares/route.ts::GET | src/app/api/boards/[boardId]/shares/route.ts:11 | GET |
| umami | POST | /api/boards/[boardId]/shares | src/app/api/boards/[boardId]/shares/route.ts::POST | src/app/api/boards/[boardId]/shares/route.ts:39 | POST |
| umami | GET | /api/dashboard | src/app/api/dashboard/route.ts::GET | src/app/api/dashboard/route.ts:7 | GET |
| umami | POST | /api/dashboard | src/app/api/dashboard/route.ts::POST | src/app/api/dashboard/route.ts:23 | POST |
| umami | GET | /api/heartbeat | src/app/api/heartbeat/route.ts::GET | src/app/api/heartbeat/route.ts:1 | GET |
| umami | GET | /api/links/charts | src/app/api/links/charts/route.ts::GET | src/app/api/links/charts/route.ts:21 | GET |
| umami | GET | /api/links | src/app/api/links/route.ts::GET | src/app/api/links/route.ts:11 | GET |
| umami | POST | /api/links | src/app/api/links/route.ts::POST | src/app/api/links/route.ts:31 | POST |
| umami | GET | /api/links/[linkId] | src/app/api/links/[linkId]/route.ts::GET | src/app/api/links/[linkId]/route.ts:8 | GET |
| umami | POST | /api/links/[linkId] | src/app/api/links/[linkId]/route.ts::POST | src/app/api/links/[linkId]/route.ts:26 | POST |
| umami | DELETE | /api/links/[linkId] | src/app/api/links/[linkId]/route.ts::DELETE | src/app/api/links/[linkId]/route.ts:60 | DELETE |
| umami | GET | /api/links/[linkId]/shares | src/app/api/links/[linkId]/shares/route.ts::GET | src/app/api/links/[linkId]/shares/route.ts:11 | GET |
| umami | POST | /api/links/[linkId]/shares | src/app/api/links/[linkId]/shares/route.ts::POST | src/app/api/links/[linkId]/shares/route.ts:39 | POST |
| umami | GET | /api/me/api-keys | src/app/api/me/api-keys/route.ts::GET | src/app/api/me/api-keys/route.ts:8 | GET |
| umami | POST | /api/me/api-keys | src/app/api/me/api-keys/route.ts::POST | src/app/api/me/api-keys/route.ts:22 | POST |
| umami | DELETE | /api/me/api-keys/[keyId] | src/app/api/me/api-keys/[keyId]/route.ts::DELETE | src/app/api/me/api-keys/[keyId]/route.ts:6 | DELETE |
| umami | POST | /api/me/password | src/app/api/me/password/route.ts::POST | src/app/api/me/password/route.ts:9 | POST |
| umami | GET | /api/me | src/app/api/me/route.ts::GET | src/app/api/me/route.ts:5 | GET |
| umami | GET | /api/me/teams | src/app/api/me/teams/route.ts::GET | src/app/api/me/teams/route.ts:7 | GET |
| umami | GET | /api/me/websites | src/app/api/me/websites/route.ts::GET | src/app/api/me/websites/route.ts:7 | GET |
| umami | GET | /api/pixels/charts | src/app/api/pixels/charts/route.ts::GET | src/app/api/pixels/charts/route.ts:21 | GET |
| umami | GET | /api/pixels | src/app/api/pixels/route.ts::GET | src/app/api/pixels/route.ts:10 | GET |
| umami | POST | /api/pixels | src/app/api/pixels/route.ts::POST | src/app/api/pixels/route.ts:30 | POST |
| umami | GET | /api/pixels/[pixelId] | src/app/api/pixels/[pixelId]/route.ts::GET | src/app/api/pixels/[pixelId]/route.ts:7 | GET |
| umami | POST | /api/pixels/[pixelId] | src/app/api/pixels/[pixelId]/route.ts::POST | src/app/api/pixels/[pixelId]/route.ts:25 | POST |
| umami | DELETE | /api/pixels/[pixelId] | src/app/api/pixels/[pixelId]/route.ts::DELETE | src/app/api/pixels/[pixelId]/route.ts:57 | DELETE |
| umami | GET | /api/pixels/[pixelId]/shares | src/app/api/pixels/[pixelId]/shares/route.ts::GET | src/app/api/pixels/[pixelId]/shares/route.ts:11 | GET |
| umami | POST | /api/pixels/[pixelId]/shares | src/app/api/pixels/[pixelId]/shares/route.ts::POST | src/app/api/pixels/[pixelId]/shares/route.ts:39 | POST |
| umami | GET | /api/realtime/[websiteId] | src/app/api/realtime/[websiteId]/route.ts::GET | src/app/api/realtime/[websiteId]/route.ts:10 | GET |
| umami | OPTIONS | /api/record | src/app/api/record/route.ts::OPTIONS | src/app/api/record/route.ts:103 | OPTIONS |
| umami | POST | /api/record | src/app/api/record/route.ts::POST | src/app/api/record/route.ts:107 | POST |
| umami | GET | /api/scripts/telemetry | src/app/api/scripts/telemetry/route.ts::GET | src/app/api/scripts/telemetry/route.ts:3 | GET |
| umami | POST | /api/send | src/app/api/send/route.ts::POST | src/app/api/send/route.ts:23 | POST |
| umami | GET | /api/share/id/[shareId] | src/app/api/share/id/[shareId]/route.ts::GET | src/app/api/share/id/[shareId]/route.ts:8 | GET |
| umami | POST | /api/share/id/[shareId] | src/app/api/share/id/[shareId]/route.ts::POST | src/app/api/share/id/[shareId]/route.ts:30 | POST |
| umami | DELETE | /api/share/id/[shareId] | src/app/api/share/id/[shareId]/route.ts::DELETE | src/app/api/share/id/[shareId]/route.ts:73 | DELETE |
| umami | POST | /api/share | src/app/api/share/route.ts::POST | src/app/api/share/route.ts:10 | POST |
| umami | GET | /api/share/[slug] | src/app/api/share/[slug]/route.ts::GET | src/app/api/share/[slug]/route.ts:119 | GET |
| umami | POST | /api/teams/join | src/app/api/teams/join/route.ts::POST | src/app/api/teams/join/route.ts:7 | POST |
| umami | GET | /api/teams | src/app/api/teams/route.ts::GET | src/app/api/teams/route.ts:13 | GET |
| umami | POST | /api/teams | src/app/api/teams/route.ts::POST | src/app/api/teams/route.ts:32 | POST |
| umami | GET | /api/teams/[teamId]/boards | src/app/api/teams/[teamId]/boards/route.ts::GET | src/app/api/teams/[teamId]/boards/route.ts:8 | GET |
| umami | GET | /api/teams/[teamId]/links | src/app/api/teams/[teamId]/links/route.ts::GET | src/app/api/teams/[teamId]/links/route.ts:8 | GET |
| umami | GET | /api/teams/[teamId]/pixels | src/app/api/teams/[teamId]/pixels/route.ts::GET | src/app/api/teams/[teamId]/pixels/route.ts:8 | GET |
| umami | GET | /api/teams/[teamId] | src/app/api/teams/[teamId]/route.ts::GET | src/app/api/teams/[teamId]/route.ts:7 | GET |
| umami | POST | /api/teams/[teamId] | src/app/api/teams/[teamId]/route.ts::POST | src/app/api/teams/[teamId]/route.ts:37 | POST |
| umami | DELETE | /api/teams/[teamId] | src/app/api/teams/[teamId]/route.ts::DELETE | src/app/api/teams/[teamId]/route.ts:60 | DELETE |
| umami | GET | /api/teams/[teamId]/users | src/app/api/teams/[teamId]/users/route.ts::GET | src/app/api/teams/[teamId]/users/route.ts:8 | GET |
| umami | POST | /api/teams/[teamId]/users | src/app/api/teams/[teamId]/users/route.ts::POST | src/app/api/teams/[teamId]/users/route.ts:54 | POST |
| umami | GET | /api/teams/[teamId]/users/[userId] | src/app/api/teams/[teamId]/users/[userId]/route.ts::GET | src/app/api/teams/[teamId]/users/[userId]/route.ts:9 | GET |
| umami | POST | /api/teams/[teamId]/users/[userId] | src/app/api/teams/[teamId]/users/[userId]/route.ts::POST | src/app/api/teams/[teamId]/users/[userId]/route.ts:30 | POST |
| umami | DELETE | /api/teams/[teamId]/users/[userId] | src/app/api/teams/[teamId]/users/[userId]/route.ts::DELETE | src/app/api/teams/[teamId]/users/[userId]/route.ts:72 | DELETE |
| umami | GET | /api/teams/[teamId]/websites | src/app/api/teams/[teamId]/websites/route.ts::GET | src/app/api/teams/[teamId]/websites/route.ts:8 | GET |
| umami | POST | /api/users | src/app/api/users/route.ts::POST | src/app/api/users/route.ts:11 | POST |
| umami | GET | /api/users/[userId] | src/app/api/users/[userId]/route.ts::GET | src/app/api/users/[userId]/route.ts:9 | GET |
| umami | POST | /api/users/[userId] | src/app/api/users/[userId]/route.ts::POST | src/app/api/users/[userId]/route.ts:27 | POST |
| umami | DELETE | /api/users/[userId] | src/app/api/users/[userId]/route.ts::DELETE | src/app/api/users/[userId]/route.ts:84 | DELETE |
| umami | GET | /api/users/[userId]/teams | src/app/api/users/[userId]/teams/route.ts::GET | src/app/api/users/[userId]/teams/route.ts:7 | GET |
| umami | GET | /api/users/[userId]/websites | src/app/api/users/[userId]/websites/route.ts::GET | src/app/api/users/[userId]/websites/route.ts:7 | GET |
| umami | GET | /api/websites/charts | src/app/api/websites/charts/route.ts::GET | src/app/api/websites/charts/route.ts:20 | GET |
| umami | GET | /api/websites | src/app/api/websites/route.ts::GET | src/app/api/websites/route.ts:13 | GET |
| umami | POST | /api/websites | src/app/api/websites/route.ts::POST | src/app/api/websites/route.ts:31 | POST |
| umami | GET | /api/websites/[websiteId]/active | src/app/api/websites/[websiteId]/active/route.ts::GET | src/app/api/websites/[websiteId]/active/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/annotations | src/app/api/websites/[websiteId]/annotations/route.ts::GET | src/app/api/websites/[websiteId]/annotations/route.ts:9 | GET |
| umami | POST | /api/websites/[websiteId]/annotations | src/app/api/websites/[websiteId]/annotations/route.ts::POST | src/app/api/websites/[websiteId]/annotations/route.ts:44 | POST |
| umami | GET | /api/websites/[websiteId]/annotations/[annotationId] | src/app/api/websites/[websiteId]/annotations/[annotationId]/route.ts::GET | src/app/api/websites/[websiteId]/annotations/[annotationId]/route.ts:7 | GET |
| umami | POST | /api/websites/[websiteId]/annotations/[annotationId] | src/app/api/websites/[websiteId]/annotations/[annotationId]/route.ts::POST | src/app/api/websites/[websiteId]/annotations/[annotationId]/route.ts:32 | POST |
| umami | DELETE | /api/websites/[websiteId]/annotations/[annotationId] | src/app/api/websites/[websiteId]/annotations/[annotationId]/route.ts::DELETE | src/app/api/websites/[websiteId]/annotations/[annotationId]/route.ts:60 | DELETE |
| umami | GET | /api/websites/[websiteId]/attribution | src/app/api/websites/[websiteId]/attribution/route.ts::GET | src/app/api/websites/[websiteId]/attribution/route.ts:10 | GET |
| umami | GET | /api/websites/[websiteId]/breakdown | src/app/api/websites/[websiteId]/breakdown/route.ts::GET | src/app/api/websites/[websiteId]/breakdown/route.ts:7 | GET |
| umami | GET | /api/websites/[websiteId]/daterange | src/app/api/websites/[websiteId]/daterange/route.ts::GET | src/app/api/websites/[websiteId]/daterange/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/errors | src/app/api/websites/[websiteId]/errors/route.ts::GET | src/app/api/websites/[websiteId]/errors/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/errors/stats | src/app/api/websites/[websiteId]/errors/stats/route.ts::GET | src/app/api/websites/[websiteId]/errors/stats/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/errors/values | src/app/api/websites/[websiteId]/errors/values/route.ts::GET | src/app/api/websites/[websiteId]/errors/values/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/errors/[issueId]/events | src/app/api/websites/[websiteId]/errors/[issueId]/events/route.ts::GET | src/app/api/websites/[websiteId]/errors/[issueId]/events/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/errors/[issueId]/events/[eventId] | src/app/api/websites/[websiteId]/errors/[issueId]/events/[eventId]/route.ts::GET | src/app/api/websites/[websiteId]/errors/[issueId]/events/[eventId]/route.ts:5 | GET |
| umami | GET | /api/websites/[websiteId]/errors/[issueId] | src/app/api/websites/[websiteId]/errors/[issueId]/route.ts::GET | src/app/api/websites/[websiteId]/errors/[issueId]/route.ts:9 | GET |
| umami | PATCH | /api/websites/[websiteId]/errors/[issueId] | src/app/api/websites/[websiteId]/errors/[issueId]/route.ts::PATCH | src/app/api/websites/[websiteId]/errors/[issueId]/route.ts:18 | PATCH |
| umami | GET | /api/websites/[websiteId]/errors/[issueId]/values | src/app/api/websites/[websiteId]/errors/[issueId]/values/route.ts::GET | src/app/api/websites/[websiteId]/errors/[issueId]/values/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/event-data/events | src/app/api/websites/[websiteId]/event-data/events/route.ts::GET | src/app/api/websites/[websiteId]/event-data/events/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/event-data/fields | src/app/api/websites/[websiteId]/event-data/fields/route.ts::GET | src/app/api/websites/[websiteId]/event-data/fields/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/event-data/properties | src/app/api/websites/[websiteId]/event-data/properties/route.ts::GET | src/app/api/websites/[websiteId]/event-data/properties/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/event-data | src/app/api/websites/[websiteId]/event-data/route.ts::GET | src/app/api/websites/[websiteId]/event-data/route.ts:23 | GET |
| umami | GET | /api/websites/[websiteId]/event-data/stats | src/app/api/websites/[websiteId]/event-data/stats/route.ts::GET | src/app/api/websites/[websiteId]/event-data/stats/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/event-data/values | src/app/api/websites/[websiteId]/event-data/values/route.ts::GET | src/app/api/websites/[websiteId]/event-data/values/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/event-data/[eventId] | src/app/api/websites/[websiteId]/event-data/[eventId]/route.ts::GET | src/app/api/websites/[websiteId]/event-data/[eventId]/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/array-series | src/app/api/websites/[websiteId]/event-data-pivot/array-series/route.ts::GET | src/app/api/websites/[websiteId]/event-data-pivot/array-series/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/date-series | src/app/api/websites/[websiteId]/event-data-pivot/date-series/route.ts::GET | src/app/api/websites/[websiteId]/event-data-pivot/date-series/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/numeric-series | src/app/api/websites/[websiteId]/event-data-pivot/numeric-series/route.ts::GET | src/app/api/websites/[websiteId]/event-data-pivot/numeric-series/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/numeric-stats | src/app/api/websites/[websiteId]/event-data-pivot/numeric-stats/route.ts::GET | src/app/api/websites/[websiteId]/event-data-pivot/numeric-stats/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/property-series | src/app/api/websites/[websiteId]/event-data-pivot/property-series/route.ts::GET | src/app/api/websites/[websiteId]/event-data-pivot/property-series/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/event-data-pivot | src/app/api/websites/[websiteId]/event-data-pivot/route.ts::GET | src/app/api/websites/[websiteId]/event-data-pivot/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/events | src/app/api/websites/[websiteId]/events/route.ts::GET | src/app/api/websites/[websiteId]/events/route.ts:7 | GET |
| umami | GET | /api/websites/[websiteId]/events/series | src/app/api/websites/[websiteId]/events/series/route.ts::GET | src/app/api/websites/[websiteId]/events/series/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/events/stats | src/app/api/websites/[websiteId]/events/stats/route.ts::GET | src/app/api/websites/[websiteId]/events/stats/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/export | src/app/api/websites/[websiteId]/export/route.ts::GET | src/app/api/websites/[websiteId]/export/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/funnels | src/app/api/websites/[websiteId]/funnels/route.ts::GET | src/app/api/websites/[websiteId]/funnels/route.ts:8 | GET |
| umami | POST | /api/websites/[websiteId]/funnels | src/app/api/websites/[websiteId]/funnels/route.ts::POST | src/app/api/websites/[websiteId]/funnels/route.ts:21 | POST |
| umami | GET | /api/websites/[websiteId]/funnels/stats | src/app/api/websites/[websiteId]/funnels/stats/route.ts::GET | src/app/api/websites/[websiteId]/funnels/stats/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/funnels/[funnelId] | src/app/api/websites/[websiteId]/funnels/[funnelId]/route.ts::GET | src/app/api/websites/[websiteId]/funnels/[funnelId]/route.ts:7 | GET |
| umami | POST | /api/websites/[websiteId]/funnels/[funnelId] | src/app/api/websites/[websiteId]/funnels/[funnelId]/route.ts::POST | src/app/api/websites/[websiteId]/funnels/[funnelId]/route.ts:20 | POST |
| umami | DELETE | /api/websites/[websiteId]/funnels/[funnelId] | src/app/api/websites/[websiteId]/funnels/[funnelId]/route.ts::DELETE | src/app/api/websites/[websiteId]/funnels/[funnelId]/route.ts:39 | DELETE |
| umami | GET | /api/websites/[websiteId]/funnels/[funnelId]/stats | src/app/api/websites/[websiteId]/funnels/[funnelId]/stats/route.ts::GET | src/app/api/websites/[websiteId]/funnels/[funnelId]/stats/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/goals | src/app/api/websites/[websiteId]/goals/route.ts::GET | src/app/api/websites/[websiteId]/goals/route.ts:8 | GET |
| umami | POST | /api/websites/[websiteId]/goals | src/app/api/websites/[websiteId]/goals/route.ts::POST | src/app/api/websites/[websiteId]/goals/route.ts:21 | POST |
| umami | GET | /api/websites/[websiteId]/goals/stats | src/app/api/websites/[websiteId]/goals/stats/route.ts::GET | src/app/api/websites/[websiteId]/goals/stats/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/goals/[goalId] | src/app/api/websites/[websiteId]/goals/[goalId]/route.ts::GET | src/app/api/websites/[websiteId]/goals/[goalId]/route.ts:7 | GET |
| umami | POST | /api/websites/[websiteId]/goals/[goalId] | src/app/api/websites/[websiteId]/goals/[goalId]/route.ts::POST | src/app/api/websites/[websiteId]/goals/[goalId]/route.ts:20 | POST |
| umami | DELETE | /api/websites/[websiteId]/goals/[goalId] | src/app/api/websites/[websiteId]/goals/[goalId]/route.ts::DELETE | src/app/api/websites/[websiteId]/goals/[goalId]/route.ts:39 | DELETE |
| umami | GET | /api/websites/[websiteId]/goals/[goalId]/stats | src/app/api/websites/[websiteId]/goals/[goalId]/stats/route.ts::GET | src/app/api/websites/[websiteId]/goals/[goalId]/stats/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/heatmaps | src/app/api/websites/[websiteId]/heatmaps/route.ts::GET | src/app/api/websites/[websiteId]/heatmaps/route.ts:7 | GET |
| umami | GET | /api/websites/[websiteId]/journeys | src/app/api/websites/[websiteId]/journeys/route.ts::GET | src/app/api/websites/[websiteId]/journeys/route.ts:7 | GET |
| umami | GET | /api/websites/[websiteId]/metrics/expanded | src/app/api/websites/[websiteId]/metrics/expanded/route.ts::GET | src/app/api/websites/[websiteId]/metrics/expanded/route.ts:14 | GET |
| umami | GET | /api/websites/[websiteId]/metrics | src/app/api/websites/[websiteId]/metrics/route.ts::GET | src/app/api/websites/[websiteId]/metrics/route.ts:14 | GET |
| umami | GET | /api/websites/[websiteId]/pageviews | src/app/api/websites/[websiteId]/pageviews/route.ts::GET | src/app/api/websites/[websiteId]/pageviews/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/performance/chart | src/app/api/websites/[websiteId]/performance/chart/route.ts::GET | src/app/api/websites/[websiteId]/performance/chart/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/performance/metrics | src/app/api/websites/[websiteId]/performance/metrics/route.ts::GET | src/app/api/websites/[websiteId]/performance/metrics/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/performance/stats | src/app/api/websites/[websiteId]/performance/stats/route.ts::GET | src/app/api/websites/[websiteId]/performance/stats/route.ts:8 | GET |
| umami | OPTIONS | /api/websites/[websiteId]/recorder | src/app/api/websites/[websiteId]/recorder/route.ts::OPTIONS | src/app/api/websites/[websiteId]/recorder/route.ts:6 | OPTIONS |
| umami | GET | /api/websites/[websiteId]/recorder | src/app/api/websites/[websiteId]/recorder/route.ts::GET | src/app/api/websites/[websiteId]/recorder/route.ts:10 | GET |
| umami | GET | /api/websites/[websiteId]/replays | src/app/api/websites/[websiteId]/replays/route.ts::GET | src/app/api/websites/[websiteId]/replays/route.ts:13 | GET |
| umami | GET | /api/websites/[websiteId]/replays/saved | src/app/api/websites/[websiteId]/replays/saved/route.ts::GET | src/app/api/websites/[websiteId]/replays/saved/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/replays/saved/[replayId] | src/app/api/websites/[websiteId]/replays/saved/[replayId]/route.ts::GET | src/app/api/websites/[websiteId]/replays/saved/[replayId]/route.ts:11 | GET |
| umami | POST | /api/websites/[websiteId]/replays/saved/[replayId] | src/app/api/websites/[websiteId]/replays/saved/[replayId]/route.ts::POST | src/app/api/websites/[websiteId]/replays/saved/[replayId]/route.ts:32 | POST |
| umami | GET | /api/websites/[websiteId]/replays/[replayId] | src/app/api/websites/[websiteId]/replays/[replayId]/route.ts::GET | src/app/api/websites/[websiteId]/replays/[replayId]/route.ts:73 | GET |
| umami | POST | /api/websites/[websiteId]/reset | src/app/api/websites/[websiteId]/reset/route.ts::POST | src/app/api/websites/[websiteId]/reset/route.ts:6 | POST |
| umami | GET | /api/websites/[websiteId]/retention | src/app/api/websites/[websiteId]/retention/route.ts::GET | src/app/api/websites/[websiteId]/retention/route.ts:7 | GET |
| umami | GET | /api/websites/[websiteId]/revenue/chart | src/app/api/websites/[websiteId]/revenue/chart/route.ts::GET | src/app/api/websites/[websiteId]/revenue/chart/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/revenue/metrics | src/app/api/websites/[websiteId]/revenue/metrics/route.ts::GET | src/app/api/websites/[websiteId]/revenue/metrics/route.ts:11 | GET |
| umami | GET | /api/websites/[websiteId]/revenue/sessions | src/app/api/websites/[websiteId]/revenue/sessions/route.ts::GET | src/app/api/websites/[websiteId]/revenue/sessions/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/revenue/stats | src/app/api/websites/[websiteId]/revenue/stats/route.ts::GET | src/app/api/websites/[websiteId]/revenue/stats/route.ts:10 | GET |
| umami | GET | /api/websites/[websiteId] | src/app/api/websites/[websiteId]/route.ts::GET | src/app/api/websites/[websiteId]/route.ts:18 | GET |
| umami | POST | /api/websites/[websiteId] | src/app/api/websites/[websiteId]/route.ts::POST | src/app/api/websites/[websiteId]/route.ts:39 | POST |
| umami | DELETE | /api/websites/[websiteId] | src/app/api/websites/[websiteId]/route.ts::DELETE | src/app/api/websites/[websiteId]/route.ts:109 | DELETE |
| umami | GET | /api/websites/[websiteId]/segments | src/app/api/websites/[websiteId]/segments/route.ts::GET | src/app/api/websites/[websiteId]/segments/route.ts:9 | GET |
| umami | POST | /api/websites/[websiteId]/segments | src/app/api/websites/[websiteId]/segments/route.ts::POST | src/app/api/websites/[websiteId]/segments/route.ts:38 | POST |
| umami | GET | /api/websites/[websiteId]/segments/[segmentId] | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::GET | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts:8 | GET |
| umami | POST | /api/websites/[websiteId]/segments/[segmentId] | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::POST | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts:33 | POST |
| umami | DELETE | /api/websites/[websiteId]/segments/[segmentId] | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::DELETE | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts:82 | DELETE |
| umami | GET | /api/websites/[websiteId]/session-data/array-series | src/app/api/websites/[websiteId]/session-data/array-series/route.ts::GET | src/app/api/websites/[websiteId]/session-data/array-series/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/session-data/date-series | src/app/api/websites/[websiteId]/session-data/date-series/route.ts::GET | src/app/api/websites/[websiteId]/session-data/date-series/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/session-data/numeric-series | src/app/api/websites/[websiteId]/session-data/numeric-series/route.ts::GET | src/app/api/websites/[websiteId]/session-data/numeric-series/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/session-data/numeric-stats | src/app/api/websites/[websiteId]/session-data/numeric-stats/route.ts::GET | src/app/api/websites/[websiteId]/session-data/numeric-stats/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/session-data/properties | src/app/api/websites/[websiteId]/session-data/properties/route.ts::GET | src/app/api/websites/[websiteId]/session-data/properties/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/session-data/property-series | src/app/api/websites/[websiteId]/session-data/property-series/route.ts::GET | src/app/api/websites/[websiteId]/session-data/property-series/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/session-data/stats | src/app/api/websites/[websiteId]/session-data/stats/route.ts::GET | src/app/api/websites/[websiteId]/session-data/stats/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/session-data/values | src/app/api/websites/[websiteId]/session-data/values/route.ts::GET | src/app/api/websites/[websiteId]/session-data/values/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/session-data-pivot | src/app/api/websites/[websiteId]/session-data-pivot/route.ts::GET | src/app/api/websites/[websiteId]/session-data-pivot/route.ts:9 | GET |
| umami | GET | /api/websites/[websiteId]/sessions | src/app/api/websites/[websiteId]/sessions/route.ts::GET | src/app/api/websites/[websiteId]/sessions/route.ts:7 | GET |
| umami | GET | /api/websites/[websiteId]/sessions/stats | src/app/api/websites/[websiteId]/sessions/stats/route.ts::GET | src/app/api/websites/[websiteId]/sessions/stats/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/sessions/weekly | src/app/api/websites/[websiteId]/sessions/weekly/route.ts::GET | src/app/api/websites/[websiteId]/sessions/weekly/route.ts:8 | GET |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId]/activity | src/app/api/websites/[websiteId]/sessions/[sessionId]/activity/route.ts::GET | src/app/api/websites/[websiteId]/sessions/[sessionId]/activity/route.ts:11 | GET |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId]/properties | src/app/api/websites/[websiteId]/sessions/[sessionId]/properties/route.ts::GET | src/app/api/websites/[websiteId]/sessions/[sessionId]/properties/route.ts:6 | GET |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId]/replays | src/app/api/websites/[websiteId]/sessions/[sessionId]/replays/route.ts::GET | src/app/api/websites/[websiteId]/sessions/[sessionId]/replays/route.ts:7 | GET |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId] | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts::GET | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts:8 | GET |
| umami | DELETE | /api/websites/[websiteId]/sessions/[sessionId] | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts::DELETE | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts:60 | DELETE |
| umami | GET | /api/websites/[websiteId]/shares | src/app/api/websites/[websiteId]/shares/route.ts::GET | src/app/api/websites/[websiteId]/shares/route.ts:11 | GET |
| umami | POST | /api/websites/[websiteId]/shares | src/app/api/websites/[websiteId]/shares/route.ts::POST | src/app/api/websites/[websiteId]/shares/route.ts:42 | POST |
| umami | GET | /api/websites/[websiteId]/stats | src/app/api/websites/[websiteId]/stats/route.ts::GET | src/app/api/websites/[websiteId]/stats/route.ts:8 | GET |
| umami | POST | /api/websites/[websiteId]/transfer | src/app/api/websites/[websiteId]/transfer/route.ts::POST | src/app/api/websites/[websiteId]/transfer/route.ts:7 | POST |
| umami | GET | /api/websites/[websiteId]/utm/metrics | src/app/api/websites/[websiteId]/utm/metrics/route.ts::GET | src/app/api/websites/[websiteId]/utm/metrics/route.ts:7 | GET |
| umami | GET | /api/websites/[websiteId]/values | src/app/api/websites/[websiteId]/values/route.ts::GET | src/app/api/websites/[websiteId]/values/route.ts:9 | GET |
| umami | OPTIONS | /mcp | src/app/mcp/route.ts::OPTIONS | src/app/mcp/route.ts:60 | OPTIONS |
| umami | GET | /mcp | src/app/mcp/route.ts::GET | src/app/mcp/route.ts:72 | GET |
| umami | POST | /mcp | src/app/mcp/route.ts::POST | src/app/mcp/route.ts:76 | POST |
| umami | DELETE | /mcp | src/app/mcp/route.ts::DELETE | src/app/mcp/route.ts:80 | DELETE |

### page

| kind | module | path | at | does | only_when |
| --- | --- | --- | --- | --- | --- |
|  | umami | / | src/app/page.tsx |  |  |
|  | umami | /admin/security | src/app/(main)/admin/security/page.tsx |  |  |
|  | umami | /admin/teams/[teamId] | src/app/(main)/admin/teams/[teamId]/page.tsx |  |  |
|  | umami | /admin/teams | src/app/(main)/admin/teams/page.tsx |  |  |
|  | umami | /admin/users/[userId] | src/app/(main)/admin/users/[userId]/page.tsx |  |  |
|  | umami | /admin/users | src/app/(main)/admin/users/page.tsx |  |  |
|  | umami | /admin/websites/[websiteId] | src/app/(main)/admin/websites/[websiteId]/page.tsx |  |  |
|  | umami | /admin/websites | src/app/(main)/admin/websites/page.tsx |  |  |
|  | umami | /boards/[boardId]/design | src/app/(main)/boards/[boardId]/design/page.tsx |  |  |
|  | umami | /boards/[boardId]/edit | src/app/(main)/boards/[boardId]/edit/page.tsx |  |  |
|  | umami | /boards/[boardId] | src/app/(main)/boards/[boardId]/page.tsx |  |  |
|  | umami | /boards/create | src/app/(main)/boards/create/page.tsx | replaces itself with /boards |  |
|  | umami | /boards | src/app/(main)/boards/page.tsx |  |  |
|  | umami | /console/[websiteId] | src/app/(main)/console/[websiteId]/page.tsx |  | ENABLE_TEST_CONSOLE |
|  | umami | /dashboard/edit | src/app/(main)/dashboard/edit/page.tsx |  |  |
|  | umami | /dashboard | src/app/(main)/dashboard/page.tsx |  |  |
|  | umami | /links/[linkId]/edit | src/app/(main)/links/[linkId]/edit/page.tsx |  |  |
|  | umami | /links/[linkId] | src/app/(main)/links/[linkId]/page.tsx |  |  |
|  | umami | /links | src/app/(main)/links/page.tsx |  |  |
|  | umami | /pixels/[pixelId]/edit | src/app/(main)/pixels/[pixelId]/edit/page.tsx |  |  |
|  | umami | /pixels/[pixelId] | src/app/(main)/pixels/[pixelId]/page.tsx |  |  |
|  | umami | /pixels | src/app/(main)/pixels/page.tsx |  |  |
|  | umami | /settings/api-keys | src/app/(main)/settings/api-keys/page.tsx |  |  |
|  | umami | /settings/preferences | src/app/(main)/settings/preferences/page.tsx |  |  |
|  | umami | /settings/profile | src/app/(main)/settings/profile/page.tsx |  |  |
|  | umami | /settings/security | src/app/(main)/settings/security/page.tsx |  |  |
|  | umami | /settings/teams/[teamId] | src/app/(main)/settings/teams/[teamId]/page.tsx |  |  |
|  | umami | /settings/teams | src/app/(main)/settings/teams/page.tsx |  |  |
|  | umami | /settings/websites/[websiteId] | src/app/(main)/settings/websites/[websiteId]/page.tsx |  |  |
|  | umami | /settings/websites | src/app/(main)/settings/websites/page.tsx |  |  |
|  | umami | /teams | src/app/(main)/teams/page.tsx |  |  |
|  | umami | /websites/[websiteId]/attribution | src/app/(main)/websites/[websiteId]/(reports)/attribution/page.tsx |  |  |
|  | umami | /websites/[websiteId]/breakdown | src/app/(main)/websites/[websiteId]/(reports)/breakdown/page.tsx |  |  |
|  | umami | /websites/[websiteId]/funnels | src/app/(main)/websites/[websiteId]/(reports)/funnels/page.tsx |  |  |
|  | umami | /websites/[websiteId]/goals | src/app/(main)/websites/[websiteId]/(reports)/goals/page.tsx |  |  |
|  | umami | /websites/[websiteId]/heatmaps | src/app/(main)/websites/[websiteId]/(reports)/heatmaps/page.tsx |  |  |
|  | umami | /websites/[websiteId]/journeys | src/app/(main)/websites/[websiteId]/(reports)/journeys/page.tsx |  |  |
|  | umami | /websites/[websiteId]/performance | src/app/(main)/websites/[websiteId]/(reports)/performance/page.tsx |  |  |
|  | umami | /websites/[websiteId]/retention | src/app/(main)/websites/[websiteId]/(reports)/retention/page.tsx |  |  |
|  | umami | /websites/[websiteId]/revenue | src/app/(main)/websites/[websiteId]/(reports)/revenue/page.tsx |  |  |
|  | umami | /websites/[websiteId]/utm | src/app/(main)/websites/[websiteId]/(reports)/utm/page.tsx |  |  |
| intercepted, in the modal slot | umami | /websites/[websiteId]/replays/[sessionId] | src/app/(main)/websites/[websiteId]/@modal/(.)replays/[sessionId]/page.tsx |  |  |
| intercepted, in the modal slot | umami | /websites/[websiteId]/sessions/[sessionId] | src/app/(main)/websites/[websiteId]/@modal/(.)sessions/[sessionId]/page.tsx |  |  |
|  | umami | /websites/[websiteId]/cohorts | src/app/(main)/websites/[websiteId]/cohorts/page.tsx |  |  |
|  | umami | /websites/[websiteId]/compare | src/app/(main)/websites/[websiteId]/compare/page.tsx |  |  |
|  | umami | /websites/[websiteId]/errors/[issueId] | src/app/(main)/websites/[websiteId]/errors/[issueId]/page.tsx |  |  |
|  | umami | /websites/[websiteId]/errors | src/app/(main)/websites/[websiteId]/errors/page.tsx |  |  |
|  | umami | /websites/[websiteId]/events | src/app/(main)/websites/[websiteId]/events/page.tsx |  |  |
|  | umami | /websites/[websiteId]/google-ads | src/app/(main)/websites/[websiteId]/google-ads/page.tsx |  | cloud mode |
|  | umami | /websites/[websiteId] | src/app/(main)/websites/[websiteId]/page.tsx |  |  |
|  | umami | /websites/[websiteId]/realtime | src/app/(main)/websites/[websiteId]/realtime/page.tsx |  |  |
|  | umami | /websites/[websiteId]/replays/[replayId] | src/app/(main)/websites/[websiteId]/replays/[replayId]/page.tsx |  |  |
|  | umami | /websites/[websiteId]/replays | src/app/(main)/websites/[websiteId]/replays/page.tsx |  |  |
|  | umami | /websites/[websiteId]/search-console | src/app/(main)/websites/[websiteId]/search-console/page.tsx |  | cloud mode |
|  | umami | /websites/[websiteId]/segments | src/app/(main)/websites/[websiteId]/segments/page.tsx |  |  |
|  | umami | /websites/[websiteId]/sessions/[sessionId] | src/app/(main)/websites/[websiteId]/sessions/[sessionId]/page.tsx |  |  |
|  | umami | /websites/[websiteId]/sessions | src/app/(main)/websites/[websiteId]/sessions/page.tsx |  |  |
|  | umami | /websites/[websiteId]/settings | src/app/(main)/websites/[websiteId]/settings/page.tsx |  |  |
|  | umami | /websites | src/app/(main)/websites/page.tsx |  |  |
|  | umami | /login | src/app/login/page.tsx |  |  |
|  | umami | /login/two-factor | src/app/login/two-factor/page.tsx |  |  |
|  | umami | /logout | src/app/logout/page.tsx |  |  |
|  | umami | /share/[slug]/[[...path]] | src/app/share/[slug]/[[...path]]/page.tsx |  |  |
|  | umami | /sso | src/app/sso/page.tsx |  |  |

### rewrite

| module | path | to | at |
| --- | --- | --- | --- |
| umami | /api/reports/:path* | /compat/api/reports/:path* | next.config.ts:241 |
| umami | /api/websites/:websiteId/reports | /compat/api/websites/:websiteId/reports | next.config.ts:245 |
| umami | /telemetry.js | /api/scripts/telemetry | next.config.ts:249 |
| umami | /teams/:teamId/:path* | /:path* | next.config.ts:253 |
| umami | COLLECT_API_ENDPOINT | /api/send | next.config.ts:126 |
| umami | API_URL/:path*, where it is relative | /api/:path* | next.config.ts:141 |
| umami | /script.js | TRACKER_SCRIPT_URL | next.config.ts:114 |
| umami | each name of TRACKER_SCRIPT_NAME | /script.js | next.config.ts:189 |
| umami | /script.js, in cloud mode in production | https://cloud.umami.is/script.js | next.config.ts:203 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| umami | docker/proxy.ts::middleware | docker/proxy.ts:85 | on every request, only in the container build, which copies the file into src (Dockerfile:34) |
| umami | src/instrumentation.ts::register | src/instrumentation.ts:4 | once when the server starts; refuses to start without APP_SECRET |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| umami | Login | src/app/login/LoginForm.tsx | src/app/login/LoginForm.tsx:22 | POST /api/auth/login |
| umami | Verify the second factor | src/app/login/two-factor/LoginTwoFactorPage.tsx | src/app/login/two-factor/LoginTwoFactorPage.tsx:65 | POST /api/2fa/verify |
| umami | Require two-factor authentication of everyone | src/app/(main)/admin/security/AdminSecurityPage.tsx | src/app/(main)/admin/security/AdminSecurityPage.tsx:11 | POST /api/admin/2fa/global |
| umami | Add a user | src/app/(main)/admin/users/UserAddForm.tsx | src/app/(main)/admin/users/UserAddForm.tsx:16 | POST /api/users |
| umami | Delete a user | src/app/(main)/admin/users/UserDeleteForm.tsx | src/app/(main)/admin/users/UserDeleteForm.tsx:16 | DELETE /api/users/[userId] |
| umami | Edit a user | src/app/(main)/admin/users/[userId]/UserEditForm.tsx | src/app/(main)/admin/users/[userId]/UserEditForm.tsx:19 | POST /api/users/[userId] |
| umami | Require two-factor authentication of a user | src/app/(main)/admin/users/[userId]/UserTwoFactorSettings.tsx | src/app/(main)/admin/users/[userId]/UserTwoFactorSettings.tsx:42 | POST /api/admin/users/[userId]/2fa |
| umami | Reset a user's second factor | src/app/(main)/admin/users/[userId]/UserTwoFactorSettings.tsx | src/app/(main)/admin/users/[userId]/UserTwoFactorSettings.tsx:47 | DELETE /api/admin/users/[userId]/2fa |
| umami | Copy a board | src/app/(main)/boards/BoardCloneForm.tsx | src/app/(main)/boards/BoardCloneForm.tsx:57 | POST /api/boards/[boardId]/clone |
| umami | Delete a board | src/app/(main)/boards/BoardDeleteButton.tsx | src/app/(main)/boards/BoardDeleteButton.tsx:16 | DELETE /api/boards/[boardId] |
| umami | Add or edit a board | src/app/(main)/boards/BoardEditForm.tsx | src/app/(main)/boards/BoardEditForm.tsx:63 | POST /api/boards or /api/boards/[boardId] |
| umami | Save a board's design | src/app/(main)/boards/BoardProvider.tsx | src/app/(main)/boards/BoardProvider.tsx:96 | POST /api/boards/[boardId] |
| umami | Share a board | src/app/(main)/boards/[boardId]/BoardShareCreateForm.tsx | src/app/(main)/boards/[boardId]/BoardShareCreateForm.tsx:35 | POST /api/boards/[boardId]/shares |
| umami | Save the dashboard | src/app/(main)/dashboard/DashboardProvider.tsx | src/app/(main)/dashboard/DashboardProvider.tsx:73 | POST /api/dashboard |
| umami | Delete a link | src/app/(main)/links/LinkDeleteButton.tsx | src/app/(main)/links/LinkDeleteButton.tsx:17 | DELETE /api/links/[linkId] |
| umami | Add or edit a link | src/app/(main)/links/LinkEditForm.tsx | src/app/(main)/links/LinkEditForm.tsx:37 | POST /api/links or /api/links/[linkId] |
| umami | Share a link | src/app/(main)/links/[linkId]/LinkShareForm.tsx | src/app/(main)/links/[linkId]/LinkShareForm.tsx:47 | POST /api/links/[linkId]/shares |
| umami | Share a pixel | src/app/(main)/pixels/[pixelId]/PixelShareForm.tsx | src/app/(main)/pixels/[pixelId]/PixelShareForm.tsx:47 | POST /api/pixels/[pixelId]/shares |
| umami | Delete a pixel | src/app/(main)/pixels/PixelDeleteButton.tsx | src/app/(main)/pixels/PixelDeleteButton.tsx:16 | DELETE /api/pixels/[pixelId] |
| umami | Add or edit a pixel | src/app/(main)/pixels/PixelEditForm.tsx | src/app/(main)/pixels/PixelEditForm.tsx:35 | POST /api/pixels or /api/pixels/[pixelId] |
| umami | Create an API key | src/app/(main)/settings/api-keys/ApiKeyAddForm.tsx | src/app/(main)/settings/api-keys/ApiKeyAddForm.tsx:21 | POST /api/me/api-keys |
| umami | Delete an API key | src/app/(main)/settings/api-keys/ApiKeyDeleteButton.tsx | src/app/(main)/settings/api-keys/ApiKeyDeleteButton.tsx:16 | DELETE /api/me/api-keys/[keyId] |
| umami | Change the password | src/app/(main)/settings/security/PasswordEditForm.tsx | src/app/(main)/settings/security/PasswordEditForm.tsx:22 | POST /api/me/password |
| umami | Create a team | src/app/(main)/teams/TeamAddForm.tsx | src/app/(main)/teams/TeamAddForm.tsx:22 | POST /api/teams |
| umami | Join a team | src/app/(main)/teams/TeamJoinForm.tsx | src/app/(main)/teams/TeamJoinForm.tsx:13 | POST /api/teams/join |
| umami | Leave a team | src/app/(main)/teams/TeamLeaveForm.tsx | src/app/(main)/teams/TeamLeaveForm.tsx:18 | DELETE /api/teams/[teamId]/users/[userId] |
| umami | Add a member | src/app/(main)/teams/TeamMemberAddForm.tsx | src/app/(main)/teams/TeamMemberAddForm.tsx:26 | POST /api/teams/[teamId]/users |
| umami | Delete a team | src/app/(main)/teams/[teamId]/TeamDeleteForm.tsx | src/app/(main)/teams/[teamId]/TeamDeleteForm.tsx:16 | DELETE /api/teams/[teamId] |
| umami | Edit a team | src/app/(main)/teams/[teamId]/TeamEditForm.tsx | src/app/(main)/teams/[teamId]/TeamEditForm.tsx:31 | POST /api/teams/[teamId] |
| umami | Edit a member | src/app/(main)/teams/[teamId]/TeamMemberEditForm.tsx | src/app/(main)/teams/[teamId]/TeamMemberEditForm.tsx:26 | POST /api/teams/[teamId]/users/[userId] |
| umami | Remove a member | src/app/(main)/teams/[teamId]/TeamMemberRemoveButton.tsx | src/app/(main)/teams/[teamId]/TeamMemberRemoveButton.tsx:19 | DELETE /api/teams/[teamId]/users/[userId] |
| umami | Require two-factor authentication of a team | src/app/(main)/teams/[teamId]/TeamTwoFactorSettings.tsx | src/app/(main)/teams/[teamId]/TeamTwoFactorSettings.tsx:21 | POST /api/admin/teams/[teamId]/2fa |
| umami | Remove a website from a team | src/app/(main)/teams/[teamId]/TeamWebsiteRemoveButton.tsx | src/app/(main)/teams/[teamId]/TeamWebsiteRemoveButton.tsx:7 | DELETE /api/teams/[teamId]/websites/[websiteId], which no route serves |
| umami | Add a website | src/app/(main)/websites/WebsiteAddForm.tsx | src/app/(main)/websites/WebsiteAddForm.tsx:17 | POST /api/websites |
| umami | Save a funnel | src/app/(main)/websites/[websiteId]/(reports)/funnels/FunnelEditForm.tsx | src/app/(main)/websites/[websiteId]/(reports)/funnels/FunnelEditForm.tsx:171 | POST /api/websites/[websiteId]/funnels or /funnels/[funnelId] |
| umami | Save a goal | src/app/(main)/websites/[websiteId]/(reports)/goals/GoalEditForm.tsx | src/app/(main)/websites/[websiteId]/(reports)/goals/GoalEditForm.tsx:32 | POST /api/websites/[websiteId]/goals or /goals/[goalId] |
| umami | Delete a goal or a funnel | src/components/input/SavedDefinitionEditButton.tsx | src/components/input/SavedDefinitionEditButton.tsx:48 | DELETE /api/websites/[websiteId]/{type}s/{id}, the type a property |
| umami | Delete an annotation | src/app/(main)/websites/[websiteId]/annotations/AnnotationDeleteButton.tsx | src/app/(main)/websites/[websiteId]/annotations/AnnotationDeleteButton.tsx:17 | DELETE /api/websites/[websiteId]/annotations/[annotationId] |
| umami | Save an annotation | src/app/(main)/websites/[websiteId]/annotations/AnnotationEditForm.tsx | src/app/(main)/websites/[websiteId]/annotations/AnnotationEditForm.tsx:46 | POST /api/websites/[websiteId]/annotations or /annotations/[annotationId] |
| umami | Delete a cohort | src/app/(main)/websites/[websiteId]/cohorts/CohortDeleteButton.tsx | src/app/(main)/websites/[websiteId]/cohorts/CohortDeleteButton.tsx:19 | DELETE /api/websites/[websiteId]/segments/[segmentId] |
| umami | Save a cohort | src/app/(main)/websites/[websiteId]/cohorts/CohortEditForm.tsx | src/app/(main)/websites/[websiteId]/cohorts/CohortEditForm.tsx:44 | POST /api/websites/[websiteId]/segments or /segments/[segmentId] |
| umami | Delete a segment | src/app/(main)/websites/[websiteId]/segments/SegmentDeleteButton.tsx | src/app/(main)/websites/[websiteId]/segments/SegmentDeleteButton.tsx:19 | DELETE /api/websites/[websiteId]/segments/[segmentId] |
| umami | Save a segment | src/app/(main)/websites/[websiteId]/segments/SegmentEditForm.tsx | src/app/(main)/websites/[websiteId]/segments/SegmentEditForm.tsx:44 | POST /api/websites/[websiteId]/segments or /segments/[segmentId] |
| umami | Set an issue's status | src/app/(main)/websites/[websiteId]/errors/[issueId]/ErrorIssuePage.tsx | src/app/(main)/websites/[websiteId]/errors/[issueId]/ErrorIssuePage.tsx:48 | PATCH /api/websites/[websiteId]/errors/[issueId] |
| umami | Unsave a replay | src/app/(main)/websites/[websiteId]/replays/[replayId]/ReplayPlayback.tsx | src/app/(main)/websites/[websiteId]/replays/[replayId]/ReplayPlayback.tsx:47 | POST /api/websites/[websiteId]/replays/saved/[replayId] |
| umami | Save a replay | src/app/(main)/websites/[websiteId]/replays/[replayId]/ReplaySaveForm.tsx | src/app/(main)/websites/[websiteId]/replays/[replayId]/ReplaySaveForm.tsx:26 | POST /api/websites/[websiteId]/replays/saved/[replayId] |
| umami | Delete a session | src/app/(main)/websites/[websiteId]/sessions/SessionDeleteButton.tsx | src/app/(main)/websites/[websiteId]/sessions/SessionDeleteButton.tsx:30 | DELETE /api/websites/[websiteId]/sessions/[sessionId] |
| umami | Delete a share | src/app/(main)/websites/[websiteId]/settings/ShareDeleteButton.tsx | src/app/(main)/websites/[websiteId]/settings/ShareDeleteButton.tsx:16 | DELETE /api/share/id/[shareId] |
| umami | Delete a share (table) | src/app/(main)/websites/[websiteId]/settings/SharesTable.tsx | src/app/(main)/websites/[websiteId]/settings/SharesTable.tsx:87 | DELETE /api/share/id/[shareId] |
| umami | Edit a share | src/app/(main)/websites/[websiteId]/settings/ShareEditForm.tsx | src/app/(main)/websites/[websiteId]/settings/ShareEditForm.tsx:79 | POST /api/share/id/[shareId] |
| umami | Share a website | src/app/(main)/websites/[websiteId]/settings/ShareEditForm.tsx | src/app/(main)/websites/[websiteId]/settings/ShareEditForm.tsx:85 | POST /api/websites/[websiteId]/shares |
| umami | Edit a share of a board, link or pixel | src/components/share/SimpleShareEditForm.tsx | src/components/share/SimpleShareEditForm.tsx:59 | POST /api/share/id/[shareId] |
| umami | Delete a website | src/app/(main)/websites/[websiteId]/settings/WebsiteDeleteForm.tsx | src/app/(main)/websites/[websiteId]/settings/WebsiteDeleteForm.tsx:16 | DELETE /api/websites/[websiteId] |
| umami | Edit a website | src/app/(main)/websites/[websiteId]/settings/WebsiteEditForm.tsx | src/app/(main)/websites/[websiteId]/settings/WebsiteEditForm.tsx:8 | POST /api/websites/[websiteId] |
| umami | Set a website's recording | src/app/(main)/websites/[websiteId]/settings/WebsiteReplaySettings.tsx | src/app/(main)/websites/[websiteId]/settings/WebsiteReplaySettings.tsx:26 | POST /api/websites/[websiteId] |
| umami | Reset a website | src/app/(main)/websites/[websiteId]/settings/WebsiteResetForm.tsx | src/app/(main)/websites/[websiteId]/settings/WebsiteResetForm.tsx:16 | POST /api/websites/[websiteId]/reset |
| umami | Transfer a website | src/app/(main)/websites/[websiteId]/settings/WebsiteTransferForm.tsx | src/app/(main)/websites/[websiteId]/settings/WebsiteTransferForm.tsx:33 | POST /api/websites/[websiteId]/transfer |
| umami | Export a website's data | src/components/input/ExportButton.tsx | src/components/input/ExportButton.tsx:20 | GET /api/websites/[websiteId]/export |
| umami | Turn the second factor off | src/components/modals/TwoFactorDisableModal.tsx | src/components/modals/TwoFactorDisableModal.tsx:27 | POST /api/2fa/disable |
| umami | Start the two-factor setup | src/components/modals/TwoFactorSetupModal.tsx | src/components/modals/TwoFactorSetupModal.tsx:69 | POST /api/2fa/setup/initiate |
| umami | Confirm the two-factor setup | src/components/modals/TwoFactorSetupModal.tsx | src/components/modals/TwoFactorSetupModal.tsx:70 | POST /api/2fa/setup/confirm |
| umami | Cancel the two-factor setup | src/components/modals/TwoFactorSetupModal.tsx | src/components/modals/TwoFactorSetupModal.tsx:71 | POST /api/2fa/setup/cancel |

### mcp_tool

| name | module | symbol | at |
| --- | --- | --- | --- |
| get_annotations | @umami/mcp | packages/mcp/src/tools/annotations.ts::getAnnotations | packages/mcp/src/tools/annotations.ts:15 |
| get_website_daterange | @umami/mcp | packages/mcp/src/tools/daterange.ts::getWebsiteDateRange | packages/mcp/src/tools/daterange.ts:6 |
| get_event_properties | @umami/mcp | packages/mcp/src/tools/event-properties.ts::getEventProperties | packages/mcp/src/tools/event-properties.ts:47 |
| get_event_stats | @umami/mcp | packages/mcp/src/tools/event-stats.ts::getEventStats | packages/mcp/src/tools/event-stats.ts:24 |
| get_event_series | @umami/mcp | packages/mcp/src/tools/event-stats.ts::getEventSeries | packages/mcp/src/tools/event-stats.ts:73 |
| get_events | @umami/mcp | packages/mcp/src/tools/events.ts::getEvents | packages/mcp/src/tools/events.ts:26 |
| list_funnels | @umami/mcp | packages/mcp/src/tools/funnels.ts::listFunnels | packages/mcp/src/tools/funnels.ts:18 |
| get_goals | @umami/mcp | packages/mcp/src/tools/goals.ts::getGoals | packages/mcp/src/tools/goals.ts:21 |
| get_website_metrics | @umami/mcp | packages/mcp/src/tools/metrics.ts::getWebsiteMetrics | packages/mcp/src/tools/metrics.ts:91 |
| get_performance | @umami/mcp | packages/mcp/src/tools/performance.ts::getPerformance | packages/mcp/src/tools/performance.ts:43 |
| get_realtime | @umami/mcp | packages/mcp/src/tools/realtime.ts::getRealtime | packages/mcp/src/tools/realtime.ts:5 |
| run_funnel | @umami/mcp | packages/mcp/src/tools/reports.ts::runFunnel | packages/mcp/src/tools/reports.ts:16 |
| run_journey | @umami/mcp | packages/mcp/src/tools/reports.ts::runJourney | packages/mcp/src/tools/reports.ts:104 |
| run_retention | @umami/mcp | packages/mcp/src/tools/reports.ts::runRetention | packages/mcp/src/tools/reports.ts:154 |
| run_attribution | @umami/mcp | packages/mcp/src/tools/reports.ts::runAttribution | packages/mcp/src/tools/reports.ts:199 |
| get_revenue | @umami/mcp | packages/mcp/src/tools/reports.ts::getRevenue | packages/mcp/src/tools/reports.ts:257 |
| list_segments | @umami/mcp | packages/mcp/src/tools/segments.ts::listSegments | packages/mcp/src/tools/segments.ts:14 |
| get_session_stats | @umami/mcp | packages/mcp/src/tools/session-stats.ts::getSessionStats | packages/mcp/src/tools/session-stats.ts:17 |
| get_session | @umami/mcp | packages/mcp/src/tools/session.ts::getSession | packages/mcp/src/tools/session.ts:44 |
| get_sessions | @umami/mcp | packages/mcp/src/tools/sessions.ts::getSessions | packages/mcp/src/tools/sessions.ts:51 |
| get_website_stats | @umami/mcp | packages/mcp/src/tools/stats.ts::getWebsiteStats | packages/mcp/src/tools/stats.ts:53 |
| get_website_traffic | @umami/mcp | packages/mcp/src/tools/traffic.ts::getWebsiteTraffic | packages/mcp/src/tools/traffic.ts:20 |
| list_websites | @umami/mcp | packages/mcp/src/tools/websites.ts::listWebsites | packages/mcp/src/tools/websites.ts:7 |

### main

| module | how | at | symbol |
| --- | --- | --- | --- |
| umami | next dev, next start, or node server.js of the standalone output; the file server.js is a build output | package.json:19 |  |
| umami | container command | scripts/start-docker.sh:21 |  |
| umami | next start with HOSTNAME and PORT of the environment file | package.json:23 | scripts/start-env.js |
| umami | script a website loads, built to public/script.js | rollup.tracker.config.js:7 | src/tracker/index.ts |
| umami | script a website loads, built to public/recorder.js | rollup.recorder.config.js:8 | src/recorder/index.js |
| umami | library entry of the component bundle | tsup.config.js:4 | src/index.ts |
| umami | pnpm check:env | package.json:43 | scripts/check-env.js |
| umami | pnpm check:db | package.json:42 | scripts/check-db.js |
| umami | pnpm update:tracker | package.json:40 | scripts/update-tracker.js |
| umami | pnpm build:geo | package.json:35 | scripts/build-geo.js |
| umami | pnpm build:prisma:client | package.json:33 | scripts/build-prisma-client.js |
| umami | pnpm build:components | package.json:27 | scripts/bump-components.js |
| umami | pnpm postbuild | package.json:55 | scripts/postbuild.js |
| umami | pnpm openapi:generate | package.json:47 | scripts/generate-openapi.ts |
| umami | pnpm openapi:contracts | package.json:48 | scripts/generate-openapi-contracts.ts |
| umami | pnpm openapi:check | package.json:49 | scripts/check-openapi.ts |
| umami | pnpm generate:api:client | package.json:51 | scripts/generate-api-client.ts |
| umami | pnpm check:messages | package.json:44 | scripts/check-missing-messages.js |
| umami | pnpm download:countries | package.json:45 | scripts/download-country-names.js |
| umami | pnpm download:languages | package.json:46 | scripts/download-language-names.js |
| umami | pnpm db:seed | package.json:69 | scripts/seed-data.ts |
| umami | pnpm test:api and its variants | package.json:63 | scripts/test-api.ts |
| @umami/api-client | library entry | packages/api-client/package.json:8 | packages/api-client/src/index.ts |
| @umami/mcp | the program umami-mcp | packages/mcp/package.json:11 | packages/mcp/src/cli.ts |
| @umami/mcp | library entry | packages/mcp/package.json:8 | packages/mcp/src/index.ts |

### scheduled

| name | module | cron | at |
| --- | --- | --- | --- |
| Close stale issues |  | 30 1 * * * | .github/workflows/stale-issues.yml:4 |

### event

| name | module | symbol | at |
| --- | --- | --- | --- |
| click on an element with data-umami-event | umami | src/tracker/index.ts | src/tracker/index.ts:451 |
| page hidden or left, for the Web Vitals | umami | src/tracker/index.ts | src/tracker/index.ts:727 |

### test

| module | runner | files | at |
| --- | --- | --- | --- |
| umami | vitest | 183 | vitest.config.ts:21 |
| umami | playwright (API) | 25 | playwright.api.config.ts:20 |
| umami | playwright (browser) | 9 | playwright.config.ts:8 |
| @umami/api-client | vitest | 2 | packages/api-client/vitest.config.ts:6 |
| @umami/mcp | vitest | 2 | packages/mcp/vitest.config.ts:6 |

## 10. Routes and their callers

| module | method | path | caller | handler | through |
| --- | --- | --- | --- | --- | --- |
| umami | POST | /api/auth/login | src/app/login/LoginForm.tsx:22 | src/app/api/auth/login/route.ts::POST |  |
| umami | POST | /api/auth/logout | src/app/logout/LogoutPage.tsx:16 | src/app/api/auth/logout/route.ts::POST |  |
| umami | POST | /api/auth/verify | src/components/hooks/queries/useLoginQuery.ts:13 | src/app/api/auth/verify/route.ts::POST |  |
| umami | GET | /api/auth/subscription | src/components/hooks/useSubscription.ts:28 | src/app/api/auth/subscription/route.ts::GET |  |
| umami | POST | /api/2fa/verify | src/components/hooks/queries/useTwoFactorVerifyMutation.ts:17 | src/app/api/2fa/verify/route.ts::POST |  |
| umami | GET | /api/2fa/status | src/components/hooks/queries/useTwoFactorStatusQuery.ts:16 | src/app/api/2fa/status/route.ts::GET |  |
| umami | POST | /api/2fa/disable | src/components/modals/TwoFactorDisableModal.tsx:27 | src/app/api/2fa/disable/route.ts::POST |  |
| umami | POST | /api/2fa/setup/initiate | src/components/modals/TwoFactorSetupModal.tsx:69 | src/app/api/2fa/setup/initiate/route.ts::POST |  |
| umami | POST | /api/2fa/setup/confirm | src/components/modals/TwoFactorSetupModal.tsx:70 | src/app/api/2fa/setup/confirm/route.ts::POST |  |
| umami | POST | /api/2fa/setup/cancel | src/components/modals/TwoFactorSetupModal.tsx:71 | src/app/api/2fa/setup/cancel/route.ts::POST |  |
| umami | POST | /api/admin/2fa/global | src/app/(main)/admin/security/AdminSecurityPage.tsx:11 | src/app/api/admin/2fa/global/route.ts::POST |  |
| umami | POST | /api/users | src/app/(main)/admin/users/UserAddForm.tsx:16 | src/app/api/users/route.ts::POST |  |
| umami | DELETE | /api/users/[userId] | src/app/(main)/admin/users/UserDeleteForm.tsx:16 | src/app/api/users/[userId]/route.ts::DELETE |  |
| umami | POST | /api/users/[userId] | src/app/(main)/admin/users/[userId]/UserEditForm.tsx:19 | src/app/api/users/[userId]/route.ts::POST |  |
| umami | POST | /api/admin/users/[userId]/2fa | src/app/(main)/admin/users/[userId]/UserTwoFactorSettings.tsx:42 | src/app/api/admin/users/[userId]/2fa/route.ts::POST |  |
| umami | DELETE | /api/admin/users/[userId]/2fa | src/app/(main)/admin/users/[userId]/UserTwoFactorSettings.tsx:47 | src/app/api/admin/users/[userId]/2fa/route.ts::DELETE |  |
| umami | GET | /api/admin/users/[userId]/2fa | src/components/hooks/queries/useTwoFactorUserStatus.ts:8 | src/app/api/admin/users/[userId]/2fa/route.ts::GET |  |
| umami | POST | /api/admin/teams/[teamId]/2fa | src/app/(main)/teams/[teamId]/TeamTwoFactorSettings.tsx:21 | src/app/api/admin/teams/[teamId]/2fa/route.ts::POST |  |
| umami | GET | /api/admin/users | src/components/hooks/queries/useUsersQuery.ts:12 | src/app/api/admin/users/route.ts::GET |  |
| umami | GET | /api/admin/teams | src/components/hooks/queries/useTeamsQuery.ts:13 | src/app/api/admin/teams/route.ts::GET |  |
| umami | GET | /api/admin/websites | src/components/hooks/queries/useWebsitesQuery.ts:13 | src/app/api/admin/websites/route.ts::GET |  |
| umami | GET | /api/users/[userId] | src/components/hooks/queries/useUserQuery.ts:12 | src/app/api/users/[userId]/route.ts::GET |  |
| umami | GET | /api/users/[userId]/teams | src/components/hooks/queries/useUserTeamsQuery.ts:12 | src/app/api/users/[userId]/teams/route.ts::GET |  |
| umami | GET | /api/teams/[teamId]/websites | src/components/hooks/queries/useUserWebsitesQuery.ts:19 | src/app/api/teams/[teamId]/websites/route.ts::GET |  |
| umami | GET | /api/users/[userId]/websites | src/components/hooks/queries/useUserWebsitesQuery.ts:21 | src/app/api/users/[userId]/websites/route.ts::GET |  |
| umami | GET | /api/me/websites | src/components/hooks/queries/useUserWebsitesQuery.ts:22 | src/app/api/me/websites/route.ts::GET |  |
| umami | POST | /api/me/api-keys | src/app/(main)/settings/api-keys/ApiKeyAddForm.tsx:21 | src/app/api/me/api-keys/route.ts::POST |  |
| umami | DELETE | /api/me/api-keys/[keyId] | src/app/(main)/settings/api-keys/ApiKeyDeleteButton.tsx:16 | src/app/api/me/api-keys/[keyId]/route.ts::DELETE |  |
| umami | GET | /api/me/api-keys | src/components/hooks/queries/useApiKeysQuery.ts:18 | src/app/api/me/api-keys/route.ts::GET |  |
| umami | POST | /api/me/password | src/app/(main)/settings/security/PasswordEditForm.tsx:22 | src/app/api/me/password/route.ts::POST |  |
| umami | POST | /api/boards/[boardId]/clone | src/app/(main)/boards/BoardCloneForm.tsx:57 | src/app/api/boards/[boardId]/clone/route.ts::POST |  |
| umami | DELETE | /api/boards/[boardId] | src/app/(main)/boards/BoardDeleteButton.tsx:16 | src/app/api/boards/[boardId]/route.ts::DELETE |  |
| umami | POST | /api/boards/[boardId] | src/app/(main)/boards/BoardEditForm.tsx:63 | src/app/api/boards/[boardId]/route.ts::POST |  |
| umami | POST | /api/boards | src/app/(main)/boards/BoardEditForm.tsx:63 | src/app/api/boards/route.ts::POST |  |
| umami | POST | /api/boards/[boardId] | src/app/(main)/boards/BoardProvider.tsx:96 | src/app/api/boards/[boardId]/route.ts::POST |  |
| umami | POST | /api/boards | src/app/(main)/boards/BoardProvider.tsx:98 | src/app/api/boards/route.ts::POST |  |
| umami | POST | /api/boards/[boardId]/shares | src/app/(main)/boards/[boardId]/BoardShareCreateForm.tsx:35 | src/app/api/boards/[boardId]/shares/route.ts::POST |  |
| umami | GET | /api/boards/[boardId] | src/components/hooks/queries/useBoardQuery.ts:12 | src/app/api/boards/[boardId]/route.ts::GET |  |
| umami | GET | /api/boards/[boardId]/shares | src/components/hooks/queries/useBoardSharesQuery.ts:13 | src/app/api/boards/[boardId]/shares/route.ts::GET |  |
| umami | GET | /api/boards | src/components/hooks/queries/useBoardsQuery.ts:17 | src/app/api/boards/route.ts::GET |  |
| umami | GET | /api/teams/[teamId]/boards | src/components/hooks/queries/useBoardsQuery.ts:17 | src/app/api/teams/[teamId]/boards/route.ts::GET |  |
| umami | POST | /api/dashboard | src/app/(main)/dashboard/DashboardProvider.tsx:73 | src/app/api/dashboard/route.ts::POST |  |
| umami | GET | /api/dashboard | src/components/hooks/queries/useDashboardQuery.ts:12 | src/app/api/dashboard/route.ts::GET |  |
| umami | DELETE | /api/links/[linkId] | src/app/(main)/links/LinkDeleteButton.tsx:17 | src/app/api/links/[linkId]/route.ts::DELETE |  |
| umami | POST | /api/links/[linkId] | src/app/(main)/links/LinkEditForm.tsx:37 | src/app/api/links/[linkId]/route.ts::POST |  |
| umami | POST | /api/links | src/app/(main)/links/LinkEditForm.tsx:37 | src/app/api/links/route.ts::POST |  |
| umami | POST | /api/links/[linkId] | src/app/(main)/links/.__pr_check.tsx:37 | src/app/api/links/[linkId]/route.ts::POST |  |
| umami | POST | /api/links | src/app/(main)/links/.__pr_check.tsx:37 | src/app/api/links/route.ts::POST |  |
| umami | POST | /api/links/[linkId]/shares | src/app/(main)/links/[linkId]/LinkShareForm.tsx:47 | src/app/api/links/[linkId]/shares/route.ts::POST | src/components/share/SimpleShareCreateForm.tsx:35 |
| umami | POST | /api/pixels/[pixelId]/shares | src/app/(main)/pixels/[pixelId]/PixelShareForm.tsx:47 | src/app/api/pixels/[pixelId]/shares/route.ts::POST | src/components/share/SimpleShareCreateForm.tsx:35 |
| umami | GET | /api/heartbeat | podman/podman-compose.yml:19 | src/app/api/heartbeat/route.ts::GET |  |
| umami | GET | /api/links/[linkId] | src/components/hooks/queries/useLinkQuery.ts:11 | src/app/api/links/[linkId]/route.ts::GET |  |
| umami | GET | /api/links/[linkId]/shares | src/components/hooks/queries/useLinkSharesQuery.ts:13 | src/app/api/links/[linkId]/shares/route.ts::GET |  |
| umami | GET | /api/links | src/components/hooks/queries/useLinksQuery.ts:17 | src/app/api/links/route.ts::GET |  |
| umami | GET | /api/teams/[teamId]/links | src/components/hooks/queries/useLinksQuery.ts:17 | src/app/api/teams/[teamId]/links/route.ts::GET |  |
| umami | GET | /api/websites/charts | src/components/hooks/queries/useWebsiteListChartsQuery.ts:33 | src/app/api/websites/charts/route.ts::GET |  |
| umami | GET | /api/links/charts | src/components/hooks/queries/useWebsiteListChartsQuery.ts:37 | src/app/api/links/charts/route.ts::GET |  |
| umami | GET | /api/pixels/charts | src/components/hooks/queries/useWebsiteListChartsQuery.ts:41 | src/app/api/pixels/charts/route.ts::GET |  |
| umami | DELETE | /api/pixels/[pixelId] | src/app/(main)/pixels/PixelDeleteButton.tsx:16 | src/app/api/pixels/[pixelId]/route.ts::DELETE |  |
| umami | POST | /api/pixels/[pixelId] | src/app/(main)/pixels/PixelEditForm.tsx:35 | src/app/api/pixels/[pixelId]/route.ts::POST |  |
| umami | POST | /api/pixels | src/app/(main)/pixels/PixelEditForm.tsx:35 | src/app/api/pixels/route.ts::POST |  |
| umami | GET | /api/pixels/[pixelId] | src/components/hooks/queries/usePixelQuery.ts:11 | src/app/api/pixels/[pixelId]/route.ts::GET |  |
| umami | GET | /api/pixels/[pixelId]/shares | src/components/hooks/queries/usePixelSharesQuery.ts:13 | src/app/api/pixels/[pixelId]/shares/route.ts::GET |  |
| umami | GET | /api/pixels | src/components/hooks/queries/usePixelsQuery.ts:17 | src/app/api/pixels/route.ts::GET |  |
| umami | GET | /api/teams/[teamId]/pixels | src/components/hooks/queries/usePixelsQuery.ts:17 | src/app/api/teams/[teamId]/pixels/route.ts::GET |  |
| umami | POST | /api/teams | src/app/(main)/teams/TeamAddForm.tsx:22 | src/app/api/teams/route.ts::POST |  |
| umami | POST | /api/teams/join | src/app/(main)/teams/TeamJoinForm.tsx:13 | src/app/api/teams/join/route.ts::POST |  |
| umami | DELETE | /api/teams/[teamId]/users/[userId] | src/app/(main)/teams/TeamLeaveForm.tsx:18 | src/app/api/teams/[teamId]/users/[userId]/route.ts::DELETE |  |
| umami | POST | /api/teams/[teamId]/users | src/app/(main)/teams/TeamMemberAddForm.tsx:26 | src/app/api/teams/[teamId]/users/route.ts::POST |  |
| umami | DELETE | /api/teams/[teamId] | src/app/(main)/teams/[teamId]/TeamDeleteForm.tsx:16 | src/app/api/teams/[teamId]/route.ts::DELETE |  |
| umami | POST | /api/teams/[teamId] | src/app/(main)/teams/[teamId]/TeamEditForm.tsx:31 | src/app/api/teams/[teamId]/route.ts::POST |  |
| umami | POST | /api/teams/[teamId]/users/[userId] | src/app/(main)/teams/[teamId]/TeamMemberEditForm.tsx:26 | src/app/api/teams/[teamId]/users/[userId]/route.ts::POST |  |
| umami | DELETE | /api/teams/[teamId]/users/[userId] | src/app/(main)/teams/[teamId]/TeamMemberRemoveButton.tsx:19 | src/app/api/teams/[teamId]/users/[userId]/route.ts::DELETE |  |
| umami | GET | /api/teams/[teamId] | src/components/hooks/queries/useTeamQuery.ts:12 | src/app/api/teams/[teamId]/route.ts::GET |  |
| umami | GET | /api/teams/[teamId]/users | src/components/hooks/queries/useTeamMembersQuery.ts:12 | src/app/api/teams/[teamId]/users/route.ts::GET |  |
| umami | GET | /api/teams/[teamId]/websites | src/components/hooks/queries/useTeamWebsitesQuery.ts:12 | src/app/api/teams/[teamId]/websites/route.ts::GET |  |
| umami | POST | /api/websites | src/app/(main)/websites/WebsiteAddForm.tsx:17 | src/app/api/websites/route.ts::POST |  |
| umami | GET | /api/websites/[websiteId] | src/components/hooks/queries/useWebsiteQuery.ts:12 | src/app/api/websites/[websiteId]/route.ts::GET |  |
| umami | POST | /api/websites/[websiteId] | src/app/(main)/websites/[websiteId]/settings/WebsiteEditForm.tsx:8 | src/app/api/websites/[websiteId]/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId] | src/app/(main)/websites/[websiteId]/settings/WebsiteReplaySettings.tsx:26 | src/app/api/websites/[websiteId]/route.ts::POST |  |
| umami | DELETE | /api/websites/[websiteId] | src/app/(main)/websites/[websiteId]/settings/WebsiteDeleteForm.tsx:16 | src/app/api/websites/[websiteId]/route.ts::DELETE |  |
| umami | POST | /api/websites/[websiteId]/reset | src/app/(main)/websites/[websiteId]/settings/WebsiteResetForm.tsx:16 | src/app/api/websites/[websiteId]/reset/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/transfer | src/app/(main)/websites/[websiteId]/settings/WebsiteTransferForm.tsx:33 | src/app/api/websites/[websiteId]/transfer/route.ts::POST |  |
| umami | DELETE | /api/share/id/[shareId] | src/app/(main)/websites/[websiteId]/settings/ShareDeleteButton.tsx:16 | src/app/api/share/id/[shareId]/route.ts::DELETE |  |
| umami | DELETE | /api/share/id/[shareId] | src/app/(main)/websites/[websiteId]/settings/SharesTable.tsx:87 | src/app/api/share/id/[shareId]/route.ts::DELETE |  |
| umami | GET | /api/share/id/[shareId] | src/app/(main)/websites/[websiteId]/settings/ShareEditForm.tsx:55 | src/app/api/share/id/[shareId]/route.ts::GET |  |
| umami | POST | /api/share/id/[shareId] | src/app/(main)/websites/[websiteId]/settings/ShareEditForm.tsx:79 | src/app/api/share/id/[shareId]/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/shares | src/app/(main)/websites/[websiteId]/settings/ShareEditForm.tsx:85 | src/app/api/websites/[websiteId]/shares/route.ts::POST |  |
| umami | GET | /api/share/id/[shareId] | src/components/share/SimpleShareEditForm.tsx:44 | src/app/api/share/id/[shareId]/route.ts::GET |  |
| umami | POST | /api/share/id/[shareId] | src/components/share/SimpleShareEditForm.tsx:59 | src/app/api/share/id/[shareId]/route.ts::POST |  |
| umami | GET | /api/share/[slug] | src/components/hooks/queries/useShareTokenQuery.ts:11 | src/app/api/share/[slug]/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/shares | src/components/hooks/queries/useWebsiteSharesQuery.ts:16 | src/app/api/websites/[websiteId]/shares/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data/properties | src/app/(main)/websites/[websiteId]/(reports)/funnels/EventDataFilterRow.tsx:50 | src/app/api/websites/[websiteId]/event-data/properties/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data/values | src/app/(main)/websites/[websiteId]/(reports)/funnels/EventDataFilterRow.tsx:108 | src/app/api/websites/[websiteId]/event-data/values/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data/properties | src/app/(main)/websites/[websiteId]/(reports)/funnels/FunnelEditForm.tsx:52 | src/app/api/websites/[websiteId]/event-data/properties/route.ts::GET |  |
| umami | POST | /api/websites/[websiteId]/funnels | src/app/(main)/websites/[websiteId]/(reports)/funnels/FunnelEditForm.tsx:171 | src/app/api/websites/[websiteId]/funnels/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/funnels/[funnelId] | src/app/(main)/websites/[websiteId]/(reports)/funnels/FunnelEditForm.tsx:171 | src/app/api/websites/[websiteId]/funnels/[funnelId]/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/goals | src/app/(main)/websites/[websiteId]/(reports)/goals/GoalEditForm.tsx:32 | src/app/api/websites/[websiteId]/goals/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/goals/[goalId] | src/app/(main)/websites/[websiteId]/(reports)/goals/GoalEditForm.tsx:32 | src/app/api/websites/[websiteId]/goals/[goalId]/route.ts::POST |  |
| umami | GET | /api/websites/[websiteId]/funnels | src/components/hooks/queries/useSavedDefinitionsQuery.ts:31 | src/app/api/websites/[websiteId]/funnels/route.ts::GET | src/components/hooks/queries/useSavedDefinitionsQuery.ts:16 |
| umami | GET | /api/websites/[websiteId]/goals | src/components/hooks/queries/useSavedDefinitionsQuery.ts:34 | src/app/api/websites/[websiteId]/goals/route.ts::GET | src/components/hooks/queries/useSavedDefinitionsQuery.ts:16 |
| umami | GET | /api/websites/[websiteId]/funnels/[funnelId] | src/components/hooks/queries/useSavedDefinitionsQuery.ts:37 | src/app/api/websites/[websiteId]/funnels/[funnelId]/route.ts::GET | src/components/hooks/queries/useSavedDefinitionsQuery.ts:26 |
| umami | GET | /api/websites/[websiteId]/goals/[goalId] | src/components/hooks/queries/useSavedDefinitionsQuery.ts:40 | src/app/api/websites/[websiteId]/goals/[goalId]/route.ts::GET | src/components/hooks/queries/useSavedDefinitionsQuery.ts:26 |
| umami | GET | /api/websites/[websiteId]/funnels/[funnelId]/stats | src/components/hooks/queries/useFunnelQuery.ts:12 | src/app/api/websites/[websiteId]/funnels/[funnelId]/stats/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/funnels/stats | src/components/hooks/queries/useFunnelQuery.ts:12 | src/app/api/websites/[websiteId]/funnels/stats/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/goals/[goalId]/stats | src/components/hooks/queries/useGoalQuery.ts:12 | src/app/api/websites/[websiteId]/goals/[goalId]/stats/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/goals/stats | src/components/hooks/queries/useGoalQuery.ts:12 | src/app/api/websites/[websiteId]/goals/stats/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/attribution | src/components/hooks/queries/useAttributionQuery.ts:13 | src/app/api/websites/[websiteId]/attribution/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/breakdown | src/components/hooks/queries/useBreakdownQuery.ts:10 | src/app/api/websites/[websiteId]/breakdown/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/heatmaps | src/components/hooks/queries/useHeatmapQuery.ts:10 | src/app/api/websites/[websiteId]/heatmaps/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/journeys | src/components/hooks/queries/useJourneyQuery.ts:11 | src/app/api/websites/[websiteId]/journeys/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/performance/chart | src/components/hooks/queries/usePerformanceChartQuery.ts:12 | src/app/api/websites/[websiteId]/performance/chart/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/performance/metrics | src/components/hooks/queries/usePerformanceMetricsQuery.ts:14 | src/app/api/websites/[websiteId]/performance/metrics/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/performance/stats | src/components/hooks/queries/usePerformanceStatsQuery.ts:10 | src/app/api/websites/[websiteId]/performance/stats/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/retention | src/components/hooks/queries/useRetentionQuery.ts:10 | src/app/api/websites/[websiteId]/retention/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | GET | /api/websites/[websiteId]/utm/metrics | src/components/hooks/queries/useUTMMetricsQuery.ts:9 | src/app/api/websites/[websiteId]/utm/metrics/route.ts::GET | src/components/hooks/queries/useAnalyticsQuery.ts:33 |
| umami | DELETE | /api/websites/[websiteId]/annotations/[annotationId] | src/app/(main)/websites/[websiteId]/annotations/AnnotationDeleteButton.tsx:17 | src/app/api/websites/[websiteId]/annotations/[annotationId]/route.ts::DELETE |  |
| umami | POST | /api/websites/[websiteId]/annotations | src/app/(main)/websites/[websiteId]/annotations/AnnotationEditForm.tsx:46 | src/app/api/websites/[websiteId]/annotations/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/annotations/[annotationId] | src/app/(main)/websites/[websiteId]/annotations/AnnotationEditForm.tsx:46 | src/app/api/websites/[websiteId]/annotations/[annotationId]/route.ts::POST |  |
| umami | GET | /api/websites/[websiteId]/annotations | src/components/hooks/queries/useWebsiteAnnotationsQuery.ts:16 | src/app/api/websites/[websiteId]/annotations/route.ts::GET |  |
| umami | DELETE | /api/websites/[websiteId]/segments/[segmentId] | src/app/(main)/websites/[websiteId]/cohorts/CohortDeleteButton.tsx:19 | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::DELETE |  |
| umami | POST | /api/websites/[websiteId]/segments | src/app/(main)/websites/[websiteId]/cohorts/CohortEditForm.tsx:44 | src/app/api/websites/[websiteId]/segments/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/segments/[segmentId] | src/app/(main)/websites/[websiteId]/cohorts/CohortEditForm.tsx:44 | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::POST |  |
| umami | DELETE | /api/websites/[websiteId]/segments/[segmentId] | src/app/(main)/websites/[websiteId]/segments/SegmentDeleteButton.tsx:19 | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::DELETE |  |
| umami | POST | /api/websites/[websiteId]/segments | src/app/(main)/websites/[websiteId]/segments/SegmentEditForm.tsx:44 | src/app/api/websites/[websiteId]/segments/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/segments/[segmentId] | src/app/(main)/websites/[websiteId]/segments/SegmentEditForm.tsx:44 | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::POST |  |
| umami | GET | /api/websites/[websiteId]/segments/[segmentId] | src/components/hooks/queries/useWebsiteCohortQuery.ts:16 | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/segments | src/components/hooks/queries/useWebsiteCohortsQuery.ts:19 | src/app/api/websites/[websiteId]/segments/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/segments/[segmentId] | src/components/hooks/queries/useWebsiteSegmentQuery.ts:16 | src/app/api/websites/[websiteId]/segments/[segmentId]/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/segments | src/components/hooks/queries/useWebsiteSegmentsQuery.ts:19 | src/app/api/websites/[websiteId]/segments/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/errors | src/app/(main)/websites/[websiteId]/errors/ErrorsPage.tsx:17 | src/app/api/websites/[websiteId]/errors/route.ts::GET | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:44 |
| umami | GET | /api/websites/[websiteId]/errors/stats | src/app/(main)/websites/[websiteId]/errors/ErrorsPage.tsx:18 | src/app/api/websites/[websiteId]/errors/stats/route.ts::GET | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:44 |
| umami | GET | /api/websites/[websiteId]/errors/values | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:117 | src/app/api/websites/[websiteId]/errors/values/route.ts::GET | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:44 |
| umami | GET | /api/websites/[websiteId]/errors/[issueId]/values | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:117 | src/app/api/websites/[websiteId]/errors/[issueId]/values/route.ts::GET | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:44 |
| umami | GET | /api/websites/[websiteId]/errors/[issueId] | src/app/(main)/websites/[websiteId]/errors/[issueId]/ErrorIssuePage.tsx:36 | src/app/api/websites/[websiteId]/errors/[issueId]/route.ts::GET | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:44 |
| umami | GET | /api/websites/[websiteId]/errors/[issueId]/events | src/app/(main)/websites/[websiteId]/errors/[issueId]/ErrorIssuePage.tsx:37 | src/app/api/websites/[websiteId]/errors/[issueId]/events/route.ts::GET | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:44 |
| umami | GET | /api/websites/[websiteId]/errors/[issueId]/events/[eventId] | src/app/(main)/websites/[websiteId]/errors/[issueId]/ErrorIssuePage.tsx:44 | src/app/api/websites/[websiteId]/errors/[issueId]/events/[eventId]/route.ts::GET | src/app/(main)/websites/[websiteId]/errors/ErrorShared.tsx:44 |
| umami | PATCH | /api/websites/[websiteId]/errors/[issueId] | src/app/(main)/websites/[websiteId]/errors/[issueId]/ErrorIssuePage.tsx:48 | src/app/api/websites/[websiteId]/errors/[issueId]/route.ts::PATCH |  |
| umami | POST | /api/websites/[websiteId]/replays/saved/[replayId] | src/app/(main)/websites/[websiteId]/replays/[replayId]/ReplayPlayback.tsx:47 | src/app/api/websites/[websiteId]/replays/saved/[replayId]/route.ts::POST |  |
| umami | POST | /api/websites/[websiteId]/replays/saved/[replayId] | src/app/(main)/websites/[websiteId]/replays/[replayId]/ReplaySaveForm.tsx:26 | src/app/api/websites/[websiteId]/replays/saved/[replayId]/route.ts::POST |  |
| umami | GET | /api/websites/[websiteId]/replays/[replayId] | src/components/hooks/queries/useReplayQuery.ts:20 | src/app/api/websites/[websiteId]/replays/[replayId]/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/replays/saved/[replayId] | src/components/hooks/queries/useReplaySavedQuery.ts:11 | src/app/api/websites/[websiteId]/replays/saved/[replayId]/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/replays | src/components/hooks/queries/useReplaysQuery.ts:20 | src/app/api/websites/[websiteId]/replays/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/replays/saved | src/components/hooks/queries/useSavedReplaysQuery.ts:12 | src/app/api/websites/[websiteId]/replays/saved/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId]/replays | src/components/hooks/queries/useSessionReplaysQuery.ts:12 | src/app/api/websites/[websiteId]/sessions/[sessionId]/replays/route.ts::GET |  |
| umami | DELETE | /api/websites/[websiteId]/sessions/[sessionId] | src/app/(main)/websites/[websiteId]/sessions/SessionDeleteButton.tsx:30 | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts::DELETE |  |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId] | src/components/hooks/queries/useWebsiteSessionQuery.ts:9 | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/sessions | src/components/hooks/queries/useWebsiteSessionsQuery.ts:23 | src/app/api/websites/[websiteId]/sessions/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/sessions/stats | src/components/hooks/queries/useWebsiteSessionStatsQuery.ts:13 | src/app/api/websites/[websiteId]/sessions/stats/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/sessions/weekly | src/components/hooks/queries/useWeeklyTrafficQuery.ts:18 | src/app/api/websites/[websiteId]/sessions/weekly/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId]/activity | src/components/hooks/queries/useSessionActivityQuery.ts:15 | src/app/api/websites/[websiteId]/sessions/[sessionId]/activity/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId]/properties | src/components/hooks/queries/useSessionDataQuery.ts:9 | src/app/api/websites/[websiteId]/sessions/[sessionId]/properties/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/stats | src/components/hooks/queries/useSessionDataActivityStatsQuery.ts:23 | src/app/api/websites/[websiteId]/session-data/stats/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data-pivot | src/components/hooks/queries/useSessionDataPivotQuery.ts:24 | src/app/api/websites/[websiteId]/session-data-pivot/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/properties | src/components/hooks/queries/useSessionDataPropertiesQuery.ts:35 | src/app/api/websites/[websiteId]/session-data/properties/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/values | src/components/hooks/queries/useSessionDataValuesQuery.ts:21 | src/app/api/websites/[websiteId]/session-data/values/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/array-series | src/components/hooks/queries/usePropertyArraySeriesQuery.ts:38 | src/app/api/websites/[websiteId]/event-data-pivot/array-series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/array-series | src/components/hooks/queries/usePropertyArraySeriesQuery.ts:39 | src/app/api/websites/[websiteId]/session-data/array-series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/date-series | src/components/hooks/queries/usePropertyDateSeriesQuery.ts:28 | src/app/api/websites/[websiteId]/event-data-pivot/date-series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/date-series | src/components/hooks/queries/usePropertyDateSeriesQuery.ts:29 | src/app/api/websites/[websiteId]/session-data/date-series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data/fields | src/components/hooks/queries/usePropertyFieldsQuery.ts:26 | src/app/api/websites/[websiteId]/event-data/fields/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/properties | src/components/hooks/queries/usePropertyFieldsQuery.ts:27 | src/app/api/websites/[websiteId]/session-data/properties/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/numeric-series | src/components/hooks/queries/usePropertyNumericSeriesQuery.ts:40 | src/app/api/websites/[websiteId]/event-data-pivot/numeric-series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/numeric-series | src/components/hooks/queries/usePropertyNumericSeriesQuery.ts:41 | src/app/api/websites/[websiteId]/session-data/numeric-series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/numeric-stats | src/components/hooks/queries/usePropertyNumericStatsQuery.ts:28 | src/app/api/websites/[websiteId]/event-data-pivot/numeric-stats/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/numeric-stats | src/components/hooks/queries/usePropertyNumericStatsQuery.ts:29 | src/app/api/websites/[websiteId]/session-data/numeric-stats/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data-pivot/property-series | src/components/hooks/queries/usePropertySeriesQuery.ts:38 | src/app/api/websites/[websiteId]/event-data-pivot/property-series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/property-series | src/components/hooks/queries/usePropertySeriesQuery.ts:39 | src/app/api/websites/[websiteId]/session-data/property-series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data/values | src/components/hooks/queries/usePropertyValuesQuery.ts:40 | src/app/api/websites/[websiteId]/event-data/values/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/session-data/values | src/components/hooks/queries/usePropertyValuesQuery.ts:41 | src/app/api/websites/[websiteId]/session-data/values/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/active | src/components/hooks/queries/useActiveUsersQuery.ts:8 | src/app/api/websites/[websiteId]/active/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/daterange | src/components/hooks/queries/useDateRangeQuery.ts:14 | src/app/api/websites/[websiteId]/daterange/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data-pivot | src/components/hooks/queries/useEventDataPivotQuery.ts:24 | src/app/api/websites/[websiteId]/event-data-pivot/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data/properties | src/components/hooks/queries/useEventDataPropertiesQuery.ts:17 | src/app/api/websites/[websiteId]/event-data/properties/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/event-data/[eventId] | src/components/hooks/queries/useEventDataQuery.ts:17 | src/app/api/websites/[websiteId]/event-data/[eventId]/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/events/stats | src/components/hooks/queries/useEventStatsQuery.ts:34 | src/app/api/websites/[websiteId]/events/stats/route.ts::GET |  |
| umami | GET | /api/realtime/[websiteId] | src/components/hooks/queries/useRealtimeQuery.ts:10 | src/app/api/realtime/[websiteId]/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/revenue/chart | src/components/hooks/queries/useRevenueChartQuery.ts:34 | src/app/api/websites/[websiteId]/revenue/chart/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/revenue/metrics | src/components/hooks/queries/useRevenueMetricsQuery.ts:36 | src/app/api/websites/[websiteId]/revenue/metrics/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/revenue/sessions | src/components/hooks/queries/useRevenueSessionsQuery.ts:24 | src/app/api/websites/[websiteId]/revenue/sessions/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/revenue/stats | src/components/hooks/queries/useRevenueStatsQuery.ts:43 | src/app/api/websites/[websiteId]/revenue/stats/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/events | src/components/hooks/queries/useWebsiteEventsQuery.ts:28 | src/app/api/websites/[websiteId]/events/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/events/series | src/components/hooks/queries/useWebsiteEventsSeriesQuery.ts:21 | src/app/api/websites/[websiteId]/events/series/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/metrics/expanded | src/components/hooks/queries/useWebsiteExpandedMetricsQuery.ts:37 | src/app/api/websites/[websiteId]/metrics/expanded/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/metrics | src/components/hooks/queries/useWebsiteMetricsQuery.ts:33 | src/app/api/websites/[websiteId]/metrics/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/pageviews | src/components/hooks/queries/useWebsitePageviewsQuery.ts:25 | src/app/api/websites/[websiteId]/pageviews/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/stats | src/components/hooks/queries/useWebsiteStatsQuery.ts:31 | src/app/api/websites/[websiteId]/stats/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/values | src/components/hooks/queries/useWebsiteValuesQuery.ts:54 | src/app/api/websites/[websiteId]/values/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/export | src/components/input/ExportButton.tsx:20 | src/app/api/websites/[websiteId]/export/route.ts::GET |  |
| umami | POST | /api/send | src/tracker/index.ts:476 | src/app/api/send/route.ts::POST | the placeholder of the collection endpoint, replaced by the build (rollup.tracker.config.js:16) |
| umami | POST | /api/send | src/tracker/errors.ts:62 | src/app/api/send/route.ts::POST | the endpoint given by src/tracker/index.ts:745 |
| umami | POST | /api/record | src/recorder/index.js:132 | src/app/api/record/route.ts::POST | src/recorder/index.js:35 |
| umami | GET | /api/websites/[websiteId]/recorder | src/recorder/index.js:694 | src/app/api/websites/[websiteId]/recorder/route.ts::GET | src/recorder/index.js:36 |
| umami | POST | /api/send | src/app/api/batch/route.ts:36 | src/app/api/send/route.ts::POST | direct call of the handler in the process |
| umami | POST | /api/send | src/app/(collect)/p/[slug]/route.ts:62 | src/app/api/send/route.ts::POST | direct call of the handler in the process |
| umami | POST | /api/send | src/app/(collect)/q/[slug]/route.ts:66 | src/app/api/send/route.ts::POST | direct call of the handler in the process |
| umami | GET | /api/scripts/telemetry | src/app/(main)/App.tsx:128 | src/app/api/scripts/telemetry/route.ts::GET | rewrite of /telemetry.js (next.config.ts:249) |
| umami | GET | /api/heartbeat | docker-compose.yml:19 | src/app/api/heartbeat/route.ts::GET |  |
| umami | GET | /api/heartbeat | docker-compose.test.yml:27 | src/app/api/heartbeat/route.ts::GET |  |
| umami | GET | /api/heartbeat | scripts/test-api.ts:214 | src/app/api/heartbeat/route.ts::GET |  |
| umami | GET | /api/heartbeat | tests/api/global-setup.ts:23 | src/app/api/heartbeat/route.ts::GET |  |
| umami | GET | /api/websites/[websiteId]/annotations | packages/mcp/src/tools/annotations.ts:41 | src/app/api/websites/[websiteId]/annotations/route.ts::GET | the client operation getWebsiteAnnotations |
| umami | GET | /api/websites/[websiteId]/daterange | packages/mcp/src/tools/daterange.ts:16 | src/app/api/websites/[websiteId]/daterange/route.ts::GET | the client operation getWebsiteDateRange |
| umami | GET | /api/websites/[websiteId]/event-data/values | packages/mcp/src/tools/event-properties.ts:90 | src/app/api/websites/[websiteId]/event-data/values/route.ts::GET | the client operation getEventDataValues |
| umami | GET | /api/websites/[websiteId]/event-data/properties | packages/mcp/src/tools/event-properties.ts:110 | src/app/api/websites/[websiteId]/event-data/properties/route.ts::GET | the client operation getEventDataProperties |
| umami | GET | /api/websites/[websiteId]/event-data/stats | packages/mcp/src/tools/event-properties.ts:111 | src/app/api/websites/[websiteId]/event-data/stats/route.ts::GET | the client operation getEventDataStats |
| umami | GET | /api/websites/[websiteId]/events/stats | packages/mcp/src/tools/event-stats.ts:45 | src/app/api/websites/[websiteId]/events/stats/route.ts::GET | the client operation getWebsiteEventStats |
| umami | GET | /api/websites/[websiteId]/events/series | packages/mcp/src/tools/event-stats.ts:97 | src/app/api/websites/[websiteId]/events/series/route.ts::GET | the client operation getWebsiteEventSeries |
| umami | GET | /api/websites/[websiteId]/events | packages/mcp/src/tools/events.ts:57 | src/app/api/websites/[websiteId]/events/route.ts::GET | the client operation getWebsiteEvents |
| umami | GET | /api/websites/[websiteId]/funnels | packages/mcp/src/tools/funnels.ts:37 | src/app/api/websites/[websiteId]/funnels/route.ts::GET | the client operation getWebsiteFunnels |
| umami | GET | /api/websites/[websiteId]/goals | packages/mcp/src/tools/goals.ts:47 | src/app/api/websites/[websiteId]/goals/route.ts::GET | the client operation getWebsiteGoals |
| umami | GET | /api/websites/[websiteId]/goals/[goalId]/stats | packages/mcp/src/tools/goals.ts:75 | src/app/api/websites/[websiteId]/goals/[goalId]/stats/route.ts::GET | the client operation getWebsiteSavedGoalStats |
| umami | GET | /api/websites/[websiteId]/metrics | packages/mcp/src/tools/metrics.ts:135 | src/app/api/websites/[websiteId]/metrics/route.ts::GET | the client operation getWebsiteMetrics |
| umami | GET | /api/websites/[websiteId]/performance/stats | packages/mcp/src/tools/performance.ts:88 | src/app/api/websites/[websiteId]/performance/stats/route.ts::GET | the client operation getWebsitePerformanceStats |
| umami | GET | /api/websites/[websiteId]/performance/chart | packages/mcp/src/tools/performance.ts:90 | src/app/api/websites/[websiteId]/performance/chart/route.ts::GET | the client operation getWebsitePerformanceChart |
| umami | GET | /api/websites/[websiteId]/performance/metrics | packages/mcp/src/tools/performance.ts:95 | src/app/api/websites/[websiteId]/performance/metrics/route.ts::GET | the client operation getWebsitePerformanceMetrics |
| umami | GET | /api/websites/[websiteId]/active | packages/mcp/src/tools/realtime.ts:15 | src/app/api/websites/[websiteId]/active/route.ts::GET | the client operation getWebsiteActive |
| umami | GET | /api/websites/[websiteId]/funnels/[funnelId]/stats | packages/mcp/src/tools/reports.ts:69 | src/app/api/websites/[websiteId]/funnels/[funnelId]/stats/route.ts::GET | the client operation getWebsiteSavedFunnelStats |
| umami | GET | /api/websites/[websiteId]/funnels/stats | packages/mcp/src/tools/reports.ts:75 | src/app/api/websites/[websiteId]/funnels/stats/route.ts::GET | the client operation getWebsiteFunnelStats |
| umami | GET | /api/websites/[websiteId]/journeys | packages/mcp/src/tools/reports.ts:129 | src/app/api/websites/[websiteId]/journeys/route.ts::GET | the client operation getWebsiteJourneys |
| umami | GET | /api/websites/[websiteId]/retention | packages/mcp/src/tools/reports.ts:167 | src/app/api/websites/[websiteId]/retention/route.ts::GET | the client operation getWebsiteRetention |
| umami | GET | /api/websites/[websiteId]/attribution | packages/mcp/src/tools/reports.ts:223 | src/app/api/websites/[websiteId]/attribution/route.ts::GET | the client operation getWebsiteAttribution |
| umami | GET | /api/websites/[websiteId]/revenue/stats | packages/mcp/src/tools/reports.ts:282 | src/app/api/websites/[websiteId]/revenue/stats/route.ts::GET | the client operation getWebsiteRevenueStats |
| umami | GET | /api/websites/[websiteId]/revenue/chart | packages/mcp/src/tools/reports.ts:283 | src/app/api/websites/[websiteId]/revenue/chart/route.ts::GET | the client operation getWebsiteRevenueChart |
| umami | GET | /api/websites/[websiteId]/revenue/metrics | packages/mcp/src/tools/reports.ts:284 | src/app/api/websites/[websiteId]/revenue/metrics/route.ts::GET | the client operation getWebsiteRevenueMetrics; lines 285 to 287 call it for other types |
| umami | GET | /api/websites/[websiteId]/segments | packages/mcp/src/tools/segments.ts:32 | src/app/api/websites/[websiteId]/segments/route.ts::GET | the client operation getWebsiteSegments |
| umami | GET | /api/websites/[websiteId]/sessions/stats | packages/mcp/src/tools/session-stats.ts:31 | src/app/api/websites/[websiteId]/sessions/stats/route.ts::GET | the client operation getWebsiteSessionStats |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId] | packages/mcp/src/tools/session.ts:61 | src/app/api/websites/[websiteId]/sessions/[sessionId]/route.ts::GET | the client operation getWebsiteSession |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId]/activity | packages/mcp/src/tools/session.ts:72 | src/app/api/websites/[websiteId]/sessions/[sessionId]/activity/route.ts::GET | the client operation getWebsiteSessionActivity |
| umami | GET | /api/websites/[websiteId]/sessions/[sessionId]/properties | packages/mcp/src/tools/session.ts:79 | src/app/api/websites/[websiteId]/sessions/[sessionId]/properties/route.ts::GET | the client operation getWebsiteSessionProperties |
| umami | GET | /api/websites/[websiteId]/sessions | packages/mcp/src/tools/sessions.ts:77 | src/app/api/websites/[websiteId]/sessions/route.ts::GET | the client operation getWebsiteSessions |
| umami | GET | /api/websites/[websiteId]/stats | packages/mcp/src/tools/stats.ts:74 | src/app/api/websites/[websiteId]/stats/route.ts::GET | the client operation getWebsiteStats |
| umami | GET | /api/websites/[websiteId]/pageviews | packages/mcp/src/tools/traffic.ts:39 | src/app/api/websites/[websiteId]/pageviews/route.ts::GET | the client operation getWebsitePageviews |
| umami | GET | /api/websites | packages/mcp/src/tools/websites.ts:25 | src/app/api/websites/route.ts::GET | the client operation listWebsites |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| GET | /v1/updates | Umami update service | the newest version, asked by an administrator's browser | src/store/version.ts:20 |
| POST | /v1/telemetry | Umami telemetry | version and platform, after a build | scripts/telemetry.js:29 |
| GET | /a.png | Umami telemetry | a pixel the answered script makes the browser load | src/app/api/scripts/telemetry/route.ts:18 |
| GET | /api/integrations/google-ads/query | Umami Cloud | Google Ads numbers of a website | src/components/hooks/queries/useGoogleAdsQuery.ts:71 |
| GET | /api/integrations/google-search-console/query | Umami Cloud | Search Console numbers of a website | src/components/hooks/queries/useSearchConsoleQuery.ts:57 |
| GET | /settings/billing | Umami Cloud | redirect of an overdue account | src/app/(main)/App.tsx:54 |
| GET | /login | Umami Cloud | redirect of a refused session in cloud mode | src/app/(main)/App.tsx:64 |
|  |  | Umami Cloud | any operation of the client, where no other base URL is given | packages/api-client/src/http.ts:179 |
| GET | /ip3/{domain}.ico | duckduckgo-icons | the icon of a domain | src/components/common/Favicon.tsx:16 |
| GET | /app/geoip_download | maxmind | the city database, with a licence key | scripts/build-geo.js:47 |
| GET | /GitSquared/node-geolite2-redist/master/redist/GeoLite2-City.tar.gz | github | the redistributed city database, without a key | scripts/build-geo.js:47 |
| GET | /umpirsky/language-list/master/data/{locale}/language.json | github | language names | scripts/download-language-names.js:13 |
| GET | /umpirsky/country-list/master/data/{locale}/country.json | github | country names | scripts/download-country-names.js:13 |
|  |  | postgresql | every relational query; replicas of DATABASE_REPLICA_URL for reads | src/lib/prisma.ts:869 |
|  |  | clickhouse | analytics queries and inserts, where CLICKHOUSE_URL is set | src/lib/clickhouse.ts:56 |
|  |  | redis | cache and sessions, where REDIS_URL is set | src/lib/redis.ts:17 |
|  |  | apache_kafka | messages of the topics event, event_data, session_data, session_link, session_replay and heatmap_event | src/lib/kafka.ts:111 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgresql/user | postgres table | prisma/schema.prisma:12 | entità | src/queries/prisma/user.ts::createUser, src/queries/prisma/user.ts::updateUser, src/queries/prisma/user.ts::deleteUser, prisma/migrations/01_init/migration.sql | src/queries/prisma/user.ts::getUser, src/queries/prisma/user.ts::getUserByUsername, src/queries/prisma/user.ts::getUsers, src/lib/two-factor/policy.ts::getTwoFactorRequiredReason, src/app/api/2fa/disable/route.ts::POST, scripts/seed/index.ts |
| postgresql/api_key | postgres table | prisma/schema.prisma:40 | entità | src/queries/prisma/apiKey.ts::createApiKey, src/queries/prisma/apiKey.ts::deleteApiKey, src/queries/prisma/apiKey.ts::updateApiKeyLastUsed | src/queries/prisma/apiKey.ts::getApiKeyByHash, src/queries/prisma/apiKey.ts::getUserApiKeys |
| postgresql/two_factor_auth | postgres table | prisma/schema.prisma:483 | entità | src/app/api/2fa/setup/initiate/route.ts::POST, src/app/api/2fa/setup/confirm/route.ts::POST, src/app/api/2fa/setup/cancel/route.ts::POST, src/app/api/2fa/disable/route.ts::POST, src/app/api/admin/users/[userId]/2fa/route.ts::DELETE | src/lib/auth.ts::checkAuth, src/app/api/auth/login/route.ts::POST, src/app/api/2fa/status/route.ts::GET, src/app/api/2fa/verify/route.ts::POST, src/app/api/2fa/disable/route.ts::POST, src/app/api/2fa/setup/initiate/route.ts::POST, src/app/api/2fa/setup/confirm/route.ts::POST, src/app/api/admin/users/[userId]/2fa/route.ts::GET |
| postgresql/two_factor_backup_code | postgres table | prisma/schema.prisma:495 | entità | src/app/api/2fa/setup/confirm/route.ts::POST, src/app/api/2fa/verify/route.ts::POST, src/app/api/2fa/disable/route.ts::POST, src/app/api/admin/users/[userId]/2fa/route.ts::DELETE | src/app/api/2fa/verify/route.ts::POST |
| postgresql/two_factor_otp_used | postgres table | prisma/schema.prisma:507 | entità | src/lib/two-factor/replay-prevention.ts::claimOtp, src/app/api/admin/users/[userId]/2fa/route.ts::DELETE |  |
| postgresql/two_factor_rate_limit | postgres table | prisma/schema.prisma:518 | entità | src/lib/two-factor/rate-limit.ts::reserveAttempt, src/lib/two-factor/rate-limit.ts::resetRateLimit, src/app/api/admin/users/[userId]/2fa/route.ts::DELETE | src/lib/two-factor/rate-limit.ts::reserveAttempt |
| postgresql/app_setting | postgres table | prisma/schema.prisma:529 | entità | src/app/api/admin/2fa/global/route.ts::POST | src/lib/two-factor/policy.ts::getTwoFactorRequiredReason, src/app/api/2fa/disable/route.ts::POST |
| postgresql/team | postgres table | prisma/schema.prisma:232 | entità | src/queries/prisma/team.ts::createTeam, src/queries/prisma/team.ts::updateTeam, src/queries/prisma/team.ts::deleteTeam, src/queries/prisma/user.ts::deleteUser, src/app/api/admin/teams/[teamId]/2fa/route.ts::POST | src/queries/prisma/team.ts::findTeam, src/queries/prisma/team.ts::getTeams, src/queries/prisma/team.ts::getAllUserTeams, src/queries/prisma/team.ts::getUserOwnedTeamCount, src/queries/prisma/user.ts::deleteUser, src/lib/two-factor/policy.ts::getTwoFactorRequiredReason, src/app/api/2fa/disable/route.ts::POST |
| postgresql/team_user | postgres table | prisma/schema.prisma:252 | entità | src/queries/prisma/teamUser.ts::createTeamUser, src/queries/prisma/teamUser.ts::updateTeamUser, src/queries/prisma/teamUser.ts::deleteTeamUser, src/queries/prisma/team.ts::createTeam, src/queries/prisma/team.ts::deleteTeam, src/queries/prisma/user.ts::deleteUser | src/queries/prisma/teamUser.ts::findTeamUser, src/queries/prisma/teamUser.ts::getTeamUser, src/queries/prisma/teamUser.ts::getTeamUsers, src/queries/prisma/team.ts::getTeamOwner, src/permissions/website.ts::canViewBatchWebsites, src/lib/two-factor/policy.ts::getTwoFactorRequiredReason, src/app/api/share/[slug]/route.ts::getAccountId, src/app/api/2fa/disable/route.ts::POST |
| postgresql/website | postgres table | prisma/schema.prisma:98 | entità | src/queries/prisma/website.ts::createWebsite, src/queries/prisma/website.ts::updateWebsite, src/queries/prisma/website.ts::transferWebsite, src/queries/prisma/website.ts::resetWebsite, src/queries/prisma/website.ts::deleteWebsite, src/queries/prisma/user.ts::deleteUser, scripts/seed/index.ts | src/queries/prisma/website.ts::findWebsite, src/queries/prisma/website.ts::getWebsites, src/queries/prisma/website.ts::transferWebsite, src/queries/prisma/website.ts::getWebsiteCount, src/queries/prisma/website.ts::getTeamWebsiteCount, src/queries/prisma/team.ts::deleteTeam, src/queries/prisma/user.ts::deleteUser, src/permissions/website.ts::canViewBatchWebsites, src/lib/errors/collect.ts::collectError, src/lib/errors/access.ts, scripts/seed/index.ts |
| postgresql/session | postgres table | prisma/schema.prisma:55 | entità | src/queries/sql/sessions/createSession.ts::createSession, src/queries/sql/sessions/updateSession.ts::relationalQuery, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData, src/queries/prisma/user.ts::deleteUser, scripts/seed/index.ts | src/lib/prisma.ts, src/queries/sql/attribution/getAttribution.ts, src/queries/sql/events/getWebsiteEvents.ts, src/queries/sql/getRealtimeActivity.ts, src/queries/sql/getValues.ts, src/queries/sql/replays/getReplayDistinctIds.ts, src/queries/sql/replays/getSessionReplays.ts, src/queries/sql/revenue/getRevenueMetrics.ts, src/queries/sql/revenue/getRevenueSessions.ts, src/queries/sql/sessions/getWebsiteSession.ts, src/queries/sql/sessions/getWebsiteSessions.ts, src/queries/sql/sessions/getWebsiteSessionStats.ts, src/queries/sql/sessions/tryClaimAnonymousSession.ts, src/queries/prisma/session.ts::deleteSession |
| website_event (PostgreSQL or ClickHouse) | postgres table, or ClickHouse table where CLICKHOUSE_URL is set | prisma/schema.prisma:133, db/clickhouse/schema.sql:2 | entità | src/queries/sql/events/saveEvent.ts::relationalQuery, src/queries/sql/events/saveEvent.ts::clickhouseQuery, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData, src/queries/prisma/user.ts::deleteUser, scripts/seed/index.ts | src/lib/clickhouse.ts, src/lib/prisma.ts, src/queries/sql/attribution/getAttribution.ts, src/queries/sql/breakdown/getBreakdown.ts, src/queries/sql/events/getEventData.ts, src/queries/sql/events/getEventDataArraySeries.ts, src/queries/sql/events/getEventDataById.ts, src/queries/sql/events/getEventDataDateSeries.ts, src/queries/sql/events/getEventDataEvents.ts, src/queries/sql/events/getEventDataFields.ts, src/queries/sql/events/getEventDataNumericSeries.ts, src/queries/sql/events/getEventDataNumericStats.ts, src/queries/sql/events/getEventDataPivot.ts, src/queries/sql/events/getEventDataProperties.ts, src/queries/sql/events/getEventDataPropertySeries.ts, src/queries/sql/events/getEventDataStats.ts, src/queries/sql/events/getEventDataValues.ts, src/queries/sql/events/getEventExpandedMetrics.ts, src/queries/sql/events/getEventMetrics.ts, src/queries/sql/events/getEventStats.ts, src/queries/sql/events/getEventUsage.ts, src/queries/sql/events/getWebsiteEvents.ts, src/queries/sql/events/getWebsiteEventStats.ts, src/queries/sql/funnels/getFunnel.ts, src/queries/sql/getActiveVisitors.ts, src/queries/sql/getChannelExpandedMetrics.ts, src/queries/sql/getChannelMetrics.ts, src/queries/sql/getRealtimeActivity.ts, src/queries/sql/getValues.ts, src/queries/sql/getWebsiteDateRange.ts, src/queries/sql/getWebsiteListCharts.ts, src/queries/sql/getWebsiteStats.ts, src/queries/sql/getWeeklyTraffic.ts, src/queries/sql/goals/getGoal.ts, src/queries/sql/heatmap/getHeatmap.ts, src/queries/sql/journeys/getJourney.ts, src/queries/sql/pageviews/getPageviewExpandedMetrics.ts, src/queries/sql/pageviews/getPageviewMetrics.ts, src/queries/sql/pageviews/getPageviewStats.ts, src/queries/sql/performance/getPerformanceChart.ts, src/queries/sql/performance/getPerformanceMetrics.ts, src/queries/sql/performance/getPerformanceStats.ts, src/queries/sql/replays/getReplayDistinctIds.ts, src/queries/sql/replays/getSessionReplays.ts, src/queries/sql/retention/getRetention.ts, src/queries/sql/revenue/getRevenueChart.ts, src/queries/sql/revenue/getRevenueMetrics.ts, src/queries/sql/revenue/getRevenueSessions.ts, src/queries/sql/revenue/getRevenueStats.ts, src/queries/sql/sessions/getSessionActivity.ts, src/queries/sql/sessions/getSessionDataActivityStats.ts, src/queries/sql/sessions/getSessionDataArraySeries.ts, src/queries/sql/sessions/getSessionDataDateSeries.ts, src/queries/sql/sessions/getSessionDataNumericSeries.ts, src/queries/sql/sessions/getSessionDataNumericStats.ts, src/queries/sql/sessions/getSessionDataPivot.ts, src/queries/sql/sessions/getSessionDataProperties.ts, src/queries/sql/sessions/getSessionDataPropertySeries.ts, src/queries/sql/sessions/getSessionDataValues.ts, src/queries/sql/sessions/getSessionExpandedMetrics.ts, src/queries/sql/sessions/getSessionMetrics.ts, src/queries/sql/sessions/getSessionStats.ts, src/queries/sql/sessions/getWebsiteSession.ts, src/queries/sql/sessions/getWebsiteSessions.ts, src/queries/sql/sessions/getWebsiteSessionStats.ts, src/queries/sql/utm/getUTM.ts |
| event_data (PostgreSQL or ClickHouse) | postgres table, or ClickHouse table where CLICKHOUSE_URL is set | prisma/schema.prisma:186, db/clickhouse/schema.sql:57 | entità | src/queries/sql/events/saveEventData.ts::relationalQuery, src/queries/sql/events/saveEventData.ts::clickhouseQuery, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData, src/queries/prisma/user.ts::deleteUser, scripts/seed/index.ts | src/lib/clickhouse.ts, src/lib/prisma.ts, src/queries/prisma/website.ts, src/queries/sql/events/getEventData.ts, src/queries/sql/events/getEventDataArraySeries.ts, src/queries/sql/events/getEventDataById.ts, src/queries/sql/events/getEventDataDateSeries.ts, src/queries/sql/events/getEventDataEvents.ts, src/queries/sql/events/getEventDataFields.ts, src/queries/sql/events/getEventDataNumericSeries.ts, src/queries/sql/events/getEventDataNumericStats.ts, src/queries/sql/events/getEventDataPivot.ts, src/queries/sql/events/getEventDataProperties.ts, src/queries/sql/events/getEventDataPropertySeries.ts, src/queries/sql/events/getEventDataStats.ts, src/queries/sql/events/getEventDataUsage.ts, src/queries/sql/events/getEventDataValues.ts, src/queries/sql/events/getWebsiteEvents.ts, src/queries/sql/funnels/getFunnel.ts, src/queries/sql/sessions/getSessionActivity.ts |
| session_data (PostgreSQL or ClickHouse) | postgres table, or ClickHouse table where CLICKHOUSE_URL is set | prisma/schema.prisma:208, db/clickhouse/schema.sql:76 | entità | src/queries/sql/sessions/saveSessionData.ts::relationalQuery, src/queries/sql/sessions/saveSessionData.ts::clickhouseQuery, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData, src/queries/prisma/user.ts::deleteUser, scripts/seed/index.ts | src/lib/clickhouse.ts, src/lib/prisma.ts, src/queries/sql/sessions/getSessionData.ts, src/queries/sql/sessions/getSessionDataActivityStats.ts, src/queries/sql/sessions/getSessionDataArraySeries.ts, src/queries/sql/sessions/getSessionDataDateSeries.ts, src/queries/sql/sessions/getSessionDataNumericSeries.ts, src/queries/sql/sessions/getSessionDataNumericStats.ts, src/queries/sql/sessions/getSessionDataPivot.ts, src/queries/sql/sessions/getSessionDataProperties.ts, src/queries/sql/sessions/getSessionDataPropertySeries.ts, src/queries/sql/sessions/getSessionDataValues.ts |
| session_link (PostgreSQL or ClickHouse) | postgres table, or ClickHouse table where CLICKHOUSE_URL is set | prisma/schema.prisma:87, db/clickhouse/schema.sql:410 | entità | src/queries/sql/sessions/saveSessionLink.ts::relationalQuery, src/queries/sql/sessions/saveSessionLink.ts::clickhouseQuery, src/queries/sql/sessions/tryClaimAnonymousSession.ts::relationalQuery, src/queries/sql/sessions/tryClaimAnonymousSession.ts::clickhouseQuery, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData | src/queries/sql/replays/getReplayDistinctIds.ts, src/queries/sql/sessions/getLinkedDistinctIds.ts, src/queries/sql/sessions/getLinkedSessionIds.ts, src/queries/sql/sessions/tryClaimAnonymousSession.ts |
| revenue (PostgreSQL) and website_revenue (ClickHouse) | postgres table, or ClickHouse table where CLICKHOUSE_URL is set | prisma/schema.prisma:320, db/clickhouse/schema.sql:276 | entità | src/queries/sql/events/saveRevenue.ts::relationalQuery, src/queries/sql/events/saveRevenue.ts::clickhouseQuery, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData, scripts/seed/index.ts | src/queries/sql/revenue/getRevenueChart.ts, src/queries/sql/revenue/getRevenueMetrics.ts, src/queries/sql/revenue/getRevenueSessions.ts, src/queries/sql/revenue/getRevenueStats.ts |
| session_replay (PostgreSQL or ClickHouse) | postgres table, or ClickHouse table where CLICKHOUSE_URL is set | prisma/schema.prisma:415, db/clickhouse/schema.sql:292 | entità | src/queries/sql/replays/saveRecording.ts::relationalQuery, src/queries/sql/replays/saveRecording.ts::clickhouseQuery, src/queries/prisma/sessionReplay.ts::createReplayChunk, src/queries/prisma/sessionReplay.ts::deleteReplaysByWebsite, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData | src/queries/sql/errors/query.ts, src/queries/sql/replays/getReplayChunks.ts, src/queries/sql/replays/getReplayDistinctIds.ts, src/queries/sql/replays/getSessionReplays.ts, src/queries/prisma/sessionReplay.ts::getReplayChunks, src/queries/prisma/session.ts::deleteSession |
| postgresql/session_replay_saved | postgres table | prisma/schema.prisma:439 | entità | src/queries/prisma/sessionReplay.ts::createReplaySaved, src/queries/prisma/sessionReplay.ts::updateReplaySaved, src/queries/prisma/sessionReplay.ts::deleteReplaySaved, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData | src/queries/prisma/sessionReplay.ts::getReplaySaved, src/queries/prisma/sessionReplay.ts::getSavedReplays |
| heatmap_event (PostgreSQL or ClickHouse) | postgres table, or ClickHouse table where CLICKHOUSE_URL is set | prisma/schema.prisma:456, db/clickhouse/schema.sql:385 | entità | src/queries/sql/heatmap/saveHeatmapEvents.ts::relationalQuery, src/queries/sql/heatmap/saveHeatmapEvents.ts::clickhouseQuery, src/queries/prisma/session.ts::deleteSession, src/queries/prisma/website.ts::deleteWebsiteDependentData | src/queries/sql/heatmap/getHeatmap.ts |
| postgresql/error_issue | postgres table, also with ClickHouse | prisma/schema.prisma:536 | entità | src/queries/sql/errors/store.ts::saveError, src/app/api/websites/[websiteId]/errors/[issueId]/route.ts::PATCH, src/queries/prisma/website.ts::deleteWebsiteDependentData | src/queries/sql/errors/query.ts, src/lib/errors/access.ts |
| error_event (PostgreSQL or ClickHouse) | postgres table, or ClickHouse table where CLICKHOUSE_URL is set | prisma/schema.prisma:551, db/clickhouse/schema.sql:422 | entità | src/queries/sql/errors/store.ts::saveError, src/queries/prisma/website.ts::deleteWebsiteDependentData | src/queries/sql/errors/query.ts, src/queries/sql/errors/store.ts::saveError |
| postgresql/error_rate_limit | postgres table | prisma/schema.prisma:578 | entità | src/queries/sql/errors/store.ts::consumeErrorQuota, src/queries/prisma/website.ts::deleteWebsiteDependentData | src/queries/sql/errors/store.ts::consumeErrorQuota |
| postgresql/report | postgres table | prisma/schema.prisma:268 | entità | src/queries/prisma/report.ts::createReport, src/queries/prisma/report.ts::updateReport, src/queries/prisma/report.ts::deleteReport, src/queries/prisma/website.ts::deleteWebsite, src/queries/prisma/user.ts::deleteUser, scripts/seed/index.ts | src/queries/prisma/report.ts::getReport, src/queries/prisma/report.ts::getReports |
| postgresql/segment | postgres table | prisma/schema.prisma:305 | entità | src/queries/prisma/segment.ts::createSegment, src/queries/prisma/segment.ts::updateSegment, src/queries/prisma/segment.ts::deleteSegment, src/queries/prisma/website.ts::deleteWebsite, scripts/seed/index.ts | src/queries/prisma/segment.ts::getSegments, src/queries/prisma/segment.ts::getWebsiteSegment, src/queries/prisma/segment.ts::getWebsiteSegments |
| postgresql/annotation | postgres table | prisma/schema.prisma:289 | entità | src/queries/prisma/annotation.ts::createAnnotation, src/queries/prisma/annotation.ts::updateAnnotation, src/queries/prisma/annotation.ts::deleteAnnotation, src/queries/prisma/website.ts::deleteWebsite | src/queries/prisma/annotation.ts::getAnnotation, src/queries/prisma/annotation.ts::getWebsiteAnnotation, src/queries/prisma/annotation.ts::getWebsiteAnnotations |
| postgresql/link | postgres table | prisma/schema.prisma:340 | entità | src/queries/prisma/link.ts::createLink, src/queries/prisma/link.ts::updateLink, src/queries/prisma/link.ts::deleteLink, src/queries/prisma/user.ts::deleteUser, src/queries/prisma/team.ts::deleteTeam | src/queries/prisma/link.ts::findLink, src/queries/prisma/link.ts::getLinks, src/queries/prisma/user.ts::deleteUser, src/queries/prisma/team.ts::deleteTeam |
| postgresql/pixel | postgres table | prisma/schema.prisma:361 | entità | src/queries/prisma/pixel.ts::createPixel, src/queries/prisma/pixel.ts::updatePixel, src/queries/prisma/pixel.ts::deletePixel, src/queries/prisma/user.ts::deleteUser, src/queries/prisma/team.ts::deleteTeam | src/queries/prisma/pixel.ts::findPixel, src/queries/prisma/pixel.ts::getPixels, src/queries/prisma/user.ts::deleteUser, src/queries/prisma/team.ts::deleteTeam |
| postgresql/board | postgres table | prisma/schema.prisma:381 | entità | src/queries/prisma/board.ts::createBoard, src/queries/prisma/board.ts::updateBoard, src/queries/prisma/board.ts::deleteBoard, src/queries/prisma/website.ts::transferWebsite, src/queries/prisma/user.ts::deleteUser, src/queries/prisma/team.ts::deleteTeam | src/queries/prisma/board.ts::findBoard, src/queries/prisma/board.ts::getBoards, src/queries/prisma/user.ts::deleteUser, src/queries/prisma/team.ts::deleteTeam |
| postgresql/share | postgres table | prisma/schema.prisma:401 | entità | src/queries/prisma/share.ts::createShare, src/queries/prisma/share.ts::updateShare, src/queries/prisma/share.ts::deleteShare, src/queries/prisma/share.ts::deleteSharesByEntityId, src/queries/prisma/website.ts::deleteWebsite, src/queries/prisma/user.ts::deleteUser | src/queries/prisma/share.ts::findShare, src/queries/prisma/share.ts::getShareByEntityId, src/queries/prisma/share.ts::getSharesByEntityId, src/queries/prisma/website.ts::attachShareIdToWebsite, src/queries/prisma/website.ts::attachShareIdToWebsites |
| clickhouse/website_event_stats_hourly | ClickHouse table filled by a materialized view of website_event | db/clickhouse/schema.sql:113, db/clickhouse/schema.sql:164 | entità | db/clickhouse/schema.sql:164 | src/lib/clickhouse.ts, src/queries/sql/events/getEventStats.ts, src/queries/sql/events/getWebsiteEventStats.ts, src/queries/sql/getWebsiteDateRange.ts, src/queries/sql/getWebsiteListCharts.ts, src/queries/sql/getWebsiteStats.ts, src/queries/sql/getWeeklyTraffic.ts, src/queries/sql/pageviews/getPageviewMetrics.ts, src/queries/sql/pageviews/getPageviewStats.ts, src/queries/sql/sessions/getSessionMetrics.ts, src/queries/sql/sessions/getSessionStats.ts, src/queries/sql/sessions/getWebsiteSession.ts, src/queries/sql/sessions/getWebsiteSessions.ts, src/queries/sql/sessions/getWebsiteSessionStats.ts |
| clickhouse/event_data_pivot | ClickHouse table filled by a materialized view | db/clickhouse/schema.sql:311 | entità | db/clickhouse/schema.sql:328 | src/queries/sql/events/getEventDataPivot.ts:127, src/queries/sql/events/getWebsiteEvents.ts:206 |
| clickhouse/session_data_pivot | ClickHouse table filled by a materialized view | db/clickhouse/schema.sql:349 | entità | db/clickhouse/schema.sql:365 |  |
| redis/auth:{key} | redis key, with a lifetime | src/lib/auth.ts:178 | entità | src/lib/auth.ts::saveAuth, src/app/api/auth/logout/route.ts::POST, src/app/api/me/password/route.ts::POST | src/lib/auth.ts::checkAuth |
| redis/website:{id} | redis key, one day | src/lib/load.ts:10 | entità | src/lib/load.ts::fetchWebsite, src/queries/prisma/website.ts::updateWebsite, src/queries/prisma/website.ts::transferWebsite, src/queries/prisma/website.ts::resetWebsite, src/queries/prisma/website.ts::deleteWebsite | src/lib/load.ts::fetchWebsite |
| redis/session:{id} | redis key, one day | src/lib/load.ts:27 | entità | src/lib/load.ts::fetchSession | src/lib/load.ts::fetchSession |
| redis/link:{slug} | redis key, one day | src/app/(collect)/q/[slug]/route.ts:18 | entità | src/app/(collect)/q/[slug]/route.ts::GET, src/queries/prisma/link.ts, src/queries/prisma/team.ts::deleteTeam, src/queries/prisma/user.ts::deleteUser | src/app/(collect)/q/[slug]/route.ts::GET |
| redis/pixel:{slug} | redis key, one day | src/app/(collect)/p/[slug]/route.ts:19 | entità | src/app/(collect)/p/[slug]/route.ts::GET, src/queries/prisma/pixel.ts, src/queries/prisma/team.ts::deleteTeam, src/queries/prisma/user.ts::deleteUser | src/app/(collect)/p/[slug]/route.ts::GET |
| redis/account:{userId} | redis key written outside the checkout | src/lib/load.ts:43 | entità |  | src/lib/load.ts::fetchAccount |
| redis/team:{teamId} | redis key, ninety days | src/lib/load.ts:49 | entità | src/app/api/teams/route.ts::POST | src/lib/load.ts::fetchTeam |
| redis/user:block:{accountId} | redis key written outside the checkout | src/lib/load.ts:126 | entità |  | src/lib/load.ts::getCollectionBlockReason |
| redis/white-label:{accountId} | redis key written outside the checkout | src/app/api/share/[slug]/route.ts:42 | entità |  | src/app/api/share/[slug]/route.ts::getWhiteLabel |
| kafka/event | kafka topic | src/queries/sql/events/saveEvent.ts:270 | coda | src/queries/sql/events/saveEvent.ts::clickhouseQuery |  |
| kafka/event_data | kafka topic | src/queries/sql/events/saveEventData.ts:76 | coda | src/queries/sql/events/saveEventData.ts::clickhouseQuery |  |
| kafka/session_data | kafka topic | src/queries/sql/sessions/saveSessionData.ts:146 | coda | src/queries/sql/sessions/saveSessionData.ts::clickhouseQuery |  |
| kafka/session_link | kafka topic | src/queries/sql/sessions/saveSessionLink.ts:75, src/queries/sql/sessions/tryClaimAnonymousSession.ts:161 | coda | src/queries/sql/sessions/saveSessionLink.ts::clickhouseQuery, src/queries/sql/sessions/tryClaimAnonymousSession.ts::clickhouseQuery |  |
| kafka/session_replay | kafka topic | src/queries/sql/replays/saveRecording.ts:79 | coda | src/queries/sql/replays/saveRecording.ts::clickhouseQuery |  |
| kafka/heatmap_event | kafka topic | src/queries/sql/heatmap/saveHeatmapEvents.ts:106 | coda | src/queries/sql/heatmap/saveHeatmapEvents.ts::clickhouseQuery |  |
| localStorage/umami.auth | browser local storage | src/lib/constants.ts:2 | entità | src/lib/client.ts::setClientAuthToken, src/lib/client.ts::removeClientAuthToken | src/lib/client.ts::getClientAuthToken |
| localStorage/umami.version-check | browser local storage | src/lib/constants.ts:11 | entità | src/app/(main)/UpdateNotice.tsx::updateCheck | src/store/version.ts::checkVersion |
| localStorage/umami.last-team | browser local storage | src/lib/constants.ts:10 | entità | src/app/(main)/App.tsx:39 | src/app/page.tsx:12 |
| sessionStorage/umami.partial-token | browser session storage | src/app/login/LoginForm.tsx:28 | entità | src/app/login/LoginForm.tsx:28, src/app/login/two-factor/LoginTwoFactorPage.tsx:40 | src/app/login/two-factor/LoginTwoFactorPage.tsx:35 |
| filesystem/geo/GeoLite2-City.mmdb | file the build downloads | src/lib/detect.ts:117 | filesystem | scripts/build-geo.js:95 | src/lib/detect.ts::getLocation |
| filesystem/public/script.js | built file, rewritten at the container's start | rollup.tracker.config.js:9 | filesystem | rollup.tracker.config.js:9, scripts/update-tracker.js:13 | scripts/update-tracker.js:11 |
| filesystem/public/openapi.json | generated file | scripts/generate-openapi.ts:8 | filesystem | scripts/generate-openapi.ts:12 | scripts/generate-api-client.ts:280, scripts/check-openapi.ts:18, tests/api/global-setup.ts:53 |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| build-time values Next.js writes into the code, taken from the variables of the same meaning | next.config.ts:214 | basePath, apiUrl, cloudMode, cloudUrl, currentVersion, defaultCurrency, defaultLocale, selfTrack, selfRecord | src/lib/api-url.ts:38, src/app/(main)/App.tsx:54, src/store/app.ts:19 |  |
| values of the environment read at request time and given to the pages | src/lib/config.ts:19 | runtime configuration of the client | src/app/layout.tsx:32 |  |
| framework configuration | next.config.ts:226 | output | Dockerfile:98 | standalone, except on Vercel |
| framework configuration | next.config.ts:147 | redirects |  | six redirects of /settings, /admin and /teams paths |
| framework configuration | next.config.ts:65, src/lib/csp.ts:12 | CORS and security headers | docker/proxy.ts:29 |  |
| literal table of the routes the embedded MCP server may call | src/lib/mcp/dispatch.ts:18 | MCP_DISPATCH_ROUTES | src/lib/mcp/dispatch.ts:241 |  |
| literal list of the paths an API key may not reach | src/lib/api-key.ts:11 | API_KEY_BLOCKED_PATHS | src/lib/api-key.ts:57 |  |
| literal list of the location headers of content networks | src/lib/detect.ts:12 | PROVIDER_HEADERS | src/lib/detect.ts:96 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | in_daodan | targets | note | interactive | surface | port | port_in | configured_in | whole_system | ports | from_docs | shell | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | umami |  |  | . | pnpm, test | ci | dichiarato | .github/workflows/ci.yml:37 | pnpm test | Runs the unit tests in continuous integration. | vitest | unit | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/ci.yml:31"}, {"root": ".", "argv": ["pnpm", "openapi:generate"], "declared_in": ".github/workflows/ci.yml:33"}, {"root": ".", "argv": ["pnpm", "build:packages"], "declared_in": ".github/workflows/ci.yml:36"}]` | `{"env": [{"name": "APP_SECRET", "at": ".github/workflows/ci.yml:9"}, {"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:10"}], "tools": [{"name": "pnpm 12.3.4", "at": ".github/workflows/ci.yml:24"}, {"name": "node 22", "at": ".github/workflows/ci.yml:29"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | umami |  |  | . | pnpm, test:packages | ci | dichiarato | .github/workflows/ci.yml:38 | test:packages | Runs the unit tests of the two packages in continuous integration. | vitest | unit | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/ci.yml:31"}, {"root": ".", "argv": ["pnpm", "build:packages"], "declared_in": ".github/workflows/ci.yml:36"}]` |  | not measured | @umami/api-client, @umami/mcp |  |  |  |  |  |  |  |  |  |  |  |
| tests | umami |  |  | . | vitest, run | project | dichiarato | package.json:57 | vitest run | Runs the unit tests of src and the coverage matcher's test. | vitest | unit | `[{"root": ".", "argv": ["pnpm", "generate:db:client"], "declared_in": "package.json:56"}]` |  | not measured |  | The script pretest generates the Prisma client first, and prisma.config.ts reads DATABASE_URL. |  |  |  |  |  |  |  |  |  |  |
| tests | umami |  |  | . | vitest | project | dichiarato | package.json:58 | test:watch | Runs the unit tests and watches the files. | vitest | unit |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |
| tests | umami |  |  | . | pnpm, --filter, ./packages/**, -r, test | project | dichiarato | package.json:54 | test:packages | Runs the unit tests of the two packages from the root. | vitest | unit |  |  | not measured | @umami/api-client, @umami/mcp |  |  |  |  |  |  |  |  |  |  |  |
| tests | umami | Web app |  | . | playwright, test | project | dichiarato | package.json:59 | test:e2e | Drives the web app in Chromium, starting the development server where none answers. | playwright | ui |  | `{"services": [{"name": "PostgreSQL", "at": "prisma/schema.prisma:8"}], "commands": [{"name": "pnpm dev", "at": "playwright.config.ts:25"}], "env": [{"name": "UMAMI_USER", "at": "tests/e2e/helpers.ts:13"}, {"name": "UMAMI_PASSWORD", "at": "tests/e2e/helpers.ts:14"}]}` | not measured |  |  |  | web | 3000 | playwright.config.ts:4 | playwright.config.ts:8 |  |  |  |  |  |
| tests | umami | Web app |  | . | playwright, test, --ui | project | dichiarato | package.json:60 | playwright test --ui | Opens the runner's own window for the browser tests. | playwright | ui |  |  | not measured |  |  | yes | web | 3000 | playwright.config.ts:4 |  |  |  |  |  |  |
| tests | umami | Web app |  | . | tsx, scripts/test-api.ts, --e2e | project | dichiarato | package.json:61 | test:e2e:docker | Builds and starts a disposable stack and drives its web app. | playwright | ui |  | `{"tools": [{"name": "docker compose", "at": "scripts/test-api.ts:320"}], "files": [{"name": "docker-compose.test.yml", "at": "scripts/test-api.ts:24"}]}` | not measured |  |  |  | web | 3200 | scripts/test-api.ts:31 |  |  |  |  |  |  |
| tests | umami | Web app |  | . | tsx, scripts/test-api.ts, --e2e, --clickhouse | project | dichiarato | package.json:62 | --e2e --clickhouse | The same browser tests with the analytics in ClickHouse. | playwright | ui |  | `{"tools": [{"name": "docker compose", "at": "scripts/test-api.ts:320"}]}` | not measured |  |  |  | web | 3200 | scripts/test-api.ts:31 |  |  |  |  |  |  |
| tests | umami |  |  | . | tsx, scripts/test-api.ts | project | dichiarato | package.json:63 | "test:api" | Builds and starts a disposable stack and runs the API tests with the endpoint coverage check. | playwright | integration |  | `{"tools": [{"name": "docker compose", "at": "scripts/test-api.ts:320"}], "files": [{"name": "docker-compose.test.yml", "at": "scripts/test-api.ts:24"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | umami |  |  | . | tsx, scripts/test-api.ts, --clickhouse | project | dichiarato | package.json:64 | test:api:clickhouse | The API tests with the analytics in ClickHouse. | playwright | integration |  | `{"tools": [{"name": "docker compose", "at": "scripts/test-api.ts:320"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | umami |  |  | . | playwright, test, -c, playwright.api.config.ts | project | dichiarato | package.json:65 | test:api:run | Runs the API tests against a server that already runs on port 3100 or at PLAYWRIGHT_BASE_URL. | playwright | integration |  | `{"commands": [{"name": "pnpm test:api:up", "at": "package.json:66"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | umami |  |  | . | tsx, scripts/test-api.ts, --coverage-report | project | dichiarato | package.json:68 | --coverage-report | The API tests, printing the endpoint coverage without failing on it. | playwright | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @umami/api-client |  |  | packages/api-client | vitest, run | project | dichiarato | packages/api-client/package.json:23 | vitest run | Runs the unit tests of the client. | vitest | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @umami/mcp |  |  | packages/mcp | vitest, run | project | dichiarato | packages/mcp/package.json:30 | vitest run | Runs the unit tests of the MCP server. | vitest | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | umami | Web app |  | . | dotenv, run, -q, --, next, dev, --turbo | project | dichiarato | package.json:17 | next dev --turbo | Starts the development server of the whole app. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "prisma/schema.prisma:8"}], "env": [{"name": "DATABASE_URL", "at": "src/lib/prisma.ts:869"}, {"name": "APP_SECRET", "at": "src/lib/app-secret.ts:2"}], "commands": [{"name": "pnpm build:db", "at": "package.json:37"}, {"name": "pnpm db:migrate", "at": "package.json:41"}, {"name": "pnpm build:packages", "at": "package.json:53"}]}` | not measured |  |  |  | web | 3000 | playwright.config.ts:4 |  |  |  |  |  |  |
| starts | umami | Share pages |  | . | dotenv, run, -q, --, next, dev, --turbo | project | dichiarato | package.json:17 | next dev --turbo | The same server gives the share pages, at /share and a slug. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "prisma/schema.prisma:8"}], "env": [{"name": "DATABASE_URL", "at": "src/lib/prisma.ts:869"}, {"name": "APP_SECRET", "at": "src/lib/app-secret.ts:2"}]}` | not measured |  |  |  | web | 3000 | playwright.config.ts:4 |  |  |  |  |  |  |
| starts | umami | Web app |  | . | next, start | project | dichiarato | package.json:19 | next start | Starts the built app. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "prisma/schema.prisma:8"}], "env": [{"name": "DATABASE_URL", "at": "src/lib/prisma.ts:869"}, {"name": "APP_SECRET", "at": "src/lib/app-secret.ts:2"}], "commands": [{"name": "pnpm build", "at": "package.json:18"}]}` | not measured |  |  |  | web | 3000 | README.md:70 |  |  |  |  |  |  |
| starts | umami | Share pages |  | . | next, start | project | dichiarato | package.json:19 | next start | The built app gives the share pages too. |  |  |  | `{"commands": [{"name": "pnpm build", "at": "package.json:18"}]}` | not measured |  |  |  | web | 3000 | README.md:70 |  |  |  |  |  |  |
| starts | umami | Web app |  | . | node, scripts/start-env.js | project | dichiarato | package.json:23 | start-env.js | Starts the built app with the host and port of the environment file. |  |  |  | `{"commands": [{"name": "pnpm build", "at": "package.json:18"}], "env": [{"name": "DATABASE_URL", "at": "src/lib/prisma.ts:869"}, {"name": "APP_SECRET", "at": "src/lib/app-secret.ts:2"}]}` | not measured |  |  |  | web | 3000 | scripts/start-env.js:5 |  |  |  |  |  |  |
| starts | umami | Web app |  | . | npm-run-all, check:db, update:tracker, start:server | project | dichiarato | package.json:21 | start:docker | Checks and migrates the database, updates the tracker and starts the stand-alone server. |  |  |  |  | not measured |  |  |  | web | 3000 | Dockerfile:106 |  |  |  |  |  |  |
| starts | umami | Web app |  | . | pnpm, run, start:docker | project | dichiarato | package.json:22 | start-docker | An alias of start:docker. |  |  |  |  | not measured |  |  |  | web | 3000 | Dockerfile:106 |  |  |  |  |  |  |
| starts | umami | Web app |  | . | node, server.js | project | dichiarato | package.json:24 | node server.js | Starts the stand-alone server of the build output. |  |  |  |  | not measured |  | server.js is not in the repository; the container build copies it from .next/standalone. |  | web | 3000 | Dockerfile:106 |  |  |  |  |  |  |
| starts | umami | Web app |  | . | sh, scripts/start-docker.sh | project | dichiarato | Dockerfile:108 | scripts/start-docker.sh | The container's command. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "docker-compose.yml:24"}], "env": [{"name": "DATABASE_URL", "at": "scripts/check-db.js:16"}, {"name": "APP_SECRET", "at": "src/lib/app-secret.ts:2"}]}` | not measured |  |  |  | web | 3000 | Dockerfile:106 |  |  |  |  |  |  |
| starts | umami | Web app | scripts/start-docker.sh | . | node, server.js | project | dichiarato | scripts/start-docker.sh:21 | exec node server.js | The server itself, which replaces the shell of the container. |  |  |  |  | not measured |  |  |  | web | 3000 | Dockerfile:106 |  |  |  |  |  |  |
| starts |  |  |  | . | docker, compose, up, -d | project | dichiarato | README.md:89 | docker compose up -d | Starts the released image with PostgreSQL. |  |  |  | `{"tools": [{"name": "docker compose", "at": "README.md:89"}], "env": [{"name": "APP_SECRET", "at": "docker-compose.yml:10"}]}` | not measured |  | The placeholder of APP_SECRET is refused by the server at start, so it must be replaced. |  |  |  |  | docker-compose.yml:3 | yes | `[{"service": "umami", "port": 3000, "port_in": "docker-compose.yml:6"}]` | yes |  |  |
| starts |  |  |  | podman | podman-compose, up, -d | project | dichiarato | podman/README.md:8 | podman-compose up -d | Starts the released image with PostgreSQL under Podman. |  |  |  | `{"files": [{"name": ".env made from env.sample", "at": "podman/README.md:6"}]}` | not measured |  |  |  |  |  |  | podman/podman-compose.yml:3 | yes | `[{"service": "umami", "port": 3000, "port_in": "podman/podman-compose.yml:8"}]` | yes |  |  |
| starts |  |  |  | podman | /usr/bin/podman-compose, -f, podman-compose.yml, up, -d | project | dichiarato | podman/umami.service:9 | up -d | The same stack started by a system service. |  |  |  |  | not measured |  |  |  |  |  |  |  | yes | `[{"service": "umami", "port": 3000, "port_in": "podman/podman-compose.yml:8"}]` |  |  |  |
| starts |  |  |  | . | tsx, scripts/test-api.ts, --up-only | project | dichiarato | package.json:66 | --up-only | Builds the image and starts the disposable test stack, and leaves it running. |  |  |  | `{"tools": [{"name": "docker compose", "at": "scripts/test-api.ts:320"}]}` | not measured |  |  |  |  |  |  |  | yes | `[{"service": "umami", "port": 3100, "port_in": "docker-compose.test.yml:24"}]` |  |  |  |
| starts | @umami/mcp |  |  | packages/mcp | node, dist/cli.js | project | dichiarato | packages/mcp/package.json:32 | node dist/cli.js | Starts the MCP server on standard input; it listens on no port. |  |  |  | `{"commands": [{"name": "pnpm build", "at": "packages/mcp/package.json:28"}], "env": [{"name": "UMAMI_URL", "at": "packages/mcp/src/stdio.ts:28"}, {"name": "UMAMI_API_TOKEN", "at": "packages/mcp/src/stdio.ts:29"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @umami/mcp |  |  | . | npx, -y, @umami/mcp | project | dichiarato | packages/mcp/README.md:82 | @umami/mcp | Starts the published MCP server from an assistant's configuration. |  |  |  | `{"env": [{"name": "UMAMI_URL", "at": "packages/mcp/README.md:84"}, {"name": "UMAMI_API_TOKEN", "at": "packages/mcp/README.md:85"}]}` | not measured |  |  |  |  |  |  | packages/mcp/package.json:11 |  |  | yes |  |  |
| builds | umami |  |  | . | pnpm, build | ci | dichiarato | .github/workflows/ci.yml:39 | pnpm build | Builds everything in continuous integration. |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/ci.yml:31"}]` | `{"env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:10"}, {"name": "SKIP_DB_CHECK", "at": ".github/workflows/ci.yml:11"}, {"name": "APP_SECRET", "at": ".github/workflows/ci.yml:9"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | pnpm, build:packages | ci | dichiarato | .github/workflows/ci.yml:36 | build:packages | Builds the two packages in continuous integration. |  |  |  |  | not measured | @umami/api-client, @umami/mcp |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | npm-run-all, check:env, build:db, check:db, build:tracker, build:recorder, build:geo, build:openapi, build:packages, build:app | project | dichiarato | package.json:18 | check:env build:db check:db | The whole build; it also migrates the database. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "scripts/check-db.js:47"}], "env": [{"name": "DATABASE_URL", "at": "scripts/check-env.js:22"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | npm-run-all, build:db, build:tracker, build:recorder, build:geo, build:openapi, build:packages, build:app | project | dichiarato | package.json:20 | build:docker | The build inside the container image, with no database. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | pnpm, build:docker | project | dichiarato | Dockerfile:45 | pnpm build:docker | The same, as a step of the image. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | next, build, --turbo | project | dichiarato | package.json:25 | next build --turbo | Builds the Next.js app. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | node, scripts/bump-components.js, &&, tsup | project | dichiarato | package.json:27 | bump-components.js && tsup | Raises the version of the component package and bundles it. |  |  |  |  | not measured |  | The first word asks the npm registry for the published version. |  |  |  |  |  |  |  |  | yes |  |
| builds | umami |  |  | . | npm-run-all, check:tracker, build:tracker:script, build:tracker:types | project | dichiarato | package.json:28 | build:tracker:script build:tracker:types | Checks and builds the tracker and its types. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | rollup, -c, rollup.tracker.config.js | project | dichiarato | package.json:29 | rollup.tracker.config.js | Bundles the tracker into public/script.js. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | tsc, -p, tsconfig.tracker.types.json, &&, biome, format, --write, src/tracker/index.d.ts, src/tracker/errors.d.ts, src/tracker/error-utils.d.ts | project | dichiarato | package.json:30 | tsconfig.tracker.types.json | Writes the type declarations of the tracker. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |
| builds | umami |  |  | . | rollup, -c, rollup.recorder.config.js | project | dichiarato | package.json:32 | rollup.recorder.config.js | Bundles the recorder into public/recorder.js. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | umami |  |  | . | pnpm, --filter, ./packages/**, -r, build | project | dichiarato | package.json:53 | build:packages | Builds the two packages from the root. |  |  |  |  | not measured | @umami/api-client, @umami/mcp |  |  |  |  |  |  |  |  |  |  |  |
| builds | @umami/api-client |  |  | packages/api-client | tsup | project | dichiarato | packages/api-client/package.json:22 | tsup | Bundles the client. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @umami/mcp |  |  | packages/mcp | tsup | project | dichiarato | packages/mcp/package.json:28 | tsup | Bundles the MCP server and its program. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @umami/mcp |  |  | packages/mcp | pnpm, --filter, @umami/api-client, build, &&, pnpm, run, build | project | dichiarato | packages/mcp/package.json:29 | prepack | Builds the client and the server before packing. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |
| prepares | umami |  |  | . | pnpm, install | ci | dichiarato | .github/workflows/ci.yml:31 | pnpm install | Installs the workspace's dependencies. |  |  |  |  | not measured | umami, @umami/api-client, @umami/mcp |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | pnpm, install, --frozen-lockfile | project | dichiarato | Dockerfile:22 | pnpm install --frozen-lockfile | Installs the dependencies of the image exactly as locked. |  |  |  |  | not measured | umami, @umami/api-client, @umami/mcp |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | npx, --yes, pnpm@12.3.4, install, --frozen-lockfile | project | dichiarato | vercel.json:3 | installCommand | Installs the dependencies on Vercel. |  |  |  |  | not measured | umami, @umami/api-client, @umami/mcp |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | pnpm, openapi:generate | ci | dichiarato | .github/workflows/ci.yml:33 | openapi:generate | Generates the OpenAPI document in continuous integration. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | prisma, generate | project | dichiarato | package.json:39 | prisma generate | Generates the Prisma client into src/generated/prisma. |  |  |  | `{"env": [{"name": "DATABASE_URL", "at": "prisma.config.ts:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | node, scripts/build-prisma-client.js | project | dichiarato | package.json:33 | build-prisma-client.js | Bundles the Prisma client for the scripts. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | npm-run-all, generate:db:client, build:prisma:client | project | dichiarato | package.json:37 | generate:db:client build:prisma:client | Generates and bundles the Prisma client. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | pnpm, generate:db:client | project | dichiarato | package.json:56 | pretest | Generates the Prisma client before the unit tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | prisma, db, pull | project | dichiarato | package.json:38 | prisma db pull | Rewrites the schema from a database. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | prisma, migrate, deploy | project | dichiarato | package.json:41 | prisma migrate deploy | Applies the migrations; the first one creates the administrator. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "prisma/schema.prisma:8"}], "env": [{"name": "DATABASE_URL", "at": "prisma.config.ts:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | node, scripts/check-env.js | project | dichiarato | package.json:43 | check-env.js | Refuses a build without the needed variables. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | node, scripts/check-db.js | project | dichiarato | package.json:42 | check-db.js | Checks the connection and the version and applies the migrations. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "scripts/check-db.js:47"}], "env": [{"name": "DATABASE_URL", "at": "scripts/check-db.js:16"}], "commands": [{"name": "pnpm build:db", "at": "scripts/check-db.js:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  | scripts/check-db.js | . | prisma, migrate, deploy | project | dichiarato | scripts/check-db.js:76 | prisma migrate deploy | The migration inside the database check. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  | scripts/start-docker.sh | . | node, scripts/check-db.js | project | dichiarato | scripts/start-docker.sh:14 | node scripts/check-db.js | The database check at the container's start. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | node, scripts/update-tracker.js | project | dichiarato | package.json:40 | update-tracker.js | Writes the custom collection endpoint into the built tracker. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  | scripts/start-docker.sh | . | node, scripts/update-tracker.js | project | dichiarato | scripts/start-docker.sh:15 | node scripts/update-tracker.js | The same at the container's start. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | node, scripts/build-geo.js | project | dichiarato | package.json:35 | build-geo.js | Downloads the geolocation database into geo/. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | tsx, scripts/generate-openapi.ts | project | dichiarato | package.json:47 | generate-openapi.ts | Writes public/openapi.json from the routes' contracts. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | tsx, scripts/generate-openapi-contracts.ts | project | dichiarato | package.json:48 | generate-openapi-contracts.ts | Writes the generated contracts beside the routes. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | tsx, scripts/generate-api-client.ts | project | dichiarato | package.json:51 | generate-api-client.ts | Writes the generated part of the API client from the OpenAPI document. |  |  |  |  | not measured | @umami/api-client |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | npm-run-all, openapi:generate, generate:api:client | project | dichiarato | package.json:50 | openapi:generate generate:api:client | Generates the document and the client. |  |  |  |  | not measured | @umami/api-client |  |  |  |  |  |  |  |  |  |  | package.json:36 |
| prepares | umami |  |  | . | svgr, ./src/assets, --out-dir, src/components/svg, --typescript | project | dichiarato | package.json:26 | svgr ./src/assets | Generates the icon components from the SVG files. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | npm-run-all, download:countries, download:languages | project | dichiarato | package.json:34 | download:countries download:languages | Downloads the country and language names. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | node, scripts/download-country-names.js | project | dichiarato | package.json:45 | download-country-names.js | Downloads the country names. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | node, scripts/download-language-names.js | project | dichiarato | package.json:46 | download-language-names.js | Downloads the language names. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | umami |  |  | . | tsx, scripts/seed-data.ts | project | dichiarato | package.json:69 | seed-data.ts | Fills the database with two demo websites; refused in production. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "scripts/seed/index.ts:273"}], "env": [{"name": "DATABASE_URL", "at": "scripts/seed/index.ts:273"}], "commands": [{"name": "pnpm db:migrate", "at": "package.json:41"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | env | rests_on | in_daodan | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | umami | . | next, dev, --turbo | proposal | proposto | Starts the development server with the Node.js inspector. | Nothing declares a debug command; the server is a Node.js program started by next dev and Node.js reads its inspector flag from NODE_OPTIONS. | `{"NODE_OPTIONS": "--inspect"}` | package.json:17 | not measured |  |
| debug | @umami/mcp | packages/mcp | node, --inspect, dist/cli.js | proposal | proposto | Starts the MCP server with the Node.js inspector. | Nothing declares a debug command; the start command is a Node.js program and the inspector flag is its documented convention. |  | packages/mcp/package.json:32, packages/mcp/package.json:28 | not measured | `[{"root": "packages/mcp", "argv": ["pnpm", "build"], "declared_in": "packages/mcp/package.json:28"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DATABASE_URL | The address of the PostgreSQL database, with its password. | yes | umami | starts, builds, prepares, tests | src/lib/prisma.ts:869 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:10", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:8", "how": "literal"}, {"where": "compose", "at": "docker-compose.test.yml:34", "how": "literal"}, {"where": "compose", "at": "podman/podman-compose.yml:10", "how": "reference"}, {"where": "template", "at": "podman/env.sample:5", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:40", "how": "literal"}, {"where": "docs", "at": "README.md:46", "how": "literal"}]` |  |
| DIRECT_DATABASE_URL | The address the migrations use, where it differs from DATABASE_URL. | yes | umami | prepares | scripts/check-db.js:74 | no | scripts/check-db.js:74 |  | migrations past a connection pool |
| DATABASE_REPLICA_URL | The address of a read replica. | yes | umami | starts | src/lib/prisma.ts:882 | no |  |  | read replica |
| DATABASE_TYPE | Where set, the build does not ask for DATABASE_URL. | no | umami | builds | scripts/check-env.js:21 | no |  | `[{"where": "ci", "at": ".github/workflows/cd-cloud.yml:26", "how": "literal"}, {"where": "compose", "at": "podman/podman-compose.yml:11", "how": "reference"}, {"where": "template", "at": "podman/env.sample:8", "how": "literal"}]` |  |
| APP_SECRET | The secret that signs the tokens; the server refuses to start without it or with the placeholder. | yes | umami | starts | src/lib/app-secret.ts:2 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:9", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:10", "how": "literal"}, {"where": "compose", "at": "docker-compose.test.yml:35", "how": "literal"}, {"where": "compose", "at": "podman/podman-compose.yml:12", "how": "reference"}, {"where": "template", "at": "podman/env.sample:11", "how": "literal"}, {"where": "deployment", "at": "app.json:9", "how": "secret"}, {"where": "docs", "at": "README.md:47", "how": "literal"}]` |  |
| TWO_FACTOR_ENCRYPTION_KEY | The key that encrypts the second factors, 64 hexadecimal characters. | yes | umami | starts | src/lib/two-factor/crypto.ts:12 | no |  | `[{"where": "compose", "at": "docker-compose.yml:12", "how": "literal"}, {"where": "compose", "at": "docker-compose.test.yml:36", "how": "literal"}]` | two-factor authentication |
| CLICKHOUSE_URL | The address of ClickHouse, with its password; required by the build where CLOUD_URL is set. | yes | umami | starts | src/lib/clickhouse.ts:41 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:103", "how": "literal"}]` | analytics in ClickHouse |
| REDIS_URL | The address of Redis; required by the build where CLOUD_URL is set. | yes | umami | starts | src/lib/redis.ts:109 | no |  |  | cache and stored sessions |
| KAFKA_URL | The address of Kafka, with user and password. | yes | umami | starts | src/lib/kafka.ts:41 | no |  |  | queue of the collected data |
| KAFKA_BROKER | The brokers, separated by commas. | no | umami | starts | src/lib/kafka.ts:42 | no |  |  | queue of the collected data |
| KAFKA_SASL_MECHANISM | How the server authenticates to Kafka. | no | umami | starts | src/lib/kafka.ts:44 | no | src/lib/kafka.ts:44 |  |  |
| KAFKA_SSL_ALLOW_UNAUTHORIZED | Accepts an unverified certificate of Kafka. | no | umami | starts | src/lib/kafka.ts:50 | no |  |  |  |
| KAFKA_MAX_MESSAGE_BYTES | The largest message and batch. | no | umami | starts | src/lib/kafka.ts:21 | no | src/lib/kafka.ts:11 |  |  |
| API_URL | Where the web app finds the API, a path or an address. | no | umami | starts, builds | next.config.ts:14 | no | next.config.ts:14 | `[{"where": "template", "at": "podman/env.sample:16", "how": "empty"}]` |  |
| BASE_PATH | The path the app is served under. | no | umami | starts, builds | next.config.ts:15 | no | next.config.ts:15 | `[{"where": "dockerfile", "at": "Dockerfile:38", "how": "reference"}]` |  |
| CLOUD_MODE | Turns the hosted service's behaviour on and the local sign-in off. | no | umami | starts, builds | next.config.ts:16 | no | next.config.ts:16 |  | hosted cloud behaviour |
| CLOUD_URL | The address of the hosted account app. | no | umami | starts, builds | next.config.ts:17 | no | next.config.ts:17 |  | hosted cloud behaviour |
| COLLECT_API_ENDPOINT | A custom path of the collection endpoint. | no | umami | starts, builds | rollup.tracker.config.js:16 | no | rollup.tracker.config.js:16 |  |  |
| COLLECT_API_HOST | A fixed host the built tracker and recorder send to. | no | umami | builds | rollup.tracker.config.js:15 | no | rollup.tracker.config.js:15 |  |  |
| CORS_MAX_AGE | How long a browser keeps the answer to a preflight. | no | umami | starts, builds | next.config.ts:19 | no | next.config.ts:80 |  |  |
| DEFAULT_CURRENCY | The currency of the revenue report. | no | umami | builds | next.config.ts:20 | no | next.config.ts:20 |  |  |
| DEFAULT_LOCALE | The language of the interface. | no | umami | builds | next.config.ts:21 | no | next.config.ts:21 |  |  |
| FORCE_SSL | Adds the strict transport header. | no | umami | builds | next.config.ts:22 | no | next.config.ts:22 |  |  |
| TRACKER_SCRIPT_NAME | Other names of the tracker script. | no | umami | starts, builds | next.config.ts:23 | no | next.config.ts:23 |  |  |
| TRACKER_SCRIPT_URL | An address the tracker script is taken from. | no | umami | starts, builds | next.config.ts:24 | no | next.config.ts:24 |  |  |
| UMAMI_SELF_TRACK | The website the app tracks itself as. | no | umami | builds | next.config.ts:25 | no | next.config.ts:25 |  | self-tracking |
| UMAMI_SELF_RECORD | The website the app records itself as. | no | umami | builds | next.config.ts:26 | no | next.config.ts:26 |  | self-recording |
| ALLOWED_FRAME_URLS | Who may show the app in a frame. | no | umami | starts, builds | src/lib/csp.ts:15 | no | src/lib/csp.ts:15 |  |  |
| CLIENT_IP_HEADER | The header that holds the visitor's address. | no | umami | starts | src/lib/ip.ts:180 | no |  |  |  |
| TRUSTED_PROXIES | The proxies whose headers are believed. | no | umami | starts | src/lib/ip.ts:73 | no |  |  |  |
| DISABLE_BOT_CHECK | Collects what bots send too; the API tests need it. | no | umami | starts, tests | src/app/api/send/route.ts:97 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:38", "how": "literal"}]` |  |
| DISABLE_LOGIN | Turns the login page off. | no | umami | starts | docker/proxy.ts:78 | no |  |  |  |
| DISABLE_TELEMETRY | Turns the telemetry off. | no | umami | starts, builds | scripts/postbuild.js:5 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:39", "how": "literal"}]` |  |
| DISABLE_UI | Serves empty pages. | no | umami | starts | src/app/layout.tsx:21 | no |  |  |  |
| DISABLE_UPDATES | Turns the update notice off. | no | umami | starts | src/lib/config.ts:29 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:40", "how": "literal"}]` |  |
| ENABLE_CLIENT_SALT | Mixes the tracker's salt into the session. | no | umami | starts | src/lib/collection-session.ts:109 | no |  |  |  |
| ENABLE_TEST_CONSOLE | Shows the test console. | no | umami | starts | src/app/(main)/console/[websiteId]/page.tsx:5 | no |  |  | test console |
| ERRORS_PER_MINUTE | How many errors a website may send in a minute. | no | umami | starts | src/queries/sql/errors/store.ts:8 | no | src/queries/sql/errors/store.ts:8 |  |  |
| FAVICON_URL | Another service of domain icons. | no | umami | starts | src/lib/config.ts:22 | no | src/lib/constants.ts:25 |  |  |
| FEATURE_FLAGS | The feature flags that are on. | no | umami | starts | src/lib/flags.ts:8 | no | src/lib/flags.ts:8 |  |  |
| FLAGS_SECRET | The secret of the flags discovery; the Flags SDK reads it and the project names it in comments only. | yes | umami | starts | src/app/.well-known/vercel/flags/route.ts:4 | no |  |  | flags explorer |
| GEOLITE_DB_PATH | Where the geolocation database is. | no | umami | starts | src/lib/detect.ts:117 | no | src/lib/detect.ts:117 |  |  |
| IGNORE_IP | The addresses whose visits are refused. | no | umami | starts | src/lib/detect.ts:151 | no |  |  |  |
| LINKS_URL | The address shown for tracked links. | no | umami | starts | src/lib/config.ts:23 | no |  |  |  |
| PIXELS_URL | The address shown for pixels. | no | umami | starts | src/lib/config.ts:24 | no |  |  |  |
| PRIVATE_MODE | Turns the calls to the vendor off. | no | umami | starts | src/lib/config.ts:25 | no |  |  |  |
| LOG_QUERY | Writes the queries to the log. | no | umami | starts | src/lib/prisma.ts:734 | no |  |  |  |
| MCP_ENABLED | Opens the MCP endpoint. | no | umami | starts, tests | src/app/mcp/route.ts:44 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:41", "how": "literal"}, {"where": "docs", "at": "packages/mcp/README.md:73", "how": "literal"}]` | MCP endpoint |
| REMOVE_TRAILING_SLASH | Stores paths without the last slash. | no | umami | starts | src/app/api/send/route.ts:170 | no |  |  |  |
| SALT_ROTATION | How often the session salt changes. | no | umami | starts | src/lib/collection-session.ts:106 | no |  |  |  |
| SKIP_LOCATION_HEADERS | Ignores the location headers of a content network. | no | umami | starts | src/lib/detect.ts:95 | no |  |  |  |
| USE_UUIDV7 | Uses ordered identifiers. | no | umami | starts | src/lib/crypto.ts:66 | no |  |  |  |
| PORT | The port the server listens on, and the one the browser tests open. | no | umami | starts, tests | scripts/start-env.js:5 | no | scripts/start-env.js:5 | `[{"where": "dockerfile", "at": "Dockerfile:106", "how": "literal"}]` |  |
| HOSTNAME | The address the server listens on. | no | umami | starts | scripts/start-env.js:6 | no | scripts/start-env.js:6 | `[{"where": "dockerfile", "at": "Dockerfile:105", "how": "literal"}, {"where": "script", "at": "scripts/start-docker.sh:20", "how": "literal"}]` |  |
| NODE_ENV | Development or production; Next.js sets it. | no | umami | starts, builds, prepares | next.config.ts:11 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:55", "how": "literal"}]` |  |
| NEXT_PHASE | Set by Next.js; tells a build from a start. | no | umami | builds | src/instrumentation.ts:6 | no |  |  |  |
| NEXT_TELEMETRY_DISABLED | Turns Next.js' own telemetry off. | no |  | builds, starts | Dockerfile:39 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:39", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:56", "how": "literal"}]` |  |
| NODE_OPTIONS | Options of Node.js in the container. | no |  | starts | Dockerfile:57 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:57", "how": "reference"}]` |  |
| VERCEL | Set by Vercel; changes the output and skips the geolocation download. | no | umami | builds, prepares | next.config.ts:12 | no |  |  |  |
| NETLIFY | Set by Netlify; refuses the demo data. | no | umami | prepares | scripts/seed-data.ts:99 | no |  |  |  |
| RAILWAY_ENVIRONMENT | Set by Railway; refuses the demo data. | no | umami | prepares | scripts/seed-data.ts:99 | no |  |  |  |
| SKIP_BUILD_GEO | Skips the geolocation download. | no | umami | builds, prepares | scripts/build-geo.js:9 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:22", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:43", "how": "reference"}]` |  |
| BUILD_GEO | Downloads the geolocation database on Vercel too. | no | umami | builds, prepares | scripts/build-geo.js:14 | no |  |  |  |
| GEO_DATABASE_URL | Another address of the geolocation database. | no | umami | builds, prepares | scripts/build-geo.js:22 | no | scripts/build-geo.js:31 |  |  |
| MAXMIND_LICENSE_KEY | The licence key of MaxMind; without it a redistributed copy is taken. | yes | umami | builds, prepares | scripts/build-geo.js:29 | no | scripts/build-geo.js:31 |  |  |
| SKIP_DB_CHECK | Skips the database check of the build. | no | umami | builds, prepares | scripts/check-db.js:11 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:11", "how": "literal"}]` |  |
| SKIP_DB_MIGRATION | Checks the database without migrating it. | no | umami | prepares | scripts/check-db.js:73 | no |  |  |  |
| OPENAPI_REQUIRE_EXPLICIT | Makes the contract check refuse inferred operations. | no | umami | tests | scripts/check-openapi.ts:11 | no |  |  |  |
| CI | Changes retries, workers and reports of the tests. | no | umami | tests | playwright.config.ts:10 | no |  |  |  |
| PLAYWRIGHT_BASE_URL | The server under test. | no | umami | tests | playwright.config.ts:5 | no | playwright.config.ts:5 | `[{"where": "script", "at": "scripts/test-api.ts:365", "how": "reference"}]` |  |
| PLAYWRIGHT_SKIP_WEB_SERVER | Keeps the browser tests from starting a server. | no | umami | tests | playwright.config.ts:22 | no |  | `[{"where": "script", "at": "scripts/test-api.ts:365", "how": "literal"}]` |  |
| PLAYWRIGHT_WEB_SERVER_COMMAND | The command that starts the server under test. | no | umami | tests | playwright.config.ts:25 | no | playwright.config.ts:25 |  |  |
| UMAMI_USER | The user of the browser tests. | no | umami | tests | tests/e2e/helpers.ts:13 | no | tests/e2e/helpers.ts:13 |  |  |
| UMAMI_PASSWORD | The password of the browser tests, which must not be the seeded one. | yes | umami | tests | tests/e2e/helpers.ts:14 | no | tests/e2e/helpers.ts:14 |  |  |
| UMAMI_USER_ID | The id of that user. | no | umami | tests | tests/e2e/helpers.ts:15 | no | tests/e2e/helpers.ts:15 |  |  |
| UMAMI_TEST_PORT | The port of the test stack. | no | umami | tests | scripts/test-api.ts:31 | no | scripts/test-api.ts:31 | `[{"where": "compose", "at": "docker-compose.test.yml:24", "how": "literal"}]` |  |
| UMAMI_TEST_IMAGE | The image of the test stack. | no |  | tests | docker-compose.test.yml:18 | no | docker-compose.test.yml:18 |  |  |
| COMPOSE_PROJECT_NAME | The name of the test stack. | no | umami | tests | scripts/test-api.ts:30 | no | scripts/test-api.ts:30 |  |  |
| UMAMI_TEST_DB | Which database the server under test stores the analytics in. | no | umami | tests | tests/api/seed/setup.ts:198 | no |  | `[{"where": "script", "at": "scripts/test-api.ts:374", "how": "reference"}]` |  |
| API_COVERAGE | Reports or enforces the endpoint coverage. | no | umami | tests | tests/api/coverage/reporter.ts:20 | no |  | `[{"where": "script", "at": "scripts/test-api.ts:375", "how": "literal"}]` |  |
| API_SKIP_SEED | Reuses the data of the last run. | no | umami | tests | tests/api/global-setup.ts:99 | no |  |  |  |
| API_ALLOW_DESTRUCTIVE | Allows the API tests on a server that is not local. | no | umami | tests | tests/api/paths.ts:40 | no |  |  |  |
| POSTGRES_DB | The database of the PostgreSQL container. | no |  | starts, tests | docker-compose.yml:26 | no |  | `[{"where": "compose", "at": "docker-compose.yml:26", "how": "literal"}, {"where": "compose", "at": "docker-compose.test.yml:47", "how": "literal"}, {"where": "template", "at": "podman/env.sample:19", "how": "literal"}]` |  |
| POSTGRES_USER | The user of the PostgreSQL container. | no |  | starts, tests | docker-compose.yml:27 | no |  | `[{"where": "compose", "at": "docker-compose.yml:27", "how": "literal"}, {"where": "compose", "at": "docker-compose.test.yml:48", "how": "literal"}, {"where": "template", "at": "podman/env.sample:20", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | The password of the PostgreSQL container. | yes |  | starts, tests | docker-compose.yml:28 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:28", "how": "literal"}, {"where": "compose", "at": "docker-compose.test.yml:49", "how": "literal"}, {"where": "compose", "at": "podman/podman-compose.yml:30", "how": "reference"}, {"where": "template", "at": "podman/env.sample:21", "how": "literal"}]` |  |
| CLICKHOUSE_DB | The database of the ClickHouse container. | no |  | tests | docker-compose.test.yml:73 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:73", "how": "literal"}]` |  |
| CLICKHOUSE_USER | The user of the ClickHouse container. | no |  | tests | docker-compose.test.yml:74 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:74", "how": "literal"}]` |  |
| CLICKHOUSE_PASSWORD | The password of the ClickHouse container. | yes |  | tests | docker-compose.test.yml:75 | no |  | `[{"where": "compose", "at": "docker-compose.test.yml:75", "how": "literal"}]` |  |
| UMAMI_URL | The self-hosted server the MCP server asks. | no | @umami/mcp | starts | packages/mcp/src/stdio.ts:28 | no | packages/api-client/src/http.ts:5 | `[{"where": "docs", "at": "packages/mcp/README.md:84", "how": "literal"}]` |  |
| UMAMI_API_URL | The full address of the API, in place of UMAMI_URL. | no | @umami/mcp | starts | packages/mcp/src/stdio.ts:27 | no | packages/api-client/src/http.ts:5 | `[{"where": "docs", "at": "packages/mcp/README.md:95", "how": "literal"}]` |  |
| UMAMI_API_TOKEN | The API key or sign-in token of a self-hosted server; either it or UMAMI_API_KEY is needed. | yes | @umami/mcp | starts | packages/mcp/src/stdio.ts:29 | yes |  | `[{"where": "docs", "at": "packages/mcp/README.md:85", "how": "literal"}]` |  |
| UMAMI_API_KEY | The API key of the hosted service. | yes | @umami/mcp | starts | packages/mcp/src/stdio.ts:30 | no |  | `[{"where": "docs", "at": "packages/mcp/README.md:99", "how": "literal"}]` |  |
| DOCKER_USERNAME | The account of Docker Hub. | yes |  | release | .github/workflows/cd.yml:48 | yes |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:48", "how": "secret"}, {"where": "ci", "at": ".github/workflows/cd-cloud.yml:28", "how": "secret"}]` |  |
| DOCKER_PASSWORD | The password of Docker Hub. | yes |  | release | .github/workflows/cd.yml:49 | yes |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:49", "how": "secret"}, {"where": "ci", "at": ".github/workflows/cd-cloud.yml:29", "how": "secret"}]` |  |
| GITHUB_TOKEN | The token the workflow pushes images with. | yes |  | release | .github/workflows/cd.yml:41 | yes |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:41", "how": "secret"}, {"where": "ci", "at": ".github/workflows/stale-issues.yml:24", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| umami | Web app | form | useUpdateQuery('/auth/login') | The administrator the first migration creates; the app asks to change the default password before anything else. | src/app/login/LoginForm.tsx:22 | src/app/api/auth/login/route.ts:27 | `{"from": "seed", "env": [], "at": "prisma/migrations/01_init/migration.sql:199", "user": "admin", "documented_in": "README.md:62"}` | starts of umami, Sign-in, Website overview, User creation |  |
| umami | Web app | form | useUpdateQuery('/auth/login') | The browser tests replace the seeded administrator's password and sign in with it. | src/app/login/LoginForm.tsx:22 | src/app/api/auth/login/route.ts:27 | `{"from": "fixture", "env": ["UMAMI_USER", "UMAMI_PASSWORD"], "at": "tests/e2e/admin.setup.ts:7", "user": "admin"}` | ui tests of umami, Browser test run |  |
| umami | Two-factor authentication | form | token, backupCode | A user who enrolled gives a one-time or backup code after the password. | src/app/login/two-factor/LoginTwoFactorPage.tsx:65 | src/app/api/2fa/verify/route.ts:59 | `{"from": "registration", "env": [], "at": "src/app/api/2fa/setup/confirm/route.ts:15"}` | Second factor of the sign-in |  |
| umami |  | token | export async function POST | The API tests sign in with the seeded administrator and the users they create, and send the session token. | src/app/api/auth/login/route.ts:16 | src/lib/auth.ts:82 | `{"from": "fixture", "env": [], "at": "tests/api/seed/setup.ts:22"}` | integration tests of umami, API test run |  |
| umami |  | api key | isApiKeyEnabled() && isApiKey(token) | A program sends an API key a user created; off in cloud mode. | src/lib/auth.ts:78 | src/lib/auth.ts:44 | `{"from": "registration", "env": [], "at": "src/app/api/me/api-keys/route.ts:39"}` | API request with a key |  |
| umami | MCP endpoint | api key | isApiKey(token) | An assistant sends an API key as a bearer token. | src/lib/mcp/auth.ts:22 | src/lib/mcp/auth.ts:26 | `{"from": "registration", "env": [], "at": "src/app/api/me/api-keys/route.ts:39"}` | Question from an assistant over HTTP |  |
| @umami/mcp | MCP server | api key | UMAMI_API_TOKEN | The stand-alone MCP server sends the key or token of its environment to a self-hosted server. | packages/mcp/src/stdio.ts:29 | src/lib/auth.ts:78 | `{"from": "registration", "env": ["UMAMI_API_TOKEN"], "at": "src/app/api/me/api-keys/route.ts:39"}` | starts of @umami/mcp, Question from a local assistant |  |
|  | MCP server | api key | UMAMI_API_KEY | The stand-alone MCP server sends the key of a hosted account. | packages/mcp/src/stdio.ts:30 |  | `{"from": "external", "env": ["UMAMI_API_KEY"], "at": "packages/mcp/README.md:99"}` | Question from a local assistant | Umami Cloud |
| umami | Shared report | token | SHARE_TOKEN_TYPE | A share link gives its viewer a token; no account is asked. | src/app/api/share/[slug]/route.ts:167 | src/lib/auth.ts:207 | `{"from": "none", "env": [], "at": "src/app/api/share/[slug]/route.ts:122"}` | Shared report view |  |
| umami | Single sign-on | token | setClientAuthToken(token) | A page keeps the token of its address; the token comes from an authenticated call that needs Redis. | src/app/sso/SSOPage.tsx:26 | src/lib/auth.ts:107 | `{"from": "none", "env": [], "at": "src/app/api/auth/sso/route.ts:20"}` | Single sign-on entry |  |
|  | Web app | external provider | cloudUrl | In cloud mode a refused session goes to the hosted login. | src/app/(main)/App.tsx:64 |  | `{"from": "external", "env": [], "at": "src/app/(main)/App.tsx:64"}` | Session check | Umami Cloud |
| umami |  | token | createFlagsDiscoveryEndpoint | The flags explorer authenticates with the secret of the Flags SDK. | src/app/.well-known/vercel/flags/route.ts:6 | src/app/.well-known/vercel/flags/route.ts:6 | `{"from": "none", "env": ["FLAGS_SECRET"], "at": "src/app/.well-known/vercel/flags/route.ts:4"}` | Feature flag discovery |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Who reads the Kafka topics. | The server only produces messages (src/lib/kafka.ts) and db/clickhouse/schema.sql declares no Kafka engine, so the consumer is outside the checkout. |
| Who writes the cloud account keys of Redis (account, user:block, white-label). | The code only reads them; the team key is the only one it writes (src/app/api/teams/route.ts:79). The writer is the hosted cloud service, outside the checkout. |
| Who calls POST /api/auth/sso and sends the browser to /sso. | No caller exists in the checkout; the cloud service is the likely one and no line says so. |
| The Google Ads and Search Console connections themselves. | The screens call the cloud service's /api/integrations routes; no line of the checkout talks to Google. |
| No node for Cloudflare, CloudFront and EdgeOne. | The server only reads the location headers a content network in front of it may set (src/lib/detect.ts:12-47); no configuration binds it to one. |
| public/images, the remaining icons and data files of public, and src/assets/svg copies are owned by no flow. | Static and vendored data: 323 images, 161 locale files (Translations) and the generated SVG components. |
| src/generated/prisma, generated/prisma, public/script.js, public/recorder.js, public/openapi.json and geo/ have no members. | Build outputs that the repository ignores; the map cites what writes and reads them. |
| src/app/(main)/links/.__pr_check.tsx is a tracked copy of the link form that nothing imports. | Probably left by a check; it is inside the members of Links and takes part in no flow. |
| Which copy of the API client the stand-alone MCP server runs. | The lockfile resolves @umami/api-client 0.81.0 of packages/mcp from the registry (pnpm-lock.yaml:347) while the app uses the workspace copy; the node API client stands for both. |
| LICENSE, README.md, CONTRIBUTING.md, soc2.md, biome.json, tsconfig.json, .eloqnt (translation lint) and src/test are owned by no leaf node. | Documentation, tooling and unit test helpers. |
| A fourth package.json, package.components.json, is not listed in packages. | It is the manifest written for the published components bundle, not a unit the workspace sees by that name. |
| Whether the rewrites of next.config.ts act together with docker/proxy.ts on the same address. | Both hold the custom endpoint and script names; next.config.ts is read when the image is built, the proxy at run time. |
| No outgoing e-mail or other communication. | No mail, message or push client is in the dependencies or in the code; the area comunicazioni is absent. |

### Of the graph

| what | class |
| --- | --- |
| The routes and pages are files: no line writes a path, so every entry carries the method's name as its literal. | file_based_routing |
| Every page reaches the API through useApi, which adds /api or API_URL and the base path, and through useUpdateQuery (POST) and useDeleteQuery (DELETE): the joined caller is the line that writes the path. | wrapper_call |
| Two callers whose path holds a property are not joined: src/app/(main)/boards/[boardId]/BoardComponentSelect.tsx:178 (GET /websites/{id}/{type}s) and src/components/input/SavedDefinitionEditButton.tsx:48 (DELETE /websites/{id}/{type}s/{id}); goals and funnels are the routes of that shape. | dynamic_path |
| src/app/(main)/teams/[teamId]/TeamWebsiteRemoveButton.tsx:7 calls DELETE /api/teams/[teamId]/websites/[websiteId], which no route of the project serves. | unmatched_call |
| /api/integrations/google-ads/query and /api/integrations/google-search-console/query start with /api and are routes of Umami Cloud: joined to a route of the project they are false. | forbidden_link |
| Routes without a caller in the checkout: POST /api/auth/sso, POST /api/batch, GET /api/me, GET /api/me/teams, POST /api/share, GET /api/teams, GET /api/teams/[teamId]/users/[userId], GET /api/websites/[websiteId]/annotations/[annotationId], /event-data, /event-data/events, OPTIONS of /api/record and of the recorder configuration (browser preflights), the 16 routes of /compat, /mcp and /.well-known/vercel/flags. They are the public API. | no_caller |
| The 176 operations of packages/api-client/src/generated/operations.ts are generated from the routes; only the ones the MCP tools call are joined. | generated_client |
| The callers of the tests (25 API specs, 9 browser specs and the unit tests) are not enumerated beyond the health check. | not_enumerated |
| Links between pages (96 lines with an href or a router call) and buttons that only change the view are not enumerated as actions; the 62 actions are those that write to the API or export from it. | not_enumerated |
| MCP_DISPATCH_ROUTES (40 entries) maps paths to dynamic imports of the same route files: it is the table behind the embedded server and repeats the joined routes of the MCP tools. | dynamic_import |
| @umami/mcp declares @umami/api-client ^0.81.0 and the lockfile resolves it from the registry, not from the workspace (pnpm-lock.yaml:347): no module edge is drawn between them, although the two are the same package by name and the embedded server passes the workspace copy. | version_split |
| One SQL file or function often serves PostgreSQL and ClickHouse with two texts; the stores of the collected data are one entry for both and their readers are files, not functions. | note |
| No query of the checkout names session_data_pivot of ClickHouse: the session pivot reads session_data. | unread_store |
| No reader of the Kafka topics is in the checkout. | outside_repository |
| src/generated/prisma, the client every query uses, is generated and not in the repository. | generated |
| src/app/(main)/links/.__pr_check.tsx is a tracked copy of the link form that nothing imports: its two joined callers never run. | dead_code |
| 484 files of public/intl and public/images, 106 generated contracts beside the routes and the SVG components are data or generated and were not read. | data_and_generated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @umami/api-client | No debug command. | It is a library that is not started. | no_debug |
| umami | No browser test opens the share pages. | The eight specs of tests/e2e cover login, websites, users, teams, boards and a session dialog; shares are tested through the API only. | no_ui_tests |
| umami | lint, lint:i18n, format, check, check:tracker, check:messages, openapi:check, check:api:client, postbuild and test:api:down; the release workflows cd.yml and cd-cloud.yml; gitleaks. | They lint, check, format, report a build, stop a stack, release or scan. | other_kind |
| @umami/api-client | typecheck. | It checks types. | other_kind |
| @umami/mcp | typecheck. | It checks types. | other_kind |
| umami | docker-compose.yml:8 and :28 write a database address and password; :10 and :12 hold placeholders. | The deployable stack has a fixed database password. | secret_in_source |
| umami | docker-compose.test.yml:34, :35, :36, :49, :75, :91 and :103 write addresses, passwords, the application secret and the two-factor key of the test stack. | The stack is disposable and holds its own credentials. | secret_in_source |
| umami | .github/workflows/ci.yml:9 and :10 and Dockerfile:40 write a secret and dummy database addresses. | The build only needs the variables to be set. | secret_in_source |
| umami | prisma/migrations/01_init/migration.sql:199 writes the hash of the first administrator's password and README.md:62 the password; tests/e2e/helpers.ts:10 and :14 and tests/api/helpers/constants.ts:11 write passwords of the tests. | The first account and the tests' accounts have fixed passwords. | secret_in_source |
| umami | podman/env.sample:5, :11 and :21 write sample credentials. | It is a template to be edited. | secret_in_source |
| umami | The screens Searches and Ads, the billing and the cloud sign-in need an account of Umami Cloud. | They call the hosted service and show only in cloud mode. | external_account_required |
| umami | The runner blacksmith-4vcpu-ubuntu-2404, the third-party actions and the image a compose file pulls. | They live outside the checkout; docker-compose.yml and podman-compose.yml run a released image, not this source. | outside_repository |
| umami | server.js, src/generated/prisma, generated/prisma, public/script.js, public/recorder.js, public/openapi.json, geo/ and packages/*/dist. | Build outputs the repository ignores: a start from a fresh checkout needs the build first. | outside_repository |
| umami | The build arguments of the image (NODE_IMAGE_VERSION, PNPM_VERSION, PRISMA_VERSION), the variables of the gitleaks workflow and DEBUG of the debug library are not listed in environment. | The first are arguments and not variables, the second only serve a scan, and the third is read inside a dependency. | not_established |
| umami | Whether the development server needs geo/ or public/script.js. | The geolocation file is opened only for an address that is not local, and the script is asked only by a page that tracks. | not_established |
| umami | How the ClickHouse schema is brought up to date outside the test stack. | db/clickhouse/migrations holds SQL files that no command of the project runs. | not_established |
