# Asynqmon (`asynqmon`)

Written by `python tests/references/case_pages.py` from the references in `examples/asynqmon/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/hibiken/asynqmon |
| commit | d1b889456de3c98c22de24642b6f836a29da3140 |
| licence | MIT |
| why | Go HTTP server and embeddable net/http library (gorilla/mux + go:embed) monitoring Asynq Redis task queues with an optional Prometheus metrics exporter and query proxy, paired with a React/TypeScript SPA in ui/ whose compiled build is checked in. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 52 |
| flows | 23 |
| flow steps | 151 |
| modules | 2 |
| entry points | 82 |
| routes joined to callers | 64 |
| external calls | 12 |
| stores | 8 |
| declared commands | 24 |
| proposed commands | 1 |
| environment variables | 23 |
| of which secret | 4 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asynqmon | altro |  |  |  | Web console for monitoring and administering Asynq Redis task queues: a Go net/http handler library with an embedded React single-page app, a standalone command-line server with an optional Prometheus metrics exporter, and a Prometheus-backed metrics view. | handler.go, static.go, conversion_helpers.go, queue_handlers.go, task_handlers.go, group_handlers.go, server_handlers.go, scheduler_entry_handlers.go, redis_info_handlers.go, metrics_handler.go, example_test.go, go.mod, go.sum, cmd, ui, Makefile, Dockerfile, .dockerignore, .github | `[{"at": "README.md:3", "has": "Web UI for monitoring & administering"}, {"at": "go.mod:1", "has": "module github.com/hibiken/asynqmon"}]` |  |  |  |  |  |  |
| Web console | applicazione |  | Asynqmon | Browser | React 16, Redux Toolkit and Material-UI single-page app (Create React App) with the queues, queue tasks, task info, servers, schedulers, Redis, metrics and settings screens; its compiled build in ui/build is checked in and embedded in the Go handler. | ui | `[{"at": "ui/package.json:2", "has": "\"name\": \"ui\""}, {"at": "ui/src/index.tsx:25", "has": "ReactDOM.render("}]` |  |  |  |  |  |  |
| Monitoring HTTP handler | servizio o API |  | Asynqmon |  | Importable Go package asynqmon: New(Options) builds a gorilla/mux router under an optional RootPath with the /api JSON routes over the Asynq inspector and Redis, an optional read-only guard, and a fallback that serves the embedded web console. | handler.go, static.go, conversion_helpers.go, queue_handlers.go, task_handlers.go, group_handlers.go, server_handlers.go, scheduler_entry_handlers.go, redis_info_handlers.go, metrics_handler.go, example_test.go | `[{"at": "handler.go:59", "has": "func New(opts Options) *HTTPHandler"}, {"at": "handler.go:103", "has": "mux.NewRouter().PathPrefix(opts.RootPath).Subrouter()"}]` |  |  |  |  |  |  |
| Standalone server | servizio o API |  | Asynqmon |  | Command-line program cmd/asynqmon: reads flags and environment variables, connects to Redis, mounts the monitoring handler behind CORS on an http.Server (port 8080 by default) and optionally exposes Prometheus metrics on /metrics. | cmd/asynqmon | `[{"at": "cmd/asynqmon/main.go:179", "has": "srv := &http.Server{"}, {"at": "cmd/asynqmon/main.go:186", "has": "Asynq Monitoring WebUI server is listening on port"}]` |  |  |  |  |  |  |
| Asynq queue store | database |  | Asynqmon | Redis | The Redis data of the monitored Asynq deployment (queues, tasks in every state, groups, servers, scheduler entries and daily statistics), reached through a go-redis client and the Asynq inspector; its key layout is defined by the asynq library. | handler.go::New, cmd/asynqmon/main.go::makeRedisConnOpt, conversion_helpers.go | `[{"at": "handler.go:67", "has": "asynq.NewInspector(opts.RedisConnOpt)"}, {"at": "cmd/asynqmon/main.go:94", "has": "func makeRedisConnOpt(cfg *Config)"}]` |  |  |  |  |  |  |
| Build and release | altro |  | Asynqmon |  | Makefile targets, the multi-stage Dockerfile and the GitHub Actions workflows that build the console, the Go binary and the container image and publish them. | Makefile, Dockerfile, .dockerignore, .github | `[{"at": "Makefile:14", "has": "build: assets"}, {"at": "Dockerfile:60", "has": "ENTRYPOINT [\"/asynqmon\"]"}]` |  |  |  |  |  |  |
| Queues | schermata |  | Web console | Browser | Home screen: queue size and tasks processed charts, daily statistics, and the queues table with pause, resume and delete actions. | ui/src/views/DashboardView.tsx, ui/src/components/QueuesOverviewTable.tsx, ui/src/components/DeleteQueueConfirmationDialog.tsx, ui/src/components/QueueSizeChart.tsx, ui/src/components/ProcessedTasksChart.tsx, ui/src/components/DailyStatsChart.tsx | `[{"at": "ui/src/App.tsx:226", "has": "primary=\"Queues\""}, {"at": "ui/src/App.tsx:295", "has": "<Route exact path={paths.HOME}>"}]` |  |  |  |  |  |  |
| Queue tasks | schermata |  | Web console | Browser | Queue page with one tab per task state (active, pending, aggregating, scheduled, retry, archived, completed): paginated task tables, task ID search, and single, batch and bulk run, archive, delete and cancel actions. | ui/src/views/TasksView.tsx, ui/src/components/TasksTableContainer.tsx, ui/src/components/TasksTable.tsx, ui/src/components/ActiveTasksTable.tsx, ui/src/components/PendingTasksTable.tsx, ui/src/components/AggregatingTasksTable.tsx, ui/src/components/AggregatingTasksTableContainer.tsx, ui/src/components/GroupSelect.tsx, ui/src/components/ScheduledTasksTable.tsx, ui/src/components/RetryTasksTable.tsx, ui/src/components/ArchivedTasksTable.tsx, ui/src/components/CompletedTasksTable.tsx, ui/src/components/QueueBreadcrumb.tsx, ui/src/components/QueueInfoBanner.tsx, ui/src/components/TableActions.tsx, ui/src/components/TablePaginationActions.tsx | `[{"at": "ui/src/App.tsx:280", "has": "<Route exact path={paths.QUEUE_DETAILS}>"}, {"at": "ui/src/paths.ts:6", "has": "QUEUE_DETAILS: `${window.ROOT_PATH}/queues/:qname`"}]` |  |  |  |  |  |  |
| Task info | schermata |  | Web console | Browser | Details of one task: state, type, payload, result, retries, errors and deadlines. | ui/src/views/TaskDetailsView.tsx | `[{"at": "ui/src/views/TaskDetailsView.tsx:109", "has": "Task Info"}, {"at": "ui/src/App.tsx:277", "has": "<Route exact path={paths.TASK_DETAILS}>"}]` |  |  |  |  |  |  |
| Servers | schermata |  | Web console | Browser | List of the running Asynq worker servers with their queues, concurrency and active workers. | ui/src/views/ServersView.tsx, ui/src/components/ServersTable.tsx | `[{"at": "ui/src/App.tsx:231", "has": "primary=\"Servers\""}, {"at": "ui/src/App.tsx:286", "has": "<Route exact path={paths.SERVERS}>"}]` |  |  |  |  |  |  |
| Schedulers | schermata |  | Web console | Browser | List of periodic scheduler entries with a history dialog of their enqueue events. | ui/src/views/SchedulersView.tsx, ui/src/components/SchedulerEntriesTable.tsx, ui/src/components/SchedulerEnqueueEventsTable.tsx | `[{"at": "ui/src/App.tsx:236", "has": "primary=\"Schedulers\""}, {"at": "ui/src/App.tsx:283", "has": "<Route exact path={paths.SCHEDULERS}>"}]` |  |  |  |  |  |  |
| Redis info | schermata |  | Web console | Browser | Redis server information (version, uptime, memory, clients, persistence) and, for a cluster, the cluster nodes and the key slot of each queue. | ui/src/views/RedisInfoView.tsx, ui/src/components/QueueLocationTable.tsx | `[{"at": "ui/src/App.tsx:241", "has": "primary=\"Redis\""}, {"at": "ui/src/App.tsx:289", "has": "<Route exact path={paths.REDIS}>"}]` |  |  |  |  |  |  |
| Metrics | schermata |  | Web console | Browser | Time-series charts of tasks processed and failed, error rate, queue size, latency, memory and task counts by state, shown in the menu only when a Prometheus address is configured. | ui/src/views/MetricsView.tsx, ui/src/components/MetricsFetchControls.tsx, ui/src/components/QueueMetricsChart.tsx | `[{"at": "ui/src/App.tsx:244", "has": "window.PROMETHEUS_SERVER_ADDRESS &&"}, {"at": "ui/src/App.tsx:298", "has": "<Route exact path={paths.QUEUE_METRICS}>"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Web console | Browser | Polling interval slider and theme selection (light, dark, system default). | ui/src/views/SettingsView.tsx | `[{"at": "ui/src/App.tsx:256", "has": "primary=\"Settings\""}, {"at": "ui/src/views/SettingsView.tsx:84", "has": "Polling Interval"}]` |  |  |  |  |  |  |
| Page not found | schermata |  | Web console | Browser | Fallback screen for an unknown console path. | ui/src/views/PageNotFoundView.tsx | `[{"at": "ui/src/App.tsx:301", "has": "<Route path=\"*\">"}]` |  |  |  |  |  |  |
| Application state store | funzionalità |  | Web console |  | Redux Toolkit store with one slice per resource (settings, queues, tasks, groups, servers, scheduler entries, snackbar, queue stats, Redis, metrics), thunk actions that call the API client, and the polling hook. | ui/src/store.ts, ui/src/actions, ui/src/reducers, ui/src/hooks/index.tsx | `[{"at": "ui/src/store.ts:14", "has": "const rootReducer = combineReducers({"}, {"at": "ui/src/hooks/index.tsx:6", "has": "export function usePolling"}]` |  |  |  |  |  |  |
| API client | funzionalità |  | Web console |  | Axios functions for every /api route; the base URL is ROOT_PATH/api in a production build and http://localhost:8080 plus ROOT_PATH/api in development. | ui/src/api.ts | `[{"at": "ui/src/api.ts:7", "has": "const getBaseUrl = () =>"}, {"at": "ui/src/api.ts:10", "has": "http://localhost:8080${window.ROOT_PATH}/api"}]` |  |  |  |  |  |  |
| Server flags loader | funzionalità |  | Web console |  | Reads the root path, Prometheus address and read-only flag that the Go server writes into index.html through /[[ ]] template actions, with fallbacks when the page was not rendered by the server. | ui/src/parseFlags.ts, ui/public/index.html, ui/src/global.d.ts | `[{"at": "ui/public/index.html:54", "has": "window.FLAG_PROMETHEUS_SERVER_ADDRESS = \"/[[.PrometheusAddr]]\""}, {"at": "ui/src/parseFlags.ts:6", "has": "export default function parseFlagsUnderWindow()"}]` |  |  |  |  |  |  |
| Saved UI settings | entità |  | Web console | Browser | The settings slice (polling interval, theme, drawer, rows per page, daily stats chart) saved as JSON under the asynqmon:state key of the browser's localStorage and loaded at start. | ui/src/localStorage.ts, store:localStorage/asynqmon:state | `[{"at": "ui/src/localStorage.ts:4", "has": "const LOCAL_STORAGE_KEY = \"asynqmon:state\""}, {"at": "ui/src/localStorage.ts:28", "has": "localStorage.setItem(LOCAL_STORAGE_KEY, serializedState)"}]` |  |  |  |  |  |  |
| Queue routes | servizio o API |  | Monitoring HTTP handler |  | List, inspect, delete, pause and resume queues, and return 90 days of daily processed and failed counts per queue. | queue_handlers.go | `[{"at": "handler.go:118", "has": "api.HandleFunc(\"/queues\", newListQueuesHandlerFunc(inspector))"}, {"at": "handler.go:125", "has": "api.HandleFunc(\"/queue_stats\""}]` | GET /api/queues, GET /api/queues/{qname}, DELETE /api/queues/{qname}, POST /api/queues/{qname}:pause, POST /api/queues/{qname}:resume, GET /api/queue_stats |  |  |  |  |  |
| Task routes | servizio o API |  | Monitoring HTTP handler |  | List tasks by state with pagination, read one task, and cancel, run, archive or delete tasks one by one, by batch of IDs or all at once (53 routes in all). | task_handlers.go | `[{"at": "handler.go:128", "has": "\"/queues/{qname}/active_tasks\""}, {"at": "handler.go:187", "has": "\"/queues/{qname}/tasks/{task_id}\""}]` | GET /api/queues/{qname}/active_tasks, POST /api/queues/{qname}/active_tasks/{task_id}:cancel, GET /api/queues/{qname}/pending_tasks, GET /api/queues/{qname}/scheduled_tasks, GET /api/queues/{qname}/retry_tasks, GET /api/queues/{qname}/archived_tasks, GET /api/queues/{qname}/completed_tasks, GET /api/queues/{qname}/groups/{gname}/aggregating_tasks, GET /api/queues/{qname}/tasks/{task_id} |  |  |  |  |  |
| Group routes | servizio o API |  | Monitoring HTTP handler |  | List the aggregation groups of a queue with their sizes. | group_handlers.go | `[{"at": "handler.go:190", "has": "api.HandleFunc(\"/queues/{qname}/groups\", newListGroupsHandlerFunc(inspector))"}]` | GET /api/queues/{qname}/groups |  |  |  |  |  |
| Server routes | servizio o API |  | Monitoring HTTP handler |  | List the Asynq worker servers and their active workers. | server_handlers.go | `[{"at": "handler.go:193", "has": "api.HandleFunc(\"/servers\""}]` | GET /api/servers |  |  |  |  |  |
| Scheduler entry routes | servizio o API |  | Monitoring HTTP handler |  | List the periodic scheduler entries and the enqueue events of one entry. | scheduler_entry_handlers.go | `[{"at": "handler.go:196", "has": "api.HandleFunc(\"/scheduler_entries\""}, {"at": "handler.go:197", "has": "/scheduler_entries/{entry_id}/enqueue_events"}]` | GET /api/scheduler_entries, GET /api/scheduler_entries/{entry_id}/enqueue_events |  |  |  |  |  |
| Redis info routes | servizio o API |  | Monitoring HTTP handler |  | Return the parsed INFO of a single Redis server, or CLUSTER INFO, CLUSTER NODES and the key slot and nodes of each queue for a Redis cluster. | redis_info_handlers.go | `[{"at": "handler.go:202", "has": "newRedisClusterInfoHandlerFunc(c, inspector)"}, {"at": "handler.go:204", "has": "newRedisInfoHandlerFunc(c)"}]` | GET /api/redis_info |  |  |  |  |  |
| Metrics query route | servizio o API |  | Monitoring HTTP handler |  | Send nine PromQL range queries over asynq_* metrics to the configured Prometheus server concurrently and return the raw results together. | metrics_handler.go | `[{"at": "handler.go:208", "has": "newGetMetricsHandlerFunc(http.DefaultClient, opts.PrometheusAddress)"}, {"at": "metrics_handler.go:134", "has": "const prometheusAPIPath = \"/api/v1/query_range\""}]` | GET /api/metrics |  |  |  |  |  |
| Web console asset handler | servizio o API |  | Monitoring HTTP handler |  | Fallback of the router: serves the files of ui/build embedded with go:embed and renders index.html as a Go template (delimiters /[[ ]]) with the root path, Prometheus address and read-only flag, also for unknown paths. | static.go, ui/build | `[{"at": "handler.go:99", "has": "//go:embed ui/build/*"}, {"at": "static.go:59", "has": "Delims(\"/[[\", \"]]\")"}]` | GET / |  |  |  |  |  |
| Read-only guard | funzionalità |  | Monitoring HTTP handler |  | Middleware on the /api subrouter, active when ReadOnly is set, that refuses every non-GET request with 405. | handler.go::restrictToReadOnly | `[{"at": "handler.go:212", "has": "api.Use(restrictToReadOnly)"}, {"at": "handler.go:232", "has": "API Server is running in read-only mode"}]` |  |  |  |  |  |  |
| Payload and result formatters | funzionalità |  | Monitoring HTTP handler |  | Turn task payload and result bytes into the text shown in the console (non-printable bytes are replaced by a notice); replaceable through Options. | conversion_helpers.go::DefaultPayloadFormatter, conversion_helpers.go::DefaultResultFormatter | `[{"at": "conversion_helpers.go:44", "has": "var DefaultPayloadFormatter = PayloadFormatterFunc("}, {"at": "conversion_helpers.go:54", "has": "var DefaultResultFormatter = ResultFormatterFunc("}]` |  |  |  |  |  |  |
| Command-line configuration | funzionalità |  | Standalone server |  | Flags with environment-variable defaults for the port, the Redis connection (address, DB, password, URL, TLS, cluster nodes), payload and result lengths, the metrics exporter, the Prometheus address and read-only mode. | cmd/asynqmon/main.go::parseFlags | `[{"at": "cmd/asynqmon/main.go:56", "has": "func parseFlags(progname string, args []string)"}, {"at": "cmd/asynqmon/main.go:62", "has": "getEnvOrDefaultInt(\"PORT\", 8080)"}]` |  |  |  |  |  |  |
| Prometheus metrics exporter | servizio o API |  | Standalone server |  | Optional /metrics endpoint (enable-metrics-exporter) exposing the Asynq queue metrics collector and the process and Go collectors in the Prometheus format. | cmd/asynqmon/main.go::main | `[{"at": "cmd/asynqmon/main.go:171", "has": "metrics.NewQueueMetricsCollector(inspector)"}, {"at": "cmd/asynqmon/main.go:176", "has": "mux.Handle(\"/metrics\""}]` | GET /metrics |  |  |  |  |  |
| Queue | entità |  | Asynq queue store | Asynq queue store | An Asynq queue with its size, memory usage, latency, counts by task state, processed and failed totals and paused flag. | conversion_helpers.go::queueStateSnapshot, store:redis/queues | `[{"at": "conversion_helpers.go:78", "has": "type queueStateSnapshot struct"}, {"at": "queue_handlers.go:27", "has": "inspector.GetQueueInfo(qname)"}]` |  |  |  |  |  |  |
| Task | entità |  | Asynq queue store | Asynq queue store | An Asynq task in one of the states active, pending, aggregating, scheduled, retry, archived or completed, with type, payload, result and retry data. | conversion_helpers.go::taskInfo, conversion_helpers.go::baseTask, store:redis/tasks | `[{"at": "conversion_helpers.go:163", "has": "type taskInfo struct"}, {"at": "task_handlers.go:735", "has": "inspector.GetTaskInfo(qname, taskid)"}]` |  |  |  |  |  |  |
| Aggregation group | entità |  | Asynq queue store | Asynq queue store | A group of tasks of a queue waiting to be aggregated, with its size. | conversion_helpers.go::groupInfo, store:redis/groups | `[{"at": "conversion_helpers.go:466", "has": "type groupInfo struct"}, {"at": "group_handlers.go:20", "has": "inspector.Groups(qname)"}]` |  |  |  |  |  |  |
| Worker server | entità |  | Asynq queue store | Asynq queue store | A running Asynq server process with its host, PID, concurrency, queue priorities, status and active workers. | conversion_helpers.go::serverInfo, conversion_helpers.go::workerInfo, store:redis/servers | `[{"at": "conversion_helpers.go:545", "has": "type serverInfo struct"}, {"at": "server_handlers.go:21", "has": "inspector.Servers()"}]` |  |  |  |  |  |  |
| Scheduler entry | entità |  | Asynq queue store | Asynq queue store | A periodic task registered by an Asynq scheduler, with its spec, task type, payload and next and previous enqueue times. | conversion_helpers.go::schedulerEntry, store:redis/scheduler_entries | `[{"at": "conversion_helpers.go:486", "has": "type schedulerEntry struct"}, {"at": "scheduler_entry_handlers.go:19", "has": "inspector.SchedulerEntries()"}]` |  |  |  |  |  |  |
| Scheduler enqueue event | entità |  | Asynq queue store | Asynq queue store | One enqueue of a scheduler entry: the task ID and the time it was enqueued. | conversion_helpers.go::schedulerEnqueueEvent, store:redis/scheduler_enqueue_events | `[{"at": "conversion_helpers.go:525", "has": "type schedulerEnqueueEvent struct"}, {"at": "scheduler_entry_handlers.go:46", "has": "inspector.ListSchedulerEnqueueEvents("}]` |  |  |  |  |  |  |
| Daily queue statistics | entità |  | Asynq queue store | Asynq queue store | Per-queue, per-day counts of processed and failed tasks. | conversion_helpers.go::dailyStats, store:redis/queue_daily_stats | `[{"at": "conversion_helpers.go:137", "has": "type dailyStats struct"}, {"at": "queue_handlers.go:126", "has": "inspector.History(qname, numdays)"}]` |  |  |  |  |  |  |
| Build scripts and container image | altro |  | Build and release |  | Makefile targets assets, api, build and docker, and a three-stage Dockerfile (Node frontend build, Go 1.18 backend build, scratch image with the asynqmon binary as entry point). | Makefile, Dockerfile, .dockerignore | `[{"at": "Makefile:4", "has": "assets:"}, {"at": "Dockerfile:28", "has": "FROM golang:1.18-alpine AS backend"}]` |  |  |  |  |  |  |
| CI workflows | altro |  | Build and release | Github Actions | GitHub Actions workflows for release binaries, the Docker Hub image and CodeQL analysis, plus the Dependabot configuration for ui. | .github/workflows/release.yml, .github/workflows/docker-image-publish.yml, .github/workflows/codeql-analysis.yml, .github/dependabot.yml, .github/FUNDING.yml | `[{"at": ".github/workflows/release.yml:1", "has": "name: Release"}, {"at": ".github/workflows/docker-image-publish.yml:1", "has": "name: Publish Docker image"}]` |  |  |  |  |  |  |
| Operator | attore | external |  |  | Person who runs asynqmon and uses the console to watch and administer queues, tasks, servers and schedulers. |  | `[{"at": "README.md:72", "has": "To use the defaults, simply run and open http://localhost:8080."}]` |  | ui/src/App.tsx:226, README.md:72 |  |  |  |  |
| Developer | attore | external |  |  | Person who builds, releases and publishes asynqmon. |  | `[{"at": "Makefile:8", "has": "This target skips the overhead of building UI assets."}]` |  | Makefile:10, .github/workflows/release.yml:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser that loads the console, runs the React app and keeps its settings in localStorage. |  | `[{"at": "ui/package.json:46", "has": "\"browserslist\": {"}]` |  | ui/package.json:46, ui/public/index.html:57 |  |  |  |  |
| Redis | database | external |  |  | Redis server, sentinel group or cluster holding the Asynq data; 127.0.0.1:6379 by default. |  | `[{"at": "cmd/asynqmon/main.go:63", "has": "getEnvDefaultString(\"REDIS_ADDR\", \"127.0.0.1:6379\")"}]` |  | cmd/asynqmon/main.go:63, handler.go:63, redis_info_handlers.go:37 | redis | provider | store of the monitored Asynq queues and tasks | Redis protocol through go-redis and the Asynq inspector, to a single server, a sentinel failover group or a cluster |
| Prometheus | servizio o API | external |  |  | Optional Prometheus server whose address is set with prometheus-addr. |  | `[{"at": "cmd/asynqmon/main.go:73", "has": "getEnvDefaultString(\"PROMETHEUS_ADDR\", \"\")"}]` |  | metrics_handler.go:134, metrics_handler.go:193, cmd/asynqmon/main.go:73, cmd/asynqmon/main.go:176 | prometheus | provider | time-series backend of the metrics view and scraper of the exported queue metrics | HTTP range queries to /api/v1/query_range; scrapes /metrics when the exporter is enabled |
| Asynq worker servers | servizio o API | external |  |  | The applications built with the asynq library whose task processing asynqmon monitors; they are not part of this repository. |  | `[{"at": "task_handlers.go:81", "has": "inspector.CancelProcessing(id)"}]` |  | handler.go:67, server_handlers.go:21, task_handlers.go:81 |  | piattaforma di integrazione | the monitored Asynq servers and schedulers that produce the queue data and run the tasks | shared Redis data read and changed through the Asynq inspector |
| Google Fonts | servizio o API | external |  |  | Google Fonts stylesheets linked from the console's index.html. |  | `[{"at": "ui/public/index.html:46", "has": "https://fonts.googleapis.com/css?family=Roboto"}]` |  | ui/public/index.html:46, ui/public/index.html:50 | google | provider | Roboto web font and Material Icons | stylesheet links loaded by the browser |
| Docker Hub | altro | external |  |  | Docker Hub repository hibiken/asynqmon. |  | `[{"at": ".github/workflows/docker-image-publish.yml:24", "has": "images: hibiken/asynqmon"}]` |  | .github/workflows/docker-image-publish.yml:24, .github/workflows/docker-image-publish.yml:31, Dockerfile:6 | docker-hub | provider | registry of the published hibiken/asynqmon image and source of the base images | docker login and Buildx push from CI; base image pulls in the Dockerfile |
| GitHub Releases | servizio o API | external |  |  | GitHub release of the repository to which the darwin, linux and windows archives are uploaded. |  | `[{"at": ".github/workflows/release.yml:47", "has": "actions/upload-release-asset@v1"}]` |  | .github/workflows/release.yml:47, .github/workflows/release.yml:32 | github | provider | host of the release binaries | release asset upload from the release workflow |
| Github Actions | servizio o API | external |  |  | GitHub-hosted ubuntu-latest runners that run the three workflows. |  | `[{"at": ".github/workflows/release.yml:10", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/release.yml:10, .github/workflows/docker-image-publish.yml:14, .github/workflows/codeql-analysis.yml:19 | github.actions | provider | CI runner | workflow files in .github/workflows |
| GitHub CodeQL | servizio o API | external |  |  | GitHub code scanning with CodeQL for go and javascript. |  | `[{"at": ".github/workflows/codeql-analysis.yml:24", "has": "language: [\"go\", \"javascript\"]"}]` |  | .github/workflows/codeql-analysis.yml:35, .github/workflows/codeql-analysis.yml:60 | github.codeql | provider | static security analysis of the Go and JavaScript code | CodeQL init, autobuild and analyze actions |
| Dependabot | servizio o API | external |  |  | GitHub Dependabot watching the npm manifest in /ui (the Go module is not watched). |  | `[{"at": ".github/dependabot.yml:9", "has": "directory: \"/ui\""}]` |  | .github/dependabot.yml:8 | dependabot | provider | daily npm dependency updates of the console | dependabot.yml version-update configuration |

## 4. Flows

### Queue overview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Queues, Application state store, API client, Queue routes, Queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queues | Queues link of the side menu, then polling every pollInterval seconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Queues | queues table and queue size chart refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Queues | opening the Queues page | attiva | ui/src/App.tsx:225 | to={paths.HOME} |
| 2 | Queues | Application state store | queue list request repeated every polling interval | chiama | ui/src/views/DashboardView.tsx:106 | usePolling(listQueuesAsync, pollInterval) |
| 3 | Application state store | API client | list queues call | chiama | ui/src/actions/queuesActions.ts:106 | await listQueues() |
| 4 | API client | Queue routes | GET /api/queues | chiama | ui/src/api.ts:370 | getBaseUrl()}/queues` |
| 5 | Queue | Queue routes | queue names and queue info (size, counts by state, memory, latency, paused flag) | legge | queue_handlers.go:27 | inspector.GetQueueInfo(qname) |
| 6 | Queue routes | Application state store | queue state snapshots as JSON | trasferisce | ui/src/actions/queuesActions.ts:108 | LIST_QUEUES_SUCCESS |
| 7 | Application state store | Queues | queue list | legge | ui/src/views/DashboardView.tsx:69 | state.queues.data.map |

### Daily queue statistics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Queues, Application state store, API client, Queue routes, Daily queue statistics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queues | opening the Queues page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Queues | daily processed and failed chart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Queues | Application state store | queue statistics request on page load | chiama | ui/src/views/DashboardView.tsx:115 | listQueueStatsAsync() |
| 2 | Application state store | API client | list queue stats call | chiama | ui/src/actions/queueStatsActions.ts:33 | await listQueueStats() |
| 3 | API client | Queue routes | GET /api/queue_stats | chiama | ui/src/api.ts:399 | getBaseUrl()}/queue_stats` |
| 4 | Daily queue statistics | Queue routes | 90 days of processed and failed counts per queue | legge | queue_handlers.go:126 | inspector.History(qname, numdays) |
| 5 | Queue routes | Application state store | daily statistics by queue as JSON | trasferisce | ui/src/actions/queueStatsActions.ts:35 | LIST_QUEUE_STATS_SUCCESS |
| 6 | Application state store | Queues | daily statistics | legge | ui/src/views/DashboardView.tsx:75 | state.queueStats.data |

### Queue pause and resume

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Queues, Application state store, API client, Queue routes, Queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queues | pause or resume button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Queue | queue paused or resumed for every worker server |
| shown value | Queues | paused status in the queues table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Queues | pause or resume button of a queue row | attiva | ui/src/components/QueuesOverviewTable.tsx:330 | onClick={props.onPauseClick} |
| 2 | Queues | Application state store | pause or resume action for the queue | chiama | ui/src/views/DashboardView.tsx:242 | onPauseClick={props.pauseQueueAsync} |
| 3 | Application state store | API client | pause or resume call | chiama | ui/src/actions/queuesActions.ts:149 | await pauseQueue(qname) |
| 4 | API client | Queue routes | POST /api/queues/{qname}:pause or :resume | chiama | ui/src/api.ts:385 | /queues/${qname}:pause` |
| 5 | Queue routes | Queue | paused flag set or cleared | scrive | queue_handlers.go:92 | inspector.PauseQueue(qname) |
| 6 | Queue routes | Application state store | success status | trasferisce | ui/src/actions/queuesActions.ts:150 | PAUSE_QUEUE_SUCCESS |
| 7 | Application state store | Queues | queue paused state | legge | ui/src/views/DashboardView.tsx:69 | state.queues.data.map |

### Queue deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Queues, Application state store, API client, Queue routes, Queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queues | delete icon of a queue row and confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Queue | empty queue removed |
| shown value | Queues | queue gone from the table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Queues | delete button of the confirmation dialog | attiva | ui/src/components/DeleteQueueConfirmationDialog.tsx:87 | onClick={handleDeleteClick} |
| 2 | Queues | Application state store | delete queue action | chiama | ui/src/components/DeleteQueueConfirmationDialog.tsx:40 | props.deleteQueueAsync(props.queue.queue) |
| 3 | Application state store | API client | delete queue call | chiama | ui/src/actions/queuesActions.ts:128 | await deleteQueue(qname) |
| 4 | API client | Queue routes | DELETE /api/queues/{qname} | chiama | ui/src/api.ts:378 | getBaseUrl()}/queues/${qname}` |
| 5 | Queue routes | Queue | removal of the queue, refused with 400 while it still holds tasks | scrive | queue_handlers.go:72 | inspector.DeleteQueue(qname, false) |
| 6 | Queue routes | Application state store | 204 status | trasferisce | ui/src/actions/queuesActions.ts:131 | DELETE_QUEUE_SUCCESS |
| 7 | Application state store | Queues | queue list without the deleted queue | legge | ui/src/views/DashboardView.tsx:69 | state.queues.data.map |

### Task list by state

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Queue tasks, Application state store, API client, Task routes, Task, Queue, Payload and result formatters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queue tasks | task state tab of a queue, then polling |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Queue tasks | paginated task table of the state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Queue tasks | choice of a queue and a task state tab | attiva | ui/src/components/TasksTableContainer.tsx:186 | history.push(queueDetailsPath(props.queue, c.key)) |
| 2 | Queue tasks | Application state store | page of tasks request repeated every polling interval | chiama | ui/src/components/TasksTable.tsx:191 | listTasks(queue, pageOpts) |
| 3 | Application state store | API client | list tasks call for one state (retry shown; active, pending, aggregating, scheduled, archived and completed alike) | chiama | ui/src/actions/tasksActions.ts:1537 | await listRetryTasks(qname, pageOpts) |
| 4 | API client | Task routes | GET /api/queues/{qname}/retry_tasks with page and size | chiama | ui/src/api.ts:504 | /queues/${qname}/retry_tasks` |
| 5 | Task | Task routes | page of task records of the state | legge | task_handlers.go:214 | inspector.ListRetryTasks( |
| 6 | Queue | Task routes | queue info returned as the stats beside the tasks | legge | task_handlers.go:220 | inspector.GetQueueInfo(qname) |
| 7 | Task routes | Payload and result formatters | task payload bytes | chiama | task_handlers.go:230 | toRetryTasks(tasks, pf) |
| 8 | Payload and result formatters | Task routes | printable payload text | trasferisce | conversion_helpers.go:44 | DefaultPayloadFormatter |
| 9 | Task routes | Application state store | tasks and queue stats as JSON | trasferisce | ui/src/actions/tasksActions.ts:1539 | LIST_RETRY_TASKS_SUCCESS |
| 10 | Application state store | Queue tasks | tasks of the selected state | legge | ui/src/components/RetryTasksTable.tsx:38 | state.tasks.retryTasks.data |

### Task run, archive and deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Queue tasks, Application state store, API client, Task routes, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queue tasks | row, batch or bulk action button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | task state changed or task removed |
| shown value | Queue tasks | task leaves the table and a snackbar confirms |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Queue tasks | run, archive or delete button of a row, a selection or a whole state | attiva | ui/src/components/TasksTable.tsx:284 | onRunClick: props.runTask |
| 2 | Queue tasks | Application state store | run task action (retry tasks shown) | chiama | ui/src/components/RetryTasksTable.tsx:55 | runTask: runRetryTaskAsync |
| 3 | Application state store | API client | run task call | chiama | ui/src/actions/tasksActions.ts:1736 | await runRetryTask(queue, taskId) |
| 4 | API client | Task routes | POST /api/queues/{qname}/retry_tasks/{task_id}:run (and the :archive, DELETE, :batch_* and :*_all variants) | chiama | ui/src/api.ts:839 | /retry_tasks/${taskId}:run` |
| 5 | Task routes | Task | task moved to pending, archived or deleted | scrive | task_handlers.go:352 | inspector.RunTask(qname, taskid) |
| 6 | Task routes | Application state store | success status | trasferisce | ui/src/actions/tasksActions.ts:1737 | RUN_RETRY_TASK_SUCCESS |
| 7 | Application state store | Queue tasks | updated task list | legge | ui/src/components/RetryTasksTable.tsx:38 | state.tasks.retryTasks.data |

### Active task cancellation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Queue tasks, Application state store, API client, Task routes, Asynq worker servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queue tasks | cancel button on the Active tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Asynq worker servers | cancellation request delivered to the processing server |
| shown value | Queue tasks | task shown as canceling |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Queue tasks | cancel button of an active task | attiva | ui/src/components/TasksTable.tsx:293 | onCancelClick: props.cancelTask |
| 2 | Queue tasks | Application state store | cancel action | chiama | ui/src/components/ActiveTasksTable.tsx:40 | cancelTask: cancelActiveTaskAsync |
| 3 | Application state store | API client | cancel task call | chiama | ui/src/actions/tasksActions.ts:1649 | await cancelActiveTask(queue, taskId) |
| 4 | API client | Task routes | POST /api/queues/{qname}/active_tasks/{task_id}:cancel | chiama | ui/src/api.ts:445 | active_tasks/${taskId}:cancel` |
| 5 | Task routes | Asynq worker servers | cancellation signal for the in-progress task, sent by the Asynq inspector | chiama | task_handlers.go:81 | inspector.CancelProcessing(id) |
| 6 | Task routes | Application state store | success status | trasferisce | ui/src/actions/tasksActions.ts:1650 | CANCEL_ACTIVE_TASK_SUCCESS |
| 7 | Application state store | Queue tasks | active task marked as canceling | legge | ui/src/components/ActiveTasksTable.tsx:30 | state.tasks.activeTasks.data |

### Aggregation group list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Queue tasks, Application state store, API client, Group routes, Aggregation group, Queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queue tasks | Aggregating tab of a queue |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Queue tasks | group selector with sizes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Queue tasks | Application state store | groups request repeated every polling interval | chiama | ui/src/components/AggregatingTasksTableContainer.tsx:55 | usePolling(fetchGroups, pollInterval) |
| 2 | Application state store | API client | list groups call | chiama | ui/src/actions/groupsActions.ts:37 | await listGroups(qname) |
| 3 | API client | Group routes | GET /api/queues/{qname}/groups | chiama | ui/src/api.ts:407 | /queues/${qname}/groups` |
| 4 | Aggregation group | Group routes | group names and sizes | legge | group_handlers.go:20 | inspector.Groups(qname) |
| 5 | Queue | Group routes | queue info returned beside the groups | legge | group_handlers.go:25 | inspector.GetQueueInfo(qname) |
| 6 | Group routes | Application state store | groups and queue stats as JSON | trasferisce | ui/src/actions/groupsActions.ts:39 | LIST_GROUPS_SUCCESS |
| 7 | Application state store | Queue tasks | groups of the queue | legge | ui/src/components/AggregatingTasksTableContainer.tsx:28 | state.groups.data |

### Task info lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Queue tasks, Task info, Application state store, API client, Task routes, Task, Payload and result formatters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Queue tasks | task ID search field or task row |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Task info | task details page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Queue tasks | task ID search or row click | attiva | ui/src/components/TasksTableContainer.tsx:210 | taskDetailsPath(props.queue, searchQuery.trim()) |
| 2 | Queue tasks | Task info | navigation to the task page | attiva | ui/src/components/RetryTasksTable.tsx:90 | history.push(taskDetailsPath(task.queue, task.id)) |
| 3 | Task info | Application state store | task info request repeated every polling interval | chiama | ui/src/views/TaskDetailsView.tsx:84 | usePolling(fetchTaskInfo, pollInterval) |
| 4 | Application state store | API client | get task info call | chiama | ui/src/actions/tasksActions.ts:1434 | await getTaskInfo(qname, id) |
| 5 | API client | Task routes | GET /api/queues/{qname}/tasks/{task_id} | chiama | ui/src/api.ts:416 | /queues/${qname}/tasks/${id}` |
| 6 | Task | Task routes | task record in any state | legge | task_handlers.go:735 | inspector.GetTaskInfo(qname, taskid) |
| 7 | Task routes | Payload and result formatters | payload and result bytes | chiama | task_handlers.go:745 | toTaskInfo(info, pf, rf) |
| 8 | Payload and result formatters | Task routes | printable payload and result text | trasferisce | conversion_helpers.go:54 | DefaultResultFormatter |
| 9 | Task routes | Application state store | task info as JSON, or 404 when queue or task is unknown | trasferisce | ui/src/actions/tasksActions.ts:1436 | GET_TASK_INFO_SUCCESS |
| 10 | Application state store | Task info | task info | legge | ui/src/views/TaskDetailsView.tsx:27 | state.tasks.taskInfo.data |

### Worker server list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Servers, Application state store, API client, Server routes, Worker server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Servers | Servers link of the side menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Servers | servers table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Servers | opening the Servers page | attiva | ui/src/App.tsx:230 | to={paths.SERVERS} |
| 2 | Servers | Application state store | servers request repeated every polling interval | chiama | ui/src/views/ServersView.tsx:49 | usePolling(listServersAsync, pollInterval) |
| 3 | Application state store | API client | list servers call | chiama | ui/src/actions/serversActions.ts:32 | await listServers() |
| 4 | API client | Server routes | GET /api/servers | chiama | ui/src/api.ts:1031 | getBaseUrl()}/servers` |
| 5 | Worker server | Server routes | server records with their active workers | legge | server_handlers.go:21 | inspector.Servers() |
| 6 | Server routes | Application state store | servers as JSON | trasferisce | ui/src/actions/serversActions.ts:34 | LIST_SERVERS_SUCCESS |
| 7 | Application state store | Servers | server list | legge | ui/src/views/ServersView.tsx:36 | state.servers.data |

### Scheduler entry list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Schedulers, Application state store, API client, Scheduler entry routes, Scheduler entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Schedulers | Schedulers link of the side menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Schedulers | scheduler entries table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Schedulers | opening the Schedulers page | attiva | ui/src/App.tsx:235 | to={paths.SCHEDULERS} |
| 2 | Schedulers | Application state store | entries request repeated every polling interval | chiama | ui/src/views/SchedulersView.tsx:49 | usePolling(listSchedulerEntriesAsync, pollInterval) |
| 3 | Application state store | API client | list scheduler entries call | chiama | ui/src/actions/schedulerEntriesActions.ts:65 | await listSchedulerEntries() |
| 4 | API client | Scheduler entry routes | GET /api/scheduler_entries | chiama | ui/src/api.ts:1039 | getBaseUrl()}/scheduler_entries` |
| 5 | Scheduler entry | Scheduler entry routes | registered periodic entries | legge | scheduler_entry_handlers.go:19 | inspector.SchedulerEntries() |
| 6 | Scheduler entry routes | Application state store | entries as JSON | trasferisce | ui/src/actions/schedulerEntriesActions.ts:67 | LIST_SCHEDULER_ENTRIES_SUCCESS |
| 7 | Application state store | Schedulers | scheduler entries | legge | ui/src/views/SchedulersView.tsx:36 | state.schedulerEntries.data |

