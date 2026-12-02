# Harlequin (`harlequin`)

Written by `python tests/references/case_pages.py` from the references in `examples/harlequin/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/tconbeer/harlequin |
| commit | 96c2b011247b1a9a011b21c3cb7afe9e358353e5 |
| licence | MIT |
| why | Python Textual terminal SQL IDE with a companion headless CLI (hsql), warm Unix-socket sessions, bundled DuckDB and SQLite adapter plugins, SSH tunneling, S3 catalog browsing, and an empty PyPI metapackage. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 60 |
| flows | 20 |
| flow steps | 146 |
| modules | 2 |
| entry points | 71 |
| routes joined to callers | 0 |
| external calls | 18 |
| stores | 11 |
| declared commands | 25 |
| proposed commands | 5 |
| environment variables | 27 |
| of which secret | 5 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Harlequin | altro |  |  |  | Terminal SQL IDE, headless SQL CLI (hsql) with warm Unix-socket sessions, bundled DuckDB and SQLite adapter plugins, VS Code keymap plugin, and the hsql PyPI metapackage. | . | `[{"at": "pyproject.toml:3", "has": "name = \"harlequin\""}, {"at": "pyproject.toml:135", "has": "harlequin = \"harlequin.cli:harlequin\""}]` |  |  |  |  |  |  |
| Terminal IDE | applicazione |  | Harlequin | Terminal | Interactive Textual terminal application (`harlequin`) providing a SQL editor, data catalog, results viewer, data exporter, query history, and modal diagnostics. | src/harlequin/app.py, src/harlequin/app_base.py, src/harlequin/app.tcss, src/harlequin/global.tcss, src/harlequin/cli.py, src/harlequin/__main__.py, src/harlequin/__init__.py, src/harlequin/actions.py, src/harlequin/bindings.py, src/harlequin/colors.py, src/harlequin/copy_formats.py, src/harlequin/copy_widgets.py, src/harlequin/driver.py, src/harlequin/external.py, src/harlequin/locale_manager.py, src/harlequin/messages.py, src/harlequin/palette.py, src/harlequin/windows_timezone.py, src/harlequin/components, src/harlequin/autocomplete, src/harlequin/editor_cache.py, src/harlequin/catalog_cache.py, src/harlequin/cache.py, src/harlequin/history.py | `[{"at": "src/harlequin/app.py:298", "has": "class Harlequin(AppBase):"}, {"at": "src/harlequin/cli.py:508", "has": "tui = Harlequin("}]` |  |  |  |  |  |  |
| Keymap Editor | applicazione |  | Harlequin | Terminal | Standalone Textual TUI launched by `harlequin --keys` for inspecting, modifying, and saving custom keymaps into TOML config files. | src/harlequin/keys_app.py, src/harlequin/keys_app.tcss | `[{"at": "src/harlequin/keys_app.py:359", "has": "class HarlequinKeys(AppBase):"}, {"at": "src/harlequin/cli.py:268", "has": "app = HarlequinKeys("}]` |  |  |  |  |  |  |
| Config Wizard | applicazione |  | Harlequin | Terminal | Interactive Questionary terminal wizard launched by `harlequin --config` to create or update connection profiles in a TOML config file. | src/harlequin/config_wizard.py | `[{"at": "src/harlequin/config_wizard.py:28", "has": "def wizard(config_path: Path \| None) -> None:"}, {"at": "src/harlequin/cli.py:258", "has": "wizard(ctx.params.get(\"config_path\", None))"}]` |  |  |  |  |  |  |
| Headless CLI | applicazione |  | Harlequin | Terminal | The `hsql` headless SQL CLI, inspection modes, Agent Skill distribution, and Unix-socket warm session client and server for scripts and AI agents. | src/harlequin/hsql, .claude-plugin | `[{"at": "pyproject.toml:136", "has": "hsql = \"harlequin.hsql:main\""}, {"at": "src/harlequin/hsql/__init__.py:25", "has": "def main() -> None:"}]` |  |  |  |  |  |  |
| Query Execution Core | funzionalità |  | Harlequin |  | Textual-free shared core powering both `harlequin` and `hsql`: SQL statement splitting, query execution and Arrow normalization, file export and text layouts, config loading/validation/schema, plugin discovery, SSH tunnels, redaction, crash reporting, and query logging. | src/harlequin/statements.py, src/harlequin/query.py, src/harlequin/export.py, src/harlequin/layout.py, src/harlequin/navigate.py, src/harlequin/core_options.py, src/harlequin/options.py, src/harlequin/first_pass.py, src/harlequin/config.py, src/harlequin/config_schema.py, src/harlequin/schemas/config-v1.json, src/harlequin/plugins.py, src/harlequin/adapter.py, src/harlequin/catalog.py, src/harlequin/transaction_mode.py, src/harlequin/keymap.py, src/harlequin/redact.py, src/harlequin/crash.py, src/harlequin/environment.py, src/harlequin/exception.py, src/harlequin/ssh.py, src/harlequin/query_log.py, src/harlequin/py.typed | `[{"at": "pyproject.toml:303", "has": "name = \"The execution core is reachable without the TUI\""}, {"at": "src/harlequin/query.py:1", "has": "Executing SQL and collecting its results, without a UI."}]` |  |  |  |  |  |  |
| DuckDB Adapter | funzionalità |  | Harlequin |  | Bundled default database adapter plugin (`harlequin.adapter:duckdb`) connecting to in-memory or file-backed DuckDB, MotherDuck, and DuckDB extensions. | src/harlequin_duckdb | `[{"at": "pyproject.toml:141", "has": "duckdb = \"harlequin_duckdb:DuckDbAdapter\""}, {"at": "src/harlequin_duckdb/adapter.py:475", "has": "class DuckDbAdapter(HarlequinAdapter):"}]` |  |  |  |  |  |  |
| SQLite Adapter | funzionalità |  | Harlequin |  | Bundled database adapter plugin (`harlequin.adapter:sqlite`) connecting to SQLite3 databases with URI modes, loadable extensions, and manual/auto transactions. | src/harlequin_sqlite | `[{"at": "pyproject.toml:142", "has": "sqlite = \"harlequin_sqlite:HarlequinSqliteAdapter\""}, {"at": "src/harlequin_sqlite/adapter.py:415", "has": "class HarlequinSqliteAdapter(HarlequinAdapter):"}]` |  |  |  |  |  |  |
| VS Code Keymap Plugin | funzionalità |  | Harlequin |  | Bundled default keymap plugin (`harlequin.keymap:vscode`) providing VS Code-style key bindings for the IDE. | src/harlequin_vscode | `[{"at": "pyproject.toml:147", "has": "vscode = \"harlequin_vscode:VSCODE\""}, {"at": "src/harlequin_vscode/__init__.py:20", "has": "VSCODE_EDITOR_BINDINGS = ["}]` |  |  |  |  |  |  |
| Query History Database | database |  | Harlequin | SQLite | Shared local SQLite store (`history.db` in user state dir) holding executed query records and legacy migration markers for both `harlequin` and `hsql`. | src/harlequin/query_log.py | `[{"at": "src/harlequin/query_log.py:157", "has": "user_state_path(appname=\"harlequin\") / \"history.db\""}, {"at": "src/harlequin/query_log.py:53", "has": "create table queries ("}]` |  |  |  |  |  |  |
| hsql Metapackage | altro |  | Harlequin |  | Empty PyPI metapackage pinning the matching `harlequin` version and exposing the `hsql` console script for direct `uvx hsql` installation. | packaging/hsql | `[{"at": "packaging/hsql/pyproject.toml:12", "has": "name = \"hsql\""}, {"at": "packaging/hsql/pyproject.toml:42", "has": "\"harlequin==2.18.0\""}]` |  |  |  |  |  |  |
| Test Suite | altro |  | Harlequin |  | Automated pytest suite covering unit tests, DuckDB/SQLite adapter tests, and Textual pilot functional and SVG snapshot tests. | tests | `[{"at": "pyproject.toml:225", "has": "[tool.pytest.ini_options]"}, {"at": "tests/functional_tests/test_app.py:1", "has": "from"}]` |  |  |  |  |  |  |
| Development and Release Scripts | altro |  | Harlequin |  | Helper scripts for generating the base JSON config schema and hsql CLI reference, staging site artifacts, bumping non-uv versions, benchmarking cold start, profiling, and exporting theme SVGs. | scripts | `[{"at": "scripts/publish_artifacts.py:1", "has": "Stage the files harlequin.sh vendors"}, {"at": "scripts/write_config_schema.py:24", "has": "BASE_SCHEMA_PATH = ("}]` |  |  |  |  |  |  |
| Repository Automation | altro |  | Harlequin |  | GitHub Actions workflows for matrix testing, static checks, Claude plugin validation, packaging, releases, and site artifact PRs, plus Renovate config. | .github | `[{"at": ".github/workflows/test.yml:1", "has": "name: Test"}, {"at": ".github/workflows/publish.yml:1", "has": "name: Build and Publish Package"}]` |  |  |  |  |  |  |
| IDE Workspace | schermata |  | Terminal IDE | Terminal | Main interactive IDE screen composing the Data Catalog (Database, Files, S3 tabs), multi-tab SQL Query Editor, Run Query Bar, Results Viewer, and Keys Panel. | src/harlequin/app.py, src/harlequin/components/code_editor.py, src/harlequin/components/run_query_bar.py, src/harlequin/components/results_viewer.py, src/harlequin/components/data_catalog, src/harlequin/components/keys_panel.py | `[{"at": "src/harlequin/app.py:439", "has": "def compose(self) -> ComposeResult:"}, {"at": "src/harlequin/components/results_viewer.py:221", "has": "self.border_title = \"Query Results\""}]` |  |  |  |  |  |  |
| Data Exporter | schermata |  | Terminal IDE | Terminal | Modal screen (`ExportScreen`) for choosing a destination path, file format (CSV, Parquet, JSON, ORC, Feather), and writer options to export query results. | src/harlequin/components/export_screen.py | `[{"at": "src/harlequin/components/export_screen.py:135", "has": "class ExportScreen"}, {"at": "src/harlequin/components/export_screen.py:179", "has": "container.border_title = \"Data Exporter\""}]` |  |  |  |  |  |  |
| Query History | schermata |  | Terminal IDE | Terminal | Modal screen (`HistoryScreen`) listing logged queries with search, program/status filters, SQL syntax preview, and selection back into the editor. | src/harlequin/components/history_screen.py, src/harlequin/history.py | `[{"at": "src/harlequin/components/history_screen.py:77", "has": "class HistoryScreen"}, {"at": "src/harlequin/components/history_screen.py:156", "has": "self.preview.border_title = \"Highlighted Query Preview\""}]` |  |  |  |  |  |  |
| Harlequin Help | schermata |  | Terminal IDE | Terminal | Modal help screen displaying active key bindings and getting-started documentation. | src/harlequin/components/help_screen.py, src/harlequin/components/help_screen.md | `[{"at": "src/harlequin/components/help_screen.py:14", "has": "class HelpScreen"}, {"at": "src/harlequin/components/help_screen.py:65", "has": "container.border_title = \"Harlequin Help\""}]` |  |  |  |  |  |  |
| Debug Information | schermata |  | Terminal IDE | Terminal | Modal diagnostic screen displaying redacted configuration, active keymaps, adapter details, SSH tunnel status, and terminal environment. | src/harlequin/components/debug_info.py | `[{"at": "src/harlequin/components/debug_info.py:245", "has": "class DebugInfoScreen"}, {"at": "src/harlequin/components/debug_info.py:308", "has": "container.border_title = \"Debug Information\""}]` |  |  |  |  |  |  |
| Catalog Source Dialogs | schermata |  | Terminal IDE | Terminal | Modal prompts (`Show Files` and `Show S3`) allowing the user to open or retarget the local filesystem or S3 catalog tabs at runtime. | src/harlequin/components/catalog_source_screen.py | `[{"at": "src/harlequin/components/catalog_source_screen.py:108", "has": "MODAL_TITLE = \"Show Files\""}, {"at": "src/harlequin/components/catalog_source_screen.py:145", "has": "MODAL_TITLE = \"Show S3\""}]` |  |  |  |  |  |  |
| Cell and Error Modals | schermata |  | Terminal IDE | Terminal | Modal dialogs for inspecting full cell contents (`CellViewModal`), displaying query/adapter/connection errors (`ErrorModal`), and confirming destructive catalog actions (`ConfirmModal`). | src/harlequin/components/text_modal.py, src/harlequin/components/confirm_modal.py, src/harlequin/components/modal.py | `[{"at": "src/harlequin/components/text_modal.py:102", "has": "class CellViewModal"}, {"at": "src/harlequin/components/text_modal.py:125", "has": "class ErrorModal"}]` |  |  |  |  |  |  |
| SQL Autocomplete Engine | funzionalità |  | Terminal IDE |  | Word and member SQL completers built from adapter keywords and lazy-loaded catalog schemas, tables, views, and columns. | src/harlequin/autocomplete | `[{"at": "src/harlequin/autocomplete/__init__.py:4", "has": "completer_factory"}, {"at": "src/harlequin/app.py:1933", "has": "def _build_completers"}]` |  |  |  |  |  |  |
| Editor Buffer Cache | filesystem |  | Terminal IDE |  | Pickled SQL editor buffers (`cache-1.pickle`) and crash-recovery checkpoints (`recovery-<pid>.pickle`, `recovered-*.pickle`, `.replayed`) stored in the user cache directory. | src/harlequin/editor_cache.py, src/harlequin/cache.py | `[{"at": "src/harlequin/editor_cache.py:43", "has": "f\"cache-{CACHE_VERSION}.pickle\""}, {"at": "src/harlequin/editor_cache.py:55", "has": "f\"recovery-{os.getpid()}.pickle\""}]` |  |  |  |  |  |  |
| Catalog Cache | filesystem |  | Terminal IDE |  | Pickled S3 object-tree cache (`catalog-cache-3.pickle`) and legacy v2 history cache (`catalog-cache-2.pickle`) stored in the user cache directory. | src/harlequin/catalog_cache.py | `[{"at": "src/harlequin/catalog_cache.py:102", "has": "f\"catalog-cache-{version}.pickle\""}, {"at": "src/harlequin/catalog_cache.py:75", "has": "def load_legacy_history"}]` |  |  |  |  |  |  |
| Windows Timezone Store | filesystem |  | Terminal IDE |  | Local `tzdata` directory under user data path holding the extracted IANA timezone archive and CLDR `windowsZones.xml` for PyArrow on Windows. | src/harlequin/windows_timezone.py | `[{"at": "src/harlequin/windows_timezone.py:19", "has": "HARLEQUIN_TZ_DATA_PATH = platformdirs.user_data_path(appname=\"harlequin\") / \"tzdata\""}, {"at": "src/harlequin/windows_timezone.py:127", "has": "zone_target = HARLEQUIN_TZ_DATA_PATH / \"windowsZones.xml\""}]` |  |  |  |  |  |  |
| hsql Command | servizio o API |  | Headless CLI | Terminal | Headless Click command running SQL queries with timeouts and structured output, plus inspection and config modes (`--catalog`, `--catalog-search`, `--history`, `--config`, `--info`, `--spec`, `--skill`). | src/harlequin/hsql/__init__.py, src/harlequin/hsql/cli.py, src/harlequin/hsql/output.py, src/harlequin/hsql/diagnostics.py, src/harlequin/hsql/timeout.py, src/harlequin/hsql/modes | `[{"at": "src/harlequin/hsql/cli.py:153", "has": "def build_cli(argv: Sequence[str]) -> click.Command:"}, {"at": "src/harlequin/hsql/cli.py:2035", "has": "def run(argv: Sequence[str], *, served: \"Served \| None\" = None) -> int:"}]` |  |  |  |  |  |  |
| Warm Session Server | servizio o API |  | Headless CLI |  | Long-lived `hsql --serve NAME` daemon holding a warm database connection and optional SSH tunnel, serving framed CLI invocations, status probes, and cancellations over an AF_UNIX socket. | src/harlequin/hsql/server.py, src/harlequin/hsql/protocol.py, src/harlequin/hsql/session.py | `[{"at": "src/harlequin/hsql/server.py:294", "has": "class Server:"}, {"at": "src/harlequin/hsql/server.py:464", "has": "def serve(self) -> ExitCode:"}]` |  |  |  |  |  |  |
| Warm Session Client | funzionalità |  | Headless CLI | Terminal | Stdlib-only fast client routing `hsql --session NAME` or `HSQL_SESSION` invocations, piped stdin, status queries, and Ctrl-C cancels to a running warm session server. | src/harlequin/hsql/client.py, src/harlequin/hsql/protocol.py, src/harlequin/hsql/session.py | `[{"at": "src/harlequin/hsql/client.py:86", "has": "def run("}, {"at": "src/harlequin/hsql/__init__.py:53", "has": "return run(session, argv, os.environ)"}]` |  |  |  |  |  |  |
| Warm Session Socket | filesystem |  | Headless CLI |  | User-private (0700) AF_UNIX socket (`$XDG_RUNTIME_DIR/hsql/<name>.sock` or `$TMPDIR/hsql-<uid>/<name>.sock`) and lock file connecting the warm session client and server on POSIX. | src/harlequin/hsql/session.py, src/harlequin/hsql/server.py | `[{"at": "src/harlequin/hsql/session.py:187", "has": "return os.path.join(runtime_dir(environ), f\"{name}.sock\")"}, {"at": "src/harlequin/hsql/server.py:653", "has": "listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)"}]` |  |  |  |  |  |  |
| Agent Skill Bundle | filesystem |  | Headless CLI |  | Packaged Agent Skill (`SKILL.md` and `references/*.md`) and Claude Code plugin/marketplace manifests distributed via `hsql --skill` and `/plugin install`. | src/harlequin/hsql/skill, .claude-plugin | `[{"at": "src/harlequin/hsql/modes/skill.py:26", "has": "SKILL_DIR = Path(__file__).resolve().parent.parent / \"skill\""}, {"at": ".claude-plugin/marketplace.json:13", "has": "\"source\": \"./src/harlequin/hsql/skill\""}]` |  |  |  |  |  |  |
| SQL Execution Pipeline | funzionalità |  | Query Execution Core |  | Shared tree-sitter-sql statement splitter, two-phase execute/fetch engine with Arrow normalization, DuckDB/PyArrow file exporters, and wcwidth-aligned text table renderers. | src/harlequin/statements.py, src/harlequin/query.py, src/harlequin/export.py, src/harlequin/layout.py | `[{"at": "src/harlequin/statements.py:69", "has": "_LANGUAGE = Language(tree_sitter_sql.language())"}, {"at": "src/harlequin/export.py:58", "has": "def write_file("}]` |  |  |  |  |  |  |
| Configuration Store | filesystem |  | Query Execution Core |  | Layered TOML configuration files (`harlequin.toml`, `.harlequin.toml`, `pyproject.toml`, `config.toml`) loaded with `${VAR}` interpolation, validated via msgspec, and edited in place with tomlkit. | src/harlequin/config.py, src/harlequin/config_schema.py, src/harlequin/schemas/config-v1.json | `[{"at": "src/harlequin/config.py:757", "has": "yield Path.cwd(), (\"harlequin.toml\", \".harlequin.toml\", \"pyproject.toml\")"}, {"at": "src/harlequin/config.py:327", "has": "def write(self) -> None:"}]` |  |  |  |  |  |  |
| SSH Tunnel Manager | funzionalità |  | Query Execution Core |  | Probes SSH configuration (`ssh -G`), opens local port-forwarding tunnels (`ssh -N -L`), monitors child exit, and restarts dropped tunnels. | src/harlequin/ssh.py | `[{"at": "src/harlequin/ssh.py:185", "has": "def open_tunnel("}, {"at": "src/harlequin/ssh.py:589", "has": "process = subprocess.Popen("}]` |  |  |  |  |  |  |
| Plugin Loader | funzionalità |  | Query Execution Core |  | Discovers and lazily loads `harlequin.adapter` and `harlequin.keymap` entry-point plugins, defines the adapter/catalog ABCs, and drives two-phase CLI option attachment and catalog navigation. | src/harlequin/plugins.py, src/harlequin/adapter.py, src/harlequin/catalog.py, src/harlequin/options.py, src/harlequin/core_options.py, src/harlequin/first_pass.py, src/harlequin/keymap.py, src/harlequin/transaction_mode.py, src/harlequin/navigate.py | `[{"at": "src/harlequin/plugins.py:16", "has": "entry_points(group=\"harlequin.adapter\")"}, {"at": "src/harlequin/plugins.py:85", "has": "keymaps = _load_plugins(group=\"harlequin.keymap\")"}]` |  |  |  |  |  |  |
| Crash Report Log | filesystem |  | Query Execution Core |  | Redacted crash report files (`crash-<timestamp>-<pid>.log`, keeping the 10 newest) written to the user log directory on unhandled exceptions. | src/harlequin/crash.py, src/harlequin/redact.py, src/harlequin/environment.py, src/harlequin/exception.py | `[{"at": "src/harlequin/crash.py:49", "has": "user_log_path(appname=\"harlequin\", appauthor=False)"}, {"at": "src/harlequin/crash.py:108", "has": "crash-{now:%Y%m%dT%H%M%SZ}-{os.getpid()}.log"}]` |  |  |  |  |  |  |
| Query Record | entità |  | Query History Database | Query History Database | One executed SQL statement row in `history.db/queries` storing timestamp, program, connection hash, profile, adapter, redacted SQL, status, row count, truncation, elapsed_ms, and error. | src/harlequin/query_log.py::Record, store:history.db/queries | `[{"at": "src/harlequin/query_log.py:40", "has": "class Record:"}, {"at": "src/harlequin/query_log.py:53", "has": "create table queries ("}]` |  |  |  |  |  |  |
| Migrated Connection | entità |  | Query History Database | Query History Database | One-time migration marker in `history.db/migrated_connections` recording connections whose legacy v2 pickled history was imported. | src/harlequin/query_log.py::adopt, store:history.db/migrated_connections | `[{"at": "src/harlequin/query_log.py:72", "has": "create table migrated_connections ("}, {"at": "src/harlequin/query_log.py:394", "has": "def adopt("}]` |  |  |  |  |  |  |
| CI Test and Static Workflows | altro |  | Repository Automation | Github Actions | Continuous integration workflows running matrix pytest across Linux/macOS/Windows and Python 3.10-3.14, ruff/mypy/import-linter, Claude plugin validation, and wheel/sdist build checks. | .github/workflows/test.yml, .github/workflows/static.yml, .github/workflows/test-build.yml | `[{"at": ".github/workflows/test.yml:70", "has": "pytest -m \"not online\""}, {"at": ".github/workflows/static.yml:38", "has": "mypy --no-incremental"}]` |  |  |  |  |  |  |
| Release and Publish Workflows | altro |  | Repository Automation | Github Actions | Release automation bumping versions across both packages and protocol/plugin files, publishing `harlequin` and `hsql` to PyPI and GitHub Releases, and opening a PR to vendor generated artifacts on harlequin.sh. | .github/workflows/release.yml, .github/workflows/publish.yml, .github/workflows/publish-artifacts.yml | `[{"at": ".github/workflows/release.yml:44", "has": "uv version"}, {"at": ".github/workflows/publish.yml:60", "has": "pypa/gh-action-pypi-publish"}]` |  |  |  |  |  |  |
| Dependency Update Config | altro |  | Repository Automation | Renovate | Renovate schedule and automerge rules keeping dependencies and `uv.lock` updated while holding Python floor and coupled Textual pins manual. | .github/renovate.json | `[{"at": ".github/renovate.json:8", "has": "\"schedule\": [\"before 6am on monday\"]"}]` |  |  |  |  |  |  |
| SQL User | attore | external |  |  | Person using the `harlequin` TUI, Keymap Editor, or Config Wizard in a terminal. |  | `[{"at": "src/harlequin/cli.py:362", "has": "This command starts the Harlequin IDE."}]` | src/harlequin/cli.py:362, src/harlequin/config_wizard.py:53, src/harlequin/keys_app.py:359 |  |  |  |  |  |
| Script or AI Agent | attore | external |  |  | Shell script, automation pipeline, or AI coding agent invoking `hsql` commands and warm sessions. |  | `[{"at": "packaging/hsql/pyproject.toml:15", "has": "headless SQL client for scripts and agents"}]` | src/harlequin/hsql/__init__.py:1, src/harlequin/hsql/modes/skill.py:1 |  |  |  |  |  |
| Developer | attore | external |  |  | Maintainer or contributor running tests, static checks, dev servers, artifact generators, and release workflows. |  | `[{"at": "Makefile:6", "has": "check:"}, {"at": ".github/workflows/release.yml:4", "has": "workflow_dispatch:"}]` | Makefile:6, .github/workflows/release.yml:4 |  |  |  |  |  |
| Terminal | dispositivo | external |  |  | Cross-platform terminal emulator (Linux, macOS, Windows) hosting Textual TUI screens, Questionary prompts, and `hsql` stdio streams. |  | `[{"at": "pyproject.toml:6", "has": "The SQL IDE for Your Terminal."}]` | pyproject.toml:15, src/harlequin/app.py:298, src/harlequin/hsql/client.py:300 |  |  |  |  |  |
| User Files and Export Destinations | filesystem | external |  |  | User-supplied local database files, SQL scripts (`-f`), adapter init scripts (`~/.duckdbrc`, `~/.sqliterc`), local catalog directories (`--show-files`), exported result files, and skill install directories (`--skill -o`). |  | `[{"at": "src/harlequin/export.py:74", "has": "destination.parent.mkdir(parents=True, exist_ok=True)"}, {"at": "src/harlequin_duckdb/adapter.py:505", "has": "Path.home() / \".duckdbrc\""}]` | src/harlequin/components/data_catalog/file_tree.py:13, src/harlequin/export.py:58, src/harlequin_duckdb/adapter.py:505, src/harlequin_sqlite/adapter.py:446 |  |  |  |  |  |
| DuckDB | database | external |  |  | Target DuckDB database engine queried via `DuckDbAdapter`, and also used by the execution core to serialize CSV/JSON/Parquet exports and cast Arrow results to VARCHAR. |  | `[{"at": "src/harlequin_duckdb/adapter.py:538", "has": "connection = duckdb.connect("}, {"at": "src/harlequin/export.py:173", "has": "relation = duckdb.from_arrow(data)"}]` | src/harlequin_duckdb/adapter.py:538, src/harlequin/export.py:173 | duckdb | piattaforma di integrazione | target analytical database engine, extension host, and Arrow result serializer | in-process Python library API over memory, local files, or remote extension repositories |  |
| SQLite | database | external |  |  | SQLite database engine accessed both as a user target database via `HarlequinSqliteAdapter` and internally for `history.db`. |  | `[{"at": "src/harlequin_sqlite/adapter.py:518", "has": "conn = sqlite3.connect("}, {"at": "src/harlequin/query_log.py:296", "has": "db = sqlite3.connect(store, check_same_thread=False)"}]` | src/harlequin_sqlite/adapter.py:518, src/harlequin/query_log.py:296 | sqlite | piattaforma di integrazione | target relational database engine and local engine for history.db | in-process Python sqlite3 DB-API over memory or local database files |  |
| MotherDuck | database | external |  |  | Hosted DuckDB cloud service connected through `DuckDbAdapter` using `md:` URIs, `md_token`, and optional SaaS mode. |  | `[{"at": "src/harlequin_duckdb/cli_options.py:60", "has": "MotherDuck service token"}, {"at": "src/harlequin_duckdb/adapter.py:531", "has": "token = f\"?token={self.md_token}\""}]` | src/harlequin_duckdb/cli_options.py:58, src/harlequin_duckdb/adapter.py:531, tests/adapter_tests/test_duckdb.py:66 |  | piattaforma di integrazione | cloud DuckDB database service | DuckDB md: connection URI authenticated with md_token or motherduck_token |  |
| AWS S3 | servizio o API | external |  |  | Amazon S3 (and S3-compatible custom endpoint) buckets and object keys listed by the Data Catalog's S3 tab via `boto3`. |  | `[{"at": "src/harlequin/components/data_catalog/s3_tree.py:163", "has": "s3 = boto3.resource(\"s3\", endpoint_url=self.endpoint_url)"}]` | src/harlequin/components/data_catalog/s3_tree.py:163, pyproject.toml:66 | aws.s3 | piattaforma di integrazione | cloud object storage browsed in the Data Catalog | boto3 S3 resource API listing buckets and objects |  |
| Cloud Storage (GCS) | servizio o API | external |  |  | Google Cloud Storage buckets recognized from `storage.googleapis.com` URIs and queried over its S3 interoperability endpoint. |  | `[{"at": "src/harlequin/components/data_catalog/s3_tree.py:143", "has": "endpoint_url = \"https://storage.googleapis.com\""}]` | src/harlequin/components/data_catalog/s3_tree.py:117, src/harlequin/components/data_catalog/s3_tree.py:143 | gcp.gcs | piattaforma di integrazione | S3-compatible Google Cloud Storage endpoint browsed in the Data Catalog | boto3 S3 resource API pointed at https://storage.googleapis.com |  |
| Third-Party Database Adapters | servizio o API | external |  |  | Out-of-tree adapter distributions installed via extras or separately and discovered through the `harlequin.adapter` entry-point group. |  | `[{"at": "pyproject.toml:67", "has": "postgres = [\"harlequin-postgres\"]"}, {"at": "src/harlequin/plugins.py:59", "has": "entry_points(group=\"harlequin.adapter\")"}]` | pyproject.toml:67, src/harlequin/plugins.py:59 |  | piattaforma di integrazione | pluggable external database engines (Postgres, MySQL, BigQuery, Trino, ODBC, etc.) | Python importlib.metadata entry points in group harlequin.adapter |  |
| OpenSSH Client | gateway | external |  |  | System `ssh` binary invoked to resolve SSH config forwards and hold port-forwarding tunnels open for database connections. |  | `[{"at": "src/harlequin/ssh.py:281", "has": "argv = [SSH, \"-N\", \"-o\", \"ExitOnForwardFailure=yes\"]"}]` | src/harlequin/ssh.py:351, src/harlequin/ssh.py:589 |  | provider | local TCP/Unix port forwarding to remote database hosts | subprocess invocation of ssh -G and ssh -N -L |  |
| External Text Editor | altro | external |  |  | User's external text editor launched on a temporary `.sql` file while the Terminal IDE suspends. |  | `[{"at": "src/harlequin/external.py:30", "has": "EDITOR_ENV_VARS = (\"VISUAL\", \"EDITOR\")"}, {"at": "src/harlequin/external.py:98", "has": "return subprocess.call(list(argv))"}]` | src/harlequin/external.py:30, src/harlequin/external.py:98 |  | provider | external SQL buffer editor configured by $VISUAL or $EDITOR | subprocess invocation over a temporary .sql file while Textual suspends |  |
| IANA Time Zone Database | servizio o API | external |  |  | IANA HTTPS endpoint from which Windows installations download `tzdata-latest.tar.gz` when no timezone database is found. |  | `[{"at": "src/harlequin/windows_timezone.py:113", "has": "https://www.iana.org/time-zones/repository/tzdata-latest.tar.gz"}]` | src/harlequin/windows_timezone.py:113 |  | provider | source of tzdata-latest.tar.gz for PyArrow on Windows | HTTPS download via urllib.request.urlopen |  |
| GitHub | servizio o API | external |  |  | GitHub hosting raw CLDR timezone mapping XML downloaded at runtime on Windows, plus releases and pull requests created by automation. |  | `[{"at": "src/harlequin/windows_timezone.py:123", "has": "raw.githubusercontent.com/unicode-org/cldr"}, {"at": ".github/workflows/publish.yml:63", "has": "softprops/action-gh-release"}]` | src/harlequin/windows_timezone.py:123, .github/workflows/publish.yml:63, .github/workflows/release.yml:70 | github | provider | host for Unicode CLDR windowsZones.xml, GitHub Releases, and repository pull requests | HTTPS raw file download, GitHub CLI, and release/PR actions |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners executing matrix tests, static analysis, builds, PyPI publishing, and site artifact PRs. |  | `[{"at": ".github/workflows/test.yml:21", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/test.yml:19, .github/workflows/publish.yml:19 | github.actions | provider | CI, build, release, and artifact publishing runner | workflow YAML files triggered on push, pull request, merge, and manual dispatch |  |
| PyPI | servizio o API | external |  |  | Python Package Index receiving `harlequin` and `hsql` wheel and sdist releases and resolving locked packages. |  | `[{"at": ".github/workflows/publish.yml:60", "has": "pypa/gh-action-pypi-publish"}]` | .github/workflows/publish.yml:60, uv.lock:1 |  | provider | Python package registry publishing harlequin and hsql distributions | OIDC trusted publishing via pypa/gh-action-pypi-publish |  |
| Renovate | servizio o API | external |  |  | Renovate bot opening and automerging dependency and `uv.lock` update PRs on schedule. |  | `[{"at": ".github/renovate.json:2", "has": "renovate-schema.json"}]` | .github/renovate.json:2 | renovate | provider | automated dependency and lockfile update bot | scheduled repository scan configured by .github/renovate.json |  |
| npm | servizio o API | external |  |  | npm registry from which the `static.yml` plugin validation job installs `@anthropic-ai/claude-code`. |  | `[{"at": ".github/workflows/static.yml:79", "has": "npm install -g @anthropic-ai/claude-code@2.1.251"}]` | .github/workflows/static.yml:79 | npm | provider | package registry supplying @anthropic-ai/claude-code for CI plugin validation | npm install -g in static.yml |  |
| Harlequin Documentation Site | applicazione | unseen |  |  | Separate website repository serving harlequin.sh that receives automated PRs vendoring the config JSON schema, hsql CLI reference, and Agent Skill. |  | `[{"at": ".github/workflows/publish-artifacts.yml:41", "has": "SITE_REPO: tconbeer/harlequin-web"}, {"at": "AGENTS.md:9", "has": "tconbeer/harlequin-web"}]` |  |  |  |  |  | https://github.com/tconbeer/harlequin-web |

## 4. Flows

### Terminal IDE startup and connection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | SQL User, Terminal IDE, Configuration Store, Plugin Loader, DuckDB Adapter, SQLite Adapter, Third-Party Database Adapters, VS Code Keymap Plugin, DuckDB, SQLite, User Files and Export Destinations, IDE Workspace, Editor Buffer Cache, Catalog Cache, SQL Autocomplete Engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal IDE | `harlequin [OPTIONS] [CONN_STR]` invoked in the terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | IDE Workspace | connected TUI workspace with catalog tree, restored editor buffers, and SQL completers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | Terminal IDE | harlequin command, profile, adapter, and connection strings | attiva | src/harlequin/cli.py:589 | def harlequin() -> None: |
| 2 | Configuration Store | Terminal IDE | merged TOML profile and user-defined keymaps | legge | src/harlequin/cli.py:370 | load_profile_and_keymaps( |
| 3 | Terminal IDE | Plugin Loader | requested adapter name and keymap plugin lookup | chiama | src/harlequin/cli.py:392 | adapter_cls = _adapter_class(adapter_name) |
| 4 | Plugin Loader | DuckDB Adapter | DuckDbAdapter class instantiation | chiama | src/harlequin/plugins.py:70 | ep.load() |
| 5 | Plugin Loader | SQLite Adapter | HarlequinSqliteAdapter class instantiation | chiama | src/harlequin/plugins.py:70 | ep.load() |
| 6 | Plugin Loader | Third-Party Database Adapters | installed third-party adapter plugin class | chiama | src/harlequin/plugins.py:70 | ep.load() |
| 7 | VS Code Keymap Plugin | Plugin Loader | VSCODE keymap bindings | legge | src/harlequin/plugins.py:85 | _load_plugins(group="harlequin.keymap") |
| 8 | Terminal IDE | IDE Workspace | mounted Textual application widgets and bindings | chiama | src/harlequin/cli.py:525 | tui.run() |
| 9 | Editor Buffer Cache | IDE Workspace | saved SQL buffers or crash-recovery buffers | legge | src/harlequin/components/code_editor.py:338 | self.startup_cache = load_cache() |
| 10 | Catalog Cache | IDE Workspace | cached S3 object tree | legge | src/harlequin/app.py:1593 | cache = get_catalog_cache() |
| 11 | IDE Workspace | DuckDB Adapter | background connect and catalog fetch | chiama | src/harlequin/app.py:1582 | connection = self.adapter.connect() |
| 12 | IDE Workspace | SQLite Adapter | background connect and catalog fetch | chiama | src/harlequin/app.py:1582 | connection = self.adapter.connect() |
| 13 | User Files and Export Destinations | DuckDB Adapter | local DuckDB file and ~/.duckdbrc init script | legge | src/harlequin_duckdb/adapter.py:581 | init_script = self._read_init_script(self.init_path) |
| 14 | User Files and Export Destinations | SQLite Adapter | local SQLite file and ~/.sqliterc init script | legge | src/harlequin_sqlite/adapter.py:578 | init_script = self._read_init_script(self.init_path) |
| 15 | DuckDB Adapter | DuckDB | database connection, attach, and catalog queries | chiama | src/harlequin_duckdb/adapter.py:538 | connection = duckdb.connect( |
| 16 | SQLite Adapter | SQLite | database connection, attach, and pragma catalog queries | chiama | src/harlequin_sqlite/adapter.py:518 | conn = sqlite3.connect( |
| 17 | IDE Workspace | SQL Autocomplete Engine | adapter completions and catalog metadata | chiama | src/harlequin/app.py:1933 | def _build_completers |
| 18 | IDE Workspace | SQL User | connected workspace with Data Catalog, SQL editor, and completers | trasferisce | src/harlequin/app.py:596 | def initialize_app |

### Interactive SQL query execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | SQL User, IDE Workspace, SQL Execution Pipeline, DuckDB Adapter, SQLite Adapter, DuckDB, SQLite, Query Record, Cell and Error Modals |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | IDE Workspace | Run Query button or run-query shortcut in the Query Editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Query Record | statement execution row inserted and updated in history.db |
| shown value | IDE Workspace | Results Viewer tabs populated with fetched rows and column types |
| shown value | Cell and Error Modals | ErrorModal on query failure or CellViewModal on cell inspection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | IDE Workspace | Run Query button press or run-query key binding | attiva | src/harlequin/app.py:533 | def submit_query_from_run_query_bar |
| 2 | IDE Workspace | SQL Execution Pipeline | selected SQL statements and hard row limit | chiama | src/harlequin/app.py:1659 | for executed in execute( |
| 3 | SQL Execution Pipeline | DuckDB Adapter | split SQL statement and cursor limit | chiama | src/harlequin_duckdb/adapter.py:256 | def execute(self, query: str) |
| 4 | SQL Execution Pipeline | SQLite Adapter | split SQL statement and cursor limit | chiama | src/harlequin_sqlite/adapter.py:197 | def execute(self, query: str) |
| 5 | DuckDB Adapter | DuckDB | SQL execution and Arrow table fetch | chiama | src/harlequin_duckdb/adapter.py:288 | return self.conn.sql(query) |
| 6 | SQLite Adapter | SQLite | SQL execution and row fetch | chiama | src/harlequin_sqlite/adapter.py:210 | cur = self.conn.execute(query) |
| 7 | IDE Workspace | Query Record | executed statement, status, row count, truncation, and elapsed time | scrive | src/harlequin/app.py:1677 | self.query_log.write(executed.statement.sql) |
| 8 | IDE Workspace | SQL Execution Pipeline | cursors for Arrow normalization and soft viewer cap | chiama | src/harlequin/app.py:1846 | result = results[id_] = fetch( |
| 9 | IDE Workspace | Cell and Error Modals | query error modal or expanded cell value modal | chiama | src/harlequin/app.py:1789 | self.push_screen( |
| 10 | IDE Workspace | SQL User | rendered results table tabs or error modal | trasferisce | src/harlequin/app.py:923 | async def load_tables |

### External editor buffer round-trip

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | SQL User, IDE Workspace, External Text Editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | IDE Workspace | Edit in $EDITOR command palette action or binding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | IDE Workspace | active editor buffer replaced with edited SQL text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | IDE Workspace | launch external editor action | attiva | src/harlequin/components/code_editor.py:259 | def action_launch_external_editor |
| 2 | IDE Workspace | External Text Editor | temporary .sql file with current buffer while TUI suspends | chiama | src/harlequin/external.py:140 | returncode = run_in_terminal(app, [*argv, str(path)]) |
| 3 | External Text Editor | IDE Workspace | edited SQL text read back from temp file on zero exit | legge | src/harlequin/external.py:145 | edited_text = path.read_text(encoding="utf-8") |
| 4 | IDE Workspace | SQL User | updated SQL buffer after TUI resumes | trasferisce | src/harlequin/components/code_editor.py:270 | edit = launch_external_editor(self.app, self.text) |

### Headless SQL execution via hsql

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Script or AI Agent, hsql Command, Configuration Store, Plugin Loader, SQL Execution Pipeline, DuckDB Adapter, SQLite Adapter, DuckDB, SQLite, Query Record, User Files and Export Destinations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | hsql Command | `hsql [OPTIONS] -c SQL \| -f FILE [CONN_STR]` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Query Record | statement logged to history.db |
| state change | User Files and Export Destinations | optional output file written via -o |
| returned value | hsql Command | table/CSV/JSON/Parquet/ORC/Feather output on stdout and structured exit code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script or AI Agent | hsql Command | hsql flags, -c SQL or -f script path, and connection strings | attiva | src/harlequin/hsql/__init__.py:63 | code = run(argv) |
| 2 | Configuration Store | hsql Command | resolved profile options for the selected adapter | legge | src/harlequin/hsql/cli.py:161 | found = first_pass( |
| 3 | hsql Command | Plugin Loader | single selected adapter lookup | chiama | src/harlequin/hsql/cli.py:208 | adapter_cls = load_adapter(found.adapter) |
| 4 | User Files and Export Destinations | hsql Command | SQL script file passed via -f/--file | legge | src/harlequin/hsql/cli.py:2449 | def _read_source_text(value: str) -> str: |
| 5 | hsql Command | SQL Execution Pipeline | statements to split, execute, fetch, and serialize | chiama | src/harlequin/hsql/cli.py:2261 | for item in execute(connection, recorded() |
| 6 | SQL Execution Pipeline | DuckDB Adapter | SQL statements on DuckDB connection | chiama | src/harlequin_duckdb/adapter.py:256 | def execute(self, query: str) |
| 7 | SQL Execution Pipeline | SQLite Adapter | SQL statements on SQLite connection | chiama | src/harlequin_sqlite/adapter.py:197 | def execute(self, query: str) |
| 8 | DuckDB Adapter | DuckDB | query execution and Arrow fetch | chiama | src/harlequin_duckdb/adapter.py:288 | return self.conn.sql(query) |
| 9 | SQLite Adapter | SQLite | query execution and row fetch | chiama | src/harlequin_sqlite/adapter.py:210 | cur = self.conn.execute(query) |
| 10 | hsql Command | Query Record | executed statement metadata and outcome | scrive | src/harlequin/hsql/cli.py:2258 | run.record(statement) |
| 11 | SQL Execution Pipeline | User Files and Export Destinations | exported file bytes when -o PATH is supplied | scrive | src/harlequin/hsql/output.py:86 | write_stream(result.arrow_table(), out, format_name, file_options) |
| 12 | hsql Command | Script or AI Agent | formatted result bytes on stdout, redacted diagnostics on stderr, and exit code | trasferisce | src/harlequin/hsql/output.py:84 | out.write(text.getvalue().encode("utf-8")) |

### Warm session serving and forwarding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Script or AI Agent, Warm Session Server, Warm Session Client, Warm Session Socket, hsql Command, DuckDB Adapter, DuckDB |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Warm Session Server | `hsql --serve NAME` daemon startup |
| comando | Warm Session Client | `hsql --session NAME ...` or `HSQL_SESSION=NAME hsql ...` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Warm Session Socket | AF_UNIX socket created while server is active and removed on shutdown |
| returned value | Warm Session Client | low-latency query/status output and exit code from the warm connection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script or AI Agent | Warm Session Server | hsql --serve NAME with connection options and lifetime limits | attiva | src/harlequin/hsql/cli.py:1177 | return Server( |
| 2 | Warm Session Server | DuckDB Adapter | persistent database connection opened once at serve startup | chiama | src/harlequin/hsql/cli.py:1176 | connection = _connected(ctx, adapter_instance) |
| 3 | DuckDB Adapter | DuckDB | held database connection across requests | chiama | src/harlequin_duckdb/adapter.py:538 | connection = duckdb.connect( |
| 4 | Warm Session Server | Warm Session Socket | bound 0700 AF_UNIX listener socket | scrive | src/harlequin/hsql/server.py:653 | listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) |
| 5 | Script or AI Agent | Warm Session Client | hsql --session NAME or HSQL_SESSION invocation | attiva | src/harlequin/hsql/__init__.py:46 | session = requested_session(argv, os.environ) |
| 6 | Warm Session Client | Warm Session Socket | framed REQUEST, STATUS, or CANCEL message over AF_UNIX | chiama | src/harlequin/hsql/client.py:247 | protocol.send_frame( |
| 7 | Warm Session Socket | Warm Session Server | client invocation argv, cwd, forwarded env, and piped stdin | legge | src/harlequin/hsql/server.py:792 | def _attend_client |
| 8 | Warm Session Server | hsql Command | request execution against the held session connection | chiama | src/harlequin/hsql/server.py:926 | def _run( |
| 9 | Warm Session Server | Warm Session Client | STDOUT, STDERR, and EXIT frames over the socket | trasferisce | src/harlequin/hsql/client.py:315 | frame = protocol.recv_frame(connection) |
| 10 | Warm Session Client | Script or AI Agent | relayed stdout/stderr bytes and exit code | trasferisce | src/harlequin/hsql/client.py:320 | sys.stdout.buffer.write(payload) |

### Headless catalog inspection and search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Script or AI Agent, hsql Command, Plugin Loader, DuckDB Adapter, SQLite Adapter, DuckDB, SQLite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | hsql Command | `hsql --catalog [--path ...]` or `hsql --catalog-search TERM` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | hsql Command | database/schema/relation/column listing written to stdout or -o |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script or AI Agent | hsql Command | --catalog [--path] or --catalog-search TERM invocation | attiva | src/harlequin/hsql/cli.py:667 | if catalog: |
| 2 | hsql Command | Plugin Loader | catalog walk or search delegation | chiama | src/harlequin/hsql/cli.py:1722 | result = catalog_mode.report( |
| 3 | Plugin Loader | DuckDB Adapter | get_catalog or search_catalog query | chiama | src/harlequin/navigate.py:145 | found = connection.search_catalog(term, kind) |
| 4 | Plugin Loader | SQLite Adapter | get_catalog or search_catalog query | chiama | src/harlequin/navigate.py:100 | connection.get_catalog().items |
| 5 | DuckDB Adapter | DuckDB | information_schema and pragma show_databases queries | chiama | src/harlequin_duckdb/adapter.py:312 | found = cur.execute(_SEARCH_SQL[kind], parameters).fetchall() |
| 6 | SQLite Adapter | SQLite | sqlite_schema and pragma_table_info queries | chiama | src/harlequin_sqlite/adapter.py:254 | found = self.conn.execute( |
| 7 | hsql Command | Script or AI Agent | formatted catalog listing or search matches | trasferisce | src/harlequin/hsql/cli.py:1772 | result = catalog_search_mode.report( |

### Keymap customization via Keymap Editor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | SQL User, Terminal IDE, Keymap Editor, Configuration Store, Plugin Loader, VS Code Keymap Plugin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Keymap Editor | `harlequin --keys` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration Store | custom keymap table written to TOML config file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | Terminal IDE | harlequin --keys invocation | attiva | src/harlequin/cli.py:262 | def _keys_app_callback |
| 2 | Terminal IDE | Keymap Editor | launch of HarlequinKeys Textual app | chiama | src/harlequin/cli.py:274 | app.run() |
| 3 | Configuration Store | Keymap Editor | existing profiles and user-defined keymaps | legge | src/harlequin/keys_app.py:474 | profile, user_keymaps = load_profile_and_keymaps( |
| 4 | Keymap Editor | Plugin Loader | installed keymap plugin lookup | chiama | src/harlequin/keys_app.py:479 | all_keymaps = load_keymap_plugins( |
| 5 | VS Code Keymap Plugin | Plugin Loader | default VSCODE key bindings | legge | src/harlequin/plugins.py:85 | _load_plugins(group="harlequin.keymap") |
| 6 | Keymap Editor | Configuration Store | updated [keymaps.<name>] bindings written with tomlkit | scrive | src/harlequin/keys_app.py:558 | config_file.write() |
| 7 | Keymap Editor | SQL User | confirmation panel showing saved keymap path and flag | trasferisce | src/harlequin/keys_app.py:559 | self.app.exit( |

### Profile configuration via wizard and hsql

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | SQL User, Script or AI Agent, Terminal IDE, Config Wizard, hsql Command, Plugin Loader, Configuration Store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Config Wizard | `harlequin --config` |
| comando | hsql Command | `hsql --config show\|validate\|init\|schema` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration Store | TOML profile created or updated without losing comments |
| returned value | hsql Command | redacted config view, validation report, or JSON Schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | Terminal IDE | harlequin --config invocation | attiva | src/harlequin/cli.py:255 | def _config_wizard_callback |
| 2 | Terminal IDE | Config Wizard | interactive profile creation wizard | chiama | src/harlequin/cli.py:258 | wizard(ctx.params.get("config_path", None)) |
| 3 | Configuration Store | Config Wizard | existing TOML config section | legge | src/harlequin/config_wizard.py:41 | config_file = ConfigFile(path) |
| 4 | Config Wizard | Plugin Loader | installed adapter options for Questionary prompts | chiama | src/harlequin/config_wizard.py:52 | adapters = load_adapter_plugins() |
| 5 | Config Wizard | Configuration Store | confirmed profile written via tomlkit | scrive | src/harlequin/config_wizard.py:216 | config_file.write() |
| 6 | Script or AI Agent | hsql Command | hsql --config show\|validate\|init\|schema invocation | attiva | src/harlequin/hsql/cli.py:479 | if config_mode is not None: |
| 7 | Configuration Store | hsql Command | discovered TOML files for show or validate | legge | src/harlequin/hsql/modes/config.py:134 | config = load_config(config_path, provenance=provenance) |
| 8 | hsql Command | Configuration Store | non-interactive profile written by --config init | scrive | src/harlequin/hsql/modes/config.py:218 | config_file.write() |
| 9 | hsql Command | Script or AI Agent | redacted config report, validation diagnostics, or generated JSON Schema | trasferisce | src/harlequin/hsql/modes/config.py:334 | document = build_schema( |

### Query result export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | SQL User, IDE Workspace, Data Exporter, SQL Execution Pipeline, DuckDB, User Files and Export Destinations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | IDE Workspace | Export data action opening Data Exporter modal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User Files and Export Destinations | result dataset written to disk in selected format |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | IDE Workspace | export shortcut or command palette action | attiva | src/harlequin/app.py:1216 | def action_export(self) -> None: |
| 2 | IDE Workspace | Data Exporter | available copy formats and default export path | chiama | src/harlequin/app.py:1238 | ExportScreen( |
| 3 | Data Exporter | SQL Execution Pipeline | Arrow result table, destination path, format, and writer options | chiama | src/harlequin/components/export_screen.py:58 | write_file( |
| 4 | SQL Execution Pipeline | DuckDB | Arrow table serialized as CSV, JSON, or Parquet | usa | src/harlequin/export.py:173 | relation = duckdb.from_arrow(data) |
| 5 | SQL Execution Pipeline | User Files and Export Destinations | exported CSV, Parquet, JSON, ORC, or Feather file | scrive | src/harlequin/export.py:75 | fmt.exporter( |
| 6 | IDE Workspace | SQL User | export completion toast or error modal | trasferisce | src/harlequin/components/export_screen.py:26 | def export_callback( |

### Query history browsing and legacy migration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | SQL User, Script or AI Agent, IDE Workspace, Query History, hsql Command, Catalog Cache, Query Record, Migrated Connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | IDE Workspace | Show Query History shortcut |
| comando | hsql Command | `hsql --history` or `hsql --history-search TERM` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Migrated Connection | legacy v2 history adopted once into history.db |
| shown value | Query History | interactive history modal allowing insertion of a past query into the editor |
| returned value | hsql Command | recent or matching logged queries printed to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | IDE Workspace | open query history action | attiva | src/harlequin/app.py:1250 | def action_show_query_history |
| 2 | Catalog Cache | IDE Workspace | legacy v2 pickled history records for the current connection | legge | src/harlequin/history.py:187 | records = load_legacy_history(connection) |
| 3 | IDE Workspace | Query Record | migrated legacy query rows inserted into history.db | scrive | src/harlequin/history.py:189 | adopted = adopt( |
| 4 | IDE Workspace | Migrated Connection | one-time migration completion marker | scrive | src/harlequin/query_log.py:394 | def adopt( |
| 5 | Query Record | Query History | newest logged queries filtered by connection, text, program, and outcome | legge | src/harlequin/components/history_screen.py:252 | history: History \| None = History.recent( |
| 6 | IDE Workspace | Query History | loaded History records shown in modal | chiama | src/harlequin/app.py:1271 | HistoryScreen( |
| 7 | Query History | SQL User | filtered query list and syntax-highlighted SQL preview | trasferisce | src/harlequin/components/history_screen.py:156 | Highlighted Query Preview |
| 8 | Script or AI Agent | hsql Command | hsql --history or --history-search TERM invocation | attiva | src/harlequin/hsql/cli.py:530 | if history or history_search is not None: |
| 9 | Query Record | hsql Command | logged SQL rows matching filters | legge | src/harlequin/hsql/modes/history.py:60 | rows = recent( |
| 10 | hsql Command | Script or AI Agent | formatted query history table or file output | trasferisce | src/harlequin/hsql/cli.py:1675 | result = history_mode.report( |

### Editor buffer persistence and crash checkpointing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, dati |
| nodes | SQL User, IDE Workspace, Editor Buffer Cache, Catalog Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | IDE Workspace | 60-second Textual interval timer calling `_checkpoint_editor_cache` |
| controllo dell'interfaccia | IDE Workspace | Quit key binding calling `action_quit` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Editor Buffer Cache | buffers checkpointed during session and saved cleanly on exit |
| state change | Catalog Cache | S3 catalog tree cached on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IDE Workspace | Editor Buffer Cache | periodic 60s recovery checkpoint written atomically to recovery-<pid>.pickle | scrive | src/harlequin/app.py:1324 | if write_recovery(cache): |
| 2 | SQL User | IDE Workspace | quit action | attiva | src/harlequin/app.py:1390 | async def action_quit(self) -> None: |
| 3 | IDE Workspace | Editor Buffer Cache | final open tabs written to cache-1.pickle and recovery file removed | scrive | src/harlequin/app.py:1394 | write_editor_cache( |
| 4 | IDE Workspace | Catalog Cache | loaded S3 tree persisted to catalog-cache-3.pickle | scrive | src/harlequin/app.py:1401 | update_catalog_cache( |

### Cloud storage catalog browsing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | SQL User, IDE Workspace, Catalog Source Dialogs, AWS S3, Cloud Storage (GCS), Catalog Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | IDE Workspace | Show S3 action or `--show-s3` CLI/profile option |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | IDE Workspace | S3 tab populated with bucket/prefix hierarchy |
| state change | Catalog Cache | S3 object tree cached to catalog-cache-3.pickle |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | IDE Workspace | open Show S3 dialog or --show-s3 startup option | attiva | src/harlequin/app.py:1539 | def action_show_s3(self) -> None: |
| 2 | IDE Workspace | Catalog Source Dialogs | current S3 location shown in S3SourceScreen | chiama | src/harlequin/app.py:1555 | S3SourceScreen( |
| 3 | Catalog Source Dialogs | IDE Workspace | submitted bucket name, s3:// URI, or GCS/custom endpoint URI | trasferisce | src/harlequin/components/data_catalog/__init__.py:219 | self.s3_tree = S3Tree(uri=uri) |
| 4 | IDE Workspace | AWS S3 | boto3 bucket and object prefix listing | chiama | src/harlequin/components/data_catalog/s3_tree.py:163 | s3 = boto3.resource("s3", endpoint_url=self.endpoint_url) |
| 5 | IDE Workspace | Cloud Storage (GCS) | boto3 S3-compatible object listing at storage.googleapis.com | chiama | src/harlequin/components/data_catalog/s3_tree.py:143 | endpoint_url = "https://storage.googleapis.com" |
| 6 | IDE Workspace | Catalog Cache | previous S3 tree persisted when switching locations | scrive | src/harlequin/app.py:1606 | update_catalog_cache(connection_hash=None, catalog=None, s3_tree=replaced_tree) |
| 7 | IDE Workspace | SQL User | interactive S3 tree in Data Catalog | trasferisce | src/harlequin/components/data_catalog/s3_tree.py:181 | self.post_message(S3Tree.DataReady(data=data)) |

### SSH tunnel setup and automatic reconnection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | SQL User, Script or AI Agent, Terminal IDE, hsql Command, IDE Workspace, SSH Tunnel Manager, OpenSSH Client, Third-Party Database Adapters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal IDE | `harlequin --ssh-host ...` |
| comando | hsql Command | `hsql --ssh-host ...` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OpenSSH Client | local port-forwarding tunnel opened before TUI/adapter connect and stopped on exit |
| state change | IDE Workspace | dropped tunnel and database session transparently reopened on next worker call |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | Terminal IDE | harlequin invocation with --ssh-host and --ssh-forward | attiva | src/harlequin/cli.py:497 | tunnel = _open_tunnel(ctx, ssh_config) |
| 2 | Script or AI Agent | hsql Command | hsql invocation with --ssh-host and --ssh-forward | attiva | src/harlequin/hsql/cli.py:637 | tunnel = _open_tunnel(ctx, ssh_config) |
| 3 | Terminal IDE | SSH Tunnel Manager | SSH host, forwards, batch mode, and timeout | chiama | src/harlequin/cli.py:300 | return open_tunnel(ssh_config) |
| 4 | hsql Command | SSH Tunnel Manager | SSH host, forwards, batch mode, and timeout | chiama | src/harlequin/hsql/cli.py:1028 | return open_tunnel(ssh_config) |
| 5 | SSH Tunnel Manager | OpenSSH Client | ssh -G config probe and ssh -N -L port-forward subprocess | chiama | src/harlequin/ssh.py:589 | process = subprocess.Popen( |
| 6 | Terminal IDE | IDE Workspace | opened SshTunnel handle passed to Harlequin app | chiama | src/harlequin/cli.py:522 | ssh_tunnel=tunnel, |
| 7 | IDE Workspace | SSH Tunnel Manager | batch-mode tunnel restart when a dropped forward is detected | chiama | src/harlequin/app.py:1755 | tunnel.restart() |
| 8 | IDE Workspace | Third-Party Database Adapters | database reconnect through restarted local forward | chiama | src/harlequin/app.py:1756 | connection = self.adapter.connect() |

### MotherDuck connection and DuckDB extension install

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | SQL User, Terminal IDE, DuckDB Adapter, MotherDuck, DuckDB |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal IDE | `harlequin md: ...` or `harlequin -e <extension>` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | DuckDB Adapter | connected MotherDuck or extension-enabled DuckDB session ready for queries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL User | Terminal IDE | md: connection string, --md-token / --md-saas, or -e extension flags | attiva | src/harlequin/cli.py:482 | adapter_instance = adapter_cls( |
| 2 | Terminal IDE | DuckDB Adapter | MotherDuck credentials and extension options | chiama | src/harlequin/app.py:1582 | connection = self.adapter.connect() |
| 3 | DuckDB Adapter | MotherDuck | md: database URI with token and optional saas_mode=true | chiama | src/harlequin_duckdb/adapter.py:539 | database=f"{primary_db}{token}{saas}" |
| 4 | DuckDB Adapter | DuckDB | install_extension and load_extension from default or custom repository | chiama | src/harlequin_duckdb/adapter.py:567 | connection.install_extension( |

### Windows timezone database download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | IDE Workspace, IANA Time Zone Database, GitHub, Windows Timezone Store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | IDE Workspace | `on_mount` spawns `_ensure_tzdata` on Windows unless `--no-download-tzdata` is set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Windows Timezone Store | IANA tzdata and windowsZones.xml saved under user data dir so PyArrow renders timestamptz |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IDE Workspace | IANA Time Zone Database | HTTPS GET for tzdata-latest.tar.gz on Windows when Arrow lacks tzdata | chiama | src/harlequin/windows_timezone.py:112 | response = urlopen( |
| 2 | IDE Workspace | GitHub | HTTPS GET for Unicode CLDR windowsZones.xml | chiama | src/harlequin/windows_timezone.py:122 | zone_response = urlopen( |
| 3 | IDE Workspace | Windows Timezone Store | extracted tzdata files and windowsZones.xml registered with PyArrow | scrive | src/harlequin/windows_timezone.py:130 | pa.set_timezone_db_path(str(HARLEQUIN_TZ_DATA_PATH)) |
| 4 | Windows Timezone Store | IDE Workspace | PyArrow timezone database path checked on startup | legge | src/harlequin/windows_timezone.py:55 | pa.set_timezone_db_path(str(HARLEQUIN_TZ_DATA_PATH)) |

### Agent Skill export and diagnostics

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Script or AI Agent, hsql Command, Agent Skill Bundle, User Files and Export Destinations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | hsql Command | `hsql --skill [-o DIR]`, `hsql --info`, or `hsql --spec` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User Files and Export Destinations | Agent Skill tree copied into target directory when `-o` is supplied |
| returned value | hsql Command | skill markdown or JSON/table CLI metadata written to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script or AI Agent | hsql Command | hsql --skill [-o DIR], --info, or --spec invocation | attiva | src/harlequin/hsql/cli.py:438 | if skill: |
| 2 | Agent Skill Bundle | hsql Command | packaged SKILL.md and references/*.md bytes | legge | src/harlequin/hsql/modes/skill.py:51 | return (SKILL_DIR / FILENAME).read_bytes() |
| 3 | hsql Command | User Files and Export Destinations | installed SKILL.md and references/ directory when -o is given | scrive | src/harlequin/hsql/modes/skill.py:87 | destination.write_bytes(source.read_bytes()) |
| 4 | hsql Command | Script or AI Agent | SKILL.md markdown, installation info, or machine-readable CLI spec on stdout | trasferisce | src/harlequin/hsql/modes/skill.py:71 | out.write(text()) |

### Unhandled crash recovery and reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Terminal IDE, hsql Command, Editor Buffer Cache, Catalog Cache, Crash Report Log, SQL User, Script or AI Agent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Terminal IDE | uncaught exception caught by `AppBase._handle_exception` |
| avvio di un processo | hsql Command | uncaught exception caught by `harlequin.hsql._report_crash` |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Editor Buffer Cache | recovery pickle preserved for adoption on next TUI startup |
| state change | Crash Report Log | redacted crash log file written and pruned to 10 most recent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal IDE | Editor Buffer Cache | active SQL buffers saved to recovered-<ts>-<pid>.pickle before panic | scrive | src/harlequin/app.py:1343 | os.replace(get_recovery_file(), self._crash_recovery_file()) |
| 2 | Terminal IDE | Catalog Cache | S3 catalog cache saved during crash handling | scrive | src/harlequin/app.py:1348 | update_catalog_cache( |
| 3 | Terminal IDE | Crash Report Log | redacted environment, config, traceback, and active SQL buffer | scrive | src/harlequin/app_base.py:126 | report_path = write_crash_report( |
| 4 | hsql Command | Crash Report Log | redacted argv, environment, and traceback on unhandled exception | scrive | src/harlequin/hsql/__init__.py:86 | report_path = write_crash_report( |
| 5 | Terminal IDE | SQL User | clean crash panel with report file path and GitHub crash issue link | trasferisce | src/harlequin/app_base.py:144 | self.panic( |
| 6 | hsql Command | Script or AI Agent | redacted crash message on stderr and CRASH exit code | trasferisce | src/harlequin/hsql/__init__.py:91 | diagnostics.report_crash(report_path) |

### Continuous integration testing and static verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI Test and Static Workflows, Test Suite, Development and Release Scripts, Agent Skill Bundle, npm, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI Test and Static Workflows | push to main, pull request, or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI Test and Static Workflows | pass/fail CI status, cold-start summary, and optional snapshot failure artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to main or pull request triggering test, static, and test-build workflows | attiva | .github/workflows/test.yml:4 | push: |
| 2 | Github Actions | CI Test and Static Workflows | matrix OS and Python 3.10-3.14 workflow jobs | chiama | .github/workflows/test.yml:19 | test: |
| 3 | CI Test and Static Workflows | PyPI | locked dependency sync via uv | usa | .github/workflows/test.yml:58 | uv sync --locked --group test |
| 4 | CI Test and Static Workflows | Test Suite | pytest run excluding online tests plus build/install checks | chiama | .github/workflows/test.yml:70 | pytest -m "not online" |
| 5 | CI Test and Static Workflows | Development and Release Scripts | cold-start import benchmark report | chiama | .github/workflows/static.yml:50 | scripts/cold_start.py |
| 6 | CI Test and Static Workflows | npm | global install of @anthropic-ai/claude-code CLI | usa | .github/workflows/static.yml:79 | npm install -g @anthropic-ai/claude-code@2.1.251 |
| 7 | CI Test and Static Workflows | Agent Skill Bundle | claude plugin validate --strict via test_plugin.py | chiama | .github/workflows/static.yml:82 | pytest tests/unit_tests/test_plugin.py -n0 |

### Package release and site artifact publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Release and Publish Workflows, Development and Release Scripts, hsql Metapackage, PyPI, GitHub, Harlequin Documentation Site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release and Publish Workflows | workflow_dispatch on release.yml and closed/merged release/v* PR on publish.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | PyPI | harlequin and hsql distributions published |
| state change | GitHub | GitHub Release created with attached wheels and sdists |
| state change | Harlequin Documentation Site | PR opened against tconbeer/harlequin-web static/artifacts/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | manual workflow_dispatch with newVersion or merge of release/v* PR | attiva | .github/workflows/release.yml:4 | workflow_dispatch: |
| 2 | Github Actions | Release and Publish Workflows | release branch preparation, PyPI publish, and artifact sync jobs | chiama | .github/workflows/publish.yml:17 | publish-package: |
| 3 | Release and Publish Workflows | Development and Release Scripts | version bump script and artifact staging script | chiama | .github/workflows/release.yml:52 | python scripts/bump_versions.py |
| 4 | Release and Publish Workflows | hsql Metapackage | version pin update and wheel/sdist build of packaging/hsql | chiama | .github/workflows/publish.yml:48 | uv build packaging/hsql --out-dir dist |
| 5 | Release and Publish Workflows | PyPI | harlequin and hsql wheels and sdists via trusted publishing | trasferisce | .github/workflows/publish.yml:60 | pypa/gh-action-pypi-publish |
| 6 | Release and Publish Workflows | GitHub | tagged GitHub Release with changelog and built distributions | scrive | .github/workflows/publish.yml:63 | softprops/action-gh-release |
| 7 | Release and Publish Workflows | Harlequin Documentation Site | automated pull request vendoring config schema, CLI reference, and Agent Skill | trasferisce | .github/workflows/publish-artifacts.yml:132 | thomaseizinger/create-pull-request |

### Scheduled dependency maintenance

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Renovate, Dependency Update Config, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependency Update Config | weekly Monday before 6am America/New_York and monthly first-day lockfile maintenance |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | dependency and lockfile PRs opened and automerged when CI passes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency Update Config | Renovate | schedule, grouping, and automerge rules from .github/renovate.json | legge | .github/renovate.json:8 | "schedule": ["before 6am on monday"] |
| 2 | Renovate | GitHub | weekly dependency and monthly uv.lock update pull requests | scrive | .github/renovate.json:14 | "schedule": ["before 6am on the first day of the month"] |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | pyproject.toml |
| python-project | packaging/hsql | packaging/hsql/pyproject.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| harlequin | . | uv | pyproject.toml | uv.lock | python, css, sql, toml, yaml, json, markdown, makefile | `[{"tool": "python", "version": ">=3.10", "declared_in": "pyproject.toml:5"}, {"tool": "python", "version": "3.10", "declared_in": ".python-version:1"}, {"tool": "python", "version": "py310", "declared_in": "pyproject.toml:184"}, {"tool": "python", "version": "3.10", "declared_in": "pyproject.toml:194"}, {"tool": "python", "version": "3.10-3.14", "declared_in": ".github/workflows/test.yml:32"}, {"tool": "uv", "version": "0.13.9", "declared_in": ".github/workflows/test.yml:52"}]` | python, textual, textual-fastdatatable, textual-textarea, textual-dev, click, rich, rich-click, tree-sitter, tree-sitter-sql, wcwidth, duckdb, sqlite, pyarrow, shandy-sqlfmt, pyperclip, platformdirs, tomli, tomlkit, msgspec, questionary, boto3, hatchling, uv, pytest, pytest-asyncio, pytest-xdist, pytest-textual-snapshot, syrupy, flaky, jsonschema, pyyaml, ruff, mypy, import-linter, pre-commit, pyinstrument, openssh, github-actions, renovate | `{"command": "uv run textual run --dev -c harlequin -P dev -f . f1.db", "declared_in": "Makefile:39", "surface": "tui"}` | `{"command": "uv run pytest -m 'not online'", "declared_in": "Makefile:10", "runner": "pytest", "source": "project"}` |  |
| hsql | packaging/hsql | uv | packaging/hsql/pyproject.toml |  | toml, markdown | `[{"tool": "python", "version": ">=3.10", "declared_in": "packaging/hsql/pyproject.toml:14"}]` | python, hatchling, uv |  |  | Empty PyPI metapackage (`bypass-selection = true`) shipping no modules; pins `harlequin==2.18.0` and re-exports `harlequin.hsql:main`. |

## 7. Edges between modules

| kind | from | to | declared_in | what |
| --- | --- | --- | --- | --- |
| metapackage_dependency | hsql | harlequin | packaging/hsql/pyproject.toml:42 | Exact version pin `harlequin==2.18.0` and shared console script entry point `harlequin.hsql:main`. |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | pyproject.toml:42, src/harlequin_duckdb/adapter.py:9 | duckdb | src/harlequin_duckdb/adapter.py::DuckDbAdapter.connect, src/harlequin_duckdb/adapter.py::DuckDbConnection.execute, src/harlequin/export.py::_export_csv, src/harlequin/export.py::_export_json, src/harlequin/export.py::_export_parquet, src/harlequin/query.py::ResultSet.text_columns |  |
|  | database | src/harlequin_sqlite/adapter.py:3, src/harlequin/query_log.py:15 | sqlite | src/harlequin_sqlite/adapter.py::HarlequinSqliteAdapter.connect, src/harlequin_sqlite/adapter.py::HarlequinSqliteConnection.execute, src/harlequin/query_log.py::QueryLog._open |  |
| MotherDuck | database | src/harlequin_duckdb/cli_options.py:58, src/harlequin_duckdb/adapter.py:531 |  | src/harlequin_duckdb/adapter.py::DuckDbAdapter.connect |  |
|  | servizio o API | pyproject.toml:66, src/harlequin/components/data_catalog/s3_tree.py:19 | aws.s3 | src/harlequin/components/data_catalog/s3_tree.py::S3Tree._reload_objects |  |
|  | servizio o API | src/harlequin/components/data_catalog/s3_tree.py:143 | gcp.gcs | src/harlequin/components/data_catalog/s3_tree.py::S3Tree._reload_objects | https://storage.googleapis.com |
| OpenSSH Client | gateway | src/harlequin/ssh.py:281, src/harlequin/ssh.py:351, src/harlequin/hsql/modes/info.py:113 |  | src/harlequin/ssh.py::resolve_config, src/harlequin/ssh.py::SshTunnel.start, src/harlequin/hsql/modes/info.py::_ssh_client |  |
| External Text Editor | altro | src/harlequin/external.py:30 |  | src/harlequin/external.py::launch_external_editor |  |
| IANA Time Zone Database | servizio o API | src/harlequin/windows_timezone.py:113 |  | src/harlequin/windows_timezone.py::download_tzdata | https://www.iana.org/time-zones/repository/tzdata-latest.tar.gz |
|  | servizio o API | src/harlequin/windows_timezone.py:123, .github/workflows/publish.yml:63, .github/workflows/release.yml:70, .github/workflows/publish-artifacts.yml:132 | github | src/harlequin/windows_timezone.py::download_tzdata, .github/workflows/publish.yml, .github/workflows/release.yml, .github/workflows/publish-artifacts.yml | https://raw.githubusercontent.com/unicode-org/cldr/main/common/supplemental/windowsZones.xml |
|  | servizio o API | .github/workflows/test.yml:19, .github/workflows/static.yml:13, .github/workflows/test-build.yml:19, .github/workflows/release.yml:11, .github/workflows/publish.yml:17, .github/workflows/publish-artifacts.yml:30 | github.actions |  |  |
| PyPI | servizio o API | .github/workflows/publish.yml:60, uv.lock:1 |  | .github/workflows/publish.yml | https://pypi.org/simple |
|  | servizio o API | .github/renovate.json:2 | renovate |  |  |
|  | servizio o API | .github/workflows/static.yml:79 | npm | .github/workflows/static.yml |  |
| Third-Party Database Adapters | servizio o API | pyproject.toml:67, src/harlequin/plugins.py:16 |  | src/harlequin/plugins.py::load_adapter, src/harlequin/plugins.py::load_adapter_plugins |  |

## 9. Entry points

### main

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| harlequin | console_script | harlequin | pyproject.toml:135 | src/harlequin/cli.py::harlequin |
| hsql | console_script | harlequin | pyproject.toml:136 | src/harlequin/hsql/__init__.py::main |
| hsql | console_script | hsql | packaging/hsql/pyproject.toml:57 | src/harlequin/hsql/__init__.py::main |
| python -m harlequin | module_main | harlequin | src/harlequin/__main__.py:3 | src/harlequin/cli.py::harlequin |
| harlequin --keys | mini_app | harlequin | src/harlequin/cli.py:262 | src/harlequin/cli.py::_keys_app_callback |
| harlequin --config | mini_app | harlequin | src/harlequin/cli.py:255 | src/harlequin/cli.py::_config_wizard_callback |
| scripts/write_config_schema.py | script | harlequin | scripts/write_config_schema.py:33 | scripts/write_config_schema.py::main |
| scripts/write_cli_reference.py | script | harlequin | scripts/write_cli_reference.py:233 | scripts/write_cli_reference.py::main |
| scripts/publish_artifacts.py | script | harlequin | scripts/publish_artifacts.py:120 | scripts/publish_artifacts.py::main |
| scripts/bump_versions.py | script | harlequin | scripts/bump_versions.py:70 | scripts/bump_versions.py::main |

### plugin

| name | module | group | at | symbol |
| --- | --- | --- | --- | --- |
| duckdb | harlequin | harlequin.adapter | pyproject.toml:141 | src/harlequin_duckdb/adapter.py::DuckDbAdapter |
| sqlite | harlequin | harlequin.adapter | pyproject.toml:142 | src/harlequin_sqlite/adapter.py::HarlequinSqliteAdapter |
| vscode | harlequin | harlequin.keymap | pyproject.toml:147 | src/harlequin_vscode/__init__.py::VSCODE |

### screen

| name | module | at | symbol |
| --- | --- | --- | --- |
| IDE Workspace | harlequin | src/harlequin/app.py:298 | src/harlequin/app.py::Harlequin |
| Keymap Editor | harlequin | src/harlequin/keys_app.py:359 | src/harlequin/keys_app.py::HarlequinKeys |
| QuitModal | harlequin | src/harlequin/keys_app.py:127 | src/harlequin/keys_app.py::QuitModal |
| InputModal | harlequin | src/harlequin/keys_app.py:238 | src/harlequin/keys_app.py::InputModal |
| EditModal | harlequin | src/harlequin/keys_app.py:255 | src/harlequin/keys_app.py::EditModal |
| Data Exporter | harlequin | src/harlequin/components/export_screen.py:135 | src/harlequin/components/export_screen.py::ExportScreen |
| Query History | harlequin | src/harlequin/components/history_screen.py:77 | src/harlequin/components/history_screen.py::HistoryScreen |
| Harlequin Help | harlequin | src/harlequin/components/help_screen.py:14 | src/harlequin/components/help_screen.py::HelpScreen |
| Debug Information | harlequin | src/harlequin/components/debug_info.py:245 | src/harlequin/components/debug_info.py::DebugInfoScreen |
| Show Files | harlequin | src/harlequin/components/catalog_source_screen.py:107 | src/harlequin/components/catalog_source_screen.py::FilesSourceScreen |
| Show S3 | harlequin | src/harlequin/components/catalog_source_screen.py:144 | src/harlequin/components/catalog_source_screen.py::S3SourceScreen |
| CellViewModal | harlequin | src/harlequin/components/text_modal.py:102 | src/harlequin/components/text_modal.py::CellViewModal |
| ErrorModal | harlequin | src/harlequin/components/text_modal.py:125 | src/harlequin/components/text_modal.py::ErrorModal |
| ConfirmModal | harlequin | src/harlequin/components/confirm_modal.py:11 | src/harlequin/components/confirm_modal.py::ConfirmModal |

### mode

| name | module | at | handler |
| --- | --- | --- | --- |
| hsql SQL query (-c/-f) | harlequin | src/harlequin/hsql/cli.py:2226 | src/harlequin/hsql/cli.py::_execute_all |
| hsql --serve NAME | harlequin | src/harlequin/hsql/cli.py:644 | src/harlequin/hsql/cli.py::_serve |
| hsql --session NAME | harlequin | src/harlequin/hsql/__init__.py:46 | src/harlequin/hsql/client.py::run |
| hsql --session-status | harlequin | src/harlequin/hsql/client.py:224 | src/harlequin/hsql/server.py::Server._send_status |
| hsql --session-reset | harlequin | src/harlequin/hsql/cli.py:601 | src/harlequin/hsql/cli.py::_reset_session |
| hsql --catalog | harlequin | src/harlequin/hsql/cli.py:667 | src/harlequin/hsql/modes/catalog.py::report |
| hsql --catalog-search | harlequin | src/harlequin/hsql/cli.py:704 | src/harlequin/hsql/modes/catalog_search.py::report |
| hsql --history / --history-search | harlequin | src/harlequin/hsql/cli.py:530 | src/harlequin/hsql/modes/history.py::report |
| hsql --config show\|validate\|schema | harlequin | src/harlequin/hsql/cli.py:479 | src/harlequin/hsql/modes/config.py::report |
| hsql --config init | harlequin | src/harlequin/hsql/cli.py:2000 | src/harlequin/hsql/modes/config.py::initialize |
| hsql --info | harlequin | src/harlequin/hsql/cli.py:449 | src/harlequin/hsql/modes/info.py::report |
| hsql --spec | harlequin | src/harlequin/hsql/cli.py:465 | src/harlequin/hsql/modes/spec.py::report |
| hsql --skill | harlequin | src/harlequin/hsql/cli.py:438 | src/harlequin/hsql/modes/skill.py::report |

### action

| module | label | in | at | handler |
| --- | --- | --- | --- | --- |
| harlequin | Run Query | src/harlequin/actions.py | src/harlequin/actions.py:102 | src/harlequin/app.py::Harlequin.action_run_query |
| harlequin | Run Query button | src/harlequin/app.py | src/harlequin/app.py:533 | src/harlequin/app.py::Harlequin.submit_query_from_run_query_bar |
| harlequin | Cancel Query button | src/harlequin/app.py | src/harlequin/app.py:545 | src/harlequin/app.py::Harlequin.cancel_query |
| harlequin | Transaction Mode / Commit / Rollback buttons | src/harlequin/app.py | src/harlequin/app.py:550 | src/harlequin/app.py::Harlequin.handle_transaction_button_press |
| harlequin | Export Data | src/harlequin/actions.py | src/harlequin/actions.py:94 | src/harlequin/app.py::Harlequin.action_export |
| harlequin | Show Query History | src/harlequin/actions.py | src/harlequin/actions.py:88 | src/harlequin/app.py::Harlequin.action_show_query_history |
| harlequin | Show Help Screen | src/harlequin/actions.py | src/harlequin/actions.py:45 | src/harlequin/app.py::Harlequin.action_show_help_screen |
| harlequin | Show Debug Info | src/harlequin/actions.py | src/harlequin/actions.py:83 | src/harlequin/app.py::Harlequin.action_show_debug_info |
| harlequin | Show Files | src/harlequin/actions.py | src/harlequin/actions.py:100 | src/harlequin/app.py::Harlequin.action_show_files |
| harlequin | Show S3 | src/harlequin/actions.py | src/harlequin/actions.py:101 | src/harlequin/app.py::Harlequin.action_show_s3 |
| harlequin | Format Buffer (sqlfmt) | src/harlequin/actions.py | src/harlequin/actions.py:134 | src/harlequin/components/code_editor.py::CodeEditor.action_format |
| harlequin | Edit in External Editor ($VISUAL/$EDITOR) | src/harlequin/actions.py | src/harlequin/actions.py:143 | src/harlequin/components/code_editor.py::CodeEditor.action_launch_external_editor |
| harlequin | Quit | src/harlequin/actions.py | src/harlequin/actions.py:37 | src/harlequin/app.py::Harlequin.action_quit |

### event

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| Harlequin.on_mount | textual_lifecycle | harlequin | src/harlequin/app.py:510 | src/harlequin/app.py::Harlequin.on_mount |
| 60s editor recovery checkpoint timer | scheduled_interval | harlequin | src/harlequin/app.py:530 | src/harlequin/app.py::Harlequin._checkpoint_editor_cache |
| DatabaseConnected | textual_message | harlequin | src/harlequin/app.py:595 | src/harlequin/app.py::Harlequin.initialize_app |
| QueriesExecuted | textual_message | harlequin | src/harlequin/app.py:896 | src/harlequin/app.py::Harlequin.fetch_data_or_reset_table |
| ResultsFetched | textual_message | harlequin | src/harlequin/app.py:922 | src/harlequin/app.py::Harlequin.load_tables |
| AppBase._handle_exception | crash_handler | harlequin | src/harlequin/app_base.py:99 | src/harlequin/app_base.py::AppBase._handle_exception |
| SIGTERM/SIGHUP SSH tunnel cleanup | signal_handler | harlequin | src/harlequin/ssh.py:220 | src/harlequin/ssh.py::stopping_on_signal |
| SIGINT/SIGTERM warm session shutdown | signal_handler | harlequin | src/harlequin/hsql/server.py:747 | src/harlequin/hsql/server.py::Server._stopping_on_signal |

### ipc

| kind | module | protocol | at | handler | caller |
| --- | --- | --- | --- | --- | --- |
| unix_domain_socket | harlequin | framed binary HELLO / REQUEST / STATUS / CANCEL / STDOUT / STDERR / EXIT | src/harlequin/hsql/server.py:653 | src/harlequin/hsql/server.py::Server._attend_client | src/harlequin/hsql/client.py::_exchange |

### test

| name | module | runner | at |
| --- | --- | --- | --- |
| unit_tests | harlequin | pytest | tests/unit_tests/test_cli.py:1 |
| adapter_tests | harlequin | pytest | tests/adapter_tests/test_duckdb.py:1 |
| functional_tests (Textual pilot + SVG snapshots) | harlequin | pytest | tests/functional_tests/test_app.py:1 |

### ci

| name | module | at |
| --- | --- | --- |
| Test matrix | harlequin | .github/workflows/test.yml:19 |
| Static Analysis & Validate Plugin | harlequin | .github/workflows/static.yml:13 |
| Test Build | harlequin | .github/workflows/test-build.yml:19 |
| Create Release Branch | harlequin | .github/workflows/release.yml:11 |
| Build and Publish Package | harlequin | .github/workflows/publish.yml:17 |
| Publish Artifacts to harlequin.sh | harlequin | .github/workflows/publish-artifacts.yml:30 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| duckdb | opens in-memory, file-backed, or MotherDuck DuckDB connection | src/harlequin_duckdb/adapter.py:538 |
| duckdb | installs and loads requested DuckDB extensions from default or custom repository | src/harlequin_duckdb/adapter.py:567 |
| MotherDuck | connects to md: URI with token and optional saas_mode=true | src/harlequin_duckdb/adapter.py:539 |
| duckdb | serializes Arrow tables to CSV, JSON, or Parquet via in-process DuckDB | src/harlequin/export.py:173 |
| sqlite | opens SQLite3 database connection with URI mode and optional extensions | src/harlequin_sqlite/adapter.py:518 |
| sqlite | opens local history.db SQLite database for shared query history | src/harlequin/query_log.py:296 |
| aws.s3 | lists S3 buckets and object keys via boto3.resource('s3') | src/harlequin/components/data_catalog/s3_tree.py:163 |
| gcp.gcs | lists GCS buckets over S3-compatible endpoint https://storage.googleapis.com | src/harlequin/components/data_catalog/s3_tree.py:143 |
| OpenSSH Client | runs `ssh -G` to inspect resolved local forwards and keepalive settings | src/harlequin/ssh.py:353 |
| OpenSSH Client | spawns `ssh -N -o ExitOnForwardFailure=yes -L ... <host>` to open local port forwards | src/harlequin/ssh.py:589 |
| OpenSSH Client | runs `ssh -V` to report OpenSSH client availability and version in `hsql --info` | src/harlequin/hsql/modes/info.py:113 |
| External Text Editor | spawns $VISUAL or $EDITOR subprocess on a temporary .sql file while TUI suspends | src/harlequin/external.py:98 |
| IANA Time Zone Database | downloads tzdata-latest.tar.gz on Windows when Arrow has no timezone database | src/harlequin/windows_timezone.py:112 |
| github | downloads Unicode CLDR windowsZones.xml from raw.githubusercontent.com on Windows | src/harlequin/windows_timezone.py:122 |
| PyPI | publishes harlequin and hsql distributions via OIDC trusted publishing | .github/workflows/publish.yml:60 |
| github | creates tagged GitHub Release with changelog and wheel/sdist assets | .github/workflows/publish.yml:63 |
| github | opens automated PR in tconbeer/harlequin-web vendoring generated artifacts | .github/workflows/publish-artifacts.yml:132 |
| npm | installs @anthropic-ai/claude-code globally in CI for plugin manifest validation | .github/workflows/static.yml:79 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| history.db/queries | SQLite table in user_state_path('harlequin')/history.db | src/harlequin/query_log.py:53, src/harlequin/query_log.py:157 | entità | src/harlequin/query_log.py::QueryLog.write, src/harlequin/query_log.py::QueryLog.update, src/harlequin/query_log.py::adopt | src/harlequin/query_log.py::recent | `{"writes": ["src/harlequin/app.py::Harlequin._execute_query", "src/harlequin/app.py::Harlequin._fetch_data", "src/harlequin/app.py::Harlequin._cancel_query", "src/harlequin/hsql/cli.py::_execute_all", "src/harlequin/history.py::migrate_pickled_history"], "reads": ["src/harlequin/history.py::History.recent", "src/harlequin/components/history_screen.py::HistoryScreen", "src/harlequin/hsql/modes/history.py::report"]}` |
| history.db/migrated_connections | SQLite table recording connections migrated from legacy catalog-cache-2.pickle | src/harlequin/query_log.py:72 | entità | src/harlequin/query_log.py::adopt | src/harlequin/query_log.py::adopt | `{"writes": ["src/harlequin/history.py::migrate_pickled_history"], "reads": ["src/harlequin/history.py::migrate_pickled_history"]}` |
| cache/editor_cache | Pickled open SQL editor buffers (`cache-1.pickle`) in user_cache_dir('harlequin') | src/harlequin/editor_cache.py:43 | filesystem | src/harlequin/editor_cache.py::write_cache | src/harlequin/editor_cache.py::load_cache | `{"writes": ["src/harlequin/app.py::Harlequin.action_quit"], "reads": ["src/harlequin/components/code_editor.py::EditorCollection"]}` |
| cache/editor_recovery | Atomic crash-recovery checkpoints (`recovery-<pid>.pickle`, `recovered-*.pickle`, `.replayed`) | src/harlequin/editor_cache.py:55, src/harlequin/editor_cache.py:136 | filesystem | src/harlequin/editor_cache.py::write_recovery, src/harlequin/editor_cache.py::clear_recovery | src/harlequin/editor_cache.py::adopt_recovery | `{"writes": ["src/harlequin/app.py::Harlequin._checkpoint_editor_cache", "src/harlequin/app.py::Harlequin._save_work_on_crash", "src/harlequin/app.py::Harlequin.action_quit"], "reads": ["src/harlequin/components/code_editor.py::EditorCollection"]}` |
| cache/catalog_cache | Pickled S3 tree cache (`catalog-cache-3.pickle`) and legacy v2 history (`catalog-cache-2.pickle`) | src/harlequin/catalog_cache.py:102 | filesystem | src/harlequin/catalog_cache.py::update_catalog_cache, src/harlequin/catalog_cache.py::restrict_legacy_cache | src/harlequin/catalog_cache.py::get_catalog_cache, src/harlequin/catalog_cache.py::load_legacy_history | `{"writes": ["src/harlequin/app.py::Harlequin.action_quit", "src/harlequin/app.py::Harlequin._save_work_on_crash", "src/harlequin/app.py::Harlequin._swap_s3_cache", "src/harlequin/history.py::migrate_pickled_history"], "reads": ["src/harlequin/app.py::Harlequin._load_catalog_cache", "src/harlequin/history.py::migrate_pickled_history"]}` |
| config/toml_files | Layered TOML config files (explicit path, cwd, user_config_path, home: harlequin.toml, .harlequin.toml, pyproject.toml, config.toml) | src/harlequin/config.py:757 | filesystem | src/harlequin/config.py::ConfigFile.write | src/harlequin/config.py::load_profile, src/harlequin/config.py::load_profile_and_keymaps, src/harlequin/config.py::load_config, src/harlequin/config.py::validate_config_files, src/harlequin/config.py::ConfigFile | `{"writes": ["src/harlequin/config_wizard.py::wizard", "src/harlequin/keys_app.py::HarlequinKeys.action_quit", "src/harlequin/hsql/modes/config.py::initialize"], "reads": ["src/harlequin/cli.py::build_cli", "src/harlequin/hsql/cli.py::build_cli", "src/harlequin/hsql/modes/config.py::report", "src/harlequin/hsql/modes/info.py::report", "src/harlequin/components/debug_info.py::HarlequinDebugInfo"]}` |
| logs/crash_reports | Redacted crash logs (`crash-<timestamp>-<pid>.log`, pruned to 10) in user_log_path('harlequin') | src/harlequin/crash.py:49, src/harlequin/crash.py:108 | filesystem | src/harlequin/crash.py::write_crash_report |  | `{"writes": ["src/harlequin/app_base.py::AppBase._handle_exception", "src/harlequin/hsql/__init__.py::_report_crash"], "reads": []}` |
| data/windows_tzdata | Windows PyArrow IANA tzdata directory and CLDR windowsZones.xml in user_data_path('harlequin')/tzdata | src/harlequin/windows_timezone.py:19 | filesystem | src/harlequin/windows_timezone.py::download_tzdata | src/harlequin/windows_timezone.py::locate_tzdata | `{"writes": ["src/harlequin/app.py::Harlequin._ensure_tzdata"], "reads": ["src/harlequin/app.py::Harlequin._ensure_tzdata"]}` |
| runtime/hsql_socket | POSIX 0700 AF_UNIX socket (`<name>.sock`) and lock file under $XDG_RUNTIME_DIR/hsql or $TMPDIR/hsql-<uid> | src/harlequin/hsql/session.py:187 | filesystem | src/harlequin/hsql/server.py::Server._listen | src/harlequin/hsql/client.py::_connect |  |
| files/exports | User-chosen export files (CSV, TSV, JSON, JSONL, Parquet, ORC, Feather, table/markdown/vertical) and `--skill -o` copies | src/harlequin/export.py:58, src/harlequin/hsql/modes/skill.py:75 | filesystem | src/harlequin/export.py::write_file, src/harlequin/hsql/output.py::write, src/harlequin/hsql/modes/skill.py::install_references |  |  |
| files/init_scripts | Adapter initialization scripts (`~/.duckdbrc`, `~/.sqliterc`, or `--init-path`) | src/harlequin_duckdb/adapter.py:505, src/harlequin_sqlite/adapter.py:446 | filesystem |  | src/harlequin_duckdb/adapter.py::DuckDbAdapter._read_init_script, src/harlequin_sqlite/adapter.py::HarlequinSqliteAdapter._read_init_script |  |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| src/harlequin/core_options.py:525, src/harlequin/hsql/protocol.py:66 | HARLEQUIN_CONFIG_PATH | src/harlequin/core_options.py:525, src/harlequin/hsql/protocol.py:277 | Click envvar for --config-path on both harlequin and hsql; forwarded to warm sessions. |
| src/harlequin/hsql/session.py:24 | HSQL_SESSION | src/harlequin/hsql/session.py:113 | Ambient warm session name; falls back to cold execution with stderr notice if no server is running. |
| src/harlequin/colors.py:54, src/harlequin/hsql/cli.py:2625, src/harlequin/hsql/protocol.py:66 | NO_COLOR | src/harlequin/colors.py:54, src/harlequin/hsql/cli.py:2625, src/harlequin/hsql/protocol.py:277 | Disables terminal ANSI color styling in Questionary and hsql --color auto; forwarded to warm sessions. |
| src/harlequin/external.py:30 | VISUAL | src/harlequin/external.py:69 | Preferred external editor command for editing SQL buffers outside the TUI. |
| src/harlequin/external.py:30 | EDITOR | src/harlequin/external.py:69 | Fallback external editor command when VISUAL is unset. |
| src/harlequin/hsql/session.py:174 | XDG_RUNTIME_DIR | src/harlequin/hsql/session.py:174 | Preferred base directory for POSIX warm-session Unix sockets (hsql/<name>.sock). |
| src/harlequin/hsql/session.py:177 | TMPDIR | src/harlequin/hsql/session.py:177 | Fallback base directory for POSIX warm-session sockets (hsql-<uid>/<name>.sock) when XDG_RUNTIME_DIR is unset. |
| src/harlequin_duckdb/cli_options.py:61, .github/workflows/test.yml:23 | motherduck_token | tests/adapter_tests/test_duckdb.py:65 | Secret MotherDuck service token read directly by DuckDB when connecting to md: URIs without --md-token. |
| src/harlequin/environment.py:61 | TERM | src/harlequin/environment.py:61 | Diagnostic environment metadata included in DebugInfoScreen and crash reports. |
| src/harlequin/environment.py:62 | TERM_PROGRAM | src/harlequin/environment.py:62 |  |
| src/harlequin/environment.py:63 | TERM_PROGRAM_VERSION | src/harlequin/environment.py:63 |  |
| src/harlequin/environment.py:64 | COLORTERM | src/harlequin/environment.py:64 |  |
| src/harlequin/environment.py:65 | SHELL | src/harlequin/environment.py:65 |  |
| src/harlequin/environment.py:65 | COMSPEC | src/harlequin/environment.py:65 |  |
| src/harlequin/environment.py:66 | WSL_DISTRO_NAME | src/harlequin/environment.py:66 |  |
| src/harlequin/environment.py:67 | SSH_CONNECTION | src/harlequin/environment.py:67 |  |
| src/harlequin/environment.py:67 | SSH_TTY | src/harlequin/environment.py:67 |  |
| src/harlequin/ssh.py:970 | PATH | src/harlequin/ssh.py:970 | Searched explicitly to locate the system ssh client without consulting cwd on Windows. |
| src/harlequin/ssh.py:966 | PATHEXT | src/harlequin/ssh.py:966 | Executable extensions searched on Windows when locating ssh. |
| tests/unit_tests/test_plugin.py:168 | CLAUDE_CONFIG_DIR | tests/unit_tests/test_plugin.py:168 | Passed to the claude CLI subprocess in test_plugin.py to isolate plugin validation in tmp_path. |
| .github/workflows/publish-artifacts.yml:40 | SITE_TOKEN | .github/workflows/publish-artifacts.yml:95 | CI secret PAT (from secrets.HARLEQUIN_WEB_TOKEN) scoped to tconbeer/harlequin-web for artifact vendoring PRs. |
| .github/workflows/publish.yml:67 | HARLEQUIN_RELEASE_TOKEN | .github/workflows/publish.yml:67 | GitHub Actions secret token passed to action-gh-release when creating tagged GitHub Releases. |
| .github/workflows/publish-artifacts.yml:125 | GH_TOKEN | .github/workflows/publish-artifacts.yml:125 | Token passed to gh pr list (from SITE_TOKEN) when checking for an existing artifact PR on harlequin-web. |
| .github/workflows/release.yml:72, .github/workflows/publish-artifacts.yml:134 | GITHUB_TOKEN | .github/workflows/release.yml:72, .github/workflows/publish-artifacts.yml:134 | GitHub Actions token used to create release PRs and site artifact PRs. |
| .github/workflows/publish-artifacts.yml:41 | SITE_REPO | .github/workflows/publish-artifacts.yml:94 | Target site repository (tconbeer/harlequin-web) receiving vendored artifacts. |
| .github/workflows/publish-artifacts.yml:42 | SITE_ARTIFACTS_DIR | .github/workflows/publish-artifacts.yml:102 | Destination directory inside harlequin-web (static/artifacts) where artifacts are vendored. |
| .github/workflows/publish-artifacts.yml:43 | STAGED_DIR | .github/workflows/publish-artifacts.yml:89 | Staging directory path passed to scripts/publish_artifacts.py --output in CI. |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | before | note | from_docs | shell | runner | scope | surface | configured_in | interactive | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | harlequin |  |  | . | uv, sync, --locked, --group, test | ci | dichiarato | .github/workflows/test.yml:58 | uv sync --locked --group test | Installs locked runtime and test dependencies with uv. | .github/workflows/static.yml:73 | `{"files": [{"name": "uv.lock", "at": ".github/workflows/test.yml:58"}], "tools": [{"name": "python", "at": ".github/workflows/test.yml:47"}, {"name": "uv", "at": ".github/workflows/test.yml:50"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | uv, sync, --locked, --group, static, --group, test | ci | dichiarato | .github/workflows/static.yml:32 | uv sync --locked --group static --group test | Installs locked static analysis and test dependency groups with uv. |  | `{"files": [{"name": "uv.lock", "at": ".github/workflows/static.yml:32"}], "tools": [{"name": "python", "at": ".github/workflows/static.yml:29"}, {"name": "uv", "at": ".github/workflows/static.yml:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | uv, run, --no-sync, python, -c, from harlequin.windows_timezone import download_tzdata, locate_tzdata; locate_tzdata() or download_tzdata() | ci | dichiarato | .github/workflows/test.yml:66 | locate_tzdata() or download_tzdata() | Pre-downloads the IANA timezone database on Windows runners before parallel xdist workers start. |  | `{"tools": [{"name": "uv", "at": ".github/workflows/test.yml:50"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--locked", "--group", "test"], "declared_in": ".github/workflows/test.yml:58"}]` | Runs only on Windows-latest; avoids worker races downloading tzdata. |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | npm, install, -g, @anthropic-ai/claude-code@2.1.251 | ci | dichiarato | .github/workflows/static.yml:79 | npm install -g @anthropic-ai/claude-code@2.1.251 | Installs the Claude Code CLI globally in CI so test_plugin.py can execute claude plugin validate. |  | `{"tools": [{"name": "npm", "at": ".github/workflows/static.yml:79"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | uv, run, python, scripts/write_config_schema.py | ci | dichiarato | .github/workflows/publish-artifacts.yml:81 | uv run python scripts/write_config_schema.py | Regenerates the committed base JSON config schema at src/harlequin/schemas/config-v1.json. |  | `{"tools": [{"name": "python", "at": ".github/workflows/publish-artifacts.yml:63"}, {"name": "uv", "at": ".github/workflows/publish-artifacts.yml:66"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | uv, run, python, scripts/write_cli_reference.py | ci | dichiarato | .github/workflows/publish-artifacts.yml:82 | uv run python scripts/write_cli_reference.py | Regenerates the committed hsql CLI reference markdown at docs/generated/hsql-reference.md. |  | `{"tools": [{"name": "python", "at": ".github/workflows/publish-artifacts.yml:63"}, {"name": "uv", "at": ".github/workflows/publish-artifacts.yml:66"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | uv, sync, --group, test, --group, static | project | dichiarato | Makefile:7 | uv sync --group test --group static | Syncs runtime, test, and static-analysis dependency groups locally. | Makefile:12, Makefile:18, Makefile:26 | `{"tools": [{"name": "uv", "at": "Makefile:7"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | uv, sync, --group, dev | project | dichiarato | Makefile:38 | uv sync --group dev | Syncs development dependencies (textual-dev, pyinstrument, pre-commit, postgres/mysql adapters). | Makefile:43, Makefile:48, Makefile:54, Makefile:60, Makefile:64 | `{"tools": [{"name": "uv", "at": "Makefile:38"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | uv, sync, --group, static | project | dichiarato | Makefile:33 | uv sync --group static | Syncs static-analysis dependencies before staging published artifacts. |  | `{"tools": [{"name": "uv", "at": "Makefile:33"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | harlequin |  |  | . | localedef, -i, en_US, -f, UTF-8, en_US.UTF-8 | project | dichiarato | AGENTS.md:53 | localedef -i en_US -f UTF-8 en_US.UTF-8 | Generates the en_US.UTF-8 locale required on bare Linux containers by the autouse test fixture. |  |  | not measured |  | tests/conftest.py sets en_US.UTF-8 at session start; without it every test errors in setup on minimal Linux images. | yes |  |  |  |  |  |  |  |
| tests | harlequin | Terminal IDE |  | . | uv, run, --no-sync, pytest, -m, not online, ${{ matrix.os == 'Windows-latest' && '--force-flaky --max-runs=3' \|\| '' }}, --snapshot-warn-unused | ci | dichiarato | .github/workflows/test.yml:70 | uv run --no-sync pytest -m "not online" | Runs the full unit, DuckDB/SQLite adapter, and Textual pilot functional/snapshot test suite in CI, excluding online tests. |  | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:47"}, {"name": "uv", "at": ".github/workflows/test.yml:50"}], "env": [{"name": "motherduck_token", "at": ".github/workflows/test.yml:23"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--locked", "--group", "test"], "declared_in": ".github/workflows/test.yml:58"}]` | pyproject.toml:229 configures -n auto via pytest-xdist. Functional tests also cover Keymap Editor via tests/functional_tests/test_keys_app.py. motherduck_token is injected in the job env though -m 'not online' skips MotherDuck tests. |  | yes | pytest | ui | tui | pyproject.toml:225 |  |  |
| tests | harlequin |  |  | . | uv, run, --no-sync, pytest, tests/unit_tests/test_plugin.py, -n0 | ci | dichiarato | .github/workflows/static.yml:82 | uv run --no-sync pytest tests/unit_tests/test_plugin.py -n0 | Validates the Claude Code marketplace and hsql plugin manifests with claude plugin validate --strict. |  | `{"tools": [{"name": "uv", "at": ".github/workflows/static.yml:62"}, {"name": "claude", "at": "tests/unit_tests/test_plugin.py:164"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--locked", "--group", "test"], "declared_in": ".github/workflows/static.yml:73"}, {"root": ".", "argv": ["npm", "install", "-g", "@anthropic-ai/claude-code@2.1.251"], "declared_in": ".github/workflows/static.yml:79"}]` |  |  |  | pytest | unit |  | pyproject.toml:225 |  |  |
| tests | harlequin | Terminal IDE | Makefile | . | uv, run, pytest, -m, '$(TEST_MARKERS)' | project | dichiarato | Makefile:10 | uv run pytest -m '$(TEST_MARKERS)' | Runs the local unit, adapter, and Textual pilot functional/snapshot test suite with TEST_MARKERS := not online. |  | `{"tools": [{"name": "uv", "at": "Makefile:10"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--group", "test", "--group", "static"], "declared_in": "Makefile:7"}]` | Functional tests also cover Keymap Editor via tests/functional_tests/test_keys_app.py. |  | yes | pytest | ui | tui | pyproject.toml:225 |  |  |
| tests | harlequin | Terminal IDE | Makefile | . | uv, run, --python, 3.12, --group, test, pytest, -m, 'py12 and ($(TEST_MARKERS))' | project | dichiarato | Makefile:11 | uv run --python 3.12 --group test pytest -m 'py12 and ($(TEST_MARKERS))' | Runs Python 3.12+ tests (SQLite autocommit transaction mode adapter tests and Textual pilot UI tests) locally. |  | `{"tools": [{"name": "uv", "at": "Makefile:11"}, {"name": "python", "at": "Makefile:11"}]}` | not measured |  |  |  | yes | pytest | ui | tui | pyproject.toml:225 |  |  |
| tests | harlequin |  |  | . | uv, run, pytest, -m, "not online" | project | dichiarato | AGENTS.md:40 | uv run pytest -m "not online" | Standard documented local pytest invocation covering unit, adapter, and functional tests offline. |  |  | not measured |  |  | yes | yes | pytest | integration |  | pyproject.toml:225 |  |  |
| tests | harlequin | Terminal IDE |  | . | uv, run, pytest, tests/functional_tests/test_app.py::test_select_1, -n0 | project | dichiarato | AGENTS.md:41 | uv run pytest tests/functional_tests/test_app.py::test_select_1 -n0 | Runs a single Textual pilot UI test in a single process without xdist. |  |  | not measured |  |  | yes |  | pytest | ui | tui | pyproject.toml:225 |  |  |
| tests | harlequin |  |  | . | uv, run, pytest, tests/unit_tests/test_import_hygiene.py | project | dichiarato | AGENTS.md:86 | uv run pytest tests/unit_tests/test_import_hygiene.py | Verifies at runtime in subprocesses that headless hsql and adapter imports defer Textual and stay lean. |  |  | not measured |  |  | yes |  | pytest | unit |  | pyproject.toml:225 |  |  |
| builds | harlequin |  |  | . | uv, build, --all-packages | ci | dichiarato | .github/workflows/test-build.yml:53 | uv build --all-packages | Builds wheel and sdist distributions for harlequin via hatchling. | .github/workflows/publish.yml:45, .github/workflows/release.yml:56 | `{"tools": [{"name": "python", "at": ".github/workflows/test-build.yml:44"}, {"name": "uv", "at": ".github/workflows/test-build.yml:47"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | hsql |  |  | . | uv, build, packaging/hsql, --out-dir, dist | ci | dichiarato | .github/workflows/publish.yml:48 | uv build packaging/hsql --out-dir dist | Builds the empty hsql metapackage wheel and sdist into dist/. | .github/workflows/release.yml:57 | `{"files": [{"name": "packaging/hsql/pyproject.toml", "at": ".github/workflows/publish.yml:48"}], "tools": [{"name": "python", "at": ".github/workflows/publish.yml:33"}, {"name": "uv", "at": ".github/workflows/publish.yml:36"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | harlequin |  | Makefile | . | uv, run, python, scripts/publish_artifacts.py | project | dichiarato | Makefile:34 | uv run python scripts/publish_artifacts.py | Stages the generated config schema, hsql CLI reference, Agent Skill, and manifest into dist/artifacts/. |  | `{"tools": [{"name": "uv", "at": "Makefile:34"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--group", "static"], "declared_in": "Makefile:33"}]` |  |  |  |  |  |  |  |  |  |
| builds | harlequin |  |  | . | uv, run, python, scripts/publish_artifacts.py, --output, "$STAGED_DIR" | ci | dichiarato | .github/workflows/publish-artifacts.yml:89 | uv run python scripts/publish_artifacts.py --output "$STAGED_DIR" | Stages the publishable artifacts into the CI workflow staging directory before opening a PR on harlequin-web. |  | `{"tools": [{"name": "python", "at": ".github/workflows/publish-artifacts.yml:63"}, {"name": "uv", "at": ".github/workflows/publish-artifacts.yml:66"}], "env": [{"name": "STAGED_DIR", "at": ".github/workflows/publish-artifacts.yml:89"}]}` | not measured | `[{"root": ".", "argv": ["uv", "run", "python", "scripts/write_config_schema.py"], "declared_in": ".github/workflows/publish-artifacts.yml:81"}, {"root": ".", "argv": ["uv", "run", "python", "scripts/write_cli_reference.py"], "declared_in": ".github/workflows/publish-artifacts.yml:82"}]` |  |  | yes |  |  |  |  |  |  |
| starts | harlequin | Terminal IDE | Makefile | . | uv, run, textual, run, --dev, -c, harlequin, -P, dev, -f, ., f1.db | project | dichiarato | Makefile:39 | uv run textual run --dev -c harlequin -P dev -f . f1.db | Starts the Harlequin Terminal IDE in Textual dev mode against a local DuckDB database f1.db with profile dev. |  | `{"tools": [{"name": "uv", "at": "Makefile:39"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--group", "dev"], "declared_in": "Makefile:38"}]` | f1.db and profile dev are local developer fixtures not tracked in the repository; the TUI listens on no network port. |  |  |  |  | tui |  | yes |  |
| starts | harlequin | Terminal IDE | Makefile | . | uv, run, textual, run, --dev, -c, harlequin, -P, sqlite | project | dichiarato | Makefile:44 | uv run textual run --dev -c harlequin -P sqlite | Starts the Harlequin Terminal IDE in Textual dev mode with the sqlite profile. |  | `{"tools": [{"name": "uv", "at": "Makefile:44"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--group", "dev"], "declared_in": "Makefile:43"}]` | The TUI listens on no network port. |  |  |  |  | tui |  | yes |  |
| starts | harlequin | Keymap Editor | Makefile | . | uv, run, textual, run, --dev, -c, harlequin, --keys | project | dichiarato | Makefile:49 | uv run textual run --dev -c harlequin --keys | Starts the standalone Keymap Editor TUI in Textual dev mode. |  | `{"tools": [{"name": "uv", "at": "Makefile:49"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--group", "dev"], "declared_in": "Makefile:48"}]` | The TUI listens on no network port. |  |  |  |  | tui |  | yes |  |
| starts | harlequin | Terminal IDE |  | . | uv, run, harlequin | project | dichiarato | AGENTS.md:44 | uv run harlequin | Starts the Harlequin Terminal IDE from source against an in-memory DuckDB database with no external dependencies. |  |  | not measured |  | Default DuckDB adapter opens :memory: when no connection string is supplied; listens on no port. | yes |  |  |  | tui |  | yes |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | interactive | port | surface | before | rests_on | in_daodan | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Terminal IDE | . | uv, run, harlequin | proposal | proposto | Starts the complete Harlequin Terminal IDE locally against an in-memory DuckDB database. | Harlequin is a self-contained single-process TUI whose default DuckDB adapter connects to :memory: with zero external services; running uv run harlequin starts the full interactive application. | yes | yes |  | tui | `[{"root": ".", "argv": ["uv", "sync", "--locked", "--group", "test"], "declared_in": ".github/workflows/test.yml:58"}]` | pyproject.toml:135, src/harlequin/cli.py:508, src/harlequin_duckdb/adapter.py:44 | not measured |  |
| starts | harlequin | Config Wizard | . | uv, run, harlequin, --config | proposal | proposto | Starts the interactive configuration wizard in the terminal. | The --config flag launches the interactive Questionary configuration wizard and no Makefile target wraps it. |  | yes |  | tui |  | pyproject.toml:135, src/harlequin/core_options.py:980, src/harlequin/cli.py:258 | not measured |  |
| starts | harlequin | Warm Session Server | . | uv, run, hsql, --serve, dev | proposal | proposto | Starts a POSIX warm session server named dev listening on a user-private AF_UNIX socket. | hsql --serve NAME starts the long-lived Unix-socket warm session daemon holding a database connection open; no Makefile target starts one. |  |  |  |  |  | pyproject.toml:136, src/harlequin/hsql/client.py:116, src/harlequin/hsql/server.py:464 | not measured | POSIX only (AF_UNIX); listens on $XDG_RUNTIME_DIR/hsql/dev.sock or $TMPDIR/hsql-<uid>/dev.sock rather than a TCP port. |
| debug | harlequin | Terminal IDE | . | uv, run, textual, run, --dev, -c, harlequin | proposal | proposto | Starts the Harlequin Terminal IDE in Textual dev/debug mode with live devtools and full tracebacks. | textual-dev is in the dev dependency group and AppBase._handle_exception checks 'debug' in self.features to append full tracebacks under textual run --dev without needing the untracked f1.db file. |  | yes |  | tui | `[{"root": ".", "argv": ["uv", "sync", "--group", "dev"], "declared_in": "Makefile:38"}]` | Makefile:39, pyproject.toml:82, src/harlequin/app_base.py:158 | not measured |  |
| debug | harlequin | Terminal IDE | . | uv, run, python, -m, debugpy, --listen, 5678, -m, harlequin | proposal | proposto | Starts the Harlequin Terminal IDE under debugpy listening on port 5678. | debugpy is Python's standard remote debugger attachment convention and src/harlequin/__main__.py allows launching via python -m harlequin. |  | yes |  | tui |  | src/harlequin/__main__.py:1, pyproject.toml:135 | not measured | debugpy is not in pyproject.toml and must be installed into the environment. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HARLEQUIN_CONFIG_PATH | Supplies --config-path to both harlequin and hsql and is forwarded to warm sessions. | no | harlequin | starts, tests, debug | src/harlequin/core_options.py:525, src/harlequin/hsql/protocol.py:66 | no | explicit path to a TOML configuration file |  |  |
| HSQL_SESSION | Names the default warm session hsql connects to when --session is not explicitly passed. | no | harlequin | starts, tests | src/harlequin/hsql/session.py:24, src/harlequin/hsql/session.py:113 | no | ambient warm session routing for hsql |  |  |
| NO_COLOR | Disables ANSI color styling in the config wizard and hsql --color auto output; forwarded to warm sessions. | no | harlequin | starts, tests, debug | src/harlequin/colors.py:54, src/harlequin/hsql/cli.py:2625, src/harlequin/hsql/protocol.py:66 | no | disabling ANSI colors in Questionary prompts and hsql output |  |  |
| VISUAL | Preferred external editor command invoked when editing the current SQL buffer outside Harlequin. | no | harlequin | starts | src/harlequin/external.py:30, src/harlequin/external.py:69 | no | external SQL buffer editor |  |  |
| EDITOR | Fallback external editor command used when VISUAL is unset. | no | harlequin | starts | src/harlequin/external.py:30, src/harlequin/external.py:69 | no | external SQL buffer editor fallback |  |  |
| XDG_RUNTIME_DIR | Base runtime directory where hsql places POSIX warm-session sockets under hsql/<name>.sock. | no | harlequin | starts, tests | src/harlequin/hsql/session.py:174 | no | hsql warm session socket directory | src/harlequin/hsql/session.py:177 |  |
| TMPDIR | Fallback parent directory (defaulting to /tmp) for per-uid hsql-<uid> socket directories when XDG_RUNTIME_DIR is unset. | no | harlequin | starts, tests | src/harlequin/hsql/session.py:177 | no | fallback directory for hsql warm session sockets | src/harlequin/hsql/session.py:177 |  |
| motherduck_token | MotherDuck service token read by DuckDB when connecting to md: URIs without --md-token. | yes | harlequin | starts, tests | src/harlequin_duckdb/cli_options.py:61, tests/adapter_tests/test_duckdb.py:65 | no | MotherDuck cloud DuckDB authentication and online MotherDuck tests |  | `[{"where": "ci", "at": ".github/workflows/test.yml:23", "how": "secret"}]` |
| TERM | Terminal type recorded in runtime environment reports. | no | harlequin | starts, debug | src/harlequin/environment.py:61 | no | terminal diagnostics in Debug Information and crash reports |  |  |
| TERM_PROGRAM | Terminal emulator name recorded in runtime environment reports. | no | harlequin | starts, debug | src/harlequin/environment.py:62 | no | terminal diagnostics in Debug Information and crash reports |  |  |
| TERM_PROGRAM_VERSION | Terminal emulator version recorded in runtime environment reports. | no | harlequin | starts, debug | src/harlequin/environment.py:63 | no | terminal diagnostics in Debug Information and crash reports |  |  |
| COLORTERM | Color capability hint recorded in runtime environment reports. | no | harlequin | starts, debug | src/harlequin/environment.py:64 | no | terminal diagnostics in Debug Information and crash reports |  |  |
| SHELL | POSIX login shell path recorded in runtime environment reports. | no | harlequin | starts, debug | src/harlequin/environment.py:65 | no | shell diagnostics in Debug Information and crash reports |  |  |
| COMSPEC | Windows shell path fallback recorded when SHELL is unset. | no | harlequin | starts, debug | src/harlequin/environment.py:65 | no | Windows shell diagnostics in Debug Information and crash reports |  |  |
| WSL_DISTRO_NAME | Windows Subsystem for Linux distribution name recorded in runtime environment reports. | no | harlequin | starts, debug | src/harlequin/environment.py:66 | no | WSL diagnostics in Debug Information and crash reports |  |  |
| SSH_CONNECTION | Checked only for presence (boolean) to note whether Harlequin runs inside an SSH session. | no | harlequin | starts, debug | src/harlequin/environment.py:67 | no | remote SSH session flag in diagnostics |  |  |
| SSH_TTY | Checked only for presence (boolean) to note whether Harlequin runs inside an SSH session. | no | harlequin | starts, debug | src/harlequin/environment.py:67 | no | remote SSH session flag in diagnostics |  |  |
| PATH | Searched directly (ignoring cwd) to locate the system ssh binary for SSH tunneling. | no | harlequin | starts, tests | src/harlequin/ssh.py:970 | no | locating the ssh client executable | src/harlequin/ssh.py:970 |  |
| PATHEXT | Windows executable suffix list used when resolving the ssh client binary. | no | harlequin | starts, tests | src/harlequin/ssh.py:966 | no | locating ssh.exe on Windows | src/harlequin/ssh.py:966 |  |
| CLAUDE_CONFIG_DIR | Passed to the claude CLI subprocess in test_plugin.py so validation uses a temporary config directory. | no | harlequin | tests | tests/unit_tests/test_plugin.py:168 | no | isolating claude plugin validate in tests |  | `[{"where": "script", "at": "tests/unit_tests/test_plugin.py:168", "how": "reference"}]` |
| SITE_TOKEN | Fine-grained GitHub PAT scoped to tconbeer/harlequin-web for pushing the vendored artifacts branch and opening the PR. | yes |  | release | .github/workflows/publish-artifacts.yml:40, .github/workflows/publish-artifacts.yml:95 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish-artifacts.yml:40", "how": "secret"}]` |
| GH_TOKEN | Token passed to gh pr list (sourced from SITE_TOKEN) to check for an existing artifact PR on harlequin-web. | yes |  | release | .github/workflows/publish-artifacts.yml:125 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish-artifacts.yml:125", "how": "reference"}]` |
| HARLEQUIN_RELEASE_TOKEN | GitHub Actions secret token passed to action-gh-release when creating tagged GitHub Releases. | yes |  | release | .github/workflows/publish.yml:67 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish.yml:67", "how": "secret"}]` |
| GITHUB_TOKEN | GitHub Actions token used to create release PRs and site artifact PRs. | yes |  | release | .github/workflows/release.yml:72, .github/workflows/publish-artifacts.yml:134 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:72", "how": "secret"}, {"where": "ci", "at": ".github/workflows/publish-artifacts.yml:134", "how": "reference"}]` |
| SITE_REPO | Target site repository (tconbeer/harlequin-web) receiving vendored artifacts. | no |  | release | .github/workflows/publish-artifacts.yml:41 | no |  | .github/workflows/publish-artifacts.yml:41 | `[{"where": "ci", "at": ".github/workflows/publish-artifacts.yml:41", "how": "literal"}]` |
| SITE_ARTIFACTS_DIR | Destination directory inside harlequin-web (static/artifacts) where artifacts are vendored. | no |  | release | .github/workflows/publish-artifacts.yml:42 | no |  | .github/workflows/publish-artifacts.yml:42 | `[{"where": "ci", "at": ".github/workflows/publish-artifacts.yml:42", "how": "literal"}]` |
| STAGED_DIR | Staging directory path passed to scripts/publish_artifacts.py --output in CI. | no |  | builds, release | .github/workflows/publish-artifacts.yml:43, .github/workflows/publish-artifacts.yml:89 | no |  | .github/workflows/publish-artifacts.yml:43 | `[{"where": "ci", "at": ".github/workflows/publish-artifacts.yml:43", "how": "reference"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/ folder (cli-options.md, docs/plans/*.md, docs/generated/hsql-reference.md) | documentation and generated CLI reference markdown, not runtime code |
| static/themes/*.svg and harlequin.svg | generated Rich terminal screenshots (README hero and theme previews), not runtime code |
| stubs/ folder (pyarrow and pyperclip .pyi files) | development-time mypy type stubs (mypy_path = 'stubs,src'), not shipped in the runtime wheel |
| .claude/rules/changelog.md, AGENTS.md, CLAUDE.md, CONTRIBUTING.md, CHANGELOG.md, README.md | repository contributor guidelines and documentation |
| Harlequin Help and Debug Information modal screens have no dedicated flows | both are read-only in-app modals reading local bindings/config/environment without cross-boundary side effects; their components and proofs are modeled as nodes under Terminal IDE |
| Out-of-tree adapter plugins (postgres, mysql, bigquery, trino, databricks, odbc, adbc, cassandra, nebulagraph, chdb) | live in separate repositories and are optional extras discovered dynamically at runtime via harlequin.adapter entry points |

### Of the graph

| what | class |
| --- | --- |
| Harlequin is a terminal TUI and CLI with no HTTP server or web routes (`routes` is empty); interactive flows enter via CLI commands, Textual actions/messages, and the hsql AF_UNIX IPC protocol | no_http_routes |
| Adapter and keymap plugins (`harlequin.adapter`, `harlequin.keymap`) are discovered dynamically via `importlib.metadata.entry_points`, including optional third-party packages outside this repository | dynamic_dispatch |
| Both `harlequin` and `hsql` assemble their Click commands dynamically in two phases (`harlequin.first_pass` + `attach_core_options` + `attach_adapter_options`), attaching adapter-specific flags only after resolving `-a` or `-P` | dynamic_cli_construction |
| Core modules rely heavily on deferred function-scope imports and PEP 562 `__getattr__` in `src/harlequin/__init__.py` to keep `hsql` and warm-session startup free of Textual, Click, and questionary | deferred_imports |
| Textual UI interactions decouple background `@work(thread=True)` methods from `@on(...)` state handlers through an asynchronous message bus (`QuerySubmitted -> _execute_query -> QueriesExecuted -> _fetch_data -> ResultsFetched`) | framework_callback |
| User TOML profiles support arbitrary `${VAR}` / `${VAR:-default}` environment variable interpolation at `src/harlequin/config.py:920`, so credential variable names are user-defined at runtime | dynamic_env_lookup |
| `HARLEQUIN_ACTIONS` (`src/harlequin/actions.py:33`) holds dozens of widget-level editor/navigation/catalog actions bound dynamically via keymap plugins; only major workflow-triggering actions are enumerated under `entry_points.action` | not_fully_enumerated |
| `pyarrow` is imported directly in `src/harlequin/query.py`, `export.py`, and `windows_timezone.py` as a guaranteed transitive dependency of `textual-fastdatatable` rather than being listed in `pyproject.toml` | transitive_import |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| harlequin | Harlequin and hsql have no application login or user account system | Harlequin is a local terminal IDE and headless SQL CLI; database or cloud credentials belong to external target systems (MotherDuck, AWS S3, SSH, or third-party adapters) | no_login |
| harlequin | online MotherDuck tests (@pytest.mark.online) and live AWS S3/GCS catalog browsing | test_connect_motherduck requires a real MotherDuck token in motherduck_token, and live S3Tree browsing requires AWS/GCS credentials configured for boto3; both are deselected or mocked in offline runs | external_account_required |
| hsql | packaging/hsql has no test suite of its own | hsql is an empty metapackage; packaging consistency checks live in the root harlequin package at tests/unit_tests/test_packaging.py | no_tests |
| hsql | packaging/hsql is not started as a standalone service or app | it ships no Python modules (bypass-selection = true) and only pins harlequin==2.18.0 while exposing harlequin.hsql:main | not_started |
| hsql | packaging/hsql has no debug command | it is an empty metapackage with no code of its own | no_debug |
| harlequin | Config Wizard has no live interactive terminal UI tests | tests/unit_tests/test_config_wizard.py mocks Questionary prompts rather than driving a live PTY | no_ui_tests |
| harlequin | lint, format, type-check, import-linter, benchmark, profiling, screenshot, fixture, and release commands (ruff format/check, mypy, lint-imports, scripts/cold_start.py, scripts/catalog_lag.py, scripts/export_screenshots.py, scripts/profile_buffers.py, scripts/profile_fast_query.py, scripts/write_legacy_cache.py, scripts/bump_versions.py, release.yml, publish.yml, publish-artifacts.yml) | static verification, benchmarking, marketing asset generation, and release publishing are outside the five command kinds | other_kind |
| harlequin | harlequin.sh documentation site repository (tconbeer/harlequin-web) and out-of-tree database adapters | publish-artifacts.yml opens PRs against tconbeer/harlequin-web, and optional adapters (harlequin-postgres, harlequin-mysql, etc.) live in separate repositories | outside_repository |
| harlequin | arbitrary ${VAR} environment variables interpolated from user TOML profiles and the untracked local f1.db database | src/harlequin/config.py:920 resolves whatever ${VAR} names a user writes in their TOML config file at runtime, and Makefile:39 references a local f1.db file and dev profile that are not tracked in git | not_established |
