# CTk Theme Builder (`ctk-theme-builder`)

Written by `python tests/references/case_pages.py` from the references in `examples/ctk-theme-builder/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/avalon60/ctk_theme_builder |
| commit | c33cbaaf18b0d37b244c278d5f3583d79ad9cc5b |
| licence | MIT |
| why | Poetry-packaged CustomTkinter desktop theme editor whose control panel drives a separate preview process over a localhost TCP command channel, keeps preferences in SQLite and themes as JSON files under the user's home, and ships migration CLIs and shell release scripts; the case proves a multi-process desktop GUI with no CI and no HTTP routes. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 49 |
| flows | 26 |
| flow steps | 106 |
| modules | 1 |
| entry points | 70 |
| routes joined to callers | 22 |
| external calls | 10 |
| stores | 12 |
| declared commands | 26 |
| proposed commands | 3 |
| environment variables | 7 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CTk Theme Builder | altro |  |  |  | CustomTkinter theme editor: a desktop control panel with a live preview process, a QA sample app, an icon browser, migration and installer tools, and shell release scripts. | . | `[{"at": "pyproject.toml:2", "has": "name = \"ctk-theme-builder\""}, {"at": "pyproject.toml:4", "has": "A desktop theme editor"}]` |  |  |  |  |  |  |
| Desktop application | applicazione |  | CTk Theme Builder | Desktop computer | The ctk-theme-builder desktop program: control panel, preview and QA processes, dialogs, theme model, runtime initialisation and the bundled assets it reads. | ctk_tb/__init__.py, ctk_tb/__main__.py, ctk_tb/controller/__init__.py, ctk_tb/controller/ctk_theme_builder.py, ctk_tb/model, ctk_tb/view, ctk_tb/paths.py, ctk_tb/runtime_init.py, ctk_tb/utils/__init__.py, ctk_tb/utils/cbtk_kit.py, ctk_tb/utils/color_constants.py, ctk_tb/utils/loggerutl.py, ctk_tb/utils/theme_compat.py, ctk_tb/utils/tooltip_compat.py, ctk_tb/utils/update_check.py, ctk_tb/utils/launcher_generator.py, ctk_tb/utils/upgrade_script_generator.py, ctk_tb/utils/ctk_theme_builder_qa_app.py, ctk_tb/utils/ctk_theme_builder_qa_app.sh, ctk_tb/utils/ctk_theme_builder_qa_app.bat, assets, user_themes | `[{"at": "pyproject.toml:64", "has": "ctk-theme-builder = \"ctk_tb.controller.ctk_theme_builder:main\""}, {"at": "ctk_tb/controller/ctk_theme_builder.py:62", "has": "def main():"}]` |  |  |  |  |  |  |
| Command-line entry point | funzionalità |  | Desktop application |  | Parses -a/--set-appearance and -t/--set-theme, initialises the runtime, then opens the Control Panel or, with a theme file, the Preview Panel. | ctk_tb/controller/ctk_theme_builder.py, ctk_tb/__main__.py | `[{"at": "ctk_tb/controller/ctk_theme_builder.py:85", "has": "if theme_file is not None:"}, {"at": "ctk_tb/__main__.py:1", "has": "from ctk_tb.controller.ctk_theme_builder import main"}]` |  |  |  |  |  |  |
| Runtime initialisation | funzionalità |  | Desktop application |  | Creates ~/CTkThemeBuilder folders and the SQLite database, seeds bundled themes and palettes, and applies version-gated SQL updates from repo_updates.json. | ctk_tb/runtime_init.py, ctk_tb/paths.py, assets/config/repo_updates.json | `[{"at": "ctk_tb/runtime_init.py:307", "has": "def initialise_runtime_state()"}, {"at": "ctk_tb/runtime_init.py:185", "has": "repo_updates.json"}]` |  |  |  |  |  |  |
| Theme model and command stack | funzionalità |  | Desktop application |  | Theme constants, merge and patch helpers, undo/redo command stack and the client that sends JSON commands to the preview listener. | ctk_tb/model/ctk_theme_builder.py, ctk_tb/utils/theme_compat.py, ctk_tb/utils/cbtk_kit.py, ctk_tb/utils/color_constants.py | `[{"at": "ctk_tb/model/ctk_theme_builder.py:865", "has": "class CommandStack"}, {"at": "ctk_tb/model/ctk_theme_builder.py:676", "has": "def send_command_json("}]` |  |  |  |  |  |  |
| Update check | funzionalità |  | Desktop application |  | Best-effort lookup of the latest ctk-theme-builder version on PyPI with a 2.5 second timeout. | ctk_tb/utils/update_check.py | `[{"at": "ctk_tb/utils/update_check.py:23", "has": "def fetch_update_status("}]` |  |  |  |  |  |  |
| Launcher and upgrade script generators | funzionalità |  | Desktop application |  | Write platform launchers (Linux .desktop, macOS .app, Windows .bat and .lnk) and pip upgrade scripts tied to the current Python environment. | ctk_tb/utils/launcher_generator.py, ctk_tb/utils/upgrade_script_generator.py | `[{"at": "ctk_tb/utils/launcher_generator.py:434", "has": "def generate_platform_launcher("}, {"at": "ctk_tb/utils/upgrade_script_generator.py:151", "has": "def generate_upgrade_script("}]` |  |  |  |  |  |  |
| Control Panel | schermata |  | Desktop application | Desktop computer | Main window: theme menu, palette tiles, widget property colour tiles, File and Tools menus; it starts and commands the other processes. | ctk_tb/view/control_panel.py::ControlPanel, ctk_tb/view/colour_drag.py, ctk_tb/view/ctk_button_dnd.py, ctk_tb/view/view_utils.py, assets/views | `[{"at": "ctk_tb/view/control_panel.py:319", "has": "class ControlPanel(ctk.CTk)"}]` |  |  |  |  |  |  |
| Preview Panel | schermata |  | Desktop application | Desktop computer | Separate process that renders sample CustomTkinter widgets with the working theme and applies commands received from the Control Panel. | ctk_tb/view/ctk_theme_preview.py | `[{"at": "ctk_tb/view/ctk_theme_preview.py:75", "has": "class PreviewPanel"}]` |  |  |  |  |  |  |
| QA Application | schermata |  | Desktop application | Desktop computer | Separate sample CustomTkinter application started on the working theme to check it on a realistic layout. | ctk_tb/utils/ctk_theme_builder_qa_app.py, ctk_tb/utils/ctk_theme_builder_qa_app.sh, ctk_tb/utils/ctk_theme_builder_qa_app.bat | `[{"at": "ctk_tb/utils/ctk_theme_builder_qa_app.py:38", "has": "class App(customtkinter.CTk)"}]` |  |  |  |  |  |  |
| Icon Browser | schermata |  | Desktop application | Desktop computer | Separate process browsing Font Awesome icons through ctkfontawesome and copying names or code snippets to the clipboard. | ctk_tb/view/ctk_fa_browser.py | `[{"at": "ctk_tb/view/ctk_fa_browser.py:93", "has": "class IconBrowser(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Preferences | schermata |  | Desktop application | Desktop computer | Dialog editing author, theme folder, tooltips, scaling, listener port, logging and other preferences. | ctk_tb/view/preferences.py::PreferencesDialog | `[{"at": "ctk_tb/view/preferences.py:132", "has": "class PreferencesDialog(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Runtime Log Viewer | schermata |  | Desktop application | Desktop computer | Dialog showing and copying the runtime log. | ctk_tb/view/preferences.py::LogViewerDialog | `[{"at": "ctk_tb/view/preferences.py:37", "has": "class LogViewerDialog(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Colour Harmonics | schermata |  | Desktop application | Desktop computer | Dialog generating harmony colours from a keystone colour and copying them to the theme palette. | ctk_tb/view/harmonics_dialog.py | `[{"at": "ctk_tb/view/harmonics_dialog.py:32", "has": "class HarmonicsDialog(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Merge Themes | schermata |  | Desktop application | Desktop computer | Dialog merging the chosen appearance modes of two themes into a new theme. | ctk_tb/view/theme_merger.py | `[{"at": "ctk_tb/view/theme_merger.py:18", "has": "class ThemeMerger(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Widget Geometry | schermata |  | Desktop application | Desktop computer | Dialog editing geometry properties (corner radius, border width and others) of one widget type. | ctk_tb/view/geometry_dialog.py | `[{"at": "ctk_tb/view/geometry_dialog.py:19", "has": "class GeometryDialog(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Export and Import Theme | schermata |  | Desktop application | Desktop computer | Dialogs copying a theme file to a chosen folder or importing one into the theme folder. | ctk_tb/view/export_import.py | `[{"at": "ctk_tb/view/export_import.py:24", "has": "class Exporter(ctk.CTkToplevel)"}, {"at": "ctk_tb/view/export_import.py:162", "has": "class Importer(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Provenance | schermata |  | Desktop application | Desktop computer | Dialog showing the theme's provenance block (author, dates, harmony method, keystone colour). | ctk_tb/view/provenance_dialog.py | `[{"at": "ctk_tb/view/provenance_dialog.py:21", "has": "class ProvenanceDialog(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| About | schermata |  | Desktop application | Desktop computer | Dialog with version, licence and a background update check. | ctk_tb/view/about.py | `[{"at": "ctk_tb/view/about.py:22", "has": "class About(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Launcher and Upgrade Script dialogs | schermata |  | Desktop application | Desktop computer | Dialogs reporting a generated launcher or upgrade script and installing the launcher in the applications menu or on the desktop. | ctk_tb/view/control_panel.py::LauncherGeneratorDialog, ctk_tb/view/control_panel.py::UpgradeScriptDialog | `[{"at": "ctk_tb/view/control_panel.py:81", "has": "class LauncherGeneratorDialog(ctk.CTkToplevel)"}, {"at": "ctk_tb/view/control_panel.py:227", "has": "class UpgradeScriptDialog(ctk.CTkToplevel)"}]` |  |  |  |  |  |  |
| Preview command listener | servizio o API |  | Preview Panel |  | TCP server on 127.0.0.1 at the listener_port preference (5051 by default) taking length-prefixed JSON commands (program, colour, geometry) and handing them to the Tk loop. | ctk_tb/view/ctk_theme_preview.py::_method_listener, ctk_tb/view/ctk_theme_preview.py::_handle_client, ctk_tb/view/ctk_theme_preview.py::_exec_client_command | `[{"at": "ctk_tb/view/ctk_theme_preview.py:849", "has": "server.bind(METHOD_LISTENER_ADDRESS)"}, {"at": "ctk_tb/model/ctk_theme_builder.py:53", "has": "SERVER = '127.0.0.1'"}]` | RPC /quit, RPC /refresh, RPC /set_appearance_mode, RPC /set_widget_scaling, RPC /render_preview_disabled, RPC /render_preview_enabled, RPC /render_top_frame, RPC /render_base_frame, RPC /update_widget_colour, RPC /update_widget_geometry |  |  |  |  |  |
| Theme files | filesystem |  | Desktop application |  | Theme JSON files in ~/CTkThemeBuilder/themes (the theme_json_dir preference), seeded from user_themes/ and assets/themes/. | ctk_tb/paths.py::THEMES_DIR, user_themes, assets/themes | `[{"at": "ctk_tb/paths.py:23", "has": "THEMES_DIR = USER_DATA_HOME / \"themes\""}]` |  |  |  |  |  |  |
| Palette files | filesystem |  | Desktop application |  | Per-theme palette JSON files in ~/CTkThemeBuilder/palettes, seeded from assets/palettes/. | ctk_tb/paths.py::PALETTES_DIR, assets/palettes | `[{"at": "ctk_tb/paths.py:24", "has": "PALETTES_DIR = USER_DATA_HOME / \"palettes\""}]` |  |  |  |  |  |  |
| Work-in-progress files | filesystem |  | Desktop application |  | ~/CTkThemeBuilder/tmp: the working copy of the open theme and palette, and the QA app started and stop marker files. | ctk_tb/paths.py::TMP_DIR, ctk_tb/paths.py::QA_STOP_FILE, ctk_tb/paths.py::QA_STARTED_FILE | `[{"at": "ctk_tb/paths.py:26", "has": "TMP_DIR = USER_DATA_HOME / \"tmp\""}, {"at": "ctk_tb/paths.py:33", "has": "QA_STOP_FILE = TMP_DIR / \"qa_application.stop\""}]` |  |  |  |  |  |  |
| Runtime state markers | filesystem |  | Desktop application |  | ~/CTkThemeBuilder/state JSON markers: the runtime layout version and the seeded themes the user deleted. | ctk_tb/paths.py::DELETED_SEED_THEMES_FILE, ctk_tb/runtime_init.py::RUNTIME_LAYOUT_MARKER | `[{"at": "ctk_tb/paths.py:36", "has": "DELETED_SEED_THEMES_FILE = STATE_DIR / \"deleted_seed_themes.json\""}, {"at": "ctk_tb/runtime_init.py:19", "has": "runtime_layout_version.json"}]` |  |  |  |  |  |  |
| Runtime log | filesystem |  | Desktop application |  | Loguru log file runtime.log in ~/CTkThemeBuilder/logs. | ctk_tb/utils/loggerutl.py | `[{"at": "ctk_tb/utils/loggerutl.py:37", "has": "RUNTIME_LOG = \"runtime.log\""}, {"at": "ctk_tb/utils/loggerutl.py:98", "has": "logr.add(sink=Path(f\"{LOG_DIR}/{log_filename}\")"}]` |  |  |  |  |  |  |
| Generated launchers and upgrade scripts | filesystem |  | Desktop application |  | ~/CTkThemeBuilder/launchers and ~/CTkThemeBuilder/upgrades, written by the generators. | ctk_tb/paths.py::LAUNCHERS_DIR, ctk_tb/paths.py::UPGRADES_DIR | `[{"at": "ctk_tb/paths.py:29", "has": "LAUNCHERS_DIR = USER_DATA_HOME / \"launchers\""}, {"at": "ctk_tb/paths.py:30", "has": "UPGRADES_DIR = USER_DATA_HOME / \"upgrades\""}]` |  |  |  |  |  |  |
| Theme | entità |  | Theme files | Theme files | A CustomTkinter theme: per-widget colour pairs (light, dark), geometry and fonts, plus a provenance block. | assets/etc/default_theme.json, ctk_tb/utils/theme_compat.py::normalise_theme | `[{"at": "assets/etc/default_theme.json:1", "has": "{"}]` |  |  |  |  |  |  |
| Theme palette | entità |  | Palette files | Palette files | The colour tiles kept beside a theme, one JSON file per theme. | assets/etc/default_palette.json | `[{"at": "assets/etc/default_palette.json:1", "has": "{"}]` |  |  |  |  |  |  |
| Preferences database | database |  | CTk Theme Builder | SQLite | SQLite file ~/CTkThemeBuilder/state/ctk_theme_builder.db holding preferences, the recorded application version and palette metadata. | ctk_tb/runtime_init.py::create_database, ctk_tb/model/preferences.py, assets/config/repo_updates.json | `[{"at": "ctk_tb/paths.py:31", "has": "DB_FILE_PATH = STATE_DIR / \"ctk_theme_builder.db\""}, {"at": "ctk_tb/runtime_init.py:52", "has": "preferences ("}]` |  |  |  |  |  |  |
| Preference | entità |  | Preferences database | Preferences database | One (scope, preference_name) row: user preferences, window geometry, scaling, auto-save state, listener port, logger settings. | store:ctk_theme_builder.db/preferences, ctk_tb/model/preferences.py::upsert_preference | `[{"at": "ctk_tb/runtime_init.py:52", "has": "preferences ("}]` |  |  |  |  |  |  |
| Application version record | entità |  | Preferences database | Preferences database | The single application_control row with the current and previous application versions. | store:ctk_theme_builder.db/application_control, ctk_tb/runtime_init.py::update_app_version | `[{"at": "ctk_tb/runtime_init.py:66", "has": "application_control ("}]` |  |  |  |  |  |  |
| Palette tile | entità |  | Preferences database | Preferences database | One colour_palette_entries row: tile position and label. | store:ctk_theme_builder.db/colour_palette_entries, ctk_tb/model/ctk_theme_builder.py::colour_palette_entries | `[{"at": "ctk_tb/runtime_init.py:79", "has": "colour_palette_entries ("}]` |  |  |  |  |  |  |
| Colour cascade mapping | entità |  | Preferences database | Preferences database | One colour_cascade_properties row: which widget properties a palette tile cascades to. | store:ctk_theme_builder.db/colour_cascade_properties, ctk_tb/model/ctk_theme_builder.py::cascade_dict | `[{"at": "ctk_tb/runtime_init.py:89", "has": "colour_cascade_properties ("}]` |  |  |  |  |  |  |
| Asset migration command | applicazione |  | CTk Theme Builder | Desktop computer | ctktb-migrate-assets: copies themes and matching palettes from a legacy install into the current user-data area. | ctk_tb/controller/migrate_assets.py | `[{"at": "pyproject.toml:65", "has": "ctktb-migrate-assets"}, {"at": "ctk_tb/controller/migrate_assets.py:88", "has": "def migrate_assets("}]` |  |  |  |  |  |  |
| V4 to V5 theme migrator | applicazione |  | CTk Theme Builder | Desktop computer | Legacy script converting a CustomTkinter v4 theme JSON to the v5 format from a skeleton file. | ctk_tb/utils/ctk_theme_migrate.py, ctk_tb/utils/ctk_theme_migrate.bat, assets/etc/theme_skeleton.json | `[{"at": "ctk_tb/utils/ctk_theme_migrate.py:1", "has": "V4 -> V5 Theme Migrator"}]` |  |  |  |  |  |  |
| Legacy ZIP installer | applicazione |  | CTk Theme Builder | Desktop computer | theme_builder_setup.py: installs or upgrades a pre-wheel ZIP release, creates its database and runs build_app. | theme_builder_setup.py | `[{"at": "theme_builder_setup.py:452", "has": "def unpack_package("}, {"at": "theme_builder_setup.py:96", "has": "\"--package\""}]` |  |  |  |  |  |  |
| Source launch and build scripts | altro |  | CTk Theme Builder |  | Launchers and venv builders for a source checkout: ctk_theme_builder.sh/.bat, build_app.sh/.bat, the vendored get-pip.py and the exported requirements.txt. | ctk_theme_builder.sh, ctk_theme_builder.bat, build_app.sh, build_app.bat, get-pip.py, requirements.txt, poetry.toml | `[{"at": "ctk_theme_builder.sh:54", "has": "${PYTHON} ${THEME_BUILDER_PY} $*"}, {"at": "build_app.sh:79", "has": "pip install -r requirements.txt"}]` |  |  |  |  |  |  |
| Release scripts | altro |  | CTk Theme Builder |  | Version bumping (bump2version), wheel and release-ZIP packaging with Poetry, Twine publishing, wheel install checks, and the legacy ZIP packager. | utils, .bumpversion.cfg, ctk_tb/utils/package.sh, ctk_tb/utils/tb-package.sh, ctk_tb/utils/bom.lst, poetry.lock | `[{"at": "utils/package.sh:131", "has": "eval \"${POETRY}\" build"}, {"at": "utils/publish.sh:233", "has": "eval \"${TWINE}\" upload"}]` |  |  |  |  |  |  |
| Test suite | altro |  | CTk Theme Builder |  | pytest unit tests of helpers, preferences, launchers, theme normalisation and preview commands, with an isolated HOME. | tests | `[{"at": "tests/conftest.py:8", "has": "os.environ[\"HOME\"] = _TEST_HOME"}, {"at": "pyproject.toml:82", "has": "testpaths = [\"tests\"]"}]` |  |  |  |  |  |  |
| Theme designer | attore | external |  |  | Person designing, previewing, saving, exporting and migrating CustomTkinter themes. |  | `[{"at": "ctk_tb/view/control_panel.py:902", "has": "label='Save'"}]` |  | ctk_tb/view/control_panel.py:902, README.md:68 |  |  |  |  |
| Maintainer | attore | external |  |  | Developer bumping versions, packaging and publishing releases and setting up a source checkout. |  | `[{"at": "utils/package.sh:39", "has": "./utils/package.sh -v 3.2.0"}]` |  | utils/package.sh:39, docs/release-artefact-guide.md:60 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | Linux (X11), macOS or Windows desktop with Tk, a clipboard, an applications menu and a desktop folder. |  | `[{"at": "pyproject.toml:14", "has": "Environment :: X11 Applications"}]` |  | pyproject.toml:14, pyproject.toml:15, pyproject.toml:16 |  |  |  |  |
| SQLite | database | external |  |  | Embedded SQLite engine reached through Python's sqlite3 module. |  | `[{"at": "ctk_tb/runtime_init.py:47", "has": "sqlite3.connect(db_file_path)"}]` |  | ctk_tb/runtime_init.py:47, ctk_tb/model/preferences.py:7 | sqlite | provider | embedded engine of the preferences database | in-process sqlite3 calls on a local file |
| PyPI | servizio o API | external |  |  | Python Package Index: source of the latest-version JSON, target of Twine uploads (PyPI or TestPyPI) and source of pip installs and upgrades. |  | `[{"at": "ctk_tb/utils/update_check.py:18", "has": "https://pypi.org/pypi/ctk-theme-builder/json"}]` |  | ctk_tb/utils/update_check.py:18, utils/publish.sh:233, build_app.sh:79 |  | provider | package registry and source of the latest released version | HTTPS JSON API, Twine upload and pip install |
| User-chosen folders | filesystem | external |  |  | Folders the user picks outside the data home: export targets, import sources, and the input and output of the V4 to V5 migrator. |  | `[{"at": "ctk_tb/view/export_import.py:117", "has": "export_theme_path"}]` |  | ctk_tb/view/export_import.py:117, ctk_tb/utils/ctk_theme_migrate.py:70 |  |  |  |  |
| Applications menu and desktop folders | filesystem | external |  |  | ~/.local/share/applications, ~/Applications or the Start Menu, and the user's Desktop, where launchers are installed. |  | `[{"at": "ctk_tb/utils/launcher_generator.py:88", "has": "\".local\" / \"share\" / \"applications\""}]` |  | ctk_tb/utils/launcher_generator.py:88, ctk_tb/utils/launcher_generator.py:105 |  |  |  |  |
| Legacy install folder | filesystem | external |  |  | A pre-wheel installation tree (assets/data/ctk_theme_builder.db, theme and palette folders) read by the migration command and written by the ZIP installer. |  | `[{"at": "ctk_tb/controller/migrate_assets.py:43", "has": "\"assets\" / \"data\" / \"ctk_theme_builder.db\""}]` |  | ctk_tb/controller/migrate_assets.py:43, theme_builder_setup.py:464 |  |  |  |  |
| Release artefacts folder | filesystem | external |  |  | dist/ and dist/release/ (not tracked): wheel, sdist, exported requirements, SHA256SUMS and the release ZIP. |  | `[{"at": "utils/package.sh:50", "has": "DIST_DIR=\"${APP_HOME}/dist\""}]` |  | utils/package.sh:50, utils/package.sh:154 |  |  |  |  |

## 4. Flows

### Startup initialisation

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Theme designer, Command-line entry point, Runtime initialisation, Preferences database, Runtime state markers, Theme files, Palette files, Preference, Application version record, Control Panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command-line entry point | ctk-theme-builder or python -m ctk_tb |

**Effects**

| node | what |
| --- | --- |
| Preferences database | database ready |
| Theme files | seed themes in place |
| Application version record | version recorded |
| Control Panel | control panel shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Command-line entry point | ctk-theme-builder command with optional appearance and theme options | attiva | ctk_tb/controller/ctk_theme_builder.py:80 | args_list = vars(ap.parse_args()) |
| 2 | Command-line entry point | Runtime initialisation | startup call | chiama | ctk_tb/controller/ctk_theme_builder.py:66 | initialise_runtime_state() |
| 3 | Runtime initialisation | Preferences database | tables created when the database is missing | scrive | ctk_tb/runtime_init.py:170 | create_database(app_paths.DB_FILE_PATH) |
| 4 | Runtime state markers | Runtime initialisation | layout version and deleted seed theme names | legge | ctk_tb/runtime_init.py:175 | deleted_names = app_paths.deleted_seed_themes() |
| 5 | Runtime initialisation | Theme files | bundled seed themes not yet present | scrive | ctk_tb/runtime_init.py:176 | copy_missing_files(app_paths.INSTALL_ROOT / "user_themes" |
| 6 | Runtime initialisation | Palette files | bundled seed palettes not yet present | scrive | ctk_tb/runtime_init.py:177 | copy_missing_files(app_paths.ASSETS_DIR / "palettes" |
| 7 | Runtime initialisation | Preference | version-gated preference rows from repo_updates.json | scrive | ctk_tb/runtime_init.py:212 | cur.execute(sql_statement) |
| 8 | Runtime initialisation | Application version record | current application version | scrive | ctk_tb/runtime_init.py:221 | update_app_version(db_file_path, target_app_version) |
| 9 | Command-line entry point | Control Panel | control panel window opened when no theme option is given | chiama | ctk_tb/controller/ctk_theme_builder.py:90 | controller = ControlPanel() |

### Theme opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Theme files, Work-in-progress files, Palette files, Command-line entry point, Preview Panel, Preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | theme menu selection |

**Effects**

| node | what |
| --- | --- |
| Preview Panel | theme rendered on sample widgets |
| Preference | last theme remembered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | theme chosen in the theme menu | attiva | ctk_tb/view/control_panel.py:2016 | selected_theme = self.opm_theme.get() |
| 2 | Theme files | Control Panel | selected theme JSON | legge | ctk_tb/view/control_panel.py:2038 | shutil.copyfile(self.source_json_file, self.wip_json) |
| 3 | Control Panel | Work-in-progress files | normalised working copy of the theme | scrive | ctk_tb/view/control_panel.py:2046 | json.dump(self.theme_json_data, f, indent=2) |
| 4 | Palette files | Control Panel | theme palette | legge | ctk_tb/view/control_panel.py:2085 | shutil.copyfile(self.source_palette_file, self.wip_palette_file) |
| 5 | Control Panel | Command-line entry point | new process python -m ctk_tb -a MODE -t WORKING_THEME | attiva | ctk_tb/view/control_panel.py:3043 | self.process = sp.Popen(program) |
| 6 | Command-line entry point | Preview Panel | preview panel for the theme file | chiama | ctk_tb/controller/ctk_theme_builder.py:53 | PreviewPanel(appearance_mode=appearance_mode, theme_file=theme_file) |
| 7 | Work-in-progress files | Preview Panel | working theme JSON | legge | ctk_tb/view/ctk_theme_preview.py:85 | ctk.set_default_color_theme(self._theme_file) |
| 8 | Control Panel | Preference | last opened theme (auto_save/selected_theme) | scrive | ctk_tb/view/control_panel.py:2096 | preference_name='selected_theme' |

### Widget colour change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Theme model and command stack, Preview command listener, Preview Panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | colour picker, paste or drag on a property tile |

**Effects**

| node | what |
| --- | --- |
| Preview Panel | widget recoloured live |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | colour picked, pasted or dropped on a widget property tile | attiva | ctk_tb/view/control_panel.py:2567 | new_colour = askcolor( |
| 2 | Control Panel | Theme model and command stack | change vector for update_widget_colour | chiama | ctk_tb/view/control_panel.py:868 | self.command_stack.exec_command(property_vector=change_vector) |
| 3 | Theme model and command stack | Preview command listener | length-prefixed JSON command over TCP to 127.0.0.1 | chiama | ctk_tb/model/ctk_theme_builder.py:787 | client.connect(address) |
| 4 | Preview command listener | Preview Panel | <<exec_widget_command>> event carrying the command | attiva | ctk_tb/view/ctk_theme_preview.py:830 | self.preview.event_generate('<<exec_widget_command>>' |

### Widget geometry change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Widget Geometry, Theme model and command stack, Work-in-progress files, Preview command listener, Preview Panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | geometry button |

**Effects**

| node | what |
| --- | --- |
| Preview Panel | widget geometry updated |
| Work-in-progress files | working theme updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | geometry button of a widget type | attiva | ctk_tb/view/control_panel.py:1376 | self.launch_widget_geometry('CTkButton') |
| 2 | Control Panel | Widget Geometry | widget type to edit | chiama | ctk_tb/view/control_panel.py:1562 | geometry_dialog = GeometryDialog( |
| 3 | Widget Geometry | Theme model and command stack | change vector for update_widget_geometry | chiama | ctk_tb/view/geometry_dialog.py:493 | self.command_stack.exec_command(property_vector=change_vector) |
| 4 | Widget Geometry | Work-in-progress files | theme with the new geometry | scrive | ctk_tb/view/geometry_dialog.py:502 | json.dump(self.theme_json_data, f, indent=2) |
| 5 | Theme model and command stack | Preview command listener | length-prefixed JSON command over TCP to 127.0.0.1 | chiama | ctk_tb/model/ctk_theme_builder.py:787 | client.connect(address) |
| 6 | Preview command listener | Preview Panel | <<exec_widget_command>> event carrying the command | attiva | ctk_tb/view/ctk_theme_preview.py:830 | self.preview.event_generate('<<exec_widget_command>>' |

### Theme saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Work-in-progress files, Theme files, Palette files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | File > Save |

**Effects**

| node | what |
| --- | --- |
| Theme files | theme saved |
| Palette files | palette saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | File > Save | attiva | ctk_tb/view/control_panel.py:902 | label='Save', command=self.save_theme |
| 2 | Control Panel | Work-in-progress files | working theme with updated provenance | scrive | ctk_tb/view/control_panel.py:3136 | self.update_wip_file() |
| 3 | Control Panel | Theme files | working theme copied over the theme file | scrive | ctk_tb/view/control_panel.py:3137 | shutil.copyfile(self.wip_json, self.source_json_file) |
| 4 | Control Panel | Palette files | working palette copied over the palette file | scrive | ctk_tb/view/control_panel.py:1339 | shutil.copyfile(self.wip_palette_file, self.source_palette_file) |

### New theme creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Theme files, Palette files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | File > New Theme |

**Effects**

| node | what |
| --- | --- |
| Theme files | new theme file |
| Palette files | new palette file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | File > New Theme and a theme name | attiva | ctk_tb/view/control_panel.py:897 | label='New Theme' |
| 2 | Control Panel | Theme files | copy of assets/etc/default_theme.json under the new name | scrive | ctk_tb/view/control_panel.py:2292 | shutil.copyfile(source_file, new_theme_path) |
| 3 | Control Panel | Palette files | default palette for the new theme | scrive | ctk_tb/view/control_panel.py:878 | json.dump(self.theme_palette, f, indent=2) |

### Theme deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Theme files, Palette files, Runtime state markers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | File > Delete |

**Effects**

| node | what |
| --- | --- |
| Theme files | theme gone |
| Runtime state markers | seed suppressed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | File > Delete and confirmation | attiva | ctk_tb/view/control_panel.py:906 | label='Delete' |
| 2 | Control Panel | Theme files | theme file removed | scrive | ctk_tb/view/control_panel.py:2337 | theme_path.unlink() |
| 3 | Control Panel | Palette files | palette file removed | scrive | ctk_tb/view/control_panel.py:2339 | palette_path.unlink() |
| 4 | Control Panel | Runtime state markers | name of a deleted seeded theme, so it is not reseeded | scrive | ctk_tb/view/control_panel.py:2344 | mark_seed_theme_deleted |

### Theme merging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Merge Themes, Theme model and command stack, Theme files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | Tools > Merge Themes |

**Effects**

| node | what |
| --- | --- |
| Theme files | merged theme file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | Tools > Merge Themes | attiva | ctk_tb/view/control_panel.py:922 | label='Merge Themes' |
| 2 | Control Panel | Merge Themes | merge dialog | chiama | ctk_tb/view/control_panel.py:935 | ThemeMerger(master=self) |
| 3 | Merge Themes | Theme model and command stack | primary and secondary theme, their modes and the new name | chiama | ctk_tb/view/theme_merger.py:298 | mod.merge_themes( |
| 4 | Theme files | Theme model and command stack | the two source themes | legge | ctk_tb/model/ctk_theme_builder.py:560 | primary_theme_dict = json_dict(primary_file) |
| 5 | Theme model and command stack | Theme files | merged theme | scrive | ctk_tb/model/ctk_theme_builder.py:578 | json.dump(new_theme_dict, f, indent=2) |

### Theme export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Theme designer, Control Panel, Export and Import Theme, Theme files, User-chosen folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | File > Export Theme |

**Effects**

| node | what |
| --- | --- |
| User-chosen folders | theme exported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | File > Export Theme | attiva | ctk_tb/view/control_panel.py:912 | label='Export Theme' |
| 2 | Control Panel | Export and Import Theme | export dialog | chiama | ctk_tb/view/control_panel.py:1042 | Exporter(master=self) |
| 3 | Theme files | Export and Import Theme | theme file to export | legge | ctk_tb/view/export_import.py:117 | shutil.copyfile(self.theme_pathname / theme |
| 4 | Export and Import Theme | User-chosen folders | copy of the theme file | scrive | ctk_tb/view/export_import.py:117 | export_theme_path) |

### Theme import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Theme designer, Control Panel, Export and Import Theme, User-chosen folders, Theme files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | File > Import Theme |

**Effects**

| node | what |
| --- | --- |
| Theme files | theme imported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | File > Import Theme | attiva | ctk_tb/view/control_panel.py:913 | label='Import Theme' |
| 2 | Control Panel | Export and Import Theme | import dialog | chiama | ctk_tb/view/control_panel.py:1049 | Importer(master=self) |
| 3 | User-chosen folders | Export and Import Theme | theme file chosen for import | legge | ctk_tb/view/export_import.py:301 | shutil.copyfile(self.theme_import_path |
| 4 | Export and Import Theme | Theme files | imported theme | scrive | ctk_tb/view/export_import.py:301 | self.theme_json_dir / theme_json) |

### Colour harmony palette

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Colour Harmonics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Colour Harmonics | copy harmonics to palette |

**Effects**

| node | what |
| --- | --- |
| Control Panel | palette tiles set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | Tools > Colour Harmonics | attiva | ctk_tb/view/control_panel.py:921 | label='Colour Harmonics' |
| 2 | Control Panel | Colour Harmonics | theme name and theme data | chiama | ctk_tb/view/control_panel.py:2134 | HarmonicsDialog(theme_name=self.theme |
| 3 | Colour Harmonics | Control Panel | keystone and harmony colours for the palette tiles | chiama | ctk_tb/view/harmonics_dialog.py:727 | self.master.set_palette_colour(palette_button_id=idx, colour=colour) |

### QA application preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Work-in-progress files, QA Application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | File > Launch QA App |

**Effects**

| node | what |
| --- | --- |
| QA Application | sample app shown in the theme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | File > Launch QA App | attiva | ctk_tb/view/control_panel.py:910 | label='Launch QA App' |
| 2 | Control Panel | Work-in-progress files | current working theme | scrive | ctk_tb/view/control_panel.py:1122 | self.update_wip_file() |
| 3 | Control Panel | QA Application | new process python -m ctk_tb.utils.ctk_theme_builder_qa_app -a MODE -t WORKING_THEME | attiva | ctk_tb/view/control_panel.py:1132 | self.qa_process = sp.Popen(program) |
| 4 | Work-in-progress files | QA Application | working theme JSON | legge | ctk_tb/utils/ctk_theme_builder_qa_app.py:278 | customtkinter.set_default_color_theme(theme_json_file) |
| 5 | QA Application | Work-in-progress files | QA started marker | scrive | ctk_tb/utils/ctk_theme_builder_qa_app.py:207 | mod.qa_app_started() |

### QA application shutdown

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Control Panel, Work-in-progress files, QA Application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | Quit or reload while the QA app runs |

**Effects**

| node | what |
| --- | --- |
| QA Application | QA app closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Control Panel | Work-in-progress files | QA stop request file | scrive | ctk_tb/view/control_panel.py:1159 | mod.request_close_qa_app() |
| 2 | Work-in-progress files | QA Application | stop request seen by the polling thread | legge | ctk_tb/utils/ctk_theme_builder_qa_app.py:243 | mod.close_qa_app_requested() |

### Preferences update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Theme designer, Control Panel, Preferences, Preference, Preview command listener, Preview Panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | Tools > Preferences |

**Effects**

| node | what |
| --- | --- |
| Preference | preferences stored |
| Preview Panel | preview rescaled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | Tools > Preferences | attiva | ctk_tb/view/control_panel.py:920 | label='Preferences' |
| 2 | Control Panel | Preferences | preferences dialog | chiama | ctk_tb/view/control_panel.py:1059 | PreferencesDialog(master=self) |
| 3 | Preferences | Preference | changed preferences such as the listener port | scrive | ctk_tb/view/preferences.py:833 | mod.update_preference_value( |
| 4 | Preferences | Preview command listener | set_widget_scaling command | chiama | ctk_tb/view/preferences.py:811 | mod.send_command_json(command_type='program', |
| 5 | Preview command listener | Preview Panel | <<exec_widget_command>> event carrying the command | attiva | ctk_tb/view/ctk_theme_preview.py:830 | self.preview.event_generate('<<exec_widget_command>>' |

### Icon browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Theme designer, Control Panel, Icon Browser, Preference, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | Tools > Browse Icons |

**Effects**

| node | what |
| --- | --- |
| Desktop computer | snippet copied |
| Preference | geometry remembered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | Tools > Browse Icons | attiva | ctk_tb/view/control_panel.py:923 | label='Browse Icons' |
| 2 | Control Panel | Icon Browser | new process python -m ctk_tb.view.ctk_fa_browser | attiva | ctk_tb/view/control_panel.py:1008 | self.icon_browser_process = sp.Popen(program) |
| 3 | Preference | Icon Browser | control panel theme, mode and icon browser scaling | legge | ctk_tb/view/ctk_fa_browser.py:54 | control_panel_theme = pref.preference_setting( |
| 4 | Icon Browser | Desktop computer | icon name or code snippet on the clipboard | scrive | ctk_tb/view/ctk_fa_browser.py:670 | cbtk.clipboard_copy(code, self) |
| 5 | Icon Browser | Preference | icon browser window geometry | scrive | ctk_tb/view/ctk_fa_browser.py:325 | pref.upsert_preference( |

### Update availability check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Control Panel, Update check, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Control Panel | 1.5 seconds after the control panel opens (also when About opens) |

**Effects**

| node | what |
| --- | --- |
| Update check | update availability shown in the status bar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Control Panel | Update check | running application version | chiama | ctk_tb/view/control_panel.py:980 | fetch_update_status(mod.app_version()) |
| 2 | Update check | PyPI | GET https://pypi.org/pypi/ctk-theme-builder/json | chiama | ctk_tb/utils/update_check.py:40 | urllib.request.urlopen(PYPI_PROJECT_JSON_URL |
| 3 | PyPI | Update check | latest released version | legge | ctk_tb/utils/update_check.py:42 | payload['info']['version'] |

### Desktop launcher installation

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Theme designer, Control Panel, Launcher and upgrade script generators, Generated launchers and upgrade scripts, Launcher and Upgrade Script dialogs, Applications menu and desktop folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | Tools > Generate Launcher |

**Effects**

| node | what |
| --- | --- |
| Applications menu and desktop folders | launcher installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | Tools > Generate Launcher | attiva | ctk_tb/view/control_panel.py:924 | label='Generate Launcher' |
| 2 | Control Panel | Launcher and upgrade script generators | launcher request for the current platform | chiama | ctk_tb/view/control_panel.py:1015 | generate_platform_launcher() |
| 3 | Launcher and upgrade script generators | Generated launchers and upgrade scripts | launcher files for the platform | scrive | ctk_tb/utils/launcher_generator.py:453 | _write_text_file( |
| 4 | Control Panel | Launcher and Upgrade Script dialogs | generated launcher bundle | chiama | ctk_tb/view/control_panel.py:1021 | LauncherGeneratorDialog(master=self, launcher_bundle=launcher_bundle) |
| 5 | Launcher and Upgrade Script dialogs | Launcher and upgrade script generators | install to applications menu request | chiama | ctk_tb/view/control_panel.py:202 | install_to_applications_menu(self.launcher_bundle) |
| 6 | Launcher and upgrade script generators | Applications menu and desktop folders | launcher copy or Windows shortcut | scrive | ctk_tb/utils/launcher_generator.py:544 | _copy_launcher_artifact(launcher_bundle.launcher_path, target_path |

### Upgrade script generation

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Theme designer, Control Panel, Launcher and upgrade script generators, Generated launchers and upgrade scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Control Panel | Tools > Generate Upgrade Script |

**Effects**

| node | what |
| --- | --- |
| Generated launchers and upgrade scripts | upgrade script written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Control Panel | Tools > Generate Upgrade Script | attiva | ctk_tb/view/control_panel.py:925 | label='Generate Upgrade Script' |
| 2 | Control Panel | Launcher and upgrade script generators | upgrade script request | chiama | ctk_tb/view/control_panel.py:1029 | generate_upgrade_script() |
| 3 | Launcher and upgrade script generators | Generated launchers and upgrade scripts | script running pip install --upgrade ctk-theme-builder | scrive | ctk_tb/utils/upgrade_script_generator.py:173 | _write_text_file(script_path, _linux_upgrade_text |

### Legacy asset migration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Theme designer, Asset migration command, Legacy install folder, Preference, Theme files, Palette files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Asset migration command | ctktb-migrate-assets |

**Effects**

| node | what |
| --- | --- |
| Theme files | legacy themes copied |
| Palette files | legacy palettes copied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Asset migration command | ctktb-migrate-assets LEGACY_INSTALL_ROOT | attiva | ctk_tb/controller/migrate_assets.py:178 | args = build_parser().parse_args(argv) |
| 2 | Legacy install folder | Asset migration command | legacy theme_json_dir preference and theme files | legge | ctk_tb/controller/migrate_assets.py:128 | legacy_themes_dir.glob("*.json") |
| 3 | Preference | Asset migration command | current theme_json_dir preference | legge | ctk_tb/controller/migrate_assets.py:65 | current_theme_dir_pref = preference_value( |
| 4 | Asset migration command | Theme files | themes not yet present | scrive | ctk_tb/controller/migrate_assets.py:130 | theme_copied = copy_if_missing(source_theme, target_theme) |
| 5 | Asset migration command | Palette files | matching palettes | scrive | ctk_tb/controller/migrate_assets.py:142 | copy_with_overwrite(source_palette, target_palette) |

### V4 theme conversion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Theme designer, V4 to V5 theme migrator, User-chosen folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | V4 to V5 theme migrator | ctk_theme_migrate.py -i IN -o OUT |

**Effects**

| node | what |
| --- | --- |
| User-chosen folders | v5 theme written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | V4 to V5 theme migrator | -i input and -o output theme paths | attiva | ctk_tb/utils/ctk_theme_migrate.py:45 | args_list = vars(ap.parse_args()) |
| 2 | User-chosen folders | V4 to V5 theme migrator | CustomTkinter v4 theme JSON | legge | ctk_tb/utils/ctk_theme_migrate.py:70 | with open(self.theme_file_in) as json_file: |
| 3 | V4 to V5 theme migrator | User-chosen folders | converted v5 theme JSON | scrive | ctk_tb/utils/ctk_theme_migrate.py:201 | json.dump(self.json_theme_v5, f, indent=2) |

### Legacy ZIP installation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Theme designer, Legacy ZIP installer, Legacy install folder, Source launch and build scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Legacy ZIP installer | python theme_builder_setup.py -p PACKAGE.zip |

**Effects**

| node | what |
| --- | --- |
| Legacy install folder | application installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Theme designer | Legacy ZIP installer | -p package ZIP and optional -i install location | attiva | theme_builder_setup.py:103 | args_list = vars(ap.parse_args()) |
| 2 | Legacy ZIP installer | Legacy install folder | unpacked release and its database | scrive | theme_builder_setup.py:464 | archive.extractall(extract_location) |
| 3 | Legacy ZIP installer | Source launch and build scripts | build_app run that creates the venv | chiama | theme_builder_setup.py:640 | os.system('./build_app.sh > build_app.log 2>&1') |

### Source checkout setup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Source launch and build scripts, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Source launch and build scripts | ./build_app.sh |

**Effects**

| node | what |
| --- | --- |
| Source launch and build scripts | virtual environment ready |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Source launch and build scripts | build_app.sh run | attiva | build_app.sh:48 | echo "CTK Theme Builder build started..." |
| 2 | Source launch and build scripts | PyPI | pip install -r requirements.txt into .venv | usa | build_app.sh:79 | pip install -r requirements.txt |

### Release packaging

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release scripts, Source launch and build scripts, Release artefacts folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release scripts | ./utils/package.sh -v VERSION |

**Effects**

| node | what |
| --- | --- |
| Release artefacts folder | release artefacts built |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release scripts | ./utils/package.sh -v VERSION | attiva | utils/package.sh:57 | while getopts "v:V" options |
| 2 | Release scripts | Source launch and build scripts | requirements.txt exported from Poetry | scrive | utils/package.sh:128 | export --format requirements.txt --without-hashes --only main |
| 3 | Release scripts | Release artefacts folder | wheel, sdist, SHA256SUMS and release ZIP | scrive | utils/package.sh:131 | eval "${POETRY}" build |

### Release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release scripts, Release artefacts folder, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release scripts | ./utils/publish.sh -v VERSION |

**Effects**

| node | what |
| --- | --- |
| PyPI | release published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release scripts | ./utils/publish.sh -v VERSION [-r testpypi] | attiva | utils/publish.sh:152 | while getopts "v:r:V" options |
| 2 | Release artefacts folder | Release scripts | wheel and sdist of the version | legge | utils/publish.sh:215 | WHEEL_FILE=$(find "${DIST_DIR}" |
| 3 | Release scripts | PyPI | Twine upload of wheel and sdist | trasferisce | utils/publish.sh:233 | eval "${TWINE}" upload "${WHEEL_FILE}" "${SDIST_FILE}" |

### Version bump

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release scripts, Theme model and command stack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release scripts | ./utils/bump_patch.sh |

**Effects**

| node | what |
| --- | --- |
| Theme model and command stack | version bumped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release scripts | ./utils/bump_patch.sh (or minor, major) | attiva | utils/bump_patch.sh:28 | poetry run bump2version patch |
| 2 | Release scripts | Theme model and command stack | new __version__ in the model module | scrive | .bumpversion.cfg:12 | __version__ = "{current_version}" |

### Application version

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Release scripts, Theme model and command stack, Application version record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Release scripts | version bump |

**Effects**

| node | what |
| --- | --- |
| Application version record | recorded version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release scripts | Theme model and command stack | version 6.0.0 in .bumpversion.cfg and pyproject.toml, and __version__ in the model | stessa informazione | .bumpversion.cfg:2 | current_version = 6.0.0 |
| 2 | Theme model and command stack | Application version record | version read from the model and recorded in application_control | stessa informazione | ctk_tb/runtime_init.py:221 | update_app_version(db_file_path, target_app_version) |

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

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | note | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ctk-theme-builder | desktop | . | poetry | pyproject.toml | poetry.lock | python, shell, batchfile, json, toml, ini, markdown, html | `[{"tool": "python", "version": ">=3.10,<3.14", "declared_in": "pyproject.toml:6"}]` | python, tkinter, customtkinter, ctkmessagebox, ctktooltip, ctkfontawesome, colorharmonies, colour, matplotlib, pillow, pyperclip, loguru, packaging, sqlite, poetry, poetry-core, poetry-plugin-export, pytest, bump2version, twine, pip, pyenv, bash, batch | `{"command": "ctk-theme-builder", "declared_in": "pyproject.toml:64", "surface": "desktop"}` | `{"command": "poetry run pytest", "declared_in": "AGENT_CONTEXT.md:104"}` | One flat-layout Poetry project (package ctk_tb at the root) that runs as four desktop processes: Control Panel, Preview Panel, QA app and Icon Browser. | yes | CustomTkinter desktop editor of CustomTkinter themes: a control panel that drives a separate preview window, with a QA app, an icon browser and migration commands. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | ctk_tb/runtime_init.py:13, ctk_tb/model/preferences.py:7 | sqlite | ctk_tb/runtime_init.py::create_database, ctk_tb/runtime_init.py::apply_repo_updates, ctk_tb/model/preferences.py::upsert_preference, ctk_tb/model/preferences.py::preference_setting, ctk_tb/model/ctk_theme_builder.py::update_preference_value, ctk_tb/controller/migrate_assets.py::preference_value, theme_builder_setup.py::initialise_database |
| PyPI | servizio o API | ctk_tb/utils/update_check.py:18, utils/publish.sh:233 |  | ctk_tb/utils/update_check.py::fetch_update_status, utils/publish.sh, build_app.sh, ctk_tb/utils/upgrade_script_generator.py::_linux_upgrade_text |
| TestPyPI | servizio o API | utils/publish.sh:235 |  | utils/publish.sh |

## 9. Entry points

### main

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| ctk-theme-builder | console_script | ctk-theme-builder | pyproject.toml:64 | ctk_tb/controller/ctk_theme_builder.py::main |
| ctktb-migrate-assets | console_script | ctk-theme-builder | pyproject.toml:65 | ctk_tb/controller/migrate_assets.py::main |
| python -m ctk_tb | module_main | ctk-theme-builder | ctk_tb/__main__.py:4 | ctk_tb/controller/ctk_theme_builder.py::main |
| python -m ctk_tb.utils.ctk_theme_builder_qa_app | module_main | ctk-theme-builder | ctk_tb/utils/ctk_theme_builder_qa_app.py:281 | ctk_tb/utils/ctk_theme_builder_qa_app.py::App |
| python -m ctk_tb.view.ctk_fa_browser | module_main | ctk-theme-builder | ctk_tb/view/ctk_fa_browser.py:711 | ctk_tb/view/ctk_fa_browser.py::main |
| ctk_theme_migrate.py | script | ctk-theme-builder | ctk_tb/utils/ctk_theme_migrate.py:212 | ctk_tb/utils/ctk_theme_migrate.py::ThemeConverter |
| theme_builder_setup.py | script | ctk-theme-builder | theme_builder_setup.py:467 | theme_builder_setup.py::unpack_package |
| ctk_theme_builder.sh | shell_launcher | ctk-theme-builder | ctk_theme_builder.sh:54 | ctk_tb/controller/ctk_theme_builder.py::main |
| ctk_theme_builder.bat | shell_launcher | ctk-theme-builder | ctk_theme_builder.bat:17 | ctk_tb/controller/ctk_theme_builder.py::main |
| ctk_theme_builder_qa_app.sh | shell_launcher | ctk-theme-builder | ctk_tb/utils/ctk_theme_builder_qa_app.sh:48 | ctk_tb/utils/ctk_theme_builder_qa_app.py::App |

### screen

| name | module | at | symbol |
| --- | --- | --- | --- |
| Control Panel | ctk-theme-builder | ctk_tb/view/control_panel.py:319 | ctk_tb/view/control_panel.py::ControlPanel |
| Preview Panel | ctk-theme-builder | ctk_tb/view/ctk_theme_preview.py:75 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel |
| QA Application | ctk-theme-builder | ctk_tb/utils/ctk_theme_builder_qa_app.py:38 | ctk_tb/utils/ctk_theme_builder_qa_app.py::App |
| Icon Browser | ctk-theme-builder | ctk_tb/view/ctk_fa_browser.py:93 | ctk_tb/view/ctk_fa_browser.py::IconBrowser |
| Preferences | ctk-theme-builder | ctk_tb/view/preferences.py:132 | ctk_tb/view/preferences.py::PreferencesDialog |
| Runtime Log Viewer | ctk-theme-builder | ctk_tb/view/preferences.py:37 | ctk_tb/view/preferences.py::LogViewerDialog |
| Colour Harmonics | ctk-theme-builder | ctk_tb/view/harmonics_dialog.py:32 | ctk_tb/view/harmonics_dialog.py::HarmonicsDialog |
| Merge Themes | ctk-theme-builder | ctk_tb/view/theme_merger.py:18 | ctk_tb/view/theme_merger.py::ThemeMerger |
| Widget Geometry | ctk-theme-builder | ctk_tb/view/geometry_dialog.py:19 | ctk_tb/view/geometry_dialog.py::GeometryDialog |
| Export Theme | ctk-theme-builder | ctk_tb/view/export_import.py:24 | ctk_tb/view/export_import.py::Exporter |
| Import Theme | ctk-theme-builder | ctk_tb/view/export_import.py:162 | ctk_tb/view/export_import.py::Importer |
| Provenance | ctk-theme-builder | ctk_tb/view/provenance_dialog.py:21 | ctk_tb/view/provenance_dialog.py::ProvenanceDialog |
| About | ctk-theme-builder | ctk_tb/view/about.py:22 | ctk_tb/view/about.py::About |
| Launcher Generator | ctk-theme-builder | ctk_tb/view/control_panel.py:81 | ctk_tb/view/control_panel.py::LauncherGeneratorDialog |
| Upgrade Script | ctk-theme-builder | ctk_tb/view/control_panel.py:227 | ctk_tb/view/control_panel.py::UpgradeScriptDialog |

### action

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| Menu: Refresh Preview | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:891 | ctk_tb/view/control_panel.py::ControlPanel.reload_preview |
| Menu: Undo | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:893 | ctk_tb/view/control_panel.py::ControlPanel.undo_change |
| Menu: Redo | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:894 | ctk_tb/view/control_panel.py::ControlPanel.redo_change |
| Menu: Reset | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:895 | ctk_tb/view/control_panel.py::ControlPanel.reset_theme |
| Menu: New Theme | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:897 | ctk_tb/view/control_panel.py::ControlPanel.create_theme |
| Menu: Sync Modes | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:898 | ctk_tb/view/control_panel.py::ControlPanel.sync_appearance_mode |
| Menu: Flip Modes | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:899 | ctk_tb/view/control_panel.py::ControlPanel.flip_appearance_modes |
| Menu: Sync Palette | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:900 | ctk_tb/view/control_panel.py::ControlPanel.sync_theme_palette |
| Menu: Save | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:902 | ctk_tb/view/control_panel.py::ControlPanel.save_theme |
| Menu: Save As | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:903 | ctk_tb/view/control_panel.py::ControlPanel.save_theme_as |
| Menu: Delete | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:906 | ctk_tb/view/control_panel.py::ControlPanel.delete_theme |
| Menu: Provenance | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:908 | ctk_tb/view/control_panel.py::ControlPanel.launch_provenance_dialog |
| Menu: Launch QA App | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:910 | ctk_tb/view/control_panel.py::ControlPanel.launch_qa_app |
| Menu: Export Theme | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:912 | ctk_tb/view/control_panel.py::ControlPanel.launch_export_dialog |
| Menu: Import Theme | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:913 | ctk_tb/view/control_panel.py::ControlPanel.launch_import_dialog |
| Menu: Quit | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:915 | ctk_tb/view/control_panel.py::ControlPanel.close_panels |
| Menu: Preferences | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:920 | ctk_tb/view/control_panel.py::ControlPanel.launch_preferences_dialog |
| Menu: Colour Harmonics | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:921 | ctk_tb/view/control_panel.py::ControlPanel.launch_harmony_dialog |
| Menu: Merge Themes | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:922 | ctk_tb/view/control_panel.py::ControlPanel.launch_theme_merger |
| Menu: Browse Icons | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:923 | ctk_tb/view/control_panel.py::ControlPanel.launch_icon_browser |
| Menu: Generate Launcher | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:924 | ctk_tb/view/control_panel.py::ControlPanel.generate_launcher |
| Menu: Generate Upgrade Script | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:925 | ctk_tb/view/control_panel.py::ControlPanel.generate_upgrade_script |
| Menu: View Runtime Log | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:926 | ctk_tb/view/control_panel.py::ControlPanel.view_runtime_log |
| Menu: About | menu_command | ctk-theme-builder | ctk_tb/view/control_panel.py:927 | ctk_tb/view/control_panel.py::ControlPanel.about |

### route

| module | method | path | at | handler |
| --- | --- | --- | --- | --- |
| ctk-theme-builder | RPC | quit | ctk_tb/view/ctk_theme_preview.py:641 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | refresh | ctk_tb/view/ctk_theme_preview.py:647 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_appearance_mode | ctk_tb/view/ctk_theme_preview.py:660 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_widget_scaling | ctk_tb/view/ctk_theme_preview.py:666 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_preview_disabled | ctk_tb/view/ctk_theme_preview.py:680 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_preview_enabled | ctk_tb/view/ctk_theme_preview.py:684 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_top_frame | ctk_tb/view/ctk_theme_preview.py:688 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_base_frame | ctk_tb/view/ctk_theme_preview.py:692 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | update_widget_colour | ctk_tb/view/ctk_theme_preview.py:701 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_colour_command |
| ctk-theme-builder | RPC | update_widget_geometry | ctk_tb/view/ctk_theme_preview.py:718 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_geometry_command |

### ipc

| kind | module | protocol | at | handler | caller |
| --- | --- | --- | --- | --- | --- |
| tcp_socket | ctk-theme-builder | 64-byte ASCII length header, then JSON {command_type, command, parameters}; !DISCONNECT ends the session | ctk_tb/view/ctk_theme_preview.py:849 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._handle_client | ctk_tb/model/ctk_theme_builder.py::send_message |
| subprocess | ctk-theme-builder | Popen of python -m ctk_tb -a MODE -t WIP_THEME | ctk_tb/view/control_panel.py:3043 | ctk_tb/controller/ctk_theme_builder.py::run_preview_panel | ctk_tb/view/control_panel.py::ControlPanel.launch_preview |
| subprocess | ctk-theme-builder | Popen of python -m ctk_tb.utils.ctk_theme_builder_qa_app -a MODE -t WIP_THEME | ctk_tb/view/control_panel.py:1132 | ctk_tb/utils/ctk_theme_builder_qa_app.py::App | ctk_tb/view/control_panel.py::ControlPanel.launch_qa_app |
| subprocess | ctk-theme-builder | Popen of python -m ctk_tb.view.ctk_fa_browser | ctk_tb/view/control_panel.py:1008 | ctk_tb/view/ctk_fa_browser.py::main | ctk_tb/view/control_panel.py::ControlPanel.launch_icon_browser |
| marker_file | ctk-theme-builder | qa_application.stop file polled every 0.1 s | ctk_tb/model/ctk_theme_builder.py:335 | ctk_tb/utils/ctk_theme_builder_qa_app.py::App.listen_for_close | ctk_tb/model/ctk_theme_builder.py::request_close_qa_app |

### event

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| <<exec_widget_command>> | tk_virtual_event | ctk-theme-builder | ctk_tb/view/ctk_theme_preview.py:148 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_client_command |
| delayed update check | tk_after | ctk-theme-builder | ctk_tb/view/control_panel.py:559 | ctk_tb/view/control_panel.py::ControlPanel.start_update_check |
| About update check | dialog_open | ctk-theme-builder | ctk_tb/view/about.py:108 | ctk_tb/view/about.py::About._start_update_check |

### test

| name | module | runner | at |
| --- | --- | --- | --- |
| test_utilities | ctk-theme-builder | pytest | tests/test_utilities.py:14 |
| test_preferences | ctk-theme-builder | pytest | tests/test_preferences.py:28 |
| test_icon_browser | ctk-theme-builder | pytest | tests/test_icon_browser.py:10 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| ctk-theme-builder | RPC | quit | ctk_tb/view/control_panel.py:1140 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | refresh | ctk_tb/view/control_panel.py:2962 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_appearance_mode | ctk_tb/view/control_panel.py:1685 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_appearance_mode | ctk_tb/view/control_panel.py:1683 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_appearance_mode | ctk_tb/view/control_panel.py:1930 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_appearance_mode | ctk_tb/view/control_panel.py:1966 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_widget_scaling | ctk_tb/view/control_panel.py:2967 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_widget_scaling | ctk_tb/view/control_panel.py:3089 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | set_widget_scaling | ctk_tb/view/preferences.py:811 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_preview_disabled | ctk_tb/view/control_panel.py:1895 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_preview_disabled | ctk_tb/view/control_panel.py:2980 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_preview_enabled | ctk_tb/view/control_panel.py:1897 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_preview_enabled | ctk_tb/view/control_panel.py:2984 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_top_frame | ctk_tb/view/control_panel.py:1884 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_base_frame | ctk_tb/view/control_panel.py:1888 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | render_base_frame | ctk_tb/view/control_panel.py:2990 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel.exec_program_command |
| ctk-theme-builder | RPC | update_widget_colour | ctk_tb/view/control_panel.py:868 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_colour_command |
| ctk-theme-builder | RPC | update_widget_colour | ctk_tb/view/control_panel.py:1930 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_colour_command |
| ctk-theme-builder | RPC | update_widget_colour | ctk_tb/view/control_panel.py:1966 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_colour_command |
| ctk-theme-builder | RPC | update_widget_geometry | ctk_tb/view/geometry_dialog.py:493 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_geometry_command |
| ctk-theme-builder | RPC | update_widget_geometry | ctk_tb/view/control_panel.py:1930 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_geometry_command |
| ctk-theme-builder | RPC | update_widget_geometry | ctk_tb/view/control_panel.py:1966 | ctk_tb/view/ctk_theme_preview.py::PreviewPanel._exec_geometry_command |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| PyPI | GET the project JSON and read info.version, 2.5 s timeout | ctk_tb/utils/update_check.py:40 |
| PyPI | twine upload of wheel and sdist | utils/publish.sh:233 |
| TestPyPI | twine upload --repository testpypi | utils/publish.sh:235 |
| PyPI | pip install -r requirements.txt into .venv | build_app.sh:79 |
| PyPI | generated upgrade script runs pip install --upgrade ctk-theme-builder | ctk_tb/utils/upgrade_script_generator.py:132 |
| sqlite | create the preferences database tables | ctk_tb/runtime_init.py:47 |
| sqlite | read one preference | ctk_tb/model/preferences.py:143 |
| sqlite | insert or update one preference | ctk_tb/model/preferences.py:269 |
| sqlite | update one preference value | ctk_tb/model/ctk_theme_builder.py:737 |
| sqlite | read palette tile entries | ctk_tb/model/ctk_theme_builder.py:757 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| ctk_theme_builder.db/preferences | SQLite table in ~/CTkThemeBuilder/state/ctk_theme_builder.db | ctk_tb/runtime_init.py:51 | entità | ctk_tb/model/preferences.py::upsert_preference, ctk_tb/model/preferences.py::update_preference_value, ctk_tb/model/ctk_theme_builder.py::update_preference_value, ctk_tb/runtime_init.py::apply_repo_updates, ctk_tb/runtime_init.py::ensure_theme_dir_preference | ctk_tb/model/preferences.py::preference_setting, ctk_tb/model/preferences.py::preference_row, ctk_tb/model/preferences.py::preferences_dict_list, ctk_tb/controller/migrate_assets.py::preference_value, ctk_tb/utils/loggerutl.py::_safe_preference_setting |
| ctk_theme_builder.db/application_control | SQLite table with one row of current and previous app versions | ctk_tb/runtime_init.py:65 | entità | ctk_tb/runtime_init.py::create_database, ctk_tb/runtime_init.py::update_app_version | ctk_tb/runtime_init.py::app_versions |
| ctk_theme_builder.db/colour_palette_entries | SQLite table of palette tile positions and labels | ctk_tb/runtime_init.py:78 | entità | ctk_tb/runtime_init.py::apply_repo_updates | ctk_tb/model/ctk_theme_builder.py::colour_palette_entries |
| ctk_theme_builder.db/colour_cascade_properties | SQLite table mapping palette tiles to widget properties | ctk_tb/runtime_init.py:88 | entità | ctk_tb/runtime_init.py::apply_repo_updates, ctk_tb/runtime_init.py::ensure_text_disabled_cascade_metadata | ctk_tb/model/ctk_theme_builder.py::cascade_dict, ctk_tb/model/ctk_theme_builder.py::cascade_enabled |
| files/themes | theme JSON files in ~/CTkThemeBuilder/themes | ctk_tb/paths.py:23 | filesystem | ctk_tb/view/control_panel.py::ControlPanel.save_theme, ctk_tb/view/control_panel.py::ControlPanel.create_theme, ctk_tb/view/control_panel.py::ControlPanel.save_theme_as, ctk_tb/view/control_panel.py::ControlPanel.delete_theme, ctk_tb/model/ctk_theme_builder.py::merge_themes, ctk_tb/view/export_import.py::Importer.import_theme, ctk_tb/runtime_init.py::migrate_legacy_user_files, ctk_tb/controller/migrate_assets.py::migrate_assets | ctk_tb/view/control_panel.py::ControlPanel.load_theme, ctk_tb/model/ctk_theme_builder.py::user_themes_list, ctk_tb/model/ctk_theme_builder.py::merge_themes, ctk_tb/view/export_import.py::Exporter.export_theme |
| files/palettes | palette JSON files in ~/CTkThemeBuilder/palettes | ctk_tb/paths.py:24 | filesystem | ctk_tb/view/control_panel.py::ControlPanel.create_theme_palette, ctk_tb/view/control_panel.py::ControlPanel.save_theme_palette, ctk_tb/view/control_panel.py::ControlPanel.delete_theme, ctk_tb/runtime_init.py::migrate_legacy_user_files, ctk_tb/controller/migrate_assets.py::migrate_assets | ctk_tb/view/control_panel.py::ControlPanel.load_theme, ctk_tb/view/control_panel.py::ControlPanel.load_theme_palette |
| files/work_in_progress | working theme JSON and palette .tmpl in ~/CTkThemeBuilder/tmp | ctk_tb/paths.py:26, ctk_tb/view/control_panel.py:2036 | filesystem | ctk_tb/view/control_panel.py::ControlPanel.update_wip_file, ctk_tb/view/control_panel.py::ControlPanel.load_theme, ctk_tb/view/geometry_dialog.py::GeometryDialog.save_geometry_edits | ctk_tb/view/ctk_theme_preview.py::PreviewPanel, ctk_tb/utils/ctk_theme_builder_qa_app.py::App, ctk_tb/view/control_panel.py::ControlPanel.save_theme |
| files/qa_markers | qa_application.started and qa_application.stop in ~/CTkThemeBuilder/tmp | ctk_tb/paths.py:33, ctk_tb/paths.py:34 | filesystem | ctk_tb/model/ctk_theme_builder.py::qa_app_started, ctk_tb/model/ctk_theme_builder.py::request_close_qa_app, ctk_tb/model/ctk_theme_builder.py::remove_qa_status_files | ctk_tb/model/ctk_theme_builder.py::close_qa_app_requested |
| files/state_markers | deleted_seed_themes.json and runtime_layout_version.json in ~/CTkThemeBuilder/state | ctk_tb/paths.py:36, ctk_tb/runtime_init.py:19 | filesystem | ctk_tb/paths.py::save_deleted_seed_themes, ctk_tb/runtime_init.py::write_runtime_layout_version | ctk_tb/paths.py::deleted_seed_themes, ctk_tb/runtime_init.py::read_runtime_layout_version |
| files/runtime_log | Loguru log ~/CTkThemeBuilder/logs/runtime.log | ctk_tb/utils/loggerutl.py:37 | filesystem | ctk_tb/utils/loggerutl.py::truncate_log | ctk_tb/view/preferences.py::LogViewerDialog._load_log_contents, ctk_tb/utils/loggerutl.py::logfile_size |
| files/launchers | generated launchers in ~/CTkThemeBuilder/launchers | ctk_tb/paths.py:29 | filesystem | ctk_tb/utils/launcher_generator.py::generate_platform_launcher | ctk_tb/utils/launcher_generator.py::install_to_applications_menu, ctk_tb/utils/launcher_generator.py::create_desktop_shortcut |
| files/upgrades | generated upgrade scripts in ~/CTkThemeBuilder/upgrades | ctk_tb/paths.py:30 | filesystem | ctk_tb/utils/upgrade_script_generator.py::generate_upgrade_script |  |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| assets/config/repo_updates.json:510 | listener_port | ctk_tb/model/ctk_theme_builder.py:639, ctk_tb/view/ctk_theme_preview.py:40 | Preference user_preference/listener_port, 5051 by default, 5051-5055 selectable in Preferences; the preview binds 127.0.0.1 on it. |
| ctk_tb/runtime_init.py:270 | theme_json_dir | ctk_tb/model/ctk_theme_builder.py:623, ctk_tb/model/ctk_theme_builder.py:553, ctk_tb/controller/migrate_assets.py:65 | Preference forced to ~/CTkThemeBuilder/themes at every start. |
| ctk_tb/view/preferences.py:839 | log_level | ctk_tb/utils/loggerutl.py:62 | Logger preferences (log_level, log_filename) read at import time with defaults. |
| ctk_tb/utils/launcher_generator.py:92 | APPDATA | ctk_tb/utils/launcher_generator.py:92 | Windows Start Menu location; falls back to ~/AppData/Roaming. |
| ctk_tb/utils/launcher_generator.py:101 | USERPROFILE | ctk_tb/utils/launcher_generator.py:101, ctk_tb/view/export_import.py:135, ctk_tb/view/preferences.py:222, ctk_tb/view/ctk_theme_preview.py:105 | Windows desktop and home folder. |
| ctk_tb/view/export_import.py:133 | HOMEPATH | ctk_tb/view/export_import.py:133, ctk_tb/view/export_import.py:317 | Windows default export and import folder. |
| ctk_tb/view/preferences.py:223 | LOGNAME | ctk_tb/view/preferences.py:223, theme_builder_setup.py:41 | User name shown as default theme author. |
| pyproject.toml:82 | tool.pytest.ini_options.testpaths | pyproject.toml:82 | pytest collects tests/; tests/conftest.py points HOME at a temporary folder. |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | from_docs | configured_in | needs | note | in_daodan | shell | runner | scope | before | interactive | port | surface | port_in | env | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | ctk-theme-builder |  |  | . | poetry, install | project | dichiarato | docs/release-artefact-guide.md:31 | poetry install | Installs the locked runtime and dev dependencies and the ctk_tb package into the Poetry environment. | yes | pyproject.toml:67 | `{"tools": [{"name": "python", "at": "pyproject.toml:6"}, {"name": "poetry", "at": "pyproject.toml:88"}], "files": [{"name": "poetry.lock", "at": "poetry.lock:1"}]}` | The guide first selects the interpreter with `poetry env use` and a path on the author's machine (docs/release-artefact-guide.md:25). | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  |  | . | ./build_app.sh, >, build_app.log, 2>&1 | project | dichiarato | theme_builder_setup.py:640 | ./build_app.sh > build_app.log 2>&1 | Legacy installer step that runs build_app.sh to create .venv and install requirements.txt. |  |  |  | Called through os.system by theme_builder_setup.py after unpacking a release ZIP on Linux and macOS. | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  | build_app.sh | . | ${PYTHON}, -m, venv, .venv | project | dichiarato | build_app.sh:74 | ${PYTHON} -m venv .venv | Creates the source-checkout virtual environment .venv. |  |  | `{"tools": [{"name": "python", "at": "build_app.sh:53"}]}` | PYTHON is python or python3, whichever `type` finds first (build_app.sh:53-66). | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  | build_app.sh | . | ${PYTHON}, get-pip.py | project | dichiarato | build_app.sh:77 | ${PYTHON} get-pip.py | Bootstraps pip in the activated .venv with the vendored get-pip.py. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  | build_app.sh | . | ${APP_ENV}/bin/pip, install, -r, requirements.txt | project | dichiarato | build_app.sh:79 | ${APP_ENV}/bin/pip install -r requirements.txt | Installs the exported, pinned requirements into .venv. |  |  | `{"files": [{"name": "requirements.txt", "at": "build_app.sh:79"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  |  | . | .\build_app.bat, >, build_app.log, 2>&1 | project | dichiarato | theme_builder_setup.py:627 | build_app.bat > build_app.log 2>&1 | Legacy installer step that runs build_app.bat on Windows. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  | build_app.bat | . | .\.venv\Scripts\pip, install, -r, requirements.txt | project | dichiarato | build_app.bat:14 | .\.venv\Scripts\pip install -r requirements.txt | Installs the exported requirements into .venv on Windows. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  | utils/package.sh | . | eval, "${POETRY}", export, --format, requirements.txt, --without-hashes, --only, main, --output, "${REQUIREMENTS_FILE}" | project | dichiarato | utils/package.sh:128 | export --format requirements.txt --without-hashes --only main | Regenerates requirements.txt from the Poetry lock data (main group only) during release packaging. |  |  | `{"tools": [{"name": "poetry", "at": "utils/package.sh:65"}, {"name": "poetry-plugin-export", "at": "utils/package.sh:120"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  |  | . | poetry, export, --format, requirements.txt, --without-hashes, --output, requirements.txt | project | dichiarato | docs/release-artefact-guide.md:38 | poetry export --format requirements.txt --without-hashes --output requirements.txt | Documented manual export of requirements.txt, including every group. | yes | pyproject.toml:84 | `{"tools": [{"name": "poetry", "at": "pyproject.toml:88"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  |  | . | ./utils/test_wheel_install.sh, 3.13.5 | project | dichiarato | utils/test_wheel_install.sh:21 | ./utils/test_wheel_install.sh 3.13.5 | Creates a scratch virtualenv under /tmp with a pyenv Python and installs the newest built wheel for manual checks. |  |  | `{"tools": [{"name": "pyenv", "at": "utils/test_wheel_install.sh:69"}], "files": [{"name": "dist/*.whl", "at": "utils/test_wheel_install.sh:84"}]}` | Usage example of the script itself; AGENT_CONTEXT.md:106 lists it as the installed-wheel check. It runs no test. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  | utils/test_wheel_install.sh | . | pyenv, exec, python, -m, venv, "${VENV_DIR}" | project | dichiarato | utils/test_wheel_install.sh:113 | pyenv exec python -m venv | Creates the scratch virtualenv with the requested pyenv Python. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | ctk-theme-builder |  | utils/test_wheel_install.sh | . | python, -m, pip, install, "${WHEEL_PATH}" | project | dichiarato | utils/test_wheel_install.sh:122 | python -m pip install "${WHEEL_PATH}" | Installs the selected wheel into the scratch virtualenv. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |
| tests | ctk-theme-builder |  |  | . | poetry, run, pytest | project | dichiarato | AGENT_CONTEXT.md:104 | poetry run pytest | Runs the pytest suite in tests/ with HOME pointed at a temporary folder by tests/conftest.py. | yes | pyproject.toml:81 | `{"tools": [{"name": "python", "at": "pyproject.toml:6"}, {"name": "poetry", "at": "pyproject.toml:88"}, {"name": "tkinter", "at": "docs/installs-upgrades.md:37"}]}` | Tests import customtkinter, tkinter and the preview and geometry views (with stub objects); none drives a window. | not measured |  | pytest | unit | `[{"root": ".", "argv": ["poetry", "install"], "declared_in": "docs/release-artefact-guide.md:31"}]` |  |  |  |  |  |  |
| tests | ctk-theme-builder |  |  | . | pytest | project | dichiarato | pyproject.toml:81 | [tool.pytest.ini_options] | The runner's own command for the configured testpaths = ["tests"]. |  | pyproject.toml:82 | `{"tools": [{"name": "pytest", "at": "pyproject.toml:79"}]}` |  | not measured |  | pytest | unit |  |  |  |  |  |  |  |
| starts | ctk-theme-builder | Control Panel |  | . | ctk-theme-builder | project | dichiarato | README.md:68 | ctk-theme-builder | Starts the Control Panel; opening a theme then starts the Preview Panel process. | yes | pyproject.toml:64 |  | The Control Panel listens on no port; the preview it spawns listens on 127.0.0.1:5051 by default. | not measured |  |  |  | `[{"root": ".", "argv": ["poetry", "install"], "declared_in": "docs/release-artefact-guide.md:31"}]` | yes |  | desktop |  |  |  |
| starts | ctk-theme-builder | Control Panel |  | . | ctk-theme-builder, --set-appearance, Dark | project | dichiarato | README.md:74 | ctk-theme-builder --set-appearance Dark | Starts the Control Panel with the Dark appearance option. | yes | pyproject.toml:64 |  | The controller only passes the appearance mode on when --set-theme is also given (ctk_tb/controller/ctk_theme_builder.py:85). | not measured |  |  |  |  | yes |  | desktop |  |  |  |
| starts | ctk-theme-builder | Preview Panel |  | . | ctk-theme-builder, --set-theme, /path/to/theme.json | project | dichiarato | README.md:75 | ctk-theme-builder --set-theme /path/to/theme.json | Starts the Preview Panel alone on a theme file, with its command listener. | yes | pyproject.toml:64 |  | The port is the listener_port preference (5051 seeded, 5051-5055 selectable); the bind is 127.0.0.1. | not measured |  |  |  |  | yes | 5051 | desktop | assets/config/repo_updates.json:510 |  |  |
| starts | ctk-theme-builder | QA Application |  | . | ${PYTHON}, ${QA_PY}, $* | project | dichiarato | ctk_tb/utils/ctk_theme_builder_qa_app.sh:48 | ${PYTHON} ${QA_PY} $* | Source-checkout launcher of the QA application; -t THEME_FILE is required. |  |  | `{"env": [{"name": "PYTHONPATH", "at": "ctk_tb/utils/ctk_theme_builder_qa_app.sh:16"}]}` |  | not measured | yes |  |  |  | yes |  | desktop |  | `{"PYTHONPATH": "${PYTHONPATH}:${APP_HOME}"}` |  |
| starts | ctk-theme-builder | QA Application |  | . | python, %APP_HOME%\ctk_tb\utils\ctk_theme_builder_qa_app.py, %1, %2, %3, %4, %5, %6 | project | dichiarato | ctk_tb/utils/ctk_theme_builder_qa_app.bat:19 | python %APP_HOME%\ctk_tb\utils\ctk_theme_builder_qa_app.py | Windows source-checkout launcher of the QA application after activating .venv; -t THEME_FILE is required. |  |  | `{"env": [{"name": "PYTHONPATH", "at": "ctk_tb/utils/ctk_theme_builder_qa_app.bat:16"}]}` |  | not measured |  |  |  |  | yes |  | desktop |  | `{"PYTHONPATH": "%PYTHONPATH%;%APP_HOME%"}` |  |
| starts | ctk-theme-builder | Control Panel |  | . | python, -m, ctk_tb | project | dichiarato | AGENT_CONTEXT.md:58 | `python -m ctk_tb` | Starts the Control Panel as a module from a checkout or an environment. | yes | ctk_tb/__main__.py:4 |  |  | not measured |  |  |  |  | yes |  | desktop |  |  |  |
| starts | ctk-theme-builder | Control Panel |  | . | ${PYTHON}, ${THEME_BUILDER_PY}, $* | project | dichiarato | ctk_theme_builder.sh:54 | ${PYTHON} ${THEME_BUILDER_PY} $* | Source-checkout launcher: activates .venv when present and runs ctk_tb/controller/ctk_theme_builder.py. |  |  | `{"env": [{"name": "PYTHONPATH", "at": "ctk_theme_builder.sh:16"}]}` |  | not measured | yes |  |  |  | yes |  | desktop |  | `{"PYTHONPATH": "${PYTHONPATH}:${APP_HOME}"}` |  |
| starts | ctk-theme-builder | Control Panel |  | . | python, %PROG_PATH%\ctk_tb\controller\ctk_theme_builder.py, %1, %2, %3, %4, %5, %6 | project | dichiarato | ctk_theme_builder.bat:17 | python %PROG_PATH%\ctk_tb\controller\ctk_theme_builder.py | Windows source-checkout launcher of the Control Panel after activating .venv. |  |  | `{"env": [{"name": "PYTHONPATH", "at": "ctk_theme_builder.bat:13"}]}` |  | not measured |  |  |  |  | yes |  | desktop |  | `{"PYTHONPATH": "%PYTHONPATH%;%PROG_PATH%"}` |  |
| starts | ctk-theme-builder | Asset migration command |  | . | ctktb-migrate-assets, /path/to/old/install | project | dichiarato | README.md:81 | ctktb-migrate-assets /path/to/old/install | Copies themes and palettes from a legacy install into ~/CTkThemeBuilder. | yes | pyproject.toml:65 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | ctk-theme-builder |  |  | . | ./utils/package.sh, -v, 3.2.0 | project | dichiarato | utils/package.sh:39 | ./utils/package.sh -v 3.2.0 | Builds wheel and sdist, exports requirements.txt and stages a release ZIP with SHA256SUMS under dist/. |  |  | `{"tools": [{"name": "poetry", "at": "utils/package.sh:65"}, {"name": "zip", "at": "utils/package.sh:154"}, {"name": "sha256sum", "at": "utils/package.sh:147"}]}` | The version must equal pyproject.toml and ctk_tb/model/ctk_theme_builder.py (6.0.0 at this commit), or the script stops (utils/package.sh:101-109). | not measured |  |  |  |  |  |  |  |  |  | docs/release-artefact-guide.md:60 |
| builds | ctk-theme-builder |  | utils/package.sh | . | eval, "${POETRY}", build | project | dichiarato | utils/package.sh:131 | eval "${POETRY}" build | Builds the wheel and sdist with poetry-core into dist/. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |
| builds | ctk-theme-builder |  |  | . | poetry, build | project | dichiarato | AGENT_CONTEXT.md:105 | `poetry build` | Builds the wheel and sdist. | yes | pyproject.toml:87 | `{"tools": [{"name": "python", "at": "pyproject.toml:6"}, {"name": "poetry", "at": "pyproject.toml:88"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | interactive | port | surface | before | rests_on | note | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | ctk-theme-builder | Icon Browser | . | poetry, run, python, -m, ctk_tb.view.ctk_fa_browser | proposal | proposto | Starts the Icon Browser alone from the Poetry environment. | No file writes a command for the Icon Browser; the module runs main() under __main__ and the Control Panel starts it as python -m ctk_tb.view.ctk_fa_browser. | yes |  | desktop | `[{"root": ".", "argv": ["poetry", "install"], "declared_in": "docs/release-artefact-guide.md:31"}]` | ctk_tb/view/ctk_fa_browser.py:711, ctk_tb/view/control_panel.py:1006, docs/release-artefact-guide.md:31 | From the running app the Control Panel starts it itself (Tools > Browse Icons, subprocess.Popen at ctk_tb/view/control_panel.py:1008). | not measured |  |
| starts |  | Control Panel | . | poetry, run, ctk-theme-builder | proposal | proposto | Starts the whole theme builder from a source checkout. | The Control Panel starts the Preview Panel, QA app and Icon Browser itself, so the console script of [project.scripts] (installed by poetry-core 2, pyproject.toml:88) run in the Poetry environment starts the whole system. | yes |  | desktop | `[{"root": ".", "argv": ["poetry", "install"], "declared_in": "docs/release-artefact-guide.md:31"}]` | pyproject.toml:64, pyproject.toml:88, ctk_tb/view/control_panel.py:3043, ctk_tb/view/control_panel.py:1132, ctk_tb/view/control_panel.py:1008, docs/release-artefact-guide.md:31 |  | not measured | yes |
| debug | ctk-theme-builder | Control Panel | . | python, -m, debugpy, --listen, 5678, -m, ctk_tb | proposal | proposto | Starts the Control Panel under debugpy listening on port 5678. | debugpy is Python's attach convention and ctk_tb/__main__.py makes the package runnable with -m. | yes |  | desktop | `[{"root": ".", "argv": ["poetry", "install"], "declared_in": "docs/release-artefact-guide.md:31"}]` | ctk_tb/__main__.py:1, pyproject.toml:64 | debugpy is not declared in pyproject.toml; the preview, QA and icon processes spawned by the Control Panel start without the debugger (debug the preview alone with -t THEME). | not measured |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PYTHONPATH | The launchers append the checkout root; the controller also inserts it into sys.path (ctk_tb/controller/ctk_theme_builder.py:18). | no | ctk-theme-builder | starts | ctk_theme_builder.sh:16, ctk_theme_builder.bat:13, ctk_tb/utils/ctk_theme_builder_qa_app.sh:16, ctk_tb/utils/ctk_theme_builder_qa_app.bat:16 | no |  | `[{"where": "script", "at": "ctk_theme_builder.sh:16", "how": "reference"}, {"where": "script", "at": "ctk_theme_builder.bat:13", "how": "reference"}, {"where": "script", "at": "ctk_tb/utils/ctk_theme_builder_qa_app.sh:16", "how": "reference"}, {"where": "script", "at": "ctk_tb/utils/ctk_theme_builder_qa_app.bat:16", "how": "reference"}]` |  |
| HOME | Home folder; Path.home() places ~/CTkThemeBuilder under it, and the tests point it at a temporary folder. | no | ctk-theme-builder | starts, tests, builds | ctk_tb/view/export_import.py:132, ctk_tb/view/preferences.py:226, utils/package.sh:27 | no |  | `[{"where": "script", "at": "tests/conftest.py:8", "how": "reference"}]` |  |
| USER | Operating-system user name offered as theme author on Linux and macOS. | no | ctk-theme-builder | starts | ctk_tb/view/preferences.py:225 | no |  |  | default theme author name |
| LOGNAME | Operating-system user name read on Windows by the preferences dialog and by the legacy installer. | no | ctk-theme-builder | starts | ctk_tb/view/preferences.py:223, theme_builder_setup.py:41 | no |  |  | default theme author name |
| USERPROFILE | Windows profile folder (read as USERPROFILE and UserProfile). | no | ctk-theme-builder | starts | ctk_tb/utils/launcher_generator.py:101, ctk_tb/view/export_import.py:135, ctk_tb/view/preferences.py:222, ctk_tb/view/ctk_theme_preview.py:105 | no | ctk_tb/utils/launcher_generator.py:104 |  | Windows desktop shortcut and default export folder |
| APPDATA | Windows roaming application data folder. | no | ctk-theme-builder | starts | ctk_tb/utils/launcher_generator.py:92 | no | ctk_tb/utils/launcher_generator.py:95 |  | Windows Start Menu launcher location |
| HOMEPATH | Windows home path tried before USERPROFILE. | no | ctk-theme-builder | starts | ctk_tb/view/export_import.py:133, ctk_tb/view/export_import.py:317 | no |  |  | default export and import folder on Windows |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/, README.md, AGENT_CONTEXT.md, LICENSE, release-notes-3.2.md, release-notes-3.3.md and index.html are not owned by a runtime node | documentation (index.html is a one-paragraph description page) |
| .agents/, .claude/, .codex/, .codex_sdk and .entire/ are not owned by a node | AI-agent tooling configuration and skills, not part of the product |
| the V4 to V5 theme migrator looks for its skeleton at ctk_tb/utils/assets/etc/theme_skeleton.json | ctk_theme_migrate.py sets application_home to its own folder (line 20) and joins assets/etc/theme_skeleton.json to it (lines 58-59); the skeleton lives at assets/etc/theme_skeleton.json, so the script cannot load it at this commit |
| ctk_tb/utils/package.sh (and tb-package.sh, which execs it) cannot build at this commit | it checks model/ctk_theme_builder.py relative to the working folder and copies the entries of ctk_tb/utils/bom.lst (assets, model, build_app.sh, ...) relative to ctk_tb/, where they no longer sit after the move to the package layout |
| the preview command channel has no authentication | any local process can connect to 127.0.0.1 on the listener port; the port (5051 by default, 5051-5055 selectable) comes from the listener_port preference seeded by assets/config/repo_updates.json |
| no CI workflow exists | the repository has no .github, GitLab or other CI configuration; tests and releases run by hand |

### Of the graph

| what | class |
| --- | --- |
| No HTTP server or web route: the only request channel is the Preview Panel's TCP command listener on 127.0.0.1, modelled as RPC routes named by the command string each handler compares (command_type 'program', 'colour' or 'geometry' picks the handler in PreviewPanel._exec_client_command) | no_http_routes |
| The preview dispatches commands by comparing strings in exec_program_command, _exec_colour_command and _exec_geometry_command; palette_colour vectors with command 'null' are also sent by CommandStack.exec_command and ignored by the preview | dynamic_dispatch |
| Undo and redo (ControlPanel.undo_change, redo_change) replay any stored vector through CommandStack.do_command, so their route callers depend on the stack content | dynamic_dispatch |
| ctk_tb/utils/ctk_theme_migrate.py loads its skeleton from ctk_tb/utils/assets/etc/theme_skeleton.json, which does not exist; ctk_tb/utils/package.sh copies ctk_tb/utils/bom.lst entries relative to ctk_tb/, where they no longer exist | not_runnable_at_commit |
| Widget properties are edited through about 200 per-widget buttons and colour tiles created in loops; only the File and Tools menu commands are listed under entry_points.action | not_fully_enumerated |
| The repository has no CI configuration | no_ci |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | The theme builder has no login | A local single-user desktop tool; the preview command channel on 127.0.0.1 has no authentication. | no_login |
| ctk-theme-builder | Control Panel has no UI tests | No test opens a window; AGENT_CONTEXT.md:109 records GUI checks as manual and says no headless GUI harness is confirmed. | no_ui_tests |
| ctk-theme-builder | Preview Panel has no UI tests | tests/test_utilities.py calls PreviewPanel methods on SimpleNamespace stubs without creating the window or the listener. | no_ui_tests |
| ctk-theme-builder | QA Application and Icon Browser have no UI tests | tests/test_icon_browser.py checks only the error-message helper; nothing tests the QA app. | no_ui_tests |
| ctk-theme-builder | The dialogs (Preferences, Runtime Log Viewer, Colour Harmonics, Merge Themes, Widget Geometry, Export and Import Theme, Provenance, About, Launcher and Upgrade Script dialogs) have no UI tests | tests/test_utilities.py exercises GeometryDialog.save_geometry_edits on a stub; no dialog is opened. | no_ui_tests |
| ctk-theme-builder | The dialogs have no start of their own | They are Toplevel windows opened from the Control Panel's File and Tools menus (ctk_tb/view/control_panel.py:891-927); their start is the Control Panel's. | not_established |
| ctk-theme-builder | No start for the V4 to V5 theme migrator | ctk_tb/utils/ctk_theme_migrate.bat:11 runs the script from ctk_tb/utils with a venv at ctk_tb/utils/venv, and the script looks for ctk_tb/utils/assets/etc/theme_skeleton.json (ctk_theme_migrate.py:20, 58-59), which does not exist at this commit. | not_established |
| ctk-theme-builder | No start for the legacy ZIP installer theme_builder_setup.py | It needs -p with a release ZIP of the pre-wheel layout; no file of the repository writes the command, and the packager that made those ZIPs (ctk_tb/utils/package.sh) cannot run at this commit. | not_established |
| ctk-theme-builder | ctk_tb/utils/package.sh and ctk_tb/utils/tb-package.sh are not listed as builds | They check model/ctk_theme_builder.py relative to the working folder and copy ctk_tb/utils/bom.lst entries (assets, model, build_app.sh) relative to ctk_tb/, where they no longer exist. | not_established |
| ctk-theme-builder | poetry check (docs/release-artefact-guide.md:37, utils/package.sh:118); bash -n on changed scripts (AGENT_CONTEXT.md:108); version bumps utils/bump_patch.sh, bump_minor.sh, bump_major.sh (poetry run bump2version); release upload utils/publish.sh -v VERSION [-r testpypi] (twine check and twine upload, utils/publish.sh:229-235) | Metadata checks, syntax lint, version bumping and publishing are none of the five kinds. | other_kind |
| ctk-theme-builder | utils/publish.sh uploads to PyPI or TestPyPI | Twine needs the maintainer's PyPI or TestPyPI credentials, which no file of the repository names. | external_account_required |
