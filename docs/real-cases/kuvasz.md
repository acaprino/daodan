# Kuvasz Uptime (`kuvasz`)

Written by `python tests/references/case_pages.py` from the references in `examples/kuvasz/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/kuvasz-uptime/kuvasz |
| commit | 16c87cb4467bbdb0259ee8f14db3ae0445ca24c0 |
| licence | AGPL-3.0 |
| why | Micronaut and jOOQ in four Gradle subprojects whose frameworks differ per project, a server-rendered UI with vendored JavaScript, and a dozen notification services named only in code |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 141 |
| flows | 61 |
| flow steps | 364 |
| modules | 8 |
| entry points | 421 |
| routes joined to callers | 139 |
| external calls | 31 |
| stores | 35 |
| declared commands | 57 |
| proposed commands | 4 |
| environment variables | 132 |
| of which secret | 15 |
| logins | 10 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kuvasz Uptime | altro |  |  |  | Self-hosted uptime and certificate monitoring with notifications, status pages, a REST API and an MCP server. | . | `[{"at": "settings.gradle.kts:1", "has": "rootProject.name = \"kuvasz\""}]` |  |  |  |  |  |  |
| Administrator | attore | external |  |  | The person who signs in to the web UI, configures monitors and reads the results. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebAuthProvider.kt:34", "has": "Role.WEB.alias"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebAuthProvider.kt:34 |  |  |  |  |  |
| Status page visitor | attore | external |  |  | Anyone who opens a public status page without signing in. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt:54", "has": "missesWebRole()"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt:54 |  |  |  |  |  |
| Operator | attore | external |  |  | The person who installs and configures an instance on a machine or a cluster. |  | `[{"at": "docker-examples/install.sh:6", "has": "install.sh \| bash"}]` | docker-examples/install.sh:6 |  |  |  |  |  |
| Maintainer | attore | external |  |  | The developer who changes the code, generates sources, runs the benchmark and releases. |  | `[{"at": "CONTRIBUTING.md:29", "has": "./gradlew check"}]` | CONTRIBUTING.md:29 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the web UI, the public status pages and the documentation. |  | `[{"at": "ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/Layout.kt:151", "has": "kuvasz.min.js"}]` | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/Layout.kt:151 |  |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server that hosts the kuvasz schema. |  | `[{"at": "app/src/main/resources/application.yml:138", "has": "jdbc:postgresql://"}]` | app/src/main/resources/application.yml:138 | postgresql | provider | relational database of the application | JDBC over TCP or a unix socket |  |
| OpenID Connect provider | autenticazione | external |  |  | The identity provider an operator configures by issuer, client id and client secret. |  | `[{"at": "app/src/main/resources/application.yml:79", "has": "OIDC_ISSUER"}]` | app/src/main/resources/application.yml:79 |  | provider | sign-in of the users when OIDC is enabled | authorization code flow with browser redirects and a token request |  |
| Keycloak | autenticazione | external |  |  | The concrete OIDC provider of the development stack and of the end-to-end tests. |  | `[{"at": "localdev/docker-compose.yml:34", "has": "quay.io/keycloak/keycloak"}]` | localdev/docker-compose.yml:34, app/src/testFixtures/kotlin/com/kuvaszuptime/kuvasz/testutils/KeycloakTestRealm.kt:11 | keycloak | provider | OIDC provider of local development and of the OIDC tests only | container with an imported realm |  |
| Prometheus | servizio o API | external |  |  | A Prometheus server that scrapes the monitors' metrics. |  | `[{"at": "app/src/main/resources/application.yml:6", "has": "prometheus:"}]` | app/src/main/resources/application.yml:6 | prometheus | piattaforma di integrazione | collector of the exported metrics | scrapes the metrics endpoint |  |
| OpenTelemetry collector | servizio o API | external |  |  | An OTLP endpoint the metrics are pushed to. |  | `[{"at": "app/src/main/resources/application.yml:11", "has": "OTLP_EXPORT_URL"}]` | app/src/main/resources/application.yml:11 | opentelemetry | piattaforma di integrazione | receiver of the pushed metrics | periodic OTLP push |  |
| SMTP server | servizio o API | external |  |  | The mail server that delivers the e-mail notifications. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SMTPMailer.kt:22", "has": "withSMTPServerHost"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SMTPMailer.kt:19 |  | provider | outgoing e-mail | mail protocol |  |
| Pagerduty | servizio o API | external |  |  | Receives trigger and resolve events of the incidents. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyAPIClient.kt:11", "has": "https://events.pagerduty.com/v2"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyAPIClient.kt:11 | pagerduty | piattaforma di integrazione | alerts of the on-call team | Events API calls |  |
| Pushover | servizio o API | external |  |  | Delivers push messages and repeats the emergency ones until they are cancelled. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt:45", "has": "api.pushover.net"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt:45 | pushover | piattaforma di integrazione | push notifications on phones | API calls |  |
| Slack | servizio o API | external |  |  | Receives messages by webhook, or threads, replies and reactions of a bot. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt:36", "has": "https://slack.com/api"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt:36, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackWebhookService.kt:23 | slack | piattaforma di integrazione | notification channel | incoming webhook and Web API calls of a bot |  |
| Telegram | servizio o API | external |  |  | Receives messages of a bot. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt:22", "has": "https://api.telegram.org/bot"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt:22 | telegram | piattaforma di integrazione | notification channel | Bot API calls |  |
| Discord | servizio o API | external |  |  | Receives messages on a channel webhook. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/DiscordWebhookService.kt:23", "has": "HttpRequest.POST(webhookUrl, message)"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/DiscordWebhookService.kt:23 | discord | piattaforma di integrazione | notification channel | incoming webhook |  |
| Microsoft Teams | servizio o API | external |  |  | Receives message cards on a workflow webhook. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/MsTeamsWebhookService.kt:28", "has": "HttpRequest.POST(webhookUrl, message)"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/MsTeamsWebhookService.kt:28 |  | piattaforma di integrazione | notification channel | incoming webhook with adaptive cards |  |
| Apprise | servizio o API | external |  |  | An Apprise API server that relays the messages. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/AppriseService.kt:29", "has": "HttpRequest.POST(url, message)"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/AppriseService.kt:29 |  | piattaforma di integrazione | gateway to other notification services | API calls to a self-hosted Apprise server |  |
| Webhook receiver | servizio o API | external |  |  | The address of a generic webhook integration. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/GenericWebhookService.kt:67", "has": "WebhookHttpMethod.POST"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/GenericWebhookService.kt:67 |  | piattaforma di integrazione | any HTTP service an operator wants notified | HTTP requests with a templated payload |  |
| GitHub | servizio o API | external |  |  | Hosts the repository, its releases and the compose file the installer downloads. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:91", "has": "https://api.github.com"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:91, docker-examples/install.sh:20 | github | provider | source of the latest release and of the install files | API calls and file downloads |  |
| Docker daemon | servizio o API | external |  |  | A Docker host whose containers are monitored. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/docker/client/DockerApiClient.kt:42", "has": "/containers/json"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/docker/client/DockerApiClient.kt:42 | docker | piattaforma di integrazione | source of the state of the monitored containers | Engine API over a unix socket, TCP or TLS |  |
| Monitored web service | servizio o API | external |  |  | A website or HTTP API the administrator watches. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpUptimeChecker.kt:107", "has": "client.exchange("}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpUptimeChecker.kt:107 |  | piattaforma di integrazione | target of the HTTP and certificate checks | HTTP requests and TLS handshakes |  |
| Monitored host | servizio o API | external |  |  | A host or a port the administrator watches. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpConnectExecutor.kt:48", "has": "socket.connect(InetSocketAddress(address, port)"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpConnectExecutor.kt:48, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/PingExecutor.kt:43 |  | piattaforma di integrazione | target of the ping and TCP checks | ICMP echo and TCP connections |  |
| DNS resolver | servizio o API | external |  |  | The resolver of a DNS monitor, the system one by default. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsResolveExecutor.kt:55", "has": "SimpleResolver(resolverHost)"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsResolveExecutor.kt:55 |  | piattaforma di integrazione | server that answers the DNS checks | DNS queries over UDP or TCP |  |
| Outbound proxy | gateway | external |  |  | A proxy the HTTP, certificate and TCP checks can go through. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/proxy/ProxyTunnel.kt:94", "has": "socket.connect(InetSocketAddress(address, proxy.port)"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/proxy/ProxyTunnel.kt:94 |  | provider | way out to targets that are not reachable directly | HTTP CONNECT or SOCKS5 tunnels |  |
| Connectivity targets | servizio o API | external |  |  | Public addresses, 1.1.1.1:53 and 8.8.8.8:53 by default. |  | `[{"at": "app/src/main/resources/application.yml:180", "has": "1.1.1.1:53"}]` | app/src/main/resources/application.yml:180 |  | provider | proof that the instance itself is online | TCP connections |  |
| Heartbeat sender | servizio o API | external |  |  | A cron job, backup or device that calls the heartbeat address of a push monitor. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt:13", "has": "/{clientSecret}"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt:13 |  | piattaforma di integrazione | monitored job or device that reports itself | HTTP requests to the heartbeat address |  |
| API client | servizio o API | external |  |  | A script or an integration that calls the REST API. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:43", "has": "api-user"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:41 |  | piattaforma di integrazione | automation that uses the REST API | HTTP requests with an API key |  |
| MCP client | servizio o API | external |  |  | An AI assistant connected to the MCP server. |  | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:48", "has": "mcp-user"}]` | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:48 |  | piattaforma di integrazione | AI assistant that uses the MCP tools | MCP over HTTP with its own API key |  |
| Kubernetes | servizio o API | external |  |  | The cluster the Helm chart installs into. |  | `[{"at": "helm/kuvasz-uptime/templates/deployment.yaml:2", "has": "kind: Deployment"}]` | helm/kuvasz-uptime/templates/deployment.yaml:1 | kubernetes | provider | cluster that runs an instance installed with the chart | Helm chart with probes on the health endpoint |  |
| Github Actions | servizio o API | external |  |  | Runs the checks, the image and chart releases and the documentation deploy. |  | `[{"at": ".github/workflows/main.yml:1", "has": "name: CI"}]` | .github/workflows/main.yml:1 | github.actions | provider | continuous integration and releases | workflows in the repository |  |
| Docker Hub | servizio o API | external |  |  | Holds kuvaszmonitoring/kuvasz. |  | `[{"at": ".github/workflows/docker.yml:21", "has": "kuvaszmonitoring/kuvasz"}]` | .github/workflows/docker.yml:114 | docker-hub | provider | registry of the released image | image pushes from the release workflow |  |
| GitHub Container Registry | servizio o API | external |  |  | Holds the packaged chart. |  | `[{"at": ".github/workflows/helm.yml:41", "has": "oci://ghcr.io"}]` | .github/workflows/helm.yml:41 |  | provider | registry of the Helm chart | OCI push from the release workflow |  |
| Codecov | servizio o API | external |  |  | Receives the coverage report. |  | `[{"at": ".github/workflows/main.yml:139", "has": "codecov/codecov-action"}]` | .github/workflows/main.yml:139 | codecov | provider | test coverage reports | upload from the CI |  |
| Github Pages | servizio o API | external |  |  | Serves kuvasz-uptime.dev. |  | `[{"at": ".github/workflows/docs-deploy.yml:34", "has": "mkdocs gh-deploy"}]` | .github/workflows/docs-deploy.yml:34 | github.pages | provider | hosting of the documentation site | push of the built site |  |
| Cloudflare Web Analytics | servizio o API | external |  |  | Counts the visits of the documentation. |  | `[{"at": "docs/overrides/main.html:5", "has": "static.cloudflareinsights.com"}]` | docs/overrides/main.html:5 | cloudflare | provider | visits of the documentation site | beacon script in the pages |  |
| npm registry | servizio o API | external |  |  | Serves the KaTeX package the documentation build vendors. |  | `[{"at": "docs/overrides/hooks/katex.py:17", "has": "https://registry.npmjs.org/katex"}]` | docs/overrides/hooks/katex.py:17 | npm | provider | source of the KaTeX files of the documentation | tarball download at build time |  |
| Dependabot | servizio o API | external |  |  | Updates the Gradle and GitHub Actions dependencies. |  | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: gradle"}]` | .github/dependabot.yml:3 | dependabot | provider | dependency updates | daily pull requests |  |
| Web UI | applicazione |  | Kuvasz Uptime | Browser | The server-rendered web interface: pages written with kotlinx.html, refreshed with htmx and made interactive with Alpine.js. | ui, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui | `[{"at": "ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/Layout.kt:93", "has": "htmx.2.0.11.min.js"}]` |  |  |  |  |  |  |
| Sign in | schermata |  | Web UI | Browser | The login page: a user name and password form, or one button to the OIDC provider. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt | `[{"at": "ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:84", "has": "/auth/login"}]` |  |  |  |  |  | GET /login |
| Dashboard | schermata |  | Web UI | Browser | Overall status, uptime, recent incidents, certificates and maintenance windows over a period. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/ui | `[{"at": "ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt:34", "has": "/fragments/dashboard"}]` |  |  |  |  |  | GET /, GET /fragments/dashboard, GET /fragments/connectivity-badge |
| Monitors | schermata |  | Web UI | Browser | The group of the monitor screens: a list, a details page and a create or edit form per monitor type. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor | `[{"at": "ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorTypeUiConfig.kt:36", "has": "-monitors"}]` |  |  |  |  |  |  |
| HTTP & SSL monitors | schermata |  | Monitors | Browser | List and details of the HTTP monitors and their certificates. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/http, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/http, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt:33", "has": "/http-monitors"}]` |  |  |  |  |  | GET /http-monitors, GET /http-monitors/{monitorId}, GET /http-monitors/fragments/list, GET /http-monitors/fragments/details-heading/{monitorId} |
| Push monitors | schermata |  | Monitors | Browser | List and details of the push monitors. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/push, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/push, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt:33", "has": "/push-monitors"}]` |  |  |  |  |  | GET /push-monitors, GET /push-monitors/{monitorId}, GET /push-monitors/fragments/list, GET /push-monitors/fragments/details-heading/{monitorId} |
| ICMP monitors | schermata |  | Monitors | Browser | List and details of the ping monitors. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/icmp, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/icmp, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt:33", "has": "/icmp-monitors"}]` |  |  |  |  |  | GET /icmp-monitors, GET /icmp-monitors/{monitorId}, GET /icmp-monitors/fragments/list, GET /icmp-monitors/fragments/details-heading/{monitorId} |
| TCP monitors | schermata |  | Monitors | Browser | List and details of the TCP port monitors. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/tcp, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/tcp, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt:33", "has": "/tcp-monitors"}]` |  |  |  |  |  | GET /tcp-monitors, GET /tcp-monitors/{monitorId}, GET /tcp-monitors/fragments/list, GET /tcp-monitors/fragments/details-heading/{monitorId} |
| DNS monitors | schermata |  | Monitors | Browser | List and details of the DNS monitors, with the last resolved records. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/dns, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/dns, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt:35", "has": "/dns-monitors"}]` |  |  |  |  |  | GET /dns-monitors, GET /dns-monitors/{monitorId}, GET /dns-monitors/fragments/list, GET /dns-monitors/fragments/details-heading/{monitorId}, GET /dns-monitors/fragments/snapshot/{monitorId} |
| Docker monitors | schermata |  | Monitors | Browser | List and details of the container monitors, with their CPU and memory. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/docker, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/docker, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt:33", "has": "/docker-monitors"}]` |  |  |  |  |  | GET /docker-monitors, GET /docker-monitors/{monitorId}, GET /docker-monitors/fragments/list, GET /docker-monitors/fragments/details-heading/{monitorId} |
| Incidents | schermata |  | Web UI | Browser | The list of the incidents and the page of one incident with its timeline and notes. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/incident, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt:25", "has": "/incidents"}]` |  |  |  |  |  | GET /incidents, GET /incidents/fragments/list, GET /incidents/fragments/monitor/{incidentType}/{monitorId}, GET /incidents/{incidentType}/{eventId}, GET /incidents/fragments/details/{incidentType}/{eventId} |
| Integrations | schermata |  | Web UI | Browser | The configured notification integrations, with a button that sends a test message. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Integrations.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:83", "has": "/integrations"}]` |  |  |  |  |  | GET /integrations |
| Status pages | schermata |  | Web UI | Browser | The list and the details of the status pages, where the administrator creates and edits them. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPages.kt, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPageDetails.kt, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt:20", "has": "/status-pages"}]` |  |  |  |  |  | GET /status-pages, GET /status-pages/{statusPageId}, GET /status-pages/fragments/list |
| Maintenance windows | schermata |  | Web UI | Browser | The list and the details of the maintenance windows. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt:20", "has": "/maintenance-windows"}]` |  |  |  |  |  | GET /maintenance-windows, GET /maintenance-windows/{maintenanceWindowId}, GET /maintenance-windows/fragments/details-heading/{maintenanceWindowId}, GET /maintenance-windows/fragments/list |
| Settings | schermata |  | Web UI | Browser | The effective configuration, the appearance choices and the backup and restore menu. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:72", "has": "/settings"}]` |  |  |  |  |  | GET /settings |
| Public status page | schermata |  | Web UI | Browser | The page visitors see: system status, uptime history, incidents and maintenance of the chosen monitors. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/PublicStatusPage.kt, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/StatusPageLayout.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt:50", "has": "/{slug}"}]` |  |  |  |  |  | GET /status, GET /status/{slug} |
| Browser script | funzionalità |  | Web UI | Browser | The Alpine.js components of the pages: forms, toggles, charts, imports and the calls to the REST API. | ui/src/main/resources/js/kuvasz.js | `[{"at": "ui/src/main/resources/js/kuvasz.js:210", "has": "crudRequests"}]` |  |  |  |  |  |  |
| Theme choice store | altro |  | Web UI | Browser | The browser's local storage, which keeps the theme of the viewer. | ui/src/main/resources/js/kuvasz.js | `[{"at": "ui/src/main/resources/js/kuvasz.js:6", "has": "localStorage.setItem('kuvasz-theme'"}]` |  |  |  |  |  |  |
| Server | servizio o API |  | Kuvasz Uptime |  | The Micronaut application that serves the UI and the APIs, runs the checks and sends the notifications. | app | `[{"at": "app/build.gradle.kts:141", "has": "com.kuvaszuptime.kuvasz.Application"}]` |  |  |  |  |  |  |
| REST API | servizio o API |  | Server |  | The JSON API, versions 2 and 3, and the internal routes of the UI. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/Paths.kt:3", "has": "API_V2_PREFIX = \"/api/v2\""}]` |  |  |  |  |  |  |
| Monitor API | servizio o API |  | REST API |  | Create, read, change and delete the monitors of the six types, with their events and statistics. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorActions.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpMonitorActions.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/PushMonitorActions.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/IcmpMonitorActions.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpMonitorActions.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsMonitorActions.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerMonitorActions.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt:40", "has": "/http-monitors"}]` |  |  |  |  |  | GET /api/v2/http-monitors, POST /api/v2/http-monitors, GET /api/v2/http-monitors/{monitorId}, PATCH /api/v2/http-monitors/{monitorId}, DELETE /api/v2/http-monitors/{monitorId}, GET /api/v2/http-monitors/{monitorId}/uptime-events, GET /api/v2/http-monitors/{monitorId}/ssl-events, GET /api/v2/http-monitors/{monitorId}/stats, GET /api/v2/http-monitors/stats, GET /api/v2/push-monitors, POST /api/v2/push-monitors, GET /api/v2/push-monitors/{monitorId}, PATCH /api/v2/push-monitors/{monitorId}, DELETE /api/v2/push-monitors/{monitorId}, GET /api/v2/push-monitors/{monitorId}/uptime-events, GET /api/v2/push-monitors/{monitorId}/stats, GET /api/v2/push-monitors/stats, GET /api/v2/icmp-monitors, POST /api/v2/icmp-monitors, GET /api/v2/icmp-monitors/{monitorId}, PATCH /api/v2/icmp-monitors/{monitorId}, DELETE /api/v2/icmp-monitors/{monitorId}, GET /api/v2/icmp-monitors/{monitorId}/uptime-events, GET /api/v2/icmp-monitors/{monitorId}/stats, GET /api/v2/icmp-monitors/stats, GET /api/v2/tcp-monitors, POST /api/v2/tcp-monitors, GET /api/v2/tcp-monitors/{monitorId}, PATCH /api/v2/tcp-monitors/{monitorId}, DELETE /api/v2/tcp-monitors/{monitorId}, GET /api/v2/tcp-monitors/{monitorId}/uptime-events, GET /api/v2/tcp-monitors/{monitorId}/stats, GET /api/v2/tcp-monitors/stats, GET /api/v2/dns-monitors, POST /api/v2/dns-monitors, GET /api/v2/dns-monitors/{monitorId}, PATCH /api/v2/dns-monitors/{monitorId}, DELETE /api/v2/dns-monitors/{monitorId}, GET /api/v2/dns-monitors/{monitorId}/uptime-events, GET /api/v2/dns-monitors/{monitorId}/stats, GET /api/v2/dns-monitors/stats, GET /api/v2/docker-monitors, POST /api/v2/docker-monitors, GET /api/v2/docker-monitors/{monitorId}, PATCH /api/v2/docker-monitors/{monitorId}, DELETE /api/v2/docker-monitors/{monitorId}, GET /api/v2/docker-monitors/{monitorId}/uptime-events, GET /api/v2/docker-monitors/{monitorId}/stats, GET /api/v2/docker-monitors/stats, GET /api/v3/http-monitors, GET /api/v3/http-monitors/{monitorId}/uptime-events, GET /api/v3/http-monitors/{monitorId}/ssl-events, GET /api/v3/push-monitors, GET /api/v3/push-monitors/{monitorId}/uptime-events, GET /api/v3/icmp-monitors, GET /api/v3/icmp-monitors/{monitorId}/uptime-events, GET /api/v3/tcp-monitors, GET /api/v3/tcp-monitors/{monitorId}/uptime-events, GET /api/v3/dns-monitors, GET /api/v3/dns-monitors/{monitorId}/uptime-events, GET /api/v3/docker-monitors, GET /api/v3/docker-monitors/{monitorId}/uptime-events |
| Heartbeat API | servizio o API |  | REST API |  | The anonymous addresses a monitored job calls to report that it is alive or that it failed. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatController.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatController.kt:23", "has": "/push-monitors/heartbeats"}]` |  |  |  |  |  | POST /api/v2/push-monitors/heartbeats/{clientSecret}, GET /api/v2/push-monitors/heartbeats/{clientSecret}, POST /api/v2/push-monitors/heartbeats/{clientSecret}/failure, GET /api/v2/push-monitors/heartbeats/{clientSecret}/failure |
| Backup API | servizio o API |  | REST API |  | Export and import of the monitors, the status pages and the maintenance windows as YAML files. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorController.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorOperations.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::importYamlStatusPages, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::importYamlMaintenanceWindows | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorOperations.kt:16", "has": "/export/yaml"}]` |  |  |  |  |  | GET /api/v2/monitors/export/yaml, POST /api/v2/monitors/import/yaml, GET /api/v2/status-pages/export/yaml, POST /api/v2/status-pages/import/yaml, GET /api/v2/maintenance-windows/export/yaml, POST /api/v2/maintenance-windows/import/yaml |
| Incident API | servizio o API |  | REST API |  | Reads the incidents and writes their notes. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/incident | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt:36", "has": "/incidents"}]` |  |  |  |  |  | GET /api/v2/incidents, GET /api/v2/incidents/{incidentType}/{eventId}, POST /api/v2/incidents/{incidentType}/{eventId}/notes, PATCH /api/v2/incidents/notes/{incidentNoteId}, DELETE /api/v2/incidents/notes/{incidentNoteId}, GET /api/v3/incidents, GET /api/v3/incidents/{incidentType} |
| Integration API | servizio o API |  | REST API |  | Lists the configured integrations and sends a test message through one. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:47", "has": "/integrations"}]` |  |  |  |  |  | GET /api/v2/integrations, POST /api/v2/integrations/{integrationId}/test |
| Status page API | servizio o API |  | REST API |  | Create, read, change and delete the status pages, with the data they show. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt:58", "has": "/status-pages"}]` |  |  |  |  |  | GET /api/v2/status-pages, POST /api/v2/status-pages, GET /api/v2/status-pages/{statusPageId}, PATCH /api/v2/status-pages/{statusPageId}, DELETE /api/v2/status-pages/{statusPageId}, GET /api/v2/status-pages/{statusPageId}/details, GET /api/v3/status-pages |
| Maintenance window API | servizio o API |  | REST API |  | Create, read, change and delete the maintenance windows. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt:48", "has": "/maintenance-windows"}]` |  |  |  |  |  | GET /api/v2/maintenance-windows, POST /api/v2/maintenance-windows, GET /api/v2/maintenance-windows/{maintenanceWindowId}, PATCH /api/v2/maintenance-windows/{maintenanceWindowId}, DELETE /api/v2/maintenance-windows/{maintenanceWindowId}, GET /api/v3/maintenance-windows |
| Settings API | servizio o API |  | REST API |  | Reads the effective settings, the Docker hosts and the proxies. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/settings, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/docker, app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/proxy, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SettingsRepository.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/settings/SettingsController.kt:21", "has": "/settings"}]` |  |  |  |  |  | GET /api/v2/settings, GET /api/v2/docker-hosts, GET /api/v2/proxies |
| Internal UI API | servizio o API |  | REST API |  | Routes only the web UI calls: chart data, categories, monitor names, containers of a host and cron validation. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorChartService.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/Paths.kt:5", "has": "/api/internal"}]` |  |  |  |  |  | GET /api/internal/categories, GET /api/internal/docker-hosts/{dockerHostName}/containers, GET /api/internal/monitor-charts/http/{monitorId}, GET /api/internal/monitor-charts/tcp/{monitorId}, GET /api/internal/monitor-charts/dns/{monitorId}, GET /api/internal/monitor-charts/icmp/{monitorId}, GET /api/internal/monitor-charts/docker/{monitorId}, GET /api/internal/monitors, GET /api/internal/validation/cron |
| Management endpoints | servizio o API |  | Server |  | The health and Prometheus endpoints of the framework. | app/src/main/resources/application.yml, app/src/main/resources/swagger/additional-endpoints.yml | `[{"at": "app/src/main/resources/application.yml:129", "has": "all.path: /api/v2/"}]` |  |  |  |  |  | GET /api/v2/health, GET /api/v2/prometheus |
| MCP server | servizio o API |  | Server |  | 51 tools over HTTP with which an AI assistant reads and changes the instance. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt:72", "has": "CREATE_HTTP_MONITOR"}]` |  |  |  |  |  | POST /mcp |
| Authentication | autenticazione |  | Server |  | Checks the admin credentials, the OIDC identity and the API keys, and keeps the session in a signed cookie. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security, app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/AuthConfig.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebAuthProvider.kt:28", "has": "authConfig.username"}]` |  |  |  |  |  | POST /auth/login, GET /auth/logout, GET /oauth/login/oidc, GET /oauth/callback/oidc, GET /oauth/logout |
| Uptime checks | funzionalità |  | Server |  | The group of the jobs that check the monitors at their own interval. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/network, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/proxy, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/docker | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:161", "has": "scheduleWithFixedDelay"}]` |  |  |  |  |  |  |
| HTTP check | lavoro a orario |  | Uptime checks |  | Requests the address of each HTTP monitor and evaluates status, body, headers and response time. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpCheckScheduler.kt:55", "has": "uptimeChecker.check(monitor"}]` |  |  |  |  |  |  |
| SSL check | lavoro a orario |  | Uptime checks |  | Once a day validates the certificate of an HTTP monitor and its expiry. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl/SSLChecker.kt:39", "has": "sslValidator.validateHttps"}]` |  |  |  |  |  |  |
| Ping check | lavoro a orario |  | Uptime checks |  | Pings the host of each ICMP monitor with the system's ping command. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/IcmpUptimeChecker.kt:35", "has": "pingExecutor.execute"}]` |  |  |  |  |  |  |
| TCP check | lavoro a orario |  | Uptime checks |  | Opens a connection to the port of each TCP monitor. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpUptimeChecker.kt:63", "has": "connectExecutor.execute"}]` |  |  |  |  |  |  |
| DNS check | lavoro a orario |  | Uptime checks |  | Resolves the records of each DNS monitor, matches them and detects changes. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsUptimeChecker.kt:45", "has": "resolveExecutor.execute"}]` |  |  |  |  |  |  |
| Docker check | lavoro a orario |  | Uptime checks |  | Inspects the container of each Docker monitor and samples its CPU and memory. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/docker | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:61", "has": ".inspectContainer("}]` |  |  |  |  |  |  |
| Heartbeat check | lavoro a orario |  | Uptime checks |  | Every 5 seconds looks for push monitors whose heartbeat is late. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt:75", "has": "fixedDelay = \"5s\""}]` |  |  |  |  |  |  |
| Connectivity check | lavoro a orario |  | Server |  | Probes public addresses, so that the checks are suspended when the instance itself is offline. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity, app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/ConnectivityCheckConfig.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt:201", "has": "scheduleWithFixedDelay"}]` |  |  |  |  |  |  |
| Maintenance scheduler | lavoro a orario |  | Server |  | Fires the start and the end of the maintenance windows and says which monitors are under maintenance. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowCalculator.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowService.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt:130", "has": "taskScheduler.schedule(delayUntil(start))"}]` |  |  |  |  |  |  |
| Database cleanup | lavoro a orario |  | Server |  | Every night deletes the events and the metrics older than their retention. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt:50", "has": "0 2 * * *"}]` |  |  |  |  |  |  |
| Version check | lavoro a orario |  | Server |  | Every 12 hours asks GitHub for the latest release. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:31", "has": "fixedDelay = \"12h\""}]` |  |  |  |  |  |  |
| Event dispatcher | funzionalità |  | Server |  | The in-memory bus that carries monitor, certificate, maintenance and note events to their subscribers. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/EventDispatcher.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DispatcherFactory.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/EventDispatcher.kt:64", "has": "fun dispatch(event: MonitorEvent<*>)"}]` |  |  |  |  |  |  |
| Event history writer | funzionalità |  | Server |  | Records the state changes of the monitors and the integrations they were notified to. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:47", "has": "fun handleUptimeMonitorEvent"}]` |  |  |  |  |  |  |
| Event log | funzionalità |  | Server |  | Writes the state changes to the application log. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/LogEventHandler.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/LogEventHandler.kt:44", "has": "logger.info(message)"}]` |  |  |  |  |  |  |
| Integration registry | funzionalità |  | Server |  | The integrations read from the configuration and the choice of those that receive an event. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/IntegrationRepository.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/IntegrationProvider.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/IntegrationRepository.kt:140", "has": "getEffectiveIntegrations"}]` |  |  |  |  |  |  |
| Notifications | funzionalità |  | Server |  | The group of the senders, one for each kind of integration. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/RTCMessageEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TestableNotificationService.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TextMessageService.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/factories | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt:26", "has": "subscribeToUptimeMonitorEvents"}]` |  |  |  |  |  |  |
| E-mail notifications | funzionalità |  | Notifications |  | Composes and sends the e-mail messages. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SMTPEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SMTPMailer.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/EmailTestService.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/factories/EmailFactory.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SMTPEventHandler.kt:45", "has": "smtpMailer::sendAsync"}]` |  |  |  |  |  |  |
| Slack webhook notifications | funzionalità |  | Notifications |  | Posts messages to a Slack incoming webhook. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackWebhookService.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackWebhookService.kt:23", "has": "HttpRequest.POST(webhookUrl, message)"}]` |  |  |  |  |  |  |
| Slack bot notifications | funzionalità |  | Notifications |  | Opens a thread per incident, follows it with replies and reactions and mirrors the notes. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:197", "has": "slackBotService.postMessage"}]` |  |  |  |  |  |  |
| Discord notifications | funzionalità |  | Notifications |  | Posts messages to a Discord webhook. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DiscordEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/DiscordWebhookService.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DiscordEventHandler.kt:16", "has": "discordWebhookService"}]` |  |  |  |  |  |  |
| Telegram notifications | funzionalità |  | Notifications |  | Sends messages with a Telegram bot. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/TelegramEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/TelegramEventHandler.kt:16", "has": "telegramAPIService"}]` |  |  |  |  |  |  |
| Microsoft Teams notifications | funzionalità |  | Notifications |  | Posts cards to a Teams webhook. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/MsTeamsEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/MsTeamsWebhookService.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/factories/MsTeamsCardFactory.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/MsTeamsEventHandler.kt:37", "has": "msTeamsWebhookService.sendEvent"}]` |  |  |  |  |  |  |
| PagerDuty notifications | funzionalità |  | Notifications |  | Triggers and resolves alerts with a deduplication key. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PagerdutyEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyAPIClient.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyTestService.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PagerdutyEventHandler.kt:120", "has": "apiClient.triggerAlert"}]` |  |  |  |  |  |  |
| Pushover notifications | funzionalità |  | Notifications |  | Sends push messages and cancels the emergency ones when the incident ends. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PushoverEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/factories/PushoverMessageFactory.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PushoverEventHandler.kt:39", "has": "pushoverService.sendEvent"}]` |  |  |  |  |  |  |
| Apprise notifications | funzionalità |  | Notifications |  | Posts messages to an Apprise server. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/AppriseEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/AppriseService.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/factories/AppriseMessageFactory.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/AppriseEventHandler.kt:37", "has": "appriseService.sendEvent"}]` |  |  |  |  |  |  |
| Webhook notifications | funzionalità |  | Notifications |  | Sends a request with a Pebble-templated address, headers and payload. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/WebhookEventHandler.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/GenericWebhookService.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/factories/WebhookMessageFactory.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/factories/WebhookTemplateEngineFactory.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/WebhookEventHandler.kt:41", "has": "webhookService.sendWebhookEvent"}]` |  |  |  |  |  |  |
| Metrics exporters | funzionalità |  | Server |  | Gauges of status, latency, certificate expiry and container usage, kept up to date from the events. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics/GaugeExporter.kt:46", "has": "gauge.register(meterRegistry)"}]` |  |  |  |  |  |  |
| Status page data | funzionalità |  | Server |  | Computes the content of a status page from monitors, events and maintenance windows. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/StatCalculator.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageDataActions.kt:117", "has": "fun getStatusPageData"}]` |  |  |  |  |  |  |
| Status page cache | altro |  | Server |  | The in-memory Caffeine caches of the status page content, kept 5 minutes by default. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageCacheInvalidator.kt, app/src/main/resources/application.yml | `[{"at": "app/src/main/resources/application.yml:119", "has": "status-pages:"}]` |  |  |  |  |  |  |
| Configuration import | funzionalità |  | Server |  | At start reconciles the monitors, status pages and maintenance windows of the YAML file with the database and starts the jobs; the importers also serve the backups. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorImporter.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageImporter.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowImporter.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/config | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:129", "has": "fun bootstrap()"}]` |  |  |  |  |  |  |
| Configuration file | filesystem |  | Server |  | The kuvasz.yml an operator mounts at /config: integrations, monitors, hosts, proxies and settings. | app/docker/bootstrap/config/kuvasz.yml, app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/YamlConfigPropertySourceLoader.kt | `[{"at": "app/docker/Dockerfile:7", "has": "MICRONAUT_CONFIG_FILES=/config/kuvasz.yml"}]` |  |  |  |  |  |  |
| Temporary export file | filesystem |  | Server |  | The temporary YAML file an export writes and streams. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export/ExportHandler.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export/ExportHandler.kt:17", "has": "File.createTempFile"}]` |  |  |  |  |  |  |
| Database | database |  | Kuvasz Uptime | Postgres | The kuvasz schema, created by Flyway migrations and read and written with jOOQ. | model/src/main/resources/db/migration, model/src/jooq, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories, app/src/main/kotlin/com/kuvaszuptime/kuvasz/database | `[{"at": "app/src/main/resources/application.yml:142", "has": "schema: 'kuvasz'"}]` |  |  |  |  |  |  |
| Monitor | entità |  | Database | Database | What is watched, whatever its type: one table per type behind one record interface. | model/src/main/java/com/kuvaszuptime/kuvasz/jooq/MonitorRecord.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorRepository.kt | `[{"at": "app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorRepository.kt:99", "has": "fun findById(monitorId: Long"}]` |  |  |  |  |  |  |
| HTTP monitor | entità |  | Monitor | Database | An address to request, with its expectations. | store:kuvasz/http_monitor, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/HttpMonitor.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt | `[{"at": "model/src/main/resources/db/migration/V13__Explicit_monitor_tables.sql:1", "has": "RENAME TO http_monitor"}]` |  |  |  |  |  |  |
| Push monitor | entità |  | Monitor | Database | A job that must send a heartbeat in time. | store:kuvasz/push_monitor, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/PushMonitor.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt | `[{"at": "model/src/main/resources/db/migration/V15__Push_monitors.sql:1", "has": "CREATE TABLE push_monitor"}]` |  |  |  |  |  |  |
| ICMP monitor | entità |  | Monitor | Database | A host to ping. | store:kuvasz/icmp_monitor, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/IcmpMonitor.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt | `[{"at": "model/src/main/resources/db/migration/V20__ICMP_monitors.sql:1", "has": "CREATE TABLE icmp_monitor"}]` |  |  |  |  |  |  |
| TCP monitor | entità |  | Monitor | Database | A port to connect to. | store:kuvasz/tcp_monitor, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/TcpMonitor.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt | `[{"at": "model/src/main/resources/db/migration/V22__TCP_monitors.sql:1", "has": "CREATE TABLE tcp_monitor"}]` |  |  |  |  |  |  |
| DNS monitor | entità |  | Monitor | Database | A name to resolve, with the records it must answer. | store:kuvasz/dns_monitor, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/DnsMonitor.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt | `[{"at": "model/src/main/resources/db/migration/V23__DNS_monitors.sql:4", "has": "CREATE TABLE dns_monitor"}]` |  |  |  |  |  |  |
| Docker monitor | entità |  | Monitor | Database | A container of a Docker host to inspect. | store:kuvasz/docker_monitor, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/DockerMonitor.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt | `[{"at": "model/src/main/resources/db/migration/V28__Docker_monitors.sql:1", "has": "CREATE TABLE docker_monitor"}]` |  |  |  |  |  |  |
| Uptime event | entità |  | Database | Database | A period in which a monitor was up or down, one table per monitor type; a down period is an incident. | store:kuvasz/http_uptime_event, store:kuvasz/push_uptime_event, store:kuvasz/icmp_uptime_event, store:kuvasz/tcp_uptime_event, store:kuvasz/dns_uptime_event, store:kuvasz/docker_uptime_event, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/UptimeEventRepository.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpUptimeEventRepository.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentRepository.kt | `[{"at": "model/src/main/resources/db/migration/V13__Explicit_monitor_tables.sql:2", "has": "RENAME TO http_uptime_event"}]` |  |  |  |  |  |  |
| SSL event | entità |  | Database | Database | A period in which a certificate was valid, invalid or about to expire. | store:kuvasz/ssl_event, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/SslEvent.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SSLEventRepository.kt | `[{"at": "model/src/main/resources/db/migration/V5__Add_ssl_monitoring_related_objects.sql:3", "has": "CREATE TABLE ssl_event"}]` |  |  |  |  |  |  |
| Metrics log | entità |  | Database | Database | The measurements of each check: latency, packet loss, CPU and memory. | store:kuvasz/http_latency_log, store:kuvasz/icmp_metrics_log, store:kuvasz/tcp_metrics_log, store:kuvasz/dns_metrics_log, store:kuvasz/docker_metrics_log, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpLatencyLogRepository.kt | `[{"at": "model/src/main/resources/db/migration/V13__Explicit_monitor_tables.sql:3", "has": "RENAME TO http_latency_log"}]` |  |  |  |  |  |  |
| Pending failure | entità |  | Database | Database | The count of consecutive failures below the threshold of a monitor. | store:kuvasz/pending_failure, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/PendingFailure.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PendingFailureRepository.kt | `[{"at": "model/src/main/resources/db/migration/V18__Fix_failure_thresholds.sql:9", "has": "CREATE TABLE pending_failure"}]` |  |  |  |  |  |  |
| DNS snapshot | entità |  | Database | Database | The last records a DNS monitor resolved, the base of the change detection. | store:kuvasz/dns_resolution_snapshot, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/DnsResolutionSnapshot.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsResolutionSnapshotRepository.kt | `[{"at": "model/src/main/resources/db/migration/V23__DNS_monitors.sql:84", "has": "CREATE TABLE dns_resolution_snapshot"}]` |  |  |  |  |  |  |
| Incident note | entità |  | Database | Database | A note about an incident, public or private. | store:kuvasz/incident_note, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/IncidentNote.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentNoteRepository.kt | `[{"at": "model/src/main/resources/db/migration/V34__Incident_notes.sql:3", "has": "CREATE TABLE incident_note"}]` |  |  |  |  |  |  |
| Status page | entità |  | Database | Database | A page with its address, its visibility and the monitors it shows. | store:kuvasz/status_page, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/StatusPage.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/StatusPageRepository.kt | `[{"at": "model/src/main/resources/db/migration/V14__Status_pages.sql:1", "has": "CREATE TABLE status_page"}]` |  |  |  |  |  |  |
| Maintenance window | entità |  | Database | Database | A planned, recurring or manual pause of the checks of some monitors. | store:kuvasz/maintenance_window, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/MaintenanceWindow.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MaintenanceWindowRepository.kt | `[{"at": "model/src/main/resources/db/migration/V21__Maintenance_windows.sql:1", "has": "CREATE TABLE maintenance_window"}]` |  |  |  |  |  |  |
| Integration thread | entità |  | Database | Database | The Slack thread of an incident or of a maintenance window. | store:kuvasz/integration_thread, model/src/jooq/java/com/kuvaszuptime/kuvasz/jooq/tables/IntegrationThread.java, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IntegrationThreadRepository.kt | `[{"at": "model/src/main/resources/db/migration/V35__Integration_threads.sql:3", "has": "CREATE TABLE integration_thread"}]` |  |  |  |  |  |  |
| Domain model | funzionalità |  | Kuvasz Uptime |  | The library with the data transfer objects, events, message formatters, validation and the generated jOOQ classes. | model | `[{"at": "model/build.gradle.kts:29", "has": "micronaut.minimal.library"}]` |  |  |  |  |  |  |
| Translations and utilities | funzionalità |  | Kuvasz Uptime |  | The library with the English, French and Polish messages and the shared helpers. | shared | `[{"at": "shared/build.gradle.kts:7", "has": "i18n4k"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Kuvasz Uptime | Browser | The MkDocs site of the product. | docs | `[{"at": "docs/mkdocs.yml:1", "has": "site_name: Kuvasz Uptime"}]` |  |  |  |  |  |  |
| Documentation pages | schermata |  | Documentation site | Browser | The pages of features, setup, management, changelog and upgrade notes. | docs/docs, docs/overrides | `[{"at": "docs/mkdocs.yml:30", "has": "name: material"}]` |  |  |  |  |  |  |
| Distribution | altro |  | Kuvasz Uptime |  | What builds, checks, packages and installs the product. | app/docker, helm, docker-examples, docker-build.sh, .github, gradle, build.gradle.kts, settings.gradle.kts, config | `[{"at": "docker-build.sh:19", "has": "./gradlew :app:dockerLayers"}]` |  |  |  |  |  |  |
| Docker image | altro |  | Distribution |  | The container image with a JDK AOT cache trained at build time. | app/docker, app/.dockerignore, docker-build.sh | `[{"at": "app/docker/Dockerfile:30", "has": "RUN /training/train.sh"}]` |  |  |  |  |  |  |
| Helm chart | altro |  | Distribution |  | The chart that installs an instance, and optionally its database, in a cluster. | helm/kuvasz-uptime | `[{"at": "helm/kuvasz-uptime/Chart.yaml:2", "has": "name: kuvasz-uptime"}]` |  |  |  |  |  |  |
| Install script | funzionalità |  | Distribution |  | An interactive script that writes a compose file and starts an instance. | docker-examples | `[{"at": "docker-examples/install.sh:836", "has": "docker compose up -d"}]` |  |  |  |  |  |  |
| Installed compose files | filesystem |  | Distribution |  | The docker-compose.yml and kuvasz.yml the installer writes in the chosen folder. | docker-examples/docker-compose.yml, docker-examples/install.sh | `[{"at": "docker-examples/install.sh:833", "has": "docker-compose.yml"}]` |  |  |  |  |  |  |
| CI workflows | altro |  | Distribution |  | The checks, the releases and the documentation deploy. | .github/workflows, .github/dependabot.yml, codecov.yml | `[{"at": ".github/workflows/main.yml:90", "has": "check:"}]` |  |  |  |  |  |  |
| Gradle build | altro |  | Distribution |  | The multi-project build with its version catalog, static analysis and coverage gate. | build.gradle.kts, settings.gradle.kts, gradle.properties, gradle, gradlew, gradlew.bat, config/detekt | `[{"at": "settings.gradle.kts:22", "has": "include(\"app\", \"model\", \"shared\", \"ui\")"}]` |  |  |  |  |  |  |
| Local development stack | altro |  | Kuvasz Uptime |  | The compose file with Postgres, Keycloak, proxies and an echo server, the development settings and two data seeds. | localdev | `[{"at": "localdev/docker-compose.yml:2", "has": "postgres-16"}]` |  |  |  |  |  |  |
| Capacity benchmark | altro |  | Kuvasz Uptime |  | A Python harness that measures how many monitors an instance of the published image can handle. | benchmark | `[{"at": "benchmark/pyproject.toml:2", "has": "name = \"kbench\""}]` |  |  |  |  |  |  |
| Monitor set generator | funzionalità |  | Capacity benchmark |  | Writes the configuration file of a benchmark step and what each monitor must report. | benchmark/kbench/generate.py, benchmark/config | `[{"at": "benchmark/kbench/generate.py:341", "has": "kuvasz.yml"}]` |  |  |  |  |  |  |
| Generated benchmark files | filesystem |  | Capacity benchmark |  | The generated folder with the set of a step and the results folder with the measures. | benchmark/kbench/generate.py, benchmark/kbench/run.py | `[{"at": "benchmark/kbench/generate.py:343", "has": "expectations.json"}]` |  |  |  |  |  |  |
| Benchmark runner | funzionalità |  | Capacity benchmark |  | Starts the stack, runs the steps and judges whether Kuvasz handled the load. | benchmark/kbench/run.py, benchmark/kbench/stack.py, benchmark/kbench/analyze.py, benchmark/kbench/backfill.py, benchmark/kbench/disksize.py, benchmark/kbench/smoke.py, benchmark/kbench/schema.py | `[{"at": "benchmark/kbench/run.py:478", "has": "campaign"}]` |  |  |  |  |  |  |
| Heartbeat pusher | funzionalità |  | Capacity benchmark |  | Plays the push clients and records the latency of every heartbeat. | benchmark/kbench/pusher.py | `[{"at": "benchmark/kbench/pusher.py:58", "has": "client.post(url)"}]` |  |  |  |  |  |  |
| Load and metrics probes | funzionalità |  | Capacity benchmark |  | Plays UI users and samples the metrics of the instance. | benchmark/kbench/uiload.py, benchmark/kbench/collect.py | `[{"at": "benchmark/kbench/collect.py:200", "has": "/api/v2/prometheus"}]` |  |  |  |  |  |  |
| Benchmark report | funzionalità |  | Capacity benchmark |  | Turns the results into a Markdown report with charts. | benchmark/kbench/report.py | `[{"at": "benchmark/kbench/report.py:327", "has": "report.md"}]` |  |  |  |  |  |  |
| Benchmark stack | altro |  | Capacity benchmark |  | The containers of a run: the published image, Postgres, web and DNS targets and container workloads. | benchmark/compose.yml, benchmark/stack | `[{"at": "benchmark/compose.yml:51", "has": "kuvaszmonitoring/kuvasz"}]` |  |  |  |  |  |  |

## 4. Flows

### Sign-in with user name and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Sign in, Authentication, Browser, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | the Sign in button of the form |

**Effects**

| node | what |
| --- | --- |
| Browser | a signed session cookie with the web and API roles |
| Dashboard | the dashboard opens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Sign in | user name and password | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:91 | InputType.text |
| 2 | Sign in | Authentication | credentials | chiama | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:84 | /auth/login |
| 3 | Authentication | Browser | session cookie | trasferisce | app/src/main/resources/application.yml:44 | authentication: cookie |
| 4 | Authentication | Dashboard | redirect after the login | attiva | app/src/main/resources/application.yml:41 | login-success: / |

### Sign-in with OpenID Connect

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Sign in, Authentication, OpenID Connect provider, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | the Login (OIDC) button |

**Effects**

| node | what |
| --- | --- |
| Browser | a session, when the e-mail is allowed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Sign in | click on Login (OIDC) | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:51 | loginWithOidc |
| 2 | Sign in | Authentication | request of an OIDC login | chiama | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:11 | /oauth/login/oidc |
| 3 | Authentication | OpenID Connect provider | authorization and token requests | chiama | app/src/main/resources/application.yml:73 | oidc: |
| 4 | OpenID Connect provider | Authentication | identity claims | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcAuthenticationMapper.kt:34 | openIdClaims |
| 5 | Authentication | Browser | session cookie | trasferisce | app/src/main/resources/application.yml:44 | authentication: cookie |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Web UI, Authentication, OpenID Connect provider, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web UI | the sign-out item of the navigation |

**Effects**

| node | what |
| --- | --- |
| Browser | no session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Web UI | click on the sign-out item | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:116 | /auth/logout |
| 2 | Web UI | Authentication | logout request | chiama | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:116 | /oauth/logout |
| 3 | Authentication | OpenID Connect provider | end of the provider session | chiama | app/src/main/resources/application.yml:81 | ENABLE_OIDC_END_SESSION |
| 4 | Authentication | Browser | cleared session | trasferisce | app/src/main/resources/application.yml:51 | path: /auth/logout |

### API request with an API key

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | API client, Authentication, Monitor API, Monitor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication | any route under /api/v2 or /api/v3 |

**Effects**

| node | what |
| --- | --- |
| API client | the JSON answer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Authentication | X-API-KEY header | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:25 | X-API-KEY |
| 2 | Authentication | Monitor API | identity with the API role | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:43 | Role.API.alias |
| 3 | Monitor | Monitor API | monitors with their details | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpMonitorActions.kt:101 | monitorRepository.getMonitorsWithDetails |

### Uptime check of an HTTP address

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | HTTP check, HTTP monitor, Maintenance scheduler, Connectivity check, Outbound proxy, Monitored web service, Metrics log, Pending failure, Event history writer, Uptime event, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | HTTP check | the interval of each monitor |

**Effects**

| node | what |
| --- | --- |
| Uptime event | the state of the monitor is recorded |
| Event dispatcher | the event reaches the subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP monitor | HTTP check | enabled monitors | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:91 | fetchByEnabled(enabled = true) |
| 2 | Connectivity check | HTTP check | whether the checks are suspended | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:175 | isCheckSuppressedFor |
| 3 | Maintenance scheduler | HTTP check | whether the monitor is under maintenance | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:176 | isUnderMaintenance |
| 4 | HTTP check | Monitored web service | HTTP request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpUptimeChecker.kt:107 | client.exchange( |
| 5 | HTTP check | Outbound proxy | HTTP request of a proxied monitor | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpUptimeChecker.kt:137 | proxiedHttpClients.clientFor(proxy) |
| 6 | HTTP check | Metrics log | latency | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/NoOpUpDispatcher.kt:27 | insertLatencyForMonitor |
| 7 | HTTP check | Pending failure | failure count | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeEventExt.kt:16 | createOrIncrement |
| 8 | HTTP check | Event history writer | up or down result | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/NoOpUpDispatcher.kt:37 | handleUptimeMonitorEvent |
| 9 | Event history writer | Uptime event | new, ended or prolonged state | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:126 | httpUptimeEventRepository.insertFromMonitorEvent |
| 10 | HTTP check | Event dispatcher | up or down event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpCheckResponseEvaluator.kt:102 | eventDispatcher.dispatch(event) |

### Certificate check of an HTTP monitor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | HTTP check, SSL check, Outbound proxy, Monitored web service, Event history writer, SSL event, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | HTTP check | once a day, the first time 1 to 5 minutes after the start |

**Effects**

| node | what |
| --- | --- |
| SSL event | the state of the certificate is recorded |
| Event dispatcher | the event reaches the subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP check | SSL check | monitor whose certificate is watched | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpCheckScheduler.kt:142 | sslChecker.check(monitor) |
| 2 | SSL event | SSL check | previous state | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl/SSLChecker.kt:38 | getPreviousEventByMonitorId |
| 3 | SSL check | Monitored web service | TLS handshake | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl/SSLChecker.kt:39 | validateHttps |
| 4 | SSL check | Outbound proxy | tunnel to the target | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl/SSLValidator.kt:81 | proxyTunnel.open(proxy |
| 5 | SSL check | Event history writer | valid, invalid or expiring certificate | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl/SSLChecker.kt:64 | handleSSLMonitorEvent |
| 6 | Event history writer | SSL event | state of the certificate | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:178 | sslEventRepository.insertFromMonitorEvent |
| 7 | SSL check | Event dispatcher | certificate event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl/SSLChecker.kt:65 | eventDispatcher.dispatch(event) |

### Ping of a host

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | Ping check, ICMP monitor, Monitored host, Metrics log, Pending failure, Event history writer, Uptime event, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Ping check | the interval of each monitor |

**Effects**

| node | what |
| --- | --- |
| Uptime event | the state of the host is recorded |
| Event dispatcher | the event reaches the subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ICMP monitor | Ping check | enabled monitors | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:91 | fetchByEnabled(enabled = true) |
| 2 | Ping check | Monitored host | ICMP echo requests | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/PingExecutor.kt:43 | ProcessBuilder(command) |
| 3 | Ping check | Metrics log | latency and packet loss | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/IcmpUptimeChecker.kt:49 | latencyLogRepository.insertLog |
| 4 | Ping check | Pending failure | failure count | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/IcmpUptimeChecker.kt:87 | isDownNow(pendingFailureRepository) |
| 5 | Ping check | Event history writer | up or down result | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/IcmpUptimeChecker.kt:99 | handleUptimeMonitorEvent |
| 6 | Event history writer | Uptime event | state of the host | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:132 | icmpUptimeEventRepository.insertFromMonitorEvent |
| 7 | Ping check | Event dispatcher | up or down event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/IcmpUptimeChecker.kt:100 | eventDispatcher.dispatch(event) |

### Connection to a TCP port

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | TCP check, TCP monitor, Monitored host, Outbound proxy, Metrics log, Pending failure, Event history writer, Uptime event, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | TCP check | the interval of each monitor |

**Effects**

| node | what |
| --- | --- |
| Uptime event | the state of the port is recorded |
| Event dispatcher | the event reaches the subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | TCP monitor | TCP check | enabled monitors | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:91 | fetchByEnabled(enabled = true) |
| 2 | TCP check | Monitored host | TCP connection | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpConnectExecutor.kt:48 | socket.connect |
| 3 | TCP check | Outbound proxy | connection of a proxied monitor | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpConnectExecutor.kt:32 | connectThrough(proxy |
| 4 | TCP check | Metrics log | latency | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpUptimeChecker.kt:39 | metricsLogRepository.insertLog |
| 5 | TCP check | Pending failure | failure count | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpUptimeChecker.kt:87 | isDownNow(pendingFailureRepository) |
| 6 | TCP check | Event history writer | up or down result | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpUptimeChecker.kt:98 | handleUptimeMonitorEvent |
| 7 | Event history writer | Uptime event | state of the port | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:135 | tcpUptimeEventRepository.insertFromMonitorEvent |
| 8 | TCP check | Event dispatcher | up or down event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpUptimeChecker.kt:99 | eventDispatcher.dispatch(event) |

### Resolution of a DNS name

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | DNS check, DNS monitor, DNS resolver, Metrics log, Pending failure, DNS snapshot, Event history writer, Uptime event, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | DNS check | the interval of each monitor |

**Effects**

| node | what |
| --- | --- |
| Uptime event | the state of the name is recorded |
| DNS snapshot | the records are kept for the next comparison |
| Event dispatcher | the event reaches the subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DNS monitor | DNS check | enabled monitors | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:91 | fetchByEnabled(enabled = true) |
| 2 | DNS check | DNS resolver | DNS query | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsResolveExecutor.kt:170 | send(queryFor( |
| 3 | DNS check | Metrics log | latency | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsUptimeChecker.kt:56 | metricsLogRepository.insertLog |
| 4 | DNS check | Pending failure | failure count | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsUptimeChecker.kt:91 | isDownNow(pendingFailureRepository) |
| 5 | DNS check | Event history writer | up or down result | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsUptimeChecker.kt:102 | handleUptimeMonitorEvent |
| 6 | Event history writer | Uptime event | state of the name | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:138 | dnsUptimeEventRepository.insertFromMonitorEvent |
| 7 | DNS check | DNS snapshot | resolved records | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsUptimeChecker.kt:154 | snapshotRepository.upsert |
| 8 | DNS check | Event dispatcher | up, down or records-changed event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsUptimeChecker.kt:153 | DnsRecordsChangedEvent |

### Inspection of a Docker container

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | Docker check, Docker monitor, Docker daemon, Metrics log, Pending failure, Event history writer, Uptime event, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Docker check | the interval of each monitor |

**Effects**

| node | what |
| --- | --- |
| Uptime event | the state of the container is recorded |
| Event dispatcher | the event reaches the subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker monitor | Docker check | enabled monitors | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:91 | fetchByEnabled(enabled = true) |
| 2 | Docker check | Docker daemon | inspection of the container | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:61 | .inspectContainer( |
| 3 | Docker check | Docker daemon | CPU and memory sample | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:116 | client.containerStats |
| 4 | Docker check | Metrics log | latency, CPU, memory and restarts | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:95 | metricsLogRepository.insertLog |
| 5 | Docker check | Pending failure | failure count | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:180 | isDownNow(pendingFailureRepository) |
| 6 | Docker check | Event history writer | up or down result | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:139 | handleUptimeMonitorEvent |
| 7 | Event history writer | Uptime event | state of the container | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:141 | dockerUptimeEventRepository.insertFromMonitorEvent |
| 8 | Docker check | Event dispatcher | up, down or restarted event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:160 | eventDispatcher.dispatch( |

### Heartbeat of a monitored job

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | Heartbeat sender, Heartbeat API, Monitor API, Push monitor, Pending failure, Event history writer, Uptime event, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Heartbeat API | POST or GET /api/v2/push-monitors/heartbeats/{clientSecret}, with or without /failure |

**Effects**

| node | what |
| --- | --- |
| Push monitor | the last heartbeat is recorded |
| Uptime event | the state of the job is recorded |
| Event dispatcher | the event reaches the subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Heartbeat sender | Heartbeat API | heartbeat or failure, with the secret of the monitor | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt:13 | /{clientSecret} |
| 2 | Heartbeat API | Monitor API | time of the heartbeat | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatController.kt:43 | monitorActions.updateLastHeartbeat |
| 3 | Monitor API | Push monitor | last heartbeat | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/PushMonitorActions.kt:100 | monitorRepository.updateLastHeartbeat |
| 4 | Monitor API | Pending failure | cleared failure count | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/PushMonitorActions.kt:107 | pendingFailureRepository.deleteByMonitorId |
| 5 | Monitor API | Event history writer | up or down result | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/PushMonitorActions.kt:108 | handleUptimeMonitorEvent |
| 6 | Event history writer | Uptime event | state of the job | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:129 | pushUptimeEventRepository.insertFromMonitorEvent |
| 7 | Monitor API | Event dispatcher | up or down event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/PushMonitorActions.kt:113 | eventDispatcher.dispatch(upEvent) |

### Missed heartbeat detection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | Heartbeat check, Push monitor, Connectivity check, Maintenance scheduler, Pending failure, Event history writer, Uptime event, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Heartbeat check | every 5 seconds |

**Effects**

| node | what |
| --- | --- |
| Uptime event | the job is recorded as down |
| Event dispatcher | the event reaches the subscribers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Push monitor | Heartbeat check | monitors with a late heartbeat | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt:39 | fetchWithMissedHeartbeats |
| 2 | Connectivity check | Heartbeat check | whether the checks are suspended | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt:41 | isCheckSuppressedFor |
| 3 | Maintenance scheduler | Heartbeat check | whether the monitor is under maintenance | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt:43 | isUnderMaintenance |
| 4 | Heartbeat check | Pending failure | failure count | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt:50 | isDownNow(pendingFailureRepository |
| 5 | Heartbeat check | Event history writer | down result | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt:51 | handleUptimeMonitorEvent |
| 6 | Event history writer | Uptime event | down state | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt:129 | pushUptimeEventRepository.insertFromMonitorEvent |
| 7 | Heartbeat check | Event dispatcher | down event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt:55 | eventDispatcher.dispatch(event) |

### Monitor creation and change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Monitors, Browser script, Monitor API, Monitor, HTTP check, Ping check, TCP check, DNS check, Docker check, Event dispatcher, Status page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Monitors | the save button of the form, or the enable switch |
| rotta | Monitor API | POST /api/v2/{type}-monitors, PATCH /api/v2/{type}-monitors/{monitorId} |

**Effects**

| node | what |
| --- | --- |
| Monitor | the monitor is saved |
| HTTP check | its checks are scheduled, as for the other scheduled types |
| Status page cache | the caches are dropped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Monitors | fields of the form | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorUpsertModal.kt:160 | xOnSaveClicked = "submitForm()" |
| 2 | Monitors | Browser script | fields of the form, or the enabled switch | attiva | ui/src/main/resources/js/kuvasz.js:1470 | submitForm() |
| 3 | Browser script | Monitor API | monitor to create or to change | chiama | ui/src/main/resources/js/kuvasz.js:1489 | fetch(this.isUpdate |
| 4 | Browser script | Monitor API | enabled or disabled | chiama | ui/src/main/resources/js/kuvasz.js:366 | api.patch( |
| 5 | Monitor API | Monitor | new monitor | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpMonitorActions.kt:140 | monitorRepository.returningInsert |
| 6 | Monitor API | Monitor | changed monitor | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorActions.kt:134 | monitorRepository.returningUpdate |
| 7 | Monitor API | HTTP check | schedule of the checks | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpMonitorActions.kt:143 | createChecksForMonitor |
| 8 | Monitor API | Ping check | schedule of the checks | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/IcmpMonitorActions.kt:128 | createChecksForMonitor |
| 9 | Monitor API | TCP check | schedule of the checks | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpMonitorActions.kt:130 | createChecksForMonitor |
| 10 | Monitor API | DNS check | schedule of the checks | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsMonitorActions.kt:129 | createChecksForMonitor |
| 11 | Monitor API | Docker check | schedule of the checks | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerMonitorActions.kt:130 | createChecksForMonitor |
| 12 | Monitor API | Event dispatcher | monitor changed | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorActions.kt:85 | eventDispatcher.dispatch(event) |
| 13 | Monitor API | Status page cache | invalidation | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorActions.kt:92 | invalidateAllCaches |

### Monitor deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Monitors, Browser script, Monitor API, Monitor, HTTP check, Status page, Maintenance window, Event dispatcher, Status page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Monitors | the delete confirmation |
| rotta | Monitor API | DELETE /api/v2/{type}-monitors/{monitorId} |

**Effects**

| node | what |
| --- | --- |
| Monitor | the monitor is gone |
| Status page | the page no longer names it |
| HTTP check | its checks are cancelled, as for the other scheduled types |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Monitors | confirmation of the deletion | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DeleteMonitorModal.kt:20 | xOnApproval = "deleteMonitor()" |
| 2 | Monitors | Browser script | monitor to delete | attiva | ui/src/main/resources/js/kuvasz.js:441 | deleteMonitor() |
| 3 | Browser script | Monitor API | id of the monitor | chiama | ui/src/main/resources/js/kuvasz.js:442 | api.remove( |
| 4 | Monitor API | Monitor | deleted row | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorActions.kt:77 | monitorRepository.deleteById |
| 5 | Monitor API | HTTP check | cancelled checks | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpMonitorActions.kt:154 | removeChecksOfMonitor |
| 6 | Monitor | Status page | removed reference | scrive | model/src/main/resources/db/migration/V14__Status_pages.sql:25 | UPDATE status_page |
| 7 | Monitor | Maintenance window | removed reference | scrive | model/src/main/resources/db/migration/V21__Maintenance_windows.sql:34 | UPDATE maintenance_window |
| 8 | Monitor API | Event dispatcher | monitor deleted | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorActions.kt:81 | MonitorDeleteEvent |
| 9 | Monitor API | Status page cache | invalidation | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorActions.kt:86 | invalidateAllCaches |

### Container choice for a Docker monitor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Docker monitors, Browser script, Internal UI API, Docker daemon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Docker monitors | the host field of the form |

**Effects**

| node | what |
| --- | --- |
| Docker monitors | the containers to choose from |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker monitors | Browser script | chosen Docker host | attiva | ui/src/main/resources/js/kuvasz.js:2567 | fetchDockerContainers |
| 2 | Browser script | Internal UI API | name of the host | chiama | ui/src/main/resources/js/kuvasz.js:2570 | /api/internal/docker-hosts/ |
| 3 | Internal UI API | Docker daemon | list of the containers | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalDockerContainerController.kt:32 | apiClient.listContainers |

### Monitor details view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, HTTP & SSL monitors, Monitor API, HTTP monitor, Browser script, Internal UI API, Metrics log, Uptime event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | HTTP & SSL monitors | a monitor in the list; the other types have the same page |

**Effects**

| node | what |
| --- | --- |
| HTTP & SSL monitors | state, uptime, certificate, chart and incidents, refreshed every 15 seconds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | HTTP & SSL monitors | opened monitor | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:31 | typeUiConfig.detailsPath(monitor.id) |
| 2 | HTTP & SSL monitors | Monitor API | id of the monitor | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt:50 | monitorActions.getMonitorDetails |
| 3 | HTTP monitor | Monitor API | monitor with its state | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpMonitorActions.kt:79 | getMonitorWithDetails |
| 4 | HTTP & SSL monitors | Browser script | period of the chart | attiva | ui/src/main/resources/js/kuvasz.js:1088 | pollEndpoint() |
| 5 | Browser script | Internal UI API | request of the chart data | chiama | ui/src/main/resources/js/kuvasz.js:1091 | fetch(this.chartUrl()) |
| 6 | Metrics log | Internal UI API | latency series | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorChartService.kt:103 | fetchLatencySeries |
| 7 | Uptime event | Internal UI API | incidents of the period | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorChartService.kt:135 | getIncidentsOfMonitorBetween |

### Dashboard view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Dashboard, Uptime event, Maintenance window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | opening the home page, the period selector or the refresh button |

**Effects**

| node | what |
| --- | --- |
| Dashboard | status, uptime, incidents, certificates and windows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Dashboard | period | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt:34 | /fragments/dashboard?period= |
| 2 | Uptime event | Dashboard | ongoing and resolved incidents | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/ui/DashboardDataProvider.kt:41 | .getIncidents(includeResolved = false |
| 3 | Maintenance window | Dashboard | active and upcoming windows | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/ui/DashboardDataProvider.kt:35 | getMaintenanceWindows() |

### Incident list view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Incidents, Uptime event, Incident API, Incident note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Incidents | the Incidents item, a filter or an incident of the list |

**Effects**

| node | what |
| --- | --- |
| Incidents | the list, or the timeline of one incident |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Incidents | filters and page | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt:133 | /fragments/list |
| 2 | Uptime event | Incidents | incidents of the period | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt:99 | incidentRepository.getIncidentsPage |
| 3 | Incidents | Incident API | opened incident | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt:74 | incidentActions.getIncidentDetails |
| 4 | Incident note | Incident API | notes of the incident | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/incident/IncidentActions.kt:65 | incidentNoteRepository.fetchByEvent |

### Incident note writing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Incidents, Browser script, Incident API, Incident note, Status page cache, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Incidents | the save button of the note form |
| rotta | Incident API | POST /api/v2/incidents/{incidentType}/{eventId}/notes, PATCH /api/v2/incidents/notes/{incidentNoteId} |

**Effects**

| node | what |
| --- | --- |
| Incident note | the note is saved |
| Event dispatcher | the note reaches the Slack bot sender |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Incidents | text, status and visibility of the note | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentNoteModal.kt:162 | xOnClick("submitForm()") |
| 2 | Incidents | Browser script | note | attiva | ui/src/main/resources/js/kuvasz.js:3397 | submitForm() |
| 3 | Browser script | Incident API | note to create or to change | chiama | ui/src/main/resources/js/kuvasz.js:3405 | fetch(url |
| 4 | Incident API | Incident note | note | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/incident/IncidentActions.kt:80 | incidentNoteRepository.returningInsert |
| 5 | Incident API | Status page cache | invalidation, when the note is public | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/incident/IncidentActions.kt:119 | invalidateAllCaches |
| 6 | Incident API | Event dispatcher | note event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/incident/IncidentActions.kt:83 | IncidentNoteCreatedEvent |

### Incident note deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Incidents, Browser script, Incident API, Incident note, Status page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Incidents | the delete confirmation of the note |
| rotta | Incident API | DELETE /api/v2/incidents/notes/{incidentNoteId} |

**Effects**

| node | what |
| --- | --- |
| Incident note | the note is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Incidents | confirmation of the deletion | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentNoteModal.kt:145 | xOnClick("deleteNote()") |
| 2 | Incidents | Browser script | note to delete | attiva | ui/src/main/resources/js/kuvasz.js:3426 | deleteNote() |
| 3 | Browser script | Incident API | id of the note | chiama | ui/src/main/resources/js/kuvasz.js:3427 | incidentNoteApi.remove( |
| 4 | Incident API | Incident note | deleted row | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/incident/IncidentActions.kt:112 | incidentNoteRepository.deleteById |
| 5 | Incident API | Status page cache | invalidation, when the note was public | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/incident/IncidentActions.kt:119 | invalidateAllCaches |

### Status page creation and change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Status pages, Browser script, Internal UI API, Status page API, Monitor, Status page, Status page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Status pages | the save button of the form, or the visibility switch |
| rotta | Status page API | POST /api/v2/status-pages, PATCH /api/v2/status-pages/{statusPageId} |

**Effects**

| node | what |
| --- | --- |
| Status page | the page is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Status pages | fields of the form | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageCreateUpdateModal.kt:203 | xOnSaveClicked = "submitForm()" |
| 2 | Status pages | Browser script | fields of the form | attiva | ui/src/main/resources/js/kuvasz.js:2362 | statusPageApi |
| 3 | Browser script | Internal UI API | monitor names to choose from | chiama | ui/src/main/resources/js/kuvasz.js:2510 | /api/internal/monitors |
| 4 | Monitor | Internal UI API | monitor names | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorController.kt:18 | fetchMonitorIds() |
| 5 | Browser script | Status page API | page to create or to change | chiama | ui/src/main/resources/js/kuvasz.js:1489 | fetch(this.isUpdate |
| 6 | Status page API | Status page | page | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt:69 | statusPageRepository.returningInsert |
| 7 | Status page API | Status page cache | invalidation of the changed page | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt:82 | STATUS_PAGES_CACHE_NAME |

### Status page deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Status pages, Browser script, Status page API, Status page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Status pages | the delete confirmation |

**Effects**

| node | what |
| --- | --- |
| Status page | the page is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Status pages | Browser script | page to delete | attiva | ui/src/main/resources/js/kuvasz.js:473 | deleteStatusPage() |
| 2 | Browser script | Status page API | id of the page | chiama | ui/src/main/resources/js/kuvasz.js:474 | statusPageApi.remove( |
| 3 | Status page API | Status page | deleted row | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt:79 | statusPageRepository.deleteById |

### Public status page view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Status page visitor, Public status page, Status page API, Status page, Status page data, Status page cache, Monitor, Uptime event, Maintenance window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public status page | GET /status or GET /status/{slug} |

**Effects**

| node | what |
| --- | --- |
| Public status page | the status page, refreshed every 60 seconds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Status page visitor | Public status page | address of the page | usa | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt:50 | /{slug} |
| 2 | Public status page | Status page API | slug, only public pages without a session | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt:55 | getStatusPageBySlug(slug, public = true) |
| 3 | Status page | Status page API | page | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt:59 | statusPageRepository.findBySlug |
| 4 | Public status page | Status page data | id of the page | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt:59 | getCachedStatusPageData |
| 5 | Status page cache | Status page data | cached content | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageDataActions.kt:114 | @Cacheable(STATUS_PAGES_CACHE_NAME) |
| 6 | Monitor | Status page data | enabled monitors of the page | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorActions.kt:191 | fetchAllWithDetails |
| 7 | Uptime event | Status page data | uptime per day | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/StatCalculator.kt:559 | uptimeEventRepository.aggregateDays |
| 8 | Maintenance window | Status page data | active and upcoming windows | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageDataActions.kt:155 | fetchEnabledOnStatusPages |

### Maintenance window creation and change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Maintenance windows, Browser script, Internal UI API, Maintenance window API, Maintenance window, Maintenance scheduler, Event dispatcher, Status page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Maintenance windows | the save button of the form, or the enable switch |
| rotta | Maintenance window API | POST /api/v2/maintenance-windows, PATCH /api/v2/maintenance-windows/{maintenanceWindowId} |

**Effects**

| node | what |
| --- | --- |
| Maintenance window | the window is saved |
| Maintenance scheduler | its start and end are scheduled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Maintenance windows | fields of the form | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowCreateUpdateModal.kt:239 | xOnSaveClicked = "submitForm()" |
| 2 | Maintenance windows | Browser script | fields of the form, or the enabled switch | attiva | ui/src/main/resources/js/kuvasz.js:3180 | maintenanceWindowApi |
| 3 | Browser script | Internal UI API | cron expression to validate | chiama | ui/src/main/resources/js/kuvasz.js:2907 | /api/internal/validation/cron |
| 4 | Browser script | Maintenance window API | window to create or to change | chiama | ui/src/main/resources/js/kuvasz.js:1489 | fetch(this.isUpdate |
| 5 | Maintenance window API | Maintenance window | window | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt:72 | returningInsert( |
| 6 | Maintenance window API | Maintenance scheduler | created or changed window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt:75 | scheduler.onWindowCreated |
| 7 | Maintenance scheduler | Event dispatcher | start of an already active window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt:90 | MaintenanceWindowStartEvent(window) |
| 8 | Maintenance window API | Status page cache | invalidation | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt:61 | DEFAULT_PAGE_CACHE_NAME |

### Maintenance window deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Maintenance windows, Browser script, Maintenance window API, Maintenance window, Maintenance scheduler, Event dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Maintenance windows | the delete confirmation |

**Effects**

| node | what |
| --- | --- |
| Maintenance window | the window is gone |
| Event dispatcher | an active window ends |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintenance windows | Browser script | window to delete | attiva | ui/src/main/resources/js/kuvasz.js:3032 | deleteMaintenanceWindow() |
| 2 | Browser script | Maintenance window API | id of the window | chiama | ui/src/main/resources/js/kuvasz.js:3033 | maintenanceWindowApi.remove( |
| 3 | Maintenance window API | Maintenance window | deleted row | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt:85 | maintenanceWindowRepository.deleteById |
| 4 | Maintenance window API | Maintenance scheduler | cancelled window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt:86 | scheduler.onWindowDeleted |
| 5 | Maintenance scheduler | Event dispatcher | end of an active window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt:106 | MaintenanceWindowEndEvent(window) |

### Notification of a monitor event

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, operativo |
| nodes | Event dispatcher, E-mail notifications, Slack webhook notifications, Slack bot notifications, Discord notifications, Telegram notifications, Microsoft Teams notifications, PagerDuty notifications, Pushover notifications, Apprise notifications, Webhook notifications, Integration thread, SMTP server, Slack, Discord, Telegram, Microsoft Teams, Pagerduty, Pushover, Apprise, Webhook receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Event dispatcher | a state change of a monitor or of a certificate, changed DNS records, or a restarted container |

**Effects**

| node | what |
| --- | --- |
| SMTP server | an e-mail is sent |
| Slack | a message or a thread |
| Discord | a message |
| Telegram | a message |
| Microsoft Teams | a card |
| Pagerduty | an alert is triggered or resolved |
| Pushover | a push message |
| Apprise | a message to relay |
| Webhook receiver | a request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event dispatcher | E-mail notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SMTPEventHandler.kt:25 | NotificationEventHandler(eventDispatcher |
| 2 | Event dispatcher | Slack webhook notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackEventHandler.kt:19 | RTCMessageEventHandler(eventDispatcher |
| 3 | Event dispatcher | Slack bot notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:52 | NotificationEventHandler(eventDispatcher |
| 4 | Event dispatcher | Discord notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DiscordEventHandler.kt:19 | RTCMessageEventHandler(eventDispatcher |
| 5 | Event dispatcher | Telegram notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/TelegramEventHandler.kt:19 | RTCMessageEventHandler(eventDispatcher |
| 6 | Event dispatcher | Microsoft Teams notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/MsTeamsEventHandler.kt:23 | NotificationEventHandler(eventDispatcher |
| 7 | Event dispatcher | PagerDuty notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PagerdutyEventHandler.kt:47 | NotificationEventHandler(eventDispatcher |
| 8 | Event dispatcher | Pushover notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PushoverEventHandler.kt:25 | NotificationEventHandler(eventDispatcher |
| 9 | Event dispatcher | Apprise notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/AppriseEventHandler.kt:23 | NotificationEventHandler(eventDispatcher |
| 10 | Event dispatcher | Webhook notifications | outage, recovery, certificate, records-changed or restart event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/WebhookEventHandler.kt:23 | NotificationEventHandler(eventDispatcher |
| 11 | E-mail notifications | SMTP server | message | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SMTPMailer.kt:46 | mailerClient.sendMail |
| 12 | Slack webhook notifications | Slack | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackWebhookService.kt:23 | HttpRequest.POST(webhookUrl, message) |
| 13 | Slack bot notifications | Slack | thread, reply or reaction | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt:76 | HttpRequest.POST( |
| 14 | Slack bot notifications | Integration thread | thread of the incident | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:203 | integrationThreadRepository.upsert |
| 15 | Discord notifications | Discord | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/DiscordWebhookService.kt:23 | HttpRequest.POST(webhookUrl, message) |
| 16 | Telegram notifications | Telegram | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt:22 | https://api.telegram.org/bot |
| 17 | Microsoft Teams notifications | Microsoft Teams | card | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/MsTeamsWebhookService.kt:28 | HttpRequest.POST(webhookUrl, message) |
| 18 | PagerDuty notifications | Pagerduty | trigger or resolve | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyAPIClient.kt:15 | /enqueue |
| 19 | Pushover notifications | Pushover | message or cancellation of an emergency | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt:29 | MESSAGES_URL |
| 20 | Apprise notifications | Apprise | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/AppriseService.kt:29 | HttpRequest.POST(url, message) |
| 21 | Webhook notifications | Webhook receiver | templated request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/GenericWebhookService.kt:79 | client.exchange(request) |

### Notification of a maintenance window

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, funzionale |
| nodes | Maintenance scheduler, Maintenance window, Event dispatcher, E-mail notifications, Slack webhook notifications, Slack bot notifications, Discord notifications, Telegram notifications, Microsoft Teams notifications, PagerDuty notifications, Pushover notifications, Apprise notifications, Webhook notifications, SMTP server, Slack, Discord, Telegram, Microsoft Teams, Pagerduty, Pushover, Apprise, Webhook receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Maintenance scheduler | the start or the end of a window |

**Effects**

| node | what |
| --- | --- |
| SMTP server | an e-mail to the integrations assigned to the window |
| Slack | a message or a thread |
| Discord | a message |
| Telegram | a message |
| Microsoft Teams | a card |
| Pagerduty | an alert is triggered or resolved |
| Pushover | a push message |
| Apprise | a message to relay |
| Webhook receiver | a request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintenance window | Maintenance scheduler | enabled windows | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt:51 | fetchByEnabled(enabled = true) |
| 2 | Maintenance scheduler | Event dispatcher | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt:131 | MaintenanceWindowStartEvent(window) |
| 3 | Event dispatcher | E-mail notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SMTPEventHandler.kt:35 | handleMaintenanceEvent |
| 4 | Event dispatcher | Slack webhook notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackEventHandler.kt:19 | RTCMessageEventHandler(eventDispatcher |
| 5 | Event dispatcher | Slack bot notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:120 | handleMaintenanceEvent |
| 6 | Event dispatcher | Discord notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DiscordEventHandler.kt:19 | RTCMessageEventHandler(eventDispatcher |
| 7 | Event dispatcher | Telegram notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/TelegramEventHandler.kt:19 | RTCMessageEventHandler(eventDispatcher |
| 8 | Event dispatcher | Microsoft Teams notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/MsTeamsEventHandler.kt:29 | handleMaintenanceEvent |
| 9 | Event dispatcher | PagerDuty notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PagerdutyEventHandler.kt:76 | handleMaintenanceEvent |
| 10 | Event dispatcher | Pushover notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PushoverEventHandler.kt:31 | handleMaintenanceEvent |
| 11 | Event dispatcher | Apprise notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/AppriseEventHandler.kt:29 | handleMaintenanceEvent |
| 12 | Event dispatcher | Webhook notifications | start or end of a window | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/WebhookEventHandler.kt:33 | handleMaintenanceEvent |
| 13 | E-mail notifications | SMTP server | message | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SMTPEventHandler.kt:38 | smtpMailer::sendAsync |
| 14 | Slack webhook notifications | Slack | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackWebhookService.kt:23 | HttpRequest.POST(webhookUrl, message) |
| 15 | Slack bot notifications | Slack | thread of the window | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt:76 | HttpRequest.POST( |
| 16 | Discord notifications | Discord | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/DiscordWebhookService.kt:23 | HttpRequest.POST(webhookUrl, message) |
| 17 | Telegram notifications | Telegram | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt:22 | https://api.telegram.org/bot |
| 18 | Microsoft Teams notifications | Microsoft Teams | card | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/MsTeamsWebhookService.kt:59 | fromMaintenanceEvent |
| 19 | PagerDuty notifications | Pagerduty | trigger or resolve | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PagerdutyEventHandler.kt:86 | apiClient.triggerAlert |
| 20 | Pushover notifications | Pushover | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PushoverEventHandler.kt:33 | pushoverService.sendEvent |
| 21 | Apprise notifications | Apprise | message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/AppriseEventHandler.kt:31 | appriseService.sendEvent |
| 22 | Webhook notifications | Webhook receiver | templated request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/WebhookEventHandler.kt:35 | webhookService.sendWebhookEvent |

### Incident note in the Slack thread

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, funzionale |
| nodes | Event dispatcher, Slack bot notifications, Integration thread, Integration registry, Slack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Event dispatcher | a note was created or changed |

**Effects**

| node | what |
| --- | --- |
| Slack | the note in the thread of the incident |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event dispatcher | Slack bot notifications | note event | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:61 | subscribeToIncidentNoteEvents |
| 2 | Integration thread | Slack bot notifications | threads of the incident | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:71 | findBySubject |
| 3 | Integration registry | Slack bot notifications | integrations still enabled | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:74 | enabledIntegrations |
| 4 | Slack bot notifications | Slack | note as a reply | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:77 | slackBotService.postMessage |

### Test message of an integration

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Administrator, Integrations, Browser script, Integration API, E-mail notifications, Slack webhook notifications, Slack bot notifications, Discord notifications, Telegram notifications, Microsoft Teams notifications, PagerDuty notifications, Pushover notifications, Apprise notifications, Webhook notifications, SMTP server, Slack, Discord, Telegram, Microsoft Teams, Pagerduty, Pushover, Apprise, Webhook receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Integrations | the test button of an integration |
| rotta | Integration API | POST /api/v2/integrations/{integrationId}/test |

**Effects**

| node | what |
| --- | --- |
| Integrations | a toast with the result |
| SMTP server | a test e-mail, or a test message on the service of the integration |
| Slack | a test message |
| Discord | a test message |
| Telegram | a test message |
| Microsoft Teams | a test card |
| Pagerduty | a test alert |
| Pushover | a test message |
| Apprise | a test message |
| Webhook receiver | a test request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Integrations | integration to test | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Integrations.kt:66 | integrationListItem |
| 2 | Integrations | Browser script | id of the integration | attiva | ui/src/main/resources/js/kuvasz.js:2445 | sendTestRequest() |
| 3 | Browser script | Integration API | id of the integration | chiama | ui/src/main/resources/js/kuvasz.js:2449 | /api/v2/integrations/ |
| 4 | Integration API | Discord notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:85 | DiscordWebhookService |
| 5 | Integration API | Microsoft Teams notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:86 | MsTeamsWebhookService |
| 6 | Integration API | Apprise notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:87 | AppriseService |
| 7 | Integration API | Pushover notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:88 | PushoverService |
| 8 | Integration API | E-mail notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:89 | EmailTestService |
| 9 | Integration API | PagerDuty notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:90 | PagerdutyTestService |
| 10 | Integration API | Slack webhook notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:91 | SlackWebhookService |
| 11 | Integration API | Slack bot notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:92 | SlackBotService |
| 12 | Integration API | Telegram notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:93 | TelegramAPIService |
| 13 | Integration API | Webhook notifications | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt:94 | GenericWebhookService |
| 14 | Discord notifications | Discord | test message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/DiscordWebhookService.kt:40 | integrationTestMessage |
| 15 | Microsoft Teams notifications | Microsoft Teams | test card | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/MsTeamsWebhookService.kt:62 | cardFactory.testMessage() |
| 16 | Apprise notifications | Apprise | test message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/AppriseService.kt:71 | messageFactory.testMessage() |
| 17 | Pushover notifications | Pushover | test message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt:72 | sendTestMessage |
| 18 | E-mail notifications | SMTP server | test message | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/EmailTestService.kt:19 | smtpMailer.sendAsync(email) |
| 19 | PagerDuty notifications | Pagerduty | test alert | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyTestService.kt:19 | sendTestMessage |
| 20 | Slack webhook notifications | Slack | test message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackWebhookService.kt:40 | integrationTestMessage |
| 21 | Slack bot notifications | Slack | test message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt:189 | sendTestMessage |
| 22 | Telegram notifications | Telegram | test message | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt:44 | sendTestMessage |
| 23 | Webhook notifications | Webhook receiver | test request | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/GenericWebhookService.kt:260 | sendTestMessage |

### Integration list view

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Integrations, Integration registry, Settings API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Integrations | the Integrations item of the navigation |

**Effects**

| node | what |
| --- | --- |
| Integrations | the integrations with their state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Integrations | opened page | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:83 | /integrations |
| 2 | Integration registry | Integrations | configured integrations | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:89 | getConfiguredIntegrationDtos() |
| 3 | Settings API | Integrations | effective settings | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:90 | settingsRepository.getSettings() |

### Settings view

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Settings, Settings API, Docker check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | the Settings item of the navigation |

**Effects**

| node | what |
| --- | --- |
| Settings | the effective configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings | opened page | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:101 | /settings |
| 2 | Settings API | Settings | effective settings | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:78 | settingsRepository.getSettings() |
| 3 | Docker check | Settings | configured Docker hosts and their API versions | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:79 | getHostDtos(dockerApiClient) |

### Theme choice

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico, funzionale |
| nodes | Administrator, Settings, Browser script, Theme choice store, Web UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | the appearance choices |

**Effects**

| node | what |
| --- | --- |
| Theme choice store | the theme is kept in this browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings | theme | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:59 | appearanceSettings |
| 2 | Settings | Browser script | theme | attiva | ui/src/main/resources/js/kuvasz.js:3587 | setThemeOption |
| 3 | Browser script | Theme choice store | theme | scrive | ui/src/main/resources/js/kuvasz.js:13 | localStorage.setItem |
| 4 | Theme choice store | Web UI | saved theme | legge | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/Layout.kt:117 | localStorage.getItem('kuvasz-theme') |

### Monitor backup download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administrator, Settings, Backup API, Monitor API, Monitor, Temporary export file, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Backup & Restore, download of the monitors |

**Effects**

| node | what |
| --- | --- |
| Browser | a YAML file is downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings | download item | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:705 | downloadMonitorBackup |
| 2 | Settings | Backup API | export request | chiama | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:704 | /api/v2/monitors/export/yaml |
| 3 | Backup API | Monitor API | every monitor | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorController.kt:100 | getHttpMonitorsExport() |
| 4 | Monitor | Monitor API | every monitor | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpMonitorActions.kt:226 | monitorRepository.fetchAll() |
| 5 | Backup API | Temporary export file | YAML document | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export/ExportHandler.kt:17 | File.createTempFile |
| 6 | Temporary export file | Browser | YAML file | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export/ExportHandler.kt:21 | SystemFile( |

### Status page and maintenance window backup download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Settings, Backup API, Status page API, Maintenance window API, Status page, Maintenance window, Temporary export file, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Backup & Restore, download of the status pages or of the maintenance windows |

**Effects**

| node | what |
| --- | --- |
| Browser | a YAML file is downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Backup API | export request of the status pages | chiama | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:716 | /api/v2/status-pages/export/yaml |
| 2 | Settings | Backup API | export request of the maintenance windows | chiama | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:728 | /api/v2/maintenance-windows/export/yaml |
| 3 | Backup API | Status page API | every status page | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt:261 | getStatusPagesExport() |
| 4 | Status page | Status page API | every status page | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt:108 | statusPageRepository.fetchAll() |
| 5 | Backup API | Maintenance window API | every maintenance window | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt:178 | getMaintenanceWindowsExport( |
| 6 | Maintenance window | Maintenance window API | every maintenance window | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt:128 | maintenanceWindowRepository.fetchAll() |
| 7 | Backup API | Temporary export file | YAML document | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt:265 | createYamlFileFrom |
| 8 | Temporary export file | Browser | YAML file | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export/ExportHandler.kt:21 | SystemFile( |

### Monitor backup import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administrator, Settings, Browser script, Backup API, Configuration import, Monitor, Uptime checks, Event dispatcher, Status page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Backup & Restore, import of the monitors |

**Effects**

| node | what |
| --- | --- |
| Monitor | the monitors match the file |
| Settings | the counts of imported and deleted monitors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings | YAML file, real or dry run | usa | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:711 | importMonitorBackup |
| 2 | Settings | Browser script | YAML file | attiva | ui/src/main/resources/js/kuvasz.js:2863 | monitorImportForm |
| 3 | Browser script | Backup API | YAML file | chiama | ui/src/main/resources/js/kuvasz.js:2838 | fetch(config.endpoint |
| 4 | Backup API | Configuration import | validated monitors | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorController.kt:165 | monitorImporter.batchImportMonitors |
| 5 | Configuration import | Monitor | upserted monitors, the others are deleted | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorImporter.kt:156 | repository.upsert |
| 6 | Configuration import | Uptime checks | new schedule | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorImporter.kt:197 | removeAllChecks() |
| 7 | Configuration import | Event dispatcher | changed and deleted monitors | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorImporter.kt:215 | eventDispatcher.dispatch |
| 8 | Configuration import | Status page cache | invalidation | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorImporter.kt:217 | invalidateAllCaches |

### Status page and maintenance window backup import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Settings, Browser script, Backup API, Configuration import, Status page, Maintenance window, Maintenance scheduler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Backup & Restore, import of the status pages or of the maintenance windows |

**Effects**

| node | what |
| --- | --- |
| Status page | the pages match the file |
| Maintenance window | the windows match the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Browser script | YAML file | attiva | ui/src/main/resources/js/kuvasz.js:2869 | statusPageImportForm |
| 2 | Browser script | Backup API | YAML file | chiama | ui/src/main/resources/js/kuvasz.js:2838 | fetch(config.endpoint |
| 3 | Backup API | Configuration import | validated status pages | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt:300 | importStatusPagesFromBackup |
| 4 | Backup API | Configuration import | validated maintenance windows | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt:218 | importMaintenanceWindowsFromBackup |
| 5 | Configuration import | Status page | upserted pages, the others are deleted | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageImporter.kt:43 | statusPageRepository.upsert |
| 6 | Configuration import | Maintenance window | upserted windows, the others are deleted | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowImporter.kt:57 | maintenanceWindowRepository.upsert |
| 7 | Configuration import | Maintenance scheduler | new schedule | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowImporter.kt:94 | maintenanceWindowScheduler.reschedule() |

### Configuration import at start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Operator, Configuration file, Configuration import, Integration registry, Monitor, Status page, Maintenance window, Uptime checks, Maintenance scheduler, Connectivity check, Metrics exporters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Configuration import | start of the server |

**Effects**

| node | what |
| --- | --- |
| Monitor | the database matches the file, when the file names monitors |
| Uptime checks | the checks are scheduled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Configuration file | settings, integrations and monitors | scrive | docker-examples/docker-compose.yml:41 | ./kuvasz.yml:/config/kuvasz.yml |
| 2 | Configuration file | Configuration import | settings, integrations and monitors | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/YamlConfigPropertySourceLoader.kt:40 | .loadAll(input) |
| 3 | Integration registry | Configuration import | configured integrations | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:176 | integrationRepository.configuredIntegrations |
| 4 | Configuration import | Monitor | reconciled monitors | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/monitor/MonitorImporter.kt:156 | repository.upsert |
| 5 | Configuration import | Status page | reconciled status pages | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:389 | importStatusPageConfigs |
| 6 | Configuration import | Maintenance window | reconciled windows | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:415 | importMaintenanceWindowConfigs |
| 7 | Configuration import | Metrics exporters | start | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:147 | metricsExportRegistry?.initialize() |
| 8 | Configuration import | Connectivity check | start | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:150 | connectivityCheckScheduler?.initialize() |
| 9 | Configuration import | Uptime checks | start | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:152 | checkSchedulers.forEach |
| 10 | Configuration import | Maintenance scheduler | start | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:154 | maintenanceWindowScheduler.initialize() |

### Database migration at start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Server, Database, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server | start of the server |

**Effects**

| node | what |
| --- | --- |
| Postgres | the schema is at the last version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server | Database | pending migrations | scrive | app/src/main/resources/application.yml:147 | flyway: |
| 2 | Database | Postgres | schema | scrive | app/src/main/resources/application.yml:138 | jdbc:postgresql:// |

### Nightly data cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Database cleanup, Uptime event, SSL event, Metrics log, Maintenance window, Integration thread, Incident note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Database cleanup | cron 0 2 * * * |

**Effects**

| node | what |
| --- | --- |
| Uptime event | old events are gone |
| Metrics log | old measurements are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database cleanup | Uptime event | events older than the retention | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt:56 | deleteEventsBeforeDate(eventLimit) |
| 2 | Database cleanup | SSL event | events older than the retention | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt:62 | sslEventRepository.deleteEventsBeforeDate |
| 3 | Database cleanup | Metrics log | measurements older than the retention | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt:63 | deleteLogsBeforeDate(latencyLimit) |
| 4 | Maintenance window | Database cleanup | active windows | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt:68 | fetchByEnabled(enabled = true) |
| 5 | Database cleanup | Integration thread | threads of ended windows | scrive | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt:71 | deleteMaintenanceThreadsExcept |
| 6 | Uptime event | Incident note | notes of deleted events | scrive | model/src/main/resources/db/migration/V34__Incident_notes.sql:25 | DELETE FROM incident_note |
| 7 | Uptime event | Integration thread | threads of deleted events | scrive | model/src/main/resources/db/migration/V35__Integration_threads.sql:18 | DELETE FROM integration_thread |

### New version check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Version check, GitHub, Web UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Version check | every 12 hours, when enabled |

**Effects**

| node | what |
| --- | --- |
| Web UI | a badge with the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Version check | GitHub | request of the latest release | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:86 | @Get(LATEST_RELEASE_PATH) |
| 2 | GitHub | Version check | latest release | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:64 | gitHubClient.getLatestRelease() |
| 3 | Version check | Web UI | installed and latest version | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/ui/AppGlobalsFactory.kt:73 | versionChecker.getVersionInfo() |

### Outbound connectivity probe

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Connectivity check, Connectivity targets, Uptime checks, Web UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Connectivity check | every 60 seconds by default, when enabled |

**Effects**

| node | what |
| --- | --- |
| Uptime checks | the checks are suspended while the instance is offline |
| Web UI | a badge in the header |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Connectivity check | Connectivity targets | TCP connection | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt:94 | connectExecutor.execute |
| 2 | Connectivity check | Uptime checks | whether the instance is offline | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:175 | isCheckSuppressedFor |
| 3 | Connectivity check | Web UI | state of the connectivity | trasferisce | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:61 | renderConnectivityBadgeFragment |

### Metrics scrape

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Event dispatcher, Metrics exporters, Prometheus, Management endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Management endpoints | GET /api/v2/prometheus |
| messaggio | Event dispatcher | an event that changes a gauge |

**Effects**

| node | what |
| --- | --- |
| Prometheus | the gauges of the monitors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event dispatcher | Metrics exporters | check results and monitor changes | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics/http/HttpLatencyExporter.kt:41 | subscribeToHttpMonitorUpEvents |
| 2 | Prometheus | Management endpoints | scrape request | chiama | app/src/main/resources/swagger/additional-endpoints.yml:27 | /api/v2/prometheus |
| 3 | Metrics exporters | Management endpoints | gauges | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics/GaugeExporter.kt:46 | register(meterRegistry) |

### Metrics push over OTLP

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Metrics exporters, OpenTelemetry collector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Metrics exporters | every minute by default, when enabled |

**Effects**

| node | what |
| --- | --- |
| OpenTelemetry collector | the gauges of the monitors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Metrics exporters | OpenTelemetry collector | gauges | trasferisce | app/src/main/resources/application.yml:11 | OTLP_EXPORT_URL |

### Tool call of an AI assistant

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, funzionale |
| nodes | MCP client, Authentication, MCP server, Monitor API, Incident API, Maintenance window API, Status page data, Integration registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP server | a tool call at /mcp |

**Effects**

| node | what |
| --- | --- |
| MCP client | the structured answer of the tool |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | Authentication | MCP API key | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:46 | MCP_PATH |
| 2 | Authentication | MCP server | identity with the MCP role | attiva | app/src/main/resources/application.yml:93 | ROLE_MCP |
| 3 | MCP server | Monitor API | list, read, create, switch or delete a monitor | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt:121 | httpMonitorActions.updateMonitor |
| 4 | MCP server | Incident API | read an incident, write or delete a note | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt:103 | incidentActions.createNoteAndGetDetails |
| 5 | MCP server | Maintenance window API | list, read, create, switch or delete a window | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt:117 | deleteMaintenanceWindowById |
| 6 | MCP server | Status page data | content of a status page | chiama | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/StatusPageTools.kt:61 | statusPageDataActions.getStatusPageData |
| 7 | Integration registry | MCP server | configured integrations | legge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IntegrationTools.kt:22 | configuredIntegrations |

### Health probe

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Kubernetes, Management endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Management endpoints | GET /api/v2/health; the compose health check calls it too |

**Effects**

| node | what |
| --- | --- |
| Kubernetes | the state of the instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubernetes | Management endpoints | liveness and readiness probe | chiama | helm/kuvasz-uptime/values.yaml:134 | /api/v2/health |

### Event logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Event dispatcher, Event log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Event dispatcher | any monitor event |

**Effects**

| node | what |
| --- | --- |
| Event log | a line in the log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event dispatcher | Event log | state changes, redirects, changed records and restarts | attiva | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/LogEventHandler.kt:24 | subscribeToUptimeMonitorEvents |

### Monitor reference kept in status pages and maintenance windows

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | HTTP monitor, Status page, Maintenance window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | HTTP monitor | a monitor is renamed or deleted; the other types have the same triggers |

**Effects**

| node | what |
| --- | --- |
| Status page | the reference follows the name |
| Maintenance window | the reference follows the name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP monitor | Status page | type and name of the monitor | stessa informazione | model/src/main/resources/db/migration/V14__Status_pages.sql:54 | UPDATE status_page |
| 2 | HTTP monitor | Maintenance window | type and name of the monitor | stessa informazione | model/src/main/resources/db/migration/V21__Maintenance_windows.sql:69 | UPDATE maintenance_window |

### Incident note kept in its Slack thread

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Incident note, Slack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Incident note | a note is created or changed |

**Effects**

| node | what |
| --- | --- |
| Slack | a copy of the note |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Incident note | Slack | text of the note | stessa informazione | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:77 | slackBotService.postMessage |

### Continuous integration checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI workflows, Gradle build, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a push or a pull request on main |

**Effects**

| node | what |
| --- | --- |
| Codecov | the coverage report |
| Github Actions | the result of the checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | push or pull request on main | attiva | .github/workflows/main.yml:4 | push: |
| 2 | Github Actions | CI workflows | run of the workflow | attiva | .github/workflows/main.yml:1 | name: CI |
| 3 | CI workflows | Gradle build | compilation, checks and tests | chiama | .github/workflows/main.yml:111 | ./gradlew check |
| 4 | CI workflows | Codecov | coverage report | trasferisce | .github/workflows/main.yml:139 | codecov/codecov-action |

### UI test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI workflows, Gradle build, Web UI, Browser, Keycloak |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a push or a pull request on main |

**Effects**

| node | what |
| --- | --- |
| Web UI | its screens are tried in a browser |
| Keycloak | the OIDC sign-in is tried |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI workflows | Gradle build | JavaScript tests and browser tests | chiama | .github/workflows/main.yml:203 | :app:uiTest |
| 2 | Gradle build | Browser | headless Chromium | attiva | app/src/uiTest/kotlin/com/kuvaszuptime/kuvasz/uitest/PlaywrightSupport.kt:35 | playwright.chromium().launch |
| 3 | Browser | Web UI | actions of the tests | chiama | app/src/uiTest/kotlin/com/kuvaszuptime/kuvasz/uitest/UiTestSpec.kt:30 | embeddedServer.uri |
| 4 | Web UI | Keycloak | OIDC sign-in of the test user | chiama | app/src/uiTest/kotlin/com/kuvaszuptime/kuvasz/uitest/auth/OidcLoginUiTest.kt:24 | keycloak.start() |

### Docker image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI workflows, Gradle build, Docker image, Server, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a tag, or a manual start |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | the image is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | version tag | attiva | .github/workflows/docker.yml:7 | tags: |
| 2 | Github Actions | CI workflows | run of the release | attiva | .github/workflows/docker.yml:1 | Release Docker image |
| 3 | CI workflows | Gradle build | files of the image | chiama | .github/workflows/docker.yml:41 | :app:dockerLayers |
| 4 | CI workflows | Docker image | image per architecture | chiama | .github/workflows/docker.yml:94 | app/docker/Dockerfile |
| 5 | Docker image | Server | training requests that fill the AOT cache | chiama | app/docker/training/train.sh:40 | /api/v2/health |
| 6 | CI workflows | Docker Hub | multi-architecture image | trasferisce | .github/workflows/docker.yml:157 | docker buildx imagetools create |

### Helm chart release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI workflows, Helm chart, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a tag, or a manual start with a version |

**Effects**

| node | what |
| --- | --- |
| GitHub Container Registry | the chart is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | version tag | attiva | .github/workflows/helm.yml:4 | tags: |
| 2 | Github Actions | CI workflows | run of the release | attiva | .github/workflows/helm.yml:1 | Release Helm Chart |
| 3 | CI workflows | Helm chart | packaged chart | chiama | .github/workflows/helm.yml:37 | helm package helm/kuvasz-uptime |
| 4 | CI workflows | GitHub Container Registry | packaged chart | trasferisce | .github/workflows/helm.yml:41 | helm push |

### Helm chart checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI workflows, Helm chart |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a change under helm on main |

**Effects**

| node | what |
| --- | --- |
| Github Actions | the result of the checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI workflows | run of the checks | attiva | .github/workflows/helm-ci.yml:1 | Lint & Test Helm Chart |
| 2 | CI workflows | Helm chart | lint, unit tests and rendering | chiama | .github/workflows/helm-ci.yml:28 | helm unittest |

### Documentation publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI workflows, Documentation site, npm registry, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | a tag |

**Effects**

| node | what |
| --- | --- |
| Github Pages | the site is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | version tag | attiva | .github/workflows/docs-deploy.yml:4 | tags: |
| 2 | Github Actions | CI workflows | run of the deploy | attiva | .github/workflows/docs-deploy.yml:1 | Deploy docs to GitHub Pages |
| 3 | CI workflows | Documentation site | built site | chiama | .github/workflows/docs-deploy.yml:34 | mkdocs gh-deploy |
| 4 | Documentation site | npm registry | KaTeX package | chiama | docs/overrides/hooks/katex.py:44 | urlopen(TARBALL |
| 5 | CI workflows | Github Pages | built site | trasferisce | .github/workflows/docs-deploy.yml:34 | gh-deploy --force |

### Documentation visit

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Operator, Documentation pages, Cloudflare Web Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documentation pages | opening a page |

**Effects**

| node | what |
| --- | --- |
| Documentation pages | the page is read |
| Cloudflare Web Analytics | the visit is counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Documentation pages | opened page | usa | docs/mkdocs.yml:2 | https://kuvasz-uptime.dev |
| 2 | Documentation pages | Cloudflare Web Analytics | visit | chiama | docs/overrides/main.html:5 | beacon.min.js |

### Installation with the install script

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Install script, GitHub, Installed compose files, Docker daemon, Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Install script | curl of install.sh piped to bash |

**Effects**

| node | what |
| --- | --- |
| Server | an instance runs |
| Installed compose files | the files of the installation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Install script | answers about database, sign-in and port | usa | docker-examples/install.sh:88 | ask() |
| 2 | Install script | GitHub | compose file | chiama | docker-examples/install.sh:829 | curl -fsSL "$COMPOSE_URL" |
| 3 | Install script | Installed compose files | compose file and configuration | scrive | docker-examples/install.sh:833 | docker-compose.yml |
| 4 | Install script | Docker daemon | start of the stack | chiama | docker-examples/install.sh:836 | docker compose up -d |
| 5 | Docker daemon | Server | container of the released image | attiva | docker-examples/docker-compose.yml:18 | kuvaszmonitoring/kuvasz:latest |

### Installation in a Kubernetes cluster

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Helm chart, Kubernetes, Server, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Helm chart | helm install of the chart |

**Effects**

| node | what |
| --- | --- |
| Server | an instance runs in the cluster |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Helm chart | values | usa | helm/kuvasz-uptime/values.yaml:203 | postgresql: |
| 2 | Helm chart | Kubernetes | deployment, service and route | trasferisce | helm/kuvasz-uptime/templates/deployment.yaml:2 | kind: Deployment |
| 3 | Kubernetes | Server | container of the released image | attiva | helm/kuvasz-uptime/templates/deployment.yaml:39 | .Values.image.repository |
| 4 | Kubernetes | Postgres | database of the chart, when enabled | attiva | helm/kuvasz-uptime/templates/postgresql-statefulset.yaml:3 | kind: StatefulSet |

### Schema change and code generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Gradle build, Local development stack, Database, Domain model |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Gradle build | ./gradlew migrateAndGenerate |

**Effects**

| node | what |
| --- | --- |
| Domain model | the generated classes match the schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Gradle build | new migration | usa | model/build.gradle.kts:241 | migrateAndGenerate |
| 2 | Gradle build | Local development stack | connection to the local database | usa | gradle.properties:6 | localDbUrl |
| 3 | Gradle build | Database | migrations | scrive | model/build.gradle.kts:244 | flywayMigrate |
| 4 | Gradle build | Domain model | generated jOOQ classes | scrive | model/build.gradle.kts:232 | src/jooq/java |

### OpenAPI document generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Gradle build, REST API, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Gradle build | ./gradlew :app:updateApiDoc, or any run of kaptKotlin |

**Effects**

| node | what |
| --- | --- |
| Documentation site | docs/docs/api-docs/kuvasz-latest.yml is up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Gradle build | changed routes | usa | app/build.gradle.kts:301 | updateApiDoc |
| 2 | REST API | Gradle build | annotations of the routes | legge | app/build.gradle.kts:70 | micronaut.openapi |
| 3 | Gradle build | Documentation site | OpenAPI document | scrive | app/build.gradle.kts:37 | kuvasz-latest.yml |

### Benchmark campaign

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Benchmark runner, Monitor set generator, Generated benchmark files, Benchmark stack, Heartbeat pusher, Load and metrics probes, Benchmark report |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Benchmark runner | uv run python -m kbench.run |
| comando | Benchmark report | uv run python -m kbench.report |

**Effects**

| node | what |
| --- | --- |
| Generated benchmark files | the results and the report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Benchmark runner | profile and scale | usa | benchmark/kbench/run.py:478 | campaign |
| 2 | Benchmark runner | Monitor set generator | mix and scale | chiama | benchmark/kbench/run.py:15 | generate |
| 3 | Monitor set generator | Generated benchmark files | configuration, expectations and push clients | scrive | benchmark/kbench/generate.py:341 | kuvasz.yml |
| 4 | Benchmark runner | Benchmark stack | start with the limits of the profile | attiva | benchmark/kbench/stack.py:79 | "docker", "compose" |
| 5 | Benchmark runner | Heartbeat pusher | push clients | attiva | benchmark/kbench/run.py:137 | kbench.pusher |
| 6 | Heartbeat pusher | Benchmark stack | heartbeats | chiama | benchmark/kbench/pusher.py:58 | client.post(url) |
| 7 | Benchmark runner | Load and metrics probes | users and samples | attiva | benchmark/kbench/run.py:146 | kbench.uiload |
| 8 | Load and metrics probes | Benchmark stack | pages, API calls and metrics | chiama | benchmark/kbench/collect.py:200 | /api/v2/prometheus |
| 9 | Benchmark runner | Generated benchmark files | metrics of the step | scrive | benchmark/kbench/run.py:234 | metrics.json |
| 10 | Generated benchmark files | Benchmark report | metrics and report | legge | benchmark/kbench/report.py:41 | metrics_file.read_text() |

### Dependency update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot, Gradle build, CI workflows |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | daily |

**Effects**

| node | what |
| --- | --- |
| Gradle build | updated dependencies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot | Gradle build | pull request with new versions | scrive | .github/dependabot.yml:3 | package-ecosystem: gradle |
| 2 | Dependabot | CI workflows | pull request with new actions | scrive | .github/dependabot.yml:10 | package-ecosystem: github-actions |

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
| gradle-root-project | . | settings.gradle.kts |
| gradle-project | app | app/build.gradle.kts |
| gradle-project | model | model/build.gradle.kts |
| gradle-project | shared | shared/build.gradle.kts |
| gradle-project | ui | ui/build.gradle.kts |
| python-requirements | docs | docs/requirements.txt |
| python-package | benchmark | benchmark/pyproject.toml |
| helm-chart | helm/kuvasz-uptime | helm/kuvasz-uptime/Chart.yaml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kuvasz |  | . | gradle | settings.gradle.kts |  | kotlin | `[{"tool": "java", "version": "25", "declared_in": "build.gradle.kts"}, {"tool": "gradle", "version": "9.9.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties"}, {"tool": "kotlin", "version": "2.4.21", "declared_in": "gradle/libs.versions.toml"}]` | gradle, kotlin, detekt, kover, github-actions, docker, bats | no | Root Gradle project that aggregates the four subprojects, with the image build script, the install script and the CI workflows. |
| :app | web | app | gradle | app/build.gradle.kts |  | kotlin, yaml, shell | `[{"tool": "java", "version": "25", "declared_in": "app/build.gradle.kts"}, {"tool": "java", "version": "25 (eclipse-temurin:25-jre-alpine)", "declared_in": "app/docker/Dockerfile"}]` | micronaut, jooq, flyway, postgresql, jackson, pebble, micrometer, mcp, simple-java-mail, dnsjava, caffeine, kotest, mockk, testcontainers, mockserver, playwright, detekt, kover, shadow, docker | yes | The Kuvasz uptime monitoring server: a Micronaut application that runs the checks, serves the web UI, the REST API and the MCP tools, and sends the notifications. |
| :model | library | model | gradle | model/build.gradle.kts |  | kotlin, java, sql | `[{"tool": "java", "version": "25", "declared_in": "build.gradle.kts"}]` | micronaut, jooq, flyway, jackson, kotest, detekt, kover | no | Database model of Kuvasz: the Flyway migrations and the generated jOOQ classes. |
| :shared | library | shared | gradle | shared/build.gradle.kts |  | kotlin | `[{"tool": "java", "version": "25", "declared_in": "build.gradle.kts"}]` | i18n4k, kotest, detekt, kover | no | Code shared by the other subprojects, with the i18n4k translations. |
| :ui | library | ui | gradle | ui/build.gradle.kts |  | kotlin, javascript, css | `[{"tool": "java", "version": "25", "declared_in": "build.gradle.kts"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/main.yml"}]` | kotlinx-html, htmx, alpinejs, tabler, apexcharts, jackson, kotest, node:test, detekt, kover | no | Page renderers in kotlinx-html and the browser files (htmx, Alpine.js, Tabler, charts) that the application serves. |
|  | docs | docs | pip | docs/requirements.txt |  | markdown, python, javascript, css, html | `[{"tool": "python", "version": "3.14.3", "declared_in": "docs/.python-version"}, {"tool": "python", "version": "3.14", "declared_in": ".github/workflows/docs-deploy.yml"}]` | mkdocs, mkdocs-material, katex | no | The documentation site of Kuvasz, built with MkDocs Material. |
| kbench | cli | benchmark | uv | benchmark/pyproject.toml | benchmark/uv.lock | python, yaml, shell | `[{"tool": "python", "version": ">=3.14", "declared_in": "benchmark/pyproject.toml"}, {"tool": "python", "version": "3.14", "declared_in": "benchmark/.python-version"}]` | httpx, matplotlib, psycopg, pyyaml, pytest, uv, docker-compose | yes | Capacity benchmark harness for the Kuvasz docker image, run as Python modules from the command line. |
| kuvasz-uptime |  | helm/kuvasz-uptime | helm | helm/kuvasz-uptime/Chart.yaml |  | yaml | `[{"tool": "helm", "version": "v4.0.0", "declared_in": ".github/workflows/helm.yml"}, {"tool": "helm", "version": "v3.8.0 (oldest supported)", "declared_in": ".github/workflows/helm-ci.yml"}]` | helm, kubernetes | no | Helm chart that installs Kuvasz Uptime on Kubernetes. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| build dependency | :app | :model | app/build.gradle.kts:44 |  |
| build dependency | :app | :shared | app/build.gradle.kts:45 |  |
| build dependency | :app | :ui | app/build.gradle.kts:46 |  |
| copied resources (the public folder, after jsMinify) | :app | :ui | app/build.gradle.kts:346 |  |
| generated file (the OpenAPI document, by kapt) | :app | docs | app/build.gradle.kts:37 |  |
| build dependency | :model | :shared | model/build.gradle.kts:39 |  |
| build dependency | :ui | :model | ui/build.gradle.kts:10 |  |
| build dependency | :ui | :shared | ui/build.gradle.kts:11 |  |
| http (the pages and kuvasz.js in the browser) | :ui | :app | ui/src/main/resources/js/kuvasz.js:194 |  |
| coverage aggregation | kuvasz | :app | build.gradle.kts:47 |  |
| coverage aggregation | kuvasz | :model | build.gradle.kts:48 |  |
| coverage aggregation | kuvasz | :shared | build.gradle.kts:49 |  |
| http to the published image | kbench | :app | benchmark/kbench/stack.py:17 | http://127.0.0.1:18080 |
| reads and writes its database tables | kbench | :app | benchmark/kbench/schema.py:1 |  |
| runs the published image | kuvasz-uptime | :app | helm/kuvasz-uptime/templates/deployment.yaml:39 |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | app/src/main/resources/application.yml:138, localdev/docker-compose.yml:3, docker-examples/docker-compose.yml:5, helm/kuvasz-uptime/templates/postgresql-statefulset.yaml:31, benchmark/compose.yml:14 | postgresql | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories, app/src/main/kotlin/com/kuvaszuptime/kuvasz/database/UnixSocketDatasourceConfigurer.kt::UnixSocketDatasourceConfigurer, model/build.gradle.kts, benchmark/kbench/stack.py |
|  | autenticazione | localdev/docker-compose.yml:34, app/src/testFixtures/kotlin/com/kuvaszuptime/kuvasz/testutils/KeycloakTestRealm.kt:11 | keycloak | app/src/uiTest/kotlin/com/kuvaszuptime/kuvasz/uitest/auth/OidcLoginUiTest.kt, app/src/test/kotlin/com/kuvaszuptime/kuvasz/security/OidcAuthenticationE2ETest.kt |
| OpenID Connect provider | autenticazione | app/src/main/resources/application.yml:73 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcAuthenticationMapper.kt::OidcAuthenticationMapper |
|  | servizio o API | app/src/main/resources/application.yml:6, app/build.gradle.kts:105 | prometheus | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics |
|  | servizio o API | app/src/main/resources/application.yml:9, app/build.gradle.kts:106 | opentelemetry | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics |
| SMTP | servizio o API | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/SMTPMailerConfig.kt:13 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SMTPMailer.kt::SMTPMailer |
|  | servizio o API | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyAPIClient.kt:11 | pagerduty | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PagerdutyEventHandler.kt::PagerdutyEventHandler, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyTestService.kt::PagerdutyTestService |
|  | servizio o API | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt:45 | pushover | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt::PushoverClient |
|  | servizio o API | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt:36, model/src/main/kotlin/com/kuvaszuptime/kuvasz/models/handlers/IntegrationConfig.kt:78 | slack | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt::SlackBotClient, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackWebhookService.kt::SlackWebhookClient |
|  | servizio o API | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt:22 | telegram | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt::TelegramAPIClient |
|  | servizio o API | model/src/main/kotlin/com/kuvaszuptime/kuvasz/models/handlers/IntegrationConfig.kt:114 | discord | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/DiscordWebhookService.kt::DiscordWebhookClient |
| Microsoft Teams | servizio o API | model/src/main/kotlin/com/kuvaszuptime/kuvasz/models/handlers/IntegrationConfig.kt:127 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/MsTeamsWebhookService.kt::MsTeamsWebhookClient |
| Apprise | servizio o API | model/src/main/kotlin/com/kuvaszuptime/kuvasz/models/handlers/IntegrationConfig.kt:163 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/AppriseService.kt::AppriseClient |
| Webhook receiver | servizio o API | model/src/main/kotlin/com/kuvaszuptime/kuvasz/models/handlers/IntegrationConfig.kt:221 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/GenericWebhookService.kt::GenericWebhookClient |
|  | servizio o API | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:91, docker-examples/install.sh:20 | github | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt::GitHubClient, docker-examples/install.sh:829 |
|  | servizio o API | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/DockerHostConfig.kt:20 | docker | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/docker/client/DockerApiClient.kt::DockerApiClient, docker-examples/install.sh:836, benchmark/kbench/stack.py::Stack |
| Monitored targets | servizio o API | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/HttpMonitorConfig.kt:11 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpUptimeChecker.kt::HttpUptimeChecker, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl/SSLValidator.kt::SSLValidator, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpConnectExecutor.kt::TcpConnectExecutor, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/PingExecutor.kt::PingExecutor, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsResolveExecutor.kt::DnsResolveExecutor |
| Outbound proxy | gateway | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/ProxyConfig.kt:17, localdev/docker-compose.yml:72 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/proxy/ProxyTunnel.kt::ProxyTunnel, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/ProxiedHttpClientRegistry.kt::ProxiedHttpClientRegistry |
| Connectivity targets | servizio o API | app/src/main/resources/application.yml:180 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt::ConnectivityChecker |
|  | servizio o API | helm/kuvasz-uptime/templates/deployment.yaml | kubernetes |  |
|  | servizio o API | .github/workflows | github.actions |  |
|  | servizio o API | .github/workflows/docker.yml:21, docker-examples/docker-compose.yml:18 | docker-hub | .github/workflows/docker.yml:157 |
| GitHub Container Registry | servizio o API | .github/workflows/helm.yml:41 |  | .github/workflows/helm.yml:41, .github/workflows/helm-manual.yml:37 |
|  | servizio o API | .github/workflows/main.yml:139, codecov.yml | codecov |  |
|  | servizio o API | .github/workflows/docs-deploy.yml:34, docs/docs/CNAME | github.pages |  |
|  | servizio o API | docs/overrides/main.html:5 | cloudflare | docs/overrides/main.html |
|  | servizio o API | docs/overrides/hooks/katex.py:17 | npm | docs/overrides/hooks/katex.py::_download |
|  | servizio o API | .github/dependabot.yml | dependabot |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- | --- |
|  | :app | GET | /api/v2/http-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.getMonitorsWithDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:35 | @Get("/") |
|  | :app | GET | /api/v2/http-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.getMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:55 | @Get("/{monitorId}") |
|  | :app | POST | /api/v2/http-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.createMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:59 | @Post("/") |
|  | :app | DELETE | /api/v2/http-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.deleteMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:63 | @Delete("/{monitorId}") |
|  | :app | PATCH | /api/v2/http-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.updateMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:72 | @Patch("/{monitorId}") |
|  | :app | GET | /api/v2/http-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.getUptimeEvents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:81 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/http-monitors/{monitorId}/ssl-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.getSSLEvents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:90 | /{monitorId}/ssl-events |
|  | :app | GET | /api/v2/http-monitors/{monitorId}/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.getMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:94 | /{monitorId}/stats |
|  | :app | GET | /api/v2/http-monitors/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.getMonitoringStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorOperations.kt:109 | @Get("/stats") |
|  | :app | GET | /api/v3/http-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorV3Controller.kt::HttpMonitorV3Controller.getMonitorsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorV3Operations.kt:24 | @Get("/") |
|  | :app | GET | /api/v3/http-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorV3Controller.kt::HttpMonitorV3Controller.getUptimeEventsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorV3Operations.kt:61 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v3/http-monitors/{monitorId}/ssl-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorV3Controller.kt::HttpMonitorV3Controller.getSSLEventsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorV3Operations.kt:81 | /{monitorId}/ssl-events |
|  | :app | GET | /api/v2/push-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.getMonitorsWithDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorOperations.kt:33 | @Get("/") |
|  | :app | GET | /api/v2/push-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.getMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorOperations.kt:47 | @Get("/{monitorId}") |
|  | :app | POST | /api/v2/push-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.createMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorOperations.kt:51 | @Post("/") |
|  | :app | DELETE | /api/v2/push-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.deleteMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorOperations.kt:55 | @Delete("/{monitorId}") |
|  | :app | PATCH | /api/v2/push-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.updateMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorOperations.kt:64 | @Patch("/{monitorId}") |
|  | :app | GET | /api/v2/push-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.getUptimeEvents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorOperations.kt:73 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/push-monitors/{monitorId}/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.getMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorOperations.kt:77 | /{monitorId}/stats |
|  | :app | GET | /api/v2/push-monitors/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.getMonitoringStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorOperations.kt:92 | @Get("/stats") |
|  | :app | GET | /api/v3/push-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorV3Controller.kt::PushMonitorV3Controller.getMonitorsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorV3Operations.kt:22 | @Get("/") |
|  | :app | GET | /api/v3/push-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorV3Controller.kt::PushMonitorV3Controller.getUptimeEventsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorV3Operations.kt:53 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/icmp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.getMonitorsWithDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorOperations.kt:33 | @Get("/") |
|  | :app | GET | /api/v2/icmp-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.getMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorOperations.kt:47 | @Get("/{monitorId}") |
|  | :app | POST | /api/v2/icmp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.createMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorOperations.kt:51 | @Post("/") |
|  | :app | DELETE | /api/v2/icmp-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.deleteMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorOperations.kt:55 | @Delete("/{monitorId}") |
|  | :app | PATCH | /api/v2/icmp-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.updateMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorOperations.kt:64 | @Patch("/{monitorId}") |
|  | :app | GET | /api/v2/icmp-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.getUptimeEvents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorOperations.kt:73 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/icmp-monitors/{monitorId}/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.getMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorOperations.kt:77 | /{monitorId}/stats |
|  | :app | GET | /api/v2/icmp-monitors/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.getMonitoringStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorOperations.kt:92 | @Get("/stats") |
|  | :app | GET | /api/v3/icmp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorV3Controller.kt::IcmpMonitorV3Controller.getMonitorsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorV3Operations.kt:22 | @Get("/") |
|  | :app | GET | /api/v3/icmp-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorV3Controller.kt::IcmpMonitorV3Controller.getUptimeEventsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorV3Operations.kt:53 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/tcp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.getMonitorsWithDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorOperations.kt:33 | @Get("/") |
|  | :app | GET | /api/v2/tcp-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.getMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorOperations.kt:47 | @Get("/{monitorId}") |
|  | :app | POST | /api/v2/tcp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.createMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorOperations.kt:51 | @Post("/") |
|  | :app | DELETE | /api/v2/tcp-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.deleteMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorOperations.kt:55 | @Delete("/{monitorId}") |
|  | :app | PATCH | /api/v2/tcp-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.updateMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorOperations.kt:64 | @Patch("/{monitorId}") |
|  | :app | GET | /api/v2/tcp-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.getUptimeEvents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorOperations.kt:73 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/tcp-monitors/{monitorId}/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.getMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorOperations.kt:77 | /{monitorId}/stats |
|  | :app | GET | /api/v2/tcp-monitors/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.getMonitoringStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorOperations.kt:92 | @Get("/stats") |
|  | :app | GET | /api/v3/tcp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorV3Controller.kt::TcpMonitorV3Controller.getMonitorsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorV3Operations.kt:22 | @Get("/") |
|  | :app | GET | /api/v3/tcp-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorV3Controller.kt::TcpMonitorV3Controller.getUptimeEventsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorV3Operations.kt:53 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/dns-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.getMonitorsWithDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorOperations.kt:33 | @Get("/") |
|  | :app | GET | /api/v2/dns-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.getMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorOperations.kt:47 | @Get("/{monitorId}") |
|  | :app | POST | /api/v2/dns-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.createMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorOperations.kt:51 | @Post("/") |
|  | :app | DELETE | /api/v2/dns-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.deleteMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorOperations.kt:55 | @Delete("/{monitorId}") |
|  | :app | PATCH | /api/v2/dns-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.updateMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorOperations.kt:64 | @Patch("/{monitorId}") |
|  | :app | GET | /api/v2/dns-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.getUptimeEvents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorOperations.kt:73 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/dns-monitors/{monitorId}/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.getMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorOperations.kt:77 | /{monitorId}/stats |
|  | :app | GET | /api/v2/dns-monitors/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.getMonitoringStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorOperations.kt:92 | @Get("/stats") |
|  | :app | GET | /api/v3/dns-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorV3Controller.kt::DnsMonitorV3Controller.getMonitorsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorV3Operations.kt:22 | @Get("/") |
|  | :app | GET | /api/v3/dns-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorV3Controller.kt::DnsMonitorV3Controller.getUptimeEventsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorV3Operations.kt:53 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/docker-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.getMonitorsWithDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorOperations.kt:33 | @Get("/") |
|  | :app | GET | /api/v2/docker-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.getMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorOperations.kt:47 | @Get("/{monitorId}") |
|  | :app | POST | /api/v2/docker-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.createMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorOperations.kt:51 | @Post("/") |
|  | :app | DELETE | /api/v2/docker-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.deleteMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorOperations.kt:55 | @Delete("/{monitorId}") |
|  | :app | PATCH | /api/v2/docker-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.updateMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorOperations.kt:64 | @Patch("/{monitorId}") |
|  | :app | GET | /api/v2/docker-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.getUptimeEvents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorOperations.kt:73 | /{monitorId}/uptime-events |
|  | :app | GET | /api/v2/docker-monitors/{monitorId}/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.getMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorOperations.kt:77 | /{monitorId}/stats |
|  | :app | GET | /api/v2/docker-monitors/stats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.getMonitoringStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorOperations.kt:92 | @Get("/stats") |
|  | :app | GET | /api/v3/docker-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorV3Controller.kt::DockerMonitorV3Controller.getMonitorsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorV3Operations.kt:22 | @Get("/") |
|  | :app | GET | /api/v3/docker-monitors/{monitorId}/uptime-events | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorV3Controller.kt::DockerMonitorV3Controller.getUptimeEventsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorV3Operations.kt:53 | /{monitorId}/uptime-events |
|  | :app | POST | /api/v2/push-monitors/heartbeats/{clientSecret} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatController.kt::PushMonitorHeartbeatController.sendHeartbeatViaPost | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt:13 | @Post("/{clientSecret}") |
|  | :app | GET | /api/v2/push-monitors/heartbeats/{clientSecret} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatController.kt::PushMonitorHeartbeatController.sendHeartbeatViaGet | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt:17 | @Get("/{clientSecret}") |
|  | :app | POST | /api/v2/push-monitors/heartbeats/{clientSecret}/failure | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatController.kt::PushMonitorHeartbeatController.signalFailureViaPost | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt:21 | @Post("/{clientSecret}/failure") |
|  | :app | GET | /api/v2/push-monitors/heartbeats/{clientSecret}/failure | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatController.kt::PushMonitorHeartbeatController.signalFailureViaGet | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt:25 | @Get("/{clientSecret}/failure") |
|  | :app | GET | /api/v2/monitors/export/yaml | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorController.kt::MonitorController.getYamlMonitorsExport | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorOperations.kt:16 | /export/yaml |
|  | :app | POST | /api/v2/monitors/import/yaml | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorController.kt::MonitorController.importYamlMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorOperations.kt:25 | /import/yaml |
|  | :app | GET | /api/v2/incidents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt::IncidentController.getIncidents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentOperations.kt:30 | @Get("/") |
|  | :app | GET | /api/v2/incidents/{incidentType}/{eventId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt::IncidentController.getIncidentDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentOperations.kt:57 | /{incidentType}/{eventId} |
|  | :app | POST | /api/v2/incidents/{incidentType}/{eventId}/notes | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt::IncidentController.createIncidentNote | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentOperations.kt:61 | /{incidentType}/{eventId}/notes |
|  | :app | PATCH | /api/v2/incidents/notes/{incidentNoteId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt::IncidentController.updateIncidentNote | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentOperations.kt:76 | /notes/{incidentNoteId} |
|  | :app | DELETE | /api/v2/incidents/notes/{incidentNoteId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt::IncidentController.deleteIncidentNote | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentOperations.kt:80 | /notes/{incidentNoteId} |
|  | :app | GET | /api/v3/incidents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentV3Controller.kt::IncidentV3Controller.getIncidentsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentV3Operations.kt:21 | @Get("/") |
|  | :app | GET | /api/v3/incidents/{incidentType} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentV3Controller.kt::IncidentV3Controller.getIncidentsOfTypePage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentV3Operations.kt:61 | /{incidentType} |
|  | :app | POST | /api/v2/integrations/{integrationId}/test | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt::IntegrationController.sendTestNotification | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationOperations.kt:15 | /{integrationId}/test |
|  | :app | GET | /api/v2/integrations | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt::IntegrationController.getIntegrations | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationOperations.kt:21 | @Get("/") |
|  | :app | GET | /api/v2/maintenance-windows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.getMaintenanceWindows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowOperations.kt:30 | @Get("/") |
|  | :app | GET | /api/v2/maintenance-windows/{maintenanceWindowId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.getMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowOperations.kt:34 | @Get("/{maintenanceWindowId}") |
|  | :app | POST | /api/v2/maintenance-windows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.createMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowOperations.kt:38 | @Post("/") |
|  | :app | DELETE | /api/v2/maintenance-windows/{maintenanceWindowId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.deleteMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowOperations.kt:42 | @Delete("/{maintenanceWindowId}") |
|  | :app | PATCH | /api/v2/maintenance-windows/{maintenanceWindowId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.updateMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowOperations.kt:53 | @Patch("/{maintenanceWindowId}") |
|  | :app | GET | /api/v2/maintenance-windows/export/yaml | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.getYamlMaintenanceWindowsExport | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowOperations.kt:57 | /export/yaml |
|  | :app | POST | /api/v2/maintenance-windows/import/yaml | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.importYamlMaintenanceWindows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowOperations.kt:66 | /import/yaml |
|  | :app | GET | /api/v3/maintenance-windows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowV3Controller.kt::MaintenanceWindowV3Controller.getMaintenanceWindowsPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowV3Operations.kt:18 | @Get("/") |
|  | :app | GET | /api/v2/status-pages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.getStatusPages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageOperations.kt:32 | @Get("/") |
|  | :app | GET | /api/v2/status-pages/{statusPageId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.getStatusPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageOperations.kt:42 | @Get("/{statusPageId}") |
|  | :app | GET | /api/v2/status-pages/{statusPageId}/details | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.getStatusPageDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageOperations.kt:50 | /{statusPageId}/details |
|  | :app | POST | /api/v2/status-pages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.createStatuspage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageOperations.kt:54 | @Post("/") |
|  | :app | DELETE | /api/v2/status-pages/{statusPageId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.deleteStatusPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageOperations.kt:58 | @Delete("/{statusPageId}") |
|  | :app | PATCH | /api/v2/status-pages/{statusPageId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.updateStatusPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageOperations.kt:67 | @Patch("/{statusPageId}") |
|  | :app | GET | /api/v2/status-pages/export/yaml | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.getYamlStatusPagesExport | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageOperations.kt:71 | /export/yaml |
|  | :app | POST | /api/v2/status-pages/import/yaml | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.importYamlStatusPages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageOperations.kt:80 | /import/yaml |
|  | :app | GET | /api/v3/status-pages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageV3Controller.kt::StatusPageV3Controller.getStatusPagesPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageV3Operations.kt:18 | @Get("/") |
|  | :app | GET | /api/v2/settings | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/settings/SettingsController.kt::SettingsController.getSettings | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/settings/SettingsOperations.kt:10 | @Get("/") |
|  | :app | GET | /api/v2/docker-hosts | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/docker/DockerHostController.kt::DockerHostController.getDockerHosts | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/docker/DockerHostOperations.kt:10 | @Get("/") |
|  | :app | GET | /api/v2/proxies | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/proxy/ProxyController.kt::ProxyController.getProxies | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/proxy/ProxyOperations.kt:10 | @Get("/") |
|  | :app | GET | /api/internal/categories | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalCategoryController.kt::InternalCategoryController.getCategories | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalCategoryOperations.kt:7 | @Get |
|  | :app | GET | /api/internal/docker-hosts/{dockerHostName}/containers | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalDockerContainerController.kt::InternalDockerContainerController.getContainers | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalDockerContainerOperations.kt:14 | /{dockerHostName}/containers |
|  | :app | GET | /api/internal/monitor-charts/http/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getHttpMonitorChart | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartOperations.kt:18 | /http/{monitorId} |
|  | :app | GET | /api/internal/monitor-charts/tcp/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getTcpMonitorChart | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartOperations.kt:26 | /tcp/{monitorId} |
|  | :app | GET | /api/internal/monitor-charts/dns/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getDnsMonitorChart | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartOperations.kt:34 | /dns/{monitorId} |
|  | :app | GET | /api/internal/monitor-charts/icmp/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getIcmpMonitorChart | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartOperations.kt:42 | /icmp/{monitorId} |
|  | :app | GET | /api/internal/monitor-charts/docker/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getDockerMonitorChart | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartOperations.kt:50 | /docker/{monitorId} |
|  | :app | GET | /api/internal/monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorController.kt::InternalMonitorController.getMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorOperations.kt:8 | @Get |
|  | :app | GET | /api/internal/validation/cron | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalValidationController.kt::InternalValidationController.validateCron | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalValidationOperations.kt:13 | /cron |
|  | :app | GET | / | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.dashboard | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:45 | DASHBOARD_PATH |
|  | :app | GET | /fragments/dashboard | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.dashboardOverview | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:51 | DASHBOARD_FRAGMENT_PATH |
|  | :app | GET | /fragments/connectivity-badge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.connectivityBadge | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:58 | CONNECTIVITY_BADGE_FRAGMENT_PATH |
|  | :app | GET | /login | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.login | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:63 | LOGIN_PATH |
|  | :app | GET | /settings | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.settings | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:72 |  |
|  | :app | GET | /integrations | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.integrations | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt:83 |  |
|  | :app | GET | /http-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt:33 |  |
|  | :app | GET | /http-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt:45 |  |
|  | :app | GET | /http-monitors/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitorTable | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt:63 |  |
|  | :app | GET | /http-monitors/fragments/details-heading/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitorHeading | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt:87 |  |
|  | :app | GET | /push-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt:33 |  |
|  | :app | GET | /push-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt:45 |  |
|  | :app | GET | /push-monitors/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitorList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt:63 |  |
|  | :app | GET | /push-monitors/fragments/details-heading/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitorHeading | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt:85 |  |
|  | :app | GET | /icmp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt:33 |  |
|  | :app | GET | /icmp-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt:45 |  |
|  | :app | GET | /icmp-monitors/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitorList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt:63 |  |
|  | :app | GET | /icmp-monitors/fragments/details-heading/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitorHeading | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt:85 |  |
|  | :app | GET | /tcp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt:33 |  |
|  | :app | GET | /tcp-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt:45 |  |
|  | :app | GET | /tcp-monitors/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitorList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt:63 |  |
|  | :app | GET | /tcp-monitors/fragments/details-heading/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitorHeading | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt:85 |  |
|  | :app | GET | /dns-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt:35 |  |
|  | :app | GET | /dns-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt:47 |  |
|  | :app | GET | /dns-monitors/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt:65 |  |
|  | :app | GET | /dns-monitors/fragments/details-heading/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorHeading | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt:87 |  |
|  | :app | GET | /dns-monitors/fragments/snapshot/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorSnapshot | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt:109 |  |
|  | :app | GET | /docker-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt:33 |  |
|  | :app | GET | /docker-monitors/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt:45 |  |
|  | :app | GET | /docker-monitors/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitorList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt:63 |  |
|  | :app | GET | /docker-monitors/fragments/details-heading/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitorHeading | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt:85 |  |
|  | :app | GET | /incidents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt:33 | @Get("/") |
|  | :app | GET | /incidents/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidentList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt:39 | /fragments/list |
|  | :app | GET | /incidents/fragments/monitor/{incidentType}/{monitorId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.monitorIncidentList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt:53 | /fragments/monitor/{incidentType}/{monitorId} |
|  | :app | GET | /incidents/{incidentType}/{eventId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidentDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt:67 | /{incidentType}/{eventId} |
|  | :app | GET | /incidents/fragments/details/{incidentType}/{eventId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidentDetailsFragment | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt:77 | /fragments/details/{incidentType}/{eventId} |
|  | :app | GET | /maintenance-windows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt:28 | @Get("/") |
|  | :app | GET | /maintenance-windows/{maintenanceWindowId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindowDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt:34 | /{maintenanceWindowId} |
|  | :app | GET | /maintenance-windows/fragments/details-heading/{maintenanceWindowId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindowHeading | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt:48 | /fragments/details-heading/{maintenanceWindowId} |
|  | :app | GET | /maintenance-windows/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindowList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt:58 | /fragments/list |
|  | :app | GET | /status-pages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt:28 | @Get("/") |
|  | :app | GET | /status-pages/{statusPageId} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPageDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt:34 | /{statusPageId} |
|  | :app | GET | /status-pages/fragments/list | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPageList | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt:49 | /fragments/list |
|  | :app | GET | /status | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt::ExternalStatusPageController.getDefaultStatusPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt:36 | @Get("/") |
|  | :app | GET | /status/{slug} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt::ExternalStatusPageController.getStatusPage | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt:50 | /{slug} |
| framework | :app | POST | /auth/login | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebAuthProvider.kt::WebAuthProvider.authenticate | app/src/main/resources/application.yml:47 |  |
| framework | :app | GET | /auth/logout |  | app/src/main/resources/application.yml:51 |  |
| framework | :app | POST | /auth/logout |  | app/src/main/resources/application.yml:51 |  |
| framework | :app | GET | /oauth/login/oidc |  | app/src/main/resources/application.yml:73 | oidc |
| framework | :app | GET | /oauth/callback/oidc | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcAuthenticationMapper.kt::OidcAuthenticationMapper.createAuthenticationResponse | app/src/main/resources/application.yml:73 | oidc |
| framework | :app | GET | /oauth/logout |  | app/src/main/resources/application.yml:70 | end-session |
| framework | :app | POST | /mcp | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp | app/src/main/resources/application.yml:91 |  |
| framework | :app | GET | /api/v2/health |  | app/src/main/resources/swagger/additional-endpoints.yml:6 |  |
| framework | :app | GET | /api/v2/prometheus |  | app/src/main/resources/swagger/additional-endpoints.yml:27 |  |
| static resources | :app | GET | /schemas/** |  | app/src/main/resources/application.yml:103 |  |
| static resources | :app | GET | /public/** |  | app/src/main/resources/application.yml:106 |  |
| static resources | :app | GET | /robots.txt |  | app/src/main/resources/application.yml:108 | robots |

### page

| module | template | title | rendered_by | route | also |
| --- | --- | --- | --- | --- | --- |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt | Login | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.login | /login |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt | Dashboard | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.dashboard | / |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt | Settings | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.settings | /settings |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Integrations.kt | Integrations | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.integrations | /integrations |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/http/HttpMonitors.kt | HTTP & SSL monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitors | /http-monitors |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/http/HttpMonitorDetails.kt | name of the monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitorDetails | /http-monitors/{monitorId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/push/PushMonitors.kt | Push monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitors | /push-monitors |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/push/PushMonitorDetails.kt | name of the monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitorDetails | /push-monitors/{monitorId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/icmp/IcmpMonitors.kt | ICMP monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitors | /icmp-monitors |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/icmp/IcmpMonitorDetails.kt | name of the monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitorDetails | /icmp-monitors/{monitorId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/tcp/TcpMonitors.kt | TCP monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitors | /tcp-monitors |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/tcp/TcpMonitorDetails.kt | name of the monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitorDetails | /tcp-monitors/{monitorId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/dns/DnsMonitors.kt | DNS monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitors | /dns-monitors |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/dns/DnsMonitorDetails.kt | name of the monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorDetails | /dns-monitors/{monitorId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/docker/DockerMonitors.kt | Docker monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitors | /docker-monitors |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/docker/DockerMonitorDetails.kt | name of the monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitorDetails | /docker-monitors/{monitorId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt | Incidents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidents | /incidents |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/incident/IncidentDetails.kt | Incident of {monitor} | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidentDetails | /incidents/{incidentType}/{eventId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPages.kt | Status pages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPages | /status-pages |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPageDetails.kt | title of the status page | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPageDetails | /status-pages/{statusPageId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindows.kt | Maintenance windows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindows | /maintenance-windows |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindowDetails.kt | name of the window | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindowDetails | /maintenance-windows/{maintenanceWindowId} |  |
| :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/PublicStatusPage.kt | title of the status page | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt::ExternalStatusPageController.render | /status/{slug} | /status, the default page |
| docs | docs/docs/index.md | Introduction | docs/mkdocs.yml | / | the other pages of the nav of docs/mkdocs.yml, see gaps |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Sign in | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:115 | POST /auth/login |  |
| Login (OIDC) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:49 | GET /oauth/login/oidc |  |
| site logo | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:62 | GET / |  |
| connectivity badge | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:27 | GET /settings#connectivity-check-settings |  |
| dark mode | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:107 | setTheme('dark') in the browser |  |
| light mode | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:114 | setTheme('light') in the browser |  |
| HTTP & SSL | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:44 | GET /http-monitors |  |
| Push | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:49 | GET /push-monitors |  |
| ICMP | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:54 | GET /icmp-monitors |  |
| TCP | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:59 | GET /tcp-monitors |  |
| DNS | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:64 | GET /dns-monitors |  |
| Docker | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:69 | GET /docker-monitors |  |
| Incidents | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:77 | GET /incidents |  |
| Integrations | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:83 | GET /integrations |  |
| Status pages | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:89 | GET /status-pages |  |
| Maintenance windows | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:95 | GET /maintenance-windows |  |
| Settings | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:101 | GET /settings |  |
| Sign out | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:116 | GET /auth/logout, or GET /oauth/logout when the OIDC logout is enabled |  |
| period of the dashboard | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt:98 | GET /?period={period} |  |
| refresh the dashboard | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt:100 | GET /fragments/dashboard |  |
| Add a new monitor (one item per type) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt:84 | opens the create form of the type |  |
| recent incident | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:592 | GET /incidents/{incidentType}/{eventId} |  |
| View all incidents | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:554 | GET /incidents?period={period} |  |
| Manage maintenance windows | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:686 | GET /maintenance-windows |  |
| maintenance window of the dashboard | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:722 | GET /maintenance-windows/{maintenanceWindowId} |  |
| monitor of the dashboard | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:776 | GET /{type}-monitors/{monitorId} |  |
| monitor type of the dashboard | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:318 | GET /{type}-monitors |  |
| certificates of the dashboard | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:632 | GET /http-monitors |  |
| create a monitor (one page per type) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:86 | opens the create form |  |
| refresh the monitors | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:93 | GET /{type}-monitors/fragments/list |  |
| monitor of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:31 | GET /{type}-monitors/{monitorId} |  |
| edit a monitor of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:192 | GET /api/v2/{type}-monitors/{monitorId}, then the form |  |
| clone a monitor of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:198 | GET /api/v2/{type}-monitors/{monitorId}, then the form |  |
| enable or disable a monitor of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:204 | PATCH /api/v2/{type}-monitors/{monitorId} | ui/src/main/resources/js/kuvasz.js:365 |
| delete a monitor of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:209 | opens the confirmation |  |
| confirm the deletion of a monitor | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DeleteMonitorModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DeleteMonitorModal.kt:20 | DELETE /api/v2/{type}-monitors/{monitorId} | ui/src/main/resources/js/kuvasz.js:441 |
| enable or disable a monitor (details) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:150 | PATCH /api/v2/{type}-monitors/{monitorId} | ui/src/main/resources/js/kuvasz.js:426 |
| edit a monitor (details) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:161 | opens the form |  |
| delete a monitor (details) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:166 | opens the confirmation |  |
| save a monitor | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorUpsertModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorUpsertModal.kt:160 | POST /api/v2/{type}-monitors or PATCH /api/v2/{type}-monitors/{monitorId} | ui/src/main/resources/js/kuvasz.js:1485 |
| generate a client secret | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/push/MonitorCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/push/MonitorCreateUpdateModal.kt:110 | a random secret, in the browser |  |
| copy the heartbeat address | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/push/MonitorCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/push/MonitorCreateUpdateModal.kt:116 | copies the heartbeat address to the clipboard | ui/src/main/resources/js/kuvasz.js:1856 |
| add a DNS matcher | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/dns/MonitorCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/dns/MonitorCreateUpdateModal.kt:339 | adds a row to the form |  |
| remove a DNS matcher | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/dns/MonitorCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/dns/MonitorCreateUpdateModal.kt:296 | removes a row of the form |  |
| add a header or an expectation | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/http/MonitorCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/http/MonitorCreateUpdateModal.kt:458 | adds a row to the form |  |
| remove a header or an expectation | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/http/MonitorCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/http/MonitorCreateUpdateModal.kt:421 | removes a row of the form |  |
| all incidents of the monitor | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsContentComponents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsContentComponents.kt:57 | GET /incidents with the filters of the monitor |  |
| clear the filters of a list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/ListFilterPanel.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/ListFilterPanel.kt:54 | reloads the fragment of the list |  |
| page of a list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/Pagination.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/Pagination.kt:100 | reloads the fragment of the list |  |
| sort header of a list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/SortableHeader.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/SortableHeader.kt:26 | reloads the fragment of the list |  |
| incident of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt:305 | GET /incidents/{incidentType}/{eventId} |  |
| refresh the incidents | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt:344 | GET /incidents/fragments/list |  |
| monitor of the incident | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentDetailsHeading.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentDetailsHeading.kt:63 | GET /{type}-monitors/{monitorId} |  |
| Add note | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/incident/IncidentDetails.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/incident/IncidentDetails.kt:57 | opens the note form |  |
| Edit note | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentTimeline.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentTimeline.kt:196 | opens the note form |  |
| save a note | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentNoteModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentNoteModal.kt:162 | POST /api/v2/incidents/{incidentType}/{eventId}/notes or PATCH /api/v2/incidents/notes/{incidentNoteId} | ui/src/main/resources/js/kuvasz.js:3397 |
| Delete (note) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentNoteModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentNoteModal.kt:145 | DELETE /api/v2/incidents/notes/{incidentNoteId} | ui/src/main/resources/js/kuvasz.js:3426 |
| test an integration | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Integrations.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Integrations.kt:140 | POST /api/v2/integrations/{integrationId}/test | ui/src/main/resources/js/kuvasz.js:2445 |
| create a status page | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPages.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPages.kt:69 | opens the create form |  |
| status page of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt:237 | GET /status-pages/{statusPageId} |  |
| open the public page | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt:319 | GET /status/{slug} |  |
| edit a status page of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt:283 | GET /api/v2/status-pages/{statusPageId}, then the form |  |
| clone a status page of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt:289 | GET /api/v2/status-pages/{statusPageId}, then the form |  |
| publish or hide a status page (details) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPageDetails.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPageDetails.kt:51 | PATCH /api/v2/status-pages/{statusPageId} | ui/src/main/resources/js/kuvasz.js:463 |
| edit a status page (details) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPageDetails.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPageDetails.kt:65 | opens the form |  |
| save a status page | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageCreateUpdateModal.kt:203 | POST /api/v2/status-pages or PATCH /api/v2/status-pages/{statusPageId} | ui/src/main/resources/js/kuvasz.js:1485 |
| confirm the deletion of a status page | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/DeleteStatusPageModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/DeleteStatusPageModal.kt:14 | DELETE /api/v2/status-pages/{statusPageId} | ui/src/main/resources/js/kuvasz.js:473 |
| incidents of a day (public page) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageIncidents.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageIncidents.kt:202 | opens the incidents of the monitor, in the browser |  |
| create a maintenance window | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindows.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindows.kt:69 | opens the create form |  |
| maintenance window of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt:147 | GET /maintenance-windows/{maintenanceWindowId} |  |
| edit a window of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt:202 | GET /api/v2/maintenance-windows/{maintenanceWindowId}, then the form |  |
| clone a window of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt:208 | GET /api/v2/maintenance-windows/{maintenanceWindowId}, then the form |  |
| enable or disable a window of the list | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt:214 | PATCH /api/v2/maintenance-windows/{maintenanceWindowId} | ui/src/main/resources/js/kuvasz.js:2996 |
| enable or disable a window (details) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindowDetails.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindowDetails.kt:51 | PATCH /api/v2/maintenance-windows/{maintenanceWindowId} | ui/src/main/resources/js/kuvasz.js:3019 |
| edit a window (details) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindowDetails.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindowDetails.kt:62 | opens the form |  |
| monitor of the window | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindowDetails.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindowDetails.kt:189 | GET /{type}-monitors/{monitorId} |  |
| duration shortcut | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowCreateUpdateModal.kt:294 | sets the duration, in the browser |  |
| save a maintenance window | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowCreateUpdateModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowCreateUpdateModal.kt:239 | POST /api/v2/maintenance-windows or PATCH /api/v2/maintenance-windows/{maintenanceWindowId} | ui/src/main/resources/js/kuvasz.js:1485 |
| confirm the deletion of a window | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/DeleteMaintenanceWindowModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/DeleteMaintenanceWindowModal.kt:14 | DELETE /api/v2/maintenance-windows/{maintenanceWindowId} | ui/src/main/resources/js/kuvasz.js:3032 |
| download the monitors | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:704 | GET /api/v2/monitors/export/yaml |  |
| download the status pages | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:716 | GET /api/v2/status-pages/export/yaml |  |
| download the maintenance windows | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:728 | GET /api/v2/maintenance-windows/export/yaml |  |
| Import monitors, Import status pages, Import maintenance windows (menu) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:769 | opens the import form |  |
| Preview import, Import (form of the three imports) | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/ImportModal.kt | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/ImportModal.kt:144 | POST /api/v2/monitors/import/yaml, /api/v2/status-pages/import/yaml or /api/v2/maintenance-windows/import/yaml | ui/src/main/resources/js/kuvasz.js:2838 |

### main

| module | symbol | how |
| --- | --- | --- |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/Application.kt::Application.main | Micronaut application (mainClass of app/build.gradle.kts, ENTRYPOINT of the image) |
| :app | app/docker/training/train.sh | shell script run in the image build, trains the AOT cache |
| :app | app/docker/check-image.sh | shell script, checks a built image |
| kuvasz | docker-build.sh | shell script, builds the image locally |
| kuvasz | docker-examples/install.sh | interactive shell script, installs an instance with compose |
| kbench | benchmark/kbench/run.py::main | python -m kbench.run |
| kbench | benchmark/kbench/smoke.py::main | python -m kbench.smoke |
| kbench | benchmark/kbench/generate.py::main | python -m kbench.generate |
| kbench | benchmark/kbench/report.py::main | python -m kbench.report |
| kbench | benchmark/kbench/disksize.py::main | python -m kbench.disksize |
| kbench | benchmark/kbench/pusher.py::main | python -m kbench.pusher, started by the runner |
| kbench | benchmark/kbench/uiload.py::main | python -m kbench.uiload, started by the runner |

### scheduled

| module | what | symbol | at | every | started_at | runs_in |
| --- | --- | --- | --- | --- | --- | --- |
| :app | HTTP checks, one task per enabled monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpCheckScheduler.kt::HttpCheckScheduler.runCheck | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:161 | the interval of the monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:152 |  |
| :app | SSL checks, one task per HTTP monitor with the check enabled | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpCheckScheduler.kt::HttpCheckScheduler.runSSLCheck | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpCheckScheduler.kt:98 | 1 day |  |  |
| :app | ICMP checks, one task per enabled monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/IcmpCheckScheduler.kt::IcmpCheckScheduler.runCheck | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:161 | the interval of the monitor |  |  |
| :app | TCP checks, one task per enabled monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpCheckScheduler.kt::TcpCheckScheduler.runCheck | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:161 | the interval of the monitor |  |  |
| :app | DNS checks, one task per enabled monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsCheckScheduler.kt::DnsCheckScheduler.runCheck | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:161 | the interval of the monitor |  |  |
| :app | Docker checks, one task per enabled monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerCheckScheduler.kt::DockerCheckScheduler.runCheck | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeCheckScheduler.kt:161 | the interval of the monitor |  |  |
| :app | missed heartbeats of the push monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt::HeartbeatCheckScheduler.check | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/push/HeartbeatChecker.kt:75 | 5 seconds |  |  |
| :app | outbound connectivity probe, when enabled | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt::ConnectivityCheckScheduler.runProbe | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt:201 | 60 seconds by default |  |  |
| :app | start of a maintenance window | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt::MaintenanceWindowScheduler.scheduleStart | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt:130 | once per occurrence, cron or single |  |  |
| :app | end of a maintenance window | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt::MaintenanceWindowScheduler.scheduleEnd | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowScheduler.kt:138 | once per occurrence, cron or single |  |  |
| :app | deletion of old events and measurements | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt::DatabaseCleaner.cleanObsoleteData | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/DatabaseCleaner.kt:50 | cron 0 2 * * * |  |  |
| :app | new version check, when enabled | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt::VersionCheckScheduler.scheduleVersionCheck | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:31 | 12 hours |  |  |
| :app | push of the metrics over OTLP, when enabled |  | app/src/main/resources/application.yml:13 | PT1M by default |  | the Micrometer OTLP registry |
| :ui | refresh of a monitor details heading |  | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsHeadingComponents.kt:37 | 15 seconds |  | the browser (htmx) |
| :ui | refresh of a public status page |  | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/StatusPageLayout.kt:54 | 60 seconds |  | the browser (htmx) |
| :ui | refresh of the connectivity badge |  | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:83 | the interval of the connectivity check |  | the browser (htmx) |
|  | liveness and readiness probes |  | helm/kuvasz-uptime/values.yaml:134 | 60 and 10 seconds |  | Kubernetes |
|  | compose health check |  | docker-examples/docker-compose.yml:49 | 60 seconds |  | Docker |
|  | dependency updates |  | .github/dependabot.yml:6 | daily |  | Dependabot |

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| :app | start of the application: configuration import and start of the jobs | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt::AppBootstrapper.bootstrap | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/AppBootstrapper.kt:128 |  |
| :app | start of the application: notice about an unreachable OIDC provider | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcProviderStartupNotice.kt::OidcProviderStartupNotice | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcProviderStartupNotice.kt:24 |  |
| :app | creation of the datasource: unix socket of the database | app/src/main/kotlin/com/kuvaszuptime/kuvasz/database/UnixSocketDatasourceConfigurer.kt::UnixSocketDatasourceConfigurer.onCreated | app/src/main/kotlin/com/kuvaszuptime/kuvasz/database/UnixSocketDatasourceConfigurer.kt:23 |  |
| :app | uptime events, to every notification sender | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt::NotificationEventHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt:26 |  |
| :app | SSL events, to every notification sender | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt::NotificationEventHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt:35 |  |
| :app | maintenance window events, to every notification sender | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt::NotificationEventHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt:44 |  |
| :app | DNS records changed, to every notification sender | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt::NotificationEventHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt:50 |  |
| :app | Docker container restarted, to every notification sender | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt::NotificationEventHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/NotificationEventHandler.kt:56 |  |
| :app | incident notes, to the Slack bot | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt::SlackBotEventHandler.handleIncidentNoteEvent | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt:61 |  |
| :app | every monitor event, to the log | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/LogEventHandler.kt::LogEventHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/LogEventHandler.kt:24 |  |
| :app | monitor lifecycle events, to every metrics exporter | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics/MetricsExporter.kt | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics/MetricsExporter.kt:187 |  |
| :app | HTTP up events, to the latency gauge (the other 16 exporters subscribe in the same way) | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics/http/HttpLatencyExporter.kt::HttpLatencyExporter.subscribeToEvents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/metrics/http/HttpLatencyExporter.kt:41 |  |
| :model | database trigger: deletion of an HTTP monitor removes it from the status pages (the other types have their own) |  | model/src/main/resources/db/migration/V14__Status_pages.sql:36 | PostgreSQL |
| :model | database trigger: renaming of an HTTP monitor in the status pages (the other types have their own) |  | model/src/main/resources/db/migration/V14__Status_pages.sql:64 | PostgreSQL |
| :model | database trigger: deletion of a monitor removes it from the maintenance windows |  | model/src/main/resources/db/migration/V21__Maintenance_windows.sql:45 | PostgreSQL |
| :model | database trigger: renaming of a monitor in the maintenance windows |  | model/src/main/resources/db/migration/V21__Maintenance_windows.sql:79 | PostgreSQL |
| :model | database trigger: deletion of a monitor removes its pending failures |  | model/src/main/resources/db/migration/V29__Remove_pending_failures_of_every_monitor_type.sql:3 | PostgreSQL |
| :model | database trigger: a change of the drift settings removes the DNS snapshot |  | model/src/main/resources/db/migration/V23__DNS_monitors.sql:103 | PostgreSQL |
| :model | database trigger: deletion of events removes their notes |  | model/src/main/resources/db/migration/V34__Incident_notes.sql:36 | PostgreSQL |
| :model | database trigger: deletion of events removes their Slack threads |  | model/src/main/resources/db/migration/V35__Integration_threads.sql:29 | PostgreSQL |
|  | CI on a push or a pull request on main |  | .github/workflows/main.yml:4 | Github Actions |
|  | image release on a tag or by hand |  | .github/workflows/docker.yml:6 | Github Actions |
|  | chart release on a tag |  | .github/workflows/helm.yml:3 | Github Actions |
|  | chart release by hand, with a version |  | .github/workflows/helm-manual.yml:3 | Github Actions |
|  | chart checks on a change under helm |  | .github/workflows/helm-ci.yml:4 | Github Actions |
|  | documentation build on a change under docs |  | .github/workflows/docs-build.yml:3 | Github Actions |
|  | documentation deploy on a tag |  | .github/workflows/docs-deploy.yml:3 | Github Actions |
|  | install script checks on a change under docker-examples |  | .github/workflows/install-script.yml:3 | Github Actions |

### filter

| module | what | symbol | at |
| --- | --- | --- | --- |
| :app | OIDC provider metadata fetched again before /oauth/**, only with OIDC | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcProviderMetadataFilter.kt::OidcProviderMetadataFilter.ensureProviderMetadata | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcProviderMetadataFilter.kt:34 |
| :app | @WebSecured interceptor of the UI routes | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebSecured.kt::WebSecuredInterceptor.intercept | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebSecured.kt:24 |
| :app | @UnauthenticatedOnly interceptor of /login | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/UnauthenticatedOnly.kt::UnauthenticatedOnlyInterceptor.intercept | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/UnauthenticatedOnly.kt:23 |
| :app | API key validation of /api/v2, /api/v3 and /mcp | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt::ApiKeyTokenValidator.validateToken | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:36 |

### error_handler

| module | symbol | at | does |
| --- | --- | --- | --- |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.notFoundExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:36 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.duplicationExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:42 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.validationExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:48 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.conversionExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:52 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.jsonParseExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:58 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.persistenceExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:64 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.schedulingErrorHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:70 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.readOnlyResourceExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:76 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.nonExistingIntegrationIdExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:85 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.invalidIntegrationIdExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:94 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.invalidMonitorIdExceptionHandler | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:103 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.authError | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:115 | redirects to /login |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.alreadyLoggedInError | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:125 | redirects to / |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.readOnlyMonitorNameError | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:130 |  |
| :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt::GlobalErrorHandler.monitorCannotBeDeletedError | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:135 |  |

### mcp_tool

| module | function | symbol | at |
| --- | --- | --- | --- |
| :app | listHttpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt::HttpMonitorTools.listHttpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt:29 |
| :app | getHttpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt::HttpMonitorTools.getHttpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt:62 |
| :app | createHttpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt::HttpMonitorTools.createHttpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt:71 |
| :app | getHttpMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt::HttpMonitorTools.getHttpMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt:90 |
| :app | toggleHttpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt::HttpMonitorTools.toggleHttpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt:106 |
| :app | deleteHttpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt::HttpMonitorTools.deleteHttpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/HttpMonitorTools.kt:125 |
| :app | listPushMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt::PushMonitorTools.listPushMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt:28 |
| :app | getPushMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt::PushMonitorTools.getPushMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt:59 |
| :app | createPushMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt::PushMonitorTools.createPushMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt:69 |
| :app | getPushMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt::PushMonitorTools.getPushMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt:86 |
| :app | togglePushMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt::PushMonitorTools.togglePushMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt:103 |
| :app | deletePushMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt::PushMonitorTools.deletePushMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/PushMonitorTools.kt:120 |
| :app | listIcmpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt::IcmpMonitorTools.listIcmpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt:28 |
| :app | getIcmpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt::IcmpMonitorTools.getIcmpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt:59 |
| :app | getIcmpMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt::IcmpMonitorTools.getIcmpMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt:69 |
| :app | createIcmpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt::IcmpMonitorTools.createIcmpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt:84 |
| :app | toggleIcmpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt::IcmpMonitorTools.toggleIcmpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt:101 |
| :app | deleteIcmpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt::IcmpMonitorTools.deleteIcmpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IcmpMonitorTools.kt:119 |
| :app | listTcpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt::TcpMonitorTools.listTcpMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt:29 |
| :app | getTcpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt::TcpMonitorTools.getTcpMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt:60 |
| :app | getTcpMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt::TcpMonitorTools.getTcpMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt:70 |
| :app | createTcpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt::TcpMonitorTools.createTcpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt:84 |
| :app | toggleTcpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt::TcpMonitorTools.toggleTcpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt:103 |
| :app | deleteTcpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt::TcpMonitorTools.deleteTcpMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/TcpMonitorTools.kt:121 |
| :app | listDnsMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt::DnsMonitorTools.listDnsMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt:28 |
| :app | getDnsMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt::DnsMonitorTools.getDnsMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt:59 |
| :app | getDnsMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt::DnsMonitorTools.getDnsMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt:69 |
| :app | createDnsMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt::DnsMonitorTools.createDnsMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt:83 |
| :app | toggleDnsMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt::DnsMonitorTools.toggleDnsMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt:101 |
| :app | deleteDnsMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt::DnsMonitorTools.deleteDnsMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DnsMonitorTools.kt:119 |
| :app | listDockerMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt::DockerMonitorTools.listDockerMonitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt:29 |
| :app | getDockerMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt::DockerMonitorTools.getDockerMonitorDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt:60 |
| :app | getDockerMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt::DockerMonitorTools.getDockerMonitorStats | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt:70 |
| :app | createDockerMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt::DockerMonitorTools.createDockerMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt:85 |
| :app | toggleDockerMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt::DockerMonitorTools.toggleDockerMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt:106 |
| :app | deleteDockerMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt::DockerMonitorTools.deleteDockerMonitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerMonitorTools.kt:124 |
| :app | listIncidents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt::IncidentTools.listIncidents | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt:32 |
| :app | getIncidentDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt::IncidentTools.getIncidentDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt:74 |
| :app | createIncidentNote | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt::IncidentTools.createIncidentNote | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt:87 |
| :app | deleteIncidentNote | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt::IncidentTools.deleteIncidentNote | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IncidentTools.kt:107 |
| :app | listMaintenanceWindows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt::MaintenanceWindowTools.listMaintenanceWindows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt:25 |
| :app | getMaintenanceWindowDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt::MaintenanceWindowTools.getMaintenanceWindowDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt:55 |
| :app | createMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt::MaintenanceWindowTools.createMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt:66 |
| :app | toggleMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt::MaintenanceWindowTools.toggleMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt:89 |
| :app | deleteMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt::MaintenanceWindowTools.deleteMaintenanceWindow | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/MaintenanceWindowTools.kt:106 |
| :app | listStatusPages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/StatusPageTools.kt::StatusPageTools.listStatusPages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/StatusPageTools.kt:20 |
| :app | getStatusPageDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/StatusPageTools.kt::StatusPageTools.getStatusPageDetails | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/StatusPageTools.kt:48 |
| :app | listIntegrations | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IntegrationTools.kt::IntegrationTools.listIntegrations | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/IntegrationTools.kt:14 |
| :app | listDockerHosts | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerHostTools.kt::DockerHostTools.listDockerHosts | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/DockerHostTools.kt:17 |
| :app | listProxies | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/ProxyTools.kt::ProxyTools.listProxies | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/ProxyTools.kt:12 |
| :app | getAppSettings | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/SettingsTools.kt::SettingsTools.getAppSettings | app/src/main/kotlin/com/kuvaszuptime/kuvasz/mcp/SettingsTools.kt:13 |

### test

| module | what | at | runner | files |
| --- | --- | --- | --- | --- |
| :app | startup and database specs at the root of the package | app/src/test/kotlin/com/kuvaszuptime/kuvasz | kotest | 3 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/config | kotest | 12 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/controllers | kotest | 50 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/database | kotest | 2 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/events | kotest | 1 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/factories | kotest | 4 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/handlers | kotest | 13 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/mcp | kotest | 17 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/metrics | kotest | 23 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/repositories | kotest | 20 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/security | kotest | 9 |
| :app |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/services | kotest | 94 |
| :app |  | app/src/uiTest/kotlin/com/kuvaszuptime/kuvasz/uitest | kotest with playwright | 56 |
| :model |  | model/src/test/kotlin/com/kuvaszuptime/kuvasz | kotest | 22 |
| :shared |  | shared/src/test/kotlin/com/kuvaszuptime/kuvasz/util | kotest | 6 |
| :ui |  | ui/src/test/kotlin/com/kuvaszuptime/kuvasz/ui | kotest | 8 |
| :ui |  | ui/src/jsTest/kuvasz.test.js | node:test |  |
| :ui |  | ui/src/jsTest/kuvasz.components.test.js | node:test |  |
| kbench |  | benchmark/tests | pytest | 10 |
| kuvasz |  | docker-examples/test/install.bats | bats |  |
| kuvasz-uptime |  | helm/kuvasz-uptime/tests | helm-unittest | 3 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | built_at | used_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| :app | GET | /api/v2/http-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:211 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.getMonitorDetails | ui/src/main/resources/js/kuvasz.js:225 | ui/src/main/resources/js/kuvasz.js:1438 |
| :app | PATCH | /api/v2/http-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:215 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:225 | ui/src/main/resources/js/kuvasz.js:366 |
| :app | DELETE | /api/v2/http-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.deleteMonitor | ui/src/main/resources/js/kuvasz.js:225 | ui/src/main/resources/js/kuvasz.js:442 |
| :app | POST | /api/v2/http-monitors | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.createMonitor | ui/src/main/resources/js/kuvasz.js:1668 |  |
| :app | PATCH | /api/v2/http-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/HttpMonitorController.kt::HttpMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:1668 |  |
| :app | GET | /api/v2/push-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:211 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.getMonitorDetails | ui/src/main/resources/js/kuvasz.js:226 | ui/src/main/resources/js/kuvasz.js:1438 |
| :app | PATCH | /api/v2/push-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:215 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:226 | ui/src/main/resources/js/kuvasz.js:366 |
| :app | DELETE | /api/v2/push-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.deleteMonitor | ui/src/main/resources/js/kuvasz.js:226 | ui/src/main/resources/js/kuvasz.js:442 |
| :app | POST | /api/v2/push-monitors | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.createMonitor | ui/src/main/resources/js/kuvasz.js:1831 |  |
| :app | PATCH | /api/v2/push-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorController.kt::PushMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:1831 |  |
| :app | GET | /api/v2/icmp-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:211 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.getMonitorDetails | ui/src/main/resources/js/kuvasz.js:227 | ui/src/main/resources/js/kuvasz.js:1438 |
| :app | PATCH | /api/v2/icmp-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:215 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:227 | ui/src/main/resources/js/kuvasz.js:366 |
| :app | DELETE | /api/v2/icmp-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.deleteMonitor | ui/src/main/resources/js/kuvasz.js:227 | ui/src/main/resources/js/kuvasz.js:442 |
| :app | POST | /api/v2/icmp-monitors | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.createMonitor | ui/src/main/resources/js/kuvasz.js:1898 |  |
| :app | PATCH | /api/v2/icmp-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/IcmpMonitorController.kt::IcmpMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:1898 |  |
| :app | GET | /api/v2/tcp-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:211 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.getMonitorDetails | ui/src/main/resources/js/kuvasz.js:228 | ui/src/main/resources/js/kuvasz.js:1438 |
| :app | PATCH | /api/v2/tcp-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:215 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:228 | ui/src/main/resources/js/kuvasz.js:366 |
| :app | DELETE | /api/v2/tcp-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.deleteMonitor | ui/src/main/resources/js/kuvasz.js:228 | ui/src/main/resources/js/kuvasz.js:442 |
| :app | POST | /api/v2/tcp-monitors | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.createMonitor | ui/src/main/resources/js/kuvasz.js:1969 |  |
| :app | PATCH | /api/v2/tcp-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/TcpMonitorController.kt::TcpMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:1969 |  |
| :app | GET | /api/v2/dns-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:211 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.getMonitorDetails | ui/src/main/resources/js/kuvasz.js:229 | ui/src/main/resources/js/kuvasz.js:1438 |
| :app | PATCH | /api/v2/dns-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:215 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:229 | ui/src/main/resources/js/kuvasz.js:366 |
| :app | DELETE | /api/v2/dns-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.deleteMonitor | ui/src/main/resources/js/kuvasz.js:229 | ui/src/main/resources/js/kuvasz.js:442 |
| :app | POST | /api/v2/dns-monitors | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.createMonitor | ui/src/main/resources/js/kuvasz.js:2036 |  |
| :app | PATCH | /api/v2/dns-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DnsMonitorController.kt::DnsMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:2036 |  |
| :app | GET | /api/v2/docker-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:211 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.getMonitorDetails | ui/src/main/resources/js/kuvasz.js:230 | ui/src/main/resources/js/kuvasz.js:1438 |
| :app | PATCH | /api/v2/docker-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:215 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:230 | ui/src/main/resources/js/kuvasz.js:366 |
| :app | DELETE | /api/v2/docker-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.deleteMonitor | ui/src/main/resources/js/kuvasz.js:230 | ui/src/main/resources/js/kuvasz.js:442 |
| :app | POST | /api/v2/docker-monitors | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.createMonitor | ui/src/main/resources/js/kuvasz.js:2181 |  |
| :app | PATCH | /api/v2/docker-monitors/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/DockerMonitorController.kt::DockerMonitorController.updateMonitor | ui/src/main/resources/js/kuvasz.js:2181 |  |
| :app | GET | /api/v2/status-pages/{statusPageId} | :ui | ui/src/main/resources/js/kuvasz.js:211 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.getStatusPage | ui/src/main/resources/js/kuvasz.js:231 | ui/src/main/resources/js/kuvasz.js:1438 |
| :app | PATCH | /api/v2/status-pages/{statusPageId} | :ui | ui/src/main/resources/js/kuvasz.js:215 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.updateStatusPage | ui/src/main/resources/js/kuvasz.js:231 | ui/src/main/resources/js/kuvasz.js:464 |
| :app | DELETE | /api/v2/status-pages/{statusPageId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.deleteStatusPage | ui/src/main/resources/js/kuvasz.js:231 | ui/src/main/resources/js/kuvasz.js:474 |
| :app | POST | /api/v2/status-pages | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.createStatuspage | ui/src/main/resources/js/kuvasz.js:2365 |  |
| :app | PATCH | /api/v2/status-pages/{statusPageId} | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.updateStatusPage | ui/src/main/resources/js/kuvasz.js:2365 |  |
| :app | GET | /api/v2/maintenance-windows/{maintenanceWindowId} | :ui | ui/src/main/resources/js/kuvasz.js:211 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.getMaintenanceWindow | ui/src/main/resources/js/kuvasz.js:232 | ui/src/main/resources/js/kuvasz.js:1438 |
| :app | PATCH | /api/v2/maintenance-windows/{maintenanceWindowId} | :ui | ui/src/main/resources/js/kuvasz.js:215 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.updateMaintenanceWindow | ui/src/main/resources/js/kuvasz.js:232 | ui/src/main/resources/js/kuvasz.js:2997 |
| :app | DELETE | /api/v2/maintenance-windows/{maintenanceWindowId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.deleteMaintenanceWindow | ui/src/main/resources/js/kuvasz.js:232 | ui/src/main/resources/js/kuvasz.js:3033 |
| :app | POST | /api/v2/maintenance-windows | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.createMaintenanceWindow | ui/src/main/resources/js/kuvasz.js:3183 |  |
| :app | PATCH | /api/v2/maintenance-windows/{maintenanceWindowId} | :ui | ui/src/main/resources/js/kuvasz.js:1489 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.updateMaintenanceWindow | ui/src/main/resources/js/kuvasz.js:3183 |  |
| :app | POST | /api/v2/incidents/{incidentType}/{eventId}/notes | :ui | ui/src/main/resources/js/kuvasz.js:3405 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt::IncidentController.createIncidentNote | ui/src/main/resources/js/kuvasz.js:3402 |  |
| :app | PATCH | /api/v2/incidents/notes/{incidentNoteId} | :ui | ui/src/main/resources/js/kuvasz.js:3405 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt::IncidentController.updateIncidentNote | ui/src/main/resources/js/kuvasz.js:3401 |  |
| :app | DELETE | /api/v2/incidents/notes/{incidentNoteId} | :ui | ui/src/main/resources/js/kuvasz.js:219 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/incident/IncidentController.kt::IncidentController.deleteIncidentNote | ui/src/main/resources/js/kuvasz.js:233 | ui/src/main/resources/js/kuvasz.js:3427 |
| :app | GET | /api/internal/monitor-charts/http/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1091 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getHttpMonitorChart | ui/src/main/resources/js/kuvasz.js:1167 |  |
| :app | GET | /api/internal/monitor-charts/icmp/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1091 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getIcmpMonitorChart | ui/src/main/resources/js/kuvasz.js:1224 |  |
| :app | GET | /api/internal/monitor-charts/tcp/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1091 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getTcpMonitorChart | ui/src/main/resources/js/kuvasz.js:1253 |  |
| :app | GET | /api/internal/monitor-charts/dns/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1091 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getDnsMonitorChart | ui/src/main/resources/js/kuvasz.js:1266 |  |
| :app | GET | /api/internal/monitor-charts/docker/{monitorId} | :ui | ui/src/main/resources/js/kuvasz.js:1091 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorChartController.kt::InternalMonitorChartController.getDockerMonitorChart | ui/src/main/resources/js/kuvasz.js:1338 |  |
| :app | POST | /api/v2/integrations/{integrationId}/test | :ui | ui/src/main/resources/js/kuvasz.js:2449 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/integration/IntegrationController.kt::IntegrationController.sendTestNotification |  |  |
| :app | GET | /api/internal/categories | :ui | ui/src/main/resources/js/kuvasz.js:2494 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalCategoryController.kt::InternalCategoryController.getCategories | ui/src/main/resources/js/kuvasz.js:2507 |  |
| :app | GET | /api/internal/monitors | :ui | ui/src/main/resources/js/kuvasz.js:2494 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalMonitorController.kt::InternalMonitorController.getMonitors | ui/src/main/resources/js/kuvasz.js:2510 |  |
| :app | GET | /api/internal/docker-hosts/{dockerHostName}/containers | :ui | ui/src/main/resources/js/kuvasz.js:2570 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalDockerContainerController.kt::InternalDockerContainerController.getContainers |  |  |
| :app | POST | /api/v2/monitors/import/yaml | :ui | ui/src/main/resources/js/kuvasz.js:2838 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorController.kt::MonitorController.importYamlMonitors | ui/src/main/resources/js/kuvasz.js:2865 |  |
| :app | POST | /api/v2/status-pages/import/yaml | :ui | ui/src/main/resources/js/kuvasz.js:2838 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.importYamlStatusPages | ui/src/main/resources/js/kuvasz.js:2871 |  |
| :app | POST | /api/v2/maintenance-windows/import/yaml | :ui | ui/src/main/resources/js/kuvasz.js:2838 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.importYamlMaintenanceWindows | ui/src/main/resources/js/kuvasz.js:2877 |  |
| :app | GET | /api/internal/validation/cron | :ui | ui/src/main/resources/js/kuvasz.js:2907 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalValidationController.kt::InternalValidationController.validateCron |  |  |
| :app | GET | /http-monitors | :ui | ui/src/main/resources/js/kuvasz.js:445 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitors | ui/src/main/resources/js/kuvasz.js:451 |  |
| :app | GET | /status-pages | :ui | ui/src/main/resources/js/kuvasz.js:477 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPages |  |  |
| :app | GET | /maintenance-windows | :ui | ui/src/main/resources/js/kuvasz.js:3036 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindows |  |  |
| :app | POST | /auth/login | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:84 |  |  |  |
| :app | GET | /oauth/login/oidc | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:49 |  | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:11 |  |
| :app | GET | /auth/logout | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:116 |  |  |  |
| :app | GET | /oauth/logout | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:116 |  |  |  |
| :app | GET | /auth/logout | :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcProviderMetadataFilter.kt:63 |  | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcProviderMetadataFilter.kt:20 |  |
| :app | GET | /login | :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcProviderMetadataFilter.kt:65 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.login |  |  |
| :app | GET | /login | :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:122 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.login |  |  |
| :app | GET | /login | :app | app/src/main/resources/application.yml:42 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.login |  |  |
| :app | GET | / | :app | app/src/main/resources/application.yml:41 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.dashboard |  |  |
| :app | GET | / | :app | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/GlobalErrorHandler.kt:128 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.dashboard |  |  |
| :app | GET | / | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:62 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.dashboard |  |  |
| :app | GET | / | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt:98 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.dashboard |  |  |
| :app | GET | /fragments/dashboard | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Dashboard.kt:34 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.dashboardOverview |  |  |
| :app | GET | /fragments/connectivity-badge | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:80 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.connectivityBadge | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:19 |  |
| :app | GET | /settings | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/MainHeader.kt:27 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.settings |  |  |
| :app | GET | /settings | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:101 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.settings |  |  |
| :app | GET | /integrations | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:83 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIController.kt::WebUIController.integrations |  |  |
| :app | GET | /http-monitors | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:44 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitors |  |  |
| :app | GET | /http-monitors | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:632 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitors |  |  |
| :app | GET | /push-monitors | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:49 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitors |  |  |
| :app | GET | /icmp-monitors | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:54 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitors |  |  |
| :app | GET | /tcp-monitors | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:59 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitors |  |  |
| :app | GET | /dns-monitors | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:64 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitors |  |  |
| :app | GET | /docker-monitors | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:69 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitors |  |  |
| :app | GET | /incidents | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:77 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidents |  |  |
| :app | GET | /incidents | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:545 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidents |  |  |
| :app | GET | /incidents | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:554 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidents |  |  |
| :app | GET | /status-pages | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:89 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPages |  |  |
| :app | GET | /status-pages | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/DetailsHeading.kt:34 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPages |  |  |
| :app | GET | /maintenance-windows | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/layout/Navigation.kt:95 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindows |  |  |
| :app | GET | /maintenance-windows | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowDetailsHeading.kt:55 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindows |  |  |
| :app | GET | /maintenance-windows | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:677 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindows |  |  |
| :app | GET | /maintenance-windows | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:686 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindows |  |  |
| :app | GET | /http-monitors/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitorTable | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:38 |  |
| :app | GET | /push-monitors/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitorList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:38 |  |
| :app | GET | /icmp-monitors/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitorList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:38 |  |
| :app | GET | /tcp-monitors/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitorList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:38 |  |
| :app | GET | /dns-monitors/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:38 |  |
| :app | GET | /docker-monitors/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitorList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/monitor/MonitorPages.kt:38 |  |
| :app | GET | /incidents/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidentList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt:133 |  |
| :app | GET | /status-pages/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPageList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/statuspage/StatusPages.kt:26 |  |
| :app | GET | /maintenance-windows/fragments/list | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindowList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/maintenance/MaintenanceWindows.kt:26 |  |
| :app | GET | /incidents/fragments/monitor/{incidentType}/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/components/PagedList.kt:53 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.monitorIncidentList | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsContentComponents.kt:68 |  |
| :app | GET | /http-monitors/fragments/details-heading/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsHeadingComponents.kt:32 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitorHeading |  |  |
| :app | GET | /push-monitors/fragments/details-heading/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsHeadingComponents.kt:32 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitorHeading |  |  |
| :app | GET | /icmp-monitors/fragments/details-heading/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsHeadingComponents.kt:32 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitorHeading |  |  |
| :app | GET | /tcp-monitors/fragments/details-heading/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsHeadingComponents.kt:32 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitorHeading |  |  |
| :app | GET | /dns-monitors/fragments/details-heading/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsHeadingComponents.kt:32 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorHeading |  |  |
| :app | GET | /docker-monitors/fragments/details-heading/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsHeadingComponents.kt:32 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitorHeading |  |  |
| :app | GET | /dns-monitors/fragments/snapshot/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/DetailsContentComponents.kt:33 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorSnapshot | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/dns/DetailsContent.kt:23 |  |
| :app | GET | /incidents/fragments/details/{incidentType}/{eventId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentDetailsHeading.kt:33 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidentDetailsFragment | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/incident/IncidentDetailsHeading.kt:20 |  |
| :app | GET | /maintenance-windows/fragments/details-heading/{maintenanceWindowId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowDetailsHeading.kt:25 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindowHeading |  |  |
| :app | GET | /http-monitors/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:31 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIHttpMonitorController.kt::WebUIHttpMonitorController.httpMonitorDetails | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorTypeUiConfig.kt:81 |  |
| :app | GET | /push-monitors/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:31 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIPushMonitorController.kt::WebUIPushMonitorController.pushMonitorDetails | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorTypeUiConfig.kt:81 |  |
| :app | GET | /icmp-monitors/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:31 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIcmpMonitorController.kt::WebUIIcmpMonitorController.icmpMonitorDetails | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorTypeUiConfig.kt:81 |  |
| :app | GET | /tcp-monitors/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:31 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUITcpMonitorController.kt::WebUITcpMonitorController.tcpMonitorDetails | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorTypeUiConfig.kt:81 |  |
| :app | GET | /dns-monitors/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:31 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDnsMonitorController.kt::WebUIDnsMonitorController.dnsMonitorDetails | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorTypeUiConfig.kt:81 |  |
| :app | GET | /docker-monitors/{monitorId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorListComponents.kt:31 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIDockerMonitorController.kt::WebUIDockerMonitorController.dockerMonitorDetails | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/MonitorTypeUiConfig.kt:81 |  |
| :app | GET | /incidents/{incidentType}/{eventId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt:305 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidentDetails | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt:301 |  |
| :app | GET | /incidents/{incidentType}/{eventId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:592 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIIncidentController.kt::WebUIIncidentController.incidentDetails | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Incidents.kt:301 |  |
| :app | GET | /status-pages/{statusPageId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt:237 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIStatusPageController.kt::WebUIStatusPageController.statusPageDetails |  |  |
| :app | GET | /maintenance-windows/{maintenanceWindowId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/maintenance/MaintenanceWindowList.kt:147 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindowDetails |  |  |
| :app | GET | /maintenance-windows/{maintenanceWindowId} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/dashboard/DashboardOverviewFragment.kt:722 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/WebUIMaintenanceWindowController.kt::WebUIMaintenanceWindowController.maintenanceWindowDetails |  |  |
| :app | GET | /status/{slug} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/StatusPageList.kt:319 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt::ExternalStatusPageController.getStatusPage |  |  |
| :app | GET | /status/{slug} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/DetailsHeading.kt:49 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt::ExternalStatusPageController.getStatusPage | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/statuspage/DetailsHeading.kt:48 |  |
| :app | GET | /status/{slug} | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/StatusPageLayout.kt:52 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt::ExternalStatusPageController.getStatusPage |  |  |
| :app | GET | /status | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/StatusPageLayout.kt:52 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/ui/ExternalStatusPageController.kt::ExternalStatusPageController.getDefaultStatusPage |  |  |
| :app | GET | /api/v2/monitors/export/yaml | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:704 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/MonitorController.kt::MonitorController.getYamlMonitorsExport |  |  |
| :app | GET | /api/v2/status-pages/export/yaml | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:716 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/statuspage/StatusPageController.kt::StatusPageController.getYamlStatusPagesExport |  |  |
| :app | GET | /api/v2/maintenance-windows/export/yaml | :ui | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Settings.kt:728 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/maintenance/MaintenanceWindowController.kt::MaintenanceWindowController.getYamlMaintenanceWindowsExport |  |  |
| :app | GET | /api/v2/health | :app | app/docker/training/train.sh:40 |  |  |  |
| :app | POST | /auth/login | :app | app/docker/training/train.sh:121 |  |  |  |
| :app | GET | /api/v2/health | kuvasz | docker-examples/docker-compose.yml:49 |  |  |  |
| :app | GET | /api/v2/health | kuvasz-uptime | helm/kuvasz-uptime/values.yaml:134 |  |  |  |
| :app | GET | /api/v2/health | kuvasz-uptime | helm/kuvasz-uptime/values.yaml:143 |  |  |  |
| :app | GET | /api/v2/health | kbench | benchmark/kbench/stack.py:139 |  |  |  |
| :app | POST | /api/v2/push-monitors/heartbeats/{clientSecret} | kbench | benchmark/kbench/pusher.py:58 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatController.kt::PushMonitorHeartbeatController.sendHeartbeatViaPost | benchmark/kbench/pusher.py:51 |  |
| :app | GET | /api/v2/prometheus | kbench | benchmark/kbench/collect.py:200 |  |  |  |
| :app | POST | /auth/login | kbench | benchmark/kbench/collect.py:206 |  |  |  |
| :app | POST | /auth/login | kbench | benchmark/kbench/uiload.py:289 |  |  |  |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
|  |  | Monitored targets | the HTTP request of a monitor (its own method, headers and body), with redirects followed by the checker, retried twice | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpUptimeChecker.kt:107 |  |
|  |  | Monitored targets | TLS handshake that reads the certificate | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/ssl/SSLChecker.kt:39 |  |
|  |  | Monitored targets | the ping command of the system, as a process | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/icmp/PingExecutor.kt:43 |  |
|  |  | Monitored targets | TCP connection | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/tcp/TcpConnectExecutor.kt:48 |  |
|  |  | Monitored targets | DNS query over UDP or TCP | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/dns/DnsResolveExecutor.kt:170 |  |
|  |  | Outbound proxy | HTTP CONNECT or SOCKS5 tunnel of the SSL and TCP checks | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/proxy/ProxyTunnel.kt:94 |  |
|  |  | Outbound proxy | HTTP client bound to the proxy of the monitor | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/http/HttpUptimeChecker.kt:137 |  |
|  |  | Connectivity targets | TCP connection to each target until one answers | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt:94 |  |
| GET | /containers/{id}/json | docker | inspection of a container | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:61 |  |
| GET | /containers/{id}/stats?stream=false | docker | CPU and memory of a container | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/docker/DockerUptimeChecker.kt:116 |  |
| GET | /containers/json?all=true | docker | containers of a host | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/internal/InternalDockerContainerController.kt:32 |  |
| GET | /_ping | docker | API version of a host | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/docker/client/DockerApiClient.kt:131 |  |
| GET | /repos/kuvasz-uptime/kuvasz/releases/latest | github | latest release | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:64 |  |
|  |  | SMTP | an e-mail | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SMTPMailer.kt:46 |  |
| POST | /v2/enqueue | pagerduty | trigger of an alert | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PagerdutyEventHandler.kt:120 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyAPIClient.kt:15 |
| POST | /v2/enqueue | pagerduty | resolution of an alert | app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/PagerdutyEventHandler.kt:110 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PagerdutyAPIClient.kt:18 |
| POST | /1/messages.json | pushover | a push message | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt:29 |  |
| POST | /1/receipts/cancel_by_tag/{tag}.json | pushover | cancellation of an emergency message | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/PushoverService.kt:39 |  |
| POST |  | slack | message to the incoming webhook of the configuration | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackWebhookService.kt:24 |  |
| POST | /api/{method} | slack | post, update, add or remove a reaction (SlackApiMethod) | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/SlackBotService.kt:78 |  |
| POST | /bot{token}/sendMessage | telegram | a message | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/TelegramAPIService.kt:25 |  |
| POST |  | discord | message to the webhook of the configuration | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/DiscordWebhookService.kt:24 |  |
| POST |  | Microsoft Teams | card to the webhook of the configuration | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/MsTeamsWebhookService.kt:30 |  |
| POST |  | Apprise | message to the Apprise address of the configuration | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/AppriseService.kt:32 |  |
|  |  | Webhook receiver | POST, PUT, PATCH or GET to the templated address of the configuration | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/integrations/GenericWebhookService.kt:79 |  |
| GET | /kuvasz-uptime/kuvasz/refs/heads/main/docker-examples/docker-compose.yml | github | compose file, from raw.githubusercontent.com | docker-examples/install.sh:829 |  |
| GET |  | npm | KaTeX tarball, at build time | docs/overrides/hooks/katex.py:44 |  |
| GET |  | cloudflare | web analytics beacon, in the browser | docs/overrides/main.html:5 |  |
|  |  | docker-hub | push of the multi-architecture image | .github/workflows/docker.yml:157 |  |
|  |  | GitHub Container Registry | push of the chart | .github/workflows/helm.yml:41 |  |
|  |  | codecov | upload of the coverage report | .github/workflows/main.yml:139 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| kuvasz/http_monitor | postgres table | model/src/main/resources/db/migration/V13__Explicit_monitor_tables.sql:1 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt::HttpMonitorRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt::HttpMonitorRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt::HttpMonitorRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt::HttpMonitorRepository.updateIntegrations, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt::HttpMonitorRepository.deleteById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt::HttpMonitorRepository.deleteAllExcept, localdev/seed-chart-data.sql:102 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt::HttpMonitorRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SharedMonitorRepository.kt::SharedMonitorRepository |  |
| kuvasz/push_monitor | postgres table | model/src/main/resources/db/migration/V15__Push_monitors.sql:1 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository.updateIntegrations, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository.updateLastHeartbeat, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository.deleteById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository.deleteAllExcept | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SharedMonitorRepository.kt::SharedMonitorRepository |  |
| kuvasz/icmp_monitor | postgres table | model/src/main/resources/db/migration/V20__ICMP_monitors.sql:1 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt::IcmpMonitorRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt::IcmpMonitorRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt::IcmpMonitorRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt::IcmpMonitorRepository.updateIntegrations, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt::IcmpMonitorRepository.deleteById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt::IcmpMonitorRepository.deleteAllExcept, localdev/seed-chart-data.sql:124 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt::IcmpMonitorRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SharedMonitorRepository.kt::SharedMonitorRepository |  |
| kuvasz/tcp_monitor | postgres table | model/src/main/resources/db/migration/V22__TCP_monitors.sql:1 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt::TcpMonitorRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt::TcpMonitorRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt::TcpMonitorRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt::TcpMonitorRepository.updateIntegrations, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt::TcpMonitorRepository.deleteById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt::TcpMonitorRepository.deleteAllExcept | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt::TcpMonitorRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SharedMonitorRepository.kt::SharedMonitorRepository |  |
| kuvasz/dns_monitor | postgres table | model/src/main/resources/db/migration/V23__DNS_monitors.sql:4 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt::DnsMonitorRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt::DnsMonitorRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt::DnsMonitorRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt::DnsMonitorRepository.updateIntegrations, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt::DnsMonitorRepository.deleteById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt::DnsMonitorRepository.deleteAllExcept | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt::DnsMonitorRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SharedMonitorRepository.kt::SharedMonitorRepository |  |
| kuvasz/docker_monitor | postgres table | model/src/main/resources/db/migration/V28__Docker_monitors.sql:1 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt::DockerMonitorRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt::DockerMonitorRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt::DockerMonitorRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt::DockerMonitorRepository.updateIntegrations, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt::DockerMonitorRepository.deleteById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt::DockerMonitorRepository.deleteAllExcept | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt::DockerMonitorRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SharedMonitorRepository.kt::SharedMonitorRepository |  |
| kuvasz/http_uptime_event | postgres table | model/src/main/resources/db/migration/V13__Explicit_monitor_tables.sql:2 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpUptimeEventRepository.kt::HttpUptimeEventRepository.insertFromMonitorEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpUptimeEventRepository.kt::HttpUptimeEventRepository.endEventById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpUptimeEventRepository.kt::HttpUptimeEventRepository.updateEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpUptimeEventRepository.kt::HttpUptimeEventRepository.deleteEventsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpUptimeEventRepository.kt::HttpUptimeEventRepository.getPreviousEventByMonitorId, localdev/seed-chart-data.sql:107 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpUptimeEventRepository.kt::HttpUptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/UptimeEventRepository.kt::UptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentRepository.kt::IncidentRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpMonitorRepository.kt::HttpMonitorRepository | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt::DatabaseEventHandler.handleUptimeMonitorEvent"]}` |
| kuvasz/push_uptime_event | postgres table | model/src/main/resources/db/migration/V15__Push_monitors.sql:29 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushUptimeEventRepository.kt::PushUptimeEventRepository.insertFromMonitorEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushUptimeEventRepository.kt::PushUptimeEventRepository.endEventById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushUptimeEventRepository.kt::PushUptimeEventRepository.updateEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushUptimeEventRepository.kt::PushUptimeEventRepository.deleteEventsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushUptimeEventRepository.kt::PushUptimeEventRepository.getPreviousEventByMonitorId | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushUptimeEventRepository.kt::PushUptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/UptimeEventRepository.kt::UptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentRepository.kt::IncidentRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt::PushMonitorRepository | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt::DatabaseEventHandler.handleUptimeMonitorEvent"]}` |
| kuvasz/icmp_uptime_event | postgres table | model/src/main/resources/db/migration/V20__ICMP_monitors.sql:36 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpUptimeEventRepository.kt::IcmpUptimeEventRepository.insertFromMonitorEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpUptimeEventRepository.kt::IcmpUptimeEventRepository.endEventById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpUptimeEventRepository.kt::IcmpUptimeEventRepository.updateEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpUptimeEventRepository.kt::IcmpUptimeEventRepository.deleteEventsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpUptimeEventRepository.kt::IcmpUptimeEventRepository.getPreviousEventByMonitorId, localdev/seed-chart-data.sql:129 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpUptimeEventRepository.kt::IcmpUptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/UptimeEventRepository.kt::UptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentRepository.kt::IncidentRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMonitorRepository.kt::IcmpMonitorRepository | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt::DatabaseEventHandler.handleUptimeMonitorEvent"]}` |
| kuvasz/tcp_uptime_event | postgres table | model/src/main/resources/db/migration/V22__TCP_monitors.sql:46 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpUptimeEventRepository.kt::TcpUptimeEventRepository.insertFromMonitorEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpUptimeEventRepository.kt::TcpUptimeEventRepository.endEventById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpUptimeEventRepository.kt::TcpUptimeEventRepository.updateEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpUptimeEventRepository.kt::TcpUptimeEventRepository.deleteEventsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpUptimeEventRepository.kt::TcpUptimeEventRepository.getPreviousEventByMonitorId | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpUptimeEventRepository.kt::TcpUptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/UptimeEventRepository.kt::UptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentRepository.kt::IncidentRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMonitorRepository.kt::TcpMonitorRepository | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt::DatabaseEventHandler.handleUptimeMonitorEvent"]}` |
| kuvasz/dns_uptime_event | postgres table | model/src/main/resources/db/migration/V23__DNS_monitors.sql:55 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsUptimeEventRepository.kt::DnsUptimeEventRepository.insertFromMonitorEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsUptimeEventRepository.kt::DnsUptimeEventRepository.endEventById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsUptimeEventRepository.kt::DnsUptimeEventRepository.updateEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsUptimeEventRepository.kt::DnsUptimeEventRepository.deleteEventsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsUptimeEventRepository.kt::DnsUptimeEventRepository.getPreviousEventByMonitorId | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsUptimeEventRepository.kt::DnsUptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/UptimeEventRepository.kt::UptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentRepository.kt::IncidentRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMonitorRepository.kt::DnsMonitorRepository | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt::DatabaseEventHandler.handleUptimeMonitorEvent"]}` |
| kuvasz/docker_uptime_event | postgres table | model/src/main/resources/db/migration/V28__Docker_monitors.sql:49 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerUptimeEventRepository.kt::DockerUptimeEventRepository.insertFromMonitorEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerUptimeEventRepository.kt::DockerUptimeEventRepository.endEventById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerUptimeEventRepository.kt::DockerUptimeEventRepository.updateEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerUptimeEventRepository.kt::DockerUptimeEventRepository.deleteEventsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerUptimeEventRepository.kt::DockerUptimeEventRepository.getPreviousEventByMonitorId | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerUptimeEventRepository.kt::DockerUptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/UptimeEventRepository.kt::UptimeEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentRepository.kt::IncidentRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMonitorRepository.kt::DockerMonitorRepository | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt::DatabaseEventHandler.handleUptimeMonitorEvent"]}` |
| kuvasz/ssl_event | postgres table | model/src/main/resources/db/migration/V5__Add_ssl_monitoring_related_objects.sql:3 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SSLEventRepository.kt::SSLEventRepository.insertFromMonitorEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SSLEventRepository.kt::SSLEventRepository.endEventById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SSLEventRepository.kt::SSLEventRepository.updateEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SSLEventRepository.kt::SSLEventRepository.deleteEventsBeforeDate | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/SSLEventRepository.kt::SSLEventRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentRepository.kt::IncidentRepository | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/DatabaseEventHandler.kt::DatabaseEventHandler.handleSSLMonitorEvent"]}` |
| kuvasz/http_latency_log | postgres table | model/src/main/resources/db/migration/V13__Explicit_monitor_tables.sql:3 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpLatencyLogRepository.kt::HttpLatencyLogRepository.insertLatencyForMonitor, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteLogsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteAllByMonitorId, localdev/seed-chart-data.sql:116 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/HttpLatencyLogRepository.kt::HttpLatencyLogRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.fetchLatencySeries |  |
| kuvasz/icmp_metrics_log | postgres table | model/src/main/resources/db/migration/V20__ICMP_monitors.sql:52 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMetricsLogRepository.kt::IcmpMetricsLogRepository.insertLog, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteLogsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteAllByMonitorId | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IcmpMetricsLogRepository.kt::IcmpMetricsLogRepository.fetchIcmpSeries |  |
| kuvasz/tcp_metrics_log | postgres table | model/src/main/resources/db/migration/V22__TCP_monitors.sql:62 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMetricsLogRepository.kt::TcpMetricsLogRepository.insertLog, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteLogsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteAllByMonitorId | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/TcpMetricsLogRepository.kt::TcpMetricsLogRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.fetchLatencySeries |  |
| kuvasz/dns_metrics_log | postgres table | model/src/main/resources/db/migration/V23__DNS_monitors.sql:71 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMetricsLogRepository.kt::DnsMetricsLogRepository.insertLog, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteLogsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteAllByMonitorId | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsMetricsLogRepository.kt::DnsMetricsLogRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.fetchLatencySeries |  |
| kuvasz/docker_metrics_log | postgres table | model/src/main/resources/db/migration/V28__Docker_monitors.sql:66 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMetricsLogRepository.kt::DockerMetricsLogRepository.insertLog, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteLogsBeforeDate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorMetricsLogRepository.kt::MonitorMetricsLogRepository.deleteAllByMonitorId | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMetricsLogRepository.kt::DockerMetricsLogRepository.fetchDockerSeries, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DockerMetricsLogRepository.kt::DockerMetricsLogRepository.fetchRestarts |  |
| kuvasz/pending_failure | postgres table | model/src/main/resources/db/migration/V18__Fix_failure_thresholds.sql:9 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PendingFailureRepository.kt::PendingFailureRepository.createOrIncrement, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PendingFailureRepository.kt::PendingFailureRepository.deleteByMonitorId, model/src/main/resources/db/migration/V29__Remove_pending_failures_of_every_monitor_type.sql:3 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PendingFailureRepository.kt::PendingFailureRepository.createOrIncrement | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/check/UptimeEventExt.kt::isDownNow"]}` |
| kuvasz/dns_resolution_snapshot | postgres table | model/src/main/resources/db/migration/V23__DNS_monitors.sql:84 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsResolutionSnapshotRepository.kt::DnsResolutionSnapshotRepository.upsert, model/src/main/resources/db/migration/V23__DNS_monitors.sql:98 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/DnsResolutionSnapshotRepository.kt::DnsResolutionSnapshotRepository.getSnapshot |  |
| kuvasz/incident_note | postgres table | model/src/main/resources/db/migration/V34__Incident_notes.sql:3 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentNoteRepository.kt::IncidentNoteRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentNoteRepository.kt::IncidentNoteRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentNoteRepository.kt::IncidentNoteRepository.deleteById, model/src/main/resources/db/migration/V34__Incident_notes.sql:25 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentNoteRepository.kt::IncidentNoteRepository.findById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentNoteRepository.kt::IncidentNoteRepository.fetchByEvent, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IncidentNoteRepository.kt::IncidentNoteRepository.fetchPublicByEvents | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/incident/IncidentActions.kt::IncidentActions"]}` |
| kuvasz/status_page | postgres table | model/src/main/resources/db/migration/V14__Status_pages.sql:1 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/StatusPageRepository.kt::StatusPageRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/StatusPageRepository.kt::StatusPageRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/StatusPageRepository.kt::StatusPageRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/StatusPageRepository.kt::StatusPageRepository.deleteById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/StatusPageRepository.kt::StatusPageRepository.deleteAllExcept, model/src/main/resources/db/migration/V14__Status_pages.sql:25, model/src/main/resources/db/migration/V14__Status_pages.sql:54 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/StatusPageRepository.kt::StatusPageRepository, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MonitorRepository.kt:117 | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt::StatusPageActions", "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageImporter.kt::StatusPageImporter"]}` |
| kuvasz/maintenance_window | postgres table | model/src/main/resources/db/migration/V21__Maintenance_windows.sql:1 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MaintenanceWindowRepository.kt::MaintenanceWindowRepository.returningInsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MaintenanceWindowRepository.kt::MaintenanceWindowRepository.returningUpdate, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MaintenanceWindowRepository.kt::MaintenanceWindowRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MaintenanceWindowRepository.kt::MaintenanceWindowRepository.updateIntegrations, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MaintenanceWindowRepository.kt::MaintenanceWindowRepository.deleteById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MaintenanceWindowRepository.kt::MaintenanceWindowRepository.deleteAllExcept, model/src/main/resources/db/migration/V21__Maintenance_windows.sql:34, model/src/main/resources/db/migration/V21__Maintenance_windows.sql:69 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/MaintenanceWindowRepository.kt::MaintenanceWindowRepository | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt::MaintenanceWindowActions", "app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowImporter.kt::MaintenanceWindowImporter"]}` |
| kuvasz/integration_thread | postgres table | model/src/main/resources/db/migration/V35__Integration_threads.sql:3 | entità | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IntegrationThreadRepository.kt::IntegrationThreadRepository.upsert, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IntegrationThreadRepository.kt::IntegrationThreadRepository.delete, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IntegrationThreadRepository.kt::IntegrationThreadRepository.deleteMaintenanceThreadsExcept, model/src/main/resources/db/migration/V35__Integration_threads.sql:18 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IntegrationThreadRepository.kt::IntegrationThreadRepository.find, app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/IntegrationThreadRepository.kt::IntegrationThreadRepository.findBySubject | `{"writes": ["app/src/main/kotlin/com/kuvaszuptime/kuvasz/handlers/SlackBotEventHandler.kt::SlackBotEventHandler"]}` |
| caffeine/status-pages | in-memory cache | app/src/main/resources/application.yml:119 | altro | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageDataActions.kt::StatusPageDataActions.getCachedStatusPageData, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageCacheInvalidator.kt::StatusPageCacheInvalidator.invalidateAllCaches, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt::StatusPageActions.updateStatusPage, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageActions.kt::StatusPageActions.deleteStatusPageById, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt::MaintenanceWindowActions | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageDataActions.kt::StatusPageDataActions.getCachedStatusPageData |  |
| caffeine/default-status-page | in-memory cache | app/src/main/resources/application.yml:116 | altro | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageDataActions.kt::StatusPageDataActions.getCachedDefaultStatusPageData, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageCacheInvalidator.kt::StatusPageCacheInvalidator.invalidateAllCaches, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowActions.kt::MaintenanceWindowActions | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/statuspage/StatusPageDataActions.kt::StatusPageDataActions.getCachedDefaultStatusPageData |  |
| caffeine/compiled-cron | in-memory cache | app/src/main/resources/application.yml:122 | altro | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowCalculator.kt:165 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/maintenance/MaintenanceWindowCalculator.kt:165 |  |
| memory/connectivity | in-memory state | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt:41 | altro | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt::ConnectivityChecker.transitionTo | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt::ConnectivityChecker.isCheckSuppressedFor, app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/connectivity/ConnectivityChecker.kt::ConnectivityChecker.getStatus |  |
| memory/latest version | in-memory state | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt:49 | altro | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt::VersionChecker.checkForUpdates | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/VersionChecker.kt::VersionChecker.getVersionInfo |  |
| cookies/session | signed JWT cookie of the framework | app/src/main/resources/application.yml:44 | altro | app/src/main/resources/application.yml:44 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebSecured.kt::WebSecuredInterceptor.intercept |  |
| localStorage/kuvasz-theme | browser local storage | ui/src/main/resources/js/kuvasz.js:6 | altro | ui/src/main/resources/js/kuvasz.js:6, ui/src/main/resources/js/kuvasz.js:13 | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/Layout.kt:117, ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/Layout.kt:137 |  |
| file/kuvasz.yml | configuration file of an installation, read at start | app/docker/Dockerfile:7 | filesystem | docker-examples/install.sh:485, benchmark/kbench/generate.py:341 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/YamlConfigPropertySourceLoader.kt::YamlConfigPropertySourceLoader.processInput |  |
| file/temporary export | temporary YAML file | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export/ExportHandler.kt:17 | filesystem | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export/ExportHandler.kt::ExportHandler.createYamlFileFrom | app/src/main/kotlin/com/kuvaszuptime/kuvasz/services/export/ExportHandler.kt:21 |  |
| file/benchmark generated | generated set of a benchmark step | benchmark/kbench/generate.py:341 | filesystem | benchmark/kbench/generate.py:341, benchmark/kbench/generate.py:343, benchmark/kbench/generate.py:345 | benchmark/kbench/run.py:219, benchmark/kbench/run.py:220 |  |
| file/benchmark results | results of a campaign | benchmark/kbench/run.py:234 | filesystem | benchmark/kbench/run.py:234, benchmark/kbench/run.py:401, benchmark/kbench/report.py:327 | benchmark/kbench/report.py:38, benchmark/kbench/report.py:41 |  |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
|  | docker-examples/docker-compose.yml:34, helm/kuvasz-uptime/templates/deployment.yaml:52, localdev/docker-compose.yml:19, benchmark/compose.yml:56 | DATABASE_HOST | app/src/main/resources/application.yml:138 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:54 | DATABASE_PORT | app/src/main/resources/application.yml:138 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:56 | DATABASE_NAME | app/src/main/resources/application.yml:138 |
|  | docker-examples/docker-compose.yml:35, helm/kuvasz-uptime/templates/deployment.yaml:58, localdev/docker-compose.yml:20, benchmark/compose.yml:57 | DATABASE_USER | app/src/main/resources/application.yml:139 |
|  | docker-examples/docker-compose.yml:36, helm/kuvasz-uptime/templates/deployment.yaml:60, localdev/docker-compose.yml:21, benchmark/compose.yml:58 | DATABASE_PASSWORD | app/src/main/resources/application.yml:140 |
|  | docker-examples/docker-compose.yml:37, helm/kuvasz-uptime/templates/deployment.yaml:68, benchmark/compose.yml:59 | ADMIN_USER | app/src/main/resources/application.yml:185 |
|  | docker-examples/docker-compose.yml:38, helm/kuvasz-uptime/templates/deployment.yaml:73, benchmark/compose.yml:60 | ADMIN_PASSWORD | app/src/main/resources/application.yml:186 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:79, benchmark/compose.yml:61 | ADMIN_API_KEY | app/src/main/resources/application.yml:187 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:86 | ADMIN_MCP_API_KEY | app/src/main/resources/application.yml:188 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:66 | ENABLE_AUTH | app/src/main/resources/application.yml:53 |
|  |  | AUTH_MAX_AGE | app/src/main/resources/application.yml:59 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:93 | ENABLE_OIDC | app/src/main/resources/application.yml:74 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:97 | OIDC_CLIENT_ID | app/src/main/resources/application.yml:75 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:99 | OIDC_CLIENT_SECRET | app/src/main/resources/application.yml:76 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:105 | OIDC_AUTH_SERVER | app/src/main/resources/application.yml:77 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:95 | OIDC_ISSUER | app/src/main/resources/application.yml:79 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:108 | ENABLE_OIDC_END_SESSION | app/src/main/resources/application.yml:81 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:111 | OIDC_ALLOWED_EMAILS | app/src/main/resources/application.yml:190 |
|  | helm/kuvasz-uptime/templates/deployment.yaml:114 | OIDC_REQUIRE_VERIFIED_EMAIL | app/src/main/resources/application.yml:191 |
|  |  | ENABLE_MCP_SERVER | app/src/main/resources/application.yml:29 |
|  |  | ENABLE_METRICS_EXPORT | app/src/main/resources/application.yml:4 |
|  |  | ENABLE_PROMETHEUS_EXPORT | app/src/main/resources/application.yml:7 |
|  |  | ENABLE_PROMETHEUS_DESCRIPTIONS | app/src/main/resources/application.yml:8 |
|  |  | ENABLE_OTLP_EXPORT | app/src/main/resources/application.yml:10 |
|  |  | OTLP_EXPORT_URL | app/src/main/resources/application.yml:11 |
|  |  | OTLP_EXPORT_HEADERS | app/src/main/resources/application.yml:12 |
|  |  | OTLP_EXPORT_STEP | app/src/main/resources/application.yml:13 |
|  |  | ENABLE_HTTP_UPTIME_STATUS_EXPORT | app/src/main/resources/application.yml:194 |
|  |  | ENABLE_HTTP_LATEST_LATENCY_EXPORT | app/src/main/resources/application.yml:195 |
|  |  | ENABLE_SSL_STATUS_EXPORT | app/src/main/resources/application.yml:196 |
|  |  | ENABLE_SSL_EXPIRY_EXPORT | app/src/main/resources/application.yml:197 |
|  |  | ENABLE_PUSH_UPTIME_STATUS_EXPORT | app/src/main/resources/application.yml:198 |
|  |  | ENABLE_ICMP_UPTIME_STATUS_EXPORT | app/src/main/resources/application.yml:199 |
|  |  | ENABLE_ICMP_LATEST_LATENCY_EXPORT | app/src/main/resources/application.yml:200 |
|  |  | ENABLE_ICMP_LATEST_PACKET_LOSS_EXPORT | app/src/main/resources/application.yml:201 |
|  |  | ENABLE_TCP_UPTIME_STATUS_EXPORT | app/src/main/resources/application.yml:202 |
|  |  | ENABLE_TCP_LATEST_LATENCY_EXPORT | app/src/main/resources/application.yml:203 |
|  |  | ENABLE_DNS_UPTIME_STATUS_EXPORT | app/src/main/resources/application.yml:204 |
|  |  | ENABLE_DNS_LATEST_LATENCY_EXPORT | app/src/main/resources/application.yml:205 |
|  |  | ENABLE_DOCKER_UPTIME_STATUS_EXPORT | app/src/main/resources/application.yml:206 |
|  |  | ENABLE_DOCKER_LATEST_MEMORY_USAGE_EXPORT | app/src/main/resources/application.yml:207 |
|  |  | ENABLE_DOCKER_LATEST_CPU_USAGE_EXPORT | app/src/main/resources/application.yml:208 |
|  |  | ENABLE_DOCKER_LATEST_LATENCY_EXPORT | app/src/main/resources/application.yml:209 |
|  |  | ENABLE_DOCKER_LATEST_RESTART_COUNT_EXPORT | app/src/main/resources/application.yml:210 |
|  |  | DEFAULT_STATUS_PAGE_CACHE_EXPIRES_AFTER | app/src/main/resources/application.yml:117 |
|  |  | STATUS_PAGE_CACHE_EXPIRES_AFTER | app/src/main/resources/application.yml:120 |
|  |  | STATUS_PAGE_CACHE_MAX_SIZE | app/src/main/resources/application.yml:121 |
|  |  | EVENT_DATA_RETENTION_DAYS | app/src/main/resources/application.yml:170 |
|  | localdev/docker-compose.yml:24, benchmark/compose.yml:66 | LATENCY_DATA_RETENTION_DAYS | app/src/main/resources/application.yml:171 |
|  | localdev/docker-compose.yml:22 | ENABLE_LOG_EVENT_HANDLER | app/src/main/resources/application.yml:172 |
|  |  | APP_LANGUAGE | app/src/main/resources/application.yml:173 |
|  | benchmark/compose.yml:62, app/docker/training/train.sh:34 | ENABLE_CHECK_UPDATES | app/src/main/resources/application.yml:174 |
|  |  | HTTP_CHECK_TIMEOUT_SECONDS | app/src/main/resources/application.yml:175 |
|  |  | HTTP_CHECK_MAX_REDIRECTS | app/src/main/resources/application.yml:176 |
|  |  | ENABLE_INCIDENT_NOTES | app/src/main/resources/application.yml:177 |
|  |  | ENABLE_CONNECTIVITY_CHECK | app/src/main/resources/application.yml:179 |
|  |  | CONNECTIVITY_CHECK_TARGETS | app/src/main/resources/application.yml:180 |
|  |  | CONNECTIVITY_CHECK_INTERVAL_SECONDS | app/src/main/resources/application.yml:181 |
|  |  | CONNECTIVITY_CHECK_TIMEOUT_SECONDS | app/src/main/resources/application.yml:182 |
|  |  | PUBLISH_DEFAULT_STATUS_PAGE | app/src/main/resources/application.yml:213 |
|  |  | DEFAULT_STATUS_PAGE_TITLE | app/src/main/resources/application.yml:214 |
|  |  | DEFAULT_STATUS_PAGE_LOGO_URL | app/src/main/resources/application.yml:215 |
|  |  | DEFAULT_STATUS_PAGE_FAVICON_URL | app/src/main/resources/application.yml:216 |
|  |  | DEFAULT_STATUS_PAGE_DISPLAY_CATEGORIES | app/src/main/resources/application.yml:217 |
|  |  | DEFAULT_STATUS_PAGE_THEME_BASE | app/src/main/resources/application.yml:218 |
|  | app/build.gradle.kts:165 | YAML_MAX_ALIASES | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/YamlConfigPropertySourceLoader.kt::resolveMaxAliases |
|  | app/docker/Dockerfile:7, app/docker/training/train.sh:34 | MICRONAUT_CONFIG_FILES | app/docker/Dockerfile:7 |
|  | app/docker/Dockerfile:6, benchmark/compose.yml:69 | JAVA_TOOL_OPTIONS | app/docker/Dockerfile:24 |
| YAML property | localdev/application-dev.yml:89 | http-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/HttpMonitorConfig.kt::HttpMonitorConfig |
| YAML property | localdev/application-dev.yml:157 | push-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/PushMonitorConfig.kt::PushMonitorConfig |
| YAML property |  | icmp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/IcmpMonitorConfig.kt::IcmpMonitorConfig |
| YAML property | app/docker/training/kuvasz.yml:10 | tcp-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/TcpMonitorConfig.kt::TcpMonitorConfig |
| YAML property | app/docker/training/kuvasz.yml:20 | dns-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/DnsMonitorConfig.kt::DnsMonitorConfig |
| YAML property |  | docker-monitors | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/DockerMonitorConfig.kt::DockerMonitorConfig |
| YAML property | docker-examples/install.sh:30 | docker-hosts | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/DockerHostConfig.kt::DockerHostConfig |
| YAML property |  | proxies | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/ProxyConfig.kt::ProxyConfig |
| YAML property | app/docker/training/kuvasz.yml:28 | maintenance-windows | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/MaintenanceWindowConfig.kt::MaintenanceWindowConfig |
| YAML property | localdev/application-dev.yml:224, app/docker/training/kuvasz.yml:34 | status-pages | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/StatusPageConfig.kt::StatusPageConfig |
| YAML property | app/src/main/resources/application.yml:212, localdev/application-dev.yml:220 | default-status-page | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/StatusPageConfig.kt::DefaultStatusPageConfig |
| YAML property | localdev/application-dev.yml:61 | smtp-config | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/SMTPMailerConfig.kt::SMTPMailerConfig |
| YAML property | localdev/application-dev.yml:195 | integrations | model/src/main/kotlin/com/kuvaszuptime/kuvasz/models/handlers/IntegrationConfig.kt::IntegrationConfig |
| Gradle property | gradle.properties:6 | localDbUrl, localDbUser, localDbPassword, localDbSchema, localDbDriver | model/build.gradle.kts:74 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | note | in_daodan | from_docs | configured_in | also_in | evidence | surface | port | before | shell | port_in | whole_system | ports | interactive | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | kuvasz |  |  | . | ./gradlew, check, -x, detekt, -x, detektMain, -x, detektTest | ci | dichiarato | .github/workflows/main.yml:111 | ./gradlew check -x detekt -x detektMain -x detektTest | Runs the unit and integration tests of the four subprojects and the coverage gate, without the static analysis. | kotest | integration | `{"tools": [{"name": "JDK 25", "at": ".github/workflows/main.yml:103"}, {"name": "Docker, for Testcontainers", "at": "CONTRIBUTING.md:15"}]}` | The specs run on the JUnit Platform with the Kotest runner. The browser tests (uiTest) and the Node tests (jsTest) are not part of check. Two Gradle test runs must not overlap: the specs share fixed MockServer ports (AGENTS.md). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | kuvasz |  |  | . | ./gradlew, check | project | dichiarato | CONTRIBUTING.md:29 | ./gradlew check | Runs every check of the four subprojects: tests, static analysis and coverage. | kotest | integration | `{"tools": [{"name": "JDK 25", "at": "CONTRIBUTING.md:7"}, {"name": "Docker, for Testcontainers", "at": "CONTRIBUTING.md:15"}]}` |  | not measured | yes | build.gradle.kts:23 | AGENTS.md:27 |  |  |  |  |  |  |  |  |  |  |
| tests | :app |  |  | . | ./gradlew, :app:test | convention | dichiarato | app/build.gradle.kts:162 | tasks.named<Test>("test") | Runs the tests of the application. | kotest | integration | `{"tools": [{"name": "Docker, for the Postgres and Keycloak containers", "at": "app/src/testFixtures/kotlin/com/kuvaszuptime/kuvasz/testutils/TestDbContainer.kt:5"}]}` | AGENTS.md:27 documents it with --tests for one class. | not measured |  |  |  | app/src/test/kotlin/com/kuvaszuptime/kuvasz/AppStartupTest.kt |  |  |  |  |  |  |  |  |  |
| tests | :model |  |  | . | ./gradlew, :model:test | convention | dichiarato | model/build.gradle.kts:70 | tasks.withType<Test>() | Runs the tests of the model library. | kotest | unit |  |  | not measured |  |  |  | model/src/test/kotlin/com/kuvaszuptime/kuvasz/ProjectConfig.kt |  |  |  |  |  |  |  |  |  |
| tests | :shared |  |  | . | ./gradlew, :shared:test | convention | dichiarato | shared/build.gradle.kts:21 | tasks.withType<Test>() | Runs the tests of the shared library. | kotest | unit |  |  | not measured |  |  |  | shared/src/test/kotlin/com/kuvaszuptime/kuvasz/util/DateTest.kt |  |  |  |  |  |  |  |  |  |
| tests | :ui |  |  | . | ./gradlew, :ui:test | convention | dichiarato | ui/build.gradle.kts:27 | tasks.withType<Test>() | Runs the tests of the page renderers. | kotest | unit |  |  | not measured |  |  |  | ui/src/test/kotlin/com/kuvaszuptime/kuvasz/ui/components/ListQueryTest.kt |  |  |  |  |  |  |  |  |  |
| tests | :ui |  |  | . | ./gradlew, :ui:jsTest | ci | dichiarato | .github/workflows/main.yml:200 | ./gradlew :ui:jsTest | Runs the Node tests of the browser script. | node:test | unit | `{"tools": [{"name": "JDK 25", "at": ".github/workflows/main.yml:189"}, {"name": "Node.js 24", "at": ".github/workflows/main.yml:198"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | :ui |  | ui/build.gradle.kts:44 | ui/src/jsTest | node, --test, --test-reporter=spec, --test-reporter-destination=stdout, --test-reporter=junit, --test-reporter-destination=${report.get().asFile.absolutePath} | project | dichiarato | ui/build.gradle.kts:52 | "node", | The command the jsTest task starts. | node:test | unit | `{"tools": [{"name": "Node.js on the PATH", "at": "ui/build.gradle.kts:46"}]}` | The last word is a Kotlin expression: the path of the JUnit report. AGENTS.md:10 documents the bare node --test. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | :app | Web UI |  | . | ./gradlew, :app:uiTest | ci | dichiarato | .github/workflows/main.yml:203 | ./gradlew :app:uiTest | Starts the real application in-process and drives its pages in a headless Chromium. | playwright | ui | `{"tools": [{"name": "JDK 25", "at": ".github/workflows/main.yml:189"}, {"name": "Docker, for the Postgres and Keycloak containers", "at": "app/build.gradle.kts:211"}], "commands": [{"name": "./gradlew :app:installPlaywrightChromium", "at": "app/build.gradle.kts:204"}], "env": [{"name": "PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD", "at": "app/build.gradle.kts:205"}]}` | Kotest specs that use the Playwright library; the embedded server listens on a random port. The Chromium installation is a Gradle dependency of the task. | not measured |  |  |  |  | web |  |  |  |  |  |  |  |  |
| tests | :app | Web UI |  | . | ./gradlew, :app:uiTest | project | dichiarato | app/build.gradle.kts:171 | ./gradlew :app:uiTest | Runs the browser tests, as the build file says; AGENTS.md writes it as app:uiTest. | playwright | ui | `{"tools": [{"name": "Docker, for the Postgres and Keycloak containers", "at": "CONTRIBUTING.md:15"}]}` |  | not measured |  |  |  |  | web |  |  |  |  |  |  |  |  |
| tests | kuvasz |  |  | . | bats, docker-examples/test/install.bats | ci | dichiarato | .github/workflows/install-script.yml:24 | bats docker-examples/test/install.bats | Tests the install script with a stub of the Docker daemon. | bats | integration | `{"tools": [{"name": "bats", "at": ".github/workflows/install-script.yml:20"}, {"name": "Docker CLI with Compose", "at": ".github/workflows/install-script.yml:32"}]}` |  | not measured |  |  | .github/workflows/install-script.yml:47 |  |  |  | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "bats"], "declared_in": ".github/workflows/install-script.yml:20"}, {"root": ".", "argv": ["shellcheck", "docker-examples/install.sh"], "declared_in": ".github/workflows/install-script.yml:22"}]` |  |  |  |  |  |  |
| tests | :app |  |  | . | app/docker/check-image.sh, kuvasz:candidate | ci | dichiarato | .github/workflows/main.yml:174 | app/docker/check-image.sh kuvasz:candidate | Checks that a built image can use its AOT cache and holds no training tool. | shell script | integration | `{"tools": [{"name": "Docker with buildx", "at": ".github/workflows/main.yml:163"}], "files": [{"name": "the image kuvasz:candidate", "at": ".github/workflows/main.yml:172"}]}` | Between the two steps the image is built by docker/build-push-action, a uses step with no command words. | not measured |  |  | .github/workflows/docker.yml:102 |  |  |  | `[{"root": ".", "argv": ["./gradlew", ":app:dockerLayers"], "declared_in": ".github/workflows/main.yml:162"}]` |  |  |  |  |  |  |
| tests | kbench |  |  | benchmark | uv, run, pytest | project | dichiarato | benchmark/README.md:230 | uv run pytest | Runs the tests of the benchmark harness. | pytest | unit | `{"tools": [{"name": "uv", "at": "benchmark/README.md:14"}]}` | No CI workflow runs it: main.yml ignores changes under benchmark. | not measured | yes | benchmark/pyproject.toml:19 |  |  |  |  |  |  |  |  |  |  |  |
| tests | kbench |  |  | benchmark | pytest | project | dichiarato | benchmark/pyproject.toml:19 | [tool.pytest.ini_options] | The runner's own command, configured in the manifest. | pytest | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | kbench |  |  | benchmark | caffeinate, -i, uv, run, python, -m, kbench.smoke | project | dichiarato | benchmark/README.md:114 | uv run python -m kbench.smoke | Starts the benchmark stack with a small set and verifies what every monitor reports, in about 8 minutes. | python | integration | `{"tools": [{"name": "uv", "at": "benchmark/README.md:14"}, {"name": "Docker with Compose", "at": "benchmark/README.md:12"}, {"name": "openssl", "at": "benchmark/README.md:15"}]}` | caffeinate exists only on macOS; elsewhere the words after -i are the command. | not measured | yes | benchmark/kbench/smoke.py:63 |  |  |  |  |  |  |  |  |  |  |  |
| tests | kuvasz-uptime |  |  | . | helm, unittest, $CHART_DIR | ci | dichiarato | .github/workflows/helm-ci.yml:28 | helm unittest $CHART_DIR | Runs the unit tests of the chart. | helm-unittest | unit | `{"tools": [{"name": "Helm", "at": ".github/workflows/helm-ci.yml:21"}], "env": [{"name": "CHART_DIR", "at": ".github/workflows/helm-ci.yml:12"}]}` |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["helm", "lint", "$CHART_DIR"], "declared_in": ".github/workflows/helm-ci.yml:24"}, {"root": ".", "argv": ["helm", "plugin", "install", "https://github.com/helm-unittest/helm-unittest", "--version", "v1.2.1", "--verify=false"], "declared_in": ".github/workflows/helm-ci.yml:27"}]` | yes |  |  |  |  |  |
| tests | kuvasz-uptime |  |  | . | helm, template, test-release, $CHART_DIR, $args, \|, kubeconform, -strict, -summary, -verbose, -schema-location, default, -schema-location, https://raw.githubusercontent.com/datreeio/CRDs-catalog/main/{{.Group}}/{{.ResourceKind}}_{{.ResourceAPIVersion}}.json | ci | dichiarato | .github/workflows/helm-ci.yml:44 | helm template test-release $CHART_DIR $args | Renders the chart with each values file and validates the manifests. | kubeconform | integration | `{"tools": [{"name": "Helm", "at": ".github/workflows/helm-ci.yml:21"}, {"name": "kubeconform 0.8.0", "at": ".github/workflows/helm-ci.yml:32"}], "env": [{"name": "CHART_DIR", "at": ".github/workflows/helm-ci.yml:12"}]}` | The body of a loop over the test-values files. | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| tests | kuvasz-uptime |  |  | helm/kuvasz-uptime | helm, unittest, . | project | dichiarato | helm/kuvasz-uptime/TESTING.md:102 | helm unittest . | Runs the unit tests of the chart from its folder. | helm-unittest | unit | `{"tools": [{"name": "helm-unittest plugin", "at": "helm/kuvasz-uptime/TESTING.md:101"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | :app | Web UI |  | . | ./gradlew, app:run | project | dichiarato | AGENTS.md:31 | ./gradlew app:run | Starts the application on the host, with the development settings. |  |  | `{"services": [{"name": "postgresql on localhost:5432", "at": "app/src/main/resources/application.yml:138"}], "files": [{"name": "localdev/application-dev.yml", "at": "app/build.gradle.kts:261"}], "tools": [{"name": "JDK 25", "at": "CONTRIBUTING.md:7"}]}` | The run task passes localdev/application-dev.yml and, where it exists, localdev/application-local.yml, so no variable is needed; it also sets the Micronaut environment macos, which changes the ping command. Every screen of the Web UI is served by this start. | not measured | yes | app/build.gradle.kts:141 |  |  | web | 8080 |  |  | AGENTS.md:31 |  |  |  |  |
| starts | :app | Web UI |  | app | java, -XX:+UseCompactObjectHeaders, -XX:AOTCache=/home/app/kuvasz.aot, @/home/app/jvm-args, com.kuvaszuptime.kuvasz.Application | project | dichiarato | app/docker/Dockerfile:34 | -XX:AOTCache=/home/app/kuvasz.aot | The entry point of the released image. |  |  | `{"services": [{"name": "postgresql", "at": "docker-examples/docker-compose.yml:4"}], "env": [{"name": "DATABASE_HOST", "at": "docker-examples/docker-compose.yml:34"}, {"name": "DATABASE_USER", "at": "app/src/main/resources/application.yml:139"}, {"name": "DATABASE_PASSWORD", "at": "app/src/main/resources/application.yml:140"}, {"name": "ADMIN_USER", "at": "app/src/main/resources/application.yml:185"}, {"name": "ADMIN_PASSWORD", "at": "app/src/main/resources/application.yml:186"}], "files": [{"name": "/config/kuvasz.yml", "at": "app/docker/Dockerfile:7"}]}` | The argument files and the AOT cache exist only in the image, in /home/app. | not measured |  |  |  |  | web | 8080 |  |  | app/docker/Dockerfile:20 |  |  |  |  |
| starts | :app | Web UI |  | app | java, -XX:+UseCompactObjectHeaders, @/home/app/jvm-args, com.kuvaszuptime.kuvasz.Application | project | dichiarato | app/docker/Dockerfile:24 | "@/home/app/jvm-args", "com.kuvaszuptime.kuvasz.Application" | The entry point of the base image, without the AOT cache. |  |  | `{"services": [{"name": "postgresql", "at": "docker-examples/docker-compose.yml:4"}], "env": [{"name": "DATABASE_HOST", "at": "docker-examples/docker-compose.yml:34"}, {"name": "DATABASE_USER", "at": "app/src/main/resources/application.yml:139"}, {"name": "DATABASE_PASSWORD", "at": "app/src/main/resources/application.yml:140"}, {"name": "ADMIN_USER", "at": "app/src/main/resources/application.yml:185"}, {"name": "ADMIN_PASSWORD", "at": "app/src/main/resources/application.yml:186"}]}` |  | not measured |  |  |  |  | web | 8080 |  |  | app/docker/Dockerfile:20 |  |  |  |  |
| starts |  |  |  | docker-examples | docker, compose, up, -d | project | dichiarato | docs/docs/setup/installation.md:67 | docker compose up -d | Starts the published image with its database. |  |  | `{"tools": [{"name": "Docker with Compose", "at": "docker-examples/install.sh:497"}], "files": [{"name": "kuvasz.yml beside the compose file", "at": "docker-examples/docker-compose.yml:41"}], "env": [{"name": "DATABASE_PASSWORD", "at": "docker-examples/docker-compose.yml:36"}, {"name": "POSTGRES_PASSWORD", "at": "docker-examples/docker-compose.yml:9"}, {"name": "ADMIN_PASSWORD", "at": "docker-examples/docker-compose.yml:38"}]}` | The documentation runs it in the folder where the person downloaded the compose file; the example values of the credentials are written in that file. It runs the published image, not the code of the checkout. | not measured | yes | docker-examples/docker-compose.yml:17 | docs/docs/setup/installation.md:80, docs/docs/setup/installation.md:124 |  |  | 8080 |  |  | docker-examples/docker-compose.yml:31 | yes | `[{"service": "kuvasz", "port": 8080, "port_in": "docker-examples/docker-compose.yml:31"}]` |  |  |
| starts |  |  |  | . | bash, install.sh | project | dichiarato | docs/docs/setup/installation.md:42 | bash install.sh | Asks for the settings, writes the compose files and starts the stack. |  |  | `{"tools": [{"name": "curl", "at": "docker-examples/install.sh:495"}, {"name": "Docker with Compose", "at": "docker-examples/install.sh:497"}]}` | The host port is an answer, 8080 by default in the example compose file. | not measured | yes | docker-examples/install.sh:875 |  |  |  | 8080 |  |  | docker-examples/install.sh:308 | yes |  | yes |  |
| starts |  |  | docker-examples/install.sh | docker-examples | docker, compose, up, -d | project | dichiarato | docker-examples/install.sh:836 | docker compose up -d | The start the install script does in the chosen folder. |  |  |  |  | not measured |  |  |  |  |  | 8080 |  |  | docker-examples/docker-compose.yml:31 | yes |  |  |  |
| starts | docs | Documentation site |  | docs | mkdocs, serve | project | dichiarato | CONTRIBUTING.md:53 | mkdocs serve | Serves the documentation while it is written. |  |  | `{"tools": [{"name": "Python 3.14", "at": "docs/.python-version"}, {"name": "Cairo", "at": "CONTRIBUTING.md:38"}, {"name": "pngquant", "at": "CONTRIBUTING.md:39"}]}` |  | not measured | yes | docs/mkdocs.yml:1 |  |  | web |  | `[{"root": "docs", "argv": ["python3", "-m", "venv", ".venv"], "declared_in": "CONTRIBUTING.md:49"}, {"root": "docs", "argv": ["source", ".venv/bin/activate"], "declared_in": "CONTRIBUTING.md:50"}, {"root": "docs", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "CONTRIBUTING.md:51"}]` |  |  |  |  |  |  |
| starts | kbench |  |  | benchmark | uv, run, python, -m, kbench.run, campaign | project | dichiarato | benchmark/README.md:132 | uv run python -m kbench.run campaign | Runs the whole benchmark campaign, in more than 3 hours. |  |  | `{"tools": [{"name": "uv", "at": "benchmark/README.md:14"}, {"name": "Docker with Compose, 8 CPUs and 12 GB", "at": "benchmark/README.md:12"}, {"name": "openssl", "at": "benchmark/README.md:15"}]}` | The harness sets the variables of benchmark/compose.yml from the resource profile and starts the stack with docker compose itself (benchmark/kbench/stack.py:79). README lines 144 to 148 write single blocks: ramp, knee, storm, uiload. | not measured | yes | benchmark/kbench/run.py:478 |  |  |  | 18080 |  |  | benchmark/compose.yml:74 |  | `[{"service": "kuvasz", "port": 18080, "port_in": "benchmark/compose.yml:74"}, {"service": "postgres", "port": 55432, "port_in": "benchmark/compose.yml:38"}]` |  |  |
| starts | kbench |  |  | benchmark | uv, run, python, -m, kbench.run, ramp, --profile, M, --ladder, 1,5,15 | project | dichiarato | benchmark/README.md:144 | kbench.run ramp --profile M --ladder 1,5,15 | Runs one ramp block. |  |  |  |  | not measured | yes | benchmark/kbench/run.py:480 |  |  |  | 18080 |  |  | benchmark/compose.yml:74 |  |  |  |  |
| starts | kuvasz-uptime |  |  | . | helm, install, my-kuvasz, oci://ghcr.io/kuvasz-uptime/kuvasz-uptime, --version, <VERSION> | project | dichiarato | docs/docs/setup/helm-deployment.md:19 | helm install my-kuvasz oci://ghcr.io/kuvasz-uptime/kuvasz-uptime | Installs the published chart in a Kubernetes cluster. |  |  | `{"tools": [{"name": "Helm 3.8 or later", "at": "helm/kuvasz-uptime/TESTING.md:7"}]}` |  | not measured | yes | helm/kuvasz-uptime/Chart.yaml:2 |  |  |  | 8080 |  |  | helm/kuvasz-uptime/templates/deployment.yaml:47 |  |  |  |  |
| builds | kuvasz |  |  | . | ./gradlew, classes, testClasses, :app:uiTestClasses | ci | dichiarato | .github/workflows/main.yml:32 | ./gradlew classes testClasses :app:uiTestClasses | Compiles the main, test and UI test sources of the four subprojects. |  |  | `{"tools": [{"name": "JDK 25", "at": ".github/workflows/main.yml:29"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :app |  |  | . | ./gradlew, :app:dockerLayers | ci | dichiarato | .github/workflows/main.yml:162 | ./gradlew :app:dockerLayers | Prepares the files of the Docker image in app/build/docker/layers. |  |  | `{"tools": [{"name": "JDK 25", "at": ".github/workflows/main.yml:154"}]}` |  | not measured |  |  | .github/workflows/docker.yml:41 |  |  |  |  |  |  |  |  |  |  |
| builds | :app |  | docker-build.sh | . | ./gradlew, :app:dockerLayers | project | dichiarato | docker-build.sh:19 | ./gradlew :app:dockerLayers | The same task, from the local image build. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | kuvasz |  |  | . | ./docker-build.sh | project | dichiarato | docker-build.sh:4 | ./docker-build.sh [--no-aot] | Builds and checks the Docker image on this machine. |  |  | `{"tools": [{"name": "JDK 25", "at": "CONTRIBUTING.md:7"}, {"name": "Docker with buildx", "at": "docker-build.sh:21"}]}` | With --no-aot it skips the training of the AOT cache. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | kuvasz |  | docker-build.sh | . | ${build[@]}, -t, $IMAGE:$version, -t, $IMAGE:latest, app | project | dichiarato | docker-build.sh:27 | "${build[@]}" -t "$IMAGE:$version" -t "$IMAGE:latest" app | The image build of the script; the array holds docker buildx build with the Dockerfile and the build arguments (line 21). |  |  |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| builds | :app |  |  | app | /training/train.sh | project | dichiarato | app/docker/Dockerfile:30 | RUN /training/train.sh | Trains the AOT cache during the image build. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | :ui |  |  | . | ./gradlew, :ui:jsMinify | project | dichiarato | app/build.gradle.kts:345 | dependsOn(":ui:jsMinify") | Minifies the browser script into ui/src/main/resources/public/dist/js. |  |  |  | The task is a dependency of processResources of :app and :ui; a person seldom runs it alone. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | docs |  |  | docs | mkdocs, build, --strict | ci | dichiarato | .github/workflows/docs-build.yml:35 | mkdocs build --strict | Builds the documentation site. |  |  | `{"tools": [{"name": "Python 3.14", "at": ".github/workflows/docs-build.yml:20"}]}` | A hook of the build downloads KaTeX from the npm registry. | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "pngquant"], "declared_in": ".github/workflows/docs-build.yml:32"}, {"root": "docs", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/docs-build.yml:33"}]` |  |  |  |  |  |  |
| builds | kuvasz-uptime |  |  | . | helm, package, helm/kuvasz-uptime | ci | dichiarato | .github/workflows/helm.yml:37 | helm package helm/kuvasz-uptime | Packages the chart. |  |  | `{"tools": [{"name": "Helm v4.0.0", "at": ".github/workflows/helm.yml:7"}]}` |  | not measured |  |  | .github/workflows/helm-manual.yml:33 |  |  |  |  |  |  |  |  |  |  |
| prepares | :model |  |  | . | ./gradlew, migrateAndGenerate | project | dichiarato | model/build.gradle.kts:241 | tasks.register("migrateAndGenerate") | Migrates the local database and generates the jOOQ classes again. |  |  | `{"services": [{"name": "postgresql on localhost:5432", "at": "gradle.properties:6"}]}` | Only after a change of the schema: the generated classes are committed, and the application migrates its own database at start. | not measured |  |  | AGENTS.md:29 |  |  |  |  |  |  |  |  |  |  |
| prepares | :model |  | model/build.gradle.kts:241 | . | ./gradlew, flywayMigrate | project | dichiarato | model/build.gradle.kts:244 | dependsOn("flywayMigrate") | Applies the migrations to the local database. |  |  | `{"services": [{"name": "postgresql on localhost:5432", "at": "gradle.properties:6"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | :model |  | model/build.gradle.kts:241 | . | ./gradlew, generateJooq | project | dichiarato | model/build.gradle.kts:245 | dependsOn("generateJooq") | Generates the jOOQ classes into model/src/jooq. |  |  | `{"services": [{"name": "postgresql on localhost:5432", "at": "gradle.properties:6"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | :app |  |  | . | ./gradlew, :app:kaptKotlin, --rerun | ci | dichiarato | .github/workflows/main.yml:67 | ./gradlew :app:kaptKotlin --rerun | Generates the OpenAPI document into docs/docs/api-docs. |  |  | `{"tools": [{"name": "JDK 25", "at": ".github/workflows/main.yml:54"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | docs |
| prepares | :app |  |  | . | ./gradlew, :app:updateApiDoc | project | dichiarato | app/build.gradle.kts:301 | tasks.register("updateApiDoc") | Generates the OpenAPI document, through kaptKotlin. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | docs |
| prepares | :app |  |  | . | ./gradlew, :app:installPlaywrightChromium | project | dichiarato | app/build.gradle.kts:244 | tasks.register<JavaExec>("installPlaywrightChromium") | Installs the headless Chromium of the browser tests. |  |  | `{"env": [{"name": "CI", "at": "app/build.gradle.kts:251"}]}` | uiTest depends on it. On Linux with CI set it also installs the system libraries with apt-get. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | :app |  |  | . | docker, exec, -i, postgres16, psql, -U, postgres, -v, ON_ERROR_STOP=1, <, localdev/seed-chart-data.sql | project | dichiarato | localdev/seed-chart-data.sql:5 | docker exec -i postgres16 psql -U postgres | Seeds monitors with a long history, for the charts. |  |  | `{"services": [{"name": "the postgres-16 container of localdev, migrated by the application", "at": "localdev/seed-chart-data.sql:4"}]}` | Written as a comment of the seed. | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | :app |  |  | . | docker, exec, -i, postgres16, psql, -U, postgres, -v, ON_ERROR_STOP=1, <, localdev/seed-dashboard-data.sql | project | dichiarato | localdev/seed-dashboard-data.sql:8 | docker exec -i postgres16 psql -U postgres | Seeds the data of the dashboard. |  |  | `{"services": [{"name": "the postgres-16 container of localdev, migrated by the application", "at": "localdev/docker-compose.yml:2"}]}` | Written as a comment of the seed; line 15 writes a variant with healthy and wipe. | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | :app |  |  | app | apk, add, --no-cache, postgresql, curl | project | dichiarato | app/docker/Dockerfile:12 | RUN apk add --no-cache postgresql curl | Installs the tools of the AOT training in a stage of the image build. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | docs |  |  | docs | pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/docs-build.yml:33 | pip install -r requirements.txt | Installs MkDocs and its plugins. |  |  | `{"tools": [{"name": "Python 3.14", "at": ".github/workflows/docs-build.yml:20"}]}` |  | not measured |  |  | .github/workflows/docs-deploy.yml:32 |  |  |  |  |  |  |  |  |  |  |
| prepares | docs |  |  | . | sudo, apt-get, update, &&, sudo, apt-get, install, -y, pngquant | ci | dichiarato | .github/workflows/docs-build.yml:32 | apt-get install -y pngquant | Installs the image optimizer the documentation build uses. |  |  |  |  | not measured |  |  | .github/workflows/docs-deploy.yml:31 |  |  |  |  | yes |  |  |  |  |  |
| prepares | docs |  |  | . | brew, install, cairo, pngquant | project | dichiarato | CONTRIBUTING.md:44 | brew install cairo pngquant | Installs the system libraries of the documentation build on macOS. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | docs |  |  | docs | pip, install, -r, requirements.txt | project | dichiarato | CONTRIBUTING.md:51 | pip install -r requirements.txt | Installs MkDocs and its plugins in a virtual environment. |  |  |  |  | not measured | yes | docs/requirements.txt |  |  |  |  |  |  |  |  |  |  |  |
| prepares | kuvasz |  |  | . | sudo, apt-get, update, &&, sudo, apt-get, install, -y, bats | ci | dichiarato | .github/workflows/install-script.yml:20 | apt-get install -y bats | Installs the runner of the install script tests. |  |  |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | kuvasz |  |  | . | brew, install, bats-core, docker, docker-compose | ci | dichiarato | .github/workflows/install-script.yml:34 | brew install bats-core docker docker-compose | Installs the runner and the Docker CLI on macOS. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | kuvasz-uptime |  |  | . | helm, plugin, install, https://github.com/helm-unittest/helm-unittest, --version, v1.2.1, --verify=false | ci | dichiarato | .github/workflows/helm-ci.yml:27 | helm plugin install https://github.com/helm-unittest/helm-unittest | Installs the runner of the chart tests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | kbench |  |  | benchmark | uv, run, python, -m, kbench.generate, --mix, balanced, --scale, 5 | project | dichiarato | benchmark/README.md:85 | uv run python -m kbench.generate --mix balanced --scale 5 | Writes the configuration of a benchmark step. |  |  |  | The runner does it on its own; the command only looks at a set. | not measured | yes | benchmark/kbench/generate.py:373 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | kbench |  | benchmark/kbench/run.py | benchmark | bash, str(ROOT / "stack" / "pki.sh") | project | dichiarato | benchmark/kbench/run.py:224 | "pki.sh") | Creates the certificates of the benchmark targets. |  |  | `{"tools": [{"name": "openssl", "at": "benchmark/stack/pki.sh:16"}]}` | The second word is a Python expression: the path of benchmark/stack/pki.sh. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| debug | :app | Web UI |  | . | ./gradlew, :app:uiTest, -Dui.headed=true | project | dichiarato | app/build.gradle.kts:206 | ./gradlew :app:uiTest -Dui.headed=true | Runs the browser tests in a visible browser, slowed down. |  |  |  | Written as a comment beside the property the task reads. | not measured |  |  |  |  | web |  |  |  |  |  |  |  |  |
| debug | :app | Web UI |  | . | ./gradlew, :app:uiTest, -Dui.slow=true | project | dichiarato | app/build.gradle.kts:208 | ./gradlew :app:uiTest -Dui.slow=true | Runs the browser tests on an emulated slow machine, to reproduce races of the CI. |  |  |  |  | not measured |  |  |  |  | web |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | port_in | before | rests_on | in_daodan | surface | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  |  | . | ./gradlew, app:run | proposal | proposto | Starts the local database, then the application from the sources. | No file starts the code of the checkout with its database: the compose file of localdev publishes Postgres on the port the application reads by default, and the run task takes the development settings with that user. | yes | 8080 | AGENTS.md:31 | `[{"root": "localdev", "argv": ["docker", "compose", "up", "-d", "postgres-16"], "declared_in": "localdev/docker-compose.yml:2"}]` | localdev/docker-compose.yml:2, localdev/docker-compose.yml:10, app/src/main/resources/application.yml:138, app/build.gradle.kts:261, AGENTS.md:31 | not measured |  |  |
| prepares | :app |  | localdev | docker, compose, up, -d, postgres-16 | proposal | proposto | Starts the local database. | The compose file of localdev declares the database the run task, the migrations and the seeds connect to, and no file writes the command that starts it. |  |  |  |  | localdev/docker-compose.yml:2, localdev/docker-compose.yml:10, localdev/seed-chart-data.sql:4 | not measured |  |  |
| debug | :app | Web UI | . | ./gradlew, app:run, --debug-jvm | proposal | proposto | Starts the application waiting for a JVM debugger. | The run task is a JavaExec, and Gradle's --debug-jvm option starts it with a suspended JDWP agent on port 5005. |  |  |  | `[{"root": "localdev", "argv": ["docker", "compose", "up", "-d", "postgres-16"], "declared_in": "localdev/docker-compose.yml:2"}]` | AGENTS.md:31, app/build.gradle.kts:141, app/build.gradle.kts:255 | not measured | web | The debugger port is Gradle's default, which no file of the project names; the pages stay on 8080. |
| debug | kbench |  | benchmark | uv, run, --with, debugpy, python, -m, debugpy, --listen, 5678, --wait-for-client, -m, kbench.run, campaign | proposal | proposto | Starts the benchmark runner waiting for a Python debugger. | The harness is a Python module started with python -m, and debugpy attaches to it in that form; it is not a dependency, so uv adds it for the run. |  |  |  |  | benchmark/README.md:132, benchmark/pyproject.toml:17 | not measured |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DATABASE_HOST | Host of the database, or the folder of its unix socket. | no | :app | starts | app/src/main/resources/application.yml:138 | no | app/src/main/resources/application.yml:138 | `[{"where": "compose", "at": "docker-examples/docker-compose.yml:34", "how": "literal"}, {"where": "compose", "at": "localdev/docker-compose.yml:19", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:56", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:52", "how": "variable"}, {"where": "script", "at": "app/docker/training/train.sh:32", "how": "literal"}]` |  |
| DATABASE_PORT | Port of the database. | no | :app | starts | app/src/main/resources/application.yml:138 | no | app/src/main/resources/application.yml:138 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:54", "how": "variable"}]` |  |
| DATABASE_NAME | Name of the database. | no | :app | starts | app/src/main/resources/application.yml:138 | no | app/src/main/resources/application.yml:138 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:56", "how": "variable"}]` |  |
| DATABASE_USER | User of the database; a YAML file that sets datasources.default.username, like localdev/application-dev.yml, replaces it. | no | :app | starts | app/src/main/resources/application.yml:139 | yes |  | `[{"where": "compose", "at": "docker-examples/docker-compose.yml:35", "how": "literal"}, {"where": "compose", "at": "localdev/docker-compose.yml:20", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:57", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:58", "how": "variable"}, {"where": "script", "at": "app/docker/training/train.sh:32", "how": "literal"}]` |  |
| DATABASE_PASSWORD | Password of the database; a YAML file that sets datasources.default.password replaces it. | yes | :app | starts | app/src/main/resources/application.yml:140 | yes |  | `[{"where": "compose", "at": "docker-examples/docker-compose.yml:36", "how": "literal"}, {"where": "compose", "at": "localdev/docker-compose.yml:21", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:58", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:60", "how": "secret"}, {"where": "script", "at": "app/docker/training/train.sh:32", "how": "literal"}]` |  |
| ADMIN_USER | Name of the administrator; needed only with authentication on and OIDC off. | no | :app | starts | app/src/main/resources/application.yml:185 | yes |  | `[{"where": "compose", "at": "docker-examples/docker-compose.yml:37", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:59", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:68", "how": "secret"}, {"where": "script", "at": "app/docker/training/train.sh:33", "how": "literal"}]` |  |
| ADMIN_PASSWORD | Password of the administrator, at least 12 characters; needed only with authentication on and OIDC off. | yes | :app | starts | app/src/main/resources/application.yml:186 | yes |  | `[{"where": "compose", "at": "docker-examples/docker-compose.yml:38", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:60", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:73", "how": "secret"}, {"where": "script", "at": "app/docker/training/train.sh:33", "how": "literal"}]` |  |
| ADMIN_API_KEY | Key of the REST API, at least 16 characters. | yes | :app | starts | app/src/main/resources/application.yml:187 | no | app/src/main/resources/application.yml:187 | `[{"where": "compose", "at": "benchmark/compose.yml:61", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:79", "how": "secret"}, {"where": "script", "at": "app/docker/training/train.sh:33", "how": "reference"}]` | API key access to the REST API |
| ADMIN_MCP_API_KEY | Key of the MCP server, at least 16 characters. | yes | :app | starts | app/src/main/resources/application.yml:188 | no | app/src/main/resources/application.yml:188 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:86", "how": "secret"}]` | API key access to the MCP server |
| MICRONAUT_SECURITY_TOKEN_JWT_SIGNATURES_SECRET_GENERATOR_SECRET | Secret that signs the session; without it a random one is made at each start, and the sessions end. | yes | :app | starts | app/src/main/resources/application.yml:64 | no | app/src/main/resources/application.yml:64 | `[{"where": "docs", "at": "docs/docs/setup/configuration.md:86", "how": "literal"}]` |  |
| ENABLE_AUTH | Switches authentication. | no | :app | starts | app/src/main/resources/application.yml:53 | no | app/src/main/resources/application.yml:53 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:66", "how": "literal"}]` |  |
| AUTH_MAX_AGE | Life of a session, in seconds. | no | :app | starts | app/src/main/resources/application.yml:59 | no | app/src/main/resources/application.yml:59 |  |  |
| ENABLE_OIDC | Switches the OIDC sign-in, which replaces the form. | no | :app | starts | app/src/main/resources/application.yml:74 | no | app/src/main/resources/application.yml:74 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:93", "how": "literal"}]` | sign-in with OpenID Connect |
| OIDC_CLIENT_ID | Client id at the OIDC provider. | no | :app | starts | app/src/main/resources/application.yml:75 | no | app/src/main/resources/application.yml:75 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:97", "how": "variable"}]` | sign-in with OpenID Connect |
| OIDC_CLIENT_SECRET | Client secret at the OIDC provider. | yes | :app | starts | app/src/main/resources/application.yml:76 | no | app/src/main/resources/application.yml:76 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:99", "how": "secret"}]` | sign-in with OpenID Connect |
| OIDC_AUTH_SERVER | Kind of the OIDC provider, when it is not detected from the issuer. | no | :app | starts | app/src/main/resources/application.yml:77 | no | app/src/main/resources/application.yml:77 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:105", "how": "variable"}]` |  |
| OIDC_ISSUER | Issuer address of the OIDC provider. | no | :app | starts | app/src/main/resources/application.yml:79 | no | app/src/main/resources/application.yml:79 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:95", "how": "variable"}]` | sign-in with OpenID Connect |
| ENABLE_OIDC_END_SESSION | Ends the provider's session at sign-out too. | no | :app | starts | app/src/main/resources/application.yml:81 | no | app/src/main/resources/application.yml:81 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:108", "how": "variable"}]` |  |
| OIDC_ALLOWED_EMAILS | E-mail addresses allowed to sign in; empty means everyone. | no | :app | starts | app/src/main/resources/application.yml:190 | no | app/src/main/resources/application.yml:190 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:111", "how": "variable"}]` |  |
| OIDC_REQUIRE_VERIFIED_EMAIL | Asks for a verified e-mail at the provider. | no | :app | starts | app/src/main/resources/application.yml:191 | no | app/src/main/resources/application.yml:191 | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:114", "how": "variable"}]` |  |
| ENABLE_MCP_SERVER | Switches the MCP server. | no | :app | starts | app/src/main/resources/application.yml:29 | no | app/src/main/resources/application.yml:29 |  | MCP server |
| ENABLE_METRICS_EXPORT | Switches the metrics. | no | :app | starts | app/src/main/resources/application.yml:4 | no | app/src/main/resources/application.yml:4 |  | metrics export |
| ENABLE_PROMETHEUS_EXPORT | Switches the Prometheus endpoint. | no | :app | starts | app/src/main/resources/application.yml:7 | no | app/src/main/resources/application.yml:7 |  | Prometheus endpoint |
| ENABLE_PROMETHEUS_DESCRIPTIONS | Adds descriptions to the Prometheus metrics. | no | :app | starts | app/src/main/resources/application.yml:8 | no | app/src/main/resources/application.yml:8 |  |  |
| ENABLE_OTLP_EXPORT | Switches the OTLP push. | no | :app | starts | app/src/main/resources/application.yml:10 | no | app/src/main/resources/application.yml:10 |  | OTLP push of the metrics |
| OTLP_EXPORT_URL | Address of the OTLP collector. | no | :app | starts | app/src/main/resources/application.yml:11 | no | app/src/main/resources/application.yml:11 |  | OTLP push of the metrics |
| OTLP_EXPORT_HEADERS | Headers of the OTLP push, where a collector's credential goes. | yes | :app | starts | app/src/main/resources/application.yml:12 | no | app/src/main/resources/application.yml:12 |  | OTLP push of the metrics |
| OTLP_EXPORT_STEP | Interval of the OTLP push. | no | :app | starts | app/src/main/resources/application.yml:13 | no | app/src/main/resources/application.yml:13 |  |  |
| ENABLE_HTTP_UPTIME_STATUS_EXPORT | Switches the status gauge of the HTTP monitors. | no | :app | starts | app/src/main/resources/application.yml:194 | no | app/src/main/resources/application.yml:194 |  | HTTP status gauge |
| ENABLE_HTTP_LATEST_LATENCY_EXPORT | Switches the latency gauge of the HTTP monitors. | no | :app | starts | app/src/main/resources/application.yml:195 | no | app/src/main/resources/application.yml:195 |  | HTTP latency gauge |
| ENABLE_SSL_STATUS_EXPORT | Switches the status gauge of the certificates. | no | :app | starts | app/src/main/resources/application.yml:196 | no | app/src/main/resources/application.yml:196 |  | certificate status gauge |
| ENABLE_SSL_EXPIRY_EXPORT | Switches the expiry gauge of the certificates. | no | :app | starts | app/src/main/resources/application.yml:197 | no | app/src/main/resources/application.yml:197 |  | certificate expiry gauge |
| ENABLE_PUSH_UPTIME_STATUS_EXPORT | Switches the status gauge of the push monitors. | no | :app | starts | app/src/main/resources/application.yml:198 | no | app/src/main/resources/application.yml:198 |  | push status gauge |
| ENABLE_ICMP_UPTIME_STATUS_EXPORT | Switches the status gauge of the ICMP monitors. | no | :app | starts | app/src/main/resources/application.yml:199 | no | app/src/main/resources/application.yml:199 |  | ICMP status gauge |
| ENABLE_ICMP_LATEST_LATENCY_EXPORT | Switches the latency gauge of the ICMP monitors. | no | :app | starts | app/src/main/resources/application.yml:200 | no | app/src/main/resources/application.yml:200 |  | ICMP latency gauge |
| ENABLE_ICMP_LATEST_PACKET_LOSS_EXPORT | Switches the packet loss gauge of the ICMP monitors. | no | :app | starts | app/src/main/resources/application.yml:201 | no | app/src/main/resources/application.yml:201 |  | ICMP packet loss gauge |
| ENABLE_TCP_UPTIME_STATUS_EXPORT | Switches the status gauge of the TCP monitors. | no | :app | starts | app/src/main/resources/application.yml:202 | no | app/src/main/resources/application.yml:202 |  | TCP status gauge |
| ENABLE_TCP_LATEST_LATENCY_EXPORT | Switches the latency gauge of the TCP monitors. | no | :app | starts | app/src/main/resources/application.yml:203 | no | app/src/main/resources/application.yml:203 |  | TCP latency gauge |
| ENABLE_DNS_UPTIME_STATUS_EXPORT | Switches the status gauge of the DNS monitors. | no | :app | starts | app/src/main/resources/application.yml:204 | no | app/src/main/resources/application.yml:204 |  | DNS status gauge |
| ENABLE_DNS_LATEST_LATENCY_EXPORT | Switches the latency gauge of the DNS monitors. | no | :app | starts | app/src/main/resources/application.yml:205 | no | app/src/main/resources/application.yml:205 |  | DNS latency gauge |
| ENABLE_DOCKER_UPTIME_STATUS_EXPORT | Switches the status gauge of the Docker monitors. | no | :app | starts | app/src/main/resources/application.yml:206 | no | app/src/main/resources/application.yml:206 |  | Docker status gauge |
| ENABLE_DOCKER_LATEST_MEMORY_USAGE_EXPORT | Switches the memory gauge of the Docker monitors. | no | :app | starts | app/src/main/resources/application.yml:207 | no | app/src/main/resources/application.yml:207 |  | Docker memory gauge |
| ENABLE_DOCKER_LATEST_CPU_USAGE_EXPORT | Switches the CPU gauge of the Docker monitors. | no | :app | starts | app/src/main/resources/application.yml:208 | no | app/src/main/resources/application.yml:208 |  | Docker CPU gauge |
| ENABLE_DOCKER_LATEST_LATENCY_EXPORT | Switches the latency gauge of the Docker monitors. | no | :app | starts | app/src/main/resources/application.yml:209 | no | app/src/main/resources/application.yml:209 |  | Docker latency gauge |
| ENABLE_DOCKER_LATEST_RESTART_COUNT_EXPORT | Switches the restart gauge of the Docker monitors. | no | :app | starts | app/src/main/resources/application.yml:210 | no | app/src/main/resources/application.yml:210 |  | Docker restart gauge |
| DEFAULT_STATUS_PAGE_CACHE_EXPIRES_AFTER | Life of the cached default status page. | no | :app | starts | app/src/main/resources/application.yml:117 | no | app/src/main/resources/application.yml:117 |  |  |
| STATUS_PAGE_CACHE_EXPIRES_AFTER | Life of a cached status page. | no | :app | starts | app/src/main/resources/application.yml:120 | no | app/src/main/resources/application.yml:120 |  |  |
| STATUS_PAGE_CACHE_MAX_SIZE | Number of cached status pages. | no | :app | starts | app/src/main/resources/application.yml:121 | no | app/src/main/resources/application.yml:121 |  |  |
| EVENT_DATA_RETENTION_DAYS | Days the events are kept. | no | :app | starts | app/src/main/resources/application.yml:170 | no | app/src/main/resources/application.yml:170 |  |  |
| LATENCY_DATA_RETENTION_DAYS | Days the measurements are kept. | no | :app | starts | app/src/main/resources/application.yml:171 | no | app/src/main/resources/application.yml:171 | `[{"where": "compose", "at": "localdev/docker-compose.yml:24", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:66", "how": "reference"}]` |  |
| ENABLE_LOG_EVENT_HANDLER | Switches the log of the events. | no | :app | starts | app/src/main/resources/application.yml:172 | no | app/src/main/resources/application.yml:172 | `[{"where": "compose", "at": "localdev/docker-compose.yml:22", "how": "literal"}]` |  |
| APP_LANGUAGE | Language of the interface and of the messages. | no | :app | starts | app/src/main/resources/application.yml:173 | no | app/src/main/resources/application.yml:173 |  |  |
| ENABLE_CHECK_UPDATES | Switches the new version check. | no | :app | starts, builds | app/src/main/resources/application.yml:174 | no | app/src/main/resources/application.yml:174 | `[{"where": "compose", "at": "benchmark/compose.yml:62", "how": "literal"}, {"where": "script", "at": "app/docker/training/train.sh:34", "how": "literal"}]` | new version check |
| HTTP_CHECK_TIMEOUT_SECONDS | Timeout of an HTTP check. | no | :app | starts | app/src/main/resources/application.yml:175 | no | app/src/main/resources/application.yml:175 |  |  |
| HTTP_CHECK_MAX_REDIRECTS | Redirects an HTTP check follows. | no | :app | starts | app/src/main/resources/application.yml:176 | no | app/src/main/resources/application.yml:176 |  |  |
| ENABLE_INCIDENT_NOTES | Switches the incident notes. | no | :app | starts | app/src/main/resources/application.yml:177 | no | app/src/main/resources/application.yml:177 |  | incident notes |
| ENABLE_CONNECTIVITY_CHECK | Switches the connectivity check. | no | :app | starts | app/src/main/resources/application.yml:179 | no | app/src/main/resources/application.yml:179 |  | outbound connectivity check |
| CONNECTIVITY_CHECK_TARGETS | Addresses the connectivity check tries. | no | :app | starts | app/src/main/resources/application.yml:180 | no | app/src/main/resources/application.yml:180 |  |  |
| CONNECTIVITY_CHECK_INTERVAL_SECONDS | Interval of the connectivity check. | no | :app | starts | app/src/main/resources/application.yml:181 | no | app/src/main/resources/application.yml:181 |  |  |
| CONNECTIVITY_CHECK_TIMEOUT_SECONDS | Timeout of the connectivity check. | no | :app | starts | app/src/main/resources/application.yml:182 | no | app/src/main/resources/application.yml:182 |  |  |
| PUBLISH_DEFAULT_STATUS_PAGE | Makes the default status page public. | no | :app | starts | app/src/main/resources/application.yml:213 | no | app/src/main/resources/application.yml:213 |  | public default status page |
| DEFAULT_STATUS_PAGE_TITLE | Title of the default status page. | no | :app | starts | app/src/main/resources/application.yml:214 | no | app/src/main/resources/application.yml:214 |  |  |
| DEFAULT_STATUS_PAGE_LOGO_URL | Logo of the default status page. | no | :app | starts | app/src/main/resources/application.yml:215 | no | app/src/main/resources/application.yml:215 |  |  |
| DEFAULT_STATUS_PAGE_FAVICON_URL | Icon of the default status page. | no | :app | starts | app/src/main/resources/application.yml:216 | no | app/src/main/resources/application.yml:216 |  |  |
| DEFAULT_STATUS_PAGE_DISPLAY_CATEGORIES | Groups the monitors of the default status page by category. | no | :app | starts | app/src/main/resources/application.yml:217 | no | app/src/main/resources/application.yml:217 |  |  |
| DEFAULT_STATUS_PAGE_THEME_BASE | Theme of the default status page. | no | :app | starts | app/src/main/resources/application.yml:218 | no | app/src/main/resources/application.yml:218 |  |  |
| YAML_MAX_ALIASES | Limit of the aliases in a YAML configuration file. | no | :app | starts, tests | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/YamlConfigPropertySourceLoader.kt:29 | no | app/src/main/kotlin/com/kuvaszuptime/kuvasz/config/YamlConfigPropertySourceLoader.kt:30 | `[{"where": "script", "at": "app/build.gradle.kts:165", "how": "literal"}]` |  |
| MICRONAUT_CONFIG_FILES | Path of the external configuration file, read by the framework. | no | :app | starts, builds | app/docker/Dockerfile:7 | no | app/docker/Dockerfile:7 | `[{"where": "dockerfile", "at": "app/docker/Dockerfile:7", "how": "literal"}, {"where": "script", "at": "app/docker/training/train.sh:34", "how": "literal"}]` |  |
| JAVA_TOOL_OPTIONS | Options of the JVM, the heap sizes by default. | no | :app | starts | app/docker/Dockerfile:6 | no | app/docker/Dockerfile:6 | `[{"where": "dockerfile", "at": "app/docker/Dockerfile:6", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:69", "how": "reference"}]` |  |
| JDK_AOT_VM_OPTIONS | Options of the JVM that writes the AOT cache. | no | :app | builds | app/docker/training/train.sh:31 | no |  | `[{"where": "script", "at": "app/docker/training/train.sh:31", "how": "literal"}]` |  |
| TZ | Time zone of the containers; the installer proposes it as a default. | no | kuvasz | starts | docker-examples/install.sh:619 | no |  | `[{"where": "compose", "at": "docker-examples/docker-compose.yml:33", "how": "literal"}, {"where": "compose", "at": "localdev/docker-compose.yml:18", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:55", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/deployment.yaml:50", "how": "variable"}]` |  |
| SMTP_HOST | Mail server of the development settings. | no | :app | starts | localdev/application-dev.yml:62 | no | localdev/application-dev.yml:62 |  | outgoing e-mail |
| SMTP_PORT | Port of the mail server of the development settings. | no | :app | starts | localdev/application-dev.yml:63 | no | localdev/application-dev.yml:63 |  | outgoing e-mail |
| CI | On Linux makes the Chromium installation add the system libraries; the CI sets it on its own. | no | :app | prepares, tests | app/build.gradle.kts:251 | no |  |  |  |
| PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD | Keeps Playwright from downloading every browser; read by the library. | no | :app | tests | app/build.gradle.kts:205 | no |  | `[{"where": "script", "at": "app/build.gradle.kts:205", "how": "literal"}]` |  |
| POSTGRES_USER | User the database container creates. | no |  | starts | docker-examples/docker-compose.yml:8 | no |  | `[{"where": "compose", "at": "docker-examples/docker-compose.yml:8", "how": "literal"}, {"where": "compose", "at": "localdev/docker-compose.yml:6", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:30", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/postgresql-statefulset.yaml:38", "how": "variable"}]` |  |
| POSTGRES_PASSWORD | Password of the user the database container creates. | yes |  | starts | docker-examples/docker-compose.yml:9 | yes |  | `[{"where": "compose", "at": "docker-examples/docker-compose.yml:9", "how": "literal"}, {"where": "compose", "at": "localdev/docker-compose.yml:7", "how": "literal"}, {"where": "compose", "at": "benchmark/compose.yml:31", "how": "literal"}, {"where": "deployment", "at": "helm/kuvasz-uptime/templates/postgresql-statefulset.yaml:42", "how": "secret"}]` |  |
| POSTGRES_DB | Database the chart's container creates. | no |  | starts | helm/kuvasz-uptime/templates/postgresql-statefulset.yaml:40 | no |  | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/postgresql-statefulset.yaml:40", "how": "variable"}]` |  |
| POSTGRES_INITDB_ARGS | Options of the initialization of the chart's database. | no |  | starts | helm/kuvasz-uptime/templates/postgresql-statefulset.yaml:49 | no |  | `[{"where": "deployment", "at": "helm/kuvasz-uptime/templates/postgresql-statefulset.yaml:49", "how": "literal"}]` |  |
| KC_BOOTSTRAP_ADMIN_USERNAME | Administrator of the local Keycloak. | no |  | starts | localdev/docker-compose.yml:39 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:39", "how": "literal"}]` |  |
| KC_BOOTSTRAP_ADMIN_PASSWORD | Password of the administrator of the local Keycloak. | yes |  | starts | localdev/docker-compose.yml:40 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:40", "how": "literal"}]` |  |
| KC_HOSTNAME | Address the local Keycloak advertises. | no |  | starts | localdev/docker-compose.yml:42 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:42", "how": "literal"}]` |  |
| KC_HTTP_ENABLED | Plain HTTP of the local Keycloak. | no |  | starts | localdev/docker-compose.yml:48 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:48", "how": "literal"}]` |  |
| KC_HTTP_PORT | Port of the local Keycloak. | no |  | starts | localdev/docker-compose.yml:49 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:49", "how": "literal"}]` |  |
| KC_DB | Kind of database of the local Keycloak. | no |  | starts | localdev/docker-compose.yml:50 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:50", "how": "literal"}]` |  |
| KC_DB_URL | Address of the database of the local Keycloak. | no |  | starts | localdev/docker-compose.yml:51 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:51", "how": "literal"}]` |  |
| KC_DB_USERNAME | User of the database of the local Keycloak. | no |  | starts | localdev/docker-compose.yml:52 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:52", "how": "literal"}]` |  |
| KC_DB_PASSWORD | Password of the database of the local Keycloak. | yes |  | starts | localdev/docker-compose.yml:53 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:53", "how": "literal"}]` |  |
| PRIMARY_RESOLVER | DNS resolver of the local proxies. | no |  | starts | localdev/docker-compose.yml:87 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:87", "how": "literal"}, {"where": "compose", "at": "localdev/docker-compose.yml:95", "how": "literal"}]` |  |
| PROXY_LOGIN | User of the authenticated local proxy. | no |  | starts | localdev/docker-compose.yml:96 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:96", "how": "literal"}]` |  |
| PROXY_PASSWORD | Password of the authenticated local proxy; the documentation also uses the name in an example of kuvasz.yml. | yes |  | starts | localdev/docker-compose.yml:97 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:97", "how": "literal"}]` |  |
| HOST | Address the local MCP inspector listens on. | no |  | starts | localdev/docker-compose.yml:107 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:107", "how": "literal"}]` |  |
| MCP_AUTO_OPEN_ENABLED | Keeps the local MCP inspector from opening a browser. | no |  | starts | localdev/docker-compose.yml:108 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:108", "how": "literal"}]` |  |
| UPTIME_DATA_RETENTION_DAYS | An old name of the event retention, read by no code at this commit. | no |  | starts | localdev/docker-compose.yml:23 | no |  | `[{"where": "compose", "at": "localdev/docker-compose.yml:23", "how": "literal"}]` |  |
| USE_VIRTUAL_THREAD_SCHEDULING | Read only by the images up to 4.5.0, as the compose file says. | no |  | starts | benchmark/compose.yml:64 | no |  | `[{"where": "compose", "at": "benchmark/compose.yml:64", "how": "literal"}]` |  |
| DATASOURCES_DEFAULT_MAXIMUM_POOL_SIZE | Database connections, the framework's name of the property. | no |  | starts | benchmark/compose.yml:68 | no | app/src/main/resources/application.yml:143 | `[{"where": "compose", "at": "benchmark/compose.yml:68", "how": "reference"}]` |  |
| PG_SHARED_BUFFERS | Buffers of the benchmark database. | no | kbench | starts | benchmark/compose.yml:20 | no | benchmark/compose.yml:20 | `[{"where": "script", "at": "benchmark/kbench/stack.py:65", "how": "reference"}]` |  |
| PG_EFFECTIVE_CACHE_SIZE | Cache size of the benchmark database. | no | kbench | starts | benchmark/compose.yml:22 | no | benchmark/compose.yml:22 | `[{"where": "script", "at": "benchmark/kbench/stack.py:66", "how": "reference"}]` |  |
| PG_CPUS | CPUs of the benchmark database. | no | kbench | starts | benchmark/compose.yml:33 | no | benchmark/compose.yml:33 | `[{"where": "script", "at": "benchmark/kbench/stack.py:63", "how": "reference"}]` |  |
| PG_MEM | Memory of the benchmark database. | no | kbench | starts | benchmark/compose.yml:34 | no | benchmark/compose.yml:34 | `[{"where": "script", "at": "benchmark/kbench/stack.py:64", "how": "reference"}]` |  |
| KUVASZ_TAG | Tag of the image under test. | no | kbench | starts | benchmark/compose.yml:51 | no | benchmark/compose.yml:51 | `[{"where": "script", "at": "benchmark/kbench/stack.py:56", "how": "reference"}]` |  |
| KUVASZ_LATENCY_RETENTION_DAYS | Retention of the measurements in a benchmark run. | no | kbench | starts | benchmark/compose.yml:66 | no | benchmark/compose.yml:66 | `[{"where": "script", "at": "benchmark/kbench/stack.py:61", "how": "reference"}]` |  |
| KUVASZ_DB_POOL_SIZE | Database connections of the instance under test. | no | kbench | starts | benchmark/compose.yml:68 | no | benchmark/compose.yml:68 | `[{"where": "script", "at": "benchmark/kbench/stack.py:62", "how": "reference"}]` |  |
| KUVASZ_JAVA_OPTS | JVM options of the instance under test. | no | kbench | starts | benchmark/compose.yml:69 | no | benchmark/compose.yml:69 | `[{"where": "script", "at": "benchmark/kbench/stack.py:59", "how": "reference"}]` |  |
| KUVASZ_CPUS | CPUs of the instance under test. | no | kbench | starts | benchmark/compose.yml:70 | no | benchmark/compose.yml:70 | `[{"where": "script", "at": "benchmark/kbench/stack.py:57", "how": "reference"}]` |  |
| KUVASZ_MEM | Memory of the instance under test. | no | kbench | starts | benchmark/compose.yml:71 | no | benchmark/compose.yml:71 | `[{"where": "script", "at": "benchmark/kbench/stack.py:58", "how": "reference"}]` |  |
| KUVASZ_GC_LOG_DIR | Folder of the garbage collector logs. | no | kbench | starts | benchmark/compose.yml:78 | no | benchmark/compose.yml:78 | `[{"where": "script", "at": "benchmark/kbench/stack.py:60", "how": "reference"}]` |  |
| TARGET_HTTP_CPUS | CPUs of the web targets. | no | kbench | starts | benchmark/compose.yml:93 | no | benchmark/compose.yml:93 | `[{"where": "script", "at": "benchmark/kbench/stack.py:67", "how": "reference"}]` |  |
| TARGET_DNS_CPUS | CPUs of the DNS targets. | no | kbench | starts | benchmark/compose.yml:119 | no | benchmark/compose.yml:119 | `[{"where": "script", "at": "benchmark/kbench/stack.py:68", "how": "reference"}]` |  |
| TRUSTSTORE_IMAGE | Image whose Java makes the truststore of the benchmark. | no | kbench | prepares | benchmark/stack/pki.sh:8 | no | benchmark/stack/pki.sh:8 |  |  |
| KUVASZ_COMPOSE_URL | Address the installer downloads the compose file from. | no | kuvasz | starts, tests | docker-examples/install.sh:20 | no | docker-examples/install.sh:20 | `[{"where": "script", "at": "docker-examples/test/install.bats:56", "how": "literal"}]` |  |
| KUVASZ_INSTALL_TTY | Where the installer reads the answers. | no | kuvasz | starts, tests | docker-examples/install.sh:21 | no | docker-examples/install.sh:21 |  |  |
| KUVASZ_DOCKER_SOCKET | Path of the Docker socket. | no | kuvasz | starts, tests | docker-examples/install.sh:22 | no | docker-examples/install.sh:22 |  |  |
| KUVASZ_ZONEINFO | Folder of the time zones. | no | kuvasz | starts, tests | docker-examples/install.sh:23 | no | docker-examples/install.sh:23 |  |  |
| KUVASZ_LOCALTIME | Time zone file of the host. | no | kuvasz | starts, tests | docker-examples/install.sh:24 | no | docker-examples/install.sh:24 |  |  |
| COMPOSE_PROJECT_NAME | Compose project name the installer takes into account. | no | kuvasz | starts | docker-examples/install.sh:529 | no |  |  |  |
| TMPDIR | Folder of the installer's temporary files. | no | kuvasz | starts | docker-examples/install.sh:827 | no | docker-examples/install.sh:827 |  |  |
| DOCKER_STUB_LOG | Log of the Docker stub of the install script tests. | no | kuvasz | tests | docker-examples/test/install.bats:18 | no |  | `[{"where": "script", "at": "docker-examples/test/install.bats:55", "how": "literal"}]` |  |
| DOCKER_STUB_FAIL | Command the Docker stub makes fail. | no | kuvasz | tests | docker-examples/test/install.bats:19 | no |  | `[{"where": "script", "at": "docker-examples/test/install.bats:1008", "how": "literal"}]` |  |
| DOCKER_STUB_VOLUMES | Volumes the Docker stub lists. | no | kuvasz | tests | docker-examples/test/install.bats:23 | no |  | `[{"where": "script", "at": "docker-examples/test/install.bats:863", "how": "literal"}]` |  |
| DOCKER_STUB_OS | Operating system the Docker stub reports. | no | kuvasz | tests | docker-examples/test/install.bats:24 | no |  | `[{"where": "script", "at": "docker-examples/test/install.bats:354", "how": "literal"}]` |  |
| CHART_DIR | Folder of the chart in the CI. | no | kuvasz-uptime | tests | .github/workflows/helm-ci.yml:28 | yes |  | `[{"where": "ci", "at": ".github/workflows/helm-ci.yml:12", "how": "literal"}]` |  |
| MIN_HELM_VERSION | Oldest Helm version the CI tries. | no | kuvasz-uptime | tests | .github/workflows/helm-ci.yml:57 | no |  | `[{"where": "ci", "at": ".github/workflows/helm-ci.yml:14", "how": "literal"}]` |  |
| HELM_VERSION | Helm version of the releases. | no | kuvasz-uptime | release | .github/workflows/helm.yml:20 | no |  | `[{"where": "ci", "at": ".github/workflows/helm.yml:7", "how": "literal"}, {"where": "ci", "at": ".github/workflows/helm-manual.yml:10", "how": "literal"}]` |  |
| IMAGE | Name of the image. | no | kuvasz | builds, release | docker-build.sh:27 | no | docker-build.sh:10 | `[{"where": "script", "at": "docker-build.sh:10", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker.yml:21", "how": "literal"}]` |  |
| VERSION | Build argument: version written in the image. | no | :app | builds, release | app/docker/Dockerfile:39 | no | app/docker/Dockerfile:36 | `[{"where": "dockerfile", "at": "app/docker/Dockerfile:36", "how": "literal"}, {"where": "script", "at": "docker-build.sh:21", "how": "reference"}, {"where": "ci", "at": ".github/workflows/docker.yml:97", "how": "reference"}]` |  |
| REVISION | Build argument: commit written in the image. | no | :app | builds, release | app/docker/Dockerfile:40 | no | app/docker/Dockerfile:37 | `[{"where": "dockerfile", "at": "app/docker/Dockerfile:37", "how": "literal"}, {"where": "script", "at": "docker-build.sh:22", "how": "reference"}, {"where": "ci", "at": ".github/workflows/docker.yml:98", "how": "reference"}]` |  |
| DOCKERHUB_USERNAME | Account that pushes the image. | yes |  | release | .github/workflows/docker.yml:88 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:88", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Token that pushes the image. | yes |  | release | .github/workflows/docker.yml:89 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:89", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token of the workflow, which pushes the chart. | yes |  | release | .github/workflows/helm.yml:23 | yes |  | `[{"where": "ci", "at": ".github/workflows/helm.yml:23", "how": "secret"}, {"where": "ci", "at": ".github/workflows/helm-manual.yml:26", "how": "secret"}]` |  |
| CODECOV_UPLOAD_TOKEN | Token of the coverage upload. | yes |  | tests | .github/workflows/main.yml:141 | no |  | `[{"where": "ci", "at": ".github/workflows/main.yml:141", "how": "secret"}]` | coverage upload |
| DYLD_FALLBACK_LIBRARY_PATH | Lets the documentation build find Cairo on Apple Silicon. | no | docs | starts, builds | CONTRIBUTING.md:46 | no |  | `[{"where": "docs", "at": "CONTRIBUTING.md:46", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| :app | Sign in | form | /auth/login | The administrator of the development settings, read at start from the YAML file. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:84 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebAuthProvider.kt:28 | `{"from": "seed", "env": [], "at": "localdev/application-dev.yml:56", "user": "user"}` | starts of :app (app:run), Dashboard view, Monitor creation and change |  |
| :app | Sign in | form | /auth/login | The one administrator of an installation, given by two variables. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:84 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebAuthProvider.kt:28 | `{"from": "seed", "env": ["ADMIN_USER", "ADMIN_PASSWORD"], "at": "app/src/main/resources/application.yml:185"}` | starts of the whole system (docker compose up -d), Sign-in with user name and password |  |
| :app | Sign in | form | /auth/login | The administrator of the browser tests. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:84 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebAuthProvider.kt:28 | `{"from": "fixture", "env": [], "at": "app/src/uiTest/resources/application-ui-test.yml:6", "user": "e2e-admin"}` | tests of :app (uiTest) |  |
| :app | Sign in | form | /auth/login | The administrator of the instance under benchmark, written in its compose file. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:84 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/ui/WebAuthProvider.kt:28 | `{"from": "seed", "env": ["ADMIN_USER", "ADMIN_PASSWORD"], "at": "benchmark/compose.yml:59", "user": "bench", "documented_in": "benchmark/README.md:123"}` | tests of kbench (kbench.smoke), starts of kbench, Benchmark campaign |  |
| :app | Sign in | external provider | a(href = OIDC_LOGIN_PATH) | A user of the provider the operator configures, when OIDC is on. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:49 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcAuthenticationMapper.kt:37 | `{"from": "external", "env": ["OIDC_ISSUER", "OIDC_CLIENT_ID", "OIDC_CLIENT_SECRET"], "at": "app/src/main/resources/application.yml:73"}` | Sign-in with OpenID Connect | OpenID Connect provider |
| :app | Sign in | external provider | a(href = OIDC_LOGIN_PATH) | The user of the realm the local Keycloak imports; the OIDC block of application-dev.yml must be uncommented. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:49 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcAuthenticationMapper.kt:37 | `{"from": "seed", "env": [], "at": "localdev/keycloak/kuvasz-realm.json:31", "user": "kuvasz-user"}` | Sign-in with OpenID Connect | Keycloak |
| :app | Sign in | external provider | a(href = OIDC_LOGIN_PATH) | The allowed user of the Keycloak container of the tests; two more users are the refused ones. | ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/pages/Login.kt:49 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/oidc/OidcAuthenticationMapper.kt:37 | `{"from": "fixture", "env": [], "at": "app/src/testFixtures/kotlin/com/kuvaszuptime/kuvasz/testutils/KeycloakTestRealm.kt:19", "user": "kuvasz-user"}` | tests of :app (uiTest), tests of :app (OidcAuthenticationE2ETest), UI test run | Keycloak |
| :app |  | api key | X-API-KEY | The key of the REST API, in the X-API-KEY header; the development settings write one at localdev/application-dev.yml:58. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:25 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:42 | `{"from": "seed", "env": ["ADMIN_API_KEY"], "at": "app/src/main/resources/application.yml:187"}` | API request with an API key |  |
| :app |  | api key | MCP_PATH | The key of the MCP server; the development settings write one at localdev/application-dev.yml:59. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:46 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/security/api/HeaderApiKeyHandling.kt:47 | `{"from": "seed", "env": ["ADMIN_MCP_API_KEY"], "at": "app/src/main/resources/application.yml:188"}` | Tool call of an AI assistant |  |
| :app |  | token | /{clientSecret} | The secret of a push monitor, part of the heartbeat address, made when the monitor is created. | app/src/main/kotlin/com/kuvaszuptime/kuvasz/controllers/monitor/PushMonitorHeartbeatOperations.kt:13 | app/src/main/kotlin/com/kuvaszuptime/kuvasz/repositories/PushMonitorRepository.kt:78 | `{"from": "registration", "env": [], "at": "ui/src/main/kotlin/com/kuvaszuptime/kuvasz/ui/fragments/monitor/push/MonitorCreateUpdateModal.kt:110"}` | Heartbeat of a monitored job |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The jOOQ classes under model/src/jooq (85 Java files) are generated from the schema and committed: they are members of the entities and of the database, not parts of their own. | generated code |
| The scripts, styles and fonts under ui/src/main/resources/public/ext (htmx, Alpine.js, Tabler, ApexCharts, TomSelect, Masonry, Vanilla Calendar) are owned by the Web UI and not mapped. | vendored and minified |
| docs/docs/api-docs/kuvasz-latest.yml is the OpenAPI document that kapt writes; no page of this repository renders it, and the navigation links to api-docs.kuvasz-uptime.dev. | the API documentation site is outside the repository |
| The routes /auth/login, /auth/logout, /oauth/login/oidc, /oauth/callback/oidc, /oauth/logout, /mcp, /api/v2/health, /api/v2/prometheus and the static resources have no controller in the project. | the framework offers them from the configuration; the method of /mcp and of the OIDC callback is the framework's |
| The test sources (app/src/test, app/src/uiTest, app/src/testFixtures, model/src/test, shared/src/test, ui/src/test, ui/src/jsTest, benchmark/tests) are owned by the part they sit in and are not nodes. | tests |
| Which OIDC provider, mail server, proxy or Docker host an installation uses is not in the repository. | chosen by the operator in the configuration |
| helm/kuvasz-uptime/templates/secret-admin.yaml, secret-database.yaml and secret-postgresql.yaml, and the test tests/secret-admin_test.yaml, were not opened. | manifests of secrets |

### Of the graph

| what | class |
| --- | --- |
| every API path is a controller prefix (API_V2_PREFIX, API_V3_PREFIX, API_INTERNAL_PREFIX of controllers/Paths.kt) plus a suffix written in the interface the controller implements (*Operations.kt): the route line holds only the suffix, so each such route has a literal, and the handler is in another file | split_route_path |
| the routes /, /fragments/dashboard, /fragments/connectivity-badge, /login and /status are constants, two of them of another module (STATUS_PAGE_PATH in :shared, CONNECTIVITY_BADGE_FRAGMENT_PATH in :ui) | constant_route_path |
| /auth/login, /auth/logout, /oauth/login/oidc, /oauth/callback/oidc, /oauth/logout, /mcp, /api/v2/health, /api/v2/prometheus and the static resources are offered by Micronaut from application.yml, without a controller; the methods of /auth/logout (GET allowed by the configuration, POST the framework's default), of the OIDC callback and of /mcp are the framework's | framework_route |
| kuvasz.js builds its paths from a base path per entity (crudRequests), from '/api/v2' + pagePath (upsertForm), from chartPath and from an endpoint of the import form: the caller is the line of the fetch or of the request builder, built_at the line that gives the entity | indirect_call |
| the paths of the monitor pages and fragments in :ui are built from MonitorType.identifier by MonitorTypeUiConfig (listPath, detailsPath, fragmentPath), one line for the six types | indirect_call |
| links built by the shared components that only repeat the URL of the current list (Pagination.kt:95, SortableHeader.kt:23), the other uses of listPath and detailsPath (DetailsHeadingComponents.kt:63, DashboardOverviewFragment.kt:318 and 776, IncidentDetailsHeading.kt:63, Incidents.kt:216, MaintenanceWindowDetails.kt:189), the link to all the incidents (DetailsContentComponents.kt:57), and the redirect after a deletion for the five other monitor types (kuvasz.js:445), are not enumerated as callers: about 45 joins of the same routes | not_enumerated |
| app/docker/training/train.sh sends about 60 requests per round (lines 76 to 118) whose paths are literals or built from the monitor type; only the health and login requests are enumerated. benchmark/kbench/uiload.py and collect.py visit the pages and the API in the same way; only prometheus and login are enumerated | not_enumerated |
| the tests call the API through 28 declarative Micronaut clients (app/src/test/**/*Client.kt) and the browser; their calls are not enumerated as callers | not_enumerated |
| the test entries are one per folder, with the number of spec files (304 in :app, 56 of them UI specs; 22 in :model, 6 in :shared, 8 in :ui), not one per spec | not_enumerated |
| the events are dispatched through RxJava subjects of EventDispatcher: one subscription line of NotificationEventHandler serves the ten senders, and each of the 17 metrics exporters subscribes on its own (one is listed) | in_memory_events |
| the database triggers write status_page, maintenance_window, pending_failure, dns_resolution_snapshot, incident_note and integration_thread with no Kotlin caller; the triggers of the tables added later (push, ICMP, TCP, DNS, Docker) reuse the functions of V14 and V21 | database_trigger |
| the writes and reads of a table are the repository's methods (the class when nearly all its methods read); the services that reach them through the generic MonitorRepository and UptimeEventRepository are named only where one service is the only way | generic_repository |
| model/src/jooq holds 85 committed Java files generated by jOOQ from a local database, and docs/docs/api-docs/kuvasz-latest.yml is the OpenAPI document written by kapt: neither is an entry or a store of its own | generated_code |
| ui/src/main/resources/public/ext holds vendored minified scripts, styles and fonts (htmx, Alpine.js, Tabler, ApexCharts, TomSelect, Masonry, Vanilla Calendar): the technologies of :ui come from the files Layout.kt includes, not from a manifest; the distributed script public/dist/js/kuvasz.min.js is built by jsMinify and not committed | vendored_code |
| the addresses of Slack and Discord webhooks, Microsoft Teams, Apprise, the generic webhook, the SMTP server, the OIDC provider, the Docker hosts and the proxies are values of kuvasz.yml: the service is known from the class that calls it, not from a host | address_from_configuration |
| the pages of the documentation site are the nav of docs/mkdocs.yml (41 Markdown files) and are one entry | not_enumerated |
| the links of the interface that open external sites (documentation, GitHub, changelog, Footer.kt) and the plain close, cancel and dropdown controls are not listed as actions | not_enumerated |
| the name an MCP client sees is a constant of mcp/Constants.kt (the function name in kebab case, like list-http-monitors), named in the @Tool annotation: the entries give the function | constant_tool_name |
| UPTIME_DATA_RETENTION_DAYS (localdev/docker-compose.yml:23) and USE_VIRTUAL_THREAD_SCHEDULING (benchmark/compose.yml:64) are set and read by no line of the code at this commit | unread_config |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| :model | The model library is not started. | It is a dependency of :app and :ui, with the migrations and the generated jOOQ classes. | not_started |
| :shared | The shared library is not started. | It is a dependency of :app, :model and :ui. | not_started |
| :ui | The UI library is not started. | It holds the page renderers and the browser files that :app serves; its screens start with :app. | not_started |
| kuvasz | The root Gradle project is not started. | It aggregates the four subprojects; its starts are those of the whole system. | not_started |
| :model | No debug command. | A library, not started. | no_debug |
| :shared | No debug command. | A library, not started. | no_debug |
| :ui | No debug command. | A library, not started; its code is debugged through :app. | no_debug |
| kuvasz | No debug command. | The root project is not started. | no_debug |
| docs | No debug command. | A static site; attaching a debugger to MkDocs is not a convention of it. | no_debug |
| kuvasz-uptime | No debug command. | A Helm chart has no process. | no_debug |
| docs | The documentation site has no tests. | No test file under docs; mkdocs build --strict is its only check. | no_tests |
| docs | The documentation site has no interface tests. | No test file under docs. | no_ui_tests |
| docs | mkdocs serve names no port. | The default of MkDocs is in no file of the project. | port_not_declared |
| :app | The debugger port of the proposed debug command is in no file of the project. | It is the default of Gradle's --debug-jvm option (5005). | port_not_declared |
| :app | The browser tests have no fixed port. | Each spec reads the address of the embedded server, which the framework starts on a random port in tests. | port_not_declared |
| :app | No configuration of the application sets micronaut.server.port. | 8080 is the framework's default; AGENTS.md, the Dockerfile and the compose files name it. | port_not_declared |
| kuvasz | ./gradlew detektAll (static analysis), ./gradlew koverXmlReport (coverage report), shellcheck docker-examples/install.sh, the version catalog update task, the push of the images with docker buildx imagetools create. | Lint, reports and release. | other_kind |
| :app | ./gradlew :app:validateJsonSchemas, and ./gradlew -q :app:properties --property version in the releases. | A check of generated files and a version lookup. | other_kind |
| :shared | ./gradlew :shared:validateI18n. | A check of the translations. | other_kind |
| docs | mkdocs gh-deploy --force. | The release of the site. | other_kind |
| kuvasz-uptime | helm lint, helm registry login and logout, helm push, the sed lines that set the version of the chart, and the rendering commands of TESTING.md. | Lint, release and by-hand rendering. | other_kind |
| kbench | docker compose down --volumes, uv run python -m kbench.report (benchmark/README.md:134) and kbench.disksize (line 223). | They tear the stack down, write the report of a campaign and measure disk use in a scratch container: none starts, tests, builds, prepares or debugs the module. | other_kind |
| :app | localdev/application-dev.yml writes the development credentials: lines 21, 24, 53, 57, 58, 59, 161 and 169. | A committed settings file with literal values of the signing secret, of the database and administrator passwords, of the two API keys and of the client secrets of the push monitors (line 34 is commented). | secret_in_source |
|  | localdev/docker-compose.yml writes passwords at lines 7, 21, 40, 53 and 97, and the Keycloak administrator's in a comment at line 31. | Literal values of the development stack. | secret_in_source |
|  | docker-examples/docker-compose.yml writes example passwords at lines 9, 36 and 38. | Literal values to be changed; the install script replaces them. | secret_in_source |
| kbench | benchmark/compose.yml lines 31, 58, 60 and 61, benchmark/kbench/stack.py lines 18 and 19, benchmark/kbench/collect.py line 24, benchmark/config/profiles.yml line 48, benchmark/kbench/disksize.py line 130 and benchmark/README.md line 123 write the credentials of the benchmark stack. | Literal values of a throwaway stack. | secret_in_source |
| :app | app/docker/training/train.sh lines 14, 15, 32 and 33 write the credentials of the training run. | Literal values of a database and an instance that live only in the image build. | secret_in_source |
| :app | The tests write credentials: app/src/uiTest/resources/application-ui-test.yml:7 and 25, AdminCredentials.kt:5, KeycloakTestRealm.kt:16 and 20, and the two kuvasz-realm.json files (localdev lines 15 and 40, testFixtures lines 13, 38, 53 and 68). | Literal values of fixtures. | secret_in_source |
| :model | gradle.properties line 8 writes the password of the local database. | The migrations and the jOOQ generator read it. | secret_in_source |
| docs | docs/overrides/main.html line 6 writes the site token of the analytics beacon. | It is public in the pages by design. | secret_in_source |
| :app | A real notification needs an account or an address of the service: PagerDuty, Pushover, Slack, Telegram, Discord, Microsoft Teams, an Apprise server, a mail server. | Their credentials are in kuvasz.yml; the tests use MockServer and need none. | external_account_required |
| :app | The OIDC sign-in of an installation has no account in the repository. | The provider is the operator's; the local Keycloak and the tests have their own users. | no_test_account |
|  | The published image, the published chart and api-docs.kuvasz-uptime.dev are outside the checkout. | docker compose and helm install start the published artifacts, not the code of the checkout. | outside_repository |
| :app | Whether the Micronaut environment macos that the run task always sets makes the ICMP checks fail on Linux. | It selects the macOS form of the ping command and output; only a run can say. | not_established |
| kuvasz | The image builds of the CI have no command words. | They are docker/build-push-action steps. | not_established |
|  | localdev/application-local.yml, which the run task also reads, is not in the checkout. | It is ignored by git and personal. | not_established |
| :app | The values of kuvasz.yml can come from any variable by a placeholder, like PROXY_PASSWORD or SMTP ones in the documentation. | The names are chosen by the operator; only the ones the repository writes are listed. | not_established |
