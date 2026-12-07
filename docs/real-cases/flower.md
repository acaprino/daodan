# Flower (`flower`)

Written by `python tests/references/case_pages.py` from the references in `examples/flower/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mher/flower |
| commit | 15d22672a3a71415fffc868d0f1befb936baed6d |
| licence | BSD-3-Clause |
| why | Single-package Python Tornado web application and REST API monitoring and administering Celery clusters over RabbitMQ and Redis, featuring four OAuth2 identity providers plus HTTP Basic Auth, Prometheus/Grafana observability, local shelve/DBM persistence, and setuptools dynamic requirements loading with -r includes. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 50 |
| flows | 27 |
| flow steps | 108 |
| modules | 1 |
| entry points | 74 |
| routes joined to callers | 29 |
| external calls | 13 |
| stores | 12 |
| declared commands | 15 |
| proposed commands | 1 |
| environment variables | 51 |
| of which secret | 8 |
| logins | 6 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Flower | altro |  |  |  | Open-source web application and HTTP API for real-time monitoring and remote administration of Celery clusters. | flower, setup.py, setup.cfg, MANIFEST.in, requirements, Dockerfile, docker-compose.yml, prometheus.yml, grafana, examples, scss, tox.ini, tests, .github, .pylintrc, .readthedocs.yaml | `[{"at": "setup.py:48", "has": "name='flower'"}, {"at": "flower/command.py:37", "has": "Web based tool for monitoring and administrating Celery clusters."}]` |  |  |  |  |  |  |
| CLI entrypoint and configuration | funzionalità |  | Flower |  | Celery Click subcommand parsing FLOWER_* environment variables, flowerconfig.py, CLI flags, SSL options, and starting the Tornado HTTP server. | flower/__init__.py, flower/__main__.py, flower/command.py, flower/options.py, setup.py | `[{"at": "setup.py:66", "has": "'flower = flower.command:flower'"}, {"at": "flower/command.py:36", "has": "def flower(ctx, tornado_argv):"}]` |  |  |  |  |  |  |
| Configuration file | filesystem |  | CLI entrypoint and configuration |  | Optional Python configuration file (default flowerconfig.py) and TLS certificate/key files read at startup. | flower/command.py::apply_options, flower/options.py | `[{"at": "flower/options.py:7", "has": "DEFAULT_CONFIG_FILE = 'flowerconfig.py'"}, {"at": "flower/command.py:87", "has": "parse_config_file(os.path.abspath(options.conf), final=False)"}]` |  |  |  |  |  |  |
| Web application | applicazione |  | Flower | Browser | Tornado web server hosting the Flower monitoring UI, REST management API, OAuth2/Basic auth guard, Prometheus exporter, and static assets. | flower/app.py, flower/urls.py, flower/views, flower/api, flower/templates, flower/static, flower/utils/__init__.py, flower/utils/authentication.py, flower/utils/blocking.py, flower/utils/broker.py, flower/utils/tasks.py, flower/utils/template.py | `[{"at": "flower/app.py:36", "has": "class Flower(tornado.web.Application):"}, {"at": "flower/urls.py:23", "has": "handlers = ["}]` |  |  |  |  |  |  |
| Workers overview | schermata |  | Web application | Browser | Cluster overview screen displaying online workers, active/succeeded/failed task totals, and an auto-refreshing DataTable polling /workers?json=1. | flower/templates/workers.html, flower/views/workers.py::WorkersView, flower/static/js/flower.js | `[{"at": "flower/urls.py:25", "has": "url(r\"/\", WorkersView, name='main')"}, {"at": "flower/views/workers.py:91", "has": "self.render(\"workers.html\","}]` | GET /, GET /workers |  |  |  |  |  |
| Worker details | schermata |  | Web application | Browser | Single-worker screen with Pool, Broker, Queues, Tasks, Limits, Config, System, and Other tabs plus remote-control actions for shutdown, pool scaling, queue consumers, and task limits. | flower/templates/worker.html, flower/views/workers.py::WorkerView, flower/static/js/flower.js | `[{"at": "flower/urls.py:27", "has": "url(r\"/worker/(.+)\", WorkerView, name='worker')"}, {"at": "flower/views/workers.py:42", "has": "\"worker.html\","}]` | GET /worker/(.+) |  |  |  |  |  |
| Tasks history | schermata |  | Web application | Browser | Server-side paginated and searchable task history screen with state filter buttons backed by /tasks/datatable. | flower/templates/tasks.html, flower/views/tasks.py::TasksView, flower/views/tasks.py::TasksDataTable, flower/static/js/flower.js | `[{"at": "flower/urls.py:29", "has": "url(r\"/tasks\", TasksView, name='tasks')"}, {"at": "flower/urls.py:30", "has": "url(r\"/tasks/datatable\", TasksDataTable)"}]` | GET /tasks, GET /tasks/datatable, POST /tasks/datatable |  |  |  |  |  |
| Task details | schermata |  | Web application | Browser | Single-task detail screen showing arguments, result, timestamps, traceback, worker link, and Revoke or Terminate controls. | flower/templates/task.html, flower/views/tasks.py::TaskView, flower/static/js/flower.js | `[{"at": "flower/urls.py:28", "has": "url(r\"/task/(.+)\", TaskView, name='task')"}, {"at": "flower/views/tasks.py:22", "has": "\"task.html\","}]` | GET /task/(.+) |  |  |  |  |  |
| Broker queues | schermata |  | Web application | Browser | Broker inspection screen displaying the active broker URL and queue message counts, ready counts, unacked counts, and consumers. | flower/templates/broker.html, flower/views/broker.py::BrokerView | `[{"at": "flower/urls.py:31", "has": "url(r\"/broker\", BrokerView, name='broker')"}, {"at": "flower/views/broker.py:20", "has": "self.render(\"broker.html\","}]` | GET /broker |  |  |  |  |  |
| Shell, logout, and error screens | schermata |  | Web application | Browser | Shared layout, navigation bar with theme switcher, logout confirmation screen, and 403/404/500 error pages. | flower/templates/base.html, flower/templates/navbar.html, flower/templates/logout.html, flower/templates/404.html, flower/templates/error.html, flower/views/error.py, flower/static/js/theme.js, flower/static/css/flower.css | `[{"at": "flower/templates/navbar.html:1", "has": "aria-label=\"Primary navigation\""}, {"at": "flower/templates/logout.html:10", "has": "You have been logged out"}]` | GET /logout, GET /.*, POST /.* |  |  |  |  |  |
| Browser local storage | filesystem |  | Web application | Browser | Browser localStorage holding the user's selected UI theme (flower-theme) alongside DataTables state. | flower/static/js/theme.js, store:localStorage/flower-theme | `[{"at": "flower/static/js/theme.js:4", "has": "var storageKey = \"flower-theme\";"}, {"at": "flower/static/js/theme.js:26", "has": "window.localStorage.setItem(storageKey, theme);"}]` |  |  |  |  |  |  |
| Authentication and XSRF guard | autenticazione |  | Web application |  | Request handler base enforcing HTTP Basic Auth, OAuth2 signed user cookies, FLOWER_UNAUTHENTICATED_API gating, CORS headers, and XSRF/Fetch-Metadata CSRF protection. | flower/views/__init__.py::BaseHandler, flower/api/__init__.py::BaseApiHandler, flower/utils/authentication.py, store:cookie/user, store:cookie/_xsrf | `[{"at": "flower/views/__init__.py:127", "has": "def get_current_user(self):"}, {"at": "flower/api/__init__.py:19", "has": "if not (self.application.options.basic_auth or self.application.options.auth) and not self.unauthenticated_api:"}]` |  |  |  |  |  |  |
| OAuth2 login handlers | autenticazione |  | Web application |  | Pluggable OAuth2 authorization-code login and logout handlers for Google, GitHub, GitLab, and Okta with CSRF state-cookie verification. | flower/views/auth.py, store:cookie/oauth_state | `[{"at": "flower/urls.py:62", "has": "(r\"/login/?\", auth.LoginHandler)"}, {"at": "flower/views/auth.py:100", "has": "return instantiate(options.auth_provider or NotFoundErrorHandler, *args, **kwargs)"}]` | GET /login/?, GET /logout |  |  |  |  |  |
| Worker control API | servizio o API |  | Web application |  | REST API endpoints listing worker metadata and broadcasting shutdown, pool restart/grow/shrink/autoscale, and queue consumer commands to Celery workers. | flower/api/workers.py, flower/api/control.py, flower/utils/blocking.py | `[{"at": "flower/urls.py:33", "has": "(r\"/api/workers\", workers.ListWorkers)"}, {"at": "flower/api/control.py:64", "has": "await self.run_blocking("}]` | GET /api/workers, POST /api/worker/shutdown/(.+), POST /api/worker/pool/restart/(.+), POST /api/worker/pool/grow/(.+), POST /api/worker/pool/shrink/(.+), POST /api/worker/pool/autoscale/(.+), POST /api/worker/queue/add-consumer/(.+), POST /api/worker/queue/cancel-consumer/(.+) |  |  |  |  |  |
| Task execution and query API | servizio o API |  | Web application |  | REST API endpoints querying task history/info/types, publishing or executing tasks, reading results, and aborting, revoking, or limiting tasks. | flower/api/tasks.py, flower/api/control.py::TaskRevoke, flower/api/control.py::TaskTimout, flower/api/control.py::TaskRateLimit, flower/utils/tasks.py, flower/utils/blocking.py | `[{"at": "flower/urls.py:43", "has": "(r\"/api/tasks\", tasks.ListTasks)"}, {"at": "flower/api/tasks.py:155", "has": "result = await self.run_blocking("}]` | GET /api/tasks, GET /api/task/types, GET /api/task/info/(.*), POST /api/task/apply/(.+), POST /api/task/async-apply/(.+), POST /api/task/send-task/(.+), GET /api/task/result/(.+), POST /api/task/abort/(.+), POST /api/task/revoke/(.+), POST /api/task/timeout/(.+), POST /api/task/rate-limit/(.+) |  |  |  |  |  |
| Broker inspection service | servizio o API |  | Web application |  | Asynchronous broker adapter querying queue statistics from RabbitMQ's HTTP Management API or Redis/Sentinel/SSL/Unix-socket LLEN pipelines. | flower/utils/broker.py, flower/api/tasks.py::GetQueueLengths | `[{"at": "flower/urls.py:45", "has": "(r\"/api/queues/length\", tasks.GetQueueLengths)"}, {"at": "flower/utils/broker.py:262", "has": "class Broker:"}]` | GET /api/queues/length |  |  |  |  |  |
| Metrics and healthcheck endpoints | servizio o API |  | Web application |  | Unauthenticated HTTP endpoints exposing Prometheus text exposition metrics and a plain-text OK healthcheck. | flower/views/monitor.py | `[{"at": "flower/urls.py:56", "has": "(r\"/metrics\", monitor.Metrics)"}, {"at": "flower/urls.py:57", "has": "(r\"/healthcheck\", monitor.Healthcheck)"}]` | GET /metrics, GET /healthcheck |  |  |  |  |  |
| Static assets handler | servizio o API |  | Web application |  | Tornado StaticFileHandler serving compiled Bootstrap CSS/JS, jQuery, DataTables, Moment, Flower scripts/styles, and favicon. | flower/urls.py, flower/static | `[{"at": "flower/urls.py:59", "has": "(r\"/static/(.*)\", StaticFileHandler,"}]` | GET /static/(.*) |  |  |  |  |  |
| Worker inspector | servizio o API |  | Flower |  | Asynchronous Celery remote-control inspector polling stats, active_queues, registered, conf, and per-worker task lists into an in-memory cache. | flower/inspector.py | `[{"at": "flower/inspector.py:12", "has": "class Inspector:"}, {"at": "flower/inspector.py:80", "has": "inspect = self.capp.control.inspect(timeout=self.timeout, destination=destination)"}]` |  |  |  |  |  |  |
| Event collector and metrics engine | coda |  | Flower |  | Background event-capture subsystem streaming Celery worker and task events, indexing tasks for search, updating Prometheus metrics, and persisting state. | flower/events.py, flower/utils/search.py | `[{"at": "flower/events.py:152", "has": "class Events(threading.Thread):"}, {"at": "flower/app.py:60", "has": "self.events = events or Events("}]` |  |  |  |  |  |  |
| Celery event receiver | coda |  | Event collector and metrics engine |  | Daemon thread running Kombu/Celery EventReceiver with exponential backoff and marshalling every event onto Tornado's IOLoop thread. | flower/events.py::Events | `[{"at": "flower/events.py:218", "has": "recv = EventReceiver(conn,"}, {"at": "flower/events.py:282", "has": "self.io_loop.add_callback(partial(self.state.event, event))"}]` |  |  |  |  |  |  |
| Periodic events enabler | lavoro a orario |  | Event collector and metrics engine |  | Tornado PeriodicCallback running every 5 seconds to call capp.control.enable_events for newly started workers. | flower/events.py::Events.on_enable_events | `[{"at": "flower/events.py:186", "has": "self.timer = PeriodicCallback(self.on_enable_events,"}, {"at": "flower/events.py:276", "has": "None, self.capp.control.enable_events)"}]` |  |  |  |  |  |  |
| Periodic state saver | lavoro a orario |  | Event collector and metrics engine |  | Optional Tornado PeriodicCallback atomically saving EventsState and counters to the shelve DBM file every state_save_interval milliseconds. | flower/events.py::Events.save_state | `[{"at": "flower/events.py:180", "has": "self.state_save_timer = PeriodicCallback(self.save_state,"}, {"at": "flower/events.py:257", "has": "with shelve.open(tmp, flag='n') as state:"}]` |  |  |  |  |  |  |
| Task search index | funzionalità |  | Event collector and metrics engine |  | In-memory inverted index and boolean query parser evaluating field-scoped search queries across received tasks. | flower/utils/search.py | `[{"at": "flower/events.py:116", "has": "self.search_engine = TaskSearchEngine()"}, {"at": "flower/utils/search.py:9", "has": "SEARCH_FIELDS = frozenset({'name', 'state', 'worker', 'args', 'kwargs', 'result'})"}]` |  |  |  |  |  |  |
| Prometheus metrics collector | funzionalità |  | Event collector and metrics engine |  | Prometheus client metrics recorder tracking event counts, task runtimes, prefetch latency, prefetched counts, worker online status, and active task counts. | flower/events.py::PrometheusMetrics, flower/app.py::Flower.purge_offline_worker_metrics | `[{"at": "flower/events.py:34", "has": "class PrometheusMetrics:"}, {"at": "flower/app.py:129", "has": "def purge_offline_worker_metrics(self):"}]` |  |  |  |  |  |  |
| Persistent state store | filesystem |  | Event collector and metrics engine |  | Local Python shelve (DBM) database file on disk (--db, default flower, under $FLOWER_DATA_DIR in Docker) storing serialized EventsState and worker event counters. | flower/events.py::Events.load_state, flower/events.py::Events.save_state, store:shelve/events, store:shelve/counter | `[{"at": "flower/events.py:237", "has": "with shelve.open(self.db) as state:"}, {"at": "Dockerfile:34", "has": "VOLUME $FLOWER_DATA_DIR"}]` |  |  |  |  |  |  |
| In-memory cluster state | database |  | Flower |  | In-process state holding Celery worker snapshots, bounded task history, search index, event counters, and Prometheus metric series. | flower/events.py::EventsState, flower/inspector.py::Inspector | `[{"at": "flower/events.py:109", "has": "class EventsState(State):"}, {"at": "flower/inspector.py:23", "has": "self.workers = collections.defaultdict(dict)"}]` |  |  |  |  |  |  |
| Worker state | entità |  | In-memory cluster state | In-memory cluster state | Per-worker liveness, heartbeats, load averages, task event counters, and remote-control inspection snapshots (stats, queues, registered tasks, conf). | flower/events.py::EventsState, flower/inspector.py::Inspector, store:memory/workers, store:memory/worker_counters, store:memory/inspector_workers | `[{"at": "flower/events.py:114", "has": "self.counter = collections.defaultdict(Counter)"}, {"at": "flower/inspector.py:74", "has": "info = self.workers[workername]"}]` |  |  |  |  |  |  |
| Task record | entità |  | In-memory cluster state | In-memory cluster state | Bounded LRU task history keyed by UUID with state, arguments, result, timestamps, worker assignment, and search index entries. | flower/events.py::EventsState, flower/utils/search.py::TaskSearchEngine, store:memory/tasks, store:memory/task_search_index | `[{"at": "flower/events.py:145", "has": "task = self.tasks[event['uuid']]"}, {"at": "flower/utils/tasks.py:55", "has": "return events.state.tasks.get(task_id)"}]` |  |  |  |  |  |  |
| Prometheus metric series | entità |  | In-memory cluster state | In-memory cluster state | In-memory Prometheus counters, gauges, and histograms exported on /metrics. | flower/events.py::PrometheusMetrics, store:prometheus/metrics | `[{"at": "flower/events.py:36", "has": "self.events = PrometheusCounter('flower_events_total', \"Number of events\", ['worker', 'type', 'task'])"}, {"at": "flower/views/monitor.py:9", "has": "self.write(prometheus_client.generate_latest())"}]` |  |  |  |  |  |  |
| Docker and observability stack | altro |  | Flower |  | Container build definition, local Docker Compose stack (Redis, example Celery worker, Flower, Prometheus, Grafana), Grafana provisioning, alert rules, Nginx reverse-proxy sample, and PyCharm Docker run configurations. | Dockerfile, docker-compose.yml, .dockerignore, prometheus.yml, grafana, examples | `[{"at": "Dockerfile:36", "has": "CMD [\"celery\", \"flower\"]"}, {"at": "docker-compose.yml:41", "has": "command: celery -A tasks flower"}]` |  |  |  |  |  |  |
| Frontend asset builder | altro |  | Flower |  | Shell build script and custom SCSS palette compiling Bootstrap CSS and JS bundles into flower/static/. | scss | `[{"at": "scss/build.sh:27", "has": "npx --no-install sass scss/flower.scss dist/css/bootstrap.min.css --style=compressed"}, {"at": "scss/flower.scss:24", "has": "@import \"bootstrap\";"}]` |  |  |  |  |  |  |
| CI and test suite | altro |  | Flower |  | GitHub Actions workflows, Tox matrix, Tornado unittest suite, load scripts, Pylint configuration, pip requirement lists, and Read the Docs configuration. | .github, tox.ini, tests, .pylintrc, requirements, setup.cfg, MANIFEST.in, .readthedocs.yaml | `[{"at": ".github/workflows/build.yml:60", "has": "python -m tests.unit"}, {"at": "tox.ini:25", "has": "python -m tests.unit"}]` |  |  |  |  |  |  |
| Cluster operator | attore | external |  |  | Human operator monitoring Celery cluster health, browsing tasks and broker queues, and invoking worker/task administration actions in a web browser. |  | `[{"at": "flower/templates/workers.html:13", "has": "Cluster overview"}, {"at": "flower/templates/worker.html:25", "has": "Actions"}]` |  | flower/templates/workers.html:13, flower/templates/worker.html:25 |  |  |  |  |
| API client | attore | external |  |  | External script or service invoking Flower's HTTP REST API to query cluster state, submit tasks, or control workers. |  | `[{"at": "flower/api/tasks.py:95", "has": "POST /api/task/apply/tasks.add HTTP/1.1"}, {"at": "README.rst:83", "has": "The Flower API lets you manage the cluster over HTTP."}]` |  | flower/api/tasks.py:86, flower/api/control.py:26 |  |  |  |  |
| Developer | attore | external |  |  | Maintainer running tests, linting, building frontend Bootstrap assets, or pushing releases. |  | `[{"at": "tests/run-unit-tests.sh:4", "has": "python -m tests.unit"}, {"at": "scss/build.sh:27", "has": "npx --no-install sass scss/flower.scss"}]` |  | tox.ini:1, scss/build.sh:1 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering Flower HTML templates and executing jQuery, Bootstrap, DataTables, Moment, and theme scripts. |  | `[{"at": "flower/templates/base.html:3", "has": "<html lang=\"en\">"}, {"at": "flower/static/js/flower.js:1", "has": "/*jslint browser: true */"}]` |  | flower/templates/base.html:3, flower/static/js/flower.js:1 |  |  |  |  |
| Celery worker cluster | coda | external |  |  | Distributed Celery workers emitting task and worker events and responding to inspect, broadcast, revoke, rate-limit, and time-limit control commands. |  | `[{"at": "flower/inspector.py:80", "has": "self.capp.control.inspect(timeout=self.timeout, destination=destination)"}, {"at": "flower/api/control.py:65", "has": "self.capp.control.broadcast"}]` |  | flower/events.py:218, flower/inspector.py:80, flower/api/control.py:65 | celery | piattaforma di integrazione | distributed Celery worker processes monitored and remotely controlled by Flower | Celery event stream and remote-control inspection/broadcast commands over the broker |
| RabbitMQ | coda | external |  |  | RabbitMQ AMQP broker carrying Celery events, tasks, and control commands, plus its Management HTTP API queried for queue depths. |  | `[{"at": "flower/utils/broker.py:47", "has": "class RabbitMQ(BrokerBase):"}, {"at": "flower/utils/broker.py:64", "has": "url = urljoin(self.http_api, 'queues/' + self.vhost)"}]` |  | flower/utils/broker.py:47, flower/utils/broker.py:71 | rabbitmq | provider | AMQP message broker and HTTP Management API for queue inspection | AMQP broker transport via Kombu/Celery and HTTP GET to /api/{vhost}/queues/{vhost} |
| Redis | database | external |  |  | Redis server (standalone, TLS, Unix socket, or Sentinel) used as Celery broker and result backend and queried directly for queue lengths. |  | `[{"at": "flower/utils/broker.py:146", "has": "pipeline.llen(queue)"}, {"at": "docker-compose.yml:3", "has": "image: redis:alpine"}]` |  | flower/utils/broker.py:98, docker-compose.yml:3, examples/tasks.py:9 | redis | provider | Celery message broker, result backend, and queue-depth inspection store | Redis protocol via Celery/Kombu and async redis-py pipeline LLEN calls (standalone, SSL, Unix socket, Sentinel) |
| Google OAuth | autenticazione | external |  |  | Google OAuth2 identity service authenticating operators by verified email against the --auth pattern. |  | `[{"at": "flower/views/auth.py:53", "has": "class GoogleAuth2LoginHandler(BaseHandler, OAuth2StateMixin,"}, {"at": "flower/views/auth.py:83", "has": "'https://www.googleapis.com/userinfo/v2/me'"}]` |  | flower/views/auth.py:53, flower/views/auth.py:83 | google.oauth | provider | OAuth2 identity provider for operator sign-in | OAuth2 authorization-code redirect and HTTPS GET to googleapis.com/userinfo/v2/me |
| GitHub OAuth | autenticazione | external |  |  | GitHub OAuth2 identity service authenticating operators by verified email against the --auth pattern. |  | `[{"at": "flower/views/auth.py:110", "has": "class GithubLoginHandler(BaseHandler, OAuth2StateMixin, tornado.auth.OAuth2Mixin):"}, {"at": "flower/views/auth.py:161", "has": "return 'https://api.github.com/user/emails'"}]` |  | flower/views/auth.py:110, flower/views/auth.py:161 | github.oauth | provider | OAuth2 identity provider for operator sign-in (GitHub.com or Enterprise) | OAuth2 authorization-code flow and HTTPS GET to /user/emails |
| GitLab OAuth | autenticazione | external |  |  | GitLab OAuth2 identity service authenticating operators by email and optional allowed groups. |  | `[{"at": "flower/views/auth.py:198", "has": "class GitLabLoginHandler(BaseHandler, OAuth2StateMixin, tornado.auth.OAuth2Mixin):"}, {"at": "flower/views/auth.py:254", "has": "f'https://{self._OAUTH_GITLAB_DOMAIN}/api/v4/user'"}]` |  | flower/views/auth.py:198, flower/views/auth.py:254 | gitlab.oauth | provider | OAuth2 identity provider with optional group membership enforcement | OAuth2 authorization-code flow and HTTPS GET to /api/v4/user and /api/v4/groups |
| Okta OAuth | autenticazione | external |  |  | Okta OAuth2/OIDC identity service authenticating operators with verified email against the --auth pattern. |  | `[{"at": "flower/views/auth.py:289", "has": "class OktaLoginHandler(BaseHandler, OAuth2StateMixin, tornado.auth.OAuth2Mixin):"}, {"at": "flower/views/auth.py:307", "has": "return f\"{self.base_url}/v1/userinfo\""}]` |  | flower/views/auth.py:289, flower/views/auth.py:307 | okta.oauth | provider | OAuth2/OIDC identity provider for operator sign-in | OAuth2 authorization-code flow and HTTPS GET to /v1/userinfo |
| Prometheus | servizio o API | external |  |  | Prometheus monitoring server scraping Flower's /metrics endpoint and evaluating Celery worker/task alerts. |  | `[{"at": "prometheus.yml:8", "has": "- targets: ['flower:5555']"}, {"at": "docker-compose.yml:7", "has": "image: prom/prometheus"}]` |  | prometheus.yml:6, docker-compose.yml:7, examples/prometheus-alerts.yaml:1 | prometheus | piattaforma di integrazione | metrics scraper and alert evaluator for Celery cluster telemetry | HTTP scrape of GET /metrics on port 5555 every 15 seconds |
| Grafana | servizio o API | external |  |  | Grafana server provisioned with the Prometheus datasource and Celery monitoring dashboard. |  | `[{"at": "docker-compose.yml:13", "has": "image: grafana/grafana"}, {"at": "grafana/provisioning/datasources/prometheus.yml:8", "has": "url: http://prometheus:9090"}]` |  | docker-compose.yml:13, grafana/provisioning/datasources/prometheus.yml:4, grafana/provisioning/dashboards/flower.yml:4 | grafana | piattaforma di integrazione | dashboarding service visualizing Flower Prometheus metrics | PromQL queries against Prometheus datasource with provisioned dashboard JSON |
| Nginx | servizio o API | external |  |  | Optional Nginx reverse proxy sitting in front of Flower when deployed behind a URL prefix. |  | `[{"at": "examples/nginx.conf:6", "has": "proxy_pass http://localhost:5555;"}]` |  | examples/nginx.conf:5, docs/reverse-proxy.rst:25 | nginx | provider | optional HTTP reverse proxy forwarding prefixed requests to Flower | HTTP proxy_pass to localhost:5555 with url_prefix |
| Github Actions | servizio o API | external |  |  | GitHub Actions CI/CD runner executing build.yml and docker.yml. |  | `[{"at": ".github/workflows/build.yml:6", "has": "build:"}, {"at": ".github/workflows/docker.yml:25", "has": "docker:"}]` |  | .github/workflows/build.yml:1, .github/workflows/docker.yml:1 | github.actions | provider | CI/CD platform running the Python/Celery test matrix, Pylint, and Docker builds | GitHub Actions workflows in .github/workflows/ |
| Docker Hub | altro | external |  |  | Docker Hub registry publishing linux/amd64 and linux/arm64 mher/flower images. |  | `[{"at": ".github/workflows/docker.yml:38", "has": "images: mher/flower"}, {"at": ".github/workflows/docker.yml:96", "has": "mher/flower:latest"}]` |  | .github/workflows/docker.yml:38, .github/workflows/docker.yml:96 | docker-hub | provider | container registry hosting official mher/flower multi-arch images | Docker Buildx push from GitHub Actions using Docker Hub credentials |
| Read The Docs | schermata | external |  |  | Read the Docs service building and hosting Flower's Sphinx documentation. |  | `[{"at": ".readthedocs.yaml:12", "has": "configuration: docs/conf.py"}, {"at": "flower/templates/navbar.html:83", "has": "https://flower.readthedocs.io/"}]` |  | .readthedocs.yaml:12, flower/templates/navbar.html:83 | readthedocs | provider | hosted Sphinx documentation build and publication platform | Automated Sphinx HTML builds configured by .readthedocs.yaml |

## 4. Flows

### HTTP Basic authentication on web and API requests

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Cluster operator, API client, Authentication and XSRF guard, Workers overview, Worker control API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication and XSRF guard | Any @web.authenticated web view or /api/* route with --basic_auth enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Workers overview | Protected web page rendered or HTTP 401 Basic realm challenge returned |
| shown value | Worker control API | Protected API handler executes or returns HTTP 401/403 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Authentication and XSRF guard | HTTP request with Basic Authorization header | attiva | flower/views/__init__.py:131 | auth_header = self.request.headers.get("Authorization", "") |
| 2 | API client | Authentication and XSRF guard | HTTP API request with Basic Authorization header | attiva | flower/api/__init__.py:19 | if not (self.application.options.basic_auth or self.application.options.auth) |
| 3 | Authentication and XSRF guard | Workers overview | authenticated browser request after constant-time credential match | chiama | flower/views/__init__.py:138 | if hmac.compare_digest(stored_credential, credentials): |
| 4 | Authentication and XSRF guard | Worker control API | authenticated API request passing origin/fetch-site CSRF check | chiama | flower/views/__init__.py:60 | if site and site != 'same-origin': |

### Google OAuth2 sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Cluster operator, Authentication and XSRF guard, OAuth2 login handlers, Google OAuth, Workers overview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OAuth2 login handlers | GET /login and OAuth2 callback GET /login?code=...&state=... |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Authentication and XSRF guard | Signed HttpOnly user cookie issued and oauth_state cookie cleared |
| shown value | Workers overview | Authenticated operator redirected to Workers overview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Authentication and XSRF guard | unauthenticated request redirected to /login | attiva | flower/urls.py:18 | "login_url": '/login', |
| 2 | Authentication and XSRF guard | OAuth2 login handlers | GET /login dispatch to GoogleAuth2LoginHandler | chiama | flower/views/auth.py:100 | return instantiate(options.auth_provider or NotFoundErrorHandler, *args, **kwargs) |
| 3 | OAuth2 login handlers | Google OAuth | OAuth2 authorization redirect with signed oauth_state cookie and code exchange | chiama | flower/views/auth.py:67 | self.authorize_redirect( |
| 4 | Google OAuth | OAuth2 login handlers | access token and userinfo email profile | legge | flower/views/auth.py:83 | 'https://www.googleapis.com/userinfo/v2/me' |
| 5 | OAuth2 login handlers | Authentication and XSRF guard | verified email checked against --auth and stored in HttpOnly signed user cookie | scrive | flower/views/auth.py:93 | self.set_secure_cookie("user", str(email)) |
| 6 | OAuth2 login handlers | Workers overview | redirect to safe next URL | chiama | flower/views/auth.py:95 | self.redirect(get_next_url(self)) |

### GitHub OAuth2 sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Cluster operator, OAuth2 login handlers, GitHub OAuth, Authentication and XSRF guard, Workers overview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OAuth2 login handlers | GET /login with auth_provider=flower.views.auth.GithubLoginHandler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Authentication and XSRF guard | Signed user session cookie set for verified GitHub email |
| shown value | Workers overview | Operator redirected into Flower UI |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | OAuth2 login handlers | GET /login request with GithubLoginHandler auth_provider | attiva | flower/views/auth.py:139 | async def get(self): |
| 2 | OAuth2 login handlers | GitHub OAuth | OAuth2 authorization code exchange at /login/oauth/access_token | chiama | flower/views/auth.py:128 | response = await self.get_auth_http_client().fetch( |
| 3 | GitHub OAuth | OAuth2 login handlers | verified user email list from GitHub /user/emails API | legge | flower/views/auth.py:172 | self._email_api_url(), |
| 4 | OAuth2 login handlers | Authentication and XSRF guard | matching verified email written to signed user cookie | scrive | flower/views/auth.py:193 | self.set_secure_cookie("user", str(emails.pop())) |
| 5 | OAuth2 login handlers | Workers overview | redirect to safe next URL | chiama | flower/views/auth.py:195 | self.redirect(get_next_url(self)) |

### GitLab OAuth2 sign-in with group authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Cluster operator, OAuth2 login handlers, GitLab OAuth, Authentication and XSRF guard, Workers overview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OAuth2 login handlers | GET /login with auth_provider=flower.views.auth.GitLabLoginHandler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Authentication and XSRF guard | Signed user cookie set after email and optional GitLab group check |
| shown value | Workers overview | Operator redirected into Flower UI |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | OAuth2 login handlers | GET /login request with GitLabLoginHandler auth_provider | attiva | flower/views/auth.py:225 | async def get(self): |
| 2 | OAuth2 login handlers | GitLab OAuth | OAuth2 token request to /oauth/token | chiama | flower/views/auth.py:214 | response = await self.get_auth_http_client().fetch( |
| 3 | GitLab OAuth | OAuth2 login handlers | user profile email and group memberships from /api/v4/user and /api/v4/groups | legge | flower/views/auth.py:269 | f'https://{self._OAUTH_GITLAB_DOMAIN}/api/v4/groups?min_access_level={min_access_level}' |
| 4 | OAuth2 login handlers | Authentication and XSRF guard | authorized email persisted in signed user cookie | scrive | flower/views/auth.py:285 | self.set_secure_cookie('user', str(user_email)) |
| 5 | OAuth2 login handlers | Workers overview | redirect to safe next URL | chiama | flower/views/auth.py:286 | self.redirect(get_next_url(self)) |

### Okta OAuth2 sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Cluster operator, OAuth2 login handlers, Okta OAuth, Authentication and XSRF guard, Workers overview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OAuth2 login handlers | GET /login with auth_provider=flower.views.auth.OktaLoginHandler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Authentication and XSRF guard | Signed user session cookie issued |
| shown value | Workers overview | Operator redirected into Flower UI |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | OAuth2 login handlers | GET /login request with OktaLoginHandler auth_provider | attiva | flower/views/auth.py:329 | async def get(self): |
| 2 | OAuth2 login handlers | Okta OAuth | OAuth2 code exchange at /v1/token | chiama | flower/views/auth.py:318 | response = await self.get_auth_http_client().fetch( |
| 3 | Okta OAuth | OAuth2 login handlers | verified email claim from /v1/userinfo | legge | flower/views/auth.py:352 | response = await self.get_auth_http_client().fetch( |
| 4 | OAuth2 login handlers | Authentication and XSRF guard | verified email written to signed user cookie | scrive | flower/views/auth.py:371 | self.set_secure_cookie("user", str(email)) |
| 5 | OAuth2 login handlers | Workers overview | redirect to safe next URL | chiama | flower/views/auth.py:373 | self.redirect(get_next_url(self)) |

### Session logout

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Cluster operator, Shell, logout, and error screens, OAuth2 login handlers, Authentication and XSRF guard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shell, logout, and error screens | Log out link in navbar calling GET /logout |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Authentication and XSRF guard | Signed user cookie cleared |
| shown value | Shell, logout, and error screens | Logged out confirmation page rendered with Log in again link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Shell, logout, and error screens | click on Log out icon in navigation bar | attiva | flower/templates/navbar.html:105 | href="{{ reverse_url('logout') }}" |
| 2 | Shell, logout, and error screens | OAuth2 login handlers | GET /logout request | chiama | flower/urls.py:63 | url(r"/logout", auth.LogoutHandler, name='logout') |
| 3 | OAuth2 login handlers | Authentication and XSRF guard | clear signed user cookie | scrive | flower/views/auth.py:105 | self.clear_cookie('user') |
| 4 | OAuth2 login handlers | Shell, logout, and error screens | render logout.html confirmation page | chiama | flower/views/auth.py:107 | self.render('logout.html') |

### Live workers overview and auto-refresh

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Workers overview, Worker state, Worker inspector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Workers overview | GET / and GET /workers (plus AJAX GET /workers?json=1) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Workers overview | Live summary metric cards and DataTable updated with per-worker status and task counts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Workers overview | GET / or /workers navigation and periodic /workers?json=1 AJAX polling | attiva | flower/static/js/flower.js:786 | url: url_prefix() + '/workers?json=1' |
| 2 | Worker state | Workers overview | worker liveness, load average, active count, and event counters from EventsState | legge | flower/views/workers.py:63 | for name, values in events.counter.items(): |
| 3 | Workers overview | Worker inspector | optional background worker inspection when refresh=1 | chiama | flower/views/workers.py:58 | self.application.update_workers() |

### Worker detail inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Worker details, Worker inspector, Celery worker cluster, Worker state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Worker details | GET /worker/<name> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Worker state | Worker inspection cache populated or refreshed in background |
| shown value | Worker details | Tabbed worker detail page rendered with Pool, Broker, Queues, Tasks, Limits, Config, and System stats |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Worker details | GET /worker/<name> request from workers table link | attiva | flower/static/js/flower.js:142 | url_prefix() + '/worker/' |
| 2 | Worker details | Worker inspector | inspect request for all 8 methods on target worker | chiama | flower/views/workers.py:18 | update = self.application.update_workers(workername=name) |
| 3 | Worker inspector | Celery worker cluster | Celery remote-control inspect RPCs (stats, active_queues, registered, scheduled, active, reserved, revoked, conf) | chiama | flower/inspector.py:80 | inspect = self.capp.control.inspect(timeout=self.timeout, destination=destination) |
| 4 | Worker inspector | Worker state | sanitized inspection snapshots cached in Inspector.workers | scrive | flower/inspector.py:75 | info[method] = response |
| 5 | Worker state | Worker details | cached worker stats, queues, tasks, limits, and config for rendering | legge | flower/views/workers.py:27 | worker = self.application.workers.get(name) |

### Task history search and filtering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Tasks history, Task search index, Task record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Tasks history | GET /tasks and server-side POST /tasks/datatable |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Tasks history | Filtered, sorted page of tasks or inline query syntax error displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Tasks history | state filter button click or search query input triggering POST /tasks/datatable | attiva | flower/static/js/flower.js:954 | url: url_prefix() + '/tasks/datatable' |
| 2 | Tasks history | Task search index | parsed boolean query, sort column, offset, and page length | chiama | flower/views/tasks.py:43 | page = search_tasks( |
| 3 | Task record | Task search index | indexed task metadata matched against query AST | legge | flower/utils/tasks.py:30 | return events.state.search_engine.search( |
| 4 | Task record | Tasks history | formatted page of matching Task objects serialized to DataTables JSON | legge | flower/views/tasks.py:63 | task = task_map.get(task_id) |

### Task detail view and revocation from UI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Task details, Task record, Task execution and query API, Celery worker cluster |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task details | Revoke (#task-revoke) and Terminate (#task-terminate) buttons on /task/<uuid> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Celery worker cluster | Target task revoked or terminated on workers |
| shown value | Task details | Success toast displayed and page scheduled for reload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Task details | GET /task/<uuid> view and Revoke or Terminate button click | attiva | flower/templates/task.html:18 | <button class="btn btn-danger" id="task-terminate">Terminate</button> |
| 2 | Task record | Task details | task arguments, state, result, traceback, and timestamps | legge | flower/views/tasks.py:16 | task = get_task_by_id(self.application.events, task_id) |
| 3 | Task details | Task execution and query API | AJAX POST /api/task/revoke/<uuid> with X-XSRFToken and terminate flag | chiama | flower/static/js/flower.js:462 | url: url_prefix() + '/api/task/revoke/' + taskid |
| 4 | Task execution and query API | Celery worker cluster | capp.control.revoke broadcast with terminate and signal parameters | chiama | flower/api/control.py:450 | 'task.revoke', taskid, self.capp.control.revoke, |

### Broker queue depth inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, API client, Broker queues, Broker inspection service, Worker state, RabbitMQ, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Broker queues | GET /broker |
| rotta | Broker inspection service | GET /api/queues/length |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Broker queues | Broker URL and per-queue metrics table rendered |
| shown value | Broker inspection service | JSON active_queues array returned to API client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Broker queues | GET /broker page navigation | attiva | flower/views/broker.py:12 | async def get(self): |
| 2 | API client | Broker inspection service | GET /api/queues/length API call | attiva | flower/api/tasks.py:424 | async def get(self): |
| 3 | Worker state | Broker queues | active queue names from inspected workers or Celery config | legge | flower/views/__init__.py:208 | for info in self.application.workers.values(): |
| 4 | Broker queues | Broker inspection service | broker.queues(active_queue_names) lookup | chiama | flower/views/broker.py:15 | queues = await broker.queues(self.get_active_queue_names()) |
| 5 | RabbitMQ | Broker inspection service | queue message, ready, unacked, and consumer stats from Management HTTP API | legge | flower/utils/broker.py:71 | response = await http_client.fetch( |
| 6 | Redis | Broker inspection service | summed queue lengths across priority steps via async pipeline LLEN | legge | flower/utils/broker.py:146 | pipeline.llen(queue) |

### Remote worker pool and queue administration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Worker details, Worker control API, Task execution and query API, Celery worker cluster |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Worker details | Pool, Queues, and Limits controls on /worker/<name> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Celery worker cluster | Worker concurrency, autoscaling, queue subscriptions, or task limits updated |
| shown value | Worker details | Toast confirmation or error returned to operator |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Worker details | pool grow/shrink/autoscale, queue add/cancel consumer, or task rate/timeout form actions | attiva | flower/templates/worker.html:118 | <button id="worker-pool-grow" |
| 2 | Worker details | Worker control API | AJAX POST to /api/worker/pool/* and /api/worker/queue/* | chiama | flower/static/js/flower.js:285 | url: url_prefix() + '/api/worker/pool/grow/' + workername |
| 3 | Worker details | Task execution and query API | AJAX POST to /api/task/timeout/<name> and /api/task/rate-limit/<name> | chiama | flower/static/js/flower.js:419 | url: url_prefix() + '/api/task/timeout/' + taskname |
| 4 | Worker control API | Celery worker cluster | pool_grow, pool_shrink, autoscale, add_consumer, and cancel_consumer control commands | chiama | flower/api/control.py:166 | 'worker.pool_grow', workername, self.capp.control.pool_grow, |
| 5 | Task execution and query API | Celery worker cluster | time_limit and rate_limit remote-control commands | chiama | flower/api/control.py:571 | 'task.rate_limit', taskname, self.capp.control.rate_limit, |

### Remote task execution and result retrieval via REST API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Task execution and query API, RabbitMQ, Redis, Celery worker cluster |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Task execution and query API | POST /api/task/apply/(.+), /async-apply/(.+), /send-task/(.+), GET /api/task/result/(.+) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Celery worker cluster | Task enqueued and executed by workers |
| shown value | Task execution and query API | JSON task-id, state, and optional result/traceback returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Task execution and query API | POST /api/task/apply, /async-apply, /send-task or GET /api/task/result/<id> | attiva | flower/api/tasks.py:87 | async def post(self, taskname): |
| 2 | Task execution and query API | RabbitMQ | published task message via task.apply_async or capp.send_task on AMQP broker | scrive | flower/api/tasks.py:156 | 'task.publish', taskname, task.apply_async, |
| 3 | Task execution and query API | Redis | published task message on Redis broker or abort state on result backend | scrive | flower/api/tasks.py:306 | 'task.publish', taskname, self.capp.send_task, |
| 4 | RabbitMQ | Celery worker cluster | queued task message dispatched to worker | trasferisce | flower/api/tasks.py:244 | 'task.publish', taskname, task.apply_async, |
| 5 | Redis | Task execution and query API | task AsyncResult state, return value, or failure traceback | legge | flower/api/tasks.py:358 | 'task.result', taskid, self.read_result, result, timeout, |

### Task query and abort via REST API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Task execution and query API, Task search index, Task record, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Task execution and query API | GET /api/tasks, GET /api/task/types, GET /api/task/info/(.*), POST /api/task/abort/(.+) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Task execution and query API | Filtered JSON task metadata or abort confirmation returned |
| state change | Redis | Abortable task marked aborted in result backend |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Task execution and query API | GET /api/tasks, /api/task/types, /api/task/info/<id>, or POST /api/task/abort/<id> | attiva | flower/api/tasks.py:463 | def get(self): |
| 2 | Task execution and query API | Task search index | task list filter, sort, limit, offset, and search query | chiama | flower/api/tasks.py:580 | task_iterator = tasks.iter_tasks( |
| 3 | Task record | Task execution and query API | matching task records, single task info, or seen task types | legge | flower/api/tasks.py:701 | task = tasks.get_task_by_id(self.application.events, taskid) |
| 4 | Task execution and query API | Redis | AbortableAsyncResult.abort signal persisted to Celery result backend | scrive | flower/api/tasks.py:416 | 'task.abort', taskid, result.abort, |

### Worker shutdown and pool restart

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Cluster operator, API client, Worker details, Worker control API, Celery worker cluster |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Worker details | Actions dropdown (#worker-shutdown, #worker-pool-restart) on /worker/<name> |
| rotta | Worker control API | POST /api/worker/shutdown/(.+) and POST /api/worker/pool/restart/(.+) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Celery worker cluster | Worker process shut down or worker pool restarted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Worker details | Shut Down, Restart Pool, Refresh, or Refresh All menu selection | attiva | flower/templates/worker.html:29 | <button id="worker-shutdown" |
| 2 | API client | Worker control API | POST /api/worker/shutdown/<name>, /pool/restart/<name>, or GET /api/workers | attiva | flower/api/control.py:27 | async def post(self, workername): |
| 3 | Worker details | Worker control API | AJAX POST /api/worker/shutdown/<name> or /pool/restart/<name> | chiama | flower/static/js/flower.js:262 | url: url_prefix() + '/api/worker/shutdown/' + workername |
| 4 | Worker control API | Celery worker cluster | broadcast shutdown or pool_restart command (blocked when read_only is enabled) | chiama | flower/api/control.py:110 | 'worker.pool_restart', workername, self.capp.control.broadcast, |

### UI theme preference persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Cluster operator, Shell, logout, and error screens, Browser local storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shell, logout, and error screens | Theme selector dropdown (#theme-toggle) in navbar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser local storage | flower-theme localStorage entry updated or cleared |
| shown value | Shell, logout, and error screens | Bootstrap data-bs-theme attribute switched between light and dark |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Shell, logout, and error screens | selection of System, Light, or Dark theme in navbar dropdown | attiva | flower/templates/navbar.html:57 | data-bs-theme-value="system" |
| 2 | Shell, logout, and error screens | Browser local storage | stored or removed flower-theme preference key | scrive | flower/static/js/theme.js:26 | window.localStorage.setItem(storageKey, theme); |
| 3 | Browser local storage | Shell, logout, and error screens | persisted flower-theme value applied to document data-bs-theme on load | legge | flower/static/js/theme.js:13 | theme = window.localStorage.getItem(storageKey); |

### Real-time Celery event ingestion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, dati |
| nodes | Celery worker cluster, RabbitMQ, Redis, Celery event receiver, Worker state, Task record, Task search index, Prometheus metrics collector, Prometheus metric series |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Celery event receiver | Celery worker-* and task-* event messages received via EventReceiver |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Worker state | Worker status and counters updated in EventsState |
| state change | Task record | Task stored and indexed in TaskSearchEngine |
| state change | Prometheus metric series | Prometheus counters, gauges, and histograms incremented |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Celery worker cluster | RabbitMQ | worker-* and task-* Celery events published over AMQP | scrive | flower/events.py:218 | recv = EventReceiver(conn, |
| 2 | Celery worker cluster | Redis | worker-* and task-* Celery events published over Redis | scrive | examples/tasks.py:12 | app.conf.worker_send_task_events = True |
| 3 | RabbitMQ | Celery event receiver | streamed Celery events captured by EventReceiver | legge | flower/events.py:223 | recv.capture(limit=None, timeout=None, wakeup=True) |
| 4 | Redis | Celery event receiver | streamed Celery events captured by EventReceiver | legge | flower/events.py:217 | with self.capp.connection() as conn: |
| 5 | Celery event receiver | Worker state | worker heartbeat, online/offline status, and per-worker event counters | scrive | flower/events.py:142 | self.counter[worker][event_type] += 1 |
| 6 | Celery event receiver | Task record | upserted task event state in bounded LRU task dictionary | scrive | flower/events.py:141 | super().event(event) |
| 7 | Celery event receiver | Task search index | task upsert and LRU eviction removal in TaskSearchEngine | chiama | flower/events.py:146 | self._index_task(task, evicted) |
| 8 | Celery event receiver | Prometheus metrics collector | observe_task and observe_worker metric updates | chiama | flower/events.py:147 | self.metrics.observe_task(worker, event, task) |
| 9 | Prometheus metrics collector | Prometheus metric series | updated event counters, task runtime histograms, prefetch gauges, and worker online gauges | scrive | flower/events.py:64 | self.events.labels(worker, event_type, name).inc() |

### Prometheus metrics scraping and Grafana visualization

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Prometheus, Metrics and healthcheck endpoints, Prometheus metrics collector, Prometheus metric series, Grafana |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Metrics and healthcheck endpoints | GET /metrics scraped by Prometheus |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Prometheus | Flower Celery metrics ingested and alert rules evaluated |
| shown value | Grafana | Celery monitoring dashboard panels populated from Prometheus |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Metrics and healthcheck endpoints | HTTP GET /metrics scrape every 15 seconds | chiama | prometheus.yml:8 | - targets: ['flower:5555'] |
| 2 | Metrics and healthcheck endpoints | Prometheus metrics collector | purge stale offline worker labels before export | chiama | flower/views/monitor.py:8 | self.application.purge_offline_worker_metrics() |
| 3 | Prometheus metric series | Metrics and healthcheck endpoints | Prometheus text exposition snapshot from prometheus_client.generate_latest() | legge | flower/views/monitor.py:9 | self.write(prometheus_client.generate_latest()) |
| 4 | Prometheus | Grafana | PromQL time-series query results for Celery monitoring dashboard | legge | grafana/provisioning/datasources/prometheus.yml:8 | url: http://prometheus:9090 |

### Reverse proxy traffic forwarding

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Cluster operator, Nginx, Web application, Static assets handler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web application | Proxied HTTP requests matching url_prefix |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Web application | Prefixed HTML views, API JSON, and static files served behind Nginx |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Nginx | HTTP request under /flower/ path prefix | attiva | examples/nginx.conf:5 | location /flower/ { |
| 2 | Nginx | Web application | proxied request forwarded to localhost:5555 with url_prefix routing and optional xheaders | chiama | examples/nginx.conf:6 | proxy_pass http://localhost:5555; |
| 3 | Web application | Static assets handler | rewritten /<url_prefix>/static/* asset requests | chiama | flower/app.py:44 | handlers = [rewrite_handler(h, options.url_prefix) for h in handlers] |

### Flower server startup and configuration loading

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Cluster operator, CLI entrypoint and configuration, Configuration file, Web application, Celery event receiver, Worker inspector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI entrypoint and configuration | celery flower or python -m flower startup command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web application | Tornado HTTP/HTTPS server listening on port 5555 or Unix socket |
| state change | Celery event receiver | Background event thread and periodic callbacks active |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | CLI entrypoint and configuration | celery flower CLI invocation with flags and FLOWER_* environment variables | attiva | flower/command.py:39 | apply_env_options() |
| 2 | Configuration file | CLI entrypoint and configuration | parsed flowerconfig.py options and optional TLS certfile/keyfile/ca_certs | legge | flower/command.py:87 | parse_config_file(os.path.abspath(options.conf), final=False) |
| 3 | CLI entrypoint and configuration | Web application | Tornado Flower app instantiation and HTTPServer binding on port 5555 or Unix socket | chiama | flower/command.py:51 | port = flower_app.start_http_server() |
| 4 | Web application | Celery event receiver | start daemon event receiver thread and periodic timers | chiama | flower/app.py:92 | self.events.start() |
| 5 | Web application | Worker inspector | initial background cluster worker inspection before entering IOLoop | chiama | flower/app.py:95 | self.update_workers() |

### Periodic enabling of Celery worker events

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Periodic events enabler, Celery worker cluster |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Periodic events enabler | Tornado PeriodicCallback every 5000 ms (Events.events_enable_interval) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Celery worker cluster | Newly joined workers begin emitting Celery task and worker events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Periodic events enabler | Celery worker cluster | capp.control.enable_events broadcast every 5 seconds | chiama | flower/events.py:276 | None, self.capp.control.enable_events) |

### Persistent state save and restore

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico, dati |
| nodes | Periodic state saver, Celery event receiver, In-memory cluster state, Persistent state store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Celery event receiver | Events.__init__ loading state when --persistent is true |
| orario | Periodic state saver | PeriodicCallback every state_save_interval ms and shutdown hook in Events.stop() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | In-memory cluster state | Historical tasks and counters restored after restart |
| state change | Persistent state store | Local DBM/shelve state files atomically persisted on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Persistent state store | Celery event receiver | restored pickled EventsState and worker counters loaded at startup (corrupt DB moved aside) | legge | flower/events.py:237 | with shelve.open(self.db) as state: |
| 2 | Celery event receiver | In-memory cluster state | restored EventsState with current max_tasks_in_memory limit | scrive | flower/events.py:173 | self.state = self.load_state() |
| 3 | In-memory cluster state | Periodic state saver | current EventsState and event counter snapshot | legge | flower/events.py:258 | state['events'] = self.state |
| 4 | Periodic state saver | Persistent state store | atomic shelve write to <db>.tmp followed by os.replace onto <db> | scrive | flower/events.py:262 | os.replace(name, self.db + name[len(tmp):]) |

### Healthcheck probing

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | API client, Metrics and healthcheck endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Metrics and healthcheck endpoints | GET /healthcheck |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Metrics and healthcheck endpoints | Plain-text OK response returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Metrics and healthcheck endpoints | unauthenticated HTTP GET /healthcheck liveness probe | attiva | flower/views/monitor.py:14 | async def get(self): |

### Continuous integration test and lint pipeline

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI and test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and test suite | push and pull_request events on .github/workflows/build.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CI and test suite | Unit test suite and Pylint checks pass across Python 3.10-3.15 and Celery 5.2-5.6 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | git push or pull request triggering build.yml matrix | attiva | .github/workflows/build.yml:3 | on: [push, pull_request] |
| 2 | Github Actions | CI and test suite | installs celery/tornado/dev requirements, runs python -m tests.unit and pylint | chiama | .github/workflows/build.yml:60 | python -m tests.unit |

### Multi-architecture Docker image build and release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Docker and observability stack, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Docker and observability stack | push, tag, PR, schedule, and workflow_dispatch on .github/workflows/docker.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | Updated mher/flower multi-arch images published to Docker Hub |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to master, version tag, manual dispatch, or scheduled rebuild triggering docker.yml | attiva | .github/workflows/docker.yml:4 | push: |
| 2 | Github Actions | Docker and observability stack | multi-arch (linux/amd64, linux/arm64) Buildx build from Dockerfile | chiama | .github/workflows/docker.yml:54 | platforms: linux/amd64,linux/arm64 |
| 3 | Docker and observability stack | Docker Hub | pushed mher/flower tagged container images | scrive | .github/workflows/docker.yml:38 | images: mher/flower |

### Bootstrap SCSS theme build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Frontend asset builder, Static assets handler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Frontend asset builder | bash scss/build.sh [BOOTSTRAP_VERSION] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Static assets handler | Compiled Bootstrap CSS/JS assets and sourcemaps updated in flower/static/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Frontend asset builder | invocation of scss/build.sh with optional Bootstrap version argument | attiva | scss/build.sh:3 | BOOTSTRAP_VERSION="${1:-5.3.8}" |
| 2 | Frontend asset builder | Static assets handler | compiled bootstrap.min.css, bootstrap.bundle.min.js, and sourcemaps copied into flower/static/ | scrive | scss/build.sh:31 | cp "$BOOTSTRAP_DIR/dist/css/bootstrap.min.css" ./flower/static/css/ |

### Sphinx documentation build on Read the Docs

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI and test suite, Read The Docs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Read The Docs | Git push triggering Read the Docs Sphinx build via .readthedocs.yaml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Read The Docs | Updated Flower HTML documentation published to flower.readthedocs.io |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Read The Docs | repository update triggering automated Read the Docs build | attiva | .readthedocs.yaml:12 | configuration: docs/conf.py |
| 2 | CI and test suite | Read The Docs | Python 3.11 environment and requirements/docs.txt Sphinx dependencies | legge | .readthedocs.yaml:16 | - requirements: requirements/docs.txt |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | setup.py |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| flower | . | setuptools | setup.py |  | python, javascript, html, css, scss, shell, yaml, json, restructuredtext, dockerfile, makefile, xml, nginx, ini | `[{"tool": "python", "version": ">=3.10", "declared_in": "setup.py"}, {"tool": "python", "version": "3.10", "declared_in": ".github/workflows/build.yml"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/build.yml"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/build.yml"}, {"tool": "python", "version": "3.13", "declared_in": ".github/workflows/build.yml"}, {"tool": "python", "version": "3.14", "declared_in": ".github/workflows/build.yml"}, {"tool": "python", "version": "3.15", "declared_in": ".github/workflows/build.yml"}, {"tool": "python", "version": "3.11", "declared_in": ".readthedocs.yaml"}]` | python, setuptools, pip, celery, kombu, tornado, click, prometheus-client, humanize, pytz, redis, bootstrap, jquery, datatables, moment, scss, sass, sphinx, tox, pylint, unittest, docker, docker-compose, prometheus, grafana, nginx | `{"command": "celery flower", "declared_in": "Dockerfile:36", "port": 5555}` | `{"command": "python -m tests.unit", "declared_in": ".github/workflows/build.yml:60", "runner": "unittest", "source": "ci"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| coda | requirements/default.txt:1, flower/events.py:11, flower/inspector.py:80 | celery | flower/events.py::Events, flower/inspector.py::Inspector, flower/api/control.py::ControlHandler, flower/api/tasks.py::BaseTaskHandler |
| coda | flower/utils/broker.py:47, flower/options.py:40 | rabbitmq | flower/utils/broker.py::RabbitMQ, flower/views/broker.py::BrokerView, flower/api/tasks.py::GetQueueLengths |
| database | requirements/dev.txt:3, flower/utils/broker.py:10, docker-compose.yml:3, examples/tasks.py:9 | redis | flower/utils/broker.py::RedisBase, flower/utils/broker.py::Redis, flower/utils/broker.py::RedisSentinel, flower/utils/broker.py::RedisSocket, flower/utils/broker.py::RedisSsl, examples/tasks.py::app |
| autenticazione | flower/views/auth.py:53, flower/views/auth.py:83 | google.oauth | flower/views/auth.py::GoogleAuth2LoginHandler |
| autenticazione | flower/views/auth.py:110, flower/views/auth.py:161 | github.oauth | flower/views/auth.py::GithubLoginHandler |
| autenticazione | flower/views/auth.py:198, flower/views/auth.py:254 | gitlab.oauth | flower/views/auth.py::GitLabLoginHandler |
| autenticazione | flower/views/auth.py:289, flower/views/auth.py:307 | okta.oauth | flower/views/auth.py::OktaLoginHandler |
| servizio o API | prometheus.yml:6, docker-compose.yml:7, requirements/default.txt:3 | prometheus | flower/views/monitor.py::Metrics, flower/events.py::PrometheusMetrics |
| servizio o API | docker-compose.yml:13, grafana/provisioning/datasources/prometheus.yml:4, grafana/provisioning/dashboards/flower.yml:4 | grafana | grafana/provisioning/datasources/prometheus.yml, grafana/provisioning/dashboards/flower.yml |
| servizio o API | examples/nginx.conf:1 | nginx | examples/nginx.conf |
| servizio o API | .github/workflows/build.yml:1, .github/workflows/docker.yml:1 | github.actions | .github/workflows/build.yml, .github/workflows/docker.yml |
| altro | .github/workflows/docker.yml:38 | docker-hub | .github/workflows/docker.yml |
| schermata | .readthedocs.yaml:12, flower/templates/navbar.html:83 | readthedocs | .readthedocs.yaml, docs/conf.py |

## 9. Entry points

### route

| module | method | path | handler | at | auth | literal |
| --- | --- | --- | --- | --- | --- | --- |
| flower | GET | / | flower/views/workers.py::WorkersView.get | flower/urls.py:25 | optional |  |
| flower | GET | /workers | flower/views/workers.py::WorkersView.get | flower/urls.py:26 | optional |  |
| flower | GET | /worker/(.+) | flower/views/workers.py::WorkerView.get | flower/urls.py:27 | optional |  |
| flower | GET | /task/(.+) | flower/views/tasks.py::TaskView.get | flower/urls.py:28 | optional |  |
| flower | GET | /tasks | flower/views/tasks.py::TasksView.get | flower/urls.py:29 | optional |  |
| flower | GET | /tasks/datatable | flower/views/tasks.py::TasksDataTable.get | flower/urls.py:30 | optional |  |
| flower | POST | /tasks/datatable | flower/views/tasks.py::TasksDataTable.post | flower/urls.py:30 | optional |  |
| flower | GET | /broker | flower/views/broker.py::BrokerView.get | flower/urls.py:31 | optional |  |
| flower | GET | /api/workers | flower/api/workers.py::ListWorkers.get | flower/urls.py:33 | required_unless_unauthenticated_api |  |
| flower | POST | /api/worker/shutdown/(.+) | flower/api/control.py::WorkerShutDown.post | flower/urls.py:34 | required_unless_unauthenticated_api |  |
| flower | POST | /api/worker/pool/restart/(.+) | flower/api/control.py::WorkerPoolRestart.post | flower/urls.py:35 | required_unless_unauthenticated_api |  |
| flower | POST | /api/worker/pool/grow/(.+) | flower/api/control.py::WorkerPoolGrow.post | flower/urls.py:36 | required_unless_unauthenticated_api |  |
| flower | POST | /api/worker/pool/shrink/(.+) | flower/api/control.py::WorkerPoolShrink.post | flower/urls.py:37 | required_unless_unauthenticated_api |  |
| flower | POST | /api/worker/pool/autoscale/(.+) | flower/api/control.py::WorkerPoolAutoscale.post | flower/urls.py:38 | required_unless_unauthenticated_api |  |
| flower | POST | /api/worker/queue/add-consumer/(.+) | flower/api/control.py::WorkerQueueAddConsumer.post | flower/urls.py:39 | required_unless_unauthenticated_api |  |
| flower | POST | /api/worker/queue/cancel-consumer/(.+) | flower/api/control.py::WorkerQueueCancelConsumer.post | flower/urls.py:40 | required_unless_unauthenticated_api |  |
| flower | GET | /api/tasks | flower/api/tasks.py::ListTasks.get | flower/urls.py:43 | required_unless_unauthenticated_api |  |
| flower | GET | /api/task/types | flower/api/tasks.py::ListTaskTypes.get | flower/urls.py:44 | required_unless_unauthenticated_api |  |
| flower | GET | /api/queues/length | flower/api/tasks.py::GetQueueLengths.get | flower/urls.py:45 | required_unless_unauthenticated_api |  |
| flower | GET | /api/task/info/(.*) | flower/api/tasks.py::TaskInfo.get | flower/urls.py:46 | required_unless_unauthenticated_api |  |
| flower | POST | /api/task/apply/(.+) | flower/api/tasks.py::TaskApply.post | flower/urls.py:47 | required_unless_unauthenticated_api |  |
| flower | POST | /api/task/async-apply/(.+) | flower/api/tasks.py::TaskAsyncApply.post | flower/urls.py:48 | required_unless_unauthenticated_api |  |
| flower | POST | /api/task/send-task/(.+) | flower/api/tasks.py::TaskSend.post | flower/urls.py:49 | required_unless_unauthenticated_api |  |
| flower | GET | /api/task/result/(.+) | flower/api/tasks.py::TaskResult.get | flower/urls.py:50 | required_unless_unauthenticated_api |  |
| flower | POST | /api/task/abort/(.+) | flower/api/tasks.py::TaskAbort.post | flower/urls.py:51 | required_unless_unauthenticated_api |  |
| flower | POST | /api/task/timeout/(.+) | flower/api/control.py::TaskTimout.post | flower/urls.py:52 | required_unless_unauthenticated_api |  |
| flower | POST | /api/task/rate-limit/(.+) | flower/api/control.py::TaskRateLimit.post | flower/urls.py:53 | required_unless_unauthenticated_api |  |
| flower | POST | /api/task/revoke/(.+) | flower/api/control.py::TaskRevoke.post | flower/urls.py:54 | required_unless_unauthenticated_api |  |
| flower | GET | /metrics | flower/views/monitor.py::Metrics.get | flower/urls.py:56 | none |  |
| flower | GET | /healthcheck | flower/views/monitor.py::Healthcheck.get | flower/urls.py:57 | none |  |
| flower | GET | /static/(.*) | flower/urls.py::StaticFileHandler | flower/urls.py:59 | none |  |
| flower | GET | /login/? | flower/views/auth.py::LoginHandler | flower/urls.py:62 | none |  |
| flower | GET | /logout | flower/views/auth.py::LogoutHandler.get | flower/urls.py:63 | none |  |
| flower | GET | .* | flower/views/error.py::NotFoundErrorHandler.get | flower/urls.py:66 | none | .* |
| flower | POST | .* | flower/views/error.py::NotFoundErrorHandler.post | flower/urls.py:66 | none | .* |

### page

| module | template | title | rendered_by | at | route |
| --- | --- | --- | --- | --- | --- |
| flower | flower/templates/workers.html | Workers · Flower | flower/views/workers.py::WorkersView.get | flower/templates/workers.html:3 | /workers |
| flower | flower/templates/worker.html | Worker details | flower/views/workers.py::WorkerView.get | flower/templates/worker.html:3 | /worker/(.+) |
| flower | flower/templates/tasks.html | Tasks · Flower | flower/views/tasks.py::TasksView.get | flower/templates/tasks.html:3 | /tasks |
| flower | flower/templates/task.html | Task details | flower/views/tasks.py::TaskView.get | flower/templates/task.html:3 | /task/(.+) |
| flower | flower/templates/broker.html | Broker · Flower | flower/views/broker.py::BrokerView.get | flower/templates/broker.html:3 | /broker |
| flower | flower/templates/logout.html | Logged out · Flower | flower/views/auth.py::LogoutHandler.get | flower/templates/logout.html:3 | /logout |
| flower | flower/templates/404.html | Error, page not found | flower/views/__init__.py::BaseHandler.write_error | flower/templates/404.html:1 | .* |
| flower | flower/templates/error.html | Error | flower/views/__init__.py::BaseHandler.write_error | flower/templates/error.html:1 | .* |

### main

| module | symbol | at |
| --- | --- | --- |
| flower | flower/__main__.py::main | flower/__main__.py:9 |
| flower | flower/command.py::flower | flower/command.py:36 |
| flower | examples/tasks.py::app | examples/tasks.py:36 |
| flower | tests/load.py::main | tests/load.py:13 |

### scheduled

| module | symbol | at | interval_ms | interval_option |
| --- | --- | --- | --- | --- |
| flower | flower/events.py::Events.on_enable_events | flower/events.py:186 | 5000 |  |
| flower | flower/events.py::Events.save_state | flower/events.py:180 |  | state_save_interval |

### event

| module | source | symbol | at |
| --- | --- | --- | --- |
| flower | celery | flower/events.py::Events.on_event | flower/events.py:219 |

### test

| module | symbol | at |
| --- | --- | --- |
| flower | tests/unit/__main__.py::all | tests/unit/__main__.py:7 |
| flower |  | tests/unit/test_app.py |
| flower |  | tests/unit/test_command.py |
| flower |  | tests/unit/test_events.py |
| flower |  | tests/unit/test_inspector.py |
| flower |  | tests/unit/api/test_auth.py |
| flower |  | tests/unit/api/test_control.py |
| flower |  | tests/unit/api/test_tasks.py |
| flower |  | tests/unit/api/test_workers.py |
| flower |  | tests/unit/utils/test_blocking.py |
| flower |  | tests/unit/utils/test_broker.py |
| flower |  | tests/unit/utils/test_search.py |
| flower |  | tests/unit/utils/test_template.py |
| flower |  | tests/unit/utils/test_utils.py |
| flower |  | tests/unit/views/test_auth.py |
| flower |  | tests/unit/views/test_broker.py |
| flower |  | tests/unit/views/test_cookies.py |
| flower |  | tests/unit/views/test_error.py |
| flower |  | tests/unit/views/test_headers.py |
| flower |  | tests/unit/views/test_monitor.py |
| flower |  | tests/unit/views/test_tasks.py |
| flower |  | tests/unit/views/test_url_handlers.py |
| flower |  | tests/unit/views/test_workers.py |
| flower |  | tests/unit/views/test_xsrf.py |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| flower | GET | / | flower/templates/navbar.html:3 | flower/views/workers.py::WorkersView.get |
| flower | GET | / | flower/templates/logout.html:14 | flower/views/workers.py::WorkersView.get |
| flower | GET | /workers | flower/templates/navbar.html:16 | flower/views/workers.py::WorkersView.get |
| flower | GET | /workers | flower/static/js/flower.js:786 | flower/views/workers.py::WorkersView.get |
| flower | GET | /tasks | flower/templates/navbar.html:21 | flower/views/tasks.py::TasksView.get |
| flower | GET | /tasks | flower/templates/task.html:32 | flower/views/tasks.py::TasksView.get |
| flower | GET | /tasks | flower/static/js/flower.js:110 | flower/views/tasks.py::TasksView.get |
| flower | GET | /broker | flower/templates/navbar.html:26 | flower/views/broker.py::BrokerView.get |
| flower | GET | /logout | flower/templates/navbar.html:105 | flower/views/auth.py::LogoutHandler.get |
| flower | GET | /worker/(.+) | flower/static/js/flower.js:142 | flower/views/workers.py::WorkerView.get |
| flower | GET | /worker/(.+) | flower/templates/task.html:90 | flower/views/workers.py::WorkerView.get |
| flower | GET | /task/(.+) | flower/static/js/flower.js:591 | flower/views/tasks.py::TaskView.get |
| flower | GET | /task/(.+) | flower/templates/worker.html:252 | flower/views/tasks.py::TaskView.get |
| flower | GET | /task/(.+) | flower/templates/task.html:104 | flower/views/tasks.py::TaskView.get |
| flower | POST | /tasks/datatable | flower/static/js/flower.js:954 | flower/views/tasks.py::TasksDataTable.post |
| flower | GET | /api/workers | flower/static/js/flower.js:194 | flower/api/workers.py::ListWorkers.get |
| flower | GET | /api/workers | flower/static/js/flower.js:216 | flower/api/workers.py::ListWorkers.get |
| flower | POST | /api/worker/pool/restart/(.+) | flower/static/js/flower.js:239 | flower/api/control.py::WorkerPoolRestart.post |
| flower | POST | /api/worker/shutdown/(.+) | flower/static/js/flower.js:262 | flower/api/control.py::WorkerShutDown.post |
| flower | POST | /api/worker/pool/grow/(.+) | flower/static/js/flower.js:285 | flower/api/control.py::WorkerPoolGrow.post |
| flower | POST | /api/worker/pool/shrink/(.+) | flower/static/js/flower.js:309 | flower/api/control.py::WorkerPoolShrink.post |
| flower | POST | /api/worker/pool/autoscale/(.+) | flower/static/js/flower.js:334 | flower/api/control.py::WorkerPoolAutoscale.post |
| flower | POST | /api/worker/queue/add-consumer/(.+) | flower/static/js/flower.js:359 | flower/api/control.py::WorkerQueueAddConsumer.post |
| flower | POST | /api/worker/queue/cancel-consumer/(.+) | flower/static/js/flower.js:387 | flower/api/control.py::WorkerQueueCancelConsumer.post |
| flower | POST | /api/task/timeout/(.+) | flower/static/js/flower.js:419 | flower/api/control.py::TaskTimout.post |
| flower | POST | /api/task/rate-limit/(.+) | flower/static/js/flower.js:438 | flower/api/control.py::TaskRateLimit.post |
| flower | POST | /api/task/revoke/(.+) | flower/static/js/flower.js:462 | flower/api/control.py::TaskRevoke.post |
| flower | POST | /api/task/revoke/(.+) | flower/static/js/flower.js:486 | flower/api/control.py::TaskRevoke.post |
| flower | GET | /metrics | prometheus.yml:8 | flower/views/monitor.py::Metrics.get |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| celery | EventReceiver captures real-time Celery worker and task events from the configured broker | flower/events.py:218 |
| celery | Periodic broadcast of capp.control.enable_events every 5 seconds | flower/events.py:276 |
| celery | Remote-control inspection (stats, active_queues, registered, scheduled, active, reserved, revoked, conf) | flower/inspector.py:80 |
| celery | Broadcast shutdown, pool_restart, pool_grow, pool_shrink, autoscale, add_consumer, cancel_consumer, revoke, time_limit, rate_limit | flower/api/control.py:65 |
| celery | Publish tasks with apply_async/send_task and read/abort AsyncResult via Celery backend | flower/api/tasks.py:156 |
| rabbitmq | AsyncHTTPClient GET to RabbitMQ Management API /api/{vhost}/queues/{vhost} | flower/utils/broker.py:71 |
| redis | Async redis-py pipeline LLEN across Celery priority queues (standalone, SSL, Unix socket, Sentinel) | flower/utils/broker.py:146 |
| google.oauth | OAuth2 authorization/token exchange and GET https://www.googleapis.com/userinfo/v2/me | flower/views/auth.py:82 |
| github.oauth | OAuth2 token exchange and GET /user/emails on GitHub or GitHub Enterprise | flower/views/auth.py:128 |
| gitlab.oauth | OAuth2 token exchange and GET /api/v4/user and /api/v4/groups on GitLab | flower/views/auth.py:214 |
| okta.oauth | OAuth2 token exchange and GET /v1/userinfo on Okta base URL | flower/views/auth.py:318 |
| prometheus | Grafana Prometheus datasource pointing to http://prometheus:9090 | grafana/provisioning/datasources/prometheus.yml:8 |
| docker-hub | Docker Buildx push of multi-arch mher/flower images | .github/workflows/docker.yml:38 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/workers | in-memory Celery State workers dict | flower/events.py:109 | entità | flower/events.py::EventsState.event | flower/views/workers.py::WorkersView.get, flower/api/workers.py::ListWorkers.get, flower/app.py::Flower.purge_offline_worker_metrics |
| memory/worker_counters | in-memory defaultdict(Counter) | flower/events.py:114 | entità | flower/events.py::EventsState.event, flower/events.py::Events.load_state | flower/views/workers.py::WorkersView.get, flower/events.py::Events.save_state, flower/app.py::Flower.purge_offline_worker_metrics |
| memory/inspector_workers | in-memory defaultdict(dict) cache | flower/inspector.py:23 | entità | flower/inspector.py::Inspector._on_update | flower/views/workers.py::WorkerView.get, flower/views/__init__.py::BaseHandler.get_active_queue_names, flower/api/workers.py::ListWorkers.get, flower/api/control.py::ControlHandler.is_worker |
| memory/tasks | in-memory bounded Celery State tasks LRU dict | flower/events.py:109 | entità | flower/events.py::EventsState.event, flower/events.py::EventsState._clear_tasks | flower/utils/tasks.py::get_task_by_id, flower/utils/tasks.py::iter_tasks, flower/utils/tasks.py::search_tasks, flower/views/tasks.py::TasksDataTable.get, flower/api/tasks.py::ListTaskTypes.get |
| memory/task_search_index | in-memory inverted search index | flower/events.py:116, flower/utils/search.py | entità | flower/events.py::EventsState._index_task, flower/events.py::EventsState._clear_tasks | flower/utils/tasks.py::search_tasks |
| prometheus/metrics | prometheus_client default registry metrics | flower/events.py:34 | entità | flower/events.py::PrometheusMetrics.observe_task, flower/events.py::PrometheusMetrics.observe_worker, flower/events.py::PrometheusMetrics.remove_workers | flower/views/monitor.py::Metrics.get |
| shelve/events | Python shelve DBM key | flower/events.py:240, flower/events.py:258 | filesystem | flower/events.py::Events.save_state | flower/events.py::Events.load_state |
| shelve/counter | Python shelve DBM key | flower/events.py:241, flower/events.py:259 | filesystem | flower/events.py::Events.save_state | flower/events.py::Events.load_state |
| cookie/user | Tornado signed HttpOnly cookie | flower/views/__init__.py:148 | autenticazione | flower/views/auth.py::GoogleAuth2LoginHandler._on_auth, flower/views/auth.py::GithubLoginHandler._on_auth, flower/views/auth.py::GitLabLoginHandler._on_auth, flower/views/auth.py::OktaLoginHandler._on_auth, flower/views/auth.py::LogoutHandler.get | flower/views/__init__.py::BaseHandler.get_current_user |
| cookie/oauth_state | Tornado signed HttpOnly CSRF state cookie | flower/views/auth.py:42 | autenticazione | flower/views/auth.py::OAuth2StateMixin.set_oauth_state, flower/views/auth.py::OAuth2StateMixin.verify_oauth_state | flower/views/auth.py::OAuth2StateMixin.verify_oauth_state |
| cookie/_xsrf | Tornado XSRF token cookie | flower/urls.py:19, flower/views/__init__.py:43 | autenticazione | flower/views/__init__.py::BaseHandler.render | flower/views/__init__.py::BaseHandler.check_xsrf_cookie, flower/static/js/flower.js:90 |
| localStorage/flower-theme | browser localStorage key | flower/static/js/theme.js:4 | filesystem | flower/static/js/theme.js:26 | flower/static/js/theme.js:13 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| flower/views/__init__.py:23, docker-compose.yml:50 | FLOWER_UNAUTHENTICATED_API | flower/views/__init__.py:23 |
| flower/options.py:24, flower/command.py:133 | FLOWER_OAUTH2_KEY | flower/command.py:66, flower/command.py:133 |
| flower/options.py:26, flower/command.py:134 | FLOWER_OAUTH2_SECRET | flower/command.py:66, flower/command.py:134 |
| flower/options.py:28, flower/command.py:135 | FLOWER_OAUTH2_REDIRECT_URI | flower/command.py:66, flower/command.py:135 |
| flower/views/auth.py:113 | FLOWER_GITHUB_OAUTH_DOMAIN | flower/views/auth.py:112 |
| flower/views/auth.py:201 | FLOWER_GITLAB_OAUTH_DOMAIN | flower/views/auth.py:200 |
| flower/views/auth.py:248 | FLOWER_GITLAB_AUTH_ALLOWED_GROUPS | flower/views/auth.py:248 |
| flower/views/auth.py:267 | FLOWER_GITLAB_MIN_ACCESS_LEVEL | flower/views/auth.py:267 |
| flower/views/auth.py:295 | FLOWER_OAUTH2_OKTA_BASE_URL | flower/views/auth.py:295 |
| Dockerfile:21 | FLOWER_DATA_DIR | Dockerfile:22, Dockerfile:24, Dockerfile:34 |
| flower/utils/__init__.py:34 | PWD | flower/utils/__init__.py:34 |
| examples/tasks.py:9, docker-compose.yml:34 | CELERY_BROKER_URL | examples/tasks.py:9 |
| examples/tasks.py:10, docker-compose.yml:35 | CELERY_RESULT_BACKEND | examples/tasks.py:10 |
| flower/options.py:7 | flowerconfig.py | flower/command.py:87 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | shell | before | runner | scope | also_in | note | from_docs | configured_in | surface | port | port_in | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | flower |  |  | . | python, -m, pip, install, --upgrade, pip | ci | dichiarato | .github/workflows/build.yml:51 | python -m pip install --upgrade pip | Upgrades pip in the GitHub Actions build job before installing dependencies. | `{"tools": [{"name": "python", "at": ".github/workflows/build.yml:47"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | flower |  |  | . | pip, install, celery==${{ matrix.celery-version }}, tornado==${{ matrix.tornado-version }}, -r, requirements/dev.txt | ci | dichiarato | .github/workflows/build.yml:52 | pip install celery==${{ matrix.celery-version }} | Installs matrix-selected Celery and Tornado versions plus development and test requirements in CI. | `{"files": [{"name": "requirements/dev.txt", "at": "requirements/dev.txt"}], "tools": [{"name": "python", "at": ".github/workflows/build.yml:47"}, {"name": "pip", "at": ".github/workflows/build.yml:52"}]}` | not measured | yes | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "--upgrade", "pip"], "declared_in": ".github/workflows/build.yml:51"}]` |  |  |  |  |  |  |  |  |  |  |  |
| tests | flower |  |  | . | python, -m, tests.unit | ci | dichiarato | .github/workflows/build.yml:60 | python -m tests.unit | Runs Flower's Tornado AsyncHTTPTestCase and unittest suite across the Python and Celery CI matrix. | `{"tools": [{"name": "python", "at": ".github/workflows/build.yml:47"}]}` | not measured |  | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "--upgrade", "pip"], "declared_in": ".github/workflows/build.yml:51"}, {"root": ".", "argv": ["pip", "install", "celery==${{ matrix.celery-version }}", "tornado==${{ matrix.tornado-version }}", "-r", "requirements/dev.txt"], "declared_in": ".github/workflows/build.yml:52"}, {"root": ".", "argv": ["python", "-m", "flower", "--version"], "declared_in": ".github/workflows/build.yml:59"}]` | unittest | unit |  |  |  |  |  |  |  |  |  |
| tests | flower |  |  | . | python, -m, tests.unit | project | dichiarato | tox.ini:25 | python -m tests.unit | Runs Flower's unit test suite locally via Tox or tests/run-unit-tests.sh. | `{"files": [{"name": "requirements/dev.txt", "at": "tox.ini:16"}], "tools": [{"name": "python", "at": "tox.ini:25"}]}` | not measured |  | `[{"root": ".", "argv": ["python", "-m", "flower", "--version"], "declared_in": "tox.ini:24"}]` | unittest | unit | tests/run-unit-tests.sh:4 |  |  |  |  |  |  |  |  |
| prepares | flower |  |  | . | pip, install, --no-cache-dir, celery[redis], /opt/flower | project | dichiarato | Dockerfile:10 | RUN pip install --no-cache-dir "celery[redis]" /opt/flower && \ | Installs Flower and Celery with Redis extras from the checked-out source inside the Docker image. | `{"tools": [{"name": "python", "at": "Dockerfile:1"}, {"name": "pip", "at": "Dockerfile:10"}]}` | not measured |  |  |  |  |  | Dockerfile copies the repository root to /opt/flower before running this step and uninstalls pip afterward. |  |  |  |  |  |  |  |
| prepares | flower |  |  | . | pip, install, flower | project | dichiarato | README.rst:51 | $ pip install flower | Installs the published flower package via pip. | `{"tools": [{"name": "pip", "at": "README.rst:51"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | flower |  | scss/build.sh | . | npm, install | project | dichiarato | scss/build.sh:26 | npm install | Installs Bootstrap's Node build dependencies inside the temporary .build/bootstrap-<version> archive directory. | `{"tools": [{"name": "npm", "at": "scss/build.sh:26"}, {"name": "curl", "at": "scss/build.sh:17"}, {"name": "unzip", "at": "scss/build.sh:19"}]}` | not measured |  |  |  |  |  | Runs inside a subshell after scss/build.sh downloads and extracts the Bootstrap source tarball. |  |  |  |  |  |  |  |
| builds | flower |  | scss/build.sh | . | npx, --no-install, sass, scss/flower.scss, dist/css/bootstrap.min.css, --style=compressed | project | dichiarato | scss/build.sh:27 | npx --no-install sass scss/flower.scss dist/css/bootstrap.min.css --style=compressed | Compiles Flower's custom Bootstrap SCSS theme into minified bootstrap.min.css and its sourcemap. | `{"files": [{"name": "scss/flower.scss", "at": "scss/build.sh:23"}], "tools": [{"name": "node", "at": "scss/build.sh:27"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "scss/build.sh:26"}]` |  |  |  | Executed inside .build/bootstrap-<version>; scss/build.sh copies the output to flower/static/css/. |  |  |  |  |  |  |  |
| builds | flower |  | scss/build.sh | . | npm, run, js | project | dichiarato | scss/build.sh:28 | npm run js | Builds bootstrap.bundle.min.js and its sourcemap from the downloaded Bootstrap source. | `{"tools": [{"name": "npm", "at": "scss/build.sh:28"}]}` | not measured |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "scss/build.sh:26"}]` |  |  |  | Executed inside .build/bootstrap-<version>; scss/build.sh copies the output to flower/static/js/. |  |  |  |  |  |  |  |
| builds | flower |  |  | docs | make, html | project | dichiarato | docs/Makefile:52 | html: | Builds Flower's Sphinx HTML documentation. | `{"files": [{"name": "requirements/docs.txt", "at": ".readthedocs.yaml:16"}], "tools": [{"name": "sphinx-build", "at": "docs/Makefile:6"}]}` | not measured |  |  |  |  |  |  |  | docs/conf.py:34 |  |  |  |  |  |
| starts | flower | Web application |  | . | celery, flower | project | dichiarato | Dockerfile:36 | CMD ["celery", "flower"] | Starts the Flower Tornado web UI and REST API server on port 5555 (container default command). | `{"services": [{"name": "redis", "at": "docker-compose.yml:3"}], "tools": [{"name": "python", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  | Container WORKDIR is $FLOWER_DATA_DIR (/data); accepts Celery broker flags or FLOWER_* environment variables. |  |  | web | 5555 | Dockerfile:19 |  |  |
| starts | flower | Web application |  | . | celery, -A, tasks, flower | project | dichiarato | docker-compose.yml:41 | command: celery -A tasks flower | Starts Flower against the example Celery app in the Docker Compose monitoring stack. | `{"services": [{"name": "redis", "at": "docker-compose.yml:53"}, {"name": "worker", "at": "docker-compose.yml:52"}], "env": [{"name": "CELERY_BROKER_URL", "at": "docker-compose.yml:48"}, {"name": "CELERY_RESULT_BACKEND", "at": "docker-compose.yml:49"}, {"name": "FLOWER_UNAUTHENTICATED_API", "at": "docker-compose.yml:50"}], "files": [{"name": "examples/tasks.py", "at": "docker-compose.yml:43"}]}` | not measured |  |  |  |  |  | In docker-compose.yml, ./examples is mounted at /data and working_dir is /data. |  |  | web | 5555 | docker-compose.yml:46 |  |  |
| starts | flower |  |  | . | celery, -A, tasks, worker, -l, info, -E | project | dichiarato | docker-compose.yml:29 | command: -A tasks worker -l info -E | Starts the example Celery worker with event emission (-E) in the Docker Compose stack. | `{"services": [{"name": "redis", "at": "docker-compose.yml:38"}], "env": [{"name": "CELERY_BROKER_URL", "at": "docker-compose.yml:34"}, {"name": "CELERY_RESULT_BACKEND", "at": "docker-compose.yml:35"}, {"name": "PYTHONPATH", "at": "docker-compose.yml:36"}], "files": [{"name": "examples/tasks.py", "at": "docker-compose.yml:32"}]}` | not measured |  |  |  |  |  | Combines entrypoint: celery (docker-compose.yml:28) and command: -A tasks worker -l info -E (docker-compose.yml:29). |  |  |  |  |  |  |  |
| starts | flower | Web application |  | examples | celery, -A, tasks.app, flower | project | dichiarato | README.rst:66 | $ celery -A tasks.app flower | Starts Flower locally against examples/tasks.py on default port 5555. | `{"services": [{"name": "redis", "at": "examples/tasks.py:9"}], "files": [{"name": "examples/tasks.py", "at": "README.rst:76"}]}` | not measured |  |  |  |  |  |  | yes |  | web | 5555 | README.rst:68 |  |  |
| starts |  | Web application |  | . | docker, compose, up | convention | dichiarato | docker-compose.yml:1 | services: | Starts the complete local monitoring stack: Redis, example Celery worker, Flower web UI/API, Prometheus, and Grafana. | `{"files": [{"name": "docker-compose.yml", "at": "docker-compose.yml:1"}, {"name": "prometheus.yml", "at": "docker-compose.yml:9"}], "tools": [{"name": "docker", "at": "docker-compose.yml:1"}]}` | not measured |  |  |  |  |  |  |  |  | web |  |  | yes | `[{"service": "flower", "port": 5555, "port_in": "docker-compose.yml:46"}, {"service": "redis", "port": 6379, "port_in": "docker-compose.yml:5"}, {"service": "prometheus", "port": 9090, "port_in": "docker-compose.yml:11"}, {"service": "grafana", "port": 3000, "port_in": "docker-compose.yml:25"}]` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | port_in | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | flower | Web application | . | python, -m, debugpy, --listen, 5678, -m, flower, flower, --debug | proposal | proposto | Starts Flower under debugpy on port 5678 with Tornado debug logging and autoreload enabled. | No debugger configuration is declared for Flower; Python's standard debugpy attach runs flower/__main__.py with Tornado's --debug flag enabled. | web | 5555 | flower/options.py:10 | flower/__main__.py:9, flower/command.py:36, flower/options.py:10, flower/options.py:16, flower/command.py:122 | `{"tools": [{"name": "python", "at": "setup.py:57"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FLOWER_UNAUTHENTICATED_API | Allows /api/* requests and wildcard CORS headers without Basic Auth or OAuth2 when set to a truthy value. | no | flower | starts, tests | flower/views/__init__.py:23 | no | unauthenticated REST API access and wildcard CORS | flower/views/__init__.py:23 | `[{"where": "compose", "at": "docker-compose.yml:50", "how": "literal"}]` |
| FLOWER_PORT | TCP port for the Flower Tornado HTTP server (default 5555). | no | flower | starts, debug | flower/command.py:66, flower/options.py:10 | no |  | flower/options.py:10 |  |
| FLOWER_ADDRESS | Bind IP/interface address for the Flower HTTP server. | no | flower | starts, debug | flower/command.py:66, flower/options.py:12 | no |  | flower/options.py:12 |  |
| FLOWER_UNIX_SOCKET | Unix socket path to bind instead of a TCP port. | no | flower | starts | flower/command.py:66, flower/options.py:14 | no | Unix domain socket listener | flower/options.py:14 |  |
| FLOWER_DEBUG | Enables Tornado debug mode, autoreload, and verbose debug logging. | no | flower | starts, debug | flower/command.py:66, flower/options.py:16 | no | Tornado debug mode and detailed 500 error traces | flower/options.py:16 |  |
| FLOWER_INSPECT_TIMEOUT | Timeout in milliseconds for Celery worker inspect calls (default 1000.0). | no | flower | starts | flower/command.py:66, flower/options.py:18 | no |  | flower/options.py:18 |  |
| FLOWER_AUTH | Allowed email pattern (exact, pipe-delimited, or single wildcard) granting OAuth2 access. | no | flower | starts | flower/command.py:66, flower/options.py:20 | no | OAuth2 email authorization | flower/options.py:20 |  |
| FLOWER_BASIC_AUTH | Comma-separated username:password credentials enabling HTTP Basic Auth. | yes | flower | starts | flower/command.py:66, flower/options.py:22 | no | HTTP Basic authentication | flower/options.py:22 |  |
| FLOWER_OAUTH2_KEY | OAuth2 client ID for Google, GitHub, GitLab, or Okta authentication. | no | flower | starts | flower/command.py:66, flower/command.py:133, flower/options.py:24 | no | OAuth2 sign-in | flower/options.py:24 |  |
| FLOWER_OAUTH2_SECRET | OAuth2 client secret for Google, GitHub, GitLab, or Okta authentication. | yes | flower | starts | flower/command.py:66, flower/command.py:134, flower/options.py:26 | no | OAuth2 sign-in | flower/options.py:26 |  |
| FLOWER_OAUTH2_REDIRECT_URI | OAuth2 callback redirect URI registered with the identity provider. | no | flower | starts | flower/command.py:66, flower/command.py:135, flower/options.py:28 | no | OAuth2 sign-in | flower/options.py:28 |  |
| FLOWER_GITHUB_OAUTH_DOMAIN | GitHub OAuth host domain (default github.com; uses /api/v3 for Enterprise). | no | flower | starts | flower/views/auth.py:112 | no | GitHub Enterprise OAuth2 sign-in | flower/views/auth.py:113 |  |
| FLOWER_GITLAB_OAUTH_DOMAIN | GitLab OAuth host domain (default gitlab.com). | no | flower | starts | flower/views/auth.py:200 | no | self-hosted GitLab OAuth2 sign-in | flower/views/auth.py:201 |  |
| FLOWER_GITLAB_AUTH_ALLOWED_GROUPS | Comma-separated GitLab group full paths required for GitLab OAuth2 access. | no | flower | starts | flower/views/auth.py:248 | no | GitLab group-based authorization | flower/views/auth.py:248 |  |
| FLOWER_GITLAB_MIN_ACCESS_LEVEL | Minimum GitLab group access level required when allowed groups are configured (default 20). | no | flower | starts | flower/views/auth.py:267 | no | GitLab group-based authorization | flower/views/auth.py:267 |  |
| FLOWER_OAUTH2_OKTA_BASE_URL | Okta authorization server base URL for OktaLoginHandler (/v1/authorize, /v1/token, /v1/userinfo). | no | flower | starts | flower/views/auth.py:295 | no | Okta OAuth2 sign-in |  |  |
| FLOWER_AUTH_PROVIDER | Dotted class path of the Tornado login handler (Google, GitHub, GitLab, Okta, or custom). | no | flower | starts | flower/command.py:66, flower/options.py:66 | no | OAuth2 sign-in | flower/options.py:66 |  |
| FLOWER_COOKIE_SECRET | HMAC secret key for signing Tornado secure cookies (defaults to a random 64-byte token per process). | yes | flower | starts | flower/command.py:66, flower/options.py:54 | no |  | flower/options.py:54 |  |
| FLOWER_BROKER_API | RabbitMQ Management HTTP API URL (may include username and password) used to inspect AMQP queues. | yes | flower | starts | flower/command.py:66, flower/options.py:40 | no | RabbitMQ HTTP Management API inspection | flower/options.py:40 |  |
| FLOWER_MAX_WORKERS | Maximum number of Celery workers kept in memory in EventsState (default 5000). | no | flower | starts | flower/command.py:66, flower/options.py:30 | no |  | flower/options.py:30 |  |
| FLOWER_MAX_TASKS | Maximum number of Celery tasks kept in memory in EventsState (default 100000). | no | flower | starts | flower/command.py:66, flower/options.py:32 | no |  | flower/options.py:32 |  |
| FLOWER_DB | Path prefix of the local shelve/DBM persistence file (default flower). | no | flower | starts | flower/command.py:66, flower/options.py:34 | no | persistent state storage | flower/options.py:34 |  |
| FLOWER_PERSISTENT | Enables saving and restoring EventsState across restarts using shelve. | no | flower | starts | flower/command.py:66, flower/options.py:36 | no | persistent state storage | flower/options.py:36 |  |
| FLOWER_STATE_SAVE_INTERVAL | Interval in milliseconds between periodic shelve state saves when persistent mode is enabled (0 disables periodic saves). | no | flower | starts | flower/command.py:66, flower/options.py:38 | no | periodic persistent state snapshots | flower/options.py:38 |  |
| FLOWER_CA_CERTS | Path to SSL/TLS CA certificates file passed to Tornado HTTPServer. | no | flower | starts | flower/command.py:66, flower/options.py:42 | no | HTTPS/TLS server | flower/options.py:42 |  |
| FLOWER_CERTFILE | Path to SSL/TLS certificate file (must be paired with FLOWER_KEYFILE). | no | flower | starts | flower/command.py:66, flower/options.py:44 | no | HTTPS/TLS server | flower/options.py:44 |  |
| FLOWER_KEYFILE | Path to SSL/TLS private key file (must be paired with FLOWER_CERTFILE). | no | flower | starts | flower/command.py:66, flower/options.py:46 | no | HTTPS/TLS server | flower/options.py:46 |  |
| FLOWER_XHEADERS | Enables Tornado support for X-Real-Ip and X-Scheme reverse proxy headers. | no | flower | starts | flower/command.py:66, flower/options.py:48 | no | reverse proxy header handling | flower/options.py:48 |  |
| FLOWER_AUTO_REFRESH | Toggles automatic periodic polling of the workers dashboard table (default True). | no | flower | starts | flower/command.py:66, flower/options.py:50 | no |  | flower/options.py:50 |  |
| FLOWER_PURGE_OFFLINE_WORKERS | Time in seconds after which offline workers are hidden from the UI and purged from Prometheus metrics. | no | flower | starts | flower/command.py:66, flower/options.py:52 | no | offline worker pruning | flower/options.py:52 |  |
| FLOWER_CONF | Path to the Python configuration file loaded at startup (default flowerconfig.py). | no | flower | starts | flower/command.py:66, flower/options.py:56 | no |  | flower/options.py:56 |  |
| FLOWER_ENABLE_EVENTS | Controls whether Flower periodically broadcasts enable_events to Celery workers (default True). | no | flower | starts | flower/command.py:66, flower/options.py:58 | no |  | flower/options.py:58 |  |
| FLOWER_FORMAT_TASK | Custom task formatter option defined in flower/options.py (configured as a callable via flowerconfig.py). | no | flower | starts | flower/command.py:66, flower/options.py:60 | no | custom task display formatting | flower/options.py:60 |  |
| FLOWER_NATURAL_TIME | Displays task timestamps in relative humanize/moment natural-time format. | no | flower | starts | flower/command.py:66, flower/options.py:62 | no |  | flower/options.py:62 |  |
| FLOWER_TASKS_COLUMNS | Comma-separated ordered column slugs shown on the /tasks page. | no | flower | starts | flower/command.py:66, flower/options.py:64 | no |  | flower/options.py:64 |  |
| FLOWER_URL_PREFIX | Base URL prefix prepended to all Tornado routes, login_url, and static_url_prefix. | no | flower | starts | flower/command.py:66, flower/options.py:67 | no | reverse proxy base URL prefix |  |  |
| FLOWER_TASK_RUNTIME_METRIC_BUCKETS | Comma-separated latency bucket boundaries for the flower_task_runtime_seconds Prometheus histogram. | no | flower | starts | flower/command.py:66, flower/options.py:68 | no | custom Prometheus histogram buckets | flower/options.py:68 |  |
| FLOWER_READ_ONLY | Disables all mutating worker and task control actions in the UI and REST API. | no | flower | starts | flower/command.py:66, flower/options.py:70 | no | read-only UI and API mode | flower/options.py:70 |  |
| FLOWER_DATA_DIR | Container working directory and volume mount path (/data) for Flower state and example app files. | no |  | starts, builds | Dockerfile:22, Dockerfile:24, Dockerfile:34 | no |  | Dockerfile:21 | `[{"where": "dockerfile", "at": "Dockerfile:21", "how": "literal"}]` |
| PYTHONUNBUFFERED | Forces unbuffered Python stdout/stderr in the Flower Docker container. | no |  | starts | Dockerfile:16 | no |  | Dockerfile:16 | `[{"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}]` |
| PYTHONHASHSEED | Enables randomized Python hash seeds in the Flower Docker container. | no |  | starts | Dockerfile:16 | no |  | Dockerfile:16 | `[{"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}]` |
| PYTHONDONTWRITEBYTECODE | Prevents Python from writing .pyc bytecode files in the Flower Docker container. | no |  | starts | Dockerfile:16 | no |  | Dockerfile:16 | `[{"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}]` |
| PWD | Logical working directory used by abs_path when resolving relative TLS certificate and key file paths (falls back to os.getcwd()). | no | flower | starts, tests | flower/utils/__init__.py:34 | no |  | flower/utils/__init__.py:34 |  |
| CELERY_BROKER_URL | Celery broker connection URL (may contain credentials) for the example worker and Flower compose service. | yes | flower | starts | examples/tasks.py:9 | no |  | examples/tasks.py:9 | `[{"where": "compose", "at": "docker-compose.yml:34", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:48", "how": "literal"}]` |
| CELERY_RESULT_BACKEND | Celery result backend URL (may contain credentials) for the example worker and Flower compose service. | yes | flower | starts | examples/tasks.py:10 | no |  | examples/tasks.py:10 | `[{"where": "compose", "at": "docker-compose.yml:35", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:49", "how": "literal"}]` |
| PYTHONPATH | Python module search path exposing examples/tasks.py to the Docker image, worker container, and task-calling script. | no | flower | starts | Dockerfile:22, docker-compose.yml:36, tests/call-tasks.sh:5 | no |  |  | `[{"where": "dockerfile", "at": "Dockerfile:22", "how": "reference"}, {"where": "compose", "at": "docker-compose.yml:36", "how": "literal"}, {"where": "script", "at": "tests/call-tasks.sh:5", "how": "literal"}]` |
| GF_AUTH_ANONYMOUS_ENABLED | Enables anonymous dashboard access in the Docker Compose Grafana service. | no |  | starts | docker-compose.yml:17 | no |  |  | `[{"where": "compose", "at": "docker-compose.yml:17", "how": "literal"}]` |
| GF_AUTH_ANONYMOUS_ORG_ROLE | Assigns the Grafana organization role for anonymous users in Docker Compose. | no |  | starts | docker-compose.yml:18 | no |  |  | `[{"where": "compose", "at": "docker-compose.yml:18", "how": "literal"}]` |
| GF_DASHBOARDS_DEFAULT_HOME_DASHBOARD_PATH | Sets the provisioned Celery monitoring JSON file as Grafana's default home dashboard in Docker Compose. | no |  | starts | docker-compose.yml:19 | no |  |  | `[{"where": "compose", "at": "docker-compose.yml:19", "how": "literal"}]` |
| DOCKERHUB_USERNAME | Docker Hub account username secret used by GitHub Actions to authenticate image pushes. | yes |  | release | .github/workflows/docker.yml:48, .github/workflows/docker.yml:86 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:48", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker.yml:86", "how": "secret"}]` |
| DOCKERHUB_TOKEN | Docker Hub access token secret used by GitHub Actions to publish mher/flower images. | yes |  | release | .github/workflows/docker.yml:49, .github/workflows/docker.yml:87 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:49", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker.yml:87", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| flower | Web application | basic | basic_auth = self.application.options.basic_auth | Optional HTTP Basic Authentication for browser UI requests when --basic_auth / FLOWER_BASIC_AUTH is configured. | flower/views/__init__.py:129 | flower/views/__init__.py:138 | `{"from": "none", "env": ["FLOWER_BASIC_AUTH"], "at": "flower/options.py:22"}` | HTTP Basic authentication on web and API requests |  |
| flower |  | basic | if not (self.application.options.basic_auth or self.application.options.auth) and not self.unauthenticated_api: | HTTP Basic Authentication for headless REST API clients (required unless FLOWER_UNAUTHENTICATED_API is enabled). | flower/api/__init__.py:19 | flower/views/__init__.py:138 | `{"from": "none", "env": ["FLOWER_BASIC_AUTH"], "at": "flower/options.py:22"}` | HTTP Basic authentication on web and API requests, Remote task execution and result retrieval via REST API, Task query and abort via REST API |  |
| flower | Web application | external provider | class GoogleAuth2LoginHandler(BaseHandler, OAuth2StateMixin, | Google OAuth2 sign-in checking verified email against FLOWER_AUTH and issuing a signed user cookie. | flower/views/auth.py:53 | flower/views/auth.py:89 | `{"from": "external", "env": ["FLOWER_AUTH", "FLOWER_AUTH_PROVIDER", "FLOWER_OAUTH2_KEY", "FLOWER_OAUTH2_SECRET", "FLOWER_OAUTH2_REDIRECT_URI"], "at": "flower/command.py:132"}` | Google OAuth2 sign-in | Google OAuth |
| flower | Web application | external provider | class GithubLoginHandler(BaseHandler, OAuth2StateMixin, tornado.auth.OAuth2Mixin): | GitHub or GitHub Enterprise OAuth2 sign-in matching verified user emails against FLOWER_AUTH. | flower/views/auth.py:110 | flower/views/auth.py:184 | `{"from": "external", "env": ["FLOWER_AUTH", "FLOWER_AUTH_PROVIDER", "FLOWER_OAUTH2_KEY", "FLOWER_OAUTH2_SECRET", "FLOWER_OAUTH2_REDIRECT_URI", "FLOWER_GITHUB_OAUTH_DOMAIN"], "at": "flower/command.py:132"}` | GitHub OAuth2 sign-in | GitHub OAuth |
| flower | Web application | external provider | class GitLabLoginHandler(BaseHandler, OAuth2StateMixin, tornado.auth.OAuth2Mixin): | GitLab OAuth2 sign-in validating user email and optional allowed GitLab group membership. | flower/views/auth.py:198 | flower/views/auth.py:262 | `{"from": "external", "env": ["FLOWER_AUTH", "FLOWER_AUTH_PROVIDER", "FLOWER_OAUTH2_KEY", "FLOWER_OAUTH2_SECRET", "FLOWER_OAUTH2_REDIRECT_URI", "FLOWER_GITLAB_OAUTH_DOMAIN", "FLOWER_GITLAB_AUTH_ALLOWED_GROUPS", "FLOWER_GITLAB_MIN_ACCESS_LEVEL"], "at": "flower/command.py:132"}` | GitLab OAuth2 sign-in with group authorization | GitLab OAuth |
| flower | Web application | external provider | class OktaLoginHandler(BaseHandler, OAuth2StateMixin, tornado.auth.OAuth2Mixin): | Okta OAuth2/OIDC sign-in validating email_verified and matching email against FLOWER_AUTH. | flower/views/auth.py:289 | flower/views/auth.py:361 | `{"from": "external", "env": ["FLOWER_AUTH", "FLOWER_AUTH_PROVIDER", "FLOWER_OAUTH2_KEY", "FLOWER_OAUTH2_SECRET", "FLOWER_OAUTH2_REDIRECT_URI", "FLOWER_OAUTH2_OKTA_BASE_URL"], "at": "flower/command.py:132"}` | Okta OAuth2 sign-in | Okta OAuth |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level docs/ directory is not owned by a runtime node | Contains Sphinx documentation sources, theme files, screenshots, and API notebooks (docs/api.ipynb) built externally by Read the Docs. |
| Top-level metadata files (README.rst, LICENSE, CONTRIBUTORS, .gitignore) are not runtime node members | Repository documentation, legal notice, contributor list, and Git ignore rules rather than executable code or configuration. |
| Celery broker/result backend transport types other than RabbitMQ and Redis are not promoted to external nodes | Celery supports additional transports/backends dynamically through URLs, but Flower's broker inspection module (flower/utils/broker.py) explicitly implements only RabbitMQ (amqp/amqps) and Redis (redis/rediss/redis+socket/sentinel) and raises NotImplementedError for others. |

### Of the graph

| what | class |
| --- | --- |
| All 32 Tornado options defined in flower/options.py are dynamically mapped to FLOWER_<OPTION_NAME> environment variables by flower/command.py:61-78 (apply_env_options); graph.json config lists the explicit os.environ/os.getenv keys while commands.json enumerates every FLOWER_* variable. | dynamic_config_mapping |
| BaseHandler.options (flower/views/__init__.py:36) handles HTTP OPTIONS preflight requests with status 204 on every Tornado handler; only primary GET/POST methods are enumerated in entry_points.route. | inherited_http_method |
| When --url_prefix is set, Flower.__init__ (flower/app.py:43-44) dynamically rewrites every Tornado route regex with /<url_prefix>. | dynamic_route_prefix |
| External REST API routes (/api/tasks, /api/task/types, /api/queues/length, /api/task/info/(.*), /api/task/apply/(.+), /api/task/async-apply/(.+), /api/task/send-task/(.+), /api/task/result/(.+), /api/task/abort/(.+)) and /healthcheck have no in-repo browser callers because they are invoked by external HTTP clients. | external_api_callers |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| flower | Web application has no browser-driven UI tests | tests/unit/ uses Tornado AsyncHTTPTestCase to test HTTP handlers and HTML/JSON responses, with no Selenium, Playwright, or Cypress browser test suite. | no_ui_tests |
| flower | Linting, load generation, and Docker release commands are outside the five command kinds | The repository also declares pylint flower --rcfile .pylintrc (.github/workflows/build.yml:64, tox.ini:29), tests/call-tasks.sh and tests/load.py task generators, and the GitHub Actions Docker Hub release workflow (.github/workflows/docker.yml). | other_kind |
| flower | No seeded user account exists when HTTP Basic Authentication is enabled | Flower runs unauthenticated on web pages by default; enabling --basic_auth requires operator-supplied credentials via CLI flags or FLOWER_BASIC_AUTH. | no_test_account |
| flower | OAuth2 sign-in flows require real third-party OAuth2 client credentials | Google, GitHub, GitLab, and Okta login handlers require externally registered OAuth2 apps and live provider accounts to complete authorization. | external_account_required |
| flower | Default RabbitMQ fallback username/password literals appear in broker helper and README example | flower/utils/broker.py:55-56 defaults empty RabbitMQ HTTP API credentials to RabbitMQ's built-in guest account and README.rst:62 shows an example amqp:// URL with inline credentials; values are not copied here. | secret_in_source |
