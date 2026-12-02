# pywebview (`pywebview-lib`)

Written by `python tests/references/case_pages.py` from the references in `examples/pywebview-lib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/r0x0r/pywebview |
| commit | dbc7ad94f3985ed689771bdf9a3c69f3a07e5316 |
| licence | BSD-3-Clause |
| why | Cross-platform Python native webview library with multi-platform GUI backends (Cocoa, GTK, Qt, WinForms/EdgeChromium, WinUI 3, Android), built-in Bottle HTTP server and JS-Python bridge, bundled WebView2 DLLs and Android JAR built from an independent Gradle module, a VuePress documentation site with npm lockfile, Buildozer Android test/smoke apps with symlinks, and a Flask example. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 43 |
| flows | 12 |
| flow steps | 52 |
| modules | 4 |
| entry points | 62 |
| routes joined to callers | 11 |
| external calls | 7 |
| stores | 7 |
| declared commands | 19 |
| proposed commands | 4 |
| environment variables | 18 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pywebview | altro | internal |  |  | Cross-platform Python library that embeds native OS webview windows with a built-in HTTP server, JS-Python bridge, Android Java interop, documentation site, examples, and test suites. | webview, pyproject.toml | `[{"at": "pyproject.toml:6", "has": "name = \"pywebview\""}, {"at": "webview/__init__.py:174", "has": "def start("}]` |  |  |  |  |  |  |
| Python library | funzionalità | internal | pywebview |  | Backend-agnostic public Python API managing windows, lifecycle events, menus, screens, localization, TLS certificate generation, runtime settings, and PyInstaller packaging hooks. | webview/__init__.py, webview/window.py, webview/guilib.py, webview/event.py, webview/errors.py, webview/localization.py, webview/menu.py, webview/models.py, webview/screen.py, webview/_pythonnet.py, webview/__pyinstaller, webview/py.typed, MANIFEST.in | `[{"at": "webview/__init__.py:391", "has": "def create_window("}, {"at": "webview/window.py:103", "has": "class Window:"}, {"at": "webview/guilib.py:75", "has": "def initialize("}]` |  |  |  |  |  |  |
| Built-in HTTP server | servizio o API | internal | pywebview |  | Multi-threaded Bottle/wsgiref loopback HTTP/HTTPS server that serves local web assets or WSGI applications with DNS-rebinding Host validation. | webview/http.py | `[{"at": "webview/http.py:91", "has": "class BottleServer:"}, {"at": "webview/http.py:129", "has": "@app.route('/<file:path>')"}]` | GET /, GET /<file:path> |  |  |  |  |  |
| JS-Python bridge and DOM API | funzionalità | internal | pywebview |  | Origin-checked JavaScript injection, bidirectional RPC dispatcher, synchronized state store, and Python-side DOM manipulation API. | webview/util.py, webview/state.py, webview/dom, webview/js | `[{"at": "webview/util.py:551", "has": "def inject_pywebview("}, {"at": "webview/util.py:806", "has": "def js_bridge_call("}, {"at": "webview/dom/dom.py:9", "has": "class DOM:"}]` |  |  |  |  |  |  |
| Injected JS runtime | funzionalità | internal | JS-Python bridge and DOM API | Desktop host, Android device | Browser-side window.pywebview runtime scripts injected into every loaded page to expose Python APIs, DOM helpers, drag regions, and synced state. | webview/js/api.js, webview/js/customize.js, webview/js/finish.js, webview/js/state.js, webview/js/lib/dom_json.js | `[{"at": "webview/js/api.js:1", "has": "window.pywebview = {"}, {"at": "webview/js/state.js:1", "has": "pywebview.state = (function() {"}]` |  |  |  |  |  |  |
| Window state store | entità | internal | JS-Python bridge and DOM API |  | Per-window key-value state dictionary mirrored bidirectionally between Python window.state and JavaScript window.pywebview.state. | webview/state.py, webview/js/state.js | `[{"at": "webview/state.py:30", "has": "class State(dict):"}, {"at": "webview/js/state.js:43", "has": "pywebviewStateUpdate"}]` |  |  |  |  |  |  |
| Single-instance coordinator | funzionalità | internal | pywebview |  | Cross-platform single-instance lock and IPC listener that hands later launches' argv and working directory to the running instance over a Unix socket or Windows named pipe. | webview/instance.py | `[{"at": "webview/instance.py:529", "has": "def claim() -> bool:"}, {"at": "webview/instance.py:253", "has": "rf'\\\\.\\pipe\\pywebview-{key}'"}]` |  |  |  |  |  |  |
| Platform backends | altro | internal | pywebview |  | Native GUI and webview backend modules implementing the shared platform contract across macOS, Linux/BSD, Windows, and Android, plus bundled WebView2/Android binaries. | webview/platforms, webview/lib | `[{"at": "webview/guilib.py:23", "has": "_BACKENDS: dict[str, tuple[str, tuple[type[Exception], ...]]] = {"}]` |  |  |  |  |  |  |
| Cocoa backend | funzionalità | internal | Platform backends | macOS host | macOS AppKit and WKWebView backend using PyObjC. | webview/platforms/cocoa.py | `[{"at": "webview/platforms/cocoa.py:94", "has": "renderer = 'wkwebview'"}, {"at": "webview/platforms/cocoa.py:1728", "has": "def create_window(window):"}]` |  |  |  |  |  |  |
| GTK backend | funzionalità | internal | Platform backends | Linux/BSD host | Linux and BSD GTK 3 and WebKit2GTK backend using PyGObject. | webview/platforms/gtk.py | `[{"at": "webview/platforms/gtk.py:61", "has": "renderer = 'gtkwebkit2'"}, {"at": "webview/platforms/gtk.py:871", "has": "def create_window(window):"}]` |  |  |  |  |  |  |
| Qt backend | funzionalità | internal | Platform backends | Desktop host | Cross-platform Qt5/Qt6 QtWebEngine and QtWebKit backend using QtPy. | webview/platforms/qt.py | `[{"at": "webview/platforms/qt.py:1127", "has": "def create_window(window):"}, {"at": "webview/platforms/qt.py:1070", "has": "inject_pywebview(renderer, self.js_bridge.window"}]` |  |  |  |  |  |  |
| WinForms EdgeChromium backend | funzionalità | internal | Platform backends | Windows PC | Windows Forms host embedding Microsoft Edge WebView2 via pythonnet and bundled WebView2 .NET/native DLLs. | webview/platforms/winforms.py, webview/platforms/edgechromium.py, webview/platforms/win32.py, webview/platforms/webview2core.py, webview/lib/pywebview-runtimeconfig.json | `[{"at": "webview/platforms/edgechromium.py:44", "has": "renderer = 'edgechromium'"}, {"at": "webview/platforms/winforms.py:822", "has": "def create_window(window):"}]` |  |  |  |  |  |  |
| WinUI 3 backend | funzionalità | internal | Platform backends | Windows PC | Windows WinUI 3 and Windows App SDK host embedding WebView2 via PyWinRT. | webview/platforms/winui3.py, webview/platforms/webview2core.py | `[{"at": "webview/platforms/winui3.py:145", "has": "renderer = 'winui3'"}, {"at": "webview/platforms/winui3.py:1602", "has": "def create_window(window: _Window):"}]` |  |  |  |  |  |  |
| Android backend | funzionalità | internal | Platform backends | Android device | Android WebView backend bridging Python and Android APIs via PyJNIus and bundled pywebview-android.jar. | webview/platforms/android, webview/lib/pywebview-android.jar | `[{"at": "webview/platforms/android/__init__.py:47", "has": "renderer = 'android-webkit'"}, {"at": "webview/platforms/android/__init__.py:580", "has": "def create_window(window):"}]` |  |  |  |  |  |  |
| Android Java interop | funzionalità | internal | pywebview |  | Android Gradle Java library (com.pywebview) providing WebViewClient, WebChromeClient, request interceptor, and JavascriptInterface wrappers compiled into webview/lib/pywebview-android.jar. | interop/android | `[{"at": "interop/android/build.gradle:29", "has": "namespace \"com.pywebview\""}, {"at": "interop/android/lib/src/main/java/com/pywebview/PyJavascriptInterface.java:8", "has": "public class PyJavascriptInterface {"}]` |  |  |  |  |  |  |
| Documentation site | applicazione | internal | pywebview | Browser | VuePress 2 / Vite static documentation website publishing guide, API reference, blog, changelog, and auto-generated example pages. | docs | `[{"at": "docs/package.json:3", "has": "\"docs:dev\": \"vuepress dev --debug .\""}, {"at": "docs/.vuepress/config.js:13", "has": "export default defineUserConfig({"}]` |  |  |  |  |  |  |
| Documentation web pages | schermata | internal | Documentation site | Browser | Interactive VuePress documentation pages and Vue components served on port 8082 in development and built to static HTML. | docs/.vuepress/config.js, docs/.vuepress/client.js, docs/.vuepress/components, docs/README.md | `[{"at": "docs/.vuepress/config.js:16", "has": "port: 8082,"}, {"at": "docs/.vuepress/components/CurrentVersion.vue:3", "has": "<p>Current Version: {{ version }}</p>"}]` |  |  |  |  |  |  |
| Smoke test app | applicazione | internal | pywebview | Desktop host, Android device | Interactive Bottle-backed pywebview test application exercising JS API, state, DOM, cookies, request/response interception, and native dialogs. | tests/smoke_test | `[{"at": "tests/smoke_test/main.py:17", "has": "app = Bottle()"}, {"at": "tests/smoke_test/main.py:694", "has": "window = webview.create_window('pywebview', app, js_api=api, text_select=True)"}]` | GET /, GET /smoke/<name>, GET /<filename:path> |  |  |  |  |  |
| Smoke test dashboard | schermata | internal | Smoke test app | Desktop host, Android device | Webview UI running Mocha/Chai browser test suites, window/device inspector cards, a Python eval console drawer, and manual dialog check buttons. | tests/smoke_test/index.html, tests/smoke_test/index.js, tests/smoke_test/tests | `[{"at": "tests/smoke_test/index.html:6", "has": "<title>pywebview smoke test</title>"}, {"at": "tests/smoke_test/index.html:1129", "has": "window.addEventListener('pywebviewready', () => {"}]` |  |  |  |  |  |  |
| Flask example app | applicazione | internal | pywebview | Desktop host | Reference Flask desktop application demonstrating WSGI integration with pywebview and CSRF token protection via webview.token. | examples/flask_app | `[{"at": "examples/flask_app/src/backend/server.py:16", "has": "server = Flask(__name__, static_folder=gui_dir, template_folder=gui_dir)"}, {"at": "examples/flask_app/src/backend/main.py:15", "has": "window = webview.create_window('My first pywebview application', server)"}]` | GET /, POST /init, POST /choose/path, POST /fullscreen, POST /open-url, POST /do/stuff |  |  |  |  |  |
| Flask example UI | schermata | internal | Flask example app | Desktop host | HTML/JS frontend template rendered by Flask that calls token-authenticated POST endpoints for initialization, folder picker, fullscreen, and external links. | examples/flask_app/gui/index.html | `[{"at": "examples/flask_app/gui/index.html:35", "has": "window.token = '{{ token }}';"}, {"at": "examples/flask_app/gui/index.html:37", "has": "doAjax(\"/init\", \"POST\");"}]` |  |  |  |  |  |  |
| Feature examples | altro | internal | pywebview |  | Collection of single-file runnable Python feature examples and the Todos serverless/Buildozer sample application, also converted into documentation pages. | examples | `[{"at": "examples/todos/main.py:27", "has": "webview.create_window('Todos magnificos', 'assets/index.html', js_api=api, min_size=(600, 450))"}]` |  |  |  |  |  |  |
| Automated test suites | altro | internal | pywebview |  | Desktop pytest integration suite opening real webview windows plus the Buildozer-packaged Android pytest runner and logcat CI harness. | tests | `[{"at": "tests/run.py:7", "has": "exit_code = pytest.main(['-s'])"}, {"at": "tests/android/main.py:144", "has": "pytest.main(test_args, plugins=[reporter])"}]` |  |  |  |  |  |  |
| CI and release automation | altro | internal | pywebview |  | GitHub Actions workflows, pre-commit configuration, and Dependabot configuration for linting, Android JAR byte-parity checks, multi-OS testing, WebView2 updates, docs branch merges, and PyPI publishing. | .github/workflows, .github/dependabot.yml, .pre-commit-config.yaml | `[{"at": ".github/workflows/ci.yml:1", "has": "name: Comprehensive CI"}, {"at": ".github/workflows/release.yml:1", "has": "name: Publish to PyPI"}]` |  |  |  |  |  |  |
| Application user | attore | external |  |  | Person interacting with a pywebview native desktop or mobile window, the smoke test app, or the Flask example app. |  | `[{"at": "webview/__init__.py:174", "has": "def start("}]` |  | webview/__init__.py:174, tests/smoke_test/index.html:750 |  |  |  |  |
| Documentation reader | attore | external |  |  | Developer browsing the pywebview VuePress guide, API reference, and examples in a browser. |  | `[{"at": "docs/.vuepress/config.js:14", "has": "title: 'pywebview',"}]` |  | docs/.vuepress/config.js:13 |  |  |  |  |
| Library maintainer | attore | external |  |  | Maintainer publishing GitHub releases and triggering manual workflow dispatches. |  | `[{"at": ".github/workflows/release.yml:5", "has": "types: [published]"}]` |  | .github/workflows/release.yml:3 |  |  |  |  |
| Desktop host | dispositivo | external |  |  | Desktop computer running Windows, macOS, Linux, or OpenBSD where native pywebview windows execute. |  | `[{"at": "pyproject.toml:16", "has": "\"Operating System :: OS Independent\","}]` |  | webview/guilib.py:93, webview/guilib.py:107, webview/guilib.py:118 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows desktop machine hosting WinForms EdgeChromium or WinUI 3 WebView2 windows. |  | `[{"at": "webview/guilib.py:118", "has": "elif platform.system() == 'Windows':"}]` |  | webview/guilib.py:118, pyproject.toml:18 |  |  |  |  |
| macOS host | dispositivo | external |  |  | macOS computer hosting Cocoa AppKit and WKWebView windows. |  | `[{"at": "webview/guilib.py:93", "has": "if platform.system() == 'Darwin':"}]` |  | webview/guilib.py:93, pyproject.toml:17 |  |  |  |  |
| Linux/BSD host | dispositivo | external |  |  | Linux or OpenBSD desktop hosting GTK 3 WebKit2GTK or Qt WebEngine windows. |  | `[{"at": "webview/guilib.py:107", "has": "elif platform.system() == 'Linux' or platform.system() == 'OpenBSD':"}]` |  | webview/guilib.py:107, pyproject.toml:19 |  |  |  |  |
| Android device | dispositivo | external |  |  | Android device or emulator running Kivy/python-for-android APKs with Android WebView. |  | `[{"at": "webview/guilib.py:104", "has": "elif hasattr(sys, 'getandroidapilevel'):"}]` |  | webview/guilib.py:104, interop/android/build.gradle:6 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser displaying the VuePress documentation site. |  | `[{"at": "docs/.vuepress/config.js:16", "has": "port: 8082,"}]` |  | docs/.vuepress/config.js:13 |  |  |  |  |
| Local web assets | filesystem | external |  |  | Local HTML, CSS, JavaScript, and media files on disk served by the built-in Bottle HTTP server. |  | `[{"at": "webview/http.py:134", "has": "response = bottle.static_file(file, root=server.root_path)"}]` |  | webview/http.py:134 |  |  |  |  |
| Browser storage directory | filesystem | external |  |  | On-disk webview profile directory storing cookies, localStorage, and cache when private_mode is false or storage_path is configured. |  | `[{"at": "webview/__init__.py:273", "has": "os.makedirs(_state['storage_path'])"}]` |  | webview/__init__.py:273, webview/platforms/winui3.py:1556 |  |  |  |  |
| Temporary TLS certificate files | filesystem | external |  |  | Ephemeral self-signed PEM key and certificate files generated in the temp directory for local HTTPS servers and unlinked on exit. |  | `[{"at": "webview/__init__.py:539", "has": "with tempfile.NamedTemporaryFile(prefix='keyfile_', suffix='.pem', delete=False) as f:"}]` |  | webview/__init__.py:539, webview/__init__.py:551 |  |  |  |  |
| Single-instance lock and socket | filesystem | external |  |  | Per-user Unix domain socket and lock file under XDG_RUNTIME_DIR/tempdir (or Windows named pipe) coordinating single-instance hand-overs. |  | `[{"at": "webview/instance.py:272", "has": "address = os.path.join(_socket_dir(), f'{key}.sock')"}]` |  | webview/instance.py:218, webview/instance.py:272 |  |  |  |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions CI/CD platform running linting, multi-OS tests, WebView2 update cron jobs, docs branch merges, and PyPI publishing. |  | `[{"at": ".github/workflows/ci.yml:1", "has": "name: Comprehensive CI"}]` |  | .github/workflows/ci.yml:1, .github/workflows/release.yml:1 | github.actions | provider | CI, multi-platform testing, WebView2 updates, docs merging, and release publishing | GitHub Actions workflow pipelines |
| Dependabot | servizio o API | external |  |  | GitHub Dependabot service opening monthly pull requests to update pinned GitHub Actions versions. |  | `[{"at": ".github/dependabot.yml:5", "has": "- package-ecosystem: \"github-actions\""}]` |  | .github/dependabot.yml:1 | dependabot | provider | automated monthly GitHub Actions dependency updates | scheduled repository manifest checks |
| NuGet | servizio o API | external |  |  | NuGet package registry queried weekly by GitHub Actions to fetch the latest Microsoft.Web.WebView2 binaries. |  | `[{"at": ".github/workflows/update-webview2.yml:28", "has": "https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/index.json"}]` |  | .github/workflows/update-webview2.yml:28, .github/workflows/update-webview2.yml:45 | nuget | provider | upstream Microsoft.Web.WebView2 package registry | weekly scheduled HTTP JSON index query and nupkg download |
| PyPI | servizio o API | external |  |  | Python Package Index hosting published pywebview sdist and wheel releases. |  | `[{"at": ".github/workflows/release.yml:60", "has": "url: https://pypi.org/p/pywebview"}]` |  | .github/workflows/release.yml:59 |  | provider | Python package distribution registry | trusted-publisher release upload from GitHub Actions |
| Google Fonts | servizio o API | external |  |  | Google Fonts stylesheet CDN loaded by the VuePress documentation site for Material Symbols icons. |  | `[{"at": "docs/.vuepress/config.js:22", "has": "https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined"}]` |  | docs/.vuepress/config.js:22 |  | provider | Material Symbols Outlined icon font stylesheet for documentation | HTML stylesheet link fetched by browser |
| unpkg CDN | servizio o API | external |  |  | unpkg CDN delivering Mocha CSS/JS and Chai 4.5.0 to the interactive smoke test dashboard. |  | `[{"at": "tests/smoke_test/index.html:826", "has": "https://unpkg.com/mocha/mocha.js"}]` |  | tests/smoke_test/index.html:7, tests/smoke_test/index.html:826, tests/smoke_test/index.html:827 |  | provider | Mocha and Chai browser test runner assets for the smoke test dashboard | HTML script and CSS stylesheet tags fetched by webview |

## 4. Flows

### Create and display a native webview window

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application user, Python library, Platform backends, Browser storage directory, JS-Python bridge and DOM API, Injected JS runtime |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Python library | Host Python application calls webview.create_window() and webview.start() on the main thread. |

**Effects**

| node | what |
| --- | --- |
| Platform backends | Native OS window opens with the platform webview engine rendering the page. |
| Injected JS runtime | window.pywebview is injected and fires pywebviewready once loaded. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application user | Python library | window creation options and startup request | attiva | webview/__init__.py:174 | def start( |
| 2 | Python library | Browser storage directory | persistent storage path creation | scrive | webview/__init__.py:273 | os.makedirs(_state['storage_path']) |
| 3 | Python library | Platform backends | selected GUI backend initialization and native window creation | chiama | webview/__init__.py:378 | guilib.create_window(windows[0]) |
| 4 | Platform backends | JS-Python bridge and DOM API | page load notification and document URL | chiama | webview/platforms/cocoa.py:619 | inject_pywebview( |
| 5 | JS-Python bridge and DOM API | Injected JS runtime | serialized API stubs, session token, state, and finish script | scrive | webview/util.py:551 | def inject_pywebview( |

### Serve local web assets over HTTP or TLS

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Python library, Temporary TLS certificate files, Built-in HTTP server, Local web assets, Platform backends |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Built-in HTTP server | Webview requests local assets over loopback HTTP or HTTPS from BottleServer. |

**Effects**

| node | what |
| --- | --- |
| Platform backends | Webview renders local HTML, CSS, and JS with no-cache headers and Host validation. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Python library | Temporary TLS certificate files | ephemeral self-signed PEM key and certificate | scrive | webview/__init__.py:539 | tempfile.NamedTemporaryFile(prefix='keyfile_' |
| 2 | Python library | Built-in HTTP server | local URLs, port, and TLS certificate paths | chiama | webview/__init__.py:339 | http.start_global_server( |
| 3 | Temporary TLS certificate files | Built-in HTTP server | TLS server certificate chain and private key | legge | webview/http.py:147 | ssl_context.load_cert_chain(certfile, keyfile) |
| 4 | Local web assets | Built-in HTTP server | static HTML, CSS, JavaScript, and media file bytes | legge | webview/http.py:134 | bottle.static_file(file, root=server.root_path) |
| 5 | Platform backends | Built-in HTTP server | loopback HTTP GET requests for page and static files | chiama | webview/http.py:129 | @app.route('/<file:path>') |

### Invoke Python API from webview JavaScript

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Application user, Injected JS runtime, Platform backends, JS-Python bridge and DOM API, Python library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Injected JS runtime | Page script invokes an exposed window.pywebview.api.<method>() Promise. |

**Effects**

| node | what |
| --- | --- |
| Injected JS runtime | JavaScript Promise resolves with the JSON-serialized Python return value or rejects with error details. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application user | Injected JS runtime | UI action calling window.pywebview.api method | attiva | webview/js/api.js:70 | window.pywebview._jsApiCallback |
| 2 | Injected JS runtime | Platform backends | function name, serialized arguments, callback id, and bridge token | chiama | webview/js/api.js:111 | window.webkit.messageHandlers.jsBridge.postMessage |
| 3 | Platform backends | JS-Python bridge and DOM API | bridge message payload and document source URL | chiama | webview/platforms/cocoa.py:309 | js_bridge_call( |
| 4 | JS-Python bridge and DOM API | Python library | dispatched exposed Python sync or async callable | chiama | webview/util.py:940 | call_maybe_async(func, *param) |
| 5 | JS-Python bridge and DOM API | Injected JS runtime | JSON return value or serialized exception callback | chiama | webview/util.py:948 | window.run_js( |

### Synchronize window state between Python and JavaScript

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, tecnico |
| nodes | Python library, Window state store, Injected JS runtime, JS-Python bridge and DOM API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Window state store | Application code mutates window.state in Python or window.pywebview.state in JavaScript. |

**Effects**

| node | what |
| --- | --- |
| Window state store | Both Python and JavaScript sides reflect the updated key-value state and emit change or delete events. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Python library | Window state store | Python state key assignment or deletion | scrive | webview/state.py:50 | super().__setitem__(key, value) |
| 2 | Window state store | Injected JS runtime | mirrored per-window key-value state payload | stessa informazione | webview/state.py:58 | window.pywebview.state[ |
| 3 | Injected JS runtime | JS-Python bridge and DOM API | pywebviewStateUpdate or pywebviewStateDelete bridge call | chiama | webview/js/state.js:43 | pywebviewStateUpdate |
| 4 | JS-Python bridge and DOM API | Window state store | validated state mutation from page | scrive | webview/util.py:913 | window.state._set_state_value( |

### Manipulate page DOM from Python

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Python library, JS-Python bridge and DOM API, Platform backends, Injected JS runtime |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JS-Python bridge and DOM API | Python code queries, creates, or updates elements through window.dom. |

**Effects**

| node | what |
| --- | --- |
| Injected JS runtime | Live webview document nodes are mutated and assigned data-pywebview-id handles. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Python library | JS-Python bridge and DOM API | DOM query or element creation call | chiama | webview/dom/dom.py:37 | def create_element( |
| 2 | JS-Python bridge and DOM API | Platform backends | generated JavaScript DOM manipulation snippet | chiama | webview/dom/dom.py:55 | self.__window.evaluate_js( |
| 3 | Platform backends | Injected JS runtime | DOM insertion and node id tagging helpers | chiama | webview/js/api.js:276 | _insertNode: function |

### Bridge Android WebView callbacks through Java interop

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Android backend, Android Java interop, Injected JS runtime, JS-Python bridge and DOM API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Android Java interop | Android WebView invokes @JavascriptInterface PyJavascriptInterface.call(). |

**Effects**

| node | what |
| --- | --- |
| JS-Python bridge and DOM API | Android page JS API call is routed through PyJNIus callback wrapper into Python. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android backend | Android Java interop | PyJNIus WebView setup and callback wrapper registration | chiama | webview/platforms/android/__init__.py:183 | self._js_interface = js_interface = PyJavascriptInterface() |
| 2 | Injected JS runtime | Android Java interop | window.external.call arguments and bridge token | chiama | webview/js/api.js:89 | window.external.call(funcName |
| 3 | Android Java interop | Android backend | JsApiCallbackWrapper callback invocation across JNI | chiama | interop/android/lib/src/main/java/com/pywebview/PyJavascriptInterface.java:18 | this.callbackWrapper.callback(func, params, id, token); |
| 4 | Android backend | JS-Python bridge and DOM API | dispatched bridge function call | chiama | webview/platforms/android/__init__.py:114 | js_bridge_call(*args) |

### Hand over a second launch in single-instance mode

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Application user, Python library, Single-instance coordinator, Single-instance lock and socket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Python library | User launches a second process with webview.start(single_instance=True). |

**Effects**

| node | what |
| --- | --- |
| Python library | Running instance restores its window and fires webview.events.started with the second launch's argv and cwd. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application user | Python library | second process launch with command-line arguments | attiva | webview/__init__.py:287 | if single_instance: |
| 2 | Python library | Single-instance coordinator | single-instance ownership check | chiama | webview/__init__.py:288 | if not instance.claim(): |
| 3 | Single-instance coordinator | Single-instance lock and socket | JSON argv and working directory hand-over message | scrive | webview/instance.py:464 | connection.send_bytes(message) |
| 4 | Single-instance lock and socket | Single-instance coordinator | queued launch payload read by running listener | legge | webview/instance.py:485 | connection.recv_bytes(_MAX_MESSAGE_SIZE) |
| 5 | Single-instance coordinator | Python library | window restore/show and started event delivery | chiama | webview/instance.py:158 | window.show() |

### Run interactive smoke test dashboard

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application user, Smoke test app, Smoke test dashboard, unpkg CDN |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Smoke test app | Developer runs python main.py in tests/smoke_test/. |

**Effects**

| node | what |
| --- | --- |
| Smoke test app | Mocha/Chai suites validate pywebview features and report pass/fail totals to the UI and terminal. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application user | Smoke test app | launch of smoke test application | attiva | tests/smoke_test/main.py:694 | webview.create_window('pywebview', app |
| 2 | Smoke test app | Smoke test dashboard | index.html with serverCookie and test scripts | chiama | tests/smoke_test/main.py:31 | static_file('index.html', root=get_app_root()) |
| 3 | unpkg CDN | Smoke test dashboard | Mocha CSS/JS and Chai 4.5.0 test libraries | legge | tests/smoke_test/index.html:826 | https://unpkg.com/mocha/mocha.js |
| 4 | Smoke test dashboard | Smoke test app | HTTP fetch requests to /smoke/<name> and JS API summary report | chiama | tests/smoke_test/tests/test-events.js:101 | fetch('/smoke/data') |

### Interact with Flask example desktop app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application user, Flask example app, Flask example UI, Python library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Flask example UI | User opens the Flask example window and clicks folder picker, fullscreen, or action buttons. |

**Effects**

| node | what |
| --- | --- |
| Python library | Native folder dialog or fullscreen toggle executes after token verification. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application user | Flask example app | desktop app startup | attiva | examples/flask_app/src/backend/main.py:15 | webview.create_window('My first pywebview application', server) |
| 2 | Flask example app | Flask example UI | rendered index.html embedding webview.token | chiama | examples/flask_app/src/backend/server.py:44 | render_template('index.html', token=webview.token) |
| 3 | Flask example UI | Flask example app | token-authenticated JSON POST requests (/init, /choose/path, /fullscreen, /open-url, /do/stuff) | chiama | examples/flask_app/gui/index.html:69 | doAjax("/choose/path", "POST", openFolderHandler); |
| 4 | Flask example app | Python library | native file dialog and fullscreen window commands | chiama | examples/flask_app/src/backend/server.py:73 | webview.windows[0].create_file_dialog(webview.FileDialog.FOLDER) |

### Build and browse the VuePress documentation site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, devops |
| nodes | Feature examples, Documentation site, Documentation reader, Documentation web pages, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Documentation site | VuePress loads config.js, generates example Markdown pages, and serves or builds the static site. |

**Effects**

| node | what |
| --- | --- |
| Documentation web pages | Browser displays guide, API reference, and generated example documentation. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Feature examples | Documentation site | Python example scripts converted into docs/examples/*.md | legge | docs/.vuepress/config.js:10 | generateExamples(path.resolve(__dirname, '../../examples') |
| 2 | Documentation site | Documentation web pages | VuePress Hope theme site pages and Vue components | scrive | docs/.vuepress/config.js:13 | export default defineUserConfig({ |
| 3 | Documentation reader | Documentation web pages | browser navigation across guide, API, examples, and changelog | attiva | docs/.vuepress/config.js:39 | navbar: [ |
| 4 | Google Fonts | Documentation web pages | Material Symbols Outlined font stylesheet | legge | docs/.vuepress/config.js:22 | https://fonts.googleapis.com/css2 |

### Run CI checks, Android JAR verification, and multi-platform tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Dependabot, CI and release automation, Android Java interop, Automated test suites |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release automation | Push or pull request triggers Comprehensive CI across Linux, Windows, macOS, and Android emulator. |

**Effects**

| node | what |
| --- | --- |
| Automated test suites | Pre-commit, mypy, pip-audit, Android JAR byte-parity diff, and platform pytest suites report status. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI and release automation | push and pull_request CI workflow trigger | attiva | .github/workflows/ci.yml:10 | code-quality: |
| 2 | Dependabot | CI and release automation | monthly GitHub Actions version update PRs | attiva | .github/dependabot.yml:5 | - package-ecosystem: "github-actions" |
| 3 | CI and release automation | Android Java interop | javac --release 11 compile check against committed pywebview-android.jar | chiama | .github/workflows/ci.yml:67 | javac -g --release 11 -classpath "$platform" |
| 4 | CI and release automation | Automated test suites | desktop pytest (run.py, run.ps1) and Android emulator ci_check.sh execution | chiama | .github/workflows/ci.yml:264 | python run.py |

### Update bundled WebView2 binaries and publish PyPI releases

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Library maintainer, CI and release automation, NuGet, Platform backends, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CI and release automation | Weekly cron checks NuGet for new Microsoft.Web.WebView2 releases; published GitHub release builds and uploads wheels to PyPI. |

**Effects**

| node | what |
| --- | --- |
| Platform backends | Bundled WebView2 DLLs in webview/lib/ are refreshed via PR. |
| PyPI | sdist and wheel artifacts are published via OIDC trusted publisher. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI and release automation | weekly Monday 03:00 UTC schedule | attiva | .github/workflows/update-webview2.yml:6 | cron: "0 3 * * 1" |
| 2 | NuGet | CI and release automation | latest stable Microsoft.Web.WebView2 version index and nupkg archive | legge | .github/workflows/update-webview2.yml:28 | https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/index.json |
| 3 | CI and release automation | Platform backends | extracted WebView2 .NET assemblies and native WebView2Loader.dll binaries | scrive | .github/workflows/update-webview2.yml:61 | cp "${extracted}/lib_manual/netcoreapp3.0/${filename}" "${lib}/${filename}" |
| 4 | Library maintainer | CI and release automation | GitHub release publication event | attiva | .github/workflows/release.yml:5 | types: [published] |
| 5 | CI and release automation | PyPI | built sdist and wheel distributions via trusted publisher | scrive | .github/workflows/release.yml:59 | name: pypi |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | pyproject.toml |
| npm-package | docs | docs/package.json |
| gradle-project | interop/android | interop/android/build.gradle |
| python-package | examples/flask_app | examples/flask_app/requirements.txt |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test | start |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pywebview | . | uv | pyproject.toml |  | python, javascript, html, css, shell, powershell, xml, ini | `[{"tool": "python", "version": ">=3.10", "declared_in": "pyproject.toml:11"}, {"tool": "python", "version": "3.10", "declared_in": "pyproject.toml:107"}, {"tool": "python", "version": "py310", "declared_in": "pyproject.toml:126"}, {"tool": "python", "version": "3.10, 3.11, 3.12, 3.13", "declared_in": ".github/workflows/ci.yml:128"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/ci.yml:53"}]` | python, bottle, wsgiref, typing-extensions, cryptography, pythonnet, winforms, webview2, winui3, pywinrt, pyobjc, cocoa, wkwebview, pygobject, gtk, webkit2gtk, qtpy, pyqt5, pyqt6, pyside2, pyside6, qtwebengine, qtwebkit, pyjnius, python-for-android, android-webview, buildozer, pyinstaller, setuptools, setuptools-scm, cython, uv, pytest, pytest-timeout, ruff, mypy, pre-commit, pip-audit, twine, mocha, chai, github-actions, dependabot | `{"command": "python run.py", "declared_in": ".github/workflows/ci.yml:264", "runner": "pytest", "source": "ci"}` |  |
|  | docs | npm | docs/package.json | docs/package-lock.json | javascript, vue, markdown, html, css | `[{"tool": "node", "version": "22.12.0", "declared_in": "docs/.nvmrc:1"}]` | node, npm, vuepress, vuepress-theme-hope, vite, vue, sass, directory-tree |  | `{"command": "npm run docs:dev", "declared_in": "docs/package.json:3", "port": 8082}` |
| : | interop/android | gradle | interop/android/build.gradle |  | java, groovy | `[{"tool": "java", "version": "11", "declared_in": "interop/android/build.gradle:25"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/ci.yml:53"}]` | java, gradle, android-sdk, android-webview |  |  |
|  | examples/flask_app | pip | examples/flask_app/requirements.txt |  | python, html, javascript |  | python, flask, jinja, pywebview |  | `{"command": "python src/backend/main.py", "declared_in": "examples/flask_app/src/backend/main.py:12", "port": null}` |

## 7. Edges between modules

| kind | from | to | what | at |
| --- | --- | --- | --- | --- |
| jni-jar-artifact | pywebview | : | interop/android compiles com.pywebview Java wrappers into webview/lib/pywebview-android.jar bundled by pywebview and Android Buildozer apps | interop/android/build.gradle:35 |
| doc-generation | docs | pywebview | VuePress config imports generate-examples.js to convert examples/*.py into docs/examples/*.md | docs/.vuepress/config.js:10 |
| dependency | examples/flask_app | pywebview | Flask example app hosts its Flask WSGI server inside a pywebview native window | examples/flask_app/requirements.txt:2 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/ci.yml:1, .github/workflows/release.yml:1, .github/workflows/docs.yaml:1, .github/workflows/update-webview2.yml:1, .github/workflows/stale.yml:1 | github.actions | .github/workflows/ci.yml, .github/workflows/release.yml, .github/workflows/docs.yaml, .github/workflows/update-webview2.yml, .github/workflows/stale.yml |  |
|  | servizio o API | .github/dependabot.yml:1 | dependabot | .github/dependabot.yml |  |
|  | servizio o API | .github/workflows/update-webview2.yml:28, .github/workflows/update-webview2.yml:45 | nuget | .github/workflows/update-webview2.yml | https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/index.json |
| PyPI | servizio o API | .github/workflows/release.yml:59 |  | .github/workflows/release.yml | https://pypi.org/p/pywebview |
| Google Fonts | servizio o API | docs/.vuepress/config.js:22 |  | docs/.vuepress/config.js | https://fonts.googleapis.com/css2 |
| unpkg CDN | servizio o API | tests/smoke_test/index.html:7, tests/smoke_test/index.html:826, tests/smoke_test/index.html:827 |  | tests/smoke_test/index.html | https://unpkg.com |

## 9. Entry points

### route

| module | method | path | handler | at | auth |
| --- | --- | --- | --- | --- | --- |
| pywebview | GET | / | webview/http.py::BottleServer.start_server | webview/http.py:128 |  |
| pywebview | GET | /<file:path> | webview/http.py::BottleServer.start_server | webview/http.py:129 |  |
| pywebview | GET | / | tests/smoke_test/main.py::index | tests/smoke_test/main.py:28 |  |
| pywebview | GET | /smoke/<name> | tests/smoke_test/main.py::smoke | tests/smoke_test/main.py:38 |  |
| pywebview | GET | /<filename:path> | tests/smoke_test/main.py::static_files | tests/smoke_test/main.py:44 |  |
| examples/flask_app | GET | / | examples/flask_app/src/backend/server.py::landing | examples/flask_app/src/backend/server.py:39 |  |
| examples/flask_app | POST | /init | examples/flask_app/src/backend/server.py::initialize | examples/flask_app/src/backend/server.py:47 | webview.token |
| examples/flask_app | POST | /choose/path | examples/flask_app/src/backend/server.py::choose_path | examples/flask_app/src/backend/server.py:66 | webview.token |
| examples/flask_app | POST | /fullscreen | examples/flask_app/src/backend/server.py::fullscreen | examples/flask_app/src/backend/server.py:86 | webview.token |
| examples/flask_app | POST | /open-url | examples/flask_app/src/backend/server.py::open_url | examples/flask_app/src/backend/server.py:93 | webview.token |
| examples/flask_app | POST | /do/stuff | examples/flask_app/src/backend/server.py::do_stuff | examples/flask_app/src/backend/server.py:102 | webview.token |

### page

| module | template | route | at | title | rendered_by |
| --- | --- | --- | --- | --- | --- |
| docs | docs/README.md | / | docs/.vuepress/config.js:13 |  |  |
| docs | docs/guide/README.md | /guide/ | docs/.vuepress/config.js:40 |  |  |
| docs | docs/api/README.md | /api/ | docs/.vuepress/config.js:41 |  |  |
| docs | docs/examples/README.md | /examples/ | docs/.vuepress/config.js:42 |  |  |
| docs | docs/contributing/README.md | /contributing/ | docs/.vuepress/config.js:43 |  |  |
| docs | docs/blog/README.md | /blog/ | docs/.vuepress/config.js:44 |  |  |
| docs | docs/CHANGELOG.md | /CHANGELOG.html | docs/.vuepress/config.js:45 |  |  |
| pywebview | tests/smoke_test/index.html | / | tests/smoke_test/main.py:31 | pywebview smoke test | tests/smoke_test/main.py::index |
| examples/flask_app | examples/flask_app/gui/index.html | / | examples/flask_app/src/backend/server.py:44 | My first pywebview application | examples/flask_app/src/backend/server.py::landing |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| pywebview | Console | tests/smoke_test/index.html | tests/smoke_test/index.html:676 | opens Python eval console drawer calling window.pywebview.api.eval |
| pywebview | Fullscreen | tests/smoke_test/index.html | tests/smoke_test/index.html:683 | calls window.pywebview.api.win.toggle_fullscreen_once() |
| pywebview | Confirmation | tests/smoke_test/index.html | tests/smoke_test/index.html:752 | calls window.pywebview.api.win.confirmation_dialog() |
| pywebview | Open file | tests/smoke_test/index.html | tests/smoke_test/index.html:753 | calls window.pywebview.api.win.file_dialog('open') |
| pywebview | Open folder | tests/smoke_test/index.html | tests/smoke_test/index.html:754 | calls window.pywebview.api.win.file_dialog('folder') |
| pywebview | Save file | tests/smoke_test/index.html | tests/smoke_test/index.html:755 | calls window.pywebview.api.win.file_dialog('save') |
| pywebview | Open window | tests/smoke_test/index.html | tests/smoke_test/index.html:774 | opens a child window with selected create_window options |
| examples/flask_app | Open folder | examples/flask_app/gui/index.html | examples/flask_app/gui/index.html:21 | POST /choose/path |
| examples/flask_app | Toggle fullscreen | examples/flask_app/gui/index.html | examples/flask_app/gui/index.html:22 | POST /fullscreen |
| examples/flask_app | Do stuff | examples/flask_app/gui/index.html | examples/flask_app/gui/index.html:23 | POST /do/stuff |
| docs | View changelog | docs/.vuepress/components/CurrentVersion.vue | docs/.vuepress/components/CurrentVersion.vue:4 | navigates Vue Router to /CHANGELOG.html |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| pywebview | webview/__init__.py::start | webview/__init__.py:174 | primary library entry point starting the native GUI event loop |
| pywebview | webview/__init__.py::create_window | webview/__init__.py:391 | library entry point registering a Window before or after start() |
| pywebview | webview/__pyinstaller/__init__.py::get_hook_dirs | webview/__pyinstaller/__init__.py:4 | PyInstaller pyinstaller40 hook-dirs entry point declared in pyproject.toml:177 |
| pywebview | tests/run.py | tests/run.py:6 | desktop pytest runner script invoking pytest.main(['-s']) and os._exit() |
| pywebview | tests/smoke_test/main.py | tests/smoke_test/main.py:692 | interactive smoke test app entry point |
| pywebview | tests/android/main.py | tests/android/main.py:120 | Android Buildozer APK pytest entrypoint streaming PYWEBVIEW_TEST_RESULT markers to logcat |
| pywebview | examples/todos/main.py | examples/todos/main.py:25 | serverless Todos example app entry point |
| docs | docs/.vuepress/config.js | docs/.vuepress/config.js:13 | VuePress site configuration and build-time example generator trigger |
| docs | docs/.vuepress/client.js | docs/.vuepress/client.js:5 | VuePress client app enhancer registering Vue components |
| : | interop/android/lib/src/main/java/com/pywebview/PyJavascriptInterface.java::call | interop/android/lib/src/main/java/com/pywebview/PyJavascriptInterface.java:16 | Android WebView @JavascriptInterface callback entry point bridged to Python via PyJNIus |
| : | interop/android/lib/src/main/java/com/pywebview/PyWebViewClient.java | interop/android/lib/src/main/java/com/pywebview/PyWebViewClient.java:22 | Android WebViewClient wrapper forwarding lifecycle, SSL, and request interception callbacks |
| examples/flask_app | examples/flask_app/src/backend/main.py | examples/flask_app/src/backend/main.py:12 | Flask desktop example entry point starting pywebview with the Flask WSGI app |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| pywebview | webview/__pyinstaller/hook-webview.py | webview/__pyinstaller/hook-webview.py:1 | during PyInstaller bundling to collect webview/js and Windows webview/lib binaries |
| examples/flask_app | examples/flask_app/src/backend/server.py::add_header | examples/flask_app/src/backend/server.py:34 | Flask after_request hook adding Cache-Control: no-store |
| examples/flask_app | examples/flask_app/src/backend/server.py::verify_token | examples/flask_app/src/backend/server.py:20 | decorator checking request JSON token against webview.token on all POST routes |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| pywebview | JS-to-Python bridge message dispatch (API calls, DOM events, async callbacks, state updates, window moves) | webview/util.py::js_bridge_call | webview/util.py:806 |
| pywebview | single-instance Unix socket or Windows named pipe accept loop | webview/instance.py::_serve | webview/instance.py:515 |
| pywebview | smoke test dashboard waits for pywebviewready before populating cards and starting Mocha | tests/smoke_test/index.html | tests/smoke_test/index.html:1129 |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| pywebview | weekly NuGet check and PR creation for Microsoft.Web.WebView2 binaries (Monday 03:00 UTC) | .github/workflows/update-webview2.yml | .github/workflows/update-webview2.yml:6 |
| pywebview | daily stale issue and pull request triage via actions/stale (01:30 UTC) | .github/workflows/stale.yml | .github/workflows/stale.yml:5 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| pywebview | tests/test_http_server.py:17 | tests/test_http_server.py::test_start | pytest |
| pywebview | tests/test_http_server.py:38 | tests/test_http_server.py::test_ssl | pytest |
| pywebview | tests/test_http_server.py:67 | tests/test_http_server.py::test_host_header | pytest |
| pywebview | tests/test_js_api.py:12 | tests/test_js_api.py::test_js_bridge | pytest |
| pywebview | tests/test_state.py:18 | tests/test_state.py::test_state | pytest |
| pywebview | tests/test_dom.py:33 | tests/test_dom.py::test_element | pytest |
| pywebview | tests/test_single_instance.py:73 | tests/test_single_instance.py::test_second_launch | pytest |
| pywebview | tests/test_util.py:65 | tests/test_util.py::test_injection_resource_failure_does_not_escape_native_callback | pytest |
| pywebview | tests/test_clr_runtime.py:52 | tests/test_clr_runtime.py::TestSelectRuntime.test_prefers_coreclr | pytest |
| pywebview | tests/test_webview2core_header_diff.py:35 | tests/test_webview2core_header_diff.py::TestComputeRequestHeaderDiff.test_no_change_returns_none | pytest |
| pywebview | tests/android/main.py:144 | tests/android/main.py | pytest |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| pywebview | GET | / | tests/smoke_test/main.py:694 | tests/smoke_test/main.py::index |
| pywebview | GET | /smoke/<name> | tests/smoke_test/tests/test-events.js:101 | tests/smoke_test/main.py::smoke |
| pywebview | GET | /smoke/<name> | tests/smoke_test/tests/test-events.js:117 | tests/smoke_test/main.py::smoke |
| pywebview | GET | /smoke/<name> | tests/smoke_test/tests/test-events.js:125 | tests/smoke_test/main.py::smoke |
| pywebview | GET | /smoke/<name> | tests/smoke_test/main.py:570 | tests/smoke_test/main.py::smoke |
| examples/flask_app | GET | / | examples/flask_app/src/backend/main.py:15 | examples/flask_app/src/backend/server.py::landing |
| examples/flask_app | POST | /init | examples/flask_app/gui/index.html:37 | examples/flask_app/src/backend/server.py::initialize |
| examples/flask_app | POST | /choose/path | examples/flask_app/gui/index.html:69 | examples/flask_app/src/backend/server.py::choose_path |
| examples/flask_app | POST | /do/stuff | examples/flask_app/gui/index.html:73 | examples/flask_app/src/backend/server.py::do_stuff |
| examples/flask_app | POST | /fullscreen | examples/flask_app/gui/index.html:77 | examples/flask_app/src/backend/server.py::fullscreen |
| examples/flask_app | POST | /open-url | examples/flask_app/gui/index.html:83 | examples/flask_app/src/backend/server.py::open_url |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| GET | /v3-flatcontainer/microsoft.web.webview2/index.json | nuget | fetches list of Microsoft.Web.WebView2 package versions | .github/workflows/update-webview2.yml:28 |
| GET | /api/v2/package/Microsoft.Web.WebView2/{version} | nuget | downloads Microsoft.Web.WebView2 nupkg to refresh bundled DLLs under webview/lib | .github/workflows/update-webview2.yml:45 |
|  |  | PyPI | publishes sdist and wheel artifacts via PyPI trusted publisher on GitHub release | .github/workflows/release.yml:59 |
| GET | /css2 | Google Fonts | loads Material Symbols Outlined font stylesheet for documentation pages | docs/.vuepress/config.js:22 |
| GET | /mocha/mocha.css | unpkg CDN | loads Mocha stylesheet in the smoke test dashboard | tests/smoke_test/index.html:7 |
| GET | /mocha/mocha.js | unpkg CDN | loads Mocha test runner script in the smoke test dashboard | tests/smoke_test/index.html:826 |
| GET | /chai@4.5.0/chai.js | unpkg CDN | loads Chai assertion library in the smoke test dashboard | tests/smoke_test/index.html:827 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/window_state | in-memory dict synced bidirectionally with window.pywebview.state JS Proxy | webview/state.py:30, webview/js/state.js:1 | entità | webview/state.py::State._set_state_value, webview/state.py::State._delete_state_value, webview/util.py::js_bridge_call, webview/js/state.js:39 | webview/state.py::State.__getattr__, webview/js/state.js:19 |
| files/local_web_assets | local HTML, CSS, JS, and media files served by BottleServer from server.root_path | webview/http.py:134 | filesystem |  | webview/http.py::BottleServer.start_server |
| files/browser_storage | persistent webview profile directory for cookies and web storage when storage_path or private_mode=False is used | webview/__init__.py:273, webview/platforms/winui3.py:1556 | filesystem | webview/__init__.py::start, webview/__init__.py::__set_storage_path | webview/platforms/winui3.py:1556 |
| files/tls_certificates | temporary self-signed PEM key and certificate files generated for ssl=True and unlinked on exit | webview/__init__.py:539, webview/__init__.py:551 | filesystem | webview/__init__.py::__generate_ssl_cert, webview/__init__.py::start | webview/http.py::BottleServer.start_server |
| files/single_instance_ipc | per-user Unix socket and lock file under XDG_RUNTIME_DIR/tempdir, or Windows named pipe \\.\pipe\pywebview-<key> | webview/instance.py:218, webview/instance.py:253, webview/instance.py:272 | filesystem | webview/instance.py::_listen_or_connect, webview/instance.py::_hand_over, webview/instance.py::release | webview/instance.py::_receive, webview/instance.py::is_running |
| files/generated_doc_examples | Markdown documentation files generated at VuePress load time from examples/*.py into docs/examples/ | docs/.vuepress/config.js:10, docs/.vuepress/generate-examples.js:33 | filesystem | docs/.vuepress/generate-examples.js::generateExamples | docs/.vuepress/config.js:11 |
| cookies/smoke_test | HTTP-only serverCookie set by Bottle and JS cookies set in tests/smoke_test/index.html | tests/smoke_test/main.py:34, tests/smoke_test/index.html:9 | entità | tests/smoke_test/main.py::index, tests/smoke_test/main.py::static_files, tests/smoke_test/index.html:9 | tests/smoke_test/main.py::Api.get_cookies |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  | webview/guilib.py:79 | PYWEBVIEW_GUI | webview/guilib.py:79, .github/workflows/ci.yml:156, .github/workflows/ci.yml:350 | forces a GUI backend (qt, gtk, edgechromium, android, cocoa, winui3) |  |
|  | webview/__init__.py:90 | PYWEBVIEW_LOG | webview/__init__.py:90, webview/__init__.py:265, .github/workflows/ci.yml:157 |  | INFO |
|  | tests/conftest.py:21 | PYWEBVIEW_TEST | webview/util.py:319, webview/util.py:327 | prevents test windows from stealing focus and adjusts app root resolution under pytest |  |
|  | webview/guilib.py:82 | KDE_FULL_SESSION | webview/guilib.py:82 | selects Qt backend by default on KDE desktops when no backend is forced |  |
|  | webview/util.py:234 | PYTHONNET_RUNTIME | webview/util.py:234, webview/util.py:1093, webview/platforms/winforms.py:46, webview/platforms/winforms.py:107 | selects coreclr or netfx .NET runtime for pythonnet on Windows |  |
|  | webview/util.py:197 | PYTHONNET_CORECLR_RUNTIME_CONFIG | webview/util.py:197 | points pythonnet CoreCLR to webview/lib/pywebview-runtimeconfig.json unless overridden |  |
|  | webview/util.py:205 | DOTNET_ROOT | webview/util.py:205 | x64 .NET runtime directory used by pythonnet CoreCLR on Windows |  |
|  | webview/util.py:206 | DOTNET_ROOT_X64 | webview/util.py:206 | x64 .NET runtime directory used by pythonnet CoreCLR under Windows ARM64 emulation |  |
|  | .github/workflows/ci.yml:59 | ANDROID_HOME | .github/workflows/ci.yml:59 | path to the Android SDK providing platforms/android-31/android.jar for compiling interop/android |  |
|  | webview/instance.py:181 | XDG_RUNTIME_DIR | webview/instance.py:181 | base directory for single-instance Unix socket and lock file on Linux/macOS |  |
|  | .github/workflows/ci.yml:158 | DISPLAY | .github/workflows/ci.yml:158 | X11 display used by Xvfb for Linux GTK/Qt GUI tests |  |
|  | .github/workflows/ci.yml:159 | QT_QPA_PLATFORM | .github/workflows/ci.yml:159 | set to offscreen in Ubuntu Qt CI tests |  |
|  | webview/util.py:317 | ANDROID_APP_PATH | webview/util.py:317 | base path for resolving local web assets on Android |  |
|  | webview/util.py:306 | RESOURCEPATH | webview/util.py:306 | macOS py2app bundle resource directory |  |
|  | .github/workflows/ci.yml:448 | APP_ANDROID_ARCHS | .github/workflows/ci.yml:448 | Buildozer environment override selecting x86_64 ABI in Android CI |  |
|  | tests/android/ci_check.sh:11 | PYWEBVIEW_ANDROID_TEST_TIMEOUT | tests/android/ci_check.sh:11 |  | 600 |
|  | tests/android/ci_check.sh:13 | PYWEBVIEW_ANDROID_LOGCAT | tests/android/ci_check.sh:13 |  | logcat.txt |
|  | tests/android/ci_check.sh:14 | PYWEBVIEW_ANDROID_SUMMARY | tests/android/ci_check.sh:14 |  | summary.md |
|  | docs/package.json:4 | NODE_ENV | docs/package.json:4 |  | production |
| library setting in webview.settings | webview/__init__.py:115 | DEFAULT_HTTP_PORT | webview/__init__.py:340 |  | 42001 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | before | from_docs | runner | scope | surface | configured_in | shell | env | port | note | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | pywebview |  | . | uv, sync | ci | dichiarato | .github/workflows/ci.yml:28 | uv sync | Install pywebview in editable mode along with its dev dependency group using uv. | docs/contributing/development.md:53 | `{"tools": [{"name": "uv", "at": ".github/workflows/ci.yml:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | pywebview |  | . | pip, install, -e, .[ssl] | ci | dichiarato | .github/workflows/ci.yml:240 | pip install -e ".[ssl]" | Install pywebview in editable mode with the optional ssl extra before running CI test suites. |  |  | not measured | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "--upgrade", "pip"], "declared_in": ".github/workflows/ci.yml:239"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares | pywebview |  | . | pip, install, -e, .[dev] | project | dichiarato | docs/contributing/development.md:47 | pip install -e ".[dev]" | Install pywebview in editable mode with development, lint, build, and test tools. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |
| tests | pywebview |  | tests | python, run.py | ci | dichiarato | .github/workflows/ci.yml:264 | python run.py | Run the desktop pytest suite opening native webview windows across Ubuntu Qt/GTK, Windows EdgeChromium, and macOS Cocoa. |  | `{"env": [{"name": "PYWEBVIEW_GUI", "at": ".github/workflows/ci.yml:156"}, {"name": "PYWEBVIEW_LOG", "at": ".github/workflows/ci.yml:157"}, {"name": "DISPLAY", "at": ".github/workflows/ci.yml:158"}, {"name": "QT_QPA_PLATFORM", "at": ".github/workflows/ci.yml:159"}]}` | not measured | `[{"root": ".", "argv": ["pip", "install", "-e", ".[ssl]"], "declared_in": ".github/workflows/ci.yml:240"}, {"root": ".", "argv": ["pip", "install", "pytest", "pytest-timeout"], "declared_in": ".github/workflows/ci.yml:241"}]` |  | pytest | ui | webview | pyproject.toml:85 |  |  |  |  |  |
| tests | pywebview |  | tests | ./run.ps1 | ci | dichiarato | .github/workflows/ci.yml:353 | ./run.ps1 | Run the Windows WinUI 3 pytest suite one test file at a time via PowerShell. |  | `{"env": [{"name": "PYWEBVIEW_GUI", "at": ".github/workflows/ci.yml:350"}]}` | not measured | `[{"root": ".", "argv": ["pip", "install", "-e", ".[winui3,ssl]"], "declared_in": ".github/workflows/ci.yml:320"}]` |  | pytest | ui | webview | pyproject.toml:85 | yes | `{"PYWEBVIEW_GUI": "winui3"}` |  |  |  |
| tests | pywebview |  | tests/android | ./ci_check.sh | ci | dichiarato | .github/workflows/ci.yml:474 | script: ./ci_check.sh | Install and launch the Android pytest APK on an emulator via adb and verify PYWEBVIEW_TEST_RESULT markers in logcat. |  | `{"env": [{"name": "PYWEBVIEW_ANDROID_TEST_TIMEOUT", "at": "tests/android/ci_check.sh:11"}, {"name": "PYWEBVIEW_ANDROID_LOGCAT", "at": "tests/android/ci_check.sh:13"}, {"name": "PYWEBVIEW_ANDROID_SUMMARY", "at": "tests/android/ci_check.sh:14"}], "tools": [{"name": "adb", "at": "tests/android/ci_check.sh:99"}]}` | not measured | `[{"root": "tests/android", "argv": ["buildozer", "-v", "android", "debug"], "declared_in": ".github/workflows/ci.yml:454"}]` |  | pytest | ui | android |  | yes |  |  |  |  |
| tests | pywebview |  | . | pytest | project | dichiarato | pyproject.toml:85 | [tool.pytest.ini_options] | Run the configured pytest suite from the repository root with a 60-second per-test timeout. | docs/contributing/development.md:147 |  | not measured |  |  | pytest | ui | webview | pyproject.toml:85 |  |  |  |  |  |
| tests | pywebview |  | tests | ./run.sh | project | dichiarato | tests/run.sh:10 | python3 -m pytest ${PYTEST_OPTIONS} "$@" | Run each test_*.py file sequentially in its own pytest process on Unix. |  |  | not measured |  |  | pytest | ui | webview |  | yes |  |  |  |  |
| tests | pywebview |  | tests | python, run_qt.py | project | dichiarato | tests/run_qt.py:7 | pytest.main() | Run the pytest suite forcing the Qt webview backend. |  |  | not measured |  |  | pytest | ui | webview |  |  |  |  |  |  |
| builds | pywebview |  | . | python, -m, build | ci | dichiarato | .github/workflows/release.yml:34 | python -m build | Build the pywebview source distribution and wheel into dist/ using setuptools and setuptools_scm. |  |  | not measured | `[{"root": ".", "argv": ["pip", "install", "build", "twine"], "declared_in": ".github/workflows/release.yml:33"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | pywebview |  | tests/android | buildozer, -v, android, debug | ci | dichiarato | .github/workflows/ci.yml:454 | buildozer -v android debug | Build the Android pytest debug APK via Buildozer and python-for-android. |  | `{"env": [{"name": "APP_ANDROID_ARCHS", "at": ".github/workflows/ci.yml:448"}], "tools": [{"name": "buildozer", "at": ".github/workflows/ci.yml:434"}, {"name": "java", "at": ".github/workflows/ci.yml:373"}]}` | not measured |  |  |  |  |  |  |  | `{"APP_ANDROID_ARCHS": "x86_64"}` |  |  |  |
| starts | pywebview | Smoke test dashboard | tests/smoke_test | python, main.py | project | dichiarato | docs/contributing/development.md:185 | python main.py | Start the interactive pywebview smoke test dashboard on desktop. | tests/smoke_test/README.md:9 |  | not measured |  | yes |  |  | webview |  |  |  |  | Runs an interactive native webview window with a dedicated Bottle WSGI server bound to an OS-assigned ephemeral loopback port and loads Mocha/Chai from unpkg.com. |  |
| builds | pywebview | Smoke test dashboard | tests/smoke_test | buildozer, android, debug, deploy, run | project | dichiarato | tests/smoke_test/README.md:87 | buildozer android debug deploy run | Build, deploy, and run the smoke test dashboard APK on an Android device via Buildozer. | docs/contributing/development.md:191 |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |
| prepares | docs |  | docs | npm, ci | convention | dichiarato | docs/package-lock.json:3 | "lockfileVersion": 3, | Install locked VuePress and Vite documentation dependencies from docs/package-lock.json. |  | `{"tools": [{"name": "node", "at": "docs/.nvmrc:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | docs | Documentation web pages | docs | npm, run, docs:dev | project | dichiarato | docs/package.json:3 | "docs:dev": "vuepress dev --debug ." | Start the VuePress development server for the documentation site on port 8082. |  |  | not measured |  |  |  |  | web |  |  |  | 8082 |  | docs/.vuepress/config.js:16 |
| builds | docs |  | docs | npm, run, docs:build | project | dichiarato | docs/package.json:4 | "docs:build": "NODE_ENV=production vuepress build . && cp _redirects .vuepress/dist" | Build the static VuePress documentation site into docs/.vuepress/dist and copy _redirects. |  |  | not measured |  |  |  |  |  |  | yes | `{"NODE_ENV": "production"}` |  |  |  |
| builds | : |  | . | javac, -g, --release, 11, -classpath, $ANDROID_HOME/platforms/android-31/android.jar, -d, /tmp/jar-rebuilt, interop/android/lib/src/main/java/com/pywebview/*.java | ci | dichiarato | .github/workflows/ci.yml:67 | javac -g --release 11 -classpath "$platform" -d /tmp/jar-rebuilt | Compile Android Java interop classes against Android API 31 to verify byte parity with webview/lib/pywebview-android.jar. |  | `{"env": [{"name": "ANDROID_HOME", "at": ".github/workflows/ci.yml:59"}], "tools": [{"name": "java", "at": ".github/workflows/ci.yml:53"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |
| builds | : |  | interop/android | gradle, jar | project | dichiarato | interop/android/build.gradle:32 | task jar(type: Jar) { | Run the Gradle jar task to compile interop/android and write ../../webview/lib/pywebview-android.jar. |  | `{"env": [{"name": "ANDROID_HOME", "at": ".github/workflows/ci.yml:59"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | examples/flask_app |  | examples/flask_app | pip, install, -r, requirements.txt | convention | dichiarato | examples/flask_app/requirements.txt:1 | flask | Install Flask and pywebview dependencies for the Flask example app. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | rests_on | in_daodan | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | pywebview | Smoke test dashboard | tests/smoke_test | python, -m, debugpy, --listen, 5678, main.py | proposal | proposto | Start the smoke test dashboard with Python debugpy listening on port 5678. | No debug launcher is declared; Python's documented debugpy attachment runs tests/smoke_test/main.py under a debugger. | webview | tests/smoke_test/main.py:692, tests/smoke_test/README.md:9 | not measured |  |  |
| debug | docs | Documentation web pages | docs | node, --inspect, node_modules/.bin/vuepress, dev, --debug, . | proposal | proposto | Start the VuePress documentation dev server with Node.js inspector enabled. | No debug script is declared; Node's documented --inspect flag attaches a debugger to the VuePress dev server. | web | docs/package.json:3, docs/.vuepress/config.js:16 | not measured | 8082 | docs/.vuepress/config.js:16 |
| starts | examples/flask_app | Flask example UI | examples/flask_app | python, src/backend/main.py | proposal | proposto | Start the Flask desktop example app in a pywebview native window. | examples/flask_app/README identifies src/backend/main.py as the entry point without declaring a runnable script. | webview | examples/flask_app/README:3, examples/flask_app/src/backend/main.py:12, examples/flask_app/src/backend/main.py:15 | not measured |  |  |
| debug | examples/flask_app | Flask example UI | examples/flask_app | python, -m, debugpy, --listen, 5678, src/backend/main.py | proposal | proposto | Start the Flask desktop example app with Python debugpy listening on port 5678. | No debug launcher is declared; Python's documented debugpy attachment runs src/backend/main.py under a debugger. | webview | examples/flask_app/src/backend/main.py:12, examples/flask_app/src/backend/server.py:16 | not measured |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PYWEBVIEW_GUI | Overrides automatic platform GUI backend selection. | no | pywebview | starts, tests | webview/guilib.py:79 | no | forcing a specific GUI backend (qt, gtk, edgechromium, android, cocoa, winui3) |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:156", "how": "variable"}, {"where": "ci", "at": ".github/workflows/ci.yml:350", "how": "literal"}, {"where": "script", "at": "tests/run_qt.py:6", "how": "literal"}, {"where": "docs", "at": "docs/contributing/development.md:149", "how": "literal"}]` |
| PYWEBVIEW_LOG | Sets the Python logging level for the pywebview logger (defaults to INFO). | no | pywebview | starts, tests, debug | webview/__init__.py:90, webview/__init__.py:265 | no | custom pywebview logger level | webview/__init__.py:90 | `[{"where": "ci", "at": ".github/workflows/ci.yml:157", "how": "variable"}, {"where": "script", "at": "tests/run.ps1:3", "how": "literal"}, {"where": "docs", "at": "docs/guide/debugging.md:55", "how": "literal"}]` |
| PYWEBVIEW_TEST | Signals that pywebview is running under the automated pytest suite. | no | pywebview | tests | webview/util.py:319, webview/util.py:327 | no | suppressing window focus stealing and adjusting app root during pytest |  | `[{"where": "script", "at": "tests/conftest.py:21", "how": "literal"}]` |
| KDE_FULL_SESSION | Detects a KDE desktop session so Linux defaults to the Qt backend instead of GTK. | no | pywebview | starts, tests | webview/guilib.py:82 | no | auto-selecting Qt backend on KDE desktops |  |  |
| PYTHONNET_RUNTIME | Chooses whether pythonnet loads .NET Core (coreclr) or .NET Framework (netfx) on Windows. | no | pywebview | starts, tests | webview/util.py:234, webview/util.py:1093, webview/platforms/winforms.py:46 | no | selecting coreclr or netfx .NET runtime on Windows | webview/util.py:246 |  |
| PYTHONNET_CORECLR_RUNTIME_CONFIG | Points pythonnet CoreCLR to webview/lib/pywebview-runtimeconfig.json unless overridden. | no | pywebview | starts, tests | webview/util.py:197 | no | custom CoreCLR runtimeconfig.json path | webview/util.py:197 |  |
| DOTNET_ROOT | Overrides the .NET runtime directory used by pythonnet CoreCLR. | no | pywebview | starts, tests | webview/util.py:205 | no | locating x64 .NET runtime on Windows ARM64 | webview/util.py:205 |  |
| DOTNET_ROOT_X64 | Overrides the x64 .NET runtime directory used by pythonnet CoreCLR. | no | pywebview | starts, tests | webview/util.py:206 | no | locating x64 .NET runtime under emulation on Windows | webview/util.py:206 |  |
| XDG_RUNTIME_DIR | Base directory for single-instance lock files and Unix sockets on Linux/macOS (falls back to tempfile.gettempdir()). | no | pywebview | starts, tests | webview/instance.py:181 | no | per-user runtime directory for single-instance sockets | webview/instance.py:181 |  |
| ANDROID_APP_PATH | Application base directory used by get_app_root() on Android. | no | pywebview | starts, tests | webview/util.py:317 | no | resolving local asset root on Android | webview/util.py:317 |  |
| RESOURCEPATH | macOS py2app bundle resource directory checked by get_app_root(). | no | pywebview | starts | webview/util.py:306 | no | resolving macOS py2app bundle resources |  |  |
| DISPLAY | X11 display socket (for example :99 under Xvfb) used when running Linux GUI tests headlessly. | no | pywebview | tests, starts | .github/workflows/ci.yml:158 | no | X11 display server for Linux GTK and Qt GUI windows |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:158", "how": "variable"}]` |
| QT_QPA_PLATFORM | Qt platform abstraction plugin (set to offscreen in Ubuntu Qt CI). | no | pywebview | tests | .github/workflows/ci.yml:159 | no | headless Qt platform plugin |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:159", "how": "variable"}]` |
| ANDROID_HOME | Path to the Android SDK containing platforms/android-31/android.jar needed to compile interop/android. | no | : | builds | .github/workflows/ci.yml:59 | yes |  |  |  |
| APP_ANDROID_ARCHS | Overrides [app] android.archs in tests/android/buildozer.spec to build only x86_64 in CI. | no | pywebview | builds | .github/workflows/ci.yml:448 | no | overriding Buildozer Android target ABIs | tests/android/buildozer.spec:43 | `[{"where": "ci", "at": ".github/workflows/ci.yml:448", "how": "literal"}]` |
| PYWEBVIEW_ANDROID_TEST_TIMEOUT | Maximum seconds tests/android/ci_check.sh waits for PYWEBVIEW_TEST_RESULT::DONE (default 600). | no | pywebview | tests | tests/android/ci_check.sh:11 | no | custom Android emulator test wait timeout | tests/android/ci_check.sh:11 |  |
| PYWEBVIEW_ANDROID_LOGCAT | File path where tests/android/ci_check.sh writes captured adb logcat output (default logcat.txt). | no | pywebview | tests | tests/android/ci_check.sh:13 | no | custom output path for Android logcat capture | tests/android/ci_check.sh:13 |  |
| PYWEBVIEW_ANDROID_SUMMARY | File path where tests/android/ci_check.sh writes the Markdown run summary (default summary.md). | no | pywebview | tests | tests/android/ci_check.sh:14 | no | custom output path for Android test Markdown summary | tests/android/ci_check.sh:14 |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| assets/ folder (banner.png, logo.png, logo-no-text.png, logo.pdf, logo.svg, testmuai.svg) | Static brand and README media assets; not executable source code or runtime files. |
| VuePress documentation site deployment host (https://pywebview.flowrl.com/) | .github/workflows/docs.yaml merges master into the docs branch on release, and docs/_redirects suggests static hosting, but the external hosting provider/pipeline is configured outside the repository. |
| Host OS web engines (Microsoft Edge WebView2 Runtime, Windows App Runtime, Apple WKWebView, WebKit2GTK, QtWebEngine, Android System WebView) | Native OS runtimes bound dynamically at runtime rather than shipped as repository services; only the .NET/native WebView2 loader DLLs and Android Java interop JAR are committed under webview/lib/. |

### Of the graph

| what | class |
| --- | --- |
| only 11 representative test entry points are listed in entry_points.test out of 266 pytest functions (174 top-level functions and 92 test-class methods) across 45 tests/test_*.py files (plus 6 JavaScript Mocha test suites under tests/smoke_test/tests/) | not_enumerated_bulk |
| 61 standalone single-file Python feature examples under examples/*.py are not enumerated individually in entry_points.main; they are compiled in CI (python -m compileall -q examples tests) and converted into docs/examples/*.md by VuePress | not_enumerated_bulk |
| JS-to-Python API calls (window.pywebview.api.*) are dynamically generated from exposed Python objects at runtime via new Function in webview/js/api.js and dispatched dynamically by name in webview/util.py::js_bridge_call | dynamic_dispatch |
| built-in BottleServer routes GET / and GET /<file:path> in webview/http.py bind to a random free loopback port (or DEFAULT_HTTP_PORT 42001 in non-private mode) and serve caller-supplied local web apps rather than fixed static callers | dynamic_url |
| platform backends dynamically bind to host OS native libraries via PyObjC, PyGObject, QtPy, pythonnet/WebView2, PyWinRT/WinUI 3, and PyJNIus/Android, so cross-language native UI calls cannot be statically linked without host OS SDKs | native_ffi_binding |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| pywebview | pywebview core Python package is not a standalone running service | pywebview is a library imported by host Python applications; only its smoke test dashboard (tests/smoke_test/main.py) and standalone examples are started directly. | not_started |
| pywebview | pywebview has no separate headless pure-unit test command; pytest tests runs the full suite and opens real native webview windows | Although tests/test_util.py (78 tests), tests/test_clr_runtime.py (14 unit tests plus 4 Windows runtime checks), and tests/test_webview2core_header_diff.py (5 Windows unit tests) contain pure headless unit tests, no pytest marker or unit-only command separates them from the GUI integration tests documented in AGENTS.md:172 and docs/contributing/development.md:156. | no_unit_tests |
| pywebview | no debug launcher declared for the pywebview library itself | pywebview is an embedded library; applications enable WebView developer tools at runtime via webview.start(debug=True) or REMOTE_DEBUGGING_PORT. | no_debug |
| pywebview | no fixed HTTP port declared for tests/smoke_test/main.py | tests/smoke_test/main.py passes a Bottle WSGI app to webview.create_window() without http_port, so Window._create_server() binds an OS-assigned ephemeral loopback port rather than a fixed port. | port_not_declared |
| pywebview | lint, format, type-check, compile-check, security audit, and release commands declared in CI and docs | uv run pre-commit run --all-files --show-diff-on-failure (.github/workflows/ci.yml:32), uv run python -m compileall -q examples tests (.github/workflows/ci.yml:36), uv run --no-dev --with mypy mypy webview (.github/workflows/ci.yml:115), pip-audit --strict --desc=auto . (.github/workflows/ci.yml:296), twine check --strict dist/* (.github/workflows/release.yml:35), ruff check --fix . / ruff format . (docs/contributing/development.md:103-104), and PyPI/docs/WebView2 release workflows are outside the five command kinds. | other_kind |
| docs | no test suite declared for the VuePress documentation package | docs/package.json defines only docs:dev and docs:build scripts and no test runner or test files. | no_tests |
| docs | no automated UI tests for Documentation web pages | Only link checking during VuePress build (@vuepress/plugin-links-check) is configured; no browser UI test runner exists. | no_ui_tests |
| : | no Java unit or instrumented tests in interop/android | interop/android contains only lib/src/main/java sources and no test source set; Java behavior is exercised indirectly via the Android pytest APK in tests/android/. | no_tests |
| : | interop/android is a compiled Java library (pywebview-android.jar), not a runnable service | interop/android/build.gradle applies com.android.library and packages classes into webview/lib/pywebview-android.jar for embedding in Android APKs. | not_started |
| : | no debug command for interop/android | interop/android is a static Android library JAR without a standalone runtime entry point. | no_debug |
| examples/flask_app | no automated tests in examples/flask_app | examples/flask_app is a sample skeleton application with no test files or test runner configuration. | no_tests |
| examples/flask_app | no UI tests for Flask example UI | No automated browser or webview test targets examples/flask_app/gui/index.html. | no_ui_tests |
| examples/flask_app | no fixed HTTP port declared for examples/flask_app | examples/flask_app/src/backend/main.py passes the Flask WSGI app to webview.create_window() and calls webview.start() without http_port, letting BottleServer bind an ephemeral loopback port. | port_not_declared |
|  | the repository has no user accounts or login screens | pywebview is a GUI wrapper library; examples/flask_app verifies only an ephemeral per-session webview.token embedded in index.html for CSRF protection, with no user credentials. | no_login |
| docs | documentation hosting deployment pipeline for https://pywebview.flowrl.com/ | .github/workflows/docs.yaml merges master into the docs branch on release, while the external static host build/deploy trigger is configured outside this repository. | outside_repository |
