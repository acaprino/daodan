# Locust (`locust`)

Written by `python tests/references/case_pages.py` from the references in `examples/locust/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/locustio/locust |
| commit | e390185d51d815bc2443967c329b96cd78b60b14 |
| licence | MIT |
| why | Open-source Python load-testing framework (gevent, Flask web server, ZeroMQ distributed master/worker RPC, pytest plugin, OpenTelemetry, protocol contrib clients) with an embedded React 19 / Vite 8 / Material UI TypeScript Web UI and standalone HTML report generator. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 66 |
| flows | 21 |
| flow steps | 115 |
| modules | 4 |
| entry points | 58 |
| routes joined to callers | 24 |
| external calls | 17 |
| stores | 13 |
| declared commands | 56 |
| proposed commands | 2 |
| environment variables | 75 |
| of which secret | 6 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Locust | altro |  |  |  | Open-source Python load-testing platform combining a gevent-based virtual user runner, ZeroMQ distributed master/worker coordination, a Flask web server, an embedded React/Vite Web UI, and protocol contrib clients. | locust, pytest_locust, hatch_build.py, pyproject.toml, package.json, Makefile, Dockerfile, Dockerfile.ci, Dockerfile.otel, .github/workflows | `[{"at": "pyproject.toml:6", "has": "name = \"locust\""}, {"at": "locust/main.py:154", "has": "def main():"}]` |  |  |  |  |  |  |
| Load testing engine | applicazione |  | Locust | Developer workstation or server | Python runtime that parses CLI/config/env options, loads locustfiles or pytest tests, runs virtual users locally or across distributed ZeroMQ master/worker processes, collects request metrics, and exports CSV/HTML/JSON/OTel telemetry. | locust/__init__.py, locust/__main__.py, locust/main.py, locust/argument_parser.py, locust/env.py, locust/runners.py, locust/dispatch.py, locust/event.py, locust/exception.py, locust/shape.py, locust/clients.py, locust/stats.py, locust/html.py, locust/log.py, locust/input_events.py, locust/debug.py, locust/opentelemetry.py, locust/rpc, locust/user, locust/contrib, locust/util, pytest_locust | `[{"at": "pyproject.toml:138", "has": "locust = \"locust.main:main\""}, {"at": "locust/env.py:22", "has": "class Environment:"}]` |  |  |  |  |  |  |
| Web server | servizio o API |  | Locust | Developer workstation or server | Gevent pywsgi Flask server (default port 8089) hosting the compiled Web UI assets, JSON control/telemetry endpoints, CSV/HTML report downloads, and optional Flask-Login authentication. | locust/web.py, locust/html.py | `[{"at": "locust/web.py:89", "has": "class WebUI:"}, {"at": "locust/web.py:660", "has": "pywsgi.WSGIServer((self.host, self.port), self.app"}]` |  |  |  |  |  |  |
| Web UI | applicazione |  | Locust | Browser | React 19, Material UI, Redux Toolkit, and ECharts single-page dashboard, login page, standalone HTML report bundle, and reusable locust-ui library built with Vite. | locust/webui/src, locust/webui/index.html, locust/webui/auth.html, locust/webui/report.html, locust/webui/dev.html, locust/webui/package.json, locust/webui/vite.config.ts, locust/webui/vite.report.config.ts, locust/webui/vite.lib.config.ts, locust/webui/tsconfig.json | `[{"at": "locust/webui/package.json:2", "has": "\"name\": \"locust-ui\""}, {"at": "locust/webui/src/App.tsx:10", "has": "export default function App()"}]` |  |  |  |  |  |  |
| In-memory runtime store | altro |  | Locust | Developer workstation or server | Process-local in-memory state holding aggregated request metrics, failure counters, user exceptions, connected worker nodes, and recent log ring buffers. | locust/stats.py::RequestStats, locust/runners.py::WorkerNodes, locust/log.py::LogReader, locust/env.py::Environment | `[{"at": "locust/stats.py:203", "has": "class RequestStats:"}, {"at": "locust/log.py:18", "has": "self.logs = deque(maxlen=500)"}]` |  |  |  |  |  |  |
| Output and config filesystem | filesystem |  | Locust | Developer workstation or server | Local disk files read and written during execution: locustfiles, config files, temporary downloaded locustfiles, CSV stats/history/failures/exceptions, per-request CSV logs, JSON stats, HTML reports, and log files. | locust/argument_parser.py::LocustConfigParser, locust/stats.py::StatsCSVFileWriter, locust/contrib/csv_request_logger.py::CsvRequestLogger, locust/main.py::main, locust/log.py::setup_logging | `[{"at": "locust/argument_parser.py:36", "has": "DEFAULT_CONFIG_FILES = (\"~/.locust.conf\", \"locust.conf\", \"pyproject.toml\")"}, {"at": "locust/stats.py:1121", "has": "self.requests_csv_filehandle = open(self.base_filepath + \"_stats.csv\""}]` |  |  |  |  |  |  |
| CI and packaging pipeline | altro |  | Locust |  | Build, test, containerization, and release pipeline orchestrating uv/Hatch Python packaging, Yarn/Vite Web UI compilation, Docker images, PyPI/npm publishing, and Sphinx docs. | hatch_build.py, pyproject.toml, package.json, Makefile, Dockerfile, Dockerfile.ci, Dockerfile.otel, .github/workflows/tests.yml, .github/workflows/stale.yml, .readthedocs.yaml | `[{"at": "hatch_build.py:8", "has": "class BuildFrontend(BuildHookInterface):"}, {"at": ".github/workflows/tests.yml:27", "has": "build_package:"}]` |  |  |  |  |  |  |
| CLI and configuration loader | funzionalità |  | Load testing engine |  | Parses CLI flags, config files, and LOCUST_* environment variables, loads local/remote/master locustfiles, forks multi-process workers, and handles interactive keyboard shortcuts (w/W/s/S/Enter). | locust/__init__.py, locust/__main__.py, locust/main.py, locust/argument_parser.py, locust/input_events.py, locust/util/load_locustfile.py, locust/util/directory.py, locust/util/timespan.py, locust/util/url.py | `[{"at": "locust/argument_parser.py:467", "has": "def setup_parser_arguments(parser):"}, {"at": "locust/main.py:595", "has": "input_listener_greenlet = gevent.spawn("}]` |  |  |  |  |  |  |
| Local and distributed runners | funzionalità |  | Load testing engine |  | Manages test lifecycle and user distribution in LocalRunner, MasterRunner, and WorkerRunner, including KL-divergence dispatch, worker rebalancing, and custom LoadTestShape ramp schedules. | locust/runners.py, locust/dispatch.py, locust/env.py, locust/shape.py, locust/exception.py | `[{"at": "locust/runners.py:443", "has": "class LocalRunner(Runner):"}, {"at": "locust/runners.py:652", "has": "class MasterRunner(DistributedRunner):"}]` |  |  |  |  |  |  |
| ZeroMQ RPC layer | gateway |  | Load testing engine |  | ZeroMQ ROUTER/DEALER TCP transport (default port 5557) with msgpack message framing carrying worker handshakes, locustfile distribution, spawn/stop commands, stats reports, heartbeats, logs, and exceptions. | locust/rpc/zmqrpc.py, locust/rpc/protocol.py, locust/rpc/__init__.py, locust/util/exception_handler.py | `[{"at": "locust/rpc/zmqrpc.py:77", "has": "class Server(BaseSocket):"}, {"at": "locust/rpc/zmqrpc.py:90", "has": "class Client(BaseSocket):"}]` |  |  |  |  |  |  |
| Virtual user and task engine | funzionalità |  | Load testing engine |  | Executes simulated user greenlets, weighted/sequential/Markov TaskSets, wait-time pacing functions, tag filtering, task ratio inspection, and the EventHook pub/sub bus. | locust/user/users.py, locust/user/task.py, locust/user/sequential_taskset.py, locust/user/markov_taskset.py, locust/user/wait_time.py, locust/user/inspectuser.py, locust/user/__init__.py, locust/event.py, locust/util/deprecation.py | `[{"at": "locust/user/users.py:72", "has": "class User(metaclass=UserMeta):"}, {"at": "locust/event.py:14", "has": "class EventHook:"}]` |  |  |  |  |  |  |
| HTTP and FastHTTP clients | funzionalità |  | Load testing engine |  | Instrumented HTTP/HTTPS clients (requests-based HttpSession and geventhttpclient-based FastHttpSession) that send load traffic to target hosts and fire request telemetry events. | locust/clients.py, locust/contrib/fasthttp.py | `[{"at": "locust/clients.py:65", "has": "class HttpSession(requests.Session):"}, {"at": "locust/contrib/fasthttp.py:112", "has": "class FastHttpSession:"}]` |  |  |  |  |  |  |
| Protocol contrib clients | funzionalità |  | Load testing engine |  | Optional User and client subclasses for load-testing PostgreSQL, MongoDB, Milvus, Qdrant, MQTT, DNS, Socket.IO, and OpenAI-compatible APIs. | locust/contrib/__init__.py, locust/contrib/postgres.py, locust/contrib/mongodb.py, locust/contrib/milvus.py, locust/contrib/qdrant.py, locust/contrib/mqtt.py, locust/contrib/dns.py, locust/contrib/socketio.py, locust/contrib/oai.py | `[{"at": "locust/contrib/postgres.py:8", "has": "class PostgresClient:"}, {"at": "locust/contrib/oai.py:17", "has": "class OpenAIClient(OpenAI):"}]` |  |  |  |  |  |  |
| Statistics and report engine | funzionalità |  | Load testing engine |  | Aggregates request latency percentiles, RPS, failures, and time-series history, renders standalone HTML reports via Jinja2, and serializes CSV/JSON exports. | locust/stats.py, locust/html.py, locust/contrib/csv_request_logger.py, locust/util/date.py, locust/util/rounding.py, locust/util/cache.py | `[{"at": "locust/stats.py:241", "has": "def log_request(self, method: str, name: str, response_time: int, content_length: int)"}, {"at": "locust/html.py:35", "has": "def get_html_report("}]` |  |  |  |  |  |  |
| Logging subsystem | funzionalità |  | Load testing engine |  | Configures Python console/file logging handlers and an in-memory LogReader ring buffer surfaced to the Web UI and forwarded from workers to master. | locust/log.py | `[{"at": "locust/log.py:24", "has": "def setup_logging(loglevel, logfile=None):"}, {"at": "locust/log.py:82", "has": "def get_logs():"}]` |  |  |  |  |  |  |
| OpenTelemetry exporter | funzionalità |  | Load testing engine |  | Optional OpenTelemetry integration exporting request duration histograms, active user gauges, auto-instrumented requests/urllib3 traces, and logs over OTLP gRPC or HTTP. | locust/opentelemetry.py | `[{"at": "locust/opentelemetry.py:16", "has": "def setup_opentelemetry(locustfile: str, profile: str \| None) -> bool:"}, {"at": "locust/opentelemetry.py:134", "has": "BatchSpanProcessor(OTLPSpanExporter())"}]` |  |  |  |  |  |  |
| Single-user debugger | funzionalità |  | Load testing engine |  | Runs a single User class directly in-process via run_single_user() with formatted request console logging for IDE debugging without spawning the full runner. | locust/debug.py | `[{"at": "locust/debug.py:106", "has": "def run_single_user("}]` |  |  |  |  |  |  |
| Pytest locustfile plugin | funzionalità |  | Load testing engine |  | Pytest11 entry point providing session and fastsession HTTP fixtures and enabling Locust to collect and run plain pytest test functions as PytestUser classes. | pytest_locust/plugin.py, locust/util/load_locustfile.py::load_locustfile_pytest | `[{"at": "pyproject.toml:299", "has": "locust = \"pytest_locust.plugin\""}, {"at": "pytest_locust/plugin.py:24", "has": "@pytest.fixture"}]` |  |  |  |  |  |  |
| Stats history sampler | lavoro a orario |  | Load testing engine |  | Periodic gevent greenlets recording rolling time-series stats snapshots for charts and printing console summary tables during headless or --print-stats runs. | locust/stats.py::stats_history, locust/stats.py::stats_printer | `[{"at": "locust/main.py:533", "has": "gevent.spawn(stats.stats_history, runner)"}, {"at": "locust/stats.py:982", "has": "def stats_history(runner: Runner) -> None:"}]` |  |  |  |  |  |  |
| CSV stats writer loop | lavoro a orario |  | Load testing engine |  | Periodic gevent greenlet writing and flushing _stats.csv, _stats_history.csv, _failures.csv, and _exceptions.csv when --csv is enabled. | locust/stats.py::StatsCSVFileWriter.stats_writer | `[{"at": "locust/main.py:587", "has": "gevent.spawn(stats_csv_writer.stats_writer)"}, {"at": "locust/stats.py:1155", "has": "def stats_writer(self) -> None:"}]` |  |  |  |  |  |  |
| Worker heartbeat and stats reporter | lavoro a orario |  | Load testing engine |  | Periodic distributed greenlets sending worker CPU/memory heartbeats, aggregated stats deltas, and worker logs over ZeroMQ while monitoring liveness on both master and worker. | locust/runners.py::WorkerRunner.heartbeat, locust/runners.py::WorkerRunner.heartbeat_timeout_checker, locust/runners.py::WorkerRunner.stats_reporter, locust/runners.py::WorkerRunner.logs_reporter, locust/runners.py::MasterRunner.heartbeat_worker | `[{"at": "locust/runners.py:1260", "has": "self.greenlet.spawn(self.heartbeat)"}, {"at": "locust/runners.py:1262", "has": "self.greenlet.spawn(self.stats_reporter)"}]` |  |  |  |  |  |  |
| Load shape ticker | lavoro a orario |  | Load testing engine |  | Periodic greenlet polling LoadTestShape.tick() every second to dynamically adjust target user count, spawn rate, and active User classes. | locust/runners.py::Runner.shape_worker | `[{"at": "locust/runners.py:342", "has": "def shape_worker(self) -> None:"}, {"at": "locust/shape.py:58", "has": "def tick(self)"}]` |  |  |  |  |  |  |
| Swarm control routes | servizio o API |  | Web server |  | Flask endpoints that start, update, or stop load tests, reset live statistics, update per-User class settings, and query connected distributed worker counts. | locust/web.py::WebUI | `[{"at": "locust/web.py:221", "has": "@app_blueprint.route(\"/swarm\", methods=[\"POST\"])"}, {"at": "locust/web.py:372", "has": "@app_blueprint.route(\"/stop\", methods=[\"POST\"])"}]` | POST /swarm, POST /stop, POST /stats/reset, POST /user, GET /worker-count |  |  |  |  |  |
| Statistics and report routes | servizio o API |  | Web server |  | Flask endpoints serving live JSON stats, exceptions, task ratios, master/worker logs, downloadable CSV exports, and rendered standalone HTML test reports. | locust/web.py::WebUI, locust/html.py::get_html_report | `[{"at": "locust/web.py:476", "has": "@app_blueprint.route(\"/stats/requests\")"}, {"at": "locust/web.py:392", "has": "@app_blueprint.route(\"/stats/report\")"}]` | GET /stats/requests, GET /exceptions, GET /tasks, GET /logs, GET /stats/report, GET /stats/requests/csv, GET /stats/requests_full_history/csv, GET /stats/failures/csv, GET /exceptions/csv |  |  |  |  |  |
| Web UI shell and asset routes | servizio o API |  | Web server |  | Flask routes rendering the index.html Jinja2 template with initial template_args JSON and serving compiled Vite static bundles from locust/webui/dist/assets. | locust/web.py::WebUI | `[{"at": "locust/web.py:206", "has": "@app_blueprint.route(\"/\")"}, {"at": "locust/web.py:196", "has": "@app_blueprint.route(\"/assets/<path:path>\")"}]` | GET /, GET /assets/<path:path> |  |  |  |  |  |
| Web authentication guard | autenticazione |  | Web server |  | Optional Flask-Login authentication layer enabled via --web-login that protects Web UI routes and renders auth.html for custom locustfile auth blueprints. | locust/web.py::WebUI.auth_required_if_enabled, locust/web.py::WebUI.login_manager | `[{"at": "locust/web.py:176", "has": "self._login_manager = LoginManager()"}, {"at": "locust/web.py:597", "has": "@app_blueprint.route(\"/login\")"}]` | GET /login |  |  |  |  |  |
| Start and edit test form | schermata |  | Web UI | Browser | Web UI screen and edit modal for configuring user count, spawn rate, target host, run time, profile, custom CLI options, shape class, and UserClass picker settings. | locust/webui/src/components/SwarmForm, locust/webui/src/components/Form, locust/webui/src/components/Modal | `[{"at": "locust/webui/src/components/SwarmForm/SwarmForm.tsx:107", "has": "function SwarmForm({"}, {"at": "locust/webui/src/components/SwarmForm/SwarmUserClassPicker.tsx:79", "has": "function SwarmUserClassPicker({"}]` |  |  |  |  |  |  |
| Statistics and charts dashboard | schermata |  | Web UI | Browser | Main monitoring shell displaying navbar swarm controls (Edit, Stop, Reset, New Test, Dark/Light theme toggle), live request statistics table, and ECharts RPS/latency/user charts. | locust/webui/src/pages/Dashboard.tsx, locust/webui/src/components/Layout, locust/webui/src/components/StateButtons, locust/webui/src/components/StatsTable, locust/webui/src/components/SwarmCharts, locust/webui/src/components/LineChart, locust/webui/src/components/Tabs, locust/webui/src/components/DataTable, locust/webui/src/components/Table, locust/webui/src/components/ResponseTimeTable, locust/webui/src/components/ViewColumnSelector, locust/webui/src/components/FallbackRender | `[{"at": "locust/webui/src/pages/Dashboard.tsx:24", "has": "function Dashboard("}, {"at": "locust/webui/src/components/Tabs/Tabs.constants.tsx:17", "has": "title: 'Statistics'"}]` |  |  |  |  |  |  |
| Failures and exceptions tabs | schermata |  | Web UI | Browser | Dashboard tabs showing request failure counts/messages and Python tracebacks raised inside virtual users across local or distributed nodes. | locust/webui/src/components/FailuresTable, locust/webui/src/components/ExceptionsTab, locust/webui/src/components/ExceptionsTable | `[{"at": "locust/webui/src/components/Tabs/Tabs.constants.tsx:27", "has": "title: 'Failures'"}, {"at": "locust/webui/src/components/Tabs/Tabs.constants.tsx:32", "has": "title: 'Exceptions'"}]` |  |  |  |  |  |  |
| Current ratio and workers tabs | schermata |  | Web UI | Browser | Dashboard tabs inspecting per-class and total task execution ratios and live distributed worker health (state, users, CPU, memory). | locust/webui/src/components/SwarmRatiosTab, locust/webui/src/components/SwarmRatios, locust/webui/src/components/WorkersTable | `[{"at": "locust/webui/src/components/Tabs/Tabs.constants.tsx:37", "has": "title: 'Current Ratio'"}, {"at": "locust/webui/src/components/Tabs/Tabs.constants.tsx:52", "has": "title: 'Workers'"}]` |  |  |  |  |  |  |
| Download data tab | schermata |  | Web UI | Browser | Dashboard tab offering direct download links for requests CSV, full stats history CSV, failures CSV, exceptions CSV, and the standalone HTML report. | locust/webui/src/components/Reports | `[{"at": "locust/webui/src/components/Reports/Reports.tsx:9", "has": "function Reports({"}, {"at": "locust/webui/src/components/Tabs/Tabs.constants.tsx:42", "has": "title: 'Download Data'"}]` |  |  |  |  |  |  |
| Log viewer tab | schermata |  | Web UI | Browser | Dashboard tab polling and displaying master and per-worker logs with unread warning/error notification badges. | locust/webui/src/components/LogViewer | `[{"at": "locust/webui/src/components/Tabs/Tabs.constants.tsx:47", "has": "title: 'Logs'"}, {"at": "locust/webui/src/components/LogViewer/useLogViewer.ts:15", "has": "export default function useLogViewer()"}]` |  |  |  |  |  |  |
| Authentication page | schermata |  | Web UI | Browser | Login screen rendered when --web-login is enabled, supporting username/password forms, custom forms, and third-party auth provider redirect buttons. | locust/webui/src/pages/Auth.tsx, locust/webui/auth.html | `[{"at": "locust/webui/src/pages/Auth.tsx:12", "has": "export default function Auth({"}, {"at": "locust/webui/auth.html:16", "has": "window.authArgs = {{ auth_args\|tojson }}"}]` |  |  |  |  |  |  |
| Standalone HTML report page | schermata |  | Web UI | Browser | Self-contained single-file React report page rendered by /stats/report or written via --html with embedded request stats, percentiles, failures, exceptions, charts, and task ratios. | locust/webui/src/pages/HtmlReport.tsx, locust/webui/src/HtmlReport.tsx, locust/webui/report.html | `[{"at": "locust/webui/src/pages/HtmlReport.tsx:33", "has": "export default function HtmlReport({"}, {"at": "locust/webui/report.html:18", "has": "window.templateArgs = {{ template_args\|tojson }}"}]` |  |  |  |  |  |  |
| RTK Query API client and Redux store | funzionalità |  | Web UI |  | Frontend state management and RTK Query polling layer calling Locust's Flask JSON endpoints and updating Redux slices for swarm state, stats, charts, logs, theme, and notifications. | locust/webui/src/redux, locust/webui/src/hooks, locust/webui/src/constants, locust/webui/src/styles, locust/webui/src/types, locust/webui/src/utils, locust/webui/src/assets, locust/webui/src/index.tsx, locust/webui/src/App.tsx, locust/webui/src/lib.tsx | `[{"at": "locust/webui/src/redux/api/swarm.ts:24", "has": "export const api = createApi({"}, {"at": "locust/webui/src/redux/store.ts:6", "has": "export const store = configureStore({"}]` |  |  |  |  |  |  |
| Browser localStorage | filesystem |  | Web UI | Browser | Browser localStorage persisting the user's light/dark theme selection and last-seen counts for log and notification badges. | locust/webui/src/constants/theme.ts, locust/webui/src/hooks/useNotifications.ts, locust/webui/src/components/Layout/Navbar/DarkLightToggle.tsx, locust/webui/src/components/LogViewer/WorkerLogs.tsx | `[{"at": "locust/webui/src/components/Layout/Navbar/DarkLightToggle.tsx:21", "has": "localStorage.theme ="}, {"at": "locust/webui/src/hooks/useNotifications.ts:30", "has": "localStorage[storageKey] = data.length;"}]` |  |  |  |  |  |  |
| Request statistics | entità |  | In-memory runtime store | In-memory runtime store | Aggregated request counts, response-time distributions, failures, and chart history snapshots maintained in RequestStats. | locust/stats.py::RequestStats, locust/stats.py::StatsEntry, locust/stats.py::StatsError, store:memory/request_stats | `[{"at": "locust/stats.py:216", "has": "self.entries: dict[tuple[str, str], StatsEntry] = EntriesDict(self)"}]` |  |  |  |  |  |  |
| Exception records | entità |  | In-memory runtime store | In-memory runtime store | Deduplicated uncaught Python exceptions and tracebacks recorded from virtual user greenlets across nodes. | locust/runners.py::ExceptionDict, locust/runners.py::Runner.log_exception, store:memory/runner_exceptions | `[{"at": "locust/runners.py:424", "has": "def log_exception(self, node_id: str, msg: str, formatted_tb: str)"}]` |  |  |  |  |  |  |
| Worker registry | entità |  | In-memory runtime store | In-memory runtime store | MasterRunner registry of connected worker nodes, their states, dispatched user counts, heartbeat liveness, CPU usage, and memory usage. | locust/runners.py::WorkerNode, locust/runners.py::WorkerNodes, store:memory/worker_nodes | `[{"at": "locust/runners.py:677", "has": "self.clients = WorkerNodes()"}]` |  |  |  |  |  |  |
| Log ring buffer | entità |  | In-memory runtime store | In-memory runtime store | Bounded 500-line master log deque and per-worker log dictionary captured for the Web UI Log Viewer. | locust/log.py::LogReader, locust/env.py::Environment, store:memory/log_buffer | `[{"at": "locust/log.py:18", "has": "self.logs = deque(maxlen=500)"}, {"at": "locust/env.py:109", "has": "self.worker_logs: dict[str, list[str]] = {}"}]` |  |  |  |  |  |  |
| CSV and JSON statistics files | entità |  | Output and config filesystem | Output and config filesystem | Disk-persisted statistics outputs (_stats.csv, _stats_history.csv, _failures.csv, _exceptions.csv, per-request CSV log, and --json-file output). | locust/stats.py::StatsCSVFileWriter, locust/stats.py::save_stats_json, locust/contrib/csv_request_logger.py::CsvRequestLogger, store:filesystem/csv_stats, store:filesystem/csv_request_log, store:filesystem/json_stats | `[{"at": "locust/stats.py:1121", "has": "self.requests_csv_filehandle = open(self.base_filepath + \"_stats.csv\""}, {"at": "locust/stats.py:871", "has": "def save_stats_json(stats: RequestStats, filename: str)"}]` |  |  |  |  |  |  |
| HTML report file | entità |  | Output and config filesystem | Output and config filesystem | Standalone HTML test report file saved to disk on shutdown when --html is configured. | locust/main.py::main, locust/html.py::get_html_report, store:filesystem/html_report | `[{"at": "locust/main.py:684", "has": "with open(options.html_file, \"w\", encoding=\"utf-8\") as file:"}]` |  |  |  |  |  |  |
| Locustfile and configuration files | entità |  | Output and config filesystem | Output and config filesystem | User-authored Python locustfiles, locust.conf / pyproject.toml configuration files, and temporary downloaded locustfiles read at startup. | locust/argument_parser.py::LocustConfigParser, locust/util/load_locustfile.py::load_locustfile, store:filesystem/config_files, store:filesystem/temp_locustfile | `[{"at": "locust/argument_parser.py:208", "has": "with open(os.path.join(tempfile.gettempdir(), urlparse(url).path.split(\"/\")[-1]), \"wb\") as locustfile:"}]` |  |  |  |  |  |  |
| Log output file | entità |  | Output and config filesystem | Output and config filesystem | Optional plain-text log file written by Python's logging.FileHandler when --logfile is specified. | locust/log.py::setup_logging, store:filesystem/log_file | `[{"at": "locust/log.py:72", "has": "\"class\": \"logging.FileHandler\""}]` |  |  |  |  |  |  |
| Theme and notification markers | entità |  | Browser localStorage | Browser localStorage | Browser-persisted theme preference (light/dark) and seen-item counts for log and notification indicators. | locust/webui/src/constants/theme.ts, locust/webui/src/hooks/useNotifications.ts, store:localStorage/theme, store:localStorage/notifications | `[{"at": "locust/webui/src/constants/theme.ts:9", "has": "localStorage.theme === THEME_MODE.DARK"}]` |  |  |  |  |  |  |
| Load test engineer | attore | external |  |  | Developer or performance engineer authoring locustfiles, launching Locust via CLI or Docker, controlling runs via the Web UI, and inspecting reports. |  | `[{"at": "locust/argument_parser.py:226", "has": "Usage: locust [options] [UserClass ...]"}]` |  | locust/main.py:154, locust/webui/src/components/SwarmForm/SwarmForm.tsx:107 |  |  |  |  |
| Maintainer | attore | external |  |  | Project contributor or release maintainer pushing commits and tags to build, test, and publish Locust packages, Docker images, and docs. |  | `[{"at": ".github/workflows/tests.yml:7", "has": "tags:"}]` |  | .github/workflows/tests.yml:3, Makefile:24 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser hosting the Locust React Web UI, login page, and standalone HTML test report. |  | `[{"at": "locust/webui/tsconfig.json:4", "has": "\"lib\": [\"DOM\", \"DOM.Iterable\", \"ESNext\"]"}]` |  | locust/webui/tsconfig.json:4, locust/main.py:618 |  |  |  |  |
| Developer workstation or server | dispositivo | external |  |  | Host machine or container running Python 3.11+ Locust master, local, or worker processes and the embedded Flask web server. |  | `[{"at": "pyproject.toml:11", "has": "requires-python = \">=3.11\""}]` |  | pyproject.toml:11, Dockerfile:14 |  |  |  |  |
| HTTP target system | servizio o API | external |  |  | Arbitrary HTTP/HTTPS application or API targeted by HttpUser and FastHttpUser load-test traffic. |  | `[{"at": "locust/clients.py:248", "has": "return super().request(method, url, **kwargs)"}]` |  | locust/clients.py:248, locust/contrib/fasthttp.py:239 | piattaforma di integrazione | target HTTP or HTTPS service under load test | HTTP/HTTPS requests via requests or geventhttpclient |  |
| Postgres target database | database | external |  |  | External PostgreSQL server exercised by Locust's optional PostgresUser contrib client. |  | `[{"at": "locust/contrib/postgres.py:5", "has": "import psycopg"}]` |  | locust/contrib/postgres.py:5 | piattaforma di integrazione | target PostgreSQL database under load test | SQL queries via psycopg connection | postgresql |
| MongoDB target database | database | external |  |  | External MongoDB deployment exercised by Locust's optional MongoDBUser contrib client. |  | `[{"at": "locust/contrib/mongodb.py:5", "has": "from pymongo import MongoClient"}]` |  | locust/contrib/mongodb.py:5 | piattaforma di integrazione | target MongoDB database under load test | MongoDB wire protocol via pymongo | mongodb |
| Milvus vector database | database | external |  |  | External Milvus vector database exercised by Locust's optional MilvusUser contrib client. |  | `[{"at": "locust/contrib/milvus.py:14", "has": "from pymilvus import CollectionSchema, MilvusClient"}]` |  | locust/contrib/milvus.py:14 | piattaforma di integrazione | target Milvus vector database under load test | gRPC vector operations via pymilvus | milvus |
| Qdrant vector database | database | external |  |  | External Qdrant vector database exercised by Locust's optional QdrantUser contrib client. |  | `[{"at": "locust/contrib/qdrant.py:6", "has": "from qdrant_client import QdrantClient"}]` |  | locust/contrib/qdrant.py:6 | piattaforma di integrazione | target Qdrant vector database under load test | HTTP/gRPC vector search via qdrant-client | qdrant |
| MQTT target broker | coda | external |  |  | External MQTT broker exercised by Locust's optional MqttUser contrib client. |  | `[{"at": "locust/contrib/mqtt.py:12", "has": "import paho.mqtt.client as mqtt"}]` |  | locust/contrib/mqtt.py:12 | piattaforma di integrazione | target MQTT message broker under load test | MQTT publish/subscribe via paho-mqtt |  |
| DNS target resolver | servizio o API | external |  |  | External DNS resolver exercised by Locust's optional DNSUser contrib client. |  | `[{"at": "locust/contrib/dns.py:7", "has": "import dns.query"}]` |  | locust/contrib/dns.py:7 | piattaforma di integrazione | target DNS server under load test | UDP/TCP DNS queries via dnspython |  |
| Socket.io target server | servizio o API | external |  |  | External Socket.IO server exercised by Locust's SocketIOUser contrib client. |  | `[{"at": "locust/contrib/socketio.py:7", "has": "import socketio"}]` |  | locust/contrib/socketio.py:7 | piattaforma di integrazione | target Socket.IO server under load test | Socket.IO WebSocket/Engine.IO client via python-socketio | socketio |
| OpenAI API | servizio o API | external |  |  | External OpenAI API endpoint benchmarked by Locust's OpenAIUser contrib client using OPENAI_API_KEY. |  | `[{"at": "locust/contrib/oai.py:11", "has": "from openai import OpenAI"}]` |  | locust/contrib/oai.py:11 | piattaforma di integrazione | target OpenAI or OpenAI-compatible LLM API under load test | HTTPS REST calls via openai and httpx SDK | openai |
| OpenTelemetry Collector | servizio o API | external |  |  | External OTLP collector ingesting Locust request duration histograms, active user gauges, HTTP spans, and log records when --otel is enabled. |  | `[{"at": "locust/opentelemetry.py:120", "has": "from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter"}]` |  | locust/opentelemetry.py:120, locust/opentelemetry.py:165, locust/opentelemetry.py:220 | provider | observability backend receiving OTLP traces, metrics, and logs | OTLP export over gRPC or HTTP/protobuf | otel-collector |
| Remote locustfile HTTP server | servizio o API | external |  |  | External HTTP/HTTPS server from which Locust downloads a locustfile when -f is given a URL. |  | `[{"at": "locust/argument_parser.py:194", "has": "response = requests.get(url)"}]` |  | locust/argument_parser.py:194 | provider | remote host serving locustfile Python scripts over HTTP/HTTPS | HTTP GET download at startup |  |
| Custom authentication provider | autenticazione | external |  |  | Optional external identity provider or custom Flask blueprint endpoint wired into Auth.tsx via auth_providers or callback URLs when --web-login is enabled. |  | `[{"at": "locust/webui/src/pages/Auth.tsx:81", "has": "authProviders.map(({ label, callbackUrl, iconUrl }"}]` |  | locust/webui/src/pages/Auth.tsx:81, locust/web.py:75 | provider | user-configured identity provider or auth callback for --web-login | HTTP form POST or OAuth/external redirect configured via web_ui.auth_args |  |
| GitHub Actions | servizio o API | external |  |  | GitHub Actions CI/CD platform building Python wheels, Web UI bundles, running Python/Vitest/Docker tests, and publishing releases. |  | `[{"at": ".github/workflows/tests.yml:27", "has": "build_package:"}]` |  | .github/workflows/tests.yml:1 | provider | continuous integration and release runner | workflow triggers on push, pull_request, and tags | github.actions |
| Docker Hub | servizio o API | external |  |  | Docker Hub container registry receiving official multi-architecture locustio/locust and locustio/locust-otel images. |  | `[{"at": ".github/workflows/tests.yml:426", "has": "images: locustio/locust"}]` |  | .github/workflows/tests.yml:426, .github/workflows/tests.yml:469 | provider | container image registry for locustio/locust and locustio/locust-otel | multi-arch docker buildx push from GitHub Actions | docker-hub |
| PyPI | servizio o API | external |  |  | Python Package Index receiving locust sdist and wheel artifacts built with Hatchling and uv. |  | `[{"at": ".github/workflows/tests.yml:519", "has": "uses: pypa/gh-action-pypi-publish@release/v1"}]` |  | .github/workflows/tests.yml:519, Makefile:25 | provider | Python package registry for locust wheel and sdist releases | package upload via pypa/gh-action-pypi-publish and twine |  |
| npm registry | servizio o API | external |  |  | npm package registry targeted by the locust-ui Web UI library build and release workflow. |  | `[{"at": ".github/workflows/tests.yml:547", "has": "- name: yarn config"}]` |  | .github/workflows/tests.yml:536, locust/webui/package.json:2 | provider | JavaScript package registry for the locust-ui library package | Yarn package versioning and npm registry authentication in CI | npm |
| Read The Docs | servizio o API | external |  |  | Read the Docs service building and publishing Locust's Sphinx documentation from docs/conf.py. |  | `[{"at": ".readthedocs.yaml:16", "has": "configuration: docs/conf.py"}]` |  | .readthedocs.yaml:15 | provider | hosted Sphinx documentation builder and publisher | Git-triggered Sphinx HTML build configured by .readthedocs.yaml | readthedocs |

## 4. Flows

### Optional Web UI authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Load test engineer, Web UI shell and asset routes, Web authentication guard, Authentication page, Custom authentication provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web UI shell and asset routes | GET / when --web-login is enabled |
| controllo dell'interfaccia | Authentication page | Login form submit or auth provider button on /login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external request | Custom authentication provider | User credentials or OAuth redirect dispatched to custom auth callback |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | Web UI shell and asset routes | HTTP request for Web UI index | attiva | locust/web.py:206 | @app_blueprint.route("/") |
| 2 | Web UI shell and asset routes | Web authentication guard | unauthenticated request check | chiama | locust/web.py:207 | @self.auth_required_if_enabled |
| 3 | Web authentication guard | Authentication page | rendered auth.html with auth_args | trasferisce | locust/web.py:605 | return render_template_from( |
| 4 | Load test engineer | Authentication page | credentials or provider click | attiva | locust/webui/src/pages/Auth.tsx:49 | action={usernamePasswordCallback} |
| 5 | Authentication page | Custom authentication provider | login form POST or provider redirect | chiama | locust/webui/src/pages/Auth.tsx:83 | href={callbackUrl} |

### Locust startup and locustfile loading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Load test engineer, CLI and configuration loader, Locustfile and configuration files, Remote locustfile HTTP server, Local and distributed runners, Web server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI and configuration loader | locust CLI invocation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local and distributed runners | LocalRunner, MasterRunner, or WorkerRunner initialized |
| state change | Web server | Flask pywsgi server listening on configured web port |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | CLI and configuration loader | CLI flags and environment options | attiva | locust/main.py:157 | options = parse_locustfile_option() |
| 2 | Locustfile and configuration files | CLI and configuration loader | locustfile User and LoadTestShape definitions and config settings | legge | locust/util/load_locustfile.py:71 | loader.exec_module(imported) |
| 3 | CLI and configuration loader | Remote locustfile HTTP server | HTTP GET request for remote locustfile URL | chiama | locust/argument_parser.py:194 | response = requests.get(url) |
| 4 | CLI and configuration loader | Locustfile and configuration files | downloaded remote locustfile written to temp file | scrive | locust/argument_parser.py:209 | locustfile.write(response.content) |
| 5 | CLI and configuration loader | Local and distributed runners | Environment with discovered User and Shape classes | chiama | locust/main.py:427 | runner = environment.create_local_runner() |
| 6 | CLI and configuration loader | Web server | WebUI bind host, port, TLS, and auth configuration | chiama | locust/main.py:468 | web_ui = environment.create_web_ui( |

### Starting and editing a load test from Web UI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Load test engineer, Start and edit test form, RTK Query API client and Redux store, Swarm control routes, Local and distributed runners, Virtual user and task engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Start and edit test form | Start or Update button submission on SwarmForm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Virtual user and task engine | Virtual users spawned and executing tasks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | Start and edit test form | user count, spawn rate, host, run time, and custom options | attiva | locust/webui/src/components/SwarmForm/SwarmForm.tsx:212 | onSubmit={onStartSwarm} |
| 2 | Start and edit test form | RTK Query API client and Redux store | startSwarm mutation payload | chiama | locust/webui/src/components/SwarmForm/SwarmForm.tsx:145 | const { data } = await startSwarm({ |
| 3 | RTK Query API client and Redux store | Swarm control routes | POST /swarm form-encoded parameters | chiama | locust/webui/src/redux/api/swarm.ts:52 | url: 'swarm', |
| 4 | Swarm control routes | Local and distributed runners | target user count and spawn rate | chiama | locust/web.py:353 | gevent.spawn(environment.runner.start, user_count, spawn_rate) |
| 5 | Local and distributed runners | Virtual user and task engine | spawned User greenlet instances | attiva | locust/runners.py:231 | new_user.start(self.user_greenlets) |

### Stopping a running load test

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Load test engineer, Statistics and charts dashboard, RTK Query API client and Redux store, Swarm control routes, Local and distributed runners, Virtual user and task engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Statistics and charts dashboard | Stop button in navbar StateButtons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Virtual user and task engine | All virtual user greenlets stopped and runner state set to stopped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | Statistics and charts dashboard | click on Stop button | attiva | locust/webui/src/components/StateButtons/StopButton.tsx:24 | onClick={onStopButtonClick} |
| 2 | Statistics and charts dashboard | RTK Query API client and Redux store | stopSwarm mutation trigger | chiama | locust/webui/src/components/StateButtons/StopButton.tsx:16 | stopSwarm() |
| 3 | RTK Query API client and Redux store | Swarm control routes | POST /stop request | chiama | locust/webui/src/redux/api/swarm.ts:71 | query: () => ({ url: 'stop', method: 'POST' }), |
| 4 | Swarm control routes | Local and distributed runners | runner stop command | chiama | locust/web.py:380 | environment.runner.stop() |
| 5 | Local and distributed runners | Virtual user and task engine | graceful or hard user greenlet termination | chiama | locust/runners.py:381 | def stop(self) -> None: |

### Resetting live statistics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Load test engineer, Statistics and charts dashboard, RTK Query API client and Redux store, Swarm control routes, Request statistics, Exception records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Statistics and charts dashboard | Reset button in navbar StateButtons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Request statistics | Request counters, errors, and chart history zeroed |
| state change | Exception records | Captured runner exceptions cleared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | Statistics and charts dashboard | click on Reset button | attiva | locust/webui/src/components/StateButtons/ResetButton.tsx:13 | onClick={onResetStatsClick} |
| 2 | Statistics and charts dashboard | RTK Query API client and Redux store | resetStats mutation trigger | chiama | locust/webui/src/components/StateButtons/ResetButton.tsx:9 | resetStats() |
| 3 | RTK Query API client and Redux store | Swarm control routes | POST /stats/reset request | chiama | locust/webui/src/redux/api/swarm.ts:67 | query: () => ({ url: 'stats/reset', method: 'POST' }), |
| 4 | Swarm control routes | Request statistics | clear request counts, failures, and history | scrive | locust/web.py:388 | environment.runner.stats.reset_all() |
| 5 | Swarm control routes | Exception records | clear recorded user exceptions | scrive | locust/web.py:389 | environment.runner.exceptions = {} |

### Updating user class settings via UserClass picker

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Load test engineer, Start and edit test form, RTK Query API client and Redux store, Swarm control routes, Local and distributed runners, ZeroMQ RPC layer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Start and edit test form | Edit user class modal submit inside SwarmUserClassPicker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| message | ZeroMQ RPC layer | Updated User class configuration synced to connected workers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | Start and edit test form | edited user class weight, fixed_count, host, or tasks | attiva | locust/webui/src/components/SwarmForm/SwarmUserClassPicker.tsx:92 | const handleEditUser = (updatedUser: ISwarmUser) => { |
| 2 | Start and edit test form | RTK Query API client and Redux store | updateUserSettings mutation payload | chiama | locust/webui/src/components/SwarmForm/SwarmUserClassPicker.tsx:100 | updateUserSettings({ ...updatedUser, userClassName: userToEdit.userClassName }); |
| 3 | RTK Query API client and Redux store | Swarm control routes | POST /user JSON settings | chiama | locust/webui/src/redux/api/swarm.ts:60 | url: 'user', |
| 4 | Swarm control routes | Local and distributed runners | in-memory User class attribute updates | chiama | locust/web.py:615 | self.environment.update_user_class(user_settings) |
| 5 | Local and distributed runners | ZeroMQ RPC layer | update_user_class broadcast message to workers | trasferisce | locust/env.py:213 | self.runner.send_message("update_user_class", user_settings) |

### Executing HTTP load traffic and recording metrics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, tecnico |
| nodes | Virtual user and task engine, HTTP and FastHTTP clients, HTTP target system, Local and distributed runners, Statistics and report engine, Request statistics, Exception records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Virtual user and task engine | Running User greenlet executing scheduled tasks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external request | HTTP target system | Load-test HTTP requests delivered to target system |
| state change | Request statistics | Latency, throughput, and failure counters updated |
| state change | Exception records | Uncaught task exceptions captured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Virtual user and task engine | HTTP and FastHTTP clients | task HTTP call parameters | chiama | locust/user/users.py:3 | from locust.clients import HttpSession, RestResponseContextManager |
| 2 | HTTP and FastHTTP clients | HTTP target system | HTTP/HTTPS load request | chiama | locust/clients.py:248 | return super().request(method, url, **kwargs) |
| 3 | HTTP and FastHTTP clients | Local and distributed runners | request event with latency, payload length, and exception | chiama | locust/clients.py:235 | response, request_event=self.request_event, request_meta=request_meta |
| 4 | Local and distributed runners | Statistics and report engine | request timing and error event data | chiama | locust/runners.py:128 | self.stats.log_request(request_type, name, response_time, response_length) |
| 5 | Statistics and report engine | Request statistics | incremented request count, response-time bucket, and failure entry | scrive | locust/stats.py:243 | self.entries[(name, method)].log(response_time, content_length) |
| 6 | Virtual user and task engine | Local and distributed runners | uncaught task exception and traceback | chiama | locust/user/users.py:178 | self.environment.events.user_error.fire(user_instance=self, exception=e, tb=e.__traceback__) |
| 7 | Local and distributed runners | Exception records | deduplicated exception traceback entry | scrive | locust/runners.py:426 | row = self.exceptions.setdefault(key, {"count": 0, "msg": msg, "traceback": formatted_tb, "nodes": set()}) |

### Headless load test execution and shutdown outputs

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Load test engineer, CLI and configuration loader, Local and distributed runners, Virtual user and task engine, Request statistics, Stats history sampler, HTML report file, CSV and JSON statistics files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI and configuration loader | locust --headless run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Virtual user and task engine | Virtual users executed for configured run time and shut down |
| shown value | Stats history sampler | Periodic statistics tables printed to console |
| state change | HTML report file | Standalone HTML report saved to --html path |
| state change | CSV and JSON statistics files | Final JSON stats saved to --json-file path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | CLI and configuration loader | --headless, -u, -r, -t, --html, and --json-file flags | attiva | locust/main.py:589 | if options.headless: |
| 2 | CLI and configuration loader | Local and distributed runners | automatic runner start and run-time stop timer | chiama | locust/main.py:577 | gevent.spawn(runner.start, options.num_users, options.spawn_rate) |
| 3 | Local and distributed runners | Virtual user and task engine | spawned virtual users for headless test | attiva | locust/runners.py:231 | new_user.start(self.user_greenlets) |
| 4 | Request statistics | Stats history sampler | periodic live stats read for console table printing | legge | locust/main.py:530 | stats_printer_greenlet = gevent.spawn(stats.stats_printer(runner.stats)) |
| 5 | Request statistics | CLI and configuration loader | final summary statistics on shutdown | legge | locust/main.py:665 | stats.print_stats(runner.stats, current=False) |
| 6 | CLI and configuration loader | HTML report file | rendered standalone HTML report written to disk | scrive | locust/main.py:685 | file.write(html_report) |
| 7 | CLI and configuration loader | CSV and JSON statistics files | final JSON statistics file written to disk | scrive | locust/main.py:663 | stats.save_stats_json(runner.stats, options.json_file) |

### Interactive keyboard user scaling and browser launch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Load test engineer, CLI and configuration loader, Local and distributed runners, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI and configuration loader | Keyboard shortcut input in active Locust terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local and distributed runners | Active virtual user count scaled up or down live |
| shown value | Browser | Web UI opened in a new browser tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | CLI and configuration loader | terminal keypresses w, W, s, S, or Enter | attiva | locust/main.py:596 | input_listener( |
| 2 | CLI and configuration loader | Local and distributed runners | incremented or decremented user count target | chiama | locust/main.py:599 | runner.start(runner.user_count + 1, 100) |
| 3 | CLI and configuration loader | Browser | open Web UI URL in default browser tab | attiva | locust/main.py:618 | webbrowser.open_new_tab(url) |

### Custom LoadTestShape automated ramp-up

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Load shape ticker, Local and distributed runners, Virtual user and task engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Load shape ticker | 1-second polling loop calling LoadTestShape.tick() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Virtual user and task engine | User concurrency dynamically adjusted or stopped when tick returns None |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load shape ticker | Local and distributed runners | tick() target user count, spawn rate, and user classes | chiama | locust/runners.py:376 | self.start(user_count=user_count, spawn_rate=spawn_rate, user_classes=user_classes) |
| 2 | Local and distributed runners | Virtual user and task engine | adjusted user greenlet counts per shape stage | attiva | locust/runners.py:231 | new_user.start(self.user_greenlets) |

### Distributed master-worker registration and locustfile sync

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | CLI and configuration loader, ZeroMQ RPC layer, Local and distributed runners, Locustfile and configuration files, Worker registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI and configuration loader | locust --worker connecting to master on port 5557 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Locustfile and configuration files | Locustfile synced to worker temp file when -f - is used |
| state change | Worker registry | WorkerNode registered and ready in MasterRunner.clients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI and configuration loader | ZeroMQ RPC layer | worker locustfile request over temporary ZeroMQ dealer socket | chiama | locust/argument_parser.py:266 | tempclient.send(Message("locustfile", {"version": version}, client_id)) |
| 2 | ZeroMQ RPC layer | Local and distributed runners | locustfile request routed to MasterRunner.handle_message | trasferisce | locust/runners.py:1055 | case "locustfile": |
| 3 | Locustfile and configuration files | Local and distributed runners | master locustfile source text read from disk | legge | locust/runners.py:1080 | with open(filename, encoding="utf-8") as f: |
| 4 | CLI and configuration loader | Locustfile and configuration files | master-supplied locustfile written to worker temp directory | scrive | locust/argument_parser.py:375 | locustfile.write(file_contents) |
| 5 | Local and distributed runners | ZeroMQ RPC layer | client_ready handshake and ack with assigned worker index | chiama | locust/runners.py:1513 | self.client.send(Message("client_ready", __version__, self.client_id)) |
| 6 | Local and distributed runners | Worker registry | registered WorkerNode record with initial heartbeat liveness | scrive | locust/runners.py:1036 | self.clients[client_id] = WorkerNode(client_id, heartbeat_liveness=HEARTBEAT_LIVENESS) |

### Distributed test dispatch and worker telemetry aggregation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Local and distributed runners, ZeroMQ RPC layer, Worker heartbeat and stats reporter, Worker registry, Request statistics, Log ring buffer, Exception records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Local and distributed runners | MasterRunner.start dispatching users across workers |
| orario | Worker heartbeat and stats reporter | Periodic worker heartbeat, stats_reporter, and logs_reporter loops |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Worker registry | Master tracks worker liveness, CPU, memory, and user counts |
| state change | Request statistics | Aggregated distributed statistics updated on master |
| state change | Log ring buffer | Per-worker logs stored on master |
| state change | Exception records | Worker exceptions aggregated on master |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local and distributed runners | ZeroMQ RPC layer | dispatched spawn jobs with user_classes_count and host | trasferisce | locust/runners.py:807 | Message("spawn", data, worker_node_id), |
| 2 | Worker heartbeat and stats reporter | ZeroMQ RPC layer | periodic worker heartbeat, stats delta, and log batches | trasferisce | locust/runners.py:1336 | "heartbeat", |
| 3 | ZeroMQ RPC layer | Local and distributed runners | worker stats, heartbeat, logs, and exception messages | trasferisce | locust/runners.py:979 | client_id, msg = self.server.recv_from_client() |
| 4 | Local and distributed runners | Worker registry | updated worker state, user counts, CPU, and memory usage | scrive | locust/runners.py:1125 | c.cpu_usage = msg.data["current_cpu_usage"] |
| 5 | Local and distributed runners | Request statistics | merged worker request and error metrics via worker_report event | scrive | locust/runners.py:1139 | self.environment.events.worker_report.fire(client_id=msg.node_id, data=msg.data) |
| 6 | Local and distributed runners | Log ring buffer | worker log lines stored in environment.worker_logs | scrive | locust/runners.py:1157 | self.environment.update_worker_logs(msg.data) |
| 7 | Local and distributed runners | Exception records | remote worker exception traceback logged on master | scrive | locust/runners.py:1176 | self.log_exception(msg.node_id, msg.data["msg"], msg.data["traceback"]) |

### Live Web UI dashboard polling and monitoring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Statistics and charts dashboard, Failures and exceptions tabs, Current ratio and workers tabs, RTK Query API client and Redux store, Statistics and report routes, Swarm control routes, Request statistics, Exception records, Worker registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Statistics and charts dashboard | useFetchStats and useFetchWorkerCount polling intervals |
| orario | Failures and exceptions tabs | useFetchExceptions polling while test is active |
| orario | Current ratio and workers tabs | useFetchTasks polling while test is active |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Statistics and report routes | Live stats, failures, exceptions, task ratios, and worker metrics returned to browser |
| shown value | Swarm control routes | Connected worker count returned to enable distributed start form |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Statistics and charts dashboard | RTK Query API client and Redux store | 2-second polling triggers for stats and worker count | chiama | locust/webui/src/pages/Dashboard.tsx:25 | useFetchStats(); |
| 2 | Failures and exceptions tabs | RTK Query API client and Redux store | exceptions query fetch trigger | chiama | locust/webui/src/hooks/useFetchExceptions.ts:10 | const { data: exceptionsData, refetch: refetchExceptions } = useGetExceptionsQuery(); |
| 3 | Current ratio and workers tabs | RTK Query API client and Redux store | task ratio query fetch trigger | chiama | locust/webui/src/hooks/useFetchTasks.ts:10 | const { data: tasksData, refetch: refetchTasks } = useGetTasksQuery(); |
| 4 | RTK Query API client and Redux store | Statistics and report routes | GET /stats/requests, GET /exceptions, and GET /tasks | chiama | locust/webui/src/redux/api/swarm.ts:29 | query: () => 'stats/requests', |
| 5 | RTK Query API client and Redux store | Swarm control routes | GET /worker-count polling request | chiama | locust/webui/src/redux/api/swarm.ts:46 | query: () => 'worker-count', |
| 6 | Request statistics | Statistics and report routes | serialized stats entries, percentiles, RPS, and errors | legge | locust/web.py:504 | stat.to_dict() for stat in itertools.islice(stats.sort_stats(environment.runner.stats.entries), 500) |
| 7 | Exception records | Statistics and report routes | formatted exception counts, messages, tracebacks, and nodes | legge | locust/web.py:559 | for row in (environment.runner.exceptions.values() if environment.runner is not None else []) |
| 8 | Worker registry | Statistics and report routes | connected worker state, user count, CPU, and memory list | legge | locust/web.py:536 | for worker in environment.runner.clients.values() |
| 9 | Worker registry | Swarm control routes | connected worker count integer | legge | locust/web.py:623 | "worker_count": self.environment.runner.worker_count |

### Live master and worker log inspection

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, tecnico |
| nodes | Log viewer tab, RTK Query API client and Redux store, Statistics and report routes, Log ring buffer, Theme and notification markers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Log viewer tab | useLogViewer 5-second polling interval and tab selection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Statistics and report routes | Master and worker logs streamed as JSON to LogViewer |
| state change | Theme and notification markers | Read marker updated in localStorage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Log viewer tab | RTK Query API client and Redux store | 5-second log polling trigger | chiama | locust/webui/src/components/LogViewer/useLogViewer.ts:18 | const { data, refetch: refetchLogs } = useGetLogsQuery(); |
| 2 | RTK Query API client and Redux store | Statistics and report routes | GET /logs request | chiama | locust/webui/src/redux/api/swarm.ts:42 | query: () => 'logs', |
| 3 | Log ring buffer | Statistics and report routes | master log deque and per-worker log lists | legge | locust/web.py:595 | return jsonify({"master": get_logs(), "workers": self.environment.worker_logs}) |
| 4 | Log viewer tab | Theme and notification markers | seen log count saved for unread warning/error badge | scrive | locust/webui/src/components/LogViewer/WorkerLogs.tsx:20 | localStorage[workerId] = logs.length; |

### Downloading CSV statistics and standalone HTML report

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Load test engineer, Download data tab, Statistics and report routes, Statistics and report engine, Request statistics, CSV and JSON statistics files, Standalone HTML report page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Download data tab | CSV and Download Report links in Reports component |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Standalone HTML report page | Standalone interactive HTML report rendered or downloaded |
| shown value | Statistics and report routes | CSV attachments downloaded to browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | Download data tab | click on CSV or HTML report download link | attiva | locust/webui/src/components/Reports/Reports.tsx:18 | <Link href='./stats/requests/csv'>Download requests CSV</Link> |
| 2 | Download data tab | Statistics and report routes | GET /stats/requests/csv, /stats/failures/csv, /exceptions/csv, /stats/requests_full_history/csv, or /stats/report | chiama | locust/webui/src/components/Reports/Reports.tsx:35 | href={`./stats/report?theme=${isDarkMode ? THEME_MODE.DARK : THEME_MODE.LIGHT}`} |
| 3 | Statistics and report routes | Statistics and report engine | CSV serialization or HTML report rendering request | chiama | locust/web.py:396 | res = get_html_report( |
| 4 | Request statistics | Statistics and report engine | request entries, percentiles, errors, history, and task ratios | legge | locust/html.py:58 | requests_statistics = list(chain(stats.sort_stats(request_stats.entries), [request_stats.total])) |
| 5 | CSV and JSON statistics files | Statistics and report routes | full stats history CSV file streamed from disk | legge | locust/web.py:455 | return send_file( |
| 6 | Statistics and report engine | Standalone HTML report page | self-contained report.html with embedded template_args JSON | trasferisce | locust/html.py:81 | return render_template_from( |

### Continuous CSV, JSON, and per-request disk export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Request statistics, CSV stats writer loop, Statistics and report engine, CSV and JSON statistics files, Logging subsystem, Log output file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CSV stats writer loop | Periodic StatsCSVFileWriter.stats_writer loop when --csv is set |
| cambio di un dato | Statistics and report engine | CsvRequestLogger._on_request event listener |
| avvio di un processo | Logging subsystem | Python logging FileHandler when --logfile is set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | CSV and JSON statistics files | Aggregated and per-request CSV files persisted on disk |
| state change | Log output file | Log lines written to disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request statistics | CSV stats writer loop | periodic snapshot of entries, history, failures, and exceptions | legge | locust/stats.py:1176 | self._write_data_rows(now) |
| 2 | CSV stats writer loop | CSV and JSON statistics files | flushed _stats.csv, _stats_history.csv, _failures.csv, and _exceptions.csv rows | scrive | locust/stats.py:1179 | self.requests_flush() |
| 3 | Statistics and report engine | CSV and JSON statistics files | per-request CSV rows via CsvRequestLogger on each request event | scrive | locust/contrib/csv_request_logger.py:168 | self._writer.writerow( |
| 4 | Logging subsystem | Log output file | formatted log records written to --logfile path | scrive | locust/log.py:72 | "class": "logging.FileHandler" |

### UI theme persistence and unread notification state

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Load test engineer, Statistics and charts dashboard, Theme and notification markers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Statistics and charts dashboard | DarkLightToggle icon button in navbar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme and notification markers | Preferred dark or light theme persisted across browser reloads |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | Statistics and charts dashboard | click on dark/light theme toggle | attiva | locust/webui/src/components/Layout/Navbar/DarkLightToggle.tsx:21 | localStorage.theme = !isDarkMode ? THEME_MODE.DARK : THEME_MODE.LIGHT; |
| 2 | Statistics and charts dashboard | Theme and notification markers | updated theme mode persisted to browser localStorage | scrive | locust/webui/src/components/Layout/Navbar/DarkLightToggle.tsx:21 | localStorage.theme = !isDarkMode ? THEME_MODE.DARK : THEME_MODE.LIGHT; |
| 3 | Theme and notification markers | Statistics and charts dashboard | stored theme preference read on page load | legge | locust/webui/src/constants/theme.ts:9 | localStorage.theme === THEME_MODE.DARK \|\| |

### Non-HTTP protocol load testing via contrib clients

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Virtual user and task engine, Protocol contrib clients, Postgres target database, MongoDB target database, Milvus vector database, Qdrant vector database, MQTT target broker, DNS target resolver, Socket.io target server, OpenAI API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Virtual user and task engine | Running contrib User subclass greenlets |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external request | Postgres target database | Load queries sent to target PostgreSQL |
| external request | MongoDB target database | Load operations sent to target MongoDB |
| external request | Milvus vector database | Vector load sent to target Milvus |
| external request | Qdrant vector database | Vector load sent to target Qdrant |
| external message | MQTT target broker | MQTT messages published to target broker |
| external request | DNS target resolver | DNS queries sent to target resolver |
| external message | Socket.io target server | Socket.IO frames sent to target server |
| external request | OpenAI API | LLM API requests sent and output tokens recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Virtual user and task engine | Protocol contrib clients | custom User subclass task invocations | chiama | locust/contrib/postgres.py:37 | class PostgresUser(User): |
| 2 | Protocol contrib clients | Postgres target database | SQL queries via psycopg connection | chiama | locust/contrib/postgres.py:10 | self.connection = psycopg.connect(conn_string, autocommit=True) |
| 3 | Protocol contrib clients | MongoDB target database | MongoDB CRUD operations via pymongo | chiama | locust/contrib/mongodb.py:9 | class MongoDBClient(MongoClient): |
| 4 | Protocol contrib clients | Milvus vector database | gRPC vector search and insert calls via pymilvus | chiama | locust/contrib/milvus.py:73 | self.client = MilvusClient( |
| 5 | Protocol contrib clients | Qdrant vector database | vector search and upsert calls via qdrant-client | chiama | locust/contrib/qdrant.py:19 | self.client = QdrantClient( |
| 6 | Protocol contrib clients | MQTT target broker | MQTT publish and subscribe frames via paho-mqtt | chiama | locust/contrib/mqtt.py:110 | super().__init__(*args, client_id=client_id, protocol=protocol, **kwargs) |
| 7 | Protocol contrib clients | DNS target resolver | UDP/TCP DNS queries via dnspython | chiama | locust/contrib/dns.py:17 | func = getattr(dns.query, function_name) |
| 8 | Protocol contrib clients | Socket.io target server | Socket.IO connection and event messages | chiama | locust/contrib/socketio.py:20 | super().connect(*args, **kwargs) |
| 9 | Protocol contrib clients | OpenAI API | HTTPS LLM requests authenticated with OPENAI_API_KEY | chiama | locust/contrib/oai.py:47 | super().__init__( |

### OpenTelemetry traces, metrics, and logs export

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, tecnico |
| nodes | CLI and configuration loader, OpenTelemetry exporter, HTTP and FastHTTP clients, Logging subsystem, OpenTelemetry Collector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI and configuration loader | locust --otel startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | OpenTelemetry Collector | Batched OTLP spans, metrics, and logs exported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI and configuration loader | OpenTelemetry exporter | --otel flag, locustfile name, and profile resource metadata | attiva | locust/main.py:192 | if setup_opentelemetry(options.locustfile, options.profile): |
| 2 | HTTP and FastHTTP clients | OpenTelemetry exporter | auto-instrumented requests/urllib3 spans and request duration events | trasferisce | locust/opentelemetry.py:272 | RequestsInstrumentor().instrument(request_hook=request_hook) |
| 3 | Logging subsystem | OpenTelemetry exporter | Python log records bridged via OpenTelemetry LoggingHandler | trasferisce | locust/opentelemetry.py:248 | otel_handler = LoggingHandler(logger_provider=logger_provider) |
| 4 | OpenTelemetry exporter | OpenTelemetry Collector | OTLP gRPC or HTTP/protobuf traces, duration histograms, user gauges, and logs | trasferisce | locust/opentelemetry.py:134 | tracer_provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter())) |

### Pytest-based locustfile execution and single-user debugging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Load test engineer, Pytest locustfile plugin, Single-user debugger, Virtual user and task engine, HTTP and FastHTTP clients, HTTP target system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Pytest locustfile plugin | pytest or locust -f test_pytest.py invocation |
| comando | Single-user debugger | Direct Python execution calling locust.run_single_user() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external request | HTTP target system | Single-user or pytest fixture HTTP calls sent to target system |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load test engineer | Pytest locustfile plugin | pytest-style test functions and --host option | attiva | locust/main.py:146 | user_classes = load_locustfile_pytest(_locustfile) |
| 2 | Pytest locustfile plugin | HTTP and FastHTTP clients | session and fastsession fixture instances | chiama | pytest_locust/plugin.py:29 | s = HttpSession( |
| 3 | Load test engineer | Single-user debugger | run_single_user(MyUser) call from Python script or IDE debugger | attiva | locust/debug.py:106 | def run_single_user( |
| 4 | Single-user debugger | Virtual user and task engine | single in-process User instance execution with PrintListener | chiama | locust/debug.py:165 | user.run() |
| 5 | Virtual user and task engine | HTTP and FastHTTP clients | debug user HTTP requests | chiama | locust/user/users.py:3 | from locust.clients import HttpSession, RestResponseContextManager |
| 6 | HTTP and FastHTTP clients | HTTP target system | HTTP request executed under pytest or debugger | chiama | locust/clients.py:248 | return super().request(method, url, **kwargs) |

### CI build, Web UI bundling, containerization, and release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub Actions, CI and packaging pipeline, Web UI, Docker Hub, PyPI, npm registry, Read The Docs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | Push to master, PR, or version tag triggering .github/workflows/tests.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web UI | Compiled Web UI assets bundled into Python wheel and sdist |
| external message | Docker Hub | Published base and OTel container images |
| external message | PyPI | Published locust Python package |
| external message | npm registry | Prepared locust-ui npm library release |
| external message | Read The Docs | Hosted Sphinx HTML documentation built and published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub Actions | push to master, pull request, or release tag | attiva | .github/workflows/tests.yml:3 | on: |
| 2 | GitHub Actions | CI and packaging pipeline | uv build, Hatch test matrix, Yarn build/test, and Docker buildx jobs | attiva | .github/workflows/tests.yml:77 | run: uv build |
| 3 | CI and packaging pipeline | Web UI | Hatch BuildFrontend hook running yarn install and yarn build into locust/webui/dist | chiama | hatch_build.py:16 | subprocess.check_output("yarn build", cwd="locust/webui", shell=True, stderr=subprocess.STDOUT) |
| 4 | CI and packaging pipeline | Docker Hub | multi-arch locustio/locust and locustio/locust-otel container images | trasferisce | .github/workflows/tests.yml:442 | uses: docker/build-push-action@v7 |
| 5 | CI and packaging pipeline | PyPI | locust wheel and sdist packages | trasferisce | .github/workflows/tests.yml:519 | uses: pypa/gh-action-pypi-publish@release/v1 |
| 6 | CI and packaging pipeline | npm registry | Yarn npm registry authentication config for locust-ui (npm publish steps commented out) | chiama | .github/workflows/tests.yml:547 | - name: yarn config |
| 7 | Maintainer | Read The Docs | Sphinx documentation source triggered on Git push | attiva | .readthedocs.yaml:16 | configuration: docs/conf.py |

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
| python-project | . | pyproject.toml |
| npm-package | . | package.json |
| npm-package | locust/webui | locust/webui/package.json |
| python-project | examples/azure | examples/azure/requirements.txt |
| terraform-module | examples/terraform/aws | examples/terraform/aws/main.tf |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| locust | web | . | uv | pyproject.toml | uv.lock | python, shell, dockerfile, yaml, toml, json, makefile, ini | `[{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml"}, {"tool": "python", "version": "py311", "declared_in": "pyproject.toml"}, {"tool": "python", "version": "3.11", "declared_in": "pyproject.toml"}, {"tool": "python", "version": "3.14-slim", "declared_in": "Dockerfile"}, {"tool": "python", "version": "3.14-slim", "declared_in": "Dockerfile.ci"}, {"tool": "python", "version": "3.12", "declared_in": ".readthedocs.yaml"}, {"tool": "uv", "version": "0.13.7", "declared_in": ".github/workflows/tests.yml"}, {"tool": "uv", "version": "0.13.7", "declared_in": "Dockerfile"}]` | python, uv, hatch, hatchling, hatch-vcs, flask, werkzeug, jinja2, flask-login, flask-cors, gevent, geventhttpclient, requests, urllib3, pyzmq, msgpack, configargparse, psutil, python-socketio, python-engineio, pytest, pyquery, cryptography, opentelemetry, pymilvus, paho-mqtt, dnspython, qdrant-client, psycopg, pymongo, openai, httpx, ruff, mypy, typos, sphinx, docker, docker-compose, make | `{"command": "locust", "declared_in": "Dockerfile:52", "port": 8089}` | `{"command": "pytest -vv locust/test", "declared_in": "Makefile:2", "runner": "pytest"}` | yes | Python load-testing framework: the locust command runs user scenarios written in Python, distributed over master and workers, with a Flask web UI on port 8089. |
| locust-ui | web | locust/webui | yarn | locust/webui/package.json | locust/webui/yarn.lock | typescript, javascript, html, json, yaml | `[{"tool": "node", "version": ">=22.12.0", "declared_in": "locust/webui/package.json"}, {"tool": "node", "version": "22.x", "declared_in": ".github/workflows/tests.yml"}, {"tool": "node", "version": "22.0.0-alpine", "declared_in": "Dockerfile"}, {"tool": "yarn", "version": "4.12.0", "declared_in": "locust/webui/package.json"}, {"tool": "yarn", "version": "4.12.0", "declared_in": "locust/webui/.yarnrc.yml"}]` | typescript, react, react-dom, redux-toolkit, react-redux, rtk-query, mui, emotion, echarts, vite, rollup, swc, terser, vitest, testing-library, jsdom, msw, eslint, prettier, yarn | `{"command": "yarn dev", "declared_in": "locust/webui/package.json:18", "port": 4000}` | `{"command": "yarn test", "declared_in": "locust/webui/package.json:30", "runner": "vitest"}` | yes | React, Redux and Material UI web interface of Locust, also built as an npm library and as the standalone HTML report. |
|  | example | examples/azure | pip | examples/azure/requirements.txt |  | yaml |  | python, pip, locust, grpc, protobuf, psycopg, azure-load-testing |  |  | no | Example Azure Load Testing configurations that run Locust scenarios against gRPC and PostgreSQL. |
|  | example | examples/terraform/aws | terraform | examples/terraform/aws/main.tf |  | hcl, python |  | terraform, aws, locust |  |  | no | Example Terraform configuration that provisions a distributed Locust master and workers on AWS. |

## 7. Edges between modules

| kind | from | to | declared_in | note |
| --- | --- | --- | --- | --- |
| build-artifact | locust | locust-ui | hatch_build.py:16 | Hatchling BuildFrontend hook runs yarn install and yarn build in locust/webui during sdist packaging unless SKIP_PRE_BUILD is set. |
| static-assets | locust | locust-ui | locust/html.py:13 | WebUI and get_html_report render compiled Jinja2 templates and serve static bundles from locust/webui/dist. |
| http-api | locust-ui | locust | locust/webui/src/redux/api/swarm.ts:24 | RTK Query API client and Reports links call the Flask HTTP endpoints served by locust/web.py. |
| dependency | examples/azure | locust | examples/azure/requirements.txt:1 |  |

## 8. External services and projects

| name | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- |
| HTTP target system | servizio o API | locust/clients.py:248, locust/contrib/fasthttp.py:112 | locust/clients.py::HttpSession, locust/contrib/fasthttp.py::FastHttpSession |  |
|  | database | locust/contrib/postgres.py:5, pyproject.toml:118 | locust/contrib/postgres.py::PostgresClient, locust/contrib/postgres.py::PostgresUser | postgresql |
|  | database | locust/contrib/mongodb.py:5, pyproject.toml:134 | locust/contrib/mongodb.py::MongoDBClient, locust/contrib/mongodb.py::MongoDBUser | mongodb |
|  | database | locust/contrib/milvus.py:14, pyproject.toml:58 | locust/contrib/milvus.py::MilvusV2Client, locust/contrib/milvus.py::MilvusUser | milvus |
|  | database | locust/contrib/qdrant.py:6, pyproject.toml:68 | locust/contrib/qdrant.py::QdrantLocustClient, locust/contrib/qdrant.py::QdrantUser | qdrant |
| MQTT target broker | coda | locust/contrib/mqtt.py:12, pyproject.toml:59 | locust/contrib/mqtt.py::MqttClient, locust/contrib/mqtt.py::MqttUser |  |
| DNS target resolver | servizio o API | locust/contrib/dns.py:7, pyproject.toml:60 | locust/contrib/dns.py::DNSClient, locust/contrib/dns.py::DNSUser |  |
|  | servizio o API | locust/contrib/socketio.py:7, pyproject.toml:49 | locust/contrib/socketio.py::SocketIOClient, locust/contrib/socketio.py::SocketIOUser | socketio |
|  | servizio o API | locust/contrib/oai.py:11 | locust/contrib/oai.py::OpenAIClient, locust/contrib/oai.py::OpenAIUser | openai |
|  | servizio o API | locust/opentelemetry.py:120, pyproject.toml:61 | locust/opentelemetry.py::setup_opentelemetry | otel-collector |
| Remote locustfile HTTP server | servizio o API | locust/argument_parser.py:194 | locust/argument_parser.py::download_locustfile_from_url |  |
|  | servizio o API | .github/workflows/tests.yml:1 | .github/workflows/tests.yml, .github/workflows/stale.yml | github.actions |
|  | servizio o API | .github/workflows/tests.yml:426, .github/workflows/tests.yml:469 | .github/workflows/tests.yml | docker-hub |
| PyPI | servizio o API | .github/workflows/tests.yml:519, Makefile:25 | .github/workflows/tests.yml, Makefile |  |
|  | servizio o API | .github/workflows/tests.yml:547 | .github/workflows/tests.yml | npm |
|  | servizio o API | .readthedocs.yaml:15 | .readthedocs.yaml | readthedocs |

## 9. Entry points

### route

| module | method | path | handler | at | auth |
| --- | --- | --- | --- | --- | --- |
| locust | GET | /assets/<path:path> | locust/web.py::send_assets | locust/web.py:196 |  |
| locust | GET | / | locust/web.py::index | locust/web.py:206 | optional Flask-Login (--web-login) |
| locust | POST | /swarm | locust/web.py::swarm | locust/web.py:221 | optional Flask-Login (--web-login) |
| locust | POST | /stop | locust/web.py::stop | locust/web.py:372 | optional Flask-Login (--web-login) |
| locust | POST | /stats/reset | locust/web.py::reset_stats | locust/web.py:383 | optional Flask-Login (--web-login) |
| locust | GET | /stats/report | locust/web.py::stats_report | locust/web.py:392 | optional Flask-Login (--web-login) |
| locust | GET | /stats/requests/csv | locust/web.py::request_stats_csv | locust/web.py:438 | optional Flask-Login (--web-login) |
| locust | GET | /stats/requests_full_history/csv | locust/web.py::request_stats_full_history_csv | locust/web.py:446 | optional Flask-Login (--web-login) |
| locust | GET | /stats/failures/csv | locust/web.py::failures_stats_csv | locust/web.py:468 | optional Flask-Login (--web-login) |
| locust | GET | /stats/requests | locust/web.py::request_stats | locust/web.py:476 | optional Flask-Login (--web-login) |
| locust | GET | /exceptions | locust/web.py::exceptions | locust/web.py:547 | optional Flask-Login (--web-login) |
| locust | GET | /exceptions/csv | locust/web.py::exceptions_csv | locust/web.py:564 | optional Flask-Login (--web-login) |
| locust | GET | /tasks | locust/web.py::tasks | locust/web.py:572 | optional Flask-Login (--web-login) |
| locust | GET | /logs | locust/web.py::logs | locust/web.py:592 | optional Flask-Login (--web-login) |
| locust | GET | /login | locust/web.py::login | locust/web.py:597 |  |
| locust | POST | /user | locust/web.py::update_user | locust/web.py:609 | optional Flask-Login (--web-login) |
| locust | GET | /worker-count | locust/web.py::get_worker_count | locust/web.py:619 | optional Flask-Login (--web-login) |

### page

| module | template | route | rendered_by | at |
| --- | --- | --- | --- | --- |
| locust-ui | locust/webui/index.html | / | locust/web.py::index | locust/webui/index.html:16 |
| locust-ui | locust/webui/auth.html | /login | locust/web.py::login | locust/webui/auth.html:16 |
| locust-ui | locust/webui/report.html | /stats/report | locust/html.py::get_html_report | locust/webui/report.html:18 |
| locust-ui | locust/webui/dev.html | /dev.html |  | locust/webui/dev.html:17 |
| locust-ui | locust/webui/src/pages/Dashboard.tsx | / |  | locust/webui/src/pages/Dashboard.tsx:24 |
| locust-ui | locust/webui/src/pages/Auth.tsx | /login |  | locust/webui/src/pages/Auth.tsx:12 |
| locust-ui | locust/webui/src/pages/HtmlReport.tsx | /stats/report |  | locust/webui/src/pages/HtmlReport.tsx:33 |

### main

| module | symbol | at |
| --- | --- | --- |
| locust | locust/main.py::main | pyproject.toml:138 |
| locust | locust/__main__.py::main | locust/__main__.py:3 |
| locust | locust/debug.py::run_single_user | locust/debug.py:106 |
| locust | hatch_build.py::BuildFrontend | hatch_build.py:8 |
| locust-ui | locust/webui/src/index.tsx | locust/webui/index.html:18 |
| locust-ui | locust/webui/src/HtmlReport.tsx | locust/webui/report.html:22 |
| locust-ui | locust/webui/src/lib.tsx | locust/webui/vite.lib.config.ts:30 |

### plugin

| module | symbol | at |
| --- | --- | --- |
| locust | pytest_locust/plugin.py::pytest_configure | pyproject.toml:299 |

### scheduled

| module | symbol | at |
| --- | --- | --- |
| locust | locust/stats.py::stats_history | locust/main.py:533 |
| locust | locust/stats.py::stats_printer | locust/main.py:530 |
| locust | locust/stats.py::StatsCSVFileWriter.stats_writer | locust/main.py:587 |
| locust | locust/runners.py::Runner.monitor_cpu_and_memory | locust/runners.py:114 |
| locust | locust/runners.py::Runner.shape_worker | locust/runners.py:337 |
| locust | locust/runners.py::MasterRunner.heartbeat_worker | locust/runners.py:694 |
| locust | locust/runners.py::WorkerRunner.heartbeat | locust/runners.py:1260 |
| locust | locust/runners.py::WorkerRunner.heartbeat_timeout_checker | locust/runners.py:1261 |
| locust | locust/runners.py::WorkerRunner.stats_reporter | locust/runners.py:1262 |
| locust | locust/runners.py::WorkerRunner.logs_reporter | locust/runners.py:1263 |

### event

| module | symbol | at |
| --- | --- | --- |
| locust | locust/runners.py::MasterRunner.handle_message | locust/runners.py:1018 |
| locust | locust/runners.py::WorkerRunner.handle_message | locust/runners.py:1375 |
| locust | locust/event.py::EventHook | locust/event.py:14 |

### test

| module | at |
| --- | --- |
| locust | locust/test/test_main.py |
| locust | locust/test/test_web.py |
| locust | locust/test/test_runners.py |
| locust | locust/test/test_stats.py |
| locust | locust/test/test_zmqrpc.py |
| locust | locust/test/test_opentelemetry.py |
| locust | examples/test_pytest.py |
| locust-ui | locust/webui/src/App.test.tsx |
| locust-ui | locust/webui/src/pages/tests/Dashboard.test.tsx |
| locust-ui | locust/webui/src/pages/tests/Auth.test.tsx |
| locust-ui | locust/webui/src/pages/tests/HtmlReport.test.tsx |
| locust-ui | locust/webui/src/components/SwarmForm/tests/SwarmForm.test.tsx |
| locust-ui | locust/webui/src/components/Reports/Reports.test.tsx |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| locust-ui | GET | /stats/requests | locust/webui/src/redux/api/swarm.ts:29 | locust/web.py::request_stats |
| locust-ui | GET | /stats/requests | locust/webui/src/hooks/useFetchStats.ts:22 | locust/web.py::request_stats |
| locust-ui | GET | /tasks | locust/webui/src/redux/api/swarm.ts:34 | locust/web.py::tasks |
| locust-ui | GET | /tasks | locust/webui/src/hooks/useFetchTasks.ts:10 | locust/web.py::tasks |
| locust-ui | GET | /exceptions | locust/webui/src/redux/api/swarm.ts:38 | locust/web.py::exceptions |
| locust-ui | GET | /exceptions | locust/webui/src/hooks/useFetchExceptions.ts:10 | locust/web.py::exceptions |
| locust-ui | GET | /logs | locust/webui/src/redux/api/swarm.ts:42 | locust/web.py::logs |
| locust-ui | GET | /logs | locust/webui/src/components/LogViewer/useLogViewer.ts:18 | locust/web.py::logs |
| locust-ui | GET | /worker-count | locust/webui/src/redux/api/swarm.ts:46 | locust/web.py::get_worker_count |
| locust-ui | GET | /worker-count | locust/webui/src/hooks/useFetchWorkerCount.ts:12 | locust/web.py::get_worker_count |
| locust-ui | POST | /swarm | locust/webui/src/redux/api/swarm.ts:52 | locust/web.py::swarm |
| locust-ui | POST | /swarm | locust/webui/src/components/SwarmForm/SwarmForm.tsx:145 | locust/web.py::swarm |
| locust-ui | POST | /user | locust/webui/src/redux/api/swarm.ts:60 | locust/web.py::update_user |
| locust-ui | POST | /user | locust/webui/src/components/SwarmForm/SwarmUserClassPicker.tsx:100 | locust/web.py::update_user |
| locust-ui | POST | /stats/reset | locust/webui/src/redux/api/swarm.ts:67 | locust/web.py::reset_stats |
| locust-ui | POST | /stats/reset | locust/webui/src/components/StateButtons/ResetButton.tsx:9 | locust/web.py::reset_stats |
| locust-ui | POST | /stop | locust/webui/src/redux/api/swarm.ts:71 | locust/web.py::stop |
| locust-ui | POST | /stop | locust/webui/src/components/StateButtons/StopButton.tsx:16 | locust/web.py::stop |
| locust-ui | GET | /stats/requests/csv | locust/webui/src/components/Reports/Reports.tsx:18 | locust/web.py::request_stats_csv |
| locust-ui | GET | /stats/requests_full_history/csv | locust/webui/src/components/Reports/Reports.tsx:22 | locust/web.py::request_stats_full_history_csv |
| locust-ui | GET | /stats/failures/csv | locust/webui/src/components/Reports/Reports.tsx:28 | locust/web.py::failures_stats_csv |
| locust-ui | GET | /exceptions/csv | locust/webui/src/components/Reports/Reports.tsx:31 | locust/web.py::exceptions_csv |
| locust-ui | GET | /stats/report | locust/webui/src/components/Reports/Reports.tsx:35 | locust/web.py::stats_report |
| locust-ui | GET | /stats/report | locust/webui/src/pages/HtmlReport.tsx:70 | locust/web.py::stats_report |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| HTTP target system | HTTP/HTTPS load request sent via requests.Session | locust/clients.py:248 |
| HTTP target system | High-throughput HTTP/HTTPS load request via geventhttpclient | locust/contrib/fasthttp.py:112 |
| postgresql | PostgreSQL connection and SQL execution via psycopg | locust/contrib/postgres.py:10 |
| mongodb | MongoDB client operations via pymongo | locust/contrib/mongodb.py:11 |
| milvus | Milvus vector operations via pymilvus MilvusClient | locust/contrib/milvus.py:73 |
| qdrant | Qdrant vector operations via QdrantClient | locust/contrib/qdrant.py:19 |
| MQTT target broker | MQTT broker connection and publish/subscribe via paho-mqtt | locust/contrib/mqtt.py:110 |
| DNS target resolver | DNS query execution via dnspython | locust/contrib/dns.py:17 |
| socketio | Socket.IO connection and event emission via python-socketio | locust/contrib/socketio.py:20 |
| openai | OpenAI SDK requests via instrumented httpx.Client | locust/contrib/oai.py:47 |
| otel-collector | Batched OTLP span export via OTLPSpanExporter | locust/opentelemetry.py:134 |
| otel-collector | Periodic OTLP metrics export via OTLPMetricExporter | locust/opentelemetry.py:179 |
| otel-collector | Batched OTLP log export via OTLPLogExporter | locust/opentelemetry.py:234 |
| Remote locustfile HTTP server | Download remote Python locustfile script over HTTP GET | locust/argument_parser.py:194 |
| docker-hub | Build and push multi-arch locustio/locust container image | .github/workflows/tests.yml:442 |
| docker-hub | Build and push multi-arch locustio/locust-otel container image | .github/workflows/tests.yml:485 |
| PyPI | Publish wheel and sdist artifacts to PyPI | .github/workflows/tests.yml:519 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/request_stats | in-memory RequestStats | locust/stats.py:203 | entità | locust/stats.py::RequestStats.log_request, locust/stats.py::RequestStats.log_error, locust/stats.py::RequestStats.reset_all, locust/stats.py::RequestStats.clear_all, locust/stats.py::setup_distributed_stats_event_listeners | locust/web.py::request_stats, locust/html.py::get_html_report, locust/stats.py::StatsCSV.requests_csv, locust/stats.py::StatsCSVFileWriter.stats_writer, locust/stats.py::stats_history, locust/stats.py::print_stats |
| memory/runner_exceptions | in-memory dict | locust/runners.py:115 | entità | locust/runners.py::Runner.log_exception, locust/web.py::reset_stats | locust/web.py::exceptions, locust/html.py::get_html_report, locust/stats.py::StatsCSV.exceptions_csv |
| memory/worker_nodes | in-memory WorkerNodes mapping | locust/runners.py:677 | entità | locust/runners.py::MasterRunner.handle_message, locust/runners.py::MasterRunner.heartbeat_worker | locust/runners.py::MasterRunner.start, locust/web.py::request_stats, locust/web.py::get_worker_count |
| memory/log_buffer | in-memory deque and dict | locust/log.py:18, locust/env.py:109 | entità | locust/log.py::LogReader.emit, locust/env.py::Environment.update_worker_logs | locust/log.py::get_logs, locust/web.py::logs, locust/runners.py::WorkerRunner.logs_reporter |
| filesystem/csv_stats | CSV files on disk | locust/stats.py:1121 | entità | locust/stats.py::StatsCSVFileWriter.stats_writer | locust/web.py::request_stats_full_history_csv |
| filesystem/csv_request_log | per-request CSV file on disk | locust/contrib/csv_request_logger.py:142 | entità | locust/contrib/csv_request_logger.py::CsvRequestLogger._on_request |  |
| filesystem/json_stats | JSON stats file on disk | locust/stats.py:871 | entità | locust/stats.py::save_stats_json |  |
| filesystem/html_report | standalone HTML report file on disk | locust/main.py:684 | entità | locust/main.py::main |  |
| filesystem/config_files | INI/TOML configuration files on disk | locust/argument_parser.py:36 | entità |  | locust/argument_parser.py::LocustConfigParser.parse |
| filesystem/temp_locustfile | temporary Python locustfile on disk | locust/argument_parser.py:208, locust/argument_parser.py:374 | entità | locust/argument_parser.py::download_locustfile_from_url, locust/argument_parser.py::parse_locustfiles_from_master | locust/util/load_locustfile.py::load_locustfile |
| filesystem/log_file | plain-text log file on disk | locust/log.py:72 | entità | locust/log.py::setup_logging |  |
| localStorage/theme | browser localStorage key | locust/webui/src/constants/theme.ts:9 | entità | locust/webui/src/components/Layout/Navbar/DarkLightToggle.tsx | locust/webui/src/constants/theme.ts |
| localStorage/notifications | browser localStorage keys | locust/webui/src/hooks/useNotifications.ts:18 | entità | locust/webui/src/hooks/useNotifications.ts, locust/webui/src/components/LogViewer/WorkerLogs.tsx | locust/webui/src/hooks/useNotifications.ts, locust/webui/src/components/LogViewer/useLogViewer.ts, locust/webui/src/components/LogViewer/WorkerLogs.tsx |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| locust/argument_parser.py:246 | LOCUST_LOCUSTFILE | locust/argument_parser.py:246 |
| locust/argument_parser.py:480 | LOCUST_HOST | locust/argument_parser.py:480 |
| locust/argument_parser.py:543 | LOCUST_WEB_PORT | locust/argument_parser.py:543 |
| locust/argument_parser.py:589 | LOCUST_WEB_LOGIN | locust/argument_parser.py:589 |
| locust/argument_parser.py:596 | LOCUST_TLS_CERT | locust/argument_parser.py:596 |
| locust/argument_parser.py:603 | LOCUST_TLS_KEY | locust/argument_parser.py:603 |
| locust/argument_parser.py:334, locust/argument_parser.py:637 | LOCUST_MODE_MASTER | locust/argument_parser.py:637 |
| locust/argument_parser.py:329, locust/argument_parser.py:693 | LOCUST_MODE_WORKER | locust/argument_parser.py:693 |
| locust/argument_parser.py:339, locust/argument_parser.py:712 | LOCUST_MASTER_NODE_HOST | locust/argument_parser.py:712 |
| locust/argument_parser.py:345, locust/argument_parser.py:721 | LOCUST_MASTER_NODE_PORT | locust/argument_parser.py:721 |
| locust/argument_parser.py:887 | LOCUST_ENABLE_OPENTELEMETRY | locust/argument_parser.py:887 |
| locust/opentelemetry.py:114 | OTEL_EXPORTER_OTLP_PROTOCOL | locust/opentelemetry.py:114, locust/opentelemetry.py:159, locust/opentelemetry.py:214 |
| locust/contrib/oai.py:13 | OPENAI_API_KEY | locust/contrib/oai.py:13 |
| hatch_build.py:12, Dockerfile:22, .readthedocs.yaml:13 | SKIP_PRE_BUILD | hatch_build.py:12 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | shell | runner | scope | also_in | configured_in | targets | note | env | surface | port | port_in | ports | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | locust |  |  | . | uv, venv | ci | dichiarato | .github/workflows/tests.yml:56 | run: uv venv | Creates a virtual environment with uv in the build_package CI job. | `{"tools": [{"name": "python", "at": ".github/workflows/tests.yml:44"}, {"name": "uv", "at": ".github/workflows/tests.yml:48"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | uv, sync | ci | dichiarato | .github/workflows/tests.yml:62 | run: uv sync | Installs Python project dependencies and default groups (build, test, lint) from uv.lock in CI. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}, {"name": "uv.lock", "at": "uv.lock"}], "tools": [{"name": "uv", "at": ".github/workflows/tests.yml:48"}]}` | not measured | `[{"root": ".", "argv": ["uv", "venv"], "declared_in": ".github/workflows/tests.yml:56"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | uv, venv, --python, ${{ matrix.python }} | ci | dichiarato | .github/workflows/tests.yml:252 | run: uv venv --python ${{ matrix.python }} | Creates a matrix-version Python virtual environment for CI test, lint, and docs jobs. | `{"tools": [{"name": "python", "at": ".github/workflows/tests.yml:240"}, {"name": "uv", "at": ".github/workflows/tests.yml:244"}]}` | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | uv, sync, --group, ${{ matrix.group }}, --no-install-package, locust | ci | dichiarato | .github/workflows/tests.yml:256 | run: uv sync --group ${{ matrix.group }} --no-install-package locust | Installs only the matrix dependency group (test, lint, or docs) before running Hatch environments in CI. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}, {"name": "uv.lock", "at": "uv.lock"}], "tools": [{"name": "uv", "at": ".github/workflows/tests.yml:244"}]}` | not measured | `[{"root": ".", "argv": ["uv", "venv", "--python", "${{ matrix.python }}"], "declared_in": ".github/workflows/tests.yml:252"}]` | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | locust |  |  | . | uv, build | ci | dichiarato | .github/workflows/tests.yml:77 | run: uv build | Builds the Python sdist and wheel in CI, triggering hatch_build.py to compile the Web UI into locust/webui/dist. | `{"tools": [{"name": "uv", "at": ".github/workflows/tests.yml:48"}, {"name": "node", "at": ".github/workflows/tests.yml:69"}, {"name": "yarn", "at": ".github/workflows/tests.yml:72"}]}` | not measured | `[{"root": ".", "argv": ["uv", "venv"], "declared_in": ".github/workflows/tests.yml:56"}, {"root": ".", "argv": ["uv", "sync"], "declared_in": ".github/workflows/tests.yml:62"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | locust |  |  | . | yarn, webui:build:lib | ci | dichiarato | .github/workflows/tests.yml:92 | run: yarn webui:build:lib | Builds the reusable locust-ui ES module library bundle in CI. | `{"tools": [{"name": "node", "at": ".github/workflows/tests.yml:69"}, {"name": "yarn", "at": ".github/workflows/tests.yml:72"}]}` | not measured | `[{"root": ".", "argv": ["uv", "build"], "declared_in": ".github/workflows/tests.yml:77"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | uv, run, --group, ${{ matrix.group }}, hatch, run, +py=${{ matrix.python }}, ${{ matrix.env }} | ci | dichiarato | .github/workflows/tests.yml:272 | run: uv run --group ${{ matrix.group }} hatch run +py=${{ matrix.python }} ${{ matrix.env }} | Runs the CI matrix of Python 3.11-3.15 unit tests (test:all), OS integration tests (integration_test_ci:fail_fast, integration_test_ci:test_pytest), docs build, and lint checks via Hatch. | `{"tools": [{"name": "python", "at": ".github/workflows/tests.yml:240"}, {"name": "uv", "at": ".github/workflows/tests.yml:244"}]}` | not measured | `[{"root": ".", "argv": ["uv", "venv", "--python", "${{ matrix.python }}"], "declared_in": ".github/workflows/tests.yml:252"}, {"root": ".", "argv": ["uv", "sync", "--group", "${{ matrix.group }}", "--no-install-package", "locust"], "declared_in": ".github/workflows/tests.yml:256"}]` | yes | pytest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | docker, run, --rm, locustio/locust:${{ github.sha }}-test, --version | ci | dichiarato | .github/workflows/tests.yml:310 | docker run --rm locustio/locust:${{ github.sha }}-test --version | Smoke-tests the built base Locust Docker image by running locust --version. | `{"tools": [{"name": "docker", "at": ".github/workflows/tests.yml:295"}]}` | not measured |  | yes | docker | integration |  |  |  |  |  |  |  |  |  |  |
| builds | locust |  |  | . | docker, build, --build-arg, BASE_IMAGE=locustio/locust:${{ github.sha }}-test, -f, ./Dockerfile.otel, -t, locustio/locust-otel:${{ github.sha }}-test, . | ci | dichiarato | .github/workflows/tests.yml:344 | docker build \ | Builds the OpenTelemetry-enabled locustio/locust-otel Docker image chained from the base image. | `{"env": [{"name": "BASE_IMAGE", "at": ".github/workflows/tests.yml:345"}], "tools": [{"name": "docker", "at": ".github/workflows/tests.yml:331"}]}` | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | docker, run, --rm, locustio/locust-otel:${{ github.sha }}-test, --version | ci | dichiarato | .github/workflows/tests.yml:351 | docker run --rm locustio/locust-otel:${{ github.sha }}-test --version | Smoke-tests the built OpenTelemetry Locust Docker image by running locust --version. | `{"tools": [{"name": "docker", "at": ".github/workflows/tests.yml:331"}]}` | not measured | `[{"root": ".", "argv": ["docker", "build", "--build-arg", "BASE_IMAGE=locustio/locust:${{ github.sha }}-test", "-f", "./Dockerfile.otel", "-t", "locustio/locust-otel:${{ github.sha }}-test", "."], "declared_in": ".github/workflows/tests.yml:344"}]` | yes | docker | integration |  |  |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | docker, run, --rm, --entrypoint, python, locustio/locust-otel:${{ github.sha }}-test, -c, import opentelemetry; from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter; print('OTel OK') | ci | dichiarato | .github/workflows/tests.yml:354 | docker run --rm --entrypoint python locustio/locust-otel:${{ github.sha }}-test | Verifies OpenTelemetry SDK and OTLP gRPC exporter imports inside the OTel Docker image. | `{"tools": [{"name": "docker", "at": ".github/workflows/tests.yml:331"}]}` | not measured | `[{"root": ".", "argv": ["docker", "build", "--build-arg", "BASE_IMAGE=locustio/locust:${{ github.sha }}-test", "-f", "./Dockerfile.otel", "-t", "locustio/locust-otel:${{ github.sha }}-test", "."], "declared_in": ".github/workflows/tests.yml:344"}]` | yes | python | integration |  |  |  |  |  |  |  |  |  |  |
| prepares | locust-ui |  |  | locust/webui | yarn, install | ci | dichiarato | .github/workflows/tests.yml:368 | cmd: install | Installs Web UI dependencies with Yarn 4 in CI. | `{"files": [{"name": "locust/webui/yarn.lock", "at": "locust/webui/yarn.lock"}], "tools": [{"name": "node", "at": ".github/workflows/tests.yml:360"}, {"name": "yarn", "at": ".github/workflows/tests.yml:366"}]}` | not measured |  |  |  |  | .github/workflows/tests.yml:528 |  |  |  |  |  |  |  |  |  |
| builds | locust-ui |  |  | locust/webui | yarn, build | ci | dichiarato | .github/workflows/tests.yml:373 | cmd: build | Builds the Web UI SPA and standalone HTML report bundle in CI. | `{"tools": [{"name": "node", "at": ".github/workflows/tests.yml:360"}, {"name": "yarn", "at": ".github/workflows/tests.yml:371"}]}` | not measured | `[{"root": "locust/webui", "argv": ["yarn", "install"], "declared_in": ".github/workflows/tests.yml:368"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | locust-ui |  |  | locust/webui | yarn, test | ci | dichiarato | .github/workflows/tests.yml:378 | cmd: test | Runs the 40 Vitest + React Testing Library + MSW tests in jsdom in CI. | `{"tools": [{"name": "node", "at": ".github/workflows/tests.yml:360"}, {"name": "yarn", "at": ".github/workflows/tests.yml:376"}]}` | not measured | `[{"root": "locust/webui", "argv": ["yarn", "install"], "declared_in": ".github/workflows/tests.yml:368"}, {"root": "locust/webui", "argv": ["yarn", "build"], "declared_in": ".github/workflows/tests.yml:373"}]` |  | vitest | unit |  | locust/webui/vitest.config.ts:5 |  |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | uv, sync | project | dichiarato | Makefile:9 | uv sync | Installs local Python dependencies via uv sync. | `{"tools": [{"name": "uv", "at": "Makefile:14"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | uv, sync, --all-groups | project | dichiarato | Makefile:28 | uv sync --all-groups | Installs all uv dependency groups including Sphinx docs and optional contrib packages. | `{"tools": [{"name": "uv", "at": "Makefile:14"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | cd, locust/webui, &&, yarn, install | project | dichiarato | package.json:5 | "webui:install": "cd locust/webui && yarn install" | Root package.json wrapper installing locust-ui Yarn dependencies. |  | not measured |  | yes |  |  |  |  | locust-ui |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | yarn, webui:install, --production, --network-timeout, 60000 | project | dichiarato | Dockerfile:10 | RUN yarn webui:install --production --network-timeout 60000 | Installs Web UI dependencies in the Dockerfile webui-builder stage. | `{"tools": [{"name": "node", "at": "Dockerfile:4"}]}` | not measured |  |  |  |  |  |  | locust-ui |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | python, -m, venv, /opt/venv | project | dichiarato | Dockerfile:20 | RUN python -m venv /opt/venv | Creates the /opt/venv virtual environment inside the Docker builder image. | `{"tools": [{"name": "python", "at": "Dockerfile:14"}]}` | not measured |  |  |  |  | Dockerfile.ci:10 |  |  |  |  |  |  |  |  |  |
| prepares | locust |  |  | . | pip, install, dist/*.whl | project | dichiarato | Dockerfile:36 | pip install dist/*.whl | Installs the built Locust wheel into the Docker container virtual environment. |  | not measured |  | yes |  |  | Dockerfile.ci:15 |  |  | Runs in Dockerfile builder stage WORKDIR /build (Dockerfile:24). |  |  |  |  |  |  |
| prepares | locust |  |  | . | pip, install, "$(echo dist/*.whl)[otel]" | project | dichiarato | Dockerfile.otel:9 | RUN pip install "$(echo dist/*.whl)[otel]" && rm -rf dist | Installs the Locust wheel with OpenTelemetry extras in Dockerfile.otel. |  | not measured |  | yes |  |  |  |  |  | Inherits WORKDIR /home/locust from base image Dockerfile:50. |  |  |  |  |  |  |
| prepares | locust |  |  | . | uv, sync, --group, docs | project | dichiarato | .readthedocs.yaml:13 | SKIP_PRE_BUILD=true UV_PROJECT_ENVIRONMENT=$READTHEDOCS_VIRTUALENV_PATH uv sync --group docs | Installs Sphinx documentation dependencies on Read the Docs without rebuilding the Web UI. | `{"env": [{"name": "SKIP_PRE_BUILD", "at": ".readthedocs.yaml:13"}, {"name": "UV_PROJECT_ENVIRONMENT", "at": ".readthedocs.yaml:13"}, {"name": "READTHEDOCS_VIRTUALENV_PATH", "at": ".readthedocs.yaml:13"}]}` | not measured |  | yes |  |  |  |  |  |  | `{"SKIP_PRE_BUILD": "true", "UV_PROJECT_ENVIRONMENT": "$READTHEDOCS_VIRTUALENV_PATH"}` |  |  |  |  |  |
| builds | locust |  |  | . | uv, build | project | dichiarato | Makefile:6 | uv build | Builds Python wheel and sdist artifacts using uv and Hatchling. | `{"tools": [{"name": "uv", "at": "Makefile:14"}, {"name": "yarn", "at": "Makefile:19"}]}` | not measured |  |  |  |  | Dockerfile:35 |  |  | In Dockerfile:35 runs with SKIP_PRE_BUILD=true and WORKDIR /build after copying prebuilt Web UI assets. |  |  |  |  |  |  |
| builds | locust |  |  | . | yarn, webui:install, &&, yarn, webui:build | project | dichiarato | Makefile:22 | yarn webui:install && yarn webui:build | Installs and builds the Web UI bundle via Makefile frontend_build target. |  | not measured |  | yes |  |  |  |  | locust-ui |  |  |  |  |  |  |  |
| builds | locust |  |  | . | cd, locust/webui, &&, yarn, build | project | dichiarato | package.json:8 | "webui:build": "cd locust/webui && yarn build" | Root package.json wrapper building the Web UI SPA and HTML report bundles. |  | not measured |  | yes |  |  |  |  | locust-ui |  |  |  |  |  |  |  |
| builds | locust |  |  | . | yarn, webui:build | project | dichiarato | Dockerfile:11 | RUN yarn webui:build | Builds the Web UI SPA and HTML report bundles in the Dockerfile webui-builder stage. | `{"tools": [{"name": "node", "at": "Dockerfile:4"}]}` | not measured |  |  |  |  |  |  | locust-ui |  |  |  |  |  |  |  |
| builds | locust |  |  | . | cd, locust/webui, &&, yarn, build:lib | project | dichiarato | package.json:9 | "webui:build:lib": "cd locust/webui && yarn build:lib" | Root package.json wrapper building the locust-ui ES library bundle. |  | not measured |  | yes |  |  |  |  | locust-ui |  |  |  |  |  |  |  |
| builds | locust |  |  | . | uv, run, sphinx-build, -b, html, docs/, docs/_build/ | project | dichiarato | Makefile:31 | uv run sphinx-build -b html docs/ docs/_build/ | Builds the HTML Sphinx documentation site into docs/_build/. |  | not measured | `[{"root": ".", "argv": ["uv", "sync", "--all-groups"], "declared_in": "Makefile:28"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | locust |  |  | . | sphinx-build, -b, html, docs/, docs/_build/ | project | dichiarato | pyproject.toml:296 | build = ["sphinx-build -b html docs/ docs/_build/"] | Hatch docs:build script compiling Sphinx HTML documentation. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | pytest, -vv, locust/test | project | dichiarato | Makefile:2 | pytest -vv locust/test | Runs the Python pytest suite in locust/test via Makefile. |  | not measured |  |  | pytest | unit |  | pyproject.toml:301 |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | pytest{env:HATCH_TEST_ARGS:}, {args} | project | dichiarato | pyproject.toml:229 | "pytest{env:HATCH_TEST_ARGS:} {args}" | Hatch hatch-test default pytest invocation over locust/test. | `{"env": [{"name": "HATCH_TEST_ARGS", "at": "pyproject.toml:229"}]}` | not measured |  | yes | pytest | unit |  | pyproject.toml:301 |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | pytest, {args:locust/test} | project | dichiarato | pyproject.toml:253 | "pytest {args:locust/test}" | Hatch test:all pytest step running all 33 Python test files in locust/test. |  | not measured |  | yes | pytest | unit |  | pyproject.toml:301 |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | bash, -ec, PYTHONUNBUFFERED=1 python3 examples/debugging_advanced.py \| grep done | project | dichiarato | pyproject.toml:254 | "bash -ec 'PYTHONUNBUFFERED=1 python3 examples/debugging_advanced.py \| grep done'" | Integration check verifying single-user advanced debugging execution completes cleanly. | `{"env": [{"name": "PYTHONUNBUFFERED", "at": "pyproject.toml:254"}]}` | not measured |  | yes | bash | integration | pyproject.toml:230 |  |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | pytest, -x, {args:locust/test/test_main.py} | project | dichiarato | pyproject.toml:258 | fail_fast = "pytest -x {args:locust/test/test_main.py}" | Runs Locust CLI and end-to-end process tests in test_main.py failing fast on first error. |  | not measured |  | yes | pytest | integration |  | pyproject.toml:301 |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | pytest, -H, https://www.locust.io, examples/test_pytest.py | project | dichiarato | pyproject.toml:261 | test_pytest = "pytest -H https://www.locust.io examples/test_pytest.py" | Runs the pytest-style example locustfile via the pytest_locust plugin against https://www.locust.io. |  | not measured |  |  | pytest | integration |  | pyproject.toml:299 |  |  |  |  |  |  |  |  |
| tests | locust |  |  | . | cd, locust/webui, &&, yarn, test | project | dichiarato | package.json:10 | "webui:test": "cd locust/webui && yarn test" | Root package.json wrapper invoking the Web UI Vitest suite. |  | not measured |  | yes | vitest | unit |  | locust/webui/vitest.config.ts:5 | locust-ui |  |  |  |  |  |  |  |
| starts | locust | Web UI |  | . | locust | project | dichiarato | Dockerfile:52 | ENTRYPOINT ["locust"] | Starts Locust load tester and Flask Web UI server on port 8089 (and ZeroMQ port 5557 in master mode). |  | not measured |  |  |  |  | Dockerfile.ci:31 |  |  | Dockerfile runtime stage sets WORKDIR /home/locust (Dockerfile:50). Starts Locust locally with the Flask Web UI on port 8089 by default unless --headless or --worker is passed. |  | web | 8089 | Dockerfile:51 | `[{"service": "Web UI", "port": 8089, "port_in": "Dockerfile:51"}, {"service": "Master ZeroMQ RPC", "port": 5557, "port_in": "Dockerfile:51"}]` |  |
| starts | locust | Web UI |  | examples/docker-compose | locust, -f, /mnt/locust/locustfile.py, --master, -H, http://master:8089 | project | dichiarato | examples/docker-compose/docker-compose.yml:10 | command: -f /mnt/locust/locustfile.py --master -H http://master:8089 | Starts the distributed Locust master node and Web UI in the Docker Compose example. |  | not measured |  |  |  |  |  |  |  |  |  | web | 8089 | examples/docker-compose/docker-compose.yml:7 |  |  |
| starts | locust |  |  | examples/docker-compose | locust, -f, /mnt/locust/locustfile.py, --worker, --master-host, master | project | dichiarato | examples/docker-compose/docker-compose.yml:16 | command: -f /mnt/locust/locustfile.py --worker --master-host master | Starts a headless distributed Locust worker connecting to the master ZeroMQ port in Docker Compose. | `{"services": [{"name": "master", "at": "examples/docker-compose/docker-compose.yml:4"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | locust | Web UI |  | . | cd, locust/webui, &&, yarn, dev | project | dichiarato | package.json:7 | "webui:dev": "cd locust/webui && yarn dev" | Root package.json wrapper starting the Vite Web UI development server on port 4000. |  | not measured |  | yes |  |  |  |  | locust-ui |  |  | web | 4000 | locust/webui/vite.config.ts:21 |  |  |
| starts | locust | Web UI | examples/dispatch_test_scripts/run-local-web.sh | examples/dispatch_test_scripts | ${VIRTUAL_ENV}/bin/python, -m, locust, --locustfile, ${script_dir}/locustfile.py, --host, https://example.com, --loglevel, DEBUG | project | dichiarato | examples/dispatch_test_scripts/run-local-web.sh:15 | "${VIRTUAL_ENV}/bin/python" -m locust \ | Starts a local Locust instance with Web UI on default port 8089 from the dispatch test script. | `{"env": [{"name": "VIRTUAL_ENV", "at": "examples/dispatch_test_scripts/run-local-web.sh:15"}]}` | not measured |  | yes |  |  |  |  |  |  |  | web | 8089 | locust/argument_parser.py:541 |  |  |
| starts | locust |  |  | . | uv, run, python, -m, http.server, 80, -d, docs/_build | project | dichiarato | Makefile:39 | uv run python -m http.server 80 -d docs/_build | Serves built Sphinx documentation locally on port 80. |  | not measured | `[{"root": ".", "argv": ["uv", "run", "sphinx-build", "-b", "html", "docs/", "docs/_build/"], "declared_in": "Makefile:31"}]` |  |  |  |  |  |  |  |  |  | 80 | Makefile:39 |  |  |
| debug | locust |  |  | . |  | project | dichiarato | .vscode/launch.json:5 | "name": "Run current file" | VS Code debugpy configuration to debug the currently open Python locustfile with gevent support. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "name": "Run current file", "type": "debugpy", "request": "launch", "program": "${file}", "gevent": true}` |
| debug | locust |  |  | . |  | project | dichiarato | .vscode/launch.json:13 | "name": "Run current locust scenario headless" | VS Code debugpy configuration launching Locust headlessly with 5 users under gevent debugging. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "name": "Run current locust scenario headless", "type": "debugpy", "request": "launch", "module": "locust", "args": ["-f", "${file}", "--headless", "--users=5"], "gevent": true}` |
| debug | locust | Web UI |  | . |  | project | dichiarato | .vscode/launch.json:27 | "name": "Run current locust scenario, autostart" | VS Code debugpy configuration launching Locust with Web UI enabled and --autostart. |  | not measured |  |  |  |  |  |  |  |  |  | web | 8089 | locust/argument_parser.py:541 |  | `{"tool": "vscode", "name": "Run current locust scenario, autostart", "type": "debugpy", "request": "launch", "module": "locust", "gevent": true}` |
| debug | locust |  |  | . |  | project | dichiarato | .vscode/launch.json:43 | "name": "(test debug only)" | VS Code debugpy test-debugging profile with gevent enabled. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "name": "(test debug only)", "type": "debugpy", "request": "launch", "gevent": true, "purpose": ["debug-test"]}` |
| debug | locust |  |  | . |  | project | dichiarato | .vscode/launch_locust.json:5 | "name": "Locust: 5 users, with specific config file" | VS Code Python debug launch template running headless Locust with an external locust.conf file. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "name": "Locust: 5 users, with specific config file", "type": "python", "request": "launch", "module": "locust", "args": ["-f", "${file}", "--headless", "--users=5", "--config=${fileDirname}/../locust.conf"], "gevent": true}` |
| prepares | locust-ui |  |  | locust/webui | yarn, install | project | dichiarato | hatch_build.py:15 | subprocess.check_output("yarn install", cwd="locust/webui" | Installs locust-ui dependencies from locust/webui/yarn.lock during Hatch sdist pre-build. | `{"files": [{"name": "locust/webui/yarn.lock", "at": "locust/webui/yarn.lock"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | locust-ui |  |  | locust/webui | yarn, clean, &&, npm-run-all, --parallel, build:ui, build:report | project | dichiarato | locust/webui/package.json:25 | "build": "yarn clean && npm-run-all --parallel build:ui build:report" | Cleans dist/ and builds both the Web UI SPA (index.html, auth.html) and single-file HTML report (report.html). |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | locust-ui |  |  | locust/webui | yarn, build | project | dichiarato | hatch_build.py:16 | subprocess.check_output("yarn build", cwd="locust/webui" | Builds locust-ui assets into locust/webui/dist during Hatch sdist pre-build. |  | not measured | `[{"root": "locust/webui", "argv": ["yarn", "install"], "declared_in": "hatch_build.py:15"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | locust-ui |  |  | locust/webui | vite, build | project | dichiarato | locust/webui/package.json:20 | "build:ui": "vite build" | Builds the main Web UI SPA and auth page into locust/webui/dist. |  | not measured |  |  |  |  |  | locust/webui/vite.config.ts:6 |  |  |  |  |  |  |  |  |
| builds | locust-ui |  |  | locust/webui | vite, build, --config, vite.lib.config.ts | project | dichiarato | locust/webui/package.json:21 | "build:lib": "vite build --config vite.lib.config.ts" | Builds the reusable locust-ui ES library bundle and TypeScript declarations into locust/webui/lib. |  | not measured |  |  |  |  |  | locust/webui/vite.lib.config.ts:7 |  |  |  |  |  |  |  |  |
| builds | locust-ui |  |  | locust/webui | vite, build, --config, vite.report.config.ts | project | dichiarato | locust/webui/package.json:22 | "build:report": "vite build --config vite.report.config.ts" | Builds the standalone single-file HTML report template into locust/webui/dist/report.html. |  | not measured |  |  |  |  |  | locust/webui/vite.report.config.ts:6 |  |  |  |  |  |  |  |  |
| builds | locust-ui |  |  | locust/webui | npm-run-all, --parallel, watch:ui, watch:report | project | dichiarato | locust/webui/package.json:19 | "watch": "npm-run-all --parallel watch:ui watch:report" | Continuously rebuilds Web UI and report bundles in watch mode. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | locust-ui |  |  | locust/webui | vitest, --silent=false | project | dichiarato | locust/webui/package.json:30 | "test": "vitest --silent=false" | Runs the 40 React component, hook, Redux slice, and utility Vitest tests in jsdom. |  | not measured |  |  | vitest | unit |  | locust/webui/vitest.config.ts:5 |  |  |  |  |  |  |  |  |
| starts | locust-ui | Web UI |  | locust/webui | vite | project | dichiarato | locust/webui/package.json:18 | "dev": "vite" | Starts the Vite Web UI development server on port 4000 opening dev.html with mock templateArgs. |  | not measured |  |  |  |  |  | locust/webui/vite.config.ts:20 |  |  |  | web | 4000 | locust/webui/vite.config.ts:21 |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | port | port_in | rests_on | in_daodan | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web UI | examples/docker-compose | docker, compose, up | proposal | proposto | Starts the complete distributed Locust master+worker stack via Docker Compose. | examples/docker-compose/docker-compose.yml defines both master (with Web UI on 8089) and worker services together. | yes | web | 8089 | examples/docker-compose/docker-compose.yml:7 | examples/docker-compose/docker-compose.yml:4, examples/docker-compose/docker-compose.yml:12 | not measured |  |
| debug | locust-ui | Web UI | locust/webui | yarn, dev | proposal | proposto | Starts the Vite Web UI dev server with the Node.js inspector enabled for debugging. | locust-ui declares no debug script; attaching Node.js inspector via NODE_OPTIONS=--inspect on yarn dev is the standard runtime convention. |  | web | 4000 | locust/webui/vite.config.ts:21 | locust/webui/package.json:18, locust/webui/vite.config.ts:21 | not measured | `{"NODE_OPTIONS": "--inspect"}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOCUST_LOCUSTFILE | Locustfile path, directory, comma-separated list, remote URL, or '-' for worker download from master (default locustfile.py). | no | locust | starts | locust/argument_parser.py:246 | no | locust/argument_parser.py:244 |  |  |
| LOCUST_HOST | Target base URL to load test. | no | locust | starts | locust/argument_parser.py:480 | no |  |  |  |
| LOCUST_USERS | Peak number of concurrent simulated Locust users. | no | locust, examples/azure | starts | locust/argument_parser.py:489, examples/azure/grpc.yaml:9, examples/azure/postgres.yaml:9 | no |  | `[{"where": "deployment", "at": "examples/azure/grpc.yaml:10", "how": "literal"}, {"where": "deployment", "at": "examples/azure/postgres.yaml:10", "how": "literal"}]` |  |
| LOCUST_SPAWN_RATE | User spawn rate in users per second. | no | locust, examples/azure | starts | locust/argument_parser.py:497, examples/azure/grpc.yaml:11 | no |  | `[{"where": "deployment", "at": "examples/azure/grpc.yaml:12", "how": "literal"}]` |  |
| LOCUST_RUN_TIME | Duration limit after which a headless or autostart load test stops. | no | locust, examples/azure | starts | locust/argument_parser.py:504, examples/azure/grpc.yaml:13, examples/azure/postgres.yaml:11 | no |  | `[{"where": "deployment", "at": "examples/azure/grpc.yaml:14", "how": "literal"}, {"where": "deployment", "at": "examples/azure/postgres.yaml:12", "how": "literal"}]` |  |
| LOCUST_CONFIG_USERS | JSON string or file configuring per-User class attributes at startup. | no | locust | starts | locust/argument_parser.py:519 | no |  |  |  |
| LOCUST_WEB_HOST | Network interface address to bind the Web UI server to (default all interfaces). | no | locust | starts | locust/argument_parser.py:528 | no | locust/argument_parser.py:525 |  |  |
| LOCUST_WEB_HOST_DISPLAY_NAME | Override display URL logged when the Web UI starts. | no | locust | starts | locust/argument_parser.py:534 | no |  |  |  |
| LOCUST_WEB_PORT | TCP port on which the Flask Web UI listens (default 8089). | no | locust | starts | locust/argument_parser.py:543 | no | locust/argument_parser.py:541 |  |  |
| LOCUST_HEADLESS | Disables the Web UI and starts the load test immediately when true. | no | locust | starts | locust/argument_parser.py:549 | no |  |  |  |
| LOCUST_AUTOSTART | Starts the load test automatically while keeping the Web UI active. | no | locust | starts | locust/argument_parser.py:555 | no |  |  |  |
| LOCUST_AUTOQUIT | Seconds to wait before exiting Locust after an autostart test finishes (default -1, never quit). | no | locust | starts | locust/argument_parser.py:563 | no | locust/argument_parser.py:561 |  |  |
| LOCUST_HEADFUL | Overrides --headless to keep the Web UI enabled. | no | locust | starts | locust/argument_parser.py:570 | no |  |  |  |
| LOCUST_WEB_AUTH | Removed legacy username:password Web UI auth option that now raises an argument error directing users to --web-login. | yes | locust | starts | locust/argument_parser.py:579 | no | locust/argument_parser.py:577 |  | deprecated basic auth flag |
| LOCUST_WEB_LOGIN | Protects the Web UI with Flask-Login authentication (default false). | no | locust | starts | locust/argument_parser.py:589 | no | locust/argument_parser.py:586 |  | Web UI login protection |
| LOCUST_TLS_CERT | Path to TLS certificate file for serving the Web UI over HTTPS. | no | locust | starts | locust/argument_parser.py:596 | no | locust/argument_parser.py:593 |  | Web UI HTTPS |
| LOCUST_TLS_KEY | Path to TLS private key file for serving the Web UI over HTTPS. | no | locust | starts | locust/argument_parser.py:603 | no | locust/argument_parser.py:600 |  | Web UI HTTPS |
| LOCUST_USERCLASS_PICKER | Enables selecting and editing User classes and Shape classes in the Web UI. | no | locust | starts | locust/argument_parser.py:610 | no | locust/argument_parser.py:607 |  | Web UI UserClass and ShapeClass picker |
| LOCUST_BUILD_PATH | Custom filesystem path to built Web UI templates and static assets. | no | locust | starts | locust/argument_parser.py:617 | no | locust/argument_parser.py:615 |  |  |
| LOCUST_LEGACY_UI | Removed legacy UI option that raises an error if supplied. | no | locust | starts | locust/argument_parser.py:625 | no | locust/argument_parser.py:621 |  |  |
| LOCUST_WEB_BASE_PATH | Optional URL base path prefix for the Web UI routes. | no | locust | starts | locust/argument_parser.py:729 | no | locust/argument_parser.py:727 |  |  |
| LOCUST_MODE_MASTER | Runs Locust as a distributed master coordinator. | no | locust | starts | locust/argument_parser.py:334, locust/argument_parser.py:637 | no |  |  | distributed master mode |
| LOCUST_MASTER_BIND_HOST | Interface on which MasterRunner binds ZeroMQ worker connections (default *). | no | locust | starts | locust/argument_parser.py:644 | no | locust/argument_parser.py:641 |  |  |
| LOCUST_MASTER_BIND_PORT | TCP port on which MasterRunner listens for workers (default 5557). | no | locust | starts | locust/argument_parser.py:652 | no | locust/argument_parser.py:650 |  |  |
| LOCUST_EXPECT_WORKERS | Number of workers master waits for before starting an automatic run (default 1). | no | locust | starts | locust/argument_parser.py:660 | no | locust/argument_parser.py:658 |  |  |
| LOCUST_EXPECT_WORKERS_MAX_WAIT | Maximum seconds master waits for expected workers before giving up (default 0, wait forever). | no | locust | starts | locust/argument_parser.py:668 | no | locust/argument_parser.py:666 |  |  |
| LOCUST_MODE_WORKER | Runs Locust as a distributed worker node. | no | locust | starts | locust/argument_parser.py:329, locust/argument_parser.py:693 | no |  |  | distributed worker mode |
| LOCUST_PROCESSES | Number of worker processes to fork on Unix (or -1 for CPU count). | no | locust | starts | locust/argument_parser.py:700 | no |  |  | multi-process worker forking |
| LOCUST_MASTER_NODE_HOST | Master hostname to which a worker connects (default 127.0.0.1). | no | locust | starts | locust/argument_parser.py:339, locust/argument_parser.py:712 | no | locust/argument_parser.py:710 |  |  |
| LOCUST_MASTER_NODE_PORT | Master ZeroMQ port to which a worker connects (default 5557). | no | locust | starts | locust/argument_parser.py:345, locust/argument_parser.py:721 | no | locust/argument_parser.py:719 |  |  |
| LOCUST_TAGS | Task tags to include during load test execution. | no | locust | starts | locust/argument_parser.py:741 | no |  |  |  |
| LOCUST_EXCLUDE_TAGS | Task tags to exclude from load test execution. | no | locust | starts | locust/argument_parser.py:749 | no |  |  |  |
| LOCUST_CSV | File path prefix for writing CSV statistics, history, failures, and exceptions. | no | locust | starts | locust/argument_parser.py:759 | no |  |  | CSV stats export |
| LOCUST_CSV_FULL_HISTORY | Records per-endpoint stats rows in _stats_history.csv when combined with --csv. | no | locust | starts | locust/argument_parser.py:767 | no | locust/argument_parser.py:764 |  | per-endpoint CSV history export |
| LOCUST_PRINT_STATS | Enables periodic stats table printing to console during Web UI runs. | no | locust | starts | locust/argument_parser.py:773 | no |  |  |  |
| LOCUST_ONLY_SUMMARY | Suppresses periodic stats tables and prints only the final summary. | no | locust | starts | locust/argument_parser.py:779 | no |  |  |  |
| LOCUST_RESET_STATS | Resets statistics once all simulated users finish spawning. | no | locust | starts | locust/argument_parser.py:785 | no |  |  |  |
| LOCUST_HTML | Output file path for saving the standalone HTML report on shutdown. | no | locust | starts | locust/argument_parser.py:792 | no |  |  | standalone HTML report export |
| LOCUST_SKIP_LOG_SETUP | Disables Locust's built-in logging configuration. | no | locust | starts | locust/argument_parser.py:814 | no | locust/argument_parser.py:812 |  |  |
| LOCUST_LOGLEVEL | Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL; default INFO). | no | locust | starts | locust/argument_parser.py:822 | no | locust/argument_parser.py:819 |  |  |
| LOCUST_LOGFILE | Path to a log output file instead of stderr. | no | locust | starts | locust/argument_parser.py:830 | no |  |  | file logging |
| LOCUST_EXIT_CODE_ON_ERROR | Process exit code returned when a run records request failures or exceptions (default 1). | no | locust | starts | locust/argument_parser.py:858 | no | locust/argument_parser.py:856 |  |  |
| LOCUST_STOP_TIMEOUT | Seconds to wait for running tasks to finish gracefully before stopping users (default 0). | no | locust | starts | locust/argument_parser.py:868 | no | locust/argument_parser.py:866 |  |  |
| LOCUST_ENABLE_OPENTELEMETRY | Enables OpenTelemetry traces, metrics, and logs instrumentation. | no | locust | starts | locust/argument_parser.py:887 | no |  |  | OpenTelemetry telemetry export |
| LOCUST_USER_CLASSES | Space-separated list of User class names to execute. | no | locust | starts | locust/argument_parser.py:896 | no | locust/argument_parser.py:896 |  |  |
| LOCUST_PLAYWRIGHT | Deprecated compatibility flag that imports trio if set. | no | locust | starts | locust/__init__.py:3 | no | locust/__init__.py:3 |  |  |
| LOCUST_SKIP_MONKEY_PATCH | Skips gevent.monkey.patch_all() when importing locust. | no | locust | starts, tests | locust/__init__.py:13 | no | locust/__init__.py:13 |  |  |
| LOCUST_SKIP_URLLIB3_PATCH | Skips replacing urllib3 ConnectionPool QueueCls with gevent LifoQueue. | no | locust | starts, tests | locust/__init__.py:18 | no | locust/__init__.py:18 |  |  |
| LOCUST_WAIT_FOR_WORKERS_REPORT_AFTER_RAMP_UP | Override wait timeout in seconds for worker user-count reports after distributed ramp-up. | no | locust | starts | locust/runners.py:864 | no |  |  |  |
| LOCUST_WORKER_ADDITIONAL_WAIT_BEFORE_READY_AFTER_STOP | Extra seconds a worker sleeps after stop before reporting client_ready again (default 0). | no | locust | starts | locust/runners.py:1430 | no | locust/runners.py:1430 | `[{"where": "script", "at": "examples/dispatch_test_scripts/run-distributed-web.sh:28", "how": "literal"}, {"where": "script", "at": "examples/dispatch_test_scripts/run-distributed-headless.sh:28", "how": "literal"}]` |  |
| OTEL_TRACES_EXPORTER | Comma-separated OpenTelemetry trace exporters (otlp, console, none; default otlp). | no | locust | starts | locust/opentelemetry.py:24 | no | locust/opentelemetry.py:24 |  | OpenTelemetry traces export |
| OTEL_METRICS_EXPORTER | Comma-separated OpenTelemetry metric exporters (otlp, console, none; default otlp). | no | locust | starts | locust/opentelemetry.py:25 | no | locust/opentelemetry.py:25 |  | OpenTelemetry metrics export |
| OTEL_LOGS_EXPORTER | Comma-separated OpenTelemetry log exporters (otlp, console, none; default otlp). | no | locust | starts | locust/opentelemetry.py:26 | no | locust/opentelemetry.py:26 |  | OpenTelemetry logs export |
| OTEL_SERVICE_NAME | OpenTelemetry service.name resource attribute (default locust). | no | locust | starts | locust/opentelemetry.py:34 | no | locust/opentelemetry.py:34 |  | OpenTelemetry resource metadata |
| OTEL_EXPORTER_OTLP_PROTOCOL | Default OTLP protocol for traces, metrics, and logs (grpc or http/protobuf; default grpc). | no | locust | starts | locust/opentelemetry.py:114, locust/opentelemetry.py:159, locust/opentelemetry.py:214 | no | locust/opentelemetry.py:114 |  | OpenTelemetry OTLP transport |
| OTEL_EXPORTER_OTLP_TRACES_PROTOCOL | Override OTLP protocol specifically for traces. | no | locust | starts | locust/opentelemetry.py:114 | no | locust/opentelemetry.py:114 |  | OpenTelemetry traces export |
| OTEL_EXPORTER_OTLP_METRICS_PROTOCOL | Override OTLP protocol specifically for metrics. | no | locust | starts | locust/opentelemetry.py:159 | no | locust/opentelemetry.py:159 |  | OpenTelemetry metrics export |
| OTEL_EXPORTER_OTLP_LOGS_PROTOCOL | Override OTLP protocol specifically for logs. | no | locust | starts | locust/opentelemetry.py:214 | no | locust/opentelemetry.py:214 |  | OpenTelemetry logs export |
| OPENAI_API_KEY | API key required at import time when using locust.contrib.oai.OpenAIUser. | yes | locust | starts | locust/contrib/oai.py:13 | no |  |  | OpenAIUser contrib client |
| SKIP_PRE_BUILD | Skips running yarn install and yarn build inside hatch_build.py during sdist builds. | no | locust | builds, prepares | hatch_build.py:12 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:22", "how": "literal"}, {"where": "script", "at": ".readthedocs.yaml:13", "how": "literal"}]` |  |
| UV_PROJECT_ENVIRONMENT | Target virtual environment path used by uv sync and uv build. | no | locust | prepares, builds | Dockerfile:31, .readthedocs.yaml:13 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:31", "how": "literal"}, {"where": "script", "at": ".readthedocs.yaml:13", "how": "reference"}]` |  |
| READTHEDOCS_VIRTUALENV_PATH | Virtualenv path supplied by Read the Docs for installing Sphinx docs dependencies. | no | locust | prepares | .readthedocs.yaml:13 | no |  |  | Read the Docs Sphinx build |
| PYTHONUNBUFFERED | Disables Python stdout/stderr buffering in Docker containers and the debugging_advanced test script. | no | locust | starts, tests | Dockerfile:43, Dockerfile.ci:22, pyproject.toml:254 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:43", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile.ci:22", "how": "literal"}, {"where": "script", "at": "pyproject.toml:254", "how": "literal"}]` |  |
| HATCH_TEST_ARGS | Optional extra arguments injected into Hatch's default pytest command. | no | locust | tests | pyproject.toml:229 | no | pyproject.toml:229 |  |  |
| BASE_IMAGE | Docker build argument selecting the base Locust image for Dockerfile.otel (default locustio/locust). | no | locust | builds, release | Dockerfile.otel:4 | no | Dockerfile.otel:4 | `[{"where": "ci", "at": ".github/workflows/tests.yml:345", "how": "reference"}, {"where": "ci", "at": ".github/workflows/tests.yml:493", "how": "reference"}]` |  |
| BRANCH | Intermediate GitHub Actions step variable sanitizing head/ref branch name for build metadata. | no | locust | builds | .github/workflows/tests.yml:108 | no |  | `[{"where": "ci", "at": ".github/workflows/tests.yml:107", "how": "variable"}]` |  |
| DOCKER_HUB_ACCESS_TOKEN | Docker Hub access token used by CI to push locustio/locust and locustio/locust-otel images. | yes | locust | release | .github/workflows/tests.yml:435, .github/workflows/tests.yml:478 | yes |  | `[{"where": "ci", "at": ".github/workflows/tests.yml:435", "how": "secret"}, {"where": "ci", "at": ".github/workflows/tests.yml:478", "how": "secret"}]` |  |
| PYPI_API_TOKEN | PyPI API token used by publish-pypi CI job to upload locust distributions. | yes | locust | release | .github/workflows/tests.yml:522 | yes |  | `[{"where": "ci", "at": ".github/workflows/tests.yml:522", "how": "secret"}]` |  |
| NPM_AUTH_TOKEN | npm authentication token configured by Yarn in the publish-pypi job for locust-ui. | yes | locust-ui | release | .github/workflows/tests.yml:550 | yes |  | `[{"where": "ci", "at": ".github/workflows/tests.yml:550", "how": "secret"}]` |  |
| VIRTUAL_ENV | Path to the active Python virtual environment used by examples/dispatch_test_scripts/*.sh. | no | locust | starts | examples/dispatch_test_scripts/run-local-web.sh:15, examples/dispatch_test_scripts/run-distributed-web.sh:36 | no |  |  | dispatch test shell scripts |
| PGHOST | PostgreSQL target hostname configured in the Azure Load Testing Postgres example. | no | examples/azure | starts | examples/postgres/locustfile.py:30, examples/azure/postgres.yaml:13 | no | examples/postgres/locustfile.py:30 | `[{"where": "deployment", "at": "examples/azure/postgres.yaml:14", "how": "literal"}]` | Azure Load Testing PostgreSQL example |
| PGPORT | PostgreSQL target port configured in the Azure Load Testing Postgres example. | no | examples/azure | starts | examples/postgres/locustfile.py:31, examples/azure/postgres.yaml:15 | no | examples/postgres/locustfile.py:31 | `[{"where": "deployment", "at": "examples/azure/postgres.yaml:16", "how": "literal"}]` | Azure Load Testing PostgreSQL example |
| PGDATABASE | PostgreSQL target database name configured in the Azure Load Testing Postgres example. | no | examples/azure | starts | examples/postgres/locustfile.py:32, examples/azure/postgres.yaml:17 | no | examples/postgres/locustfile.py:32 | `[{"where": "deployment", "at": "examples/azure/postgres.yaml:18", "how": "literal"}]` | Azure Load Testing PostgreSQL example |
| PGUSER | PostgreSQL target username configured in the Azure Load Testing Postgres example. | no | examples/azure | starts | examples/postgres/locustfile.py:33, examples/azure/postgres.yaml:19 | no | examples/postgres/locustfile.py:33 | `[{"where": "deployment", "at": "examples/azure/postgres.yaml:20", "how": "literal"}]` | Azure Load Testing PostgreSQL example |
| PGPASSWORD | PostgreSQL target password configured in the Azure Load Testing Postgres example. | yes | examples/azure | starts | examples/postgres/locustfile.py:34, examples/azure/postgres.yaml:21 | no |  | `[{"where": "deployment", "at": "examples/azure/postgres.yaml:22", "how": "literal"}]` | Azure Load Testing PostgreSQL example |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| locust | Web UI | form | @app_blueprint.route("/login") | Optional Flask-Login form authentication enabled only when --web-login is passed; Locust has no built-in credential store and requires a user-supplied auth blueprint. | locust/web.py:597 | locust/web.py:687 | `{"from": "none", "env": [], "at": "examples/web_ui_auth/basic.py:39", "documented_in": "docs/extending-locust.rst:143"}` | Optional Web UI authentication |  |
| locust | Web UI | external provider | authProviders.map(({ label, callbackUrl, iconUrl } | Optional third-party auth provider redirect buttons rendered on /login when configured via web_ui.auth_args['auth_providers'] under --web-login. | locust/webui/src/pages/Auth.tsx:81 | locust/web.py:687 | `{"from": "external", "env": [], "at": "examples/web_ui_auth/basic.py:47", "documented_in": "docs/extending-locust.rst:143"}` | Optional Web UI authentication | Custom authentication provider |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level docs/, examples/, benchmarks/, and generate_changelog.py are not members of runtime system nodes | docs/ holds Sphinx documentation, examples/ holds sample locustfiles and deployment demos (including Azure requirements, Terraform AWS demo, Docker Compose demo, and protoc-generated gRPC stubs), benchmarks/ holds a microbenchmark script, and generate_changelog.py is a release helper. |
| locust/test/ and locust/webui/src/**/tests/ unit test suites and vendored Yarn binary (locust/webui/.yarn/releases/yarn-4.12.0.cjs) are not modeled as runtime nodes | Test suites run only during development/CI verification and Yarn 4.12.0 is a vendored build tool. |
| Optional external locust-plugins package dynamically imported in locust/main.py:37 is outside this repository | locust_plugins is an optional third-party plugin package not contained in the checkout. |

### Of the graph

| what | class |
| --- | --- |
| Root package.json declares name "locust" at root "." with zero dependencies and only Yarn forwarding scripts for locust/webui; omitted as a duplicate (name, root) module in graph.json | shared_root_wrapper |
| Only representative test files are enumerated in entry_points.test (33 Python test files in locust/test/test_*.py and 40 Vitest test files under locust/webui/src/) | large_surface_not_enumerated |
| User locustfiles can dynamically mount custom Flask routes (@web_ui.app.route), auth blueprints (/login_submit), and custom ZeroMQ RPC messages at runtime | dynamic_extension_point |
| Full list of 50+ LOCUST_* and OTEL_* environment variables is enumerated in commands.json; graph.json config lists the primary runtime keys | subset_for_readability |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| locust-ui | Web UI has no real-browser end-to-end UI tests | The 40 Vitest tests in locust/webui/src/ run in jsdom with MSW mocks rather than driving a real browser against a live Locust Flask server. | no_ui_tests |
| locust | No built-in user account exists when --web-login is enabled | By default Locust starts without authentication (--web-login is False). When --web-login is enabled, Locust leaves user loading, secret key setup, and login form validation entirely to the user's locustfile. | no_test_account |
| locust | OpenAIUser and CI release jobs require external service credentials | locust/contrib/oai.py requires OPENAI_API_KEY at import time, and CI publishing jobs require DOCKER_HUB_ACCESS_TOKEN, PYPI_API_TOKEN, and NPM_AUTH_TOKEN. | external_account_required |
| locust | Non-lifecycle commands declared in pyproject.toml, Makefile, and CI | Lint, type-check, spell-check, release, and changelog commands (ruff check ., ruff format --check, mypy locust/, typos ., twine upload dist/*, ./generate_changelog.py) are outside the five command kinds. | other_kind |
| locust-ui | Non-lifecycle scripts declared in locust/webui/package.json and package.json | Clean, lint, format, type-check, and version scripts (rimraf dist, eslint, prettier, tsc, yarn version) are outside the five command kinds. | other_kind |
| examples/azure | examples/azure has no debug configuration | Configuration-only Azure Load Testing example. | no_debug |
| examples/terraform/aws | examples/terraform/aws has no debug configuration | Infrastructure-as-code Terraform example. | no_debug |
| examples/azure | Literal PGPASSWORD value committed in examples/azure/postgres.yaml:22 | The Azure Load Testing PostgreSQL example sets PGPASSWORD to a literal credential in source (value not copied). | secret_in_source |
| locust | Optional locust-plugins package and third-party GitHub Actions live outside the checkout | locust/main.py:37 optionally imports locust_plugins if installed, and .github/workflows/tests.yml invokes external actions (setup-uv, borales/actions-yarn, docker/build-push-action, pypa/gh-action-pypi-publish). | outside_repository |
