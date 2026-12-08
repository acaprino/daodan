# Spring Boot Admin (`spring-boot-admin`)

Written by `python tests/references/case_pages.py` from the references in `examples/spring-boot-admin/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/codecentric/spring-boot-admin |
| commit | af1e29efb90ca3fbbcfefc773add48f714d2cbab |
| licence | Apache-2.0 |
| why | Multi-module Java 17 Maven Spring Boot 4 server, client, Spring Cloud discovery, Spring AI MCP server, and Vue 3 + TypeScript + Vite web UI with shared-root Maven/npm builds, 10 runnable sample apps, Docusaurus site, and Playwright E2E suite |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 79 |
| flows | 20 |
| flow steps | 134 |
| modules | 27 |
| entry points | 111 |
| routes joined to callers | 49 |
| external calls | 22 |
| stores | 8 |
| declared commands | 45 |
| proposed commands | 14 |
| environment variables | 25 |
| of which secret | 8 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Spring Boot Admin | altro |  |  |  | Open-source monitoring and management platform for Spring Boot applications combining an event-sourced Java server, a Vue 3 web dashboard, a client auto-registration library, Spring Cloud service discovery, an MCP server for AI assistants, and runnable samples. | pom.xml, mvnw, mvnw.cmd, .mvn, .settings.xml, .github/workflows, spring-boot-admin-build, spring-boot-admin-dependencies, spring-boot-admin-server, spring-boot-admin-server-ui, spring-boot-admin-server-cloud, spring-boot-admin-server-mcp, spring-boot-admin-client, spring-boot-admin-starter-server, spring-boot-admin-starter-server-mcp, spring-boot-admin-starter-client, spring-boot-admin-samples, spring-boot-admin-docs, spring-boot-admin-e2e | `[{"at": "pom.xml:23", "has": "<artifactId>spring-boot-admin</artifactId>"}, {"at": "README.md:10", "has": "Spring Boot Admin provides a web-based dashboard"}]` |  |  |  |  |  |  |
| Admin Server | servizio o API |  | Spring Boot Admin |  | Core Spring Boot server module providing instance registration and event APIs, actuator reverse proxying, periodic health and info polling, endpoint detection, and multi-channel alerting. | spring-boot-admin-server, spring-boot-admin-starter-server | `[{"at": "spring-boot-admin-server/pom.xml:22", "has": "<artifactId>spring-boot-admin-server</artifactId>"}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerAutoConfiguration.java:77", "has": "public class AdminServerAutoConfiguration"}]` |  |  |  |  |  |  |
| Admin Web UI | applicazione |  | Spring Boot Admin | Browser | Vue 3 single-page administration console and Thymeleaf host controller serving real-time application dashboards, wallboard, event journal, actuator inspection views, MCP tool explorer, and custom UI extensions. | spring-boot-admin-server-ui | `[{"at": "spring-boot-admin-server-ui/package.json:2", "has": "\"name\": \"spring-boot-admin-server-ui\""}, {"at": "spring-boot-admin-server-ui/src/main/frontend/index.ts:97", "has": "const app = createApp("}]` |  |  |  |  |  |  |
| Cloud Discovery Adapter | funzionalità |  | Spring Boot Admin |  | Spring Cloud DiscoveryClient integration that automatically discovers, converts, registers, and deregisters service instances from Eureka, Consul, ZooKeeper, Kubernetes, or simple discovery. | spring-boot-admin-server-cloud | `[{"at": "spring-boot-admin-server-cloud/pom.xml:22", "has": "<artifactId>spring-boot-admin-server-cloud</artifactId>"}, {"at": "spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:52", "has": "public class InstanceDiscoveryListener"}]` |  |  |  |  |  |  |
| MCP Server | servizio o API |  | Spring Boot Admin |  | Spring AI Model Context Protocol server exposing registered instances, actuator diagnostics, logger updates, and lifecycle operations over Streamable HTTP. | spring-boot-admin-server-mcp, spring-boot-admin-starter-server-mcp | `[{"at": "spring-boot-admin-server-mcp/pom.xml:22", "has": "<artifactId>spring-boot-admin-server-mcp</artifactId>"}, {"at": "spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java:52", "has": "public class McpAutoConfiguration"}]` |  |  |  |  |  |  |
| Registration Client Library | funzionalità |  | Spring Boot Admin |  | Auto-configured Spring Boot client library embedded in monitored applications to periodically register and deregister their management and health URLs with the Admin Server. | spring-boot-admin-client, spring-boot-admin-starter-client | `[{"at": "spring-boot-admin-client/pom.xml:22", "has": "<artifactId>spring-boot-admin-client</artifactId>"}, {"at": "spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/DefaultApplicationRegistrator.java:25", "has": "public class DefaultApplicationRegistrator"}]` |  |  |  |  |  |  |
| Event Store and State | database |  | Spring Boot Admin | Hazelcast IMDG | Event-sourced instance state, snapshotting repository, health groups cache, per-instance cookie store, and optional Hazelcast-backed cluster maps for events, sent notifications, and notification filters. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/eventstore, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/EventsourcingInstanceRepository.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InMemoryHealthGroupsCache.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies/JdkPerInstanceCookieStore.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:54", "has": "DEFAULT_NAME_EVENT_STORE_MAP"}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java:42", "has": "public class SnapshottingInstanceRepository"}]` |  |  |  |  |  |  |
| Sample Applications | applicazione |  | Spring Boot Admin | Browser | Ten runnable reference applications demonstrating servlet, reactive, WAR, Hazelcast, MCP, Eureka, Consul, ZooKeeper, GraalVM native, and custom UI extension deployments. | spring-boot-admin-samples | `[{"at": "spring-boot-admin-samples/pom.xml:22", "has": "<artifactId>spring-boot-admin-samples</artifactId>"}, {"at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java:45", "has": "@EnableAdminServer"}]` |  |  |  |  |  |  |
| Documentation Site | applicazione |  | Spring Boot Admin | Browser | Docusaurus static documentation website built via Maven site lifecycle with auto-generated Spring configuration property documentation. | spring-boot-admin-docs | `[{"at": "spring-boot-admin-docs/pom.xml:22", "has": "<artifactId>spring-boot-admin-docs</artifactId>"}, {"at": "spring-boot-admin-docs/src/site/docusaurus.config.ts:12", "has": "title: 'Spring Boot Admin'"}]` |  |  |  |  |  |  |
| End-to-End Test Suite | funzionalità |  | Spring Boot Admin |  | Playwright Chromium smoke test suite launching the packaged servlet sample in insecure and secured /admin scenarios to verify login, shell routing, instance views, and custom UI extensions. | spring-boot-admin-e2e | `[{"at": "spring-boot-admin-e2e/package.json:2", "has": "\"name\": \"spring-boot-admin-e2e\""}, {"at": "spring-boot-admin-e2e/playwright.config.ts:26", "has": "export const scenarios ="}]` |  |  |  |  |  |  |
| Build and Release Pipeline | funzionalità |  | Spring Boot Admin |  | Maven multi-module build, BOM, wrapper, and GitHub Actions workflows for PR verification, JaCoCo coverage, Playwright E2E tests, Semgrep scans, documentation deployment, and Maven Central releases. | pom.xml, mvnw, mvnw.cmd, .mvn, .settings.xml, spring-boot-admin-build, spring-boot-admin-dependencies, .github/workflows | `[{"at": "pom.xml:94", "has": "<modules>"}, {"at": ".github/workflows/build-feature.yml:52", "has": "./mvnw -B --no-transfer-progress install -P coverage"}]` |  |  |  |  |  |  |
| Instance Registration and Events API | servizio o API |  | Admin Server |  | REST and Server-Sent Events controller for registering, listing, inspecting, deregistering, and streaming lifecycle events of monitored instances. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:82", "has": "@PostMapping(path = \"/instances\""}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:168", "has": "@GetMapping(path = \"/instances/events\", produces = MediaType.TEXT_EVENT_STREAM_VALUE)"}]` | POST /instances, GET /instances, GET /instances/{id}, GET /instances/{id}/health-groups, DELETE /instances/{id}, GET /instances/events |  |  |  |  |  |
| Applications API | servizio o API |  | Admin Server |  | REST and SSE controller grouping registered instances by application name, streaming real-time updates, triggering refresh events, and unregistering whole applications. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java:62", "has": "@GetMapping(path = \"/applications\", produces = MediaType.APPLICATION_JSON_VALUE)"}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java:77", "has": "@GetMapping(path = \"/applications\", produces = MediaType.TEXT_EVENT_STREAM_VALUE)"}]` | GET /applications, POST /applications, GET /applications/{name}, DELETE /applications/{name} |  |  |  |  |  |
| Actuator Reverse Proxy | gateway |  | Admin Server |  | Servlet and reactive proxy endpoints forwarding single-instance and fan-out application actuator requests with SSRF validation and header filtering. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstanceWebProxy.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/HttpHeaderFilter.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/reactive/InstancesProxyController.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java:61", "has": "INSTANCE_MAPPED_PATH = \"/instances/{instanceId}/actuator/**\""}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstanceWebProxy.java:118", "has": "this.instanceWebClient.instance(instance)"}]` | GET /instances/{instanceId}/actuator/**, POST /instances/{instanceId}/actuator/**, DELETE /instances/{instanceId}/actuator/**, GET /applications/{applicationName}/actuator/**, POST /applications/{applicationName}/actuator/**, DELETE /applications/{applicationName}/actuator/** |  |  |  |  |  |
| Notification Filters API | servizio o API |  | Admin Server |  | REST controller creating, listing, and deleting temporary or permanent notification suppression filters by application name or instance ID. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java:56", "has": "@GetMapping(path = \"/notifications/filters\""}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java:61", "has": "@PostMapping(path = \"/notifications/filters\""}]` | GET /notifications/filters, POST /notifications/filters, DELETE /notifications/filters/{id} |  |  |  |  |  |
| Instance and Application Registries | funzionalità |  | Admin Server |  | Domain services that validate registration URLs against SSRF rules, generate stable instance IDs, persist instance lifecycle changes, and aggregate instances into applications. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InstanceRegistry.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/ApplicationRegistry.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/HashingInstanceUrlIdGenerator.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/CloudFoundryInstanceIdGenerator.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/utils/SsrfUrlValidator.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/Instance.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/Application.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InstanceRegistry.java:64", "has": "public Mono<InstanceId> register(Registration registration)"}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/ApplicationRegistry.java:63", "has": "public Flux<Application> getApplications()"}]` |  |  |  |  |  |  |
| Instance HTTP Client | funzionalità |  | Admin Server |  | Reactive WebClient pipeline resolving instance endpoints, injecting Basic Auth and Cloud Foundry routing headers, managing per-instance cookies, and converting legacy actuator responses. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerInstanceWebClientConfiguration.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerCloudFoundryAutoConfiguration.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/InstanceWebClient.java:31", "has": "public class InstanceWebClient"}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerCloudFoundryAutoConfiguration.java:36", "has": "public class AdminServerCloudFoundryAutoConfiguration"}]` |  |  |  |  |  |  |
| Status Polling Trigger | lavoro a orario |  | Admin Server |  | Event-driven and interval-scheduled monitor that queries each registered instance's health URL, extracts health groups into cache, and appends status-changed events. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdateTrigger.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/IntervalCheck.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/HealthGroupsCacheCleanupListener.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdateTrigger.java:58", "has": "new IntervalCheck(\"status\""}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:94", "has": ".uri(Endpoint.HEALTH)"}]` |  |  |  |  |  |  |
| Info Polling Trigger | lavoro a orario |  | Admin Server |  | Event-driven and interval-scheduled monitor that queries each online instance's /info actuator endpoint and appends info-changed events. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdateTrigger.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdater.java | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdateTrigger.java:38", "has": "public class InfoUpdateTrigger"}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdater.java:77", "has": ".uri(Endpoint.INFO)"}]` |  |  |  |  |  |  |
| Endpoint Detection Trigger | funzionalità |  | Admin Server |  | Event handler that queries an instance's actuator index or probes known endpoint paths whenever an instance comes up or updates registration. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetectionTrigger.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetector.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/endpoints | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetectionTrigger.java:30", "has": "public class EndpointDetectionTrigger"}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetector.java:45", "has": "public Mono<Void> detectEndpoints(InstanceId id)"}]` |  |  |  |  |  |  |
| Notification Dispatcher | funzionalità |  | Admin Server |  | Reactive notification pipeline deduplicating alerts via Hazelcast, applying mute filters and reminders, and dispatching status change alerts to SMTP and chat or incident webhooks. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java, spring-boot-admin-server/src/main/resources/META-INF/spring-boot-admin-server/mail/status-changed.html | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/NotificationTrigger.java:45", "has": "this.notifier.notify(event)"}, {"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:135", "has": "public CompositeNotifier compositeNotifier"}]` |  |  |  |  |  |  |
| UI Assets and Settings Server | servizio o API |  | Admin Web UI |  | Spring MVC and WebFlux UI host rendering Thymeleaf entry templates, exposing dynamic UI settings and theme CSS variables, forwarding SPA routes, and scanning classpath UI extensions. | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web, spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/extensions, spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/config | `[{"at": "spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java:112", "has": "@GetMapping(path = \"/\", produces = MediaType.TEXT_HTML_VALUE)"}, {"at": "spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/extensions/UiExtensionsScanner.java:43", "has": "public UiExtensions scan("}]` | GET /, GET /login, GET /sba-settings.js, GET /variables.css |  |  |  |  |  |
| Sign-in Screen | schermata |  | Admin Web UI | Browser | Username and password form login page with CSRF token binding, remember-me checkbox, and authentication error or logout feedback. | spring-boot-admin-server-ui/src/main/frontend/login.html, spring-boot-admin-server-ui/src/main/frontend/login.ts, spring-boot-admin-server-ui/src/main/frontend/login.css, spring-boot-admin-server-ui/src/main/frontend/login/login.vue | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/login/login.vue:2", "has": "<form class=\"w-5/6 md:1/2 max-w-lg\" method=\"post\">"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/login/login.vue:47", "has": "<sba-button type=\"submit\">"}]` |  |  |  |  |  |  |
| Applications Overview | schermata |  | Admin Web UI | Browser | Primary dashboard listing registered applications and instances, live status summary, search filtering, notification mute controls, refresh trigger, and restart/shutdown/unregister actions. | spring-boot-admin-server-ui/src/main/frontend/views/applications | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/views/applications/index.vue:494", "has": "path: '/applications/:selected?'"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/views/applications/ActionHandler.ts:20", "has": "async unregister(item: Instance)"}]` |  |  |  |  |  |  |
| Wallboard | schermata |  | Admin Web UI | Browser | Hexagonal status wallboard visualizing live application health across all monitored services for operations displays. | spring-boot-admin-server-ui/src/main/frontend/views/wallboard | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/views/wallboard/index.vue:233", "has": "path: '/wallboard'"}]` |  |  |  |  |  |  |
| Event Journal | schermata |  | Admin Web UI | Browser | Chronological event log screen fetching historical instance events and streaming live updates over SSE with pause and deduplication. | spring-boot-admin-server-ui/src/main/frontend/views/journal | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/views/journal/index.vue:186", "has": "path: '/journal'"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/views/journal/index.vue:154", "has": "Instance.getEventStream()"}]` |  |  |  |  |  |  |
| MCP Inspector | schermata |  | Admin Web UI | Browser | UI view that initializes an MCP session against POST /mcp and displays available MCP tools grouped by category with parameter schemas. | spring-boot-admin-server-ui/src/main/frontend/views/mcp | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/views/mcp/index.ts:10", "has": "path: '/mcp'"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/views/mcp/McpView.vue:16", "has": "McpService.fetchTools()"}]` |  |  |  |  |  |  |
| Instance Details and Health Screen | schermata |  | Admin Web UI | Browser | Per-instance navigation shell and overview screens displaying health details, cached health groups, info metadata, memory/GC/thread gauges, startup timeline, and CycloneDX SBOM dependency trees. | spring-boot-admin-server-ui/src/main/frontend/views/instances/shell, spring-boot-admin-server-ui/src/main/frontend/views/instances/details, spring-boot-admin-server-ui/src/main/frontend/views/instances/startup, spring-boot-admin-server-ui/src/main/frontend/views/instances/dependencies, spring-boot-admin-server-ui/src/main/frontend/views/instances/sbomdependencytrees | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/views/instances/shell/index.ts:7", "has": "path: '/instances/:instanceId'"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/views/instances/details/details-health.vue:232", "has": "fetchCachedHealthGroups()"}]` |  |  |  |  |  |  |
| Metrics and Diagnostics Screens | schermata |  | Admin Web UI | Browser | Actuator diagnostics views for querying Micrometer metrics, live thread dumps, heap dump downloads, HTTP exchanges/traces, audit events, and Jolokia JMX MBean operations. | spring-boot-admin-server-ui/src/main/frontend/views/instances/metrics, spring-boot-admin-server-ui/src/main/frontend/views/instances/threaddump, spring-boot-admin-server-ui/src/main/frontend/views/instances/heapdump, spring-boot-admin-server-ui/src/main/frontend/views/instances/httpexchanges, spring-boot-admin-server-ui/src/main/frontend/views/instances/httptrace, spring-boot-admin-server-ui/src/main/frontend/views/instances/auditevents, spring-boot-admin-server-ui/src/main/frontend/views/instances/jolokia | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/views/instances/metrics/index.vue:263", "has": "path: 'metrics'"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/views/instances/jolokia/index.vue:203", "has": "this.instance.listMBeans()"}]` |  |  |  |  |  |  |
| Loggers and Logfile Screens | schermata |  | Admin Web UI | Browser | Runtime logging views for inspecting and changing log levels across instances or applications and streaming paginated byte ranges of the remote logfile. | spring-boot-admin-server-ui/src/main/frontend/views/instances/loggers, spring-boot-admin-server-ui/src/main/frontend/views/instances/logfile | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/views/instances/loggers/index.vue:69", "has": "path: 'loggers'"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/views/instances/logfile/index.vue:565", "has": ".streamLogfile("}]` |  |  |  |  |  |  |
| Environment and Runtime Operations Screens | schermata |  | Admin Web UI | Browser | Configuration and runtime inspection screens for environment properties, Spring context refresh, beans, mappings, caches, HTTP sessions, Quartz/scheduled jobs, Spring Cloud Gateway routes, and database migrations. | spring-boot-admin-server-ui/src/main/frontend/views/instances/env, spring-boot-admin-server-ui/src/main/frontend/views/instances/configprops, spring-boot-admin-server-ui/src/main/frontend/views/instances/beans, spring-boot-admin-server-ui/src/main/frontend/views/instances/conditions, spring-boot-admin-server-ui/src/main/frontend/views/instances/mappings, spring-boot-admin-server-ui/src/main/frontend/views/instances/caches, spring-boot-admin-server-ui/src/main/frontend/views/instances/sessions, spring-boot-admin-server-ui/src/main/frontend/views/instances/scheduledtasks, spring-boot-admin-server-ui/src/main/frontend/views/instances/quartz, spring-boot-admin-server-ui/src/main/frontend/views/instances/gateway, spring-boot-admin-server-ui/src/main/frontend/views/instances/flyway, spring-boot-admin-server-ui/src/main/frontend/views/instances/liquibase, spring-boot-admin-server-ui/src/main/frontend/views/instances/iframe | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/views/instances/env/env-manager.vue:258", "has": "target.setEnv("}, {"at": "spring-boot-admin-server-ui/src/main/frontend/views/instances/caches/index.vue:133", "has": "this.instance.clearCaches()"}]` |  |  |  |  |  |  |
| About and Custom Extension Views | schermata |  | Admin Web UI | Browser | Application navbar, user logout control, language switcher, About page, external link/iframe views, and dynamic loading of classpath custom UI extensions. | spring-boot-admin-server-ui/src/main/frontend/shell, spring-boot-admin-server-ui/src/main/frontend/views/about, spring-boot-admin-server-ui/src/main/frontend/views/external, spring-boot-admin-server-ui/src/main/frontend/views/index.ts, spring-boot-admin-server-ui/src/main/frontend/views/ViewGroup.ts, spring-boot-admin-server-ui/src/main/frontend/components, spring-boot-admin-server-ui/src/main/frontend/i18n | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/shell/sba-dropdown-logout-item.vue:2", "has": "<form action=\"logout\" class=\"w-full\" method=\"post\">"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/index.ts:70", "has": "sbaConfig.extensions.js.forEach"}]` |  |  |  |  |  |  |
| Frontend Application Store | funzionalità |  | Admin Web UI |  | Browser-side RxJS store, Axios API clients, EventSource subscriber, browser toast/desktop notification handler, and ViewRegistry router wiring. | spring-boot-admin-server-ui/src/main/frontend/store.ts, spring-boot-admin-server-ui/src/main/frontend/composables, spring-boot-admin-server-ui/src/main/frontend/services, spring-boot-admin-server-ui/src/main/frontend/utils, spring-boot-admin-server-ui/src/main/frontend/notifications.ts, spring-boot-admin-server-ui/src/main/frontend/sba-config.ts, spring-boot-admin-server-ui/src/main/frontend/index.ts | `[{"at": "spring-boot-admin-server-ui/src/main/frontend/store.ts:94", "has": "Application.list()"}, {"at": "spring-boot-admin-server-ui/src/main/frontend/services/application.ts:147", "has": "openEventSource('applications')"}]` |  |  |  |  |  |  |
| Discovery Event Listener | funzionalità |  | Cloud Discovery Adapter |  | Spring event listener handling ApplicationReadyEvent, HeartbeatEvent, InstanceRegisteredEvent, and RefreshInstancesEvent to sync DiscoveryClient services into InstanceRegistry. | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java, spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/config/AdminServerDiscoveryAutoConfiguration.java | `[{"at": "spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:132", "has": "discoveryClient.getServices()"}, {"at": "spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:181", "has": "registry.register(registration)"}]` |  |  |  |  |  |  |
| Service Instance Converters | funzionalità |  | Cloud Discovery Adapter |  | Converters translating generic Spring Cloud, Netflix Eureka, and Kubernetes ServiceInstance metadata into Spring Boot Admin Registration records. | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/ServiceInstanceConverter.java, spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/DefaultServiceInstanceConverter.java, spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/EurekaServiceInstanceConverter.java, spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/KubernetesServiceInstanceConverter.java | `[{"at": "spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/EurekaServiceInstanceConverter.java:41", "has": "((EurekaServiceInstance) instance).getInstanceInfo()"}, {"at": "spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/KubernetesServiceInstanceConverter.java:24", "has": "public class KubernetesServiceInstanceConverter"}]` |  |  |  |  |  |  |
| MCP Streamable HTTP Endpoint | servizio o API |  | MCP Server |  | Spring AI WebFlux MCP Streamable HTTP endpoint configured with async mode and conditional tool toggles under spring.boot.admin.mcp.*. | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config | `[{"at": "spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpServerDefaultsEnvironmentPostProcessor.java:112", "has": "DEFAULT_SERVER_PROTOCOL = \"streamable\""}, {"at": "spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java:50", "has": "@ConditionalOnProperty(prefix = \"spring.boot.admin.mcp\""}]` | POST /mcp |  |  |  |  |  |
| MCP Read-Only Diagnostic Tools | funzionalità |  | MCP Server |  | Read-only @McpTool handlers querying registered applications from InstanceRepository and fetching actuator diagnostics via ActuatorClient. | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ActuatorClient.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ApplicationTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/HealthTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/MetricsTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/EnvTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LogsTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/BeansTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/CachesTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/HttpExchangesTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ScheduledTasksTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ThreadDumpTools.java | `[{"at": "spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ApplicationTools.java:55", "has": "@McpTool(name = \"list-applications\""}, {"at": "spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ActuatorClient.java:89", "has": "this.instanceRepository.findByName(applicationName)"}]` |  |  |  |  |  |  |
| MCP Runtime Control Tools | funzionalità |  | MCP Server |  | Mutating @McpTool handlers that inspect or update remote log levels and invoke actuator /restart or /refresh operations on monitored instances. | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/OperationsTools.java | `[{"at": "spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java:112", "has": "@McpTool(name = \"set-logger-level\""}, {"at": "spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/OperationsTools.java:56", "has": "@McpTool(name = \"restart-application\""}]` |  |  |  |  |  |  |
| Scheduled Client Registrator | lavoro a orario |  | Registration Client Library |  | Scheduled task started on ApplicationReadyEvent that periodically posts client registration payloads to the Admin Server and deregisters on ContextClosedEvent. | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/DefaultApplicationRegistrator.java, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RestClientRegistrationClient.java | `[{"at": "spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java:99", "has": "taskScheduler.scheduleAtFixedRate(registrator::register, registerPeriod)"}, {"at": "spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RestClientRegistrationClient.java:40", "has": "this.restClient.post()"}]` |  |  |  |  |  |  |
| Application Metadata Factory | funzionalità |  | Registration Client Library |  | Factory and metadata contributors building the client Application descriptor including service URL, management URL, health URL, startup date, and Cloud Foundry VCAP metadata. | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/AbstractApplicationFactory.java, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/DefaultApplicationFactory.java, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/ServletApplicationFactory.java, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/ReactiveApplicationFactory.java, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/CloudFoundryApplicationFactory.java, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/metadata | `[{"at": "spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/DefaultApplicationRegistrator.java:55", "has": "this.applicationFactory.createApplication()"}, {"at": "spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config/CloudFoundryApplicationProperties.java:26", "has": "@ConfigurationProperties(\"vcap.application\")"}]` |  |  |  |  |  |  |
| Instance Event Log | entità |  | Event Store and State | Event Store and State | Append-only per-instance event stream recording registration, status changes, endpoint detection, info updates, and deregistration. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/events, store:event_store/spring-boot-admin-event-store | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/eventstore/ConcurrentMapEventStore.java:88", "has": "public Mono<Void> append(List<InstanceEvent> events)"}]` |  |  |  |  |  |  |
| Instance Snapshot | entità |  | Event Store and State | Event Store and State | Materialized projection of each monitored instance's registration, status, endpoints, info, and version held in SnapshottingInstanceRepository. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/Instance.java, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/values, store:memory/instance_snapshots | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java:48", "has": "snapshots = new ConcurrentHashMap<>()"}]` |  |  |  |  |  |  |
| Notification Filter | entità |  | Event Store and State | Event Store and State | Optional expiring mute rule suppressing notifications for an application name or instance ID, stored locally or in Hazelcast. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/NotificationFilter.java, store:notification_filters/spring-boot-admin-notification-filters | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:58", "has": "DEFAULT_NAME_NOTIFICATION_FILTERS_MAP"}]` |  |  |  |  |  |  |
| Sent Notification Marker | entità |  | Event Store and State | Event Store and State | Last notified event version per instance shared across a Hazelcast cluster to prevent duplicate alerts. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/HazelcastNotificationTrigger.java, store:sent_notifications/spring-boot-admin-sent-notifications | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:56", "has": "DEFAULT_NAME_SENT_NOTIFICATIONS_MAP"}]` |  |  |  |  |  |  |
| Health Groups Cache | entità |  | Event Store and State | Event Store and State | In-memory map caching discovered Spring Boot health groups per instance ID. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InMemoryHealthGroupsCache.java, store:memory/health_groups_cache | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InMemoryHealthGroupsCache.java:39", "has": "this.cache.put(instanceId, List.copyOf(groups))"}]` |  |  |  |  |  |  |
| Per-Instance Cookie Jar | entità |  | Event Store and State | Event Store and State | In-memory HTTP cookie store isolated per monitored instance and cleaned up upon deregistration. | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies, store:memory/per_instance_cookies | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies/JdkPerInstanceCookieStore.java:108", "has": "getCookieHandler(instanceId).put(requestUrl, headers)"}]` |  |  |  |  |  |  |
| Servlet Sample Server | applicazione |  | Sample Applications | Browser | Primary runnable Spring MVC sample packaging Admin Server, Admin Web UI, self-registering client, custom UI extension, JDBC sessions, Quartz jobs, Jolokia, and CycloneDX SBOM. | spring-boot-admin-samples/spring-boot-admin-sample-servlet, spring-boot-admin-samples/spring-boot-admin-sample-custom-ui, spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm, spring-boot-admin-samples/spring-boot-admin-sample-war | `[{"at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java:52", "has": "public static void main(String[] args)"}, {"at": "spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/pom.xml:22", "has": "<artifactId>spring-boot-admin-sample-custom-ui</artifactId>"}]` |  |  |  |  |  |  |
| Sample Authentication Filter | autenticazione |  | Sample Applications |  | Spring Security filter chain for the servlet sample supporting form login at /login, HTTP Basic for API clients, CSRF cookie tokens, and an insecure permit-all profile. | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java, spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecurityPermitAllConfig.java, spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/CustomCsrfFilter.java | `[{"at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:80", "has": "formLogin.loginPage(this.adminServer.path(\"/login\"))"}, {"at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:82", "has": ".httpBasic(Customizer.withDefaults())"}]` |  |  |  |  |  |  |
| Sample Quartz Scheduler | lavoro a orario |  | Sample Applications |  | Demo Quartz jobs configured in the servlet sample to populate the Actuator Quartz inspection view. | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/QuartzJobsConfiguration.java | `[{"at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/QuartzJobsConfiguration.java:76", "has": "withIntervalInSeconds(10).repeatForever()"}]` |  |  |  |  |  |  |
| Reactive and Clustered Sample Servers | applicazione |  | Sample Applications | Browser | Additional runnable sample servers showcasing WebFlux reactive hosting, Hazelcast clustering, MCP server integration, and Eureka/Consul/ZooKeeper discovery. | spring-boot-admin-samples/spring-boot-admin-sample-reactive, spring-boot-admin-samples/spring-boot-admin-sample-hazelcast, spring-boot-admin-samples/spring-boot-admin-sample-mcp, spring-boot-admin-samples/spring-boot-admin-sample-eureka, spring-boot-admin-samples/spring-boot-admin-sample-consul, spring-boot-admin-samples/spring-boot-admin-sample-zookeeper | `[{"at": "spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminReactiveApplication.java:48", "has": "public static void main(String[] args)"}, {"at": "spring-boot-admin-samples/spring-boot-admin-sample-mcp/src/main/java/de/codecentric/boot/admin/sample/mcp/SpringBootAdminMcpApplication.java:28", "has": "public static void main(String[] args)"}]` |  |  |  |  |  |  |
| Sample Log Files | filesystem |  | Sample Applications |  | Local log files written under target/*.log by runnable sample servers and read back through the Actuator /logfile endpoint. | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/resources/application.yml, spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/main/resources/application.yml, spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/src/main/resources/application.yml, spring-boot-admin-samples/spring-boot-admin-sample-mcp/src/main/resources/application.yml | `[{"at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/resources/application.yml:12", "has": "name: \"target/boot-admin-sample-servlet.log\""}]` |  |  |  |  |  |  |
| Operations Engineer | attore | external |  |  | Operator monitoring application health, inspecting actuator diagnostics, muting alerts, and executing runtime actions in the browser UI. |  | `[{"at": "README.md:30", "has": "operations teams monitor production"}]` |  | README.md:30, spring-boot-admin-server-ui/src/main/frontend/views/applications/index.vue:21 |  |  |  |  |
| Developer | attore | external |  |  | Developer integrating the client library, customizing UI extensions, or building, testing, and releasing Spring Boot Admin. |  | `[{"at": "README.md:30", "has": "Development teams diagnose issues"}]` |  | README.md:30, CONTRIBUTING.md:12 |  |  |  |  |
| AI Assistant Client | attore | external |  |  | External MCP client or AI agent querying registered Spring Boot applications and invoking actuator tools over POST /mcp. |  | `[{"at": "spring-boot-admin-server-mcp/pom.xml:25", "has": "Model Context Protocol"}]` |  | spring-boot-admin-server-mcp/pom.xml:25, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpServerDefaultsEnvironmentPostProcessor.java:68 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser hosting the Admin Web UI, Sample Applications UI, and Documentation Site. |  | `[{"at": "spring-boot-admin-server-ui/package.json:109", "has": "\"browserslist\""}]` |  | spring-boot-admin-server-ui/package.json:109, spring-boot-admin-e2e/playwright.config.ts:75 |  |  |  |  |
| Monitored Spring Boot Application | servizio o API | external |  |  | External Spring Boot application registered via HTTP or service discovery whose Actuator endpoints are polled and proxied. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:94", "has": ".uri(Endpoint.HEALTH)"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:94, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstanceWebProxy.java:118 | piattaforma di integrazione | monitored target exposing Actuator endpoints | HTTP registration and Actuator REST calls |  |
| Hazelcast IMDG | database | external |  |  | Optional distributed in-memory data grid backing replicated event stores, sent-notification deduplication maps, and notification filters across Admin Server clusters. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/eventstore/HazelcastEventStore.java:35", "has": "public class HazelcastEventStore"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/eventstore/HazelcastEventStore.java:35, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:74 | provider | distributed cluster state and event replication | Hazelcast IMap cluster replication | hazelcast-imdg |
| SMTP Mail Server | servizio o API | external |  |  | External SMTP relay used by MailNotifier to deliver HTML status-change emails. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MailNotifier.java:104", "has": "mailSender.send(mimeMessage)"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MailNotifier.java:104 | provider | outgoing e-mail notifications | SMTP via JavaMailSender |  |
| Slack | servizio o API | external |  |  | Slack incoming webhook receiving formatted instance status alerts. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/SlackNotifier.java:80", "has": "restTemplate.postForEntity(webhookUrl"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/SlackNotifier.java:80 | piattaforma di integrazione | chat alert notifications | incoming webhook HTTP POST | slack |
| Discord | servizio o API | external |  |  | Discord channel webhook receiving status change notifications. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/DiscordNotifier.java:80", "has": "restTemplate.postForEntity(webhookUrl"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/DiscordNotifier.java:80 | piattaforma di integrazione | chat alert notifications | webhook HTTP POST | discord |
| Telegram | servizio o API | external |  |  | Telegram Bot API endpoint delivering status alert messages to configured chats. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/TelegramNotifier.java:81", "has": "restTemplate.getForObject(buildUrl()"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/TelegramNotifier.java:81 | piattaforma di integrazione | bot alert messaging | Bot API HTTP GET | telegram |
| Pagerduty | servizio o API | external |  |  | PagerDuty Events API triggered on instance outage and resolved on recovery. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/PagerdutyNotifier.java:93", "has": "restTemplate.postForEntity(url, createPagerdutyEvent"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/PagerdutyNotifier.java:93 | piattaforma di integrazione | incident escalation and resolution | Events API HTTP POST | pagerduty |
| Opsgenie | servizio o API | external |  |  | OpsGenie Alert API creating and closing incidents for instance status transitions. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/OpsGenieNotifier.java:110", "has": "restTemplate.exchange(buildUrl(event, instance)"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/OpsGenieNotifier.java:110 | piattaforma di integrazione | on-call alert management | Alert API HTTP POST | opsgenie |
| Mattermost | servizio o API | external |  |  | Mattermost webhook endpoint receiving status alerts. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MattermostNotifier.java:74", "has": "restTemplate.postForEntity(apiUrl"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MattermostNotifier.java:74 | piattaforma di integrazione | team chat alert notifications | webhook HTTP POST | mattermost |
| Rocket.Chat | servizio o API | external |  |  | Rocket.Chat chat.postMessage API receiving status notifications. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/RocketChatNotifier.java:78", "has": "restTemplate.exchange(getUri(), HttpMethod.POST"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/RocketChatNotifier.java:78 | piattaforma di integrazione | team chat alert notifications | REST API HTTP POST | rocket-chat |
| Webex | servizio o API | external |  |  | Cisco Webex messages API receiving status notifications. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/WebexNotifier.java:100", "has": "restTemplate.postForEntity(url,"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/WebexNotifier.java:100 | piattaforma di integrazione | room alert messaging | REST API HTTP POST | webex |
| Microsoft Teams | servizio o API | external |  |  | Microsoft Teams incoming webhook receiving status change cards. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MicrosoftTeamsNotifier.java:168", "has": "this.restTemplate.postForEntity(uri"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MicrosoftTeamsNotifier.java:168 | piattaforma di integrazione | channel alert notifications | webhook HTTP POST |  |
| Additional Chat Webhook Providers | servizio o API | external |  |  | Secondary chat webhook targets supported by DingTalkNotifier, FeiShuNotifier, HipchatNotifier, and LetsChatNotifier. |  | `[{"at": "spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/DingTalkNotifier.java:71", "has": "restTemplate.postForEntity(buildUrl()"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/DingTalkNotifier.java:71, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/FeiShuNotifier.java:97, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/HipchatNotifier.java:76, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/LetsChatNotifier.java:83 | piattaforma di integrazione | additional chat alert webhooks | webhook HTTP POST |  |
| Netflix Eureka | servizio o API | external |  |  | Netflix Eureka service registry providing discovered application instances and metadata. |  | `[{"at": "spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/EurekaServiceInstanceConverter.java:41", "has": "EurekaServiceInstance"}]` |  | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/EurekaServiceInstanceConverter.java:41, spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:6 | piattaforma di integrazione | service discovery registry | Eureka REST client | netflix-eureka |
| Consul | servizio o API | external |  |  | HashiCorp Consul catalog supplying service instances to the Consul sample and Cloud Discovery Adapter. |  | `[{"at": "spring-boot-admin-samples/spring-boot-admin-sample-consul/docker-compose.yml:3", "has": "image: hashicorp/consul"}]` |  | spring-boot-admin-samples/spring-boot-admin-sample-consul/docker-compose.yml:3, spring-boot-admin-samples/spring-boot-admin-sample-consul/pom.xml:49 | piattaforma di integrazione | service discovery registry | Consul HTTP discovery API | consul |
| Apache Zookeeper | servizio o API | external |  |  | Apache ZooKeeper coordination service supplying discovered instances to the ZooKeeper sample. |  | `[{"at": "spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/docker-compose.yml:3", "has": "image: zookeeper"}]` |  | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/docker-compose.yml:3, spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/pom.xml:48 | piattaforma di integrazione | service discovery coordination | ZooKeeper client protocol | apache-zookeeper |
| Kubernetes API | servizio o API | external |  |  | Kubernetes control-plane API queried by Spring Cloud Kubernetes discovery clients and converted by KubernetesServiceInstanceConverter. |  | `[{"at": "spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/KubernetesServiceInstanceConverter.java:24", "has": "KubernetesServiceInstanceConverter"}]` |  | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/KubernetesServiceInstanceConverter.java:24, spring-boot-admin-server-cloud/pom.xml:60 | piattaforma di integrazione | cluster service discovery | Kubernetes API watch and list |  |
| Cloud Foundry Application Runtime | servizio o API | external |  |  | Cloud Foundry GoRouter and VCAP environment supplying app/instance routing headers and identity metadata. |  | `[{"at": "spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config/CloudFoundryApplicationProperties.java:26", "has": "@ConfigurationProperties(\"vcap.application\")"}]` |  | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerCloudFoundryAutoConfiguration.java:36, spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config/CloudFoundryApplicationProperties.java:26 | piattaforma di integrazione | application routing and runtime metadata | HTTP routing headers and VCAP metadata | cloud-foundry-application-runtime |
| HSQLDB | database | external |  |  | Embedded HSQLDB database backing Spring Session JDBC storage in the servlet sample application. |  | `[{"at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:77", "has": "<artifactId>hsqldb</artifactId>"}]` |  | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:77 | provider | sample HTTP session SQL storage | JDBC via Spring Session | hsqldb |
| Github Actions | servizio o API | external |  |  | CI/CD platform running Maven builds, coverage, Playwright E2E smoke tests, Semgrep scans, documentation builds, and releases. |  | `[{"at": ".github/workflows/build-feature.yml:1", "has": "name: Build Pull Request"}]` |  | .github/workflows/build-feature.yml:1, .github/workflows/e2e.yml:1, .github/workflows/release-to-maven-central.yml:1 | provider | continuous integration and release runner | workflow triggers and runner jobs | github.actions |
| GitHub | servizio o API | external |  |  | GitHub Packages Maven snapshot repository, GitHub Releases, and issue metrics API. |  | `[{"at": "pom.xml:616", "has": "https://maven.pkg.github.com/codecentric/spring-boot-admin"}]` |  | pom.xml:616, .github/workflows/build-main.yml:87, .github/workflows/release-to-maven-central.yml:117 | provider | source repository, snapshot packages, and releases | Maven deploy and GitHub API | github |
| Github Pages | servizio o API | external |  |  | Static web hosting publishing the built Docusaurus documentation site from the gh-pages branch. |  | `[{"at": ".github/workflows/build-main.yml:102", "has": "JamesIves/github-pages-deploy-action"}]` |  | .github/workflows/build-main.yml:102, .github/workflows/deploy-documentation.yml:59 | provider | static documentation hosting | gh-pages branch deployment | github.pages |
| Sonatype Central | servizio o API | external |  |  | Sonatype Central Portal receiving GPG-signed Maven release artifacts. |  | `[{"at": "pom.xml:532", "has": "<artifactId>central-publishing-maven-plugin</artifactId>"}]` |  | pom.xml:532, .github/workflows/release-to-maven-central.yml:71 | provider | Maven Central artifact publishing | Central Publishing Maven plugin | sonatype |
| Codecov | servizio o API | external |  |  | Coverage tracking service receiving JaCoCo coverage reports from main branch builds. |  | `[{"at": ".github/workflows/build-main.yml:56", "has": "codecov/codecov-action"}]` |  | .github/workflows/build-main.yml:56 | provider | code coverage reporting | CI coverage report upload | codecov |

## 4. Flows

### Form sign-in and session creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operations Engineer, Sign-in Screen, Sample Authentication Filter, HSQLDB, UI Assets and Settings Server, Applications Overview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Operations Engineer | Sign-in form submission on /login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | HSQLDB | HTTP session persisted in JDBC session store |
| shown value | Applications Overview | Authenticated applications dashboard rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | Sign-in Screen | username, password, CSRF token, and optional remember-me flag | attiva | spring-boot-admin-server-ui/src/main/frontend/login/login.vue:2 | <form class="w-5/6 md:1/2 max-w-lg" method="post"> |
| 2 | Sign-in Screen | Sample Authentication Filter | POST /login form credentials | chiama | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:80 | formLogin.loginPage(this.adminServer.path("/login")) |
| 3 | Sample Authentication Filter | HSQLDB | authenticated Spring Session JDBC record | scrive | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:69 | <artifactId>spring-session-jdbc</artifactId> |
| 4 | Sample Authentication Filter | UI Assets and Settings Server | post-login redirect to / | chiama | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:63 | setDefaultTargetUrl(this.adminServer.path("/")) |
| 5 | UI Assets and Settings Server | Applications Overview | rendered index.html shell and authenticated user settings | trasferisce | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java:114 | public String index() |

### Session sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operations Engineer, About and Custom Extension Views, Sample Authentication Filter, HSQLDB, Sign-in Screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Operations Engineer | Logout button in user dropdown menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | HSQLDB | Authenticated session invalidated |
| shown value | Sign-in Screen | Login page rendered with logout confirmation banner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | About and Custom Extension Views | click on navbar logout item | attiva | spring-boot-admin-server-ui/src/main/frontend/shell/sba-dropdown-logout-item.vue:2 | <form action="logout" class="w-full" method="post"> |
| 2 | About and Custom Extension Views | Sample Authentication Filter | POST /logout with XSRF-TOKEN parameter | chiama | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:81 | .logout((logout) -> logout.logoutUrl(this.adminServer.path("/logout"))) |
| 3 | Sample Authentication Filter | HSQLDB | session invalidation deletion | scrive | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:81 | logoutUrl(this.adminServer.path("/logout")) |
| 4 | Sample Authentication Filter | Sign-in Screen | redirect to /login?logout | trasferisce | spring-boot-admin-server-ui/src/main/frontend/login/login.vue:110 | props.param.logout !== undefined |

### Client self-registration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Monitored Spring Boot Application, Scheduled Client Registrator, Application Metadata Factory, Instance Registration and Events API, Instance and Application Registries, Instance Event Log, Instance Snapshot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Monitored Spring Boot Application | ApplicationReadyEvent and fixed-rate registration scheduler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance Event Log | Registration event appended to event store |
| state change | Instance Snapshot | Registered instance materialized in snapshot map |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitored Spring Boot Application | Scheduled Client Registrator | ApplicationReadyEvent starting periodic registration task | attiva | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java:75 | public void onApplicationReady(ApplicationReadyEvent event) |
| 2 | Application Metadata Factory | Scheduled Client Registrator | Application descriptor with service, management, health URLs, and metadata | legge | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/DefaultApplicationRegistrator.java:55 | this.applicationFactory.createApplication() |
| 3 | Scheduled Client Registrator | Instance Registration and Events API | POST /instances JSON registration payload | chiama | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RestClientRegistrationClient.java:40 | this.restClient.post() |
| 4 | Instance Registration and Events API | Instance and Application Registries | registration tagged with source http-api | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:87 | return registry.register(withSource) |
| 5 | Instance and Application Registries | Instance Event Log | InstanceRegisteredEvent or InstanceRegistrationUpdatedEvent | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/EventsourcingInstanceRepository.java:56 | this.eventStore.append(instance.getUnsavedEvents()) |
| 6 | Instance Event Log | Instance Snapshot | replayed instance lifecycle event updating snapshot projection | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java:116 | return instance.apply(event) |

### Client shutdown deregistration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Monitored Spring Boot Application, Scheduled Client Registrator, Instance Registration and Events API, Instance and Application Registries, Instance Event Log, Instance Snapshot, Per-Instance Cookie Jar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Monitored Spring Boot Application | ContextClosedEvent on client shutdown |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance Snapshot | Instance marked deregistered |
| state change | Per-Instance Cookie Jar | Instance cookie state evicted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitored Spring Boot Application | Scheduled Client Registrator | ContextClosedEvent triggering graceful deregistration | attiva | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java:89 | registrator.deregister() |
| 2 | Scheduled Client Registrator | Instance Registration and Events API | DELETE /instances/{id} request | chiama | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RestClientRegistrationClient.java:51 | this.restClient.delete().uri(adminUrl + '/' + id) |
| 3 | Instance Registration and Events API | Instance and Application Registries | deregister command for instance ID | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:148 | return registry.deregister(InstanceId.of(id)) |
| 4 | Instance and Application Registries | Instance Event Log | InstanceDeregisteredEvent | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InstanceRegistry.java:111 | Mono.just(instance.deregister()) |
| 5 | Instance Event Log | Instance Snapshot | deregistration event marking snapshot unregistered | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java:116 | return instance.apply(event) |
| 6 | Instance Event Log | Per-Instance Cookie Jar | cleanup trigger removing stored cookies for deregistered instance | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies/JdkPerInstanceCookieStore.java:116 | public void cleanupInstance(final InstanceId instanceId) |

### Live applications dashboard and SSE stream

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operations Engineer, UI Assets and Settings Server, Frontend Application Store, Applications API, Instance Snapshot, Applications Overview, Wallboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Operations Engineer | Browser navigation to /applications or /wallboard |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Applications Overview | Live application and instance status list updated |
| shown value | Wallboard | Live hexagonal wallboard status cells updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | UI Assets and Settings Server | browser GET / and GET /sba-settings.js | attiva | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java:118 | @GetMapping(path = "/sba-settings.js" |
| 2 | UI Assets and Settings Server | Frontend Application Store | bootstrapped UI settings and application store start | attiva | spring-boot-admin-server-ui/src/main/frontend/index.ts:107 | applicationStore.start() |
| 3 | Frontend Application Store | Applications API | initial GET /applications and EventSource SSE subscription | chiama | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:147 | openEventSource('applications') |
| 4 | Instance Snapshot | Applications API | registered instances grouped by application name | legge | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java:64 | return registry.getApplications() |
| 5 | Applications API | Frontend Application Store | application list JSON and real-time SSE update stream | trasferisce | spring-boot-admin-server-ui/src/main/frontend/store.ts:105 | this.updateApplications(updates) |
| 6 | Frontend Application Store | Applications Overview | reactive applications list and status counters | trasferisce | spring-boot-admin-server-ui/src/main/frontend/views/applications/index.vue:88 | <ApplicationStatusHero |
| 7 | Frontend Application Store | Wallboard | reactive application status tiles for hex-mesh wallboard | trasferisce | spring-boot-admin-server-ui/src/main/frontend/views/wallboard/index.vue:233 | path: '/wallboard' |

### Real-time event journal streaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operations Engineer, Event Journal, Frontend Application Store, Instance Registration and Events API, Instance Event Log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Operations Engineer | Navigation to /journal view |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Event Journal | Live deduplicated instance event journal displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | Event Journal | navigation to /journal | attiva | spring-boot-admin-server-ui/src/main/frontend/views/journal/index.vue:127 | await this.loadEvents() |
| 2 | Event Journal | Frontend Application Store | request for event history and SSE event stream | chiama | spring-boot-admin-server-ui/src/main/frontend/views/journal/index.vue:154 | return Instance.getEventStream() |
| 3 | Frontend Application Store | Instance Registration and Events API | GET /instances/events JSON and text/event-stream | chiama | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:102 | openEventSource('instances/events') |
| 4 | Instance Event Log | Instance Registration and Events API | historical and live InstanceEvent stream | legge | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:160 | return eventStore.findAll() |
| 5 | Instance Registration and Events API | Event Journal | deduplicated chronological lifecycle events rendered in table | trasferisce | spring-boot-admin-server-ui/src/main/frontend/views/journal/index.vue:176 | this.events = Object.freeze([incomingEvent, ...this.events]) |

### Periodic instance health polling and health group caching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Status Polling Trigger, Instance HTTP Client, Monitored Spring Boot Application, Health Groups Cache, Instance Event Log, Instance Snapshot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Status Polling Trigger | IntervalCheck periodic status polling and registration event trigger |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Health Groups Cache | Cached health groups updated for instance |
| state change | Instance Snapshot | Instance health status updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Status Polling Trigger | Instance HTTP Client | scheduled GET health request for registered instance | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:94 | .uri(Endpoint.HEALTH) |
| 2 | Instance HTTP Client | Monitored Spring Boot Application | HTTP GET to instance healthUrl | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:92 | this.instanceWebClient.instance(instance) |
| 3 | Monitored Spring Boot Application | Status Polling Trigger | Actuator health JSON payload with status and groups | trasferisce | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:128 | return StatusInfo.from(body) |
| 4 | Status Polling Trigger | Health Groups Cache | extracted health group names cached per instance ID | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:125 | extractAndCacheHealthGroups(instanceId, body) |
| 5 | Status Polling Trigger | Instance Event Log | InstanceStatusChangedEvent on status transition | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:83 | this.repository.computeIfPresent(id, (key, instance) -> this.doUpdateStatus(instance)) |
| 6 | Instance Event Log | Instance Snapshot | updated instance StatusInfo applied to snapshot | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java:116 | return instance.apply(event) |

### Actuator endpoint detection and info polling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Instance Event Log, Endpoint Detection Trigger, Info Polling Trigger, Instance HTTP Client, Monitored Spring Boot Application, Instance Snapshot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Instance Event Log | Instance status change, endpoint detection, or periodic info interval |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance Snapshot | Available actuator endpoints and /info metadata stored on instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instance Event Log | Endpoint Detection Trigger | InstanceStatusChangedEvent or registration update | attiva | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetectionTrigger.java:30 | public class EndpointDetectionTrigger |
| 2 | Endpoint Detection Trigger | Instance HTTP Client | actuator index query and fallback endpoint probes | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetector.java:55 | strategy.detectEndpoints(instance) |
| 3 | Instance HTTP Client | Monitored Spring Boot Application | HTTP GET /actuator index and /actuator/info | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdater.java:77 | .uri(Endpoint.INFO) |
| 4 | Endpoint Detection Trigger | Instance Event Log | InstanceEndpointsDetectedEvent | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetector.java:46 | repository.computeIfPresent(id, (key, instance) -> this.doDetectEndpoints(instance)) |
| 5 | Instance Event Log | Info Polling Trigger | endpoint detection or periodic info check trigger | attiva | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdateTrigger.java:38 | public class InfoUpdateTrigger |
| 6 | Info Polling Trigger | Instance HTTP Client | GET info request for online instance | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdater.java:75 | this.instanceWebClient.instance(instance) |
| 7 | Info Polling Trigger | Instance Event Log | InstanceInfoChangedEvent | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdater.java:63 | this.repository.computeIfPresent(id, (key, instance) -> this.doUpdateInfo(instance)) |
| 8 | Instance Event Log | Instance Snapshot | detected endpoints and build/info metadata applied to snapshot | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java:116 | return instance.apply(event) |

### Instance details and diagnostics inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operations Engineer, Instance Details and Health Screen, Metrics and Diagnostics Screens, Frontend Application Store, Instance Registration and Events API, Health Groups Cache, Actuator Reverse Proxy, Instance HTTP Client, Per-Instance Cookie Jar, Monitored Spring Boot Application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Operations Engineer | Navigation to instance details or diagnostics views |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Monitored Spring Boot Application | Actuator diagnostic endpoints queried |
| shown value | Instance Registration and Events API | Health groups and diagnostics responses returned to browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | Instance Details and Health Screen | open /instances/:instanceId/details | attiva | spring-boot-admin-server-ui/src/main/frontend/views/instances/details/index.vue:192 | path: 'details' |
| 2 | Operations Engineer | Metrics and Diagnostics Screens | open metrics, thread dump, heap dump, HTTP exchanges, or Jolokia views | attiva | spring-boot-admin-server-ui/src/main/frontend/views/instances/metrics/index.vue:263 | path: 'metrics' |
| 3 | Instance Details and Health Screen | Frontend Application Store | fetchCachedHealthGroups and fetchMetrics calls | chiama | spring-boot-admin-server-ui/src/main/frontend/views/instances/details/details-health.vue:232 | this.instance.fetchCachedHealthGroups() |
| 4 | Metrics and Diagnostics Screens | Frontend Application Store | fetchMetrics, fetchThreaddump, and listMBeans calls | chiama | spring-boot-admin-server-ui/src/main/frontend/views/instances/threaddump/index.vue:123 | this.instance.fetchThreaddump() |
| 5 | Frontend Application Store | Instance Registration and Events API | GET /instances/{id}/health-groups | chiama | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:237 | this.axios.get<string[]>('health-groups') |
| 6 | Health Groups Cache | Instance Registration and Events API | cached health group names for instance | legge | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:136 | this.healthGroupsCache.getGroups(instanceId) |
| 7 | Frontend Application Store | Actuator Reverse Proxy | GET/POST /instances/{id}/actuator/{metrics,threaddump,jolokia,sbom,...} | chiama | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:181 | this.axios.get(uri`actuator/metrics`) |
| 8 | Actuator Reverse Proxy | Instance HTTP Client | SSRF-validated forwarded actuator request | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstanceWebProxy.java:118 | this.instanceWebClient.instance(instance) |
| 9 | Per-Instance Cookie Jar | Instance HTTP Client | stored per-instance HTTP cookies | legge | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies/JdkPerInstanceCookieStore.java:88 | getCookieHandler(instanceId).get(requestUri, requestHeaders) |
| 10 | Instance HTTP Client | Monitored Spring Boot Application | proxied Actuator HTTP request with Basic Auth headers | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstanceWebProxy.java:128 | headersSpec.exchangeToMono(responseHandler) |

### Remote logger level configuration and live logfile tailing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operations Engineer, Loggers and Logfile Screens, Frontend Application Store, Actuator Reverse Proxy, Instance HTTP Client, Monitored Spring Boot Application, Sample Log Files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Operations Engineer | Logger level buttons and logfile viewer on /instances/:id/loggers and /logfile |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Monitored Spring Boot Application | Runtime logger threshold updated or logfile byte range streamed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | Loggers and Logfile Screens | select logger level or open logfile stream view | attiva | spring-boot-admin-server-ui/src/main/frontend/views/instances/logfile/index.vue:565 | .streamLogfile( |
| 2 | Loggers and Logfile Screens | Frontend Application Store | configureLogger or fetchLogfileRange / streamLogfile calls | chiama | spring-boot-admin-server-ui/src/main/frontend/views/instances/logfile/index.vue:646 | fetchLogfileRange( |
| 3 | Frontend Application Store | Actuator Reverse Proxy | POST actuator/loggers/{name} and Range GET actuator/logfile | chiama | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:337 | uri`actuator/loggers/${name}` |
| 4 | Actuator Reverse Proxy | Instance HTTP Client | proxied single-instance or application-wide logger/logfile request | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java:105 | this.instanceWebProxy |
| 5 | Instance HTTP Client | Monitored Spring Boot Application | Actuator /loggers POST or byte-range /logfile GET | chiama | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:435 | Range: `bytes=${start}-${end}` |
| 6 | Sample Log Files | Monitored Spring Boot Application | tailed target/*.log file bytes exposed by Actuator logfile endpoint | legge | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/resources/application.yml:12 | name: "target/boot-admin-sample-servlet.log" |

### Runtime environment override, cache eviction, and lifecycle actions

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operations Engineer, Environment and Runtime Operations Screens, Applications Overview, Frontend Application Store, Actuator Reverse Proxy, Applications API, Instance HTTP Client, Monitored Spring Boot Application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Operations Engineer | Environment manager, cache clear, refresh, restart, or shutdown buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Monitored Spring Boot Application | Remote environment, cache, or lifecycle state changed |
| state change | Applications API | Discovery refresh triggered or application unregistered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | Environment and Runtime Operations Screens | set/reset environment property, refresh context, or evict caches | attiva | spring-boot-admin-server-ui/src/main/frontend/views/instances/env/env-manager.vue:258 | target.setEnv(property.name, property.input) |
| 2 | Operations Engineer | Applications Overview | restart, shutdown, unregister, or manual refresh action | attiva | spring-boot-admin-server-ui/src/main/frontend/views/applications/ActionHandler.ts:58 | await item.shutdown() |
| 3 | Environment and Runtime Operations Screens | Frontend Application Store | setEnv, resetEnv, refreshContext, or clearCaches calls | chiama | spring-boot-admin-server-ui/src/main/frontend/views/instances/caches/index.vue:133 | this.instance.clearCaches() |
| 4 | Applications Overview | Frontend Application Store | restart, shutdown, unregister, and refreshApplications calls | chiama | spring-boot-admin-server-ui/src/main/frontend/views/applications/index.vue:370 | await Application.refreshApplications() |
| 5 | Frontend Application Store | Actuator Reverse Proxy | POST/DELETE /instances/{id}/actuator/{env,refresh,caches,restart,shutdown} or /applications/{name}/actuator/** | chiama | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:249 | this.axios.post(uri`actuator/restart`) |
| 6 | Frontend Application Store | Applications API | POST /applications refresh and DELETE /applications/{name} unregister | chiama | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:132 | return axios.post('applications') |
| 7 | Actuator Reverse Proxy | Instance HTTP Client | fan-out or single-instance mutating actuator request | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstanceWebProxy.java:90 | public Flux<InstanceResponse> forward(Flux<Instance> instances |
| 8 | Instance HTTP Client | Monitored Spring Boot Application | proxied Actuator management write operation | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstanceWebProxy.java:128 | headersSpec.exchangeToMono(responseHandler) |

### Notification mute filter creation and deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operations Engineer, Applications Overview, Frontend Application Store, Notification Filters API, Notification Dispatcher, Notification Filter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Operations Engineer | Notification mute popover on /applications |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Notification Filter | Notification suppression rule added or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | Applications Overview | mute application or instance for a selected TTL or remove existing filter | attiva | spring-boot-admin-server-ui/src/main/frontend/views/applications/index.vue:448 | NotificationFilter.addFilter(object, ttl) |
| 2 | Applications Overview | Frontend Application Store | NotificationFilter.getFilters, addFilter, and delete calls | chiama | spring-boot-admin-server-ui/src/main/frontend/views/applications/index.vue:325 | NotificationFilter.getFilters() |
| 3 | Frontend Application Store | Notification Filters API | GET/POST /notifications/filters and DELETE /notifications/filters/{id} | chiama | spring-boot-admin-server-ui/src/main/frontend/services/notification-filter.ts:78 | axios.post('notifications/filters' |
| 4 | Notification Filters API | Notification Dispatcher | addFilter or removeFilter call on FilteringNotifier | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java:67 | filteringNotifier.addFilter(filter) |
| 5 | Notification Dispatcher | Notification Filter | stored or deleted mute rule keyed by filter ID | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/FilteringNotifier.java:106 | filters.put(filter.getId(), filter) |

### Email and chat alert dispatch on status change

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Instance Event Log, Instance Snapshot, Notification Filter, Sent Notification Marker, Notification Dispatcher, SMTP Mail Server, Slack, Discord, Telegram, Pagerduty, Opsgenie, Mattermost, Rocket.Chat, Webex, Microsoft Teams, Additional Chat Webhook Providers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Instance Event Log | InstanceStatusChangedEvent emitted on status transition |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | SMTP Mail Server | HTML status alert email delivered |
| external message | Slack | Chat alert posted to Slack webhook |
| external message | Pagerduty | Incident triggered or resolved in PagerDuty |
| state change | Sent Notification Marker | Notified event version recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instance Event Log | Notification Dispatcher | InstanceStatusChangedEvent stream subscription | attiva | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/NotificationTrigger.java:45 | this.notifier.notify(event) |
| 2 | Instance Snapshot | Notification Dispatcher | instance registration and status metadata for alert formatting | legge | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MailNotifier.java:81 | super(repository) |
| 3 | Notification Filter | Notification Dispatcher | active mute rules suppressing matching events | legge | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/FilteringNotifier.java:81 | getNotificationFilters().entrySet() |
| 4 | Sent Notification Marker | Notification Dispatcher | last notified event version for cluster deduplication | legge | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/HazelcastNotificationTrigger.java:44 | this.sentNotifications.getOrDefault(event.getInstance(), -1L) |
| 5 | Notification Dispatcher | Sent Notification Marker | updated last-notified event version | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/HazelcastNotificationTrigger.java:51 | this.sentNotifications.putIfAbsent(event.getInstance(), event.getVersion()) |
| 6 | Notification Dispatcher | SMTP Mail Server | Thymeleaf HTML status-changed email via JavaMailSender | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MailNotifier.java:104 | mailSender.send(mimeMessage) |
| 7 | Notification Dispatcher | Slack | formatted Slack webhook POST payload | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/SlackNotifier.java:80 | restTemplate.postForEntity(webhookUrl, createMessage(event, instance), Void.class) |
| 8 | Notification Dispatcher | Discord | Discord webhook POST notification | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/DiscordNotifier.java:80 | restTemplate.postForEntity(webhookUrl, createDiscordNotification(event, instance), Void.class) |
| 9 | Notification Dispatcher | Telegram | Telegram Bot API message request | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/TelegramNotifier.java:81 | restTemplate.getForObject(buildUrl(), Void.class, createMessage(event, instance)) |
| 10 | Notification Dispatcher | Pagerduty | PagerDuty trigger or resolve incident payload | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/PagerdutyNotifier.java:93 | restTemplate.postForEntity(url, createPagerdutyEvent(event, instance), Void.class) |
| 11 | Notification Dispatcher | Opsgenie | OpsGenie create or close alert request | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/OpsGenieNotifier.java:110 | restTemplate.exchange(buildUrl(event, instance), HttpMethod.POST |
| 12 | Notification Dispatcher | Mattermost | Mattermost incoming webhook POST payload | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MattermostNotifier.java:74 | restTemplate.postForEntity(apiUrl, createMessage(event, instance), Void.class) |
| 13 | Notification Dispatcher | Rocket.Chat | Rocket.Chat message POST payload | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/RocketChatNotifier.java:78 | restTemplate.exchange(getUri(), HttpMethod.POST |
| 14 | Notification Dispatcher | Webex | Webex room message POST payload | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/WebexNotifier.java:100 | restTemplate.postForEntity(url, |
| 15 | Notification Dispatcher | Microsoft Teams | Microsoft Teams webhook card POST payload | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MicrosoftTeamsNotifier.java:168 | this.restTemplate.postForEntity(uri, new HttpEntity<Object>(message, headers), Void.class) |
| 16 | Notification Dispatcher | Additional Chat Webhook Providers | DingTalk, FeiShu, HipChat, or Let's Chat webhook payload | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/FeiShuNotifier.java:97 | this.restTemplate.postForEntity(this.webhookUrl |

### Spring Cloud service discovery synchronization

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Netflix Eureka, Consul, Apache Zookeeper, Kubernetes API, Discovery Event Listener, Service Instance Converters, Instance and Application Registries, Instance Event Log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Netflix Eureka | DiscoveryClient heartbeat, startup, or manual refresh |
| messaggio | Consul | Consul catalog discovery poll |
| messaggio | Apache Zookeeper | ZooKeeper discovery update |
| messaggio | Kubernetes API | Kubernetes endpoints discovery event |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance Event Log | Discovered instances registered and stale discovery instances removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Netflix Eureka | Discovery Event Listener | Eureka service catalog and HeartbeatEvent updates | legge | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:132 | Flux.fromIterable(discoveryClient.getServices()) |
| 2 | Consul | Discovery Event Listener | Consul discovered service instances | legge | spring-boot-admin-samples/spring-boot-admin-sample-consul/src/main/resources/application.yml:21 | discovery: |
| 3 | Apache Zookeeper | Discovery Event Listener | ZooKeeper discovered service instances | legge | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/src/main/resources/application.yml:8 | connect-string: localhost:2181 |
| 4 | Kubernetes API | Discovery Event Listener | Kubernetes cluster service endpoints | legge | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/KubernetesServiceInstanceConverter.java:24 | public class KubernetesServiceInstanceConverter |
| 5 | Discovery Event Listener | Service Instance Converters | ServiceInstance metadata conversion to Registration | chiama | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:179 | converter.convert(instance).toBuilder().source(SOURCE).build() |
| 6 | Discovery Event Listener | Instance and Application Registries | converted discovery Registration and stale instance deregistration | chiama | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:181 | return registry.register(registration) |
| 7 | Instance and Application Registries | Instance Event Log | registered or deregistered discovery instance events | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InstanceRegistry.java:75 | Mono.just(instance.register(registration)) |

### Cloud Foundry routing and instance identification

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Cloud Foundry Application Runtime, Application Metadata Factory, Scheduled Client Registrator, Instance Registration and Events API, Instance and Application Registries, Instance HTTP Client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Cloud Foundry Application Runtime | VCAP_APPLICATION environment detected on client or server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Cloud Foundry Application Runtime | Actuator calls routed to specific Cloud Foundry container instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cloud Foundry Application Runtime | Application Metadata Factory | VCAP_APPLICATION application ID, URIs, and instance index | legge | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config/CloudFoundryApplicationProperties.java:26 | @ConfigurationProperties("vcap.application") |
| 2 | Application Metadata Factory | Scheduled Client Registrator | registration metadata containing applicationId and instanceId | trasferisce | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/DefaultApplicationRegistrator.java:55 | this.applicationFactory.createApplication() |
| 3 | Scheduled Client Registrator | Instance Registration and Events API | POST /instances carrying Cloud Foundry metadata | chiama | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RestClientRegistrationClient.java:40 | this.restClient.post() |
| 4 | Instance Registration and Events API | Instance and Application Registries | CloudFoundryInstanceIdGenerator instance ID assignment | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerCloudFoundryAutoConfiguration.java:36 | public class AdminServerCloudFoundryAutoConfiguration |
| 5 | Instance and Application Registries | Instance HTTP Client | Cloud Foundry instance metadata for X-CF-APP-INSTANCE header | legge | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/CloudFoundryHttpHeaderProvider.java:34 | instance.getRegistration().getMetadata().get("applicationId") |
| 6 | Instance HTTP Client | Cloud Foundry Application Runtime | GoRouter request pinned to target app instance via X-CF-APP-INSTANCE | chiama | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/CloudFoundryHttpHeaderProvider.java:39 | headers.set("X-CF-APP-INSTANCE", applicationId + ":" + instanceId) |

### AI assistant inspection and control via MCP server

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | AI Assistant Client, MCP Streamable HTTP Endpoint, MCP Read-Only Diagnostic Tools, MCP Runtime Control Tools, Instance Snapshot, Instance HTTP Client, Monitored Spring Boot Application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | AI Assistant Client | MCP Streamable HTTP JSON-RPC call to POST /mcp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Monitored Spring Boot Application | Actuator diagnostics read or runtime operation executed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI Assistant Client | MCP Streamable HTTP Endpoint | JSON-RPC 2.0 initialize, tools/list, and tools/call over POST /mcp | chiama | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpServerDefaultsEnvironmentPostProcessor.java:112 | DEFAULT_SERVER_PROTOCOL = "streamable" |
| 2 | MCP Streamable HTTP Endpoint | MCP Read-Only Diagnostic Tools | tool invocation for list-applications, health, metrics, env, logs, beans, caches, thread-dump, or HTTP exchanges | chiama | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ApplicationTools.java:58 | public Mono<String> listApplications() |
| 3 | MCP Streamable HTTP Endpoint | MCP Runtime Control Tools | tool invocation for set-logger-level, restart-application, or refresh-configuration | chiama | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java:117 | public Mono<String> setLoggerLevel( |
| 4 | Instance Snapshot | MCP Read-Only Diagnostic Tools | resolved registered Instance records by name or ID | legge | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ActuatorClient.java:89 | this.instanceRepository.findByName(applicationName) |
| 5 | MCP Read-Only Diagnostic Tools | Instance HTTP Client | ActuatorClient GET query against target managementUrl | chiama | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ActuatorClient.java:113 | fetch(instance, url, log, label + " for " + applicationName) |
| 6 | MCP Runtime Control Tools | Instance HTTP Client | ActuatorClient POST for logger level, restart, or refresh | chiama | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ActuatorClient.java:188 | public Mono<String> post(Instance instance, String url, String jsonBody |
| 7 | Instance HTTP Client | Monitored Spring Boot Application | Actuator REST GET or POST request | chiama | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ActuatorClient.java:112 | instance.getRegistration().getManagementUrl() + urlSuffix |

### Browser MCP tool catalog inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operations Engineer, MCP Inspector, MCP Streamable HTTP Endpoint, MCP Read-Only Diagnostic Tools, MCP Runtime Control Tools |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Operations Engineer | Browser navigation to /mcp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | MCP Inspector | Categorized list of active MCP tools and parameter schemas displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operations Engineer | MCP Inspector | navigation to /mcp view | attiva | spring-boot-admin-server-ui/src/main/frontend/views/mcp/McpView.vue:16 | tools.value = await McpService.fetchTools() |
| 2 | MCP Inspector | MCP Streamable HTTP Endpoint | POST /mcp initialize and tools/list JSON-RPC requests | chiama | spring-boot-admin-server-ui/src/main/frontend/views/mcp/mcp.service.ts:60 | const toolsRes = await fetch('/mcp' |
| 3 | MCP Streamable HTTP Endpoint | MCP Read-Only Diagnostic Tools | registered read-only @McpTool metadata enumeration | usa | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java:76 | public ApplicationTools applicationTools( |
| 4 | MCP Streamable HTTP Endpoint | MCP Runtime Control Tools | registered control @McpTool metadata enumeration | usa | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java:132 | public OperationsTools operationsTools( |
| 5 | MCP Streamable HTTP Endpoint | MCP Inspector | JSON or SSE tool catalog rendered by category | trasferisce | spring-boot-admin-server-ui/src/main/frontend/views/mcp/mcp.service.ts:77 | return rawTools.map(McpService.mapTool) |

### Hazelcast cluster state replication and alert deduplication

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, dati |
| nodes | Instance Event Log, Sent Notification Marker, Notification Filter, Hazelcast IMDG, Instance Snapshot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Instance Event Log | Instance event appended on any Admin Server cluster member |
| cambio di un dato | Sent Notification Marker | Cluster node claims notification version |
| cambio di un dato | Notification Filter | Mute rule created or removed on a cluster member |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Hazelcast IMDG | Cluster-wide event log, notification markers, and filters synchronized |
| state change | Instance Snapshot | Peer nodes update in-memory snapshots from Hazelcast entry events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instance Event Log | Hazelcast IMDG | replicated IMap spring-boot-admin-event-store entries | stessa informazione | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:74 | IMap<InstanceId, List<InstanceEvent>> map = hazelcastInstance.getMap(nameEventStoreMap) |
| 2 | Hazelcast IMDG | Instance Snapshot | EntryAdapter listener publishing peer events to local snapshot projections | scrive | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/eventstore/HazelcastEventStore.java:73 | HazelcastEventStore.this.publish(newEvents) |
| 3 | Sent Notification Marker | Hazelcast IMDG | replicated IMap spring-boot-admin-sent-notifications versions | stessa informazione | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:108 | return hazelcastInstance.getMap(nameSentNotificationsMap) |
| 4 | Notification Filter | Hazelcast IMDG | replicated IMap spring-boot-admin-notification-filters rules | stessa informazione | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:134 | return hazelcastInstance.getMap(nameNotificationFiltersMap) |

### Custom UI extension loading and Quartz demo scheduling

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Servlet Sample Server, UI Assets and Settings Server, About and Custom Extension Views, Sample Quartz Scheduler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Sample Quartz Scheduler | Quartz 10s, hourly, and daily 03:00 UTC demo schedules |
| avvio di un processo | Servlet Sample Server | Servlet sample startup scanning custom UI classpath resources |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | About and Custom Extension Views | Custom UMD Vue extension routes registered in Admin Web UI |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Servlet Sample Server | UI Assets and Settings Server | classpath META-INF/spring-boot-admin-server-ui/extensions/custom bundle and routes.txt | usa | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/pom.xml:88 | META-INF/spring-boot-admin-server-ui/extensions/custom |
| 2 | UI Assets and Settings Server | About and Custom Extension Views | jsExtensions and cssExtensions URLs injected into sba-settings.js and loaded via script tags | trasferisce | spring-boot-admin-server-ui/src/main/frontend/index.ts:72 | script.src = `extensions/${extension.resourcePath}` |
| 3 | Sample Quartz Scheduler | Servlet Sample Server | demo simple and cron Quartz triggers registered in servlet sample context | attiva | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/QuartzJobsConfiguration.java:90 | CronScheduleBuilder.cronSchedule("0 0 3 * * ?") |

### Continuous integration, Playwright E2E verification, and Maven Central release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Build and Release Pipeline, End-to-End Test Suite, Servlet Sample Server, Documentation Site, Codecov, Sonatype Central, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | Pull request, push to master, or release workflow dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Servlet Sample Server | E2E smoke suite passes against packaged servlet sample |
| external message | Codecov | Code coverage uploaded |
| external message | Sonatype Central | Release artifacts published to Maven Central |
| external message | Github Pages | Versioned documentation published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | pull request push or workflow_dispatch release trigger | attiva | .github/workflows/release-to-maven-central.yml:4 | workflow_dispatch: |
| 2 | GitHub | Github Actions | PR, branch push, and manual release workflow events | attiva | .github/workflows/build-feature.yml:4 | pull_request: |
| 3 | Github Actions | Build and Release Pipeline | Maven wrapper build, Vitest/JUnit tests, JaCoCo coverage, and site generation | chiama | .github/workflows/build-feature.yml:52 | ./mvnw -B --no-transfer-progress install -P coverage |
| 4 | Build and Release Pipeline | End-to-End Test Suite | packaged servlet sample JAR and Playwright npm test invocation | chiama | .github/workflows/e2e.yml:61 | run: npm test |
| 5 | End-to-End Test Suite | Servlet Sample Server | Chromium browser smoke tests against insecure (18765) and secure /admin (18766) processes | chiama | spring-boot-admin-e2e/playwright.config.ts:112 | command: startCommand(name) |
| 6 | Build and Release Pipeline | Codecov | JaCoCo XML coverage upload from main branch build | trasferisce | .github/workflows/build-main.yml:56 | codecov/codecov-action |
| 7 | Build and Release Pipeline | GitHub | SNAPSHOT Maven deploy to GitHub Packages and GitHub Release tag creation | trasferisce | .github/workflows/build-main.yml:87 | ./mvnw -B deploy --no-transfer-progress -DskipTests |
| 8 | Build and Release Pipeline | Sonatype Central | GPG-signed Maven artifacts published via central-deploy profile | trasferisce | .github/workflows/release-to-maven-central.yml:71 | ./mvnw -B deploy --no-transfer-progress -P central-deploy -DskipTests |
| 9 | Build and Release Pipeline | Documentation Site | Maven site lifecycle running Docusaurus build:prod | chiama | .github/workflows/build-main.yml:99 | ./mvnw -B --no-transfer-progress site |
| 10 | Documentation Site | Github Pages | generated static site deployed to gh-pages branch | trasferisce | .github/workflows/build-main.yml:104 | branch: gh-pages |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| maven-module | . | pom.xml |
| maven-module | spring-boot-admin-build | spring-boot-admin-build/pom.xml |
| maven-module | spring-boot-admin-dependencies | spring-boot-admin-dependencies/pom.xml |
| maven-module | spring-boot-admin-server | spring-boot-admin-server/pom.xml |
| maven-module | spring-boot-admin-server-ui | spring-boot-admin-server-ui/pom.xml |
| npm-package | spring-boot-admin-server-ui | spring-boot-admin-server-ui/package.json |
| maven-module | spring-boot-admin-server-cloud | spring-boot-admin-server-cloud/pom.xml |
| maven-module | spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/pom.xml |
| maven-module | spring-boot-admin-client | spring-boot-admin-client/pom.xml |
| maven-module | spring-boot-admin-starter-server | spring-boot-admin-starter-server/pom.xml |
| maven-module | spring-boot-admin-starter-server-mcp | spring-boot-admin-starter-server-mcp/pom.xml |
| maven-module | spring-boot-admin-starter-client | spring-boot-admin-starter-client/pom.xml |
| maven-module | spring-boot-admin-docs | spring-boot-admin-docs/pom.xml |
| npm-package | spring-boot-admin-docs/src/site | spring-boot-admin-docs/src/site/package.json |
| npm-package | spring-boot-admin-e2e | spring-boot-admin-e2e/package.json |
| maven-module | spring-boot-admin-samples | spring-boot-admin-samples/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/pom.xml |
| npm-package | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-servlet | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-reactive | spring-boot-admin-samples/spring-boot-admin-sample-reactive/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-war | spring-boot-admin-samples/spring-boot-admin-sample-war/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-mcp | spring-boot-admin-samples/spring-boot-admin-sample-mcp/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-eureka | spring-boot-admin-samples/spring-boot-admin-sample-eureka/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-consul | spring-boot-admin-samples/spring-boot-admin-sample-consul/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/pom.xml |
| maven-module | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/pom.xml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| de.codecentric:spring-boot-admin | support | workspace |  | no | . | maven | pom.xml |  | xml, shell, batchfile, yaml, markdown, json | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}, {"tool": "maven", "version": "3.9", "declared_in": "pom.xml"}, {"tool": "maven", "version": "3.10.2", "declared_in": ".mvn/wrapper/maven-wrapper.properties"}, {"tool": "node", "version": "v26.13.1", "declared_in": "pom.xml"}, {"tool": "npm", "version": "12.2.3", "declared_in": "pom.xml"}]` | maven, maven-wrapper, checkstyle, spring-javaformat, jacoco, frontend-maven-plugin, flatten-maven-plugin | Maven aggregator of Spring Boot Admin: lists the modules and holds the shared build, formatting and release configuration. |
| de.codecentric:spring-boot-admin-build | support | workspace |  | no | spring-boot-admin-build | maven | spring-boot-admin-build/pom.xml |  | xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | maven, spring-boot, spring-cloud | Maven parent of the Spring Boot Admin modules with the shared plugin and dependency management. |
| de.codecentric:spring-boot-admin-dependencies | support | config |  | no | spring-boot-admin-dependencies | maven | spring-boot-admin-dependencies/pom.xml |  | xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | maven, bom | Bill of materials that pins the versions of the Spring Boot Admin artifacts. |
| de.codecentric:spring-boot-admin-server | module | library |  | no | spring-boot-admin-server | maven | spring-boot-admin-server/pom.xml |  | java, html, json, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-webflux, spring-webmvc, spring-actuator, thymeleaf, project-reactor, hazelcast, spring-mail, httpclient5, lombok, junit, wiremock, testcontainers | The Spring Boot Admin server library: instance registry, status polling, event store, notifiers and the REST API that an application enables with @EnableAdminServer. |
| de.codecentric:spring-boot-admin-server-ui | module | library |  | no | spring-boot-admin-server-ui | maven | spring-boot-admin-server-ui/pom.xml |  | java, xml, yaml, html | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}, {"tool": "node", "version": "v26.13.1", "declared_in": "pom.xml"}, {"tool": "npm", "version": "12.2.3", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-webmvc, spring-webflux, thymeleaf, frontend-maven-plugin, lombok, junit | Jar that packages the admin web UI and its Spring configuration (templates, resources, UI extensions) into the admin server. |
| spring-boot-admin-server-ui | module | app | web | yes | spring-boot-admin-server-ui | npm | spring-boot-admin-server-ui/package.json | spring-boot-admin-server-ui/package-lock.json | typescript, vue, javascript, css, html, json, tsx, jsx | `[{"tool": "node", "version": "26.13.1", "declared_in": "spring-boot-admin-server-ui/.nvmrc"}, {"tool": "node", "version": "26.13.1", "declared_in": "spring-boot-admin-server-ui/package.json"}, {"tool": "npm", "version": "12.2.3", "declared_in": "spring-boot-admin-server-ui/package.json"}]` | typescript, vue3, vue-router, vue-i18n, vite, vitest, primevue, tailwind, rxjs, axios, d3, chart.js, storybook, msw, eslint, prettier | The Vue 3 single-page admin UI that shows the registered applications, their health, metrics, logs and actuator endpoints. |
| de.codecentric:spring-boot-admin-server-cloud | module | library |  | no | spring-boot-admin-server-cloud | maven | spring-boot-admin-server-cloud/pom.xml |  | java, json, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-cloud, spring-cloud-netflix-eureka, spring-cloud-kubernetes, project-reactor, junit | Spring Cloud discovery support for the admin server: registers instances found through a DiscoveryClient (Eureka, Consul, Kubernetes). |
| de.codecentric:spring-boot-admin-server-mcp | module | library |  | no | spring-boot-admin-server-mcp | maven | spring-boot-admin-server-mcp/pom.xml |  | java, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-ai, mcp, spring-webflux, project-reactor, lombok, junit, wiremock | Model Context Protocol server for the admin server that exposes registered instances and their health as MCP tools. |
| de.codecentric:spring-boot-admin-client | module | library |  | no | spring-boot-admin-client | maven | spring-boot-admin-client/pom.xml |  | java, json, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-actuator, spring-restclient, spring-webmvc, spring-webflux, lombok, junit, wiremock | Client library that registers a Spring Boot application with the admin server. |
| de.codecentric:spring-boot-admin-starter-server | support | config |  | no | spring-boot-admin-starter-server | maven | spring-boot-admin-starter-server/pom.xml |  | xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | maven, spring-boot-starter | Starter POM that pulls in the admin server and its UI, with no code of its own. |
| de.codecentric:spring-boot-admin-starter-server-mcp | support | config |  | no | spring-boot-admin-starter-server-mcp | maven | spring-boot-admin-starter-server-mcp/pom.xml |  | xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | maven, spring-boot-starter, spring-ai, mcp | Starter POM that pulls in the admin MCP server, with no code of its own. |
| de.codecentric:spring-boot-admin-starter-client | support | config |  | no | spring-boot-admin-starter-client | maven | spring-boot-admin-starter-client/pom.xml |  | xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | maven, spring-boot-starter | Starter POM that pulls in the admin client, with no code of its own. |
| de.codecentric:spring-boot-admin-docs | support | docs |  | no | spring-boot-admin-docs | maven | spring-boot-admin-docs/pom.xml |  | xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}, {"tool": "node", "version": "v26.13.1", "declared_in": "pom.xml"}, {"tool": "npm", "version": "12.2.3", "declared_in": "pom.xml"}]` | maven, frontend-maven-plugin, spring-configuration-property-documenter | Maven module that builds the documentation site and the configuration property reference. |
| site | support | docs |  | no | spring-boot-admin-docs/src/site | npm | spring-boot-admin-docs/src/site/package.json | spring-boot-admin-docs/src/site/package-lock.json | typescript, tsx, javascript, css, markdown, mdx, html, json |  | docusaurus, react, typescript, mdx, mermaid, dotenv | The Docusaurus documentation site of Spring Boot Admin. |
| spring-boot-admin-e2e | support | test |  | no | spring-boot-admin-e2e | npm | spring-boot-admin-e2e/package.json | spring-boot-admin-e2e/package-lock.json | typescript, json, markdown |  | playwright, typescript, prettier | Playwright end-to-end smoke tests of the admin UI and server, run against the packaged servlet sample. |
| de.codecentric:spring-boot-admin-samples | support | workspace |  | no | spring-boot-admin-samples | maven | spring-boot-admin-samples/pom.xml |  | xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | maven | Maven parent of the sample applications. |
| de.codecentric:spring-boot-admin-sample-custom-ui | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | maven | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/pom.xml |  | xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}, {"tool": "node", "version": "v26.13.1", "declared_in": "pom.xml"}, {"tool": "npm", "version": "12.2.3", "declared_in": "pom.xml"}]` | maven, frontend-maven-plugin | Sample jar that packages a custom UI extension for the admin server. |
| spring-boot-admin-sample-custom-ui | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | npm | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package-lock.json | vue, javascript, css, json |  | vue3, vite | Vue sources of the sample custom UI extension, built with Vite. |
| de.codecentric:spring-boot-admin-sample-servlet | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-servlet | maven | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml |  | java, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-webmvc, spring-security, spring-session-jdbc, spring-cloud-config, spring-mail, quartz, hsqldb, jolokia, cyclonedx, junit | Sample servlet application that runs the admin server with security, notifications and a client registered to itself. |
| de.codecentric:spring-boot-admin-sample-reactive | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-reactive | maven | spring-boot-admin-samples/spring-boot-admin-sample-reactive/pom.xml |  | java, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-webflux, spring-security, junit | Sample WebFlux application that runs the admin server. |
| de.codecentric:spring-boot-admin-sample-war | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-war | maven | spring-boot-admin-samples/spring-boot-admin-sample-war/pom.xml |  | java, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-webmvc, spring-security, tomcat, war | Sample admin server packaged as a war for a servlet container. |
| de.codecentric:spring-boot-admin-sample-hazelcast | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast | maven | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/pom.xml |  | java, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-webmvc, spring-security, hazelcast, junit | Sample admin server clustered with Hazelcast. |
| de.codecentric:spring-boot-admin-sample-mcp | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-mcp | maven | spring-boot-admin-samples/spring-boot-admin-sample-mcp/pom.xml |  | java, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-ai, mcp, spring-cloud | Sample admin server with the MCP server alongside the web UI. |
| de.codecentric:spring-boot-admin-sample-eureka | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-eureka | maven | spring-boot-admin-samples/spring-boot-admin-sample-eureka/pom.xml |  | java, yaml, xml, dockerfile | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}, {"tool": "java", "version": "25", "declared_in": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/docker/Dockerfile"}]` | java, maven, spring-boot, spring-webmvc, spring-security, spring-cloud-netflix-eureka, docker, docker-compose, junit | Sample admin server that discovers applications through Eureka. |
| de.codecentric:spring-boot-admin-sample-consul | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-consul | maven | spring-boot-admin-samples/spring-boot-admin-sample-consul/pom.xml |  | java, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-webmvc, spring-security, spring-cloud-consul, docker-compose, junit | Sample admin server that discovers applications through Consul. |
| de.codecentric:spring-boot-admin-sample-zookeeper | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper | maven | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/pom.xml |  | java, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, spring-webmvc, spring-security, spring-cloud-zookeeper, docker-compose, junit | Sample admin server that discovers applications through ZooKeeper. |
| de.codecentric:spring-boot-admin-sample-servlet-graalvm | support | example |  | no | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm | maven | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/pom.xml |  | java, yaml, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | java, maven, spring-boot, graalvm-native-image, lombok | Sample servlet admin server built as a GraalVM native image. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| workspace-member | de.codecentric:spring-boot-admin-dependencies | de.codecentric:spring-boot-admin | spring-boot-admin-dependencies/pom.xml:29 | maven-parent |
| workspace-member | de.codecentric:spring-boot-admin-build | de.codecentric:spring-boot-admin-dependencies | spring-boot-admin-build/pom.xml:29 | maven-parent |
| workspace-member | de.codecentric:spring-boot-admin-server | de.codecentric:spring-boot-admin-build | spring-boot-admin-server/pom.xml:27 | maven-parent |
| workspace-member | de.codecentric:spring-boot-admin-server-ui | de.codecentric:spring-boot-admin-build | spring-boot-admin-server-ui/pom.xml:27 | maven-parent |
| dependency | de.codecentric:spring-boot-admin-server-ui | de.codecentric:spring-boot-admin-server | spring-boot-admin-server-ui/pom.xml:48 | maven-dependency |
| embeds | de.codecentric:spring-boot-admin-server-ui | spring-boot-admin-server-ui | spring-boot-admin-server-ui/pom.xml:224 | frontend-maven-plugin-build |
| workspace-member | de.codecentric:spring-boot-admin-server-cloud | de.codecentric:spring-boot-admin-build | spring-boot-admin-server-cloud/pom.xml:27 | maven-parent |
| dependency | de.codecentric:spring-boot-admin-server-cloud | de.codecentric:spring-boot-admin-server | spring-boot-admin-server-cloud/pom.xml:37 | maven-dependency |
| workspace-member | de.codecentric:spring-boot-admin-server-mcp | de.codecentric:spring-boot-admin-build | spring-boot-admin-server-mcp/pom.xml:27 | maven-parent |
| dependency | de.codecentric:spring-boot-admin-server-mcp | de.codecentric:spring-boot-admin-server | spring-boot-admin-server-mcp/pom.xml:49 | maven-dependency |
| workspace-member | de.codecentric:spring-boot-admin-client | de.codecentric:spring-boot-admin-build | spring-boot-admin-client/pom.xml:27 | maven-parent |
| dependency | de.codecentric:spring-boot-admin-starter-server | de.codecentric:spring-boot-admin-server | spring-boot-admin-starter-server/pom.xml:37 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-starter-server | de.codecentric:spring-boot-admin-server-ui | spring-boot-admin-starter-server/pom.xml:41 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-starter-server | de.codecentric:spring-boot-admin-server-cloud | spring-boot-admin-starter-server/pom.xml:56 | maven-profile-dependency |
| dependency | de.codecentric:spring-boot-admin-starter-server-mcp | de.codecentric:spring-boot-admin-server | spring-boot-admin-starter-server-mcp/pom.xml:37 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-starter-server-mcp | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-starter-server-mcp/pom.xml:41 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-starter-client | de.codecentric:spring-boot-admin-client | spring-boot-admin-starter-client/pom.xml:36 | maven-dependency |
| embeds | de.codecentric:spring-boot-admin-docs | site | spring-boot-admin-docs/pom.xml:42 | frontend-maven-plugin-build |
| embeds | de.codecentric:spring-boot-admin-sample-custom-ui | spring-boot-admin-sample-custom-ui | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/pom.xml:41 | frontend-maven-plugin-build |
| dependency | de.codecentric:spring-boot-admin-sample-servlet | de.codecentric:spring-boot-admin-starter-server | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:41 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-servlet | de.codecentric:spring-boot-admin-starter-client | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:61 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-servlet | de.codecentric:spring-boot-admin-sample-custom-ui | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:37 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-reactive | de.codecentric:spring-boot-admin-starter-server | spring-boot-admin-samples/spring-boot-admin-sample-reactive/pom.xml:37 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-reactive | de.codecentric:spring-boot-admin-starter-client | spring-boot-admin-samples/spring-boot-admin-sample-reactive/pom.xml:45 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-war | de.codecentric:spring-boot-admin-server | spring-boot-admin-samples/spring-boot-admin-sample-war/pom.xml:56 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-war | de.codecentric:spring-boot-admin-server-ui | spring-boot-admin-samples/spring-boot-admin-sample-war/pom.xml:60 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-war | de.codecentric:spring-boot-admin-starter-client | spring-boot-admin-samples/spring-boot-admin-sample-war/pom.xml:52 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-hazelcast | de.codecentric:spring-boot-admin-starter-server | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/pom.xml:45 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-hazelcast | de.codecentric:spring-boot-admin-starter-client | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/pom.xml:49 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-mcp | de.codecentric:spring-boot-admin-starter-server-mcp | spring-boot-admin-samples/spring-boot-admin-sample-mcp/pom.xml:50 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-mcp | de.codecentric:spring-boot-admin-starter-server | spring-boot-admin-samples/spring-boot-admin-sample-mcp/pom.xml:55 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-mcp | de.codecentric:spring-boot-admin-starter-client | spring-boot-admin-samples/spring-boot-admin-sample-mcp/pom.xml:60 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-eureka | de.codecentric:spring-boot-admin-starter-server | spring-boot-admin-samples/spring-boot-admin-sample-eureka/pom.xml:37 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-consul | de.codecentric:spring-boot-admin-starter-server | spring-boot-admin-samples/spring-boot-admin-sample-consul/pom.xml:45 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-zookeeper | de.codecentric:spring-boot-admin-starter-server | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/pom.xml:44 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-servlet-graalvm | de.codecentric:spring-boot-admin-starter-server | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/pom.xml:44 | maven-dependency |
| dependency | de.codecentric:spring-boot-admin-sample-servlet-graalvm | de.codecentric:spring-boot-admin-starter-client | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/pom.xml:48 | maven-dependency |
| tests | spring-boot-admin-e2e | de.codecentric:spring-boot-admin-sample-servlet | spring-boot-admin-e2e/playwright.config.ts:11 | e2e-target |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| database | spring-boot-admin-server/pom.xml:87, spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/pom.xml:57 | hazelcast-imdg | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/eventstore/HazelcastEventStore.java::HazelcastEventStore, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java::AdminServerHazelcastAutoConfiguration |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:221 | slack | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/SlackNotifier.java::SlackNotifier |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:332 | discord | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/DiscordNotifier.java::DiscordNotifier |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:316 | telegram | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/TelegramNotifier.java::TelegramNotifier |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:268 | pagerduty | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/PagerdutyNotifier.java::PagerdutyNotifier |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:284 | opsgenie | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/OpsGenieNotifier.java::OpsGenieNotifier |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:236 | mattermost | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MattermostNotifier.java::MattermostNotifier |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:363 | rocket-chat | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/RocketChatNotifier.java::RocketChatNotifier |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerNotifierAutoConfiguration.java:394 | webex | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/WebexNotifier.java::WebexNotifier |
| servizio o API | spring-boot-admin-server-cloud/pom.xml:48, spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:6 | netflix-eureka | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/EurekaServiceInstanceConverter.java::EurekaServiceInstanceConverter |
| servizio o API | spring-boot-admin-samples/spring-boot-admin-sample-consul/pom.xml:49, spring-boot-admin-samples/spring-boot-admin-sample-consul/docker-compose.yml:3 | consul | spring-boot-admin-samples/spring-boot-admin-sample-consul/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminConsulApplication.java::SpringBootAdminConsulApplication |
| servizio o API | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/pom.xml:48, spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/docker-compose.yml:3 | apache-zookeeper | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminZookeeperApplication.java::SpringBootAdminZookeeperApplication |
| servizio o API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerCloudFoundryAutoConfiguration.java:36 | cloud-foundry-application-runtime | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config/CloudFoundryApplicationProperties.java::CloudFoundryApplicationProperties |
| database | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:77 | hsqldb | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml |
| servizio o API | .github/workflows/build-feature.yml:1 | github.actions | .github/workflows/build-feature.yml, .github/workflows/build-main.yml, .github/workflows/e2e.yml, .github/workflows/release-to-maven-central.yml |
| servizio o API | pom.xml:616 | github | .github/workflows/build-main.yml, .github/workflows/release-to-maven-central.yml |
| servizio o API | .github/workflows/build-main.yml:104 | github.pages | .github/workflows/build-main.yml, .github/workflows/deploy-documentation.yml |
| servizio o API | pom.xml:532 | sonatype | .github/workflows/release-to-maven-central.yml |
| servizio o API | .github/workflows/build-main.yml:56 | codecov | .github/workflows/build-main.yml |

## 9. Entry points

### route

| module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- |
| de.codecentric:spring-boot-admin-server | POST | /instances | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.register | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:82 |  |
| de.codecentric:spring-boot-admin-server | GET | /instances | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.instances | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:98 |  |
| de.codecentric:spring-boot-admin-server | GET | /instances | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.instances | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:107 |  |
| de.codecentric:spring-boot-admin-server | GET | /instances/{id} | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.instance | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:118 |  |
| de.codecentric:spring-boot-admin-server | GET | /instances/{id} | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.instanceStream | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:179 |  |
| de.codecentric:spring-boot-admin-server | GET | /instances/{id}/health-groups | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.healthGroups | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:132 |  |
| de.codecentric:spring-boot-admin-server | DELETE | /instances/{id} | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.unregister | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:145 |  |
| de.codecentric:spring-boot-admin-server | GET | /instances/events | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.events | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:158 |  |
| de.codecentric:spring-boot-admin-server | GET | /instances/events | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.eventStream | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java:168 |  |
| de.codecentric:spring-boot-admin-server | GET | /applications | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.applications | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java:62 |  |
| de.codecentric:spring-boot-admin-server | POST | /applications | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.refreshApplications | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java:67 |  |
| de.codecentric:spring-boot-admin-server | GET | /applications/{name} | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.application | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java:72 |  |
| de.codecentric:spring-boot-admin-server | GET | /applications | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.applicationsStream | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java:77 |  |
| de.codecentric:spring-boot-admin-server | DELETE | /applications/{name} | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.unregister | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java:84 |  |
| de.codecentric:spring-boot-admin-server | GET | /notifications/filters | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java::NotificationFilterController.getFilters | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java:56 |  |
| de.codecentric:spring-boot-admin-server | POST | /notifications/filters | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java::NotificationFilterController.addFilter | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java:61 |  |
| de.codecentric:spring-boot-admin-server | DELETE | /notifications/filters/{id} | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java::NotificationFilterController.deleteFilter | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java:75 |  |
| de.codecentric:spring-boot-admin-server | * | /instances/{instanceId}/actuator/** | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java:86 | INSTANCE_MAPPED_PATH |
| de.codecentric:spring-boot-admin-server | * | /applications/{applicationName}/actuator/** | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.endpointProxy | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java:135 | APPLICATION_MAPPED_PATH |
| de.codecentric:spring-boot-admin-server | * | /instances/{instanceId}/actuator/** | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/reactive/InstancesProxyController.java::InstancesProxyController.endpointProxy | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/reactive/InstancesProxyController.java:78 | INSTANCE_MAPPED_PATH |
| de.codecentric:spring-boot-admin-server | * | /applications/{applicationName}/actuator/** | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/reactive/InstancesProxyController.java::InstancesProxyController.endpointProxy | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/reactive/InstancesProxyController.java:95 | APPLICATION_MAPPED_PATH |
| de.codecentric:spring-boot-admin-server-ui | GET | / | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java::UiController.index | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java:112 |  |
| de.codecentric:spring-boot-admin-server-ui | GET | /sba-settings.js | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java::UiController.sbaSettings | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java:118 |  |
| de.codecentric:spring-boot-admin-server-ui | GET | /variables.css | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java::UiController.variablesCss | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java:123 |  |
| de.codecentric:spring-boot-admin-server-ui | GET | /login | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java::UiController.login | spring-boot-admin-server-ui/src/main/java/de/codecentric/boot/admin/server/ui/web/UiController.java:133 |  |
| de.codecentric:spring-boot-admin-server-mcp | POST | /mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java::McpAutoConfiguration | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpServerDefaultsEnvironmentPostProcessor.java:112 | streamable |
| de.codecentric:spring-boot-admin-sample-servlet | POST | /login | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java::SecuritySecureConfig.filterChain | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:80 |  |
| de.codecentric:spring-boot-admin-sample-servlet | POST | /logout | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java::SecuritySecureConfig.filterChain | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:81 |  |

### mcp_tool

| name | module | handler | at |
| --- | --- | --- | --- |
| list-applications | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ApplicationTools.java::ApplicationTools.listApplications | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ApplicationTools.java:55 |
| get-health | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/HealthTools.java::HealthTools.getHealth | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/HealthTools.java:63 |
| get-status | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/HealthTools.java::HealthTools.getStatus | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/HealthTools.java:82 |
| list-metrics | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/MetricsTools.java::MetricsTools.listMetrics | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/MetricsTools.java:54 |
| get-metrics | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/MetricsTools.java::MetricsTools.getMetrics | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/MetricsTools.java:69 |
| get-env | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/EnvTools.java::EnvTools.getEnv | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/EnvTools.java:60 |
| list-env | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/EnvTools.java::EnvTools.listEnv | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/EnvTools.java:87 |
| get-logs | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LogsTools.java::LogsTools.getLogs | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LogsTools.java:61 |
| list-beans | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/BeansTools.java::BeansTools.listBeans | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/BeansTools.java:58 |
| list-caches | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/CachesTools.java::CachesTools.listCaches | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/CachesTools.java:52 |
| get-http-exchanges | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/HttpExchangesTools.java::HttpExchangesTools.getHttpExchanges | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/HttpExchangesTools.java:58 |
| get-scheduled-tasks | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ScheduledTasksTools.java::ScheduledTasksTools.getScheduledTasks | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ScheduledTasksTools.java:54 |
| get-thread-dump | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ThreadDumpTools.java::ThreadDumpTools.getThreadDump | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ThreadDumpTools.java:64 |
| list-loggers | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java::LoggersTools.listLoggers | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java:66 |
| get-logger | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java::LoggersTools.getLogger | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java:87 |
| set-logger-level | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java::LoggersTools.setLoggerLevel | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/LoggersTools.java:112 |
| restart-application | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/OperationsTools.java::OperationsTools.restartApplication | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/OperationsTools.java:56 |
| refresh-configuration | de.codecentric:spring-boot-admin-server-mcp | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/OperationsTools.java::OperationsTools.refreshConfiguration | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/OperationsTools.java:81 |

### page

| module | template | route | at |
| --- | --- | --- | --- |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/index.html | / | spring-boot-admin-server-ui/src/main/frontend/index.ts:97 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/login.html | /login | spring-boot-admin-server-ui/src/main/frontend/login/login.vue:2 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/applications/index.vue | /applications/:selected? | spring-boot-admin-server-ui/src/main/frontend/views/applications/index.vue:494 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/wallboard/index.vue | /wallboard | spring-boot-admin-server-ui/src/main/frontend/views/wallboard/index.vue:233 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/journal/index.vue | /journal | spring-boot-admin-server-ui/src/main/frontend/views/journal/index.vue:186 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/mcp/McpView.vue | /mcp | spring-boot-admin-server-ui/src/main/frontend/views/mcp/index.ts:10 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/about/index.vue | /about | spring-boot-admin-server-ui/src/main/frontend/views/about/index.vue:140 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/shell/index.ts | /instances/:instanceId | spring-boot-admin-server-ui/src/main/frontend/views/instances/shell/index.ts:7 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/details/index.vue | /instances/:instanceId/details | spring-boot-admin-server-ui/src/main/frontend/views/instances/details/index.vue:192 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/metrics/index.vue | /instances/:instanceId/metrics | spring-boot-admin-server-ui/src/main/frontend/views/instances/metrics/index.vue:263 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/env/index.vue | /instances/:instanceId/env | spring-boot-admin-server-ui/src/main/frontend/views/instances/env/index.vue:210 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/loggers/index.vue | /instances/:instanceId/loggers | spring-boot-admin-server-ui/src/main/frontend/views/instances/loggers/index.vue:69 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/logfile/index.vue | /instances/:instanceId/logfile | spring-boot-admin-server-ui/src/main/frontend/views/instances/logfile/index.vue:830 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/threaddump/index.vue | /instances/:instanceId/threaddump | spring-boot-admin-server-ui/src/main/frontend/views/instances/threaddump/index.vue:159 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/heapdump/index.vue | /instances/:instanceId/heapdump | spring-boot-admin-server-ui/src/main/frontend/views/instances/heapdump/index.vue:79 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/beans/index.vue | /instances/:instanceId/beans | spring-boot-admin-server-ui/src/main/frontend/views/instances/beans/index.vue:145 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/caches/index.vue | /instances/:instanceId/caches | spring-boot-admin-server-ui/src/main/frontend/views/instances/caches/index.vue:169 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/conditions/index.vue | /instances/:instanceId/conditions | spring-boot-admin-server-ui/src/main/frontend/views/instances/conditions/index.vue:210 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/configprops/index.vue | /instances/:instanceId/configprops | spring-boot-admin-server-ui/src/main/frontend/views/instances/configprops/index.vue:175 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/mappings/index.vue | /instances/:instanceId/mappings | spring-boot-admin-server-ui/src/main/frontend/views/instances/mappings/index.vue:131 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/httpexchanges/index.vue | /instances/:instanceId/httpexchanges | spring-boot-admin-server-ui/src/main/frontend/views/instances/httpexchanges/index.vue:283 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/httptrace/index.vue | /instances/:instanceId/httptrace | spring-boot-admin-server-ui/src/main/frontend/views/instances/httptrace/index.vue:337 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/auditevents/index.vue | /instances/:instanceId/auditevents | spring-boot-admin-server-ui/src/main/frontend/views/instances/auditevents/index.vue:201 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/jolokia/index.vue | /instances/:instanceId/jolokia | spring-boot-admin-server-ui/src/main/frontend/views/instances/jolokia/index.vue:245 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/sessions/index.vue | /instances/:instanceId/sessions | spring-boot-admin-server-ui/src/main/frontend/views/instances/sessions/index.vue:204 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/scheduledtasks/index.vue | /instances/:instanceId/scheduledtasks | spring-boot-admin-server-ui/src/main/frontend/views/instances/scheduledtasks/index.vue:274 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/quartz/index.vue | /instances/:instanceId/quartz | spring-boot-admin-server-ui/src/main/frontend/views/instances/quartz/index.vue:108 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/gateway/index.vue | /instances/:instanceId/gateway | spring-boot-admin-server-ui/src/main/frontend/views/instances/gateway/index.vue:45 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/flyway/index.vue | /instances/:instanceId/flyway | spring-boot-admin-server-ui/src/main/frontend/views/instances/flyway/index.vue:132 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/liquibase/index.vue | /instances/:instanceId/liquibase | spring-boot-admin-server-ui/src/main/frontend/views/instances/liquibase/index.vue:177 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/startup/index.vue | /instances/:instanceId/startup | spring-boot-admin-server-ui/src/main/frontend/views/instances/startup/index.vue:178 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/dependencies/index.vue | /instances/:instanceId/dependencies | spring-boot-admin-server-ui/src/main/frontend/views/instances/dependencies/index.vue:78 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/sbomdependencytrees/index.vue | /instances/:instanceId/sbom | spring-boot-admin-server-ui/src/main/frontend/views/instances/sbomdependencytrees/index.vue:108 |
| spring-boot-admin-server-ui | spring-boot-admin-server-ui/src/main/frontend/views/instances/iframe/index.ts | /instances/:instanceId/custom-link/:url | spring-boot-admin-server-ui/src/main/frontend/views/instances/iframe/index.ts:8 |
| site | spring-boot-admin-docs/src/site/src/pages/index.tsx | / | spring-boot-admin-docs/src/site/src/pages/index.tsx:1 |

### main

| module | symbol | at |
| --- | --- | --- |
| de.codecentric:spring-boot-admin-sample-servlet | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java::SpringBootAdminServletApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java:52 |
| de.codecentric:spring-boot-admin-sample-reactive | spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminReactiveApplication.java::SpringBootAdminReactiveApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminReactiveApplication.java:48 |
| de.codecentric:spring-boot-admin-sample-war | spring-boot-admin-samples/spring-boot-admin-sample-war/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminWarApplication.java::SpringBootAdminWarApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-war/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminWarApplication.java:43 |
| de.codecentric:spring-boot-admin-sample-hazelcast | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminHazelcastApplication.java::SpringBootAdminHazelcastApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminHazelcastApplication.java:60 |
| de.codecentric:spring-boot-admin-sample-mcp | spring-boot-admin-samples/spring-boot-admin-sample-mcp/src/main/java/de/codecentric/boot/admin/sample/mcp/SpringBootAdminMcpApplication.java::SpringBootAdminMcpApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-mcp/src/main/java/de/codecentric/boot/admin/sample/mcp/SpringBootAdminMcpApplication.java:28 |
| de.codecentric:spring-boot-admin-sample-eureka | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/java/de/codecentric/boot/admin/SpringBootAdminEurekaApplication.java::SpringBootAdminEurekaApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/java/de/codecentric/boot/admin/SpringBootAdminEurekaApplication.java:50 |
| de.codecentric:spring-boot-admin-sample-consul | spring-boot-admin-samples/spring-boot-admin-sample-consul/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminConsulApplication.java::SpringBootAdminConsulApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-consul/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminConsulApplication.java:43 |
| de.codecentric:spring-boot-admin-sample-zookeeper | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminZookeeperApplication.java::SpringBootAdminZookeeperApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminZookeeperApplication.java:43 |
| de.codecentric:spring-boot-admin-sample-servlet-graalvm | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java::SpringBootAdminServletApplication.main | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java:28 |

### scheduled

| module | handler | at | schedule |
| --- | --- | --- | --- |
| de.codecentric:spring-boot-admin-client | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java::RegistrationApplicationListener.startRegisterTask | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java:99 | every 10s (registerPeriod) |
| de.codecentric:spring-boot-admin-server | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdateTrigger.java::StatusUpdateTrigger | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdateTrigger.java:58 | IntervalCheck status polling |
| de.codecentric:spring-boot-admin-server | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdateTrigger.java::InfoUpdateTrigger | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdateTrigger.java:38 | IntervalCheck info polling |
| de.codecentric:spring-boot-admin-sample-servlet | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/QuartzJobsConfiguration.java::QuartzJobsConfiguration | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/QuartzJobsConfiguration.java:76 | Quartz 10s, hourly, and 0 0 3 * * ? UTC triggers |

### event

| module | handler | at |
| --- | --- | --- |
| de.codecentric:spring-boot-admin-server-cloud | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java::InstanceDiscoveryListener.onApplicationReady | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:100 |
| de.codecentric:spring-boot-admin-server-cloud | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java::InstanceDiscoveryListener.onApplicationEvent | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:120 |
| de.codecentric:spring-boot-admin-client | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java::RegistrationApplicationListener.onApplicationReady | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java:75 |
| de.codecentric:spring-boot-admin-client | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java::RegistrationApplicationListener.onClosedContext | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RegistrationApplicationListener.java:83 |
| de.codecentric:spring-boot-admin-server | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetectionTrigger.java::EndpointDetectionTrigger | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/EndpointDetectionTrigger.java:30 |
| de.codecentric:spring-boot-admin-server | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/NotificationTrigger.java::NotificationTrigger.sendNotifications | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/NotificationTrigger.java:44 |

### actuator_endpoint

| name | module | handler | at |
| --- | --- | --- | --- |
| custom | de.codecentric:spring-boot-admin-sample-servlet | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/CustomEndpoint.java::CustomEndpoint | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/CustomEndpoint.java:22 |

### test

| module | at | runner |
| --- | --- | --- |
| spring-boot-admin-e2e | spring-boot-admin-e2e/tests/shell.spec.ts:1 | playwright |
| spring-boot-admin-e2e | spring-boot-admin-e2e/tests/instance-views.spec.ts:1 | playwright |
| spring-boot-admin-e2e | spring-boot-admin-e2e/tests/security.spec.ts:1 | playwright |
| spring-boot-admin-e2e | spring-boot-admin-e2e/tests/extensions.spec.ts:1 | playwright |
| de.codecentric:spring-boot-admin-sample-servlet | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplicationTest.java:1 | junit5 |
| de.codecentric:spring-boot-admin-sample-reactive | spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminReactiveApplicationTest.java:1 | junit5 |
| de.codecentric:spring-boot-admin-sample-hazelcast | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminHazelcastApplicationTest.java:1 | junit5 |
| de.codecentric:spring-boot-admin-sample-eureka | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/test/java/de/codecentric/boot/admin/SpringBootAdminEurekaApplicationTest.java:1 | junit5 |
| de.codecentric:spring-boot-admin-sample-consul | spring-boot-admin-samples/spring-boot-admin-sample-consul/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminConsulApplicationTest.java:1 | junit5 |
| de.codecentric:spring-boot-admin-sample-zookeeper | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminZookeeperApplicationTest.java:1 | junit5 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| de.codecentric:spring-boot-admin-server | POST | /instances | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RestClientRegistrationClient.java:40 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.register |
| de.codecentric:spring-boot-admin-server | DELETE | /instances/{id} | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/registration/RestClientRegistrationClient.java:51 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.unregister |
| de.codecentric:spring-boot-admin-server | DELETE | /instances/{id} | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:171 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.unregister |
| de.codecentric:spring-boot-admin-server | GET | /instances/{id} | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:118 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.instance |
| de.codecentric:spring-boot-admin-server | GET | /instances/{id}/health-groups | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:237 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.healthGroups |
| de.codecentric:spring-boot-admin-server | GET | /instances/events | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:92 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.events |
| de.codecentric:spring-boot-admin-server | GET | /instances/events | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:102 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.eventStream |
| de.codecentric:spring-boot-admin-server | GET | /applications | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:136 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.applications |
| de.codecentric:spring-boot-admin-server | GET | /applications | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:147 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.applicationsStream |
| de.codecentric:spring-boot-admin-server | POST | /applications | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:132 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.refreshApplications |
| de.codecentric:spring-boot-admin-server | DELETE | /applications/{name} | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:189 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/ApplicationsController.java::ApplicationsController.unregister |
| de.codecentric:spring-boot-admin-server | GET | /notifications/filters | spring-boot-admin-server-ui/src/main/frontend/services/notification-filter.ts:66 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java::NotificationFilterController.getFilters |
| de.codecentric:spring-boot-admin-server | POST | /notifications/filters | spring-boot-admin-server-ui/src/main/frontend/services/notification-filter.ts:78 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java::NotificationFilterController.addFilter |
| de.codecentric:spring-boot-admin-server | DELETE | /notifications/filters/{id} | spring-boot-admin-server-ui/src/main/frontend/services/notification-filter.ts:58 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java::NotificationFilterController.deleteFilter |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/info | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:177 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/metrics | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:181 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/metrics/{metric} | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:224 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/health | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:231 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/health/{groupName} | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:241 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/env/{name} | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:247 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | POST | /instances/{instanceId}/actuator/env | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:266 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | DELETE | /instances/{instanceId}/actuator/env | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:262 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | POST | /instances/{instanceId}/actuator/refresh | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:276 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | POST | /instances/{instanceId}/actuator/busrefresh | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:280 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/caches | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:314 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | DELETE | /instances/{instanceId}/actuator/caches | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:318 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/loggers | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:332 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | POST | /instances/{instanceId}/actuator/loggers/{name} | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:336 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/httpexchanges | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:350 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/beans | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:354 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/threaddump | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:362 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/sessions | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:392 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | DELETE | /instances/{instanceId}/actuator/sessions/{sessionId} | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:404 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/logfile | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:431 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/jolokia/list | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:451 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | POST | /instances/{instanceId}/actuator/jolokia | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:464 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /instances/{instanceId}/actuator/sbom | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:517 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | POST | /instances/{instanceId}/actuator/shutdown | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:529 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | POST | /instances/{instanceId}/actuator/restart | spring-boot-admin-server-ui/src/main/frontend/services/instance.ts:533 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.instanceProxy |
| de.codecentric:spring-boot-admin-server | GET | /applications/{applicationName}/actuator/loggers | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:197 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.endpointProxy |
| de.codecentric:spring-boot-admin-server | POST | /applications/{applicationName}/actuator/loggers/{name} | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:207 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.endpointProxy |
| de.codecentric:spring-boot-admin-server | POST | /applications/{applicationName}/actuator/env | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:217 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.endpointProxy |
| de.codecentric:spring-boot-admin-server | DELETE | /applications/{applicationName}/actuator/caches | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:235 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.endpointProxy |
| de.codecentric:spring-boot-admin-server | POST | /applications/{applicationName}/actuator/shutdown | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:245 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.endpointProxy |
| de.codecentric:spring-boot-admin-server | POST | /applications/{applicationName}/actuator/restart | spring-boot-admin-server-ui/src/main/frontend/services/application.ts:249 | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/servlet/InstancesProxyController.java::InstancesProxyController.endpointProxy |
| de.codecentric:spring-boot-admin-server-mcp | POST | /mcp | spring-boot-admin-server-ui/src/main/frontend/views/mcp/mcp.service.ts:60 | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java::McpAutoConfiguration |
| de.codecentric:spring-boot-admin-server-mcp | POST | /mcp | spring-boot-admin-server-ui/src/main/frontend/views/mcp/mcp.service.ts:81 | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java::McpAutoConfiguration |
| de.codecentric:spring-boot-admin-sample-servlet | POST | /login | spring-boot-admin-server-ui/src/main/frontend/login/login.vue:2 | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java::SecuritySecureConfig.filterChain |
| de.codecentric:spring-boot-admin-sample-servlet | POST | /logout | spring-boot-admin-server-ui/src/main/frontend/shell/sba-dropdown-logout-item.vue:2 | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java::SecuritySecureConfig.filterChain |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| hazelcast-imdg | Obtain distributed IMap for InstanceEventStore | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:74 |
| hazelcast-imdg | Obtain distributed IMap for sent notification deduplication | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:108 |
| hazelcast-imdg | Obtain distributed IMap for shared notification filters | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:134 |
| SMTP Mail Server | Send HTML status-changed email via JavaMailSender | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MailNotifier.java:104 |
| slack | POST status change alert to Slack webhook | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/SlackNotifier.java:80 |
| discord | POST status change alert to Discord webhook | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/DiscordNotifier.java:80 |
| telegram | GET Telegram Bot API sendMessage endpoint | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/TelegramNotifier.java:81 |
| pagerduty | POST trigger/resolve incident event to PagerDuty | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/PagerdutyNotifier.java:93 |
| opsgenie | POST create/close alert to OpsGenie API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/OpsGenieNotifier.java:110 |
| mattermost | POST status alert to Mattermost webhook | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MattermostNotifier.java:74 |
| rocket-chat | POST chat message to Rocket.Chat REST API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/RocketChatNotifier.java:78 |
| webex | POST status alert to Cisco Webex API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/WebexNotifier.java:100 |
| Microsoft Teams | POST status alert card to Microsoft Teams webhook | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/MicrosoftTeamsNotifier.java:168 |
| Additional Chat Webhook Providers | POST status alert to DingTalk webhook | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/DingTalkNotifier.java:71 |
| Additional Chat Webhook Providers | POST status alert to FeiShu webhook | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/FeiShuNotifier.java:97 |
| Additional Chat Webhook Providers | POST status alert to HipChat API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/HipchatNotifier.java:76 |
| Additional Chat Webhook Providers | POST status alert to Let's Chat API | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/LetsChatNotifier.java:83 |
| netflix-eureka | Poll DiscoveryClient services and instances (Eureka, Consul, ZooKeeper, Kubernetes) | spring-boot-admin-server-cloud/src/main/java/de/codecentric/boot/admin/server/cloud/discovery/InstanceDiscoveryListener.java:132 |
| Monitored Spring Boot Application | GET instance Actuator /health endpoint | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/StatusUpdater.java:94 |
| Monitored Spring Boot Application | GET instance Actuator /info endpoint | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InfoUpdater.java:77 |
| Monitored Spring Boot Application | Proxy HTTP requests to monitored instance Actuator endpoints | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstanceWebProxy.java:118 |
| Monitored Spring Boot Application | Execute MCP tool GET/POST requests against monitored instance Actuator endpoints | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ActuatorClient.java:113 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| event_store/spring-boot-admin-event-store | ConcurrentMap / Hazelcast IMap | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/eventstore/ConcurrentMapEventStore.java:88, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:54 | entità | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/EventsourcingInstanceRepository.java::EventsourcingInstanceRepository.save | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/EventsourcingInstanceRepository.java::EventsourcingInstanceRepository.findAll, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.events, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.eventStream, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java::SnapshottingInstanceRepository.start |
| memory/instance_snapshots | ConcurrentHashMap | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java:48 | entità | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java::SnapshottingInstanceRepository.updateSnapshot | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java::SnapshottingInstanceRepository.findAll, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/domain/entities/SnapshottingInstanceRepository.java::SnapshottingInstanceRepository.find, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ApplicationTools.java::ApplicationTools.listApplications, spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/tools/ActuatorClient.java::ActuatorClient.withInstance |
| notification_filters/spring-boot-admin-notification-filters | ConcurrentMap / Hazelcast IMap | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/FilteringNotifier.java:49, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:58 | entità | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/FilteringNotifier.java::FilteringNotifier.addFilter, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/FilteringNotifier.java::FilteringNotifier.removeFilter | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/FilteringNotifier.java::FilteringNotifier.getNotificationFilters, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/filter/web/NotificationFilterController.java::NotificationFilterController.getFilters |
| sent_notifications/spring-boot-admin-sent-notifications | Hazelcast IMap | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/HazelcastNotificationTrigger.java:33, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerHazelcastAutoConfiguration.java:56 | entità | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/HazelcastNotificationTrigger.java::HazelcastNotificationTrigger.sendNotifications | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/notify/HazelcastNotificationTrigger.java::HazelcastNotificationTrigger.sendNotifications |
| memory/health_groups_cache | ConcurrentHashMap | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InMemoryHealthGroupsCache.java:29 | entità | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InMemoryHealthGroupsCache.java::InMemoryHealthGroupsCache.updateGroups, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InMemoryHealthGroupsCache.java::InMemoryHealthGroupsCache.remove | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/services/InMemoryHealthGroupsCache.java::InMemoryHealthGroupsCache.getGroups, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/InstancesController.java::InstancesController.healthGroups |
| memory/per_instance_cookies | ConcurrentHashMap of CookieManager | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies/JdkPerInstanceCookieStore.java:49 | entità | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies/JdkPerInstanceCookieStore.java::JdkPerInstanceCookieStore.put, spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies/JdkPerInstanceCookieStore.java::JdkPerInstanceCookieStore.cleanupInstance | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/web/client/cookies/JdkPerInstanceCookieStore.java::JdkPerInstanceCookieStore.get |
| browser/application_store | In-browser RxJS Map store | spring-boot-admin-server-ui/src/main/frontend/store.ts:59 | funzionalità | spring-boot-admin-server-ui/src/main/frontend/store.ts::ApplicationStore.updateApplications | spring-boot-admin-server-ui/src/main/frontend/composables/useApplicationStore.ts::useApplicationStore |
| hsqldb/spring_session | Embedded HSQLDB JDBC session table (sample) | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:69, spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:77 | database | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java::SecuritySecureConfig.filterChain | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java::SecuritySecureConfig.filterChain |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| spring-boot-admin-server-ui/pom.xml:253, spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/pom.xml:70 | PROJECT_VERSION | spring-boot-admin-server-ui/vite.config.mts:24 |
| spring-boot-admin-docs/pom.xml:44, spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json:8 | NODE_ENV | spring-boot-admin-server-ui/vite.config.mts:16, spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/vite.config.js:30 |
| spring-boot-admin-server-ui/vite.config.mts:17 | TEST | spring-boot-admin-server-ui/vite.config.mts:17 |
| spring-boot-admin-docs/pom.xml:45, .github/workflows/deploy-documentation.yml:17, .github/workflows/release-to-maven-central.yml:16 | VERSION | spring-boot-admin-docs/src/site/docusaurus.config.ts:8, spring-boot-admin-docs/src/site/package.json:9 |
| spring-boot-admin-e2e/playwright.config.ts:10, spring-boot-admin-e2e/README.md:65 | SBA_SAMPLE_JAR | spring-boot-admin-e2e/playwright.config.ts:10 |
| spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:27, spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/resources/application.yml:19 | EUREKA_SERVICE_URL | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/resources/application.yml:19 |
| spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config/CloudFoundryApplicationProperties.java:26 | VCAP_APPLICATION | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config/CloudFoundryApplicationProperties.java:26 |
| .settings.xml:8, .github/workflows/release-to-maven-central.yml:75 | MAVEN_USERNAME | .settings.xml:8 |
| .settings.xml:9, .github/workflows/release-to-maven-central.yml:76 | MAVEN_PASSWORD | .settings.xml:9 |
| .settings.xml:16, .github/workflows/release-to-maven-central.yml:55 | MAVEN_GPG_PASSPHRASE | .settings.xml:16 |
| spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java:50, spring-boot-admin-samples/spring-boot-admin-sample-mcp/src/main/resources/application.yml:11 | spring.boot.admin.mcp.enabled | spring-boot-admin-server-mcp/src/main/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfiguration.java:50 |
| spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerAutoConfiguration.java:95 | spring.boot.admin.ssrf-protection.enabled | spring-boot-admin-server/src/main/java/de/codecentric/boot/admin/server/config/AdminServerAutoConfiguration.java:95 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | runner | scope | also_in | needs | in_daodan | before | surface | configured_in | port | port_in | targets | interactive | note | shell | env | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  | . | ./mvnw, -B, --no-transfer-progress, install, -P, coverage | ci | dichiarato | .github/workflows/build-feature.yml:52 | ./mvnw -B --no-transfer-progress install -P coverage | Builds all Maven modules and runs JUnit 5, Vitest (via frontend-maven-plugin), Checkstyle, and JaCoCo coverage across the whole repository. | yes | junit5 | integration | .github/workflows/build-main.yml:39 | `{"tools": [{"name": "java", "at": ".github/workflows/build-feature.yml:40"}, {"name": "node", "at": ".github/workflows/build-feature.yml:47"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | de.codecentric:spring-boot-admin |  | . | ./mvnw, -B, --no-transfer-progress, package, -DskipTests | ci | dichiarato | .github/workflows/deploy-documentation.yml:53 | ./mvnw -B --no-transfer-progress package -DskipTests | Packages all Maven modules without executing unit tests prior to documentation generation. |  |  |  |  | `{"tools": [{"name": "java", "at": ".github/workflows/deploy-documentation.yml:38"}, {"name": "node", "at": ".github/workflows/deploy-documentation.yml:45"}]}` | not measured | `[{"root": ".", "argv": ["./mvnw", "versions:set", "-DnewVersion=${{ github.event.inputs.releaseversion }}", "--no-transfer-progress"], "declared_in": ".github/workflows/deploy-documentation.yml:50"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | de.codecentric:spring-boot-admin |  | . | ./mvnw, -B, --no-transfer-progress, site | ci | dichiarato | .github/workflows/build-main.yml:99 | ./mvnw -B --no-transfer-progress site | Builds the Maven site lifecycle including configuration property docs and the Docusaurus static site. |  |  |  |  | `{"tools": [{"name": "java", "at": ".github/workflows/build-main.yml:75"}, {"name": "node", "at": ".github/workflows/build-main.yml:82"}]}` | not measured | `[{"root": ".", "argv": ["./mvnw", "-B", "deploy", "--no-transfer-progress", "-DskipTests"], "declared_in": ".github/workflows/build-main.yml:87"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | de.codecentric:spring-boot-admin |  | . | ./mvnw, -B, deploy, --no-transfer-progress, -DskipTests | ci | dichiarato | .github/workflows/build-main.yml:87 | ./mvnw -B deploy --no-transfer-progress -DskipTests | Builds and deploys SNAPSHOT Maven artifacts to GitHub Packages. |  |  |  |  | `{"env": [{"name": "GITHUB_TOKEN", "at": ".github/workflows/build-main.yml:89"}], "tools": [{"name": "java", "at": ".github/workflows/build-main.yml:75"}, {"name": "node", "at": ".github/workflows/build-main.yml:82"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | de.codecentric:spring-boot-admin |  | . | ./mvnw, -B, deploy, --no-transfer-progress, -P, central-deploy, -DskipTests, --settings, .settings.xml, -Dmaven.repository.credentialScope=strict | ci | dichiarato | .github/workflows/release-to-maven-central.yml:71 | ./mvnw -B deploy --no-transfer-progress -P central-deploy -DskipTests --settings .settings.xml | Builds, GPG-signs, and publishes release artifacts to Maven Central via Sonatype Central Publishing. |  |  |  |  | `{"files": [{"name": ".settings.xml", "at": ".settings.xml:1"}], "env": [{"name": "JDK_JAVA_OPTIONS", "at": ".github/workflows/release-to-maven-central.yml:74"}, {"name": "MAVEN_USERNAME", "at": ".github/workflows/release-to-maven-central.yml:75"}, {"name": "MAVEN_PASSWORD", "at": ".github/workflows/release-to-maven-central.yml:76"}, {"name": "MAVEN_GPG_PASSPHRASE", "at": ".github/workflows/release-to-maven-central.yml:77"}], "tools": [{"name": "java", "at": ".github/workflows/release-to-maven-central.yml:50"}]}` | not measured | `[{"root": ".", "argv": ["./mvnw", "versions:set", "-DnewVersion=${{ github.event.inputs.releaseversion }}", "--no-transfer-progress"], "declared_in": ".github/workflows/release-to-maven-central.yml:68"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | de.codecentric:spring-boot-admin-sample-servlet |  | . | ./mvnw, -B, --no-transfer-progress, install, -DskipTests, -pl, spring-boot-admin-samples/spring-boot-admin-sample-servlet, -am | ci | dichiarato | .github/workflows/e2e.yml:43 | ./mvnw -B --no-transfer-progress install -DskipTests -pl spring-boot-admin-samples/spring-boot-admin-sample-servlet -am | Builds the executable servlet sample JAR and all upstream modules it depends on. |  |  |  |  | `{"tools": [{"name": "java", "at": ".github/workflows/e2e.yml:31"}, {"name": "node", "at": ".github/workflows/e2e.yml:38"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | de.codecentric:spring-boot-admin-docs |  | . | ./mvnw, -B, --no-transfer-progress, -pl, spring-boot-admin-docs, site | ci | dichiarato | .github/workflows/deploy-documentation.yml:56 | ./mvnw -B --no-transfer-progress  -pl spring-boot-admin-docs site | Generates AsciiDoc property references and builds the Docusaurus site via Maven. |  |  |  | .github/workflows/release-to-maven-central.yml:80 | `{"env": [{"name": "VERSION", "at": ".github/workflows/deploy-documentation.yml:17"}], "tools": [{"name": "java", "at": ".github/workflows/deploy-documentation.yml:38"}, {"name": "node", "at": ".github/workflows/deploy-documentation.yml:45"}]}` | not measured | `[{"root": ".", "argv": ["./mvnw", "versions:set", "-DnewVersion=${{ github.event.inputs.releaseversion }}", "--no-transfer-progress"], "declared_in": ".github/workflows/deploy-documentation.yml:50"}, {"root": ".", "argv": ["./mvnw", "-B", "--no-transfer-progress", "package", "-DskipTests"], "declared_in": ".github/workflows/deploy-documentation.yml:53"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares | spring-boot-admin-e2e |  | spring-boot-admin-e2e | npm, ci | ci | dichiarato | .github/workflows/e2e.yml:47 | run: npm ci | Installs Playwright E2E dependencies cleanly from the lockfile in CI. |  |  |  |  | `{"files": [{"name": "spring-boot-admin-e2e/package-lock.json", "at": "spring-boot-admin-e2e/package-lock.json"}], "tools": [{"name": "node", "at": ".github/workflows/e2e.yml:38"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | spring-boot-admin-e2e |  | spring-boot-admin-e2e | npx, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/e2e.yml:57 | run: npx playwright install --with-deps chromium | Downloads the Chromium browser binary and OS dependencies for Playwright E2E runs in CI. |  |  |  |  |  | not measured | `[{"root": "spring-boot-admin-e2e", "argv": ["npm", "ci"], "declared_in": ".github/workflows/e2e.yml:47"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares | spring-boot-admin-e2e |  | spring-boot-admin-e2e | npm, run, install:browsers | project | dichiarato | spring-boot-admin-e2e/package.json:15 | "install:browsers": "playwright install --with-deps chromium" | Installs Chromium with OS dependencies for local Playwright smoke tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | spring-boot-admin-e2e | Admin Web UI | spring-boot-admin-e2e | npm, test | ci | dichiarato | .github/workflows/e2e.yml:61 | run: npm test | Runs Playwright Chromium smoke tests in CI against insecure (18765) and secure /admin (18766) instances of the servlet sample. |  | playwright | ui |  | `{"env": [{"name": "SBA_SAMPLE_JAR", "at": "spring-boot-admin-e2e/playwright.config.ts:10"}, {"name": "CI", "at": "spring-boot-admin-e2e/playwright.config.ts:96"}], "tools": [{"name": "java", "at": ".github/workflows/e2e.yml:31"}, {"name": "node", "at": ".github/workflows/e2e.yml:38"}]}` | not measured | `[{"root": ".", "argv": ["./mvnw", "-B", "--no-transfer-progress", "install", "-DskipTests", "-pl", "spring-boot-admin-samples/spring-boot-admin-sample-servlet", "-am"], "declared_in": ".github/workflows/e2e.yml:43"}, {"root": "spring-boot-admin-e2e", "argv": ["npm", "ci"], "declared_in": ".github/workflows/e2e.yml:47"}, {"root": "spring-boot-admin-e2e", "argv": ["npx", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/e2e.yml:57"}]` | web | spring-boot-admin-e2e/playwright.config.ts:92 | 18765 | spring-boot-admin-e2e/playwright.config.ts:28 | de.codecentric:spring-boot-admin-server, de.codecentric:spring-boot-admin-server-ui, spring-boot-admin-server-ui |  |  |  |  |  |
| tests | spring-boot-admin-e2e | Admin Web UI | spring-boot-admin-e2e | npm, run, test | project | dichiarato | spring-boot-admin-e2e/package.json:8 | "test": "playwright test" | Runs the Playwright E2E smoke test suite locally against the built servlet sample JAR. |  | playwright | ui |  | `{"env": [{"name": "SBA_SAMPLE_JAR", "at": "spring-boot-admin-e2e/playwright.config.ts:10"}]}` | not measured |  | web | spring-boot-admin-e2e/playwright.config.ts:92 | 18765 | spring-boot-admin-e2e/playwright.config.ts:28 | de.codecentric:spring-boot-admin-server, de.codecentric:spring-boot-admin-server-ui, spring-boot-admin-server-ui |  |  |  |  |  |
| tests | spring-boot-admin-e2e | Admin Web UI | spring-boot-admin-e2e | npm, run, test:ui | project | dichiarato | spring-boot-admin-e2e/package.json:9 | "test:ui": "playwright test --ui" | Opens the interactive Playwright UI test runner. |  | playwright | ui |  |  | not measured |  | web | spring-boot-admin-e2e/playwright.config.ts:92 | 18765 | spring-boot-admin-e2e/playwright.config.ts:28 |  | yes |  |  |  |  |
| tests | spring-boot-admin-e2e | Admin Web UI | spring-boot-admin-e2e | npm, run, test:headed | project | dichiarato | spring-boot-admin-e2e/package.json:10 | "test:headed": "playwright test --headed" | Runs Playwright E2E smoke tests in a visible Chromium window. |  | playwright | ui |  |  | not measured |  | web | spring-boot-admin-e2e/playwright.config.ts:92 | 18765 | spring-boot-admin-e2e/playwright.config.ts:28 |  |  |  |  |  |  |
| prepares | spring-boot-admin-server-ui |  | spring-boot-admin-server-ui | npm, ci, --prefer-offline, --no-progress, --no-audit, --silent | project | dichiarato | spring-boot-admin-server-ui/pom.xml:37 | <npm.install.args>ci --prefer-offline --no-progress --no-audit --silent</npm.install.args> | Installs pinned Vue 3 frontend dependencies from package-lock.json as invoked by Maven. |  |  |  |  | `{"files": [{"name": "spring-boot-admin-server-ui/package-lock.json", "at": "spring-boot-admin-server-ui/package-lock.json"}], "env": [{"name": "NPM_CONFIG_REGISTRY", "at": "spring-boot-admin-server-ui/pom.xml:163"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | spring-boot-admin-server-ui |  | spring-boot-admin-server-ui | npm, run, build | project | dichiarato | spring-boot-admin-server-ui/package.json:6 | "build": "vite build --emptyOutDir --sourcemap" | Builds the production Vue 3 SPA and login bundles into target/dist with Vite. |  |  |  |  | `{"env": [{"name": "PROJECT_VERSION", "at": "spring-boot-admin-server-ui/vite.config.mts:24"}, {"name": "NODE_ENV", "at": "spring-boot-admin-server-ui/vite.config.mts:16"}]}` | not measured |  |  | spring-boot-admin-server-ui/vite.config.mts:13 |  |  |  |  |  |  |  |  |
| builds | spring-boot-admin-server-ui |  | spring-boot-admin-server-ui | npm, run, build:dev | project | dichiarato | spring-boot-admin-server-ui/package.json:7 | "build:dev": "vite build --emptyOutDir --sourcemap --mode development" | Builds the Vue 3 UI bundle in Vite development mode. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | spring-boot-admin-server-ui |  | spring-boot-admin-server-ui | npm, run, build:watch | project | dichiarato | spring-boot-admin-server-ui/package.json:8 | "build:watch": "vite build --emptyOutDir --sourcemap --watch --mode development" | Rebuilds the Vue 3 UI continuously into target/dist for live development with a sample server. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | spring-boot-admin-server-ui |  | spring-boot-admin-server-ui | npm, run, build-storybook | project | dichiarato | spring-boot-admin-server-ui/package.json:13 | "build-storybook": "storybook build" | Builds the static Storybook component catalog for the Admin Web UI. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | spring-boot-admin-server-ui | Admin Web UI | spring-boot-admin-server-ui | npm, run, dev | project | dichiarato | spring-boot-admin-server-ui/package.json:9 | "dev": "vite" | Starts the Vite development server for the Admin Web UI, proxying API and MCP requests to http://localhost:8080. |  |  |  |  |  | not measured |  | web | spring-boot-admin-server-ui/vite.config.mts:87 |  |  |  |  | vite.config.mts configures proxy target http://localhost:8080 but does not declare server.port (Vite default is 5173). |  |  |  |
| starts | spring-boot-admin-server-ui | Admin Web UI | spring-boot-admin-server-ui | npm, run, storybook | project | dichiarato | spring-boot-admin-server-ui/package.json:12 | "storybook": "storybook dev -p 6006" | Starts the interactive Storybook server on port 6006 for UI component development. |  |  |  |  |  | not measured |  | web |  | 6006 | spring-boot-admin-server-ui/package.json:12 |  |  |  |  |  |  |
| tests | spring-boot-admin-server-ui |  | spring-boot-admin-server-ui | npm, run, test | project | dichiarato | spring-boot-admin-server-ui/package.json:10 | "test": "vitest run --silent" | Runs the Vitest unit and component test suite in jsdom. |  | vitest | unit |  | `{"env": [{"name": "TEST", "at": "spring-boot-admin-server-ui/vite.config.mts:17"}]}` | not measured |  |  | spring-boot-admin-server-ui/vite.config.mts:57 |  |  |  |  |  |  |  |  |
| tests | spring-boot-admin-server-ui |  | spring-boot-admin-server-ui | npm, run, test:watch | project | dichiarato | spring-boot-admin-server-ui/package.json:11 | "test:watch": "vitest" | Runs Vitest in interactive watch mode. |  | vitest | unit |  |  | not measured |  |  | spring-boot-admin-server-ui/vite.config.mts:57 |  |  |  | yes |  |  |  |  |
| prepares | site |  | spring-boot-admin-docs/src/site | npm, ci, --prefer-offline, --no-progress, --no-audit, --silent | project | dichiarato | spring-boot-admin-docs/pom.xml:67 | <arguments>ci --prefer-offline --no-progress --no-audit --silent</arguments> | Installs Docusaurus documentation dependencies from package-lock.json. |  |  |  |  | `{"files": [{"name": "spring-boot-admin-docs/src/site/package-lock.json", "at": "spring-boot-admin-docs/src/site/package-lock.json"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | site | Documentation Site | spring-boot-admin-docs/src/site | npm, run, start | project | dichiarato | spring-boot-admin-docs/src/site/package.json:7 | "start": "docusaurus start" | Starts the local Docusaurus documentation dev server. |  |  |  |  |  | not measured |  | web | spring-boot-admin-docs/src/site/docusaurus.config.ts:11 |  |  |  |  | No port is declared in package.json or docusaurus.config.ts (Docusaurus defaults to 3000). |  |  |  |
| builds | site |  | spring-boot-admin-docs/src/site | npm, run, build | project | dichiarato | spring-boot-admin-docs/src/site/package.json:10 | "build": "docusaurus build" | Builds the static Docusaurus documentation site into build/. |  |  |  |  | `{"env": [{"name": "VERSION", "at": "spring-boot-admin-docs/src/site/docusaurus.config.ts:8"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | site |  | spring-boot-admin-docs/src/site | npm, run, build:prod | project | dichiarato | spring-boot-admin-docs/src/site/package.json:11 | "build:prod": "npm run build && npm run build:current-version-redirect && rsync -a --delete-before ./build ../../target/generated-docs" | Builds Docusaurus, renders version redirect templates, and copies output to target/generated-docs. |  |  |  |  | `{"env": [{"name": "VERSION", "at": "spring-boot-admin-docs/src/site/package.json:9"}, {"name": "NODE_ENV", "at": "spring-boot-admin-docs/pom.xml:44"}]}` | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| prepares | spring-boot-admin-sample-custom-ui |  | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | npm, ci, --prefer-offline, --no-progress, --no-audit, --silent | project | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/pom.xml:59 | <arguments>ci --prefer-offline --no-progress --no-audit --silent</arguments> | Installs npm dependencies for the sample custom UI Vue extension. |  |  |  |  | `{"files": [{"name": "spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package-lock.json", "at": "spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package-lock.json"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | spring-boot-admin-sample-custom-ui |  | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | npm, run, build | project | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json:7 | "build": "vite build" | Builds the UMD custom UI extension bundle into target/dist/custom-ui.js. |  |  |  |  |  | not measured |  |  | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/vite.config.js:6 |  |  |  |  |  |  |  |  |
| builds | spring-boot-admin-sample-custom-ui |  | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | npm, run, build:dev | project | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json:8 | "build:dev": "NODE_ENV=development vite build --emptyOutDir --sourcemap --mode development" | Builds the custom UI extension in development mode with sourcemaps. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | `{"NODE_ENV": "development"}` |  |
| builds | spring-boot-admin-sample-custom-ui |  | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | npm, run, build:watch | project | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json:9 | "build:watch": "NODE_ENV=development vite build --emptyOutDir --watch --sourcemap --mode development" | Watches and rebuilds the custom UI extension into target/dist. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | `{"NODE_ENV": "development"}` |  |
| starts | spring-boot-admin-sample-custom-ui | Servlet Sample Server | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui | npm, run, preview | project | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json:10 | "preview": "vite preview" | Previews the built custom UI extension assets with Vite preview. |  |  |  |  |  | not measured |  | web |  |  |  |  |  |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-servlet | Servlet Sample Server | spring-boot-admin-e2e | java, -jar, $SBA_SAMPLE_JAR, --server.port=18765, --spring.boot.admin.client.url=http://localhost:18765, --spring.boot.admin.client.instance.service-base-url=http://localhost:18765, --spring.boot.admin.client.instance.metadata.service-url=http://localhost:18765, --spring.boot.admin.discovery.enabled=false, --spring.cloud.config.enabled=false, --logging.file.name=target/logs/insecure.log, --spring.profiles.active=insecure | project | dichiarato | spring-boot-admin-e2e/playwright.config.ts:54 | 'java', | Starts the packaged servlet sample JAR as Playwright's webServer (insecure profile on port 18765; secure /admin runs on 18766). |  |  |  |  | `{"env": [{"name": "SBA_SAMPLE_JAR", "at": "spring-boot-admin-e2e/playwright.config.ts:10"}], "commands": [{"name": "./mvnw -B --no-transfer-progress install -DskipTests -pl spring-boot-admin-samples/spring-boot-admin-sample-servlet -am", "at": ".github/workflows/e2e.yml:43"}]}` | not measured |  | web |  | 18765 | spring-boot-admin-e2e/playwright.config.ts:28 |  |  |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-eureka | Reactive and Clustered Sample Servers | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/docker | java, -jar, /app.jar | project | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/docker/Dockerfile:6 | ENTRYPOINT ["java","-jar","/app.jar"] | Runs the packaged Eureka Admin Server JAR inside its Docker container on port 8080. |  |  |  |  | `{"services": [{"name": "eureka", "at": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:5"}], "env": [{"name": "EUREKA_SERVICE_URL", "at": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:27"}, {"name": "EUREKA_INSTANCE_PREFER_IP_ADDRESS", "at": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:28"}, {"name": "LOGGING_FILE", "at": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:29"}]}` | not measured |  | web |  | 8080 | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/docker/Dockerfile:5 |  |  | Dockerfile copies target/spring-boot-admin-sample-eureka.jar to /app.jar in the image. |  |  |  |
| tests | de.codecentric:spring-boot-admin-server |  | . | ./mvnw, test, -pl, spring-boot-admin-server | convention | dichiarato | spring-boot-admin-server/pom.xml:22 | <artifactId>spring-boot-admin-server</artifactId> | Runs JUnit 5 unit and Spring Boot integration tests for spring-boot-admin-server. |  | junit5 | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-server/src/test/java/de/codecentric/boot/admin/server/AdminApplicationHazelcastTest.java |
| tests | de.codecentric:spring-boot-admin-server-ui |  | . | ./mvnw, test, -pl, spring-boot-admin-server-ui | convention | dichiarato | spring-boot-admin-server-ui/pom.xml:22 | <artifactId>spring-boot-admin-server-ui</artifactId> | Runs JUnit 5 tests for UI controller/extensions and Vitest via frontend-maven-plugin unless -PnoNpm is active. |  | junit5 | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-server-ui/src/test/java/de/codecentric/boot/admin/server/ui/AdminUiReactiveApplicationTest.java |
| tests | de.codecentric:spring-boot-admin-server-cloud |  | . | ./mvnw, test, -pl, spring-boot-admin-server-cloud | convention | dichiarato | spring-boot-admin-server-cloud/pom.xml:22 | <artifactId>spring-boot-admin-server-cloud</artifactId> | Runs JUnit 5 tests for Spring Cloud service discovery integration. |  | junit5 | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-server-cloud/src/test/java/de/codecentric/boot/admin/server/cloud/AdminApplicationDiscoveryTest.java |
| tests | de.codecentric:spring-boot-admin-server-mcp |  | . | ./mvnw, test, -pl, spring-boot-admin-server-mcp | convention | dichiarato | spring-boot-admin-server-mcp/pom.xml:22 | <artifactId>spring-boot-admin-server-mcp</artifactId> | Runs JUnit 5 and WireMock tests for MCP server tools and auto-configuration. |  | junit5 | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-server-mcp/src/test/java/de/codecentric/boot/admin/server/mcp/config/McpAutoConfigurationTest.java |
| tests | de.codecentric:spring-boot-admin-client |  | . | ./mvnw, test, -pl, spring-boot-admin-client | convention | dichiarato | spring-boot-admin-client/pom.xml:22 | <artifactId>spring-boot-admin-client</artifactId> | Runs JUnit 5 and WireMock tests for the registration client library. |  | junit5 | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-client/src/test/java/de/codecentric/boot/admin/client/ClientReactiveApplicationTest.java |
| tests | de.codecentric:spring-boot-admin-sample-servlet |  | . | ./mvnw, test, -pl, spring-boot-admin-samples/spring-boot-admin-sample-servlet | convention | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:22 | <artifactId>spring-boot-admin-sample-servlet</artifactId> | Runs the Spring Boot smoke test for the servlet sample. |  | junit5 | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplicationTest.java |
| tests | de.codecentric:spring-boot-admin-sample-reactive |  | . | ./mvnw, test, -pl, spring-boot-admin-samples/spring-boot-admin-sample-reactive | convention | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-reactive/pom.xml:22 | <artifactId>spring-boot-admin-sample-reactive</artifactId> | Runs the Spring Boot smoke test for the reactive sample. |  | junit5 | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminReactiveApplicationTest.java |
| tests | de.codecentric:spring-boot-admin-sample-hazelcast |  | . | ./mvnw, test, -pl, spring-boot-admin-samples/spring-boot-admin-sample-hazelcast | convention | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/pom.xml:22 | <artifactId>spring-boot-admin-sample-hazelcast</artifactId> | Runs the Spring Boot smoke test for the Hazelcast sample. |  | junit5 | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminHazelcastApplicationTest.java |
| tests | de.codecentric:spring-boot-admin-sample-eureka |  | . | ./mvnw, test, -pl, spring-boot-admin-samples/spring-boot-admin-sample-eureka | convention | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-eureka/pom.xml:22 | <artifactId>spring-boot-admin-sample-eureka</artifactId> | Runs the Spring Boot smoke test for the Eureka sample. |  | junit5 | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/test/java/de/codecentric/boot/admin/SpringBootAdminEurekaApplicationTest.java |
| tests | de.codecentric:spring-boot-admin-sample-consul |  | . | ./mvnw, test, -pl, spring-boot-admin-samples/spring-boot-admin-sample-consul | convention | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-consul/pom.xml:22 | <artifactId>spring-boot-admin-sample-consul</artifactId> | Runs the Spring Boot smoke test for the Consul sample. |  | junit5 | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-samples/spring-boot-admin-sample-consul/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminConsulApplicationTest.java |
| tests | de.codecentric:spring-boot-admin-sample-zookeeper |  | . | ./mvnw, test, -pl, spring-boot-admin-samples/spring-boot-admin-sample-zookeeper | convention | dichiarato | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/pom.xml:21 | <artifactId>spring-boot-admin-sample-zookeeper</artifactId> | Runs the Spring Boot smoke test for the ZooKeeper sample. |  | junit5 | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/src/test/java/de/codecentric/boot/admin/sample/SpringBootAdminZookeeperApplicationTest.java |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | rests_on | in_daodan | port | port_in | ports | before | needs | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | spring-boot-admin-server-ui | Admin Web UI | spring-boot-admin-server-ui | node, --inspect, ./node_modules/vite/bin/vite.js | proposal | proposto | Starts the Admin Web UI Vite dev server with the Node.js inspector enabled. | No debug launcher is declared for the Vue UI; running Vite under Node --inspect is the standard runtime convention. | web | spring-boot-admin-server-ui/package.json:9, spring-boot-admin-server-ui/vite.config.mts:87 | not measured |  |  |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-servlet | Servlet Sample Server | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-servlet | proposal | proposto | Starts the Spring MVC servlet sample server with the embedded Admin Web UI on port 8080. | spring-boot-maven-plugin and mainClass are declared in pom.xml, and self-registration points to http://localhost:8080. | web | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:119, spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java:52, spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/resources/application.yml:56 | not measured | 8080 | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/resources/application.yml:56 |  |  |  |  |
| debug | de.codecentric:spring-boot-admin-sample-servlet | Servlet Sample Server | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-servlet, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 | proposal | proposto | Starts the servlet sample server with a JDWP debug agent listening on port 5005. | No debug configuration is committed; attaching a JVM debugger via JDWP is the standard Spring Boot Maven convention. | web | spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:119, spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java:52 | not measured |  |  |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-reactive | Reactive and Clustered Sample Servers | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-reactive | proposal | proposto | Starts the WebFlux reactive sample server with the Admin Web UI on port 8080. | spring-boot-maven-plugin declares SpringBootAdminReactiveApplication as mainClass and client URL targets localhost:8080. | web | spring-boot-admin-samples/spring-boot-admin-sample-reactive/pom.xml:65, spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminReactiveApplication.java:48 | not measured | 8080 | spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/main/resources/application.yml:24 |  |  |  |  |
| debug | de.codecentric:spring-boot-admin-sample-reactive | Reactive and Clustered Sample Servers | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-reactive, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 | proposal | proposto | Starts the reactive sample server with JDWP debugging on port 5005. | Standard JDWP JVM debug attach for the reactive Spring Boot sample. | web | spring-boot-admin-samples/spring-boot-admin-sample-reactive/pom.xml:65, spring-boot-admin-samples/spring-boot-admin-sample-reactive/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminReactiveApplication.java:48 | not measured |  |  |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-war | Servlet Sample Server | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-war | proposal | proposto | Starts the WAR-packaged Spring Boot Admin sample server on port 8080. | spring-boot-maven-plugin is configured and application.yml targets http://localhost:8080. | web | spring-boot-admin-samples/spring-boot-admin-sample-war/pom.xml:81, spring-boot-admin-samples/spring-boot-admin-sample-war/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminWarApplication.java:43 | not measured | 8080 | spring-boot-admin-samples/spring-boot-admin-sample-war/src/main/resources/application.yml:7 |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-hazelcast | Reactive and Clustered Sample Servers | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-hazelcast | proposal | proposto | Starts the Hazelcast-clustered sample server on port 8080. | spring-boot-maven-plugin declares SpringBootAdminHazelcastApplication and default port 8080. | web | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/pom.xml:72, spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminHazelcastApplication.java:60 | not measured | 8080 | spring-boot-admin-samples/spring-boot-admin-sample-hazelcast/src/main/resources/application.yml:21 |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-mcp | Reactive and Clustered Sample Servers | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-mcp | proposal | proposto | Starts the MCP + Admin Web UI sample server on port 8080. | spring-boot-maven-plugin declares SpringBootAdminMcpApplication and application.yml enables MCP alongside Web UI on port 8080. | web | spring-boot-admin-samples/spring-boot-admin-sample-mcp/pom.xml:74, spring-boot-admin-samples/spring-boot-admin-sample-mcp/src/main/java/de/codecentric/boot/admin/sample/mcp/SpringBootAdminMcpApplication.java:28 | not measured | 8080 | spring-boot-admin-samples/spring-boot-admin-sample-mcp/src/main/resources/application.yml:7 |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-eureka | Reactive and Clustered Sample Servers | spring-boot-admin-samples/spring-boot-admin-sample-eureka | docker, compose, up | proposal | proposto | Starts Eureka, Config Server, demo microservices, MongoDB, RabbitMQ, and the Eureka Admin Server together. | docker-compose.yml defines the multi-service Eureka discovery stack with the admin container. | web | spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:4, spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/docker/Dockerfile:6 | not measured |  |  | `[{"service": "admin", "port": 8080, "port_in": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:23"}, {"service": "eureka", "port": 8761, "port_in": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:9"}, {"service": "config", "port": 8888, "port_in": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:37"}, {"service": "customersui", "port": 80, "port_in": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:80"}, {"service": "mongodb", "port": 27017, "port_in": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:94"}, {"service": "rabbit", "port": 5672, "port_in": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:104"}]` |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-consul | Reactive and Clustered Sample Servers | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-consul | proposal | proposto | Starts the Consul discovery sample server against the local Consul container. | spring-boot-maven-plugin declares SpringBootAdminConsulApplication and docker-compose.yml provides Consul on port 8500. | web | spring-boot-admin-samples/spring-boot-admin-sample-consul/pom.xml:63, spring-boot-admin-samples/spring-boot-admin-sample-consul/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminConsulApplication.java:43 | not measured |  |  |  | `[{"root": "spring-boot-admin-samples/spring-boot-admin-sample-consul", "argv": ["docker", "compose", "up", "-d"], "declared_in": "spring-boot-admin-samples/spring-boot-admin-sample-consul/docker-compose.yml:2"}]` | `{"services": [{"name": "consul", "at": "spring-boot-admin-samples/spring-boot-admin-sample-consul/docker-compose.yml:2"}]}` |  |
| starts | de.codecentric:spring-boot-admin-sample-zookeeper | Reactive and Clustered Sample Servers | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-zookeeper | proposal | proposto | Starts the ZooKeeper discovery sample server against the local ZooKeeper container. | spring-boot-maven-plugin declares SpringBootAdminZookeeperApplication and docker-compose.yml provides ZooKeeper on port 2181. | web | spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/pom.xml:66, spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminZookeeperApplication.java:43 | not measured |  |  |  | `[{"root": "spring-boot-admin-samples/spring-boot-admin-sample-zookeeper", "argv": ["docker", "compose", "up", "-d"], "declared_in": "spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/docker-compose.yml:2"}]` | `{"services": [{"name": "zookeeper", "at": "spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/docker-compose.yml:2"}]}` |  |
| builds | de.codecentric:spring-boot-admin-sample-servlet-graalvm |  | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm | ../../mvnw, -Pnative, native:compile | proposal | proposto | Compiles the GraalVM native executable for the servlet sample. | The nested module is not listed in spring-boot-admin-samples/pom.xml and defines the native profile with native-maven-plugin. |  | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/pom.xml:83, spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/pom.xml:120 | not measured |  |  |  |  |  |  |
| starts | de.codecentric:spring-boot-admin-sample-servlet-graalvm | Servlet Sample Server | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm | ../../mvnw, spring-boot:run | proposal | proposto | Starts the GraalVM servlet sample on the JVM on port 8080. | Nested GraalVM sample module provides a standard Spring Boot main class targeting port 8080. | web | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/pom.xml:22, spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/src/main/java/de/codecentric/boot/admin/sample/SpringBootAdminServletApplication.java:28 | not measured | 8080 | spring-boot-admin-samples/spring-boot-admin-sample-servlet-graalvm/src/main/resources/application.yml:35 |  |  |  |  |
| starts |  | Admin Web UI | . | ./mvnw, spring-boot:run, -pl, spring-boot-admin-samples/spring-boot-admin-sample-servlet, -Dspring-boot.run.profiles=dev,insecure | proposal | proposto | Starts the full Spring Boot Admin server, self-registering client, Vue 3 UI, and custom UI extension locally on port 8080. | No root start script exists; server-ui README and application-dev.yml show building UI bundles then running sample-servlet with the dev,insecure profiles. | web | spring-boot-admin-server-ui/README.md:22, spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/resources/application-dev.yml:7, spring-boot-admin-samples/spring-boot-admin-sample-servlet/pom.xml:119 | not measured | 8080 | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/resources/application.yml:56 |  | `[{"root": "spring-boot-admin-server-ui", "argv": ["npm", "run", "build"], "declared_in": "spring-boot-admin-server-ui/package.json:6"}, {"root": "spring-boot-admin-samples/spring-boot-admin-sample-custom-ui", "argv": ["npm", "run", "build"], "declared_in": "spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json:7"}]` |  | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GITHUB_TOKEN | GitHub Actions token authenticating Maven snapshot deploys to GitHub Packages and GitHub release creation. | yes | de.codecentric:spring-boot-admin | release | .github/workflows/build-main.yml:89, .github/workflows/release-to-maven-central.yml:120, .github/milestones.sh:53 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-main.yml:89", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-to-maven-central.yml:120", "how": "secret"}]` |  |
| GH_TOKEN | GitHub token read by the scheduled issue-metrics workflow. | yes |  | release | .github/workflows/issue-metrics.yml:49 | yes |  | `[{"where": "ci", "at": ".github/workflows/issue-metrics.yml:49", "how": "secret"}]` |  |
| SEARCH_QUERY | GitHub search filter used by the monthly issue-metrics workflow. | no |  | release | .github/workflows/issue-metrics.yml:50 | no | .github/workflows/issue-metrics.yml:50 | `[{"where": "ci", "at": ".github/workflows/issue-metrics.yml:50", "how": "literal"}]` |  |
| SEMGREP_RULES | Semgrep rule pack executed by the manual vulnerability scan workflow. | no |  | tests | .github/workflows/vulnerability-scan.yml:25 | no | .github/workflows/vulnerability-scan.yml:25 | `[{"where": "ci", "at": ".github/workflows/vulnerability-scan.yml:25", "how": "literal"}]` |  |
| MAVEN_USERNAME | Sonatype Central Portal publishing username injected into .settings.xml during releases. | yes | de.codecentric:spring-boot-admin | release | .settings.xml:8, .github/workflows/release-to-maven-central.yml:75 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-to-maven-central.yml:75", "how": "secret"}]` |  |
| MAVEN_PASSWORD | Sonatype Central Portal publishing token injected into .settings.xml during releases. | yes | de.codecentric:spring-boot-admin | release | .settings.xml:9, .github/workflows/release-to-maven-central.yml:76 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-to-maven-central.yml:76", "how": "secret"}]` |  |
| MAVEN_GPG_PRIVATE_KEY | Armored GPG private key imported by setup-java to sign Maven Central release artifacts. | yes | de.codecentric:spring-boot-admin | release | .github/workflows/release-to-maven-central.yml:51 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-to-maven-central.yml:51", "how": "secret"}]` |  |
| MAVEN_GPG_PASSPHRASE | Passphrase unlocking the GPG signing key for Maven Central artifact signing. | yes | de.codecentric:spring-boot-admin | release | .settings.xml:16, .github/workflows/release-to-maven-central.yml:55, .github/workflows/release-to-maven-central.yml:77 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-to-maven-central.yml:55", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-to-maven-central.yml:77", "how": "secret"}]` |  |
| JDK_JAVA_OPTIONS | JVM --add-opens flags supplied during the Maven Central release deploy step. | no | de.codecentric:spring-boot-admin | release | .github/workflows/release-to-maven-central.yml:74 | no | .github/workflows/release-to-maven-central.yml:74 | `[{"where": "ci", "at": ".github/workflows/release-to-maven-central.yml:74", "how": "literal"}]` |  |
| PROJECT_VERSION | Project version string embedded into the Vite frontend bundle (__PROJECT_VERSION__). | no | spring-boot-admin-server-ui, spring-boot-admin-sample-custom-ui | builds | spring-boot-admin-server-ui/vite.config.mts:24 | no | spring-boot-admin-server-ui/vite.config.mts:24 | `[{"where": "script", "at": "spring-boot-admin-server-ui/pom.xml:253", "how": "reference"}, {"where": "script", "at": "spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/pom.xml:70", "how": "reference"}]` |  |
| NODE_ENV | Controls Vue devtools enablement and production build mode in Vite and Docusaurus. | no | spring-boot-admin-server-ui, spring-boot-admin-sample-custom-ui, site | builds | spring-boot-admin-server-ui/vite.config.mts:16, spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/vite.config.js:30 | no |  | `[{"where": "script", "at": "spring-boot-admin-docs/pom.xml:44", "how": "literal"}, {"where": "script", "at": "spring-boot-admin-samples/spring-boot-admin-sample-custom-ui/package.json:8", "how": "literal"}]` |  |
| TEST | Disables viteStaticCopy targets when set to true during Vitest runs. | no | spring-boot-admin-server-ui | tests | spring-boot-admin-server-ui/vite.config.mts:17 | no |  |  |  |
| NPM_CONFIG_REGISTRY | Overrides the npm registry URL when building spring-boot-admin-server-ui with -PlocalNpm. | no | spring-boot-admin-server-ui | prepares | spring-boot-admin-server-ui/pom.xml:163 | no | spring-boot-admin-server-ui/pom.xml:42 | `[{"where": "script", "at": "spring-boot-admin-server-ui/pom.xml:163", "how": "reference"}]` |  |
| VERSION | Documentation version path segment used by Docusaurus baseUrl and current redirect templates. | no | site, de.codecentric:spring-boot-admin-docs | builds, release | spring-boot-admin-docs/src/site/docusaurus.config.ts:8, spring-boot-admin-docs/src/site/package.json:9 | no | spring-boot-admin-docs/src/site/docusaurus.config.ts:15 | `[{"where": "script", "at": "spring-boot-admin-docs/pom.xml:45", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy-documentation.yml:17", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release-to-maven-central.yml:16", "how": "reference"}]` | versioned documentation baseUrl and /current redirect |
| SBA_SAMPLE_JAR | Path to the packaged servlet sample JAR launched by Playwright webServer. | no | spring-boot-admin-e2e, de.codecentric:spring-boot-admin-sample-servlet | tests, starts | spring-boot-admin-e2e/playwright.config.ts:10 | no | spring-boot-admin-e2e/playwright.config.ts:11 | `[{"where": "docs", "at": "spring-boot-admin-e2e/README.md:65", "how": "literal"}]` |  |
| CI | Switches Playwright to CI mode (forbidOnly, 1 retry, 2 workers, GitHub reporter, no server reuse). | no | spring-boot-admin-e2e | tests | spring-boot-admin-e2e/playwright.config.ts:96 | no |  |  |  |
| EUREKA_SERVICE_URL | Base URL of the Eureka discovery server used by the Eureka sample. | no | de.codecentric:spring-boot-admin-sample-eureka | starts | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/resources/application.yml:19 | no | spring-boot-admin-samples/spring-boot-admin-sample-eureka/src/main/resources/application.yml:19 | `[{"where": "compose", "at": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:27", "how": "literal"}]` |  |
| EUREKA_INSTANCE_PREFER_IP_ADDRESS | Configures Eureka sample services in Docker Compose to register by container IP. | no | de.codecentric:spring-boot-admin-sample-eureka | starts | spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:28 | no |  | `[{"where": "compose", "at": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:28", "how": "literal"}]` |  |
| LOGGING_FILE | Log file path inside the Eureka sample admin container. | no | de.codecentric:spring-boot-admin-sample-eureka | starts | spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:29 | no |  | `[{"where": "compose", "at": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:29", "how": "literal"}]` |  |
| AUTH | Boolean authentication toggle (no) passed to the demo MongoDB container in the Eureka sample compose stack. | no |  | starts | spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:98 | no |  | `[{"where": "compose", "at": "spring-boot-admin-samples/spring-boot-admin-sample-eureka/docker-compose.yml:98", "how": "literal"}]` |  |
| VCAP_APPLICATION | Cloud Foundry runtime JSON metadata activating CloudFoundry auto-configuration when present. | no | de.codecentric:spring-boot-admin-client, de.codecentric:spring-boot-admin-server | starts, tests | spring-boot-admin-client/src/main/java/de/codecentric/boot/admin/client/config/CloudFoundryApplicationProperties.java:26, spring-boot-admin-server/src/test/java/de/codecentric/boot/admin/server/config/AdminServerCloudFoundryAutoConfigurationTest.java:52 | no |  |  | Cloud Foundry instance ID and GoRouter header routing |
| TRAVIS | Activates the legacy travis Maven profile in spring-boot-admin-samples to skip JaCoCo. | no | de.codecentric:spring-boot-admin-samples | builds, tests | spring-boot-admin-samples/pom.xml:113 | no |  |  |  |
| MAVEN_USER_HOME | Directory where the Maven Wrapper caches the downloaded Maven 3.10.2 distribution. | no | de.codecentric:spring-boot-admin | prepares, builds, tests | mvnw:145 | no | mvnw:145 |  |  |
| MVNW_USERNAME | Optional HTTP Basic username for downloading the Maven Wrapper distribution. | yes | de.codecentric:spring-boot-admin | prepares | mvnw:209 | no |  |  | authenticated Maven Wrapper download |
| MVNW_PASSWORD | Optional HTTP Basic password for downloading the Maven Wrapper distribution. | yes | de.codecentric:spring-boot-admin | prepares | mvnw:189 | no |  |  | authenticated Maven Wrapper download |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| de.codecentric:spring-boot-admin-sample-servlet | Sign-in Screen | form | <form class="w-5/6 md:1/2 max-w-lg" method="post"> | Spring Security form login on /login in the secured servlet sample using the seeded in-memory demo user. | spring-boot-admin-server-ui/src/main/frontend/login/login.vue:2 | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:80 | `{"from": "seed", "env": [], "at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:102", "user": "user"}` | Form sign-in and session creation, Session sign-out, Live applications dashboard and SSE stream |
| de.codecentric:spring-boot-admin-sample-servlet | Sign-in Screen | form | <form class="w-5/6 md:1/2 max-w-lg" method="post"> | Form login credentials used by Playwright E2E auth.setup.ts and security.spec.ts against the secure /admin scenario. | spring-boot-admin-server-ui/src/main/frontend/login/login.vue:2 | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:80 | `{"from": "fixture", "env": [], "at": "spring-boot-admin-e2e/tests/fixtures.ts:3", "user": "user"}` | tests of spring-boot-admin-e2e, Form sign-in and session creation |
| de.codecentric:spring-boot-admin-sample-servlet |  | basic | .httpBasic(Customizer.withDefaults()) | HTTP Basic authentication protecting client registration (/instances) and Actuator scraping when the secure profile is active. | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:82 | spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:102 | `{"from": "seed", "env": [], "at": "spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/resources/application-secure.yml:4", "user": "user"}` | Client self-registration, Periodic instance health polling and health group caching |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation, images, checkstyle, generated MSW worker, and repository metadata files (README.md, CONTRIBUTING.md, SECURITY.md, LICENSE.txt, images/, src/checkstyle/, src/main/frontend/assets/mockServiceWorker.js, .gnupg.tar.enc, .editorconfig, .gitattributes, .gitignore, .plumber.yaml, lombok.config, renovate.json, .github/CODEOWNERS, .github/ISSUE_TEMPLATE/, .github/copilot-instructions.md, .github/milestones.sh, .github/release.yml) are not owned by runtime nodes | Documentation, static screenshots, linter rules, generated Mock Service Worker script, encrypted GPG archive, and repository governance metadata outside runtime code. |
| Demo microservices referenced only in spring-boot-admin-sample-eureka/docker-compose.yml (springcloud/configserver, springcloud/customers, springcloud/stores, springcloud/customersui, tutum/mongodb, rabbitmq:4) are not promoted to separate system map nodes | They are third-party demo images used solely inside the Eureka sample compose stack to populate the dashboard with sample services, not dependencies of Spring Boot Admin itself. |
| Core Spring Boot Admin server does not ship a built-in user store or authentication provider; form login and HTTP Basic authentication are demonstrated in sample security configurations | Authentication is delegated to the host application's Spring Security configuration (as shown in spring-boot-admin-sample-servlet SecuritySecureConfig); Admin Web UI only provides the /login view and logout form. |

### Of the graph

| what | class |
| --- | --- |
| 255 JUnit 5 and Vitest test files (97 in spring-boot-admin-server, 118 in spring-boot-admin-server-ui [15 JUnit 5 and 103 Vitest], 20 in spring-boot-admin-client, 14 in spring-boot-admin-server-mcp, and 6 in spring-boot-admin-server-cloud) were not individually enumerated under entry_points.test (the 4 Playwright E2E specs and 6 sample JUnit 5 tests are enumerated) | large_surface_not_enumerated |
| Proxy routes /instances/{instanceId}/actuator/** and /applications/{applicationName}/actuator/** forward dynamically to 25+ Spring Boot Actuator sub-endpoints; representative UI callers in services/instance.ts and services/application.ts are joined to the servlet proxy handler (the reactive proxy handler mirrors the exact same paths when running on WebFlux) | dynamic_proxy_routing |
| Spring Boot Admin server exposes routes under an optional configurable spring.boot.admin.context-path prefix (via AdminControllerHandlerMapping); routes are listed without a context-path prefix | framework_routing |
| Vue UI views under spring-boot-admin-server-ui/src/main/frontend/views/ are discovered dynamically at build time via Vite import.meta.glob (views/index.ts:23) and registered at runtime into ViewRegistry alongside classpath custom UI extensions | dynamic_view_registration |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| de.codecentric:spring-boot-admin | No IDE or runtime debug launch configurations are committed anywhere in the repository | No .vscode/launch.json or debug script exists; Node --inspect and JVM JDWP are proposed for the primary web UI and servlet/reactive samples. | no_debug |
| spring-boot-admin-server-ui | Dev server ports for Vite (spring-boot-admin-server-ui, sample-custom-ui), Docusaurus (site), and Consul/ZooKeeper samples are not explicitly declared | vite.config.mts, docusaurus.config.ts, and the Consul/ZooKeeper application.yml files rely on framework defaults (5173, 4173, 3000, 8080). | port_not_declared |
| spring-boot-admin-server-ui | Non-lifecycle scripts in spring-boot-admin-server-ui: lint, lint:fix, format, format:fix | ESLint and Prettier lint/format scripts declared in spring-boot-admin-server-ui/package.json:14-17. | other_kind |
| spring-boot-admin-e2e | Non-lifecycle scripts in spring-boot-admin-e2e: report, typecheck, format, format:fix | Playwright HTML report viewer, TypeScript check, and Prettier scripts declared in spring-boot-admin-e2e/package.json:11-14 and run in .github/workflows/e2e.yml:52-53. | other_kind |
| de.codecentric:spring-boot-admin | Maven Checkstyle, spring-javaformat:apply, versions:set, and Semgrep vulnerability scan commands | Formatting, version bumping, and security scanning commands declared in pom.xml, CONTRIBUTING.md:12, and .github/workflows/vulnerability-scan.yml. | other_kind |
| de.codecentric:spring-boot-admin-sample-servlet | Hardcoded demo passwords in sample security configuration, application-secure.yml files, and Playwright fixtures | Literal demo credentials appear at spring-boot-admin-samples/spring-boot-admin-sample-servlet/src/main/java/de/codecentric/boot/admin/sample/SecuritySecureConfig.java:102, spring-boot-admin-e2e/tests/fixtures.ts:3, spring-boot-admin-samples/spring-boot-admin-sample-{servlet,reactive,war,hazelcast,eureka}/src/main/resources/application-secure.yml:5,10,14, spring-boot-admin-samples/spring-boot-admin-sample-consul/src/main/resources/application-secure.yml:5, spring-boot-admin-samples/spring-boot-admin-sample-consul/src/main/resources/application.yml:15, and spring-boot-admin-samples/spring-boot-admin-sample-zookeeper/src/main/resources/application.yml:14,41; values are omitted. | secret_in_source |