### Scheduler enqueue history

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Schedulers, Application state store, API client, Scheduler entry routes, Scheduler enqueue event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Schedulers | history button of a scheduler entry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Schedulers | enqueue history dialog |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Schedulers | history button of an entry | attiva | ui/src/components/SchedulerEntriesTable.tsx:310 | onClick={props.onShowHistoryClick} |
| 2 | Schedulers | Application state store | enqueue events request for the entry | chiama | ui/src/components/SchedulerEnqueueEventsTable.tsx:43 | listSchedulerEnqueueEventsAsync(entryId) |
| 3 | Application state store | API client | list enqueue events call | chiama | ui/src/actions/schedulerEntriesActions.ts:86 | await listSchedulerEnqueueEvents(entryId) |
| 4 | API client | Scheduler entry routes | GET /api/scheduler_entries/{entry_id}/enqueue_events | chiama | ui/src/api.ts:1049 | /scheduler_entries/${entryId}/enqueue_events` |
| 5 | Scheduler enqueue event | Scheduler entry routes | task IDs and enqueue times of the entry | legge | scheduler_entry_handlers.go:46 | inspector.ListSchedulerEnqueueEvents( |
| 6 | Scheduler entry routes | Application state store | enqueue events as JSON | trasferisce | ui/src/actions/schedulerEntriesActions.ts:88 | LIST_SCHEDULER_ENQUEUE_EVENTS_SUCCESS |
| 7 | Application state store | Schedulers | enqueue events of the entry | legge | ui/src/components/SchedulerEnqueueEventsTable.tsx:26 | getEnqueueEventsEntry(state.schedulerEntries, ownProps.entryId) |

### Redis server information

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Operator, Redis info, Application state store, API client, Redis info routes, Redis, Queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Redis info | Redis link of the side menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Redis info | Redis metric cards, raw INFO and queue locations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Redis info | opening the Redis page | attiva | ui/src/App.tsx:240 | to={paths.REDIS} |
| 2 | Redis info | Application state store | Redis info request repeated every polling interval | chiama | ui/src/views/RedisInfoView.tsx:56 | usePolling(getRedisInfoAsync, pollInterval) |
| 3 | Application state store | API client | get Redis info call | chiama | ui/src/actions/redisInfoActions.ts:34 | await getRedisInfo() |
| 4 | API client | Redis info routes | GET /api/redis_info | chiama | ui/src/api.ts:1057 | getBaseUrl()}/redis_info` |
| 5 | Redis | Redis info routes | INFO output, or CLUSTER INFO and CLUSTER NODES for a cluster | legge | redis_info_handlers.go:37 | client.Info(context.Background()) |
| 6 | Queue | Redis info routes | key slot and cluster nodes of each queue (cluster only) | legge | redis_info_handlers.go:78 | inspector.ClusterKeySlot(qname) |
| 7 | Redis info routes | Application state store | parsed and raw server information as JSON | trasferisce | ui/src/actions/redisInfoActions.ts:35 | GET_REDIS_INFO_SUCCESS |
| 8 | Application state store | Redis info | Redis information | legge | ui/src/views/RedisInfoView.tsx:31 | state.redis.data |

