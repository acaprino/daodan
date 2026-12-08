# Plausible (`plausible`)

Written by `python tests/references/case_pages.py` from the references in `examples/plausible/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/plausible/analytics |
| commit | 012522e4e6a4fe69b61a9d66c622be751aafd480 |
| licence | AGPL-3.0 |
| why | Phoenix and Ecto analytics app on PostgreSQL and ClickHouse with a React dashboard, a Rollup tracker and Playwright suites; services started by Makefile targets and read from runtime.exs |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 246 |
| flows | 131 |
| flow steps | 468 |
| modules | 6 |
| entry points | 570 |
| routes joined to callers | 115 |
| external calls | 53 |
| stores | 86 |
| declared commands | 95 |
| proposed commands | 2 |
| environment variables | 142 |
| of which secret | 38 |
| logins | 12 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | where | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Plausible | altro |  |  |  | Web analytics: a tracker script sends events, a server stores them, a dashboard and an API show the statistics, with accounts, teams and billing around them; built as Community Edition or Enterprise Edition. | . | `[{"at": "mix.exs:8", "has": "name: \"Plausible\""}]` |  |  |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that runs the dashboard, the pages of the web app and, on tracked websites, the tracker script. |  | `[{"at": "config/config.exs:23", "has": "--target=es2017"}]` | config/config.exs:23 |  |  |  |  |  |  |
| Container host | dispositivo | external |  |  | The machine that runs the container image with the Elixir release. |  | `[{"at": "Dockerfile:91", "has": "ENTRYPOINT [\"/entrypoint.sh\"]"}]` | Dockerfile:66 |  |  |  |  |  |  |
| Site visitor | attore | external |  |  | A person who visits a tracked website. |  | `[{"at": "tracker/src/track.js:163", "has": "sendRequest(config.endpoint"}]` | tracker/src/track.js:163 |  |  |  |  |  |  |
| Team member | attore | external |  |  | A person with an account, as owner, admin, editor, billing member or viewer of a team. |  | `[{"at": "lib/plausible/teams/membership.ex:16", "has": "team_memberships"}]` | lib/plausible/teams/membership.ex:16 |  |  |  |  |  |  |
| Guest | attore | external |  |  | A person invited to one site of a team. |  | `[{"at": "lib/plausible/teams/guest_membership.ex:12", "has": "guest_memberships"}]` | lib/plausible/teams/guest_membership.ex:12 |  |  |  |  |  |  |
| Shared link viewer | attore | external |  |  | A person without an account who opens a dashboard through a shared link. |  | `[{"at": "lib/plausible_web/controllers/stats_controller.ex:171", "has": "def shared_link"}]` | lib/plausible_web/controllers/stats_controller.ex:171 |  |  |  |  |  |  |
| Super admin | attore | external |  |  | A person of the support staff, named in ADMIN_USER_IDS. |  | `[{"at": "config/runtime.exs:95", "has": "ADMIN_USER_IDS"}]` | lib/plausible_web/plugs/super_admin_only_plug.ex |  |  |  |  |  |  |
| Maintainer | attore | external |  |  | A person who develops, releases or operates the project. |  | `[{"at": ".github/workflows/elixir.yml:4", "has": "push:"}]` | .github/workflows/elixir.yml:4 |  |  |  |  |  |  |
| API client | servizio o API | external |  |  | A customer's program that calls the Stats API or the Sites API. |  | `[{"at": "lib/plausible_web/plugs/authorize_public_api.ex:50", "has": "def call(conn, _opts)"}]` | lib/plausible_web/plugs/authorize_public_api.ex:50 | piattaforma di integrazione | program of a customer that reads statistics or manages sites | HTTP calls with an API key |  |  |  |
| Plugins API client | servizio o API | external |  |  | A plugin, such as one of a content management system, that configures a site. |  | `[{"at": "lib/plausible_web/plugs/authorize_plugins_api.ex:31", "has": "Tokens.find"}]` | lib/plausible_web/plugs/authorize_plugins_api.ex:13 | piattaforma di integrazione | plugin of another platform that configures a site | HTTP calls with basic authentication and a site token |  |  |  |
| MCP client | servizio o API | external |  |  | An assistant application that calls the tools of the MCP server. |  | `[{"at": "lib/plausible_web/controllers/mcp/mcp_controller.ex:73", "has": "def handle(conn"}]` | lib/plausible_web/controllers/mcp/mcp_controller.ex:73, lib/plausible/oauth/cimd.ex:19 | piattaforma di integrazione | assistant that queries statistics through tools | JSON-RPC calls with an OAuth access token; its client metadata document is fetched |  |  |  |
| Customer website | servizio o API | external |  |  | The website of a customer: it embeds the tracker script and proves the ownership of an SSO domain. |  | `[{"at": "extra/lib/plausible/auth/sso/domain/verification.ex:121", "has": "Req.request"}]` | extra/lib/plausible/auth/sso/domain/verification.ex:121 | piattaforma di integrazione | website whose traffic is measured and whose domain is verified | the tracker script embedded in its pages; pages fetched for verification |  |  |  |
| DNS resolver | servizio o API | external |  |  | The name servers asked for the addresses of a website and for the TXT record of an SSO domain. |  | `[{"at": "lib/plausible/dns_lookup.ex:27", "has": ":inet_res.lookup"}]` | lib/plausible/dns_lookup.ex:27, extra/lib/plausible/auth/sso/domain/verification.ex:98 | provider | resolution of domains and of verification records | DNS lookups |  |  |  |
| Postgres | database | external |  |  | The server that hosts the relational database. |  | `[{"at": "config/runtime.exs:519", "has": "DATABASE_URL"}]` | mix.exs:142, Makefile:45, config/runtime.exs:519 | provider | relational database server | SQL connection | postgresql |  |  |
| ClickHouse | database | external |  |  | The server that hosts the statistics. |  | `[{"at": "config/runtime.exs:120", "has": "CLICKHOUSE_DATABASE_URL"}]` | mix.exs:81, Makefile:33, config/runtime.exs:120 | provider | analytical database server | HTTP interface | clickhouse |  |  |
| AWS S3 | servizio o API | external |  |  | S3-compatible object storage, used where S3_DISABLED is false; the example endpoint is an S3-compatible service of another vendor. |  | `[{"at": "lib/plausible/s3.ex:81", "has": "export_upload_multipart"}]` | mix.exs:169, config/runtime.exs:1097, lib/plausible/s3.ex:81 | provider | object storage of CSV exports and imports | S3 API calls and presigned addresses | aws.s3 |  |  |
| MinIO | servizio o API | external |  |  | The S3-compatible server of a local run and of the tests. |  | `[{"at": "Makefile:60", "has": "plausible_minio"}]` | Makefile:60, lib/plausible/s3.ex:65 | provider | object storage for development and tests | container started by a Makefile target | minio |  |  |
| Browserless | servizio o API | external |  |  | The headless browser that runs the detector and verifier scripts on a website. |  | `[{"at": "config/runtime.exs:1064", "has": "BROWSERLESS_ENDPOINT"}]` | config/runtime.exs:1064, extra/lib/plausible/installation_support/checks/detection.ex:102 | provider | headless browser that visits the website of a customer | HTTP calls of its function API | browserless |  |  |
| Remote persistor | servizio o API | unseen |  |  | The service that can store events and sessions in place of, or beside, the embedded write buffers. |  | `[{"at": "config/runtime.exs:173", "has": "PERSISTOR_URL"}]` |  |  |  |  |  | Outside the repository, at PERSISTOR_URL (default http://localhost:8001/event). |  |
| SAML identity provider | servizio o API | external |  |  | The identity provider a team configures for single sign-on. |  | `[{"at": "extra/lib/plausible_web/sso/real_saml_adapter.ex:49", "has": "redirect(external: url)"}]` | extra/lib/plausible_web/sso/real_saml_adapter.ex:14, extra/lib/plausible/auth/sso/saml_config.ex:27 | provider | identity of the members of a team with single sign-on | SAML redirect and signed assertion |  |  |  |
| SimpleSAMLphp | servizio o API | external |  |  | The SAML identity provider a developer runs to try single sign-on. |  | `[{"at": "Makefile:84", "has": "simplesaml/saml2/idp"}]` | Makefile:71, extra/fixture/authsources.php | provider | identity provider of a local run | container started by a Makefile target | simplesamlphp |  |  |
| CoreDNS | servizio o API | external |  |  | The name server a developer runs to verify an SSO domain. |  | `[{"at": "Makefile:107", "has": "mock-dns"}]` | Makefile:107, extra/fixture/Corefile.template | provider | name server of a local run | container started by a Makefile target | coredns |  |  |
| SMTP server | servizio o API | external |  |  | The mail relay, or the mail servers of the recipients, that receive outgoing e-mail with the default adapter. |  | `[{"at": "config/runtime.exs:792", "has": "SMTP_HOST_ADDR"}]` | config/runtime.exs:783, config/runtime.exs:792 | provider | outgoing e-mail (default) | mail protocol |  |  |  |
| Postmark | servizio o API | external |  |  | Mail service chosen by MAILER_ADAPTER; it reports bounces and complaints, and its suppressions are lifted by API. |  | `[{"at": "lib/plausible/postmark.ex:13", "has": "api.postmarkapp.com"}]` | config/runtime.exs:270, lib/plausible/postmark.ex:13 | provider | outgoing e-mail and bounce notices | API calls and webhooks | postmark |  |  |
| Mailgun | servizio o API | external |  |  | Mail service chosen by MAILER_ADAPTER. |  | `[{"at": "config/runtime.exs:754", "has": "Bamboo.MailgunAdapter"}]` | config/runtime.exs:754 | provider | outgoing e-mail | API calls | mailgun |  |  |
| Mandrill | servizio o API | external |  |  | Mail service chosen by MAILER_ADAPTER. |  | `[{"at": "config/runtime.exs:765", "has": "Bamboo.MandrillAdapter"}]` | config/runtime.exs:765 | provider | outgoing e-mail | API calls | mandrill |  |  |
| Sendgrid | servizio o API | external |  |  | Mail service chosen by MAILER_ADAPTER. |  | `[{"at": "config/runtime.exs:771", "has": "Bamboo.SendGridAdapter"}]` | config/runtime.exs:771 | provider | outgoing e-mail | API calls | sendgrid |  |  |
| Sentry | servizio o API | external |  |  | Receives the errors of the server. |  | `[{"at": "lib/plausible/sentry/client.ex:12", "has": "def post(url"}]` | mix.exs:149, config/runtime.exs:609, lib/plausible/sentry/client.ex:12 | provider | error log | API calls | sentry |  |  |
| OpenTelemetry | servizio o API | external |  |  | The collector at OTLP_ENDPOINT that receives traces and, when enabled, runtime metrics. |  | `[{"at": "config/runtime.exs:1018", "has": ":opentelemetry_exporter"}]` | mix.exs:120, config/runtime.exs:1018 | provider | collector of traces and runtime metrics | OTLP export |  |  |  |
| Prometheus | servizio o API | external |  |  | The monitoring server that scrapes the metrics PromEx exposes when PROMEX_DISABLED is false. |  | `[{"at": "config/runtime.exs:1055", "has": "Plausible.PromEx"}]` | mix.exs:143, lib/plausible/prom_ex.ex:8 | provider | reader of the metrics endpoint | reads the metrics the server exposes | prometheus |  |  |
| Paddle | servizio o API | external |  |  | Sells and bills the subscriptions (Paddle Classic); its newer Billing API is used by a migration. |  | `[{"at": "lib/plausible/billing/paddle_classic/api.ex:259", "has": "vendors.paddle.com"}]` | config/runtime.exs:621, lib/plausible/billing/paddle_classic/api.ex:259 | provider | payment processor | checkout script, API calls and webhooks | paddle |  |  |
| Google OAuth | servizio o API | external |  |  | Grants access to Search Console and Google Analytics data. |  | `[{"at": "lib/plausible/google/api.ex:22", "has": "accounts.google.com/o/oauth2"}]` | config/runtime.exs:268, lib/plausible/google/api.ex:22 | provider | consent to read the Google data of a site | redirect, callback and token calls | google.oauth |  |  |
| Google Analytics | servizio o API | external |  |  | Source of the history of a site, read by the import. |  | `[{"at": "lib/plausible/google/ga4/http.ex:303", "has": "analyticsdata.googleapis.com"}]` | lib/plausible/google/ga4/http.ex:303 | piattaforma di integrazione | source of imported statistics | API calls, one-off import | google.analytics |  |  |
| Google Search Console | servizio o API | external |  |  | Source of the search terms the dashboard shows. |  | `[{"at": "lib/plausible/google/http.ex:10", "has": "webmasters/v3/sites"}]` | lib/plausible/google/http.ex:10 | piattaforma di integrazione | source of search terms | API calls |  |  |  |
| Help Scout | servizio o API | external |  |  | The help desk; it embeds a page with the account of the customer who wrote. |  | `[{"at": "extra/lib/plausible/help_scout.ex:18", "has": "api.helpscout.net"}]` | config/runtime.exs:633, extra/lib/plausible/help_scout.ex:18 | piattaforma di integrazione | help desk that shows the account of a customer | signed callback inside its page and API calls | help-scout |  |  |
| MaxMind | servizio o API | external |  |  | Source of the geolocation database when a licence is configured. |  | `[{"at": "lib/plausible/geo.ex:60", "has": "maxmind"}]` | config/runtime.exs:291, lib/plausible/geo.ex:60 | provider | geolocation database | download of the database at run time | maxmind |  |  |
| DB-IP | servizio o API | external |  |  | Source of the default country database. |  | `[{"at": "lib/mix/tasks/download_country_database.ex:20", "has": "download.db-ip.com"}]` | lib/mix/tasks/download_country_database.ex:20 | provider | default country database | download at build time |  |  |  |
| Friendly Captcha | servizio o API | external |  |  | Checks the captcha of the registration and password reset forms. |  | `[{"at": "lib/plausible_web/captcha.ex:8", "has": "frcapi.com"}]` | lib/plausible_web/captcha.ex:8, assets/package.json:16 | provider | protection of forms from robots | widget in the page and API calls | friendly-captcha |  |  |
| Let's Encrypt | servizio o API | external |  |  | Issues the certificate where HTTPS_PORT is set in the Community Edition. |  | `[{"at": "config/runtime.exs:482", "has": "letsencrypt.org"}]` | config/runtime.exs:482, mix.exs:180 | provider | TLS certificates of the Community Edition | ACME protocol | lets-encrypt |  |  |
| bunny.net | servizio o API | external |  |  | Caches the per-site tracker scripts. |  | `[{"at": "lib/workers/purge_cdn_cache.ex:54", "has": "api.bunny.net"}]` | lib/workers/purge_cdn_cache.ex:54, config/runtime.exs:965 | provider | content delivery network of the tracker scripts | API calls to purge its cache |  |  |  |
| DuckDuckGo Icons | servizio o API | external |  |  | Gives the icons of the traffic sources and of the sites. |  | `[{"at": "lib/plausible_web/plugs/favicon.ex:143", "has": "icons.duckduckgo.com"}]` | lib/plausible_web/plugs/favicon.ex:143 | provider | favicons of websites | proxied HTTP calls | duckduckgo-icons |  |  |
| Gravatar | servizio o API | external |  |  | Gives the picture of a user. |  | `[{"at": "lib/plausible_web/controllers/avatar_controller.ex:18", "has": "gravatar.com"}]` | lib/plausible_web/controllers/avatar_controller.ex:18 | provider | profile pictures | proxied HTTP calls | gravatar |  |  |
| Open Exchange Rates | servizio o API | external |  |  | Source of the exchange rates of revenue in other currencies. |  | `[{"at": "config/runtime.exs:744", "has": "OPEN_EXCHANGE_RATES_APP_ID"}]` | config/runtime.exs:744, mix.exs:156 | provider | currency exchange rates | API calls made by the ex_money library once a day |  |  |  |
| Nolt | servizio o API | external |  |  | The feedback board a signed-in person is sent to. |  | `[{"at": "lib/plausible_web/views/layout_view.ex:33", "has": "feedback.plausible.io/sso"}]` | lib/plausible_web/views/layout_view.ex:33, config/runtime.exs:955 | provider | feedback board | link with a signed token |  |  |  |
| Checkly | servizio o API | external |  |  | Calls the hosted product periodically and raises alerts. |  | `[{"at": "test/e2e/main.tf:37", "has": "provider \"checkly\""}]` | test/e2e/main.tf:37 | provider | monitoring of the hosted product | checks declared with Terraform |  |  |  |
| Pagerduty | servizio o API | external |  |  | Receives the alerts of the checks. |  | `[{"at": "test/e2e/main.tf:335", "has": "pagerduty"}]` | test/e2e/main.tf:335 | provider | alerts of the checks | alert channel of Checkly | pagerduty |  |  |
| Instatus | servizio o API | external |  |  | Receives the alerts of the checks for the status page. |  | `[{"at": "test/e2e/main.tf:343", "has": "instatus"}]` | test/e2e/main.tf:343 | provider | public status page | webhook of Checkly |  |  |  |
| Terraform | servizio o API | external |  |  | The cloud workspace that keeps the state of the Checkly checks. |  | `[{"at": "test/e2e/main.tf:11", "has": "checkly-e2e"}]` | test/e2e/main.tf:9 | provider | state of the declared checks | cloud workspace | terraform |  |  |
| Github Actions | servizio o API | external |  |  | Runs the workflows of the repository. |  | `[{"at": ".github/workflows/elixir.yml:1", "has": "Elixir CI"}]` | .github/workflows/elixir.yml | provider | continuous integration | workflows | github.actions |  |  |
| GitHub Container Registry | servizio o API | external |  |  | Keeps the images of both editions. |  | `[{"at": ".github/workflows/build-public-images-ghcr.yml:16", "has": "ghcr.io/plausible/community-edition"}]` | .github/workflows/build-public-images-ghcr.yml:16, .github/workflows/build-private-images-ghcr.yml:30 | provider | registry of the container images | image push |  |  |  |
| npm | servizio o API | external |  |  | Receives the tracker package. |  | `[{"at": ".github/workflows/tracker-script-npm-release.yml:55", "has": "npm publish"}]` | .github/workflows/tracker-script-npm-release.yml:55 | provider | registry of the tracker package | package publication | npm |  |  |
| Github Pages | servizio o API | external |  |  | Serves the Elixir documentation. |  | `[{"at": ".github/workflows/publish-docs.yml:55", "has": "Deploy to GitHub Pages"}]` | .github/workflows/publish-docs.yml:55 | provider | site of the code documentation | deployment by a workflow | github.pages |  |  |
| IANA | servizio o API | external |  |  | Source of the special-purpose address registries committed in priv/ip. |  | `[{"at": "lib/mix/tasks/download_ip_registries.ex:16", "has": "iana.org"}]` | lib/mix/tasks/download_ip_registries.ex:16 | provider | registries of special IP addresses | download by a task |  |  |  |
| Dashboard | applicazione |  | Plausible | Browser | The React application that shows the statistics of a site, for members, guests, public sites and shared links. | assets/js/dashboard, assets/js/dashboard.tsx, assets/js/types, assets/test-utils, lib/plausible_web/controllers/stats_controller.ex, lib/plausible_web/templates/stats | `[{"at": "lib/plausible_web/router.ex:777", "has": "get \"/:domain\", StatsController, :stats"}]` |  |  |  |  |  |  | GET /:domain, GET /:domain/*path, GET /share/:domain/*path |
| Dashboard page | schermata |  | Dashboard | Browser | The page that mounts the application for a signed-in member, a guest or a public site. | lib/plausible_web/controllers/stats_controller.ex::stats, lib/plausible_web/templates/stats/stats.html.heex, assets/js/dashboard.tsx, assets/js/dashboard/index.tsx | `[{"at": "lib/plausible_web/templates/stats/stats.html.heex:13", "has": "stats-react-container"}]` |  |  |  |  |  |  | GET /:domain, GET /:domain/*path |
| Visitors graph | schermata |  | Dashboard | Browser | Top figures, main graph and current visitors. | assets/js/dashboard/stats/graph, assets/js/dashboard/components/graph.tsx, assets/js/dashboard/current-visitors-context.tsx | `[{"at": "assets/js/dashboard/current-visitors-context.tsx:26", "has": "current-visitors"}]` |  |  |  |  |  |  |  |
| Sources | schermata |  | Dashboard | Browser | Traffic sources, channels, campaigns and search terms. | assets/js/dashboard/stats/sources | `[{"at": "assets/js/dashboard/router.tsx:63", "has": "sourcesRoute"}]` |  |  |  |  |  |  |  |
| Pages | schermata |  | Dashboard | Browser | Top, entry and exit pages. | assets/js/dashboard/stats/pages | `[{"at": "assets/js/dashboard/router.tsx:103", "has": "topPagesRoute"}]` |  |  |  |  |  |  |  |
| Locations | schermata |  | Dashboard | Browser | Map, countries, regions and cities. | assets/js/dashboard/stats/locations | `[{"at": "assets/js/dashboard/router.tsx:143", "has": "countriesRoute"}]` |  |  |  |  |  |  |  |
| Devices | schermata |  | Dashboard | Browser | Browsers, operating systems and screen sizes. | assets/js/dashboard/stats/devices | `[{"at": "assets/js/dashboard/router.tsx:158", "has": "browsersRoute"}]` |  |  |  |  |  |  |  |
| Behaviors | schermata |  | Dashboard | Browser | Goal conversions and custom properties. | assets/js/dashboard/stats/behaviours | `[{"at": "assets/js/dashboard/router.tsx:190", "has": "conversionsRoute"}]` |  |  |  |  |  |  |  |
| Funnels | schermata |  | Dashboard | Browser | Conversion through the steps of a funnel (Enterprise Edition). | assets/js/dashboard/extra/funnel | `[{"at": "assets/js/dashboard/extra/funnel/index.tsx:492", "has": "funnels"}]` |  |  |  |  |  |  |  |
| Exploration | schermata |  | Dashboard | Browser | Journeys of visitors from step to step (Enterprise Edition). | assets/js/dashboard/extra/exploration | `[{"at": "assets/js/dashboard/extra/exploration/exploration-state.ts:85", "has": "exploration/next-with-funnel"}]` |  |  |  |  |  |  |  |
| Filters and segments | schermata |  | Dashboard | Browser | Period, filters with suggestions, and saved segments. | assets/js/dashboard/nav-menu, assets/js/dashboard/filtering, assets/js/dashboard/segments, assets/js/dashboard/util/fetch-suggestions.ts | `[{"at": "assets/js/dashboard/segments/use-segment-mutations.ts:40", "has": "/segments"}]` |  |  |  |  |  |  |  |
| Annotations | schermata |  | Dashboard | Browser | Notes on dates of the graph. | assets/js/dashboard/annotations | `[{"at": "assets/js/dashboard/annotations/routeless-annotations-modals.tsx:38", "has": "/annotations"}]` |  |  |  |  |  |  |  |
| Details view | schermata |  | Dashboard | Browser | The full table of a report, searched and paginated. | assets/js/dashboard/stats/modals | `[{"at": "assets/js/dashboard/router.tsx:63", "has": "detailsPath"}]` |  |  |  |  |  |  |  |
| Shared link dashboard | schermata |  | Dashboard | Browser | The dashboard opened by a shared link, possibly behind a password or embedded in another page. | lib/plausible_web/controllers/stats_controller.ex::shared_link, lib/plausible_web/templates/stats/shared_link_password.html.heex, assets/js/embed.host.js, assets/js/embed.content.js | `[{"at": "lib/plausible_web/router.ex:531", "has": "/share/:domain/*path"}]` |  |  |  |  |  |  | GET /share/:domain/*path, POST /share/:slug/authenticate |
| Web app | applicazione |  | Plausible | Browser | The pages the server renders, with and without LiveView: access, sites, settings, billing. | lib/plausible_web, extra/lib/plausible_web, assets/js/app.js, assets/js/liveview, assets/js/polyfills, assets/css, assets/data, priv/static | `[{"at": "lib/plausible_web/router.ex:443", "has": "scope \"/\", PlausibleWeb do"}]` |  |  |  |  |  |  |  |
| Sign in | schermata |  | Web app | Browser | Sign-in with e-mail and password. | lib/plausible_web/templates/auth/login_form.html.heex, lib/plausible_web/controllers/auth_controller.ex::login | `[{"at": "lib/plausible_web/router.ex:475", "has": "get \"/login\""}]` |  |  |  |  |  |  | GET /login, POST /login |
| Registration | schermata |  | Web app | Browser | New account, free or from an invitation. | lib/plausible_web/live/register_form.ex, lib/plausible_web/live/registration_context.ex | `[{"at": "lib/plausible_web/router.ex:453", "has": "live \"/register\""}]` |  |  |  |  |  |  | GET /register, GET /register/invitation/:invitation_id |
| Activation | schermata |  | Web app | Browser | Code that confirms the e-mail address. | lib/plausible_web/templates/auth/activate.html.heex | `[{"at": "lib/plausible_web/router.ex:472", "has": "get \"/activate\""}]` |  |  |  |  |  |  | GET /activate, POST /activate, POST /activate/request-code |
| Password reset | schermata |  | Web app | Browser | Request of a reset link and choice of a new password. | lib/plausible_web/live/reset_password_form.ex, lib/plausible_web/templates/auth/password_reset_form.html.heex, lib/plausible_web/templates/auth/password_reset_request_form.html.heex, lib/plausible_web/templates/auth/password_reset_request_success.html.heex | `[{"at": "lib/plausible_web/router.ex:480", "has": "/password/request-reset"}]` |  |  |  |  |  |  | GET /password/request-reset, POST /password/request-reset, GET /password/reset, POST /password/reset |
| Two-factor verification | schermata |  | Web app | Browser | Second step of the sign-in, with a code or a recovery code. | lib/plausible_web/templates/auth/verify_2fa.html.heex, lib/plausible_web/templates/auth/verify_2fa_recovery_code.html.heex, lib/plausible_web/two_factor | `[{"at": "lib/plausible_web/router.ex:489", "has": "post \"/2fa/verify\""}]` |  |  |  |  |  |  | GET /2fa/verify, POST /2fa/verify, GET /2fa/use_recovery_code, POST /2fa/use_recovery_code |
| Two-factor setup | schermata |  | Web app | Browser | Activation of the second factor and its recovery codes. | lib/plausible_web/templates/auth/initiate_2fa_setup.html.heex, lib/plausible_web/templates/auth/verify_2fa_setup.html.heex, lib/plausible_web/templates/auth/generate_2fa_recovery_codes.html.heex, lib/plausible_web/templates/auth/force_initiate_2fa_setup.html.heex | `[{"at": "lib/plausible_web/router.ex:483", "has": "/2fa/setup/initiate"}]` |  |  |  |  |  |  | POST /2fa/setup/initiate, GET /2fa/setup/verify, POST /2fa/setup/verify, POST /2fa/disable, POST /2fa/recovery_codes |
| Single Sign-On | schermata |  | Web app | Browser | Sign-in through the identity provider of the team (Enterprise Edition). | extra/lib/plausible_web/controllers/sso_controller.ex, extra/lib/plausible_web/templates/sso, extra/lib/plausible_web/sso | `[{"at": "lib/plausible_web/router.ex:222", "has": "post \"/login\", SSOController"}]` |  |  |  |  |  |  | GET /sso/login, POST /sso/login, GET /sso/saml/signin/:integration_id, POST /sso/saml/consume/:integration_id, GET /sso/notice, GET /sso/issue |
| Authorize application | schermata |  | Web app | Browser | Consent to an application that asks for access to statistics. | lib/plausible_web/templates/auth/oauth_authorize.html.heex, lib/plausible_web/controllers/oauth/authorize_controller.ex | `[{"at": "lib/plausible_web/router.ex:505", "has": "get \"/authorize\""}]` |  |  |  |  |  |  | GET /login/oauth/authorize, POST /login/oauth/authorize |
| My sites | schermata |  | Web app | Browser | List of the sites with a small graph, pending invitations and the consolidated view. | lib/plausible_web/live/sites.ex, lib/plausible_web/components/team/notice.ex | `[{"at": "lib/plausible_web/router.ex:637", "has": "live \"/sites\""}]` |  |  |  |  |  |  | GET /sites |
| New site | schermata |  | Web app | Browser | Domain and time zone of a new site. | lib/plausible_web/components/site/new_site_form.ex, lib/plausible_web/templates/site/onboarding_new_site.html.heex, lib/plausible_web/templates/site/provisioning_new_site.html.heex | `[{"at": "lib/plausible_web/router.ex:646", "has": "get \"/sites/new\""}]` |  |  |  |  |  |  | GET /sites/new, POST /sites |
| Installation | schermata |  | Web app | Browser | Instructions and options of the tracker script for a site. | lib/plausible_web/live/installation.ex, lib/plausible_web/live/installation | `[{"at": "lib/plausible_web/router.ex:674", "has": "/:domain/installation"}]` |  |  |  |  |  |  | GET /:domain/installation |
| Installation verification | schermata |  | Web app | Browser | Banner over the dashboard that checks whether the script works (Enterprise Edition). | extra/lib/plausible_web/live/verification.ex, lib/plausible_web/live/components/verification_banner.ex | `[{"at": "extra/lib/plausible_web/live/verification.ex:98", "has": "launch-verification"}]` |  |  |  |  |  |  |  |
| Change domain | schermata |  | Web app | Browser | New domain of an existing site. | lib/plausible_web/live/change_domain.ex, lib/plausible_web/live/change_domain | `[{"at": "lib/plausible_web/router.ex:684", "has": "/:domain/change-domain"}]` |  |  |  |  |  |  | GET /:domain/change-domain, GET /:domain/change-domain/success |
| Team setup | schermata |  | Web app | Browser | Name and first members of a team. | lib/plausible_web/live/team_setup.ex | `[{"at": "lib/plausible_web/router.ex:640", "has": "live \"/team/setup\""}]` |  |  |  |  |  |  | GET /team/setup |
| Google Analytics import | schermata |  | Web app | Browser | Choice of the property and confirmation of an import. | lib/plausible_web/controllers/google_analytics_controller.ex, lib/plausible_web/templates/google_analytics | `[{"at": "lib/plausible_web/router.ex:716", "has": "google-import"}]` |  |  |  |  |  |  | GET /:domain/import/google-analytics/property, POST /:domain/import/google-analytics/property, GET /:domain/import/google-analytics/confirm, POST /:domain/settings/google-import |
| Site settings | schermata |  | Web app | Browser | Settings of one site. | lib/plausible_web/controllers/site_controller.ex, lib/plausible_web/templates/site | `[{"at": "lib/plausible_web/router.ex:769", "has": "/:domain/settings"}]` |  |  |  |  |  |  | GET /:domain/settings, PUT /:domain/settings |
| General settings | schermata |  | Site settings | Browser | Time zone, domain and tracking options. | lib/plausible_web/templates/site/settings_general.html.heex, lib/plausible_web/live/tracking_settings.ex | `[{"at": "lib/plausible_web/router.ex:770", "has": "settings/general"}]` |  |  |  |  |  |  | GET /:domain/settings/general, PUT /:domain/settings |
| People | schermata |  | Site settings | Browser | Guests of the site and their invitations. | lib/plausible_web/templates/site/settings_people.html.heex, lib/plausible_web/controllers/site/membership_controller.ex, lib/plausible_web/templates/site/membership | `[{"at": "lib/plausible_web/router.ex:689", "has": "settings/people"}]` |  |  |  |  |  |  | GET /:domain/settings/people, GET /sites/:domain/memberships/invite, POST /sites/:domain/memberships/invite, PUT /sites/:domain/memberships/u/:id/role/:new_role, DELETE /sites/:domain/memberships/u/:id, DELETE /sites/:domain/invitations/:invitation_id |
| Visibility | schermata |  | Site settings | Browser | Public dashboard and shared links. | lib/plausible_web/templates/site/settings_visibility.html.heex, lib/plausible_web/live/shared_link_settings.ex, lib/plausible_web/live/shared_link_settings | `[{"at": "lib/plausible_web/router.ex:690", "has": "settings/visibility"}]` |  |  |  |  |  |  | GET /:domain/settings/visibility, POST /sites/:domain/make-public, POST /sites/:domain/make-private |
| Goals settings | schermata |  | Site settings | Browser | Goals of the site. | lib/plausible_web/live/goal_settings.ex, lib/plausible_web/live/goal_settings | `[{"at": "lib/plausible_web/router.ex:771", "has": "settings/goals"}]` |  |  |  |  |  |  | GET /:domain/settings/goals |
| Funnels settings | schermata |  | Site settings | Browser | Funnels of the site (Enterprise Edition). | extra/lib/plausible_web/live/funnel_settings.ex, extra/lib/plausible_web/live/funnel_settings | `[{"at": "lib/plausible_web/router.ex:693", "has": "settings/funnels"}]` |  |  |  |  |  |  | GET /:domain/settings/funnels |
| Custom properties settings | schermata |  | Site settings | Browser | Custom properties the dashboard shows. | lib/plausible_web/live/props_settings.ex, lib/plausible_web/live/props_settings | `[{"at": "lib/plausible_web/router.ex:772", "has": "settings/properties"}]` |  |  |  |  |  |  | GET /:domain/settings/properties |
| Integrations | schermata |  | Site settings | Browser | Google account and tokens of plugins. | lib/plausible_web/templates/site/settings_integrations.html.heex, lib/plausible_web/live/plugins/api | `[{"at": "lib/plausible_web/router.ex:697", "has": "settings/integrations"}]` |  |  |  |  |  |  | GET /:domain/settings/integrations, PUT /:domain/settings/google, DELETE /:domain/settings/google-search, DELETE /:domain/settings/google-import |
| Imports and exports | schermata |  | Site settings | Browser | Imports from Google Analytics or CSV files, and the CSV export. | lib/plausible_web/live/imports_exports_settings.ex, lib/plausible_web/live/csv_export.ex, lib/plausible_web/live/csv_import.ex | `[{"at": "lib/plausible_web/router.ex:699", "has": "imports-exports"}]` |  |  |  |  |  |  | GET /:domain/settings/imports-exports, GET /:domain/settings/import, GET /:domain/download/export, DELETE /:domain/settings/forget-imported, DELETE /:domain/settings/forget-import/:import_id |
| Shields | schermata |  | Site settings | Browser | Rules that reject traffic by address, country, page or hostname. | lib/plausible_web/live/shields | `[{"at": "lib/plausible_web/router.ex:698", "has": "settings/shields"}]` |  |  |  |  |  |  | GET /:domain/settings/shields/:shield |
| Email reports settings | schermata |  | Site settings | Browser | Weekly and monthly reports and alerts on traffic changes. | lib/plausible_web/templates/site/settings_email_reports.html.heex | `[{"at": "lib/plausible_web/router.ex:773", "has": "settings/email-reports"}]` |  |  |  |  |  |  | GET /:domain/settings/email-reports, POST /sites/:domain/weekly-report/enable, POST /sites/:domain/weekly-report/disable, POST /sites/:domain/monthly-report/enable, POST /sites/:domain/monthly-report/disable, POST /sites/:domain/traffic-change-notification/:type/enable, POST /sites/:domain/traffic-change-notification/:type/disable |
| Site danger zone | schermata |  | Site settings | Browser | Transfer, reset and deletion of the site. | lib/plausible_web/templates/site/settings_danger_zone.html.heex, lib/plausible_web/live/site_transfer_settings.ex, lib/plausible_web/live/site_transfer_settings | `[{"at": "lib/plausible_web/router.ex:696", "has": "danger-zone"}]` |  |  |  |  |  |  | GET /:domain/settings/danger-zone, DELETE /:domain, DELETE /:domain/stats |
| Account settings | schermata |  | Web app | Browser | Settings of the person and of the team. | lib/plausible_web/controllers/settings_controller.ex, lib/plausible_web/templates/settings | `[{"at": "lib/plausible_web/router.ex:542", "has": "SettingsController, :index"}]` |  |  |  |  |  |  | GET /settings |
| Preferences | schermata |  | Account settings | Browser | Name and theme. | lib/plausible_web/templates/settings/preferences.html.heex | `[{"at": "lib/plausible_web/router.ex:543", "has": "/preferences"}]` |  |  |  |  |  |  | GET /settings/preferences, POST /settings/preferences/name, POST /settings/preferences/theme |
| Security | schermata |  | Account settings | Browser | E-mail, password, second factor and open sessions. | lib/plausible_web/templates/settings/security.html.heex, lib/plausible_web/live/two_factor_settings.ex | `[{"at": "lib/plausible_web/router.ex:548", "has": "/security"}]` |  |  |  |  |  |  | GET /settings/security, POST /settings/security/email, POST /settings/security/email/cancel, POST /settings/security/password, DELETE /settings/security/user-sessions/:id |
| Guest sites | schermata |  | Account settings | Browser | Sites the person is a guest of. | lib/plausible_web/templates/settings/guest_sites.html.heex | `[{"at": "lib/plausible_web/router.ex:555", "has": "/guest-sites"}]` |  |  |  |  |  |  | GET /settings/guest-sites, DELETE /settings/guest-sites/:site_id |
| API keys | schermata |  | Account settings | Browser | Keys of the Stats API and of the Sites API. | lib/plausible_web/templates/settings/api_keys.html.heex, lib/plausible_web/templates/settings/new_api_key.html.heex | `[{"at": "lib/plausible_web/router.ex:568", "has": "post \"/api-keys\""}]` |  |  |  |  |  |  | GET /settings/api-keys, GET /settings/api-keys/new, POST /settings/api-keys, DELETE /settings/api-keys/:id |
| Connected apps | schermata |  | Account settings | Browser | Applications with an OAuth grant. | lib/plausible_web/templates/settings/connected_apps.html.heex | `[{"at": "lib/plausible_web/router.ex:571", "has": "/connected-apps"}]` |  |  |  |  |  |  | GET /settings/connected-apps, DELETE /settings/connected-apps/:id |
| Subscription | schermata |  | Account settings | Browser | Plan, usage and invoices of the team. | lib/plausible_web/live/subscription_settings.ex | `[{"at": "lib/plausible_web/router.ex:560", "has": "/billing/subscription"}]` |  |  |  |  |  |  | GET /settings/billing/subscription |
| Team members | schermata |  | Account settings | Browser | Name of the team, members, roles, invitations and mandatory second factor. | lib/plausible_web/templates/settings/team_general.html.heex, lib/plausible_web/live/team_management.ex, lib/plausible_web/live/team_force_2fa_settings.ex | `[{"at": "lib/plausible_web/router.ex:576", "has": "/team/general"}]` |  |  |  |  |  |  | GET /settings/team/general, POST /settings/team/general/name, POST /settings/team/leave, POST /settings/team/force_2fa/enable, POST /settings/team/force_2fa/disable |
| SSO settings | schermata |  | Account settings | Browser | Identity provider, domains, policy and sessions of single sign-on (Enterprise Edition). | extra/lib/plausible_web/live/sso_management.ex, extra/lib/plausible_web/templates/sso/sso_settings.html.heex, extra/lib/plausible_web/templates/sso/team_sessions.html.heex | `[{"at": "lib/plausible_web/router.ex:584", "has": "/sso/general"}]` |  |  |  |  |  |  | GET /settings/sso/info, GET /settings/sso/general, GET /settings/sso/sessions, DELETE /settings/sso/sessions/:session_id |
| Account danger zone | schermata |  | Account settings | Browser | Deletion of the account or of the team. | lib/plausible_web/templates/settings/danger_zone.html.heex, lib/plausible_web/templates/settings/team_danger_zone.html.heex | `[{"at": "lib/plausible_web/router.ex:593", "has": "delete \"/team/delete\""}]` |  |  |  |  |  |  | GET /settings/danger-zone, DELETE /me, GET /settings/team/delete, DELETE /settings/team/delete |
| Choose plan | schermata |  | Web app | Browser | Plans, checkout, change of plan and confirmation. | lib/plausible_web/live/choose_plan.ex, lib/plausible_web/controllers/billing_controller.ex, lib/plausible_web/templates/billing, lib/plausible_web/components/billing | `[{"at": "lib/plausible_web/router.ex:629", "has": "/billing/choose-plan"}]` |  |  |  |  |  |  | GET /billing/choose-plan, GET /billing/upgrade-to-enterprise-plan, GET /billing/upgrade-success, GET /billing/subscription/ping, GET /billing/change-plan/preview/:plan_id, POST /billing/change-plan/:new_plan_id |
| Invitations | servizio o API |  | Web app |  | Acceptance and rejection of an invitation or of a transfer, and its removal. | lib/plausible_web/controllers/invitation_controller.ex | `[{"at": "lib/plausible_web/router.ex:589", "has": "accept_invitation"}]` |  |  |  |  |  |  | POST /settings/team/invitations/:invitation_id/accept, POST /settings/team/invitations/:invitation_id/reject, DELETE /settings/team/invitations/:invitation_id, POST /sites/invitations/:invitation_id/accept, POST /sites/invitations/:invitation_id/reject |
| Unsubscribe | schermata |  | Web app | Browser | Removal of a recipient from a report, from the link in the e-mail. | lib/plausible_web/controllers/unsubscribe_controller.ex, lib/plausible_web/templates/unsubscribe | `[{"at": "lib/plausible_web/router.ex:766", "has": "weekly-report/unsubscribe"}]` |  |  |  |  |  |  | GET /sites/:domain/weekly-report/unsubscribe, GET /sites/:domain/monthly-report/unsubscribe |
| Error page | schermata |  | Web app | Browser | Page of an error, with a form to report it. | lib/plausible_web/templates/error, lib/plausible_web/controllers/error_report_controller.ex | `[{"at": "lib/plausible_web/router.ex:495", "has": "/error_report"}]` |  |  |  |  |  |  | POST /error_report |
| Google callback | servizio o API |  | Web app |  | Return address of the Google consent. | lib/plausible_web/controllers/auth_controller.ex::google_auth_callback | `[{"at": "lib/plausible_web/router.ex:623", "has": "google/callback"}]` |  |  |  |  |  |  | GET /auth/google/callback |
| Icons and pictures | servizio o API |  | Web app |  | Proxies of website icons and of profile pictures. | lib/plausible_web/plugs/favicon.ex, lib/plausible_web/controllers/avatar_controller.ex | `[{"at": "lib/plausible_web/router.ex:494", "has": "/avatar/:hash"}]` |  |  |  |  |  |  | GET /avatar/:hash |
| Session authentication | autenticazione |  | Web app |  | Passwords, second factor, sessions, and the role of a person on a site or a team. | lib/plausible_web/plugs/auth_plug.ex, lib/plausible_web/user_auth.ex, lib/plausible/auth, lib/plausible_web/plugs/authorize_site_access.ex, lib/plausible_web/plugs/user_session_touch.ex | `[{"at": "lib/plausible_web/plugs/auth_plug.ex:19", "has": "get_user_session"}]` |  |  |  |  |  |  |  |
| Customer support panel | applicazione |  | Plausible | Browser | Administration of teams, users and sites by the support staff (Enterprise Edition). | extra/lib/plausible_web/live/customer_support.ex, extra/lib/plausible_web/live/customer_support, extra/lib/plausible/customer_support | `[{"at": "lib/plausible_web/router.ex:128", "has": "live \"/cs\", CustomerSupport"}]` |  |  |  |  |  |  | GET /cs |
| Support search | schermata |  | Customer support panel | Browser | Search of teams, users and sites. | extra/lib/plausible_web/live/customer_support.ex, extra/lib/plausible_web/live/customer_support/components | `[{"at": "extra/lib/plausible_web/live/customer_support.ex:44", "has": "\"filter\""}]` |  |  |  |  |  |  | GET /cs |
| Support team | schermata |  | Customer support panel | Browser | A team: members, sites, enterprise plans, single sign-on, consolidated views, audit, lock and deletion. | extra/lib/plausible_web/live/customer_support/team.ex, extra/lib/plausible_web/live/customer_support/team | `[{"at": "lib/plausible_web/router.ex:136", "has": "/cs/teams/team/:id"}]` |  |  |  |  |  |  | GET /cs/teams/team/:id |
| Support user | schermata |  | Customer support panel | Browser | A user and the keys of the user. | extra/lib/plausible_web/live/customer_support/user.ex, extra/lib/plausible_web/live/customer_support/user | `[{"at": "lib/plausible_web/router.ex:137", "has": "/cs/users/user/:id"}]` |  |  |  |  |  |  | GET /cs/users/user/:id |
| Support site | schermata |  | Customer support panel | Browser | A site, its people and its transfer. | extra/lib/plausible_web/live/customer_support/site.ex, extra/lib/plausible_web/live/customer_support/site | `[{"at": "lib/plausible_web/router.ex:138", "has": "/cs/sites/site/:id"}]` |  |  |  |  |  |  | GET /cs/sites/site/:id |
| Trial prospects | schermata |  | Customer support panel | Browser | Teams on trial with their score. | extra/lib/plausible_web/live/customer_support/trial_prospects.ex | `[{"at": "lib/plausible_web/router.ex:130", "has": "/cs/trial-prospects"}]` |  |  |  |  |  |  | GET /cs/trial-prospects |
| Email suppressions | schermata |  | Customer support panel | Browser | Addresses that no longer receive e-mail, and their reactivation. | extra/lib/plausible_web/live/customer_support/email_suppressions.ex | `[{"at": "lib/plausible_web/router.ex:133", "has": "/cs/email-suppressions"}]` |  |  |  |  |  |  | GET /cs/email-suppressions |
| Feature flags | schermata |  | Customer support panel | Browser | The panel of the FunWithFlags library, mounted for super admins. | lib/plausible_web/plugs/super_admin_only_plug.ex | `[{"at": "lib/plausible_web/router.ex:146", "has": "FunWithFlags.UI.Router"}]` |  |  |  |  |  |  | GET /flags |
| Help Scout sidebar | schermata |  | Customer support panel | Browser | The page Help Scout embeds next to a conversation. | extra/lib/plausible_web/controllers/help_scout_controller.ex, extra/lib/plausible/help_scout.ex, extra/lib/plausible/help_scout, extra/lib/plausible_web/views/help_scout_view.ex | `[{"at": "lib/plausible_web/router.ex:608", "has": "/helpscout/callback"}]` |  |  |  |  |  |  | GET /helpscout/callback, GET /helpscout/show, GET /helpscout/search |
| Public API | servizio o API |  | Plausible | Container host | The interfaces other programs call. | lib/plausible_web/controllers/api, lib/plausible_web/controllers/mcp, lib/plausible_web/controllers/oauth, lib/plausible_web/plugins, extra/lib/plausible_web/plugins, extra/lib/plausible_web/controllers/api | `[{"at": "lib/plausible_web/router.ex:334", "has": "/api/v1/stats"}]` |  |  |  |  |  |  |  |
| Stats API | servizio o API |  | Public API |  | Statistics of a site, version 2 (one query) and version 1 (legacy). | lib/plausible_web/controllers/api/external_query_api_controller.ex, lib/plausible_web/controllers/api/external_stats_controller.ex, priv/json-schemas | `[{"at": "lib/plausible_web/router.ex:354", "has": "post \"/query\", ExternalQueryApiController"}]` |  |  |  |  |  |  | POST /api/v2/query, GET /api/v1/stats/realtime/visitors, GET /api/v1/stats/aggregate, GET /api/v1/stats/breakdown, GET /api/v1/stats/timeseries, GET /api/docs/query/schema.json, POST /api/docs/query |
| Sites API | servizio o API |  | Public API |  | Sites, goals, custom properties, guests and shared links of a team (Enterprise Edition). | extra/lib/plausible_web/controllers/api/external_sites_controller.ex | `[{"at": "lib/plausible_web/router.ex:388", "has": "create_site"}]` |  |  |  |  |  |  | GET /api/v1/sites, POST /api/v1/sites, GET /api/v1/sites/:site_id, PUT /api/v1/sites/:site_id, DELETE /api/v1/sites/:site_id, GET /api/v1/sites/goals, PUT /api/v1/sites/goals, PUT /api/v1/sites/shared-links, PUT /api/v1/sites/guests |
| Plugins API | servizio o API |  | Public API |  | Configuration of one site by a plugin, described by OpenAPI. | lib/plausible_web/plugins/api, lib/plausible/plugins, extra/lib/plausible_web/plugins/api, extra/lib/plausible/plugins, lib/plausible_web/plugs/authorize_plugins_api.ex | `[{"at": "lib/plausible_web/router.ex:270", "has": "put(\"/goals\", Goals, :create)"}]` |  |  |  |  |  |  | GET /api/plugins/spec/openapi, GET /api/plugins/v1/capabilities, GET /api/plugins/v1/goals, PUT /api/plugins/v1/goals, PUT /api/plugins/v1/shared_links, PUT /api/plugins/v1/funnels, PUT /api/plugins/v1/custom_props, PUT /api/plugins/v1/tracker_script_configuration |
| MCP server | servizio o API |  | Public API |  | Two tools over JSON-RPC: list of the sites and query of their statistics. | lib/plausible_web/controllers/mcp/mcp_controller.ex, lib/plausible_web/plugs/authorize_oauth_api.ex | `[{"at": "lib/plausible_web/router.ex:517", "has": "post \"/mcp\""}]` |  |  |  |  |  |  | POST /mcp |
| OAuth server | autenticazione |  | Public API |  | Authorization code with PKCE, tokens and discovery documents for the MCP server. | lib/plausible/oauth.ex, lib/plausible/oauth, lib/plausible_web/oauth, lib/plausible_web/controllers/oauth | `[{"at": "lib/plausible_web/router.ex:511", "has": "TokenController, :token"}]` |  |  |  |  |  |  | POST /login/oauth/token, GET /.well-known/oauth-protected-resource/mcp, GET /.well-known/oauth-authorization-server |
| Health and system info | servizio o API |  | Public API |  | Version of the build, liveness and readiness. | lib/plausible_web/controllers/api/system_controller.ex | `[{"at": "lib/plausible_web/router.ex:423", "has": "/health/ready"}]` |  |  |  |  |  |  | GET /api/system, GET /api/system/health/live, GET /api/system/health/ready, GET /api/health |
| Paddle webhook | servizio o API |  | Public API |  | Receives the subscription events of Paddle, checked by signature; also answers the currency of a customer. | lib/plausible_web/controllers/api/paddle_classic_controller.ex | `[{"at": "lib/plausible_web/router.ex:433", "has": "/paddle/webhook"}]` |  |  |  |  |  |  | POST /api/paddle/webhook, GET /api/paddle/currency |
| Postmark webhook | servizio o API |  | Public API |  | Receives bounces, complaints and unsubscriptions (Enterprise Edition). | lib/plausible_web/controllers/api/postmark_controller.ex | `[{"at": "lib/plausible_web/router.ex:430", "has": "/postmark/webhook"}]` |  |  |  |  |  |  | POST /api/postmark/webhook |
| Internal API | servizio o API |  | Plausible | Container host | The interface the dashboard calls with the session of the person or a shared link. | lib/plausible_web/controllers/api/stats_controller.ex, lib/plausible_web/controllers/api/internal_controller.ex, lib/plausible_web/controllers/api/internal | `[{"at": "lib/plausible_web/router.ex:289", "has": "scope \"/api\" do"}]` |  |  |  |  |  |  |  |
| Dashboard statistics | servizio o API |  | Internal API |  | Queries, export, suggestions, current visitors, search terms, funnels and explorations. | lib/plausible_web/controllers/api/stats_controller.ex | `[{"at": "lib/plausible_web/router.ex:305", "has": "/:domain/query"}]` |  |  |  |  |  |  | POST /api/stats/:domain/query, POST /api/stats/:domain/export, GET /api/stats/:domain/google-search-terms, GET /api/stats/:domain/current-visitors, GET /api/stats/:domain/suggestions/:filter_name, GET /api/stats/:domain/funnels/:id, POST /api/stats/:domain/exploration/next-with-funnel |
| Segments API | servizio o API |  | Internal API |  | Creation, change and removal of segments. | lib/plausible_web/controllers/api/internal/segments_controller.ex | `[{"at": "lib/plausible_web/router.ex:317", "has": "/:domain/segments"}]` |  |  |  |  |  |  | POST /api/:domain/segments, PATCH /api/:domain/segments/:segment_id, DELETE /api/:domain/segments/:segment_id, GET /api/:domain/segments/:segment_id/shared-links |
| Annotations API | servizio o API |  | Internal API |  | Creation, change and removal of annotations. | lib/plausible_web/controllers/api/internal/annotations_controller.ex | `[{"at": "lib/plausible_web/router.ex:325", "has": "/:domain/annotations"}]` |  |  |  |  |  |  | GET /api/:domain/annotations, POST /api/:domain/annotations, PATCH /api/:domain/annotations/:annotation_id, DELETE /api/:domain/annotations/:annotation_id |
| Dashboard controls | servizio o API |  | Internal API |  | List of the sites, hiding of a report, end of the onboarding. | lib/plausible_web/controllers/api/internal_controller.ex | `[{"at": "lib/plausible_web/router.ex:439", "has": "get \"/sites\""}]` |  |  |  |  |  |  | GET /api/sites, PUT /api/:domain/disable-feature, PUT /api/:domain/complete-onboarding |
| Event ingestion | servizio o API |  | Plausible | Container host | Receives the events of the tracker, filters and enriches them, and stores them in batches. | lib/plausible/ingestion, lib/plausible_web/controllers/api/external_controller.ex, lib/plausible/session, lib/plausible/event, extra/lib/plausible/ingestion | `[{"at": "lib/plausible_web/router.ex:414", "has": "post \"/event\""}]` |  |  |  |  |  |  |  |
| Event endpoint | servizio o API |  | Event ingestion |  | Parses and validates one event. | lib/plausible_web/controllers/api/external_controller.ex, lib/plausible/ingestion/request.ex | `[{"at": "lib/plausible_web/controllers/api/external_controller.ex:16", "has": "build_and_buffer"}]` |  |  |  |  |  |  | POST /api/event, GET /api/error |
| Event pipeline | funzionalità |  | Event ingestion |  | Drops what the rules reject and adds location, device, source, revenue and an anonymous visitor id. | lib/plausible/ingestion/event.ex, lib/plausible/ingestion/geolocation.ex, lib/plausible/ingestion/source.ex, lib/plausible/ingestion/acquisition.ex, lib/plausible/ingestion/persistor.ex, lib/plausible/ingestion/persistor | `[{"at": "lib/plausible/ingestion/event.ex:137", "has": "defp pipeline()"}]` |  |  |  |  |  |  |  |
| Site gate | funzionalità |  | Event ingestion |  | Allows an event by the cached configuration and the rate limit of the site. | lib/plausible/site/gate_keeper.ex, lib/plausible/site/cache.ex, lib/plausible/rate_limit.ex | `[{"at": "lib/plausible/site/gate_keeper.ex:31", "has": "def check(domain"}]` |  |  |  |  |  |  |  |
| Shield rule cache | funzionalità |  | Event ingestion |  | The shield rules in memory, warmed from the database. | lib/plausible/shields.ex, lib/plausible/shield | `[{"at": "lib/plausible/application.ex:98", "has": "Plausible.Shield.IPRuleCache"}]` |  |  |  |  |  |  |  |
| Session store | funzionalità |  | Event ingestion |  | The open visits in memory, one per visitor, for thirty minutes. | lib/plausible/session/cache_store.ex, lib/plausible/session/balancer.ex, lib/plausible/session/balancer_supervisor.ex | `[{"at": "lib/plausible/session/cache_store.ex:111", "has": ":sessions"}]` |  |  |  |  |  |  |  |
| Session transfer | funzionalità |  | Event ingestion |  | Hands the open visits from the old process to the new one at a deployment, through a socket in the data folder. | lib/plausible/session/transfer.ex, lib/plausible/session/transfer | `[{"at": "lib/plausible/session/transfer.ex:129", "has": "TinySock.list!"}]` |  |  |  |  |  |  |  |
| Event buffer | coda |  | Event ingestion |  | Events in memory, flushed to ClickHouse by size or time. | lib/plausible/event/write_buffer.ex, lib/plausible/ingestion/write_buffer.ex | `[{"at": "lib/plausible/ingestion/write_buffer.ex:105", "has": "IngestRepo.query!"}]` |  |  |  |  |  |  |  |
| Session buffer | coda |  | Event ingestion |  | Visits in memory, flushed to ClickHouse by size or time. | lib/plausible/session/write_buffer.ex, lib/plausible/ingestion/write_buffer.ex | `[{"at": "lib/plausible/application.ex:213", "has": "Plausible.Session.WriteBuffer"}]` |  |  |  |  |  |  |  |
| Ingestion counters | funzionalità |  | Event ingestion |  | Counts of accepted and dropped events per site. | lib/plausible/ingestion/counters.ex, lib/plausible/ingestion/counters | `[{"at": "lib/plausible/ingestion/counters.ex:83", "has": "AsyncInsertRepo.insert_all"}]` |  |  |  |  |  |  |  |
| Salt keeper | funzionalità |  | Event ingestion |  | The daily salts of the anonymous visitor ids, in memory. | lib/plausible/session/salts.ex | `[{"at": "lib/plausible/session/salts.ex:58", "has": "def fetch"}]` |  |  |  |  |  |  |  |
| Tracker delivery | servizio o API |  | Event ingestion |  | Serves the per-site script and the legacy variants. | lib/plausible_web/plugs/tracker_plug.ex, lib/plausible_web/tracker.ex, lib/plausible/site/tracker_script_cache.ex, extra/lib/plausible/site/tracker_script_id_cache.ex | `[{"at": "lib/plausible_web/plugs/tracker_plug.ex:43", "has": "/js/pa-"}]` |  |  |  |  |  |  |  |
| Tracker | applicazione |  | Plausible | Browser | The script a website embeds, its compiler, its npm package and the scripts that check an installation. | tracker | `[{"at": "tracker/src/track.js:9", "has": "export function track"}]` |  |  |  |  |  |  |  |
| Tracker script | funzionalità |  | Tracker | Browser | Sends pageviews, custom events and engagement from a page. | tracker/src | `[{"at": "tracker/src/networking.js:24", "has": "fetch(endpoint"}]` |  |  |  |  |  |  |  |
| Tracker compiler | funzionalità |  | Tracker |  | Builds the variants of the script. | tracker/compile.js, tracker/compiler | `[{"at": "tracker/compiler/index.js:108", "has": "fs.writeFileSync"}]` |  |  |  |  |  |  |  |
| Tracker npm package | altro |  | Tracker |  | The published package. | tracker/npm_package | `[{"at": "tracker/npm_package/package.json:2", "has": "@plausible-analytics/tracker"}]` |  |  |  |  |  |  |  |
| Installation scripts | funzionalità |  | Tracker |  | The detector and the verifier that run in a headless browser. | tracker/installation_support | `[{"at": "extra/lib/plausible/installation_support/checks/detection.ex:19", "has": "detector.js"}]` |  |  |  |  |  |  |  |
| Tracker test site | altro |  | Tracker | Browser | An Express server with fixture pages and the Playwright tests of the script. | tracker/test, tracker/playwright.config.ts | `[{"at": "tracker/test/support/server.js:46", "has": "app.listen"}]` |  |  |  |  |  |  |  |
| Stats engine | funzionalità |  | Plausible |  | Parses a query, builds and runs the SQL on ClickHouse. | lib/plausible/stats, lib/plausible/stats.ex, extra/lib/plausible/stats | `[{"at": "lib/plausible/stats/query/runner.ex:147", "has": "ClickhouseRepo.all"}]` |  |  |  |  |  |  |  |
| Accounts and teams | funzionalità |  | Plausible |  | Teams, memberships, invitations, transfers, single sign-on and audit. | lib/plausible/teams, lib/plausible/teams.ex, lib/plausible/users.ex, extra/lib/plausible/auth, extra/lib/plausible/audit.ex, extra/lib/plausible/audit, lib/plausible/audit | `[{"at": "lib/plausible/teams/invitations.ex:203", "has": "def invite"}]` |  |  |  |  |  |  |  |
| Site configuration | funzionalità |  | Plausible |  | Sites, goals, funnels, segments, annotations, shared links and consolidated views. | lib/plausible/sites.ex, lib/plausible/sites, lib/plausible/site, lib/plausible/goals, lib/plausible/segments, lib/plausible/annotations, lib/plausible/props.ex, extra/lib/plausible/funnels.ex, extra/lib/plausible/funnel, extra/lib/plausible/consolidated_view.ex | `[{"at": "lib/plausible/sites.ex:320", "has": "def create(user"}]` |  |  |  |  |  |  |  |
| Billing | funzionalità |  | Plausible |  | Plans, quotas, subscriptions and locks. | lib/plausible/billing, priv/plans_v1.json, lib/plausible/teams/billing.ex | `[{"at": "lib/plausible/billing/subscription_state.ex:25", "has": "def create(team"}]` |  |  |  |  |  |  |  |
| Mailer | funzionalità |  | Plausible |  | Composes and sends e-mail, skipping suppressed addresses. | lib/plausible/mailer.ex, lib/plausible_web/email.ex, lib/plausible_web/mjml, lib/plausible_web/templates/email, lib/plausible/email_suppressions.ex, lib/plausible/postmark.ex | `[{"at": "lib/plausible/mailer.ex:7", "has": "def send(email)"}]` |  |  |  |  |  |  |  |
| Imports and exports service | funzionalità |  | Plausible |  | Imports from Google Analytics and CSV, exports to CSV, search terms. | lib/plausible/imported, lib/plausible/imported.ex, lib/plausible/google, lib/plausible/exports.ex, lib/plausible/s3.ex, lib/plausible/s3 | `[{"at": "lib/plausible/imported/importer.ex:162", "has": "def new_import"}]` |  |  |  |  |  |  |  |
| Background jobs | altro |  | Plausible | Container host | Jobs of Oban, by schedule or by queue, on the relational database. | lib/workers, extra/lib/plausible/workers | `[{"at": "config/runtime.exs:937", "has": "Oban.Plugins.Cron"}]` |  |  |  |  |  |  |  |
| Salt rotation | lavoro a orario |  | Background jobs |  | Every midnight. | lib/workers/rotate_salts.ex | `[{"at": "config/runtime.exs:840", "has": "RotateSalts"}]` |  |  |  |  |  |  |  |
| Email report schedule | lavoro a orario |  | Background jobs |  | Every hour. | lib/workers/schedule_email_reports.ex | `[{"at": "config/runtime.exs:842", "has": "ScheduleEmailReports"}]` |  |  |  |  |  |  |  |
| Email report sending | coda |  | Background jobs |  | Sends one weekly or monthly report. | lib/workers/send_email_report.ex | `[{"at": "lib/workers/send_email_report.ex:8", "has": "queue: :send_email_reports"}]` |  |  |  |  |  |  |  |
| Site setup emails | lavoro a orario |  | Background jobs |  | Every hour. | lib/workers/send_site_setup_emails.ex | `[{"at": "config/runtime.exs:844", "has": "SendSiteSetupEmails"}]` |  |  |  |  |  |  |  |
| Check stats emails | lavoro a orario |  | Background jobs |  | Every day at noon. | lib/workers/send_check_stats_emails.ex | `[{"at": "config/runtime.exs:846", "has": "SendCheckStatsEmails"}]` |  |  |  |  |  |  |  |
| Traffic change check | lavoro a orario |  | Background jobs |  | Every 15 minutes. | lib/workers/traffic_change_notifier.ex | `[{"at": "config/runtime.exs:848", "has": "TrafficChangeNotifier"}]` |  |  |  |  |  |  |  |
| Invitation cleaning | lavoro a orario |  | Background jobs |  | Every day at 1. | lib/workers/clean_invitations.ex | `[{"at": "config/runtime.exs:850", "has": "CleanInvitations"}]` |  |  |  |  |  |  |  |
| User session cleaning | lavoro a orario |  | Background jobs |  | Every two hours. | lib/workers/clean_user_sessions.ex | `[{"at": "config/runtime.exs:852", "has": "CleanUserSessions"}]` |  |  |  |  |  |  |  |
| Domain change expiry | lavoro a orario |  | Background jobs |  | Every two hours. | lib/workers/expire_domain_change_transitions.ex | `[{"at": "config/runtime.exs:854", "has": "ExpireDomainChangeTransitions"}]` |  |  |  |  |  |  |  |
| Location data synchronisation | lavoro a orario |  | Background jobs |  | Every midnight. | lib/workers/locations_sync.ex, lib/plausible/data_migration/locations_sync.ex, priv/data_migrations/LocationsSync | `[{"at": "config/runtime.exs:856", "has": "LocationsSync"}]` |  |  |  |  |  |  |  |
| Trial notifications | lavoro a orario |  | Background jobs |  | Every day at noon, hosted product only. | lib/workers/send_trial_notifications.ex | `[{"at": "config/runtime.exs:861", "has": "SendTrialNotifications"}]` |  |  |  |  |  |  |  |
| Usage check | lavoro a orario |  | Background jobs |  | Every day at 14, hosted product only. | lib/workers/check_usage.ex | `[{"at": "config/runtime.exs:863", "has": "CheckUsage"}]` |  |  |  |  |  |  |  |
| Annual renewal notice | lavoro a orario |  | Background jobs |  | Every day at 15, hosted product only. | lib/workers/notify_annual_renewal.ex | `[{"at": "config/runtime.exs:865", "has": "NotifyAnnualRenewal"}]` |  |  |  |  |  |  |  |
| Site lock | lavoro a orario |  | Background jobs |  | Every midnight, hosted product only. | lib/workers/lock_sites.ex | `[{"at": "config/runtime.exs:867", "has": "LockSites"}]` |  |  |  |  |  |  |  |
| Team deletion unsnooze | lavoro a orario |  | Background jobs |  | Every day at 6, hosted product only. | lib/workers/unsnooze_team_deletions.ex | `[{"at": "config/runtime.exs:870", "has": "UnsnoozeTeamDeletions"}]` |  |  |  |  |  |  |  |
| Inactive team scan | lavoro a orario |  | Background jobs |  | Every day at 7, hosted product only. | lib/workers/scan_inactive_teams.ex | `[{"at": "config/runtime.exs:872", "has": "ScanInactiveTeams"}]` |  |  |  |  |  |  |  |
| Accept traffic notice | lavoro a orario |  | Background jobs |  | Every day at 8, hosted product only. | lib/workers/accept_traffic_until_notification.ex | `[{"at": "config/runtime.exs:874", "has": "AcceptTrafficUntil"}]` |  |  |  |  |  |  |  |
| Deletion notifications | lavoro a orario |  | Background jobs |  | Every weekday at 9, hosted product only. | lib/workers/send_deletion_notifications.ex | `[{"at": "config/runtime.exs:877", "has": "SendDeletionNotifications"}]` |  |  |  |  |  |  |  |
| Team deletion execution | lavoro a orario |  | Background jobs |  | Every day at 10, hosted product only. | lib/workers/execute_team_deletions.ex | `[{"at": "config/runtime.exs:879", "has": "ExecuteTeamDeletions"}]` |  |  |  |  |  |  |  |
| Deleted stats cleaning | lavoro a orario |  | Background jobs |  | Every Tuesday at 3, hosted product only. | lib/workers/clickhouse_clean_sites.ex | `[{"at": "config/runtime.exs:881", "has": "ClickhouseCleanSites"}]` |  |  |  |  |  |  |  |
| Time on page cutoff | lavoro a orario |  | Background jobs |  | Every day at 5, hosted product only. | lib/workers/set_legacy_time_on_page_cutoff.ex | `[{"at": "config/runtime.exs:883", "has": "SetLegacyTimeOnPageCutoff"}]` |  |  |  |  |  |  |  |
| Trial prospect scoring | lavoro a orario |  | Background jobs |  | Every day at 2, hosted product only. | extra/lib/plausible/workers/score_trial_prospects.ex | `[{"at": "config/runtime.exs:885", "has": "ScoreTrialProspects"}]` |  |  |  |  |  |  |  |
| Email suppression cleaning | lavoro a orario |  | Background jobs |  | Every day at 23, hosted product only. | lib/workers/clean_email_suppressions.ex | `[{"at": "config/runtime.exs:887", "has": "CleanEmailSuppressions"}]` |  |  |  |  |  |  |  |
| Analytics import | coda |  | Background jobs |  | Runs one import and reports its outcome. | lib/workers/import_analytics.ex | `[{"at": "lib/workers/import_analytics.ex:21", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Local import cleaning | coda |  | Background jobs |  | Removes the uploaded files of a local import. | lib/workers/local_import_analytics_cleaner.ex | `[{"at": "lib/workers/local_import_analytics_cleaner.ex:6", "has": "analytics_imports"}]` |  |  |  |  |  |  |  |
| Analytics export | coda |  | Background jobs |  | Builds one CSV archive and stores it. | lib/workers/export_analytics.ex | `[{"at": "lib/workers/export_analytics.ex:26", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Export notice | coda |  | Background jobs |  | Tells the person that the archive is ready, or that it failed. | lib/workers/notify_exported_analytics.ex | `[{"at": "lib/workers/notify_exported_analytics.ex:40", "has": "deliver_now!"}]` |  |  |  |  |  |  |  |
| CDN cache purge | coda |  | Background jobs |  | Purges the cached script of a site after a change. | lib/workers/purge_cdn_cache.ex | `[{"at": "lib/workers/purge_cdn_cache.ex:25", "has": "def perform"}]` |  |  |  |  |  |  |  |
| SSO domain check | coda |  | Background jobs |  | Verifies the ownership of an SSO domain, retrying for days. | extra/lib/plausible/auth/sso/domain/verification/worker.ex, extra/lib/plausible/auth/sso/domain/verification.ex | `[{"at": "extra/lib/plausible/auth/sso/domain/verification/worker.ex:9", "has": "sso_domain_ownership_verification"}]` |  |  |  |  |  |  |  |
| Postgres database | database |  | Plausible | Postgres | Accounts, sites, configuration, billing and the jobs. | lib/plausible/repo.ex, priv/repo | `[{"at": "config/config.exs:4", "has": "Plausible.Repo"}]` |  |  |  |  |  |  |  |
| User | entità |  | Postgres database | Postgres database | A person with an account. | lib/plausible/auth/user.ex, store:postgres/users | `[{"at": "lib/plausible/auth/user.ex:31", "has": "schema \"users\""}]` |  |  |  |  |  |  |  |
| User session | entità |  | Postgres database | Postgres database | An open sign-in of a person on a device. | lib/plausible/auth/user_session.ex, store:postgres/user_sessions | `[{"at": "lib/plausible/auth/user_session.ex:18", "has": "user_sessions"}]` |  |  |  |  |  |  |  |
| Email activation code | entità |  | Postgres database | Postgres database | The code that confirms an e-mail address. | lib/plausible/auth/email_activation_code.ex, store:postgres/email_activation_codes | `[{"at": "lib/plausible/auth/email_activation_code.ex:13", "has": "email_activation_codes"}]` |  |  |  |  |  |  |  |
| Recovery code | entità |  | Postgres database | Postgres database | A single-use code in place of the second factor. | lib/plausible/auth/totp/recovery_code.ex, store:postgres/totp_recovery_codes | `[{"at": "lib/plausible/auth/totp/recovery_code.ex:16", "has": "totp_recovery_codes"}]` |  |  |  |  |  |  |  |
| API key | entità |  | Postgres database | Postgres database | A key of the Stats API or of the Sites API. | lib/plausible/auth/api_key.ex, store:postgres/api_keys | `[{"at": "lib/plausible/auth/api_key.ex:41", "has": "api_keys"}]` |  |  |  |  |  |  |  |
| Team | entità |  | Postgres database | Postgres database | The owner of sites and of a subscription. | lib/plausible/teams/team.ex, store:postgres/teams | `[{"at": "lib/plausible/teams/team.ex:48", "has": "schema \"teams\""}]` |  |  |  |  |  |  |  |
| Team membership | entità |  | Postgres database | Postgres database | The role of a person in a team, or on one site as a guest. | lib/plausible/teams/membership.ex, lib/plausible/teams/guest_membership.ex, store:postgres/team_memberships, store:postgres/guest_memberships | `[{"at": "lib/plausible/teams/membership.ex:16", "has": "team_memberships"}]` |  |  |  |  |  |  |  |
| Team invitation | entità |  | Postgres database | Postgres database | A pending invitation to a team or to a site. | lib/plausible/teams/invitation.ex, lib/plausible/teams/guest_invitation.ex, store:postgres/team_invitations, store:postgres/guest_invitations | `[{"at": "lib/plausible/teams/invitation.ex:14", "has": "team_invitations"}]` |  |  |  |  |  |  |  |
| Site transfer | entità |  | Postgres database | Postgres database | A pending transfer of a site to another owner. | lib/plausible/teams/site_transfer.ex, store:postgres/team_site_transfers | `[{"at": "lib/plausible/teams/site_transfer.ex:12", "has": "team_site_transfers"}]` |  |  |  |  |  |  |  |
| Site | entità |  | Postgres database | Postgres database | A measured website and its settings. | lib/plausible/site.ex, store:postgres/sites | `[{"at": "lib/plausible/site.ex:16", "has": "schema \"sites\""}]` |  |  |  |  |  |  |  |
| Tracker configuration | entità |  | Postgres database | Postgres database | The options of the script of a site. | lib/plausible/site/tracker_script_configuration.ex, store:postgres/tracker_script_configuration | `[{"at": "lib/plausible/site/tracker_script_configuration.ex:24", "has": "tracker_script_configuration"}]` |  |  |  |  |  |  |  |
| Goal | entità |  | Postgres database | Postgres database | An event or a page that counts as a conversion. | lib/plausible/goal.ex, store:postgres/goals | `[{"at": "lib/plausible/goal.ex:19", "has": "schema \"goals\""}]` |  |  |  |  |  |  |  |
| Funnel | entità |  | Postgres database | Postgres database | Ordered steps that visitors go through. | extra/lib/plausible/funnel.ex, extra/lib/plausible/funnel/step.ex, store:postgres/funnels, store:postgres/funnel_steps | `[{"at": "extra/lib/plausible/funnel.ex:55", "has": "schema \"funnels\""}]` |  |  |  |  |  |  |  |
| Segment | entità |  | Postgres database | Postgres database | A saved set of filters. | lib/plausible/segments/segment.ex, store:postgres/segments | `[{"at": "lib/plausible/segments/segment.ex:15", "has": "schema \"segments\""}]` |  |  |  |  |  |  |  |
| Annotation | entità |  | Postgres database | Postgres database | A note on a date of the graph. | lib/plausible/annotations/annotation.ex, store:postgres/annotations | `[{"at": "lib/plausible/annotations/annotation.ex:33", "has": "schema \"annotations\""}]` |  |  |  |  |  |  |  |
| Shared link | entità |  | Postgres database | Postgres database | A link that opens a dashboard without an account. | lib/plausible/site/shared_link.ex, store:postgres/shared_links | `[{"at": "lib/plausible/site/shared_link.ex:10", "has": "shared_links"}]` |  |  |  |  |  |  |  |
| Shield rule | entità |  | Postgres database | Postgres database | A rule that rejects traffic. | lib/plausible/shield/ip_rule.ex, lib/plausible/shield/country_rule.ex, lib/plausible/shield/page_rule.ex, lib/plausible/shield/hostname_rule.ex, store:postgres/shield_rules_ip, store:postgres/shield_rules_country, store:postgres/shield_rules_page, store:postgres/shield_rules_hostname | `[{"at": "lib/plausible/shield/ip_rule.ex:11", "has": "shield_rules_ip"}]` |  |  |  |  |  |  |  |
| Google connection | entità |  | Postgres database | Postgres database | The tokens and the Search Console property of a site. | lib/plausible/site/google_auth.ex, store:postgres/google_auth | `[{"at": "lib/plausible/site/google_auth.ex:9", "has": "google_auth"}]` |  |  |  |  |  |  |  |
| Site import | entità |  | Postgres database | Postgres database | One import, with its dates and its state. | lib/plausible/imported/site_import.ex, store:postgres/site_imports | `[{"at": "lib/plausible/imported/site_import.ex:18", "has": "site_imports"}]` |  |  |  |  |  |  |  |
| Report subscription | entità |  | Postgres database | Postgres database | Recipients of the weekly or monthly report of a site. | lib/plausible/site/weekly_report.ex, lib/plausible/site/monthly_report.ex, store:postgres/weekly_reports, store:postgres/monthly_reports | `[{"at": "lib/plausible/site/weekly_report.ex:5", "has": "weekly_reports"}]` |  |  |  |  |  |  |  |
| Traffic alert | entità |  | Postgres database | Postgres database | Threshold and recipients of an alert on a spike or a drop. | lib/plausible/site/traffic_change_notification.ex, store:postgres/spike_notifications | `[{"at": "lib/plausible/site/traffic_change_notification.ex:9", "has": "spike_notifications"}]` |  |  |  |  |  |  |  |
| Plan subscription | entità |  | Postgres database | Postgres database | The subscription of a team. | lib/plausible/billing/paddle_classic/subscription.ex, lib/plausible/billing/subscription.ex, lib/plausible/billing/paddle_billing/subscription.ex, store:postgres/subscriptions, store:postgres/all_subscriptions, store:postgres/billing_subscriptions | `[{"at": "lib/plausible/billing/paddle_classic/subscription.ex:28", "has": "schema \"subscriptions\""}]` |  |  |  |  |  |  |  |
| Enterprise plan | entità |  | Postgres database | Postgres database | A custom plan of a team. | lib/plausible/billing/enterprise_plan.ex, store:postgres/enterprise_plans | `[{"at": "lib/plausible/billing/enterprise_plan.ex:18", "has": "enterprise_plans"}]` |  |  |  |  |  |  |  |
| SSO integration | entità |  | Postgres database | Postgres database | The identity provider of a team. | extra/lib/plausible/auth/sso/integration.ex, store:postgres/sso_integrations | `[{"at": "extra/lib/plausible/auth/sso/integration.ex:25", "has": "sso_integrations"}]` |  |  |  |  |  |  |  |
| SSO domain | entità |  | Postgres database | Postgres database | A domain whose addresses sign in through the identity provider. | extra/lib/plausible/auth/sso/domain.ex, store:postgres/sso_domains | `[{"at": "extra/lib/plausible/auth/sso/domain.ex:34", "has": "sso_domains"}]` |  |  |  |  |  |  |  |
| OAuth grant | entità |  | Postgres database | Postgres database | The access given to an application, with the hashes of its tokens, and the code that precedes it. | lib/plausible/oauth/grant.ex, lib/plausible/oauth/authorization_code.ex, store:postgres/oauth_grants, store:postgres/oauth_authorization_codes | `[{"at": "lib/plausible/oauth/grant.ex:36", "has": "oauth_grants"}]` |  |  |  |  |  |  |  |
| Plugins API token | entità |  | Postgres database | Postgres database | The token of a plugin for one site. | lib/plausible/plugins/api/token.ex, store:postgres/plugins_api_tokens | `[{"at": "lib/plausible/plugins/api/token.ex:22", "has": "plugins_api_tokens"}]` |  |  |  |  |  |  |  |
| Email suppression | entità |  | Postgres database | Postgres database | An address that receives no more e-mail. | lib/plausible/email_suppression.ex, store:postgres/email_suppressions | `[{"at": "lib/plausible/email_suppression.ex:25", "has": "email_suppressions"}]` |  |  |  |  |  |  |  |
| Audit entry | entità |  | Postgres database | Postgres database | A recorded change of sensitive data. | extra/lib/plausible/audit/entry.ex, store:postgres/audit_entries | `[{"at": "extra/lib/plausible/audit/entry.ex:21", "has": "audit_entries"}]` |  |  |  |  |  |  |  |
| Salt | entità |  | Postgres database | Postgres database | The random value of a day, deleted after two days. | lib/plausible/session/salts.ex, store:postgres/salts | `[{"at": "lib/plausible/session/salts.ex:86", "has": "\"salts\""}]` |  |  |  |  |  |  |  |
| Pending stats deletion | entità |  | Postgres database | Postgres database | A deleted site whose statistics wait to be removed. | lib/plausible/pending_stats_deletion.ex, store:postgres/pending_stats_deletions | `[{"at": "lib/plausible/pending_stats_deletion.ex:12", "has": "pending_stats_deletions"}]` |  |  |  |  |  |  |  |
| Team deletion schedule | entità |  | Postgres database | Postgres database | The planned deletion of an inactive team. | lib/plausible/team_deletion_schedule.ex, lib/plausible/team_deletion_schedules.ex, lib/plausible/teams/deletion_schedule.ex, store:postgres/team_deletion_schedules | `[{"at": "lib/plausible/team_deletion_schedule.ex:19", "has": "team_deletion_schedules"}]` |  |  |  |  |  |  |  |
| Trial prospect | entità |  | Postgres database | Postgres database | The score of a team on trial. | extra/lib/plausible/customer_support/trial_prospect.ex, store:postgres/trial_prospects | `[{"at": "extra/lib/plausible/customer_support/trial_prospect.ex:11", "has": "trial_prospects"}]` |  |  |  |  |  |  |  |
| Help Scout mapping | entità |  | Postgres database | Postgres database | The address of a Help Scout customer, and the encrypted token of its API. | extra/lib/plausible/help_scout.ex::set_customer_mapping, store:postgres/help_scout_mappings, store:postgres/help_scout_credentials | `[{"at": "extra/lib/plausible/help_scout.ex:499", "has": "help_scout_credentials"}]` |  |  |  |  |  |  |  |
| ClickHouse database | database |  | Plausible | ClickHouse | Events, visits, imported statistics and counters. | lib/plausible/clickhouse_repo.ex, lib/plausible/ingest_repo.ex, lib/plausible/async_insert_repo.ex, lib/plausible/deletion_repo.ex, priv/ingest_repo | `[{"at": "config/config.exs:4", "has": "Plausible.IngestRepo"}]` |  |  |  |  |  |  |  |
| Event | entità |  | ClickHouse database | ClickHouse database | A pageview, a custom event or an engagement. | lib/plausible/clickhouse_event_v2.ex, store:clickhouse/events_v2 | `[{"at": "lib/plausible/clickhouse_event_v2.ex:10", "has": "events_v2"}]` |  |  |  |  |  |  |  |
| Visit | entità |  | ClickHouse database | ClickHouse database | A session of a visitor. | lib/plausible/clickhouse_session_v2.ex, store:clickhouse/sessions_v2 | `[{"at": "lib/plausible/clickhouse_session_v2.ex:36", "has": "sessions_v2"}]` |  |  |  |  |  |  |  |
| Imported statistics | entità |  | ClickHouse database | ClickHouse database | Daily figures imported from elsewhere, in ten tables. | lib/plausible/imported/visitor.ex, lib/plausible/imported/source.ex, lib/plausible/imported/page.ex, store:clickhouse/imported_visitors, store:clickhouse/imported_sources, store:clickhouse/imported_pages | `[{"at": "lib/plausible/imported/visitor.ex:6", "has": "imported_visitors"}]` |  |  |  |  |  |  |  |
| Ingest counter | entità |  | ClickHouse database | ClickHouse database | Accepted and dropped events of a site. | lib/plausible/ingestion/counters/record.ex, store:clickhouse/ingest_counters | `[{"at": "lib/plausible/ingestion/counters/record.ex:10", "has": "ingest_counters"}]` |  |  |  |  |  |  |  |
| Location data | entità |  | ClickHouse database | ClickHouse database | Names of countries, regions and cities. | lib/plausible/clickhouse_location_data.ex, store:clickhouse/location_data | `[{"at": "lib/plausible/clickhouse_location_data.ex:11", "has": "location_data"}]` |  |  |  |  |  |  |  |
| Server runtime | altro |  | Plausible | Container host | Start of the server, its configuration, the caches, the telemetry and the release. | lib/plausible, lib/plausible/application.ex, lib/plausible_release.ex, lib/plausible.ex, lib/ip, lib/sentry_filter.ex, lib/oban_error_reporter.ex, extra/lib/license.ex, extra/lib/plausible, config, rel, Dockerfile, mix.exs, priv/ua_inspector, priv/ref_inspector, priv/ip, priv/data_migrations | `[{"at": "lib/plausible/application.ex:11", "has": "def start"}]` |  |  |  |  |  |  |  |
| Cache warmer | funzionalità |  | Server runtime |  | Refreshes the caches of sites, rules, scripts and sampling from the databases. | lib/plausible/cache, lib/plausible/cache.ex | `[{"at": "lib/plausible/cache/warmer.ex:78", "has": "handle_cycle"}]` |  |  |  |  |  |  |  |
| Telemetry | funzionalità |  | Server runtime |  | Errors, traces and metrics. | lib/plausible/telemetry, lib/plausible/prom_ex, lib/plausible/prom_ex.ex, lib/plausible/open_telemetry, lib/plausible/open_telemetry.ex, lib/plausible/sentry, lib/plausible/request_logger.ex | `[{"at": "lib/plausible/application.ex:392", "has": "setup_opentelemetry"}]` |  |  |  |  |  |  |  |
| Geolocation | funzionalità |  | Server runtime |  | Place of an address, from a local database. | lib/plausible/geo.ex | `[{"at": "lib/plausible/geo.ex:192", "has": ":locus.lookup"}]` |  |  |  |  |  |  |  |
| Migrations | funzionalità |  | Server runtime |  | Creation and migration of both databases from the release. | lib/plausible_release.ex, rel/overlays, priv/repo/migrations, priv/ingest_repo/migrations, lib/plausible/data_migration, lib/plausible/migration_utils.ex | `[{"at": "rel/overlays/migrate.sh:6", "has": "interweave_migrate"}]` |  |  |  |  |  |  |  |
| Data folder | filesystem |  | Server runtime | Container host | DATA_DIR: local exports and imports, the sockets of the session transfer, certificates and downloaded databases. | lib/plausible/exports.ex::get_local_export, lib/plausible/imported/csv_importer.ex::local_dir, lib/plausible/session/transfer.ex | `[{"at": "config/runtime.exs:296", "has": "DEFAULT_DATA_DIR"}]` |  |  |  |  |  |  |  |
| Geolocation database | filesystem |  | Server runtime | Container host | The .mmdb file read at start: the country database of the build, a file of the operator, or a downloaded one. | lib/mix/tasks/download_country_database.ex | `[{"at": "config/runtime.exs:285", "has": "dbip-country.mmdb.gz"}]` |  |  |  |  |  |  |  |
| Compiled tracker scripts | filesystem |  | Server runtime | Container host | The variants the compiler writes and the server serves. | priv/tracker | `[{"at": "lib/plausible_web/plugs/tracker_plug.ex:100", "has": "priv/tracker/js/"}]` |  |  |  |  |  |  |  |
| Tests and tooling | altro |  | Plausible |  | Test suites, fixtures, workflows, development services and tasks. | test, e2e, fixture, extra/fixture, Makefile, .github, lib/mix | `[{"at": "Makefile:12", "has": "install:"}]` |  |  |  |  |  |  |  |
| Dashboard end-to-end suite | altro |  | Tests and tooling | Browser | Playwright tests of the web app, with routes that only the e2e_test environment has. | e2e, test/support/dev/controllers/e2e_controller.ex | `[{"at": "e2e/playwright.config.ts:74", "has": "mix phx.server"}]` |  |  |  |  |  |  | POST /e2e-tests/stats, POST /e2e-tests/funnel, GET /e2e-tests/funnel, POST /e2e-tests/goal, PUT /e2e-tests/verification |
| Server test suite | altro |  | Tests and tooling |  | ExUnit tests of both editions. | test/plausible, test/plausible_web, test/workers, test/support, test/test_helper.exs | `[{"at": "test/test_helper.exs:35", "has": "case Mix.env()"}]` |  |  |  |  |  |  |  |
| Load test | altro |  | Tests and tooling |  | A k6 script that sends events. | test/load | `[{"at": "Makefile:118", "has": "k6 run"}]` |  |  |  |  |  |  |  |
| Reachability checks | altro |  | Tests and tooling |  | Checks of the hosted product, declared with Terraform. | test/e2e | `[{"at": "test/e2e/main.tf:298", "has": "reachability"}]` |  |  |  |  |  |  |  |
| Workflows | altro |  | Tests and tooling |  | Continuous integration and releases. | .github/workflows | `[{"at": ".github/workflows/elixir.yml:22", "has": "jobs:"}]` |  |  |  |  |  |  |  |
| Development services | altro |  | Tests and tooling |  | Containers of the databases, the object storage, the headless browser, the identity provider and the name server. | Makefile, extra/fixture | `[{"at": "Makefile:44", "has": "postgres:"}]` |  |  |  |  |  |  |  |

## 4. Flows

### Registration of an account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Registration, Friendly Captcha, User, Sign in |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the registration form |

**Effects**

| node | what |
| --- | --- |
| User | account created |
| Sign in | sign-in submitted with the new account |
| Friendly Captcha | answer checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Registration | name, e-mail and password | attiva | lib/plausible_web/live/register_form.ex:86 | phx-submit="register" |
| 2 | Registration | Friendly Captcha | captcha answer | chiama | lib/plausible_web/live/register_form.ex:263 | Captcha.verify |
| 3 | Registration | User | new user | scrive | lib/plausible_web/live/register_form.ex:322 | Repo.insert(user) |
| 4 | Registration | Sign in | credentials of the new user | attiva | lib/plausible_web/live/register_form.ex:83 | ~p"/login" |

### Activation of the e-mail address

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Activation, Session authentication, Email activation code, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | code submitted or requested |

**Effects**

| node | what |
| --- | --- |
| Email activation code | code created or consumed, address verified |
| Mailer | code sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Activation | received code or request of a code | attiva | lib/plausible_web/templates/auth/activate.html.heex:17 | action={@form_submit_url} |
| 2 | Activation | Session authentication | code to verify or request of a new one | chiama | lib/plausible_web/controllers/auth_controller.ex:119 | verify_code |
| 3 | Session authentication | Email activation code | new code, or its removal after use | scrive | lib/plausible/auth/email_verification.ex:29 | Repo.insert! |
| 4 | Session authentication | Mailer | e-mail with the code | chiama | lib/plausible/auth/email_verification.ex:42 | Plausible.Mailer.send |

### Sign-in with password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Sign in, Session authentication, User, User session, Two-factor verification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the sign-in form |

**Effects**

| node | what |
| --- | --- |
| User session | session opened |
| User | credentials compared |
| Two-factor verification | second step asked where it is enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Sign in | e-mail and password | attiva | lib/plausible_web/router.ex:476 | post "/login" |
| 2 | Sign in | Session authentication | credentials | chiama | lib/plausible_web/controllers/auth_controller.ex:287 | check_password |
| 3 | User | Session authentication | password hash | legge | lib/plausible/auth/auth.ex:201 | Repo.one(query) |
| 4 | Session authentication | User session | new session | scrive | lib/plausible/auth/user_sessions.ex:139 | Repo.insert! |
| 5 | Sign in | Two-factor verification | user waiting for the second step | attiva | lib/plausible_web/controllers/auth_controller.ex:347 | /2fa/verify |

### Sign-in with second factor

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Two-factor verification, Session authentication, User, Recovery code, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the code |

**Effects**

| node | what |
| --- | --- |
| User session | session opened |
| User | code marked as used |
| Recovery code | recovery code consumed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Two-factor verification | code or recovery code | attiva | lib/plausible_web/templates/auth/verify_2fa.html.heex:8 | /2fa/verify |
| 2 | Two-factor verification | Session authentication | code | chiama | lib/plausible_web/controllers/auth_controller.ex:501 | TOTP.validate_code |
| 3 | Session authentication | User | time of the last accepted code | scrive | lib/plausible/auth/totp.ex:382 | Repo.update! |
| 4 | Session authentication | Recovery code | used recovery code removed | scrive | lib/plausible/auth/totp.ex:275 | Repo.delete!(matching_code) |
| 5 | Session authentication | User session | new session | scrive | lib/plausible_web/user_auth.ex:26 | UserSessions.create! |

### Setup of the second factor

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Security, Two-factor setup, Session authentication, User, Recovery code, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | request to enable the second factor |

**Effects**

| node | what |
| --- | --- |
| User | second factor enabled |
| Recovery code | recovery codes stored |
| Mailer | notice sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Security | request to enable | attiva | lib/plausible_web/live/two_factor_settings.ex:148 | /2fa/setup/initiate |
| 2 | Security | Two-factor setup | start of the setup | attiva | lib/plausible_web/live/two_factor_settings.ex:148 | /2fa/setup/initiate |
| 3 | Two-factor setup | Session authentication | first code | chiama | lib/plausible_web/controllers/auth_controller.ex:427 | TOTP.enable |
| 4 | Session authentication | User | encrypted secret and state of the second factor | scrive | lib/plausible/auth/totp.ex:125 | Repo.update! |
| 5 | Session authentication | Recovery code | hashed recovery codes | scrive | lib/plausible/auth/totp.ex:243 | insert_all(TOTP.RecoveryCode |
| 6 | Session authentication | Mailer | notice of the change | chiama | lib/plausible/auth/totp.ex:167 | Plausible.Mailer.send |

### Reset of a forgotten password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Password reset, Friendly Captcha, Mailer, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | request of a reset |

**Effects**

| node | what |
| --- | --- |
| User | password changed |
| Mailer | link sent |
| Friendly Captcha | answer checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Password reset | e-mail, then new password | attiva | lib/plausible_web/templates/auth/password_reset_request_form.html.heex:9 | /password/request-reset |
| 2 | Password reset | Friendly Captcha | captcha answer | chiama | lib/plausible_web/controllers/auth_controller.ex:183 | Captcha.verify |
| 3 | Password reset | Mailer | signed reset link | chiama | lib/plausible_web/controllers/auth_controller.ex:189 | deliver_later |
| 4 | Password reset | User | new password hash | scrive | lib/plausible_web/live/reset_password_form.ex:86 | Repo.update(changeset) |

### Sign-in through the identity provider

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Single Sign-On, SSO domain, SSO integration, SAML identity provider, Accounts and teams, User, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | e-mail submitted on the Single Sign-On page |

**Effects**

| node | what |
| --- | --- |
| User session | session opened |
| User | user provisioned |
| SSO domain | domain found |
| SSO integration | configuration read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Single Sign-On | e-mail | attiva | extra/lib/plausible_web/templates/sso/login_form.html.heex:13 | /sso/login |
| 2 | SSO domain | Single Sign-On | domain of the address | legge | extra/lib/plausible_web/controllers/sso_controller.ex:34 | SSO.Domains.lookup |
| 3 | SSO integration | Single Sign-On | configuration of the identity provider | legge | extra/lib/plausible_web/sso/real_saml_adapter.ex:18 | SSO.get_integration |
| 4 | Single Sign-On | SAML identity provider | authentication request | attiva | extra/lib/plausible_web/sso/real_saml_adapter.ex:49 | redirect(external: url) |
| 5 | SAML identity provider | Single Sign-On | signed assertion | chiama | lib/plausible_web/router.ex:234 | saml_consume |
| 6 | Single Sign-On | Accounts and teams | verified identity | chiama | extra/lib/plausible_web/sso/real_saml_adapter.ex:109 | log_in_user(conn, identity |
| 7 | Accounts and teams | User | provisioned user | scrive | extra/lib/plausible/auth/sso.ex:486 | insert_with_audit |
| 8 | Single Sign-On | User session | session with the expiry of the identity | scrive | lib/plausible_web/user_auth.ex:40 | timeout_at: identity.expires_at |

### Configuration of single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, SSO settings, Accounts and teams, SSO integration, SSO domain, Audit entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | change in the SSO settings |

**Effects**

| node | what |
| --- | --- |
| SSO integration | identity provider saved |
| SSO domain | domain added |
| Audit entry | change recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | SSO settings | identity provider, domain, policy | attiva | extra/lib/plausible_web/live/sso_management.ex:469 | update-integration |
| 2 | SSO settings | Accounts and teams | changes | chiama | extra/lib/plausible_web/live/sso_management.ex:471 | SSO.update_integration |
| 3 | Accounts and teams | SSO integration | configuration | scrive | extra/lib/plausible/auth/sso.ex:74 | update_with_audit |
| 4 | Accounts and teams | SSO domain | new domain | scrive | extra/lib/plausible/auth/sso/domains.ex:20 | insert_with_audit |
| 5 | Accounts and teams | Audit entry | record of the change | scrive | extra/lib/plausible/audit/entry.ex:78 | Repo.insert!(entry) |

### Verification of an SSO domain

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | SSO settings, SSO domain check, Customer website, DNS resolver, SSO domain, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | SSO settings | request of verification |

**Effects**

| node | what |
| --- | --- |
| SSO domain | domain verified or failed |
| Mailer | notice sent |
| Customer website | page read |
| DNS resolver | record read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SSO settings | SSO domain check | domain to verify | attiva | extra/lib/plausible_web/live/sso_management.ex:509 | start_verification |
| 2 | SSO domain check | Customer website | request of the verification file or page | chiama | extra/lib/plausible/auth/sso/domain/verification.ex:121 | Req.request |
| 3 | SSO domain check | DNS resolver | request of the TXT record | chiama | extra/lib/plausible/auth/sso/domain/verification.ex:98 | :inet_res.lookup |
| 4 | SSO domain check | SSO domain | outcome | scrive | extra/lib/plausible/auth/sso/domain/verification/worker.ex:64 | SSO.Domains.verify |
| 5 | SSO domain check | Mailer | notice of success or failure | chiama | extra/lib/plausible/auth/sso/domain/verification/worker.ex:105 | Plausible.Mailer.send |

### Authorization of an application

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | MCP client, Authorize application, Team member, OAuth server, OAuth grant |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP client | GET /login/oauth/authorize |
| controllo dell'interfaccia | Team member | consent |

**Effects**

| node | what |
| --- | --- |
| OAuth grant | code stored |
| MCP client | code received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | Authorize application | authorization request | attiva | lib/plausible_web/router.ex:505 | authorize_form |
| 2 | Authorize application | MCP client | request of the client metadata document | chiama | lib/plausible/oauth/cimd.ex:73 | Plausible.SSRF.get |
| 3 | Team member | Authorize application | consent or refusal | attiva | lib/plausible_web/templates/auth/oauth_authorize.html.heex:29 | /login/oauth/authorize |
| 4 | Authorize application | OAuth server | approved request | chiama | lib/plausible_web/controllers/oauth/authorize_controller.ex:88 | create_authorization_code |
| 5 | OAuth server | OAuth grant | authorization code | scrive | lib/plausible/oauth.ex:82 | Repo.insert(changeset) |
| 6 | Authorize application | MCP client | authorization code | trasferisce | lib/plausible_web/controllers/oauth/authorize_controller.ex:89 | redirect_back(conn, request, code: code) |

### Exchange of an OAuth token

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | MCP client, OAuth server, OAuth grant |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP client | POST /login/oauth/token |

**Effects**

| node | what |
| --- | --- |
| OAuth grant | grant stored or rotated |
| MCP client | tokens received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | OAuth server | code with its verifier, or refresh token | chiama | lib/plausible_web/router.ex:511 | TokenController, :token |
| 2 | OAuth server | OAuth grant | grant with the hashes of the tokens | scrive | lib/plausible/oauth.ex:167 | Repo.insert(changeset) |
| 3 | OAuth server | MCP client | access and refresh tokens | trasferisce | lib/plausible_web/controllers/oauth/token_controller.ex:39 | OAuth.issue_token |

### Creation of an API key

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, API keys, Session authentication, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the new key form |

**Effects**

| node | what |
| --- | --- |
| API key | key stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | API keys | name and type of the key | attiva | lib/plausible_web/templates/settings/new_api_key.html.heex:5 | /settings/api-keys |
| 2 | API keys | Session authentication | new key | chiama | lib/plausible_web/controllers/settings_controller.ex:201 | api_key_fn.(current_user |
| 3 | Session authentication | API key | hash of the key | scrive | lib/plausible/auth/auth.ex:342 | Repo.insert(changeset) |

### Change of password or e-mail

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Security, User, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | change on the Security page |

**Effects**

| node | what |
| --- | --- |
| User | credentials changed |
| User session | session closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Security | new password or e-mail | attiva | lib/plausible_web/templates/settings/security.html.heex:65 | /settings/security/password |
| 2 | Security | User | changed credentials | scrive | lib/plausible_web/controllers/settings_controller.ex:354 | Repo.update(changes) |
| 3 | Security | User session | other sessions closed | scrive | lib/plausible_web/controllers/settings_controller.ex:401 | UserSessions.revoke_all |

### Recording of a visitor event

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Site visitor, Tracker script, Event endpoint, Site gate, Event pipeline, Shield rule cache, Geolocation, Salt keeper, Session store, Session buffer, Event buffer, Visit, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | a page is opened or an action is made on a tracked website |

**Effects**

| node | what |
| --- | --- |
| Event | event stored |
| Visit | visit stored |
| Site gate | event allowed or denied |
| Shield rule cache | rules applied |
| Geolocation | place found |
| Salt keeper | salts read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Tracker script | visited page or action | attiva | tracker/src/track.js:9 | export function track |
| 2 | Tracker script | Event endpoint | event of the page | chiama | tracker/src/networking.js:24 | fetch(endpoint |
| 3 | Event endpoint | Event pipeline | validated request | chiama | lib/plausible_web/controllers/api/external_controller.ex:16 | build_and_buffer |
| 4 | Event pipeline | Site gate | domain to allow | chiama | lib/plausible/ingestion/event.ex:70 | GateKeeper.check |
| 5 | Shield rule cache | Event pipeline | address, page, hostname and country to check | legge | lib/plausible/ingestion/event.ex:240 | Plausible.Shields.ip_blocked? |
| 6 | Event pipeline | Geolocation | address to locate | chiama | lib/plausible/ingestion/event.ex:343 | Geolocation.lookup |
| 7 | Salt keeper | Event pipeline | current and previous salts | legge | lib/plausible/ingestion/event.ex:397 | Salts.fetch |
| 8 | Event pipeline | Session store | event of the visitor | chiama | lib/plausible/ingestion/persistor/embedded.ex:19 | CacheStore.on_event |
| 9 | Session store | Session buffer | new or updated visit | scrive | lib/plausible/session/cache_store.ex:63 | buffer_insert |
| 10 | Event pipeline | Event buffer | event merged with its visit | scrive | lib/plausible/ingestion/persistor/embedded.ex:35 | event_write_buffer_insert |
| 11 | Session buffer | Visit | batch of visits | scrive | lib/plausible/ingestion/write_buffer.ex:105 | IngestRepo.query! |
| 12 | Event buffer | Event | batch of events | scrive | lib/plausible/ingestion/write_buffer.ex:105 | IngestRepo.query! |

### Delivery of the tracker script

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer website, Tracker delivery, Tracker configuration, Compiled tracker scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Customer website | GET /js/pa-<id>.js or a legacy variant |

**Effects**

| node | what |
| --- | --- |
| Customer website | script loaded |
| Tracker configuration | options read |
| Compiled tracker scripts | script read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer website | Tracker delivery | request of the script of the site | chiama | lib/plausible_web/plugs/tracker_plug.ex:43 | /js/pa- |
| 2 | Tracker configuration | Tracker delivery | options of the site | legge | lib/plausible_web/tracker.ex:201 | Plausible.Repo.one() |
| 3 | Compiled tracker scripts | Tracker delivery | compiled script | legge | lib/plausible_web/tracker.ex:15 | File.read!(path) |
| 4 | Tracker delivery | Customer website | script with the options of the site | trasferisce | lib/plausible_web/plugs/tracker_plug.ex:82 | send_resp(200, script_tag) |

### Opening of a dashboard

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Guest, Dashboard page, Session authentication, Site, Visitors graph |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | opening of a site |
| controllo dell'interfaccia | Guest | opening of a site |

**Effects**

| node | what |
| --- | --- |
| Visitors graph | dashboard shown |
| Site | access checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Dashboard page | domain of the site | attiva | lib/plausible_web/router.ex:777 | StatsController, :stats |
| 2 | Guest | Dashboard page | domain of the site | attiva | lib/plausible_web/router.ex:777 | StatsController, :stats |
| 3 | Dashboard page | Session authentication | person and site to authorize | chiama | lib/plausible_web/plugs/authorize_site_access.ex:83 | get_site_with_role |
| 4 | Site | Session authentication | site of the domain | legge | lib/plausible_web/plugs/authorize_site_access.ex:177 | Repo.get_by(Plausible.Site |
| 5 | Dashboard page | Visitors graph | settings of the site for the application | attiva | assets/js/dashboard.tsx:36 | parseSiteFromDataset |

### Query of a report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Visitors graph, Sources, Pages, Locations, Devices, Behaviors, Details view, Dashboard statistics, Stats engine, Event, Visit, Imported statistics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | choice of a report, a period or a filter |

**Effects**

| node | what |
| --- | --- |
| Event | figures read and shown |
| Visit | figures read and shown |
| Imported statistics | figures read and shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Visitors graph | period and filters | attiva | assets/js/dashboard/stats/graph/fetch-top-stats.ts:36 | useQueryApi |
| 2 | Team member | Sources | chosen report | attiva | assets/js/dashboard/router.tsx:63 | sourcesRoute |
| 3 | Team member | Pages | chosen report | attiva | assets/js/dashboard/router.tsx:103 | topPagesRoute |
| 4 | Team member | Locations | chosen report | attiva | assets/js/dashboard/stats/locations/map.tsx:51 | useQueryApi |
| 5 | Team member | Devices | chosen report | attiva | assets/js/dashboard/router.tsx:158 | browsersRoute |
| 6 | Team member | Behaviors | chosen report | attiva | assets/js/dashboard/router.tsx:190 | conversionsRoute |
| 7 | Team member | Details view | search and page of a table | attiva | assets/js/dashboard/hooks/use-query-api.ts:172 | pageParam |
| 8 | Visitors graph | Dashboard statistics | query | chiama | assets/js/dashboard/api.ts:176 | await fetch |
| 9 | Sources | Dashboard statistics | query | chiama | assets/js/dashboard/stats/reports/index-breakdown.tsx:94 | useQueryApi |
| 10 | Pages | Dashboard statistics | query | chiama | assets/js/dashboard/stats/reports/index-breakdown.tsx:94 | useQueryApi |
| 11 | Locations | Dashboard statistics | query | chiama | assets/js/dashboard/stats/locations/map.tsx:51 | useQueryApi |
| 12 | Devices | Dashboard statistics | query | chiama | assets/js/dashboard/stats/reports/index-breakdown.tsx:94 | useQueryApi |
| 13 | Behaviors | Dashboard statistics | query | chiama | assets/js/dashboard/stats/reports/index-breakdown.tsx:94 | useQueryApi |
| 14 | Details view | Dashboard statistics | paginated query | chiama | assets/js/dashboard/hooks/use-query-api.ts:172 | queryFn |
| 15 | Dashboard statistics | Stats engine | parsed query | chiama | lib/plausible_web/controllers/api/stats_controller.ex:34 | Plausible.Stats.query |
| 16 | Event | Stats engine | aggregated events | legge | lib/plausible/stats/query/runner.ex:147 | ClickhouseRepo.all |
| 17 | Visit | Stats engine | aggregated visits | legge | lib/plausible/stats/query/runner.ex:147 | ClickhouseRepo.all |
| 18 | Imported statistics | Stats engine | imported figures | legge | lib/plausible/stats/query/runner.ex:147 | ClickhouseRepo.all |

### Count of current visitors

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitors graph, Dashboard statistics, Stats engine, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Visitors graph | periodic refresh while the dashboard is open |

**Effects**

| node | what |
| --- | --- |
| Event | count read and shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitors graph | Dashboard statistics | site | chiama | assets/js/dashboard/current-visitors-context.tsx:26 | current-visitors |
| 2 | Dashboard statistics | Stats engine | site | chiama | lib/plausible_web/controllers/api/stats_controller.ex:304 | Stats.current_visitors |
| 3 | Event | Stats engine | visitors of the last five minutes | legge | lib/plausible/stats/current_visitors.ex:16 | ClickhouseRepo.one |

### Suggestion of filter values

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Filters and segments, Dashboard statistics, Stats engine, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | text typed in a filter |

**Effects**

| node | what |
| --- | --- |
| Event | values read and shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Filters and segments | typed text | attiva | assets/js/dashboard/components/combobox.tsx:70 | fetchSuggestions |
| 2 | Filters and segments | Dashboard statistics | filter and text | chiama | assets/js/dashboard/util/fetch-suggestions.ts:25 | api.get |
| 3 | Dashboard statistics | Stats engine | filter and text | chiama | lib/plausible_web/controllers/api/stats_controller.ex:322 | filter_suggestions |
| 4 | Event | Stats engine | matching values | legge | lib/plausible/stats/filter_suggestions.ex:28 | ClickhouseRepo.all |

### Save of a segment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Filters and segments, Segments API, Site configuration, Segment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | save, change or removal of a segment |

**Effects**

| node | what |
| --- | --- |
| Segment | segment stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Filters and segments | name, type and filters | attiva | assets/js/dashboard/segments/routeless-segment-modals.tsx:77 | createSegment.mutate |
| 2 | Filters and segments | Segments API | segment | chiama | assets/js/dashboard/segments/use-segment-mutations.ts:40 | /segments |
| 3 | Segments API | Site configuration | segment | chiama | lib/plausible_web/controllers/api/internal/segments_controller.ex:22 | Segments.insert_one |
| 4 | Site configuration | Segment | segment | scrive | lib/plausible/segments/segments.ex:166 | Repo.insert!() |

### Save of an annotation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Annotations, Annotations API, Site configuration, Annotation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | save, change or removal of an annotation |

**Effects**

| node | what |
| --- | --- |
| Annotation | annotation stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Annotations | note and date | attiva | assets/js/dashboard/annotations/routeless-annotations-modals.tsx:182 | createAnnotation.mutate |
| 2 | Annotations | Annotations API | annotation | chiama | assets/js/dashboard/annotations/routeless-annotations-modals.tsx:95 | /annotations |
| 3 | Annotations API | Site configuration | annotation | chiama | lib/plausible_web/controllers/api/internal/annotations_controller.ex:75 | Annotations.insert_one |
| 4 | Site configuration | Annotation | annotation | scrive | lib/plausible/annotations/annotations.ex:114 | Repo.insert(changeset) |

### Analysis of a funnel

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Funnels, Dashboard statistics, Stats engine, Funnel, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | choice of a funnel |

**Effects**

| node | what |
| --- | --- |
| Event | conversion read and shown |
| Funnel | steps read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Funnels | chosen funnel | attiva | assets/js/dashboard/extra/funnel/index.tsx:491 | api.get |
| 2 | Funnels | Dashboard statistics | funnel and filters | chiama | assets/js/dashboard/extra/funnel/index.tsx:492 | funnels |
| 3 | Dashboard statistics | Stats engine | funnel and query | chiama | lib/plausible_web/controllers/api/stats_controller.ex:202 | Stats.funnel |
| 4 | Funnel | Stats engine | steps | legge | extra/lib/plausible/funnels.ex:151 | Repo.one() |
| 5 | Event | Stats engine | visitors at each step | legge | extra/lib/plausible/stats/funnel.ex:159 | ClickhouseRepo.all |

### Exploration of visitor journeys

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Exploration, Dashboard statistics, Stats engine, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | choice of a step |

**Effects**

| node | what |
| --- | --- |
| Event | next steps read and shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Exploration | chosen steps | attiva | assets/js/dashboard/extra/exploration/exploration-state.ts:84 | api.post |
| 2 | Exploration | Dashboard statistics | journey so far | chiama | assets/js/dashboard/extra/exploration/exploration-state.ts:85 | next-with-funnel |
| 3 | Dashboard statistics | Stats engine | journey and query | chiama | lib/plausible_web/controllers/api/stats_controller.ex:131 | exploration_next_with_funnel |
| 4 | Event | Stats engine | next steps of the visitors | legge | extra/lib/plausible/stats/exploration.ex:73 | ClickhouseRepo.all |

### Download of the dashboard figures

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Dashboard page, Dashboard statistics, Stats engine, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | request of the export |

**Effects**

| node | what |
| --- | --- |
| Event | figures read and downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Dashboard page | request of the files | attiva | assets/js/dashboard/stats/csv-export/csv-export.tsx:68 | api.csvExport |
| 2 | Dashboard page | Dashboard statistics | queries of the reports | chiama | assets/js/dashboard/api.ts:199 | await fetch |
| 3 | Dashboard statistics | Stats engine | queries of the reports | chiama | lib/plausible_web/controllers/api/stats_controller.ex:40 | def csv_export |
| 4 | Event | Stats engine | figures of each report | legge | lib/plausible/stats/dashboard/csv_export.ex:37 | parallel_tasks |

### Visit of a shared dashboard

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shared link viewer, Shared link dashboard, Shared link, Visitors graph |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shared link viewer | opening of the link |

**Effects**

| node | what |
| --- | --- |
| Visitors graph | dashboard shown |
| Shared link | link checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shared link viewer | Shared link dashboard | link and, where asked, password | attiva | lib/plausible_web/router.ex:531 | shared_link |
| 2 | Shared link | Shared link dashboard | link of the slug | legge | lib/plausible_web/controllers/stats_controller.ex:256 | Repo.one(link_query) |
| 3 | Shared link dashboard | Visitors graph | site and authorization of the link | attiva | assets/js/dashboard.tsx:38 | sharedLinkAuth |

### Creation of a site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, New site, Site configuration, Team, Site, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the new site form |

**Effects**

| node | what |
| --- | --- |
| Site | site created |
| Team | team created or its trial started |
| Mailer | welcome sent for the first site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | New site | domain and time zone | attiva | lib/plausible_web/components/site/new_site_form.ex:22 | action={@form_submit_url} |
| 2 | New site | Site configuration | new site | chiama | lib/plausible_web/controllers/site_controller.ex:41 | Sites.create |
| 3 | Site configuration | Team | team of the person, with its trial | scrive | lib/plausible/sites.ex:323 | :create_team |
| 4 | Site configuration | Site | new site | scrive | lib/plausible/sites.ex:360 | Ecto.Multi.insert(:site |
| 5 | New site | Mailer | welcome message | chiama | lib/plausible_web/controllers/site_controller.ex:45 | Plausible.Mailer.send |

### Choice of the installation method

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Installation, Browserless, Customer website, Tracker delivery, Tracker configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | opening and submission of the installation page |

**Effects**

| node | what |
| --- | --- |
| Tracker configuration | options stored |
| Customer website | site examined |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Installation | site and options | attiva | lib/plausible_web/live/installation.ex:411 | "submit" |
| 2 | Installation | Browserless | detector script and address | chiama | extra/lib/plausible/installation_support/checks/detection.ex:102 | Req.post |
| 3 | Browserless | Customer website | visit of the home page | chiama | extra/lib/plausible/installation_support/checks/detection.ex:33 | page.goto(url) |
| 4 | Installation | Tracker delivery | options of the script | chiama | lib/plausible_web/live/installation.ex:412 | update_script_configuration! |
| 5 | Tracker delivery | Tracker configuration | options of the script | scrive | lib/plausible_web/tracker.ex:92 | Repo.update(changeset) |

### Verification of an installation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Installation verification, DNS resolver, Browserless, Customer website, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | start or retry of the check |

**Effects**

| node | what |
| --- | --- |
| Site | outcome stored |
| Customer website | script looked for |
| DNS resolver | domain resolved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Installation verification | request of the check | attiva | extra/lib/plausible_web/live/verification.ex:98 | launch-verification |
| 2 | Installation verification | DNS resolver | domain | chiama | extra/lib/plausible/installation_support/checks/url.ex:19 | dns_lookup |
| 3 | Installation verification | Browserless | verifier script and address | chiama | extra/lib/plausible/installation_support/checks/verify_installation.ex:124 | Req.post |
| 4 | Browserless | Customer website | visit of the page | chiama | extra/lib/plausible/installation_support/checks/verify_installation.ex:25 | page.goto(url) |
| 5 | Installation verification | Site | outcome of the check | scrive | extra/lib/plausible_web/live/verification.ex:178 | Repo.update! |

### Change of the tracking options

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, General settings, Tracker delivery, Tracker configuration, CDN cache purge |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | switch of an option |

**Effects**

| node | what |
| --- | --- |
| Tracker configuration | option stored |
| CDN cache purge | purge scheduled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | General settings | option to switch | attiva | lib/plausible_web/live/tracking_settings.ex:130 | "toggle" |
| 2 | General settings | Tracker delivery | changed option | chiama | lib/plausible_web/live/tracking_settings.ex:136 | update_script_configuration! |
| 3 | Tracker delivery | Tracker configuration | changed option | scrive | lib/plausible_web/tracker.ex:92 | Repo.update(changeset) |
| 4 | Tracker delivery | CDN cache purge | id of the script | attiva | lib/plausible_web/tracker.ex:127 | Oban.insert! |

### Configuration of a goal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Goals settings, Site configuration, Goal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | save of a goal |

**Effects**

| node | what |
| --- | --- |
| Goal | goal stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Goals settings | event or page | attiva | lib/plausible_web/live/goal_settings/form.ex:625 | save-goal |
| 2 | Goals settings | Site configuration | goal | chiama | lib/plausible_web/live/goal_settings/form.ex:631 | Plausible.Goals.create |
| 3 | Site configuration | Goal | goal | scrive | lib/plausible/goals/goals.ex:386 | Repo.insert(changeset |

### Configuration of a funnel

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Funnels settings, Site configuration, Funnel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | save of a funnel |

**Effects**

| node | what |
| --- | --- |
| Funnel | funnel stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Funnels settings | name and steps | attiva | extra/lib/plausible_web/live/funnel_settings/form.ex:322 | handle_event |
| 2 | Funnels settings | Site configuration | funnel | chiama | extra/lib/plausible_web/live/funnel_settings/form.ex:345 | Funnels.create |
| 3 | Site configuration | Funnel | funnel and steps | scrive | extra/lib/plausible/funnels.ex:34 | Repo.insert() |

### Choice of the custom properties

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Custom properties settings, Site configuration, Event, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | choice of a property |

**Effects**

| node | what |
| --- | --- |
| Site | property allowed |
| Event | known properties read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Custom properties settings | property | attiva | lib/plausible_web/live/props_settings/form.ex:126 | allow-prop |
| 2 | Custom properties settings | Site configuration | property | chiama | lib/plausible_web/live/props_settings/form.ex:127 | Plausible.Props.allow |
| 3 | Event | Site configuration | properties already received | legge | lib/plausible/props.ex:178 | ClickhouseRepo.all |
| 4 | Site configuration | Site | allowed properties | scrive | lib/plausible/props.ex:85 | Plausible.Repo.update() |

### Configuration of a shield

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Shields, Shield rule cache, Shield rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | save of a rule |

**Effects**

| node | what |
| --- | --- |
| Shield rule | rule stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Shields | address, country, page or hostname | attiva | lib/plausible_web/live/shields/ip_rules.ex:216 | save-ip-rule |
| 2 | Shields | Shield rule cache | rule | chiama | lib/plausible_web/live/shields/ip_rules.ex:219 | Shields.add_ip_rule |
| 3 | Shield rule cache | Shield rule | rule | scrive | lib/plausible/shields.ex:231 | Repo.insert() |

### Creation of a shared link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Visibility, Site configuration, Shared link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | save of a link |

**Effects**

| node | what |
| --- | --- |
| Shared link | link stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Visibility | name, password and segment | attiva | lib/plausible_web/live/shared_link_settings/form.ex:190 | handle_event |
| 2 | Visibility | Site configuration | link | chiama | lib/plausible_web/live/shared_link_settings/form.ex:195 | Sites.create_shared_link |
| 3 | Site configuration | Shared link | link | scrive | lib/plausible/sites.ex:470 | Repo.insert() |

### Publication of a dashboard

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Visibility, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | switch of the visibility |

**Effects**

| node | what |
| --- | --- |
| Site | visibility changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Visibility | switch between public and private | attiva | lib/plausible_web/templates/site/settings_visibility.html.heex:12 | make-private |
| 2 | Visibility | Site | visibility | scrive | lib/plausible_web/controllers/site_controller.ex:328 | Repo.update! |

### Change of the domain of a site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Change domain, Site configuration, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the new domain |

**Effects**

| node | what |
| --- | --- |
| Site | domain changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Change domain | new domain | attiva | lib/plausible_web/live/change_domain/form.ex:51 | "submit" |
| 2 | Change domain | Site configuration | new domain | chiama | lib/plausible_web/live/change_domain/form.ex:60 | Site.Domain.change |
| 3 | Site configuration | Site | new domain and the old one | scrive | lib/plausible/site/domain.ex:60 | Repo.update(changeset) |

### Overview of the sites

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, My sites, Site, Stats engine, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | opening of the list |

**Effects**

| node | what |
| --- | --- |
| Site | sites listed |
| Event | small graphs shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | My sites | search and order | attiva | lib/plausible_web/live/sites.ex:862 | "filter" |
| 2 | Site | My sites | sites of the team | legge | lib/plausible_web/live/sites.ex:966 | Sites.get_for_user_by_ids |
| 3 | My sites | Stats engine | sites to draw | chiama | lib/plausible_web/live/sites.ex:970 | Sparkline.parallel_overview |
| 4 | Event | Stats engine | visitors by hour | legge | lib/plausible/stats/query/runner.ex:147 | ClickhouseRepo.all |

### Invitation to a site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, People, Accounts and teams, Team invitation, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of an invitation |

**Effects**

| node | what |
| --- | --- |
| Team invitation | invitation stored |
| Mailer | invitation sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | People | e-mail and role | attiva | lib/plausible_web/templates/site/membership/invite_member_form.html.heex:12 | memberships/invite |
| 2 | People | Accounts and teams | invitation | chiama | lib/plausible_web/controllers/site/membership_controller.ex:49 | InviteToSite.invite |
| 3 | Accounts and teams | Team invitation | invitation | scrive | lib/plausible/teams/invitations.ex:450 | Repo.insert( |
| 4 | Accounts and teams | Mailer | e-mail with the link | chiama | lib/plausible/teams/invitations.ex:497 | Plausible.Mailer.send |

### Invitation to a team

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Team members, Accounts and teams, Team invitation, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of an invitation |

**Effects**

| node | what |
| --- | --- |
| Team invitation | invitation stored |
| Mailer | invitation sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Team members | e-mail and role | attiva | lib/plausible_web/live/team_management.ex:129 | handle_event |
| 2 | Team members | Accounts and teams | invitations | chiama | lib/plausible_web/live/team_management.ex:139 | InviteToTeam.invite_all |
| 3 | Accounts and teams | Team invitation | invitations | scrive | lib/plausible/teams/invitations.ex:404 | create_team_invitation |
| 4 | Accounts and teams | Mailer | e-mail with the link | chiama | lib/plausible/teams/invitations.ex:475 | Plausible.Mailer.send |

### Acceptance of an invitation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, My sites, Invitations, Accounts and teams, Team membership, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | acceptance of the invitation |

**Effects**

| node | what |
| --- | --- |
| Team membership | membership stored |
| Mailer | inviter informed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | My sites | acceptance | attiva | lib/plausible_web/components/team/notice.ex:91 | /accept |
| 2 | My sites | Invitations | id of the invitation | chiama | lib/plausible_web/components/team/notice.ex:91 | /accept |
| 3 | Invitations | Accounts and teams | invitation and person | chiama | lib/plausible_web/controllers/invitation_controller.ex:19 | Accept.accept |
| 4 | Accounts and teams | Team membership | role of the person | scrive | lib/plausible/teams/invitations.ex:521 | Repo.insert( |
| 5 | Accounts and teams | Mailer | notice to the inviter | chiama | lib/plausible/teams/invitations.ex:557 | Plausible.Mailer.send |

### Creation of a team

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Team setup, Accounts and teams, Team |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the team form |

**Effects**

| node | what |
| --- | --- |
| Team | team created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Team setup | name and members | attiva | lib/plausible_web/live/team_setup.ex:349 | create-team |
| 2 | Team setup | Accounts and teams | team | chiama | lib/plausible_web/live/team_setup.ex:375 | Teams.setup |
| 3 | Accounts and teams | Team | named team | scrive | lib/plausible/teams.ex:221 | Repo.update(Teams.Team.name_changeset |

### Transfer of a site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Site danger zone, Accounts and teams, Site transfer, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the transfer |

**Effects**

| node | what |
| --- | --- |
| Site transfer | transfer stored |
| Mailer | request sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Site danger zone | e-mail of the new owner | attiva | lib/plausible_web/live/site_transfer_settings.ex:207 | "save" |
| 2 | Site danger zone | Accounts and teams | site and new owner | chiama | lib/plausible_web/live/site_transfer_settings.ex:269 | Transfer.initiate |
| 3 | Accounts and teams | Site transfer | pending transfer | scrive | lib/plausible/teams/sites/transfer.ex:169 | Repo.insert(changeset |
| 4 | Accounts and teams | Mailer | request to the new owner | chiama | lib/plausible/teams/sites/transfer.ex:327 | Plausible.Mailer.send |

### Statistics through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | API client, Stats API, API key, Stats engine, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | POST /api/v2/query |

**Effects**

| node | what |
| --- | --- |
| Event | figures read and returned |
| API key | key checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Stats API | query with a key | chiama | lib/plausible_web/router.ex:354 | ExternalQueryApiController, :query |
| 2 | API key | Stats API | hash of the key | legge | lib/plausible_web/plugs/authorize_public_api.ex:69 | find_api_key_for_team_of_site |
| 3 | Stats API | Stats engine | parsed query | chiama | lib/plausible_web/controllers/api/external_query_api_controller.ex:17 | Plausible.Stats.query |
| 4 | Event | Stats engine | aggregated figures | legge | lib/plausible/stats/query/runner.ex:147 | ClickhouseRepo.all |

### Provision of a site through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | API client, Sites API, API key, Site configuration, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | POST /api/v1/sites |

**Effects**

| node | what |
| --- | --- |
| Site | site created |
| API key | key checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Sites API | site with a key | chiama | lib/plausible_web/router.ex:388 | create_site |
| 2 | API key | Sites API | hash of the key | legge | lib/plausible_web/plugs/authorize_public_api.ex:103 | find_api_key(token) |
| 3 | Sites API | Site configuration | site | chiama | extra/lib/plausible_web/controllers/api/external_sites_controller.ex:121 | Sites.create(user |
| 4 | Site configuration | Site | new site | scrive | lib/plausible/sites.ex:360 | Ecto.Multi.insert(:site |

### Configuration of a site by a plugin

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Plugins API client, Plugins API, Plugins API token, Goal, Tracker configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Plugins API client | PUT /api/plugins/v1/goals and the others |

**Effects**

| node | what |
| --- | --- |
| Goal | goal stored |
| Tracker configuration | options stored |
| Plugins API token | use recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Plugins API client | Plugins API | goal, link, property or script options with a token | chiama | lib/plausible_web/router.ex:270 | Goals, :create |
| 2 | Plugins API | Plugins API token | token and time of use | scrive | lib/plausible_web/plugs/authorize_plugins_api.ex:33 | update_last_seen |
| 3 | Plugins API | Goal | goals | scrive | lib/plausible_web/plugins/api/controllers/goals.ex:32 | API.Goals.create |
| 4 | Plugins API | Tracker configuration | script options | scrive | lib/plausible_web/plugins/api/controllers/tracker_script_configuration.ex:47 | update_script_co |

### Creation of a plugin token

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Integrations, Plugins API token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | request of a token |

**Effects**

| node | what |
| --- | --- |
| Plugins API token | token stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Integrations | description | attiva | lib/plausible_web/live/plugins/api/token_form.ex:114 | generate-token |
| 2 | Integrations | Plugins API token | hash of the token | scrive | lib/plausible_web/live/plugins/api/token_form.ex:115 | Tokens.create |

### Question of an assistant

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | MCP client, MCP server, OAuth server, OAuth grant, Stats engine, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP client | POST /mcp |

**Effects**

| node | what |
| --- | --- |
| Event | figures read and returned |
| OAuth grant | use recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | MCP server | tool call with an access token | chiama | lib/plausible_web/router.ex:517 | MCPController, :handle |
| 2 | MCP server | OAuth server | access token | chiama | lib/plausible_web/plugs/authorize_oauth_api.ex:33 | OAuth.find_access_token |
| 3 | OAuth server | OAuth grant | grant and time of use | scrive | lib/plausible/oauth.ex:426 | Repo.update!(allow_stale: true) |
| 4 | MCP server | Stats engine | query | chiama | lib/plausible_web/controllers/mcp/mcp_controller.ex:259 | Plausible.Stats.query |
| 5 | Event | Stats engine | aggregated figures | legge | lib/plausible/stats/query/runner.ex:147 | ClickhouseRepo.all |

### Connection of a Google account

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Integrations, Google OAuth, Google callback, Google connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | connection of the account |

**Effects**

| node | what |
| --- | --- |
| Google connection | connection stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Integrations | request of the connection | attiva | lib/plausible_web/router.ex:697 | settings/integrations |
| 2 | Integrations | Google OAuth | consent request with a signed state | attiva | lib/plausible/google/api.ex:22 | accounts.google.com |
| 3 | Google OAuth | Google callback | authorization code | chiama | lib/plausible_web/router.ex:623 | google_auth_callback |
| 4 | Google callback | Google OAuth | code to exchange for tokens | chiama | lib/plausible/google/http.ex:41 | HTTPClient.impl().post |
| 5 | Google callback | Google connection | tokens and e-mail | scrive | lib/plausible_web/controllers/auth_controller.ex:707 | Repo.insert!( |

### Search terms in the dashboard

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Sources, Dashboard statistics, Imports and exports service, Google connection, Google OAuth, Google Search Console |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | opening of the search terms |

**Effects**

| node | what |
| --- | --- |
| Google Search Console | terms read and shown |
| Google connection | tokens refreshed |
| Google OAuth | token renewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Sources | request of the search terms | attiva | assets/js/dashboard/router.tsx:98 | referrersGoogleRoute |
| 2 | Sources | Dashboard statistics | site and filters | chiama | assets/js/dashboard/stats/sources/fetch-search-terms.tsx:69 | api.get |
| 3 | Dashboard statistics | Imports and exports service | site and filters | chiama | lib/plausible_web/controllers/api/stats_controller.ex:248 | def google_search_terms |
| 4 | Imports and exports service | Google connection | tokens, refreshed when expired | scrive | lib/plausible/google/api.ex:114 | Plausible.Repo.update |
| 5 | Imports and exports service | Google OAuth | refresh token | chiama | lib/plausible/google/http.ex:92 | HTTPClient.impl().post |
| 6 | Imports and exports service | Google Search Console | query of the search terms | chiama | lib/plausible/google/http.ex:63 | HTTPClient.impl().post |

### Request of a Google Analytics import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Google Analytics import, Google Analytics, Imports and exports service, Site import, Analytics import |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | confirmation of the import |

**Effects**

| node | what |
| --- | --- |
| Site import | import registered |
| Analytics import | job queued |
| Google Analytics | properties read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Google Analytics import | property and confirmation | attiva | lib/plausible_web/templates/google_analytics/confirm.html.heex:6 | settings/google-import |
| 2 | Google Analytics import | Google Analytics | request of the properties and of their dates | chiama | lib/plausible/google/ga4/http.ex:173 | HTTPClient.impl().get |
| 3 | Google Analytics import | Imports and exports service | property and dates | chiama | lib/plausible_web/controllers/google_analytics_controller.ex:273 | GoogleAnalytics4.new_import |
| 4 | Imports and exports service | Site import | pending import | scrive | lib/plausible/imported/importer.ex:173 | Repo.insert() |
| 5 | Imports and exports service | Analytics import | job | attiva | lib/plausible/imported/importer.ex:245 | Oban.insert() |

### Execution of an import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Analytics import, Imports and exports service, Google Analytics, AWS S3, Data folder, Imported statistics, Site import, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Analytics import | job of the analytics_imports queue |

**Effects**

| node | what |
| --- | --- |
| Imported statistics | figures stored |
| Site import | state updated |
| Mailer | outcome sent |
| Google Analytics | reports read |
| AWS S3 | files read |
| Data folder | files read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Analytics import | Imports and exports service | import to run | chiama | lib/workers/import_analytics.ex:21 | def perform |
| 2 | Imports and exports service | Google Analytics | report requests | chiama | lib/plausible/google/ga4/http.ex:47 | HTTPClient.impl().post |
| 3 | AWS S3 | Imports and exports service | address of the uploaded files, read by ClickHouse | legge | lib/plausible/imported/csv_importer.ex:102 | FROM s3( |
| 4 | Data folder | Imports and exports service | uploaded files of a local storage | legge | lib/plausible/imported/csv_importer.ex:162 | File.stream! |
| 5 | Imports and exports service | Imported statistics | daily figures | scrive | lib/plausible/imported/buffer.ex:102 | IngestRepo.insert_all |
| 6 | Imports and exports service | Site import | state | scrive | lib/plausible/imported/importer.ex:191 | Repo.update!() |
| 7 | Analytics import | Mailer | outcome | chiama | lib/workers/import_analytics.ex:106 | Plausible.Mailer.send |

### Upload of a CSV import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Imports and exports, AWS S3, Data folder, Imports and exports service, Site import, Analytics import |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the files |

**Effects**

| node | what |
| --- | --- |
| Analytics import | job queued |
| Site import | import registered |
| AWS S3 | files stored |
| Data folder | files stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Imports and exports | CSV files | attiva | lib/plausible_web/live/csv_import.ex:80 | submit-upload-form |
| 2 | Imports and exports | AWS S3 | CSV files through a presigned address | scrive | lib/plausible_web/live/csv_import.ex:251 | import_presign_upload |
| 3 | Imports and exports | Data folder | CSV files, without object storage | scrive | lib/plausible_web/live/csv_import.ex:41 | local_dir |
| 4 | Imports and exports | Imports and exports service | list of the files | chiama | lib/plausible_web/live/csv_import.ex:216 | CSVImporter.new_import |
| 5 | Imports and exports service | Site import | pending import | scrive | lib/plausible/imported/importer.ex:173 | Repo.insert() |
| 6 | Imports and exports service | Analytics import | job | attiva | lib/plausible/imported/importer.ex:245 | Oban.insert() |

### Checkout of a subscription

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Team member, Choose plan, Paddle |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | choice of a plan |

**Effects**

| node | what |
| --- | --- |
| Paddle | checkout opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Choose plan | chosen plan | attiva | lib/plausible_web/components/billing/billing.ex:326 | start_paddle_checkout_expr |
| 2 | Choose plan | Paddle | prices of the plans | chiama | lib/plausible/billing/paddle_classic/api.ex:135 | HTTPClient.impl().get |
| 3 | Choose plan | Paddle | checkout with product, e-mail and team | attiva | lib/plausible_web/components/billing/billing.ex:376 | Paddle.Checkout.open |

### Update of a subscription

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Paddle, Paddle webhook, Billing, Plan subscription, Team, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Paddle | POST /api/paddle/webhook |

**Effects**

| node | what |
| --- | --- |
| Plan subscription | subscription stored |
| Team | team unlocked or locked |
| Mailer | cancellation notice sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Paddle | Paddle webhook | created, updated, cancelled or paid subscription | chiama | lib/plausible_web/router.ex:433 | /paddle/webhook |
| 2 | Paddle webhook | Billing | verified event | chiama | lib/plausible_web/controllers/api/paddle_classic_controller.ex:9 | subscription_created |
| 3 | Billing | Plan subscription | state of the subscription | scrive | lib/plausible/billing/subscription_state.ex:28 | Repo.insert(changeset |
| 4 | Billing | Team | limits, lock and end of the traffic | scrive | lib/plausible/billing/subscription_state.ex:109 | SiteLocker.update_for |
| 5 | Billing | Mailer | notice of the cancellation | chiama | lib/plausible/billing/subscription_state.ex:66 | Plausible.Mailer.send |

### Change of plan

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Team member, Choose plan, Billing, Paddle, Plan subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | confirmation of the change |

**Effects**

| node | what |
| --- | --- |
| Plan subscription | plan changed |
| Paddle | subscription changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Choose plan | confirmation of the new plan | attiva | lib/plausible_web/templates/billing/change_plan_preview.html.heex:89 | /billing/change-plan/ |
| 2 | Choose plan | Billing | new plan | chiama | lib/plausible_web/controllers/billing_controller.ex:111 | Billing.change_plan |
| 3 | Billing | Paddle | changed subscription | chiama | lib/plausible/teams/billing.ex:68 | update_subscription |
| 4 | Billing | Plan subscription | new plan and next bill | scrive | lib/plausible/teams/billing.ex:84 | Repo.update() |

### Invoices of a team

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Team member, Subscription, Paddle, Plan subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | opening of the Subscription page |

**Effects**

| node | what |
| --- | --- |
| Paddle | invoices read and shown |
| Plan subscription | plan and usage shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Subscription | opening of the page | attiva | lib/plausible_web/router.ex:560 | SubscriptionSettings |
| 2 | Plan subscription | Subscription | subscription of the team | legge | lib/plausible_web/live/subscription_settings.ex:21 | get_subscription |
| 3 | Subscription | Paddle | request of the invoices | chiama | lib/plausible_web/live/subscription_settings.ex:22 | get_invoices |

### Check of the usage limits

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Usage check, Billing, Event, Team, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Usage check | 0 14 * * * |

**Effects**

| node | what |
| --- | --- |
| Team | grace period started or removed |
| Mailer | notice sent |
| Event | usage counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Usage check | Billing | teams to check | chiama | lib/workers/check_usage.ex:91 | Teams.Billing.site_limit |
| 2 | Event | Billing | pageviews of the billing cycles | legge | lib/plausible/stats/clickhouse.ex:61 | ClickhouseRepo.one |
| 3 | Usage check | Team | grace period | scrive | lib/workers/check_usage.ex:124 | start_grace_period |
| 4 | Usage check | Mailer | notice of the exceeded limit | chiama | lib/workers/check_usage.ex:121 | Plausible.Mailer.send |

### Lock of unpaid dashboards

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Site lock, Billing, Team, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Site lock | 0 0 * * * |

**Effects**

| node | what |
| --- | --- |
| Team | locked or unlocked |
| Mailer | notice sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site lock | Billing | team | chiama | lib/workers/lock_sites.ex:23 | SiteLocker.update_for |
| 2 | Billing | Team | lock | scrive | lib/plausible/billing/site_locker.ex:59 | Repo.update_all |
| 3 | Billing | Mailer | notice of the lock | chiama | lib/plausible/billing/site_locker.ex:72 | Plausible.Mailer.send |

### Reminders of the trial

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Trial notifications, Team, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Trial notifications | 0 12 * * * |

**Effects**

| node | what |
| --- | --- |
| Mailer | reminder sent |
| Team | teams read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team | Trial notifications | teams on trial | legge | lib/workers/send_trial_notifications.ex:16 | Repo.all( |
| 2 | Trial notifications | Mailer | reminder | chiama | lib/workers/send_trial_notifications.ex:55 | Plausible.Mailer.send |

### Notice of the annual renewal

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Annual renewal notice, Plan subscription, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Annual renewal notice | 0 15 * * * |

**Effects**

| node | what |
| --- | --- |
| Mailer | notice sent |
| Plan subscription | subscriptions read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Plan subscription | Annual renewal notice | subscriptions near their renewal | legge | lib/workers/notify_annual_renewal.ex:40 | Repo.all( |
| 2 | Annual renewal notice | Mailer | notice of renewal or expiry | chiama | lib/workers/notify_annual_renewal.ex:64 | Plausible.Mailer.send |

### Request of a CSV export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Imports and exports, Imports and exports service, Event, Analytics export |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | request of the export |

**Effects**

| node | what |
| --- | --- |
| Analytics export | job queued |
| Event | presence of data checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Imports and exports | request | attiva | lib/plausible_web/live/csv_export.ex:212 | "export" |
| 2 | Imports and exports | Imports and exports service | site and e-mail | chiama | lib/plausible_web/live/csv_export.ex:218 | schedule_s3_export |
| 3 | Event | Imports and exports service | presence of data | legge | lib/plausible/exports.ex:45 | events_v2 |
| 4 | Imports and exports service | Analytics export | job | attiva | lib/plausible/exports.ex:23 | Oban.insert! |

### Execution of a CSV export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Analytics export, Imports and exports service, Event, AWS S3, Data folder, Export notice, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Analytics export | job of the analytics_exports queue |

**Effects**

| node | what |
| --- | --- |
| AWS S3 | archive stored |
| Data folder | archive stored |
| Mailer | outcome sent |
| Event | figures read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Analytics export | Imports and exports service | queries of the archive | chiama | lib/workers/export_analytics.ex:37 | Exports.export_queries |
| 2 | Event | Imports and exports service | daily figures of the site | legge | lib/plausible/exports.ex:703 | ClickhouseRepo.to_sql |
| 3 | Analytics export | AWS S3 | archive | scrive | lib/workers/export_analytics.ex:82 | export_upload_multipart |
| 4 | Analytics export | Data folder | archive, without object storage | scrive | lib/workers/export_analytics.ex:104 | Plausible.File.mv! |
| 5 | Analytics export | Export notice | job | attiva | lib/workers/export_analytics.ex:119 | NotifyExportedAnalytics.new |
| 6 | Export notice | Mailer | outcome | chiama | lib/workers/notify_exported_analytics.ex:40 | deliver_now! |

### Download of an export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Imports and exports, AWS S3, Data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | download |

**Effects**

| node | what |
| --- | --- |
| AWS S3 | archive downloaded |
| Data folder | archive downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Imports and exports | request of the archive | attiva | lib/plausible_web/router.ex:721 | download/export |
| 2 | Imports and exports | AWS S3 | redirect to a presigned address | attiva | lib/plausible_web/controllers/site_controller.ex:597 | Plausible.S3.download_url |
| 3 | Data folder | Imports and exports | archive of a local storage | legge | lib/plausible_web/controllers/site_controller.ex:615 | send_file(200, export_path) |

### Reset of the statistics of a site

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Site danger zone, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | confirmation of the reset |

**Effects**

| node | what |
| --- | --- |
| Site | earlier statistics no longer counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Site danger zone | confirmation | attiva | lib/plausible_web/templates/site/settings_danger_zone.html.heex:15 | /stats |
| 2 | Site danger zone | Site | new start of the statistics | scrive | lib/plausible/purge.ex:98 | Plausible.Repo.update! |

### Deletion of a site

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Site danger zone, Site configuration, Pending stats deletion, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | confirmation of the deletion |

**Effects**

| node | what |
| --- | --- |
| Site | site removed |
| Pending stats deletion | cleaning registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Site danger zone | confirmation | attiva | lib/plausible_web/templates/site/settings_danger_zone.html.heex:30 | method="delete" |
| 2 | Site danger zone | Site configuration | site | chiama | lib/plausible_web/controllers/site_controller.ex:317 | Site.Removal.run |
| 3 | Site configuration | Pending stats deletion | id of the site | scrive | lib/plausible/site/removal.ex:20 | PendingStatsDeletions.store |
| 4 | Site configuration | Site | removed site | scrive | lib/plausible/site/removal.ex:22 | Repo.delete_all |

### Cleaning of deleted statistics

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Deleted stats cleaning, Pending stats deletion, Event, Visit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Deleted stats cleaning | 0 3 * * TUE |

**Effects**

| node | what |
| --- | --- |
| Event | events removed |
| Visit | visits removed |
| Pending stats deletion | registrations cleared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Pending stats deletion | Deleted stats cleaning | sites to clean, then cleared | legge | lib/workers/clickhouse_clean_sites.ex:54 | PendingStatsDeletions.list |
| 2 | Deleted stats cleaning | Event | removed events | scrive | lib/workers/clickhouse_clean_sites.ex:131 | DeletionRepo.query! |
| 3 | Deleted stats cleaning | Visit | removed visits | scrive | lib/workers/clickhouse_clean_sites.ex:139 | DeletionRepo.query! |

### Removal of imported data

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Imports and exports, Imported statistics, Site import |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | removal of an import |

**Effects**

| node | what |
| --- | --- |
| Imported statistics | figures removed |
| Site import | import removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Imports and exports | import to remove | attiva | lib/plausible_web/live/imports_exports_settings.ex:191 | forget-import |
| 2 | Imports and exports | Imported statistics | removed figures | scrive | lib/plausible_web/controllers/site_controller.ex:554 | Purge.delete_imported_stats! |
| 3 | Imports and exports | Site import | removed import | scrive | lib/plausible_web/controllers/site_controller.ex:556 | Repo.delete!(site_import) |

### Deletion of an account

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Account danger zone, Session authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | confirmation of the deletion |

**Effects**

| node | what |
| --- | --- |
| User | account removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account danger zone | confirmation | attiva | lib/plausible_web/templates/settings/danger_zone.html.heex:29 | /me |
| 2 | Account danger zone | Session authentication | person | chiama | lib/plausible_web/controllers/auth_controller.ex:586 | Plausible.Auth.delete_user |
| 3 | Session authentication | User | removed user | scrive | lib/plausible/auth/auth.ex:264 | Repo.delete!(user) |

### Deletion of a team

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Account danger zone, Accounts and teams, Team |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | confirmation of the deletion |

**Effects**

| node | what |
| --- | --- |
| Team | team removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account danger zone | confirmation | attiva | lib/plausible_web/templates/settings/team_danger_zone.html.heex:17 | /settings/team/delete |
| 2 | Account danger zone | Accounts and teams | team | chiama | lib/plausible_web/controllers/settings_controller.ex:287 | Plausible.Teams.delete(team) |
| 3 | Accounts and teams | Team | removed team | scrive | lib/plausible/teams.ex:292 | Repo.delete!(team) |

### Scan of inactive teams

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Inactive team scan, Team deletion schedule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Inactive team scan | 0 7 * * * |

**Effects**

| node | what |
| --- | --- |
| Team deletion schedule | deletions planned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Inactive team scan | Team deletion schedule | planned deletions | scrive | lib/workers/scan_inactive_teams.ex:18 | sync_eligible |

### Restart of a snoozed deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Team deletion unsnooze, Team deletion schedule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Team deletion unsnooze | 0 6 * * * |

**Effects**

| node | what |
| --- | --- |
| Team deletion schedule | notice cycle restarted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team deletion unsnooze | Team deletion schedule | lapsed snoozes | scrive | lib/workers/unsnooze_team_deletions.ex:19 | TeamDeletionSchedules.unsnooze |

### Notice of a planned deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Deletion notifications, Team deletion schedule, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Deletion notifications | 0 9 * * 1-5 |

**Effects**

| node | what |
| --- | --- |
| Mailer | notice sent |
| Team deletion schedule | notice recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Deletion notifications | Team deletion schedule | sent notice | scrive | lib/workers/send_deletion_notifications.ex:44 | mark_first_notice_sent |
| 2 | Deletion notifications | Mailer | notice or reminder | chiama | lib/workers/send_deletion_notifications.ex:54 | Plausible.Mailer.send |

### Deletion of inactive teams

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Team deletion execution, Team deletion schedule, Site configuration, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Team deletion execution | 0 10 * * * |

**Effects**

| node | what |
| --- | --- |
| Site | sites removed |
| Team deletion schedule | deletion completed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team deletion execution | Team deletion schedule | completed deletion | scrive | lib/workers/execute_team_deletions.ex:48 | mark_completed |
| 2 | Team deletion execution | Site configuration | sites of the team | chiama | lib/workers/execute_team_deletions.ex:45 | Site.Removal.run |
| 3 | Site configuration | Site | removed sites | scrive | lib/plausible/site/removal.ex:22 | Repo.delete_all |

### Subscription to an email report

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Team member, Email reports settings, Report subscription, Traffic alert |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | switch of a report or of an alert |

**Effects**

| node | what |
| --- | --- |
| Report subscription | report stored |
| Traffic alert | alert stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Email reports settings | report or alert and recipients | attiva | lib/plausible_web/templates/site/settings_email_reports.html.heex:41 | meta.enable_route |
| 2 | Email reports settings | Report subscription | report and recipients | scrive | lib/plausible_web/controllers/site_controller.ex:354 | Repo.insert() |
| 3 | Email reports settings | Traffic alert | threshold and recipients | scrive | lib/plausible_web/controllers/site_controller.ex:466 | Repo.insert() |

### Weekly or monthly report

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Email report schedule, Report subscription, Email report sending, Stats engine, Event, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Email report schedule | 0 * * * * |

**Effects**

| node | what |
| --- | --- |
| Mailer | report sent |
| Report subscription | subscriptions read |
| Event | figures read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Report subscription | Email report schedule | sites with a report due | legge | lib/workers/schedule_email_reports.ex:29 | Repo.all( |
| 2 | Email report schedule | Email report sending | site and interval | attiva | lib/workers/schedule_email_reports.ex:47 | Oban.insert! |
| 3 | Email report sending | Stats engine | queries of the report | chiama | lib/workers/send_email_report.ex:115 | Plausible.Stats.query |
| 4 | Event | Stats engine | aggregated figures | legge | lib/plausible/stats/query/runner.ex:147 | ClickhouseRepo.all |
| 5 | Email report sending | Mailer | report | chiama | lib/workers/send_email_report.ex:55 | Plausible.Mailer.send |

### Alert on a traffic change

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Traffic change check, Traffic alert, Stats engine, Event, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Traffic change check | */15 * * * * |

**Effects**

| node | what |
| --- | --- |
| Mailer | alert sent |
| Traffic alert | time of the alert stored |
| Event | visitors counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Traffic change check | Traffic alert | alerts and time of the last one | scrive | lib/workers/traffic_change_notifier.ex:70 | Repo.update() |
| 2 | Traffic change check | Stats engine | site | chiama | lib/workers/traffic_change_notifier.ex:149 | Plausible.Stats.query |
| 3 | Event | Stats engine | visitors | legge | lib/plausible/stats/query/runner.ex:147 | ClickhouseRepo.all |
| 4 | Traffic change check | Mailer | alert | chiama | lib/workers/traffic_change_notifier.ex:97 | Plausible.Mailer.send |

### Unsubscription from a report

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Team member, Unsubscribe, Report subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | click on the link |

**Effects**

| node | what |
| --- | --- |
| Report subscription | recipient removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Unsubscribe | link of the e-mail | attiva | lib/plausible_web/router.ex:766 | unsubscribe |
| 2 | Unsubscribe | Report subscription | removed recipient | scrive | lib/plausible_web/controllers/unsubscribe_controller.ex:13 | Repo.update!() |

### Dispatch of an e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Mailer, Email suppression, SMTP server, Postmark, Mailgun, Mandrill, Sendgrid |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Mailer | a message composed by any part of the server |

**Effects**

| node | what |
| --- | --- |
| SMTP server | message sent with the default adapter |
| Postmark | message sent when chosen |
| Mailgun | message sent when chosen |
| Mandrill | message sent when chosen |
| Sendgrid | message sent when chosen |
| Email suppression | recipients checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Email suppression | Mailer | recipients to check | legge | lib/plausible/mailer.ex:81 | EmailSuppressions.suppressed? |
| 2 | Mailer | SMTP server | message | trasferisce | config/runtime.exs:784 | adapter: Bamboo.Mua |
| 3 | Mailer | Postmark | message | trasferisce | config/runtime.exs:750 | Bamboo.PostmarkAdapter |
| 4 | Mailer | Mailgun | message | trasferisce | config/runtime.exs:756 | Bamboo.MailgunAdapter |
| 5 | Mailer | Mandrill | message | trasferisce | config/runtime.exs:767 | Bamboo.MandrillAdapter |
| 6 | Mailer | Sendgrid | message | trasferisce | config/runtime.exs:773 | Bamboo.SendGridAdapter |

### Bounce of an e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Postmark, Postmark webhook, Mailer, Email suppression |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Postmark | POST /api/postmark/webhook |

**Effects**

| node | what |
| --- | --- |
| Email suppression | address suppressed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Postmark | Postmark webhook | bounce, complaint or unsubscription | chiama | lib/plausible_web/router.ex:430 | /postmark/webhook |
| 2 | Postmark webhook | Mailer | address and reason | chiama | lib/plausible_web/controllers/api/postmark_controller.ex:19 | create_from_bounce |
| 3 | Mailer | Email suppression | suppressed address | scrive | lib/plausible/email_suppressions.ex:248 | Repo.insert( |

### Emails of the first setup

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Site setup emails, Check stats emails, Site, User, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Site setup emails | 0 * * * * |
| orario | Check stats emails | 0 12 * * * |

**Effects**

| node | what |
| --- | --- |
| Mailer | message sent |
| Site | sites read |
| User | people read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site | Site setup emails | sites with and without events | legge | lib/workers/send_site_setup_emails.ex:53 | Repo.all(q) |
| 2 | Site setup emails | Mailer | help or congratulations | chiama | lib/workers/send_site_setup_emails.ex:84 | Plausible.Mailer.send |
| 3 | User | Check stats emails | people who have not come back | legge | lib/workers/send_check_stats_emails.ex:21 | Repo.all(q) |
| 4 | Check stats emails | Mailer | reminder | chiama | lib/workers/send_check_stats_emails.ex:49 | Plausible.Mailer.send |

### Notice of the end of accepted traffic

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Accept traffic notice, Team, Event, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Accept traffic notice | 0 8 * * * |

**Effects**

| node | what |
| --- | --- |
| Mailer | notice sent |
| Team | teams read |
| Event | traffic checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team | Accept traffic notice | teams near the end | legge | lib/workers/accept_traffic_until_notification.ex:36 | Repo.all( |
| 2 | Event | Accept traffic notice | presence of recent traffic | legge | lib/workers/accept_traffic_until_notification.ex:113 | ClickhouseRepo.exists? |
| 3 | Accept traffic notice | Mailer | notice | chiama | lib/workers/accept_traffic_until_notification.ex:107 | Plausible.Mailer.send |

### Report of an error by a person

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Team member, Error page, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | submission of the report |

**Effects**

| node | what |
| --- | --- |
| Mailer | report sent to the support |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Error page | comment | attiva | lib/plausible_web/templates/error/server_error.html.heex:50 | /error_report |
| 2 | Error page | Mailer | comment and trace id | chiama | lib/plausible_web/controllers/error_report_controller.ex:13 | deliver_later |

### Search in the support panel

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Support search, Team |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | text typed |

**Effects**

| node | what |
| --- | --- |
| Team | results shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Support search | text | attiva | extra/lib/plausible_web/live/customer_support.ex:44 | "filter" |
| 2 | Team | Support search | matching teams, users and sites | legge | extra/lib/plausible/customer_support/resource/team.ex:87 | Plausible.Repo.all(q) |

### Custom plan for a team

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Support team, Enterprise plan |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | save of the plan |

**Effects**

| node | what |
| --- | --- |
| Enterprise plan | plan stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Support team | limits and price | attiva | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:396 | save-plan |
| 2 | Support team | Enterprise plan | plan | scrive | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:402 | Plausible.Repo.insert(changeset) |

### Subscription without checkout

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Support team, Billing, Plan subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | activation of the plan |

**Effects**

| node | what |
| --- | --- |
| Plan subscription | subscription stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Support team | plan to activate | attiva | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:306 | manual-subscribe |
| 2 | Support team | Billing | team and plan | chiama | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:311 | create_manual_subscription |
| 3 | Billing | Plan subscription | manual subscription | scrive | lib/plausible/billing/billing.ex:59 | Repo.insert |

### Lock of a team by the support

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Support team, Billing, Team |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | lock or unlock |

**Effects**

| node | what |
| --- | --- |
| Team | locked or unlocked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Support team | lock or unlock | attiva | extra/lib/plausible_web/live/customer_support/team.ex:46 | "lock" |
| 2 | Support team | Billing | team | chiama | extra/lib/plausible_web/live/customer_support/team.ex:360 | set_lock_status_for |
| 3 | Billing | Team | lock | scrive | lib/plausible/billing/site_locker.ex:59 | Repo.update_all |

### Change of a user by the support

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Support user, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | save of the user |

**Effects**

| node | what |
| --- | --- |
| User | user changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Support user | changed data | attiva | extra/lib/plausible_web/live/customer_support/user/components/overview.ex:108 | save-user |
| 2 | Support user | User | changed data | scrive | extra/lib/plausible_web/live/customer_support/user/components/overview.ex:111 | Plausible.Repo.update() |

### Reactivation of an e-mail address

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Email suppressions, Mailer, Postmark, Email suppression |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | reactivation |

**Effects**

| node | what |
| --- | --- |
| Email suppression | address reactivated |
| Postmark | suppression deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Email suppressions | address | attiva | extra/lib/plausible_web/live/customer_support/email_suppressions.ex:37 | reactivate |
| 2 | Email suppressions | Mailer | address | chiama | extra/lib/plausible_web/live/customer_support/email_suppressions.ex:39 | EmailSuppressions.reactivate |
| 3 | Mailer | Postmark | suppression to delete | chiama | lib/plausible/email_suppressions.ex:239 | Postmark.delete_suppression |
| 4 | Mailer | Email suppression | reactivated address | scrive | lib/plausible/email_suppressions.ex:229 | Repo.update() |

### Account details in the help desk

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Help Scout, Help Scout sidebar, Help Scout mapping, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Help Scout | GET /helpscout/callback |

**Effects**

| node | what |
| --- | --- |
| User | account read and shown |
| Help Scout mapping | mapping stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Help Scout | Help Scout sidebar | signed ids of the customer and of the conversation | chiama | lib/plausible_web/router.ex:608 | /helpscout/callback |
| 2 | Help Scout sidebar | Help Scout | request of the e-mail of the customer | chiama | extra/lib/plausible/help_scout.ex:356 | Req.get |
| 3 | Help Scout sidebar | Help Scout mapping | e-mail and encrypted token | scrive | extra/lib/plausible/help_scout.ex:499 | help_scout_credentials |
| 4 | User | Help Scout sidebar | account of the e-mail | legge | extra/lib/plausible/help_scout.ex:287 | Repo.one() |

### Score of a trial prospect

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Trial prospect scoring, Stats engine, Event, Trial prospect |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Trial prospect scoring | 0 2 * * * |

**Effects**

| node | what |
| --- | --- |
| Trial prospect | score stored |
| Event | traffic read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Trial prospect scoring | Stats engine | sites of the team | chiama | extra/lib/plausible/workers/score_trial_prospects.ex:43 | Clickhouse.trial_traffic |
| 2 | Event | Stats engine | traffic of the trial | legge | lib/plausible/stats/clickhouse.ex:135 | ClickhouseRepo.one |
| 3 | Trial prospect scoring | Trial prospect | score | scrive | extra/lib/plausible/workers/score_trial_prospects.ex:82 | Repo.insert_all(TrialProspect |

### Revocation of a connected application

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Connected apps, OAuth server, OAuth grant |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | revocation |

**Effects**

| node | what |
| --- | --- |
| OAuth grant | access revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Connected apps | grant to revoke | attiva | lib/plausible_web/templates/settings/connected_apps.html.heex:51 | /settings/connected-apps/ |
| 2 | Connected apps | OAuth server | grant to revoke | chiama | lib/plausible_web/controllers/settings_controller.ex:241 | OAuth.revoke_user_grant |
| 3 | OAuth server | OAuth grant | revoked grant | scrive | lib/plausible/oauth.ex:400 | Repo.update_all( |

### Removal of a team member

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Team members, Accounts and teams, Team membership, Mailer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | removal of a member |

**Effects**

| node | what |
| --- | --- |
| Team membership | membership removed |
| Mailer | person informed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Team members | member to remove | attiva | lib/plausible_web/live/team_management.ex:168 | remove-member |
| 2 | Team members | Accounts and teams | member to remove | chiama | lib/plausible_web/live/team_management.ex:184 | Memberships.Remove.remove |
| 3 | Accounts and teams | Team membership | removed membership | scrive | lib/plausible/teams/memberships/remove.ex:49 | Repo.delete!(team_membership) |
| 4 | Accounts and teams | Mailer | notice to the person | chiama | lib/plausible/teams/memberships/remove.ex:75 | Plausible.Mailer.send |

### Removal of an unused report from the dashboard

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Behaviors, Dashboard controls, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | hiding of a report |

**Effects**

| node | what |
| --- | --- |
| Site | report hidden |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Behaviors | confirmation | attiva | assets/js/dashboard/components/feature-setup-notice.tsx:29 | requestHideSection |
| 2 | Behaviors | Dashboard controls | report to hide | chiama | assets/js/dashboard/components/feature-setup-notice.tsx:36 | disable-feature |
| 3 | Dashboard controls | Site | hidden report | scrive | lib/plausible_web/controllers/api/internal_controller.ex:38 | mod.toggle(site |

### Switch between sites

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Dashboard page, Dashboard controls, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | opening of the site switcher |

**Effects**

| node | what |
| --- | --- |
| Site | sites listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Dashboard page | opening of the list | attiva | assets/js/dashboard/site-switcher.tsx:90 | get('/api/sites') |
| 2 | Dashboard page | Dashboard controls | request of the sites | chiama | assets/js/dashboard/site-switcher.tsx:90 | get('/api/sites') |
| 3 | Site | Dashboard controls | sites of the person | legge | lib/plausible_web/controllers/api/internal_controller.ex:100 | Repo.all() |

### Transfer of a site by the support

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Support site, Accounts and teams, Site transfer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | start of the transfer |

**Effects**

| node | what |
| --- | --- |
| Site transfer | transfer stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Support site | new owner | attiva | extra/lib/plausible_web/live/customer_support/site/components/rescue_zone.ex:56 | init-transfer |
| 2 | Support site | Accounts and teams | site and new owner | chiama | extra/lib/plausible_web/live/customer_support/site/components/rescue_zone.ex:59 | Transfer.initiate |
| 3 | Accounts and teams | Site transfer | pending transfer | scrive | lib/plausible/teams/sites/transfer.ex:169 | Repo.insert(changeset |

### Change of a feature flag

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Feature flags, Postgres database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | change in the panel of the flags |

**Effects**

| node | what |
| --- | --- |
| Postgres database | flag stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Feature flags | flag and audience | attiva | lib/plausible_web/router.ex:146 | FunWithFlags.UI.Router |
| 2 | Feature flags | Postgres database | flag | scrive | config/config.exs:65 | FunWithFlags.Store.Persistent.Ecto |

### List of trial prospects

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Super admin, Trial prospects, Trial prospect |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Super admin | opening of the list |

**Effects**

| node | what |
| --- | --- |
| Trial prospect | scores shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Super admin | Trial prospects | order and page | attiva | lib/plausible_web/router.ex:130 | /cs/trial-prospects |
| 2 | Trial prospect | Trial prospects | scored teams | legge | extra/lib/plausible_web/live/customer_support/trial_prospects.ex:30 | TrialProspects.list |

### Feedback of a person

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Team member, Web app, Nolt |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team member | opening of the feedback board |

**Effects**

| node | what |
| --- | --- |
| Nolt | board opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Web app | choice of the menu item | attiva | lib/plausible_web/components/layouts/header.html.heex:107 | feedback_link |
| 2 | Web app | Nolt | signed identity of the person | attiva | lib/plausible_web/views/layout_view.ex:33 | feedback.plausible.io/sso |

### Retrieval of the exchange rates

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server runtime, Open Exchange Rates |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Server runtime | every 24 hours, in the ex_money library |

**Effects**

| node | what |
| --- | --- |
| Open Exchange Rates | rates kept in memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server runtime | Open Exchange Rates | request of the rates | chiama | config/runtime.exs:745 | retrieve_every |

### Rotation of the salts

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Salt rotation, Salt keeper, Salt |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Salt rotation | 0 0 * * * |

**Effects**

| node | what |
| --- | --- |
| Salt | salt of the day stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Salt rotation | Salt keeper | request of a new salt | chiama | lib/workers/rotate_salts.ex:11 | Salts.rotate |
| 2 | Salt keeper | Salt | new salt, and removal of the old ones | scrive | lib/plausible/session/salts.ex:86 | insert_all("salts" |

### Refresh of the caches

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Cache warmer, Site gate, Site, Shield rule cache, Shield rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Cache warmer | intervals of 25 seconds to 24 hours |

**Effects**

| node | what |
| --- | --- |
| Site | configurations in memory |
| Shield rule | rules in memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cache warmer | Site gate | refresh of the site configurations | attiva | lib/plausible/application.ex:75 | Plausible.Site.Cache.All |
| 2 | Site | Site gate | configuration of the sites | legge | lib/plausible/site/cache.ex:47 | def base_db_query |
| 3 | Cache warmer | Shield rule cache | refresh of the rules | attiva | lib/plausible/application.ex:106 | IPRuleCache.All |
| 4 | Shield rule | Shield rule cache | rules | legge | lib/plausible/shields.ex:203 | Repo.all( |

### Count of ingested events

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Event pipeline, Ingestion counters, Ingest counter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Event pipeline | telemetry event of the pipeline |

**Effects**

| node | what |
| --- | --- |
| Ingest counter | counts stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event pipeline | Ingestion counters | accepted or dropped event | attiva | lib/plausible/ingestion/event.ex:116 | :telemetry.execute |
| 2 | Ingestion counters | Ingest counter | counts per minute | scrive | lib/plausible/ingestion/counters.ex:83 | AsyncInsertRepo.insert_all |

### Transfer of the open visits

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Session transfer, Data folder, Session store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Session transfer | start of a new server |

**Effects**

| node | what |
| --- | --- |
| Session store | visits taken over |
| Data folder | socket used |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Data folder | Session transfer | socket of the old process | legge | lib/plausible/session/transfer.ex:129 | TinySock.list! |
| 2 | Session transfer | Session store | open visits | scrive | lib/plausible/session/transfer.ex:151 | @cmd_dump_cache |

### Store of events in a remote persistor

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Event pipeline, Remote persistor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Event pipeline | an accepted event, with PERSISTOR_BACKEND remote or embedded_with_relay |

**Effects**

| node | what |
| --- | --- |
| Remote persistor | event stored elsewhere |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event pipeline | Remote persistor | event and visit | chiama | lib/plausible/ingestion/persistor/remote.ex:78 | Req.post |

### Purge of a cached script

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | CDN cache purge, bunny.net |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | CDN cache purge | job of the purge_cdn_cache queue |

**Effects**

| node | what |
| --- | --- |
| bunny.net | cached script removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CDN cache purge | bunny.net | tag of the script | chiama | lib/workers/purge_cdn_cache.ex:54 | Req.post |

### Cleaning of expired invitations

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Invitation cleaning, Team invitation, Site transfer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Invitation cleaning | 0 1 * * * |

**Effects**

| node | what |
| --- | --- |
| Team invitation | removed |
| Site transfer | removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Invitation cleaning | Team invitation | expired invitations | scrive | lib/workers/clean_invitations.ex:17 | Repo.delete_all |
| 2 | Invitation cleaning | Site transfer | expired transfers | scrive | lib/workers/clean_invitations.ex:22 | Repo.delete_all |

### Cleaning of expired sessions

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | User session cleaning, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | User session cleaning | 30 */2 * * * |

**Effects**

| node | what |
| --- | --- |
| User session | removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User session cleaning | User session | expired sessions | scrive | lib/workers/clean_user_sessions.ex:20 | Repo.delete_all |

### Expiry of a changed domain

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Domain change expiry, Site configuration, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Domain change expiry | 0 */2 * * * |

**Effects**

| node | what |
| --- | --- |
| Site | old domain removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Domain change expiry | Site configuration | request of the expiry | chiama | lib/workers/expire_domain_change_transitions.ex:14 | expire_change_transitions |
| 2 | Site configuration | Site | old domain no longer accepted | scrive | lib/plausible/site/domain.ex:31 | Repo.update_all |

### Synchronisation of the location names

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, dati |
| nodes | Location data synchronisation, Location data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Location data synchronisation | 0 0 * * * |

**Effects**

| node | what |
| --- | --- |
| Location data | names refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Location data synchronisation | Location data | countries, regions and cities | scrive | lib/plausible/data_migration/locations_sync.ex:120 | insert_all(ClickhouseLocationData |

### Cutoff of the legacy time on page

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Time on page cutoff, Event, Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Time on page cutoff | 0 5 * * * |

**Effects**

| node | what |
| --- | --- |
| Site | cutoff stored |
| Event | events read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event | Time on page cutoff | presence of engagement events | legge | lib/workers/set_legacy_time_on_page_cutoff.ex:77 | ClickhouseRepo.one |
| 2 | Time on page cutoff | Site | cutoff date | scrive | lib/workers/set_legacy_time_on_page_cutoff.ex:31 | Repo.update_all |

### Cleaning of orphaned suppressions

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Email suppression cleaning, Email suppression |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Email suppression cleaning | 0 23 * * * |

**Effects**

| node | what |
| --- | --- |
| Email suppression | removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Email suppression cleaning | Email suppression | stale suppressions | scrive | lib/workers/clean_email_suppressions.ex:33 | EmailSuppressions.delete_all |

### Cleaning of a local import

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Imports and exports service, Local import cleaning, Data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Imports and exports service | a local CSV import |

**Effects**

| node | what |
| --- | --- |
| Data folder | files removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Imports and exports service | Local import cleaning | paths of the uploaded files | attiva | lib/plausible/imported/csv_importer.ex:36 | Oban.insert! |
| 2 | Local import cleaning | Data folder | removed files | scrive | lib/workers/local_import_analytics_cleaner.ex:17 | File.rm!(path) |

### Record of errors and traces

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server runtime, Telemetry, Sentry, OpenTelemetry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server runtime | start of the server, then each error and request |

**Effects**

| node | what |
| --- | --- |
| Sentry | error recorded |
| OpenTelemetry | trace recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server runtime | Telemetry | errors and spans | attiva | lib/plausible/application.ex:381 | def setup_sentry |
| 2 | Telemetry | Sentry | errors | trasferisce | lib/plausible/sentry/client.ex:17 | Finch.request |
| 3 | Telemetry | OpenTelemetry | traces and runtime metrics | trasferisce | config/runtime.exs:1018 | :opentelemetry_exporter |

### Exposure of the metrics

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Prometheus, Telemetry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Prometheus | GET /metrics |

**Effects**

| node | what |
| --- | --- |
| Prometheus | metrics read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Telemetry | request of the metrics | chiama | lib/plausible_web/endpoint.ex:72 | PromEx.Plug |
| 2 | Telemetry | Prometheus | metrics | trasferisce | lib/plausible_web/endpoint.ex:72 | PromEx.Plug |

### Check of the readiness

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Checkly, Health and system info, Postgres database, ClickHouse database, Pagerduty, Instatus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Checkly | frequency of the check |

**Effects**

| node | what |
| --- | --- |
| Postgres database | state read |
| ClickHouse database | state read |
| Pagerduty | alert raised |
| Instatus | alert raised |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checkly | Health and system info | periodic request | chiama | test/e2e/main.tf:62 | /api/health |
| 2 | Postgres database | Health and system info | probe | legge | lib/plausible_web/controllers/api/system_controller.ex:39 | Plausible.Repo, "SELECT 1" |
| 3 | ClickHouse database | Health and system info | probe | legge | lib/plausible_web/controllers/api/system_controller.ex:44 | Plausible.ClickhouseRepo |
| 4 | Checkly | Pagerduty | alert | trasferisce | test/e2e/main.tf:335 | pagerduty |
| 5 | Checkly | Instatus | alert | trasferisce | test/e2e/main.tf:57 | instatus |

### Load of the geolocation database

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server runtime, Geolocation, Geolocation database, MaxMind |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server runtime | start of the server |

**Effects**

| node | what |
| --- | --- |
| Geolocation database | database loaded |
| MaxMind | database downloaded when a licence is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server runtime | Geolocation | configured source | chiama | lib/plausible/application.ex:407 | Plausible.Geo.load_db |
| 2 | Geolocation database | Geolocation | file | legge | lib/plausible/geo.ex:63 | start_loader(@db, path) |
| 3 | Geolocation | MaxMind | download request | chiama | lib/plausible/geo.ex:60 | maxmind |

### Issue of a TLS certificate

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server runtime, Let's Encrypt, Data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server runtime | start of the Community Edition with HTTPS_PORT |

**Effects**

| node | what |
| --- | --- |
| Data folder | certificate stored |
| Let's Encrypt | certificate issued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server runtime | Let's Encrypt | certificate request | chiama | config/runtime.exs:498 | directory_url: acme_directory_url |
| 2 | Server runtime | Data folder | certificate | scrive | config/runtime.exs:485 | db_folder |

### Proxy of icons and pictures

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Sources, Icons and pictures, DuckDuckGo Icons, Gravatar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sources | GET /favicon/sources/:name and GET /avatar/:hash |

**Effects**

| node | what |
| --- | --- |
| DuckDuckGo Icons | icon returned |
| Gravatar | picture returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sources | Icons and pictures | name of a source | chiama | assets/js/dashboard/stats/sources/source-favicon.tsx:19 | /favicon/sources/ |
| 2 | Icons and pictures | DuckDuckGo Icons | domain | chiama | lib/plausible_web/plugs/favicon.ex:143 | icons.duckduckgo.com |
| 3 | Icons and pictures | Gravatar | hash of the e-mail | chiama | lib/plausible_web/controllers/avatar_controller.ex:22 | HTTPClient.impl().get |

### Domain of a site in two stores

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Site, Event, Imported statistics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Site | a site is created or removed |

**Effects**

| node | what |
| --- | --- |
| Event | events carry the id of the site |
| Imported statistics | figures carry the id of the site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site | Event | id of the site | stessa informazione | lib/plausible/ingestion/event.ex:288 | site_id: event.site.id |
| 2 | Site | Imported statistics | id of the site | stessa informazione | lib/plausible/purge.ex:51 | [site.id] |

### Build of the tracker variants

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Tracker compiler, Tracker script, Compiled tracker scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | npm run deploy in tracker |

**Effects**

| node | what |
| --- | --- |
| Compiled tracker scripts | variants written |
| Tracker script | sources read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Tracker compiler | command | attiva | tracker/package.json:8 | node compile.js |
| 2 | Tracker script | Tracker compiler | sources | legge | tracker/compiler/index.js:52 | bundleCode() |
| 3 | Tracker compiler | Compiled tracker scripts | minified variants | scrive | tracker/compiler/index.js:108 | fs.writeFileSync |

### Release of the tracker package

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Workflows, Tracker compiler, Tracker npm package, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | a pull request with a tracker-release label is merged |

**Effects**

| node | what |
| --- | --- |
| npm | package published |
| Tracker npm package | version and module updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Workflows | merged change with a release label | attiva | .github/workflows/tracker-script-npm-release.yml:6 | types: [closed] |
| 2 | Workflows | Tracker compiler | command | chiama | .github/workflows/tracker-script-npm-release.yml:39 | npm:prepare_release:patch |
| 3 | Tracker compiler | Tracker npm package | compiled module | scrive | tracker/package.json:16 | node compile.js |
| 4 | Workflows | npm | package | trasferisce | .github/workflows/tracker-script-npm-release.yml:55 | npm publish |

### Check of a tracker change

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Workflows, Tracker test site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | pull request that changes tracker |

**Effects**

| node | what |
| --- | --- |
| Tracker test site | tests run in three browsers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Workflows | pull request on the tracker | attiva | .github/workflows/tracker.yml:5 | pull_request |
| 2 | Workflows | Tracker test site | test command | chiama | .github/workflows/tracker.yml:41 | npm --prefix ./tracker test |

### Check of a server change

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Workflows, Server test suite, Dashboard end-to-end suite, Dashboard page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | push or pull request |

**Effects**

| node | what |
| --- | --- |
| Server test suite | tests run |
| Dashboard page | page tested |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Workflows | push or pull request | attiva | .github/workflows/elixir.yml:4 | pull_request |
| 2 | Workflows | Server test suite | test command of both editions | chiama | .github/workflows/elixir.yml:108 | mix test |
| 3 | Workflows | Dashboard end-to-end suite | test command | chiama | .github/workflows/elixir.yml:235 | npm --prefix ./e2e test |
| 4 | Dashboard end-to-end suite | Dashboard page | actions of a browser | chiama | e2e/playwright.config.ts:24 | baseURL |

### Publication of the container images

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Workflows, Server runtime, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | a version tag, or a push to master or stable |

**Effects**

| node | what |
| --- | --- |
| GitHub Container Registry | images published |
| Server runtime | release built |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Workflows | tag or push to a main branch | attiva | .github/workflows/build-public-images-ghcr.yml:5 | tags: ["v*"] |
| 2 | Workflows | Server runtime | image build | chiama | .github/workflows/build-public-images-ghcr.yml:62 | MIX_ENV=ce |
| 3 | Workflows | GitHub Container Registry | images of the two editions | trasferisce | .github/workflows/build-public-images-ghcr.yml:58 | push=true |

### Build of the release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Server runtime, DB-IP, Geolocation database, Tracker compiler, Compiled tracker scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | build of the Dockerfile |

**Effects**

| node | what |
| --- | --- |
| Compiled tracker scripts | scripts in the image |
| Geolocation database | database in the image |
| DB-IP | database downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Server runtime | image build | attiva | Dockerfile:63 | mix release plausible |
| 2 | Server runtime | Tracker compiler | command | chiama | Dockerfile:55 | npm run deploy --prefix ./tracker |
| 3 | Tracker compiler | Compiled tracker scripts | variants | scrive | tracker/compiler/index.js:108 | fs.writeFileSync |
| 4 | Server runtime | DB-IP | download request | chiama | lib/mix/tasks/download_country_database.ex:23 | HTTPoison.get! |
| 5 | Server runtime | Geolocation database | country database | scrive | lib/mix/tasks/download_country_database.ex:37 | File.write! |

### Migration of the databases

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Migrations, Postgres database, ClickHouse database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | db migrate |

**Effects**

| node | what |
| --- | --- |
| Postgres database | schema migrated |
| ClickHouse database | schema migrated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Migrations | command of the container | attiva | rel/docker-entrypoint.sh:8 | exec /app/ |
| 2 | Migrations | Postgres database | tables | scrive | lib/plausible_release.ex:63 | interweave_migrate |
| 3 | Migrations | ClickHouse database | tables | scrive | lib/plausible_release.ex:63 | interweave_migrate |

### Publication of the code documentation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Workflows, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | push to master |

**Effects**

| node | what |
| --- | --- |
| Github Pages | documentation published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Workflows | push to master | attiva | .github/workflows/publish-docs.yml:5 | master |
| 2 | Workflows | Github Pages | generated documentation | trasferisce | .github/workflows/publish-docs.yml:59 | publish_dir: ./doc |

### Update of the reachability checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Workflows, Reachability checks, Terraform, Checkly |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | push to master that changes the checks |

**Effects**

| node | what |
| --- | --- |
| Checkly | checks updated |
| Terraform | state updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Workflows | change of the declared checks | attiva | .github/workflows/terraform-e2e.yml:8 | test/e2e/**.tf |
| 2 | Workflows | Reachability checks | apply command | chiama | .github/workflows/terraform-e2e.yml:98 | terraform apply |
| 3 | Reachability checks | Terraform | state | scrive | test/e2e/main.tf:11 | checkly-e2e |
| 4 | Reachability checks | Checkly | checks | scrive | test/e2e/main.tf:37 | provider "checkly" |

### Check of the address registries

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Workflows, IANA |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Workflows | 0 9 1 * * |

**Effects**

| node | what |
| --- | --- |
| IANA | registries compared with the committed ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workflows | IANA | download of the registries | chiama | .github/workflows/iana-registry-check.yml:31 | mix download_ip_registries |

### Load test of the ingestion

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Load test, Event endpoint |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | make loadtest-client |

**Effects**

| node | what |
| --- | --- |
| Event endpoint | events received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Load test | command | attiva | Makefile:118 | k6 run test/load/script.js |
| 2 | Load test | Event endpoint | events | chiama | test/load/script.js:46 | http.post |

### Start of the development services

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Development services, Postgres, ClickHouse, MinIO, Browserless, SimpleSAMLphp, CoreDNS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | make postgres, clickhouse, minio, browserless, sso, mock-dns |

**Effects**

| node | what |
| --- | --- |
| Postgres | started |
| ClickHouse | started |
| MinIO | started |
| Browserless | started |
| SimpleSAMLphp | started |
| CoreDNS | started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Development services | make target | attiva | Makefile:44 | postgres: |
| 2 | Development services | Postgres | container | attiva | Makefile:45 | docker run $(PG_FLAGS) |
| 3 | Development services | ClickHouse | container | attiva | Makefile:33 | docker run $(CH_FLAGS) |
| 4 | Development services | MinIO | container | attiva | Makefile:60 | --name plausible_minio |
| 5 | Development services | Browserless | container | attiva | Makefile:56 | browserless: |
| 6 | Development services | SimpleSAMLphp | container | attiva | Makefile:74 | docker run --name=idp |
| 7 | Development services | CoreDNS | container | attiva | Makefile:107 | mock-dns |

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
| mix-project | . | mix.exs |
| npm-package | assets | assets/package.json |
| npm-package | e2e | e2e/package.json |
| npm-package | tracker | tracker/package.json |
| npm-package | tracker/npm_package | tracker/npm_package/package.json |
| terraform-module | test/e2e | test/e2e/main.tf |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | lint | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plausible | module | app | web | yes | . | mix | mix.exs | mix.lock | elixir, markup, css, sql, shell | `[{"tool": "elixir", "version": "~> 1.18", "declared_in": "mix.exs"}, {"tool": "elixir", "version": "1.20.4-otp-28", "declared_in": ".tool-versions"}, {"tool": "erlang", "version": "28.5.0.5", "declared_in": ".tool-versions"}, {"tool": "elixir", "version": "1.20.4 on erlang 28.5.0.5", "declared_in": "Dockerfile"}, {"tool": "tailwind", "version": "4.1.12", "declared_in": "config/config.exs"}, {"tool": "esbuild", "version": "0.17.11", "declared_in": "config/config.exs"}]` | phoenix, phoenix-liveview, ecto, postgrex, ecto_ch, oban, bamboo, finch, req, tailwind, esbuild, open_api_spex, fun_with_flags, ex_aws, opentelemetry, prom_ex, sentry, locus, mjml, simple_saml, site_encrypt, ex_unit, mox, credo, dialyxir, docker | `{"command": "mix phx.server", "declared_in": "Makefile", "port": 8000}` | `{"command": "mix test", "declared_in": "mix.exs"}` | `{"command": "mix credo", "declared_in": ".github/workflows/elixir.yml"}` | Phoenix web analytics application that collects events, stores them in ClickHouse and serves the dashboard, the API and the site settings. |
| assets | module | app | web | yes | assets | npm | assets/package.json | assets/package-lock.json | typescript, javascript, css | `[{"tool": "node", "version": "24.22.1", "declared_in": ".tool-versions"}, {"tool": "node", "version": "24.22.1-alpine3.23", "declared_in": "Dockerfile"}]` | react, react-router, tanstack-query, headlessui, alpinejs, d3, tailwind, jest, testing-library, typescript, eslint, prettier, stylelint |  | `{"command": "TZ=UTC jest", "declared_in": "assets/package.json"}` | `{"command": "npm run eslint && npm run stylelint", "declared_in": "assets/package.json"}` | React and TypeScript dashboard front end bundled by Mix into the server's static files. |
| e2e | support | test |  | no | e2e | npm | e2e/package.json | e2e/package-lock.json | typescript | `[{"tool": "node", "version": "24.22.1", "declared_in": ".tool-versions"}]` | playwright, typescript, eslint, prettier |  | `{"command": "npx playwright test", "declared_in": "e2e/package.json"}` | `{"command": "eslint", "declared_in": "e2e/package.json"}` | Playwright end-to-end suite that drives the dashboard, team and site settings pages of a running server. |
|  | module | library |  | no | tracker | npm | tracker/package.json | tracker/package-lock.json | javascript, typescript, markup | `[{"tool": "node", "version": "24.22.1", "declared_in": ".tool-versions"}, {"tool": "node", "version": "24.22.1", "declared_in": ".github/workflows/tracker.yml"}]` | rollup, swc, threads, autoconsent, playwright, express, typescript, eslint, prettier | `{"command": "node test/support/server.js", "declared_in": "tracker/package.json", "port": 3000}` | `{"command": "npx playwright test", "declared_in": "tracker/package.json"}` | `{"command": "eslint", "declared_in": "tracker/package.json"}` | Source of the Plausible tracking script, compiled with Rollup into the script variants the server serves and the npm package publishes. |
| @plausible-analytics/tracker | module | library |  | no | tracker/npm_package | npm | tracker/npm_package/package.json |  | typescript |  | npm |  |  |  | Published npm package of the Plausible frontend tracking library, holding the compiled script and its type definitions. |
|  | support | test |  | no | test/e2e | terraform | test/e2e/main.tf |  | hcl |  | terraform, checkly |  |  |  | Terraform configuration of the Checkly checks that monitor the hosted product. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | assets | plausible | assets/js/dashboard/util/url.ts:7 | assets/js/dashboard/api.ts:176 | same origin, /api/stats/:domain and /api/:domain |
| codegen | assets | plausible | priv/json-schemas/query-api-schema.json | assets/package.json:13 | json2ts on the query schema |
| build-dependency | plausible | assets | config/config.exs:24 | config/config.exs:23 | esbuild and tailwind of Mix bundle assets into priv/static |
| dependency | plausible | tracker | Dockerfile:55, config/dev.exs:17 | lib/plausible_web/tracker.ex:11 | compiled scripts in priv/tracker/js, read at compile time and served |
| dependency | plausible | tracker | extra/lib/plausible/installation_support/checks/verify_installation.ex:11 | extra/lib/plausible/installation_support/checks/detection.ex:19 | compiled scripts in priv/tracker/installation_support |
| http | tracker | plausible | tracker/src/track.js:163 | tracker/src/networking.js:24 | POST of the event to the endpoint of the script configuration |
| build-dependency | tracker | @plausible-analytics/tracker | tracker/package.json:15 | tracker/package.json:16 | compile.js writes the module of the package |
| http | e2e | plausible | e2e/playwright.config.ts:74 | e2e/playwright.config.ts:24 | BASE_URL; the web server of the tests is mix phx.server with MIX_ENV=e2e_test |
| http | test/e2e | plausible | test/e2e/main.tf:62 | test/e2e/main.tf:62 | checks of the hosted product |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | mix.exs, Makefile, config/runtime.exs, .github/workflows/elixir.yml | postgresql | lib/plausible/repo.ex |
|  | database | mix.exs, Makefile, config/runtime.exs, .github/workflows/elixir.yml | clickhouse | lib/plausible/clickhouse_repo.ex, lib/plausible/ingest_repo.ex, lib/plausible/async_insert_repo.ex, lib/plausible/deletion_repo.ex, lib/plausible/imported/csv_importer.ex, lib/workers/export_analytics.ex |
|  | servizio o API | mix.exs, config/runtime.exs | aws.s3 | lib/plausible/s3.ex::export_upload_multipart, lib/plausible/s3.ex::import_presign_upload, lib/plausible/s3.ex::download_url, lib/plausible/exports.ex::get_s3_export!, lib/plausible/exports.ex::delete_s3_export! |
|  | servizio o API | Makefile, .github/workflows/elixir.yml | minio | lib/plausible/s3.ex |
|  | servizio o API | Makefile, config/runtime.exs | browserless | extra/lib/plausible/installation_support/checks/detection.ex::perform, extra/lib/plausible/installation_support/checks/verify_installation.ex::perform |
|  | servizio o API | Makefile | simplesamlphp |  |
|  | servizio o API | Makefile | coredns |  |
| SMTP server | servizio o API | mix.exs, config/runtime.exs |  | lib/plausible/mailer.ex::send |
|  | servizio o API | mix.exs, config/runtime.exs | postmark | lib/plausible/mailer.ex::send, lib/plausible/postmark.ex::delete_suppression, lib/plausible/postmark.ex::backfill_suppressions |
|  | servizio o API | config/runtime.exs | mailgun | lib/plausible/mailer.ex::send |
|  | servizio o API | config/runtime.exs | mandrill | lib/plausible/mailer.ex::send |
|  | servizio o API | config/runtime.exs | sendgrid | lib/plausible/mailer.ex::send |
|  | servizio o API | mix.exs, config/runtime.exs | sentry | lib/plausible/sentry/client.ex::post |
| OpenTelemetry Collector | servizio o API | mix.exs, config/runtime.exs |  | lib/plausible/application.ex::setup_opentelemetry |
|  | servizio o API | mix.exs, config/runtime.exs | prometheus | lib/plausible/prom_ex.ex |
|  | servizio o API | config/runtime.exs | paddle | lib/plausible/billing/paddle_classic/api.ex, lib/plausible/billing/paddle_billing/api.ex, lib/plausible_web/components/billing/billing.ex |
|  | servizio o API | config/runtime.exs | google.oauth | lib/plausible/google/api.ex::import_authorize_url, lib/plausible/google/http.ex::fetch_access_token!, lib/plausible/google/http.ex::refresh_auth_token |
|  | servizio o API | lib/plausible/google/ga4/http.ex | google.analytics | lib/plausible/google/ga4/http.ex::get_report, lib/plausible/google/ga4/http.ex::list_accounts_for_user, lib/plausible/google/ga4/http.ex::get_property |
| Google Search Console | servizio o API | lib/plausible/google/http.ex |  | lib/plausible/google/http.ex::list_sites, lib/plausible/google/http.ex::list_stats |
|  | servizio o API | config/runtime.exs | help-scout | extra/lib/plausible/help_scout.ex |
|  | servizio o API | config/runtime.exs | maxmind | lib/plausible/geo.ex::load_db |
| DB-IP | servizio o API | lib/mix/tasks/download_country_database.ex |  | lib/mix/tasks/download_country_database.ex::run |
|  | servizio o API | assets/package.json, config/runtime.exs | friendly-captcha | lib/plausible_web/captcha.ex::verify |
|  | servizio o API | mix.exs, config/runtime.exs | lets-encrypt | lib/plausible_web/endpoint.ex |
| bunny.net | servizio o API | config/runtime.exs |  | lib/workers/purge_cdn_cache.ex::perform |
|  | servizio o API | lib/plausible_web/plugs/favicon.ex | duckduckgo-icons | lib/plausible_web/plugs/favicon.ex::call |
|  | servizio o API | lib/plausible_web/controllers/avatar_controller.ex | gravatar | lib/plausible_web/controllers/avatar_controller.ex::avatar |
| Open Exchange Rates | servizio o API | mix.exs, config/runtime.exs |  |  |
| Nolt | servizio o API | config/runtime.exs |  | lib/plausible_web/views/layout_view.ex::feedback_link |
| Remote persistor | servizio o API | config/runtime.exs |  | lib/plausible/ingestion/persistor/remote.ex |
| SAML identity provider | servizio o API | mix.exs |  | extra/lib/plausible_web/sso/real_saml_adapter.ex::signin, extra/lib/plausible_web/sso/real_saml_adapter.ex::consume |
| Checkly | servizio o API | test/e2e/main.tf |  |  |
|  | servizio o API | test/e2e/main.tf | pagerduty |  |
| Instatus | servizio o API | test/e2e/main.tf |  |  |
|  | servizio o API | test/e2e/main.tf, .github/workflows/terraform-e2e.yml | terraform |  |
|  | servizio o API | .github/workflows | github.actions |  |
| GitHub Container Registry | servizio o API | .github/workflows/build-public-images-ghcr.yml, .github/workflows/build-private-images-ghcr.yml |  |  |
|  | servizio o API | .github/workflows/tracker-script-npm-release.yml | npm |  |
|  | servizio o API | .github/workflows/publish-docs.yml | github.pages |  |
| IANA | servizio o API | lib/mix/tasks/download_ip_registries.ex |  | lib/mix/tasks/download_ip_registries.ex::run |

## 9. Entry points

### route

| kind | module | method | path | to | env | handler | at | literal | edition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| forward | plausible | ANY | /sent-emails | Bamboo.SentEmailViewerPlug | dev, ce_dev, e2e_test | lib/plausible_web/router.ex | lib/plausible_web/router.ex:108 |  |  |
| forward | plausible | ANY | /sent-emails-api | Bamboo.SentEmailApiPlug | dev, ce_dev, e2e_test | lib/plausible_web/router.ex | lib/plausible_web/router.ex:109 |  |  |
|  | plausible | GET | /.well-known/oauth-protected-resource/mcp |  |  | lib/plausible_web/controllers/oauth/metadata_controller.ex::mcp_protected_resource | lib/plausible_web/router.ex:116 | /oauth-protected-resource/mcp |  |
|  | plausible | GET | /.well-known/oauth-authorization-server |  |  | lib/plausible_web/controllers/oauth/metadata_controller.ex::authorization_server | lib/plausible_web/router.ex:118 | /oauth-authorization-server |  |
| live | plausible | GET | /cs |  |  | extra/lib/plausible_web/live/customer_support.ex | lib/plausible_web/router.ex:128 |  | ee |
| live | plausible | GET | /cs/trial-prospects |  |  | extra/lib/plausible_web/live/customer_support/trial_prospects.ex | lib/plausible_web/router.ex:130 |  | ee |
| live | plausible | GET | /cs/email-suppressions |  |  | extra/lib/plausible_web/live/customer_support/email_suppressions.ex | lib/plausible_web/router.ex:133 |  | ee |
| live | plausible | GET | /cs/teams/team/:id |  |  | extra/lib/plausible_web/live/customer_support/team.ex | lib/plausible_web/router.ex:136 |  | ee |
| live | plausible | GET | /cs/users/user/:id |  |  | extra/lib/plausible_web/live/customer_support/user.ex | lib/plausible_web/router.ex:137 |  | ee |
| live | plausible | GET | /cs/sites/site/:id |  |  | extra/lib/plausible_web/live/customer_support/site.ex | lib/plausible_web/router.ex:138 |  | ee |
| forward | plausible | ANY | /flags | FunWithFlags.UI.Router |  | lib/plausible_web/plugs/super_admin_only_plug.ex | lib/plausible_web/router.ex:144 |  | ee |
|  | plausible | GET | /dev/billing/create-subscription-form/:plan_id |  | dev, test, e2e_test | test/support/dev/controllers/dev_subscription_controller.ex::create_form | lib/plausible_web/router.ex:155 | /billing/create-subscription-form/:plan_id | ee |
|  | plausible | GET | /dev/billing/update-subscription-form |  | dev, test, e2e_test | test/support/dev/controllers/dev_subscription_controller.ex::update_form | lib/plausible_web/router.ex:156 | /billing/update-subscription-form | ee |
|  | plausible | GET | /dev/billing/cancel-subscription-form |  | dev, test, e2e_test | test/support/dev/controllers/dev_subscription_controller.ex::cancel_form | lib/plausible_web/router.ex:157 | /billing/cancel-subscription-form | ee |
|  | plausible | POST | /dev/billing/create-subscription/:plan_id |  | dev, test, e2e_test | test/support/dev/controllers/dev_subscription_controller.ex::create | lib/plausible_web/router.ex:159 | /billing/create-subscription/:plan_id | ee |
|  | plausible | POST | /dev/billing/update-subscription |  | dev, test, e2e_test | test/support/dev/controllers/dev_subscription_controller.ex::update | lib/plausible_web/router.ex:160 | /billing/update-subscription | ee |
|  | plausible | POST | /dev/billing/cancel-subscription |  | dev, test, e2e_test | test/support/dev/controllers/dev_subscription_controller.ex::cancel | lib/plausible_web/router.ex:161 | /billing/cancel-subscription | ee |
|  | plausible | GET | /plug-tests/basic |  | test, ce_test, e2e_test | test/support/test_controller.ex::browser_basic | lib/plausible_web/router.ex:172 | /basic |  |
|  | plausible | GET | /plug-tests/:domain/shared-link/:slug |  | test, ce_test, e2e_test | test/support/test_controller.ex::browser_basic | lib/plausible_web/router.ex:173 | /:domain/shared-link/:slug |  |
|  | plausible | GET | /plug-tests/:domain/with-domain |  | test, ce_test, e2e_test | test/support/test_controller.ex::browser_basic | lib/plausible_web/router.ex:174 | /:domain/with-domain |  |
|  | plausible | GET | /plug-tests/api-basic |  | test, ce_test, e2e_test | test/support/test_controller.ex::api_basic | lib/plausible_web/router.ex:180 | /api-basic |  |
|  | plausible | GET | /plug-tests/:domain/api-with-domain |  | test, ce_test, e2e_test | test/support/test_controller.ex::api_basic | lib/plausible_web/router.ex:181 | /:domain/api-with-domain |  |
|  | plausible | POST | /e2e-tests/stats |  | e2e_test | test/support/dev/controllers/e2e_controller.ex::populate_stats | lib/plausible_web/router.ex:192 | /stats | ee |
|  | plausible | POST | /e2e-tests/funnel |  | e2e_test | test/support/dev/controllers/e2e_controller.ex::create_funnel | lib/plausible_web/router.ex:193 | /funnel | ee |
|  | plausible | GET | /e2e-tests/funnel |  | e2e_test | test/support/dev/controllers/e2e_controller.ex::get_funnel | lib/plausible_web/router.ex:194 | /funnel | ee |
|  | plausible | POST | /e2e-tests/goal |  | e2e_test | test/support/dev/controllers/e2e_controller.ex::create_goal | lib/plausible_web/router.ex:195 | /goal | ee |
|  | plausible | PUT | /e2e-tests/verification |  | e2e_test | test/support/dev/controllers/e2e_controller.ex::put_verification_scenario | lib/plausible_web/router.ex:196 | /verification | ee |
|  | plausible | GET | /sso/login |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::login_form | lib/plausible_web/router.ex:221 | /login | ee |
|  | plausible | POST | /sso/login |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::login | lib/plausible_web/router.ex:222 | /login | ee |
|  | plausible | GET | /sso/saml/signin/:integration_id |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::saml_signin | lib/plausible_web/router.ex:231 | /signin/:integration_id | ee |
|  | plausible | POST | /sso/saml/consume/:integration_id |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::saml_consume | lib/plausible_web/router.ex:234 | /consume/:integration_id | ee |
|  | plausible | POST | /sso/saml/csp-report |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::csp_report | lib/plausible_web/router.ex:235 | /csp-report | ee |
|  | plausible | GET | /api/plugins/spec/openapi | OpenApiSpex.Plug.RenderSpec |  | lib/plausible_web/plugins/api/spec.ex | lib/plausible_web/router.ex:251 | /openapi |  |
|  | plausible | GET | /api/plugins/spec/swagger-ui | OpenApiSpex.Plug.SwaggerUI |  | lib/plausible_web/plugins/api/spec.ex | lib/plausible_web/router.ex:252 | /swagger-ui |  |
|  | plausible | GET | /api/plugins/v1/capabilities |  |  | lib/plausible_web/plugins/api/controllers/capabilities.ex::index | lib/plausible_web/router.ex:258 | "/", Capabilities |  |
|  | plausible | GET | /api/plugins/v1/shared_links |  |  | lib/plausible_web/plugins/api/controllers/shared_links.ex::index | lib/plausible_web/router.ex:264 | /shared_links |  |
|  | plausible | GET | /api/plugins/v1/shared_links/:id |  |  | lib/plausible_web/plugins/api/controllers/shared_links.ex::get | lib/plausible_web/router.ex:265 | /shared_links/:id |  |
|  | plausible | PUT | /api/plugins/v1/shared_links |  |  | lib/plausible_web/plugins/api/controllers/shared_links.ex::create | lib/plausible_web/router.ex:266 | /shared_links |  |
|  | plausible | GET | /api/plugins/v1/goals |  |  | lib/plausible_web/plugins/api/controllers/goals.ex::index | lib/plausible_web/router.ex:268 | /goals |  |
|  | plausible | GET | /api/plugins/v1/goals/:id |  |  | lib/plausible_web/plugins/api/controllers/goals.ex::get | lib/plausible_web/router.ex:269 | /goals/:id |  |
|  | plausible | PUT | /api/plugins/v1/goals |  |  | lib/plausible_web/plugins/api/controllers/goals.ex::create | lib/plausible_web/router.ex:270 | /goals |  |
|  | plausible | GET | /api/plugins/v1/funnels/:id |  |  | extra/lib/plausible_web/plugins/api/controllers/funnels.ex::get | lib/plausible_web/router.ex:273 | /funnels/:id | ee |
|  | plausible | GET | /api/plugins/v1/funnels |  |  | extra/lib/plausible_web/plugins/api/controllers/funnels.ex::index | lib/plausible_web/router.ex:274 | /funnels | ee |
|  | plausible | PUT | /api/plugins/v1/funnels |  |  | extra/lib/plausible_web/plugins/api/controllers/funnels.ex::create | lib/plausible_web/router.ex:275 | /funnels | ee |
|  | plausible | DELETE | /api/plugins/v1/goals/:id |  |  | lib/plausible_web/plugins/api/controllers/goals.ex::delete | lib/plausible_web/router.ex:278 | /goals/:id |  |
|  | plausible | DELETE | /api/plugins/v1/goals |  |  | lib/plausible_web/plugins/api/controllers/goals.ex::delete_bulk | lib/plausible_web/router.ex:279 | /goals |  |
|  | plausible | PUT | /api/plugins/v1/custom_props |  |  | lib/plausible_web/plugins/api/controllers/custom_props.ex::enable | lib/plausible_web/router.ex:281 | /custom_props |  |
|  | plausible | DELETE | /api/plugins/v1/custom_props |  |  | lib/plausible_web/plugins/api/controllers/custom_props.ex::disable | lib/plausible_web/router.ex:282 | /custom_props |  |
|  | plausible | GET | /api/plugins/v1/tracker_script_configuration |  |  | lib/plausible_web/plugins/api/controllers/tracker_script_configuration.ex::get | lib/plausible_web/router.ex:284 | /tracker_script_configuration |  |
|  | plausible | PUT | /api/plugins/v1/tracker_script_configuration |  |  | lib/plausible_web/plugins/api/controllers/tracker_script_configuration.ex::update | lib/plausible_web/router.ex:285 | /tracker_script_configuration |  |
|  | plausible | GET | /api/stats/:domain/funnels/:id |  |  | lib/plausible_web/controllers/api/stats_controller.ex::funnel | lib/plausible_web/router.ex:294 | /:domain/funnels/:id | ee |
|  | plausible | POST | /api/stats/:domain/exploration/next |  |  | lib/plausible_web/controllers/api/stats_controller.ex::exploration_next | lib/plausible_web/router.ex:296 | /:domain/exploration/next | ee |
|  | plausible | POST | /api/stats/:domain/exploration/funnel |  |  | lib/plausible_web/controllers/api/stats_controller.ex::exploration_funnel | lib/plausible_web/router.ex:297 | /:domain/exploration/funnel | ee |
|  | plausible | POST | /api/stats/:domain/exploration/next-with-funnel |  |  | lib/plausible_web/controllers/api/stats_controller.ex::exploration_next_with_funnel | lib/plausible_web/router.ex:299 | /:domain/exploration/next-with-funnel | ee |
|  | plausible | POST | /api/stats/:domain/query |  |  | lib/plausible_web/controllers/api/stats_controller.ex::query | lib/plausible_web/router.ex:305 | /:domain/query |  |
|  | plausible | POST | /api/stats/:domain/export |  |  | lib/plausible_web/controllers/api/stats_controller.ex::csv_export | lib/plausible_web/router.ex:306 | /:domain/export |  |
|  | plausible | GET | /api/stats/:domain/google-search-terms |  |  | lib/plausible_web/controllers/api/stats_controller.ex::google_search_terms | lib/plausible_web/router.ex:307 | /:domain/google-search-terms |  |
|  | plausible | GET | /api/stats/:domain/current-visitors |  |  | lib/plausible_web/controllers/api/stats_controller.ex::current_visitors | lib/plausible_web/router.ex:308 | /:domain/current-visitors |  |
|  | plausible | GET | /api/stats/:domain/suggestions/:filter_name |  |  | lib/plausible_web/controllers/api/stats_controller.ex::filter_suggestions | lib/plausible_web/router.ex:309 | /:domain/suggestions/:filter_name |  |
|  | plausible | GET | /api/stats/:domain/suggestions/custom-prop-values/:prop_key |  |  | lib/plausible_web/controllers/api/stats_controller.ex::custom_prop_value_filter_suggestions | lib/plausible_web/router.ex:311 | /:domain/suggestions/custom-prop-values/:prop_key |  |
|  | plausible | POST | /api/:domain/segments |  |  | lib/plausible_web/controllers/api/internal/segments_controller.ex::create | lib/plausible_web/router.ex:319 | post "/" |  |
|  | plausible | PATCH | /api/:domain/segments/:segment_id |  |  | lib/plausible_web/controllers/api/internal/segments_controller.ex::update | lib/plausible_web/router.ex:320 | /:segment_id |  |
|  | plausible | DELETE | /api/:domain/segments/:segment_id |  |  | lib/plausible_web/controllers/api/internal/segments_controller.ex::delete | lib/plausible_web/router.ex:321 | /:segment_id |  |
|  | plausible | GET | /api/:domain/segments/:segment_id/shared-links |  |  | lib/plausible_web/controllers/api/internal/segments_controller.ex::get_related_shared_links | lib/plausible_web/router.ex:322 | /:segment_id/shared-links |  |
|  | plausible | GET | /api/:domain/annotations |  |  | lib/plausible_web/controllers/api/internal/annotations_controller.ex::index | lib/plausible_web/router.ex:327 | get "/" |  |
|  | plausible | POST | /api/:domain/annotations |  |  | lib/plausible_web/controllers/api/internal/annotations_controller.ex::create | lib/plausible_web/router.ex:328 | post "/" |  |
|  | plausible | PATCH | /api/:domain/annotations/:annotation_id |  |  | lib/plausible_web/controllers/api/internal/annotations_controller.ex::update | lib/plausible_web/router.ex:329 | /:annotation_id |  |
|  | plausible | DELETE | /api/:domain/annotations/:annotation_id |  |  | lib/plausible_web/controllers/api/internal/annotations_controller.ex::delete | lib/plausible_web/router.ex:330 | /:annotation_id |  |
|  | plausible | GET | /api/v1/stats/realtime/visitors |  |  | lib/plausible_web/controllers/api/external_stats_controller.ex::realtime_visitors | lib/plausible_web/router.ex:338 | /realtime/visitors |  |
|  | plausible | GET | /api/v1/stats/aggregate |  |  | lib/plausible_web/controllers/api/external_stats_controller.ex::aggregate | lib/plausible_web/router.ex:339 | /aggregate |  |
|  | plausible | GET | /api/v1/stats/breakdown |  |  | lib/plausible_web/controllers/api/external_stats_controller.ex::breakdown | lib/plausible_web/router.ex:340 | /breakdown |  |
|  | plausible | GET | /api/v1/stats/timeseries |  |  | lib/plausible_web/controllers/api/external_stats_controller.ex::timeseries | lib/plausible_web/router.ex:341 | /timeseries |  |
|  | plausible | POST | /api/v2/query |  |  | lib/plausible_web/controllers/api/external_query_api_controller.ex::query | lib/plausible_web/router.ex:354 | /query |  |
|  | plausible | GET | /api/docs/query/schema.json |  |  | lib/plausible_web/controllers/api/external_query_api_controller.ex::schema | lib/plausible_web/router.ex:358 | /query/schema.json |  |
|  | plausible | POST | /api/docs/query |  |  | lib/plausible_web/controllers/api/external_query_api_controller.ex::query | lib/plausible_web/router.ex:363 | /query |  |
|  | plausible | GET | /api/v1/sites |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::index | lib/plausible_web/router.ex:374 | get "/" | ee |
|  | plausible | GET | /api/v1/sites/teams |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::teams_index | lib/plausible_web/router.ex:375 | /teams | ee |
|  | plausible | GET | /api/v1/sites/goals |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::goals_index | lib/plausible_web/router.ex:378 | /goals | ee |
|  | plausible | GET | /api/v1/sites/custom-props |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::custom_props_index | lib/plausible_web/router.ex:379 | /custom-props | ee |
|  | plausible | GET | /api/v1/sites/guests |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::guests_index | lib/plausible_web/router.ex:380 | /guests | ee |
|  | plausible | GET | /api/v1/sites/:site_id |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::get_site | lib/plausible_web/router.ex:381 | /:site_id | ee |
|  | plausible | POST | /api/v1/sites |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::create_site | lib/plausible_web/router.ex:388 | post "/" | ee |
|  | plausible | PUT | /api/v1/sites/shared-links |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::find_or_create_shared_link | lib/plausible_web/router.ex:391 | /shared-links | ee |
|  | plausible | PUT | /api/v1/sites/goals |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::find_or_create_goal | lib/plausible_web/router.ex:393 | /goals | ee |
|  | plausible | DELETE | /api/v1/sites/goals/:goal_id |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::delete_goal | lib/plausible_web/router.ex:394 | /goals/:goal_id | ee |
|  | plausible | PUT | /api/v1/sites/custom-props |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::add_custom_prop | lib/plausible_web/router.ex:396 | /custom-props | ee |
|  | plausible | DELETE | /api/v1/sites/custom-props/*property |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::delete_custom_prop | lib/plausible_web/router.ex:398 | /custom-props/*property | ee |
|  | plausible | PUT | /api/v1/sites/guests |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::find_or_create_guest | lib/plausible_web/router.ex:400 | /guests | ee |
|  | plausible | DELETE | /api/v1/sites/guests/:email |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::delete_guest | lib/plausible_web/router.ex:401 | /guests/:email | ee |
|  | plausible | PUT | /api/v1/sites/:site_id |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::update_site | lib/plausible_web/router.ex:403 | /:site_id | ee |
|  | plausible | DELETE | /api/v1/sites/:site_id |  |  | extra/lib/plausible_web/controllers/api/external_sites_controller.ex::delete_site | lib/plausible_web/router.ex:404 | /:site_id | ee |
|  | plausible | POST | /api/event |  |  | lib/plausible_web/controllers/api/external_controller.ex::event | lib/plausible_web/router.ex:414 | /event |  |
|  | plausible | GET | /api/error |  |  | lib/plausible_web/controllers/api/external_controller.ex::error | lib/plausible_web/router.ex:415 | /error |  |
|  | plausible | GET | /api/health |  |  | lib/plausible_web/controllers/api/system_controller.ex::readiness | lib/plausible_web/router.ex:417 | /health |  |
|  | plausible | GET | /api/system |  |  | lib/plausible_web/controllers/api/system_controller.ex::info | lib/plausible_web/router.ex:421 | get "/" |  |
|  | plausible | GET | /api/system/health/live |  |  | lib/plausible_web/controllers/api/system_controller.ex::liveness | lib/plausible_web/router.ex:422 | /health/live |  |
|  | plausible | GET | /api/system/health/ready |  |  | lib/plausible_web/controllers/api/system_controller.ex::readiness | lib/plausible_web/router.ex:423 | /health/ready |  |
|  | plausible | POST | /api/postmark/webhook |  |  | lib/plausible_web/controllers/api/postmark_controller.ex::webhook | lib/plausible_web/router.ex:430 | /postmark/webhook | ee |
|  | plausible | POST | /api/paddle/webhook |  |  | lib/plausible_web/controllers/api/paddle_classic_controller.ex::webhook | lib/plausible_web/router.ex:433 | /paddle/webhook |  |
|  | plausible | GET | /api/paddle/currency |  |  | lib/plausible_web/controllers/api/paddle_classic_controller.ex::currency | lib/plausible_web/router.ex:434 | /paddle/currency |  |
|  | plausible | PUT | /api/:domain/disable-feature |  |  | lib/plausible_web/controllers/api/internal_controller.ex::disable_feature | lib/plausible_web/router.ex:436 | /:domain/disable-feature |  |
|  | plausible | PUT | /api/:domain/complete-onboarding |  |  | lib/plausible_web/controllers/api/internal_controller.ex::complete_onboarding | lib/plausible_web/router.ex:437 | /:domain/complete-onboarding |  |
|  | plausible | GET | /api/sites |  |  | lib/plausible_web/controllers/api/internal_controller.ex::sites | lib/plausible_web/router.ex:439 | /sites |  |
| live | plausible | GET | /register |  |  | lib/plausible_web/live/register_form.ex | lib/plausible_web/router.ex:453 |  |  |
| live | plausible | GET | /register/invitation/:invitation_id |  |  | lib/plausible_web/live/register_form.ex | lib/plausible_web/router.ex:465 |  |  |
|  | plausible | GET | /activate |  |  | lib/plausible_web/controllers/auth_controller.ex::activate_form | lib/plausible_web/router.ex:472 |  |  |
|  | plausible | POST | /activate/request-code |  |  | lib/plausible_web/controllers/auth_controller.ex::request_activation_code | lib/plausible_web/router.ex:473 |  |  |
|  | plausible | POST | /activate |  |  | lib/plausible_web/controllers/auth_controller.ex::activate | lib/plausible_web/router.ex:474 |  |  |
|  | plausible | GET | /login |  |  | lib/plausible_web/controllers/auth_controller.ex::login_form | lib/plausible_web/router.ex:475 |  |  |
|  | plausible | POST | /login |  |  | lib/plausible_web/controllers/auth_controller.ex::login | lib/plausible_web/router.ex:476 |  |  |
|  | plausible | GET | /invitation-expired |  |  | lib/plausible_web/controllers/auth_controller.ex::invitation_expired | lib/plausible_web/router.ex:478 |  |  |
|  | plausible | GET | /password/request-reset |  |  | lib/plausible_web/controllers/auth_controller.ex::password_reset_request_form | lib/plausible_web/router.ex:480 |  |  |
|  | plausible | POST | /password/request-reset |  |  | lib/plausible_web/controllers/auth_controller.ex::password_reset_request | lib/plausible_web/router.ex:481 |  |  |
|  | plausible | GET | /2fa/setup/force-initiate |  |  | lib/plausible_web/controllers/auth_controller.ex::force_initiate_2fa_setup | lib/plausible_web/router.ex:482 |  |  |
|  | plausible | POST | /2fa/setup/initiate |  |  | lib/plausible_web/controllers/auth_controller.ex::initiate_2fa_setup | lib/plausible_web/router.ex:483 |  |  |
|  | plausible | GET | /2fa/setup/verify |  |  | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_setup_form | lib/plausible_web/router.ex:484 |  |  |
|  | plausible | POST | /2fa/setup/verify |  |  | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_setup | lib/plausible_web/router.ex:485 |  |  |
|  | plausible | POST | /2fa/disable |  |  | lib/plausible_web/controllers/auth_controller.ex::disable_2fa | lib/plausible_web/router.ex:486 |  |  |
|  | plausible | POST | /2fa/recovery_codes |  |  | lib/plausible_web/controllers/auth_controller.ex::generate_2fa_recovery_codes | lib/plausible_web/router.ex:487 |  |  |
|  | plausible | GET | /2fa/verify |  |  | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_form | lib/plausible_web/router.ex:488 |  |  |
|  | plausible | POST | /2fa/verify |  |  | lib/plausible_web/controllers/auth_controller.ex::verify_2fa | lib/plausible_web/router.ex:489 |  |  |
|  | plausible | GET | /2fa/use_recovery_code |  |  | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_recovery_code_form | lib/plausible_web/router.ex:490 |  |  |
|  | plausible | POST | /2fa/use_recovery_code |  |  | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_recovery_code | lib/plausible_web/router.ex:491 |  |  |
|  | plausible | GET | /password/reset |  |  | lib/plausible_web/controllers/auth_controller.ex::password_reset_form | lib/plausible_web/router.ex:492 |  |  |
|  | plausible | POST | /password/reset |  |  | lib/plausible_web/controllers/auth_controller.ex::password_reset | lib/plausible_web/router.ex:493 |  |  |
|  | plausible | GET | /avatar/:hash |  |  | lib/plausible_web/controllers/avatar_controller.ex::avatar | lib/plausible_web/router.ex:494 |  |  |
|  | plausible | POST | /error_report |  |  | lib/plausible_web/controllers/error_report_controller.ex::submit_error_report | lib/plausible_web/router.ex:495 |  |  |
|  | plausible | GET | /login/oauth/authorize |  |  | lib/plausible_web/controllers/oauth/authorize_controller.ex::authorize_form | lib/plausible_web/router.ex:505 | /authorize |  |
|  | plausible | POST | /login/oauth/authorize |  |  | lib/plausible_web/controllers/oauth/authorize_controller.ex::authorize | lib/plausible_web/router.ex:506 | /authorize |  |
|  | plausible | POST | /login/oauth/token |  |  | lib/plausible_web/controllers/oauth/token_controller.ex::token | lib/plausible_web/router.ex:511 | /token |  |
|  | plausible | POST | /mcp |  |  | lib/plausible_web/controllers/mcp/mcp_controller.ex::handle | lib/plausible_web/router.ex:517 |  |  |
|  | plausible | GET | /mcp |  |  | lib/plausible_web/controllers/mcp/mcp_controller.ex::not_supported | lib/plausible_web/router.ex:523 |  |  |
|  | plausible | DELETE | /mcp |  |  | lib/plausible_web/controllers/mcp/mcp_controller.ex::not_supported | lib/plausible_web/router.ex:524 |  |  |
|  | plausible | POST | /share/:slug/authenticate |  |  | lib/plausible_web/controllers/stats_controller.ex::authenticate_shared_link | lib/plausible_web/router.ex:530 |  |  |
|  | plausible | GET | /share/:domain/*path |  |  | lib/plausible_web/controllers/stats_controller.ex::shared_link | lib/plausible_web/router.ex:531 |  |  |
|  | plausible | GET | /settings |  |  | lib/plausible_web/controllers/settings_controller.ex::index | lib/plausible_web/router.ex:542 | get "/" |  |
|  | plausible | GET | /settings/preferences |  |  | lib/plausible_web/controllers/settings_controller.ex::preferences | lib/plausible_web/router.ex:543 | /preferences |  |
|  | plausible | POST | /settings/preferences/name |  |  | lib/plausible_web/controllers/settings_controller.ex::update_name | lib/plausible_web/router.ex:545 | /preferences/name |  |
|  | plausible | POST | /settings/preferences/theme |  |  | lib/plausible_web/controllers/settings_controller.ex::update_theme | lib/plausible_web/router.ex:546 | /preferences/theme |  |
|  | plausible | GET | /settings/security |  |  | lib/plausible_web/controllers/settings_controller.ex::security | lib/plausible_web/router.ex:548 | /security |  |
|  | plausible | DELETE | /settings/security/user-sessions/:id |  |  | lib/plausible_web/controllers/settings_controller.ex::delete_session | lib/plausible_web/router.ex:549 | /security/user-sessions/:id |  |
|  | plausible | POST | /settings/security/email/cancel |  |  | lib/plausible_web/controllers/settings_controller.ex::cancel_update_email | lib/plausible_web/router.ex:551 | /security/email/cancel |  |
|  | plausible | POST | /settings/security/email |  |  | lib/plausible_web/controllers/settings_controller.ex::update_email | lib/plausible_web/router.ex:552 | /security/email |  |
|  | plausible | POST | /settings/security/password |  |  | lib/plausible_web/controllers/settings_controller.ex::update_password | lib/plausible_web/router.ex:553 | /security/password |  |
|  | plausible | GET | /settings/guest-sites |  |  | lib/plausible_web/controllers/settings_controller.ex::guest_sites | lib/plausible_web/router.ex:555 | /guest-sites |  |
|  | plausible | DELETE | /settings/guest-sites/:site_id |  |  | lib/plausible_web/controllers/settings_controller.ex::leave_guest_site | lib/plausible_web/router.ex:556 | /guest-sites/:site_id |  |
| live | plausible | GET | /settings/billing/subscription |  |  | lib/plausible_web/live/subscription_settings.ex | lib/plausible_web/router.ex:560 | /billing/subscription |  |
|  | plausible | GET | /settings/billing/invoices |  |  | lib/plausible_web/controllers/settings_controller.ex::redirect_invoices | lib/plausible_web/router.ex:564 | /billing/invoices |  |
|  | plausible | GET | /settings/api-keys |  |  | lib/plausible_web/controllers/settings_controller.ex::api_keys | lib/plausible_web/router.ex:565 | /api-keys |  |
|  | plausible | GET | /settings/api-keys/new |  |  | lib/plausible_web/controllers/settings_controller.ex::new_api_key | lib/plausible_web/router.ex:567 | /api-keys/new |  |
|  | plausible | POST | /settings/api-keys |  |  | lib/plausible_web/controllers/settings_controller.ex::create_api_key | lib/plausible_web/router.ex:568 | /api-keys |  |
|  | plausible | DELETE | /settings/api-keys/:id |  |  | lib/plausible_web/controllers/settings_controller.ex::delete_api_key | lib/plausible_web/router.ex:569 | /api-keys/:id |  |
|  | plausible | GET | /settings/connected-apps |  |  | lib/plausible_web/controllers/settings_controller.ex::connected_apps | lib/plausible_web/router.ex:571 | /connected-apps |  |
|  | plausible | DELETE | /settings/connected-apps/:id |  |  | lib/plausible_web/controllers/settings_controller.ex::revoke_connected_app | lib/plausible_web/router.ex:572 | /connected-apps/:id |  |
|  | plausible | GET | /settings/danger-zone |  |  | lib/plausible_web/controllers/settings_controller.ex::danger_zone | lib/plausible_web/router.ex:574 | /danger-zone |  |
|  | plausible | GET | /settings/team/general |  |  | lib/plausible_web/controllers/settings_controller.ex::team_general | lib/plausible_web/router.ex:576 | /team/general |  |
|  | plausible | POST | /settings/team/general/name |  |  | lib/plausible_web/controllers/settings_controller.ex::update_team_name | lib/plausible_web/router.ex:577 | /team/general/name |  |
|  | plausible | POST | /settings/team/leave |  |  | lib/plausible_web/controllers/settings_controller.ex::leave_team | lib/plausible_web/router.ex:578 | /team/leave |  |
|  | plausible | POST | /settings/team/force_2fa/enable |  |  | lib/plausible_web/controllers/settings_controller.ex::enable_team_force_2fa | lib/plausible_web/router.ex:579 | /team/force_2fa/enable |  |
|  | plausible | POST | /settings/team/force_2fa/disable |  |  | lib/plausible_web/controllers/settings_controller.ex::disable_team_force_2fa | lib/plausible_web/router.ex:580 | /team/force_2fa/disable |  |
|  | plausible | GET | /settings/sso/info |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::cta | lib/plausible_web/router.ex:583 | /sso/info | ee |
|  | plausible | GET | /settings/sso/general |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::sso_settings | lib/plausible_web/router.ex:584 | /sso/general | ee |
|  | plausible | GET | /settings/sso/sessions |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::team_sessions | lib/plausible_web/router.ex:585 | /sso/sessions | ee |
|  | plausible | DELETE | /settings/sso/sessions/:session_id |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::delete_session | lib/plausible_web/router.ex:586 | /sso/sessions/:session_id | ee |
|  | plausible | POST | /settings/team/invitations/:invitation_id/accept |  |  | lib/plausible_web/controllers/invitation_controller.ex::accept_invitation | lib/plausible_web/router.ex:589 | /team/invitations/:invitation_id/accept |  |
|  | plausible | POST | /settings/team/invitations/:invitation_id/reject |  |  | lib/plausible_web/controllers/invitation_controller.ex::reject_invitation | lib/plausible_web/router.ex:590 | /team/invitations/:invitation_id/reject |  |
|  | plausible | DELETE | /settings/team/invitations/:invitation_id |  |  | lib/plausible_web/controllers/invitation_controller.ex::remove_team_invitation | lib/plausible_web/router.ex:591 | /team/invitations/:invitation_id |  |
|  | plausible | GET | /settings/team/delete |  |  | lib/plausible_web/controllers/settings_controller.ex::team_danger_zone | lib/plausible_web/router.ex:592 | /team/delete |  |
|  | plausible | DELETE | /settings/team/delete |  |  | lib/plausible_web/controllers/settings_controller.ex::delete_team | lib/plausible_web/router.ex:593 | /team/delete |  |
|  | plausible | GET | /sso/notice |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::provision_notice | lib/plausible_web/router.ex:600 |  | ee |
|  | plausible | GET | /sso/issue |  |  | extra/lib/plausible_web/controllers/sso_controller.ex::provision_issue | lib/plausible_web/router.ex:601 |  | ee |
|  | plausible | GET | /logout |  |  | lib/plausible_web/controllers/auth_controller.ex::logout | lib/plausible_web/router.ex:602 |  | ee |
|  | plausible | GET | /helpscout/callback |  |  | extra/lib/plausible_web/controllers/help_scout_controller.ex::callback | lib/plausible_web/router.ex:608 |  | ee |
|  | plausible | GET | /helpscout/show |  |  | extra/lib/plausible_web/controllers/help_scout_controller.ex::show | lib/plausible_web/router.ex:609 |  | ee |
|  | plausible | GET | /helpscout/search |  |  | extra/lib/plausible_web/controllers/help_scout_controller.ex::search | lib/plausible_web/router.ex:610 |  | ee |
|  | plausible | GET | /logout |  |  | lib/plausible_web/controllers/auth_controller.ex::logout | lib/plausible_web/router.ex:618 |  | ce |
|  | plausible | DELETE | /me |  |  | lib/plausible_web/controllers/auth_controller.ex::delete_me | lib/plausible_web/router.ex:621 |  |  |
|  | plausible | GET | /auth/google/callback |  |  | lib/plausible_web/controllers/auth_controller.ex::google_auth_callback | lib/plausible_web/router.ex:623 |  |  |
|  | plausible | GET | / |  |  | lib/plausible_web/controllers/page_controller.ex::index | lib/plausible_web/router.ex:625 |  |  |
|  | plausible | GET | /billing/change-plan/preview/:plan_id |  |  | lib/plausible_web/controllers/billing_controller.ex::change_plan_preview | lib/plausible_web/router.ex:627 |  |  |
|  | plausible | POST | /billing/change-plan/:new_plan_id |  |  | lib/plausible_web/controllers/billing_controller.ex::change_plan | lib/plausible_web/router.ex:628 |  |  |
|  | plausible | GET | /billing/choose-plan |  |  | lib/plausible_web/controllers/billing_controller.ex::choose_plan | lib/plausible_web/router.ex:629 |  |  |
|  | plausible | GET | /billing/upgrade-to-enterprise-plan |  |  | lib/plausible_web/controllers/billing_controller.ex::upgrade_to_enterprise_plan | lib/plausible_web/router.ex:630 |  |  |
|  | plausible | GET | /billing/upgrade-success |  |  | lib/plausible_web/controllers/billing_controller.ex::upgrade_success | lib/plausible_web/router.ex:631 |  |  |
|  | plausible | GET | /billing/subscription/ping |  |  | lib/plausible_web/controllers/billing_controller.ex::ping_subscription | lib/plausible_web/router.ex:632 |  |  |
| live | plausible | GET | /sites |  |  | lib/plausible_web/live/sites.ex | lib/plausible_web/router.ex:637 |  |  |
| live | plausible | GET | /team/setup |  |  | lib/plausible_web/live/team_setup.ex | lib/plausible_web/router.ex:640 |  |  |
|  | plausible | GET | /sites/new |  |  | lib/plausible_web/controllers/site_controller.ex::new | lib/plausible_web/router.ex:646 |  |  |
|  | plausible | POST | /sites |  |  | lib/plausible_web/controllers/site_controller.ex::create_site | lib/plausible_web/router.ex:647 |  |  |
|  | plausible | POST | /sites/:domain/make-public |  |  | lib/plausible_web/controllers/site_controller.ex::make_public | lib/plausible_web/router.ex:648 |  |  |
|  | plausible | POST | /sites/:domain/make-private |  |  | lib/plausible_web/controllers/site_controller.ex::make_private | lib/plausible_web/router.ex:649 |  |  |
|  | plausible | GET | /sites/:domain/memberships/invite |  |  | lib/plausible_web/controllers/site/membership_controller.ex::invite_member_form | lib/plausible_web/router.ex:651 |  |  |
|  | plausible | POST | /sites/:domain/memberships/invite |  |  | lib/plausible_web/controllers/site/membership_controller.ex::invite_member | lib/plausible_web/router.ex:652 |  |  |
|  | plausible | POST | /sites/invitations/:invitation_id/accept |  |  | lib/plausible_web/controllers/invitation_controller.ex::accept_invitation | lib/plausible_web/router.ex:654 |  |  |
|  | plausible | POST | /sites/invitations/:invitation_id/reject |  |  | lib/plausible_web/controllers/invitation_controller.ex::reject_invitation | lib/plausible_web/router.ex:656 |  |  |
|  | plausible | DELETE | /sites/:domain/invitations/:invitation_id |  |  | lib/plausible_web/controllers/invitation_controller.ex::remove_invitation | lib/plausible_web/router.ex:658 |  |  |
|  | plausible | PUT | /sites/:domain/memberships/u/:id/role/:new_role |  |  | lib/plausible_web/controllers/site/membership_controller.ex::update_role_by_user | lib/plausible_web/router.ex:660 |  |  |
|  | plausible | DELETE | /sites/:domain/memberships/u/:id |  |  | lib/plausible_web/controllers/site/membership_controller.ex::remove_member_by_user | lib/plausible_web/router.ex:664 |  |  |
| live | plausible | GET | /:domain/installation |  |  | lib/plausible_web/live/installation.ex | lib/plausible_web/router.ex:674 |  |  |
| live | plausible | GET | /:domain/change-domain |  |  | lib/plausible_web/live/change_domain.ex | lib/plausible_web/router.ex:684 |  |  |
| live | plausible | GET | /:domain/change-domain/success |  |  | lib/plausible_web/live/change_domain.ex | lib/plausible_web/router.ex:685 |  |  |
|  | plausible | GET | /:domain/settings/people |  |  | lib/plausible_web/controllers/site_controller.ex::settings_people | lib/plausible_web/router.ex:689 |  |  |
|  | plausible | GET | /:domain/settings/visibility |  |  | lib/plausible_web/controllers/site_controller.ex::settings_visibility | lib/plausible_web/router.ex:690 |  |  |
|  | plausible | GET | /:domain/settings/funnels |  |  | lib/plausible_web/controllers/site_controller.ex::settings_funnels | lib/plausible_web/router.ex:693 |  | ee |
|  | plausible | GET | /:domain/settings/danger-zone |  |  | lib/plausible_web/controllers/site_controller.ex::settings_danger_zone | lib/plausible_web/router.ex:696 |  |  |
|  | plausible | GET | /:domain/settings/integrations |  |  | lib/plausible_web/controllers/site_controller.ex::settings_integrations | lib/plausible_web/router.ex:697 |  |  |
|  | plausible | GET | /:domain/settings/shields/:shield |  |  | lib/plausible_web/controllers/site_controller.ex::settings_shields | lib/plausible_web/router.ex:698 |  |  |
|  | plausible | GET | /:domain/settings/imports-exports |  |  | lib/plausible_web/controllers/site_controller.ex::settings_imports_exports | lib/plausible_web/router.ex:699 |  |  |
|  | plausible | PUT | /:domain/settings/google |  |  | lib/plausible_web/controllers/site_controller.ex::update_google_auth | lib/plausible_web/router.ex:701 |  |  |
|  | plausible | DELETE | /:domain/settings/google-search |  |  | lib/plausible_web/controllers/site_controller.ex::delete_google_auth | lib/plausible_web/router.ex:702 |  |  |
|  | plausible | DELETE | /:domain/settings/google-import |  |  | lib/plausible_web/controllers/site_controller.ex::delete_google_auth | lib/plausible_web/router.ex:703 |  |  |
|  | plausible | DELETE | /:domain |  |  | lib/plausible_web/controllers/site_controller.ex::delete_site | lib/plausible_web/router.ex:704 |  |  |
|  | plausible | DELETE | /:domain/stats |  |  | lib/plausible_web/controllers/site_controller.ex::reset_stats | lib/plausible_web/router.ex:705 |  |  |
|  | plausible | GET | /:domain/import/google-analytics/property |  |  | lib/plausible_web/controllers/google_analytics_controller.ex::property_form | lib/plausible_web/router.ex:707 |  |  |
|  | plausible | POST | /:domain/import/google-analytics/property |  |  | lib/plausible_web/controllers/google_analytics_controller.ex::property | lib/plausible_web/router.ex:711 |  |  |
|  | plausible | GET | /:domain/import/google-analytics/confirm |  |  | lib/plausible_web/controllers/google_analytics_controller.ex::confirm | lib/plausible_web/router.ex:715 |  |  |
|  | plausible | POST | /:domain/settings/google-import |  |  | lib/plausible_web/controllers/google_analytics_controller.ex::import | lib/plausible_web/router.ex:716 |  |  |
|  | plausible | DELETE | /:domain/settings/forget-imported |  |  | lib/plausible_web/controllers/site_controller.ex::forget_imported | lib/plausible_web/router.ex:718 |  |  |
|  | plausible | DELETE | /:domain/settings/forget-import/:import_id |  |  | lib/plausible_web/controllers/site_controller.ex::forget_import | lib/plausible_web/router.ex:719 |  |  |
|  | plausible | GET | /:domain/download/export |  |  | lib/plausible_web/controllers/site_controller.ex::download_export | lib/plausible_web/router.ex:721 |  |  |
|  | plausible | GET | /:domain/settings/import |  |  | lib/plausible_web/controllers/site_controller.ex::csv_import | lib/plausible_web/router.ex:722 |  |  |
|  | plausible | GET | /debug/clickhouse |  |  | lib/plausible_web/controllers/debug_controller.ex::clickhouse | lib/plausible_web/router.ex:724 |  |  |
|  | plausible | POST | /sites/:domain/weekly-report/enable |  |  | lib/plausible_web/controllers/site_controller.ex::enable_weekly_report | lib/plausible_web/router.ex:727 |  |  |
|  | plausible | POST | /sites/:domain/weekly-report/disable |  |  | lib/plausible_web/controllers/site_controller.ex::disable_weekly_report | lib/plausible_web/router.ex:728 |  |  |
|  | plausible | POST | /sites/:domain/weekly-report/recipients |  |  | lib/plausible_web/controllers/site_controller.ex::add_weekly_report_recipient | lib/plausible_web/router.ex:729 |  |  |
|  | plausible | DELETE | /sites/:domain/weekly-report/recipients/:recipient |  |  | lib/plausible_web/controllers/site_controller.ex::remove_weekly_report_recipient | lib/plausible_web/router.ex:731 |  |  |
|  | plausible | POST | /sites/:domain/monthly-report/enable |  |  | lib/plausible_web/controllers/site_controller.ex::enable_monthly_report | lib/plausible_web/router.ex:735 |  |  |
|  | plausible | POST | /sites/:domain/monthly-report/disable |  |  | lib/plausible_web/controllers/site_controller.ex::disable_monthly_report | lib/plausible_web/router.ex:736 |  |  |
|  | plausible | POST | /sites/:domain/monthly-report/recipients |  |  | lib/plausible_web/controllers/site_controller.ex::add_monthly_report_recipient | lib/plausible_web/router.ex:738 |  |  |
|  | plausible | DELETE | /sites/:domain/monthly-report/recipients/:recipient |  |  | lib/plausible_web/controllers/site_controller.ex::remove_monthly_report_recipient | lib/plausible_web/router.ex:742 |  |  |
|  | plausible | POST | /sites/:domain/traffic-change-notification/:type/enable |  |  | lib/plausible_web/controllers/site_controller.ex::enable_traffic_change_notification | lib/plausible_web/router.ex:746 |  |  |
|  | plausible | POST | /sites/:domain/traffic-change-notification/:type/disable |  |  | lib/plausible_web/controllers/site_controller.ex::disable_traffic_change_notification | lib/plausible_web/router.ex:750 |  |  |
|  | plausible | PUT | /sites/:domain/traffic-change-notification/:type |  |  | lib/plausible_web/controllers/site_controller.ex::update_traffic_change_notification | lib/plausible_web/router.ex:754 |  |  |
|  | plausible | POST | /sites/:domain/traffic-change-notification/:type/recipients |  |  | lib/plausible_web/controllers/site_controller.ex::add_traffic_change_notification_recipient | lib/plausible_web/router.ex:758 |  |  |
|  | plausible | DELETE | /sites/:domain/traffic-change-notification/:type/recipients/:recipient |  |  | lib/plausible_web/controllers/site_controller.ex::remove_traffic_change_notification_recipient | lib/plausible_web/router.ex:762 |  |  |
|  | plausible | GET | /sites/:domain/weekly-report/unsubscribe |  |  | lib/plausible_web/controllers/unsubscribe_controller.ex::weekly_report | lib/plausible_web/router.ex:766 |  |  |
|  | plausible | GET | /sites/:domain/monthly-report/unsubscribe |  |  | lib/plausible_web/controllers/unsubscribe_controller.ex::monthly_report | lib/plausible_web/router.ex:767 |  |  |
|  | plausible | GET | /:domain/settings |  |  | lib/plausible_web/controllers/site_controller.ex::settings | lib/plausible_web/router.ex:769 |  |  |
|  | plausible | GET | /:domain/settings/general |  |  | lib/plausible_web/controllers/site_controller.ex::settings_general | lib/plausible_web/router.ex:770 |  |  |
|  | plausible | GET | /:domain/settings/goals |  |  | lib/plausible_web/controllers/site_controller.ex::settings_goals | lib/plausible_web/router.ex:771 |  |  |
|  | plausible | GET | /:domain/settings/properties |  |  | lib/plausible_web/controllers/site_controller.ex::settings_props | lib/plausible_web/router.ex:772 |  |  |
|  | plausible | GET | /:domain/settings/email-reports |  |  | lib/plausible_web/controllers/site_controller.ex::settings_email_reports | lib/plausible_web/router.ex:773 |  |  |
|  | plausible | PUT | /:domain/settings |  |  | lib/plausible_web/controllers/site_controller.ex::update_settings | lib/plausible_web/router.ex:775 |  |  |
|  | plausible | GET | /:domain |  |  | lib/plausible_web/controllers/stats_controller.ex::stats | lib/plausible_web/router.ex:777 |  |  |
|  | plausible | GET | /:domain/*path |  |  | lib/plausible_web/controllers/stats_controller.ex::stats | lib/plausible_web/router.ex:778 |  |  |
| plug | plausible | GET | /js/pa-:id.js |  |  | lib/plausible_web/plugs/tracker_plug.ex::call | lib/plausible_web/plugs/tracker_plug.ex:43 | /js/pa- |  |
| plug | plausible | GET | /js/p.js |  |  | lib/plausible_web/plugs/tracker_plug.ex::call | lib/plausible_web/plugs/tracker_plug.ex:51 |  |  |
| plug | plausible | GET | /js/:filename |  |  | lib/plausible_web/plugs/tracker_plug.ex::call | lib/plausible_web/plugs/tracker_plug.ex:54 | "/js/" <> requested_filename |  |
| plug | plausible | GET | /favicon/placeholders/:name |  |  | lib/plausible_web/plugs/favicon.ex::call | lib/plausible_web/plugs/favicon.ex:132 | /favicon/placeholders/ |  |
| plug | plausible | GET | /favicon/sources/:domain |  |  | lib/plausible_web/plugs/favicon.ex::call | lib/plausible_web/plugs/favicon.ex:135 | /favicon/sources/ |  |
| socket | plausible | GET | /live | Phoenix.LiveView.Socket |  | lib/plausible_web/endpoint.ex | lib/plausible_web/endpoint.ex:22 |  |  |
| plug | plausible | GET | /metrics |  |  | lib/plausible/prom_ex.ex | lib/plausible_web/endpoint.ex:72 | PromEx.Plug |  |
|  | tracker | GET | /tracker/js/*name |  |  | tracker/test/support/server.js | tracker/test/support/server.js:20 |  |  |
|  | tracker | GET | /img/slow-image |  |  | tracker/test/support/server.js | tracker/test/support/server.js:40 |  |  |

### page

| kind | module | template | rendered_by | at | route | title | includes |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | plausible | lib/plausible_web/templates/stats/stats.html.heex | lib/plausible_web/controllers/stats_controller.ex::stats | lib/plausible_web/controllers/stats_controller.ex:108 | /:domain |  |  |
|  | plausible | lib/plausible_web/templates/stats/site_locked.html.heex | lib/plausible_web/controllers/stats_controller.ex::stats | lib/plausible_web/controllers/stats_controller.ex:86 | /:domain |  |  |
|  | plausible | lib/plausible_web/templates/stats/shared_link_password.html.heex | lib/plausible_web/controllers/stats_controller.ex::render_password_protected_shared_link | lib/plausible_web/controllers/stats_controller.ex:237 | /share/:domain/*path |  |  |
|  | plausible | lib/plausible_web/templates/auth/login_form.html.heex | lib/plausible_web/controllers/auth_controller.ex::render_login_form | lib/plausible_web/controllers/auth_controller.ex:272 | /login | Sign in to your account |  |
|  | plausible | lib/plausible_web/templates/auth/activate.html.heex | lib/plausible_web/controllers/auth_controller.ex::render_activate_form | lib/plausible_web/controllers/auth_controller.ex:88 | /activate | Activate your account |  |
|  | plausible | lib/plausible_web/templates/auth/password_reset_request_form.html.heex | lib/plausible_web/controllers/auth_controller.ex::password_reset_request_form | lib/plausible_web/controllers/auth_controller.ex:172 | /password/request-reset |  |  |
|  | plausible | lib/plausible_web/templates/auth/password_reset_request_success.html.heex | lib/plausible_web/controllers/auth_controller.ex::password_reset_request | lib/plausible_web/controllers/auth_controller.ex:195 | /password/request-reset |  |  |
|  | plausible | lib/plausible_web/templates/auth/password_reset_form.html.heex | lib/plausible_web/controllers/auth_controller.ex::password_reset_form | lib/plausible_web/controllers/auth_controller.ex:217 | /password/reset |  | lib/plausible_web/live/reset_password_form.ex |
|  | plausible | lib/plausible_web/templates/auth/password_reset_error.html.heex | lib/plausible_web/controllers/auth_controller.ex::password_reset_form | lib/plausible_web/controllers/auth_controller.ex:226 | /password/reset |  |  |
|  | plausible | lib/plausible_web/templates/auth/invitation_expired.html.heex | lib/plausible_web/controllers/auth_controller.ex::invitation_expired | lib/plausible_web/controllers/auth_controller.ex:356 | /invitation-expired | Invitation no longer valid |  |
|  | plausible | lib/plausible_web/templates/auth/force_initiate_2fa_setup.html.heex | lib/plausible_web/controllers/auth_controller.ex::force_initiate_2fa_setup | lib/plausible_web/controllers/auth_controller.ex:394 | /2fa/setup/force-initiate |  |  |
|  | plausible | lib/plausible_web/templates/auth/initiate_2fa_setup.html.heex | lib/plausible_web/controllers/auth_controller.ex::initiate_2fa_setup | lib/plausible_web/controllers/auth_controller.ex:400 | /2fa/setup/initiate |  |  |
|  | plausible | lib/plausible_web/templates/auth/verify_2fa_setup.html.heex | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_setup_form | lib/plausible_web/controllers/auth_controller.ex:416 | /2fa/setup/verify |  |  |
|  | plausible | lib/plausible_web/templates/auth/generate_2fa_recovery_codes.html.heex | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_setup | lib/plausible_web/controllers/auth_controller.ex:430 | /2fa/setup/verify |  |  |
|  | plausible | lib/plausible_web/templates/auth/verify_2fa.html.heex | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_form | lib/plausible_web/controllers/auth_controller.ex:489 | /2fa/verify |  |  |
|  | plausible | lib/plausible_web/templates/auth/verify_2fa_recovery_code.html.heex | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_recovery_code_form | lib/plausible_web/controllers/auth_controller.ex:521 | /2fa/use_recovery_code |  |  |
|  | plausible | lib/plausible_web/templates/auth/oauth_authorize.html.heex | lib/plausible_web/controllers/oauth/authorize_controller.ex::render_consent_form | lib/plausible_web/controllers/oauth/authorize_controller.ex:139 | /login/oauth/authorize |  |  |
|  | plausible | lib/plausible_web/templates/auth/oauth_error.html.heex | lib/plausible_web/controllers/oauth/authorize_controller.ex::render_error_page | lib/plausible_web/controllers/oauth/authorize_controller.ex:152 | /login/oauth/authorize |  |  |
|  | plausible | lib/plausible_web/live/register_form.ex | lib/plausible_web/live/register_form.ex::render | lib/plausible_web/router.ex:453 | /register |  |  |
|  | plausible | lib/plausible_web/live/sites.ex | lib/plausible_web/live/sites.ex::render | lib/plausible_web/router.ex:637 | /sites |  |  |
|  | plausible | lib/plausible_web/live/team_setup.ex | lib/plausible_web/live/team_setup.ex::render | lib/plausible_web/router.ex:640 | /team/setup |  |  |
|  | plausible | lib/plausible_web/live/installation.ex | lib/plausible_web/live/installation.ex::render | lib/plausible_web/router.ex:674 | /:domain/installation |  |  |
|  | plausible | lib/plausible_web/live/change_domain.ex | lib/plausible_web/live/change_domain.ex::render | lib/plausible_web/router.ex:684 | /:domain/change-domain |  |  |
|  | plausible | lib/plausible_web/live/subscription_settings.ex | lib/plausible_web/live/subscription_settings.ex::render | lib/plausible_web/router.ex:560 | /settings/billing/subscription |  |  |
|  | plausible | lib/plausible_web/templates/site/onboarding_new_site.html.heex | lib/plausible_web/controllers/site_controller.ex::new | lib/plausible_web/router.ex:646 | /sites/new |  |  |
|  | plausible | lib/plausible_web/templates/site/provisioning_new_site.html.heex | lib/plausible_web/controllers/site_controller.ex::new | lib/plausible_web/router.ex:646 | /sites/new |  |  |
|  | plausible | lib/plausible_web/templates/site/settings_general.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_general | lib/plausible_web/router.ex:770 | /:domain/settings/general |  | lib/plausible_web/live/tracking_settings.ex |
|  | plausible | lib/plausible_web/templates/site/settings_people.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_people | lib/plausible_web/router.ex:689 | /:domain/settings/people |  |  |
|  | plausible | lib/plausible_web/templates/site/membership/invite_member_form.html.heex | lib/plausible_web/controllers/site/membership_controller.ex::invite_member_form | lib/plausible_web/router.ex:651 | /sites/:domain/memberships/invite |  |  |
|  | plausible | lib/plausible_web/templates/site/settings_visibility.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_visibility | lib/plausible_web/router.ex:690 | /:domain/settings/visibility |  | lib/plausible_web/live/shared_link_settings.ex |
|  | plausible | lib/plausible_web/templates/site/settings_goals.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_goals | lib/plausible_web/router.ex:771 | /:domain/settings/goals |  | lib/plausible_web/live/goal_settings.ex |
|  | plausible | lib/plausible_web/templates/site/settings_funnels.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_funnels | lib/plausible_web/router.ex:693 | /:domain/settings/funnels |  | extra/lib/plausible_web/live/funnel_settings.ex |
|  | plausible | lib/plausible_web/templates/site/settings_props.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_props | lib/plausible_web/router.ex:772 | /:domain/settings/properties |  | lib/plausible_web/live/props_settings.ex |
|  | plausible | lib/plausible_web/templates/site/settings_integrations.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_integrations | lib/plausible_web/router.ex:697 | /:domain/settings/integrations |  | lib/plausible_web/live/plugins/api/settings.ex, lib/plausible_web/live/plain_combo.ex |
|  | plausible | lib/plausible_web/templates/site/settings_imports_exports.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_imports_exports | lib/plausible_web/router.ex:699 | /:domain/settings/imports-exports |  | lib/plausible_web/live/imports_exports_settings.ex, lib/plausible_web/live/csv_export.ex |
|  | plausible | lib/plausible_web/templates/site/csv_import.html.heex | lib/plausible_web/controllers/site_controller.ex::csv_import | lib/plausible_web/router.ex:722 | /:domain/settings/import |  | lib/plausible_web/live/csv_import.ex |
|  | plausible | lib/plausible_web/templates/site/settings_shields.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_shields | lib/plausible_web/router.ex:698 | /:domain/settings/shields/:shield |  | lib/plausible_web/live/shields/ip_addresses.ex, lib/plausible_web/live/shields/countries.ex, lib/plausible_web/live/shields/pages.ex, lib/plausible_web/live/shields/hostnames.ex |
|  | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_email_reports | lib/plausible_web/router.ex:773 | /:domain/settings/email-reports |  |  |
|  | plausible | lib/plausible_web/templates/site/settings_danger_zone.html.heex | lib/plausible_web/controllers/site_controller.ex::settings_danger_zone | lib/plausible_web/router.ex:696 | /:domain/settings/danger-zone |  | lib/plausible_web/live/site_transfer_settings.ex |
|  | plausible | lib/plausible_web/templates/google_analytics/property_form.html.heex | lib/plausible_web/controllers/google_analytics_controller.ex::property_form | lib/plausible_web/router.ex:707 | /:domain/import/google-analytics/property |  |  |
|  | plausible | lib/plausible_web/templates/google_analytics/confirm.html.heex | lib/plausible_web/controllers/google_analytics_controller.ex::confirm | lib/plausible_web/router.ex:715 | /:domain/import/google-analytics/confirm |  |  |
|  | plausible | lib/plausible_web/templates/settings/preferences.html.heex | lib/plausible_web/controllers/settings_controller.ex::preferences | lib/plausible_web/router.ex:543 | /settings/preferences |  |  |
|  | plausible | lib/plausible_web/templates/settings/security.html.heex | lib/plausible_web/controllers/settings_controller.ex::security | lib/plausible_web/router.ex:548 | /settings/security |  | lib/plausible_web/live/two_factor_settings.ex |
|  | plausible | lib/plausible_web/templates/settings/guest_sites.html.heex | lib/plausible_web/controllers/settings_controller.ex::guest_sites | lib/plausible_web/router.ex:555 | /settings/guest-sites |  |  |
|  | plausible | lib/plausible_web/templates/settings/api_keys.html.heex | lib/plausible_web/controllers/settings_controller.ex::api_keys | lib/plausible_web/router.ex:565 | /settings/api-keys |  |  |
|  | plausible | lib/plausible_web/templates/settings/new_api_key.html.heex | lib/plausible_web/controllers/settings_controller.ex::new_api_key | lib/plausible_web/router.ex:567 | /settings/api-keys/new |  |  |
|  | plausible | lib/plausible_web/templates/settings/connected_apps.html.heex | lib/plausible_web/controllers/settings_controller.ex::connected_apps | lib/plausible_web/controllers/settings_controller.ex:237 | /settings/connected-apps |  |  |
|  | plausible | lib/plausible_web/templates/settings/danger_zone.html.heex | lib/plausible_web/controllers/settings_controller.ex::danger_zone | lib/plausible_web/router.ex:574 | /settings/danger-zone |  |  |
|  | plausible | lib/plausible_web/templates/settings/team_general.html.heex | lib/plausible_web/controllers/settings_controller.ex::team_general | lib/plausible_web/router.ex:576 | /settings/team/general |  | lib/plausible_web/live/team_management.ex, lib/plausible_web/live/team_force_2fa_settings.ex |
|  | plausible | lib/plausible_web/templates/settings/team_danger_zone.html.heex | lib/plausible_web/controllers/settings_controller.ex::team_danger_zone | lib/plausible_web/router.ex:592 | /settings/team/delete |  |  |
|  | plausible | lib/plausible_web/templates/billing/choose_plan.html.heex | lib/plausible_web/controllers/billing_controller.ex::choose_plan | lib/plausible_web/controllers/billing_controller.ex:27 | /billing/choose-plan |  | lib/plausible_web/live/choose_plan.ex |
|  | plausible | lib/plausible_web/templates/billing/change_plan_preview.html.heex | lib/plausible_web/controllers/billing_controller.ex::change_plan_preview | lib/plausible_web/controllers/billing_controller.ex:82 | /billing/change-plan/preview/:plan_id |  |  |
|  | plausible | lib/plausible_web/templates/billing/change_enterprise_plan_contact_us.html.eex | lib/plausible_web/controllers/billing_controller.ex::upgrade_to_enterprise_plan | lib/plausible_web/controllers/billing_controller.ex:56 | /billing/upgrade-to-enterprise-plan |  |  |
|  | plausible | lib/plausible_web/templates/billing/upgrade_to_enterprise_plan.html.heex | lib/plausible_web/controllers/billing_controller.ex::upgrade_to_enterprise_plan | lib/plausible_web/controllers/billing_controller.ex:61 | /billing/upgrade-to-enterprise-plan |  |  |
|  | plausible | lib/plausible_web/templates/billing/upgrade_success.html.heex | lib/plausible_web/controllers/billing_controller.ex::upgrade_success | lib/plausible_web/controllers/billing_controller.ex:72 | /billing/upgrade-success |  |  |
|  | plausible | lib/plausible_web/templates/unsubscribe/success.html.heex | lib/plausible_web/controllers/unsubscribe_controller.ex::weekly_report | lib/plausible_web/router.ex:766 | /sites/:domain/weekly-report/unsubscribe |  |  |
|  | plausible | lib/plausible_web/templates/debug/clickhouse.html.heex | lib/plausible_web/controllers/debug_controller.ex::clickhouse | lib/plausible_web/router.ex:724 | /debug/clickhouse |  |  |
|  | plausible | lib/plausible_web/templates/error/server_error_report_thanks.html.heex | lib/plausible_web/controllers/error_report_controller.ex::submit_error_report | lib/plausible_web/controllers/error_report_controller.ex:26 | /error_report |  |  |
|  | plausible | extra/lib/plausible_web/templates/sso/login_form.html.heex | extra/lib/plausible_web/controllers/sso_controller.ex::login_form | lib/plausible_web/router.ex:221 | /sso/login |  |  |
|  | plausible | extra/lib/plausible_web/templates/sso/saml_signin.html.heex | extra/lib/plausible_web/sso/fake_saml_adapter.ex::signin | lib/plausible_web/router.ex:231 | /sso/saml/signin/:integration_id |  |  |
|  | plausible | extra/lib/plausible_web/templates/sso/provision_notice.html.heex | extra/lib/plausible_web/controllers/sso_controller.ex::provision_notice | lib/plausible_web/router.ex:600 | /sso/notice |  |  |
|  | plausible | extra/lib/plausible_web/templates/sso/provision_issue.html.heex | extra/lib/plausible_web/controllers/sso_controller.ex::provision_issue | lib/plausible_web/router.ex:601 | /sso/issue |  |  |
|  | plausible | extra/lib/plausible_web/templates/sso/cta.html.heex | extra/lib/plausible_web/controllers/sso_controller.ex::cta | lib/plausible_web/router.ex:583 | /settings/sso/info |  |  |
|  | plausible | extra/lib/plausible_web/templates/sso/sso_settings.html.heex | extra/lib/plausible_web/controllers/sso_controller.ex::sso_settings | lib/plausible_web/router.ex:584 | /settings/sso/general |  | extra/lib/plausible_web/live/sso_management.ex |
|  | plausible | extra/lib/plausible_web/templates/sso/team_sessions.html.heex | extra/lib/plausible_web/controllers/sso_controller.ex::team_sessions | lib/plausible_web/router.ex:585 | /settings/sso/sessions |  |  |
|  | plausible | extra/lib/plausible_web/live/customer_support.ex | extra/lib/plausible_web/live/customer_support.ex::render | lib/plausible_web/router.ex:128 | /cs |  |  |
|  | plausible | extra/lib/plausible_web/live/customer_support/team.ex | extra/lib/plausible_web/live/customer_support/team.ex::render | lib/plausible_web/router.ex:136 | /cs/teams/team/:id |  |  |
|  | plausible | extra/lib/plausible_web/live/customer_support/user.ex | extra/lib/plausible_web/live/customer_support/user.ex::render | lib/plausible_web/router.ex:137 | /cs/users/user/:id |  |  |
|  | plausible | extra/lib/plausible_web/live/customer_support/site.ex | extra/lib/plausible_web/live/customer_support/site.ex::render | lib/plausible_web/router.ex:138 | /cs/sites/site/:id |  |  |
|  | plausible | extra/lib/plausible_web/live/customer_support/trial_prospects.ex | extra/lib/plausible_web/live/customer_support/trial_prospects.ex::render | lib/plausible_web/router.ex:130 | /cs/trial-prospects |  |  |
|  | plausible | extra/lib/plausible_web/live/customer_support/email_suppressions.ex | extra/lib/plausible_web/live/customer_support/email_suppressions.ex::render | lib/plausible_web/router.ex:133 | /cs/email-suppressions |  |  |
| client route | assets | assets/js/dashboard/index.tsx | assets/js/dashboard/router.tsx::rootRoute | assets/js/dashboard/router.tsx:58 | / |  |  |
| client route | assets | assets/js/dashboard/stats/sources/details.tsx | assets/js/dashboard/router.tsx::sourcesRoute | assets/js/dashboard/router.tsx:63 | BREAKDOWN_REPORTS.sources.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/sources/details.tsx | assets/js/dashboard/router.tsx::channelsRoute | assets/js/dashboard/router.tsx:68 | BREAKDOWN_REPORTS.channels.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/sources/details.tsx | assets/js/dashboard/router.tsx::utmMediumsRoute | assets/js/dashboard/router.tsx:73 | BREAKDOWN_REPORTS.utmMediums.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/sources/details.tsx | assets/js/dashboard/router.tsx::utmSourcesRoute | assets/js/dashboard/router.tsx:78 | BREAKDOWN_REPORTS.utmSources.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/sources/details.tsx | assets/js/dashboard/router.tsx::utmCampaignsRoute | assets/js/dashboard/router.tsx:83 | BREAKDOWN_REPORTS.utmCampaigns.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/sources/details.tsx | assets/js/dashboard/router.tsx::utmContentsRoute | assets/js/dashboard/router.tsx:88 | BREAKDOWN_REPORTS.utmContents.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/sources/details.tsx | assets/js/dashboard/router.tsx::utmTermsRoute | assets/js/dashboard/router.tsx:93 | BREAKDOWN_REPORTS.utmTerms.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/modals/google-keywords.tsx | assets/js/dashboard/router.tsx::referrersGoogleRoute | assets/js/dashboard/router.tsx:98 | GOOGLE_SEARCH_TERMS_DETAILS_PATH |  |  |
| client route | assets | assets/js/dashboard/stats/pages/details.tsx | assets/js/dashboard/router.tsx::topPagesRoute | assets/js/dashboard/router.tsx:103 | BREAKDOWN_REPORTS.pages.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/pages/details.tsx | assets/js/dashboard/router.tsx::topPagesWithHostnameRoute | assets/js/dashboard/router.tsx:108 | BREAKDOWN_REPORTS.pagesWithHostname.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/pages/details.tsx | assets/js/dashboard/router.tsx::entryPagesRoute | assets/js/dashboard/router.tsx:115 | BREAKDOWN_REPORTS.entryPages.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/pages/details.tsx | assets/js/dashboard/router.tsx::entryPagesWithHostnameRoute | assets/js/dashboard/router.tsx:120 | BREAKDOWN_REPORTS.entryPagesWithHostname.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/pages/details.tsx | assets/js/dashboard/router.tsx::exitPagesRoute | assets/js/dashboard/router.tsx:129 | BREAKDOWN_REPORTS.exitPages.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/pages/details.tsx | assets/js/dashboard/router.tsx::exitPagesWithHostnameRoute | assets/js/dashboard/router.tsx:134 | BREAKDOWN_REPORTS.exitPagesWithHostname.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/locations/details.tsx | assets/js/dashboard/router.tsx::countriesRoute | assets/js/dashboard/router.tsx:143 | BREAKDOWN_REPORTS.countries.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/locations/details.tsx | assets/js/dashboard/router.tsx::regionsRoute | assets/js/dashboard/router.tsx:148 | BREAKDOWN_REPORTS.regions.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/locations/details.tsx | assets/js/dashboard/router.tsx::citiesRoute | assets/js/dashboard/router.tsx:153 | BREAKDOWN_REPORTS.cities.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/devices/details.tsx | assets/js/dashboard/router.tsx::browsersRoute | assets/js/dashboard/router.tsx:158 | BREAKDOWN_REPORTS.browsers.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/devices/details.tsx | assets/js/dashboard/router.tsx::browserVersionsRoute | assets/js/dashboard/router.tsx:163 | BREAKDOWN_REPORTS.browserVersions.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/devices/details.tsx | assets/js/dashboard/router.tsx::operatingSystemsRoute | assets/js/dashboard/router.tsx:168 | BREAKDOWN_REPORTS.operatingSystems.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/devices/details.tsx | assets/js/dashboard/router.tsx::operatingSystemVersionsRoute | assets/js/dashboard/router.tsx:173 | BREAKDOWN_REPORTS.operatingSystemVersions.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/devices/details.tsx | assets/js/dashboard/router.tsx::screenSizesRoute | assets/js/dashboard/router.tsx:180 | BREAKDOWN_REPORTS.screenSizes.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/modals/conversions.tsx | assets/js/dashboard/router.tsx::conversionsRoute | assets/js/dashboard/router.tsx:190 | conversions |  |  |
| client route | assets | assets/js/dashboard/stats/sources/details.tsx | assets/js/dashboard/router.tsx::referrersDrilldownRoute | assets/js/dashboard/router.tsx:195 | BREAKDOWN_REPORTS.referrers.detailsPath |  |  |
| client route | assets | assets/js/dashboard/stats/modals/props.tsx | assets/js/dashboard/router.tsx::customPropsRoute | assets/js/dashboard/router.tsx:200 | custom-prop-values/:propKey |  |  |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| plausible | toggle | lib/plausible_web/components/site/toggle_live.ex | lib/plausible_web/components/site/toggle_live.ex:65 |  |
| plausible | submit | lib/plausible_web/live/change_domain/form.ex | lib/plausible_web/live/change_domain/form.ex:51 | changes the domain of the site |
| plausible | set_interval | lib/plausible_web/live/choose_plan.ex | lib/plausible_web/live/choose_plan.ex:266 |  |
| plausible | slide | lib/plausible_web/live/choose_plan.ex | lib/plausible_web/live/choose_plan.ex:276 |  |
| plausible | select-option | lib/plausible_web/live/components/combo_box.ex | lib/plausible_web/live/components/combo_box.ex:295 |  |
| plausible | search | lib/plausible_web/live/components/combo_box.ex | lib/plausible_web/live/components/combo_box.ex:304 |  |
| plausible | open | lib/plausible_web/live/components/modal.ex | lib/plausible_web/live/components/modal.ex:283 |  |
| plausible | close | lib/plausible_web/live/components/modal.ex | lib/plausible_web/live/components/modal.ex:287 |  |
| plausible | async_combobox_search | lib/plausible_web/live/components/prima_combobox.ex | lib/plausible_web/live/components/prima_combobox.ex:145 |  |
| plausible | export | lib/plausible_web/live/csv_export.ex | lib/plausible_web/live/csv_export.ex:212 | queues a CSV export |
| plausible | cancel | lib/plausible_web/live/csv_export.ex | lib/plausible_web/live/csv_export.ex:236 |  |
| plausible | delete | lib/plausible_web/live/csv_export.ex | lib/plausible_web/live/csv_export.ex:241 |  |
| plausible | validate-upload-form | lib/plausible_web/live/csv_import.ex | lib/plausible_web/live/csv_import.ex:199 |  |
| plausible | submit-upload-form | lib/plausible_web/live/csv_import.ex | lib/plausible_web/live/csv_import.ex:203 | queues a CSV import |
| plausible | save-goal | lib/plausible_web/live/goal_settings/form.ex | lib/plausible_web/live/goal_settings/form.ex:625 | creates or updates a goal (two clauses) |
| plausible | toggle-custom-props | lib/plausible_web/live/goal_settings/form.ex | lib/plausible_web/live/goal_settings/form.ex:666 |  |
| plausible | autoconfigure | lib/plausible_web/live/goal_settings/form.ex | lib/plausible_web/live/goal_settings/form.ex:670 |  |
| plausible | add-manually | lib/plausible_web/live/goal_settings/form.ex | lib/plausible_web/live/goal_settings/form.ex:675 |  |
| plausible | add-slot | lib/plausible_web/live/goal_settings/property_pairs.ex | lib/plausible_web/live/goal_settings/property_pairs.ex:98 |  |
| plausible | remove-slot | lib/plausible_web/live/goal_settings/property_pairs.ex | lib/plausible_web/live/goal_settings/property_pairs.ex:103 |  |
| plausible | reset-filter-text | lib/plausible_web/live/goal_settings.ex | lib/plausible_web/live/goal_settings.ex:132 |  |
| plausible | filter | lib/plausible_web/live/goal_settings.ex | lib/plausible_web/live/goal_settings.ex:136 |  |
| plausible | edit-goal | lib/plausible_web/live/goal_settings.ex | lib/plausible_web/live/goal_settings.ex:146 |  |
| plausible | add-goal | lib/plausible_web/live/goal_settings.ex | lib/plausible_web/live/goal_settings.ex:154 |  |
| plausible | delete-goal | lib/plausible_web/live/goal_settings.ex | lib/plausible_web/live/goal_settings.ex:163 |  |
| plausible | submit | lib/plausible_web/live/installation.ex | lib/plausible_web/live/installation.ex:411 | saves the script configuration |
| plausible | create-token | lib/plausible_web/live/plugins/api/settings.ex | lib/plausible_web/live/plugins/api/settings.ex:109 |  |
| plausible | revoke-token | lib/plausible_web/live/plugins/api/settings.ex | lib/plausible_web/live/plugins/api/settings.ex:113 |  |
| plausible | generate-token | lib/plausible_web/live/plugins/api/token_form.ex | lib/plausible_web/live/plugins/api/token_form.ex:114 | creates a plugin token |
| plausible | close-token-modal | lib/plausible_web/live/plugins/api/token_form.ex | lib/plausible_web/live/plugins/api/token_form.ex:125 |  |
| plausible | allow-prop | lib/plausible_web/live/props_settings/form.ex | lib/plausible_web/live/props_settings/form.ex:126 |  |
| plausible | allow-existing-props | lib/plausible_web/live/props_settings/form.ex | lib/plausible_web/live/props_settings/form.ex:145 |  |
| plausible | cancel-allow-prop | lib/plausible_web/live/props_settings/form.ex | lib/plausible_web/live/props_settings/form.ex:157 |  |
| plausible | allow | lib/plausible_web/live/props_settings.ex | lib/plausible_web/live/props_settings.ex:86 |  |
| plausible | add-prop | lib/plausible_web/live/props_settings.ex | lib/plausible_web/live/props_settings.ex:105 |  |
| plausible | filter | lib/plausible_web/live/props_settings.ex | lib/plausible_web/live/props_settings.ex:109 |  |
| plausible | reset-filter-text | lib/plausible_web/live/props_settings.ex | lib/plausible_web/live/props_settings.ex:119 |  |
| plausible | disallow-prop | lib/plausible_web/live/props_settings.ex | lib/plausible_web/live/props_settings.ex:123 |  |
| plausible | allow-existing-props | lib/plausible_web/live/props_settings.ex | lib/plausible_web/live/props_settings.ex:138 |  |
| plausible | validate | lib/plausible_web/live/register_form.ex | lib/plausible_web/live/register_form.ex:214 |  |
| plausible | register | lib/plausible_web/live/register_form.ex | lib/plausible_web/live/register_form.ex:230 | creates the user (two clauses), then submits the form to POST /login |
| plausible | validate | lib/plausible_web/live/reset_password_form.ex | lib/plausible_web/live/reset_password_form.ex:70 |  |
| plausible | set | lib/plausible_web/live/reset_password_form.ex | lib/plausible_web/live/reset_password_form.ex:81 | stores the new password |
| plausible | save-shared-link | lib/plausible_web/live/shared_link_settings/form.ex | lib/plausible_web/live/shared_link_settings/form.ex:190 | creates or updates a shared link (two clauses) |
| plausible | add-shared-link | lib/plausible_web/live/shared_link_settings.ex | lib/plausible_web/live/shared_link_settings.ex:179 |  |
| plausible | edit-shared-link | lib/plausible_web/live/shared_link_settings.ex | lib/plausible_web/live/shared_link_settings.ex:184 |  |
| plausible | delete-shared-link | lib/plausible_web/live/shared_link_settings.ex | lib/plausible_web/live/shared_link_settings.ex:202 |  |
| plausible | save-country-rule | lib/plausible_web/live/shields/country_rules.ex | lib/plausible_web/live/shields/country_rules.ex:164 |  |
| plausible | remove-country-rule | lib/plausible_web/live/shields/country_rules.ex | lib/plausible_web/live/shields/country_rules.ex:196 |  |
| plausible | save-hostname-rule | lib/plausible_web/live/shields/hostname_rules.ex | lib/plausible_web/live/shields/hostname_rules.ex:185 |  |
| plausible | remove-hostname-rule | lib/plausible_web/live/shields/hostname_rules.ex | lib/plausible_web/live/shields/hostname_rules.ex:218 |  |
| plausible | prefill-own-ip-rule | lib/plausible_web/live/shields/ip_rules.ex | lib/plausible_web/live/shields/ip_rules.ex:204 |  |
| plausible | save-ip-rule | lib/plausible_web/live/shields/ip_rules.ex | lib/plausible_web/live/shields/ip_rules.ex:216 |  |
| plausible | remove-ip-rule | lib/plausible_web/live/shields/ip_rules.ex | lib/plausible_web/live/shields/ip_rules.ex:246 |  |
| plausible | save-page-rule | lib/plausible_web/live/shields/page_rules.ex | lib/plausible_web/live/shields/page_rules.ex:181 |  |
| plausible | remove-page-rule | lib/plausible_web/live/shields/page_rules.ex | lib/plausible_web/live/shields/page_rules.ex:214 |  |
| plausible | pin-toggle | lib/plausible_web/live/sites.ex | lib/plausible_web/live/sites.ex:840 |  |
| plausible | filter | lib/plausible_web/live/sites.ex | lib/plausible_web/live/sites.ex:862 |  |
| plausible | reset-filter-text | lib/plausible_web/live/sites.ex | lib/plausible_web/live/sites.ex:871 |  |
| plausible | set-sort | lib/plausible_web/live/sites.ex | lib/plausible_web/live/sites.ex:880 |  |
| plausible | consolidated-view-cta-dismiss | lib/plausible_web/live/sites.ex | lib/plausible_web/live/sites.ex:892 |  |
| plausible | consolidated-view-cta-restore | lib/plausible_web/live/sites.ex | lib/plausible_web/live/sites.ex:902 |  |
| plausible | validate | lib/plausible_web/live/site_transfer_settings.ex | lib/plausible_web/live/site_transfer_settings.ex:203 |  |
| plausible | save | lib/plausible_web/live/site_transfer_settings.ex | lib/plausible_web/live/site_transfer_settings.ex:207 | transfers the site to a team or to a person |
| plausible | form-changed | lib/plausible_web/live/team_management.ex | lib/plausible_web/live/team_management.ex:125 |  |
| plausible | input-invitation | lib/plausible_web/live/team_management.ex | lib/plausible_web/live/team_management.ex:129 | invites a person |
| plausible | remove-member | lib/plausible_web/live/team_management.ex | lib/plausible_web/live/team_management.ex:168 |  |
| plausible | update-role | lib/plausible_web/live/team_management.ex | lib/plausible_web/live/team_management.ex:172 |  |
| plausible | update-name | lib/plausible_web/live/team_setup.ex | lib/plausible_web/live/team_setup.ex:338 |  |
| plausible | select-move-from-current-team | lib/plausible_web/live/team_setup.ex | lib/plausible_web/live/team_setup.ex:345 |  |
| plausible | create-team | lib/plausible_web/live/team_setup.ex | lib/plausible_web/live/team_setup.ex:349 |  |
| plausible | toggle | lib/plausible_web/live/tracking_settings.ex | lib/plausible_web/live/tracking_settings.ex:130 |  |
| plausible | search-updated | extra/lib/plausible_web/live/customer_support/components/search.ex | extra/lib/plausible_web/live/customer_support/components/search.ex:18 |  |
| plausible | filter | extra/lib/plausible_web/live/customer_support/email_suppressions.ex | extra/lib/plausible_web/live/customer_support/email_suppressions.ex:31 |  |
| plausible | reactivate | extra/lib/plausible_web/live/customer_support/email_suppressions.ex | extra/lib/plausible_web/live/customer_support/email_suppressions.ex:37 |  |
| plausible | save-site | extra/lib/plausible_web/live/customer_support/site/components/overview.ex | extra/lib/plausible_web/live/customer_support/site/components/overview.ex:87 |  |
| plausible | delete-site | extra/lib/plausible_web/live/customer_support/site/components/overview.ex | extra/lib/plausible_web/live/customer_support/site/components/overview.ex:103 |  |
| plausible | init-transfer | extra/lib/plausible_web/live/customer_support/site/components/rescue_zone.ex | extra/lib/plausible_web/live/customer_support/site/components/rescue_zone.ex:56 |  |
| plausible | reveal-audit-entry | extra/lib/plausible_web/live/customer_support/team/components/audit.ex | extra/lib/plausible_web/live/customer_support/team/components/audit.ex:154 |  |
| plausible | paginate-audit | extra/lib/plausible_web/live/customer_support/team/components/audit.ex | extra/lib/plausible_web/live/customer_support/team/components/audit.ex:162 |  |
| plausible | show-plan-form | extra/lib/plausible_web/live/customer_support/team/components/billing.ex | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:294 |  |
| plausible | manual-subscribe | extra/lib/plausible_web/live/customer_support/team/components/billing.ex | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:306 |  |
| plausible | edit-plan | extra/lib/plausible_web/live/customer_support/team/components/billing.ex | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:349 |  |
| plausible | delete-plan | extra/lib/plausible_web/live/customer_support/team/components/billing.ex | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:361 |  |
| plausible | hide-plan-form | extra/lib/plausible_web/live/customer_support/team/components/billing.ex | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:371 |  |
| plausible | estimate-cost | extra/lib/plausible_web/live/customer_support/team/components/billing.ex | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:375 |  |
| plausible | save-plan | extra/lib/plausible_web/live/customer_support/team/components/billing.ex | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:396 |  |
| plausible | update-plan | extra/lib/plausible_web/live/customer_support/team/components/billing.ex | extra/lib/plausible_web/live/customer_support/team/components/billing.ex:421 |  |
| plausible | create-consolidated-view | extra/lib/plausible_web/live/customer_support/team/components/consolidated_views.ex | extra/lib/plausible_web/live/customer_support/team/components/consolidated_views.ex:89 |  |
| plausible | delete-consolidated-view | extra/lib/plausible_web/live/customer_support/team/components/consolidated_views.ex | extra/lib/plausible_web/live/customer_support/team/components/consolidated_views.ex:101 |  |
| plausible | deprovision-sso-user | extra/lib/plausible_web/live/customer_support/team/components/members.ex | extra/lib/plausible_web/live/customer_support/team/components/members.ex:82 |  |
| plausible | save-team | extra/lib/plausible_web/live/customer_support/team/components/overview.ex | extra/lib/plausible_web/live/customer_support/team/components/overview.ex:151 |  |
| plausible | delete-team | extra/lib/plausible_web/live/customer_support/team/components/overview.ex | extra/lib/plausible_web/live/customer_support/team/components/overview.ex:172 |  |
| plausible | snooze-schedule | extra/lib/plausible_web/live/customer_support/team/components/overview.ex | extra/lib/plausible_web/live/customer_support/team/components/overview.ex:185 |  |
| plausible | unsnooze-schedule | extra/lib/plausible_web/live/customer_support/team/components/overview.ex | extra/lib/plausible_web/live/customer_support/team/components/overview.ex:206 |  |
| plausible | sort | extra/lib/plausible_web/live/customer_support/team/components/sites.ex | extra/lib/plausible_web/live/customer_support/team/components/sites.ex:53 |  |
| plausible | remove-sso-integration | extra/lib/plausible_web/live/customer_support/team/components/sso.ex | extra/lib/plausible_web/live/customer_support/team/components/sso.ex:84 |  |
| plausible | remove-sso-domain | extra/lib/plausible_web/live/customer_support/team/components/sso.ex | extra/lib/plausible_web/live/customer_support/team/components/sso.ex:97 |  |
| plausible | unlock | extra/lib/plausible_web/live/customer_support/team.ex | extra/lib/plausible_web/live/customer_support/team.ex:42 |  |
| plausible | lock | extra/lib/plausible_web/live/customer_support/team.ex | extra/lib/plausible_web/live/customer_support/team.ex:46 |  |
| plausible | refund-lock | extra/lib/plausible_web/live/customer_support/team.ex | extra/lib/plausible_web/live/customer_support/team.ex:50 |  |
| plausible | delete-user | extra/lib/plausible_web/live/customer_support/user/components/overview.ex | extra/lib/plausible_web/live/customer_support/user/components/overview.ex:82 |  |
| plausible | force-disable-2fa | extra/lib/plausible_web/live/customer_support/user/components/overview.ex | extra/lib/plausible_web/live/customer_support/user/components/overview.ex:100 |  |
| plausible | save-user | extra/lib/plausible_web/live/customer_support/user/components/overview.ex | extra/lib/plausible_web/live/customer_support/user/components/overview.ex:108 |  |
| plausible | filter | extra/lib/plausible_web/live/customer_support.ex | extra/lib/plausible_web/live/customer_support.ex:44 |  |
| plausible | reset-filter-text | extra/lib/plausible_web/live/customer_support.ex | extra/lib/plausible_web/live/customer_support.ex:49 |  |
| plausible | add-step | extra/lib/plausible_web/live/funnel_settings/form.ex | extra/lib/plausible_web/live/funnel_settings/form.ex:266 |  |
| plausible | remove-step | extra/lib/plausible_web/live/funnel_settings/form.ex | extra/lib/plausible_web/live/funnel_settings/form.ex:278 |  |
| plausible | switch-type | extra/lib/plausible_web/live/funnel_settings/form.ex | extra/lib/plausible_web/live/funnel_settings/form.ex:288 |  |
| plausible | validate | extra/lib/plausible_web/live/funnel_settings/form.ex | extra/lib/plausible_web/live/funnel_settings/form.ex:295 |  |
| plausible | save | extra/lib/plausible_web/live/funnel_settings/form.ex | extra/lib/plausible_web/live/funnel_settings/form.ex:322 | creates or updates a funnel |
| plausible | cancel-add-funnel | extra/lib/plausible_web/live/funnel_settings/form.ex | extra/lib/plausible_web/live/funnel_settings/form.ex:366 |  |
| plausible | reset-filter-text | extra/lib/plausible_web/live/funnel_settings.ex | extra/lib/plausible_web/live/funnel_settings.ex:102 |  |
| plausible | filter | extra/lib/plausible_web/live/funnel_settings.ex | extra/lib/plausible_web/live/funnel_settings.ex:106 |  |
| plausible | add-funnel | extra/lib/plausible_web/live/funnel_settings.ex | extra/lib/plausible_web/live/funnel_settings.ex:117 |  |
| plausible | cancel-setup-funnel | extra/lib/plausible_web/live/funnel_settings.ex | extra/lib/plausible_web/live/funnel_settings.ex:121 |  |
| plausible | edit-funnel | extra/lib/plausible_web/live/funnel_settings.ex | extra/lib/plausible_web/live/funnel_settings.ex:126 |  |
| plausible | delete-funnel | extra/lib/plausible_web/live/funnel_settings.ex | extra/lib/plausible_web/live/funnel_settings.ex:130 |  |
| plausible | init-sso | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:452 |  |
| plausible | show-idp-form | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:465 |  |
| plausible | update-integration | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:469 |  |
| plausible | add-domain | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:485 |  |
| plausible | verify-domain-submit | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:504 |  |
| plausible | show-domain-setup | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:516 |  |
| plausible | verify-domain | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:520 |  |
| plausible | cancel-verify-domain | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:537 |  |
| plausible | remove-domain | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:552 |  |
| plausible | toggle-force-sso | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:577 |  |
| plausible | update-policy | extra/lib/plausible_web/live/sso_management.ex | extra/lib/plausible_web/live/sso_management.ex:594 |  |
| plausible | launch-verification | extra/lib/plausible_web/live/verification.ex | extra/lib/plausible_web/live/verification.ex:98 |  |
| plausible | retry | extra/lib/plausible_web/live/verification.ex | extra/lib/plausible_web/live/verification.ex:104 |  |
| plausible | dismiss | extra/lib/plausible_web/live/verification.ex | extra/lib/plausible_web/live/verification.ex:113 |  |
| plausible | verify-custom-url | extra/lib/plausible_web/live/verification.ex | extra/lib/plausible_web/live/verification.ex:118 |  |

### main

| module | symbol | how |
| --- | --- | --- |
| plausible | lib/plausible/application.ex::start | OTP application callback, started by mix phx.server and by the release |
| plausible | lib/plausible_release.ex::interweave_migrate | bin/plausible eval of rel/overlays/migrate.sh |
| plausible | lib/plausible_release.ex::pending_streaks | bin/plausible eval of rel/overlays/pending-migrations.sh |
| plausible | lib/plausible_release.ex::createdb | bin/plausible eval of rel/overlays/createdb.sh |
| plausible | lib/plausible_release.ex::rollback | bin/plausible eval of rel/overlays/rollback.sh |
| plausible | lib/plausible_release.ex::seed | bin/plausible eval of rel/overlays/seed.sh |
| plausible | priv/repo/seeds.exs | mix run priv/repo/seeds.exs |
| plausible | lib/mix/tasks/clean_clickhouse.ex::run | mix clean_clickhouse |
| plausible | lib/mix/tasks/clean_postgres.ex::run | mix clean_postgres |
| plausible | lib/mix/tasks/download_country_database.ex::run | mix download_country_database |
| plausible | lib/mix/tasks/download_ip_registries.ex::run | mix download_ip_registries |
| plausible | lib/mix/tasks/generate_countries_meta.ex::run | mix generate_countries_meta |
| plausible | lib/mix/tasks/generate_referrer_favicons.ex::run | mix generate_referrer_favicons |
| plausible | lib/mix/tasks/send_pageview.ex::run | mix send_pageview |
| assets | assets/js/app.js | esbuild entry, loaded by the layout |
| assets | assets/js/dashboard.tsx | esbuild entry, loaded by the dashboard page |
| assets | assets/js/embed.host.js | esbuild entry, loaded by the page that embeds a dashboard |
| assets | assets/js/embed.content.js | esbuild entry, loaded by an embedded dashboard |
| tracker | tracker/src/plausible.js | rollup entry of the tracker script |
| tracker | tracker/compile.js | node compile.js |
| tracker | tracker/test/support/server.js::runLocalFileServer | node test/support/server.js |
| tracker | tracker/installation_support/detector.js | compiled, run in a page by Browserless |
| tracker | tracker/installation_support/verifier.js | compiled, run in a page by Browserless |

### scheduled

| module | what | symbol | at | every | only | started_at | runs_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| plausible | rotates the salts | lib/workers/rotate_salts.ex::perform | config/runtime.exs:840 | 0 0 * * * |  |  |  |
| plausible | schedules the email reports | lib/workers/schedule_email_reports.ex::perform | config/runtime.exs:842 | 0 * * * * |  |  |  |
| plausible | sends the site setup emails | lib/workers/send_site_setup_emails.ex::perform | config/runtime.exs:844 | 0 * * * * |  |  |  |
| plausible | sends the check stats emails | lib/workers/send_check_stats_emails.ex::perform | config/runtime.exs:846 | 0 12 * * * |  |  |  |
| plausible | checks the traffic changes | lib/workers/traffic_change_notifier.ex::perform | config/runtime.exs:848 | */15 * * * * |  |  |  |
| plausible | removes expired invitations | lib/workers/clean_invitations.ex::perform | config/runtime.exs:850 | 0 1 * * * |  |  |  |
| plausible | removes expired user sessions | lib/workers/clean_user_sessions.ex::perform | config/runtime.exs:852 | 30 */2 * * * |  |  |  |
| plausible | expires the domain changes | lib/workers/expire_domain_change_transitions.ex::perform | config/runtime.exs:854 | 0 */2 * * * |  |  |  |
| plausible | synchronises the location names | lib/workers/locations_sync.ex::perform | config/runtime.exs:856 | 0 0 * * * |  |  |  |
| plausible | sends the trial notifications | lib/workers/send_trial_notifications.ex::perform | config/runtime.exs:861 | 0 12 * * * | SELFHOST=false |  |  |
| plausible | checks the usage | lib/workers/check_usage.ex::perform | config/runtime.exs:863 | 0 14 * * * | SELFHOST=false |  |  |
| plausible | notifies the annual renewals | lib/workers/notify_annual_renewal.ex::perform | config/runtime.exs:865 | 0 15 * * * | SELFHOST=false |  |  |
| plausible | locks the sites | lib/workers/lock_sites.ex::perform | config/runtime.exs:867 | 0 0 * * * | SELFHOST=false |  |  |
| plausible | restarts snoozed deletions | lib/workers/unsnooze_team_deletions.ex::perform | config/runtime.exs:870 | 0 6 * * * | SELFHOST=false |  |  |
| plausible | scans the inactive teams | lib/workers/scan_inactive_teams.ex::perform | config/runtime.exs:872 | 0 7 * * * | SELFHOST=false |  |  |
| plausible | notifies the end of accepted traffic | lib/workers/accept_traffic_until_notification.ex::perform | config/runtime.exs:874 | 0 8 * * * | SELFHOST=false |  |  |
| plausible | sends the deletion notices | lib/workers/send_deletion_notifications.ex::perform | config/runtime.exs:877 | 0 9 * * 1-5 | SELFHOST=false |  |  |
| plausible | deletes the inactive teams | lib/workers/execute_team_deletions.ex::perform | config/runtime.exs:879 | 0 10 * * * | SELFHOST=false |  |  |
| plausible | removes the statistics of deleted sites | lib/workers/clickhouse_clean_sites.ex::perform | config/runtime.exs:881 | 0 3 * * TUE | SELFHOST=false |  |  |
| plausible | sets the time on page cutoff | lib/workers/set_legacy_time_on_page_cutoff.ex::perform | config/runtime.exs:883 | 0 5 * * * | SELFHOST=false |  |  |
| plausible | scores the trial prospects | extra/lib/plausible/workers/score_trial_prospects.ex::perform | config/runtime.exs:885 | 0 2 * * * | SELFHOST=false |  |  |
| plausible | removes stale email suppressions | lib/workers/clean_email_suppressions.ex::perform | config/runtime.exs:887 | 0 23 * * * | SELFHOST=false |  |  |
| plausible | rebuilds the indexes of the jobs | config/runtime.exs | config/runtime.exs:941 | 0 1 * * * |  |  |  |
| plausible | refreshes the caches | lib/plausible/cache/warmer.ex::handle_cycle | lib/plausible/cache/warmer.ex:78 | the interval of each warmer, 25 seconds to 24 hours |  | lib/plausible/application.ex:410 |  |
| plausible | flushes the write buffers | lib/plausible/ingestion/write_buffer.ex::handle_info | lib/plausible/ingestion/write_buffer.ex:63 | CLICKHOUSE_FLUSH_INTERVAL_MS, 5000 by default |  |  |  |
| plausible | flushes the ingestion counters | lib/plausible/ingestion/counters.ex::handle_cycle | lib/plausible/ingestion/counters.ex:64 | the interval of the counters |  |  |  |
| plausible | retrieves the exchange rates | config/runtime.exs | config/runtime.exs:745 | 24 hours, in the ex_money library |  |  |  |
|  | Hex audit |  | .github/workflows/hex-audit.yml:9 | 17 6 * * * |  |  | Github Actions |
|  | IANA registry check |  | .github/workflows/iana-registry-check.yml:6 | 0 9 1 * * |  |  | Github Actions |

### event

| module | what | symbol | at | only | runs_in |
| --- | --- | --- | --- | --- | --- |
| plausible | Oban queue send_email_reports | lib/workers/send_email_report.ex::perform | lib/workers/send_email_report.ex:8 |  |  |
| plausible | Oban queue analytics_imports, import of a site | lib/workers/import_analytics.ex::perform | lib/workers/import_analytics.ex:21 |  |  |
| plausible | Oban queue analytics_imports, cleaning of local files | lib/workers/local_import_analytics_cleaner.ex::perform | lib/workers/local_import_analytics_cleaner.ex:6 |  |  |
| plausible | Oban queue analytics_exports | lib/workers/export_analytics.ex::perform | lib/workers/export_analytics.ex:26 |  |  |
| plausible | Oban queue notify_exported_analytics | lib/workers/notify_exported_analytics.ex::perform | lib/workers/notify_exported_analytics.ex:9 |  |  |
| plausible | Oban queue purge_cdn_cache | lib/workers/purge_cdn_cache.ex::perform | lib/workers/purge_cdn_cache.ex:25 | SELFHOST=false |  |
| plausible | Oban queue sso_domain_ownership_verification | extra/lib/plausible/auth/sso/domain/verification/worker.ex::perform | extra/lib/plausible/auth/sso/domain/verification/worker.ex:42 | SELFHOST=false |  |
| plausible | Oban notifier, end of an export, received by the export page | lib/plausible_web/live/csv_export.ex::handle_info | lib/plausible_web/live/csv_export.ex:253 |  |  |
| plausible | telemetry of the ingestion, received by the counters | lib/plausible/ingestion/counters/telemetry_handler.ex::handle_event | lib/plausible/ingestion/counters/telemetry_handler.ex:30 |  |  |
| plausible | telemetry of the persistor | lib/plausible/ingestion/persistor/telemetry_handler.ex::handle_event | lib/plausible/ingestion/persistor/telemetry_handler.ex:62 |  |  |
| plausible | telemetry of Oban errors | lib/oban_error_reporter.ex::handle_event | lib/oban_error_reporter.ex:9 |  |  |
| plausible | telemetry of a failed import | lib/workers/import_analytics.ex::handle_event | lib/workers/import_analytics.ex:69 |  |  |
| plausible | telemetry of a finished request, written to the log | lib/plausible/request_logger.ex::log_request | lib/plausible/application.ex:376 |  |  |
| plausible | progress of an installation check | extra/lib/plausible_web/live/verification.ex::handle_info | extra/lib/plausible_web/live/verification.ex:126 |  |  |
|  | Elixir CI, on push, pull request and merge group |  | .github/workflows/elixir.yml:3 |  | Github Actions |
|  | NPM CI, on push, pull request and merge group |  | .github/workflows/node.yml:3 |  | Github Actions |
|  | Tracker CI, on a pull request that touches tracker |  | .github/workflows/tracker.yml:3 |  | Github Actions |
|  | Tracker script update, on a pull request that touches the sources of the tracker |  | .github/workflows/tracker-script-update.yml:3 |  | Github Actions |
|  | Tracker npm release, on a merged pull request with a label |  | .github/workflows/tracker-script-npm-release.yml:3 |  | Github Actions |
|  | Build Public Images GHCR, on a version tag |  | .github/workflows/build-public-images-ghcr.yml:3 |  | Github Actions |
|  | Build Private Images GHCR, on push to master or stable, tag r*, or a labelled pull request |  | .github/workflows/build-private-images-ghcr.yml:3 |  | Github Actions |
|  | Add preview environment URL to PR, on a label |  | .github/workflows/comment-preview-url.yml:3 |  | Github Actions |
|  | Publish Elixir documentation, on push to master |  | .github/workflows/publish-docs.yml:3 |  | Github Actions |
|  | Terraform E2E Tests, on a change of the checks |  | .github/workflows/terraform-e2e.yml:3 |  | Github Actions |
|  | Validate migrations, on a pull request with migrations |  | .github/workflows/migrations-validation.yml:3 |  | Github Actions |
|  | Check spelling, on push and pull request |  | .github/workflows/typos.yml:3 |  | Github Actions |
|  | All checks pass, on pull request and merge group |  | .github/workflows/all-checks-pass.yml:3 |  | Github Actions |

### test

| module | at | runner | files |
| --- | --- | --- | --- |
| plausible | test/plausible | ExUnit | 178 |
| plausible | test/plausible_web | ExUnit | 144 |
| plausible | test/workers | ExUnit | 26 |
| assets | assets/js | jest | 37 |
| e2e | e2e/tests | playwright | 14 |
| tracker | tracker/test | playwright | 25 |
| plausible | test/load/script.js | k6 | 1 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | built_at | through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plausible | POST | /api/event | tracker | tracker/src/networking.js:24 | lib/plausible_web/controllers/api/external_controller.ex::event | config.endpoint | tracker/src/track.js:163 |  |
| plausible | POST | /api/event | tracker | tracker/src/networking.js:4 | lib/plausible_web/controllers/api/external_controller.ex::event | config.endpoint, in the compat variant |  |  |
| plausible | POST | /api/event | plausible | lib/mix/tasks/send_pageview.ex:62 | lib/plausible_web/controllers/api/external_controller.ex::event |  |  |  |
| plausible | POST | /api/event | plausible | test/load/script.js:46 | lib/plausible_web/controllers/api/external_controller.ex::event |  |  |  |
| plausible | POST | /api/stats/:domain/query | assets | assets/js/dashboard/api.ts:176 | lib/plausible_web/controllers/api/stats_controller.ex::query |  |  | assets/js/dashboard/hooks/use-query-api.ts |
| plausible | POST | /api/stats/:domain/export | assets | assets/js/dashboard/api.ts:199 | lib/plausible_web/controllers/api/stats_controller.ex::csv_export |  |  | assets/js/dashboard/stats/csv-export/csv-export.tsx |
| plausible | GET | /api/stats/:domain/current-visitors | assets | assets/js/dashboard/current-visitors-context.tsx:26 | lib/plausible_web/controllers/api/stats_controller.ex::current_visitors |  |  |  |
| plausible | POST | /api/stats/:domain/exploration/next-with-funnel | assets | assets/js/dashboard/extra/exploration/exploration-state.ts:84 | lib/plausible_web/controllers/api/stats_controller.ex::exploration_next_with_funnel |  |  |  |
| plausible | GET | /api/stats/:domain/funnels/:id | assets | assets/js/dashboard/extra/funnel/index.tsx:491 | lib/plausible_web/controllers/api/stats_controller.ex::funnel |  |  |  |
| plausible | GET | /api/stats/:domain/google-search-terms | assets | assets/js/dashboard/stats/sources/fetch-search-terms.tsx:69 | lib/plausible_web/controllers/api/stats_controller.ex::google_search_terms |  |  |  |
| plausible | GET | /api/stats/:domain/google-search-terms | assets | assets/js/dashboard/stats/sources/fetch-search-terms.tsx:110 | lib/plausible_web/controllers/api/stats_controller.ex::google_search_terms |  |  |  |
| plausible | GET | /api/stats/:domain/suggestions/:filter_name | assets | assets/js/dashboard/util/fetch-suggestions.ts:25 | lib/plausible_web/controllers/api/stats_controller.ex::filter_suggestions |  | assets/js/dashboard/util/fetch-suggestions.ts:46 |  |
| plausible | GET | /api/stats/:domain/suggestions/custom-prop-values/:prop_key | assets | assets/js/dashboard/util/fetch-suggestions.ts:25 | lib/plausible_web/controllers/api/stats_controller.ex::custom_prop_value_filter_suggestions |  | assets/js/dashboard/util/fetch-suggestions.ts:38 |  |
| plausible | GET | /api/stats/:domain/suggestions/:filter_name | assets | assets/js/dashboard/nav-menu/property-key-picker.tsx:24 | lib/plausible_web/controllers/api/stats_controller.ex::filter_suggestions |  |  |  |
| plausible | GET | /api/stats/:domain/suggestions/:filter_name | assets | assets/js/dashboard/stats/behaviours/index.tsx:282 | lib/plausible_web/controllers/api/stats_controller.ex::filter_suggestions |  |  |  |
| plausible | POST | /api/:domain/segments | assets | assets/js/dashboard/segments/use-segment-mutations.ts:40 | lib/plausible_web/controllers/api/internal/segments_controller.ex::create |  |  |  |
| plausible | PATCH | /api/:domain/segments/:segment_id | assets | assets/js/dashboard/segments/use-segment-mutations.ts:86 | lib/plausible_web/controllers/api/internal/segments_controller.ex::update |  |  |  |
| plausible | DELETE | /api/:domain/segments/:segment_id | assets | assets/js/dashboard/segments/use-segment-mutations.ts:129 | lib/plausible_web/controllers/api/internal/segments_controller.ex::delete |  |  |  |
| plausible | GET | /api/:domain/segments/:segment_id/shared-links | assets | assets/js/dashboard/segments/segment-modals.tsx:154 | lib/plausible_web/controllers/api/internal/segments_controller.ex::get_related_shared_links |  |  |  |
| plausible | PUT | /api/:domain/disable-feature | assets | assets/js/dashboard/components/feature-setup-notice.tsx:36 | lib/plausible_web/controllers/api/internal_controller.ex::disable_feature |  |  |  |
| plausible | PUT | /api/:domain/complete-onboarding | assets | assets/js/dashboard/email-reports-cta-banner.tsx:31 | lib/plausible_web/controllers/api/internal_controller.ex::complete_onboarding |  |  |  |
| plausible | GET | /api/sites | assets | assets/js/dashboard/site-switcher.tsx:90 | lib/plausible_web/controllers/api/internal_controller.ex::sites |  |  |  |
| plausible | GET | /favicon/sources/:domain | assets | assets/js/dashboard/components/site-icon.tsx:23 | lib/plausible_web/plugs/favicon.ex::call |  |  |  |
| plausible | GET | /favicon/placeholders/:name | assets | assets/js/dashboard/components/site-icon.tsx:27 | lib/plausible_web/plugs/favicon.ex::call |  |  |  |
| plausible | GET | /favicon/sources/:domain | assets | assets/js/dashboard/stats/sources/source-favicon.tsx:19 | lib/plausible_web/plugs/favicon.ex::call |  |  |  |
| plausible | GET | /favicon/sources/:domain | plausible | lib/plausible_web/live/sites.ex:809 | lib/plausible_web/plugs/favicon.ex::call |  |  |  |
| plausible | GET | /favicon/sources/:domain | plausible | extra/lib/plausible_web/live/customer_support/site.ex:18 | lib/plausible_web/plugs/favicon.ex::call |  |  |  |
| plausible | GET | /billing/subscription/ping | plausible | lib/plausible_web/templates/billing/upgrade_success.html.heex:22 | lib/plausible_web/controllers/billing_controller.ex::ping_subscription |  |  |  |
| plausible | POST | /login | plausible | lib/plausible_web/live/register_form.ex:83 | lib/plausible_web/controllers/auth_controller.ex::login |  |  |  |
| plausible | POST | /activate | plausible | lib/plausible_web/templates/auth/activate.html.heex:17 | lib/plausible_web/controllers/auth_controller.ex::activate |  | lib/plausible_web/controllers/auth_controller.ex:81 |  |
| plausible | POST | /activate/request-code | plausible | lib/plausible_web/templates/auth/activate.html.heex:37 | lib/plausible_web/controllers/auth_controller.ex::request_activation_code |  |  |  |
| plausible | POST | /activate/request-code | plausible | lib/plausible_web/templates/auth/activate.html.heex:67 | lib/plausible_web/controllers/auth_controller.ex::request_activation_code |  |  |  |
| plausible | POST | /settings/security/email/cancel | plausible | lib/plausible_web/templates/auth/activate.html.heex:40 | lib/plausible_web/controllers/settings_controller.ex::cancel_update_email |  |  |  |
| plausible | POST | /settings/security/email/cancel | plausible | lib/plausible_web/templates/auth/activate.html.heex:78 | lib/plausible_web/controllers/settings_controller.ex::cancel_update_email |  |  |  |
| plausible | DELETE | /me | plausible | lib/plausible_web/templates/auth/activate.html.heex:44 | lib/plausible_web/controllers/auth_controller.ex::delete_me |  |  |  |
| plausible | DELETE | /me | plausible | lib/plausible_web/templates/auth/activate.html.heex:82 | lib/plausible_web/controllers/auth_controller.ex::delete_me |  |  |  |
| plausible | POST | /password/request-reset | plausible | lib/plausible_web/templates/auth/password_reset_request_form.html.heex:9 | lib/plausible_web/controllers/auth_controller.ex::password_reset_request |  |  |  |
| plausible | POST | /password/reset | plausible | lib/plausible_web/live/reset_password_form.ex:32 | lib/plausible_web/controllers/auth_controller.ex::password_reset |  |  |  |
| plausible | POST | /2fa/verify | plausible | lib/plausible_web/templates/auth/verify_2fa.html.heex:8 | lib/plausible_web/controllers/auth_controller.ex::verify_2fa |  |  |  |
| plausible | POST | /2fa/use_recovery_code | plausible | lib/plausible_web/templates/auth/verify_2fa_recovery_code.html.heex:9 | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_recovery_code |  |  |  |
| plausible | POST | /2fa/setup/verify | plausible | lib/plausible_web/templates/auth/verify_2fa_setup.html.heex:30 | lib/plausible_web/controllers/auth_controller.ex::verify_2fa_setup |  |  |  |
| plausible | POST | /2fa/setup/initiate | plausible | lib/plausible_web/templates/auth/verify_2fa_setup.html.heex:20 | lib/plausible_web/controllers/auth_controller.ex::initiate_2fa_setup |  |  |  |
| plausible | POST | /2fa/setup/initiate | plausible | lib/plausible_web/templates/auth/force_initiate_2fa_setup.html.heex:21 | lib/plausible_web/controllers/auth_controller.ex::initiate_2fa_setup |  |  |  |
| plausible | POST | /2fa/setup/initiate | plausible | lib/plausible_web/live/two_factor_settings.ex:148 | lib/plausible_web/controllers/auth_controller.ex::initiate_2fa_setup |  |  |  |
| plausible | POST | /2fa/disable | plausible | lib/plausible_web/live/two_factor_settings.ex:67 | lib/plausible_web/controllers/auth_controller.ex::disable_2fa |  |  |  |
| plausible | POST | /2fa/recovery_codes | plausible | lib/plausible_web/live/two_factor_settings.ex:113 | lib/plausible_web/controllers/auth_controller.ex::generate_2fa_recovery_codes |  |  |  |
| plausible | POST | /login/oauth/authorize | plausible | lib/plausible_web/templates/auth/oauth_authorize.html.heex:29 | lib/plausible_web/controllers/oauth/authorize_controller.ex::authorize |  |  |  |
| plausible | POST | /sso/login | plausible | extra/lib/plausible_web/templates/sso/login_form.html.heex:13 | extra/lib/plausible_web/controllers/sso_controller.ex::login |  |  |  |
| plausible | GET | /sso/saml/signin/:integration_id | plausible | extra/lib/plausible_web/controllers/sso_controller.ex:37 | extra/lib/plausible_web/controllers/sso_controller.ex::saml_signin |  |  |  |
| plausible | POST | /sso/saml/consume/:integration_id | plausible | extra/lib/plausible_web/templates/sso/saml_signin.html.heex:27 | extra/lib/plausible_web/controllers/sso_controller.ex::saml_consume |  |  |  |
| plausible | POST | /sso/saml/csp-report | plausible | extra/lib/plausible_web/plugs/secure_sso.ex:26 | extra/lib/plausible_web/controllers/sso_controller.ex::csp_report |  |  |  |
| plausible | DELETE | /settings/sso/sessions/:session_id | plausible | extra/lib/plausible_web/templates/sso/team_sessions.html.heex:30 | extra/lib/plausible_web/controllers/sso_controller.ex::delete_session |  |  |  |
| plausible | POST | /settings/team/invitations/:invitation_id/reject | plausible | lib/plausible_web/components/team/notice.ex:81 | lib/plausible_web/controllers/invitation_controller.ex::reject_invitation |  |  |  |
| plausible | POST | /settings/team/invitations/:invitation_id/accept | plausible | lib/plausible_web/components/team/notice.ex:91 | lib/plausible_web/controllers/invitation_controller.ex::accept_invitation |  |  |  |
| plausible | POST | /settings/team/invitations/:invitation_id/reject | plausible | lib/plausible_web/components/team/notice.ex:162 | lib/plausible_web/controllers/invitation_controller.ex::reject_invitation |  |  |  |
| plausible | POST | /settings/team/invitations/:invitation_id/accept | plausible | lib/plausible_web/components/team/notice.ex:172 | lib/plausible_web/controllers/invitation_controller.ex::accept_invitation |  |  |  |
| plausible | POST | /settings/team/invitations/:invitation_id/reject | plausible | lib/plausible_web/components/team/notice.ex:243 | lib/plausible_web/controllers/invitation_controller.ex::reject_invitation |  |  |  |
| plausible | POST | /settings/team/invitations/:invitation_id/accept | plausible | lib/plausible_web/components/team/notice.ex:252 | lib/plausible_web/controllers/invitation_controller.ex::accept_invitation |  |  |  |
| plausible | POST | /settings/team/force_2fa/disable | plausible | lib/plausible_web/live/team_force_2fa_settings.ex:60 | lib/plausible_web/controllers/settings_controller.ex::disable_team_force_2fa |  |  |  |
| plausible | POST | /settings/team/force_2fa/enable | plausible | lib/plausible_web/live/team_force_2fa_settings.ex:106 | lib/plausible_web/controllers/settings_controller.ex::enable_team_force_2fa |  |  |  |
| plausible | POST | /settings/preferences/name | plausible | lib/plausible_web/templates/settings/preferences.html.heex:8 | lib/plausible_web/controllers/settings_controller.ex::update_name |  |  |  |
| plausible | POST | /settings/preferences/theme | plausible | lib/plausible_web/templates/settings/preferences.html.heex:35 | lib/plausible_web/controllers/settings_controller.ex::update_theme |  |  |  |
| plausible | POST | /settings/security/email | plausible | lib/plausible_web/templates/settings/security.html.heex:12 | lib/plausible_web/controllers/settings_controller.ex::update_email |  |  |  |
| plausible | POST | /settings/security/password | plausible | lib/plausible_web/templates/settings/security.html.heex:65 | lib/plausible_web/controllers/settings_controller.ex::update_password |  |  |  |
| plausible | DELETE | /settings/security/user-sessions/:id | plausible | lib/plausible_web/templates/settings/security.html.heex:137 | lib/plausible_web/controllers/settings_controller.ex::delete_session |  |  |  |
| plausible | DELETE | /settings/guest-sites/:site_id | plausible | lib/plausible_web/templates/settings/guest_sites.html.heex:29 | lib/plausible_web/controllers/settings_controller.ex::leave_guest_site |  |  |  |
| plausible | POST | /settings/api-keys | plausible | lib/plausible_web/templates/settings/new_api_key.html.heex:5 | lib/plausible_web/controllers/settings_controller.ex::create_api_key |  |  |  |
| plausible | DELETE | /settings/api-keys/:id | plausible | lib/plausible_web/templates/settings/api_keys.html.heex:66 | lib/plausible_web/controllers/settings_controller.ex::delete_api_key |  |  |  |
| plausible | DELETE | /settings/connected-apps/:id | plausible | lib/plausible_web/templates/settings/connected_apps.html.heex:51 | lib/plausible_web/controllers/settings_controller.ex::revoke_connected_app |  |  |  |
| plausible | DELETE | /me | plausible | lib/plausible_web/templates/settings/danger_zone.html.heex:29 | lib/plausible_web/controllers/auth_controller.ex::delete_me |  |  |  |
| plausible | POST | /settings/team/general/name | plausible | lib/plausible_web/templates/settings/team_general.html.heex:11 | lib/plausible_web/controllers/settings_controller.ex::update_team_name |  |  |  |
| plausible | POST | /settings/team/leave | plausible | lib/plausible_web/templates/settings/team_general.html.heex:57 | lib/plausible_web/controllers/settings_controller.ex::leave_team |  |  |  |
| plausible | DELETE | /settings/team/delete | plausible | lib/plausible_web/templates/settings/team_danger_zone.html.heex:17 | lib/plausible_web/controllers/settings_controller.ex::delete_team |  |  |  |
| plausible | POST | /billing/change-plan/:new_plan_id | plausible | lib/plausible_web/templates/billing/change_plan_preview.html.heex:89 | lib/plausible_web/controllers/billing_controller.ex::change_plan |  |  |  |
| plausible | GET | /dev/billing/create-subscription-form/:plan_id | plausible | lib/plausible_web/components/billing/billing.ex:353 | test/support/dev/controllers/dev_subscription_controller.ex::create_form |  |  |  |
| plausible | GET | /billing/upgrade-success | plausible | lib/plausible_web/components/billing/billing.ex:372 | lib/plausible_web/controllers/billing_controller.ex::upgrade_success |  |  | the Paddle checkout |
| plausible | POST | /:domain/import/google-analytics/property | plausible | lib/plausible_web/templates/google_analytics/property_form.html.heex:13 | lib/plausible_web/controllers/google_analytics_controller.ex::property |  |  |  |
| plausible | POST | /:domain/settings/google-import | plausible | lib/plausible_web/templates/google_analytics/confirm.html.heex:6 | lib/plausible_web/controllers/google_analytics_controller.ex::import |  |  |  |
| plausible | GET | /:domain/import/google-analytics/property | plausible | lib/plausible_web/controllers/auth_controller.ex:684 | lib/plausible_web/controllers/google_analytics_controller.ex::property_form |  |  |  |
| plausible | POST | /sites/:domain/memberships/invite | plausible | lib/plausible_web/templates/site/membership/invite_member_form.html.heex:12 | lib/plausible_web/controllers/site/membership_controller.ex::invite_member |  |  |  |
| plausible | PUT | /sites/:domain/memberships/u/:id/role/:new_role | plausible | lib/plausible_web/templates/site/settings_people.html.heex:67 | lib/plausible_web/controllers/site/membership_controller.ex::update_role_by_user |  |  |  |
| plausible | PUT | /sites/:domain/memberships/u/:id/role/:new_role | plausible | lib/plausible_web/templates/site/settings_people.html.heex:79 | lib/plausible_web/controllers/site/membership_controller.ex::update_role_by_user |  |  |  |
| plausible | DELETE | /sites/:domain/memberships/u/:id | plausible | lib/plausible_web/templates/site/settings_people.html.heex:91 | lib/plausible_web/controllers/site/membership_controller.ex::remove_member_by_user |  |  |  |
| plausible | DELETE | /sites/:domain/invitations/:invitation_id | plausible | lib/plausible_web/templates/site/settings_people.html.heex:124 | lib/plausible_web/controllers/invitation_controller.ex::remove_invitation |  |  |  |
| plausible | POST | /sites/:domain/make-private | plausible | lib/plausible_web/templates/site/settings_visibility.html.heex:12 | lib/plausible_web/controllers/site_controller.ex::make_private |  |  |  |
| plausible | POST | /sites/:domain/make-public | plausible | lib/plausible_web/templates/site/settings_visibility.html.heex:13 | lib/plausible_web/controllers/site_controller.ex::make_public |  |  |  |
| plausible | PUT | /:domain/settings | plausible | lib/plausible_web/templates/site/settings_general.html.heex:22 | lib/plausible_web/controllers/site_controller.ex::update_settings |  |  |  |
| plausible | DELETE | /:domain/settings/google-search | plausible | lib/plausible_web/templates/site/settings_integrations.html.heex:25 | lib/plausible_web/controllers/site_controller.ex::delete_google_auth |  |  |  |
| plausible | PUT | /:domain/settings/google | plausible | lib/plausible_web/templates/site/settings_integrations.html.heex:55 | lib/plausible_web/controllers/site_controller.ex::update_google_auth |  |  |  |
| plausible | DELETE | /:domain/stats | plausible | lib/plausible_web/templates/site/settings_danger_zone.html.heex:15 | lib/plausible_web/controllers/site_controller.ex::reset_stats |  |  |  |
| plausible | DELETE | /:domain | plausible | lib/plausible_web/templates/site/settings_danger_zone.html.heex:28 | lib/plausible_web/controllers/site_controller.ex::delete_site |  |  |  |
| plausible | DELETE | /:domain/settings/forget-import/:import_id | plausible | lib/plausible_web/live/imports_exports_settings.ex:191 | lib/plausible_web/controllers/site_controller.ex::forget_import |  |  |  |
| plausible | POST | /sites/:domain/weekly-report/disable | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:5 | lib/plausible_web/controllers/site_controller.ex::disable_weekly_report |  |  |  |
| plausible | POST | /sites/:domain/weekly-report/enable | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:6 | lib/plausible_web/controllers/site_controller.ex::enable_weekly_report |  |  |  |
| plausible | DELETE | /sites/:domain/weekly-report/recipients/:recipient | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:7 | lib/plausible_web/controllers/site_controller.ex::remove_weekly_report_recipient |  |  |  |
| plausible | POST | /sites/:domain/weekly-report/recipients | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:10 | lib/plausible_web/controllers/site_controller.ex::add_weekly_report_recipient |  |  |  |
| plausible | POST | /sites/:domain/monthly-report/disable | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:18 | lib/plausible_web/controllers/site_controller.ex::disable_monthly_report |  |  |  |
| plausible | POST | /sites/:domain/monthly-report/enable | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:19 | lib/plausible_web/controllers/site_controller.ex::enable_monthly_report |  |  |  |
| plausible | DELETE | /sites/:domain/monthly-report/recipients/:recipient | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:20 | lib/plausible_web/controllers/site_controller.ex::remove_monthly_report_recipient |  |  |  |
| plausible | POST | /sites/:domain/monthly-report/recipients | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:23 | lib/plausible_web/controllers/site_controller.ex::add_monthly_report_recipient |  |  |  |
| plausible | POST | /sites/:domain/traffic-change-notification/:type/disable | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:130 | lib/plausible_web/controllers/site_controller.ex::disable_traffic_change_notification |  |  |  |
| plausible | POST | /sites/:domain/traffic-change-notification/:type/enable | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:131 | lib/plausible_web/controllers/site_controller.ex::enable_traffic_change_notification |  |  |  |
| plausible | PUT | /sites/:domain/traffic-change-notification/:type | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:145 | lib/plausible_web/controllers/site_controller.ex::update_traffic_change_notification |  |  |  |
| plausible | DELETE | /sites/:domain/traffic-change-notification/:type/recipients/:recipient | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:183 | lib/plausible_web/controllers/site_controller.ex::remove_traffic_change_notification_recipient |  |  |  |
| plausible | POST | /sites/:domain/traffic-change-notification/:type/recipients | plausible | lib/plausible_web/templates/site/settings_email_reports.html.heex:196 | lib/plausible_web/controllers/site_controller.ex::add_traffic_change_notification_recipient |  |  |  |
| plausible | POST | /share/:slug/authenticate | plausible | lib/plausible_web/templates/stats/shared_link_password.html.heex:9 | lib/plausible_web/controllers/stats_controller.ex::authenticate_shared_link |  |  |  |
| plausible | POST | /error_report | plausible | lib/plausible_web/templates/error/server_error.html.heex:50 | lib/plausible_web/controllers/error_report_controller.ex::submit_error_report |  |  |  |
| plausible | GET | /logout | plausible | lib/plausible_web/components/layouts/header.html.heex:119 | lib/plausible_web/controllers/auth_controller.ex::logout |  |  |  |
| plausible | GET | /logout | plausible | extra/lib/plausible_web/templates/sso/provision_notice.html.heex:13 | lib/plausible_web/controllers/auth_controller.ex::logout |  |  |  |
| plausible | GET | /api/system/health/ready | e2e | e2e/playwright.config.ts:77 | lib/plausible_web/controllers/api/system_controller.ex::readiness |  |  |  |
| plausible | GET | /api/health | test/e2e | test/e2e/main.tf:62 | lib/plausible_web/controllers/api/system_controller.ex::readiness |  |  |  |
| plausible | GET | /api/:domain/annotations | assets | assets/js/dashboard/annotations/routeless-annotations-modals.tsx:38 | lib/plausible_web/controllers/api/internal/annotations_controller.ex::index |  |  |  |
| plausible | PATCH | /api/:domain/annotations/:annotation_id | assets | assets/js/dashboard/annotations/routeless-annotations-modals.tsx:74 | lib/plausible_web/controllers/api/internal/annotations_controller.ex::update |  |  |  |
| plausible | POST | /api/:domain/annotations | assets | assets/js/dashboard/annotations/routeless-annotations-modals.tsx:95 | lib/plausible_web/controllers/api/internal/annotations_controller.ex::create |  |  |  |
| plausible | DELETE | /api/:domain/annotations/:annotation_id | assets | assets/js/dashboard/annotations/routeless-annotations-modals.tsx:112 | lib/plausible_web/controllers/api/internal/annotations_controller.ex::delete |  |  |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Google Search Console | GET /webmasters/v3/sites, the verified properties | lib/plausible/google/http.ex:13 |
| google.oauth | POST /oauth2/v4/token, code for tokens | lib/plausible/google/http.ex:41 |
| Google Search Console | POST query of the search terms | lib/plausible/google/http.ex:63 |
| google.oauth | POST /oauth2/v4/token, refresh | lib/plausible/google/http.ex:92 |
| google.analytics | POST of a report request of the import | lib/plausible/google/ga4/http.ex:47 |
| google.analytics | GET /v1beta/accountSummaries | lib/plausible/google/ga4/http.ex:173 |
| google.analytics | GET of one property | lib/plausible/google/ga4/http.ex:201 |
| google.analytics | POST :batchRunReports for the first and last dates | lib/plausible/google/ga4/http.ex:265 |
| google.oauth | redirect to the consent page, for Search Console | lib/plausible/google/api.ex:22 |
| google.oauth | redirect to the consent page, for an import | lib/plausible/google/api.ex:27 |
| paddle | POST preview of a change of plan | lib/plausible/billing/paddle_classic/api.ex:27 |
| paddle | POST change of plan | lib/plausible/billing/paddle_classic/api.ex:54 |
| paddle | POST read of a subscription | lib/plausible/billing/paddle_classic/api.ex:76 |
| paddle | POST read of the invoices | lib/plausible/billing/paddle_classic/api.ex:109 |
| paddle | GET prices by country | lib/plausible/billing/paddle_classic/api.ex:135 |
| paddle | POST list of the plans | lib/plausible/billing/paddle_classic/api.ex:182 |
| paddle | POST list of the modifiers | lib/plausible/billing/paddle_classic/api.ex:222 |
| paddle | POST new price (Billing API) | lib/plausible/billing/paddle_billing/api.ex:64 |
| paddle | PATCH price (Billing API) | lib/plausible/billing/paddle_billing/api.ex:115 |
| paddle | POST new product (Billing API) | lib/plausible/billing/paddle_billing/api.ex:178 |
| paddle | PATCH product (Billing API) | lib/plausible/billing/paddle_billing/api.ex:214 |
| paddle | GET list of the products (Billing API) | lib/plausible/billing/paddle_billing/api.ex:257 |
| paddle | checkout script loaded by the page | lib/plausible_web/components/billing/billing.ex:381 |
| paddle | opening of the checkout | lib/plausible_web/components/billing/billing.ex:376 |
| friendly-captcha | POST /api/v2/captcha/siteverify | lib/plausible_web/captcha.ex:21 |
| gravatar | GET of a picture | lib/plausible_web/controllers/avatar_controller.ex:22 |
| duckduckgo-icons | GET of an icon | lib/plausible_web/plugs/favicon.ex:143 |
| postmark | GET of the bounces and suppressions | lib/plausible/postmark.ex:213 |
| postmark | POST of the suppressions to delete | lib/plausible/postmark.ex:217 |
| SMTP server | message through the configured Bamboo adapter (SMTP, Postmark, Mailgun, Mandrill or Sendgrid) | lib/plausible/mailer.ex:23 |
| aws.s3 | presigned address of an upload | lib/plausible/s3.ex:55 |
| aws.s3 | multipart upload of an export | lib/plausible/s3.ex:89 |
| aws.s3 | presigned address of a download | lib/plausible/s3.ex:105 |
| aws.s3 | HEAD of an export | lib/plausible/exports.ex:146 |
| aws.s3 | DELETE of an export | lib/plausible/exports.ex:181 |
| aws.s3 | read of the uploaded files by ClickHouse, with the s3 table function | lib/plausible/imported/csv_importer.ex:102 |
| Remote persistor | POST of an event | lib/plausible/ingestion/persistor/remote.ex:78 |
| sentry | POST of an error | lib/plausible/sentry/client.ex:17 |
| bunny.net | POST /pullzone/:id/purgeCache | lib/workers/purge_cdn_cache.ex:54 |
| client metadata document | GET of the document of an OAuth client, with a check of the address | lib/plausible/ssrf.ex:87 |
| help-scout | GET of a customer | extra/lib/plausible/help_scout.ex:356 |
| help-scout | POST of the client credentials for a token | extra/lib/plausible/help_scout.ex:496 |
| browserless | POST of the detector | extra/lib/plausible/installation_support/checks/detection.ex:102 |
| browserless | POST of the verifier | extra/lib/plausible/installation_support/checks/verify_installation.ex:124 |
| customer website | GET of the verification page | extra/lib/plausible/auth/sso/domain/verification.ex:121 |
| DNS | TXT lookup | extra/lib/plausible/auth/sso/domain/verification.ex:98 |
| SAML identity provider | redirect with the authentication request | extra/lib/plausible_web/sso/real_saml_adapter.ex:49 |
| DNS | lookup of a host | lib/plausible/dns_lookup.ex:27 |
| maxmind | download of the database | lib/plausible/geo.ex:60 |
| Nolt | link to the feedback board | lib/plausible_web/views/layout_view.ex:33 |
| plausible.io | GET /changes.txt, date of the last change | assets/js/app.js:64 |
| DB-IP | download of the country database | lib/mix/tasks/download_country_database.ex:23 |
| IANA | download of the address registries | lib/mix/tasks/download_ip_registries.ex:29 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgres/users | postgres table | lib/plausible/auth/user.ex:31 | entità | lib/plausible_web/live/register_form.ex, lib/plausible_web/live/reset_password_form.ex, lib/plausible/auth/totp.ex, lib/plausible/auth/auth.ex::delete_user, lib/plausible/auth/email_verification.ex::verify_code, lib/plausible_web/controllers/settings_controller.ex, extra/lib/plausible/auth/sso.ex::provision_user, extra/lib/plausible_web/live/customer_support/user/components/overview.ex | lib/plausible/auth/auth.ex::lookup, lib/plausible/auth/auth.ex::find_user_by |
| postgres/user_sessions | postgres table | lib/plausible/auth/user_session.ex:18 | entità | lib/plausible/auth/user_sessions.ex, lib/workers/clean_user_sessions.ex | lib/plausible/auth/user_sessions.ex::get_by_token, lib/plausible/auth/user_sessions.ex::list_for_user |
| postgres/email_activation_codes | postgres table | lib/plausible/auth/email_activation_code.ex:13 | entità | lib/plausible/auth/email_verification.ex::issue_code, lib/plausible/auth/email_verification.ex::verify_code | lib/plausible/auth/email_verification.ex |
| postgres/totp_recovery_codes | postgres table | lib/plausible/auth/totp/recovery_code.ex:16 | entità | lib/plausible/auth/totp.ex::generate_recovery_codes, lib/plausible/auth/totp.ex::use_recovery_code | lib/plausible/auth/totp.ex::use_recovery_code |
| postgres/api_keys | postgres table | lib/plausible/auth/api_key.ex:41 | entità | lib/plausible/auth/auth.ex::create_stats_api_key, lib/plausible/auth/auth.ex::create_sites_api_key, lib/plausible/auth/auth.ex::delete_api_key | lib/plausible/auth/auth.ex::find_api_key, lib/plausible/auth/auth.ex::find_api_key_for_team_of_site, lib/plausible/auth/auth.ex::list_api_keys |
| postgres/teams | postgres table | lib/plausible/teams/team.ex:48 | entità | lib/plausible/teams.ex, lib/plausible/billing/site_locker.ex, lib/plausible/billing/subscription_state.ex, extra/lib/plausible/auth/sso.ex, extra/lib/plausible_web/live/customer_support/team.ex | lib/plausible/teams.ex::get, lib/workers/check_usage.ex, lib/workers/lock_sites.ex, lib/workers/send_trial_notifications.ex |
| postgres/team_memberships | postgres table | lib/plausible/teams/membership.ex:16 | entità | lib/plausible/teams/invitations.ex::create_team_membership, lib/plausible/teams/memberships/remove.ex, lib/plausible/teams/memberships/leave.ex, lib/plausible/teams/memberships/update_role.ex, lib/plausible/teams.ex | lib/plausible/teams/memberships.ex |
| postgres/team_membership_user_preferences | postgres table | lib/plausible/teams/memberships/user_preference.ex:13 | entità | lib/plausible/teams/memberships.ex | lib/plausible/teams/memberships.ex |
| postgres/guest_memberships | postgres table | lib/plausible/teams/guest_membership.ex:12 | entità | lib/plausible/teams/invitations.ex, lib/plausible/teams/memberships.ex, lib/plausible/teams/sites/transfer.ex | lib/plausible/sites.ex::list_people |
| postgres/team_invitations | postgres table | lib/plausible/teams/invitation.ex:14 | entità | lib/plausible/teams/invitations.ex, lib/workers/clean_invitations.ex | lib/plausible/teams/invitations.ex, lib/plausible_web/live/register_form.ex |
| postgres/guest_invitations | postgres table | lib/plausible/teams/guest_invitation.ex:12 | entità | lib/plausible/teams/invitations.ex::create_guest_invitation, lib/plausible/teams/invitations.ex::remove_guest_invitation | lib/plausible/teams/invitations.ex |
| postgres/team_site_transfers | postgres table | lib/plausible/teams/site_transfer.ex:12 | entità | lib/plausible/teams/sites/transfer.ex, lib/plausible/teams/invitations.ex::remove_site_transfer, lib/workers/clean_invitations.ex | lib/plausible/teams/invitations.ex::pending_site_transfers_for |
| postgres/team_deletion_schedules | postgres table | lib/plausible/team_deletion_schedule.ex:19 | entità | lib/plausible/team_deletion_schedules.ex | lib/plausible/team_deletion_schedules.ex |
| postgres/sites | postgres table | lib/plausible/site.ex:16 | entità | lib/plausible/sites.ex::create, lib/plausible/site/domain.ex, lib/plausible/site/removal.ex::run, lib/plausible/purge.ex::reset!, lib/plausible/props.ex, lib/plausible_web/controllers/site_controller.ex, lib/plausible/billing/feature.ex, extra/lib/plausible/consolidated_view.ex, extra/lib/plausible_web/live/verification.ex | lib/plausible/sites.ex, lib/plausible/site/cache.ex::base_db_query, lib/plausible_web/plugs/authorize_site_access.ex |
| postgres/site_user_preferences | postgres table | lib/plausible/site/user_preference.ex:13 | entità | lib/plausible/sites.ex::set_option | lib/plausible/sites.ex |
| postgres/tracker_script_configuration | postgres table | lib/plausible/site/tracker_script_configuration.ex:24 | entità | lib/plausible_web/tracker.ex::update_script_configuration, lib/plausible_web/tracker.ex::get_or_create_tracker_script_configuration | lib/plausible_web/tracker.ex::get_tracker_script_configuration, lib/plausible_web/tracker.ex::get_tracker_script_configuration_by_id |
| postgres/goals | postgres table | lib/plausible/goal.ex:19 | entità | lib/plausible/goals/goals.ex::create, lib/plausible/goals/goals.ex::update, lib/plausible/goals/goals.ex::delete | lib/plausible/goals/goals.ex::for_site |
| postgres/funnels | postgres table | extra/lib/plausible/funnel.ex:55 | entità | extra/lib/plausible/funnels.ex::create, extra/lib/plausible/funnels.ex::update, extra/lib/plausible/funnels.ex::delete | extra/lib/plausible/funnels.ex::list, extra/lib/plausible/funnels.ex::get |
| postgres/funnel_steps | postgres table | extra/lib/plausible/funnel/step.ex:11 | entità | extra/lib/plausible/funnels.ex::create, lib/plausible/goals/goals.ex::delete | extra/lib/plausible/funnels.ex |
| postgres/segments | postgres table | lib/plausible/segments/segment.ex:15 | entità | lib/plausible/segments/segments.ex::insert_one, lib/plausible/segments/segments.ex::update_one, lib/plausible/segments/segments.ex::delete_one | lib/plausible/segments/segments.ex::get_all_for_site |
| postgres/annotations | postgres table | lib/plausible/annotations/annotation.ex:33 | entità | lib/plausible/annotations/annotations.ex::insert_one, lib/plausible/annotations/annotations.ex::update_one, lib/plausible/annotations/annotations.ex::delete_one | lib/plausible/annotations/annotations.ex::get_all_for_site |
| postgres/shared_links | postgres table | lib/plausible/site/shared_link.ex:10 | entità | lib/plausible/sites.ex::create_shared_link, lib/plausible/sites.ex::update_shared_link, lib/plausible_web/live/shared_link_settings.ex | lib/plausible_web/controllers/stats_controller.ex, lib/plausible_web/plugs/authorize_site_access.ex |
| postgres/shield_rules_ip | postgres table | lib/plausible/shield/ip_rule.ex:11 | entità | lib/plausible/shields.ex::add_ip_rule, lib/plausible/shields.ex::remove_ip_rule | lib/plausible/shields.ex::list_ip_rules, lib/plausible/shield/ip_rule_cache.ex |
| postgres/shield_rules_country | postgres table | lib/plausible/shield/country_rule.ex:11 | entità | lib/plausible/shields.ex::add_country_rule, lib/plausible/shields.ex::remove_country_rule | lib/plausible/shields.ex::list_country_rules, lib/plausible/shield/country_rule_cache.ex |
| postgres/shield_rules_page | postgres table | lib/plausible/shield/page_rule.ex:11 | entità | lib/plausible/shields.ex::add_page_rule, lib/plausible/shields.ex::remove_page_rule | lib/plausible/shields.ex::list_page_rules, lib/plausible/shield/page_rule_cache.ex |
| postgres/shield_rules_hostname | postgres table | lib/plausible/shield/hostname_rule.ex:11 | entità | lib/plausible/shields.ex::add_hostname_rule, lib/plausible/shields.ex::remove_hostname_rule | lib/plausible/shields.ex::list_hostname_rules, lib/plausible/shield/hostname_rule_cache.ex |
| postgres/google_auth | postgres table | lib/plausible/site/google_auth.ex:9 | entità | lib/plausible_web/controllers/auth_controller.ex::google_search_console_callback, lib/plausible/google/api.ex::maybe_refresh_token, lib/plausible_web/controllers/site_controller.ex::update_google_auth, lib/plausible_web/controllers/site_controller.ex::delete_google_auth | lib/plausible/google/api.ex::fetch_stats |
| postgres/site_imports | postgres table | lib/plausible/imported/site_import.ex:18 | entità | lib/plausible/imported/importer.ex, lib/plausible_web/controllers/site_controller.ex::forget_import, lib/plausible/imported.ex | lib/plausible/imported.ex, lib/workers/import_analytics.ex |
| postgres/weekly_reports | postgres table | lib/plausible/site/weekly_report.ex:5 | entità | lib/plausible_web/controllers/site_controller.ex::enable_weekly_report, lib/plausible_web/controllers/site_controller.ex::disable_weekly_report, lib/plausible_web/controllers/unsubscribe_controller.ex::weekly_report | lib/workers/schedule_email_reports.ex, lib/workers/send_email_report.ex |
| postgres/monthly_reports | postgres table | lib/plausible/site/monthly_report.ex:5 | entità | lib/plausible_web/controllers/site_controller.ex::enable_monthly_report, lib/plausible_web/controllers/site_controller.ex::disable_monthly_report, lib/plausible_web/controllers/unsubscribe_controller.ex::monthly_report | lib/workers/schedule_email_reports.ex, lib/workers/send_email_report.ex |
| postgres/spike_notifications | postgres table | lib/plausible/site/traffic_change_notification.ex:9 | entità | lib/plausible_web/controllers/site_controller.ex::enable_traffic_change_notification, lib/plausible_web/controllers/site_controller.ex::update_traffic_change_notification, lib/workers/traffic_change_notifier.ex | lib/workers/traffic_change_notifier.ex::perform |
| postgres/subscriptions | postgres table | lib/plausible/billing/paddle_classic/subscription.ex:28 | entità | lib/plausible/billing/subscription_state.ex::create, lib/plausible/billing/subscription_state.ex::update, lib/plausible/billing/subscription_state.ex::cancel, lib/plausible/billing/subscription_state.ex::record_payment, lib/plausible/teams/billing.ex::change_plan, lib/plausible/billing/billing.ex::create_manual_subscription | lib/plausible/billing/paddle_classic/webhooks.ex |
| postgres/all_subscriptions | postgres view | lib/plausible/billing/subscription.ex:10 | entità |  | lib/plausible/billing/billing.ex, lib/plausible/teams/billing.ex |
| postgres/billing_subscriptions | postgres table | lib/plausible/billing/paddle_billing/subscription.ex:12 | entità | lib/plausible/teams.ex::delete |  |
| postgres/billing_subscription_events | postgres table | lib/plausible/billing/paddle_billing/subscription_event.ex:12 | entità | lib/plausible/teams.ex::delete |  |
| postgres/enterprise_plans | postgres table | lib/plausible/billing/enterprise_plan.ex:18 | entità | extra/lib/plausible_web/live/customer_support/team/components/billing.ex, lib/plausible/billing/billing.ex::create_manual_subscription | lib/plausible/billing/billing.ex::latest_enterprise_plan |
| postgres/sso_integrations | postgres table | extra/lib/plausible/auth/sso/integration.ex:25 | entità | extra/lib/plausible/auth/sso.ex::initiate_saml_integration, extra/lib/plausible/auth/sso.ex::update_integration, extra/lib/plausible/auth/sso.ex::remove_integration | extra/lib/plausible/auth/sso.ex::get_integration |
| postgres/sso_domains | postgres table | extra/lib/plausible/auth/sso/domain.ex:34 | entità | extra/lib/plausible/auth/sso/domains.ex | extra/lib/plausible/auth/sso/domains.ex::lookup, extra/lib/plausible/auth/sso/domains.ex::get |
| postgres/oauth_authorization_codes | postgres table | lib/plausible/oauth/authorization_code.ex:28 | entità | lib/plausible/oauth.ex::create_authorization_code, lib/plausible/oauth.ex::consume_authorization_code | lib/plausible/oauth.ex::consume_authorization_code |
| postgres/oauth_grants | postgres table | lib/plausible/oauth/grant.ex:36 | entità | lib/plausible/oauth.ex::issue_token, lib/plausible/oauth.ex::refresh_token, lib/plausible/oauth.ex::touch_grant, lib/plausible/oauth.ex::revoke_grant, lib/plausible/oauth.ex::revoke_user_grant | lib/plausible/oauth.ex::find_access_token, lib/plausible/oauth.ex::list_grants |
| postgres/plugins_api_tokens | postgres table | lib/plausible/plugins/api/token.ex:22 | entità | lib/plausible/plugins/api/tokens.ex::create, lib/plausible/plugins/api/tokens.ex::delete, lib/plausible/plugins/api/tokens.ex::update_last_seen | lib/plausible/plugins/api/tokens.ex::find, lib/plausible/plugins/api/tokens.ex::list |
| postgres/email_suppressions | postgres table | lib/plausible/email_suppression.ex:25 | entità | lib/plausible/email_suppressions.ex | lib/plausible/email_suppressions.ex::suppressed?, lib/plausible/email_suppressions.ex::list |
| postgres/audit_entries | postgres table | extra/lib/plausible/audit/entry.ex:21 | entità | extra/lib/plausible/audit/entry.ex::persist! | extra/lib/plausible/audit.ex |
| postgres/trial_prospects | postgres table | extra/lib/plausible/customer_support/trial_prospect.ex:11 | entità | extra/lib/plausible/workers/score_trial_prospects.ex | extra/lib/plausible/customer_support/trial_prospects.ex |
| postgres/pending_stats_deletions | postgres table | lib/plausible/pending_stats_deletion.ex:12 | entità | lib/plausible/pending_stats_deletions.ex::store, lib/plausible/pending_stats_deletions.ex::clear | lib/plausible/pending_stats_deletions.ex::list |
| postgres/salts | postgres table without a schema module | lib/plausible/session/salts.ex:86 | entità | lib/plausible/session/salts.ex::rotate | lib/plausible/session/salts.ex::refresh |
| postgres/help_scout_credentials | postgres table without a schema module, token encrypted | extra/lib/plausible/help_scout.ex:499 | entità | extra/lib/plausible/help_scout.ex | extra/lib/plausible/help_scout.ex |
| postgres/help_scout_mappings | postgres table without a schema module | extra/lib/plausible/help_scout.ex:430 | entità | extra/lib/plausible/help_scout.ex::set_customer_mapping, extra/lib/plausible/help_scout.ex::set_conversation_mapping | extra/lib/plausible/help_scout.ex::lookup_customer_mapping, extra/lib/plausible/help_scout.ex::lookup_conversation_mapping |
| postgres/setup_help_emails | postgres table without a schema module, sent e-mails | lib/workers/send_site_setup_emails.ex:114 | entità | lib/workers/send_site_setup_emails.ex | lib/workers/send_site_setup_emails.ex |
| postgres/setup_success_emails | postgres table without a schema module, sent e-mails | lib/workers/send_site_setup_emails.ex:100 | entità | lib/workers/send_site_setup_emails.ex | lib/workers/send_site_setup_emails.ex |
| postgres/create_site_emails | postgres table without a schema module, sent e-mails | lib/workers/send_site_setup_emails.ex:86 | entità | lib/workers/send_site_setup_emails.ex | lib/workers/send_site_setup_emails.ex |
| postgres/check_stats_emails | postgres table without a schema module, sent e-mails | lib/workers/send_check_stats_emails.ex:51 | entità | lib/workers/send_check_stats_emails.ex | lib/workers/send_check_stats_emails.ex |
| postgres/sent_renewal_notifications | postgres table without a schema module, sent e-mails | lib/workers/notify_annual_renewal.ex:80 | entità | lib/workers/notify_annual_renewal.ex | lib/workers/notify_annual_renewal.ex |
| postgres/oban_jobs | queue of Oban in postgres | config/runtime.exs:932 | coda | lib/plausible/exports.ex::schedule_s3_export, lib/plausible/imported/importer.ex, lib/plausible_web/tracker.ex, lib/workers/schedule_email_reports.ex, lib/workers/export_analytics.ex, lib/plausible/imported/csv_importer.ex, extra/lib/plausible/auth/sso/domain/verification/worker.ex | lib/plausible/exports.ex::get_last_export_job, lib/workers/send_email_report.ex, lib/workers/import_analytics.ex |
| postgres/fun_with_flags_toggles | table of the FunWithFlags library | config/config.exs:64 | entità |  | lib/plausible_web/plugs/feature_flag_check_plug.ex, lib/plausible_web/controllers/stats_controller.ex, lib/plausible_web/controllers/oauth/authorize_controller.ex |
| clickhouse/events_v2 | clickhouse table | lib/plausible/clickhouse_event_v2.ex:10 | entità | lib/plausible/event/write_buffer.ex, lib/plausible/ingestion/write_buffer.ex, lib/workers/clickhouse_clean_sites.ex | lib/plausible/stats/query/runner.ex::run, lib/plausible/stats/clickhouse.ex, lib/plausible/stats/current_visitors.ex, lib/plausible/exports.ex, extra/lib/plausible/stats/funnel.ex, extra/lib/plausible/stats/exploration.ex |
| clickhouse/sessions_v2 | clickhouse table | lib/plausible/clickhouse_session_v2.ex:36 | entità | lib/plausible/session/write_buffer.ex, lib/plausible/ingestion/write_buffer.ex, lib/workers/clickhouse_clean_sites.ex | lib/plausible/stats/query/runner.ex::run, lib/plausible/exports.ex |
| clickhouse/imported_visitors | clickhouse table | lib/plausible/imported/visitor.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex, lib/plausible/stats/clickhouse.ex::imported_pageview_counts |
| clickhouse/imported_sources | clickhouse table | lib/plausible/imported/source.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/imported_pages | clickhouse table | lib/plausible/imported/page.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/imported_entry_pages | clickhouse table | lib/plausible/imported/entry_page.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/imported_exit_pages | clickhouse table | lib/plausible/imported/exit_page.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/imported_custom_events | clickhouse table | lib/plausible/imported/custom_event.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/imported_locations | clickhouse table | lib/plausible/imported/location.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/imported_devices | clickhouse table | lib/plausible/imported/device.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/imported_browsers | clickhouse table | lib/plausible/imported/browser.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/imported_operating_systems | clickhouse table | lib/plausible/imported/operating_system.ex:6 | entità | lib/plausible/imported/buffer.ex::insert_all, lib/plausible/imported/csv_importer.ex, lib/plausible/purge.ex::delete_imported_stats! | lib/plausible/stats/imported/imported.ex |
| clickhouse/ingest_counters | clickhouse table | lib/plausible/ingestion/counters/record.ex:10 | entità | lib/plausible/ingestion/counters.ex::handle_cycle, lib/workers/clickhouse_clean_sites.ex |  |
| clickhouse/location_data | clickhouse table with a dictionary | lib/plausible/clickhouse_location_data.ex:11 | entità | lib/plausible/data_migration/locations_sync.ex::run | lib/plausible/stats/filter_suggestions.ex |
| clickhouse/api_request_log | clickhouse table | extra/lib/plausible/api_request_log/entry.ex:30 | entità | extra/lib/plausible/api_request_log/write_buffer.ex |  |
| memory/sessions | in-memory cache, 100 partitions, thirty minutes | lib/plausible/application.ex:59 | entità | lib/plausible/session/cache_store.ex, lib/plausible/session/transfer.ex | lib/plausible/session/cache_store.ex |
| memory/user_agents | in-memory cache, one hour | lib/plausible/application.ex:53 | entità | lib/plausible/ingestion/event.ex | lib/plausible/ingestion/event.ex |
| memory/customer_currency | in-memory cache, one hour | lib/plausible/application.ex:48 | entità | lib/plausible_web/controllers/api/paddle_classic_controller.ex | lib/plausible_web/controllers/api/paddle_classic_controller.ex |
| memory/sites | in-memory cache warmed from postgres | lib/plausible/application.ex:67 | entità | lib/plausible/cache/warmer.ex | lib/plausible/site/gate_keeper.ex |
| memory/shield rules | four in-memory caches warmed from postgres | lib/plausible/application.ex:98 | entità | lib/plausible/cache/warmer.ex | lib/plausible/shields.ex |
| memory/tracker scripts | in-memory cache: ids in the Enterprise Edition, scripts in the Community Edition | lib/plausible/application.ex:170, lib/plausible/application.ex:188 | entità | lib/plausible/cache/warmer.ex, lib/plausible_web/tracker.ex | lib/plausible_web/tracker.ex::get_plausible_main_script |
| memory/consolidated views | in-memory cache (Enterprise Edition) | lib/plausible/application.ex:83 | entità | lib/plausible/cache/warmer.ex | extra/lib/plausible/consolidated_view/cache.ex |
| memory/sampling | in-memory cache (Enterprise Edition) | lib/plausible/application.ex:156 | entità | lib/plausible/cache/warmer.ex | extra/lib/plausible/stats/sampling.ex |
| memory/event buffer | in-memory buffer flushed to clickhouse | lib/plausible/application.ex:212 | coda | lib/plausible/ingestion/persistor/embedded.ex | lib/plausible/ingestion/write_buffer.ex |
| memory/session buffer | in-memory buffer flushed to clickhouse | lib/plausible/application.ex:213 | coda | lib/plausible/session/cache_store.ex | lib/plausible/ingestion/write_buffer.ex |
| s3/exports | S3 bucket S3_EXPORTS_BUCKET | config/runtime.exs:1143 | filesystem | lib/plausible/s3.ex::export_upload_multipart, lib/plausible/exports.ex::delete_s3_export! | lib/plausible/exports.ex::get_s3_export!, lib/plausible/s3.ex::download_url |
| s3/imports | S3 bucket S3_IMPORTS_BUCKET | config/runtime.exs:1144 | filesystem | lib/plausible/s3.ex::import_presign_upload | lib/plausible/imported/csv_importer.ex |
| files/data folder | DATA_DIR | config/runtime.exs:296 | filesystem | lib/workers/export_analytics.ex, lib/plausible_web/live/csv_import.ex, lib/plausible/session/transfer.ex, lib/workers/local_import_analytics_cleaner.ex | lib/plausible/exports.ex::get_local_export, lib/plausible/imported/csv_importer.ex |
| files/geolocation database | .mmdb file | config/runtime.exs:285 | filesystem | lib/mix/tasks/download_country_database.ex::run | lib/plausible/geo.ex::load_db |
| files/compiled tracker | priv/tracker | lib/plausible_web/plugs/tracker_plug.ex:100 | filesystem | tracker/compiler/index.js | lib/plausible_web/plugs/tracker_plug.ex, lib/plausible_web/tracker.ex, extra/lib/plausible/installation_support/checks/detection.ex, extra/lib/plausible/installation_support/checks/verify_installation.ex |
| cookies/session | signed browser cookie with the session token | lib/plausible_web/endpoint.ex:13 | entità | lib/plausible_web/user_auth.ex | lib/plausible_web/plugs/auth_plug.ex |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| config/runtime.exs:21 | CONFIG_DIR | config/runtime.exs:21, rel/overlays/import_extra_config.exs:4 |
|  | EXTRA_CONFIG_PATH | rel/overlays/import_extra_config.exs:6 |
| config/.env.dev, config/.env.ce_dev, config/.env.test, config/.env.load, config/.env.e2e_test, .github/workflows/elixir.yml:129 | BASE_URL | config/runtime.exs:69, e2e/playwright.config.ts:3 |
| config/.env.dev, config/.env.test, config/.env.load, config/.env.e2e_test | SECRET_KEY_BASE | config/runtime.exs:81 |
| config/.env.dev, config/.env.test, config/.env.load, config/.env.e2e_test | TOTP_VAULT_KEY | config/runtime.exs:182 |
|  | TOTP_VAULT_KEY_FALLBACK | config/runtime.exs:206 |
| config/.env.dev, config/.env.ce_dev, config/.env.test, config/.env.ce_test, config/.env.load, config/.env.e2e_test | DATABASE_URL | config/runtime.exs:519 |
| config/.env.dev, config/.env.ce_dev, config/.env.test, config/.env.ce_test, config/.env.load, config/.env.e2e_test | CLICKHOUSE_DATABASE_URL | config/runtime.exs:120 |
| config/.env.ce_dev, config/.env.e2e_test | HTTP_PORT | config/runtime.exs:64 |
|  | PORT | config/runtime.exs:65 |
|  | HTTPS_PORT | config/runtime.exs:67 |
| Dockerfile:90 | LISTEN_IP | config/runtime.exs:51 |
| config/.env.dev, config/.env.test, config/.env.load, config/.env.e2e_test | MAILER_ADAPTER | config/runtime.exs:105 |
|  | PERSISTOR_BACKEND | config/runtime.exs:161 |
|  | PERSISTOR_URL | config/runtime.exs:173 |
| config/.env.dev, config/.env.test, config/.env.load, config/.env.e2e_test | SELFHOST | config/runtime.exs:309 |
| config/.env.dev, config/.env.load, config/.env.e2e_test | DISABLE_CRON | config/runtime.exs:335 |
|  | DISABLE_REGISTRATION | config/runtime.exs:321 |
| config/.env.dev, config/.env.load, config/.env.e2e_test | ADMIN_USER_IDS | config/runtime.exs:95 |
|  | LICENSE_KEY | config/runtime.exs:363 |
|  | SSO_SAML_ADAPTER | config/runtime.exs:366 |
| config/.env.dev, config/.env.test, config/.env.load, config/.env.e2e_test | S3_DISABLED | config/runtime.exs:1080 |
| config/.env.dev, config/.env.test, config/.env.load, config/.env.e2e_test | S3_ENDPOINT | config/runtime.exs:1135 |
|  | BROWSERLESS_ENDPOINT | config/runtime.exs:1064 |
|  | OTLP_ENDPOINT | config/runtime.exs:279 |
|  | DATA_DIR | config/runtime.exs:292 |
| Dockerfile:93 | DEFAULT_DATA_DIR | config/runtime.exs:296 |
| .github/workflows/elixir.yml:18 | PERSISTENT_CACHE_DIR | config/runtime.exs:293 |
| config/.env.test | IP_GEOLOCATION_DB | config/runtime.exs:288 |
| Dockerfile:11, .github/workflows/elixir.yml:36, .github/workflows/elixir.yml:128, e2e/playwright.config.ts:75, Makefile:113 | MIX_ENV | tracker/compiler/index.js:39, mix.exs:12 |
| .github/workflows/elixir.yml:111 | MINIO_HOST_FOR_CLICKHOUSE | lib/plausible/s3.ex:65 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | env | runner | scope | needs | before | in_daodan | from_docs | configured_in | surface | port | port_in | note | interactive | also_in | shell | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | plausible |  |  | . | mix, test, --include, slow, --include, minio, --include, migrations, --max-failures, 1, --warnings-as-errors, --partitions, 6 | ci | dichiarato | .github/workflows/elixir.yml:108 | --include minio --include migrations | Runs the server tests of the Enterprise Edition, one of six partitions. | `{"MIX_ENV": "test", "MINIO_HOST_FOR_CLICKHOUSE": "172.17.0.1"}` | ex_unit | integration | `{"services": [{"name": "postgres", "at": ".github/workflows/elixir.yml:38"}, {"name": "clickhouse", "at": ".github/workflows/elixir.yml:44"}, {"name": "minio", "at": ".github/workflows/elixir.yml:106"}], "tools": [{"name": "erlang and elixir", "at": ".github/workflows/elixir.yml:59"}], "env": [{"name": "MIX_TEST_PARTITION", "at": ".github/workflows/elixir.yml:112"}]}` | `[{"root": ".", "argv": ["npm", "install", "--prefix", "./tracker"], "declared_in": ".github/workflows/elixir.yml:92"}, {"root": ".", "argv": ["npm", "run", "deploy", "--prefix", "./tracker"], "declared_in": ".github/workflows/elixir.yml:94"}, {"root": ".", "argv": ["mix", "deps.get", "--only", "$MIX_ENV"], "declared_in": ".github/workflows/elixir.yml:97"}, {"root": ".", "argv": ["mix", "compile", "--warnings-as-errors", "--all-warnings"], "declared_in": ".github/workflows/elixir.yml:98"}, {"root": ".", "argv": ["mix", "do", "ecto.create,", "ecto.migrate"], "declared_in": ".github/workflows/elixir.yml:103"}, {"root": ".", "argv": ["mix", "run", "-e", "Tzdata.ReleaseUpdater.poll_for_update"], "declared_in": ".github/workflows/elixir.yml:104"}, {"root": ".", "argv": ["make", "minio"], "declared_in": ".github/workflows/elixir.yml:106"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | plausible |  |  | . | mix, test, --include, slow, --include, migrations, --max-failures, 1, --warnings-as-errors, --partitions, 6 | ci | dichiarato | .github/workflows/elixir.yml:115 | --include slow --include migrations | Runs the server tests of the Community Edition, one of six partitions. | `{"MIX_ENV": "ce_test"}` | ex_unit | integration | `{"services": [{"name": "postgres", "at": ".github/workflows/elixir.yml:38"}, {"name": "clickhouse", "at": ".github/workflows/elixir.yml:44"}], "tools": [{"name": "erlang and elixir", "at": ".github/workflows/elixir.yml:59"}], "env": [{"name": "MIX_TEST_PARTITION", "at": ".github/workflows/elixir.yml:118"}]}` | `[{"root": ".", "argv": ["npm", "install", "--prefix", "./tracker"], "declared_in": ".github/workflows/elixir.yml:92"}, {"root": ".", "argv": ["npm", "run", "deploy", "--prefix", "./tracker"], "declared_in": ".github/workflows/elixir.yml:94"}, {"root": ".", "argv": ["mix", "deps.get", "--only", "$MIX_ENV"], "declared_in": ".github/workflows/elixir.yml:97"}, {"root": ".", "argv": ["mix", "compile", "--warnings-as-errors", "--all-warnings"], "declared_in": ".github/workflows/elixir.yml:98"}, {"root": ".", "argv": ["mix", "do", "ecto.create,", "ecto.migrate"], "declared_in": ".github/workflows/elixir.yml:103"}, {"root": ".", "argv": ["mix", "run", "-e", "Tzdata.ReleaseUpdater.poll_for_update"], "declared_in": ".github/workflows/elixir.yml:104"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | plausible |  |  | . | mix, test | project | dichiarato | mix.exs:193 | "clean_clickhouse" | Alias that creates and migrates the databases, runs the tests and empties ClickHouse; the slow, minio and migrations tests are excluded. |  | ex_unit | integration | `{"services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}]}` | `[{"root": ".", "argv": ["make", "postgres"], "declared_in": "Makefile:44"}, {"root": ".", "argv": ["make", "clickhouse"], "declared_in": "Makefile:26"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | plausible |  |  | . | mix, test | project | dichiarato | CONTRIBUTING.md:65 | MIX_ENV=ce_test mix test | Runs the server tests of the Community Edition. | `{"MIX_ENV": "ce_test"}` | ex_unit | integration |  |  | not measured | yes | config/ce_test.exs:3 |  |  |  |  |  |  |  |  |
| tests | plausible | Web app |  | . | mix, test.e2e | project | dichiarato | mix.exs:201 | "test.e2e": [ | Wrapper that builds the assets, migrates and empties the databases and runs the Playwright tests of e2e. |  | playwright | ui | `{"services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}], "commands": [{"name": "mix e2e.setup", "at": "mix.exs:194"}]}` |  | not measured |  |  | web | 8111 | .github/workflows/elixir.yml:129 | The port is the one the workflow gives; locally BASE_URL and HTTP_PORT come from config/.env.e2e_test, whose values were not read. The preferred environment is e2e_test (mix.exs:55). |  |  |  |  |
| tests | plausible | Web app |  | . | mix, test.e2e, --ui | project | dichiarato | CONTRIBUTING.md:74 | mix test.e2e --ui | The same tests in the window of Playwright. |  | playwright | ui |  |  | not measured | yes | mix.exs:201 | web | 8111 | .github/workflows/elixir.yml:129 |  | yes | mix.exs:199 |  |  |
| tests | plausible |  |  | . | make, loadtest-client | project | dichiarato | Makefile:115 | loadtest-client: | Sends load to the ingestion of a running server. |  | k6 | integration | `{"commands": [{"name": "make loadtest-server", "at": "Makefile:111"}], "tools": [{"name": "k6", "at": "Makefile:118"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | plausible |  | Makefile | . | k6, run, test/load/script.js | project | dichiarato | Makefile:118 | k6 run test/load/script.js | Sends events to a running server. |  | k6 | integration | `{"commands": [{"name": "make loadtest-server", "at": "Makefile:111"}], "tools": [{"name": "k6", "at": "Makefile:118"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | assets |  |  | . | npm, run, test, --prefix, ./assets | ci | dichiarato | .github/workflows/node.yml:42 | npm run test --prefix ./assets | Runs the component tests of the dashboard. |  | jest | unit | `{"tools": [{"name": "node", "at": ".github/workflows/node.yml:33"}]}` | `[{"root": ".", "argv": ["npm", "install", "--prefix", "./assets"], "declared_in": ".github/workflows/node.yml:36"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | assets |  |  | assets | jest | project | dichiarato | assets/package.json:6 | TZ=UTC jest | Runs the component tests of the dashboard. | `{"TZ": "UTC"}` | jest | unit |  | `[{"root": ".", "argv": ["npm", "install", "--prefix", "assets"], "declared_in": "Makefile:17"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | e2e | Dashboard |  | . | npm, --prefix, ./e2e, test, --, --shard=${{ matrix.shardIndex }}/${{ matrix.shardTotal }}, --reporter=blob | ci | dichiarato | .github/workflows/elixir.yml:235 | npm --prefix ./e2e test | Runs one of two shards of the end-to-end tests; Playwright starts the server. | `{"MIX_ENV": "e2e_test", "BASE_URL": "http://localhost:8111"}` | playwright | ui | `{"services": [{"name": "postgres", "at": ".github/workflows/elixir.yml:131"}, {"name": "clickhouse", "at": ".github/workflows/elixir.yml:137"}], "env": [{"name": "BASE_URL", "at": ".github/workflows/elixir.yml:129"}], "tools": [{"name": "erlang and elixir", "at": ".github/workflows/elixir.yml:158"}]}` | `[{"root": ".", "argv": ["npm", "install", "--prefix", "./tracker"], "declared_in": ".github/workflows/elixir.yml:204"}, {"root": ".", "argv": ["npm", "run", "deploy", "--prefix", "./tracker"], "declared_in": ".github/workflows/elixir.yml:206"}, {"root": ".", "argv": ["mix", "deps.get", "--only", "$MIX_ENV"], "declared_in": ".github/workflows/elixir.yml:208"}, {"root": ".", "argv": ["mix", "compile", "--warnings-as-errors", "--all-warnings"], "declared_in": ".github/workflows/elixir.yml:209"}, {"root": ".", "argv": ["npm", "install", "--prefix", "./assets"], "declared_in": ".github/workflows/elixir.yml:210"}, {"root": ".", "argv": ["mix", "assets.deploy"], "declared_in": ".github/workflows/elixir.yml:211"}, {"root": ".", "argv": ["mix", "do", "ecto.create,", "ecto.migrate"], "declared_in": ".github/workflows/elixir.yml:216"}, {"root": ".", "argv": ["mix", "download_country_database"], "declared_in": ".github/workflows/elixir.yml:217"}, {"root": ".", "argv": ["mix", "run", "-e", "Tzdata.ReleaseUpdater.poll_for_update"], "declared_in": ".github/workflows/elixir.yml:218"}, {"root": ".", "argv": ["npm", "--prefix", "./e2e", "ci"], "declared_in": ".github/workflows/elixir.yml:221"}, {"root": "e2e", "argv": ["npx", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/elixir.yml:232"}]` | not measured |  |  | web | 8111 | .github/workflows/elixir.yml:129 |  |  |  | yes | plausible, assets |
| tests | e2e | Dashboard |  | e2e | npx, playwright, test | project | dichiarato | e2e/package.json:8 | npx playwright test | Runs the end-to-end tests; Playwright starts mix phx.server with MIX_ENV=e2e_test. |  | playwright | ui | `{"env": [{"name": "BASE_URL", "at": "e2e/playwright.config.ts:3"}]}` |  | not measured |  |  | web | 8111 | .github/workflows/elixir.yml:129 | The port is the one the workflow gives. |  |  |  | plausible, assets |
| tests | tracker | Tracker |  | . | npm, --prefix, ./tracker, test, --, --shard=${{ matrix.shardIndex }}/${{ matrix.shardTotal }}, --reporter=blob | ci | dichiarato | .github/workflows/tracker.yml:41 | npm --prefix ./tracker test | Runs one of four shards of the tracker tests in three browsers. |  | playwright | ui | `{"tools": [{"name": "mcr.microsoft.com/playwright:v1.56.1-noble", "at": ".github/workflows/tracker.yml:22"}, {"name": "node 24.22.1", "at": ".github/workflows/tracker.yml:35"}]}` | `[{"root": ".", "argv": ["npm", "--prefix", "./tracker", "ci"], "declared_in": ".github/workflows/tracker.yml:39"}]` | not measured |  |  | web | 3000 | tracker/playwright.config.ts:48 |  |  |  | yes |  |
| tests | tracker | Tracker |  | tracker | npx, playwright, test | project | dichiarato | tracker/package.json:9 | "test": "npx playwright test" | Runs the tracker tests against the fixture pages of a local server. |  | playwright | ui |  |  | not measured |  |  | web | 3000 | tracker/playwright.config.ts:48 |  |  | tracker/package.json:10 |  |  |
| starts | plausible | Web app |  | . | make, server | project | dichiarato | Makefile:21 | server: ## Start the web server | Starts the server with its watchers of assets and tracker. |  |  |  | `{"services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}], "commands": [{"name": "make install", "at": "Makefile:12"}]}` |  | not measured |  |  | web | 8000 | config/runtime.exs:65 |  |  |  |  |  |
| starts | plausible | Web app | Makefile | . | mix, phx.server | project | dichiarato | Makefile:22 | mix phx.server | Starts the development server. |  |  |  | `{"services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}]}` | `[{"root": ".", "argv": ["make", "install"], "declared_in": "Makefile:12"}]` | not measured |  |  | web | 8000 | config/runtime.exs:65 |  |  |  |  |  |
| starts | plausible | Dashboard | Makefile | . | mix, phx.server | project | dichiarato | Makefile:22 | mix phx.server | The server serves the dashboard at the domain of a site, with esbuild watching its sources. |  |  |  | `{"services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}]}` |  | not measured |  |  | web | 8000 | config/runtime.exs:65 |  |  |  |  |  |
| starts | plausible | Customer support panel | Makefile | . | mix, phx.server | project | dichiarato | Makefile:22 | mix phx.server | The server serves the panel at /cs in the Enterprise Edition, to the users of ADMIN_USER_IDS. |  |  |  | `{"services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}], "env": [{"name": "ADMIN_USER_IDS", "at": "config/runtime.exs:95"}]}` |  | not measured |  |  | web | 8000 | config/runtime.exs:65 |  |  |  |  |  |
| starts | plausible | Web app |  | . | make, server | project | dichiarato | CONTRIBUTING.md:63 | MIX_ENV=ce_dev make server | Starts the Community Edition for development. | `{"MIX_ENV": "ce_dev"}` |  |  |  |  | not measured | yes | config/ce_dev.exs:3 | web |  |  | HTTP_PORT is in config/.env.ce_dev, whose value was not read. |  |  |  |  |
| starts | plausible | Web app |  | . | mix, phx.server | project | dichiarato | e2e/playwright.config.ts:74 | command: 'mix phx.server' | Server that Playwright starts for the end-to-end tests. | `{"MIX_ENV": "e2e_test"}` |  |  | `{"env": [{"name": "BASE_URL", "at": "e2e/playwright.config.ts:3"}], "services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}]}` |  | not measured |  |  | web | 8111 | .github/workflows/elixir.yml:129 |  |  |  |  |  |
| starts | plausible |  |  | . | make, loadtest-server | project | dichiarato | Makefile:111 | loadtest-server: | Starts the server for a load test. |  |  |  |  |  | not measured |  |  |  | 8000 | config/runtime.exs:65 |  |  |  |  |  |
| starts | plausible |  | Makefile | . | iex, -S, mix, do, phx.digest, +, phx.server | project | dichiarato | Makefile:113 | iex -S mix do phx.digest + phx.server | Starts the server in the load environment, inside a console. | `{"MIX_ENV": "load", "ERL_FLAGS": "-emu_type lcnt +Mdai max"}` |  |  |  |  | not measured |  |  |  | 8000 | config/runtime.exs:65 |  | yes |  |  |  |
| starts | plausible | Web app |  | . | /entrypoint.sh, run | project | dichiarato | Dockerfile:91 | ENTRYPOINT ["/entrypoint.sh"] | Starts the release inside its container image; the word run is the CMD of line 95. |  |  |  | `{"services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}], "env": [{"name": "BASE_URL", "at": "config/runtime.exs:69"}, {"name": "SECRET_KEY_BASE", "at": "config/runtime.exs:81"}]}` |  | not measured |  |  | web | 8000 | Dockerfile:92 |  |  |  |  |  |
| starts | plausible |  | rel/docker-entrypoint.sh | /app | /app/bin/plausible, start | project | dichiarato | rel/docker-entrypoint.sh:5 | exec /app/bin/plausible start | Starts the release. |  |  |  |  |  | not measured |  |  |  | 8000 | Dockerfile:92 |  |  |  |  |  |
| starts | tracker | Tracker |  | tracker | node, test/support/server.js | project | dichiarato | tracker/package.json:11 | node test/support/server.js | Serves the fixture pages that load the tracker script. |  |  |  |  | `[{"root": ".", "argv": ["npm", "install", "--prefix", "tracker"], "declared_in": "Makefile:18"}]` | not measured |  |  | web | 3000 | tracker/playwright.config.ts:48 |  |  |  |  |  |
| builds | plausible |  |  | . | mix, compile, --warnings-as-errors, --all-warnings | ci | dichiarato | .github/workflows/elixir.yml:98 | mix compile --warnings-as-errors | Compiles the server. |  |  |  |  | `[{"root": ".", "argv": ["mix", "deps.get", "--only", "$MIX_ENV"], "declared_in": ".github/workflows/elixir.yml:97"}]` | not measured |  |  |  |  |  |  |  | .github/workflows/elixir.yml:209, .github/workflows/elixir.yml:305 |  |  |
| builds | plausible |  |  | . | mix, assets.deploy | ci | dichiarato | .github/workflows/elixir.yml:211 | mix assets.deploy | Builds and digests the assets. |  |  |  |  | `[{"root": ".", "argv": ["npm", "install", "--prefix", "./assets"], "declared_in": ".github/workflows/elixir.yml:210"}]` | not measured |  |  |  |  |  |  |  |  |  | assets |
| builds | plausible |  |  | . | mix, assets.deploy | project | dichiarato | mix.exs:218 | "assets.deploy": [ | Alias that builds the styles and the scripts, minified, and digests them. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | Dockerfile:56 |  | assets |
| builds | plausible |  |  | . | mix, assets.build | project | dichiarato | mix.exs:213 | "assets.build": [ | Alias that builds the styles and the scripts. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | assets |
| builds | plausible |  |  | . | mix, phx.digest, priv/static | project | dichiarato | Dockerfile:57 | mix phx.digest priv/static | Digests the static files. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | plausible |  |  | . | mix, release, plausible | project | dichiarato | Dockerfile:63 | mix release plausible | Builds the release of the server. |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "deploy", "--prefix", "./tracker"], "declared_in": "Dockerfile:55"}, {"root": ".", "argv": ["mix", "assets.deploy"], "declared_in": "Dockerfile:56"}, {"root": ".", "argv": ["mix", "phx.digest", "priv/static"], "declared_in": "Dockerfile:57"}, {"root": ".", "argv": ["mix", "download_country_database"], "declared_in": "Dockerfile:58"}, {"root": ".", "argv": ["mix", "sentry.package_source_code"], "declared_in": "Dockerfile:59"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | plausible |  |  | . | mix, sentry.package_source_code | project | dichiarato | Dockerfile:59 | mix sentry.package_source_code | Packages the sources for the error log. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | plausible |  |  | . | mix, docs | ci | dichiarato | .github/workflows/publish-docs.yml:53 | mix docs | Builds the documentation of the code. |  |  |  |  | `[{"root": ".", "argv": ["mix", "deps.get"], "declared_in": ".github/workflows/publish-docs.yml:50"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | tracker |  |  | . | npm, run, deploy, --prefix, ./tracker | ci | dichiarato | .github/workflows/node.yml:46 | npm run deploy --prefix ./tracker | Compiles the tracker variants into priv/tracker. |  |  |  |  | `[{"root": ".", "argv": ["npm", "install", "--prefix", "./tracker"], "declared_in": ".github/workflows/node.yml:37"}]` | not measured |  |  |  |  |  |  |  | .github/workflows/elixir.yml:94, .github/workflows/elixir.yml:206 |  |  |
| builds | tracker |  |  | tracker | node, compile.js | project | dichiarato | tracker/package.json:8 | "deploy": "node compile.js" | Compiles the tracker variants. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | tracker |  |  | . | npm, run, deploy, --prefix, ./tracker | project | dichiarato | Dockerfile:55 | npm run deploy --prefix ./tracker | Compiles the tracker variants for the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | tracker |  | Makefile | . | npm, run, deploy, --prefix, tracker | project | dichiarato | Makefile:19 | npm run deploy --prefix tracker | Compiles the tracker variants at the installation. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | tracker |  | config/dev.exs | tracker | npm, run, deploy | project | dichiarato | config/dev.exs:16 | "deploy" | Watcher of the development server that compiles the tracker once at start. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | tracker |  |  | master-branch/tracker | node, compile.js, --suffix, master | ci | dichiarato | .github/workflows/tracker-script-update.yml:87 | node compile.js --suffix master | Compiles the variants of the main branch, to compare the sizes. |  |  |  |  | `[{"root": "master-branch/tracker", "argv": ["npm", "install"], "declared_in": ".github/workflows/tracker-script-update.yml:86"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | tracker |  |  | tracker | node, compile.js, --suffix, pr | ci | dichiarato | .github/workflows/tracker-script-update.yml:92 | node compile.js --suffix pr | Compiles the variants of the pull request, to compare the sizes. |  |  |  |  | `[{"root": "tracker", "argv": ["npm", "install"], "declared_in": ".github/workflows/tracker-script-update.yml:91"}]` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, install | project | dichiarato | Makefile:12 | install: ## Run the initial setup | Installs the dependencies, creates and migrates the databases, downloads the country database and compiles the tracker. |  |  |  | `{"services": [{"name": "postgres", "at": "Makefile:44"}, {"name": "clickhouse", "at": "Makefile:26"}]}` |  | not measured |  |  |  |  |  |  |  |  |  | plausible, assets, tracker |
| prepares | plausible |  | Makefile | . | mix, deps.get | project | dichiarato | Makefile:13 | mix deps.get | Installs the Elixir dependencies. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | mix, ecto.create | project | dichiarato | Makefile:14 | mix ecto.create | Creates both databases. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | mix, ecto.migrate | project | dichiarato | Makefile:15 | mix ecto.migrate | Migrates both databases. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | mix, download_country_database | project | dichiarato | Makefile:16 | mix download_country_database | Downloads the country database. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | Dockerfile:58 |  |  |
| prepares | assets |  | Makefile | . | npm, install, --prefix, assets | project | dichiarato | Makefile:17 | npm install --prefix assets | Installs the dependencies of the dashboard. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | tracker |  | Makefile | . | npm, install, --prefix, tracker | project | dichiarato | Makefile:18 | npm install --prefix tracker | Installs the dependencies of the tracker. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | mix, setup | project | dichiarato | mix.exs:190 | setup: ["deps.get" | Alias that installs the dependencies, sets up the databases with seeds and builds the assets. |  |  |  | `{"services": [{"name": "postgres", "at": "config/runtime.exs:519"}, {"name": "clickhouse", "at": "config/runtime.exs:120"}]}` |  | not measured |  |  |  |  |  |  |  |  |  | plausible, assets |
| prepares | plausible |  |  | . | mix, ecto.setup | project | dichiarato | mix.exs:191 | "ecto.setup": ["ecto.create" | Alias that creates, migrates and seeds the databases. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | mix, ecto.reset | project | dichiarato | mix.exs:192 | "ecto.reset": ["ecto.drop" | Alias that drops the databases and sets them up again. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | mix, run, priv/repo/seeds.exs | project | dichiarato | CONTRIBUTING.md:29 | mix run priv/repo/seeds.exs | Creates accounts, sites and statistics for a local run. |  |  |  |  |  | not measured | yes | mix.exs:191 |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, install | project | dichiarato | CONTRIBUTING.md:61 | MIX_ENV=ce_dev make install | Initial setup of the Community Edition. | `{"MIX_ENV": "ce_dev"}` |  |  |  |  | not measured | yes | config/ce_dev.exs:3 |  |  |  |  |  |  |  | plausible, assets, tracker |
| prepares | plausible |  |  | . | mix, assets.setup | project | dichiarato | mix.exs:211 | tailwind.install --if-missing | Alias that downloads the tailwind and esbuild binaries. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | mix, e2e.setup | project | dichiarato | mix.exs:194 | "e2e.setup": [ | Alias that installs the dependencies and the browser of the end-to-end tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | e2e |
| prepares | e2e |  | mix.exs | . | npm, install, --prefix, ./e2e | project | dichiarato | mix.exs:195 | npm install --prefix ./e2e | Installs the dependencies of the end-to-end tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | e2e |  | mix.exs | . | npm, exec, playwright, install, --with-deps, chromium, --prefix, ./e2e | project | dichiarato | mix.exs:196 | npm exec playwright install --with-deps chromium | Installs the browser of the end-to-end tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | mix, deps.get, --only, $MIX_ENV | ci | dichiarato | .github/workflows/elixir.yml:97 | mix deps.get --only $MIX_ENV | Installs the Elixir dependencies of one environment. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/elixir.yml:208 | yes |  |
| prepares | plausible |  |  | . | mix, deps.get | ci | dichiarato | .github/workflows/elixir.yml:304 | mix deps.get | Installs the Elixir dependencies. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/hex-audit.yml:37, .github/workflows/iana-registry-check.yml:29, .github/workflows/publish-docs.yml:50 |  |  |
| prepares | plausible |  |  | . | mix, do, ecto.create,, ecto.migrate | ci | dichiarato | .github/workflows/elixir.yml:103 | mix do ecto.create, ecto.migrate | Creates and migrates both databases. |  |  |  | `{"services": [{"name": "postgres", "at": ".github/workflows/elixir.yml:38"}, {"name": "clickhouse", "at": ".github/workflows/elixir.yml:44"}]}` |  | not measured |  |  |  |  |  |  |  | .github/workflows/elixir.yml:216 |  |  |
| prepares | plausible |  |  | . | mix, run, -e, Tzdata.ReleaseUpdater.poll_for_update | ci | dichiarato | .github/workflows/elixir.yml:104 | Tzdata.ReleaseUpdater.poll_for_update | Updates the time zone data. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/elixir.yml:218 |  |  |
| prepares | plausible |  |  | . | mix, download_country_database | ci | dichiarato | .github/workflows/elixir.yml:217 | mix download_country_database | Downloads the country database. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, minio | ci | dichiarato | .github/workflows/elixir.yml:106 | make minio | Starts the object storage of the tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | assets |  |  | . | npm, install, --prefix, ./assets | ci | dichiarato | .github/workflows/node.yml:36 | npm install --prefix ./assets | Installs the dependencies of the dashboard. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/elixir.yml:210 |  |  |
| prepares | tracker |  |  | . | npm, install, --prefix, ./tracker | ci | dichiarato | .github/workflows/node.yml:37 | npm install --prefix ./tracker | Installs the dependencies of the tracker. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/elixir.yml:92, .github/workflows/elixir.yml:204 |  |  |
| prepares | tracker |  |  | . | npm, --prefix, ./tracker, ci | ci | dichiarato | .github/workflows/tracker.yml:39 | npm --prefix ./tracker ci | Installs the locked dependencies of the tracker. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/tracker.yml:64 |  |  |
| prepares | tracker |  |  | . | npm, install, --prefix, tracker | ci | dichiarato | .github/workflows/tracker-script-npm-release.yml:35 | npm install --prefix tracker | Installs the dependencies of the tracker before a release. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | assets |  |  | . | npm, run, generate-types, --prefix, ./assets, &&, git, diff, --exit-code, --, ./assets/js/types | ci | dichiarato | .github/workflows/node.yml:38 | npm run generate-types --prefix ./assets | Generates the types of the query from the schema and checks that they are committed. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |
| prepares | assets |  |  | assets | npm, run, generate-types | project | dichiarato | assets/package.json:13 | "generate-types": "json2ts | Generates the types of the query from the schema of the server. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | e2e |  |  | . | npm, --prefix, ./e2e, ci | ci | dichiarato | .github/workflows/elixir.yml:221 | npm --prefix ./e2e ci | Installs the locked dependencies of the end-to-end tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/elixir.yml:260 |  |  |
| prepares | e2e |  |  | e2e | npx, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/elixir.yml:232 | npx playwright install --with-deps chromium | Installs the browser of the end-to-end tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | test/e2e |  |  | test/e2e | terraform, init | ci | dichiarato | .github/workflows/terraform-e2e.yml:51 | terraform init | Initialises the Terraform workspace. |  |  |  | `{"tools": [{"name": "terraform", "at": ".github/workflows/terraform-e2e.yml:41"}], "env": [{"name": "TF_CLOUD_ORGANIZATION", "at": ".github/workflows/terraform-e2e.yml:30"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | mix, local.hex, --force, &&, mix, local.rebar, --force, &&, mix, deps.get, --only, ${MIX_ENV}, &&, mix, deps.compile | project | dichiarato | Dockerfile:38 | mix local.hex --force | Installs and compiles the Elixir dependencies in the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |
| prepares | plausible |  |  | . | npm, install, --prefix, ./assets, &&, npm, install, --prefix, ./tracker | project | dichiarato | Dockerfile:46 | npm install --prefix ./assets | Installs the JavaScript dependencies in the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes | assets, tracker |
| prepares | plausible |  |  | . | make, postgres | project | dichiarato | Makefile:44 | postgres: ## Start a container | Starts a Postgres container. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | docker, run, $(PG_FLAGS), --volume=plausible_db:/var/lib/postgresql/docker, postgres:latest | project | dichiarato | Makefile:45 | postgres:latest | Starts a Postgres container. |  |  |  |  |  | not measured |  |  |  |  |  | PG_FLAGS, on line 42, holds a password. |  |  |  |  |
| prepares | plausible |  |  | . | make, postgres-prod | project | dichiarato | Makefile:50 | postgres-prod: | Starts a Postgres container of the version of production. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | docker, run, $(PG_FLAGS), --volume=plausible_db_prod:/var/lib/postgresql/docker, postgres:18 | project | dichiarato | Makefile:51 | postgres:18 | Starts a Postgres 18 container. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, clickhouse | project | dichiarato | Makefile:26 | clickhouse: ## Start a container | Starts a ClickHouse container. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, clickhouse-prod | project | dichiarato | Makefile:32 | clickhouse-prod: | Starts a ClickHouse container of the version of production. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | docker, run, $(CH_FLAGS), --volume=plausible_clickhouse_prod:/var/lib/clickhouse, clickhouse/clickhouse-server:25.11.5.8-alpine | project | dichiarato | Makefile:33 | clickhouse-server:25.11.5.8-alpine | Starts a ClickHouse 25.11 container. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, clickhouse-postgres-remote | project | dichiarato | Makefile:38 | clickhouse-postgres-remote: | Creates in ClickHouse a database that reads Postgres. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, browserless | project | dichiarato | Makefile:56 | browserless: | Starts a headless browser container. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, minio | project | dichiarato | Makefile:59 | minio: ## Start a transient container | Starts an object storage container and creates its buckets. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | docker, run, -d, --rm, -p, 10000:10000, -p, 10001:10001, --name, plausible_minio, pgsty/minio:RELEASE.2026-08-04T00-00-00Z@sha256:b6bfe7239bfc83fb90d31612d9704d86039dd714f7904b3f1ad68f211e602372, server, /data, --address, :10000, --console-address, :10001 | project | dichiarato | Makefile:60 | --name plausible_minio | Starts the object storage. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | docker, exec, plausible_minio, sh, -c, mc mb local/dev-exports && mc ilm add --expiry-days 7 local/dev-exports | project | dichiarato | Makefile:62 | local/dev-exports | Creates the bucket of the development exports. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | docker, exec, plausible_minio, sh, -c, mc mb local/dev-imports && mc ilm add --expiry-days 7 local/dev-imports | project | dichiarato | Makefile:63 | local/dev-imports | Creates the bucket of the development imports. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | docker, exec, plausible_minio, sh, -c, mc mb local/test-exports && mc ilm add --expiry-days 7 local/test-exports | project | dichiarato | Makefile:64 | local/test-exports | Creates the bucket of the test exports. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | Makefile | . | docker, exec, plausible_minio, sh, -c, mc mb local/test-imports && mc ilm add --expiry-days 7 local/test-imports | project | dichiarato | Makefile:65 | local/test-imports | Creates the bucket of the test imports. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, sso | project | dichiarato | Makefile:71 | sso: | Starts a SAML identity provider; it takes the parameter integration_id. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  |  | . | make, mock-dns | project | dichiarato | Makefile:107 | mock-dns: | Starts a name server that answers the verification of an SSO domain; it takes the parameter domain_id. |  |  |  | `{"files": [{"name": "extra/fixture/Corefile.template", "at": "Makefile:103"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | plausible |  | rel/overlays/createdb.sh | /app | /app/bin/plausible, eval, Plausible.Release.createdb | project | dichiarato | rel/overlays/createdb.sh:7 | eval Plausible.Release.createdb | Creates the databases from the release. |  |  |  |  |  | not measured |  |  |  |  |  | The script writes the folder as ${BIN_DIR}. |  |  |  |  |
| prepares | plausible |  | rel/overlays/migrate.sh | /app | /app/bin/plausible, eval, Plausible.Release.interweave_migrate | project | dichiarato | rel/overlays/migrate.sh:6 | eval Plausible.Release.interweave_migrate | Migrates the databases from the release. |  |  |  |  |  | not measured |  |  |  |  |  | The script writes the folder as ${BIN_DIR}. |  |  |  |  |
| prepares | plausible |  | rel/overlays/seed.sh | /app | /app/bin/plausible, eval, Plausible.Release.seed | project | dichiarato | rel/overlays/seed.sh:5 | eval Plausible.Release.seed | Seeds the databases from the release. |  |  |  |  |  | not measured |  |  |  |  |  | The script writes the folder as ${BIN_DIR}. |  |  |  |  |
| prepares | plausible |  |  | . | mix, send_pageview | project | dichiarato | CONTRIBUTING.md:39 | mix send_pageview | Sends a fake pageview to the running server. |  |  |  |  |  | not measured | yes | lib/mix/tasks/send_pageview.ex:37 |  |  |  |  |  |  |  |  |
| debug | plausible | Web app |  | . | mix, test.e2e, --debug, segments.spec.ts | project | dichiarato | mix.exs:200 | mix test.e2e --debug segments.spec.ts | Runs one end-to-end test in the Playwright debugger; a comment of the alias writes it. |  |  |  |  |  | not measured | yes | mix.exs:201 | web |  |  |  | yes |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | whole_system | before | port | port_in | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | . | make, server | proposal | proposto | Starts the databases, prepares them and starts the server. | No file starts the databases and the server together; the server needs both databases and the installation first. | yes | `[{"root": ".", "argv": ["make", "postgres"], "declared_in": "Makefile:44"}, {"root": ".", "argv": ["make", "clickhouse"], "declared_in": "Makefile:26"}, {"root": ".", "argv": ["make", "install"], "declared_in": "Makefile:12"}]` | 8000 | config/runtime.exs:65 | Makefile:21, Makefile:26, Makefile:44, Makefile:12, config/runtime.exs:65 | not measured |
| debug | tracker | tracker | node, --inspect, test/support/server.js | proposal | proposto | Starts the server of the fixture pages with the inspector. | The server is started with node, whose documented way to attach a debugger is --inspect. |  |  |  |  | tracker/package.json:11 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MIX_ENV | Environment and edition of the build: dev, test, prod and load are the Enterprise Edition, ce, ce_dev and ce_test the Community Edition, e2e_test the end-to-end tests. | no | plausible, tracker | tests, starts, builds, prepares, release | mix.exs:12, tracker/compiler/index.js:39 | no | Dockerfile:11 | `[{"where": "dockerfile", "at": "Dockerfile:14", "how": "reference"}, {"where": "ci", "at": ".github/workflows/elixir.yml:36", "how": "literal"}, {"where": "ci", "at": ".github/workflows/elixir.yml:128", "how": "literal"}, {"where": "ci", "at": ".github/workflows/elixir.yml:276", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build-private-images-ghcr.yml:57", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build-public-images-ghcr.yml:62", "how": "literal"}, {"where": "script", "at": "Makefile:113", "how": "literal"}, {"where": "script", "at": "e2e/playwright.config.ts:75", "how": "literal"}]` |  |
| MIX_TEST_PARTITION | Number of the partition, read by mix test with --partitions. | no | plausible | tests | .github/workflows/elixir.yml:108 | no |  | `[{"where": "ci", "at": ".github/workflows/elixir.yml:112", "how": "variable"}, {"where": "ci", "at": ".github/workflows/elixir.yml:118", "how": "variable"}]` | partitions of the tests |
| CACHE_VERSION | Version of the caches of the workflow. | no |  | tests | .github/workflows/elixir.yml:75 | no |  | `[{"where": "ci", "at": ".github/workflows/elixir.yml:17", "how": "literal"}]` |  |
| CONFIG_DIR | Folder of files, one per variable, that win over the environment. | no | plausible | starts, release | config/runtime.exs:21, rel/overlays/import_extra_config.exs:4 | no | rel/overlays/import_extra_config.exs:4 |  |  |
| EXTRA_CONFIG_PATH | Configuration file the release imports. | no | plausible | starts, release | rel/overlays/import_extra_config.exs:6 | no |  |  | extra configuration of the operator |
| LOG_FORMAT | Format of the log, standard or json. | no | plausible | starts | config/runtime.exs:24 | no | config/runtime.exs:24 |  |  |
| LOG_LEVEL | Level of the log. | no | plausible | starts, tests | config/runtime.exs:30 | no | config/runtime.exs:26 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| LISTEN_IP | Address the server listens on. | no | plausible | starts | config/runtime.exs:51 | no | config/runtime.exs:51 | `[{"where": "dockerfile", "at": "Dockerfile:90", "how": "literal"}]` |  |
| HTTP_PORT | HTTP port; PORT is used without it. | no | plausible | starts, tests | config/runtime.exs:64 | no | config/runtime.exs:65 | `[{"where": "env file", "at": "config/.env.ce_dev", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` |  |
| PORT | HTTP port where HTTP_PORT is not set. | no | plausible | starts | config/runtime.exs:65 | no | config/runtime.exs:65 |  |  |
| HTTPS_PORT | HTTPS port of the Community Edition. | no | plausible | starts | config/runtime.exs:67 | no |  |  | automatic HTTPS of the Community Edition |
| BASE_URL | Public address of the server; in production (prod, ce) no file gives it and the start stops without it. | no | plausible, e2e | starts, tests, prepares | config/runtime.exs:69, e2e/playwright.config.ts:3 | yes |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.ce_dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}, {"where": "ci", "at": ".github/workflows/elixir.yml:129", "how": "literal"}]` |  |
| SECRET_KEY_BASE | Key that signs sessions and tokens; in production (prod, ce) no file gives it and the start stops without it. | yes | plausible | starts, tests, prepares | config/runtime.exs:81 | yes |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| ADMIN_USER_IDS | Ids of the super admins. | no | plausible | starts | config/runtime.exs:95 | no | config/runtime.exs:95 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` | customer support panel and feature flags |
| ENVIRONMENT | Name of the environment, for the error log and for the sandbox of the payments. | no | plausible | starts, tests | config/runtime.exs:104 | no | config/runtime.exs:104 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| MAILER_ADAPTER | Adapter of outgoing e-mail. | no | plausible | starts, tests | config/runtime.exs:105 | no | config/runtime.exs:105 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| MAILER_EMAIL | Sender address of outgoing e-mail. | no | plausible | starts | config/runtime.exs:106 | no | config/runtime.exs:106 |  |  |
| MAILER_NAME | Sender name of outgoing e-mail. | no | plausible | starts | config/runtime.exs:109 | no |  |  |  |
| APP_VERSION | Version of the application. | no | plausible | starts, builds | config/runtime.exs:115, mix.exs:10 | no | mix.exs:10 |  |  |
| CLICKHOUSE_DATABASE_URL | Address of ClickHouse, which can hold a password. | yes | plausible | starts, tests, prepares | config/runtime.exs:120 | no | config/runtime.exs:121 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.ce_dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}, {"where": "env file", "at": "config/.env.ce_test", "how": "literal"}]` |  |
| CLICKHOUSE_INGEST_POOL_SIZE | Connections of the ingestion. | no | plausible | starts | config/runtime.exs:127 | no | config/runtime.exs:128 |  |  |
| CLICKHOUSE_FLUSH_INTERVAL_MS | Interval of the write buffers. | no | plausible | starts | config/runtime.exs:134 | no | config/runtime.exs:134 |  |  |
| CLICKHOUSE_MAX_BUFFER_SIZE | Deprecated: only a warning is logged. | no | plausible | starts | config/runtime.exs:137 | no |  |  |  |
| CLICKHOUSE_MAX_BUFFER_SIZE_BYTES | Size of the write buffers. | no | plausible | starts | config/runtime.exs:145 | no | config/runtime.exs:145 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` |  |
| CLICKHOUSE_QUERY_TIMEOUT_MS | Timeout of a statistics query. | no | plausible | starts | config/runtime.exs:148 | no | config/runtime.exs:148 |  |  |
| CLICKHOUSE_MAX_EXECUTION_TIME_SEC | Server limit of a statistics query. | no | plausible | starts | config/runtime.exs:156 | no | config/runtime.exs:157 |  |  |
| CLICKHOUSE_CACERTFILE | Certificate authority of ClickHouse. | no | plausible | starts | config/runtime.exs:655 | no |  |  |  |
| CLICKHOUSE_DEFAULT_STORAGE_POLICY | Storage policy of new tables. | no | plausible | starts, prepares | config/runtime.exs:712 | no |  |  |  |
| PERSISTOR_BACKEND | Where events are stored: embedded, embedded_with_relay or remote. | no | plausible | starts | config/runtime.exs:161 | no | config/runtime.exs:161 |  |  |
| PERSISTOR_BACKEND_PERCENT_ENABLED | Share of events sent to the chosen store. | no | plausible | starts | config/runtime.exs:169 | no | config/runtime.exs:169 |  |  |
| PERSISTOR_URL | Address of the remote persistor. | no | plausible | starts | config/runtime.exs:173 | no | config/runtime.exs:173 |  |  |
| PERSISTOR_COUNT | Connections to the remote persistor. | no | plausible | starts | config/runtime.exs:175 | no | config/runtime.exs:175 |  |  |
| PERSISTOR_TIMEOUT_MS | Timeout of the remote persistor. | no | plausible | starts | config/runtime.exs:177 | no | config/runtime.exs:177 |  |  |
| TOTP_VAULT_KEY | Key that encrypts the second factor secrets; derived from SECRET_KEY_BASE without it. | yes | plausible | starts, tests | config/runtime.exs:182 | no | config/runtime.exs:202 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| TOTP_VAULT_KEY_FALLBACK | Second key of the second factor secrets, for a rotation. | yes | plausible | starts | config/runtime.exs:206 | no |  |  |  |
| BUILD_METADATA | Labels of the image, shown by the system endpoint. | no | plausible | starts, builds | config/runtime.exs:231, Dockerfile:70 | no | config/runtime.exs:231 | `[{"where": "dockerfile", "at": "Dockerfile:70", "how": "reference"}, {"where": "ci", "at": ".github/workflows/build-private-images-ghcr.yml:58", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build-public-images-ghcr.yml:63", "how": "variable"}]` |  |
| APP_HOST | Name of the host in the error log. | no | plausible | starts | config/runtime.exs:252 | no |  |  |  |
| SENTRY_DSN | Address of the error log. | yes | plausible | starts | config/runtime.exs:264 | no |  |  | error log |
| SENTRY_FINCH_POOL_TIMEOUT | Timeout of a connection to the error log. | no | plausible | starts | config/runtime.exs:960 | no | config/runtime.exs:960 |  |  |
| SENTRY_FINCH_RECEIVE_TIMEOUT | Timeout of an answer of the error log. | no | plausible | starts | config/runtime.exs:961 | no | config/runtime.exs:961 |  |  |
| PADDLE_VENDOR_AUTH_CODE | Credential of the payments API. | yes | plausible | starts | config/runtime.exs:265 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` | payments |
| PADDLE_VENDOR_ID | Vendor of the payments. | no | plausible | starts | config/runtime.exs:266 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` | payments |
| PADDLE_BILLING_API_KEY | Credential of the newer payments API. | yes | plausible | starts | config/runtime.exs:267 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | migration to the newer payments API |
| GOOGLE_CLIENT_ID | Google application. | no | plausible | starts, tests | config/runtime.exs:268 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | Google integrations |
| GOOGLE_CLIENT_SECRET | Credential of the Google application. | yes | plausible | starts, tests | config/runtime.exs:269 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | Google integrations |
| POSTMARK_API_KEY | Credential of Postmark, needed only with its adapter. | yes | plausible | starts | config/runtime.exs:270, config/runtime.exs:752 | no |  |  | outgoing e-mail through Postmark |
| POSTMARK_WEBHOOK_USERNAME | User of the bounce webhook. | no | plausible | starts, tests | config/runtime.exs:271 | no |  | `[{"where": "env file", "at": "config/.env.test", "how": "literal"}]` | bounce notices |
| POSTMARK_WEBHOOK_PASSWORD | Password of the bounce webhook. | yes | plausible | starts, tests | config/runtime.exs:272 | no |  | `[{"where": "env file", "at": "config/.env.test", "how": "literal"}]` | bounce notices |
| HELP_SCOUT_APP_ID | Application of the help desk. | no | plausible | starts, tests | config/runtime.exs:273 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | help desk sidebar |
| HELP_SCOUT_APP_SECRET | Credential of the help desk application. | yes | plausible | starts, tests | config/runtime.exs:274 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | help desk sidebar |
| HELP_SCOUT_SIGNATURE_KEY | Key that checks the calls of the help desk. | yes | plausible | starts, tests | config/runtime.exs:275 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | help desk sidebar |
| HELP_SCOUT_VAULT_KEY | Key that encrypts the help desk token; required by the start of the Enterprise Edition only (lib/plausible/application.ex:258), so in production with MIX_ENV=prod, where no file gives it. | yes | plausible | starts, tests | config/runtime.exs:276 | yes |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| OTLP_ENDPOINT | Collector of traces. | no | plausible | starts | config/runtime.exs:279 | no |  |  | traces |
| OTEL_EXPORTER_OTLP_ENDPOINT | Collector of runtime metrics; OTLP_ENDPOINT without it. | no | plausible | starts | config/runtime.exs:1033 | no | config/runtime.exs:1033 |  | runtime metrics |
| BEAM_METRICS_ENABLED | Switches the runtime metrics on. | no | plausible | starts | config/runtime.exs:1027 | no | config/runtime.exs:1027 |  | runtime metrics |
| BEAM_METRICS_INTERVAL_MS | Interval of the runtime metrics. | no | plausible | starts | config/runtime.exs:1030 | no | config/runtime.exs:1030 |  |  |
| PROMEX_DISABLED | Switches the metrics endpoint off. | no | plausible | starts | config/runtime.exs:1053 | no | config/runtime.exs:1053 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` | metrics endpoint |
| GEOLITE2_COUNTRY_DB | Country database file. | no | plausible | starts, tests | config/runtime.exs:284 | no | config/runtime.exs:285 |  |  |
| IP_GEOLOCATION_DB | Geolocation database file. | no | plausible | starts, tests | config/runtime.exs:288 | no | config/runtime.exs:288 | `[{"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| GEONAMES_SOURCE_FILE | File of the names of cities. | no | plausible | starts | config/runtime.exs:289 | no |  |  | names of all cities |
| MAXMIND_LICENSE_KEY | Credential that downloads the geolocation database. | yes | plausible | starts | config/runtime.exs:290 | no |  |  | downloaded geolocation database |
| MAXMIND_EDITION | Edition of the downloaded database. | no | plausible | starts | config/runtime.exs:291 | no | config/runtime.exs:291 |  |  |
| DATA_DIR | Folder of exports, imports, certificates and sockets. | no | plausible | starts | config/runtime.exs:292 | no | config/runtime.exs:296 |  |  |
| PERSISTENT_CACHE_DIR | Folder of the caches that survive a restart. | no | plausible | starts, tests | config/runtime.exs:293 | no | config/runtime.exs:297 | `[{"where": "ci", "at": ".github/workflows/elixir.yml:18", "how": "literal"}]` |  |
| DEFAULT_DATA_DIR | Data folder of the container image. | no | plausible | starts | config/runtime.exs:296 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:93", "how": "literal"}]` |  |
| ENABLE_SESSION_TRANSFER | Switches the transfer of open visits on. | no | plausible | starts | config/runtime.exs:300 | no | config/runtime.exs:300 |  | transfer of open visits |
| ENABLE_EMAIL_VERIFICATION | Asks for the verification of addresses. | no | plausible | starts, tests | config/runtime.exs:307 | no | config/runtime.exs:307 | `[{"where": "env file", "at": "config/.env.test", "how": "literal"}]` | verification of e-mail addresses in a self-hosted server |
| SELFHOST | Self-hosted server: the jobs of the hosted product do not run. | no | plausible | starts, tests | config/runtime.exs:309 | no | config/runtime.exs:309 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| DISABLE_REGISTRATION | Closes the registration, fully or but for invitations. | no | plausible | starts | config/runtime.exs:321 | no | config/runtime.exs:314 |  |  |
| FRIENDLY_CAPTCHA_SITEKEY | Public key of the captcha. | no | plausible | starts, tests | config/runtime.exs:328 | no |  | `[{"where": "env file", "at": "config/.env.test", "how": "literal"}]` | captcha |
| FRIENDLY_CAPTCHA_API_KEY | Credential of the captcha. | yes | plausible | starts, tests | config/runtime.exs:329 | no |  | `[{"where": "env file", "at": "config/.env.test", "how": "literal"}]` | captcha |
| CUSTOM_SCRIPT_NAME | Name of the tracker script. | no | plausible | starts | config/runtime.exs:333 | no | config/runtime.exs:333 |  |  |
| DISABLE_CRON | Switches the jobs off. | no | plausible | starts | config/runtime.exs:335 | no | config/runtime.exs:335 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` |  |
| LOG_FAILED_LOGIN_ATTEMPTS | Logs failed sign-ins. | no | plausible | starts | config/runtime.exs:338 | no | config/runtime.exs:338 |  | log of failed sign-ins |
| WEBSOCKET_URL | Address of the LiveView socket. | no | plausible | starts | config/runtime.exs:340 | no | config/runtime.exs:340 |  |  |
| SECURE_COOKIE | Sends the session cookie over HTTPS only. | no | plausible | starts | config/runtime.exs:360 | no | config/runtime.exs:354 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` |  |
| LICENSE_KEY | Licence of the Enterprise Edition; required only in production with MIX_ENV=prod, where the server stops without it (extra/lib/license.ex:13). | yes | plausible | starts | config/runtime.exs:363 | yes |  |  |  |
| SSO_SAML_ADAPTER | Real or fake single sign-on. | no | plausible | starts | config/runtime.exs:366 | no | config/runtime.exs:366 |  |  |
| SSO_VERIFICATION_NAMESERVERS | Name servers that verify SSO domains. | no | plausible | starts | config/runtime.exs:372 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}]` |  |
| ACME_DIRECTORY_URL | Issuer of the certificates of the Community Edition. | no | plausible | starts | config/runtime.exs:481 | no | config/runtime.exs:482 |  |  |
| ECTO_IPV6 | Reaches Postgres over IPv6. | no | plausible | starts | config/runtime.exs:504 | no |  |  |  |
| ECTO_CH_IPV6 | Reaches ClickHouse over IPv6. | no | plausible | starts | config/runtime.exs:647 | no | config/runtime.exs:647 |  |  |
| DATABASE_URL | Address of Postgres, with its password. | yes | plausible | starts, tests, prepares | config/runtime.exs:519 | no | config/runtime.exs:520 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.ce_dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}, {"where": "env file", "at": "config/.env.ce_test", "how": "literal"}]` |  |
| DATABASE_SOCKET_DIR | Deprecated: only a warning is logged. | no | plausible | starts | config/runtime.exs:523 | no |  |  |  |
| DATABASE_CACERTFILE | Certificate authority of Postgres. | no | plausible | starts | config/runtime.exs:536 | no |  |  |  |
| IMPORTED_MAX_BUFFER_SIZE | Size of the buffer of an import. | no | plausible | starts | config/runtime.exs:645 | no | config/runtime.exs:645 |  |  |
| OPEN_EXCHANGE_RATES_APP_ID | Credential of the exchange rates. | yes | plausible | starts | config/runtime.exs:744 | no |  |  | exchange rates of revenue |
| MAILGUN_API_KEY | Credential of Mailgun, needed only with its adapter. | yes | plausible | starts | config/runtime.exs:758 | no |  |  | outgoing e-mail through Mailgun |
| MAILGUN_DOMAIN | Domain of Mailgun. | no | plausible | starts | config/runtime.exs:759 | no |  |  | outgoing e-mail through Mailgun |
| MAILGUN_BASE_URI | Address of the Mailgun API. | no | plausible | starts | config/runtime.exs:761 | no |  |  |  |
| MANDRILL_API_KEY | Credential of Mandrill, needed only with its adapter. | yes | plausible | starts | config/runtime.exs:769 | no |  |  | outgoing e-mail through Mandrill |
| SENDGRID_API_KEY | Credential of Sendgrid, needed only with its adapter. | yes | plausible | starts | config/runtime.exs:775 | no |  |  | outgoing e-mail through Sendgrid |
| SMTP_MIDDLEBOX_COMP_MODE | Compatibility mode of TLS to the mail server. | no | plausible | starts | config/runtime.exs:788 | no | config/runtime.exs:788 |  |  |
| SMTP_HOST_ADDR | Mail relay; without it messages go straight to the servers of the recipients. | no | plausible | starts | config/runtime.exs:792 | no |  |  | mail relay |
| SMTP_HOST_PORT | Port of the mail relay. | no | plausible | starts | config/runtime.exs:793 | no | config/runtime.exs:793 |  |  |
| SMTP_HOST_SSL_ENABLED | TLS of the mail relay. | no | plausible | starts | config/runtime.exs:794 | no |  |  |  |
| SMTP_USER_NAME | User of the mail relay, set together with SMTP_USER_PWD. | no | plausible | starts | config/runtime.exs:806 | no |  |  | sign-in to the mail relay |
| SMTP_USER_PWD | Password of the mail relay, set together with SMTP_USER_NAME. | yes | plausible | starts | config/runtime.exs:807 | no |  |  | sign-in to the mail relay |
| NOLT_SSO_SECRET | Key that signs the link to the feedback board. | yes | plausible | starts | config/runtime.exs:955 | no |  |  | sign-in to the feedback board |
| BUNNY_PULLZONE_ID | Zone of the content delivery network. | no | plausible | starts | config/runtime.exs:965 | no |  |  | purge of cached scripts |
| BUNNY_API_KEY | Credential of the content delivery network. | yes | plausible | starts | config/runtime.exs:966 | no |  |  | purge of cached scripts |
| BROWSERLESS_TOKEN | Credential of the headless browser. | yes | plausible | starts | config/runtime.exs:1063 | no | config/runtime.exs:1063 |  | check of an installation |
| BROWSERLESS_ENDPOINT | Address of the headless browser. | no | plausible | starts | config/runtime.exs:1064 | no | config/runtime.exs:1064 |  |  |
| SITE_DEFAULT_INGEST_THRESHOLD | Rate limit of a new site in the hosted product. | no | plausible | starts | config/runtime.exs:1068 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` |  |
| S3_DISABLED | Keeps exports and imports on disk. | no | plausible | starts, tests | config/runtime.exs:1080 | no | config/runtime.exs:1080 | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | object storage |
| S3_ACCESS_KEY_ID | Credential of the object storage; required where S3_DISABLED is false. | yes | plausible | starts, tests | config/runtime.exs:1131 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | object storage |
| S3_SECRET_ACCESS_KEY | Credential of the object storage; required where S3_DISABLED is false. | yes | plausible | starts, tests | config/runtime.exs:1132 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | object storage |
| S3_REGION | Region of the object storage; required where S3_DISABLED is false. | no | plausible | starts, tests | config/runtime.exs:1133 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | object storage |
| S3_ENDPOINT | Address of the object storage; required where S3_DISABLED is false. | no | plausible | starts, tests | config/runtime.exs:1135 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | object storage |
| S3_EXPORTS_BUCKET | Bucket of the exports; required where S3_DISABLED is false. | no | plausible | starts, tests | config/runtime.exs:1143, lib/plausible/s3.ex:10 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | object storage |
| S3_IMPORTS_BUCKET | Bucket of the imports; required where S3_DISABLED is false. | no | plausible | starts, tests | config/runtime.exs:1144, lib/plausible/s3.ex:25 | no |  | `[{"where": "env file", "at": "config/.env.dev", "how": "literal"}, {"where": "env file", "at": "config/.env.load", "how": "literal"}, {"where": "env file", "at": "config/.env.e2e_test", "how": "literal"}, {"where": "env file", "at": "config/.env.test", "how": "literal"}]` | object storage |
| ALLOW_RESERVED_IPS | Lets the development server reach reserved addresses. | no | plausible | starts | config/runtime.exs:1152 | no | config/runtime.exs:1152 |  |  |
| MINIO_HOST_FOR_CLICKHOUSE | Host of the object storage as ClickHouse sees it, outside production. | no | plausible | starts, tests | lib/plausible/s3.ex:65 | no | lib/plausible/s3.ex:64 | `[{"where": "ci", "at": ".github/workflows/elixir.yml:111", "how": "literal"}]` |  |
| CI | Tells the tests that they run in continuous integration. | no | plausible, e2e, tracker | tests | lib/plausible/s3.ex:64, e2e/playwright.config.ts:4, tracker/playwright.config.ts:6 | no |  |  |  |
| NUMERIC_IDS_MIGRATION_DB_URL | Address of ClickHouse for a one-off data migration. | yes | plausible | prepares | lib/plausible/data_migration/numeric_ids.ex:26 | no | lib/plausible/data_migration/numeric_ids.ex:27 |  |  |
| NUMERIC_IDS_MIGRATION_MAX_THREADS | Threads of a one-off data migration. | no | plausible | prepares | lib/plausible/data_migration/numeric_ids.ex:31 | no | lib/plausible/data_migration/numeric_ids.ex:31 |  |  |
| NUMERIC_IDS_TABLE_SETTINGS | Table settings of a one-off data migration. | no | plausible | prepares | lib/plausible/data_migration/numeric_ids.ex:34 | no |  |  |  |
| NUMERIC_IDS_PARTITION_START_FROM | First partition of a one-off data migration. | no | plausible | prepares | lib/plausible/data_migration/numeric_ids.ex:38 | no |  |  |  |
| NUMERIC_IDS_PARTITION_STOP_AT | Last partition of a one-off data migration. | no | plausible | prepares | lib/plausible/data_migration/numeric_ids.ex:40 | no |  |  |  |
| RELEASE_ROOT | Folder of the release, set by the release itself. | no | plausible | starts | mix.exs:25 | no |  |  |  |
| ERL_FLAGS | Flags of the Erlang machine. | no | plausible | builds, starts | Dockerfile:21 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:21", "how": "reference"}, {"where": "script", "at": "Makefile:113", "how": "literal"}]` |  |
| NODE_ENV | With dev, the compiler skips unchanged sources. | no | tracker | builds | tracker/compiler/index.js:45 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:15", "how": "literal"}]` |  |
| NODE_OPTIONS | Options of Node in the image build. | no |  | builds | Dockerfile:16 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}]` |  |
| NODE_PATH | Where esbuild finds the JavaScript of the Elixir dependencies. | no | plausible | builds | config/config.exs:25 | no | config/config.exs:25 | `[{"where": "script", "at": "config/config.exs:25", "how": "literal"}]` |  |
| TZ | Time zone of the dashboard tests. | no | assets | tests | assets/package.json:6 | no |  | `[{"where": "script", "at": "assets/package.json:6", "how": "literal"}]` |  |
| LANG | Locale of the image. | no |  | starts | Dockerfile:71 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:71", "how": "literal"}]` |  |
| npm_config_audit | Switches the npm audit off. | no |  | prepares | .github/workflows/elixir.yml:19 | no |  | `[{"where": "ci", "at": ".github/workflows/elixir.yml:19", "how": "literal"}, {"where": "ci", "at": ".github/workflows/node.yml:17", "how": "literal"}]` |  |
| npm_config_fund | Switches the npm funding notice off. | no |  | prepares | .github/workflows/elixir.yml:20 | no |  | `[{"where": "ci", "at": ".github/workflows/elixir.yml:20", "how": "literal"}, {"where": "ci", "at": ".github/workflows/node.yml:18", "how": "literal"}]` |  |
| GITHUB_WORKSPACE | Folder of the checkout in a workflow. | no | plausible | release | rel/prepare_release.sh:11 | no |  |  |  |
| GHCR_REPO | Name of the public image. | no |  | release | .github/workflows/build-public-images-ghcr.yml:41 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-public-images-ghcr.yml:16", "how": "literal"}]` |  |
| GITHUB_TOKEN | Token of the workflow. | yes |  | release | .github/workflows/build-public-images-ghcr.yml:51 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-public-images-ghcr.yml:51", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-private-images-ghcr.yml:47", "how": "secret"}, {"where": "ci", "at": ".github/workflows/publish-docs.yml:58", "how": "secret"}]` |  |
| PLAUSIBLE_BOT_GITHUB_TOKEN | Token that pushes the version of the tracker. | yes |  | release | .github/workflows/tracker-script-npm-release.yml:27 | yes |  | `[{"where": "ci", "at": ".github/workflows/tracker-script-npm-release.yml:27", "how": "secret"}, {"where": "ci", "at": ".github/workflows/tracker-script-update.yml:22", "how": "secret"}]` |  |
| BUILD_NOTIFICATION_URL | Address of the notices of the workflows. | yes |  | release | .github/workflows/build-public-images-ghcr.yml:86 | no |  | `[{"where": "ci", "at": ".github/workflows/build-public-images-ghcr.yml:86", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-private-images-ghcr.yml:67", "how": "secret"}, {"where": "ci", "at": ".github/workflows/iana-registry-check.yml:47", "how": "secret"}, {"where": "ci", "at": ".github/workflows/tracker-script-npm-release.yml:70", "how": "secret"}]` | notices to the team |
| TF_CLOUD_ORGANIZATION | Organization of the Terraform workspace, kept as a secret of the workflow. | yes | test/e2e | prepares, release | .github/workflows/terraform-e2e.yml:30 | yes |  | `[{"where": "ci", "at": ".github/workflows/terraform-e2e.yml:30", "how": "secret"}]` |  |
| TF_CLOUD_CHECKLY_API_TOKEN | Credential of the Terraform workspace. | yes | test/e2e | prepares, release | .github/workflows/terraform-e2e.yml:43 | yes |  | `[{"where": "ci", "at": ".github/workflows/terraform-e2e.yml:43", "how": "secret"}]` |  |
| checkly_api_key | Terraform input variable: credential of the checks; no file gives it. | yes | test/e2e | release | test/e2e/main.tf:17 | yes |  |  |  |
| checkly_account_id | Terraform input variable: account of the checks, declared sensitive; no file gives it. | yes | test/e2e | release | test/e2e/main.tf:21 | yes |  |  |  |
| checkly_alert_channel_pagerduty_service_key | Terraform input variable: credential of the alerts; no file gives it. | yes | test/e2e | release | test/e2e/main.tf:25 | yes |  |  |  |
| checkly_alert_channel_instatus_webhook_url | Terraform input variable: address of the status page; no file gives it. | yes | test/e2e | release | test/e2e/main.tf:29 | yes |  |  |  |
| checkly_alert_channel_instatus_webhook_url_ingestion | Terraform input variable: address of the status page of the ingestion; no file gives it. | yes | test/e2e | release | test/e2e/main.tf:33 | yes |  |  |  |
| COMMIT_MSG | Message of the commit, for the notice. | no |  | release | .github/workflows/build-private-images-ghcr.yml:79 | no |  | `[{"where": "ci", "at": ".github/workflows/build-private-images-ghcr.yml:76", "how": "variable"}]` |  |
| PR_NUMBER | Number of the pull request, for the address of its preview. | no |  | release | .github/workflows/comment-preview-url.yml:26 | no |  | `[{"where": "ci", "at": ".github/workflows/comment-preview-url.yml:11", "how": "variable"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plausible | Web app | form | post "/login" | E-mail and password of the account the seeds create. | lib/plausible_web/router.ex:476 | lib/plausible_web/controllers/auth_controller.ex:287 | `{"from": "seed", "env": [], "at": "priv/repo/seeds.exs:20", "user": "user@plausible.test", "documented_in": "CONTRIBUTING.md:31"}` | Opening of a dashboard, Query of a report, Creation of a site, Configuration of a goal |  |
| plausible | Web app | form | live "/register" | A person registers; DISABLE_REGISTRATION can close it, and the address is confirmed with an e-mailed code unless the server is self-hosted without ENABLE_EMAIL_VERIFICATION. | lib/plausible_web/router.ex:453 | lib/plausible_web/live/register_form.ex:322 | `{"from": "registration", "env": [], "at": "lib/plausible_web/live/register_form.ex:322", "documented_in": "CONTRIBUTING.md:36"}` | Registration of an account |  |
| plausible | Web app | form | post "/login" | Account that an end-to-end test registers for itself. | lib/plausible_web/router.ex:476 | lib/plausible_web/controllers/auth_controller.ex:287 | `{"from": "fixture", "env": [], "at": "e2e/tests/fixtures.ts:72"}` | tests of e2e |  |
| plausible | Web app | token | post "/2fa/verify" | Second step with a code, only for an account that enabled it. | lib/plausible_web/router.ex:489 | lib/plausible_web/controllers/auth_controller.ex:501 | `{"from": "none", "env": [], "at": null}` | Sign-in with second factor |  |
| plausible | Web app | external provider | post "/login", SSOController | Single sign-on of a team; locally make sso starts an identity provider with accounts, and SSO_SAML_ADAPTER fake, the default, skips it. | lib/plausible_web/router.ex:222 | extra/lib/plausible_web/sso/real_saml_adapter.ex:88 | `{"from": "fixture", "env": [], "at": "Makefile:78", "user": "user@example.com", "documented_in": "Makefile:93"}` | Sign-in through the identity provider | SAML identity provider |
| plausible | Customer support panel | form | :flags | The sign-in of the web app, with a user whose id is in ADMIN_USER_IDS. | lib/plausible_web/router.ex:126 | lib/plausible_web/plugs/super_admin_only_plug.ex:15 | `{"from": "seed", "env": ["ADMIN_USER_IDS"], "at": "priv/repo/seeds.exs:20", "user": "user@plausible.test", "documented_in": "CONTRIBUTING.md:31"}` | Search in the support panel, Custom plan for a team |  |
| plausible | Dashboard | form | /share/:slug/authenticate | Password of a shared link, chosen by the member who creates the link. | lib/plausible_web/router.ex:530 | lib/plausible_web/controllers/stats_controller.ex:265 | `{"from": "none", "env": [], "at": null}` | Visit of a shared dashboard |  |
| plausible |  | api key | AuthorizePublicAPI | Bearer key that a person creates in the API keys page. | lib/plausible_web/router.ex:336 | lib/plausible_web/plugs/authorize_public_api.ex:69 | `{"from": "registration", "env": [], "at": "lib/plausible_web/router.ex:568"}` | Statistics through the API, Provision of a site through the API |  |
| plausible |  | basic | AuthorizePluginsAPI | Token of a plugin, sent as the password of basic authentication and created in the Integrations page. | lib/plausible_web/router.ex:241 | lib/plausible_web/plugs/authorize_plugins_api.ex:31 | `{"from": "registration", "env": [], "at": "lib/plausible_web/live/plugins/api/token_form.ex:115"}` | Configuration of a site by a plugin |  |
| plausible |  | token | post "/mcp" | OAuth access token, given after the consent of a signed-in person. | lib/plausible_web/router.ex:517 | lib/plausible_web/plugs/authorize_oauth_api.ex:33 | `{"from": "registration", "env": [], "at": "lib/plausible_web/router.ex:506"}` | Question of an assistant |  |
| plausible |  | basic | /postmark/webhook | Basic authentication of the bounce webhook. | lib/plausible_web/router.ex:430 | lib/plausible_web/controllers/api/postmark_controller.ex:108 | `{"from": "none", "env": ["POSTMARK_WEBHOOK_USERNAME", "POSTMARK_WEBHOOK_PASSWORD"], "at": null}` | Bounce of an e-mail | Postmark |
| plausible | Customer support panel | token | /helpscout/callback | Signature of the call of the help desk. | lib/plausible_web/router.ex:608 | extra/lib/plausible/help_scout.ex:47 | `{"from": "external", "env": ["HELP_SCOUT_SIGNATURE_KEY"], "at": null}` | Account details in the help desk | Help Scout |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The remote persistor (PERSISTOR_URL) and how it stores an event. | Only its client is in the repository (lib/plausible/ingestion/persistor/remote.ex); the server is elsewhere. |
| The deployment of the hosted product: hosts, load balancer, CDN in front of it, scheduling of releases. | The repository stops at the container images; the preview environments (.github/workflows/comment-preview-url.yml) are named by address only. |
| The compose file of the Community Edition. | It lives in the plausible/community-edition repository; here the configuration errors link to its wiki. |
| Which of the two editions a node belongs to is said in its description, not in a field. | The same sources build both: on_ee and on_ce macros, the folder extra/lib and MIX_ENV decide. |
| Writer of the ClickHouse table api_request_log. | extra/lib/plausible/api_request_log.ex defines record/1 and the buffer starts with the server, but no call of record/1 was found in lib or extra/lib. |
| The destination of the team notifications of the workflows. | Its address is the secret BUILD_NOTIFICATION_URL. |
| The Paddle Billing API: use in the running product. | lib/plausible/billing/paddle_billing is called only by its migration module and the audit, run by hand from a console; the tables billing_subscriptions and billing_subscription_events have no writer in lib or extra/lib besides the deletion of a team. |
| The requests of the collector of PromEx and the route of its metrics. | PromEx.Plug mounts it with the library's default path; no line of the project writes it. |
| The pages of plausible.io that the app links, and the tracking of the app by its own script (extra/lib/plausible_web/dogfood.ex). | They belong to the website of the product, outside the repository. |
| The one-off data migrations (lib/plausible/data_migration, priv/data_migrations) are one node with the migrations. | They are run by hand from a console; only the location one is scheduled. |
| fixture and extra/fixture. | Test data and development configuration, owned by the tooling node; priv/static/images and the vendored databases of priv/ua_inspector and priv/ref_inspector are data. |

### Of the graph

| what | class |
| --- | --- |
| the routes, the modules and the jobs depend on the edition: on_ee and on_ce macros, the compiled folders of mix.exs (lib, extra/lib, test/support) and MIX_ENV; a route carries edition or env where the router limits it, without that it exists in both | conditional_compilation |
| the catch-all routes GET /:domain and GET /:domain/*path match what no earlier route takes; the 26 client routes of the dashboard live under them, their paths are constants of assets/js/dashboard/stats/reports/reports-config.ts | client_routing |
| the GET links between pages (about 130 verified routes in templates and LiveViews) are not enumerated as joined callers; the joined callers are the forms, the links with a method other than GET, the calls of the dashboard, of the tracker and of the tests' configuration | not_enumerated |
| the calls of the 14 Playwright files of e2e to the pages and to the /e2e-tests routes are not enumerated | not_enumerated |
| the components that use useQueryApi or useSearchAndPaginateQueryAPI reach POST /api/stats/:domain/query through one function, assets/js/dashboard/api.ts::stats; the joined caller is that function | indirect_call |
| stores list the main writers and readers by file or function; every reader of users, teams and sites is not enumerated (over a hundred files use Repo) | not_enumerated |
| config lists the keys that change where the parts connect or which parts run; the full list of variables is in commands.json | not_enumerated |
| the tests are listed by folder with the number of files: 348 ExUnit files, 37 Jest files, 14 and 25 Playwright files | not_enumerated |
| the LiveView events are the handle_event clauses; the controls of the page that send them, in HEEx, are not joined one by one | not_enumerated |
| the writer of clickhouse/api_request_log: Plausible.ApiRequestLog.record has no caller in lib or extra/lib | no_writer |
| no caller in the project of GET /api/error, GET /api/paddle/currency, POST /api/stats/:domain/exploration/next and /exploration/funnel, GET /debug/clickhouse, and of the public, plugin, MCP, OAuth and webhook routes: their callers are other programs or older scripts | external_caller |
| the endpoint of the tracker is written into the script by the server (lib/plausible_web/tracker.ex::plausible_main_config) or by the page that embeds it: the join to POST /api/event holds by method and path | address_from_configuration |
| the path of the metrics is the default of PromEx.Plug; no line of the project writes it | library_default |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| assets | The dashboard has no start of its own. | The esbuild and tailwind of Mix bundle it into priv/static and the server serves it. | not_started |
| @plausible-analytics/tracker | The package has no tests of its own. | Its test script prints that the testing is done in the tracker folder and fails. | no_tests |
| tracker | Only tests that drive a browser. | Every test file is a Playwright spec. | no_unit_tests |
| plausible | The Customer support panel has no interface tests. | The Playwright specs cover the dashboard, the team pages, the verification and the funnel settings; the panel has only LiveView tests in ExUnit. | no_ui_tests |
| plausible | No declared way to attach a debugger to the server. | The load target starts a console with iex, which is a start; the debug entry is of the end-to-end tests. | no_debug |
| assets | No debug command. | The module is not started. | no_debug |
| @plausible-analytics/tracker | No debug command. | The package is not started. | no_debug |
| plausible | mix format --check-formatted, mix deps.unlock --check-unused, mix generate_countries_meta with git diff, mix credo, mix dialyzer, mix hex.audit, mix download_ip_registries with git diff, mix assets.typecheck, the docker builds and pushes of two workflows, rel/prepare_release.sh, rel/release_selfhosted.sh, rel/overlays/rollback.sh, rel/overlays/pending-migrations.sh, the make targets that stop or enter a container, mix clean_postgres, mix clean_clickhouse, mix generate_referrer_favicons, the typos check. | Lint, format, audit, release and maintenance. | other_kind |
| assets | format, check-format, eslint, stylelint, lint, typecheck. | Lint, format and type check. | other_kind |
| e2e | lint, format, check-format, typecheck, and the merge of the shard reports. | Lint, format, type check and report. | other_kind |
| tracker | lint, typecheck, check-format, the npm:prepare_release scripts with npm:bump_version and npm:update_code_and_changelog, compiler/analyze-sizes.js, the merge of the shard reports. | Lint, format, type check, release and report. | other_kind |
| @plausible-analytics/tracker | npm publish. | Release. | other_kind |
| test/e2e | terraform fmt -check, terraform validate, terraform plan, terraform apply. | Check and release of the monitoring. | other_kind |
| plausible | The port of the Community Edition for development, and the local port of the end-to-end tests. | They are HTTP_PORT in config/.env.ce_dev and config/.env.e2e_test, whose values were not read; the workflow gives 8111 for the end-to-end tests. | port_not_declared |
| plausible | config/.env.dev, config/.env.ce_dev, config/.env.test, config/.env.ce_test, config/.env.load and config/.env.e2e_test are tracked files of values: the names of their variables were read, their values were not. | config/runtime.exs loads one or two of them by environment. | environment_file |
| plausible | The development password of Postgres on Makefile:42, Makefile:40 and .github/workflows/elixir.yml:43 and 136, and in the default address of config/runtime.exs:520. | It is written in the file. | secret_in_source |
| plausible | The development token of the headless browser on Makefile:57 and its default on config/runtime.exs:1063. | It is written in the file. | secret_in_source |
| plausible | The default credentials of the object storage on Makefile:61 and the passwords of the local identity provider on Makefile:93 to 95; extra/fixture/authsources.php, which holds those accounts, was not opened. | They are written in the file. | secret_in_source |
| plausible | The signing salts of the session and of LiveView on lib/plausible_web/endpoint.ex:15 and config/config.exs:8, and the passwords of the seeded accounts in priv/repo/seeds.exs and CONTRIBUTING.md:31. | They are written in the file. | secret_in_source |
| plausible | The Enterprise Edition in production needs a licence, and its features need accounts of Paddle, Google, Postmark, Help Scout, Friendly Captcha and bunny.net. | Development and tests use mocks and the values of the .env files; production has none. | external_account_required |
| test/e2e | terraform init and apply need the cloud workspace and a Checkly account. | The workflow takes them from secrets. | external_account_required |
| plausible | The compose file of the Community Edition and the deployment of the hosted product. | The configuration errors link to the wiki of plausible/community-edition; the workflows stop at the images. | outside_repository |
| plausible | The scripts of the pre-commit hooks. | .pre-commit-config.yaml takes them from other repositories. | outside_repository |
| plausible | SHOW_CITIES, VERIFICATION_ENABLED and CRON_ENABLED have no reader. | They are names of the .env files; no line of config, lib, extra or test reads them, so they are not in the list. | not_established |
| plausible | The words of the container commands on Makefile:27, 57, 75 to 78, 105 and 109 beyond the target that runs them. | Those lines match the mask for secrets and were left out of the reading. | not_established |
| plausible | Whether user@plausible.test is in ADMIN_USER_IDS of the development. | The value is in config/.env.dev, which was not read. | not_established |
