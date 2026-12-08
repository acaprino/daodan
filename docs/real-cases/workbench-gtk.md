# Workbench (`workbench-gtk`)

Written by `python tests/references/case_pages.py` from the references in `examples/workbench-gtk/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/sonnyp/Workbench |
| commit | f5832a0e651adba409f442ba5179a0fa7d7373cb |
| licence | GPL-3.0-only (the application, meson.build and COPYING); the demos/ Library is CC0-1.0 (demos/COPYING) |
| why | GJS GTK4/libadwaita desktop app built with Meson inside Flatpak, whose real work happens in spawned processes: seven language servers over LSP stdio, valac/cargo/tsc compilers, and Vala and Python previewer processes driven over a private D-Bus socket, with a demo Library shipped as installed data. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 65 |
| flows | 23 |
| flow steps | 181 |
| modules | 6 |
| entry points | 45 |
| routes joined to callers | 17 |
| external calls | 16 |
| stores | 9 |
| declared commands | 31 |
| proposed commands | 2 |
| environment variables | 5 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | family | role | mode | registry | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Workbench | altro |  |  |  | GNOME prototyping playground: a GJS GTK4/libadwaita desktop app shipped only as a Flatpak, its helper processes (Vala and Python previewers, crash detector, workbench-cli), the libworkbench library, the demo Library data and the Meson, Makefile and Flatpak build and CI files. | . | `[{"at": "data/app.metainfo.xml:12", "has": "Prototype with GNOME technologies"}, {"at": "meson.build:6", "has": "GPL-3.0-only"}]` |  |  |  |  |  |
| Workbench application | applicazione |  | Workbench | Linux desktop | The GJS Adw.Application (re.sonny.Workbench or re.sonny.Workbench.Devel) that refuses to start outside Flatpak, starts the Biome server, opens the Library and restores the open sessions. | src/main.js, src/bin.js, src/application.js, src/init.js, data/app.desktop, data/app.service | `[{"at": "src/main.js:12", "has": "application.runAsync(argv)"}, {"at": "src/application.js:50", "has": "new Adw.Application({"}, {"at": "src/bin.js:17", "has": "running_under_flatpak()"}]` |  |  |  |  |  |
| Library window | schermata |  | Workbench application |  | Browsable list of the bundled demos with category and language filters and search; activating a row opens the demo as a new session. | src/Library/Library.js, src/Library/Library.blp | `[{"at": "src/Library/Library.blp:7", "has": "Workbench — Library"}, {"at": "src/Library/Library.js:93", "has": "const demos = getDemos();"}]` |  |  |  |  |  |
| Project window | schermata |  | Workbench application |  | One window per session or project holding the code, UI, style, preview and console panels, with the run (Ctrl+Return), format and close actions. | src/window.js, src/window.blp | `[{"at": "src/window.blp:5", "has": "Adw.ApplicationWindow window {"}, {"at": "src/window.js:55", "has": "export default function Window({ application, session })"}]` |  |  |  |  |  |
| Code panel | schermata |  | Project window |  | Code editor with the language picker (JavaScript, TypeScript, Vala, Rust, Python); switching language prepares the session folder for that language. | src/PanelCode.js | `[{"at": "src/PanelCode.js:9", "has": "export default function PanelCode({"}]` |  |  |  |  |  |
| User interface panel | schermata |  | Project window |  | Blueprint or GTK Builder XML editor whose edits are compiled to XML and pushed to the preview. | src/PanelUI.js | `[{"at": "src/PanelUI.js:22", "has": "export default function PanelUI({"}]` |  |  |  |  |  |
| Style panel | schermata |  | Project window |  | CSS editor whose stylesheet is applied to the preview. | src/PanelStyle.js | `[{"at": "src/PanelStyle.js:4", "has": "export default function PanelStyle({ builder, settings })"}]` |  |  |  |  |  |
| Preview panel | schermata |  | Project window |  | Renders the UI definition with Gtk.Builder in process (JavaScript, TypeScript) or switches to an external previewer process (Vala, Rust, Python); also takes screenshots and opens the GTK inspector. | src/Previewer/Previewer.js, src/Previewer/Internal.js, src/Previewer/utils.js | `[{"at": "src/Previewer/Previewer.js:35", "has": "export default function Previewer({"}, {"at": "src/Previewer/Previewer.js:206", "has": "builder.add_from_string(text, -1)"}]` |  |  |  |  |  |
| Console panel | schermata |  | Project window |  | VTE terminal that follows the application log file in the runtime folder. | src/TermConsole.js, src/Devtools.js | `[{"at": "src/TermConsole.js:16", "has": "export default function TermConsole({"}, {"at": "src/TermConsole.js:29", "has": "buildRuntimePath(\"typescript\")"}]` |  |  |  |  |  |
| Extensions dialog | schermata |  | Workbench application |  | Lists which Flatpak SDK extensions (Vala, Rust with LLVM, TypeScript with Node) are installed; shown when a run needs a missing toolchain. | src/Extensions/Extensions.js, src/Extensions/Extensions.blp | `[{"at": "src/Extensions/Extensions.blp:7", "has": "_(\"Extensions\")"}, {"at": "src/Extensions/Extensions.js:17", "has": "export function Extensions({ window })"}]` |  |  |  |  |  |
| Permissions dialog | schermata |  | Workbench application |  | Explains the flatpak override command a user must run to grant network, audio and input access that some demos and Rust builds need. | src/Permissions/Permissions.js, src/Permissions/Permissions.blp | `[{"at": "src/Permissions/Permissions.js:34", "has": "flatpak override --user --share=network"}]` |  |  |  |  |  |
| Save project dialog | schermata |  | Project window |  | Asked when an edited session is closed: discard it, or pick a name and folder to save it as a project. | src/window.blp, src/window.js::promptSessionClose | `[{"at": "src/window.blp:747", "has": "Save Project?"}, {"at": "src/window.js:512", "has": "alert_dialog_save_project"}]` |  |  |  |  |  |
| Session manager | funzionalità |  | Workbench application |  | Creates, lists, deletes and saves sessions; copies a demo into a new session folder; keeps per-session settings in a keyfile and the recent projects list; builds the session icon resource. | src/sessions.js | `[{"at": "src/sessions.js:66", "has": "export async function createSessionFromDemo(demo)"}, {"at": "src/sessions.js:113", "has": "Gio.keyfile_settings_backend_new("}]` |  |  |  |  |  |
| Source documents | funzionalità |  | Project window |  | One document per language bound to a file of the session folder: loads it, saves it on every modification, formats it and keeps its language server informed. | src/Document.js, src/langs/blueprint/BlueprintDocument.js, src/langs/javascript/JavaScriptDocument.js, src/langs/css/CssDocument.js, src/langs/python/PythonDocument.js, src/langs/rust/RustDocument.js, src/langs/vala/ValaDocument.js, src/langs/typescript/TypeScriptDocument.js, src/langs/xml/XmlDocument.js | `[{"at": "src/Document.js:5", "has": "export default class Document {"}, {"at": "src/Document.js:14", "has": "session.file.get_child(lang.default_file)"}]` |  |  |  |  |  |
| LSP client | funzionalità |  | Workbench application |  | Spawns one language server per language from the argv in the languages table and speaks LSP JSON-RPC over its stdin and stdout. | src/lsp/LSPClient.js, src/common.js, src/langs/blueprint/blueprint.js, src/langs/css/css.js, src/langs/javascript/javascript.js, src/langs/python/python.js, src/langs/rust/rust.js, src/langs/typescript/typescript.js, src/langs/vala/vala.js | `[{"at": "src/lsp/LSPClient.js:152", "has": "this.proc = subprocess_launcher.spawnv(this.argv);"}, {"at": "src/common.js:145", "has": "new LSPClient(lang.language_server"}]` |  |  |  |  |  |
| JavaScript runner | funzionalità |  | Project window |  | Writes the JavaScript code to a timestamped file in the runtime folder and imports it as an ES module inside the Workbench process. | src/langs/javascript/Builder.js | `[{"at": "src/langs/javascript/Builder.js:24", "has": "await import("}]` |  |  |  |  |  |
| TypeScript runner | funzionalità |  | Project window |  | Compiles the session with tsc, copies the emitted main.js to the runtime folder and imports it in process. | src/langs/typescript/Compiler.js, src/langs/typescript/typescript.js | `[{"at": "src/langs/typescript/Compiler.js:13", "has": "spawnv([\"tsc\", \"--project\", file.get_path()])"}]` |  |  |  |  |  |
| Vala runner | funzionalità |  | Project window |  | Compiles main.vala with valac into libworkbenchcode.so in the session folder and asks the Vala previewer to load and run it. | src/langs/vala/Compiler.js | `[{"at": "src/langs/vala/Compiler.js:25", "has": "valac_launcher.spawnv(["}, {"at": "src/langs/vala/Compiler.js:52", "has": "proxy.RunAsync("}]` |  |  |  |  |  |
| Rust runner | funzionalità |  | Project window |  | Copies the cdylib template into the session, builds it with cargo into a cache folder and asks the Vala previewer to load the resulting libdemo.so. | src/langs/rust/Compiler.js, src/langs/rust/rust.js, src/langs/rust/template | `[{"at": "src/langs/rust/Compiler.js:32", "has": "cargo_launcher.spawnv(["}, {"at": "src/langs/rust/Compiler.js:48", "has": "rust uses the Vala previewer"}]` |  |  |  |  |  |
| Python runner | funzionalità |  | Project window |  | Asks the Python previewer process to import and run the session's main.py. | src/langs/python/Builder.js | `[{"at": "src/langs/python/Builder.js:6", "has": "dbus_previewer.getProxy(\"python\")"}]` |  |  |  |  |  |
| External previewer client | funzionalità |  | Workbench application |  | Owns a private peer-to-peer D-Bus server on a socket in the runtime folder, starts the Vala or Python previewer process with its address, and calls the re.sonny.Workbench.previewer_module interface. | src/Previewer/External.js, src/Previewer/DBusPreviewer.js, src/Previewer/previewer.xml | `[{"at": "src/Previewer/DBusPreviewer.js:14", "has": "Gio.DBusServer.new_sync("}, {"at": "src/Previewer/DBusPreviewer.js:41", "has": "Gio.Subprocess.new("}]` |  |  |  |  |  |
| Application actions | funzionalità |  | Workbench application |  | Application-wide actions: new project, open project folder, colour scheme, platform tools, show screenshot, about and quit. | src/actions.js | `[{"at": "src/actions.js:12", "has": "export default function Actions({ application })"}]` |  |  |  |  |  |
| Demo library | filesystem |  | Workbench application |  | The demos installed under pkgdatadir/demos with their index.json, generated at install time from demos/src (one folder per demo with main.json, main.blp and code in several languages); read at startup and copied into new sessions. | demos/src, src/util.js::demos_dir, store:filesystem/demos/index.json | `[{"at": "src/Library/Library.js:176", "has": "demos_dir.get_child(\"index.json\")"}, {"at": "build-aux/library.js:107", "has": "demos/index.json"}]` |  |  |  |  |  |
| Sessions folder | filesystem |  | Workbench application |  | One folder per unsaved session under the user data dir (sessions/<timestamp>) holding the source files, a settings keyfile, icons, the README, build outputs such as libworkbenchcode.so and the compiled icon resource. | src/sessions.js::sessions_dir, store:filesystem/sessions | `[{"at": "src/sessions.js:19", "has": "export const sessions_dir = data_dir.get_child(\"sessions\");"}]` |  |  |  |  |  |
| Project folders | filesystem |  | Workbench application |  | Folders the user chose to save a session into or to open as a project; same layout as a session folder. | src/sessions.js::saveSessionAsProject, store:filesystem/projects | `[{"at": "src/sessions.js:99", "has": "await copyDirectory(session.file, destination);"}]` |  |  |  |  |  |
| Application settings | altro |  | Workbench application |  | GSettings schema of the app: colour scheme, recent code language, recent projects, first-run flag and the TypeScript switch; the Session sub-schema is stored per session in its keyfile. | data/app.gschema.xml, src/util.js::settings, store:gsettings/re.sonny.Workbench | `[{"at": "src/util.js:10", "has": "new Gio.Settings({"}, {"at": "src/sessions.js:42", "has": "get_strv(\"recent-projects\")"}]` |  |  |  |  |  |
| Runtime folder | filesystem |  | Workbench application |  | $XDG_RUNTIME_DIR/$FLATPAK_ID: the code files imported by the JavaScript and TypeScript runners, the application log captured for the console, and the previewer D-Bus socket. | src/util.js::buildRuntimePath, store:filesystem/runtime | `[{"at": "src/util.js:147", "has": "GLib.get_user_runtime_dir(),"}]` |  |  |  |  |  |
| Screenshots folder | filesystem |  | Workbench application |  | PNG screenshots of the preview under the user data dir, named by date. | src/Previewer/Previewer.js::screenshot, store:filesystem/screenshots | `[{"at": "src/Previewer/Previewer.js:458", "has": ".get_child(\"screenshots\")"}]` |  |  |  |  |  |
| Rust build cache | filesystem |  | Workbench application |  | Cargo target directory under the user cache dir, cleaned when the rustc version changes. | src/langs/rust/Compiler.js, store:filesystem/rust_build_cache | `[{"at": "src/langs/rust/Compiler.js:10", "has": "rust_build_cache"}]` |  |  |  |  |  |
| GTK settings file | filesystem |  | Workbench application |  | gtk-4.0/settings.ini in the user config dir, where the dark preference is written for Platform Tools (GTK Demo, Adwaita Demo, Widget Factory); external previewers receive ColorScheme over D-Bus. | src/window.js::setGtk4PreferDark, store:filesystem/gtk-4.0/settings.ini | `[{"at": "src/window.js:466", "has": "gtk-4.0/settings.ini"}]` |  |  |  |  |  |
| Demo | entità |  | Workbench application | Demo library | A Library entry: name, category, description, panels, languages, autorun flag, optional runtime-version and flatpak-finish-args, from its main.json. | build-aux/library.js, store:filesystem/demos/index.json | `[{"at": "build-aux/library.js:56", "has": "get_child(\"main.json\")"}]` |  |  |  |  |  |
| Session | entità |  | Workbench application | Sessions folder, Project folders | A working copy: its folder, its keyfile settings (name, visible panels, code and UI language, edited flag, window size) and its icons. | src/sessions.js::Session, store:filesystem/sessions | `[{"at": "src/sessions.js:104", "has": "export class Session {"}]` |  |  |  |  |  |
| Project | entità |  | Workbench application | Project folders, Application settings | A session that lives outside the sessions folder; its path is kept in the recent-projects setting. | src/sessions.js::addToRecentProjects, store:filesystem/projects | `[{"at": "src/sessions.js:156", "has": "isProject() {"}]` |  |  |  |  |  |
| Screenshot | entità |  | Workbench application | Screenshots folder | A PNG of the current preview, also put on the clipboard and announced by a desktop notification. | src/Previewer/Previewer.js::screenshot, store:filesystem/screenshots | `[{"at": "src/Previewer/Previewer.js:459", "has": "getNowForFilename()}.png"}]` |  |  |  |  |  |
| Vala previewer process | servizio o API |  | Workbench |  | workbench-previewer-module: a Vala executable that connects back to Workbench's D-Bus socket, exports re.sonny.Workbench.previewer_module, shows the preview window and loads compiled Vala or Rust code as a shared module. | src/Previewer/previewer.vala, src/Previewer/previewer.xml, src/Previewer/meson.build | `[{"at": "src/Previewer/previewer.vala:3", "has": "re.sonny.Workbench.previewer_module"}, {"at": "src/Previewer/meson.build:1", "has": "workbench-previewer-module"}]` |  |  |  |  |  |
| Python previewer process | servizio o API |  | Workbench |  | workbench-python-previewer: a PyGObject script exporting the same D-Bus interface, which imports and runs the session's main.py. | src/langs/python/python-previewer.py, src/langs/python/gdbus_ext.py, src/langs/python/meson.build | `[{"at": "src/langs/python/python-previewer.py:70", "has": "@DBusTemplate(filename=sys.argv[1])"}, {"at": "src/langs/python/python-previewer.py:320", "has": "DBusConnection.new_for_address_sync("}]` |  |  |  |  |  |
| Crash detector | altro |  | Workbench |  | workbench-crasher: builds a UI definition in a throwaway process so that, in safe mode, a definition that would crash Workbench is skipped. | src/Previewer/crasher.vala | `[{"at": "src/Previewer/crasher.vala:8", "has": "builder.add_from_string (args[1], -1);"}, {"at": "src/Previewer/meson.build:9", "has": "workbench-crasher"}]` |  |  |  |  |  |
| libworkbench | altro |  | Workbench |  | Shared library with its GIR and VAPI (PreviewWindow, CompletionProvider and compiled Blueprint resources) used by the app, the previewers and user Vala code. | src/libworkbench | `[{"at": "src/libworkbench/meson.build:83", "has": "shared_library('workbench-@0@'"}]` |  |  |  |  |  |
| Workbench CLI | applicazione |  | Workbench |  | workbench-cli: lint, check and format files through the same language servers, and ci, which checks and runs every file of each demo folder. | src/cli | `[{"at": "src/cli/main.js:30", "has": "export async function main([action, ...args])"}]` |  |  |  |  |  |
| Library index installer | altro |  | Workbench |  | Meson install script that copies the compatible demos from demos/src into the install prefix and writes demos/index.json. | build-aux/library.js | `[{"at": "build-aux/library.js:36", "has": "GLib.getenv(\"MESON_SOURCE_ROOT\")"}, {"at": "src/meson.build:12", "has": "build-aux/library.js"}]` |  |  |  |  |  |
| Flatpak manifests | altro |  | Workbench |  | Stable and development Flatpak manifests on the GNOME 51 SDK with the Vala, Rust, LLVM, Node and TypeScript extensions, bundling GTK, Biome, VTE, libshumate, libspelling, gom, the CSS and Python language servers and ruff, then Workbench with Meson. | build-aux/re.sonny.Workbench.json, build-aux/re.sonny.Workbench.Devel.json, build-aux/modules | `[{"at": "build-aux/re.sonny.Workbench.Devel.json:19", "has": "\"command\": \"workbench\""}, {"at": "build-aux/re.sonny.Workbench.Devel.json:53", "has": "-Dprofile=development"}]` |  |  |  |  |  |
| Makefile tasks | altro |  | Workbench |  | Developer and CI tasks: setup, stable and devel Flatpak builds with foundry, cli, lint, unit, test, install and ci. | Makefile, demos/Makefile | `[{"at": "Makefile:72", "has": "ci: setup build test install"}]` |  |  |  |  |  |
| Unit tests | altro |  | Workbench |  | GJS unit tests of helpers (diagnostic ranges, input override, previewer, XML), run with troll's tst runner. | test | `[{"at": "Makefile:49", "has": "troll/tst/bin.js"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | Person learning or prototyping a GNOME interface in Workbench, or a contributor running the Makefile tasks. |  | `[{"at": "data/app.desktop:4", "has": "Learn and prototype with GNOME technologies"}]` |  |  |  |  |  |
| Linux desktop | dispositivo | external |  |  | The user's GNOME or other Linux desktop session that launches Workbench through D-Bus activation and shows its windows, clipboard and notifications. |  | `[{"at": "data/app.desktop:12", "has": "DBusActivatable=true"}, {"at": "data/app.service:3", "has": "--gapplication-service"}]` |  |  |  |  |  |
| Flatpak sandbox | altro | external |  |  | The Flatpak runtime Workbench runs in: org.gnome.Sdk with SDK extensions under /usr/lib/sdk, and the /.flatpak-info file giving the instance permissions and runtime version. |  | `[{"at": "src/flatpak.js:8", "has": "/.flatpak-info"}, {"at": "src/Extensions/Extensions.js:61", "has": "/usr/lib/sdk/rust-stable"}, {"at": "build-aux/re.sonny.Workbench.Devel.json:4", "has": "org.gnome.Sdk"}]` | piattaforma di integrazione | application sandbox and runtime | files read inside the sandbox (/.flatpak-info, /usr/lib/sdk) |  |  |
| XDG Desktop Portal | servizio o API | external |  |  | Desktop portal used through libportal to detect Flatpak and to open the screenshots folder in the file manager. |  | `[{"at": "src/util.js:8", "has": "new Xdp.Portal()"}, {"at": "src/actions.js:103", "has": "portal.open_directory("}]` | piattaforma di integrazione | sandboxed desktop integration | libportal calls over the session bus |  |  |
| Blueprint compiler | servizio o API | external |  |  | Compiles Blueprint to GTK Builder XML, decompiles XML, formats and reports diagnostics; also batch-compiles libworkbench's .blp files at build time. |  | `[{"at": "src/common.js:24", "has": "[\"blueprint-compiler\", \"lsp\"]"}, {"at": "src/libworkbench/meson.build:123", "has": "blueprint-compiler"}]` | provider | Blueprint language server and compiler | blueprint-compiler lsp subprocess, LSP over stdio |  |  |
| Biome JS | servizio o API | external |  |  | Biome 1.9.4, bundled by the manifest, lints and formats JavaScript with the biome.json installed in pkgdatadir. |  | `[{"at": "src/common.js:50", "has": "\"biome\","}, {"at": "src/application.js:83", "has": "\"biome\","}, {"at": "build-aux/re.sonny.Workbench.Devel.json:41", "has": "modules/biome.json"}]` | provider | JavaScript language server and formatter | biome daemon started at startup, then biome lsp-proxy subprocess with LSP over stdio | biomejs |  |
| GTK CSS language server | servizio o API | external |  |  | Diagnostics and formatting for GTK CSS; built from source by the manifest. |  | `[{"at": "src/common.js:68", "has": "gtkcsslanguageserver"}, {"at": "build-aux/re.sonny.Workbench.Devel.json:46", "has": "GTKCssLanguageServer.json"}]` | provider | CSS language server | gtkcsslanguageserver subprocess, LSP over stdio |  |  |
| Vala language server | servizio o API | external |  |  | Diagnostics and formatting for main.vala. |  | `[{"at": "src/common.js:83", "has": "vala-language-server"}]` | provider | Vala language server | vala-language-server subprocess, LSP over stdio |  |  |
| rust-analyzer | servizio o API | external |  |  | Diagnostics and formatting for code.rs. |  | `[{"at": "src/common.js:98", "has": "[\"rust-analyzer\"]"}]` | provider | Rust language server | rust-analyzer subprocess, LSP over stdio |  |  |
| Python LSP server | servizio o API | external |  |  | python-lsp-server with python-lsp-ruff, bundled by the manifest, configured to use the bundled ruff and ruff.toml. |  | `[{"at": "src/common.js:113", "has": "[\"pylsp\", \"-v\"]"}, {"at": "build-aux/re.sonny.Workbench.Devel.json:47", "has": "python-python-lsp-server.json"}]` | provider | Python language server with the ruff plugin | pylsp -v subprocess, LSP over stdio |  |  |
| TypeScript language server | servizio o API | external |  |  | Diagnostics and formatting for main.ts when the TypeScript extension is enabled. |  | `[{"at": "src/common.js:128", "has": "typescript-language-server"}]` | provider | TypeScript language server | typescript-language-server --stdio subprocess, LSP over stdio |  |  |
| Vala compiler | altro | external |  |  | valac from the Vala SDK extension, compiling a session's Vala code into a shared module. |  | `[{"at": "src/langs/vala/Compiler.js:26", "has": "\"valac\","}]` | provider | compiler | valac subprocess |  |  |
| Cargo | altro | external |  |  | cargo from the rust-stable SDK extension, building the session crate as a cdylib. |  | `[{"at": "src/langs/rust/Compiler.js:33", "has": "\"cargo\","}]` | provider | Rust build tool | cargo build subprocess |  |  |
| crates.io | servizio o API | external |  |  | Source of the crates locked in the Rust template (gtk4, libadwaita, ashpd, soup3, webkit6, libshumate and their dependencies). |  | `[{"at": "src/langs/rust/template/Cargo.lock:8", "has": "crates.io-index"}]` | provider | Rust package registry | crate downloads by cargo | crates-io |  |
| TypeScript compiler | altro | external |  |  | tsc from the TypeScript SDK extension, compiling main.ts to compiled_javascript/main.js. |  | `[{"at": "src/langs/typescript/Compiler.js:13", "has": "\"tsc\""}]` | provider | compiler | tsc subprocess |  |  |
| GLib resource compiler | altro | external |  |  | Packs a session's icons folder into icons.gresource. |  | `[{"at": "src/sessions.js:231", "has": "glib-compile-resources"}]` | provider | resource bundler | glib-compile-resources command line |  |  |
| GTK demo programs | altro | external |  |  | adwaita-1-demo, gtk4-demo and gtk4-widget-factory from the GNOME SDK. |  | `[{"at": "src/actions.js:53", "has": "gtk4-widget-factory"}]` | provider | platform demo applications | sh -c command line in the sandbox |  |  |
| Github Actions | servizio o API | external |  |  | Runs make ci on pull requests in a headless mutter session and builds and publishes the nightly Flatpak on pushes to main. |  | `[{"at": ".github/workflows/CI.yaml:58", "has": "make FLATPAK_ARGS=--user ci"}, {"at": ".github/workflows/deploy.yaml:20", "has": "flatpak-github-actions/flatpak-builder@v6"}]` | provider | CI and nightly packaging runner | workflow YAML on pull requests, pushes to main and manual dispatch | github.actions |  |
| Flathub | servizio o API | external |  |  | Supplies org.gnome.Sdk 51, org.flatpak.Builder and the SDK extensions installed by make setup. |  | `[{"at": "Makefile:8", "has": "https://dl.flathub.org/repo/flathub.flatpakrepo"}]` | provider | Flatpak runtime and SDK repository | flatpak remote-add and install |  |  |
| GNOME nightly Flatpak repository | servizio o API | external |  |  | flat-manager.gnome.org nightly repository receiving the re.sonny.Workbench.Devel bundle. |  | `[{"at": ".github/workflows/deploy.yaml:31", "has": "https://flat-manager.gnome.org/"}]` | provider | Flatpak publishing repository | flat-manager upload with a repository token |  |  |
| npm registry | servizio o API | external |  |  | Source of the lint, format and bundling tools (eslint, prettier, rollup, husky, lint-staged) installed by make setup. |  | `[{"at": "Makefile:14", "has": "npm install --no-fund"}]` | provider | JavaScript package registry | npm install of devDependencies | npm |  |
| troll | altro | unseen |  |  | Git submodule with GJS helpers (rmrf, getPid, once), the gjspack bundler that builds the app and CLI resources, and the tst test runner; absent from the checkout. |  | `[{"at": ".gitmodules:3", "has": "https://github.com/sonnyp/troll.git"}, {"at": "src/sessions.js:6", "has": "../troll/src/util.js"}]` |  |  |  |  | git submodule troll at https://github.com/sonnyp/troll.git, commit 37b53b29db0b6496f31e13c7f843100db31c9eb1 |

## 4. Flows

### Opening a demo from the Library

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Developer, Library window, Demo library, Demo, Session manager, Sessions folder, Session, Application settings, Project window, Permissions dialog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Library window | a demo row in the Library list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Sessions folder | a new session folder holding the demo |
| shown value | Project window | the demo opened in a project window |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Library window | demo row activation, optionally with a language | attiva | src/Library/Library.js:98 | entry_row.connect("triggered" |
| 2 | Demo library | Library window | demo list from demos/index.json | legge | src/Library/Library.js:177 | file.load_contents(null) |
| 3 | Demo library | Demo | one index.json entry | stessa informazione | src/Library/Library.js:186 | demos.find((demo) => demo.name === name) |
| 4 | Library window | Session manager | chosen demo | chiama | src/Library/Library.js:191 | createSessionFromDemo(demo) |
| 5 | Demo library | Session manager | demo source files | legge | src/sessions.js:70 | demos_dir.get_child(name) |
| 6 | Session manager | Sessions folder | copy of the demo files in a new timestamped folder | scrive | src/sessions.js:73 | copyDirectory(demo_dir, file) |
| 7 | Session manager | Session | name, visible panels and code language | scrive | src/sessions.js:76 | settings.set_string("name", name) |
| 8 | Session | Sessions folder | session settings keyfile | stessa informazione | src/sessions.js:114 | get_child("settings") |
| 9 | Library window | Application settings | recent code language | scrive | src/Library/Library.js:195 | global_settings.set_int("recent-code-language" |
| 10 | Library window | Project window | new session to show and load | chiama | src/Library/Library.js:214 | Window({ |
| 11 | Library window | Permissions dialog | demo needing extra sandbox permissions | chiama | src/Library/Library.js:221 | showPermissionsDialog({ window }) |
| 12 | Library window | Project window | autorun request for JavaScript demos | chiama | src/Library/Library.js:228 | await runCode(); |

### Startup and session restore

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Linux desktop, Workbench application, Session manager, Sessions folder, Application settings, Project window, Source documents, Library window, Demo library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Workbench application | workbench started from the desktop entry or D-Bus activation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Project window | the previous sessions and projects reopened, or the Welcome demo or the Library |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Linux desktop | Workbench application | D-Bus activation or launch of workbench | attiva | data/app.desktop:5 | Exec=workbench %U |
| 2 | Workbench application | Library window | Library window creation | chiama | src/application.js:89 | Library({ |
| 3 | Workbench application | Session manager | request for the open sessions | chiama | src/application.js:125 | await getSessions() |
| 4 | Sessions folder | Session manager | session folders | legge | src/sessions.js:28 | sessions_dir.enumerate_children_async( |
| 5 | Application settings | Session manager | recent project paths | legge | src/sessions.js:42 | get_strv("recent-projects") |
| 6 | Workbench application | Project window | one window per restored session | chiama | src/application.js:131 | Window({ |
| 7 | Project window | Source documents | load request for every language file | chiama | src/window.js:431 | document_javascript.load() |
| 8 | Sessions folder | Source documents | source file contents | legge | src/Document.js:81 | file_loader.load_async( |
| 9 | Application settings | Workbench application | first-run flag | legge | src/application.js:141 | settings.get_boolean("first-run") |
| 10 | Workbench application | Library window | app.library action when there is no session | attiva | src/application.js:143 | activate_action("library", null) |
| 11 | Demo library | Workbench application | Welcome demo on first run | legge | src/application.js:147 | getDemo("Welcome") |
| 12 | Workbench application | Session manager | Welcome demo to copy into a session | chiama | src/application.js:148 | createSessionFromDemo(demo) |
| 13 | Workbench application | Application settings | first-run set to false | scrive | src/application.js:155 | settings.set_boolean("first-run", false) |

### New project and opening a project folder

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Application actions, Session manager, Sessions folder, Project window, Project folders, Workbench application, Application settings, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application actions | New Project or Open Project menu items and shortcuts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Project window | an empty session or the opened project |
| state change | Application settings | the project added to recent projects |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Application actions | app.new (Ctrl+N) | attiva | src/actions.js:77 | set_accels_for_action("app.new" |
| 2 | Application actions | Session manager | empty session request | chiama | src/actions.js:112 | createSession() |
| 3 | Session manager | Sessions folder | new timestamped session folder | scrive | src/sessions.js:61 | ensureDir(file) |
| 4 | Application actions | Project window | new session | chiama | src/actions.js:113 | Window({ application, session }) |
| 5 | Developer | Application actions | app.open('project') (Ctrl+O) | attiva | src/actions.js:88 | app.open('project') |
| 6 | Project folders | Application actions | folder chosen in the file dialog | legge | src/actions.js:122 | file_dialog.select_folder( |
| 7 | Application actions | Workbench application | open request with the project hint | chiama | src/actions.js:133 | application.open([file], hint) |
| 8 | Workbench application | Session manager | project path to remember | chiama | src/application.js:64 | addToRecentProjects(file.get_path()) |
| 9 | Session manager | Application settings | updated recent-projects list | scrive | src/sessions.js:169 | global_settings.set_strv("recent-projects" |
| 10 | Project folders | Project | project folder | stessa informazione | src/sessions.js:157 | !this.file.get_parent().equal(sessions_dir) |
| 11 | Workbench application | Project window | project session | chiama | src/application.js:65 | Window({ |

### Closing a session and saving it as a project

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Project window, Sessions folder, Save project dialog, Session manager, Project folders, Application settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project window | window close button or Ctrl+W |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project folders | the session saved as a project folder |
| state change | Sessions folder | the session folder deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Project window | window close request | attiva | src/window.js:413 | "close-request" |
| 2 | Project window | Session manager | project path to forget on close | chiama | src/window.js:489 | removeFromRecentProjects(session.file.get_path()) |
| 3 | Session manager | Application settings | recent-projects without the closed project | scrive | src/sessions.js:175 | global_settings.set_strv("recent-projects" |
| 4 | Sessions folder | Project window | edited flag of the session | legge | src/window.js:493 | session.settings.get_boolean("edited") |
| 5 | Project window | Save project dialog | save, discard or cancel prompt | chiama | src/window.js:512 | alert_dialog_save_project |
| 6 | Developer | Save project dialog | project name and chosen folder | attiva | src/window.js:544 | file_dialog.select_folder(window, null) |
| 7 | Project window | Session manager | session and destination folder | chiama | src/window.js:504 | saveSessionAsProject(session, location) |
| 8 | Session manager | Project folders | copy of the session files | scrive | src/sessions.js:99 | await copyDirectory(session.file, destination); |
| 9 | Session manager | Sessions folder | removal of the saved or discarded session | scrive | src/sessions.js:93 | return rmrf(session.file); |

### Source autosave

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Developer, Source documents, Sessions folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Source documents | a code buffer becomes modified |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Sessions folder | the file saved and the session marked as edited |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Source documents | edit in a code view | attiva | src/Document.js:38 | "modified-changed" |
| 2 | Source documents | Sessions folder | source file contents | scrive | src/Document.js:64 | file_saver.save_async( |
| 3 | Source documents | Sessions folder | edited flag in the session keyfile | scrive | src/Document.js:29 | set_boolean("edited", true) |

### Live preview of the user interface and style

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, User interface panel, Source documents, LSP client, Blueprint compiler, Preview panel, Sessions folder, Crash detector, External previewer client, Vala previewer process, Style panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User interface panel | typing in the Blueprint or XML editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Preview panel | the rendered widget tree with the stylesheet applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | User interface panel | Blueprint edit | attiva | src/PanelUI.js:122 | code_view_blueprint.connect("changed", onBlueprint) |
| 2 | User interface panel | Source documents | compile request | chiama | src/PanelUI.js:112 | document_blueprint.compile() |
| 3 | Source documents | LSP client | textDocument/x-blueprint-compile request | chiama | src/langs/blueprint/BlueprintDocument.js:22 | textDocument/x-blueprint-compile |
| 4 | LSP client | Blueprint compiler | JSON-RPC message with Content-Length header | trasferisce | src/lsp/LSPClient.js:266 | this.stdin.write_all_async(buffer |
| 5 | Blueprint compiler | LSP client | compiled GTK Builder XML | trasferisce | src/lsp/LSPClient.js:174 | this.stdout.read_line_async( |
| 6 | User interface panel | Preview panel | updated XML | chiama | src/PanelUI.js:108 | panel.emit("updated") |
| 7 | Sessions folder | Preview panel | safe-mode flag from the session keyfile | legge | src/Previewer/Previewer.js:190 | settings.get_boolean("safe-mode") |
| 8 | Preview panel | Crash detector | UI definition and target object id | attiva | src/Previewer/utils.js:158 | Gio.Subprocess.new(["workbench-crasher", str, object_id] |
| 9 | Preview panel | External previewer client | XML, target id and original id | chiama | src/Previewer/Previewer.js:224 | current.updateXML({ |
| 10 | External previewer client | Vala previewer process | UpdateUi D-Bus call | chiama | src/Previewer/External.js:59 | dbus_proxy.UpdateUiAsync(xml, target_id |
| 11 | Style panel | Preview panel | stylesheet text | legge | src/Previewer/Previewer.js:233 | current.updateCSS(code_view_css.buffer.text) |
| 12 | External previewer client | Vala previewer process | UpdateCss D-Bus call | chiama | src/Previewer/External.js:101 | dbus_proxy.UpdateCssAsync(css) |
| 13 | Vala previewer process | External previewer client | CssParserError signal | trasferisce | src/Previewer/DBusPreviewer.js:86 | proxy.connectSignal("CssParserError" |

### Running JavaScript code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Project window, Source documents, Preview panel, JavaScript runner, Runtime folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project window | Run button or Ctrl+Return with JavaScript selected |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Preview panel | the preview driven by the user's JavaScript |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Project window | win.run (Ctrl+Return) | attiva | src/window.js:380 | set_accels_for_action("win.run" |
| 2 | Project window | Source documents | format request before the run | chiama | src/window.js:283 | await formatCode(); |
| 3 | Project window | Preview panel | UI refresh before the code runs | chiama | src/window.js:312 | await previewer.update(true); |
| 4 | Project window | JavaScript runner | JavaScript source text | chiama | src/window.js:316 | builder_javascript.run(text) |
| 5 | JavaScript runner | Runtime folder | timestamped module file | scrive | src/langs/javascript/Builder.js:14 | file_javascript.replace_contents_async( |
| 6 | Runtime folder | JavaScript runner | ES module imported in the Workbench process | legge | src/langs/javascript/Builder.js:24 | await import( |
| 7 | Project window | Preview panel | symbols exported by the code for signal handlers | chiama | src/window.js:318 | previewer.setSymbols(symbols) |

### Running TypeScript code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Project window, Extensions dialog, Flatpak sandbox, TypeScript runner, TypeScript compiler, Sessions folder, Runtime folder, Preview panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project window | Run with TypeScript selected |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Preview panel | the preview driven by the compiled TypeScript |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flatpak sandbox | Project window | presence of the TypeScript and Node SDK extensions | legge | src/Extensions/Extensions.js:77 | /usr/lib/sdk/typescript |
| 2 | Project window | Extensions dialog | missing toolchain | attiva | src/window.js:270 | action_extensions.activate(null) |
| 3 | Project window | TypeScript runner | compile request | chiama | src/window.js:361 | compiler_typescript.compile() |
| 4 | TypeScript runner | TypeScript compiler | tsc --project on the session folder | chiama | src/langs/typescript/Compiler.js:13 | tsc_launcher.spawnv( |
| 5 | Sessions folder | TypeScript compiler | main.ts and tsconfig.json | legge | src/langs/typescript/Compiler.js:13 | file.get_path() |
| 6 | TypeScript compiler | Sessions folder | compiled_javascript/main.js | scrive | src/langs/typescript/template/tsconfig.json:8 | "outDir": "compiled_javascript" |
| 7 | Sessions folder | TypeScript runner | compiled JavaScript | legge | src/langs/typescript/Compiler.js:31 | await copy( |
| 8 | TypeScript runner | Runtime folder | copy of the compiled module | scrive | src/langs/typescript/Compiler.js:26 | buildRuntimePath(`workbench-${Date.now()}`) |
| 9 | Runtime folder | TypeScript runner | module imported in the Workbench process | legge | src/langs/typescript/Compiler.js:41 | await import( |
| 10 | Project window | Preview panel | symbols exported by the code | chiama | src/window.js:365 | previewer.setSymbols(symbols) |

### Running Vala code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Project window, Flatpak sandbox, Extensions dialog, Vala runner, Vala compiler, Sessions folder, Preview panel, External previewer client, Vala previewer process, libworkbench |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project window | Run with Vala selected |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Vala previewer process | a separate preview window running the compiled Vala code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flatpak sandbox | Project window | presence of the Vala SDK extension | legge | src/Extensions/Extensions.js:69 | /usr/lib/sdk/vala |
| 2 | Project window | Extensions dialog | missing Vala toolchain | attiva | src/window.js:264 | action_extensions.activate(null) |
| 3 | Project window | Vala runner | compile request | chiama | src/window.js:324 | compiler_vala.compile() |
| 4 | Vala runner | Vala compiler | valac arguments for the session's Vala code | chiama | src/langs/vala/Compiler.js:25 | valac_launcher.spawnv([ |
| 5 | Vala compiler | Sessions folder | libworkbenchcode.so | scrive | src/langs/vala/Compiler.js:8 | libworkbenchcode.so |
| 6 | Project window | Preview panel | switch to the external Vala previewer | chiama | src/window.js:326 | previewer.useExternal("vala") |
| 7 | Preview panel | External previewer client | external previewer selection | chiama | src/Previewer/Previewer.js:241 | setPreviewer(external, language) |
| 8 | Vala runner | External previewer client | proxy request for the vala previewer | chiama | src/langs/vala/Compiler.js:51 | dbus_previewer.getProxy("vala") |
| 9 | External previewer client | Vala previewer process | workbench-previewer-module started with the D-Bus address | attiva | src/Previewer/DBusPreviewer.js:42 | [executable_name, server.get_client_address()] |
| 10 | Vala runner | Vala previewer process | Run D-Bus call with the module path and session URI | chiama | src/langs/vala/Compiler.js:52 | proxy.RunAsync(module_file.get_path(), session.file.get_uri()) |
| 11 | Sessions folder | Vala previewer process | compiled module loaded with GModule | legge | src/Previewer/previewer.vala:140 | Module.open (filename, ModuleFlags.LAZY) |
| 12 | Vala previewer process | libworkbench | PreviewWindow widget | usa | src/Previewer/previewer.vala:22 | new Workbench.PreviewWindow () |
| 13 | External previewer client | Vala previewer process | OpenWindow D-Bus call with the preview size | chiama | src/Previewer/External.js:33 | dbus_proxy.OpenWindowAsync( |

### Running Rust code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Project window, Flatpak sandbox, Permissions dialog, Rust runner, Sessions folder, Cargo, crates.io, Rust build cache, External previewer client, Vala previewer process |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project window | Run with Rust selected |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Vala previewer process | a preview window running the compiled Rust code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flatpak sandbox | Project window | network share in the instance permissions | legge | src/Permissions/Permissions.js:67 | get_string_list("Context", "shared") |
| 2 | Project window | Permissions dialog | missing network permission | attiva | src/window.js:337 | showPermissionsDialog({ window }) |
| 3 | Project window | Rust runner | compile request | chiama | src/window.js:339 | compiler_rust.compile() |
| 4 | Rust runner | Sessions folder | lib.rs and workbench.rs from the template | scrive | src/langs/rust/Compiler.js:19 | installRustLibraries(file) |
| 5 | Rust runner | Cargo | cargo build of the session crate | chiama | src/langs/rust/Compiler.js:32 | cargo_launcher.spawnv([ |
| 6 | crates.io | Cargo | locked crate sources | trasferisce | src/langs/rust/template/Cargo.lock:8 | registry+https://github.com/rust-lang/crates.io-index |
| 7 | Cargo | Rust build cache | libdemo.so and build artefacts | scrive | src/langs/rust/Compiler.js:10 | rust_build_cache |
| 8 | Rust runner | External previewer client | proxy request for the vala previewer | chiama | src/langs/rust/Compiler.js:48 | dbus_previewer.getProxy("vala") |
| 9 | Rust runner | Vala previewer process | Run D-Bus call with the shared library path | chiama | src/langs/rust/Compiler.js:50 | proxy.RunAsync(sharedLibrary |
| 10 | Rust build cache | Vala previewer process | compiled cdylib loaded with GModule | legge | src/Previewer/previewer.vala:140 | Module.open (filename, ModuleFlags.LAZY) |

### Running Python code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Project window, Python runner, External previewer client, Python previewer process, Sessions folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project window | Run with Python selected |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Python previewer process | a preview window running the user's Python code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Project window | Python runner | run request | chiama | src/window.js:351 | builder_python.run() |
| 2 | Python runner | External previewer client | proxy request for the python previewer | chiama | src/langs/python/Builder.js:6 | dbus_previewer.getProxy("python") |
| 3 | External previewer client | Python previewer process | workbench-python-previewer started with the D-Bus address | attiva | src/Previewer/DBusPreviewer.js:35 | "workbench-python-previewer" |
| 4 | Python runner | Python previewer process | Run D-Bus call with the session path and URI | chiama | src/langs/python/Builder.js:7 | proxy.RunAsync(session.file.get_path(), session.file.get_uri()) |
| 5 | Sessions folder | Python previewer process | main.py imported as a module | legge | src/langs/python/python-previewer.py:177 | spec.loader.exec_module(module) |

### Formatting code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Project window, Source documents, LSP client, Biome JS, Blueprint compiler, GTK CSS language server, Python LSP server, rust-analyzer, Vala language server, TypeScript language server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project window | Format action or shortcut, and the format step of every run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Source documents | buffers rewritten with the formatter's edits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Project window | win.format (Ctrl+Shift+Return) | attiva | src/window.js:389 | set_accels_for_action("win.format" |
| 2 | Project window | Source documents | format request for the visible documents | chiama | src/window.js:252 | document.format() |
| 3 | Source documents | LSP client | textDocument/formatting request | chiama | src/langs/javascript/JavaScriptDocument.js:16 | "textDocument/formatting" |
| 4 | LSP client | Biome JS | formatting request for JavaScript | trasferisce | src/lsp/LSPClient.js:266 | write_all_async(buffer |
| 5 | LSP client | Blueprint compiler | formatting request for Blueprint | trasferisce | src/langs/blueprint/BlueprintDocument.js:41 | "textDocument/formatting" |
| 6 | LSP client | GTK CSS language server | formatting request for CSS | trasferisce | src/lsp/LSPClient.js:266 | write_all_async(buffer |
| 7 | LSP client | Python LSP server | formatting request for Python | trasferisce | src/lsp/LSPClient.js:266 | write_all_async(buffer |
| 8 | LSP client | rust-analyzer | formatting request for Rust | trasferisce | src/lsp/LSPClient.js:266 | write_all_async(buffer |
| 9 | LSP client | Vala language server | formatting request for Vala | trasferisce | src/lsp/LSPClient.js:266 | write_all_async(buffer |
| 10 | LSP client | TypeScript language server | formatting request for TypeScript | trasferisce | src/lsp/LSPClient.js:266 | write_all_async(buffer |
| 11 | LSP client | Source documents | text edits applied to the buffer | trasferisce | src/lsp/LSPClient.js:238 | this.emit(`result::${message.id}`, message.result) |

### Diagnostics while editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Source documents, LSP client, Code panel, Biome JS, Blueprint compiler, GTK CSS language server, Python LSP server, rust-analyzer, Vala language server, TypeScript language server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Source documents | a code buffer changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Code panel | underlined diagnostics in the editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Source documents | LSP client | language client for the document's language | chiama | src/langs/javascript/javascript.js:9 | createLSPClient({ |
| 2 | LSP client | Biome JS | biome lsp-proxy subprocess | attiva | src/common.js:50 | "biome", |
| 3 | LSP client | Blueprint compiler | blueprint-compiler lsp subprocess | attiva | src/common.js:24 | ["blueprint-compiler", "lsp"] |
| 4 | LSP client | GTK CSS language server | gtkcsslanguageserver subprocess | attiva | src/common.js:68 | ["gtkcsslanguageserver"] |
| 5 | LSP client | Python LSP server | pylsp subprocess and ruff configuration | attiva | src/langs/python/python.js:13 | workspace/didChangeConfiguration |
| 6 | LSP client | rust-analyzer | rust-analyzer subprocess | attiva | src/common.js:98 | ["rust-analyzer"] |
| 7 | LSP client | Vala language server | vala-language-server subprocess | attiva | src/common.js:83 | ["vala-language-server"] |
| 8 | LSP client | TypeScript language server | typescript-language-server subprocess | attiva | src/common.js:128 | ["typescript-language-server", "--stdio"] |
| 9 | Developer | Source documents | edited buffer | attiva | src/langs/javascript/javascript.js:30 | lspc.didChange() |
| 10 | Source documents | LSP client | textDocument/didChange with the full text | trasferisce | src/lsp/LSPClient.js:131 | textDocument/didChange |
| 11 | Biome JS | LSP client | textDocument/publishDiagnostics notification | trasferisce | src/lsp/LSPClient.js:245 | notification::${message.method} |
| 12 | Python LSP server | LSP client | textDocument/publishDiagnostics notification | trasferisce | src/langs/python/python.js:20 | notification::textDocument/publishDiagnostics |
| 13 | LSP client | Code panel | diagnostics shown in the code view | trasferisce | src/langs/javascript/javascript.js:22 | code_view.handleDiagnostics(params.diagnostics) |

### Taking a screenshot of the preview

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Preview panel, External previewer client, Vala previewer process, Screenshots folder, Screenshot, Linux desktop, Application actions, XDG Desktop Portal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Preview panel | Screenshot button of the preview |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Screenshots folder | a new PNG file |
| shown value | Linux desktop | the image on the clipboard and a notification |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Preview panel | screenshot button click | attiva | src/Previewer/Previewer.js:302 | builder.get_object("button_screenshot") |
| 2 | Preview panel | External previewer client | screenshot request with the target path | chiama | src/Previewer/Previewer.js:463 | current.screenshot({ window, path: file.get_path() }) |
| 3 | External previewer client | Vala previewer process | Screenshot D-Bus call | chiama | src/Previewer/External.js:107 | dbus_proxy.ScreenshotAsync(path) |
| 4 | Vala previewer process | Screenshots folder | PNG of the preview window | scrive | src/Previewer/previewer.vala:38 | public bool screenshot (string path) |
| 5 | Preview panel | Screenshots folder | PNG of the in-process preview | scrive | src/Previewer/Internal.js:295 | texture.save_to_png(path) |
| 6 | Screenshots folder | Screenshot | dated PNG file | stessa informazione | src/Previewer/Previewer.js:459 | getNowForFilename()}.png |
| 7 | Screenshots folder | Preview panel | PNG loaded as a texture | legge | src/Previewer/Previewer.js:466 | Gdk.Texture.new_from_file(file) |
| 8 | Preview panel | Linux desktop | image on the clipboard and a notification | trasferisce | src/Previewer/Previewer.js:485 | application.send_notification(null, notification) |
| 9 | Linux desktop | Application actions | app.show-screenshot from the notification | attiva | src/Previewer/Previewer.js:477 | app.show-screenshot |
| 10 | Application actions | XDG Desktop Portal | open the folder of the screenshot | chiama | src/actions.js:103 | portal.open_directory( |

### Toolchain and permission checks

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Developer, Extensions dialog, Permissions dialog, Flatpak sandbox, Application settings, Demo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Extensions dialog | Extensions menu item, or a run that needs a missing toolchain or permission |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Permissions dialog | the toolchains available and the command that grants missing permissions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flatpak sandbox | Extensions dialog | presence of the rust-stable and LLVM SDK extensions | legge | src/Extensions/Extensions.js:61 | /usr/lib/sdk/rust-stable |
| 2 | Flatpak sandbox | Extensions dialog | presence of the Vala SDK extension | legge | src/Extensions/Extensions.js:69 | /usr/lib/sdk/vala |
| 3 | Application settings | Extensions dialog | typescript switch | legge | src/Extensions/Extensions.js:89 | settings.get_boolean("typescript") |
| 4 | Flatpak sandbox | Permissions dialog | instance permissions from /.flatpak-info | legge | src/flatpak.js:8 | flatpak_info.load_from_file("/.flatpak-info" |
| 5 | Demo | Permissions dialog | flatpak-finish-args the demo needs | legge | src/Permissions/Permissions.js:72 | demo["flatpak-finish-args"] |
| 6 | Permissions dialog | Developer | flatpak override command to run | trasferisce | src/Permissions/Permissions.js:34 | flatpak override --user --share=network |

### Launching the GTK platform tools

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Application actions, GTK demo programs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application actions | Platform Tools menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | GTK demo programs | GTK Demo, Adwaita Demo or the Widget Factory window |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Application actions | platform_tools action with a tool name | attiva | src/actions.js:49 | action_platform_tools.connect("activate" |
| 2 | Application actions | GTK demo programs | allowed program name | attiva | src/actions.js:59 | GLib.spawn_command_line_async( |

### Colour scheme preference

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Developer, Application actions, Application settings, Workbench application, Project window, GTK settings file, External previewer client, Vala previewer process |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application actions | colour scheme selector in the main menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application settings | the stored colour scheme |
| shown value | Project window | light or dark styling in Workbench and its previews |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Application actions | colour scheme choice | attiva | src/actions.js:66 | settings.create_action("color-scheme") |
| 2 | Application actions | Application settings | color-scheme value | scrive | src/actions.js:66 | settings.create_action("color-scheme") |
| 3 | Application settings | Workbench application | color-scheme value | legge | src/application.js:118 | settings.get_int("color-scheme") |
| 4 | Project window | GTK settings file | gtk-application-prefer-dark-theme | scrive | src/window.js:478 | settings.save_to_file(settings_path) |
| 5 | External previewer client | Vala previewer process | ColorScheme D-Bus property | scrive | src/Previewer/External.js:84 | dbus_proxy.ColorScheme = style_manager.color_scheme |

### Console log capture

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Workbench application, Runtime folder, Console panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Workbench application | the workbench launcher wrapping the app in script |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Console panel | console.log and GLib messages of the app and of user code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workbench application | Runtime folder | terminal transcript of the app's output via script(1) | scrive | src/meson.build:10 | script --flush --quiet --return $XDG_RUNTIME_DIR/$FLATPAK_ID/typescript |
| 2 | Runtime folder | Console panel | log file followed with tail | legge | src/TermConsole.js:29 | buildRuntimePath("typescript") |

### Biome server lifecycle

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Workbench application, Biome JS, LSP client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Workbench application | application startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Biome JS | a Biome server running for the life of the app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workbench application | Biome JS | biome __run_server with the config path | attiva | src/application.js:82 | proc_biome = subprocess_launcher.spawnv([ |
| 2 | LSP client | Biome JS | biome lsp-proxy connecting to the running server | attiva | src/common.js:50 | "biome", |
| 3 | Workbench application | Biome JS | forced exit at shutdown | chiama | src/application.js:99 | proc_biome?.force_exit() |

### Session icon resource build

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Project window, Session manager, Sessions folder, GLib resource compiler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project window | opening a session or pressing Run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session manager | the session's custom icons usable by name in the preview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Project window | Session manager | session load on open and before each run | chiama | src/window.js:425 | await session.load(window); |
| 2 | Sessions folder | Session manager | files of the icons folder | legge | src/sessions.js:183 | dir.enumerate_children_async( |
| 3 | Session manager | Sessions folder | icons.gresource.xml | scrive | src/sessions.js:222 | file_xml.replace_contents( |
| 4 | Session manager | GLib resource compiler | glib-compile-resources command line | chiama | src/sessions.js:230 | GLib.spawn_command_line_sync( |
| 5 | GLib resource compiler | Sessions folder | icons.gresource | scrive | src/sessions.js:231 | --target= |
| 6 | Sessions folder | Session manager | compiled icon resource registered in the icon theme | legge | src/sessions.js:134 | Gio.resource_load(resource_icons_file.get_path()) |

### Library index generation at install

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, dati |
| nodes | Flatpak manifests, Library index installer, Demo library, Flatpak sandbox |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Library index installer | meson install inside a Flatpak build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Demo library | the installed demos and their index |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flatpak manifests | Library index installer | meson install of the Workbench module | attiva | src/meson.build:12 | meson.add_install_script('../build-aux/library.js', pkgdatadir) |
| 2 | Demo library | Library index installer | demos/src folders and their main.json | legge | build-aux/library.js:56 | get_child("main.json").load_contents(null) |
| 3 | Flatpak sandbox | Library index installer | runtime version for demo compatibility | legge | build-aux/library.js:230 | "/.flatpak-info" |
| 4 | Library index installer | Demo library | copied demo files | scrive | build-aux/library.js:88 | await copyDemo( |
| 5 | Library index installer | Demo library | demos/index.json | scrive | build-aux/library.js:108 | replace_contents_async( |

### CI build, tests and demo check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Makefile tasks, Flathub, troll, npm registry, Flatpak manifests, Unit tests, Workbench CLI, Demo library, LSP client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request to main or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Github Actions | pass or fail of build, unit tests, lint and the demo checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Makefile tasks | make ci on a pull request | attiva | .github/workflows/CI.yaml:58 | make FLATPAK_ARGS=--user ci |
| 2 | Makefile tasks | Flathub | GNOME SDK, Flatpak builder and SDK extensions | chiama | Makefile:9 | install --or-update --noninteractive flathub |
| 3 | troll | Makefile tasks | submodule checkout | trasferisce | Makefile:13 | git submodule update --init |
| 4 | npm registry | Makefile tasks | devDependencies | trasferisce | Makefile:14 | npm install --no-fund |
| 5 | Makefile tasks | Flatpak manifests | foundry build of the Devel manifest | usa | Makefile:21 | foundry build build-aux/re.sonny.Workbench.Devel.json |
| 6 | Makefile tasks | Unit tests | gjs run of test/*.test.js | attiva | Makefile:49 | $(ROOT)/test/*.test.js |
| 7 | Makefile tasks | Workbench CLI | workbench-cli ci over every demo folder | attiva | Makefile:75 | re.sonny.Workbench.Devel ci $(ROOT)/demos/src/* |
| 8 | Demo library | Workbench CLI | demo main.json for runtime compatibility | legge | src/cli/main.js:225 | file.get_child("main.json").load_contents(null) |
| 9 | Workbench CLI | LSP client | one language client per language | chiama | src/cli/main.js:113 | createLSPClient({ |
| 10 | Demo library | Workbench CLI | demo JavaScript imported to check it runs | legge | src/cli/javascript.js:48 | await import(`file://${file.get_path()}`) |

### Nightly Flatpak publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Flatpak manifests, GNOME nightly Flatpak repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to main or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GNOME nightly Flatpak repository | a new nightly build published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Flatpak manifests | flatpak-builder build of the Devel manifest | usa | .github/workflows/deploy.yaml:24 | manifest-path: build-aux/re.sonny.Workbench.Devel.json |
| 2 | Github Actions | GNOME nightly Flatpak repository | re.sonny.Workbench.Devel bundle | trasferisce | .github/workflows/deploy.yaml:27 | flat-manager@v6 |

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
| meson-project | . | meson.build |
| npm-package | . | package.json |
| meson-target | src/Previewer | src/Previewer/meson.build |
| meson-target | src/libworkbench | src/libworkbench/meson.build |
| cargo-crate | src/langs/rust/template | src/langs/rust/template/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Workbench | module | app | desktop | yes | . | meson | meson.build |  | javascript, vala, c, python, rust, blueprint, css, xml, meson, shell, makefile, json | `[{"tool": "meson", "version": ">= 1.0.0", "declared_in": "meson.build:5"}, {"tool": "org.gnome.Sdk", "version": "51", "declared_in": "build-aux/re.sonny.Workbench.Devel.json:5"}, {"tool": "org.gnome.Sdk", "version": "51", "declared_in": "build-aux/re.sonny.Workbench.json:5"}, {"tool": "org.gnome.Sdk", "version": "51", "declared_in": "Makefile:9"}, {"tool": "node", "version": "26", "declared_in": "build-aux/re.sonny.Workbench.Devel.json:11"}, {"tool": "llvm", "version": "22", "declared_in": "build-aux/re.sonny.Workbench.Devel.json:10"}, {"tool": "rust", "version": "stable", "declared_in": "build-aux/re.sonny.Workbench.Devel.json:9"}]` | gjs, gtk4, libadwaita, gtksourceview-5, vte, libportal, webkitgtk-6.0, libshumate, libspelling, gom, glycin, blueprint, gsettings, d-bus, vala, pygobject, lsp, biome, gjspack, meson, flatpak, foundry, flatpak-builder, github.actions, flat-manager | GJS GTK4/libadwaita playground for prototyping GNOME user interfaces and code in several languages, with a library of demos and a command line for checking them. |
|  | support | tooling |  | no | . | npm | package.json | package-lock.json | javascript | `[{"tool": "node", "version": "26", "declared_in": ".github/workflows/CI.yaml:54"}]` | eslint, prettier, babel, rollup, husky, lint-staged, postcss, ltx | Root npm manifest of the repository's development tools: ESLint, Prettier, Husky hooks and the Rollup bundling of the vendored libraries in src/lib. |
| workbench-previewer-module | module | app | desktop | yes | src/Previewer | meson | src/Previewer/meson.build |  | vala, xml |  | vala, gtk4, libadwaita, gtksourceview-5, gmodule, glycin, libshumate, webkitgtk-6.0, d-bus | Vala previewer process that Workbench drives over D-Bus to show the preview window of Vala and Rust sessions. |
| workbench-crasher | module | cli |  | yes | src/Previewer | meson | src/Previewer/meson.build |  | vala |  | vala, gtk4, libadwaita | Vala helper that builds a UI definition in a throwaway process so the previewer can detect whether it crashes. |
| workbench-0 | module | library |  | no | src/libworkbench | meson | src/libworkbench/meson.build |  | c, blueprint, xml |  | gtk4, libadwaita, gtksourceview-5, gobject-introspection, vapigen, blueprint, gresource | C shared library libworkbench, with GObject introspection and VAPI, of widgets and helpers used by the app and the previewer. |
| demo | module | plugin |  | no | src/langs/rust/template | cargo | src/langs/rust/template/Cargo.toml | src/langs/rust/template/Cargo.lock | rust | `[{"tool": "rust", "version": "2021 edition", "declared_in": "src/langs/rust/template/Cargo.toml"}]` | gtk4-rs, libadwaita-rs, ashpd, soup3, webkit6, libshumate, cdylib | Rust cdylib template of a Rust session, built with cargo and loaded at run time by the Vala previewer. |

## 7. Edges between modules

| kind | from | to | at | note | via |
| --- | --- | --- | --- | --- | --- |
| dependency | workbench-previewer-module | workbench-0 | src/Previewer/meson.build:6 | The Vala previewer links libworkbench and uses its VAPI. | link |
| dependency | Workbench | workbench-0 | src/widgets/CodeView.js:13 | The GJS app imports libworkbench through GObject introspection (gi://Workbench). | gi_import |
| launches | Workbench | workbench-previewer-module | src/Previewer/DBusPreviewer.js:32 | Started with the address of a private D-Bus server, then driven through re.sonny.Workbench.previewer_module. | process_spawn |
| launches | Workbench | workbench-crasher | src/Previewer/utils.js:158 | Run in safe mode to check that a UI definition does not crash. | process_spawn |
| embeds | Workbench | demo | src/langs/rust/rust.js:43 | Cargo.toml and Cargo.lock of the template are copied into a Rust session, then built with cargo. | template_copy |

## 8. External services and projects

| name | type | declared_in | used_by | registry | url |
| --- | --- | --- | --- | --- | --- |
| Blueprint compiler | servizio o API | src/common.js:24, src/libworkbench/meson.build:123, build-aux/re.sonny.Workbench.Devel.json:4 | src/lsp/LSPClient.js, src/langs/blueprint/BlueprintDocument.js |  |  |
|  | servizio o API | src/common.js:50, src/application.js:83, build-aux/re.sonny.Workbench.Devel.json:41 | src/lsp/LSPClient.js, src/application.js | biomejs |  |
| GTK CSS language server | servizio o API | src/common.js:68, build-aux/re.sonny.Workbench.Devel.json:46 | src/lsp/LSPClient.js |  |  |
| Vala language server | servizio o API | src/common.js:83, build-aux/re.sonny.Workbench.Devel.json:8 | src/lsp/LSPClient.js |  |  |
| rust-analyzer | servizio o API | src/common.js:98, build-aux/re.sonny.Workbench.Devel.json:9 | src/lsp/LSPClient.js |  |  |
| Python LSP server | servizio o API | src/common.js:113, build-aux/re.sonny.Workbench.Devel.json:47 | src/lsp/LSPClient.js, src/langs/python/python.js |  |  |
| TypeScript language server | servizio o API | src/common.js:128, build-aux/re.sonny.Workbench.Devel.json:12 | src/lsp/LSPClient.js |  |  |
| Vala compiler | altro | src/langs/vala/Compiler.js:26, build-aux/re.sonny.Workbench.Devel.json:8 | src/langs/vala/Compiler.js |  |  |
| Cargo | altro | src/langs/rust/Compiler.js:33, build-aux/re.sonny.Workbench.Devel.json:9 | src/langs/rust/Compiler.js |  |  |
|  | servizio o API | src/langs/rust/template/Cargo.lock:8 | src/langs/rust/Compiler.js | crates-io |  |
| TypeScript compiler | altro | src/langs/typescript/Compiler.js:13, build-aux/re.sonny.Workbench.Devel.json:12 | src/langs/typescript/Compiler.js |  |  |
| GLib resource compiler | altro | src/sessions.js:231 | src/sessions.js |  |  |
| GTK demo programs | altro | src/actions.js:53 | src/actions.js |  |  |
| XDG Desktop Portal | servizio o API | src/util.js:8 | src/actions.js, src/bin.js |  |  |
|  | servizio o API | .github/workflows/CI.yaml, .github/workflows/deploy.yaml | .github/workflows/CI.yaml, .github/workflows/deploy.yaml | github.actions |  |
| Flathub | servizio o API | Makefile:8 | Makefile |  | https://dl.flathub.org/repo/flathub.flatpakrepo |
| GNOME nightly Flatpak repository | servizio o API | .github/workflows/deploy.yaml:31 | .github/workflows/deploy.yaml |  | https://flat-manager.gnome.org/ |
|  | servizio o API | package.json, package-lock.json | Makefile | npm |  |

## 9. Entry points

### main

| module | symbol | at |
| --- | --- | --- |
| Workbench | src/main.js::main | src/main.js:11 |
| Workbench | src/cli/main.js::main | src/cli/main.js:30 |
| Workbench | src/langs/python/python-previewer.py | src/langs/python/python-previewer.py:317 |
| Workbench | src/langs/css/prettier.js | src/langs/css/prettier.js:1 |
| Workbench | build-aux/library.js | build-aux/library.js:1 |
| workbench-previewer-module | src/Previewer/previewer.vala::main | src/Previewer/previewer.vala:231 |
| workbench-crasher | src/Previewer/crasher.vala::main | src/Previewer/crasher.vala:1 |

### cli

| module | command | role | handler | at |
| --- | --- | --- | --- | --- |
| Workbench | workbench | desktop launch of the app (desktop entry and D-Bus activation) | src/main.js::main | data/app.desktop:5 |
| Workbench | workbench --gapplication-service | D-Bus activated service start | src/main.js::main | data/app.service:3 |
| Workbench | workbench-cli ci <demo folders> | check and run every file of each demo | src/cli/main.js::ci | src/cli/main.js:33 |
| Workbench | workbench-cli lint <language> <files> | print language server diagnostics | src/cli/lint.js::lint | src/cli/main.js:80 |
| Workbench | workbench-cli check <language> <files> | fail on language server diagnostics | src/cli/lint.js::lint | src/cli/main.js:83 |
| Workbench | workbench-cli format <language> <files> | format files with the language server | src/cli/format.js::format | src/cli/main.js:86 |

### ipc

| module | method | declared_in | transport | handler | at |
| --- | --- | --- | --- | --- | --- |
| workbench-previewer-module | UpdateUi | src/Previewer/previewer.xml:3 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module) | src/Previewer/previewer.vala::update_ui | src/Previewer/previewer.vala:69 |
| workbench-previewer-module | UpdateCss | src/Previewer/previewer.xml:8 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module) | src/Previewer/previewer.vala::update_css | src/Previewer/previewer.vala:119 |
| workbench-previewer-module | Run | src/Previewer/previewer.xml:11 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module) | src/Previewer/previewer.vala::run | src/Previewer/previewer.vala:135 |
| workbench-previewer-module | CloseWindow | src/Previewer/previewer.xml:15 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module) | src/Previewer/previewer.vala::close_window | src/Previewer/previewer.vala:186 |
| workbench-previewer-module | OpenWindow | src/Previewer/previewer.xml:17 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module) | src/Previewer/previewer.vala::open_window | src/Previewer/previewer.vala:193 |
| workbench-previewer-module | Screenshot | src/Previewer/previewer.xml:21 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module) | src/Previewer/previewer.vala::screenshot | src/Previewer/previewer.vala:38 |
| workbench-previewer-module | EnableInspector | src/Previewer/previewer.xml:25 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module) | src/Previewer/previewer.vala::enable_inspector | src/Previewer/previewer.vala:200 |
| Workbench | Run | src/Previewer/previewer.xml:11 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module), Python implementation | src/langs/python/python-previewer.py::run | src/langs/python/python-previewer.py:159 |
| Workbench | UpdateUi | src/Previewer/previewer.xml:3 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module), Python implementation | src/langs/python/python-previewer.py::update_ui | src/langs/python/python-previewer.py:101 |
| Workbench | UpdateCss | src/Previewer/previewer.xml:8 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module), Python implementation | src/langs/python/python-previewer.py::update_css | src/langs/python/python-previewer.py:146 |
| Workbench | CloseWindow | src/Previewer/previewer.xml:15 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module), Python implementation | src/langs/python/python-previewer.py::close_window | src/langs/python/python-previewer.py:193 |
| Workbench | OpenWindow | src/Previewer/previewer.xml:17 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module), Python implementation | src/langs/python/python-previewer.py::open_window | src/langs/python/python-previewer.py:198 |
| Workbench | Screenshot | src/Previewer/previewer.xml:21 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module), Python implementation | src/langs/python/python-previewer.py::screenshot | src/langs/python/python-previewer.py:204 |
| Workbench | EnableInspector | src/Previewer/previewer.xml:25 | peer-to-peer D-Bus (re.sonny.Workbench.previewer_module), Python implementation | src/langs/python/python-previewer.py::enable_inspector | src/langs/python/python-previewer.py:227 |

### screen

| name | module | title | at |
| --- | --- | --- | --- |
| Library window | Workbench | Workbench — Library | src/Library/Library.blp:7 |
| Project window | Workbench | session or project name | src/window.blp:5 |
| Extensions dialog | Workbench | Extensions | src/Extensions/Extensions.blp:7 |
| Permissions dialog | Workbench | Permissions | src/Permissions/Permissions.js:23 |
| Save project dialog | Workbench | Save Project? | src/window.blp:747 |

### event

| name | kind | module | handler | at |
| --- | --- | --- | --- | --- |
| app.library (Ctrl+Shift+O) | action | Workbench | src/Library/Library.js::Library | src/Library/Library.js:169 |
| app.new (Ctrl+N) | action | Workbench | src/actions.js::newProject | src/actions.js:77 |
| app.open('project') (Ctrl+O) | action | Workbench | src/actions.js::open | src/actions.js:88 |
| app.platform_tools | action | Workbench | src/actions.js::Actions | src/actions.js:46 |
| app.show-screenshot | action | Workbench | src/actions.js::showScreenshot | src/actions.js:91 |
| app.color-scheme | action | Workbench | src/actions.js::Actions | src/actions.js:66 |
| win.run (Ctrl+Return) | action | Workbench | src/window.js::runCode | src/window.js:380 |
| win.format (Ctrl+Shift+Return) | action | Workbench | src/window.js::formatCode | src/window.js:389 |
| open with the project hint | gapplication_open | Workbench | src/application.js | src/application.js:58 |

### test

| name | module | at |
| --- | --- | --- |
| GJS unit tests run with troll tst | Workbench | Makefile:49 |
| Validate desktop file (meson test) | Workbench | data/meson.build:9 |
| Validate appstream file (meson test) | Workbench | data/meson.build:28 |
| Validate schema file (meson test) | Workbench | data/meson.build:42 |

## 10. Routes and their callers

| module | method | path | caller | handler | through |
| --- | --- | --- | --- | --- | --- |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.UpdateUi | src/Previewer/External.js:59 | src/Previewer/previewer.vala::update_ui | src/Previewer/DBusPreviewer.js:82 |
| Workbench | RPC | re.sonny.Workbench.previewer_module.UpdateUi | src/Previewer/External.js:59 | src/langs/python/python-previewer.py::update_ui | src/Previewer/DBusPreviewer.js:82 |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.UpdateCss | src/Previewer/External.js:101 | src/Previewer/previewer.vala::update_css | src/Previewer/DBusPreviewer.js:82 |
| Workbench | RPC | re.sonny.Workbench.previewer_module.UpdateCss | src/Previewer/External.js:101 | src/langs/python/python-previewer.py::update_css | src/Previewer/DBusPreviewer.js:82 |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.Run | src/langs/vala/Compiler.js:52 | src/Previewer/previewer.vala::run | src/Previewer/DBusPreviewer.js:82 |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.Run | src/langs/rust/Compiler.js:50 | src/Previewer/previewer.vala::run | src/Previewer/DBusPreviewer.js:82 |
| Workbench | RPC | re.sonny.Workbench.previewer_module.Run | src/langs/python/Builder.js:7 | src/langs/python/python-previewer.py::run | src/Previewer/DBusPreviewer.js:82 |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.OpenWindow | src/Previewer/External.js:33 | src/Previewer/previewer.vala::open_window | src/Previewer/DBusPreviewer.js:82 |
| Workbench | RPC | re.sonny.Workbench.previewer_module.OpenWindow | src/Previewer/External.js:33 | src/langs/python/python-previewer.py::open_window | src/Previewer/DBusPreviewer.js:82 |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.CloseWindow | src/Previewer/External.js:41 | src/Previewer/previewer.vala::close_window | src/Previewer/DBusPreviewer.js:82 |
| Workbench | RPC | re.sonny.Workbench.previewer_module.CloseWindow | src/Previewer/External.js:41 | src/langs/python/python-previewer.py::close_window | src/Previewer/DBusPreviewer.js:82 |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.Screenshot | src/Previewer/External.js:107 | src/Previewer/previewer.vala::screenshot | src/Previewer/DBusPreviewer.js:82 |
| Workbench | RPC | re.sonny.Workbench.previewer_module.Screenshot | src/Previewer/External.js:107 | src/langs/python/python-previewer.py::screenshot | src/Previewer/DBusPreviewer.js:82 |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.EnableInspector | src/Previewer/External.js:67 | src/Previewer/previewer.vala::enable_inspector | src/Previewer/DBusPreviewer.js:82 |
| Workbench | RPC | re.sonny.Workbench.previewer_module.EnableInspector | src/Previewer/External.js:67 | src/langs/python/python-previewer.py::enable_inspector | src/Previewer/DBusPreviewer.js:82 |
| workbench-previewer-module | RPC | re.sonny.Workbench.previewer_module.EnableInspector | src/Previewer/External.js:75 | src/Previewer/previewer.vala::enable_inspector | src/Previewer/DBusPreviewer.js:82 |
| Workbench | RPC | re.sonny.Workbench.previewer_module.EnableInspector | src/Previewer/External.js:75 | src/langs/python/python-previewer.py::enable_inspector | src/Previewer/DBusPreviewer.js:82 |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| SPAWN | blueprint-compiler lsp | Blueprint compiler | language server for Blueprint; also answers textDocument/x-blueprint-compile and x-blueprint/decompile | src/lsp/LSPClient.js:152 | src/langs/blueprint/BlueprintDocument.js:22, src/langs/blueprint/BlueprintDocument.js:34 |
| SPAWN | biome __run_server --config-path <pkgdatadir> | biomejs | Biome daemon started at application startup and force-exited at shutdown | src/application.js:82 | src/application.js:99 |
| SPAWN | biome lsp-proxy | biomejs | JavaScript language server proxy to the Biome daemon | src/lsp/LSPClient.js:152 | src/common.js:50 |
| SPAWN | gtkcsslanguageserver | GTK CSS language server | CSS language server | src/lsp/LSPClient.js:152 | src/common.js:68 |
| SPAWN | vala-language-server | Vala language server | Vala language server | src/lsp/LSPClient.js:152 | src/common.js:83 |
| SPAWN | rust-analyzer | rust-analyzer | Rust language server | src/lsp/LSPClient.js:152 | src/common.js:98 |
| SPAWN | pylsp -v | Python LSP server | Python language server configured with the bundled ruff | src/lsp/LSPClient.js:152 | src/common.js:113, src/langs/python/python.js:13 |
| SPAWN | typescript-language-server --stdio | TypeScript language server | TypeScript language server | src/lsp/LSPClient.js:152 | src/common.js:128 |
| SPAWN | valac | Vala compiler | compiles the session's Vala code into libworkbenchcode.so | src/langs/vala/Compiler.js:25 | src/window.js:324 |
| SPAWN | cargo build | Cargo | builds the session crate into the Rust build cache | src/langs/rust/Compiler.js:32 | src/window.js:339 |
| SPAWN | tsc --project | TypeScript compiler | compiles the session's TypeScript | src/langs/typescript/Compiler.js:13 | src/window.js:361 |
| SPAWN | glib-compile-resources | GLib resource compiler | packs the session icons into a resource | src/sessions.js:230 | src/sessions.js:131 |
| SPAWN | sh -c /bin/<adwaita-1-demo\|gtk4-demo\|gtk4-widget-factory> | GTK demo programs | launches a GNOME SDK demo program | src/actions.js:59 | src/actions.js:49 |
| D-Bus | OpenURI.OpenDirectory | XDG Desktop Portal | shows a screenshot in the file manager | src/actions.js:103 | src/actions.js:96 |
| GET | https://dl.flathub.org/repo/flathub.flatpakrepo | Flathub | adds the Flathub remote, then installs the SDK, builder and extensions | Makefile:8 | Makefile:9 |
| UPLOAD | https://flat-manager.gnome.org/ | GNOME nightly Flatpak repository | publishes the Devel bundle to the nightly repository with a token secret | .github/workflows/deploy.yaml:27 | .github/workflows/deploy.yaml:20 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| filesystem/demos/index.json | installed demo folders and JSON index under pkgdatadir/demos | src/util.js:91, build-aux/library.js:107 | filesystem | build-aux/library.js:88, build-aux/library.js:108 | src/Library/Library.js:177, src/sessions.js:70 |
| filesystem/sessions | session folders under the user data dir | src/sessions.js:19 | filesystem | src/sessions.js:61, src/sessions.js:73, src/sessions.js:93, src/sessions.js:222, src/Document.js:64, src/langs/rust/Compiler.js:19 | src/sessions.js:28, src/Document.js:81, src/sessions.js:183, src/Previewer/previewer.vala:140, src/langs/python/python-previewer.py:177 |
| filesystem/session-settings | GSettings keyfile backend per session (schema re.sonny.Workbench.Session) | src/sessions.js:113, data/app.gschema.xml | filesystem | src/sessions.js:76, src/Document.js:29, src/Library/Library.js:194 | src/window.js:493, src/Previewer/Previewer.js:190, src/sessions.js:161 |
| filesystem/projects | user-chosen project folders | src/sessions.js:96 | filesystem | src/sessions.js:99 | src/actions.js:122, src/sessions.js:44 |
| gsettings/re.sonny.Workbench | GSettings schema of the application | src/util.js:10, data/app.gschema.xml | altro | src/sessions.js:169, src/sessions.js:175, src/application.js:155, src/Library/Library.js:195, src/actions.js:66 | src/sessions.js:42, src/application.js:118, src/application.js:141, src/Extensions/Extensions.js:89, src/sessions.js:83 |
| filesystem/runtime | $XDG_RUNTIME_DIR/$FLATPAK_ID | src/util.js:145 | filesystem | src/langs/javascript/Builder.js:14, src/langs/typescript/Compiler.js:31, src/meson.build:10, src/Previewer/DBusPreviewer.js:13 | src/langs/javascript/Builder.js:24, src/langs/typescript/Compiler.js:41, src/TermConsole.js:29 |
| filesystem/screenshots | PNG files under the user data dir | src/Previewer/Previewer.js:457 | filesystem | src/Previewer/previewer.vala:59, src/langs/python/python-previewer.py:223, src/Previewer/Internal.js:295 | src/Previewer/Previewer.js:466, src/actions.js:103 |
| filesystem/rust_build_cache | cargo target directory under the user cache dir | src/langs/rust/Compiler.js:10 | filesystem | src/langs/rust/Compiler.js:32, src/langs/rust/Compiler.js:77, src/langs/rust/Compiler.js:101 | src/langs/rust/Compiler.js:50 |
| filesystem/gtk-4.0/settings.ini | GTK keyfile in the user config dir | src/window.js:466 | filesystem | src/window.js:478 | src/window.js:471 |

## 13. Configuration

| name | at | keys |
| --- | --- | --- |
| Meson options | meson_options.txt | profile |
| GSettings schemas | data/app.gschema.xml | color-scheme, recent-code-language, recent-projects, first-run, typescript, Session: show-code, show-style, name, show-ui, show-preview, show-console, code-language, user-interface-language, preview-align, auto-preview, safe-mode, edited, window-width, window-height, window-maximized, window-fullscreened |
| Flatpak manifests | build-aux/re.sonny.Workbench.Devel.json | id, runtime, runtime-version, sdk-extensions, build-options, command, finish-args, modules |
| JavaScript Biome configuration | src/langs/javascript/biome.json | javascript, formatter, linter |
| Python lint configuration | src/langs/python/ruff.toml | lint.ignore, lint.select |
| TypeScript session template | src/langs/typescript/template/tsconfig.json | compilerOptions, include |
| JavaScript session template | src/langs/javascript/template/jsconfig.json | compilerOptions, include |
| ESLint configuration | .eslintrc.yaml | root, env, parser, parserOptions, extends, globals, rules |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | in_daodan | shell | note | also_in | needs | configured_in | from_docs | whole_system | runner | scope | before | port | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | Workbench |  |  | . | sudo, apt-get, -y, install, flatpak, mutter, flatpak-builder, foundry | ci | dichiarato | .github/workflows/CI.yaml:46 | sudo apt-get -y install flatpak mutter flatpak-builder foundry | Installs Flatpak, the mutter compositor, flatpak-builder and foundry on the Ubuntu CI runner. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Workbench |  |  | . | mutter, --wayland, --no-x11, --headless, --wayland-display=wayland-0, --virtual-monitor, 1280x720 | ci | dichiarato | .github/workflows/CI.yaml:57 | mutter --wayland --no-x11 --headless --wayland-display=wayland-0 --virtual-monitor 1280x720 | Starts a headless Wayland compositor in the background so the demo checks can create GTK windows. | not measured | yes | Output goes to /tmp/mutter.log, printed after the tests (.github/workflows/CI.yaml:59). |  |  |  |  |  |  |  |  |  |  |
| prepares | Workbench |  |  | . | make, setup | project | dichiarato | Makefile:7 | setup: | Adds Flathub, installs the GNOME 51 SDK, flatpak-builder and the SDK extensions, checks out the submodules and installs the npm devDependencies; it is also the default goal, so a bare make runs it. | not measured |  |  | Makefile:4, CONTRIBUTING.md:35 | `{"env": [{"name": "FLATPAK_ARGS", "at": "Makefile:5"}]}` |  |  |  |  |  |  |  |  |
| prepares | Workbench |  | Makefile | . | flatpak, $(FLATPAK_ARGS), remote-add, --if-not-exists, flathub, https://dl.flathub.org/repo/flathub.flatpakrepo | project | dichiarato | Makefile:8 | remote-add --if-not-exists flathub | The step of make setup that adds the Flathub remote. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Workbench |  | Makefile | . | flatpak, $(FLATPAK_ARGS), install, --or-update, --noninteractive, flathub, org.gnome.Sdk//51, org.flatpak.Builder, org.freedesktop.Sdk.Extension.rust-stable//26.08, org.freedesktop.Sdk.Extension.vala//26.08, org.freedesktop.Sdk.Extension.llvm22//26.08, org.freedesktop.Sdk.Extension.node26//26.08, org.freedesktop.Sdk.Extension.typescript//26.08 | project | dichiarato | Makefile:9 | install --or-update --noninteractive flathub org.gnome.Sdk//51 org.flatpak.Builder | The step of make setup that installs the SDK, the Flatpak builder and the Rust, Vala, LLVM, Node and TypeScript extensions. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Workbench |  | Makefile | . | git, submodule, update, --init | project | dichiarato | Makefile:13 | git submodule update --init | The step of make setup that fetches the troll and gi-types submodules. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@npm |  | Makefile | . | npm, install, --no-fund | project | dichiarato | Makefile:14 | npm install --no-fund | The step of make setup that installs the lint, format and bundling devDependencies and, through the prepare script, the husky git hooks. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@npm |  |  | . | husky, install | project | dichiarato | package.json:25 | "prepare": "husky install" | npm prepare script that installs the pre-commit hook running lint-staged. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Workbench |  |  | . | make, install | project | dichiarato | Makefile:64 | install: | Exports the last foundry build as a Flatpak bundle and installs it, so it can run with the permissions the demo checks need. | not measured |  |  |  | `{"env": [{"name": "FLATPAK_ARGS", "at": "Makefile:70"}]}` |  |  |  |  |  |  |  |  |
| builds | Workbench |  |  | . | make, devel | project | dichiarato | Makefile:20 | devel: | Builds the development Flatpak (re.sonny.Workbench.Devel, profile development) with foundry; make build is an alias. | not measured |  |  | Makefile:23 |  |  |  |  |  |  |  |  |  |
| builds | Workbench |  | Makefile | . | foundry, build, build-aux/re.sonny.Workbench.Devel.json | project | dichiarato | Makefile:21 | foundry build build-aux/re.sonny.Workbench.Devel.json | The command inside make devel: builds every manifest module, then Workbench with Meson and -Dprofile=development. | not measured |  |  |  |  | build-aux/re.sonny.Workbench.Devel.json:53 |  |  |  |  |  |  |  |
| builds | Workbench |  |  | . | make, stable | project | dichiarato | Makefile:17 | stable: | Builds the stable Flatpak (re.sonny.Workbench, profile default) with foundry. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Workbench |  | Makefile | . | foundry, build, build-aux/re.sonny.Workbench.json | project | dichiarato | Makefile:18 | foundry build build-aux/re.sonny.Workbench.json | The command inside make stable. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Workbench |  |  | . | make, cli | project | dichiarato | Makefile:25 | cli: | Bundles src/cli/main.js with troll's gjspack into the flatpak build folder and copies the workbench-cli launcher. | not measured |  | Needs the troll submodule and an existing flatpak/ build folder. | src/cli/README.md:11 |  |  |  |  |  |  |  |  |  |
| builds | Workbench |  | Makefile | . | ./troll/gjspack/bin/gjspack, src/cli/main.js, --appid=re.sonny.Workbench.cli, --prefix=/re/sonny/Workbench, --resource-root=src/, --no-executable, flatpak/files/share/re.sonny.Workbench.cli/ | project | dichiarato | Makefile:26 | ./troll/gjspack/bin/gjspack src/cli/main.js | The bundling step of make cli. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Workbench |  |  | . | make, flatpak | project | dichiarato | Makefile:78 | flatpak: | Builds the Devel manifest with flatpak-builder into flatpak/, validates its AppStream and desktop files, then opens a bash shell in the build sandbox. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Workbench |  | Makefile | . | flatpak, run, org.flatpak.Builder, --ccache, --force-clean, flatpak, build-aux/re.sonny.Workbench.Devel.json | project | dichiarato | Makefile:79 | flatpak run org.flatpak.Builder --ccache --force-clean flatpak build-aux/re.sonny.Workbench.Devel.json | The build step of make flatpak. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@npm |  |  | src/lib | ../../node_modules/.bin/rollup, -c, rollup.config.js | project | dichiarato | src/lib/README.md:8 | ../../node_modules/.bin/rollup -c rollup.config.js | Rebuilds the GJS-compatible Rollup bundles (ltx.js, prettier.js, prettier-postcss.js, postcss.js) in src/lib/ from npm devDependencies. | not measured |  |  |  |  | src/lib/rollup.config.js:1 | yes |  |  |  |  |  |  |
| tests |  |  |  | . | make, FLATPAK_ARGS=--user, ci | ci | dichiarato | .github/workflows/CI.yaml:58 | make FLATPAK_ARGS=--user ci | The pull request check: setup, devel build, unit tests, lint, the Welcome demo check, install, then workbench-cli ci over every demo. | not measured |  |  |  |  |  |  | yes | make | integration | `[{"root": ".", "argv": ["sudo", "apt-get", "-y", "install", "flatpak", "mutter", "flatpak-builder", "foundry"], "declared_in": ".github/workflows/CI.yaml:46"}, {"root": ".", "argv": ["mutter", "--wayland", "--no-x11", "--headless", "--wayland-display=wayland-0", "--virtual-monitor", "1280x720"], "declared_in": ".github/workflows/CI.yaml:57"}]` |  |  |
| tests |  |  |  | . | make, ci | project | dichiarato | Makefile:72 | ci: setup build test install | Runs setup, build, test and install, then checks every demo with the installed Devel app. | not measured |  |  |  |  |  |  | yes | make | integration |  |  |  |
| tests | Workbench |  | Makefile | . | flatpak, run, --command=workbench-cli, --share=network, --socket=pulseaudio, --device=input, --filesystem=$(ROOT), re.sonny.Workbench.Devel, ci, $(ROOT)/demos/src/* | project | dichiarato | Makefile:75 | re.sonny.Workbench.Devel ci $(ROOT)/demos/src/* | The step of make ci that checks demo files through the language servers, compiles and instantiates Blueprint UIs, and imports JavaScript/TypeScript demos in the installed Devel Flatpak. | not measured |  |  |  |  |  |  |  | workbench-cli | integration |  |  |  |
| tests | Workbench |  |  | . | make, unit | project | dichiarato | Makefile:48 | unit: | Runs the GJS unit tests in test/. | not measured |  |  |  |  |  |  |  | troll tst | unit |  |  |  |
| tests | Workbench |  | Makefile | . | foundry, run, --, gjs, -m, $(ROOT)/troll/tst/bin.js, $(ROOT)/test/*.test.js | project | dichiarato | Makefile:49 | foundry run -- gjs -m $(ROOT)/troll/tst/bin.js $(ROOT)/test/*.test.js | The command inside make unit: gjs inside the foundry build environment runs troll's tst over test/*.test.js. | not measured |  |  |  |  |  |  |  | troll tst | unit |  |  |  |
| tests | Workbench |  |  | . | make, test | project | dichiarato | Makefile:61 | test: unit lint | Runs the unit tests and the lint target, then checks the Welcome demo with workbench-cli. | not measured |  |  | CONTRIBUTING.md:41 |  |  |  |  | make | integration |  |  |  |
| tests | Workbench |  | Makefile | . | foundry, run, --, workbench-cli, ci, $(ROOT)/demos/src/Welcome | project | dichiarato | Makefile:62 | foundry run -- workbench-cli ci $(ROOT)/demos/src/Welcome | The step of make test that checks and runs the Welcome demo. | not measured |  |  |  |  |  |  |  | workbench-cli | integration |  |  |  |
| tests | Workbench |  |  | . | foundry, run, --, workbench-cli, ci, demos/src/* | project | dichiarato | src/cli/README.md:13 | foundry run -- workbench-cli ci demos/src/* | Documented way to check every demo with a freshly bundled CLI in the foundry build. | not measured |  |  |  |  |  | yes |  | workbench-cli | integration | `[{"root": ".", "argv": ["make", "cli"], "declared_in": "src/cli/README.md:11"}]` |  |  |
| tests | Workbench |  |  | . | meson, test, -C, _build | convention | dichiarato | data/meson.build:9 | test('Validate desktop file' | Meson's test command over the three declared tests that validate the desktop file, the AppStream file and the GSettings schema. | not measured |  | No file runs meson test; flatpak-builder runs Meson tests only when a manifest asks for it, and these manifests do not. | data/meson.build:28, data/meson.build:42 |  |  |  |  | meson | unit |  |  |  |
| tests | Workbench |  |  | demos | make, ci | project | dichiarato | demos/Makefile:22 | ci: test | Checks with the installed Devel app only the demo folders changed against origin/main. | not measured |  | demos/.github/workflows/CI.yaml is not under the repository's .github/workflows, so GitHub does not run it for this repository. | demos/.github/workflows/CI.yaml:31 |  |  |  |  | workbench-cli | integration |  |  |  |
| tests | Workbench |  |  | demos | make, all | project | dichiarato | demos/Makefile:19 | all: | Checks every demo folder with the installed Devel app. | not measured |  |  |  |  |  |  |  | workbench-cli | integration |  |  |  |
| starts | Workbench | Project window |  | . | workbench | project | dichiarato | data/app.desktop:5 | Exec=workbench %U | Starts the installed app inside its Flatpak: it restores the open sessions, or opens the Welcome demo on first run, or the Library. | not measured |  | src/bin.js:17 exits when not running under Flatpak. | data/app.service:3, build-aux/re.sonny.Workbench.Devel.json:19 |  |  |  |  |  |  |  |  | desktop |
| debug | Workbench |  | Makefile | . | flatpak, run, org.flatpak.Builder, --run, flatpak, build-aux/re.sonny.Workbench.Devel.json, bash | project | dichiarato | Makefile:84 | flatpak run org.flatpak.Builder --run flatpak build-aux/re.sonny.Workbench.Devel.json bash | The last step of make flatpak: an interactive shell inside the built sandbox, from which workbench can be started and inspected. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | surface | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Project window | . | flatpak, run, re.sonny.Workbench.Devel | proposal | proposto | Starts the development build of the whole system: the app, which spawns the language servers and previewer processes as needed. | No file starts the GUI from a checkout; make install installs the Devel bundle and make ci already runs it with flatpak run, and the manifest's command is workbench. | yes |  | desktop | `[{"root": ".", "argv": ["make", "setup"], "declared_in": "Makefile:7"}, {"root": ".", "argv": ["make", "devel"], "declared_in": "Makefile:20"}, {"root": ".", "argv": ["make", "install"], "declared_in": "Makefile:64"}]` | build-aux/re.sonny.Workbench.Devel.json:3, build-aux/re.sonny.Workbench.Devel.json:19, Makefile:70, Makefile:75 | not measured |
| debug | Workbench | Console panel | . | flatpak, run, --env=G_MESSAGES_DEBUG=re.sonny.Workbench.Devel, re.sonny.Workbench.Devel | proposal | proposto | Starts the Devel app with GLib debug messages of its log domain shown. | CONTRIBUTING describes debug logs by editing the command line of the src/workbench launcher to set G_MESSAGES_DEBUG to the app id; passing it with flatpak run gives the same without editing the file. |  |  | desktop |  | CONTRIBUTING.md:56, src/workbench:3 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | also_read_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FLATPAK_ARGS | Extra flatpak options for the remote-add, install and bundle install steps; empty by default, --user in CI. | no | Workbench | prepares, tests | Makefile:8 | no | Makefile:5 | `[{"where": "ci", "at": ".github/workflows/CI.yaml:58", "how": "literal"}]` |  |
| GNOME_NIGHTLY_TOKEN | Repository secret passed as the flat-manager token to publish the nightly bundle. | yes | Workbench | release | .github/workflows/deploy.yaml:32 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy.yaml:32", "how": "secret"}]` |  |
| XDG_RUNTIME_DIR | Set by the session and Flatpak; the launcher creates $XDG_RUNTIME_DIR/$FLATPAK_ID before starting the app, and src/meson.build:10 writes the script(1) terminal transcript log ($XDG_RUNTIME_DIR/$FLATPAK_ID/typescript) under it for the Console panel. | no | Workbench | starts | src/workbench:25 | yes |  |  | src/meson.build:10 |
| MESON_SOURCE_ROOT | Set by Meson for install scripts; the Library index installer reads demos/src under it, with no fallback. | no | Workbench | builds | build-aux/library.js:36 | yes |  |  |  |
| FLATPAK_ID | Set by Flatpak inside the sandbox; the previewers build the libworkbench resource path from it (the Python previewer indexes os.environ, so it fails without it) and the launcher uses it for the runtime folder. | no | Workbench, workbench-previewer-module | starts | src/langs/python/python-previewer.py:53 | yes |  |  | src/Previewer/previewer.vala:237, src/workbench:25 |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| troll and gi-types submodules | gitlinks absent from the checkout; the app's helpers (src/sessions.js:6), gjspack and the tst test runner live in troll, so their behaviour is known only from the importing lines |
| external binaries of SDK-supplied language servers (blueprint-compiler, vala-language-server, rust-analyzer, typescript-language-server) | unlike Biome, GTKCssLanguageServer and pylsp/ruff (declared and built by build-aux/modules/*.json), vala-language-server, rust-analyzer and typescript-language-server are gated on and enabled from the declared Flatpak SDK extensions (org.freedesktop.Sdk.Extension.vala, rust-stable, typescript/node26 in build-aux/re.sonny.Workbench*.json, src/workbench:8-14, src/Extensions/Extensions.js:60-80 and src/langs/{vala,rust,typescript}/*.js:8), while blueprint-compiler is expected from org.gnome.Sdk//51; those upstream SDK/extension packages live outside the repository |
| the demo Library contents | demos/src holds 116 demo folders; they are modelled as the Demo library store and the Demo entity, not as nodes, because the app only copies, runs and previews them |

### Of the graph

| what | why |
| --- | --- |
| no HTTP routes | Workbench is a desktop application; its inter-process interface is the peer-to-peer D-Bus interface re.sonny.Workbench.previewer_module listed in routes and entry_points.ipc, and LSP over stdio with spawned language servers listed in external_calls |
| troll submodule (GJS helpers, gjspack, tst) and gi-types submodule | gitlinks absent from the checkout; the app, the CLI build and the unit tests import troll, so those parts are known only from the importing lines |
| external binaries of SDK-supplied language servers (blueprint-compiler, vala-language-server, rust-analyzer, typescript-language-server) | the manifests bundle Biome, GTKCssLanguageServer and pylsp/ruff via build-aux/modules/*.json; vala-language-server, rust-analyzer and typescript-language-server are gated on and enabled from the declared Flatpak SDK extensions (vala, rust-stable, typescript/node26 in build-aux/re.sonny.Workbench*.json, src/workbench:8-14, src/Extensions/Extensions.js:60-80 and src/langs/{vala,rust,typescript}/*.js:8), while blueprint-compiler is expected from org.gnome.Sdk//51; those upstream SDK/extension packages live outside the repository |
| gjspack custom targets (workbench, workbench-cli, prettier) | src/meson.build, src/cli/meson.build and src/langs/css/meson.build bundle JavaScript with troll's gjspack into GResources; they are custom_target, not executable() or library(), so they are part of the Workbench module, not modules of their own |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Workbench has no login | It is a local desktop app; the only credential is the GNOME_NIGHTLY_TOKEN secret the deploy workflow uses to publish. | no_login |
| Workbench | make lint | Makefile:29 runs eslint, rustfmt --check, ruff check and format --check, blueprint-compiler format, workbench-cli check for Blueprint and CSS, and flatpak-builder-lint on both manifests: a lint, not one of the five kinds; make test and make ci run it. | other_kind |
| Workbench | lint-staged pre-commit hook | .husky/pre-commit:4 runs npx lint-staged, which formats staged files with prettier, eslint --fix, ./build-aux/fun workbench-cli format and rustfmt (package.json:28); build-aux/fun is not a tracked file. | other_kind |
| Workbench | demos make format | demos/Makefile:5 formats the demo files with workbench-cli format in the installed Devel app. | other_kind |
| Workbench | no tests drive Workbench's own windows | test/ holds GJS unit tests of helpers, and workbench-cli ci builds and runs each demo's UI in a headless compositor but never opens the Library or a project window. | no_ui_tests |
| workbench-previewer-module | the Vala previewer has no tests | No test file or Meson test builds or calls it; it is exercised only when the app runs Vala or Rust code. | no_tests |
| workbench-previewer-module | the Vala previewer is not started standalone | src/Previewer/previewer.vala:247 requires a peer-to-peer D-Bus server address passed by Workbench's DBusPreviewer.js:42. | not_started |
| workbench-previewer-module | the Vala previewer has no debug command | No debugger launcher or debug script is declared for this Vala binary. | no_debug |
| workbench-crasher | the crash detector has no tests | No test file or Meson test runs workbench-crasher. | no_tests |
| workbench-crasher | the crash detector is not started standalone | It is a throwaway safe-mode helper spawned per UI check by src/Previewer/utils.js:158. | not_started |
| workbench-crasher | the crash detector has no debug command | No debugger launcher or debug script is declared for this Vala helper. | no_debug |
| workbench-0 | libworkbench has no tests | src/libworkbench/meson.build declares no test(). | no_tests |
| workbench-0 | libworkbench has no debug command | It is a shared library with no standalone entry point. | no_debug |
| demo | the Rust template crate has no tests | It is a template copied into Rust sessions (src/langs/rust/rust.js:43) and built by cargo there; workbench-cli ci only checks formatting of the demos' code.rs files with rust-analyzer (src/cli/rust.js:36). | no_tests |
| demo | the Rust template crate has no debug command | It is a cdylib template built inside user sessions, not a standalone executable. | no_debug |
| Workbench | no start outside Flatpak | src/bin.js:17 exits when the app is not running under Flatpak, and the language servers, compilers and libworkbench resource paths (/app/share, /usr/lib/sdk) exist only in the Flatpak sandbox. | no_start_outside_containers |
| Workbench | nightly bundle build in deploy.yaml | .github/workflows/deploy.yaml:20 builds re.sonny.Workbench.Devel.flatpak from build-aux/re.sonny.Workbench.Devel.json with the flatpak/flatpak-github-actions/flatpak-builder@v6 action, and line 27 publishes it with flat-manager@v6 using the GNOME_NIGHTLY_TOKEN secret; the commands these steps run live in the actions, outside the checkout. | outside_repository |
| Workbench | GNOME Builder start | CONTRIBUTING.md:11-16 recommends building and running the re.sonny.Workbench.Devel target with the Run button of GNOME Builder; the command Builder runs is the IDE's, not written in the repository. | outside_repository |
| Workbench | troll submodule | The unit test runner (Makefile:49), the CLI bundler (Makefile:26) and helpers imported by the app (src/sessions.js:6) live in the troll submodule, absent from the checkout. | outside_repository |