### Queue metrics charts

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Operator, Metrics, Application state store, API client, Metrics query route, Prometheus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Metrics | Metrics link and fetch controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Metrics | nine queue metrics charts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Metrics | opening the Metrics page and choosing range and queues | attiva | ui/src/App.tsx:246 | to={paths.QUEUE_METRICS} |
| 2 | Metrics | Application state store | metrics request with end time, duration and queues | chiama | ui/src/views/MetricsView.tsx:153 | getMetricsAsync(endTimeSec, durationSec, selectedQueues) |
| 3 | Application state store | API client | get metrics call | chiama | ui/src/actions/metricsActions.ts:38 | await getMetrics(endTime, duration, queues) |
| 4 | API client | Metrics query route | GET /api/metrics with endtime, duration and queues | chiama | ui/src/api.ts:1082 | /metrics?${queryString.stringify(params)}` |
| 5 | Metrics query route | Prometheus | nine PromQL range queries on /api/v1/query_range | chiama | metrics_handler.go:193 | client.Get(url) |
| 6 | Prometheus | Metrics query route | time-series results as JSON | legge | metrics_handler.go:198 | io.ReadAll(resp.Body) |
| 7 | Metrics query route | Application state store | combined metrics response | trasferisce | ui/src/actions/metricsActions.ts:39 | GET_METRICS_SUCCESS |
| 8 | Application state store | Metrics | metrics series | legge | ui/src/views/MetricsView.tsx:64 | state.metrics.data |

### Queue metrics export

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Command-line configuration, Prometheus metrics exporter, Prometheus, Queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Prometheus | GET /metrics scrape |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Prometheus | asynq_* queue metrics scraped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command-line configuration | Prometheus metrics exporter | enable-metrics-exporter flag | attiva | cmd/asynqmon/main.go:164 | if cfg.EnableMetricsExporter |
| 2 | Prometheus | Prometheus metrics exporter | scrape request GET /metrics | chiama | cmd/asynqmon/main.go:176 | mux.Handle("/metrics" |
| 3 | Queue | Prometheus metrics exporter | queue sizes, latency, memory and task counts read by the Asynq queue metrics collector | legge | cmd/asynqmon/main.go:171 | metrics.NewQueueMetricsCollector(inspector) |
| 4 | Prometheus metrics exporter | Prometheus | queue, process and Go metrics in the Prometheus format | trasferisce | cmd/asynqmon/main.go:176 | promhttp.HandlerFor(reg, promhttp.HandlerOpts{}) |

### Display settings persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Operator, Settings, Application state store, Saved UI settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | polling interval slider and theme select |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Saved UI settings | asynqmon:state key updated in localStorage |
| shown value | Settings | new interval and theme applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Settings | polling interval slider or theme choice | attiva | ui/src/views/SettingsView.tsx:94 | onChange={handleSliderValueChange} |
| 2 | Settings | Application state store | settings change action | chiama | ui/src/views/SettingsView.tsx:64 | props.pollIntervalChange(val as number) |
| 3 | Application state store | Saved UI settings | settings slice serialised as JSON | scrive | ui/src/localStorage.ts:28 | localStorage.setItem(LOCAL_STORAGE_KEY, serializedState) |
| 4 | Saved UI settings | Application state store | saved settings loaded as the initial state | legge | ui/src/store.ts:27 | const preloadedState = loadState() |
| 5 | Application state store | Settings | current polling interval and theme | legge | ui/src/views/SettingsView.tsx:44 | state.settings.pollInterval |

### Console page delivery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Web console asset handler, Command-line configuration, Server flags loader, API client, Web console, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET / or any unknown path under the root path |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server flags loader | window.ROOT_PATH, PROMETHEUS_SERVER_ADDRESS and READ_ONLY set |
| shown value | Web console | console loaded in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Web console asset handler | GET of a console path not under /api | chiama | handler.go:216 | router.NotFoundHandler = &uiAssetsHandler{ |
| 2 | Command-line configuration | Web console asset handler | Prometheus address and read-only option | trasferisce | cmd/asynqmon/main.go:154 | PrometheusAddress: cfg.PrometheusServerAddr |
| 3 | Web console asset handler | Server flags loader | index.html rendered with RootPath, PrometheusAddr and ReadOnly | trasferisce | static.go:72 | tmpl.Execute(w, data) |
| 4 | Server flags loader | API client | root path used in the API base URL | legge | ui/src/api.ts:9 | `${window.ROOT_PATH}/api` |
| 5 | Web console | Google Fonts | Roboto and Material Icons stylesheet requests | chiama | ui/public/index.html:46 | https://fonts.googleapis.com/css?family=Roboto |
| 6 | Google Fonts | Web console | font and icon stylesheets | trasferisce | ui/public/index.html:50 | https://fonts.googleapis.com/icon?family=Material+Icons |
| 7 | Web console asset handler | Web console | embedded JavaScript bundles and static files | trasferisce | static.go:89 | h.contents.ReadFile(path) |

### Read-only mode

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico |
| nodes | Operator, Command-line configuration, Read-only guard, API client, Web console asset handler, Server flags loader, Queue tasks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command-line configuration | server started with --read-only or READ_ONLY=true |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API client | mutating API requests refused with 405 |
| shown value | Queue tasks | task action buttons hidden |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line configuration | read-only flag or READ_ONLY variable | attiva | cmd/asynqmon/main.go:74 | getEnvOrDefaultBool("READ_ONLY", false) |
| 2 | Command-line configuration | Read-only guard | ReadOnly option | attiva | handler.go:211 | if opts.ReadOnly |
| 3 | API client | Read-only guard | POST or DELETE API request | chiama | handler.go:212 | api.Use(restrictToReadOnly) |
| 4 | Read-only guard | API client | 405 Method Not Allowed | trasferisce | handler.go:232 | http.StatusMethodNotAllowed |
| 5 | Command-line configuration | Web console asset handler | read-only flag for the page template | trasferisce | static.go:70 | ReadOnly:       h.readOnly |
| 6 | Web console asset handler | Server flags loader | FLAG_READ_ONLY written into index.html | trasferisce | ui/public/index.html:55 | window.FLAG_READ_ONLY = "/[[.ReadOnly]]" |
| 7 | Server flags loader | Queue tasks | READ_ONLY flag that hides the action buttons | legge | ui/src/components/ActiveTasksTable.tsx:76 | !window.READ_ONLY |

### Server start and Redis connection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Command-line configuration, Asynq queue store, Redis, Monitoring HTTP handler, Standalone server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command-line configuration | asynqmon binary or container started |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Standalone server | HTTP server listening on the configured port, 8080 by default |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line configuration | asynqmon command line with flags and environment variables | attiva | cmd/asynqmon/main.go:135 | parseFlags(os.Args[0], os.Args[1:]) |
| 2 | Command-line configuration | Asynq queue store | Redis connection options (single server, sentinel URL or cluster nodes, TLS) | chiama | cmd/asynqmon/main.go:145 | makeRedisConnOpt(cfg) |
| 3 | Asynq queue store | Redis | go-redis client and Asynq inspector connections | chiama | handler.go:63 | opts.RedisConnOpt.MakeRedisClient() |
| 4 | Command-line configuration | Monitoring HTTP handler | handler options (Redis connection, formatters, Prometheus address, read-only) | chiama | cmd/asynqmon/main.go:150 | asynqmon.New(asynqmon.Options{ |
| 5 | Command-line configuration | Standalone server | listening port | attiva | cmd/asynqmon/main.go:181 | fmt.Sprintf(":%d", cfg.Port) |
| 6 | Standalone server | Monitoring HTTP handler | handler mounted at / behind CORS for GET, POST and DELETE | usa | cmd/asynqmon/main.go:163 | mux.Handle("/", c.Handler(h)) |

### Release binary publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflows, Build scripts and container image, Web console, Monitoring HTTP handler, Standalone server, GitHub Releases |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | release created |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub Releases | release archives for darwin, linux and windows uploaded |
| state change | Standalone server | asynqmon binary built with the embedded console |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | GitHub release created | attiva | .github/workflows/release.yml:4 | release: |
| 2 | Github Actions | CI workflows | release job for darwin, linux and windows | attiva | .github/workflows/release.yml:13 | goos: [darwin, linux, windows] |
| 3 | CI workflows | Build scripts and container image | make build with GOOS and GOARCH | chiama | .github/workflows/release.yml:41 | GOARCH=amd64 make build |
| 4 | Build scripts and container image | Web console | yarn build of the React app into ui/build | chiama | Makefile:6 | yarn build --modules-folder $(NODE_PATH) |
| 5 | Web console | Monitoring HTTP handler | compiled console embedded with go:embed | trasferisce | handler.go:99 | //go:embed ui/build/* |
| 6 | Build scripts and container image | Standalone server | go build of cmd/asynqmon | chiama | Makefile:15 | go build -o asynqmon ./cmd/asynqmon |
| 7 | Monitoring HTTP handler | Standalone server | imported handler package | usa | cmd/asynqmon/main.go:17 | "github.com/hibiken/asynqmon" |
| 8 | CI workflows | GitHub Releases | asynqmon tar.gz archive per operating system | scrive | .github/workflows/release.yml:47 | actions/upload-release-asset@v1 |

### Container image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflows, Build scripts and container image, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request on master, or a v* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | hibiken/asynqmon image published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to master, v* tag or pull request to master | attiva | .github/workflows/docker-image-publish.yml:3 | push: |
| 2 | Github Actions | CI workflows | push_to_registry job | attiva | .github/workflows/docker-image-publish.yml:14 | runs-on: ubuntu-latest |
| 3 | CI workflows | Build scripts and container image | Buildx build of the multi-stage Dockerfile | chiama | .github/workflows/docker-image-publish.yml:37 | docker/build-push-action@v2 |
| 4 | Docker Hub | Build scripts and container image | alpine:3.17 and golang:1.18-alpine base images | legge | Dockerfile:6 | FROM alpine:3.17 AS frontend |
| 5 | CI workflows | Docker Hub | hibiken/asynqmon image tags, not pushed for pull requests | scrive | .github/workflows/docker-image-publish.yml:40 | push: ${{ github.event_name != 'pull_request' }} |
| 6 | Build scripts and container image | CI workflows | built image with the asynqmon entry point | trasferisce | Dockerfile:60 | ENTRYPOINT ["/asynqmon"] |

### Code scanning

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI workflows, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | Saturday 00:24 schedule, push or pull request on master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub CodeQL | code scanning results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI workflows | push, pull request or weekly schedule | attiva | .github/workflows/codeql-analysis.yml:14 | cron: "24 0 * * 6" |
| 2 | CI workflows | GitHub CodeQL | analysis of the go and javascript code, ui/build ignored | chiama | .github/workflows/codeql-analysis.yml:35 | github/codeql-action/init@v1 |

### Console dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot, Web console |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | daily check |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web console | update pull request for ui/package.json |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot | Web console | daily npm update pull requests for /ui | chiama | .github/dependabot.yml:9 | directory: "/ui" |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| npm-package | ui | ui/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/hibiken/asynqmon | module | app | web | yes | . | go | go.mod | go.sum | go, html, javascript | `[{"tool": "go", "version": "1.16", "declared_in": "go.mod"}, {"tool": "go", "version": "1.18", "declared_in": "Dockerfile"}, {"tool": "go", "version": "1.16", "declared_in": ".github/workflows/release.yml"}]` | go, net/http, gorilla-mux, asynq, asynq-x-metrics, go-redis, prometheus-client-golang, rs-cors, go-cmp, html-template, go-embed, redis, prometheus, make, docker | `{"command": "/asynqmon", "declared_in": "Dockerfile:60", "port": 8080}` | `{"command": "go test ./...", "declared_in": "go.mod", "runner": "go test", "source": "convention"}` | Go HTTP server and embeddable handler that serves the Asynq monitoring console and its API over Redis task queues, with an optional Prometheus metrics exporter. |
| ui | module | app | web | yes | ui | yarn | ui/package.json | ui/yarn.lock | typescript, html, json, svg | `[{"tool": "node", "version": "12", "declared_in": ".github/workflows/release.yml"}]` | typescript, react, react-dom, redux-toolkit, react-redux, react-router-dom, material-ui, axios, query-string, recharts, react-window, react-syntax-highlighter, dayjs, clsx, lodash.uniqby, create-react-app, react-scripts, jest, testing-library, yarn, redux-devtools | `{"command": "export PUBLIC_URL=http://localhost:3000/ && react-scripts start", "declared_in": "ui/package.json:38", "port": 3000}` | `{"command": "react-scripts test", "declared_in": "ui/package.json:40", "runner": "jest", "source": "project"}` | The React and TypeScript single-page console of Asynqmon for queues, tasks, servers and metrics. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| assets | ui | github.com/hibiken/asynqmon | handler.go:99, static.go:59, Makefile:6, Dockerfile:41 | handler.go:99 | react-scripts build writes ui/build, which the Go package embeds with go:embed and serves through uiAssetsHandler |
| http | ui | github.com/hibiken/asynqmon | ui/src/api.ts:9, ui/src/api.ts:10, cmd/asynqmon/main.go:62 | ui/src/api.ts:7 | axios calls to ROOT_PATH/api in production and to http://localhost:8080 plus ROOT_PATH/api in development |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | cmd/asynqmon/main.go:63, cmd/asynqmon/main.go:94, handler.go:63, go.mod:12 | redis | handler.go::New, cmd/asynqmon/main.go::makeRedisConnOpt, cmd/asynqmon/main.go::main, redis_info_handlers.go::newRedisInfoHandlerFunc, redis_info_handlers.go::newRedisClusterInfoHandlerFunc, queue_handlers.go, task_handlers.go, group_handlers.go, server_handlers.go, scheduler_entry_handlers.go |
|  | servizio o API | cmd/asynqmon/main.go:73, metrics_handler.go:134, go.mod:11 | prometheus | metrics_handler.go::fetchPrometheusMetrics, metrics_handler.go::buildPrometheusURL, cmd/asynqmon/main.go::main |
| Asynq worker servers | servizio o API | handler.go:67, go.mod:9 |  | task_handlers.go::newCancelActiveTaskHandlerFunc, task_handlers.go::newCancelAllActiveTasksHandlerFunc, task_handlers.go::newBatchCancelActiveTasksHandlerFunc, server_handlers.go::newListServersHandlerFunc |
| Google Fonts | servizio o API | ui/public/index.html:46, ui/public/index.html:50 | google | ui/public/index.html |
|  | altro | .github/workflows/docker-image-publish.yml:24, Dockerfile:6, Dockerfile:28 | docker-hub | .github/workflows/docker-image-publish.yml, Dockerfile |
| GitHub Releases | servizio o API | .github/workflows/release.yml:32, .github/workflows/release.yml:47 | github | .github/workflows/release.yml |
|  | servizio o API | .github/workflows/release.yml:10, .github/workflows/docker-image-publish.yml:14, .github/workflows/codeql-analysis.yml:19 | github.actions | .github/workflows/release.yml, .github/workflows/docker-image-publish.yml, .github/workflows/codeql-analysis.yml |
|  | servizio o API | .github/workflows/codeql-analysis.yml:35 | github.codeql | .github/workflows/codeql-analysis.yml |
|  | servizio o API | .github/dependabot.yml:8 | dependabot | .github/dependabot.yml |

## 9. Entry points

### route

| module | method | path | literal | handler | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/hibiken/asynqmon | GET | /api/queues | /queues | queue_handlers.go::newListQueuesHandlerFunc | handler.go:118 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname} | /queues/{qname} | queue_handlers.go::newGetQueueHandlerFunc | handler.go:119 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname} | /queues/{qname} | queue_handlers.go::newDeleteQueueHandlerFunc | handler.go:120 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}:pause | /queues/{qname}:pause | queue_handlers.go::newPauseQueueHandlerFunc | handler.go:121 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}:resume | /queues/{qname}:resume | queue_handlers.go::newResumeQueueHandlerFunc | handler.go:122 |  |
| github.com/hibiken/asynqmon | GET | /api/queue_stats | /queue_stats | queue_handlers.go::newListQueueStatsHandlerFunc | handler.go:125 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/active_tasks | /queues/{qname}/active_tasks | task_handlers.go::newListActiveTasksHandlerFunc | handler.go:128 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/active_tasks/{task_id}:cancel | /queues/{qname}/active_tasks/{task_id}:cancel | task_handlers.go::newCancelActiveTaskHandlerFunc | handler.go:129 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/active_tasks:cancel_all | /queues/{qname}/active_tasks:cancel_all | task_handlers.go::newCancelAllActiveTasksHandlerFunc | handler.go:130 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/active_tasks:batch_cancel | /queues/{qname}/active_tasks:batch_cancel | task_handlers.go::newBatchCancelActiveTasksHandlerFunc | handler.go:131 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/pending_tasks | /queues/{qname}/pending_tasks | task_handlers.go::newListPendingTasksHandlerFunc | handler.go:133 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/pending_tasks/{task_id} | /queues/{qname}/pending_tasks/{task_id} | task_handlers.go::newDeleteTaskHandlerFunc | handler.go:134 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/pending_tasks:delete_all | /queues/{qname}/pending_tasks:delete_all | task_handlers.go::newDeleteAllPendingTasksHandlerFunc | handler.go:135 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/pending_tasks:batch_delete | /queues/{qname}/pending_tasks:batch_delete | task_handlers.go::newBatchDeleteTasksHandlerFunc | handler.go:136 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/pending_tasks/{task_id}:archive | /queues/{qname}/pending_tasks/{task_id}:archive | task_handlers.go::newArchiveTaskHandlerFunc | handler.go:137 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/pending_tasks:archive_all | /queues/{qname}/pending_tasks:archive_all | task_handlers.go::newArchiveAllPendingTasksHandlerFunc | handler.go:138 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/pending_tasks:batch_archive | /queues/{qname}/pending_tasks:batch_archive | task_handlers.go::newBatchArchiveTasksHandlerFunc | handler.go:139 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/scheduled_tasks | /queues/{qname}/scheduled_tasks | task_handlers.go::newListScheduledTasksHandlerFunc | handler.go:141 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/scheduled_tasks/{task_id} | /queues/{qname}/scheduled_tasks/{task_id} | task_handlers.go::newDeleteTaskHandlerFunc | handler.go:142 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/scheduled_tasks:delete_all | /queues/{qname}/scheduled_tasks:delete_all | task_handlers.go::newDeleteAllScheduledTasksHandlerFunc | handler.go:143 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:batch_delete | /queues/{qname}/scheduled_tasks:batch_delete | task_handlers.go::newBatchDeleteTasksHandlerFunc | handler.go:144 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks/{task_id}:run | /queues/{qname}/scheduled_tasks/{task_id}:run | task_handlers.go::newRunTaskHandlerFunc | handler.go:145 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:run_all | /queues/{qname}/scheduled_tasks:run_all | task_handlers.go::newRunAllScheduledTasksHandlerFunc | handler.go:146 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:batch_run | /queues/{qname}/scheduled_tasks:batch_run | task_handlers.go::newBatchRunTasksHandlerFunc | handler.go:147 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks/{task_id}:archive | /queues/{qname}/scheduled_tasks/{task_id}:archive | task_handlers.go::newArchiveTaskHandlerFunc | handler.go:148 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:archive_all | /queues/{qname}/scheduled_tasks:archive_all | task_handlers.go::newArchiveAllScheduledTasksHandlerFunc | handler.go:149 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:batch_archive | /queues/{qname}/scheduled_tasks:batch_archive | task_handlers.go::newBatchArchiveTasksHandlerFunc | handler.go:150 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/retry_tasks | /queues/{qname}/retry_tasks | task_handlers.go::newListRetryTasksHandlerFunc | handler.go:152 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/retry_tasks/{task_id} | /queues/{qname}/retry_tasks/{task_id} | task_handlers.go::newDeleteTaskHandlerFunc | handler.go:153 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/retry_tasks:delete_all | /queues/{qname}/retry_tasks:delete_all | task_handlers.go::newDeleteAllRetryTasksHandlerFunc | handler.go:154 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:batch_delete | /queues/{qname}/retry_tasks:batch_delete | task_handlers.go::newBatchDeleteTasksHandlerFunc | handler.go:155 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks/{task_id}:run | /queues/{qname}/retry_tasks/{task_id}:run | task_handlers.go::newRunTaskHandlerFunc | handler.go:156 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:run_all | /queues/{qname}/retry_tasks:run_all | task_handlers.go::newRunAllRetryTasksHandlerFunc | handler.go:157 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:batch_run | /queues/{qname}/retry_tasks:batch_run | task_handlers.go::newBatchRunTasksHandlerFunc | handler.go:158 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks/{task_id}:archive | /queues/{qname}/retry_tasks/{task_id}:archive | task_handlers.go::newArchiveTaskHandlerFunc | handler.go:159 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:archive_all | /queues/{qname}/retry_tasks:archive_all | task_handlers.go::newArchiveAllRetryTasksHandlerFunc | handler.go:160 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:batch_archive | /queues/{qname}/retry_tasks:batch_archive | task_handlers.go::newBatchArchiveTasksHandlerFunc | handler.go:161 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/archived_tasks | /queues/{qname}/archived_tasks | task_handlers.go::newListArchivedTasksHandlerFunc | handler.go:163 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/archived_tasks/{task_id} | /queues/{qname}/archived_tasks/{task_id} | task_handlers.go::newDeleteTaskHandlerFunc | handler.go:164 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/archived_tasks:delete_all | /queues/{qname}/archived_tasks:delete_all | task_handlers.go::newDeleteAllArchivedTasksHandlerFunc | handler.go:165 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/archived_tasks:batch_delete | /queues/{qname}/archived_tasks:batch_delete | task_handlers.go::newBatchDeleteTasksHandlerFunc | handler.go:166 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/archived_tasks/{task_id}:run | /queues/{qname}/archived_tasks/{task_id}:run | task_handlers.go::newRunTaskHandlerFunc | handler.go:167 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/archived_tasks:run_all | /queues/{qname}/archived_tasks:run_all | task_handlers.go::newRunAllArchivedTasksHandlerFunc | handler.go:168 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/archived_tasks:batch_run | /queues/{qname}/archived_tasks:batch_run | task_handlers.go::newBatchRunTasksHandlerFunc | handler.go:169 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/completed_tasks | /queues/{qname}/completed_tasks | task_handlers.go::newListCompletedTasksHandlerFunc | handler.go:171 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/completed_tasks/{task_id} | /queues/{qname}/completed_tasks/{task_id} | task_handlers.go::newDeleteTaskHandlerFunc | handler.go:172 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/completed_tasks:delete_all | /queues/{qname}/completed_tasks:delete_all | task_handlers.go::newDeleteAllCompletedTasksHandlerFunc | handler.go:173 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/completed_tasks:batch_delete | /queues/{qname}/completed_tasks:batch_delete | task_handlers.go::newBatchDeleteTasksHandlerFunc | handler.go:174 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/groups/{gname}/aggregating_tasks | /queues/{qname}/groups/{gname}/aggregating_tasks | task_handlers.go::newListAggregatingTasksHandlerFunc | handler.go:176 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/groups/{gname}/aggregating_tasks/{task_id} | /queues/{qname}/groups/{gname}/aggregating_tasks/{task_id} | task_handlers.go::newDeleteTaskHandlerFunc | handler.go:177 |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/groups/{gname}/aggregating_tasks:delete_all | /queues/{qname}/groups/{gname}/aggregating_tasks:delete_all | task_handlers.go::newDeleteAllAggregatingTasksHandlerFunc | handler.go:178 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:batch_delete | /queues/{qname}/groups/{gname}/aggregating_tasks:batch_delete | task_handlers.go::newBatchDeleteTasksHandlerFunc | handler.go:179 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks/{task_id}:run | /queues/{qname}/groups/{gname}/aggregating_tasks/{task_id}:run | task_handlers.go::newRunTaskHandlerFunc | handler.go:180 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:run_all | /queues/{qname}/groups/{gname}/aggregating_tasks:run_all | task_handlers.go::newRunAllAggregatingTasksHandlerFunc | handler.go:181 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:batch_run | /queues/{qname}/groups/{gname}/aggregating_tasks:batch_run | task_handlers.go::newBatchRunTasksHandlerFunc | handler.go:182 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks/{task_id}:archive | /queues/{qname}/groups/{gname}/aggregating_tasks/{task_id}:archive | task_handlers.go::newArchiveTaskHandlerFunc | handler.go:183 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:archive_all | /queues/{qname}/groups/{gname}/aggregating_tasks:archive_all | task_handlers.go::newArchiveAllAggregatingTasksHandlerFunc | handler.go:184 |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:batch_archive | /queues/{qname}/groups/{gname}/aggregating_tasks:batch_archive | task_handlers.go::newBatchArchiveTasksHandlerFunc | handler.go:185 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/tasks/{task_id} | /queues/{qname}/tasks/{task_id} | task_handlers.go::newGetTaskHandlerFunc | handler.go:187 |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/groups | /queues/{qname}/groups | group_handlers.go::newListGroupsHandlerFunc | handler.go:190 |  |
| github.com/hibiken/asynqmon | GET | /api/servers | /servers | server_handlers.go::newListServersHandlerFunc | handler.go:193 |  |
| github.com/hibiken/asynqmon | GET | /api/scheduler_entries | /scheduler_entries | scheduler_entry_handlers.go::newListSchedulerEntriesHandlerFunc | handler.go:196 |  |
| github.com/hibiken/asynqmon | GET | /api/scheduler_entries/{entry_id}/enqueue_events | /scheduler_entries/{entry_id}/enqueue_events | scheduler_entry_handlers.go::newListSchedulerEnqueueEventsHandlerFunc | handler.go:197 |  |
| github.com/hibiken/asynqmon | GET | /api/redis_info | /redis_info | redis_info_handlers.go::newRedisClusterInfoHandlerFunc | handler.go:202 | registered when the Redis client is a *redis.ClusterClient |
| github.com/hibiken/asynqmon | GET | /api/redis_info | /redis_info | redis_info_handlers.go::newRedisInfoHandlerFunc | handler.go:204 | registered when the Redis client is a *redis.Client |
| github.com/hibiken/asynqmon | GET | /api/metrics | /metrics | metrics_handler.go::newGetMetricsHandlerFunc | handler.go:208 |  |
| github.com/hibiken/asynqmon | GET | /metrics |  | cmd/asynqmon/main.go::main | cmd/asynqmon/main.go:176 | promhttp handler of the standalone server, mounted only with enable-metrics-exporter; http.ServeMux accepts any method |

### page

| module | template | route | title | at |
| --- | --- | --- | --- | --- |
| ui | ui/src/views/DashboardView.tsx | / | Queues | ui/src/App.tsx:295 |
| ui | ui/src/views/TasksView.tsx | /queues/:qname |  | ui/src/App.tsx:280 |
| ui | ui/src/views/TaskDetailsView.tsx | /queues/:qname/tasks/:taskId | Task Info | ui/src/App.tsx:277 |
| ui | ui/src/views/ServersView.tsx | /servers | Servers | ui/src/App.tsx:286 |
| ui | ui/src/views/SchedulersView.tsx | /schedulers | Schedulers | ui/src/App.tsx:283 |
| ui | ui/src/views/RedisInfoView.tsx | /redis | Redis | ui/src/App.tsx:289 |
| ui | ui/src/views/SettingsView.tsx | /settings | Settings | ui/src/App.tsx:292 |
| ui | ui/src/views/MetricsView.tsx | /q/metrics | Metrics | ui/src/App.tsx:298 |
| ui | ui/src/views/PageNotFoundView.tsx | * |  | ui/src/App.tsx:301 |

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/hibiken/asynqmon | standalone server: flags, Redis connection, handler behind CORS, optional /metrics, http.Server | cmd/asynqmon/main.go::main | cmd/asynqmon/main.go:134 |
| github.com/hibiken/asynqmon | library entry point: builds the HTTPHandler that a host Go program mounts | handler.go::New | handler.go:59 |
| ui | browser entry: reads server flags, subscribes settings persistence and renders App | ui/src/index.tsx | ui/src/index.tsx:25 |

### test

| module | at | runner | scope | note |
| --- | --- | --- | --- | --- |
| github.com/hibiken/asynqmon | cmd/asynqmon/main_test.go | go test | unit | TestParseFlags and TestMakeRedisConnOpt |
| github.com/hibiken/asynqmon | example_test.go | go test | unit | ExampleHTTPHandler has no Output comment, so go test compiles it but does not run it |
| ui | ui/src/App.test.tsx | jest | unit | Create React App template test looking for a 'learn react' link that App does not render |

## 10. Routes and their callers

| module | method | path | caller | handler | note |
| --- | --- | --- | --- | --- | --- |
| github.com/hibiken/asynqmon | GET | /api/queues | ui/src/api.ts:370 | queue_handlers.go::newListQueuesHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname} | ui/src/api.ts:378 | queue_handlers.go::newDeleteQueueHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}:pause | ui/src/api.ts:385 | queue_handlers.go::newPauseQueueHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}:resume | ui/src/api.ts:392 | queue_handlers.go::newResumeQueueHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queue_stats | ui/src/api.ts:399 | queue_handlers.go::newListQueueStatsHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/groups | ui/src/api.ts:407 | group_handlers.go::newListGroupsHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/tasks/{task_id} | ui/src/api.ts:416 | task_handlers.go::newGetTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/active_tasks | ui/src/api.ts:428 | task_handlers.go::newListActiveTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/active_tasks/{task_id}:cancel | ui/src/api.ts:445 | task_handlers.go::newCancelActiveTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/active_tasks:cancel_all | ui/src/api.ts:452 | task_handlers.go::newCancelAllActiveTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/active_tasks:batch_cancel | ui/src/api.ts:462 | task_handlers.go::newBatchCancelActiveTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/pending_tasks | ui/src/api.ts:474 | task_handlers.go::newListPendingTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/scheduled_tasks | ui/src/api.ts:489 | task_handlers.go::newListScheduledTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/retry_tasks | ui/src/api.ts:504 | task_handlers.go::newListRetryTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/archived_tasks | ui/src/api.ts:519 | task_handlers.go::newListArchivedTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/completed_tasks | ui/src/api.ts:534 | task_handlers.go::newListCompletedTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/queues/{qname}/groups/{gname}/aggregating_tasks | ui/src/api.ts:550 | task_handlers.go::newListAggregatingTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/pending_tasks/{task_id}:archive | ui/src/api.ts:567 | task_handlers.go::newArchiveTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/pending_tasks:batch_archive | ui/src/api.ts:577 | task_handlers.go::newBatchArchiveTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/pending_tasks:archive_all | ui/src/api.ts:588 | task_handlers.go::newArchiveAllPendingTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/pending_tasks/{task_id} | ui/src/api.ts:598 | task_handlers.go::newDeleteTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/pending_tasks:batch_delete | ui/src/api.ts:608 | task_handlers.go::newBatchDeleteTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/pending_tasks:delete_all | ui/src/api.ts:621 | task_handlers.go::newDeleteAllPendingTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/groups/{gname}/aggregating_tasks/{task_id} | ui/src/api.ts:633 | task_handlers.go::newDeleteTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:batch_delete | ui/src/api.ts:644 | task_handlers.go::newBatchDeleteTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/groups/{gname}/aggregating_tasks:delete_all | ui/src/api.ts:658 | task_handlers.go::newDeleteAllAggregatingTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks/{task_id}:run | ui/src/api.ts:670 | task_handlers.go::newRunTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:batch_run | ui/src/api.ts:681 | task_handlers.go::newBatchRunTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:run_all | ui/src/api.ts:695 | task_handlers.go::newRunAllAggregatingTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks/{task_id}:archive | ui/src/api.ts:707 | task_handlers.go::newArchiveTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:batch_archive | ui/src/api.ts:718 | task_handlers.go::newBatchArchiveTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/groups/{gname}/aggregating_tasks:archive_all | ui/src/api.ts:732 | task_handlers.go::newArchiveAllAggregatingTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks/{task_id}:run | ui/src/api.ts:743 | task_handlers.go::newRunTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks/{task_id}:archive | ui/src/api.ts:753 | task_handlers.go::newArchiveTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/scheduled_tasks/{task_id} | ui/src/api.ts:763 | task_handlers.go::newDeleteTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:batch_delete | ui/src/api.ts:773 | task_handlers.go::newBatchDeleteTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/scheduled_tasks:delete_all | ui/src/api.ts:786 | task_handlers.go::newDeleteAllScheduledTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:batch_run | ui/src/api.ts:797 | task_handlers.go::newBatchRunTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:run_all | ui/src/api.ts:808 | task_handlers.go::newRunAllScheduledTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:batch_archive | ui/src/api.ts:818 | task_handlers.go::newBatchArchiveTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/scheduled_tasks:archive_all | ui/src/api.ts:829 | task_handlers.go::newArchiveAllScheduledTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks/{task_id}:run | ui/src/api.ts:839 | task_handlers.go::newRunTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks/{task_id}:archive | ui/src/api.ts:849 | task_handlers.go::newArchiveTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/retry_tasks/{task_id} | ui/src/api.ts:859 | task_handlers.go::newDeleteTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:batch_delete | ui/src/api.ts:869 | task_handlers.go::newBatchDeleteTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/retry_tasks:delete_all | ui/src/api.ts:882 | task_handlers.go::newDeleteAllRetryTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:batch_run | ui/src/api.ts:893 | task_handlers.go::newBatchRunTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:run_all | ui/src/api.ts:904 | task_handlers.go::newRunAllRetryTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:batch_archive | ui/src/api.ts:914 | task_handlers.go::newBatchArchiveTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/retry_tasks:archive_all | ui/src/api.ts:925 | task_handlers.go::newArchiveAllRetryTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/archived_tasks/{task_id}:run | ui/src/api.ts:935 | task_handlers.go::newRunTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/archived_tasks/{task_id} | ui/src/api.ts:945 | task_handlers.go::newDeleteTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/archived_tasks:batch_delete | ui/src/api.ts:955 | task_handlers.go::newBatchDeleteTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/archived_tasks:delete_all | ui/src/api.ts:968 | task_handlers.go::newDeleteAllArchivedTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/archived_tasks:batch_run | ui/src/api.ts:979 | task_handlers.go::newBatchRunTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/archived_tasks:run_all | ui/src/api.ts:990 | task_handlers.go::newRunAllArchivedTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/completed_tasks/{task_id} | ui/src/api.ts:1000 | task_handlers.go::newDeleteTaskHandlerFunc |  |
| github.com/hibiken/asynqmon | POST | /api/queues/{qname}/completed_tasks:batch_delete | ui/src/api.ts:1010 | task_handlers.go::newBatchDeleteTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | DELETE | /api/queues/{qname}/completed_tasks:delete_all | ui/src/api.ts:1023 | task_handlers.go::newDeleteAllCompletedTasksHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/servers | ui/src/api.ts:1031 | server_handlers.go::newListServersHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/scheduler_entries | ui/src/api.ts:1039 | scheduler_entry_handlers.go::newListSchedulerEntriesHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/scheduler_entries/{entry_id}/enqueue_events | ui/src/api.ts:1049 | scheduler_entry_handlers.go::newListSchedulerEnqueueEventsHandlerFunc |  |
| github.com/hibiken/asynqmon | GET | /api/redis_info | ui/src/api.ts:1057 | redis_info_handlers.go::newRedisInfoHandlerFunc | or redis_info_handlers.go::newRedisClusterInfoHandlerFunc for a cluster client |
| github.com/hibiken/asynqmon | GET | /api/metrics | ui/src/api.ts:1082 | metrics_handler.go::newGetMetricsHandlerFunc |  |

## 11. Calls to external services

| method | to | what | caller | used_by |
| --- | --- | --- | --- | --- |
|  | redis | go-redis universal client built from the RedisConnOpt (closed by HTTPHandler.Close) | handler.go:63 |  |
|  | redis | Asynq inspector used by every queue, task, group, server and scheduler route | handler.go:67 | queue_handlers.go:27, task_handlers.go:214, group_handlers.go:20, server_handlers.go:21, scheduler_entry_handlers.go:19 |
|  | redis | INFO command on a single Redis server | redis_info_handlers.go:37 |  |
|  | redis | CLUSTER INFO on a Redis cluster | redis_info_handlers.go:59 |  |
|  | redis | CLUSTER NODES on a Redis cluster | redis_info_handlers.go:65 |  |
|  | redis | second Asynq inspector feeding the Prometheus queue metrics collector | cmd/asynqmon/main.go:168 |  |
| GET | prometheus | range query on /api/v1/query_range, nine PromQL queries in parallel per request | metrics_handler.go:193 |  |
|  | Asynq worker servers | cancellation of an in-progress task through Inspector.CancelProcessing; the transport is inside the asynq library | task_handlers.go:81 | task_handlers.go:101, task_handlers.go:142 |
| GET | google | Roboto font stylesheet | ui/public/index.html:46 |  |
| GET | google | Material Icons stylesheet | ui/public/index.html:50 |  |
|  | docker-hub | Buildx build and push of hibiken/asynqmon (push skipped for pull requests) | .github/workflows/docker-image-publish.yml:37 |  |
|  | github | upload of the release archive to the GitHub release | .github/workflows/release.yml:47 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| redis/queues | Redis data of the asynq library, reached through asynq.Inspector | conversion_helpers.go:78, queue_handlers.go:20 | entità | queue_handlers.go::newDeleteQueueHandlerFunc, queue_handlers.go::newPauseQueueHandlerFunc, queue_handlers.go::newResumeQueueHandlerFunc | queue_handlers.go::newListQueuesHandlerFunc, queue_handlers.go::newGetQueueHandlerFunc, queue_handlers.go::newListQueueStatsHandlerFunc, task_handlers.go::newListActiveTasksHandlerFunc, task_handlers.go::newListPendingTasksHandlerFunc, task_handlers.go::newListScheduledTasksHandlerFunc, task_handlers.go::newListRetryTasksHandlerFunc, task_handlers.go::newListArchivedTasksHandlerFunc, task_handlers.go::newListCompletedTasksHandlerFunc, task_handlers.go::newListAggregatingTasksHandlerFunc, group_handlers.go::newListGroupsHandlerFunc, redis_info_handlers.go::newRedisClusterInfoHandlerFunc, cmd/asynqmon/main.go::main |
| redis/tasks | Redis data of the asynq library, reached through asynq.Inspector | conversion_helpers.go:163, conversion_helpers.go:237 | entità | task_handlers.go::newDeleteTaskHandlerFunc, task_handlers.go::newRunTaskHandlerFunc, task_handlers.go::newArchiveTaskHandlerFunc, task_handlers.go::newDeleteAllPendingTasksHandlerFunc, task_handlers.go::newDeleteAllAggregatingTasksHandlerFunc, task_handlers.go::newDeleteAllScheduledTasksHandlerFunc, task_handlers.go::newDeleteAllRetryTasksHandlerFunc, task_handlers.go::newDeleteAllArchivedTasksHandlerFunc, task_handlers.go::newDeleteAllCompletedTasksHandlerFunc, task_handlers.go::newRunAllScheduledTasksHandlerFunc, task_handlers.go::newRunAllRetryTasksHandlerFunc, task_handlers.go::newRunAllArchivedTasksHandlerFunc, task_handlers.go::newRunAllAggregatingTasksHandlerFunc, task_handlers.go::newArchiveAllPendingTasksHandlerFunc, task_handlers.go::newArchiveAllAggregatingTasksHandlerFunc, task_handlers.go::newArchiveAllScheduledTasksHandlerFunc, task_handlers.go::newArchiveAllRetryTasksHandlerFunc, task_handlers.go::newBatchDeleteTasksHandlerFunc, task_handlers.go::newBatchRunTasksHandlerFunc, task_handlers.go::newBatchArchiveTasksHandlerFunc | task_handlers.go::newListActiveTasksHandlerFunc, task_handlers.go::newListPendingTasksHandlerFunc, task_handlers.go::newListScheduledTasksHandlerFunc, task_handlers.go::newListRetryTasksHandlerFunc, task_handlers.go::newListArchivedTasksHandlerFunc, task_handlers.go::newListCompletedTasksHandlerFunc, task_handlers.go::newListAggregatingTasksHandlerFunc, task_handlers.go::newGetTaskHandlerFunc, task_handlers.go::newCancelAllActiveTasksHandlerFunc |
| redis/groups | Redis data of the asynq library, reached through asynq.Inspector | conversion_helpers.go:466 | entità |  | group_handlers.go::newListGroupsHandlerFunc, task_handlers.go::newListAggregatingTasksHandlerFunc |
| redis/servers | Redis data written by the Asynq worker servers | conversion_helpers.go:545, conversion_helpers.go:579 | entità |  | server_handlers.go::newListServersHandlerFunc, task_handlers.go::newListActiveTasksHandlerFunc |
| redis/scheduler_entries | Redis data written by the Asynq schedulers | conversion_helpers.go:486 | entità |  | scheduler_entry_handlers.go::newListSchedulerEntriesHandlerFunc |
| redis/scheduler_enqueue_events | Redis data written by the Asynq schedulers | conversion_helpers.go:525 | entità |  | scheduler_entry_handlers.go::newListSchedulerEnqueueEventsHandlerFunc |
| redis/queue_daily_stats | Redis data written by the Asynq worker servers | conversion_helpers.go:137 | entità |  | queue_handlers.go::newGetQueueHandlerFunc, queue_handlers.go::newListQueueStatsHandlerFunc |
| localStorage/asynqmon:state | browser localStorage key holding the settings slice as JSON | ui/src/localStorage.ts:4 | entità | ui/src/localStorage.ts::saveState | ui/src/localStorage.ts::loadState |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| cmd/asynqmon/main.go:62 | PORT | cmd/asynqmon/main.go:62, cmd/asynqmon/main.go:181 |
| cmd/asynqmon/main.go:63 | REDIS_ADDR | cmd/asynqmon/main.go:124 |
| cmd/asynqmon/main.go:64 | REDIS_DB | cmd/asynqmon/main.go:125 |
| cmd/asynqmon/main.go:65 | REDIS_PASSWORD | cmd/asynqmon/main.go:99, cmd/asynqmon/main.go:126 |
| cmd/asynqmon/main.go:66 | REDIS_TLS | cmd/asynqmon/main.go:85, cmd/asynqmon/main.go:89 |
| cmd/asynqmon/main.go:67 | REDIS_URL | cmd/asynqmon/main.go:105, cmd/asynqmon/main.go:118 |
| cmd/asynqmon/main.go:68 | REDIS_INSECURE_TLS | cmd/asynqmon/main.go:85, cmd/asynqmon/main.go:90 |
| cmd/asynqmon/main.go:69 | REDIS_CLUSTER_NODES | cmd/asynqmon/main.go:96, cmd/asynqmon/main.go:98 |
| cmd/asynqmon/main.go:70 | MAX_PAYLOAD_LENGTH | cmd/asynqmon/main.go:193 |
| cmd/asynqmon/main.go:71 | MAX_RESULT_LENGTH | cmd/asynqmon/main.go:200 |
| cmd/asynqmon/main.go:72 | ENABLE_METRICS_EXPORTER | cmd/asynqmon/main.go:164 |
| cmd/asynqmon/main.go:73 | PROMETHEUS_ADDR | cmd/asynqmon/main.go:154, handler.go:208, static.go:69 |
| cmd/asynqmon/main.go:74 | READ_ONLY | cmd/asynqmon/main.go:155, handler.go:211, static.go:70 |
| handler.go:20 | Options.RootPath | handler.go:103, static.go:68 |
| ui/src/api.ts:8 | NODE_ENV | ui/src/api.ts:8 |
| ui/package.json:38, ui/public/index.html:53 | PUBLIC_URL | ui/public/index.html:53 |
| ui/package.json:62 | homepage | ui/public/index.html:53 |
| Makefile:3 | NODE_PATH | Makefile:5, Makefile:6 |
| Dockerfile:12 | NODE_OPTIONS | Dockerfile:21 |
| Dockerfile:44 | CGO_ENABLED | Dockerfile:47 |
| Dockerfile:44, .github/workflows/release.yml:41 | GOOS | Dockerfile:47, Makefile:15 |
| Dockerfile:44, .github/workflows/release.yml:41 | GOARCH | Dockerfile:47, Makefile:15 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | evidence | needs | note | in_daodan | interactive | configured_in | port | port_in | surface | from_docs | whole_system | before | targets | also_in | env | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/hibiken/asynqmon |  |  | . | go, test, ./... | convention | dichiarato | go.mod:1 | module github.com/hibiken/asynqmon | Runs the Go tests: flag parsing and Redis connection option tests of cmd/asynqmon, and compiles the package example. | go test | unit | cmd/asynqmon/main_test.go:13, cmd/asynqmon/main_test.go:59, example_test.go:11 | `{"tools": [{"name": "go", "at": "go.mod:3"}], "files": [{"name": "ui/build", "at": "handler.go:99"}]}` | No workflow runs the tests. ExampleHTTPHandler has no Output comment, so it is compiled but not run; the package compiles only with ui/build present because of go:embed, and ui/build is committed. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | ui |  |  | ui | yarn, test | project | dichiarato | ui/package.json:40 | "test": "react-scripts test" | Runs the Create React App Jest runner in watch mode over the console's one test file. | jest | unit |  | `{"tools": [{"name": "yarn", "at": "Makefile:5"}], "commands": [{"name": "yarn install", "at": "Makefile:5"}]}` | The only test, ui/src/App.test.tsx:5, is the Create React App template that looks for a 'learn react' link App does not render, so it fails as written. ui/yarn.lock:9847 locks react-scripts 4.0.3 while ui/package.json:31 asks for 5.0.1. | not measured | yes | ui/src/setupTests.ts:5 |  |  |  |  |  |  |  |  |  |  |
| starts | ui | Web console |  | ui | yarn, start | project | dichiarato | ui/package.json:38 | "start": "export PUBLIC_URL=http://localhost:3000/ && react-scripts start" | Starts the Create React App development server of the console, which calls the API at http://localhost:8080. |  |  |  | `{"tools": [{"name": "yarn", "at": "Makefile:5"}], "commands": [{"name": "yarn install", "at": "Makefile:5"}], "services": [{"name": "asynqmon API on port 8080", "at": "ui/src/api.ts:10"}], "env": [{"name": "PUBLIC_URL", "at": "ui/package.json:38"}]}` | The page is not rendered by the Go server, so the /[[ ]] flags of index.html stay unrendered and parseFlags falls back to its defaults; the API answers cross-origin through the CORS handler of the standalone server (cmd/asynqmon/main.go:159). | not measured |  |  | 3000 | ui/package.json:38 | web |  |  |  |  |  |  |  |
| starts | github.com/hibiken/asynqmon | Web console |  | . | ./asynqmon | project | dichiarato | README.md:76 | ./asynqmon | Runs the built asynqmon binary, which serves the embedded console and the API on port 8080 and connects to Redis at 127.0.0.1:6379. |  |  |  | `{"commands": [{"name": "make build", "at": "Makefile:14"}], "services": [{"name": "redis", "at": "cmd/asynqmon/main.go:63"}]}` |  | not measured |  | cmd/asynqmon/main.go:62 | 8080 | cmd/asynqmon/main.go:62 | web | yes |  |  |  |  |  |  |
| starts | github.com/hibiken/asynqmon | Web console |  | . | /asynqmon | project | dichiarato | Dockerfile:60 | ENTRYPOINT ["/asynqmon"] | Entry point of the container image: the asynqmon binary with the console embedded. |  |  |  | `{"commands": [{"name": "docker build -t asynqmon .", "at": "Makefile:19"}], "services": [{"name": "redis", "at": "cmd/asynqmon/main.go:63"}]}` | The Dockerfile exposes no port; 8080 is the default of the port flag. | not measured |  |  | 8080 | cmd/asynqmon/main.go:62 | web |  |  |  |  |  |  |  |
| starts | github.com/hibiken/asynqmon | Web console |  | . | make, docker | project | dichiarato | Makefile:18 | docker: | Builds the image and runs it with port 8080 published, connected to a Redis server on the host. |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:18"}, {"name": "docker", "at": "Makefile:19"}], "services": [{"name": "redis", "at": "Makefile:23"}]}` |  | not measured |  |  | 8080 | Makefile:22 | web |  |  |  |  |  |  |  |
| starts | github.com/hibiken/asynqmon | Web console | Makefile | . | docker, run, --rm, --name, asynqmon, -p, 8080:8080, asynqmon, --redis-addr=host.docker.internal:6379 | project | dichiarato | Makefile:20 | docker run --rm | Runs the local asynqmon image with Redis at host.docker.internal:6379. |  |  |  | `{"tools": [{"name": "docker", "at": "Makefile:20"}], "commands": [{"name": "docker build -t asynqmon .", "at": "Makefile:19"}], "services": [{"name": "redis", "at": "Makefile:23"}]}` |  | not measured |  |  | 8080 | Makefile:22 | web |  |  |  |  |  |  |  |
| starts |  | Web console |  | . | ./asynqmon | project | dichiarato | README.md:76 | ./asynqmon | Builds and starts the console and API in one process against a Redis server at 127.0.0.1:6379. |  |  |  | `{"services": [{"name": "redis", "at": "cmd/asynqmon/main.go:63"}]}` |  | not measured |  |  | 8080 | cmd/asynqmon/main.go:62 | web |  | yes | `[{"root": ".", "argv": ["make", "build"], "declared_in": "Makefile:14"}]` |  |  |  |  |
| builds | github.com/hibiken/asynqmon |  |  | . | make, build | project | dichiarato | Makefile:14 | build: assets | Builds the console assets, then the asynqmon release binary with the assets embedded. |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:14"}, {"name": "go", "at": "Makefile:15"}, {"name": "yarn", "at": "Makefile:6"}]}` |  | not measured |  |  |  |  |  |  |  |  | ui |  |  |  |
| builds | github.com/hibiken/asynqmon |  | Makefile | . | go, build, -o, asynqmon, ./cmd/asynqmon | project | dichiarato | Makefile:15 | go build -o asynqmon ./cmd/asynqmon | Compiles cmd/asynqmon into the asynqmon binary. |  |  |  | `{"tools": [{"name": "go", "at": "Makefile:15"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/hibiken/asynqmon |  |  | . | make, api | project | dichiarato | Makefile:10 | api: | Builds the server binary named api without rebuilding the console, for development. |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:10"}, {"name": "go", "at": "Makefile:11"}]}` | The binary embeds whatever ui/build already holds. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/hibiken/asynqmon |  | Makefile | . | go, build, -o, api, ./cmd/asynqmon | project | dichiarato | Makefile:11 | go build -o api ./cmd/asynqmon | Compiles cmd/asynqmon into the api binary. |  |  |  | `{"tools": [{"name": "go", "at": "Makefile:11"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | ui |  |  | . | make, assets | project | dichiarato | Makefile:4 | assets: | Installs the console's packages when NODE_PATH is missing and builds the console into ui/build. |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:4"}, {"name": "yarn", "at": "Makefile:6"}], "env": [{"name": "NODE_PATH", "at": "Makefile:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | ui |  | Makefile | ui | yarn, build, --modules-folder, $(NODE_PATH) | project | dichiarato | Makefile:6 | yarn build --modules-folder $(NODE_PATH) | Builds the console with react-scripts using the packages in NODE_PATH. |  |  |  | `{"tools": [{"name": "yarn", "at": "Makefile:6"}], "env": [{"name": "NODE_PATH", "at": "Makefile:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | ui |  |  | ui | yarn, build | project | dichiarato | ui/package.json:39 | "build": "react-scripts build" | Builds the production bundle of the console into ui/build. |  |  |  | `{"tools": [{"name": "yarn", "at": "Dockerfile:15"}], "commands": [{"name": "yarn install", "at": "Dockerfile:21"}], "env": [{"name": "NODE_OPTIONS", "at": "Dockerfile:12"}]}` | The Dockerfile sets NODE_OPTIONS=--openssl-legacy-provider for this build. | not measured |  |  |  |  |  |  |  |  |  | Dockerfile:21 |  |  |
| builds | github.com/hibiken/asynqmon |  |  | . | go, build, -ldflags="-s -w", -o, asynqmon, ./cmd/asynqmon | project | dichiarato | Dockerfile:47 | go build -ldflags="-s -w" -o asynqmon ./cmd/asynqmon | Builds a static linux/amd64 asynqmon binary in the backend stage of the image. |  |  |  | `{"tools": [{"name": "go", "at": "Dockerfile:28"}], "commands": [{"name": "go mod download", "at": "Dockerfile:35"}], "files": [{"name": "ui/build", "at": "Dockerfile:41"}], "env": [{"name": "CGO_ENABLED", "at": "Dockerfile:44"}, {"name": "GOOS", "at": "Dockerfile:44"}, {"name": "GOARCH", "at": "Dockerfile:44"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/hibiken/asynqmon |  | Makefile | . | docker, build, -t, asynqmon, . | project | dichiarato | Makefile:19 | docker build -t asynqmon . | Builds the three-stage image (console, Go binary, scratch runtime) tagged asynqmon. |  |  |  | `{"tools": [{"name": "docker", "at": "Makefile:19"}], "files": [{"name": "Dockerfile", "at": "Dockerfile:6"}]}` |  | not measured |  |  |  |  |  |  |  |  | ui |  |  |  |
| builds | github.com/hibiken/asynqmon |  |  | . | make, build | ci | dichiarato | .github/workflows/release.yml:41 | GOOS=${{ matrix.goos }} GOARCH=amd64 make build | Builds the release binary for darwin, linux and windows on a GitHub release. |  |  |  | `{"tools": [{"name": "go", "at": ".github/workflows/release.yml:21"}, {"name": "node", "at": ".github/workflows/release.yml:26"}]}` |  | not measured |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["cd", "ui", "&&", "rm", "yarn.lock", "&&", "yarn", "install"], "declared_in": ".github/workflows/release.yml:37"}]` | ui |  | `{"GOOS": "${{ matrix.goos }}", "GOARCH": "amd64"}` | yes |
| prepares | ui |  | Makefile | ui | yarn, install, --modules-folder, $(NODE_PATH) | project | dichiarato | Makefile:5 | yarn install --modules-folder $(NODE_PATH) | Installs the console's packages into NODE_PATH when that folder does not exist. |  |  |  | `{"tools": [{"name": "yarn", "at": "Makefile:5"}], "files": [{"name": "ui/yarn.lock", "at": "Makefile:5"}], "env": [{"name": "NODE_PATH", "at": "Makefile:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ui |  |  | ui | yarn, install | project | dichiarato | Dockerfile:21 | RUN yarn install && yarn build | Installs the console's packages in the frontend stage of the image. |  |  |  | `{"tools": [{"name": "yarn", "at": "Dockerfile:15"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ui |  |  | . | cd, ui, &&, rm, yarn.lock, &&, yarn, install | ci | dichiarato | .github/workflows/release.yml:37 | cd ui && rm yarn.lock && yarn install | Deletes the lockfile and installs the console's packages afresh before the release build. |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/release.yml:26"}]}` | Removing ui/yarn.lock makes the release resolve dependency versions anew from ui/package.json. | not measured |  |  |  |  |  |  |  |  |  |  |  | yes |
| prepares | ui |  |  | . | apk, add, --update, nodejs, npm | project | dichiarato | Dockerfile:14 | RUN apk add --update nodejs npm | Installs Node.js and npm in the Alpine frontend stage of the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ui |  |  | . | npm, i, -g, -s, --unsafe-perm, yarn | project | dichiarato | Dockerfile:15 | npm i -g -s --unsafe-perm yarn | Installs yarn globally in the frontend stage of the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/hibiken/asynqmon |  |  | . | go, mod, download | project | dichiarato | Dockerfile:35 | RUN go mod download | Downloads the Go module dependencies in the backend stage of the image. |  |  |  | `{"files": [{"name": "go.sum", "at": "Dockerfile:34"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | port | port_in | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/hibiken/asynqmon | . | dlv, debug, ./cmd/asynqmon | proposal | proposto | Runs the standalone server under the Delve debugger. | No debug configuration is declared; Delve is the standard Go debugger and builds and runs the same main package that make build compiles. | 8080 | cmd/asynqmon/main.go:62 | `{"services": [{"name": "redis", "at": "cmd/asynqmon/main.go:63"}]}` | cmd/asynqmon/main.go:134, Makefile:15, go.mod:3, README.md:76 | The console served is the ui/build already in the tree. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | Port of the web server, 8080 by default; also the --port flag. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:62 | no | cmd/asynqmon/main.go:62 |  |  |
| REDIS_ADDR | Address of the single Redis server, 127.0.0.1:6379 by default; also --redis-addr. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:63 | no | cmd/asynqmon/main.go:63 |  |  |
| REDIS_DB | Redis database number, 0 by default; also --redis-db. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:64 | no | cmd/asynqmon/main.go:64 |  |  |
| REDIS_PASSWORD | Password for the Redis server or cluster, empty by default; also --redis-password. | yes | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:65 | no | cmd/asynqmon/main.go:65 |  |  |
| REDIS_TLS | Server name for TLS validation of the Redis connection; TLS is off when it is empty and insecure TLS is off. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:66 | no | cmd/asynqmon/main.go:66 |  | TLS connection to Redis |
| REDIS_URL | Redis or redis-sentinel URL parsed by asynq.ParseRedisURI; when set it replaces the address, DB and password settings. | yes | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:67 | no | cmd/asynqmon/main.go:67 |  |  |
| REDIS_INSECURE_TLS | Turns on TLS to Redis without certificate host checks, false by default. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:68 | no | cmd/asynqmon/main.go:68 |  |  |
| REDIS_CLUSTER_NODES | Comma-separated host:port list of Redis cluster nodes; when set the server connects to a cluster. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:69 | no | cmd/asynqmon/main.go:69 |  | Redis cluster connection |
| MAX_PAYLOAD_LENGTH | Maximum number of characters of a task payload shown in the console, 200 by default. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:70 | no | cmd/asynqmon/main.go:70 |  |  |
| MAX_RESULT_LENGTH | Maximum number of characters of a task result shown in the console, 200 by default. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:71 | no | cmd/asynqmon/main.go:71 |  |  |
| ENABLE_METRICS_EXPORTER | Mounts the Prometheus /metrics endpoint with the Asynq queue metrics, false by default. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:72 | no | cmd/asynqmon/main.go:72 |  | Prometheus /metrics endpoint |
| PROMETHEUS_ADDR | Address of the Prometheus server queried by /api/metrics; the Metrics menu entry shows only when it is set. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:73 | no | cmd/asynqmon/main.go:73 |  | Metrics view of the console |
| READ_ONLY | Restricts the API to GET requests and hides the console's actions, false by default. | no | github.com/hibiken/asynqmon | tests, starts, debug | cmd/asynqmon/main.go:74 | no | cmd/asynqmon/main.go:74 |  |  |
| NODE_ENV | Set by react-scripts; in production the API base URL is ROOT_PATH/api, otherwise http://localhost:8080 plus ROOT_PATH/api. | no | ui | starts, builds | ui/src/api.ts:8 | no |  |  |  |
| PUBLIC_URL | Root URL of the console written into index.html; the build takes it from the homepage field, the dev server from the start script. | no | ui | starts, builds | ui/public/index.html:53 | no | ui/package.json:62 | `[{"where": "script", "at": "ui/package.json:38", "how": "literal"}]` |  |
| NODE_PATH | Folder of the console's node_modules used by make assets, ui/node_modules by default. | no | ui | builds, prepares | Makefile:5, Makefile:6 | no | Makefile:3 |  |  |
| NODE_OPTIONS | Node options for the image's console build, set to the OpenSSL legacy provider. | no | ui | builds | Dockerfile:21 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:12", "how": "literal"}]` |  |
| CGO_ENABLED | Turns cgo off for the static binary of the image. | no | github.com/hibiken/asynqmon | builds | Dockerfile:47 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:44", "how": "literal"}]` |  |
| GOOS | Target operating system of the Go build: linux in the image, each matrix entry in the release. | no | github.com/hibiken/asynqmon | builds, release | Dockerfile:47, .github/workflows/release.yml:41 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:44", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:41", "how": "variable"}]` |  |
| GOARCH | Target architecture of the Go build, amd64. | no | github.com/hibiken/asynqmon | builds, release | Dockerfile:47, .github/workflows/release.yml:41 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:44", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:41", "how": "literal"}]` |  |
| GITHUB_TOKEN | Token the release workflow uses to read the release and upload its archives. | yes |  | release | .github/workflows/release.yml:34, .github/workflows/release.yml:49 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:34", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:49", "how": "secret"}]` |  |
| DOCKER_USERNAME | Docker Hub user for the login before pushing the image. | no |  | release | .github/workflows/docker-image-publish.yml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-image-publish.yml:33", "how": "secret"}]` |  |
| DOCKER_PASSWORD | Docker Hub password or token for the login before pushing the image. | yes |  | release | .github/workflows/docker-image-publish.yml:34 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-image-publish.yml:34", "how": "secret"}]` |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Physical Redis key layout of the Queue, Task, Aggregation group, Worker server, Scheduler entry, Scheduler enqueue event and Daily queue statistics entities | The keys are defined and read inside the github.com/hibiken/asynq library (outside the checkout); this repository reaches them only through asynq.Inspector calls, so the store: members are logical names, not Redis keys. |
| How a cancellation reaches the worker that processes a task | inspector.CancelProcessing (task_handlers.go:81) delegates the delivery to the asynq library, outside the checkout. |
| How the Asynq worker servers and schedulers write servers, scheduler entries, enqueue events and statistics into Redis | That code belongs to the applications built with asynq, not to this repository; no arrow from them into the store is drawn. |
| cmd/asynqmon/middlewares.go (loggingMiddleware) | Defined but never called: main.go mounts the handler without it, so no flow passes through it. |
| Embedding the handler in another Go program (README.md:190, example_test.go:11) | The host program is outside the repository; it is covered by the Monitoring HTTP handler node, not by a separate node or flow. |
| ui/build/ compiled console checked into the repository | Generated by react-scripts build and embedded with go:embed at compile time; owned as code by the Web console asset handler, not a filesystem node. |
| Documentation and project files README.md, CHANGELOG.md, LICENSE, ui/README.md, .gitignore, ui/.gitignore | Documentation and repository settings, not run by the system. |
| Send Feedback menu link and the unregistered service worker | App.tsx:263 only opens the GitHub issues page in a new tab; ui/src/serviceWorker.ts is unregistered at index.tsx:39; neither carries data of the system. |

