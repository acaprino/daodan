# Glances (`glances`)

Written by `python tests/references/case_pages.py` from the references in `examples/glances/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/nicolargo/glances |
| commit | 9c8548e8f14c91d928784b2c1897e11c6ff47cf5 |
| licence | LGPL-3.0-only |
| why | Glances v5.0.0rc1 cross-platform system monitoring tool combining a Python asyncio collection engine, curses TUI and multi-server browser, FastAPI REST API v5 + MCP server, nested Vue 3 + Webpack 5 Web UI SPA (glances/outputs/static), 24 pluggable metric exporters, optional LLM health reporting, and Alpine/Ubuntu multi-stage Docker images. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 79 |
| flows | 22 |
| flow steps | 123 |
| modules | 2 |
| entry points | 57 |
| routes joined to callers | 27 |
| external calls | 35 |
| stores | 9 |
| declared commands | 51 |
| proposed commands | 4 |
| environment variables | 29 |
| of which secret | 3 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Glances | altro |  |  |  | Cross-platform system monitoring platform combining an asyncio plugin collection engine, a curses TUI and multi-server browser, a FastAPI REST API v5 and MCP server, a Vue 3 Web UI SPA, 24 pluggable metric exporters, and optional LLM health reporting. | glances, conf, docker-compose, docker-files, snap, run.py, run-venv.py, docker-bin.sh, generate_openapi.py, Makefile, pyproject.toml, .github | `[{"at": "pyproject.toml:31", "has": "name = \"Glances\""}, {"at": "glances/__init__.py:20", "has": "__version__ = \"5.0.0rc1\""}]` |  |  |  |  |  |  |
| Monitoring engine | funzionalità |  | Glances |  | Asyncio collection engine coordinating configuration loading, per-plugin refresh loops, system/container/VM/cloud/LLM plugins, alert evaluation, shell actions, and application monitoring processes. | glances/config.py, glances/secure.py, glances/theme.py, glances/scheduler.py, glances/timer.py, glances/logger.py, glances/globals.py, glances/filter.py, glances/processes.py, glances/programs.py, glances/cpu_sampler.py, glances/folder_list.py, glances/ports_list.py, glances/web_list.py, glances/stats_streamer.py, glances/alerts.py, glances/alerts_incidents.py, glances/actions, glances/amps, glances/amps_list.py, glances/plugins, conf | `[{"at": "glances/scheduler.py:65", "has": "class AsyncScheduler:"}, {"at": "glances/plugins/plugin/base.py:92", "has": "class GlancesPluginBase"}]` |  |  |  |  |  |  |
| Configuration loader | funzionalità |  | Monitoring engine |  | Single-file configuration loader merging built-in defaults, glances.conf, and GLANCES_<SECTION>__<KEY> environment overlays, plus secret redaction, CSS theme loading, and private rotating logging. | glances/config.py, glances/secure.py, glances/theme.py, glances/logger.py, glances/globals.py, conf | `[{"at": "glances/config.py:97", "has": "class GlancesConfig:"}, {"at": "glances/logger.py:48", "has": "class PrivateRotatingFileHandler"}]` |  |  |  |  |  |  |
| Async scheduler | lavoro a orario |  | Monitoring engine |  | Asyncio task scheduler running each registered plugin at its configured refresh rate, triggering alert ingestion and periodic metric export, and slowing down in idle mode when no API client is active. | glances/scheduler.py, glances/timer.py | `[{"at": "glances/scheduler.py:254", "has": "async def run_forever("}, {"at": "glances/scheduler.py:101", "has": "def enable_idle_mode(self)"}]` |  |  |  |  |  |  |
| Core system plugins | funzionalità |  | Monitoring engine |  | Local host monitoring plugins collecting CPU, memory, swap, load, disk I/O, filesystems, network, sensors, GPUs, NPUs, processes, programs, folders, and port/web probes via psutil and OS interfaces. | glances/plugins/plugin, glances/plugins/core, glances/plugins/cpu, glances/plugins/percpu, glances/plugins/mem, glances/plugins/memswap, glances/plugins/load, glances/plugins/fs, glances/plugins/diskio, glances/plugins/network, glances/plugins/connections, glances/plugins/irq, glances/plugins/sensors, glances/plugins/raid, glances/plugins/smart, glances/plugins/gpu, glances/plugins/npu, glances/plugins/mpp, glances/plugins/wifi, glances/plugins/system, glances/plugins/uptime, glances/plugins/now, glances/plugins/quicklook, glances/plugins/psutilversion, glances/plugins/version, glances/plugins/folders, glances/plugins/ports, glances/plugins/processcount, glances/plugins/processlist, glances/plugins/programlist, glances/plugins/amps, glances/processes.py, glances/programs.py, glances/cpu_sampler.py, glances/filter.py, glances/folder_list.py, glances/ports_list.py, glances/web_list.py, glances/stats_streamer.py | `[{"at": "glances/plugins/plugin/base.py:481", "has": "async def update(self)"}, {"at": "glances/processes.py:974", "has": "glances_processes = GlancesProcesses()"}]` |  |  |  |  |  |  |
| Container and VM plugins | funzionalità |  | Monitoring engine |  | Collection plugins monitoring running containers (Docker, Podman, LXD) and virtual machines (libvirt/virsh, Multipass). | glances/plugins/containers, glances/plugins/vms | `[{"at": "glances/plugins/containers/model.py:51", "has": "class PluginModel(GlancesPluginBase[list]):"}, {"at": "glances/plugins/vms/engines/virsh.py:24", "has": "VIRSH_PATH = '/usr/bin/virsh'"}]` |  |  |  |  |  |  |
| Cloud and IP plugins | funzionalità |  | Monitoring engine |  | Plugins probing link-local OpenStack and Amazon EC2 instance metadata and fetching private and SSRF-guarded public IP information. | glances/plugins/cloud, glances/plugins/ip | `[{"at": "glances/plugins/cloud/model.py:93", "has": "class PluginModel(GlancesPluginBase[dict]):"}, {"at": "glances/plugins/ip/model.py:218", "has": "class PluginModel(GlancesPluginBase[dict]):"}]` |  |  |  |  |  |  |
| LLM health reporter | funzionalità |  | Monitoring engine |  | Opt-in plugin generating on-demand system health summaries from current stats, history trends, alert incidents, and top processes using OpenAI, Anthropic, Ollama, or LiteLLM. | glances/plugins/llm_reporter | `[{"at": "glances/plugins/llm_reporter/model.py:95", "has": "class PluginModel(GlancesPluginBase[dict]):"}, {"at": "glances/plugins/llm_reporter/llm_reporter.py:151", "has": "def _build_reporter("}]` |  |  |  |  |  |  |
| Alert state machine | funzionalità |  | Monitoring engine |  | Threshold hysteresis engine ingesting plugin alert levels, collapsing transitions into ongoing and resolved incidents, and scheduling configured alert actions. | glances/alerts.py, glances/alerts_incidents.py | `[{"at": "glances/alerts.py:343", "has": "async def ingest_plugin("}, {"at": "glances/alerts.py:197", "has": "def get_history(self)"}]` |  |  |  |  |  |  |
| Alert shell actions | funzionalità |  | Monitoring engine |  | Bounded worker pool rendering Mustache templates via chevron and executing configured shell commands safely through secure_popen on alert transitions. | glances/actions | `[{"at": "glances/actions/shell/__init__.py:68", "has": "class ShellAction(GlancesActionBase):"}, {"at": "glances/actions/shell/__init__.py:76", "has": "ThreadPoolExecutor(max_workers=_MAX_CONCURRENT_COMMANDS"}]` |  |  |  |  |  |  |
| Application monitoring processes | funzionalità |  | Monitoring engine |  | AMP subsystem matching running processes against regex rules and polling Nginx stub status, systemd, System V, or custom commands. | glances/amps, glances/amps_list.py | `[{"at": "glances/amps_list.py:54", "has": "class AmpsList:"}, {"at": "glances/amps/nginx/__init__.py:69", "has": "res = requests.get(self.get('status_url')"}]` |  |  |  |  |  |  |
| In-memory runtime stores | database |  | Glances | Host operating system | Process-local in-memory stores shared locklessly between the asyncio scheduler, curses TUI, REST API, MCP server, and exporters. | glances/stats_store.py, glances/history.py, glances/alerts.py, glances/servers_list.py | `[{"at": "glances/stats_store.py:45", "has": "class StatsStore:"}, {"at": "glances/history.py:94", "has": "class HistoryStore:"}]` |  |  |  |  |  |  |
| Plugin stats snapshot | entità |  | In-memory runtime stores | In-memory runtime stores | Latest published metric payload per plugin along with a monotonic revision counter for lockless reads. | glances/stats_store.py, store:stats_store/plugins | `[{"at": "glances/stats_store.py:53", "has": "async def set(self, plugin_name: str, data: PluginData)"}, {"at": "glances/stats_store.py:79", "has": "def get(self, plugin_name: str"}]` |  |  |  |  |  |  |
| Metric history ring buffer | entità |  | In-memory runtime stores | In-memory runtime stores | Bounded columnar time series of historised plugin fields (default 1200 points per plugin). | glances/history.py, store:history_store/series | `[{"at": "glances/history.py:46", "has": "DEFAULT_HISTORY_SIZE = 1200"}, {"at": "glances/history.py:104", "has": "def record("}]` |  |  |  |  |  |  |
| Alert incident log | entità |  | In-memory runtime stores | In-memory runtime stores | In-memory ring buffer of alert level transitions (default 200 events) and collapsed active/resolved incidents. | glances/alerts.py, glances/alerts_incidents.py, store:alerts/history | `[{"at": "glances/alerts.py:59", "has": "_DEFAULT_HISTORY_SIZE = 200"}, {"at": "glances/alerts.py:197", "has": "def get_history(self)"}]` |  |  |  |  |  |  |
| Server browser directory | entità |  | In-memory runtime stores | In-memory runtime stores | In-memory list of static and Zeroconf-discovered remote Glances v5 servers with their latest polled column values and online status. | glances/servers_list.py, store:servers_list/servers | `[{"at": "glances/servers_list.py:164", "has": "class ServersPoller:"}, {"at": "glances/servers_list.py:109", "has": "The `/api/5/serverslist` item"}]` |  |  |  |  |  |  |
| Terminal UI | applicazione |  | Glances | Terminal | Interactive curses terminal application supporting local monitoring, remote REST client mode (-c), and multi-server discovery browser mode (--browser). | glances/outputs/glances_curses.py, glances/outputs/curses_renderer.py, glances/outputs/curses_formatters.py, glances/outputs/glances_bars.py, glances/outputs/glances_unicode.py, glances/outputs/browser_curses.py, glances/client.py, glances/servers_list.py, glances/zeroconf.py | `[{"at": "glances/main.py:1938", "has": "Starting Glances %s in TUI mode"}, {"at": "glances/outputs/browser_curses.py:151", "has": "class BrowserTui:"}]` |  |  |  |  |  |  |
| Main curses dashboard | schermata |  | Terminal UI | Terminal | Responsive curses monitoring screen painting header, top metrics, left sidebar, process/container tables, alerts, and interactive hotkeys in a worker thread. | glances/outputs/glances_curses.py, glances/outputs/curses_renderer.py, glances/outputs/curses_formatters.py, glances/outputs/glances_bars.py, glances/outputs/glances_unicode.py | `[{"at": "glances/outputs/glances_curses.py:1888", "has": "def _build_fitted_frame("}, {"at": "glances/outputs/glances_curses.py:2226", "has": "def _paint("}]` |  |  |  |  |  |  |
| Curses server browser | schermata |  | Terminal UI | Terminal | Multi-server curses overview listing static and Zeroconf-discovered Glances v5 hosts and opening a remote client TUI on selection. | glances/outputs/browser_curses.py | `[{"at": "glances/outputs/browser_curses.py:151", "has": "class BrowserTui:"}, {"at": "glances/outputs/browser_curses.py:205", "has": "servers = order_servers(self._poller.servers, self.order)"}]` |  |  |  |  |  |  |
| Remote REST client | funzionalità |  | Terminal UI |  | HTTP/REST v5 client polling remote Glances servers with JWT Bearer authentication, Zeroconf LAN discovery, and optional client-side export. | glances/client.py, glances/servers_list.py, glances/zeroconf.py | `[{"at": "glances/client.py:141", "has": "url = f\"{self.base_url}/api/5/token\""}, {"at": "glances/servers_list.py:213", "has": "status = conn.get_json(\"/status\")"}]` |  |  |  |  |  |  |
| Web server and API | servizio o API |  | Glances |  | FastAPI and Uvicorn HTTP/HTTPS server on port 61208 serving REST API v5, security middlewares, static Web UI assets, optional MCP server, and Zeroconf announcements. | glances/webserver.py, glances/routes.py, glances/security.py, glances/ratelimit.py, glances/outputs/glances_mcp.py, glances/outputs/mcp_adapter.py, glances/outputs/restful_doc.py, glances/zeroconf.py, generate_openapi.py | `[{"at": "glances/webserver.py:121", "has": "def build_app("}, {"at": "glances/main.py:85", "has": "_DEFAULT_PORT = 61208"}]` |  |  |  |  |  |  |
| HTTP security and authentication | autenticazione |  | Web server and API |  | Middleware stack enforcing security headers, TrustedHost DNS-rebinding protection, CORS, rate limiting, and Basic/JWT Bearer authentication with PBKDF2-SHA256 hashes. | glances/security.py, glances/ratelimit.py, glances/webserver.py | `[{"at": "glances/webserver.py:178", "has": "_wire_cors(app, config)"}, {"at": "glances/webserver.py:76", "has": "UNAUTH_PATHS: frozenset[str] = frozenset({\"/status\", \"/healthz\", f\"/api/{__apiversion__}/token\"})"}]` |  |  |  |  |  |  |
| REST API v5 endpoints | servizio o API |  | Web server and API |  | FastAPI router mounted under /api/5 plus health probes and OpenAPI documentation serving live stats, history, alerts, config, process controls, and LLM report triggers. | glances/routes.py, glances/webserver.py, glances/outputs/restful_doc.py, generate_openapi.py | `[{"at": "glances/routes.py:282", "has": "router = APIRouter(prefix=f\"/api/{__apiversion__}\", tags=[\"v5\"])"}, {"at": "glances/webserver.py:709", "has": "app.add_api_route(\"/status\", status_handler"}]` | GET /status, GET /healthz, GET /, GET /browser, POST /api/5/token, GET /api/5/pluginslist, GET /api/5/all, GET /api/5/all/msgpack, GET /api/5/all/limits, GET /api/5/all/info, GET /api/5/alert, GET /api/5/alert/incidents, GET /api/5/serverslist, GET /api/5/config, GET /api/5/args, GET /api/5/theme, GET /api/5/{plugin_name}, GET /api/5/{plugin_name}/info, GET /api/5/{plugin_name}/limits, GET /api/5/{plugin_name}/history, GET /api/5/{plugin_name}/top/{n}, GET /api/5/{plugin_name}/{field}, GET /api/5/{plugin_name}/{field}/value/{value:path}, GET /api/5/{plugin_name}/{field}/{pk_value:path}, POST /api/5/processes/sort/{key}, POST /api/5/processes/extended/{pid}, POST /api/5/processes/extended/disable, POST /api/5/llm_reporter/request |  |  |  |  |  |
| MCP server endpoint | servizio o API |  | Web server and API |  | Optional Model Context Protocol server mounted at /mcp (Streamable HTTP) and /mcp/sse (SSE) exposing read-only Glances resources, filtered query tools, and analysis prompts. | glances/outputs/glances_mcp.py, glances/outputs/mcp_adapter.py | `[{"at": "glances/outputs/glances_mcp.py:62", "has": "class GlancesMcpServer:"}, {"at": "glances/outputs/mcp_adapter.py:65", "has": "class McpPluginView:"}]` |  |  |  |  |  |  |
| Zeroconf LAN announcer | funzionalità |  | Web server and API |  | Optional mDNS service announcer advertising _glances._tcp.local. (api=5, protocol=rest) for non-loopback servers so browsers on the LAN can discover them. | glances/zeroconf.py | `[{"at": "glances/zeroconf.py:79", "has": "class Announcer:"}, {"at": "glances/main.py:1839", "has": "await asyncio.to_thread(announcer.start, host, port)"}]` |  |  |  |  |  |  |
| Web UI | applicazione |  | Glances | Browser | Self-hosted Vue 3 and Webpack 5 single-page application bundled into glances/outputs/static/public/ and served by FastAPI at / and /browser. | glances/outputs/static | `[{"at": "glances/outputs/static/package.json:4", "has": "\"vue\": \"^3.5.45\""}, {"at": "glances/outputs/static/webpack.config.js:34", "has": "glances: \"./js/app.js\""}]` |  |  |  |  |  |  |
| Web monitoring dashboard | schermata |  | Web UI | Browser | Main browser dashboard polling /api/5/all and /api/5/alert/incidents, rendering 30+ plugin cards, applying themes and responsive degradation, and invoking process sort, pin, and AI report controls. | glances/outputs/static/templates/index.html, glances/outputs/static/js/app.js, glances/outputs/static/js/AppShell.vue, glances/outputs/static/js/CollectionBlock.vue, glances/outputs/static/js/PluginAlert.vue, glances/outputs/static/js/PluginProcesslist.vue, glances/outputs/static/js/PluginCpu.vue, glances/outputs/static/js/PluginMem.vue, glances/outputs/static/js/PluginContainers.vue, glances/outputs/static/css/glances.css | `[{"at": "glances/outputs/static/js/app.js:15", "has": "createApp(AppShell).directive(\"history\", vHistory).mount(\"#app\")"}, {"at": "glances/outputs/static/templates/index.html:26", "has": "<title>Glances</title>"}]` |  |  |  |  |  |  |
| Metric history modal | schermata |  | Web UI | Browser | Interactive SVG time-series chart modal opened from any historised metric cell, displaying threshold-colored curves fetched from /api/5/{plugin}/history and /limits. | glances/outputs/static/js/HistoryModal.vue, glances/outputs/static/js/history.js, glances/outputs/static/js/history_state.js | `[{"at": "glances/outputs/static/js/HistoryModal.vue:57", "has": "import { fetchSeries, fetchThresholds } from \"./history.js\";"}, {"at": "glances/outputs/static/js/history.js:38", "has": "getJson(`api/5/${encodeURIComponent(plugin)}/history?${query}`)"}]` |  |  |  |  |  |  |
| Web central browser | schermata |  | Web UI | Browser | Multi-server overview page served at /browser when started with `-s --browser`, polling /api/5/serverslist to display remote host health and links. | glances/outputs/static/templates/browser.html, glances/outputs/static/js/browser_app.js, glances/outputs/static/js/BrowserPage.vue, glances/outputs/static/js/browser.js | `[{"at": "glances/outputs/static/js/browser_app.js:8", "has": "createApp(BrowserPage).mount(\"#app\")"}, {"at": "glances/outputs/static/js/BrowserPage.vue:96", "has": "const servers = await getJson(\"api/5/serverslist\");"}]` |  |  |  |  |  |  |
| Web UI API client | funzionalità |  | Web UI |  | Browser fetch client validating REST API v5 payloads, distinguishing offline states from per-plugin errors, loading theme CSS and field schemas, and posting sort/pin/report requests. | glances/outputs/static/js/api.js, glances/outputs/static/js/labels.js, glances/outputs/static/js/theme.js, glances/outputs/static/js/refresh.js, glances/outputs/static/js/hotkeys.js | `[{"at": "glances/outputs/static/js/api.js:257", "has": "all = await getJson(\"api/5/all\");"}, {"at": "glances/outputs/static/js/theme.js:9", "has": "const { name, css } = await resolveTheme();"}]` |  |  |  |  |  |  |
| CLI and Python library | funzionalità |  | Glances |  | Command-line dispatcher for all Glances execution modes, non-interactive stdout/fetch/issue outputs, password hashing utility, and the embeddable Python API. | glances/__init__.py, glances/__main__.py, glances/main.py, glances/outputs/stdout.py, glances/outputs/fetch.py, glances/outputs/issue.py, glances/api.py, glances/api_doc.py, run.py, run-venv.py | `[{"at": "glances/main.py:1886", "has": "def main(argv: list[str] \| None = None) -> int:"}, {"at": "glances/api.py:64", "has": "class PluginView(Mapping):"}]` |  |  |  |  |  |  |
| CLI entrypoint | funzionalità |  | CLI and Python library |  | Argument parser and runtime assembler launching TUI, server/Web UI/MCP, remote client, multi-server browser, stdout, fetch, issue, or password-hashing modes. | glances/__init__.py, glances/__main__.py, glances/main.py, run.py, run-venv.py | `[{"at": "glances/main.py:205", "has": "def build_parser() -> argparse.ArgumentParser:"}, {"at": "glances/main.py:1893", "has": "if args.set_password:"}]` |  |  |  |  |  |  |
| Stdout and fetch outputs | funzionalità |  | CLI and Python library |  | Non-interactive terminal printers for --stdout, --stdout-json, --stdout-csv, sandboxed Jinja2 --fetch summaries, and --issue diagnostic reports. | glances/outputs/stdout.py, glances/outputs/fetch.py, glances/outputs/issue.py, conf/fetch-templates | `[{"at": "glances/outputs/stdout.py:115", "has": "def render_json("}, {"at": "glances/outputs/fetch.py:208", "has": "env = jinja2.sandbox.SandboxedEnvironment("}]` |  |  |  |  |  |  |
| Embeddable Python API | servizio o API |  | CLI and Python library |  | In-process Python library (GlancesAPI) owning a background asyncio event loop thread for on-demand or scheduled plugin reads without side effects. | glances/api.py, glances/api_doc.py | `[{"at": "glances/api.py:53", "has": "from glances.main import _global_refresh, attach_alerts, attach_history, discover_plugin_classes"}, {"at": "glances/api.py:88", "has": "payload = copy.deepcopy(plugin.get_api_payload())"}]` |  |  |  |  |  |  |
| Metric exporters | funzionalità |  | Glances |  | Pluggable export subsystem with 24 modules sharing GlancesExportBase to write collected stats to databases, brokers, monitoring backends, HTTP endpoints, or local files. | glances/exports | `[{"at": "glances/exports/export_base.py:423", "has": "def update(self, plugins: list[GlancesPluginBase])"}, {"at": "glances/main.py:1071", "has": "def discover_exporters("}]` |  |  |  |  |  |  |
| Time-series and database exporters | funzionalità |  | Metric exporters |  | Database export backends streaming periodic metric snapshots into InfluxDB v1/v2/v3, TimescaleDB, ClickHouse, Elasticsearch, Cassandra, CouchDB, DuckDB, and MongoDB. | glances/exports/glances_influxdb, glances/exports/glances_influxdb2, glances/exports/glances_influxdb3, glances/exports/glances_timescaledb, glances/exports/glances_clickhouse, glances/exports/glances_elasticsearch, glances/exports/glances_cassandra, glances/exports/glances_couchdb, glances/exports/glances_duckdb, glances/exports/glances_mongodb | `[{"at": "glances/exports/glances_influxdb2/export.py:110", "has": "client = InfluxDBClient("}, {"at": "glances/exports/glances_clickhouse/export.py:100", "has": "import clickhouse_connect"}]` |  |  |  |  |  |  |
| Monitoring and HTTP exporters | funzionalità |  | Metric exporters |  | Monitoring export backends serving a Prometheus scrape endpoint or pushing metrics to Graphite, StatsD, OpenTSDB, Riemann, and custom RESTful webhooks. | glances/exports/glances_prometheus, glances/exports/glances_graphite, glances/exports/glances_statsd, glances/exports/glances_opentsdb, glances/exports/glances_riemann, glances/exports/glances_restful | `[{"at": "glances/exports/glances_prometheus/export.py:82", "has": "start_http_server(port=int(self.port), addr=self.host)"}, {"at": "glances/exports/glances_restful/export.py:69", "has": "response = requests.post(self.url"}]` |  |  |  |  |  |  |
| Message broker exporters | funzionalità |  | Metric exporters |  | Pub/sub export backends publishing metric messages to Kafka, MQTT, NATS, RabbitMQ, and ZeroMQ. | glances/exports/glances_kafka, glances/exports/glances_mqtt, glances/exports/glances_nats, glances/exports/glances_rabbitmq, glances/exports/glances_zeromq | `[{"at": "glances/exports/glances_kafka/export.py:58", "has": "client = KafkaProducer("}, {"at": "glances/exports/glances_nats/export.py:154", "has": "self._run(self._publish("}]` |  |  |  |  |  |  |
| Local file exporters | funzionalità |  | Metric exporters |  | File export backends writing stats snapshots to CSV, newline-delimited JSON, and Pygal SVG graphs on disk. | glances/exports/glances_csv, glances/exports/glances_json, glances/exports/glances_graph | `[{"at": "glances/exports/glances_csv/export.py:96", "has": "self.writer = csv.writer(self.csv_file)"}, {"at": "glances/exports/glances_graph/export.py:179", "has": "self._write(f\"{plugin.plugin_name}.svg\", chart.render())"}]` |  |  |  |  |  |  |
| Packaging and container delivery | funzionalità |  | Glances |  | Build, CI/CD, Docker image (Alpine and Ubuntu minimal/full/dev), Docker Compose, Snapcraft, and PyPI release definitions. | docker-files, docker-compose, docker-bin.sh, snap, .github, Makefile, pyproject.toml | `[{"at": "docker-files/alpine.Dockerfile:125", "has": "CMD [\"/bin/sh\", \"-c\", \"/venv/bin/python${PYTHON_VERSION} -m glances ${GLANCES_OPT}\"]"}, {"at": ".github/workflows/ci.yml:23", "has": "uses: ./.github/workflows/quality.yml"}]` |  |  |  |  |  |  |
| System operator | attore | external |  |  | Administrator or user monitoring hosts interactively through the curses TUI, the Web UI, or CLI commands. |  | `[{"at": "glances/main.py:206", "has": "parser = argparse.ArgumentParser("}]` |  | glances/main.py:206, glances/outputs/static/templates/index.html:26 |  |  |  |  |
| AI assistant client | attore | external |  |  | External MCP client (such as OpenCode or an LLM agent) querying Glances resources, tools, and diagnostic prompts. |  | `[{"at": "glances/main.py:175", "has": "opencode mcp add glances"}]` |  | glances/outputs/glances_mcp.py:62, glances/main.py:175 |  |  |  |  |
| Developer | attore | external |  |  | Maintainer or contributor running tests, linting, Web UI builds, and pushing releases through CI. |  | `[{"at": "Makefile:102", "has": "test: ## Run All unit tests"}]` |  | Makefile:102, .github/workflows/ci.yml:3 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Curses-capable local or SSH terminal hosting the Glances TUI, server browser, and CLI commands. |  | `[{"at": "pyproject.toml:5", "has": "Environment :: Console :: Curses"}]` |  | pyproject.toml:5, glances/outputs/glances_curses.py:25 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser executing the Vue 3 Web UI dashboard, history modal, and Central Browser page. |  | `[{"at": "pyproject.toml:6", "has": "Environment :: Web Environment"}]` |  | pyproject.toml:6, glances/outputs/static/templates/index.html:2 |  |  |  |  |
| Host operating system | dispositivo | external |  |  | Local host kernel, /proc and /sys filesystems, hardware sensors, GPUs, disks, network interfaces, and processes queried by Glances plugins and shell actions. |  | `[{"at": "glances/__init__.py:27", "has": "from psutil import __version__ as psutil_version"}]` |  | glances/__init__.py:27, glances/plugins/plugin/base.py:481 |  |  |  |  |
| Glances configuration file | filesystem | external |  |  | INI configuration file (glances.conf at -C path, $XDG_CONFIG_HOME/glances/glances.conf, or /etc/glances/glances.conf) plus optional custom CSS theme files. |  | `[{"at": "glances/config.py:171", "has": "SYSTEM_CONFIG_PATH: Path = Path(\"/etc/glances/glances.conf\")"}]` |  | glances/config.py:171, glances/config.py:275 |  |  |  |  |
| Glances log file | filesystem | external |  |  | Owner-only (0600) rotating log file written under $XDG_CACHE_HOME/glances or ~/.local/share/glances. |  | `[{"at": "glances/logger.py:59", "has": "os.open(path, flags \| getattr(os, 'O_NOFOLLOW', 0), 0o600)"}]` |  | glances/logger.py:32, glances/logger.py:59 |  |  |  |  |
| Export output files | filesystem | external |  |  | CSV spreadsheets, newline-delimited JSON files, and Pygal SVG chart files written by local file exporters. |  | `[{"at": "glances/exports/glances_json/export.py:67", "has": "with open(self.json_filename, \"wb\") as json_file:"}]` |  | glances/exports/glances_csv/export.py:92, glances/exports/glances_json/export.py:67, glances/exports/glances_graph/export.py:179 |  |  |  |  |
| Docker | altro | external |  |  | Docker daemon queried for container list and live CPU, memory, I/O, and network statistics. |  | `[{"at": "glances/plugins/containers/engines/docker.py:271", "has": "docker.DockerClient(base_url=self.url)"}]` |  | glances/plugins/containers/engines/docker.py:271 | docker | piattaforma di integrazione | container runtime monitored for container stats | Unix socket or TCP API via docker-py |
| Podman | altro | external |  |  | Podman socket API queried for container list and resource usage. |  | `[{"at": "glances/plugins/containers/engines/podman.py:315", "has": "self.client = PodmanClient(base_url=self.url)"}]` |  | glances/plugins/containers/engines/podman.py:315 | podman | piattaforma di integrazione | rootless or system container runtime monitored for container stats | Unix socket REST API via podman-py |
| lxd | altro | external |  |  | LXD daemon queried for system container metrics. |  | `[{"at": "glances/plugins/containers/model.py:29", "has": "from glances.plugins.containers.engines.lxd import LxdEngineMonitor"}]` |  | glances/plugins/containers/model.py:29 | lxd | piattaforma di integrazione | system container manager monitored for container stats | Unix socket API via pylxd |
| libvirt and Multipass | altro | external |  |  | Local QEMU/KVM libvirt (virsh) and Ubuntu Multipass VM managers inspected by the vms plugin. |  | `[{"at": "glances/plugins/vms/engines/multipass.py:22", "has": "MULTIPASS_PATH = '/snap/bin/multipass'"}]` |  | glances/plugins/vms/engines/virsh.py:24, glances/plugins/vms/engines/multipass.py:22 |  | piattaforma di integrazione | hypervisor and VM managers queried for virtual machine state | local CLI subprocess calls (virsh, multipass) |
| Prometheus | servizio o API | external |  |  | Prometheus server scraping metrics exposed by Glances' embedded prometheus_client HTTP server. |  | `[{"at": "glances/exports/glances_prometheus/export.py:82", "has": "start_http_server(port=int(self.port), addr=self.host)"}]` |  | glances/exports/glances_prometheus/export.py:82 | prometheus | piattaforma di integrazione | time-series monitoring scraper pulling exposed metrics | HTTP pull scrape on prometheus_client HTTP server |
| InfluxDB | database | external |  |  | InfluxDB v1, v2, or v3 Core time-series database receiving periodic Glances metric exports. |  | `[{"at": "glances/exports/glances_influxdb3/export.py:79", "has": "db = InfluxDBClient3("}]` |  | glances/exports/glances_influxdb/export.py:85, glances/exports/glances_influxdb2/export.py:110, glances/exports/glances_influxdb3/export.py:79 | influxdb | piattaforma di integrazione | time-series database receiving exported metrics (v1, v2, v3) | HTTP/Flight line-protocol writes via influxdb SDKs |
| TimescaleDB | database | external |  |  | TimescaleDB/PostgreSQL database storing exported Glances metric rows. |  | `[{"at": "glances/exports/glances_timescaledb/export.py:20", "has": "psycopg.sql.Placeholder"}]` |  | glances/exports/glances_timescaledb/export.py:76 | timescaledb | piattaforma di integrazione | PostgreSQL time-series database receiving exported metrics | SQL inserts over psycopg |
| ClickHouse | database | external |  |  | ClickHouse analytical database receiving exported system metrics. |  | `[{"at": "glances/exports/glances_clickhouse/export.py:100", "has": "import clickhouse_connect"}]` |  | glances/exports/glances_clickhouse/export.py:100 | clickhouse | piattaforma di integrazione | columnar analytical database receiving exported metrics | HTTP client inserts via clickhouse-connect |
| Elasticsearch | database | external |  |  | Elasticsearch cluster indexing Glances metric documents. |  | `[{"at": "glances/exports/glances_elasticsearch/export.py:40", "has": "class Export(GlancesExportBase):"}]` |  | glances/exports/glances_elasticsearch/export.py:40 | elasticsearch | piattaforma di integrazione | search and analytics engine indexing exported metrics | HTTP REST indexing via elasticsearch-py |
| Apache Cassandra | database | external |  |  | Cassandra or ScyllaDB cluster storing exported metric time series. |  | `[{"at": "glances/exports/glances_cassandra/export.py:111", "has": "cluster = Cluster("}]` |  | glances/exports/glances_cassandra/export.py:111 | apache_cassandra | piattaforma di integrazione | wide-column database receiving exported metrics | CQL writes via cassandra-driver |
| Apache CouchDB | database | external |  |  | CouchDB server storing exported Glances documents. |  | `[{"at": "glances/exports/glances_couchdb/export.py:63", "has": "self.server = pycouchdb.Server(server_uri)"}]` |  | glances/exports/glances_couchdb/export.py:63 | apache_couchdb | piattaforma di integrazione | document database receiving exported metrics | HTTP document writes via pycouchdb |
| DuckDB | database | external |  |  | Local DuckDB database file receiving exported Glances metric tables. |  | `[{"at": "glances/exports/glances_duckdb/export.py:103", "has": "client = duckdb.connect(database=self.database)"}]` |  | glances/exports/glances_duckdb/export.py:103 | duckdb | piattaforma di integrazione | embedded analytical database storing exported metrics | in-process SQL writes via duckdb |
| MongoDB | database | external |  |  | MongoDB server storing exported metric documents. |  | `[{"at": "glances/exports/glances_mongodb/export.py:58", "has": "client = pymongo.MongoClient("}]` |  | glances/exports/glances_mongodb/export.py:58 | mongodb | piattaforma di integrazione | document database receiving exported metrics | wire-protocol inserts via pymongo |
| Apache Kafka | coda | external |  |  | Kafka broker receiving JSON metric messages from Glances. |  | `[{"at": "glances/exports/glances_kafka/export.py:58", "has": "client = KafkaProducer("}]` |  | glances/exports/glances_kafka/export.py:58 | apache_kafka | piattaforma di integrazione | distributed event broker receiving metric messages | producer publish via kafka-python |
| Nats | coda | external |  |  | NATS messaging server receiving JSON metric payloads per plugin subject. |  | `[{"at": "glances/exports/glances_nats/export.py:154", "has": "self._run(self._publish("}]` |  | glances/exports/glances_nats/export.py:154 | nats | piattaforma di integrazione | messaging broker receiving metric subjects | async publish via nats-py |
| RabbitMQ | coda | external |  |  | RabbitMQ broker receiving exported metric messages. |  | `[{"at": "glances/exports/glances_rabbitmq/export.py:69", "has": "self.connection = pika.BlockingConnection(parameters)"}]` |  | glances/exports/glances_rabbitmq/export.py:69 | rabbitmq | piattaforma di integrazione | AMQP message broker receiving metric messages | AMQP publish via pika |
| MQTT and ZeroMQ messaging | coda | external |  |  | MQTT brokers and ZeroMQ subscribers receiving exported metric frames. |  | `[{"at": "glances/exports/glances_mqtt/export.py:90", "has": "import paho.mqtt.client as paho"}, {"at": "glances/exports/glances_zeromq/export.py:55", "has": "self.context = zmq.Context()"}]` |  | glances/exports/glances_mqtt/export.py:90, glances/exports/glances_zeromq/export.py:55 |  | piattaforma di integrazione | pub/sub messaging targets for exported metrics | MQTT publish via paho-mqtt and ZMQ PUB socket via pyzmq |
| Graphite | altro | external |  |  | Graphite Carbon receiver ingesting exported Glances metrics. |  | `[{"at": "glances/exports/glances_graphite/export.py:44", "has": "class Export(GlancesExportBase):"}]` |  | glances/exports/glances_graphite/export.py:44 | graphite | piattaforma di integrazione | time-series monitoring backend receiving metric lines | Carbon TCP protocol via graphitesender |
| OpenTSDB | altro | external |  |  | OpenTSDB server ingesting exported Glances metrics. |  | `[{"at": "glances/exports/glances_opentsdb/export.py:69", "has": "return potsdb.Client(self.host"}]` |  | glances/exports/glances_opentsdb/export.py:69 | opentsdb | piattaforma di integrazione | time-series database receiving metric points | TCP puts via potsdb |
| StatsD, Riemann, and RESTful receivers | servizio o API | external |  |  | StatsD daemons, Riemann event processors, and user-configured HTTP POST webhook endpoints receiving exported metrics. |  | `[{"at": "glances/exports/glances_riemann/export.py:52", "has": "return bernhard.Client(host=self.host"}, {"at": "glances/exports/glances_restful/export.py:69", "has": "response = requests.post(self.url"}]` |  | glances/exports/glances_statsd/export.py:42, glances/exports/glances_riemann/export.py:52, glances/exports/glances_restful/export.py:69 |  | piattaforma di integrazione | external monitoring and HTTP webhook receivers for exported metrics | UDP StatsD, Riemann TCP/protobuf, and HTTP POST JSON |
| Openai | servizio o API | external |  |  | OpenAI (or OpenAI-compatible / LiteLLM-routed) language model API generating Glances health summaries. |  | `[{"at": "glances/plugins/llm_reporter/llm_reporter.py:194", "has": "client = sdk.OpenAI("}]` |  | glances/plugins/llm_reporter/llm_reporter.py:194 | openai | provider | LLM API generating on-demand system health reports | HTTPS chat completion API via openai or litellm SDK |
| Anthropic | servizio o API | external |  |  | Anthropic Claude API generating Glances health summaries. |  | `[{"at": "glances/plugins/llm_reporter/llm_reporter.py:177", "has": "client = sdk.Anthropic("}]` |  | glances/plugins/llm_reporter/llm_reporter.py:177 | anthropic | provider | LLM API generating on-demand system health reports | HTTPS Messages API via anthropic SDK |
| Ollama | servizio o API | external |  |  | Local Ollama inference server generating Glances health summaries without cloud credentials. |  | `[{"at": "glances/plugins/llm_reporter/llm_reporter.py:35", "has": "_OLLAMA_DEFAULT_BASE_URL = \"http://localhost:11434/v1\""}]` |  | glances/plugins/llm_reporter/llm_reporter.py:35 | ollama | provider | local LLM server generating on-demand system health reports | HTTP OpenAI-compatible API at localhost:11434/v1 |
| AWS EC2 metadata service | servizio o API | external |  |  | Link-local AWS EC2 instance metadata service probed once at startup by the cloud plugin. |  | `[{"at": "glances/plugins/cloud/model.py:82", "has": "url=\"http://169.254.169.254/latest/meta-data\""}]` |  | glances/plugins/cloud/model.py:81 | aws | piattaforma di integrazione | cloud instance metadata endpoint for EC2 host identification | HTTP GET to 169.254.169.254/latest/meta-data |
| OpenStack metadata service | altro | external |  |  | Link-local OpenStack instance metadata service probed once at startup by the cloud plugin. |  | `[{"at": "glances/plugins/cloud/model.py:72", "has": "url=\"http://169.254.169.254/openstack/latest/meta-data\""}]` |  | glances/plugins/cloud/model.py:71 | openstack | piattaforma di integrazione | cloud instance metadata endpoint for OpenStack host identification | HTTP GET to 169.254.169.254/openstack/latest/meta-data |
| Public IP lookup API | servizio o API | external |  |  | Configured public IP JSON endpoint (optional, SSRF-guarded against internal addresses) polled periodically by the ip plugin. |  | `[{"at": "glances/plugins/ip/model.py:318", "has": "self._opener.open(Request(self.public_api"}]` |  | glances/plugins/ip/model.py:318 |  | provider | HTTP JSON service returning the host public IP and geolocation | SSRF-guarded HTTP/HTTPS GET via urllib |
| Nginx | servizio o API | external |  |  | Nginx stub_status HTTP endpoint polled when the Nginx process is matched by the AMP subsystem. |  | `[{"at": "glances/amps/nginx/__init__.py:69", "has": "res = requests.get(self.get('status_url')"}]` |  | glances/amps/nginx/__init__.py:69 | nginx | piattaforma di integrazione | web server status endpoint queried by the Nginx AMP | HTTP GET via requests |
| Remote Glances servers | servizio o API | external |  |  | Remote Glances v5 server instances polled over /status and /api/5/* by `-c` client mode and `--browser` mode. |  | `[{"at": "glances/client.py:435", "has": "self.connection.get_json, \"/api/5/all\""}]` |  | glances/client.py:435, glances/servers_list.py:213 |  | piattaforma di integrazione | peer Glances v5 REST servers monitored by client and browser modes | HTTP/HTTPS REST API v5 calls and Zeroconf mDNS discovery |
| Docker Hub | altro | external |  |  | Docker Hub registry receiving multi-arch Alpine and Ubuntu images for nicolargo/glances. |  | `[{"at": ".github/workflows/build_docker.yml:6", "has": "DEFAULT_DOCKER_IMAGE: nicolargo/glances"}]` |  | .github/workflows/build_docker.yml:6, .github/workflows/build_docker.yml:102 | docker-hub | provider | container image registry hosting official Alpine and Ubuntu Glances images | GitHub Actions docker/build-push-action push |
| PyPI package registry | servizio o API | external |  |  | PyPI and TestPyPI registries receiving built Glances wheels and source tarballs on tags and develop pushes. |  | `[{"at": ".github/workflows/build.yml:63", "has": "pypa/gh-action-pypi-publish"}]` |  | .github/workflows/build.yml:63, .github/workflows/build.yml:89 |  | provider | Python package registry receiving built source and wheel distributions | OIDC trusted publishing via pypa/gh-action-pypi-publish |

## 4. Flows

### REST API and Web UI authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | System operator, Web UI API client, HTTP security and authentication, Configuration loader, REST API v5 endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web UI API client | API or browser request with Basic or Bearer credentials |

**Effects**

| kind | node | what |
| --- | --- | --- |
| response | REST API v5 endpoints | Authorized request reaches /api/5/* or returns 401/429 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | Web UI API client | HTTP Basic credentials or Bearer JWT header | attiva | glances/outputs/static/js/api.js:41 | response = await fetch(path); |
| 2 | Web UI API client | HTTP security and authentication | authenticated HTTP request to /api/5/* | chiama | glances/webserver.py:654 | async def authenticate(request: |
| 3 | Configuration loader | HTTP security and authentication | configured username, PBKDF2 password hash, and JWT settings | legge | glances/webserver.py:628 | password_hash = |
| 4 | HTTP security and authentication | REST API v5 endpoints | verified request forwarded to route handler | chiama | glances/webserver.py:189 | app.include_router(build_router()) |

### JWT bearer token issuance

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Remote REST client, REST API v5 endpoints, HTTP security and authentication, Configuration loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | REST API v5 endpoints | POST /api/5/token with Basic credentials |

**Effects**

| kind | node | what |
| --- | --- | --- |
| response | HTTP security and authentication | Signed JWT bearer token and expiry returned to caller |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Remote REST client | REST API v5 endpoints | POST /api/5/token with HTTP Basic Authorization header | chiama | glances/client.py:141 | url = f"{self.base_url}/api/5/token" |
| 2 | Configuration loader | REST API v5 endpoints | configured username and PBKDF2 password hash | legge | glances/routes.py:288 | password_hash = config.get("outputs", "password", "") |
| 3 | REST API v5 endpoints | HTTP security and authentication | Basic credentials verified and signed into JWT access token | chiama | glances/routes.py:308 | await check_basic(user, password, expected_user, password_hash) |

### Password hash generation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | System operator, CLI entrypoint, HTTP security and authentication |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI entrypoint | glances --set-password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | HTTP security and authentication | PBKDF2-SHA256 hash printed for [outputs] password in glances.conf |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | CLI entrypoint | glances --set-password interactive prompt | attiva | glances/main.py:1893 | if args.set_password: |
| 2 | CLI entrypoint | HTTP security and authentication | plaintext password to hash with PBKDF2-SHA256 | chiama | glances/main.py:1131 | stored = hash_password(password) |

### Scheduled plugin metric collection

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Async scheduler, Host operating system, Core system plugins, Plugin stats snapshot, Metric history ring buffer, Alert state machine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Async scheduler | Per-plugin refresh interval loop (default 2 s) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin stats snapshot | Latest plugin snapshot published and revision incremented |
| state change | Metric history ring buffer | New timestamped points appended to ring buffer |
| state change | Alert state machine | Plugin alert levels ingested |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Async scheduler | Core system plugins | periodic per-plugin update tick | attiva | glances/scheduler.py:335 | await entry.plugin.update() |
| 2 | Host operating system | Core system plugins | CPU, memory, disk, network, sensor, and process readings | legge | glances/plugins/plugin/base.py:481 | async def update(self) |
| 3 | Core system plugins | Plugin stats snapshot | validated plugin stats payload and alert levels | scrive | glances/plugins/plugin/base.py:504 | await self.store.set(self.plugin_name, self._build_store_payload()) |
| 4 | Core system plugins | Metric history ring buffer | timestamped historised field samples | scrive | glances/plugins/plugin/base.py:508 | self.history.record(self.plugin_name, self._stats |
| 5 | Async scheduler | Alert state machine | updated plugin levels for hysteresis evaluation | chiama | glances/scheduler.py:342 | await self.alerts.ingest_plugin(entry.plugin) |

### Local terminal dashboard monitoring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System operator, CLI entrypoint, Plugin stats snapshot, Alert incident log, Main curses dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI entrypoint | glances (default TUI mode) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main curses dashboard | Fitted curses frame painted on terminal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | CLI entrypoint | glances invocation on terminal | attiva | glances/main.py:1938 | Starting Glances %s in TUI mode |
| 2 | CLI entrypoint | Main curses dashboard | curses TUI thread started alongside scheduler | attiva | glances/main.py:1831 | tui.start() |
| 3 | Plugin stats snapshot | Main curses dashboard | lockless stats snapshot and revision counter | legge | glances/outputs/glances_curses.py:1649 | self.store.revision != last_revision |
| 4 | Alert incident log | Main curses dashboard | active and recent alert incidents | legge | glances/outputs/glances_curses.py:1888 | def _build_fitted_frame( |

### Web dashboard live polling and theme setup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System operator, Web monitoring dashboard, Web UI API client, REST API v5 endpoints, Plugin stats snapshot, Alert incident log, Configuration loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web monitoring dashboard | GET / in web browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Web monitoring dashboard | Live metrics, theme, and alert banner rendered in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | Web monitoring dashboard | open Glances Web UI URL in browser | attiva | glances/webserver.py:407 | @app.get("/", response_class=FileResponse |
| 2 | Web monitoring dashboard | Web UI API client | bootstrap config, theme, args, pluginslist, and periodic poll ticks | chiama | glances/outputs/static/js/AppShell.vue:534 | Promise.all([resolveConfig(), applyTheme()]) |
| 3 | Web UI API client | REST API v5 endpoints | GET /status, /api/5/config, /theme, /args, /pluginslist, /all, /all/info, /alert/incidents | chiama | glances/outputs/static/js/api.js:257 | all = await getJson("api/5/all"); |
| 4 | Configuration loader | REST API v5 endpoints | public or redacted config and CSS theme | legge | glances/routes.py:485 | return config.as_dict_public() |
| 5 | Plugin stats snapshot | REST API v5 endpoints | all registered plugin payloads | legge | glances/routes.py:595 | payload = plugin.get_api_payload() |
| 6 | Alert incident log | REST API v5 endpoints | collapsed alert incidents envelope | legge | glances/routes.py:473 | return incidents_payload(alerts) |
| 7 | REST API v5 endpoints | Web monitoring dashboard | validated JSON stats and incident state rendered into plugin cards | trasferisce | glances/outputs/static/js/AppShell.vue:943 | const envelope = await getJson("api/5/alert/incidents"); |

### Metric history chart inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System operator, Web monitoring dashboard, Metric history modal, REST API v5 endpoints, Metric history ring buffer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web monitoring dashboard | Click historised cell in Web UI |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Metric history modal | Threshold-colored time-series chart rendered in modal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | Web monitoring dashboard | click on a historised metric cell | attiva | glances/outputs/static/js/app.js:15 | .directive("history", vHistory) |
| 2 | Web monitoring dashboard | Metric history modal | selected plugin, field, and optional item key | attiva | glances/outputs/static/js/AppShell.vue:99 | <HistoryModal :refresh="refresh \|\| 2" /> |
| 3 | Metric history modal | REST API v5 endpoints | GET /api/5/{plugin}/history and /api/5/{plugin}/limits | chiama | glances/outputs/static/js/HistoryModal.vue:198 | const points = await fetchSeries(target); |
| 4 | Metric history ring buffer | REST API v5 endpoints | columnar timestamps and series values | legge | glances/routes.py:146 | return plugin.get_history(nb=nb, field=field, item=item) |
| 5 | REST API v5 endpoints | Metric history modal | series points and threshold bands for SVG plotting | trasferisce | glances/outputs/static/js/HistoryModal.vue:169 | fetchThresholds(target).then |

### Process sorting and extended process pinning

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System operator, Web monitoring dashboard, Web UI API client, REST API v5 endpoints, Core system plugins |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web monitoring dashboard | Process sort hotkey/header click or row pin in Web UI |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Core system plugins | Server-wide process/container/VM sort order or pinned extended PID updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | Web monitoring dashboard | column sort click or process row pin selection | attiva | glances/outputs/static/js/PluginProcesslist.vue:244 | postJson(`api/5/processes/extended/${item.pid}`) |
| 2 | Web monitoring dashboard | Web UI API client | sort key or extended process PID toggle | chiama | glances/outputs/static/js/api.js:81 | postJson(`api/5/processes/sort/${encodeURIComponent(key)}`) |
| 3 | Web UI API client | REST API v5 endpoints | POST /api/5/processes/sort/{key} or /processes/extended/{pid}\|disable | chiama | glances/routes.py:237 | @router.post("/processes/sort/{key}") |
| 4 | REST API v5 endpoints | Core system plugins | global sort key or pinned extended_pid updated on glances_processes | scrive | glances/routes.py:246 | glances_processes.set_sort_key(key, key == "auto") |

### Remote server TUI client monitoring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System operator, CLI entrypoint, Remote REST client, Remote Glances servers, Plugin stats snapshot, Main curses dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI entrypoint | glances -c <host> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main curses dashboard | Remote server metrics and alerts rendered in local curses TUI |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | CLI entrypoint | glances -c <host> command | attiva | glances/main.py:1907 | if getattr(args, "client", None): |
| 2 | CLI entrypoint | Remote REST client | target URL, credentials, and refresh cadence | chiama | glances/main.py:1627 | source.connect() |
| 3 | Remote REST client | Remote Glances servers | GET /status, /api/5/all/info, /api/5/all, /api/5/alert, /api/5/alert/incidents | chiama | glances/client.py:435 | self.connection.get_json, "/api/5/all" |
| 4 | Remote Glances servers | Remote REST client | remote schema, stats payloads, and alert incidents | trasferisce | glances/client.py:409 | info = self.connection.get_json("/api/5/all/info") |
| 5 | Remote REST client | Plugin stats snapshot | mirrored remote payloads written to local client store | scrive | glances/main.py:1619 | source = RemoteSource(connection, store, host |
| 6 | Plugin stats snapshot | Main curses dashboard | remote host metrics rendered in client TUI | legge | glances/main.py:1640 | tui = Tui( |

### Multi-server discovery and central browser

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | System operator, Remote REST client, Remote Glances servers, Server browser directory, Curses server browser, REST API v5 endpoints, Web central browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Curses server browser | glances --browser |
| rotta | Web central browser | GET /browser |
| orario | Remote REST client | Background ServersPoller and Zeroconf discovery |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Curses server browser | Multi-server status table rendered in terminal |
| shown value | Web central browser | Multi-server status table rendered in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | Curses server browser | glances --browser command | attiva | glances/main.py:1909 | if getattr(args, "browser", False) and not args.server: |
| 2 | System operator | Web central browser | open /browser page served by glances -s --browser | attiva | glances/webserver.py:416 | @app.get("/browser", response_class=FileResponse |
| 3 | Remote REST client | Remote Glances servers | Zeroconf mDNS discovery and periodic GET /status and /api/5/<plugin> | chiama | glances/servers_list.py:219 | payload = conn.get_json(f"/api/5/{plugin}") |
| 4 | Remote Glances servers | Remote REST client | mDNS _glances._tcp.local. announcements and column stats | trasferisce | glances/zeroconf.py:45 | SERVICE_TYPE = "_glances._tcp.local." |
| 5 | Remote REST client | Server browser directory | updated server statuses and polled summary columns | scrive | glances/servers_list.py:250 | def start(self, interval: float) |
| 6 | Server browser directory | Curses server browser | ordered list of static and discovered servers | legge | glances/outputs/browser_curses.py:205 | servers = order_servers(self._poller.servers, self.order) |
| 7 | Server browser directory | REST API v5 endpoints | credential-free ServerEntry dicts for /api/5/serverslist | legge | glances/routes.py:509 | return [server.as_dict() for server in poller.servers] |
| 8 | Web central browser | REST API v5 endpoints | periodic GET /api/5/serverslist | chiama | glances/outputs/static/js/BrowserPage.vue:96 | const servers = await getJson("api/5/serverslist"); |
| 9 | REST API v5 endpoints | Web central browser | JSON list of server statuses and metrics | trasferisce | glances/routes.py:371 | router.add_api_route("/serverslist", _servers_list |

### Alert evaluation and shell action execution

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Async scheduler, Alert state machine, Alert incident log, Alert shell actions, Host operating system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Alert state machine | Plugin metric crosses warning or critical threshold past min_duration |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Alert incident log | Alert transition recorded in 200-event ring buffer |
| external effect | Host operating system | Configured alert shell action command executed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Async scheduler | Alert state machine | plugin _levels after each refresh cycle | chiama | glances/scheduler.py:342 | await self.alerts.ingest_plugin(entry.plugin) |
| 2 | Alert state machine | Alert incident log | committed warning or critical transition event | scrive | glances/alerts.py:343 | async def ingest_plugin( |
| 3 | Alert state machine | Alert shell actions | matched action command template and Mustache metric context | chiama | glances/alerts.py:923 | await action.execute(plugin_name, level, context, action_value |
| 4 | Alert shell actions | Host operating system | tokenized command executed via secure_popen | attiva | glances/actions/shell/__init__.py:57 | from glances.secure import secure_popen |

### On-demand LLM system health report

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | System operator, Web monitoring dashboard, REST API v5 endpoints, LLM health reporter, Plugin stats snapshot, Metric history ring buffer, Alert incident log, Openai, Anthropic, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web monitoring dashboard | AI report button or H hotkey |
| rotta | REST API v5 endpoints | POST /api/5/llm_reporter/request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Openai | Completion requested from OpenAI or LiteLLM |
| external message | Anthropic | Message requested from Anthropic |
| external message | Ollama | Completion requested from local Ollama |
| state change | Plugin stats snapshot | Generated health report published under llm_reporter |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | Web monitoring dashboard | AI report button click or H hotkey | attiva | glances/outputs/static/js/PluginAlert.vue:22 | @click="requestReport">AI report |
| 2 | Web monitoring dashboard | REST API v5 endpoints | POST /api/5/llm_reporter/request | chiama | glances/outputs/static/js/PluginAlert.vue:427 | const state = await postJson("api/5/llm_reporter/request"); |
| 3 | REST API v5 endpoints | LLM health reporter | request_report() invocation | chiama | glances/routes.py:272 | return plugin.request_report() |
| 4 | Plugin stats snapshot | LLM health reporter | current CPU, memory, swap, load, GPU, and top processes | legge | glances/plugins/llm_reporter/model.py:281 | current = read_current_state(self.store |
| 5 | Metric history ring buffer | LLM health reporter | sampled metric trends | legge | glances/plugins/llm_reporter/model.py:287 | trends=read_trends(self.history |
| 6 | Alert incident log | LLM health reporter | active and recent alert incidents | legge | glances/plugins/llm_reporter/model.py:288 | alerts=read_alerts(self._alerts) |
| 7 | LLM health reporter | Openai | constructed health prompt when provider is openai or litellm | chiama | glances/plugins/llm_reporter/llm_reporter.py:194 | client = sdk.OpenAI( |
| 8 | LLM health reporter | Anthropic | constructed health prompt when provider is anthropic | chiama | glances/plugins/llm_reporter/llm_reporter.py:177 | client = sdk.Anthropic( |
| 9 | LLM health reporter | Ollama | constructed health prompt when provider is ollama | chiama | glances/plugins/llm_reporter/llm_reporter.py:193 | case LLMProvider.OPENAI \| LLMProvider.OLLAMA: |
| 10 | LLM health reporter | Plugin stats snapshot | generated report text, status, timestamp, and revision | scrive | glances/plugins/llm_reporter/model.py:324 | self._report = report |

### MCP AI client metric and prompt query

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | AI assistant client, HTTP security and authentication, MCP server endpoint, Plugin stats snapshot, Metric history ring buffer, Alert incident log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP server endpoint | MCP Streamable HTTP /mcp or SSE /mcp/sse request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| response | MCP server endpoint | JSON resource, filtered tool output, or prompt text returned to AI client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI assistant client | HTTP security and authentication | Streamable HTTP (/mcp) or SSE (/mcp/sse) MCP request | chiama | glances/webserver.py:320 | app.mount(mcp_path, mcp_server.get_asgi_app( |
| 2 | HTTP security and authentication | MCP server endpoint | authorized MCP resource, tool, or prompt call | chiama | glances/webserver.py:324 | app.router.routes.extend(mcp_server.get_streamable_http_app( |
| 3 | Plugin stats snapshot | MCP server endpoint | filtered plugin payload via McpPluginView | legge | glances/outputs/mcp_adapter.py:98 | return self._plugin.get_api_payload() |
| 4 | Metric history ring buffer | MCP server endpoint | columnar history series for glances://stats/{plugin}/history | legge | glances/outputs/mcp_adapter.py:100 | def get_raw_history( |
| 5 | Alert incident log | MCP server endpoint | alert incidents for glances://alerts/incidents and alert_analysis | legge | glances/outputs/mcp_adapter.py:46 | from glances.alerts_incidents import incidents_payload |

### Container and VM runtime inspection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Async scheduler, Container and VM plugins, Docker, Podman, lxd, libvirt and Multipass, Plugin stats snapshot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Async scheduler | Periodic containers and vms plugin update |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin stats snapshot | Container and VM metrics published to store |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Async scheduler | Container and VM plugins | scheduled containers and vms plugin refresh | attiva | glances/scheduler.py:335 | await entry.plugin.update() |
| 2 | Container and VM plugins | Docker | Docker Engine API container list and stats stream | chiama | glances/plugins/containers/engines/docker.py:271 | docker.DockerClient(base_url=self.url) |
| 3 | Container and VM plugins | Podman | Podman socket container list and stats query | chiama | glances/plugins/containers/engines/podman.py:315 | self.client = PodmanClient(base_url=self.url) |
| 4 | Container and VM plugins | lxd | LXD API container state query | chiama | glances/plugins/containers/model.py:29 | from glances.plugins.containers.engines.lxd import LxdEngineMonitor |
| 5 | Container and VM plugins | libvirt and Multipass | virsh and multipass CLI queries | chiama | glances/plugins/vms/engines/virsh.py:24 | VIRSH_PATH = '/usr/bin/virsh' |
| 6 | Container and VM plugins | Plugin stats snapshot | merged container and VM resource rows | scrive | glances/plugins/plugin/base.py:504 | await self.store.set(self.plugin_name, self._build_store_payload()) |

### Cloud metadata, public IP, and Nginx AMP probing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Async scheduler, Cloud and IP plugins, Application monitoring processes, AWS EC2 metadata service, OpenStack metadata service, Public IP lookup API, Nginx, Plugin stats snapshot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Async scheduler | Scheduled cloud, ip, and amps plugin updates |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin stats snapshot | Cloud instance, IP, and AMP status metrics published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Async scheduler | Cloud and IP plugins | scheduled cloud and ip plugin ticks | attiva | glances/scheduler.py:335 | await entry.plugin.update() |
| 2 | Cloud and IP plugins | OpenStack metadata service | one-shot GET 169.254.169.254/openstack/latest/meta-data | chiama | glances/plugins/cloud/model.py:130 | response = requests.get(f"{provider.url}/{path}" |
| 3 | Cloud and IP plugins | AWS EC2 metadata service | fallback GET 169.254.169.254/latest/meta-data | chiama | glances/plugins/cloud/model.py:82 | url="http://169.254.169.254/latest/meta-data" |
| 4 | Cloud and IP plugins | Public IP lookup API | SSRF-guarded GET to configured public_api URL | chiama | glances/plugins/ip/model.py:318 | self._opener.open(Request(self.public_api |
| 5 | Async scheduler | Application monitoring processes | scheduled AMP process matching and status update | attiva | glances/amps_list.py:165 | async def update(self) -> list[GlancesAmp]: |
| 6 | Application monitoring processes | Nginx | HTTP GET to configured Nginx status_url | chiama | glances/amps/nginx/__init__.py:69 | res = requests.get(self.get('status_url') |
| 7 | Cloud and IP plugins | Plugin stats snapshot | cloud metadata and private/public IP fields | scrive | glances/plugins/plugin/base.py:504 | await self.store.set(self.plugin_name, self._build_store_payload()) |
| 8 | Application monitoring processes | Plugin stats snapshot | matched AMP status summaries | scrive | glances/plugins/plugin/base.py:504 | await self.store.set(self.plugin_name, self._build_store_payload()) |

### Time-series and database metric export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Async scheduler, Plugin stats snapshot, Time-series and database exporters, InfluxDB, TimescaleDB, ClickHouse, Elasticsearch, Apache Cassandra, Apache CouchDB, DuckDB, MongoDB |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Async scheduler | Periodic exporter tick when --export <db> is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | InfluxDB | Metrics persisted in InfluxDB |
| state change | TimescaleDB | Metrics persisted in TimescaleDB |
| state change | ClickHouse | Metrics persisted in ClickHouse |
| state change | Elasticsearch | Metrics indexed in Elasticsearch |
| state change | Apache Cassandra | Metrics persisted in Cassandra |
| state change | Apache CouchDB | Metrics persisted in CouchDB |
| state change | DuckDB | Metrics persisted in DuckDB |
| state change | MongoDB | Metrics persisted in MongoDB |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Async scheduler | Time-series and database exporters | periodic export tick via asyncio.to_thread | attiva | glances/scheduler.py:403 | await asyncio.to_thread(exporter.update, plugins) |
| 2 | Plugin stats snapshot | Time-series and database exporters | exportable plugin payloads | legge | glances/exports/export_base.py:423 | def update(self, plugins: list[GlancesPluginBase]) |
| 3 | Time-series and database exporters | InfluxDB | metric points written to InfluxDB v1/v2/v3 | scrive | glances/exports/glances_influxdb2/export.py:110 | client = InfluxDBClient( |
| 4 | Time-series and database exporters | TimescaleDB | SQL metric rows inserted via psycopg | scrive | glances/exports/glances_timescaledb/export.py:20 | psycopg.sql.Placeholder |
| 5 | Time-series and database exporters | ClickHouse | columnar metric rows inserted via clickhouse-connect | scrive | glances/exports/glances_clickhouse/export.py:100 | import clickhouse_connect |
| 6 | Time-series and database exporters | Elasticsearch | metric documents indexed over HTTP | scrive | glances/exports/glances_elasticsearch/export.py:40 | class Export(GlancesExportBase): |
| 7 | Time-series and database exporters | Apache Cassandra | CQL metric inserts | scrive | glances/exports/glances_cassandra/export.py:111 | cluster = Cluster( |
| 8 | Time-series and database exporters | Apache CouchDB | JSON documents stored in CouchDB | scrive | glances/exports/glances_couchdb/export.py:63 | self.server = pycouchdb.Server(server_uri) |
| 9 | Time-series and database exporters | DuckDB | SQL metric rows written to local DuckDB database | scrive | glances/exports/glances_duckdb/export.py:103 | client = duckdb.connect(database=self.database) |
| 10 | Time-series and database exporters | MongoDB | metric documents inserted into MongoDB | scrive | glances/exports/glances_mongodb/export.py:58 | client = pymongo.MongoClient( |

### Monitoring backend and message broker export

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Async scheduler, Plugin stats snapshot, Monitoring and HTTP exporters, Message broker exporters, Prometheus, Graphite, OpenTSDB, StatsD, Riemann, and RESTful receivers, Apache Kafka, Nats, RabbitMQ, MQTT and ZeroMQ messaging |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Async scheduler | Periodic exporter tick when monitoring or broker exporter is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Prometheus | Metrics exposed for Prometheus scraping |
| external message | Graphite | Metrics sent to Graphite |
| external message | OpenTSDB | Metrics sent to OpenTSDB |
| external message | StatsD, Riemann, and RESTful receivers | Metrics pushed to StatsD, Riemann, or RESTful receiver |
| external message | Apache Kafka | Metric messages published to Kafka |
| external message | Nats | Metric messages published to NATS |
| external message | RabbitMQ | Metric messages published to RabbitMQ |
| external message | MQTT and ZeroMQ messaging | Metric messages published to MQTT or ZeroMQ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Async scheduler | Monitoring and HTTP exporters | periodic export tick for monitoring/HTTP backends | attiva | glances/scheduler.py:403 | await asyncio.to_thread(exporter.update, plugins) |
| 2 | Async scheduler | Message broker exporters | periodic export tick for messaging brokers | attiva | glances/scheduler.py:403 | await asyncio.to_thread(exporter.update, plugins) |
| 3 | Plugin stats snapshot | Monitoring and HTTP exporters | exportable numeric and JSON stats | legge | glances/exports/export_base.py:423 | def update(self, plugins: list[GlancesPluginBase]) |
| 4 | Plugin stats snapshot | Message broker exporters | exportable JSON stats payloads | legge | glances/exports/export_base.py:423 | def update(self, plugins: list[GlancesPluginBase]) |
| 5 | Monitoring and HTTP exporters | Prometheus | updated Prometheus gauge metrics served for HTTP scrape | trasferisce | glances/exports/glances_prometheus/export.py:82 | start_http_server(port=int(self.port), addr=self.host) |
| 6 | Monitoring and HTTP exporters | Graphite | Carbon metric lines sent over TCP | scrive | glances/exports/glances_graphite/export.py:44 | class Export(GlancesExportBase): |
| 7 | Monitoring and HTTP exporters | OpenTSDB | metric points pushed via potsdb | scrive | glances/exports/glances_opentsdb/export.py:69 | return potsdb.Client(self.host |
| 8 | Monitoring and HTTP exporters | StatsD, Riemann, and RESTful receivers | StatsD gauges, Riemann events, or HTTP POST JSON batches | scrive | glances/exports/glances_restful/export.py:69 | response = requests.post(self.url |
| 9 | Message broker exporters | Apache Kafka | JSON metric records published to Kafka topic | scrive | glances/exports/glances_kafka/export.py:58 | client = KafkaProducer( |
| 10 | Message broker exporters | Nats | JSON metric payloads published to NATS subjects | scrive | glances/exports/glances_nats/export.py:154 | self._run(self._publish( |
| 11 | Message broker exporters | RabbitMQ | metric messages published over AMQP | scrive | glances/exports/glances_rabbitmq/export.py:69 | self.connection = pika.BlockingConnection(parameters) |
| 12 | Message broker exporters | MQTT and ZeroMQ messaging | metric payloads published to MQTT topics or ZMQ PUB socket | scrive | glances/exports/glances_zeromq/export.py:68 | message = [b(self.prefix), b(name), json_dumps(data)] |

### Local CSV, JSON, and SVG chart export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | Async scheduler, Plugin stats snapshot, Local file exporters, Export output files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Async scheduler | Periodic export tick when --export csv\|json\|graph is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Export output files | CSV, JSON, or SVG chart files written on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Async scheduler | Local file exporters | periodic export tick for csv, json, or graph exporter | attiva | glances/scheduler.py:403 | await asyncio.to_thread(exporter.update, plugins) |
| 2 | Plugin stats snapshot | Local file exporters | exportable plugin payloads | legge | glances/exports/export_base.py:423 | def update(self, plugins: list[GlancesPluginBase]) |
| 3 | Local file exporters | Export output files | CSV rows, JSON lines, or rendered Pygal SVG charts | scrive | glances/exports/glances_csv/export.py:260 | self.writer = csv.writer(self.csv_file) |

### CLI stdout, fetch template, and Python API read

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System operator, CLI entrypoint, Stdout and fetch outputs, Embeddable Python API, Core system plugins, Plugin stats snapshot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI entrypoint | glances --stdout\|--stdout-json\|--stdout-csv\|--fetch\|--issue |
| comando | Embeddable Python API | glances.api.GlancesAPI() read |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Stdout and fetch outputs | Formatted metrics or fetch summary printed to stdout |
| response | Embeddable Python API | Read-only PluginView snapshot returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System operator | CLI entrypoint | glances --stdout*, --fetch, or --issue invocation | attiva | glances/main.py:1917 | if getattr(args, "fetch", False): |
| 2 | CLI entrypoint | Stdout and fetch outputs | selected plugin metrics, fetch Jinja2 template, or issue report | chiama | glances/main.py:1920 | return fetch.run( |
| 3 | System operator | Embeddable Python API | in-process GlancesAPI().<plugin> attribute read | chiama | glances/api.py:88 | payload = copy.deepcopy(plugin.get_api_payload()) |
| 4 | Embeddable Python API | Core system plugins | on-demand or background plugin update on private event loop | chiama | glances/api.py:53 | from glances.main import _global_refresh, attach_alerts, attach_history, discover_plugin_classes |
| 5 | Core system plugins | Plugin stats snapshot | fresh plugin stats | scrive | glances/plugins/plugin/base.py:504 | await self.store.set(self.plugin_name, self._build_store_payload()) |
| 6 | Plugin stats snapshot | Stdout and fetch outputs | exported stats formatted as plain text, JSON, CSV, or Jinja2 summary | legge | glances/outputs/stdout.py:115 | def render_json( |
| 7 | Plugin stats snapshot | Embeddable Python API | read-only PluginView snapshot returned to Python caller | legge | glances/api.py:64 | class PluginView(Mapping): |

### Configuration loading and private logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | CLI entrypoint, Glances configuration file, Configuration loader, Glances log file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | CLI entrypoint | Glances process startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration loader | Merged GlancesConfig dictionary loaded in memory |
| state change | Glances log file | Rotating log file created and appended |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI entrypoint | Configuration loader | startup config path (-C) and logging verbosity (-d) | chiama | glances/main.py:1900 | config = GlancesConfig(cli_config_path=args.config_path) |
| 2 | Glances configuration file | Configuration loader | single glances.conf INI contents merged with defaults and GLANCES_* env vars | legge | glances/config.py:276 | parser.read_file(f) |
| 3 | Configuration loader | Glances log file | runtime diagnostics written with 0600 permissions via PrivateRotatingFileHandler | scrive | glances/logger.py:59 | os.open(path, flags \| getattr(os, 'O_NOFOLLOW', 0), 0o600) |

### Zeroconf LAN server announcement

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | CLI entrypoint, Zeroconf LAN announcer, Remote Glances servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | CLI entrypoint | glances -s bound to non-loopback address without --disable-autodiscover |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Remote Glances servers | Glances v5 server advertised on LAN via mDNS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI entrypoint | Zeroconf LAN announcer | non-loopback bind host and port on server start | attiva | glances/main.py:1839 | await asyncio.to_thread(announcer.start, host, port) |
| 2 | Zeroconf LAN announcer | Remote Glances servers | mDNS _glances._tcp.local. service registration (api=5, protocol=rest) | trasferisce | glances/zeroconf.py:104 | self._zeroconf.register_service(self._info) |

### CI testing, Web UI bundling, and package release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Packaging and container delivery, Web UI, PyPI package registry, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Packaging and container delivery | Push to master/develop, PR to develop, or v* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web UI | Committed webpack bundle verified against sources |
| external message | PyPI package registry | Python wheel and sdist published to PyPI or TestPyPI |
| external message | Docker Hub | Multi-arch Alpine and Ubuntu images published to Docker Hub |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Packaging and container delivery | push or tag triggering GitHub Actions ci.yml pipeline | attiva | .github/workflows/ci.yml:6 | push: |
| 2 | Packaging and container delivery | Web UI | npm ci, webpack production build, and bundle diff verification | chiama | .github/workflows/webui.yml:34 | npm run build |
| 3 | Packaging and container delivery | PyPI package registry | built sdist and wheel published via OIDC trusted publisher | trasferisce | .github/workflows/build.yml:63 | uses: pypa/gh-action-pypi-publish |
| 4 | Packaging and container delivery | Docker Hub | multi-arch Alpine and Ubuntu images built and pushed | trasferisce | .github/workflows/build_docker.yml:102 | uses: docker/build-push-action |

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
| python-project | . | pyproject.toml |
| npm-package | glances/outputs/static | glances/outputs/static/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Glances | module | app | tui | yes | . | uv | pyproject.toml | uv.lock | python, shell, dockerfile, makefile, jinja, ini, yaml, toml, json, css | `[{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/test.yml"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/test.yml"}, {"tool": "python", "version": "3.13", "declared_in": ".github/workflows/test.yml"}, {"tool": "python", "version": "3.14", "declared_in": ".github/workflows/test.yml"}, {"tool": "python", "version": "3.15", "declared_in": ".github/workflows/test.yml"}, {"tool": "python", "version": "3.13", "declared_in": ".github/workflows/cyber.yml"}, {"tool": "python", "version": "3.14", "declared_in": "docker-files/alpine.Dockerfile"}, {"tool": "python", "version": "3.14", "declared_in": "docker-files/ubuntu.Dockerfile"}, {"tool": "python", "version": "3.12", "declared_in": ".readthedocs.yaml"}]` | python, uv, setuptools, asyncio, curses, psutil, fastapi, starlette, uvicorn, pydantic, pyjwt, msgpack, requests, jinja2, chevron, mcp, zeroconf, docker, podman, pylxd, prometheus-client, influxdb, influxdb-client, influxdb3-python, psycopg, clickhouse-connect, elasticsearch, cassandra-driver, pycouchdb, duckdb, pymongo, kafka-python, paho-mqtt, nats-py, pika, graphitesender, statsd, potsdb, bernhard, pyzmq, pygal, openai, anthropic, litellm, pytest, pytest-asyncio, playwright, ruff, sphinx, snapcraft | `{"command": "python -m glances -C conf/glances.conf -s", "declared_in": "Makefile:362", "port": 61208}` | `{"command": "python -m pytest tests/", "declared_in": ".github/workflows/test.yml:67", "runner": "pytest", "source": "ci"}` | Glances, a cross-platform system monitor: a curses dashboard, a client/server mode, a FastAPI REST API and MCP server with the Web UI, and exporters of its metrics to many backends. |
|  | module | app | web | yes | glances/outputs/static | npm | glances/outputs/static/package.json | glances/outputs/static/package-lock.json | javascript, vue, html, css, json | `[{"tool": "node", "version": "24.x", "declared_in": ".github/workflows/webui.yml"}]` | javascript, nodejs, npm, vue, webpack, webpack-dev-server, vue-loader, terser, eslint, prettier | `{"command": "webpack serve --mode=development", "declared_in": "glances/outputs/static/package.json:36", "port": 61209}` | `{"command": "node --test tests/js/*.mjs", "declared_in": "Makefile:121", "runner": "node:test", "source": "project"}` | The Vue 3 Web UI of Glances, bundled by Webpack into the static files the Glances web server serves. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| assets | Glances | glances/outputs/static | glances/webserver.py:102 | serves-static-bundle |
| http | glances/outputs/static | Glances | glances/outputs/static/js/api.js:257 | http-api-client |
| http | glances/outputs/static | Glances | glances/outputs/static/webpack.config.js:93 | dev-proxy |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| altro | pyproject.toml:66, glances/plugins/containers/engines/docker.py:271 | docker | glances/plugins/containers/engines/docker.py::DockerEngineMonitor |
| altro | pyproject.toml:67, glances/plugins/containers/engines/podman.py:315 | podman | glances/plugins/containers/engines/podman.py::PodmanEngineMonitor |
| altro | pyproject.toml:68, glances/plugins/containers/engines/lxd.py:220 | lxd | glances/plugins/containers/engines/lxd.py::LxdEngineMonitor |
| servizio o API | pyproject.toml:85, glances/exports/glances_prometheus/export.py:82 | prometheus | glances/exports/glances_prometheus/export.py::Export |
| database | pyproject.toml:77, pyproject.toml:78, pyproject.toml:79 | influxdb | glances/exports/glances_influxdb/export.py::Export, glances/exports/glances_influxdb2/export.py::Export, glances/exports/glances_influxdb3/export.py::Export |
| database | pyproject.toml:86, glances/exports/glances_timescaledb/export.py:105 | timescaledb | glances/exports/glances_timescaledb/export.py::Export |
| database | pyproject.toml:73, glances/exports/glances_clickhouse/export.py:100 | clickhouse | glances/exports/glances_clickhouse/export.py::Export |
| database | pyproject.toml:75, glances/exports/glances_elasticsearch/export.py:63 | elasticsearch | glances/exports/glances_elasticsearch/export.py::Export |
| database | glances/exports/glances_cassandra/export.py:111 | apache_cassandra | glances/exports/glances_cassandra/export.py::Export |
| database | pyproject.toml:87, glances/exports/glances_couchdb/export.py:63 | apache_couchdb | glances/exports/glances_couchdb/export.py::Export |
| database | glances/exports/glances_duckdb/export.py:103 | duckdb | glances/exports/glances_duckdb/export.py::Export |
| database | pyproject.toml:88, glances/exports/glances_mongodb/export.py:58 | mongodb | glances/exports/glances_mongodb/export.py::Export |
| coda | pyproject.toml:80, glances/exports/glances_kafka/export.py:58 | apache_kafka | glances/exports/glances_kafka/export.py::Export |
| coda | pyproject.toml:81, glances/exports/glances_nats/export.py:154 | nats | glances/exports/glances_nats/export.py::Export |
| coda | pyproject.toml:83, glances/exports/glances_rabbitmq/export.py:69 | rabbitmq | glances/exports/glances_rabbitmq/export.py::Export |
| altro | pyproject.toml:76, glances/exports/glances_graphite/export.py:70 | graphite | glances/exports/glances_graphite/export.py::Export |
| altro | pyproject.toml:84, glances/exports/glances_opentsdb/export.py:69 | opentsdb | glances/exports/glances_opentsdb/export.py::Export |
| servizio o API | pyproject.toml:102, glances/plugins/llm_reporter/llm_reporter.py:194 | openai | glances/plugins/llm_reporter/llm_reporter.py::_build_reporter |
| servizio o API | pyproject.toml:95, glances/plugins/llm_reporter/llm_reporter.py:177 | anthropic | glances/plugins/llm_reporter/llm_reporter.py::_build_reporter |
| servizio o API | pyproject.toml:101, glances/plugins/llm_reporter/llm_reporter.py:35 | ollama | glances/plugins/llm_reporter/llm_reporter.py::_build_reporter |
| servizio o API | glances/plugins/cloud/model.py:81 | aws | glances/plugins/cloud/model.py::PluginModel |
| altro | glances/plugins/cloud/model.py:71 | openstack | glances/plugins/cloud/model.py::PluginModel |
| servizio o API | glances/amps/nginx/__init__.py:69 | nginx | glances/amps/nginx/__init__.py::Amp |
| altro | .github/workflows/build_docker.yml:6 | docker-hub | .github/workflows/build_docker.yml |

## 9. Entry points

### route

| module | method | path | handler | at | auth | literal |
| --- | --- | --- | --- | --- | --- | --- |
| Glances | GET | /status | glances/webserver.py::status_handler | glances/webserver.py:709 | none |  |
| Glances | GET | /healthz | glances/webserver.py::status_handler | glances/webserver.py:710 | none |  |
| Glances | GET | / | glances/webserver.py::index_page | glances/webserver.py:407 | optional-basic-or-bearer |  |
| Glances | GET | /browser | glances/webserver.py::browser_index | glances/webserver.py:416 | optional-basic-or-bearer |  |
| Glances | GET | /static/* | glances/webserver.py::_NoCacheStaticFiles | glances/webserver.py:405 | optional-basic-or-bearer |  |
| Glances | GET | /docs | glances/webserver.py::build_app | glances/webserver.py:151 | optional-basic-or-bearer | /docs |
| Glances | GET | /redoc | glances/webserver.py::build_app | glances/webserver.py:152 | optional-basic-or-bearer | /redoc |
| Glances | GET | /openapi.json | glances/webserver.py::build_app | glances/webserver.py:155 | optional-basic-or-bearer | /openapi.json |
| Glances | POST | /api/5/token | glances/routes.py::issue_token | glances/routes.py:284 | basic | /token |
| Glances | GET | /api/5/pluginslist | glances/routes.py::plugins_list | glances/routes.py:322 | optional-basic-or-bearer | /pluginslist |
| Glances | GET | /api/5/all | glances/routes.py::all_stats | glances/routes.py:327 | optional-basic-or-bearer | /all |
| Glances | GET | /api/5/all/msgpack | glances/routes.py::all_stats_msgpack | glances/routes.py:333 | optional-basic-or-bearer | /all/msgpack |
| Glances | GET | /api/5/all/limits | glances/routes.py::all_limits | glances/routes.py:342 | optional-basic-or-bearer | /all/limits |
| Glances | GET | /api/5/all/info | glances/routes.py::_all_info | glances/routes.py:357 | optional-basic-or-bearer | /all/info |
| Glances | GET | /api/5/alert | glances/routes.py::alert_history | glances/routes.py:359 | optional-basic-or-bearer | /alert |
| Glances | GET | /api/5/alert/incidents | glances/routes.py::_alert_incidents | glances/routes.py:369 | optional-basic-or-bearer | /alert/incidents |
| Glances | GET | /api/5/serverslist | glances/routes.py::_servers_list | glances/routes.py:371 | optional-basic-or-bearer | /serverslist |
| Glances | GET | /api/5/config | glances/routes.py::_config_dump | glances/routes.py:373 | optional-basic-or-bearer | /config |
| Glances | GET | /api/5/theme | glances/routes.py::_theme | glances/routes.py:374 | optional-basic-or-bearer | /theme |
| Glances | GET | /api/5/args | glances/routes.py::args_dump | glances/routes.py:376 | optional-basic-or-bearer | /args |
| Glances | POST | /api/5/processes/extended/disable | glances/routes.py::unpin_extended_process | glances/routes.py:190 | optional-basic-or-bearer | /processes/extended/disable |
| Glances | POST | /api/5/processes/extended/{pid} | glances/routes.py::pin_extended_process | glances/routes.py:201 | optional-basic-or-bearer | /processes/extended/{pid} |
| Glances | POST | /api/5/processes/sort/{key} | glances/routes.py::sort_processes | glances/routes.py:237 | optional-basic-or-bearer | /processes/sort/{key} |
| Glances | POST | /api/5/llm_reporter/request | glances/routes.py::request_llm_report | glances/routes.py:266 | optional-basic-or-bearer | /llm_reporter/request |
| Glances | GET | /api/5/{plugin_name}/history | glances/routes.py::plugin_history | glances/routes.py:136 | optional-basic-or-bearer | /{plugin_name}/history |
| Glances | GET | /api/5/{plugin_name}/info | glances/routes.py::plugin_info | glances/routes.py:392 | optional-basic-or-bearer | /{plugin_name}/info |
| Glances | GET | /api/5/{plugin_name}/limits | glances/routes.py::plugin_limits | glances/routes.py:397 | optional-basic-or-bearer | /{plugin_name}/limits |
| Glances | GET | /api/5/{plugin_name} | glances/routes.py::plugin_payload | glances/routes.py:402 | optional-basic-or-bearer | /{plugin_name} |
| Glances | GET | /api/5/{plugin_name}/top/{n} | glances/routes.py::_plugin_top | glances/routes.py:421 | optional-basic-or-bearer | /{plugin_name}/top/{n} |
| Glances | GET | /api/5/{plugin_name}/{field} | glances/routes.py::_plugin_field | glances/routes.py:422 | optional-basic-or-bearer | /{plugin_name}/{field} |
| Glances | GET | /api/5/{plugin_name}/{field}/value/{value:path} | glances/routes.py::_plugin_value | glances/routes.py:424 | optional-basic-or-bearer | /{plugin_name}/{field}/value/{value:path} |
| Glances | GET | /api/5/{plugin_name}/{field}/{pk_value:path} | glances/routes.py::_plugin_item_field | glances/routes.py:427 | optional-basic-or-bearer | /{plugin_name}/{field}/{pk_value:path} |
| Glances | GET | /mcp/sse | glances/outputs/glances_mcp.py::GlancesMcpServer.get_asgi_app | glances/webserver.py:320 | optional-basic-or-bearer | get_asgi_app |
| Glances | POST | /mcp | glances/outputs/glances_mcp.py::GlancesMcpServer.get_streamable_http_app | glances/webserver.py:324 | optional-basic-or-bearer | get_streamable_http_app |

### page

| module | template | title | route | at |
| --- | --- | --- | --- | --- |
| glances/outputs/static | glances/outputs/static/templates/index.html | Glances | / | glances/outputs/static/js/app.js:15 |
| glances/outputs/static | glances/outputs/static/templates/browser.html | Glances Central Browser | /browser | glances/outputs/static/js/browser_app.js:8 |

### main

| module | symbol | at |
| --- | --- | --- |
| Glances | glances/__init__.py::main | glances/__init__.py:46 |
| Glances | glances/__main__.py | glances/__main__.py:16 |
| Glances | glances/main.py::main | glances/main.py:1886 |
| Glances | run.py | run.py:7 |
| Glances | run-venv.py | run-venv.py:7 |
| Glances | generate_openapi.py | generate_openapi.py:12 |
| Glances | docker-bin.sh | docker-bin.sh:3 |

### scheduled

| module | symbol | at |
| --- | --- | --- |
| Glances | glances/scheduler.py::AsyncScheduler.run_forever | glances/scheduler.py:254 |
| Glances | glances/servers_list.py::ServersPoller.start | glances/servers_list.py:250 |

### mcp

| module | symbol | at |
| --- | --- | --- |
| Glances | glances/outputs/glances_mcp.py::GlancesMcpServer._setup_resources | glances/outputs/glances_mcp.py:260 |
| Glances | glances/outputs/glances_mcp.py::GlancesMcpServer._setup_tools | glances/outputs/glances_mcp.py:428 |
| Glances | glances/outputs/glances_mcp.py::GlancesMcpServer._setup_prompts | glances/outputs/glances_mcp.py:493 |

### library

| module | symbol | at |
| --- | --- | --- |
| Glances | glances/api.py::GlancesAPI | glances/api.py:130 |

### test

| module | symbol | at |
| --- | --- | --- |
| Glances | tests/test_core.py | tests/test_core.py:1 |
| Glances | tests/test_routes.py | tests/test_routes.py:1 |
| Glances | tests/test_webserver.py | tests/test_webserver.py:1 |
| Glances | tests/test_webui_browser.py | tests/test_webui_browser.py:1 |
| Glances | tests/test_webui_browser_page.py | tests/test_webui_browser_page.py:1 |
| Glances | tests/test_webui_js.py | tests/test_webui_js.py:1 |
| glances/outputs/static | tests/js/api.test.mjs | tests/js/api.test.mjs:1 |
| glances/outputs/static | tests/js/browser.test.mjs | tests/js/browser.test.mjs:1 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| glances/outputs/static | GET | /status | glances/outputs/static/js/api.js:202 | glances/webserver.py::status_handler |
| glances/outputs/static | GET | /api/5/config | glances/outputs/static/js/api.js:122 | glances/routes.py::_config_dump |
| glances/outputs/static | GET | /api/5/theme | glances/outputs/static/js/api.js:168 | glances/routes.py::_theme |
| glances/outputs/static | GET | /api/5/args | glances/outputs/static/js/api.js:221 | glances/routes.py::args_dump |
| glances/outputs/static | GET | /api/5/pluginslist | glances/outputs/static/js/api.js:240 | glances/routes.py::plugins_list |
| glances/outputs/static | GET | /api/5/all | glances/outputs/static/js/api.js:257 | glances/routes.py::all_stats |
| glances/outputs/static | GET | /api/5/all/info | glances/outputs/static/js/labels.js:30 | glances/routes.py::_all_info |
| glances/outputs/static | GET | /api/5/alert/incidents | glances/outputs/static/js/AppShell.vue:943 | glances/routes.py::_alert_incidents |
| glances/outputs/static | GET | /api/5/serverslist | glances/outputs/static/js/BrowserPage.vue:96 | glances/routes.py::_servers_list |
| glances/outputs/static | GET | /api/5/{plugin_name}/history | glances/outputs/static/js/history.js:38 | glances/routes.py::plugin_history |
| glances/outputs/static | GET | /api/5/{plugin_name}/limits | glances/outputs/static/js/history.js:53 | glances/routes.py::plugin_limits |
| glances/outputs/static | POST | /api/5/processes/sort/{key} | glances/outputs/static/js/api.js:81 | glances/routes.py::sort_processes |
| glances/outputs/static | POST | /api/5/processes/extended/{pid} | glances/outputs/static/js/PluginProcesslist.vue:244 | glances/routes.py::pin_extended_process |
| glances/outputs/static | POST | /api/5/processes/extended/disable | glances/outputs/static/js/PluginProcesslist.vue:255 | glances/routes.py::unpin_extended_process |
| glances/outputs/static | POST | /api/5/llm_reporter/request | glances/outputs/static/js/PluginAlert.vue:427 | glances/routes.py::request_llm_report |
| Glances | POST | /api/5/token | glances/client.py:141 | glances/routes.py::issue_token |
| Glances | GET | /status | glances/client.py:404 | glances/webserver.py::status_handler |
| Glances | GET | /api/5/all/info | glances/client.py:409 | glances/routes.py::_all_info |
| Glances | GET | /api/5/all | glances/client.py:435 | glances/routes.py::all_stats |
| Glances | GET | /api/5/alert | glances/client.py:457 | glances/routes.py::alert_history |
| Glances | GET | /api/5/alert/incidents | glances/client.py:458 | glances/routes.py::_alert_incidents |
| Glances | POST | /api/5/processes/extended/{pid} | glances/client.py:479 | glances/routes.py::pin_extended_process |
| Glances | POST | /api/5/processes/extended/disable | glances/client.py:479 | glances/routes.py::unpin_extended_process |
| Glances | POST | /api/5/processes/sort/{key} | glances/client.py:489 | glances/routes.py::sort_processes |
| Glances | POST | /api/5/llm_reporter/request | glances/client.py:498 | glances/routes.py::request_llm_report |
| Glances | GET | /status | glances/servers_list.py:213 | glances/webserver.py::status_handler |
| Glances | GET | /api/5/{plugin_name} | glances/servers_list.py:219 | glances/routes.py::plugin_payload |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| docker | DockerClient connection to Docker daemon for container metrics | glances/plugins/containers/engines/docker.py:271 |
| podman | PodmanClient connection to Podman socket for container metrics | glances/plugins/containers/engines/podman.py:315 |
| lxd | pylxd Client connection to LXD daemon for container metrics | glances/plugins/containers/engines/lxd.py:220 |
| libvirt | virsh subprocess queries against local libvirt hypervisor | glances/plugins/vms/engines/virsh.py:24 |
| multipass | multipass subprocess queries via secure_popen | glances/plugins/vms/engines/multipass.py:22 |
| prometheus | Embedded prometheus_client HTTP server exposing metrics for scraping | glances/exports/glances_prometheus/export.py:82 |
| influxdb | InfluxDB v1 client writing periodic metric points | glances/exports/glances_influxdb/export.py:85 |
| influxdb | InfluxDB v2 client writing line-protocol metric points | glances/exports/glances_influxdb2/export.py:110 |
| influxdb | InfluxDB v3 Core client writing metric points | glances/exports/glances_influxdb3/export.py:79 |
| timescaledb | psycopg connection writing SQL metric rows to TimescaleDB | glances/exports/glances_timescaledb/export.py:105 |
| clickhouse | clickhouse-connect client inserting columnar metrics | glances/exports/glances_clickhouse/export.py:100 |
| elasticsearch | Elasticsearch client indexing metric documents | glances/exports/glances_elasticsearch/export.py:63 |
| apache_cassandra | Cassandra Cluster session inserting metric rows | glances/exports/glances_cassandra/export.py:111 |
| apache_couchdb | pycouchdb Server storing JSON metric documents | glances/exports/glances_couchdb/export.py:63 |
| duckdb | DuckDB connection inserting metric rows into local database file | glances/exports/glances_duckdb/export.py:103 |
| mongodb | pymongo MongoClient inserting metric documents | glances/exports/glances_mongodb/export.py:58 |
| apache_kafka | KafkaProducer publishing JSON metric messages | glances/exports/glances_kafka/export.py:58 |
| mqtt | paho-mqtt client publishing metric payloads to MQTT broker | glances/exports/glances_mqtt/export.py:90 |
| nats | nats-py async publish of JSON metrics per plugin subject | glances/exports/glances_nats/export.py:154 |
| rabbitmq | pika BlockingConnection publishing metrics over AMQP | glances/exports/glances_rabbitmq/export.py:69 |
| graphite | GraphiteClient sending Carbon metric lines | glances/exports/glances_graphite/export.py:70 |
| statsd | StatsClient sending UDP gauge metrics | glances/exports/glances_statsd/export.py:63 |
| opentsdb | potsdb Client sending metric points to OpenTSDB | glances/exports/glances_opentsdb/export.py:69 |
| riemann | bernhard Client sending metric events to Riemann | glances/exports/glances_riemann/export.py:52 |
| zeromq | pyzmq PUB socket publishing multipart JSON metric frames | glances/exports/glances_zeromq/export.py:55 |
| restful | requests.post sending JSON metrics to configured HTTP receiver | glances/exports/glances_restful/export.py:69 |
| openai | OpenAI SDK chat completion call for system health report | glances/plugins/llm_reporter/llm_reporter.py:194 |
| anthropic | Anthropic SDK Messages API call for system health report | glances/plugins/llm_reporter/llm_reporter.py:177 |
| ollama | OpenAI-compatible HTTP call to local Ollama server | glances/plugins/llm_reporter/llm_reporter.py:193 |
| litellm | LiteLLM completion router call for configured model | glances/plugins/llm_reporter/llm_reporter.py:164 |
| openstack | Link-local HTTP GET to OpenStack instance metadata service | glances/plugins/cloud/model.py:130 |
| aws | Link-local HTTP GET to Amazon EC2 instance metadata service | glances/plugins/cloud/model.py:82 |
| public_ip_api | SSRF-guarded urllib GET to configured public IP JSON API | glances/plugins/ip/model.py:318 |
| nginx | HTTP GET to Nginx stub_status endpoint | glances/amps/nginx/__init__.py:69 |
| zeroconf | mDNS _glances._tcp.local. service announcement and discovery | glances/zeroconf.py:104 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| stats_store/plugins | in-memory dict (StatsStore) | glances/stats_store.py:45 | entità | glances/plugins/plugin/base.py::GlancesPluginBase.update, glances/client.py::RemoteSource.update | glances/routes.py::_get_all_stats, glances/routes.py::plugin_payload, glances/outputs/glances_curses.py::Tui, glances/outputs/mcp_adapter.py::McpPluginView.get_raw, glances/exports/export_base.py::GlancesExportBase.update, glances/plugins/llm_reporter/model.py::PluginModel._start_call |
| history_store/series | in-memory ring buffer (HistoryStore) | glances/history.py:94 | entità | glances/plugins/plugin/base.py::GlancesPluginBase.update | glances/routes.py::plugin_history, glances/outputs/mcp_adapter.py::McpPluginView.get_raw_history, glances/plugins/llm_reporter/model.py::PluginModel._start_call |
| alerts/history | in-memory ring buffer (GlancesAlerts) | glances/alerts.py:59 | entità | glances/alerts.py::GlancesAlerts.ingest_plugin | glances/routes.py::alert_history, glances/routes.py::_alert_incidents, glances/outputs/glances_curses.py::Tui, glances/outputs/mcp_adapter.py::incidents_payload, glances/plugins/llm_reporter/model.py::PluginModel._start_call |
| servers_list/servers | in-memory list (ServersPoller) | glances/servers_list.py:164 | entità | glances/servers_list.py::ServersPoller.start | glances/outputs/browser_curses.py::BrowserTui, glances/routes.py::_servers_list |
| filesystem/glances_conf | INI configuration file | glances/config.py:171, conf/glances.conf | filesystem |  | glances/config.py::GlancesConfig._overlay_file |
| filesystem/glances_log | rotating log file (0600) | glances/logger.py:48 | filesystem | glances/logger.py::PrivateRotatingFileHandler._open |  |
| filesystem/export_csv | CSV export file | glances/exports/glances_csv/export.py:92 | filesystem | glances/exports/glances_csv/export.py::Export |  |
| filesystem/export_json | JSON Lines export file | glances/exports/glances_json/export.py:67 | filesystem | glances/exports/glances_json/export.py::Export |  |
| filesystem/export_graph_svg | Pygal SVG chart files | glances/exports/glances_graph/export.py:179 | filesystem | glances/exports/glances_graph/export.py::Export |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| glances/config.py:174 | GLANCES_<SECTION>__<KEY> | glances/config.py:286 |
| glances/plugins/llm_reporter/llm_reporter.py:103 | GLANCES_LLM_REPORTER__API_KEY | glances/config.py:286 |
| docker-files/alpine.Dockerfile:125, docker-compose/docker-compose.yml:52 | GLANCES_OPT | docker-files/alpine.Dockerfile:125, docker-files/ubuntu.Dockerfile:127 |
| glances/config.py:252 | XDG_CONFIG_HOME | glances/config.py:252 |
| glances/logger.py:32, snap/local/launchers/glances-launch:22 | XDG_CACHE_HOME | glances/logger.py:32 |
| glances/exports/glances_graph/export.py:61 | XDG_DATA_HOME | glances/exports/glances_graph/export.py:61 |
| glances/plugins/containers/model.py:47 | XDG_RUNTIME_DIR | glances/plugins/containers/model.py:47 |
| glances/logger.py:110, docker-files/alpine.Dockerfile:154 | LOG_CFG | glances/logger.py:124 |
| glances/outputs/fetch.py:241 | NO_COLOR | glances/outputs/fetch.py:241 |
| glances/outputs/issue.py:172 | TERM | glances/outputs/issue.py:172 |
| glances/outputs/static/webpack.config.js:8, Makefile:1 | PORT | glances/outputs/static/webpack.config.js:8 |
| docker-compose/docker-compose.yml:54, Makefile:17 | TZ | docker-compose/docker-compose.yml:54 |
| docker-compose/docker-compose.yml:55 | PYTHONPYCACHEPREFIX | docker-compose/docker-compose.yml:55 |
| docker-files/alpine.Dockerfile:13, docker-files/ubuntu.Dockerfile:12 | PYTHON_VERSION | docker-files/alpine.Dockerfile:125, docker-files/ubuntu.Dockerfile:127 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | also_in | configured_in | before | needs | in_daodan | shell | surface | port | note | targets | port_in | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | Glances |  | . | python, -m, pytest, tests/ | ci | dichiarato | .github/workflows/test.yml:67 | python -m pytest tests/ | Runs the full pytest suite on Linux CI including Python unit/API tests, Node.js WebUI module tests, and Playwright Chromium browser tests. | pytest | integration | .github/workflows/test.yml:98, .github/workflows/test.yml:130 | pyproject.toml:264 | `[{"root": ".", "argv": ["python", "-m", "pip", "install", ".[all]", "pytest", "pytest-asyncio", "docutils", "playwright"], "declared_in": ".github/workflows/test.yml:62"}, {"root": ".", "argv": ["python", "-m", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/test.yml:63"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:55"}, {"name": "node", "at": "tests/test_webui_js.py:12"}]}` | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | python3, -m, pytest, tests/ | ci | dichiarato | .github/workflows/test.yml:166 | python3 -m pytest tests/ | Runs the pytest suite inside the FreeBSD VM CI job using system-packaged Python dependencies. | pytest | unit |  | pyproject.toml:264 | `[{"root": ".", "argv": ["python3", "-m", "pip", "install", "--break-system-packages", "--no-deps", "."], "declared_in": ".github/workflows/test.yml:165"}]` | `{"tools": [{"name": "python3", "at": ".github/workflows/test.yml:156"}]}` | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | .venv-uv/bin/uv, run, pytest | project | dichiarato | Makefile:103 | $(UV_RUN) run pytest | Runs the full Glances pytest test suite locally through the uv-managed virtualenv. | pytest | integration |  | pyproject.toml:264 |  | `{"commands": [{"name": "make venv-dev", "at": "Makefile:64"}]}` | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | .venv-uv/bin/uv, run, pytest, tests/test_core.py | project | dichiarato | Makefile:106 | $(UV_RUN) run pytest tests/test_core.py | Runs the core Glances unit tests. | pytest | unit |  | pyproject.toml:264 |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | .venv-uv/bin/uv, run, pytest, tests/test_plugin_*.py | project | dichiarato | Makefile:109 | $(UV_RUN) run pytest tests/test_plugin_*.py | Runs all 72 plugin unit test modules. | pytest | unit |  | pyproject.toml:264 |  |  | not measured | yes |  |  |  |  |  |  |
| tests | Glances |  | . | .venv-uv/bin/uv, run, pytest, tests/test_api.py | project | dichiarato | Makefile:112 | $(UV_RUN) run pytest tests/test_api.py | Runs the embeddable Python API unit tests. | pytest | unit |  | pyproject.toml:264 |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | .venv-uv/bin/uv, run, pytest, tests/test_routes.py, tests/test_webserver.py | project | dichiarato | Makefile:115 | $(UV_RUN) run pytest tests/test_routes.py tests/test_webserver.py | Runs the FastAPI REST API v5 route and webserver security middleware tests. | pytest | unit |  | pyproject.toml:264 |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances | Web monitoring dashboard | . | .venv-uv/bin/uv, run, pytest, tests/test_webui_*.py | project | dichiarato | Makefile:118 | $(UV_RUN) run pytest tests/test_webui_*.py | Runs WebUI drift, Node.js, and Playwright Chromium browser end-to-end tests against an ephemeral loopback Glances server. | pytest | ui |  | pyproject.toml:264 |  | `{"tools": [{"name": "playwright", "at": "pyproject.toml:48"}, {"name": "node", "at": "tests/test_webui_js.py:12"}]}` | not measured | yes | web |  | tests/test_webui_browser.py and tests/test_webui_browser_page.py bind an ephemeral port on 127.0.0.1 via socket.bind(("127.0.0.1", 0)). |  |  |  |
| tests | glances/outputs/static |  | . | node, --test, tests/js/*.mjs | project | dichiarato | Makefile:121 | node --test tests/js/*.mjs | Runs the 20 pure-JS WebUI unit tests using Node.js built-in test runner. | node:test | unit |  |  |  | `{"tools": [{"name": "node", "at": "tests/test_webui_js.py:12"}]}` | not measured | yes |  |  |  |  |  |  |
| tests | Glances |  | . | /bin/bash, ./tests/test_export_csv.sh | project | dichiarato | Makefile:126 | /bin/bash ./tests/test_export_csv.sh | Runs the CSV exporter shell integration test. | bash | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | /bin/bash, ./tests/test_export_json.sh | project | dichiarato | Makefile:129 | /bin/bash ./tests/test_export_json.sh | Runs the JSON exporter shell integration test. | bash | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | /bin/bash, ./tests/test_export_influxdb_v1.sh | project | dichiarato | Makefile:132 | /bin/bash ./tests/test_export_influxdb_v1.sh | Runs the InfluxDB v1 exporter integration test script. | bash | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | /bin/bash, ./tests/test_export_influxdb_v3.sh | project | dichiarato | Makefile:135 | /bin/bash ./tests/test_export_influxdb_v3.sh | Runs the InfluxDB v3 exporter integration test script. | bash | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | /bin/bash, ./tests/test_export_timescaledb.sh | project | dichiarato | Makefile:138 | /bin/bash ./tests/test_export_timescaledb.sh | Runs the TimescaleDB exporter integration test script. | bash | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | /bin/bash, ./tests/test_export_nats.sh | project | dichiarato | Makefile:141 | /bin/bash ./tests/test_export_nats.sh | Runs the NATS exporter integration test script. | bash | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | /bin/bash, ./tests/test_export_clickhouse.sh | project | dichiarato | Makefile:144 | /bin/bash ./tests/test_export_clickhouse.sh | Runs the ClickHouse exporter integration test script. | bash | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |
| tests | Glances |  | . | make, test-exports | project | dichiarato | Makefile:146 | test-exports: | Runs all 9 exporter shell integration test scripts including DuckDB and Prometheus. | bash | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |
| prepares | Glances |  | . | python, -m, pip, install, .[all], pytest, pytest-asyncio, docutils, playwright | ci | dichiarato | .github/workflows/test.yml:62 | python -m pip install ".[all]" pytest pytest-asyncio docutils playwright | Installs Glances with all optional extras plus test and Playwright packages in Linux CI. |  |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}], "tools": [{"name": "python", "at": ".github/workflows/test.yml:55"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | Glances |  | . | python, -m, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/test.yml:63 | python -m playwright install --with-deps chromium | Installs Chromium and system libraries for Playwright WebUI browser tests in CI. |  |  |  |  |  | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:55"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | Glances |  | . | python, -m, pip, install, .[all], pytest, pytest-asyncio, docutils | ci | dichiarato | .github/workflows/test.yml:94 | python -m pip install ".[all]" pytest pytest-asyncio docutils | Installs Glances with all optional extras and pytest dependencies in Windows and macOS CI. |  |  | .github/workflows/test.yml:126 |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}], "tools": [{"name": "python", "at": ".github/workflows/test.yml:87"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | glances/outputs/static |  | glances/outputs/static | npm, ci | ci | dichiarato | .github/workflows/webui.yml:33 | npm ci | Installs pinned npm dependencies for the Vue 3 WebUI build in CI. |  |  |  |  |  | `{"files": [{"name": "package-lock.json", "at": "glances/outputs/static/package-lock.json"}], "tools": [{"name": "node", "at": ".github/workflows/webui.yml:25"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | Glances |  | . | .venv-uv/bin/uv, sync, --all-extras, --no-group, dev | project | dichiarato | Makefile:50 | $(UV_RUN) sync --all-extras --no-group dev | Creates the local uv virtualenv with all runtime extras excluding dev tools. |  |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}, {"name": "uv.lock", "at": "uv.lock"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | Glances |  | . | .venv-uv/bin/uv, sync | project | dichiarato | Makefile:56 | $(UV_RUN) sync | Creates the minimal local uv virtualenv with core runtime dependencies only. |  |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}, {"name": "uv.lock", "at": "uv.lock"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | Glances |  | . | .venv-uv/bin/uv, sync, --dev, --all-extras | project | dichiarato | Makefile:65 | $(UV_RUN) sync --dev --all-extras | Creates the full developer uv virtualenv with all extras and dev/test tools. |  |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}, {"name": "uv.lock", "at": "uv.lock"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | Glances |  | . | .venv-uv/bin/uv, run, python, -m, playwright, install, chromium | project | dichiarato | Makefile:66 | $(UV_RUN) run python -m playwright install chromium | Installs the Playwright Chromium browser binary locally for WebUI end-to-end tests. |  |  |  |  |  | `{"commands": [{"name": "make venv-dev", "at": "Makefile:64"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | Glances |  | docker-files | /venv-build/bin/python${PYTHON_VERSION}, -m, pip, install, --target=/venv/lib/python${PYTHON_VERSION}/site-packages, -r, docker-requirements.txt | project | dichiarato | docker-files/alpine.Dockerfile:78 | pip install --target="/venv/lib/python${PYTHON_VERSION}/site-packages" | Installs minimal Docker runtime Python dependencies into the Alpine image virtualenv. |  |  |  |  |  | `{"files": [{"name": "docker-requirements.txt", "at": "docker-requirements.txt"}], "env": [{"name": "PYTHON_VERSION", "at": "docker-files/alpine.Dockerfile:13"}]}` | not measured | yes |  |  | Runs in the Alpine Docker build stage (build context '.'; runtime WORKDIR is /app). |  |  |  |
| prepares | Glances |  | docker-files | /venv-build/bin/python${PYTHON_VERSION}, -m, pip, install, --target=/venv/lib/python${PYTHON_VERSION}/site-packages, -r, all-requirements.txt | project | dichiarato | docker-files/alpine.Dockerfile:91 | pip install --target="/venv/lib/python${PYTHON_VERSION}/site-packages" | Installs all optional Glances Python dependencies into the Alpine full image virtualenv. |  |  |  |  |  | `{"files": [{"name": "all-requirements.txt", "at": "all-requirements.txt"}], "env": [{"name": "PYTHON_VERSION", "at": "docker-files/alpine.Dockerfile:13"}, {"name": "CASS_DRIVER_NO_CYTHON", "at": "docker-files/alpine.Dockerfile:87"}, {"name": "CARGO_NET_GIT_FETCH_WITH_CLI", "at": "docker-files/alpine.Dockerfile:89"}]}` | not measured | yes |  |  | Runs in the Alpine buildfull stage (build context '.'; runtime WORKDIR is /app). |  |  |  |
| prepares | Glances |  | docker-files | python3, -m, pip, install, --target=/venv/lib/python${PYTHON_VERSION}/site-packages, -r, docker-requirements.txt | project | dichiarato | docker-files/ubuntu.Dockerfile:82 | RUN python3 -m pip install --target="/venv/lib/python${PYTHON_VERSION}/site-packages" | Installs minimal Docker runtime Python dependencies into the Ubuntu image virtualenv. |  |  |  |  |  | `{"files": [{"name": "docker-requirements.txt", "at": "docker-requirements.txt"}], "env": [{"name": "PYTHON_VERSION", "at": "docker-files/ubuntu.Dockerfile:12"}, {"name": "DEBIAN_FRONTEND", "at": "docker-files/ubuntu.Dockerfile:19"}]}` | not measured | yes |  |  | Runs in the Ubuntu buildminimal stage (build context '.'; runtime WORKDIR is /app). |  |  |  |
| prepares | Glances |  | docker-files | python3, -m, pip, install, --target=/venv/lib/python${PYTHON_VERSION}/site-packages, -r, all-requirements.txt | project | dichiarato | docker-files/ubuntu.Dockerfile:90 | RUN python3 -m pip install --target="/venv/lib/python${PYTHON_VERSION}/site-packages" | Installs all optional Glances Python dependencies into the Ubuntu full image virtualenv. |  |  |  |  |  | `{"files": [{"name": "all-requirements.txt", "at": "all-requirements.txt"}], "env": [{"name": "PYTHON_VERSION", "at": "docker-files/ubuntu.Dockerfile:12"}, {"name": "DEBIAN_FRONTEND", "at": "docker-files/ubuntu.Dockerfile:19"}]}` | not measured | yes |  |  | Runs in the Ubuntu buildfull stage (build context '.'; runtime WORKDIR is /app). |  |  |  |
| builds | Glances |  | . | python3, -m, build | ci | dichiarato | .github/workflows/build.yml:29 | run: python3 -m build | Builds the Glances wheel and source distribution tarball in CI. |  |  |  |  | `[{"root": ".", "argv": ["python3", "-m", "pip", "install", "build", "--user"], "declared_in": ".github/workflows/build.yml:23"}]` | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}], "tools": [{"name": "python", "at": ".github/workflows/build.yml:19"}]}` | not measured |  |  |  |  |  |  |  |
| builds | glances/outputs/static |  | glances/outputs/static | npm, run, build | ci | dichiarato | .github/workflows/webui.yml:34 | npm run build | Compiles the production Vue 3 WebUI bundles into glances/outputs/static/public/ in CI. |  |  |  |  | `[{"root": "glances/outputs/static", "argv": ["npm", "ci"], "declared_in": ".github/workflows/webui.yml:33"}]` | `{"files": [{"name": "webpack.config.js", "at": "glances/outputs/static/webpack.config.js"}], "tools": [{"name": "node", "at": ".github/workflows/webui.yml:25"}]}` | not measured |  |  |  |  |  |  |  |
| builds | glances/outputs/static |  | glances/outputs/static | webpack, --progress, --mode=production | project | dichiarato | glances/outputs/static/package.json:35 | "build": "webpack --progress --mode=production" | Bundles glances.js and browser.js for production using Webpack 5 and vue-loader. |  |  |  | glances/outputs/static/webpack.config.js:10 |  |  | not measured |  |  |  |  |  |  |  |
| builds | Glances |  | . | make, webui | project | dichiarato | Makefile:267 | webui: ## Build the Web UI | Installs WebUI dependencies, rebuilds committed public bundles, and audits production npm packages. |  |  |  |  |  |  | not measured |  |  |  |  | glances/outputs/static |  |  |
| builds | Glances |  | . | .venv-uv/bin/uv, build | project | dichiarato | Makefile:171 | $(UV_RUN) build | Builds the Python sdist and wheel locally using uv. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |
| builds | Glances |  | . | docker, buildx, build, --target, full, -f, docker-files/alpine.Dockerfile, -t, glances:local-alpine-full, . | project | dichiarato | Makefile:302 | $(DOCKER_BUILD) --target $$* -f $$< -t glances:local-$(DISTRO)-$$* . | Builds local Alpine or Ubuntu Docker images (full or minimal targets) via docker buildx. |  |  |  |  |  | `{"files": [{"name": "alpine.Dockerfile", "at": "docker-files/alpine.Dockerfile"}], "env": [{"name": "IMAGE_VERSION", "at": "docker-files/alpine.Dockerfile:12"}, {"name": "PYTHON_VERSION", "at": "docker-files/alpine.Dockerfile:13"}]}` | not measured |  |  |  | Makefile pattern rule expands to docker-alpine-full, docker-alpine-minimal, docker-ubuntu-full, and docker-ubuntu-minimal. |  |  |  |
| builds | Glances |  | . | snapcraft | project | dichiarato | Makefile:293 | snapcraft | Builds the confined Snap package for Glances. |  |  |  | snap/snapcraft.yaml:1 |  |  | not measured |  |  |  |  |  |  |  |
| starts | Glances | Main curses dashboard | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf | project | dichiarato | Makefile:328 | $(UV_RUN) run python -m glances -C $(CONF) | Starts Glances locally in interactive curses TUI mode with the repository configuration file. |  |  |  |  |  | `{"files": [{"name": "conf/glances.conf", "at": "conf/glances.conf"}]}` | not measured |  | tui |  |  |  |  |  |
| starts | Glances | Main curses dashboard | . | .venv-uv/bin/uv, run, python, -m, glances | project | dichiarato | Makefile:334 | $(UV_RUN) run python -m glances | Starts Glances in interactive curses TUI mode using the default user or system glances.conf. |  |  |  |  |  |  | not measured |  | tui |  |  |  |  |  |
| starts | Glances | Main curses dashboard | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf, -c, localhost | project | dichiarato | Makefile:380 | $(UV_RUN) run python -m glances -C $(CONF) -c localhost | Starts the curses TUI in remote REST client mode connected to a Glances v5 server on localhost:61208. |  |  |  |  |  |  | not measured |  | tui |  |  |  |  |  |
| starts | Glances | Curses server browser | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf, --browser | project | dichiarato | Makefile:383 | $(UV_RUN) run python -m glances -C $(CONF) --browser | Starts the multi-server curses browser listing static and Zeroconf-discovered Glances v5 hosts. |  |  |  |  |  |  | not measured |  | tui |  |  |  |  |  |
| starts | Glances | Web monitoring dashboard | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf, -s | project | dichiarato | Makefile:362 | $(UV_RUN) run python -m glances -C $(CONF) -s | Starts the FastAPI + Uvicorn server on 127.0.0.1:61208 serving both the REST API v5 and the bundled Vue 3 Web UI. |  |  |  |  |  | `{"files": [{"name": "conf/glances.conf", "at": "conf/glances.conf"}]}` | not measured |  | web | 61208 |  |  | glances/main.py:85 |  |
| starts | Glances | Web monitoring dashboard | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf, -s, --enable-mcp | project | dichiarato | Makefile:365 | $(UV_RUN) run python -m glances -C $(CONF) -s --enable-mcp | Starts the FastAPI server with the Vue 3 Web UI, REST API v5, and MCP server mounted at /mcp and /mcp/sse. |  |  |  |  |  |  | not measured |  | web | 61208 |  |  | glances/main.py:85 |  |
| starts | Glances | Web central browser | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf, -s, --browser | project | dichiarato | Makefile:386 | $(UV_RUN) run python -m glances -C $(CONF) -s --browser | Starts the FastAPI server with the Web Central Browser page enabled at /browser and /api/5/serverslist. |  |  |  |  |  |  | not measured |  | web | 61208 |  |  | glances/main.py:85 |  |
| starts | Glances |  | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf, -s, --disable-webui | project | dichiarato | Makefile:377 | $(UV_RUN) run python -m glances -C $(CONF) -s --disable-webui | Starts the FastAPI server in headless REST API v5 mode without mounting the Web UI. |  |  |  |  |  |  | not measured |  |  | 61208 |  |  | glances/main.py:85 |  |
| starts | glances/outputs/static | Web monitoring dashboard | glances/outputs/static | webpack, serve, --mode=development | project | dichiarato | glances/outputs/static/package.json:36 | "start": "webpack serve --mode=development" | Starts the Webpack Dev Server with HMR on port 61209 proxying /api requests to a running Glances server on port 61208. |  |  |  | glances/outputs/static/webpack.config.js:82 |  | `{"env": [{"name": "PORT", "at": "glances/outputs/static/webpack.config.js:8"}]}` | not measured |  | web | 61209 |  |  | glances/outputs/static/webpack.config.js:8 |  |
| starts | Glances |  | docker-files | /bin/sh, -c, /venv/bin/python${PYTHON_VERSION} -m glances ${GLANCES_OPT} | project | dichiarato | docker-files/alpine.Dockerfile:125 | CMD ["/bin/sh", "-c", "/venv/bin/python${PYTHON_VERSION} -m glances ${GLANCES_OPT}"] | Default container entrypoint launching Glances inside the Alpine or Ubuntu Docker image with flags from GLANCES_OPT. |  |  | docker-files/alpine.Dockerfile:160, docker-files/ubuntu.Dockerfile:127, docker-files/ubuntu.Dockerfile:174 |  |  | `{"env": [{"name": "PYTHON_VERSION", "at": "docker-files/alpine.Dockerfile:124"}, {"name": "GLANCES_OPT", "at": "docker-files/alpine.Dockerfile:125"}]}` | not measured | yes |  | 61208 | Image WORKDIR is /app; starts TUI when GLANCES_OPT is empty or Web UI/REST server when GLANCES_OPT includes -w or -s. |  | docker-files/alpine.Dockerfile:111 |  |
| starts | Glances | Main curses dashboard | . | docker, run, --rm, -e, TZ=${TZ}, -e, GLANCES_OPT=, --pid, host, --network, host, -v, ${PODMAN_SOCK}:${PODMAN_SOCK}:ro, -v, ${DOCKER_SOCK}:${DOCKER_SOCK}:ro, -it, glances:local-alpine-full | project | dichiarato | Makefile:349 | $(DOCKER_RUN) $(DOCKER_OPTS) $(DOCKER_SOCKS) -it glances:local-$* | Runs a locally built Glances Docker image interactively in curses TUI mode with host PID, network, and container sockets. |  |  |  |  |  | `{"env": [{"name": "TZ", "at": "Makefile:17"}, {"name": "GLANCES_OPT", "at": "Makefile:17"}, {"name": "PODMAN_SOCK", "at": "Makefile:14"}, {"name": "DOCKER_SOCK", "at": "Makefile:15"}]}` | not measured | yes | tui |  |  |  |  |  |
| starts | Glances |  | . | .venv-uv/bin/uv, run, python, -m, glances, --fetch | project | dichiarato | Makefile:343 | $(UV_RUN) run python -m glances --fetch | Runs Glances in one-shot CLI fetch summary mode rendered via sandboxed Jinja2. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |
| starts | Glances |  | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf, --issue | project | dichiarato | Makefile:389 | $(UV_RUN) run python -m glances -C $(CONF) --issue | Runs Glances in non-interactive CLI diagnostic report mode (--issue). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |
| starts | Glances |  | . | .venv-uv/bin/uv, run, python, -m, glances, --set-password | project | dichiarato | Makefile:346 | $(UV_RUN) run python -m glances --set-password | Interactively prompts for a password and prints its PBKDF2-SHA256 hash for [outputs] password. |  |  |  |  |  |  | not measured |  |  |  |  |  |  | yes |
| debug | Glances | Main curses dashboard | . | .venv-uv/bin/uv, run, python, -m, glances, -C, conf/glances.conf, -d | project | dichiarato | Makefile:331 | $(UV_RUN) run python -m glances -C $(CONF) -d | Starts Glances in curses TUI mode with debug-level logging enabled. |  |  |  |  |  |  | not measured |  | tui |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | port | port_in | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web monitoring dashboard | docker-compose | docker, compose, up | proposal | proposto | Starts the whole containerized Glances server with Web UI, REST API v5, MCP server, and SMART plugin on host port 61208. | docker-compose/docker-compose.yml defines the full containerized Web UI + REST API + MCP stack on port 61208 without declaring an explicit wrapper script. | yes | web | 61208 | docker-compose/docker-compose.yml:8 | docker-compose/docker-compose.yml:2, docker-compose/docker-compose.yml:52 | `{"files": [{"name": "docker-compose/glances.conf", "at": "docker-compose/docker-compose.yml:43"}], "env": [{"name": "GLANCES_OPT", "at": "docker-compose/docker-compose.yml:52"}, {"name": "TZ", "at": "docker-compose/docker-compose.yml:54"}, {"name": "PYTHONPYCACHEPREFIX", "at": "docker-compose/docker-compose.yml:55"}]}` | not measured |
| starts |  | Main curses dashboard | docker-compose | docker, compose, -f, docker-compose-tui.yml, run, --rm, glances | proposal | proposto | Starts the containerized Glances curses TUI attached to the terminal via Docker Compose. | docker-compose/docker-compose-tui.yml configures interactive TTY TUI execution in a container without an explicit Makefile wrapper. | yes | tui |  |  | docker-compose/docker-compose-tui.yml:2, docker-compose/docker-compose-tui.yml:41 | `{"files": [{"name": "docker-compose/glances.conf", "at": "docker-compose/docker-compose-tui.yml:32"}], "env": [{"name": "GLANCES_OPT", "at": "docker-compose/docker-compose-tui.yml:41"}, {"name": "TZ", "at": "docker-compose/docker-compose-tui.yml:43"}, {"name": "PYTHONPYCACHEPREFIX", "at": "docker-compose/docker-compose-tui.yml:44"}]}` | not measured |
| debug | Glances | Web monitoring dashboard | . | python, -m, debugpy, --listen, 5678, -m, glances, -C, conf/glances.conf, -s, -d | proposal | proposto | Starts the Glances FastAPI server with debugpy listening on port 5678 for debugger attachment. | No IDE launch or remote debugger configuration is declared; debugpy is the standard Python attach protocol over the declared server start command. |  | web | 61208 | glances/main.py:85 | glances/main.py:1886, Makefile:362 |  | not measured |
| debug | glances/outputs/static | Web monitoring dashboard | glances/outputs/static | node, --inspect, node_modules/webpack/bin/webpack.js, serve, --mode=development | proposal | proposto | Starts the Webpack Dev Server under the Node.js V8 inspector for debugging build and proxy configuration. | No debugger launch script is declared for the nested npm package; node --inspect is the standard Node.js debugger attach flag over webpack serve. |  | web | 61209 | glances/outputs/static/webpack.config.js:8 | glances/outputs/static/package.json:36, glances/outputs/static/webpack.config.js:8 |  | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GLANCES_OPT | Command-line flags appended to `python -m glances` inside the Docker container entrypoint. | no | Glances | starts | docker-files/alpine.Dockerfile:125, docker-files/ubuntu.Dockerfile:127 | no |  | `[{"where": "compose", "at": "docker-compose/docker-compose.yml:52", "how": "literal"}, {"where": "compose", "at": "docker-compose/docker-compose-tui.yml:41", "how": "literal"}, {"where": "script", "at": "Makefile:17", "how": "empty"}]` |  |
| GLANCES_LLM_REPORTER__API_KEY | API key for cloud LLM providers (OpenAI, Anthropic, LiteLLM) passed via the GLANCES_<SECTION>__<KEY> config overlay. | yes | Glances | starts | glances/config.py:286, glances/plugins/llm_reporter/llm_reporter.py:103 | no |  |  | LLM health report generation |
| XDG_CONFIG_HOME | Overrides the user configuration directory searched for glances/glances.conf (defaults to ~/.config). | no | Glances | starts, tests | glances/config.py:252 | no | glances/config.py:255 | `[{"where": "script", "at": "tests/test_webui_browser.py:63", "how": "reference"}]` |  |
| XDG_CACHE_HOME | Overrides the cache directory where Glances writes its private rotating log file. | no | Glances | starts, debug | glances/logger.py:32 | no | glances/logger.py:37 | `[{"where": "script", "at": "snap/local/launchers/glances-launch:22", "how": "reference"}]` |  |
| XDG_DATA_HOME | Overrides the base data directory for the Pygal SVG graph exporter (defaults to ~/.local/share). | no | Glances | starts | glances/exports/glances_graph/export.py:61 | no | glances/exports/glances_graph/export.py:61 |  | SVG graph exporter default output path |
| XDG_RUNTIME_DIR | Directory used to locate the rootless Podman Unix socket when running as a non-root user. | no | Glances | starts | glances/plugins/containers/model.py:47 | no | glances/plugins/containers/model.py:47 |  | Rootless Podman container socket discovery |
| LOG_CFG | Path to a custom JSON logging configuration file (set to /app/docker-logger.json in Docker dev images). | no | Glances | starts, debug | glances/logger.py:124 | no | glances/logger.py:110 | `[{"where": "dockerfile", "at": "docker-files/alpine.Dockerfile:154", "how": "literal"}, {"where": "dockerfile", "at": "docker-files/ubuntu.Dockerfile:168", "how": "literal"}]` | Custom JSON logging configuration |
| NO_COLOR | Disables ANSI color escape codes in `glances --fetch` output when present. | no | Glances | starts | glances/outputs/fetch.py:241 | no |  |  | Disable ANSI color in --fetch output |
| TERM | Terminal type reported by `glances --issue` diagnostics. | no | Glances | starts, debug | glances/outputs/issue.py:172 | no | glances/outputs/issue.py:172 |  |  |
| WINDIR | Windows directory searched for System32/nvml.dll by the NVIDIA GPU plugin. | no | Glances | starts | glances/plugins/gpu/cards/nvidia.py:26 | no | glances/plugins/gpu/cards/nvidia.py:26 |  | NVIDIA NVML library lookup on Windows |
| ProgramFiles | Windows Program Files directory searched for NVIDIA Corporation/NVSMI/nvml.dll. | no | Glances | starts | glances/plugins/gpu/cards/nvidia.py:28 | no | glances/plugins/gpu/cards/nvidia.py:28 |  | NVIDIA NVML fallback library lookup on Windows |
| PORT | Listening port for the Webpack dev server (default 61209) or the Makefile local docs HTTP server (default 8008). | no | glances/outputs/static, Glances | starts | glances/outputs/static/webpack.config.js:8, Makefile:246 | no | glances/outputs/static/webpack.config.js:8 | `[{"where": "script", "at": "Makefile:1", "how": "literal"}]` |  |
| TZ | Timezone passed into the Docker container for timestamp display. | no |  | starts | docker-compose/docker-compose.yml:54, docker-compose/docker-compose-tui.yml:43, Makefile:17 | no | docker-compose/docker-compose.yml:54 | `[{"where": "compose", "at": "docker-compose/docker-compose.yml:54", "how": "literal"}, {"where": "compose", "at": "docker-compose/docker-compose-tui.yml:43", "how": "literal"}, {"where": "script", "at": "Makefile:17", "how": "reference"}]` |  |
| PYTHONPYCACHEPREFIX | Redirects Python bytecode cache into /tmp/py_caches inside read-only rootfs Docker containers. | no |  | starts | docker-compose/docker-compose.yml:55, docker-compose/docker-compose-tui.yml:44 | no | docker-compose/docker-compose.yml:55 | `[{"where": "compose", "at": "docker-compose/docker-compose.yml:55", "how": "literal"}, {"where": "compose", "at": "docker-compose/docker-compose-tui.yml:44", "how": "literal"}]` |  |
| PYTHON_VERSION | Python minor version used to build the virtualenv and run Glances inside Docker images. | no | Glances | builds, prepares, starts | docker-files/alpine.Dockerfile:125, docker-files/ubuntu.Dockerfile:127 | no | docker-files/alpine.Dockerfile:13 | `[{"where": "dockerfile", "at": "docker-files/alpine.Dockerfile:13", "how": "literal"}, {"where": "dockerfile", "at": "docker-files/ubuntu.Dockerfile:12", "how": "literal"}]` |  |
| IMAGE_VERSION | Base Alpine (3.24) or Ubuntu (26.04) image version ARG for Docker builds. | no |  | builds | docker-files/alpine.Dockerfile:19, docker-files/ubuntu.Dockerfile:18 | no | docker-files/alpine.Dockerfile:12 | `[{"where": "dockerfile", "at": "docker-files/alpine.Dockerfile:12", "how": "literal"}, {"where": "dockerfile", "at": "docker-files/ubuntu.Dockerfile:11", "how": "literal"}]` |  |
| DEBIAN_FRONTEND | Disables interactive apt prompts during Ubuntu Docker image builds. | no |  | builds, prepares | docker-files/ubuntu.Dockerfile:19 | no | docker-files/ubuntu.Dockerfile:19 | `[{"where": "dockerfile", "at": "docker-files/ubuntu.Dockerfile:19", "how": "literal"}]` |  |
| CASS_DRIVER_NO_CYTHON | Disables Cython compilation when building optional cassandra-driver on Alpine Linux. | no | Glances | builds, prepares | docker-files/alpine.Dockerfile:87 | no | docker-files/alpine.Dockerfile:87 | `[{"where": "dockerfile", "at": "docker-files/alpine.Dockerfile:87", "how": "literal"}]` |  |
| CARGO_NET_GIT_FETCH_WITH_CLI | Configures Cargo to use the git CLI when compiling native wheel dependencies on Alpine. | no | Glances | builds, prepares | docker-files/alpine.Dockerfile:89 | no | docker-files/alpine.Dockerfile:89 | `[{"where": "dockerfile", "at": "docker-files/alpine.Dockerfile:89", "how": "literal"}]` |  |
| SNAP_USER_DATA | Snap runtime user data directory used by the Snap launcher to set XDG_CACHE_HOME. | no |  | starts | snap/local/launchers/glances-launch:21, snap/local/launchers/glances-launch:22 | no |  |  | Snap-confined cache directory |
| PODMAN_SOCK | Host Podman socket path mounted read-only by Makefile run-docker-* targets. | no |  | starts | Makefile:16 | no | Makefile:14 | `[{"where": "script", "at": "Makefile:14", "how": "literal"}]` |  |
| DOCKER_SOCK | Host Docker socket path mounted read-only by Makefile run-docker-* targets. | no |  | starts | Makefile:16 | no | Makefile:15 | `[{"where": "script", "at": "Makefile:15", "how": "literal"}]` |  |
| DOCKER_USERNAME | Docker Hub username secret used by GitHub Actions to authenticate image pushes. | yes |  | release | .github/workflows/build_docker.yml:98, .github/workflows/ci.yml:49 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:49", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_docker.yml:98", "how": "secret"}]` |  |
| DOCKER_TOKEN | Docker Hub access token secret used by GitHub Actions to push multi-arch images. | yes |  | release | .github/workflows/build_docker.yml:99, .github/workflows/ci.yml:50 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:50", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_docker.yml:99", "how": "secret"}]` |  |
| DEFAULT_DOCKER_IMAGE | Target Docker Hub repository name (nicolargo/glances) in build_docker.yml. | no |  | builds, release | .github/workflows/build_docker.yml:79, .github/workflows/build_docker.yml:105 | no | .github/workflows/build_docker.yml:6 | `[{"where": "ci", "at": ".github/workflows/build_docker.yml:6", "how": "literal"}]` |  |
| PUSH_BRANCH | Boolean flag controlling whether build_docker.yml logs in and pushes images on develop or release tags. | no |  | builds, release | .github/workflows/build_docker.yml:96, .github/workflows/build_docker.yml:104 | no | .github/workflows/build_docker.yml:7 | `[{"where": "ci", "at": ".github/workflows/build_docker.yml:7", "how": "reference"}]` |  |
| DOCKER_PLATFORMS | Target multi-arch platforms for Alpine Docker image builds in CI. | no |  | builds, release | .github/workflows/build_docker.yml:110 | no | .github/workflows/build_docker.yml:10 | `[{"where": "ci", "at": ".github/workflows/build_docker.yml:10", "how": "literal"}]` |  |
| DOCKER_PLATFORMS_UBUNTU | Target multi-arch platforms for Ubuntu Docker image builds in CI. | no |  | builds, release | .github/workflows/build_docker.yml:110 | no | .github/workflows/build_docker.yml:13 | `[{"where": "ci", "at": ".github/workflows/build_docker.yml:13", "how": "literal"}]` |  |
| CHANGING_ARG | Docker build-arg set to github.sha in build_docker.yml to bust layer cache on new commits. | no |  | builds, release | .github/workflows/build_docker.yml:107 | no |  | `[{"where": "ci", "at": ".github/workflows/build_docker.yml:107", "how": "reference"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Glances | Web monitoring dashboard | basic | if auth.startswith("Basic "): | Optional HTTP Basic authentication on Web UI and REST API routes when [outputs] password is set via `glances --set-password` (server is unauthenticated by default on loopback). | glances/webserver.py:668 | glances/webserver.py:676 | `{"from": "seed", "env": [], "at": "glances/main.py:1110", "user": "glances"}` | REST API and Web UI authentication, Web dashboard live polling and theme setup |
| Glances |  | token | @router.post("/token", tags=["auth"]) | Exchanges HTTP Basic credentials at POST /api/5/token for a signed JWT Bearer access token when [outputs] password is configured. | glances/routes.py:284 | glances/routes.py:308 | `{"from": "seed", "env": [], "at": "glances/main.py:1110", "user": "glances"}` | JWT bearer token issuance, Remote server TUI client monitoring |
| Glances |  | token | if auth.startswith("Bearer "): | Optional JWT Bearer token authentication on /api/5/* and /mcp endpoints minted via POST /api/5/token. | glances/webserver.py:662 | glances/webserver.py:664 | `{"from": "seed", "env": [], "at": "glances/main.py:1110", "user": "glances"}` | REST API and Web UI authentication, MCP AI client metric and prompt query |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation, license, agent-instruction, and notebook files (docs/, .claude/, LICENSES/, README.rst, README-pypi.rst, NEWS.rst, AUTHORS, COPYING, CONTRIBUTING.md, CODE-OF-CONDUCT.md, SECURITY.md, CLAUDE.md, glances-v4-vs-v5.md, glances.ipynb, .reuse/) are not runtime node members | Documentation, legal notices, REUSE metadata, and interactive notebook examples rather than runtime code. |
| Top-level tests/, tests-data/, lock/config tooling files (uv.lock, requirements.txt, all-requirements.txt, dev-requirements.txt, docker-requirements.txt, MANIFEST.in, .coveragerc, .dockerignore, .gitattributes, .gitignore, .gitleaks.toml, .mailmap, .pre-commit-config.yaml, .readthedocs.yaml, .cgcignore, sonar-project.properties, err.txt) are not runtime node members | Test suites, fixture snapshots, uv-exported lock requirement lists, packaging metadata, and repository/linter configs. |

### Of the graph

| what | class |
| --- | --- |
| 35 concrete plugin models under glances/plugins/*/model.py (and 32 Vue plugin components under glances/outputs/static/js/Plugin*.vue) are auto-discovered at runtime via pkgutil and grouped rather than enumerated as individual graph entry points | large_surface_not_enumerated |
| 201 test files under tests/ (including 72 tests/test_plugin_*.py files, 20 tests/js/*.mjs files, and 9 tests/test_export_*.sh scripts) are summarized by representative entries rather than enumerated file-by-file | large_surface_not_enumerated |
| Dynamic GLANCES_<SECTION>__<KEY> configuration overlay (glances/config.py:286) can override any key across all 35 plugins, 24 exporters, outputs, global, and alerts sections without a static compile-time variable list | dynamic_configuration |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| Glances | Linting, formatting, security scanning, profiling, requirement export, docs serving, and release-note targets in Makefile and CI workflows | Makefile declares lint, format, lint-readme, codespell, semgrep, trivy, trivy-docker, bandit, pre-commit, profiling-*, memory-leak, memory-profiling, requirements-*, docs-server, docs-jupyter, flatpak, release-note, generate-ssl, and show-version; CI runs Ruff check (test.yml:25), CodeQL (quality.yml:54), and cyber security scans (cyber.yml), none of which are tests/starts/builds/prepares/debug. | other_kind |
| glances/outputs/static | Frontend lint, watch, clean, and npm audit scripts in glances/outputs/static/package.json and Makefile | package.json declares lint, lint-fix, clean, and watch, and Makefile declares webui-audit, webui-audit-fix, and webui-update, which are outside the five command kinds. | other_kind |
| Glances | Port used by Playwright WebUI browser tests in tests/test_webui_browser.py and tests/test_webui_browser_page.py | Both test modules allocate an ephemeral free port on 127.0.0.1 at runtime via socket.bind(("127.0.0.1", 0)) rather than a fixed port. | port_not_declared |
| Glances | Interactive curses TUI screens (Main curses dashboard and Curses server browser) have no live pseudo-terminal UI test suite | tests/test_curses.py, tests/test_curses_renderer.py, and tests/test_curses_formatters.py unit-test layout and formatting logic in-process without driving a real TTY. | no_ui_tests |
| Glances | Uncommented literal placeholder password and token entries in exporter sections of conf/glances.conf, docker-compose/glances.conf, and tests-data/issues/CVE-2026-32633/glances.conf | conf/glances.conf (lines 949, 971, 993, 1056, 1068, 1080, 1089, 1160, 1188), docker-compose/glances.conf (lines 937, 959, 981, 1044, 1056, 1068, 1077, 1148, 1176), and tests-data/issues/CVE-2026-32633/glances.conf (lines 692, 713, 734, 799, 811, 823, 832, 907) contain uncommented non-empty literal password=/token= defaults in sample exporter sections; values were never read or copied. | secret_in_source |
| Glances | Complete enumeration of every dynamic GLANCES_<SECTION>__<KEY> environment variable override | glances/config.py:286 maps any GLANCES_<SECTION>__<KEY> environment variable onto any section and option in glances.conf dynamically at runtime across 35 plugins, 24 exporters, outputs, global, and alerts. | not_established |