### Of the graph

| what | class |
| --- | --- |
| every route of the handler sits under Options.RootPath (handler.go:103): empty for the standalone server, chosen by the host program when the package is embedded (README.md:190); the console's own paths follow window.ROOT_PATH at run time (ui/src/paths.ts:2) | prefix_elsewhere |
| GET /api/queues/{qname} (handler.go:119) has no caller in ui/src/api.ts | route_without_caller |
| GET /api/redis_info is registered by one of two handlers chosen by the concrete type of the Redis client (handler.go:200-205); routes and entry points list both | note |
| the Redis keys behind the stores redis/* are defined inside github.com/hibiken/asynq, outside the checkout; the store keys are logical names and their writes and reads are the handlers that call asynq.Inspector | outside_repository |
| the router's NotFoundHandler (handler.go:216) serves every other path under the root path, files of the embedded ui/build or the rendered index.html | framework_routing |
| ui/src imports pretty-bytes (ui/src/views/MetricsView.tsx:11, ui/src/components/QueuesOverviewTable.tsx:22, ui/src/components/QueueInfoBanner.tsx:5) but ui/package.json does not declare it; it resolves only transitively through ui/yarn.lock:9458 | note |
| cmd/asynqmon/middlewares.go::loggingMiddleware is never called | note |
| ui/yarn.lock:9847 locks react-scripts@4.0.3 while ui/package.json:31 asks for 5.0.1; the release workflow deletes yarn.lock before installing (.github/workflows/release.yml:37) | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | The console and the API have no login of any kind. | handler.go registers no authentication middleware; the only guard is the read-only mode (handler.go:211). | no_login |
| ui | The Web console has no browser-driven tests. | The only test, ui/src/App.test.tsx, renders App in Jest's jsdom; no Playwright, Cypress or similar runner is declared in ui/package.json. | no_ui_tests |
| ui | No debug command for the console. | No debug configuration is declared; the console runs in the browser, whose developer tools are the way to debug it, and no attach convention applies. | no_debug |
| ui | yarn eject (ui/package.json:41). | Ejects the Create React App configuration; none of the five kinds. | other_kind |
| github.com/hibiken/asynqmon | Release and analysis steps: the tar archive and its upload to the GitHub release (.github/workflows/release.yml:42, :47), the Docker Hub login, build and push actions (.github/workflows/docker-image-publish.yml:31, :37), and the CodeQL init, autobuild and analyze actions (.github/workflows/codeql-analysis.yml:35, :46, :60). | Publication and static analysis; the image build of the publish workflow runs inside docker/build-push-action with no command words. | other_kind |
| github.com/hibiken/asynqmon | How a Redis server for a local start or a debug session is provided. | Every start needs Redis (127.0.0.1:6379 by default, cmd/asynqmon/main.go:63; host.docker.internal:6379 in Makefile:23), and no compose file, script or workflow of the repository starts one. | not_established |
