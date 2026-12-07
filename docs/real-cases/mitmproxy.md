# mitmproxy (`mitmproxy`)

Written by `python tests/references/case_pages.py` from the references in `examples/mitmproxy/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mitmproxy/mitmproxy |
| commit | 046618526875cad96d23043bef78b3ffd422b033 |
| licence | MIT |
| why | An interactive TLS-capable intercepting proxy shipped as one Python distribution with three front ends (the mitmproxy console TUI, the mitmdump CLI and the mitmweb Tornado server whose React/Vite UI is a second npm package of the same name), an in-proxy Flask onboarding app, a Hugo docs site and a release pipeline to PyPI, Docker Hub, S3/R2 and the Microsoft Store; the case proves two units sharing one name, one unit with many parts, committed generated web assets and a symlinked docs tree. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 45 |
| flows | 11 |
| flow steps | 58 |
| modules | 3 |
| entry points | 63 |
| routes joined to callers | 39 |
| external calls | 17 |
| stores | 13 |
| declared commands | 29 |
| proposed commands | 3 |
| environment variables | 33 |
| of which secret | 17 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mitmproxy | altro |  |  |  | Interactive TLS-capable intercepting proxy suite shipping a Python core engine, urwid console TUI, mitmdump CLI, mitmweb Tornado+React web interface, in-proxy CA onboarding app, Hugo docs site, and multi-platform release pipeline. | pyproject.toml, mitmproxy/__init__.py, web/package.json | `[{"at": "pyproject.toml:2", "has": "name = \"mitmproxy\""}, {"at": "web/package.json:2", "has": "\"name\": \"mitmproxy\""}]` |  |  |  |  |  |  |
| Proxy Core | gateway |  | mitmproxy |  | Core asyncio proxy engine handling multi-mode listeners, protocol layers (HTTP/1/2/3, WebSocket, TLS, TCP, UDP, DNS), addon lifecycle, content views, flow serialization, and certificate generation. | mitmproxy/master.py, mitmproxy/addonmanager.py, mitmproxy/options.py, mitmproxy/optmanager.py, mitmproxy/proxy/, mitmproxy/net/, mitmproxy/platform/, mitmproxy/contentviews/, mitmproxy/coretypes/, mitmproxy/utils/, mitmproxy/script/, mitmproxy/command.py, mitmproxy/command_lexer.py, mitmproxy/ctx.py, mitmproxy/eventsequence.py, mitmproxy/exceptions.py, mitmproxy/flowfilter.py, mitmproxy/hooks.py, mitmproxy/log.py, mitmproxy/types.py, mitmproxy/version.py, mitmproxy/test/ | `[{"at": "mitmproxy/master.py:19", "has": "class Master:"}, {"at": "mitmproxy/addons/__init__.py:34", "has": "def default_addons():"}]` |  |  |  |  |  |  |
| Proxy Listeners & Protocol Layers | gateway |  | Proxy Core |  | Mode-specific server instances (regular, transparent, reverse, upstream, SOCKS5, DNS, WireGuard, local redirector, TUN) and sans-IO protocol layers dispatching network traffic. | mitmproxy/addons/proxyserver.py, mitmproxy/proxy/ | `[{"at": "mitmproxy/addons/proxyserver.py:113", "has": "class Proxyserver(ServerManager):"}, {"at": "mitmproxy/proxy/mode_specs.py:189", "has": "class RegularMode(ProxyMode):"}]` |  |  |  |  |  |  |
| Addon Engine & Traffic Addons | funzionalità |  | Proxy Core |  | Hook-driven addon manager, built-in traffic manipulation addons (replay, map local/remote, modify headers/body, blocklist, DNS resolver, script loader, browser launcher, content views, command registry). | mitmproxy/addonmanager.py, mitmproxy/addons/__init__.py, mitmproxy/addons/anticache.py, mitmproxy/addons/anticomp.py, mitmproxy/addons/asgiapp.py, mitmproxy/addons/block.py, mitmproxy/addons/blocklist.py, mitmproxy/addons/browser.py, mitmproxy/addons/clientplayback.py, mitmproxy/addons/command_history.py, mitmproxy/addons/comment.py, mitmproxy/addons/core.py, mitmproxy/addons/cut.py, mitmproxy/addons/disable_h2c.py, mitmproxy/addons/dns_resolver.py, mitmproxy/addons/dumper.py, mitmproxy/addons/errorcheck.py, mitmproxy/addons/export.py, mitmproxy/addons/intercept.py, mitmproxy/addons/keepserving.py, mitmproxy/addons/maplocal.py, mitmproxy/addons/mapremote.py, mitmproxy/addons/modifybody.py, mitmproxy/addons/modifyheaders.py, mitmproxy/addons/next_layer.py, mitmproxy/addons/script.py, mitmproxy/addons/serverplayback.py, mitmproxy/addons/stickyauth.py, mitmproxy/addons/stickycookie.py, mitmproxy/addons/strip_dns_https_records.py, mitmproxy/addons/update_alt_svc.py, mitmproxy/addons/upstream_auth.py, mitmproxy/contentviews/, mitmproxy/script/, mitmproxy/command.py, mitmproxy/flowfilter.py | `[{"at": "mitmproxy/addons/__init__.py:34", "has": "def default_addons():"}, {"at": "mitmproxy/addons/script.py:153", "has": "class ScriptLoader:"}]` |  |  |  |  |  |  |
| Proxy Authentication | autenticazione |  | Proxy Core |  | Optional HTTP Proxy-Authorization and SOCKS5 credential validation supporting single-user pairs, Apache htpasswd files, and LDAP/LDAPS directory binds. | mitmproxy/addons/proxyauth.py, mitmproxy/utils/htpasswd.py | `[{"at": "mitmproxy/addons/proxyauth.py:25", "has": "class ProxyAuth:"}, {"at": "mitmproxy/addons/proxyauth.py:219", "has": "class Ldap(Validator):"}]` |  |  |  |  |  |  |
| TLS Certificate Authority | funzionalità |  | Proxy Core |  | On-the-fly X.509 certificate store and TLS context builder that creates or loads the local mitmproxy CA and signs leaf certificates for intercepted TLS/QUIC connections. | mitmproxy/certs.py, mitmproxy/addons/tlsconfig.py, mitmproxy/net/tls.py, mitmproxy/tls.py | `[{"at": "mitmproxy/certs.py:536", "has": "class CertStore:"}, {"at": "mitmproxy/addons/tlsconfig.py:634", "has": "def get_cert(self, conn_context: context.Context)"}]` |  |  |  |  |  |  |
| Flow | entità |  | Proxy Core | In-Memory Flow Store, Flow Capture Files | Core intercepted traffic record representing HTTP, WebSocket, TCP, UDP, or DNS exchanges together with client/server connection metadata and errors. | mitmproxy/flow.py, mitmproxy/http.py, mitmproxy/tcp.py, mitmproxy/udp.py, mitmproxy/dns.py, mitmproxy/websocket.py, mitmproxy/connection.py, mitmproxy/io/ | `[{"at": "mitmproxy/tools/web/app.py:82", "has": "def flow_to_json(flow: mitmproxy.flow.Flow) -> dict:"}, {"at": "mitmproxy/addons/view.py:146", "has": "class View(collections.abc.Sequence):"}]` |  |  |  |  |  |  |
| In-Memory Flow Store | database |  | Proxy Core |  | In-memory indexed View of captured flows and EventStore of log entries emitting signals to console and web UI subscribers. | mitmproxy/addons/view.py, mitmproxy/addons/eventstore.py | `[{"at": "mitmproxy/addons/view.py:146", "has": "class View(collections.abc.Sequence):"}, {"at": "mitmproxy/addons/eventstore.py:12", "has": "class EventStore:"}]` |  |  |  |  |  |  |
| Config & CA Directory | filesystem |  | Proxy Core |  | User configuration directory (~/.mitmproxy) storing CA keys and certificates, config.yaml options, keys.yaml console bindings, command_history, and wireguard.conf. | mitmproxy/options.py, mitmproxy/certs.py, mitmproxy/addons/command_history.py, mitmproxy/tools/console/keymap.py, mitmproxy/proxy/mode_servers.py, mitmproxy/utils/magisk.py | `[{"at": "mitmproxy/options.py:6", "has": "CONF_DIR = \"~/.mitmproxy\""}, {"at": "mitmproxy/tools/main.py:88", "has": "os.path.join(opts.confdir, \"config.yaml\")"}]` |  |  |  |  |  |  |
| Flow Capture Files | filesystem |  | Proxy Core |  | Disk files for streaming/reading .mitm tnetstring captures, exporting HAR archives, logging TLS session keys (SSLKEYLOGFILE), and writing static web viewer dumps. | mitmproxy/addons/save.py, mitmproxy/addons/savehar.py, mitmproxy/addons/readfile.py, mitmproxy/tools/web/static_viewer.py, mitmproxy/net/tls.py | `[{"at": "mitmproxy/addons/save.py:100", "has": "f = new_log_file.open(_mode(ctx.options.save_stream_file))"}, {"at": "mitmproxy/addons/readfile.py:64", "has": "with open(path, \"rb\") as f:"}]` |  |  |  |  |  |  |
| mitmproxy Console | applicazione |  | mitmproxy | Terminal | Interactive urwid terminal user interface launched via the `mitmproxy` console script for live flow inspection, interception, editing, and command execution. | mitmproxy/tools/console/, mitmproxy/tools/main.py::mitmproxy, mitmproxy/tools/cmdline.py | `[{"at": "pyproject.toml:103", "has": "mitmproxy = \"mitmproxy.tools.main:mitmproxy\""}, {"at": "mitmproxy/tools/console/master.py:37", "has": "class ConsoleMaster(master.Master):"}]` |  |  |  |  |  |  |
| Console Flow List & Inspector | schermata |  | mitmproxy Console | Terminal | Primary urwid TUI screens for browsing captured flows, inspecting request/response/detail tabs, and editing headers, cookies, forms, query parameters, and bodies. | mitmproxy/tools/console/window.py, mitmproxy/tools/console/flowlist.py, mitmproxy/tools/console/flowview.py, mitmproxy/tools/console/flowdetailview.py, mitmproxy/tools/console/grideditor/ | `[{"at": "mitmproxy/tools/console/window.py:56", "has": "flowlist=flowlist.FlowListBox(master),"}, {"at": "mitmproxy/tools/console/window.py:57", "has": "flowview=flowview.FlowView(master),"}]` |  |  |  |  |  |  |
| Console Options, Commands & Event Log | schermata |  | mitmproxy Console | Terminal | Secondary urwid TUI views for editing options, browsing/running commands, viewing keybindings and help, and tailing the event log. | mitmproxy/tools/console/options.py, mitmproxy/tools/console/commands.py, mitmproxy/tools/console/commander/, mitmproxy/tools/console/eventlog.py, mitmproxy/tools/console/keybindings.py, mitmproxy/tools/console/help.py, mitmproxy/tools/console/statusbar.py | `[{"at": "mitmproxy/tools/console/window.py:60", "has": "options=options.Options(master),"}, {"at": "mitmproxy/tools/console/window.py:62", "has": "eventlog=eventlog.EventLog(master),"}]` |  |  |  |  |  |  |
| mitmdump CLI | applicazione |  | mitmproxy | Terminal | Headless command-line proxy interface launched via `mitmdump` for scripted traffic interception, terminal dumping, and reading/writing capture files. | mitmproxy/tools/dump.py, mitmproxy/tools/main.py::mitmdump, mitmproxy/tools/cmdline.py | `[{"at": "pyproject.toml:104", "has": "mitmdump = \"mitmproxy.tools.main:mitmdump\""}, {"at": "mitmproxy/tools/dump.py:10", "has": "class DumpMaster(master.Master):"}]` |  |  |  |  |  |  |
| mitmweb Server | servizio o API |  | mitmproxy |  | Tornado HTTP and WebSocket server launched via `mitmweb` (default 127.0.0.1:8081) serving the compiled React UI, authentication wall, REST API, and live update stream. | mitmproxy/tools/web/, mitmproxy/tools/main.py::mitmweb | `[{"at": "pyproject.toml:105", "has": "mitmweb = \"mitmproxy.tools.main:mitmweb\""}, {"at": "mitmproxy/tools/web/master.py:27", "has": "class WebMaster(master.Master):"}]` |  |  |  |  |  |  |
| Web Auth & Login Page | autenticazione |  | mitmweb Server | Web Browser | Token and password authentication gate protecting all mitmweb HTTP/WebSocket handlers via signed cookies, login.html form, query token, or Bearer header. | mitmproxy/tools/web/webaddons.py, mitmproxy/tools/web/templates/login.html, mitmproxy/tools/web/app.py::AuthRequestHandler, mitmproxy/tools/web/app.py::IndexHandler | `[{"at": "mitmproxy/tools/web/app.py:224", "has": "class AuthRequestHandler(tornado.web.RequestHandler):"}, {"at": "mitmproxy/tools/web/webaddons.py:22", "has": "class WebAuth:"}]` | GET /, POST / |  |  |  |  |  |
| Web Flow API | servizio o API |  | mitmweb Server |  | Tornado REST endpoints for listing, dumping, uploading, editing, resuming, killing, duplicating, replaying, reverting, deleting, and inspecting flow content. | mitmproxy/tools/web/app.py::Flows, mitmproxy/tools/web/app.py::DumpFlows, mitmproxy/tools/web/app.py::FlowHandler, mitmproxy/tools/web/app.py::ResumeFlows, mitmproxy/tools/web/app.py::KillFlows, mitmproxy/tools/web/app.py::ResumeFlow, mitmproxy/tools/web/app.py::KillFlow, mitmproxy/tools/web/app.py::DuplicateFlow, mitmproxy/tools/web/app.py::ReplayFlow, mitmproxy/tools/web/app.py::RevertFlow, mitmproxy/tools/web/app.py::FlowContent, mitmproxy/tools/web/app.py::FlowContentView, mitmproxy/tools/web/app.py::ClearAll | `[{"at": "mitmproxy/tools/web/app.py:896", "has": "(r\"/flows(?:\\.json)?\", Flows),"}, {"at": "mitmproxy/tools/web/app.py:900", "has": "(r\"/flows/(?P<flow_id>[0-9a-f\\-]+)\", FlowHandler),"}]` | GET /flows, GET /flows/dump, POST /flows/dump, POST /flows/resume, POST /flows/kill, PUT /flows/<flow_id>, DELETE /flows/<flow_id>, POST /flows/<flow_id>/resume, POST /flows/<flow_id>/kill, POST /flows/<flow_id>/duplicate, POST /flows/<flow_id>/replay, POST /flows/<flow_id>/revert, GET /flows/<flow_id>/<message>/content.data, POST /flows/<flow_id>/<message>/content.data, GET /flows/<flow_id>/<message>/content/<content_view>, POST /clear |  |  |  |  |  |
| Web Control & State API | servizio o API |  | mitmweb Server |  | Tornado REST endpoints for runtime state, options reading/updating, command listing/execution, event log, filter help, and local OS process listing/icons. | mitmproxy/tools/web/app.py::State, mitmproxy/tools/web/app.py::Options, mitmproxy/tools/web/app.py::SaveOptions, mitmproxy/tools/web/app.py::Commands, mitmproxy/tools/web/app.py::ExecuteCommand, mitmproxy/tools/web/app.py::Events, mitmproxy/tools/web/app.py::FilterHelp, mitmproxy/tools/web/app.py::ProcessList, mitmproxy/tools/web/app.py::ProcessImage | `[{"at": "mitmproxy/tools/web/app.py:909", "has": "(r\"/options(?:\\.json)?\", Options),"}, {"at": "mitmproxy/tools/web/app.py:911", "has": "(r\"/state(?:\\.json)?\", State),"}]` | GET /state, GET /options, PUT /options, POST /options/save, GET /commands, POST /commands/<cmd>, GET /events, GET /filter-help, GET /processes, GET /executable-icon |  |  |  |  |  |
| Web Live Updates WebSocket | servizio o API |  | mitmweb Server |  | WebSocket broadcaster at /updates pushing real-time flow, event log, option, and proxy server state deltas and handling per-client filter updates. | mitmproxy/tools/web/app.py::ClientConnection, mitmproxy/tools/web/app.py::WebSocketEventBroadcaster, mitmproxy/tools/web/master.py::WebMaster | `[{"at": "mitmproxy/tools/web/app.py:892", "has": "(r\"/updates\", ClientConnection),"}, {"at": "mitmproxy/tools/web/master.py:58", "has": "app.ClientConnection.broadcast_flow(\"flows/add\", flow)"}]` | GET /updates |  |  |  |  |  |
| mitmweb UI | applicazione |  | mitmproxy | Web Browser | React, Redux Toolkit, and TypeScript single-page web application in web/ bundled by Vite into mitmproxy/tools/web/ and also usable as a static offline flow viewer. | web/package.json, web/index.html, web/vite.config.ts, web/src/ | `[{"at": "web/src/js/app.tsx:37", "has": "<Provider store={store}>"}, {"at": "web/vite.config.ts:15", "has": "outDir: \"../mitmproxy/tools/web\","}]` |  |  |  |  |  |  |
| Flow List & Detail Screen | schermata |  | mitmweb UI | Web Browser | Primary web UI workspace displaying the virtualized flow table, request/response/WebSocket/DNS/TCP/UDP/connection/timing tabs, content views, editors, and flow action toolbars. | web/src/js/components/MainView.tsx, web/src/js/components/FlowTable.tsx, web/src/js/components/FlowTable/, web/src/js/components/FlowView.tsx, web/src/js/components/FlowView/, web/src/js/components/contentviews/, web/src/js/components/editors/, web/src/js/components/Header/FlowListMenu.tsx, web/src/js/components/Header/FlowMenu.tsx, web/src/js/components/Header/FileMenu.tsx | `[{"at": "web/src/js/components/MainView.tsx:23", "has": "{hasFlows ? <FlowTable /> : <CaptureSetup />}"}, {"at": "web/src/js/components/MainView.tsx:27", "has": "<FlowView key=\"flowDetails\" />"}]` |  |  |  |  |  |  |
| Capture Modes Screen | schermata |  | mitmweb UI | Web Browser | Web UI tab and onboarding screen for toggling and configuring proxy modes (regular, local app capture, WireGuard QR code, reverse, SOCKS5, DNS, transparent, upstream). | web/src/js/components/Modes.tsx, web/src/js/components/Modes/, web/src/js/components/Header/CaptureMenu.tsx | `[{"at": "web/src/js/components/MainView.tsx:20", "has": "<Modes />"}, {"at": "web/src/js/components/Modes/LocalDropdown.tsx:167", "has": "src={`./executable-icon?path=${option.executable}`}"}]` |  |  |  |  |  |  |
| Options, Command Bar & Event Log | schermata |  | mitmweb UI | Web Browser | Web UI controls for the header tabs, interactive command bar, options editor modal, filter documentation popover, and live event log pane. | web/src/js/components/Header.tsx, web/src/js/components/Header/OptionMenu.tsx, web/src/js/components/Header/FilterDocs.tsx, web/src/js/components/Header/FilterInput.tsx, web/src/js/components/Header/ConnectionIndicator.tsx, web/src/js/components/Header/MenuToggle.tsx, web/src/js/components/Modal/, web/src/js/components/CommandBar.tsx, web/src/js/components/EventLog.tsx, web/src/js/components/EventLog/, web/src/js/components/Footer.tsx, web/src/js/components/common/, web/src/js/components/helpers/ | `[{"at": "web/src/js/components/Header.tsx:21", "has": "export default function Header()"}, {"at": "web/src/js/components/CommandBar.tsx:130", "has": "export default function CommandBar()"}]` |  |  |  |  |  |  |
| Web Frontend State & Backend Client | funzionalità |  | mitmweb UI |  | Redux store slices, WebSocket/Static backend adapters, XSRF-aware fetchApi HTTP client, URL hash state sync, and PEG filter/command parsers. | web/src/js/app.tsx, web/src/js/components/ProxyApp.tsx, web/src/js/ducks/, web/src/js/backends/, web/src/js/flow/, web/src/js/filt/, web/src/js/utils.ts, web/src/js/urlState.ts | `[{"at": "web/src/js/backends/websocket.tsx:45", "has": "export default class WebsocketBackend {"}, {"at": "web/src/js/utils.ts:93", "has": "export function fetchApi("}]` |  |  |  |  |  |  |
| Onboarding App | applicazione |  | mitmproxy | Web Browser | In-proxy Flask WSGI application intercepted at mitm.it providing OS-specific setup instructions and downloads for mitmproxy CA certificates and the Magisk module. | mitmproxy/addons/onboarding.py, mitmproxy/addons/onboardingapp/ | `[{"at": "mitmproxy/addons/onboarding.py:5", "has": "APP_HOST = \"mitm.it\""}, {"at": "mitmproxy/addons/onboardingapp/__init__.py:10", "has": "app = Flask(__name__)"}]` |  |  |  |  |  |  |
| CA Certificate Download Page | schermata |  | Onboarding App | Web Browser | HTML page and certificate download routes (/cert/pem, /cert/p12, /cert/cer, /cert/magisk) served by the in-proxy Flask onboarding app. | mitmproxy/addons/onboardingapp/__init__.py, mitmproxy/addons/onboardingapp/templates/, mitmproxy/addons/onboardingapp/static/ | `[{"at": "mitmproxy/addons/onboardingapp/__init__.py:15", "has": "@app.route(\"/\")"}, {"at": "mitmproxy/addons/onboardingapp/__init__.py:20", "has": "@app.route(\"/cert/pem\")"}]` | GET /, GET /cert/pem, GET /cert/p12, GET /cert/cer, GET /cert/magisk |  |  |  |  |  |
| Documentation Site | applicazione |  | mitmproxy | Web Browser | Hugo static documentation website in docs/ with Python generator scripts that import mitmproxy to emit options, commands, events, and pdoc API pages. | docs/ | `[{"at": "docs/src/config.toml:3", "has": "title = \"mitmproxy.org docs\""}, {"at": "docs/build.py:21", "has": "subprocess.run([\"hugo\"], cwd=here / \"src\", check=True)"}]` |  |  |  |  |  |  |
| Release & Packaging | altro |  | mitmproxy |  | Build, code-generation, Docker containerization, PyInstaller/macOS/Windows packaging, and multi-channel deployment automation in release/, web/gen/, and .github/workflows/. | release/, web/gen/, .github/workflows/ | `[{"at": "release/deploy.py:39", "has": "f\"s3://snapshots.mitmproxy.org/{upload_dir}\","}, {"at": "release/docker/Dockerfile:27", "has": "CMD [\"mitmproxy\"]"}]` |  |  |  |  |  |  |
| Proxy Operator | attore | external |  |  | Developer, tester, or security engineer running mitmproxy, mitmdump, or mitmweb to intercept, inspect, and modify traffic. |  | `[{"at": "mitmproxy/tools/web/templates/login.html:26", "has": "To access mitmproxy, please enter the password or authentication token printed in the console."}]` |  | pyproject.toml:103, mitmproxy/tools/web/templates/login.html:26 |  |  |  |  |
| Proxied Client User | attore | external |  |  | User or client application routing HTTP/HTTPS, WebSocket, TCP, UDP, or DNS traffic through mitmproxy or downloading the CA certificate from mitm.it. |  | `[{"at": "mitmproxy/addons/onboardingapp/templates/index.html:6", "has": "Install mitmproxy's Certificate Authority"}]` |  | mitmproxy/addons/onboarding.py:5, mitmproxy/addons/proxyauth.py:36 |  |  |  |  |
| Maintainer | attore | external |  |  | Project maintainer dispatching release workflows and pushing release tags. |  | `[{"at": ".github/workflows/release.yml:33", "has": "run: ./release/release.py"}]` |  | .github/workflows/release.yml:4 |  |  |  |  |
| Terminal | dispositivo | external |  |  | POSIX or Windows terminal emulator hosting the mitmproxy urwid console TUI and mitmdump CLI. |  | `[{"at": "pyproject.toml:14", "has": "\"Environment :: Console :: Curses\","}]` |  | pyproject.toml:14, mitmproxy/tools/console/master.py:14 |  |  |  |  |
| Web Browser | dispositivo | external |  |  | Desktop or mobile web browser accessing mitmweb, the mitm.it CA onboarding page, or the documentation site. |  | `[{"at": "mitmproxy/tools/web/webaddons.py:111", "has": "success = open_browser(master.web_url)"}]` |  | mitmproxy/tools/web/webaddons.py:123, web/index.html:1 |  |  |  |  |
| Upstream Target Server | servizio o API | external |  |  | Any external origin server or upstream proxy to which mitmproxy opens outbound connections on behalf of proxied clients. |  | `[{"at": "mitmproxy/proxy/server.py:182", "has": "async def open_connection(self, command: commands.OpenConnection)"}]` |  | mitmproxy/proxy/server.py:182, mitmproxy/addons/dns_resolver.py:116 | piattaforma di integrazione | destination origin server or upstream proxy receiving forwarded traffic | outbound TCP, TLS, HTTP/1/2/3, UDP, and DNS client connections |  |
| LDAP Directory Server | autenticazione | external |  |  | External LDAP/LDAPS directory server optionally configured via the proxyauth option to authenticate proxy clients. |  | `[{"at": "mitmproxy/addons/proxyauth.py:235", "has": "server = ldap3.Server(url, port=port, use_ssl=use_ssl)"}]` |  | mitmproxy/addons/proxyauth.py:235 | provider | optional directory server validating proxy client credentials | LDAP or LDAPS bind and subtree search via ldap3 |  |
| AWS S3 | servizio o API | external |  |  | Amazon S3 buckets (snapshots.mitmproxy.org and docs.mitmproxy.org) hosting CI snapshots and documentation. |  | `[{"at": "release/deploy.py:39", "has": "f\"s3://snapshots.mitmproxy.org/{upload_dir}\","}]` |  | release/deploy.py:39, release/deploy.py:87 | provider | object storage for snapshot binaries and static documentation | AWS CLI s3 sync commands in release/deploy.py and docs upload scripts | aws.s3 |
| AWS CloudFront | servizio o API | external |  |  | Amazon CloudFront distribution serving docs.mitmproxy.org and invalidated after doc uploads. |  | `[{"at": "release/deploy.py:93", "has": "\"cloudfront\","}]` |  | release/deploy.py:93 | provider | CDN cache invalidation for docs.mitmproxy.org | AWS CLI cloudfront create-invalidation calls in release/deploy.py | aws.cloudfront |
| Cloudflare R2 | servizio o API | external |  |  | Cloudflare R2 bucket hosting tagged release binaries for downloads.mitmproxy.org. |  | `[{"at": "release/deploy.py:55", "has": "r2.cloudflarestorage.com"}]` |  | release/deploy.py:55 | provider | release binary storage behind downloads.mitmproxy.org | S3-compatible AWS CLI sync in release/deploy.py | cloudflare.r2 |
| PyPI | servizio o API | external |  |  | Python Package Index receiving tagged mitmproxy wheel releases. |  | `[{"at": "release/deploy.py:73", "has": "subprocess.check_call([\"twine\", \"upload\", whl])"}]` |  | release/deploy.py:73 | provider | Python package registry for distributing mitmproxy wheels | twine upload in release/deploy.py |  |
| Docker Hub | servizio o API | external |  |  | Docker Hub registry receiving multi-architecture mitmproxy container images. |  | `[{"at": ".github/workflows/main.yml:280", "has": "mitmproxy/mitmproxy"}]` |  | .github/workflows/main.yml:280, release/release.py:197 | provider | container registry publishing mitmproxy/mitmproxy images | docker/build-push-action in CI and Hub v2 API check in release/release.py | docker-hub |
| GitHub Container Registry | servizio o API | external |  |  | GitHub Container Registry hosting multi-architecture mitmproxy images with build provenance. |  | `[{"at": ".github/workflows/main.yml:281", "has": "ghcr.io/mitmproxy/mitmproxy"}]` |  | .github/workflows/main.yml:269, .github/workflows/main.yml:281 | provider | OCI container registry publishing ghcr.io/mitmproxy/mitmproxy images | docker/build-push-action and provenance attestation in CI |  |
| Microsoft Store | servizio o API | external |  |  | Microsoft Store Dev Center API receiving mitmproxy Windows MSIX submissions. |  | `[{"at": "release/deploy-microsoft-store.py:110", "has": "conn = http.client.HTTPSConnection(\"manage.devcenter.microsoft.com\")"}]` |  | release/deploy-microsoft-store.py:71, release/deploy-microsoft-store.py:110 | provider | Windows app store publishing MSIX installer packages | OAuth2 token request and Dev Center submission REST API |  |
| Apple Notary Service | servizio o API | external |  |  | Apple notarization service used during macOS release builds to notarize mitmproxy.app. |  | `[{"at": "release/build.py:181", "has": "\"notarytool\","}]` |  | release/build.py:181 | provider | macOS app bundle notarization service | xcrun notarytool CLI invocation in release/build.py |  |
| Codecov | servizio o API | external |  |  | Codecov service receiving Python coverage.xml and web coverage-final.json reports from GitHub Actions. |  | `[{"at": ".github/workflows/main.yml:63", "has": "uses: codecov/codecov-action"}]` |  | .github/workflows/main.yml:63, .github/workflows/main.yml:175, codecov.yml | provider | CI code coverage reporting for Python and web test suites | codecov/codecov-action uploads in CI | codecov |
| GitHub | servizio o API | external |  |  | GitHub repository and Actions platform running CI, autofix, and release automation. |  | `[{"at": ".github/workflows/main.yml:1", "has": "name: CI"}]` |  | .github/workflows/main.yml:1, .github/workflows/release.yml:1 | provider | source hosting, CI/CD execution, and release status verification | GitHub Actions workflows and GraphQL queries via gh CLI | github |

## 4. Flows

### Intercept and inspect network traffic

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Proxied Client User, Proxy Listeners & Protocol Layers, Config & CA Directory, TLS Certificate Authority, Addon Engine & Traffic Addons, Upstream Target Server, In-Memory Flow Store, Console Flow List & Inspector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Proxied Client User | Client sends HTTP, HTTPS, WebSocket, TCP, UDP, or DNS traffic through a configured proxy mode |

**Effects**

| node | what |
| --- | --- |
| Upstream Target Server | Receives the proxied or modified request and returns its response through mitmproxy |
| In-Memory Flow Store | Records the completed or intercepted flow for inspection in console or web UI |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxied Client User | Proxy Listeners & Protocol Layers | proxied network connection and protocol frames | attiva | mitmproxy/proxy/mode_servers.py:129 | async def start(self) -> None: |
| 2 | Config & CA Directory | TLS Certificate Authority | mitmproxy CA certificate and private key | legge | mitmproxy/addons/tlsconfig.py:510 | self.certstore = certs.CertStore.from_store( |
| 3 | Proxy Listeners & Protocol Layers | TLS Certificate Authority | TLS handshake context for dynamic leaf certificate generation | chiama | mitmproxy/addons/tlsconfig.py:634 | def get_cert(self, conn_context: context.Context) |
| 4 | Proxy Listeners & Protocol Layers | Addon Engine & Traffic Addons | protocol lifecycle hook events and Flow objects | chiama | mitmproxy/proxy/mode_servers.py:73 | await self.master.addons.handle_lifecycle(hook) |
| 5 | Proxy Listeners & Protocol Layers | Upstream Target Server | outbound TCP/TLS/HTTP/UDP connection and forwarded payload | chiama | mitmproxy/proxy/server.py:182 | async def open_connection(self, command: commands.OpenConnection) |
| 6 | Addon Engine & Traffic Addons | In-Memory Flow Store | captured Flow entries | scrive | mitmproxy/addons/view.py:511 | def add(self, flows: Sequence[mitmproxy.flow.Flow]) -> None: |
| 7 | In-Memory Flow Store | Console Flow List & Inspector | filtered and ordered flow list for terminal rendering | legge | mitmproxy/tools/console/window.py:56 | flowlist=flowlist.FlowListBox(master), |

### Authenticate and manage flows in mitmweb

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Proxy Operator, Web Auth & Login Page, Flow List & Detail Screen, Web Frontend State & Backend Client, Web Flow API, In-Memory Flow Store, Web Live Updates WebSocket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Proxy Operator | Opens mitmweb in a browser, authenticates with the startup token or password, and inspects or edits flows |

**Effects**

| node | what |
| --- | --- |
| In-Memory Flow Store | Flows are resumed, killed, edited, duplicated, replayed, reverted, uploaded, or cleared |
| Flow List & Detail Screen | Browser UI stays synchronized via WebSocket deltas |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxy Operator | Web Auth & Login Page | startup token or password via login form, query string, or Bearer header | attiva | mitmproxy/tools/web/app.py:259 | if not self.settings["is_valid_password"](password): |
| 2 | Web Auth & Login Page | Flow List & Detail Screen | signed auth cookie and mitmweb SPA index.html | chiama | mitmproxy/tools/web/app.py:366 | self.render("../index.html") |
| 3 | Flow List & Detail Screen | Web Frontend State & Backend Client | user flow actions (resume, kill, edit, duplicate, replay, delete, clear) | chiama | web/src/js/ducks/flows/_backend_actions.ts:10 | fetchApi(`/flows/${flow.id}/resume`, { method: "POST" }), |
| 4 | Web Frontend State & Backend Client | Web Flow API | authenticated HTTP REST requests with XSRF token | chiama | web/src/js/ducks/flows/_backend_actions.ts:76 | return () => fetchApi.put(`/flows/${flow.id}`, data); |
| 5 | Web Flow API | In-Memory Flow Store | flow mutations (update, resume, kill, remove, add, clear) | scrive | mitmproxy/tools/web/app.py:641 | self.view.update([flow]) |
| 6 | In-Memory Flow Store | Web Live Updates WebSocket | View add/update/remove/refresh signals | legge | mitmproxy/tools/web/master.py:31 | self.view.sig_view_add.connect(self._sig_view_add) |
| 7 | Web Live Updates WebSocket | Web Frontend State & Backend Client | JSON flow/event/option/state delta messages over /updates | trasferisce | web/src/js/backends/websocket.tsx:65 | "/updates", |

### Authenticate proxy clients against LDAP or credentials

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Proxied Client User, Proxy Listeners & Protocol Layers, Proxy Authentication, LDAP Directory Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Proxied Client User | Client sends Proxy-Authorization HTTP Basic header or SOCKS5 username/password credentials |

**Effects**

| node | what |
| --- | --- |
| Proxy Authentication | Allows the connection or responds with HTTP 407/401 or SOCKS5 auth rejection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxied Client User | Proxy Listeners & Protocol Layers | HTTP CONNECT/request headers or SOCKS5 credentials | attiva | mitmproxy/addons/proxyauth.py:70 | def http_connect(self, f: http.HTTPFlow) -> None: |
| 2 | Proxy Listeners & Protocol Layers | Proxy Authentication | flow or SOCKS5 auth hook payload | chiama | mitmproxy/addons/proxyauth.py:85 | def authenticate_http(self, f: http.HTTPFlow) -> bool: |
| 3 | Proxy Authentication | LDAP Directory Server | LDAP bind and subtree user search credentials | chiama | mitmproxy/addons/proxyauth.py:295 | c = ldap3.Connection( |

### Install mitmproxy CA certificate via onboarding app

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Proxied Client User, Proxy Listeners & Protocol Layers, CA Certificate Download Page, Config & CA Directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Proxied Client User | Visits http://mitm.it through mitmproxy and clicks a certificate download button |

**Effects**

| node | what |
| --- | --- |
| CA Certificate Download Page | Returns the platform CA certificate (.pem, .cer, .p12) or Magisk zip module |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxied Client User | Proxy Listeners & Protocol Layers | HTTP request to mitm.it | attiva | mitmproxy/addons/onboarding.py:32 | async def request(self, f): |
| 2 | Proxy Listeners & Protocol Layers | CA Certificate Download Page | WSGI request dispatched for host mitm.it | chiama | mitmproxy/addons/onboarding.py:12 | super().__init__(app, APP_HOST, None) |
| 3 | Config & CA Directory | CA Certificate Download Page | mitmproxy-ca-cert files and generated Magisk zip archive | legge | mitmproxy/addons/onboardingapp/__init__.py:57 | with open(p, "rb") as f: |

### Configure capture modes and execute commands in mitmweb

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Proxy Operator, Capture Modes Screen, Options, Command Bar & Event Log, Web Frontend State & Backend Client, Web Control & State API, Addon Engine & Traffic Addons, Proxy Listeners & Protocol Layers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Proxy Operator | Toggles proxy capture modes, edits options, or runs a mitmproxy command in mitmweb |

**Effects**

| node | what |
| --- | --- |
| Proxy Listeners & Protocol Layers | Starts or stops mode server instances according to updated mode options |
| Addon Engine & Traffic Addons | Executes the requested mitmproxy command and updates runtime options |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxy Operator | Capture Modes Screen | proxy mode selection and local process filter | attiva | web/src/js/ducks/modes/utils.ts:42 | const response = await fetchApi.put("/options", { |
| 2 | Capture Modes Screen | Web Frontend State & Backend Client | mode option update and active process query | chiama | web/src/js/ducks/processes.ts:21 | const response = await fetchApi("/processes"); |
| 3 | Proxy Operator | Options, Command Bar & Event Log | option values or command bar invocation | attiva | web/src/js/components/CommandBar.tsx:204 | .post(`/commands/${cmd}`, { arguments: args }) |
| 4 | Options, Command Bar & Event Log | Web Frontend State & Backend Client | REST requests for /options, /commands, and /commands/<cmd> | chiama | web/src/js/ducks/options.ts:56 | const response = await fetchApi.put("/options", { |
| 5 | Web Frontend State & Backend Client | Web Control & State API | HTTP calls to /options, /commands, /state, and /processes | chiama | mitmproxy/tools/web/app.py:809 | def put(self): |
| 6 | Web Control & State API | Addon Engine & Traffic Addons | option updates and command registry execution | chiama | mitmproxy/tools/web/app.py:788 | result = self.master.commands.call_strings(cmd, args) |
| 7 | Addon Engine & Traffic Addons | Proxy Listeners & Protocol Layers | updated proxy mode specifications | chiama | mitmproxy/addons/proxyserver.py:301 | self.servers.update(modes), |

### Save, replay and export captured flows

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Proxy Operator, mitmdump CLI, Addon Engine & Traffic Addons, In-Memory Flow Store, Flow Capture Files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Proxy Operator | Runs mitmdump with -w/-r or executes save.file / save.har / static_viewer commands |

**Effects**

| node | what |
| --- | --- |
| Flow Capture Files | Persists captured flows as .mitm streams, HAR JSON files, or static viewer bundles |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxy Operator | mitmdump CLI | CLI options for flow capture, filter, and replay files | attiva | mitmproxy/tools/main.py:153 | def mitmdump(args=None) |
| 2 | mitmdump CLI | Addon Engine & Traffic Addons | configured Save, SaveHar, and ReadFileStdin addons | chiama | mitmproxy/tools/dump.py:19 | self.addons.add(*addons.default_addons()) |
| 3 | Addon Engine & Traffic Addons | Flow Capture Files | serialized .mitm flow stream, HAR JSON, or static viewer files | scrive | mitmproxy/addons/save.py:139 | with open(_path(path), _mode(path)) as f: |
| 4 | Flow Capture Files | Addon Engine & Traffic Addons | saved .mitm flow records read back for replay or inspection | legge | mitmproxy/addons/readfile.py:64 | with open(path, "rb") as f: |
| 5 | In-Memory Flow Store | Flow Capture Files | serialized Flow records mirrored between memory and disk dump files | stessa informazione | mitmproxy/tools/web/app.py:524 | fw = io.FlowWriter(bio) |

### Load configuration, keymaps and command history

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Proxy Operator, mitmproxy Console, Config & CA Directory, Addon Engine & Traffic Addons, Console Options, Commands & Event Log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Proxy Operator | Starts mitmproxy console and executes interactive commands |

**Effects**

| node | what |
| --- | --- |
| Config & CA Directory | Reads user YAML configuration and keybindings and appends executed commands to command_history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxy Operator | mitmproxy Console | CLI flags and interactive keyboard commands | attiva | mitmproxy/tools/main.py:146 | def mitmproxy(args=None) |
| 2 | Config & CA Directory | Addon Engine & Traffic Addons | config.yaml options and saved command_history entries | legge | mitmproxy/tools/main.py:86 | optmanager.load_paths( |
| 3 | Config & CA Directory | Console Options, Commands & Event Log | custom keys.yaml keybindings | legge | mitmproxy/tools/console/keymap.py:211 | with open(p, encoding="utf8") as f: |
| 4 | Addon Engine & Traffic Addons | Config & CA Directory | appended command_history lines | scrive | mitmproxy/addons/command_history.py:58 | with self.history_file.open("a") as f: |

### Sync web frontend generated code and bundle

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, dati |
| nodes | Proxy Operator, Release & Packaging, Addon Engine & Traffic Addons, Web Frontend State & Backend Client, mitmweb UI, mitmweb Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Proxy Operator | Runs web/gen/all or npm run ci-build-release to regenerate shared types and static assets |

**Effects**

| node | what |
| --- | --- |
| mitmweb Server | Receives updated compiled static JS/CSS and index.html under mitmproxy/tools/web/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxy Operator | Release & Packaging | code generation and Vite release build commands | attiva | web/gen/all:7 | for file in "$script_dir"/*.py; do |
| 2 | Addon Engine & Traffic Addons | Release & Packaging | Python option definitions and backend state schema | legge | web/gen/options_js.py:36 | o = options.Options() |
| 3 | Release & Packaging | Web Frontend State & Backend Client | generated _options_gen.ts and backend consts.ts | scrive | web/gen/options_js.py:16 | filename = here / "../src/js/ducks/_options_gen.ts" |
| 4 | mitmweb UI | mitmweb Server | compiled Vite production assets in mitmproxy/tools/web/ | trasferisce | web/vite.config.ts:15 | outDir: "../mitmproxy/tools/web", |

### Run CI tests and upload coverage

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Release & Packaging, Proxy Core, mitmweb UI, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | Push, pull request, or merge group triggers .github/workflows/main.yml |

**Effects**

| node | what |
| --- | --- |
| Codecov | Receives Python and web frontend test coverage reports |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Release & Packaging | workflow trigger for test, tox, and test-web-ui jobs | attiva | .github/workflows/main.yml:37 | test: |
| 2 | Release & Packaging | Proxy Core | tox/pytest execution across Python 3.12-3.15 | chiama | .github/workflows/main.yml:62 | run: tox -e py |
| 3 | Release & Packaging | mitmweb UI | npm ci and npm test (eslint, tsc, jest) | chiama | .github/workflows/main.yml:174 | run: npm test |
| 4 | Release & Packaging | Codecov | coverage.xml and web/coverage/coverage-final.json reports | scrive | .github/workflows/main.yml:66 | files: ./coverage.xml |

### Build, sign and deploy releases

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub, Release & Packaging, Apple Notary Service, AWS S3, Cloudflare R2, PyPI, Docker Hub, GitHub Container Registry, Microsoft Store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | Dispatches release.yml or pushes a version tag triggering CI build and deploy jobs |

**Effects**

| node | what |
| --- | --- |
| PyPI | Publishes the new mitmproxy Python wheel |
| Docker Hub | Publishes updated multi-arch container images |
| Microsoft Store | Submits the signed Windows MSIX package |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub | workflow_dispatch version input or git tag push | attiva | .github/workflows/release.yml:33 | run: ./release/release.py |
| 2 | GitHub | Release & Packaging | CI build, deploy-docker, and deploy job invocations | chiama | .github/workflows/main.yml:361 | run: ./release/deploy.py |
| 3 | Release & Packaging | Apple Notary Service | signed macOS mitmproxy.app zip for notarization | chiama | release/build.py:181 | "notarytool", |
| 4 | Release & Packaging | AWS S3 | standalone binaries and installers synced to snapshots.mitmproxy.org | scrive | release/deploy.py:39 | f"s3://snapshots.mitmproxy.org/{upload_dir}", |
| 5 | Release & Packaging | Cloudflare R2 | tagged release binaries synced to downloads.mitmproxy.org | scrive | release/deploy.py:55 | r2.cloudflarestorage.com |
| 6 | Release & Packaging | PyPI | built mitmproxy wheel via twine upload | scrive | release/deploy.py:73 | subprocess.check_call(["twine", "upload", whl]) |
| 7 | Release & Packaging | Docker Hub | multi-arch linux/amd64 and linux/arm64 images | scrive | .github/workflows/main.yml:280 | mitmproxy/mitmproxy |
| 8 | Release & Packaging | GitHub Container Registry | multi-arch OCI images and build provenance attestation | scrive | .github/workflows/main.yml:281 | ghcr.io/mitmproxy/mitmproxy |
| 9 | Release & Packaging | Microsoft Store | OAuth2 token request and MSIX submission zip | scrive | release/deploy-microsoft-store.py:112 | request("GET", f"/v1.0/my/applications/{app_id}") |

### Build and publish documentation site

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Documentation Site, Addon Engine & Traffic Addons, Release & Packaging, AWS S3, AWS CloudFront |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | CI docs and deploy jobs build and publish docs.mitmproxy.org |

**Effects**

| node | what |
| --- | --- |
| AWS S3 | Updates static HTML pages under /dev, /stable, or /archive/v<major> |
| AWS CloudFront | Invalidates cached documentation paths |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Documentation Site | CI docs build trigger running ./docs/build.py | attiva | .github/workflows/main.yml:205 | run: ./docs/build.py |
| 2 | Addon Engine & Traffic Addons | Documentation Site | introspected options, commands, events, and Python API modules | legge | docs/build.py:9 | for script in sorted((here / "scripts").glob("*.py")): |
| 3 | Documentation Site | Release & Packaging | generated Hugo static HTML artifact docs/public | trasferisce | .github/workflows/main.yml:209 | path: docs/public |
| 4 | Release & Packaging | AWS S3 | static documentation site synced to s3://docs.mitmproxy.org | scrive | release/deploy.py:87 | f"s3://docs.mitmproxy.org{path}", |
| 5 | Release & Packaging | AWS CloudFront | cache invalidation for distribution E1TH3USJHFQZ5Q | chiama | release/deploy.py:93 | "cloudfront", |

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
| python-package | . | pyproject.toml |
| npm-package | web | web/package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mitmproxy | tui | . | setuptools | pyproject.toml | uv.lock | python, html, css, shell, powershell, c, kaitai-struct, dockerfile, yaml, toml, xml | `[{"tool": "python", "version": ">=3.12", "declared_in": "pyproject.toml:5"}, {"tool": "python", "version": "3.15", "declared_in": ".python-version:1"}, {"tool": "python", "version": "3.12..3.15", "declared_in": ".github/workflows/main.yml:43"}, {"tool": "python", "version": "3.15", "declared_in": "release/docker/Dockerfile:1"}]` | python, setuptools, uv, asyncio, tornado, flask, urwid, aioquic, h11, h2, hyperframe, wsproto, cryptography, pyopenssl, certifi, argon2-cffi, bcrypt, ldap3, asgiref, mitmproxy_rs, pydivert, brotli, backports.zstd, kaitaistruct, pyparsing, pyperclip, ruamel.yaml, sortedcontainers, publicsuffix2, pytest, pytest-asyncio, pytest-cov, pytest-timeout, pytest-xdist, hypothesis, tox, tox-uv, mypy, ruff, pyinstaller, pdoc, docker, twine, awscli | `{"command": "mitmproxy", "declared_in": "pyproject.toml:103", "port": 8080}` | `{"command": "pytest", "declared_in": "pyproject.toml:291", "runner": "pytest", "source": "project"}` | yes | Interactive TLS-capable intercepting HTTP proxy, with the mitmproxy console interface, the mitmdump command line and the mitmweb server. |
| mitmproxy | web | web | npm | web/package.json | web/package-lock.json | typescript, tsx, javascript, less, html, pegjs, shell | `[{"tool": "node", "version": "24", "declared_in": ".github/node-version.txt:1"}]` | typescript, react, redux-toolkit, react-redux, vite, babel-plugin-react-compiler, less, codemirror, floating-ui, popperjs, lodash, lucide-react, qrcode, pegjs, jest, esbuild-jest, testing-library, eslint, prettier | `{"command": "npm start", "declared_in": "web/package.json:6", "port": null}` | `{"command": "npm test", "declared_in": "web/package.json:5", "runner": "jest", "source": "project"}` | yes | React and Vite web interface of mitmweb, built into the static files the Python server serves. |
|  | docs | docs | hugo | docs/src/config.toml |  | markdown, html, scss, css, javascript, python, jinja, shell, toml | `[{"tool": "hugo", "version": "0.139.3", "declared_in": ".github/workflows/main.yml:201"}]` | hugo, pdoc, python, scss, elasticlunr, asciinema-player |  |  | no | Hugo documentation site of mitmproxy, with pages generated by Python scripts. |

## 7. Edges between modules

| kind | from | to | what | at |
| --- | --- | --- | --- | --- |
| http-api | web | . | React SPA calls mitmweb Tornado REST routes and /updates WebSocket on 127.0.0.1:8081 | web/vite.config.ts:35 |
| build-output | web | . | Vite builds web/ production assets into mitmproxy/tools/web/index.html and static/ | web/vite.config.ts:15 |
| code-generation | . | web | web/gen/*.py imports mitmproxy options/state to generate _options_gen.ts, consts.ts, _tbackendstate.ts, _tflow.ts, and web_columns.py | web/gen/options_js.py:16 |
| code-generation | docs | . | docs/build.py runs docs/scripts/*.py importing mitmproxy to generate options, commands, events, and pdoc API docs | docs/build.py:9 |

## 8. External services and projects

| name | type | declared_in | used_by | registry | url |
| --- | --- | --- | --- | --- | --- |
| Upstream Target Server | servizio o API | mitmproxy/proxy/server.py:182, mitmproxy/addons/dns_resolver.py:116 | mitmproxy/proxy/server.py::ConnectionHandler.open_connection, mitmproxy/addons/dns_resolver.py::DnsResolver.resolve |  |  |
| LDAP Directory Server | autenticazione | pyproject.toml:48, mitmproxy/addons/proxyauth.py:235 | mitmproxy/addons/proxyauth.py::Ldap |  |  |
|  | servizio o API | release/deploy.py:39, release/deploy.py:87 | release/deploy.py, docs/upload-stable.sh, docs/upload-archive.sh | aws.s3 |  |
|  | servizio o API | release/deploy.py:93 | release/deploy.py, docs/upload-stable.sh, docs/upload-archive.sh | aws.cloudfront |  |
|  | servizio o API | release/deploy.py:55 | release/deploy.py | cloudflare.r2 |  |
| PyPI | servizio o API | release/deploy.py:73, release/release.py:188 | release/deploy.py, release/release.py |  | https://pypi.org/pypi/mitmproxy/json |
|  | servizio o API | .github/workflows/main.yml:280, release/release.py:197 | .github/workflows/main.yml, release/release.py | docker-hub |  |
| GitHub Container Registry | servizio o API | .github/workflows/main.yml:269, .github/workflows/main.yml:281 | .github/workflows/main.yml |  | https://ghcr.io |
| Microsoft Store | servizio o API | release/deploy-microsoft-store.py:71, release/deploy-microsoft-store.py:110 | release/deploy-microsoft-store.py |  | https://manage.devcenter.microsoft.com |
| Apple Notary Service | servizio o API | release/build.py:181 | release/build.py::macos_app |  |  |
|  | servizio o API | .github/workflows/main.yml:63, .github/workflows/main.yml:175, codecov.yml | .github/workflows/main.yml | codecov |  |
|  | servizio o API | .github/workflows/main.yml:1, .github/workflows/release.yml:1, release/release.py:63 | release/release.py, .github/workflows/main.yml, .github/workflows/release.yml | github |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | auth | literal | host |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | mitmproxy | GET | / | mitmproxy/tools/web/app.py::IndexHandler.get | mitmproxy/tools/web/app.py:890 | mitmweb token/cookie (renders login.html on 403) |  |  |
|  | mitmproxy | POST | / | mitmproxy/tools/web/app.py::IndexHandler.get | mitmproxy/tools/web/app.py:890 | login form submitting token + XSRF cookie |  |  |
|  | mitmproxy | GET | /filter-help | mitmproxy/tools/web/app.py::FilterHelp.get | mitmproxy/tools/web/app.py:891 | AuthRequestHandler | /filter-help |  |
| websocket | mitmproxy | GET | /updates | mitmproxy/tools/web/app.py::ClientConnection | mitmproxy/tools/web/app.py:892 | AuthRequestHandler |  |  |
|  | mitmproxy | GET | /commands | mitmproxy/tools/web/app.py::Commands.get | mitmproxy/tools/web/app.py:893 | AuthRequestHandler | /commands |  |
|  | mitmproxy | POST | /commands/<cmd> | mitmproxy/tools/web/app.py::ExecuteCommand.post | mitmproxy/tools/web/app.py:894 | AuthRequestHandler | /commands/(?P<cmd>[a-z.]+) |  |
|  | mitmproxy | GET | /events | mitmproxy/tools/web/app.py::Events.get | mitmproxy/tools/web/app.py:895 | AuthRequestHandler | /events |  |
|  | mitmproxy | GET | /flows | mitmproxy/tools/web/app.py::Flows.get | mitmproxy/tools/web/app.py:896 | AuthRequestHandler | /flows |  |
|  | mitmproxy | GET | /flows/dump | mitmproxy/tools/web/app.py::DumpFlows.get | mitmproxy/tools/web/app.py:897 | AuthRequestHandler |  |  |
|  | mitmproxy | POST | /flows/dump | mitmproxy/tools/web/app.py::DumpFlows.post | mitmproxy/tools/web/app.py:897 | AuthRequestHandler |  |  |
|  | mitmproxy | POST | /flows/resume | mitmproxy/tools/web/app.py::ResumeFlows.post | mitmproxy/tools/web/app.py:898 | AuthRequestHandler |  |  |
|  | mitmproxy | POST | /flows/kill | mitmproxy/tools/web/app.py::KillFlows.post | mitmproxy/tools/web/app.py:899 | AuthRequestHandler |  |  |
|  | mitmproxy | PUT | /flows/<flow_id> | mitmproxy/tools/web/app.py::FlowHandler.put | mitmproxy/tools/web/app.py:900 | AuthRequestHandler | /flows/(?P<flow_id>[0-9a-f\-]+) |  |
|  | mitmproxy | DELETE | /flows/<flow_id> | mitmproxy/tools/web/app.py::FlowHandler.delete | mitmproxy/tools/web/app.py:900 | AuthRequestHandler | /flows/(?P<flow_id>[0-9a-f\-]+) |  |
|  | mitmproxy | POST | /flows/<flow_id>/resume | mitmproxy/tools/web/app.py::ResumeFlow.post | mitmproxy/tools/web/app.py:901 | AuthRequestHandler | /flows/(?P<flow_id>[0-9a-f\-]+)/resume |  |
|  | mitmproxy | POST | /flows/<flow_id>/kill | mitmproxy/tools/web/app.py::KillFlow.post | mitmproxy/tools/web/app.py:902 | AuthRequestHandler | /flows/(?P<flow_id>[0-9a-f\-]+)/kill |  |
|  | mitmproxy | POST | /flows/<flow_id>/duplicate | mitmproxy/tools/web/app.py::DuplicateFlow.post | mitmproxy/tools/web/app.py:903 | AuthRequestHandler | /flows/(?P<flow_id>[0-9a-f\-]+)/duplicate |  |
|  | mitmproxy | POST | /flows/<flow_id>/replay | mitmproxy/tools/web/app.py::ReplayFlow.post | mitmproxy/tools/web/app.py:904 | AuthRequestHandler | /flows/(?P<flow_id>[0-9a-f\-]+)/replay |  |
|  | mitmproxy | POST | /flows/<flow_id>/revert | mitmproxy/tools/web/app.py::RevertFlow.post | mitmproxy/tools/web/app.py:905 | AuthRequestHandler | /flows/(?P<flow_id>[0-9a-f\-]+)/revert |  |
|  | mitmproxy | GET | /flows/<flow_id>/<message>/content.data | mitmproxy/tools/web/app.py::FlowContent.get | mitmproxy/tools/web/app.py:906 | AuthRequestHandler | /content.data |  |
|  | mitmproxy | POST | /flows/<flow_id>/<message>/content.data | mitmproxy/tools/web/app.py::FlowContent.post | mitmproxy/tools/web/app.py:906 | AuthRequestHandler | /content.data |  |
|  | mitmproxy | GET | /flows/<flow_id>/<message>/content/<content_view> | mitmproxy/tools/web/app.py::FlowContentView.get | mitmproxy/tools/web/app.py:907 | AuthRequestHandler | /content/(?P<content_view> |  |
|  | mitmproxy | POST | /clear | mitmproxy/tools/web/app.py::ClearAll.post | mitmproxy/tools/web/app.py:908 | AuthRequestHandler |  |  |
|  | mitmproxy | GET | /options | mitmproxy/tools/web/app.py::Options.get | mitmproxy/tools/web/app.py:909 | AuthRequestHandler | /options |  |
|  | mitmproxy | PUT | /options | mitmproxy/tools/web/app.py::Options.put | mitmproxy/tools/web/app.py:909 | AuthRequestHandler | /options |  |
|  | mitmproxy | POST | /options/save | mitmproxy/tools/web/app.py::SaveOptions.post | mitmproxy/tools/web/app.py:910 | AuthRequestHandler |  |  |
|  | mitmproxy | GET | /state | mitmproxy/tools/web/app.py::State.get | mitmproxy/tools/web/app.py:911 | AuthRequestHandler | /state |  |
|  | mitmproxy | GET | /processes | mitmproxy/tools/web/app.py::ProcessList.get | mitmproxy/tools/web/app.py:912 | AuthRequestHandler |  |  |
|  | mitmproxy | GET | /executable-icon | mitmproxy/tools/web/app.py::ProcessImage.get | mitmproxy/tools/web/app.py:913 | AuthRequestHandler |  |  |
| Tornado static file handler serving built Vite assets from mitmproxy/tools/web/static | mitmproxy | GET | /static/<path> |  | mitmproxy/tools/web/app.py:928 |  | static_path= |  |
| in-proxy Flask WSGI onboarding app | mitmproxy | GET | / | mitmproxy/addons/onboardingapp/__init__.py::index | mitmproxy/addons/onboardingapp/__init__.py:15 |  |  | mitm.it |
| in-proxy Flask WSGI onboarding app | mitmproxy | GET | /cert/pem | mitmproxy/addons/onboardingapp/__init__.py::pem | mitmproxy/addons/onboardingapp/__init__.py:20 |  |  | mitm.it |
| in-proxy Flask WSGI onboarding app | mitmproxy | GET | /cert/p12 | mitmproxy/addons/onboardingapp/__init__.py::p12 | mitmproxy/addons/onboardingapp/__init__.py:25 |  |  | mitm.it |
| in-proxy Flask WSGI onboarding app | mitmproxy | GET | /cert/cer | mitmproxy/addons/onboardingapp/__init__.py::cer | mitmproxy/addons/onboardingapp/__init__.py:30 |  |  | mitm.it |
| in-proxy Flask WSGI onboarding app | mitmproxy | GET | /cert/magisk | mitmproxy/addons/onboardingapp/__init__.py::magisk | mitmproxy/addons/onboardingapp/__init__.py:35 |  |  | mitm.it |

### page

| module | template | title | rendered_by | at | route | note |
| --- | --- | --- | --- | --- | --- | --- |
| mitmproxy | mitmproxy/tools/web/templates/login.html | mitmproxy (403 Authentication Required) | mitmproxy/tools/web/app.py::IndexHandler.auth_fail | mitmproxy/tools/web/app.py:363 | / |  |
| mitmproxy | web/index.html | mitmproxy | mitmproxy/tools/web/app.py::IndexHandler.get | mitmproxy/tools/web/app.py:366 | / | Vite builds web/index.html into mitmproxy/tools/web/index.html |
| mitmproxy | mitmproxy/addons/onboardingapp/templates/index.html | Install mitmproxy's Certificate Authority | mitmproxy/addons/onboardingapp/__init__.py::index | mitmproxy/addons/onboardingapp/__init__.py:17 | http://mitm.it/ |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| mitmproxy | mitmproxy/tools/main.py::mitmproxy | mitmproxy/tools/main.py:146 | console_script `mitmproxy` launching ConsoleMaster urwid TUI (pyproject.toml:103) |
| mitmproxy | mitmproxy/tools/main.py::mitmdump | mitmproxy/tools/main.py:153 | console_script `mitmdump` launching DumpMaster CLI (pyproject.toml:104) |
| mitmproxy | mitmproxy/tools/main.py::mitmweb | mitmproxy/tools/main.py:170 | console_script `mitmweb` launching WebMaster Tornado server (pyproject.toml:105) |
| mitmproxy | web/src/js/app.tsx | web/src/js/app.tsx:33 | browser entry module mounting React ProxyApp into #mitmproxy (web/index.html:10) |
| docs | docs/build.py | docs/build.py:9 | generates Python-derived HTML fragments then invokes hugo in docs/src |
| mitmproxy | release/docker/docker-entrypoint.sh | release/docker/docker-entrypoint.sh:21 | Docker container ENTRYPOINT dropping privileges via gosu for mitmproxy, mitmdump, mitmweb |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| mitmproxy | browser.start (launches Chrome/Firefox preconfigured for mitmproxy) | mitmproxy/addons/browser.py::Browser.start | mitmproxy/addons/browser.py:39 |
| mitmproxy | save.file (writes flows to .mitm file) | mitmproxy/addons/save.py::Save.save | mitmproxy/addons/save.py:133 |
| mitmproxy | readfile.reading (reports whether flow reader is active) | mitmproxy/addons/readfile.py::ReadFile | mitmproxy/addons/readfile.py:84 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| mitmproxy | mitmproxy/tools/web/app.py::AuthRequestHandler._require_auth | mitmproxy/tools/web/app.py:242 | automatically wraps every HTTP and WebSocket handler method via __init_subclass__ |
| mitmproxy | mitmproxy/tools/web/app.py::RequestHandler.prepare | mitmproxy/tools/web/app.py:284 | checks Sec-Fetch-Site same-origin CSRF protection on mutating requests |
| mitmproxy | mitmproxy/addons/proxyauth.py::ProxyAuth.http_connect | mitmproxy/addons/proxyauth.py:70 | addon lifecycle hook enforcing HTTP Proxy-Authorization on CONNECT |
| mitmproxy | mitmproxy/addons/proxyauth.py::ProxyAuth.socks5_auth | mitmproxy/addons/proxyauth.py:65 | addon lifecycle hook enforcing SOCKS5 username/password authentication |
| mitmproxy | mitmproxy/addons/onboarding.py::Onboarding.request | mitmproxy/addons/onboarding.py:32 | addon lifecycle hook intercepting http://mitm.it requests for the Flask WSGI app |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| mitmproxy | View flow signals broadcast over /updates WebSocket | mitmproxy/tools/web/master.py::WebMaster._sig_view_add | mitmproxy/tools/web/master.py:57 |
| mitmproxy | EventStore log signals broadcast over /updates WebSocket | mitmproxy/tools/web/master.py::WebMaster._sig_events_add | mitmproxy/tools/web/master.py:72 |
| mitmproxy | Options change signal broadcast over /updates WebSocket | mitmproxy/tools/web/master.py::WebMaster._sig_options_update | mitmproxy/tools/web/master.py:83 |
| mitmproxy | Proxyserver servers changed signal broadcast over /updates WebSocket | mitmproxy/tools/web/master.py::WebMaster._sig_servers_changed | mitmproxy/tools/web/master.py:90 |
| mitmproxy | WebSocket flows/updateFilter client message updates server-side per-connection flow filter | mitmproxy/tools/web/app.py::ClientConnection.on_message | mitmproxy/tools/web/app.py:487 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| mitmproxy | test/mitmproxy/tools/web/test_app.py:40 | test/mitmproxy/tools/web/test_app.py | pytest |
| mitmproxy | test/mitmproxy/addons/test_proxyauth.py:23 | test/mitmproxy/addons/test_proxyauth.py | pytest |
| mitmproxy | test/mitmproxy/addons/test_onboarding.py:13 | test/mitmproxy/addons/test_onboarding.py | pytest |
| mitmproxy | test/examples/test_examples.py:8 | test/examples/test_examples.py | pytest |
| mitmproxy | web/src/js/__tests__/backends/websocketSpec.tsx:32 | web/src/js/__tests__/backends/websocketSpec.tsx | jest |
| mitmproxy | web/src/js/__tests__/components/CommandBarSpec.tsx:8 | web/src/js/__tests__/components/CommandBarSpec.tsx | jest |

## 10. Routes and their callers

| kind | module | method | path | caller | handler | used_by | through | host |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | mitmproxy | POST | / | mitmproxy/tools/web/templates/login.html:27 | mitmproxy/tools/web/app.py::IndexHandler.get |  |  |  |
|  | mitmproxy | GET | /filter-help | web/src/js/components/Header/FilterDocs.tsx:33 | mitmproxy/tools/web/app.py::FilterHelp.get |  |  |  |
| websocket | mitmproxy | GET | /updates | web/src/js/backends/websocket.tsx:62 | mitmproxy/tools/web/app.py::ClientConnection |  |  |  |
|  | mitmproxy | GET | /commands | web/src/js/components/CommandBar.tsx:150 | mitmproxy/tools/web/app.py::Commands.get |  |  |  |
|  | mitmproxy | POST | /commands/<cmd> | web/src/js/components/CommandBar.tsx:204 | mitmproxy/tools/web/app.py::ExecuteCommand.post |  |  |  |
|  | mitmproxy | POST | /commands/<cmd> | web/src/js/utils.ts:139 | mitmproxy/tools/web/app.py::ExecuteCommand.post | web/src/js/components/CommandBar.tsx:161, web/src/js/components/CommandBar.tsx:201, web/src/js/flow/export.ts:8 |  |  |
|  | mitmproxy | GET | /events | web/src/js/backends/websocket.tsx:86 | mitmproxy/tools/web/app.py::Events.get |  | web/src/js/backends/websocket.tsx:114 |  |
|  | mitmproxy | GET | /flows | web/src/js/backends/websocket.tsx:85 | mitmproxy/tools/web/app.py::Flows.get |  | web/src/js/backends/websocket.tsx:114 |  |
|  | mitmproxy | GET | /flows | web/src/js/backends/static.tsx:21 | mitmproxy/tools/web/app.py::Flows.get |  | web/src/js/backends/static.tsx:27 |  |
|  | mitmproxy | GET | /flows/dump | web/src/js/components/Header/FileMenu.tsx:35 | mitmproxy/tools/web/app.py::DumpFlows.get |  |  |  |
|  | mitmproxy | GET | /flows/dump | web/src/js/components/Header/FileMenu.tsx:40 | mitmproxy/tools/web/app.py::DumpFlows.get |  |  |  |
|  | mitmproxy | POST | /flows/dump | web/src/js/ducks/flows/_backend_actions.ts:97 | mitmproxy/tools/web/app.py::DumpFlows.post |  |  |  |
|  | mitmproxy | POST | /flows/resume | web/src/js/ducks/flows/_backend_actions.ts:16 | mitmproxy/tools/web/app.py::ResumeFlows.post |  |  |  |
|  | mitmproxy | POST | /flows/kill | web/src/js/ducks/flows/_backend_actions.ts:30 | mitmproxy/tools/web/app.py::KillFlows.post |  |  |  |
|  | mitmproxy | PUT | /flows/<flow_id> | web/src/js/ducks/flows/_backend_actions.ts:76 | mitmproxy/tools/web/app.py::FlowHandler.put |  |  |  |
|  | mitmproxy | DELETE | /flows/<flow_id> | web/src/js/ducks/flows/_backend_actions.ts:37 | mitmproxy/tools/web/app.py::FlowHandler.delete |  |  |  |
|  | mitmproxy | POST | /flows/<flow_id>/resume | web/src/js/ducks/flows/_backend_actions.ts:10 | mitmproxy/tools/web/app.py::ResumeFlow.post |  |  |  |
|  | mitmproxy | POST | /flows/<flow_id>/kill | web/src/js/ducks/flows/_backend_actions.ts:24 | mitmproxy/tools/web/app.py::KillFlow.post |  |  |  |
|  | mitmproxy | POST | /flows/<flow_id>/duplicate | web/src/js/ducks/flows/_backend_actions.ts:46 | mitmproxy/tools/web/app.py::DuplicateFlow.post |  |  |  |
|  | mitmproxy | POST | /flows/<flow_id>/replay | web/src/js/ducks/flows/_backend_actions.ts:56 | mitmproxy/tools/web/app.py::ReplayFlow.post |  |  |  |
|  | mitmproxy | POST | /flows/<flow_id>/revert | web/src/js/ducks/flows/_backend_actions.ts:66 | mitmproxy/tools/web/app.py::RevertFlow.post |  |  |  |
|  | mitmproxy | GET | /flows/<flow_id>/<message>/content.data | web/src/js/components/Header/FlowMenu.tsx:147 | mitmproxy/tools/web/app.py::FlowContent.get |  | web/src/js/flow/utils.ts:71 |  |
|  | mitmproxy | GET | /flows/<flow_id>/<message>/content.data | web/src/js/components/contentviews/HttpMessage.tsx:246 | mitmproxy/tools/web/app.py::FlowContent.get |  | web/src/js/flow/utils.ts:71 |  |
|  | mitmproxy | POST | /flows/<flow_id>/<message>/content.data | web/src/js/ducks/flows/_backend_actions.ts:84 | mitmproxy/tools/web/app.py::FlowContent.post |  |  |  |
|  | mitmproxy | GET | /flows/<flow_id>/<message>/content/<content_view> | web/src/js/components/contentviews/useContentView.tsx:38 | mitmproxy/tools/web/app.py::FlowContentView.get |  | web/src/js/components/contentviews/useContent.tsx:14 |  |
|  | mitmproxy | GET | /flows/<flow_id>/<message>/content/<content_view> | web/src/js/components/contentviews/HttpMessage.tsx:201 | mitmproxy/tools/web/app.py::FlowContentView.get |  | web/src/js/flow/utils.ts:71 |  |
|  | mitmproxy | POST | /clear | web/src/js/ducks/flows/_backend_actions.ts:91 | mitmproxy/tools/web/app.py::ClearAll.post |  |  |  |
|  | mitmproxy | GET | /options | web/src/js/backends/websocket.tsx:87 | mitmproxy/tools/web/app.py::Options.get |  | web/src/js/backends/websocket.tsx:114 |  |
|  | mitmproxy | GET | /options | web/src/js/backends/static.tsx:22 | mitmproxy/tools/web/app.py::Options.get |  | web/src/js/backends/static.tsx:27 |  |
|  | mitmproxy | PUT | /options | web/src/js/ducks/options.ts:56 | mitmproxy/tools/web/app.py::Options.put |  |  |  |
|  | mitmproxy | PUT | /options | web/src/js/ducks/modes/utils.ts:42 | mitmproxy/tools/web/app.py::Options.put |  |  |  |
|  | mitmproxy | POST | /options/save | web/src/js/ducks/options.ts:84 | mitmproxy/tools/web/app.py::SaveOptions.post |  |  |  |
|  | mitmproxy | GET | /state | web/src/js/backends/websocket.tsx:84 | mitmproxy/tools/web/app.py::State.get |  | web/src/js/backends/websocket.tsx:114 |  |
|  | mitmproxy | GET | /processes | web/src/js/ducks/processes.ts:21 | mitmproxy/tools/web/app.py::ProcessList.get |  |  |  |
|  | mitmproxy | GET | /executable-icon | web/src/js/components/Modes/LocalDropdown.tsx:167 | mitmproxy/tools/web/app.py::ProcessImage.get |  |  |  |
|  | mitmproxy | GET | /cert/pem | mitmproxy/addons/onboardingapp/templates/index.html:123 | mitmproxy/addons/onboardingapp/__init__.py::pem |  |  | mitm.it |
|  | mitmproxy | GET | /cert/p12 | mitmproxy/addons/onboardingapp/templates/index.html:124 | mitmproxy/addons/onboardingapp/__init__.py::p12 |  |  | mitm.it |
|  | mitmproxy | GET | /cert/cer | mitmproxy/addons/onboardingapp/templates/index.html:13 | mitmproxy/addons/onboardingapp/__init__.py::cer |  |  | mitm.it |
|  | mitmproxy | GET | /cert/magisk | mitmproxy/addons/onboardingapp/templates/index.html:106 | mitmproxy/addons/onboardingapp/__init__.py::magisk |  |  | mitm.it |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | Upstream Target Server | opens outbound TCP/TLS/UDP connections to proxied destination servers or upstream proxies | mitmproxy/proxy/server.py:182 |
|  |  | LDAP Directory Server | service-account LDAP/LDAPS bind to search user DN in configured subtree | mitmproxy/addons/proxyauth.py:236 |
|  |  | LDAP Directory Server | user-credential LDAP/LDAPS bind validating proxy client password | mitmproxy/addons/proxyauth.py:295 |
|  |  | aws.s3 | syncs release/dist snapshot binaries to s3://snapshots.mitmproxy.org | release/deploy.py:39 |
|  |  | aws.s3 | syncs generated docs/public and docs/archive to s3://docs.mitmproxy.org | release/deploy.py:87 |
|  |  | aws.cloudfront | invalidates CloudFront distribution E1TH3USJHFQZ5Q after docs upload | release/deploy.py:93 |
|  |  | cloudflare.r2 | syncs tagged release binaries to Cloudflare R2 downloads bucket | release/deploy.py:55 |
|  |  | PyPI | uploads built Python wheel via twine upload | release/deploy.py:73 |
| GET | /pypi/mitmproxy/json | PyPI | verifies published wheel version on PyPI | release/release.py:188 |
|  |  | docker-hub | builds and pushes multi-arch mitmproxy/mitmproxy container images | .github/workflows/main.yml:280 |
| GET | /v2/repositories/mitmproxy/mitmproxy/tags/<version> | docker-hub | verifies pushed Docker Hub release tag | release/release.py:197 |
|  |  | GitHub Container Registry | builds, pushes, and attests multi-arch ghcr.io/mitmproxy/mitmproxy images | .github/workflows/main.yml:281 |
| POST | /<tenant_id>/oauth2/token | Microsoft Store | requests Azure AD OAuth2 access token for Dev Center API | release/deploy-microsoft-store.py:72 |
| GET | /v1.0/my/applications/<app_id> | Microsoft Store | queries, creates, uploads, and commits Windows MSIX store submission | release/deploy-microsoft-store.py:112 |
|  |  | Apple Notary Service | notarizes signed macOS mitmproxy.app bundle via xcrun notarytool | release/build.py:181 |
|  |  | codecov | uploads Python coverage.xml and web coverage-final.json from CI | .github/workflows/main.yml:63 |
| GET | /repos/<repo>/commits/<branch>/status | github | checks CI commit status, workflow runs, and release tags on GitHub API | release/release.py:63 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/flows | in-memory sorted View of Flow objects | mitmproxy/addons/view.py:146 | entità | mitmproxy/addons/view.py::View.add, mitmproxy/addons/view.py::View.update, mitmproxy/addons/view.py::View.remove, mitmproxy/tools/web/app.py::FlowHandler.put, mitmproxy/tools/web/app.py::FlowHandler.delete, mitmproxy/tools/web/app.py::ClearAll.post, mitmproxy/tools/web/app.py::DumpFlows.post | mitmproxy/tools/web/app.py::Flows.get, mitmproxy/tools/web/app.py::DumpFlows.get, mitmproxy/tools/web/app.py::RequestHandler.flow, mitmproxy/tools/console/flowlist.py |
| memory/events | in-memory EventStore log buffer | mitmproxy/addons/eventstore.py:12 | entità | mitmproxy/addons/eventstore.py::EventStore, mitmproxy/tools/web/app.py::ClearAll.post | mitmproxy/tools/web/app.py::Events.get, mitmproxy/tools/console/eventlog.py |
| cookies/mitmproxy-auth | signed HttpOnly authentication cookie mitmproxy-auth-<web_port> | mitmproxy/tools/web/webaddons.py:72 | entità | mitmproxy/tools/web/app.py::AuthRequestHandler._require_auth | mitmproxy/tools/web/app.py::AuthRequestHandler.get_current_user |
| cookies/_mitmproxy_xsrf | Tornado XSRF protection cookie read by web frontend fetchApi | mitmproxy/tools/web/app.py:932 | entità | mitmproxy/tools/web/app.py::Application | web/src/js/utils.ts::fetchApi |
| files/confdir-ca | mitmproxy CA private key, PEM/CER/P12 certs, and Magisk zip in ~/.mitmproxy | mitmproxy/certs.py:615, mitmproxy/certs.py:690 | filesystem | mitmproxy/certs.py::CertStore.create_store, mitmproxy/addons/onboardingapp/__init__.py::magisk | mitmproxy/certs.py::CertStore.from_store, mitmproxy/addons/tlsconfig.py::TlsConfig.configure, mitmproxy/addons/onboardingapp/__init__.py::read_cert |
| files/config.yaml | YAML options file in ~/.mitmproxy | mitmproxy/tools/main.py:88 | filesystem |  | mitmproxy/tools/main.py::run |
| files/keys.yaml | console custom keybindings YAML file in ~/.mitmproxy | mitmproxy/tools/console/keymap.py:189 | filesystem |  | mitmproxy/tools/console/keymap.py::KeymapConfig.running |
| files/command_history | line-delimited interactive command history in ~/.mitmproxy/command_history | mitmproxy/addons/command_history.py:28 | filesystem | mitmproxy/addons/command_history.py::CommandHistory | mitmproxy/addons/command_history.py::CommandHistory |
| files/wireguard.conf | WireGuard server and client keypair config in ~/.mitmproxy/wireguard.conf | mitmproxy/proxy/mode_servers.py:350 | filesystem | mitmproxy/proxy/mode_servers.py::WireGuardServerInstance | mitmproxy/proxy/mode_servers.py::WireGuardServerInstance |
| files/flow-dumps | binary tnetstring .mitm capture files | mitmproxy/addons/save.py:100, mitmproxy/addons/readfile.py:64 | filesystem | mitmproxy/addons/save.py::Save.save_flow, mitmproxy/addons/save.py::Save.save | mitmproxy/addons/readfile.py::ReadFile.load_flows_from_path |
| files/har-exports | HTTP Archive (.har) JSON export files | mitmproxy/addons/savehar.py:45 | filesystem | mitmproxy/addons/savehar.py::SaveHar |  |
| files/sslkeylogfile | TLS master secret key log file when MITMPROXY_SSLKEYLOGFILE or SSLKEYLOGFILE is set | mitmproxy/net/tls.py:148 | filesystem | mitmproxy/net/tls.py |  |
| files/static-viewer | self-contained static HTML/JS/JSON flow viewer export directory | mitmproxy/tools/web/static_viewer.py:102 | filesystem | mitmproxy/tools/web/static_viewer.py::save_static, mitmproxy/tools/web/static_viewer.py::save_flows, mitmproxy/tools/web/static_viewer.py::save_flows_content |  |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| mitmproxy option | mitmproxy/options.py:49 | confdir | ~/.mitmproxy | mitmproxy/tools/main.py:88, mitmproxy/addons/tlsconfig.py:509, mitmproxy/addons/onboarding.py:30, mitmproxy/addons/command_history.py:28, mitmproxy/tools/console/keymap.py:202, mitmproxy/proxy/mode_servers.py:350 |
| mitmproxy option | mitmproxy/options.py:101 | listen_port | 8080 | mitmproxy/addons/proxyserver.py:277, mitmproxy/addons/browser.py:92 |
| mitmproxy option | mitmproxy/tools/web/webaddons.py:92 | web_port | 8081 | mitmproxy/tools/web/master.py:113, mitmproxy/tools/web/webaddons.py:69, mitmproxy/tools/web/webaddons.py:73 |
| mitmproxy option | mitmproxy/tools/web/webaddons.py:93 | web_host | 127.0.0.1 | mitmproxy/tools/web/master.py:113, mitmproxy/tools/web/webaddons.py:65 |
| mitmproxy option (secret) | mitmproxy/tools/web/webaddons.py:32 | web_password |  | mitmproxy/tools/web/webaddons.py:45, mitmproxy/tools/web/webaddons.py:57, mitmproxy/tools/web/webaddons.py:61 |
| mitmproxy option (secret when inline user:pass or LDAP bind password) | mitmproxy/addons/proxyauth.py:36 | proxyauth |  | mitmproxy/addons/proxyauth.py:50 |
| mitmproxy option | mitmproxy/addons/onboarding.py:19 | onboarding_host | mitm.it | mitmproxy/addons/onboarding.py:29 |
|  | mitmproxy/net/tls.py:148 | MITMPROXY_SSLKEYLOGFILE |  | mitmproxy/net/tls.py:148 |
|  | mitmproxy/net/tls.py:148 | SSLKEYLOGFILE |  | mitmproxy/net/tls.py:148 |
|  | mitmproxy/flowfilter.py:59 | MITMPROXY_CASE_SENSITIVE_FILTERS |  | mitmproxy/flowfilter.py:59 |
|  | mitmproxy/tools/console/master.py:115 | MITMPROXY_EDITOR |  | mitmproxy/tools/console/master.py:115, mitmproxy/tools/console/master.py:172 |
|  | mitmproxy/tools/console/master.py:117 | EDITOR |  | mitmproxy/tools/console/master.py:117, mitmproxy/tools/console/master.py:174 |
|  | mitmproxy/tools/console/master.py:173 | PAGER |  | mitmproxy/tools/console/master.py:173 |
|  | mitmproxy/utils/debug.py:110 | MITMPROXY_DEBUG_EXIT |  | mitmproxy/utils/debug.py:110, mitmproxy/utils/debug.py:124 |
|  | docs/scripts/api-render.py:11, docs/src/config.toml:16 | DOCS_ARCHIVE |  | docs/scripts/api-render.py:11 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | from_docs | targets | shell | runner | scope | configured_in | before | whole_system | surface | port | port_in | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | mitmproxy |  | . | uv, pip, install, . | ci | dichiarato | .github/workflows/main.yml:96 | uv pip install . | Install mitmproxy non-editably into the uv environment before PyInstaller packaging. | .github/workflows/main.yml:145 | `{"tools": [{"name": "uv", "at": ".github/workflows/main.yml:94"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mitmproxy |  | web | npm, ci | ci | dichiarato | .github/workflows/main.yml:172 | run: npm ci | Install locked npm dependencies for the mitmweb React/Vite frontend. | release/release.py:80 | `{"tools": [{"name": "node", "at": ".github/workflows/main.yml:159"}], "files": [{"name": "web/package-lock.json", "at": ".github/workflows/main.yml:167"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mitmproxy |  | web | npm, install | project | dichiarato | web/README.md:6 | npm install | Install web UI npm dependencies for local frontend development. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mitmproxy |  | . | uv, run, mitmproxy, --version | project | dichiarato | CONTRIBUTING.md:24 | uv run mitmproxy --version | Create the local .venv via uv, install mitmproxy with dev dependencies, and print version info. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mitmproxy |  | . | ./web/gen/all | project | dichiarato | web/gen/all:7 | for file in "$script_dir"/*.py; do | Regenerate cross-unit Python and TypeScript files (options, backend constants, web columns, test fixtures) via web/gen/*.py. | .github/workflows/autofix.yml:26 |  | not measured |  | mitmproxy |  |  |  |  |  |  |  |  |  |  |
| tests | mitmproxy |  | . | tox, -e, py${{ matrix.py }} | ci | dichiarato | .github/workflows/main.yml:62 | tox -e py${{ matrix.py }} | Run the Python pytest suite with coverage across the CI OS and Python 3.12-3.15 matrix via tox. |  | `{"tools": [{"name": "uv", "at": ".github/workflows/main.yml:57"}, {"name": "tox", "at": ".github/workflows/main.yml:60"}]}` | not measured |  |  | yes | pytest | unit | pyproject.toml:285 |  |  |  |  |  |  |
| tests | mitmproxy |  | . | tox, -e, test-offline | ci | dichiarato | .github/workflows/main.yml:35 | tox -e ${{ matrix.env }} | Run the Python pytest suite inside an isolated network namespace without external internet access. |  | `{"tools": [{"name": "uv", "at": ".github/workflows/main.yml:30"}, {"name": "tox", "at": ".github/workflows/main.yml:33"}]}` | not measured |  |  |  | pytest | integration | pyproject.toml:301 |  |  |  |  |  |  |
| tests | mitmproxy |  | . | tox, -e, old-dependencies | ci | dichiarato | .github/workflows/main.yml:35 | tox -e ${{ matrix.env }} | Run the Python pytest suite against the lowest-direct dependency resolution via tox. |  |  | not measured |  |  |  | pytest | unit | pyproject.toml:319 |  |  |  |  |  |  |
| tests | mitmproxy |  | . | tox, -e, individual_coverage | ci | dichiarato | .github/workflows/main.yml:35 | tox -e ${{ matrix.env }} | Verify per-file 100% test coverage on non-excluded mitmproxy modules. |  |  | not measured |  |  |  | pytest | unit | pyproject.toml:316 |  |  |  |  |  |  |
| tests | mitmproxy |  | . | tox, -e, filename_matching | ci | dichiarato | .github/workflows/main.yml:35 | tox -e ${{ matrix.env }} | Check that mitmproxy source files have matching test filenames. |  |  | not measured |  |  |  | python | unit | pyproject.toml:309 |  |  |  |  |  |  |
| tests | mitmproxy |  | . | pytest, -vv, --cov-report, xml, --continue-on-collection-errors, --cov=mitmproxy, --cov=release, --timeout, 60 | project | dichiarato | pyproject.toml:291 | ["pytest", | Run the Python pytest test suite with XML coverage reporting and 60s per-test timeout. |  |  | not measured |  |  |  | pytest | unit | pyproject.toml:143 |  |  |  |  |  |  |
| tests | mitmproxy |  | . | bash, test/run-tests-offline.sh | project | dichiarato | pyproject.toml:302 | commands = [["bash", "test/run-tests-offline.sh"]] | Run pytest inside sudo unshare --net with only loopback enabled. |  |  | not measured |  |  |  | pytest | integration |  |  |  |  |  |  |  |
| tests | mitmproxy |  | . | uv, run, tox | project | dichiarato | CONTRIBUTING.md:53 | uv run tox | Run the default tox environments (lint, mypy, py) locally via uv. |  |  | not measured | yes |  |  | pytest | unit | pyproject.toml:282 |  |  |  |  |  |  |
| tests | mitmproxy |  | web | npm, test | ci | dichiarato | .github/workflows/main.yml:174 | run: npm test | Run ESLint, TypeScript type checking, and Jest unit/component tests with coverage in CI. |  | `{"tools": [{"name": "node", "at": ".github/workflows/main.yml:159"}]}` | not measured |  |  |  | jest | unit | web/jest.config.js:2 | `[{"root": "web", "argv": ["npm", "ci"], "declared_in": ".github/workflows/main.yml:172"}]` |  |  |  |  |  |
| tests | mitmproxy |  | web | eslint, ., &&, tsc, --noEmit, &&, jest, --coverage | project | dichiarato | web/package.json:5 | "test": "eslint . && tsc --noEmit && jest --coverage", | Lint, type-check, and execute the web UI Jest jsdom test suite with coverage. |  |  | not measured |  |  | yes | jest | unit | web/jest.config.js:2 |  |  |  |  |  |  |
| tests |  |  | . | docker, run, --rm, -v, $PWD/release:/release, localtesting, mitmdump, -s, /release/selftest.py | ci | dichiarato | .github/workflows/main.yml:192 | docker run --rm -v $PWD/release:/release localtesting mitmdump -s /release/selftest.py | Smoke-test the built mitmproxy Docker image by running release/selftest.py inside mitmdump. |  |  | not measured |  |  | yes | mitmdump | integration |  | `[{"root": ".", "argv": ["docker", "build", "--tag", "localtesting", "release/docker"], "declared_in": ".github/workflows/main.yml:190"}]` | yes |  |  |  |  |
| starts | mitmproxy | mitmproxy Console | . | mitmproxy | project | dichiarato | pyproject.toml:103 | mitmproxy = "mitmproxy.tools.main:mitmproxy" | Start the interactive urwid console TUI and proxy server listening on port 8080. | release/docker/Dockerfile:27 |  | not measured |  |  |  |  |  |  |  |  | tui | 8080 | mitmproxy/proxy/mode_specs.py:90 |  |
| starts | mitmproxy |  | . | mitmdump | project | dichiarato | pyproject.toml:104 | mitmdump = "mitmproxy.tools.main:mitmdump" | Start the headless mitmdump CLI proxy listening on port 8080. |  |  | not measured |  |  |  |  |  |  |  |  |  | 8080 | mitmproxy/proxy/mode_specs.py:90 |  |
| starts | mitmproxy | mitmweb UI | . | mitmweb | project | dichiarato | pyproject.toml:105 | mitmweb = "mitmproxy.tools.main:mitmweb" | Start the mitmweb Tornado server on 127.0.0.1:8081 serving the compiled web UI and proxy on port 8080. |  |  | not measured |  |  |  |  |  |  |  |  | web | 8081 | mitmproxy/tools/web/webaddons.py:92 | `[{"service": "mitmweb", "port": 8081, "port_in": "mitmproxy/tools/web/webaddons.py:92"}, {"service": "proxy", "port": 8080, "port_in": "mitmproxy/proxy/mode_specs.py:90"}]` |
| starts | mitmproxy | mitmweb UI | . | uv, run, mitmweb | project | dichiarato | web/README.md:7 | uv run mitmweb | Start mitmweb via uv for local backend and frontend development. |  |  | not measured | yes |  |  |  |  |  |  |  | web | 8081 | mitmproxy/tools/web/webaddons.py:92 | `[{"service": "mitmweb", "port": 8081, "port_in": "mitmproxy/tools/web/webaddons.py:92"}, {"service": "proxy", "port": 8080, "port_in": "mitmproxy/proxy/mode_specs.py:90"}]` |
| starts | mitmproxy | mitmweb UI | web | vite | project | dichiarato | web/package.json:6 | "start": "vite", | Start the Vite development server for the mitmweb React UI proxying API and /updates WebSocket to 127.0.0.1:8081. |  |  | not measured |  |  |  |  |  | web/vite.config.ts:31 |  |  | web |  |  |  |
| starts | docs | Documentation Site | docs/src | hugo, server, -D | project | dichiarato | docs/modd.conf:6 | daemon: cd src; hugo server -D | Start the Hugo local documentation preview server with drafts enabled. | docs/README.md:14 |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["./docs/build.py"], "declared_in": "docs/README.md:13"}]` |  | web |  |  |  |
| builds | mitmproxy |  | web | rm, -rf, ../mitmproxy/tools/web/static, &&, vite, build | project | dichiarato | web/package.json:9 | "ci-build-release": "rm -rf ../mitmproxy/tools/web/static && vite build" | Build the mitmweb React production bundle into mitmproxy/tools/web/. |  |  | not measured |  |  | yes |  |  | web/vite.config.ts:14 |  |  |  |  |  |  |
| builds | mitmproxy |  | . | python, -m, build, --outdir, release/dist | project | dichiarato | release/build.py:46 | subprocess.check_call( | Build the mitmproxy Python wheel and sdist into release/dist. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | mitmproxy |  | . | python, -u, release/build.py, standalone-binaries | ci | dichiarato | .github/workflows/main.yml:118 | run: python -u release/build.py standalone-binaries | Package Linux or Windows standalone mitmproxy, mitmdump, and mitmweb binaries using PyInstaller. | .github/workflows/main.yml:122 |  | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["uv", "pip", "install", "."], "declared_in": ".github/workflows/main.yml:96"}]` |  |  |  |  |  |
| builds | mitmproxy |  | . | python, -u, release/build.py, macos-app, --keychain, ${{ runner.temp }}/temp.keychain, --team-id, S8XHQB96PW, --apple-id, $APPLE_ID, --password, $APPLE_APP_PASSWORD | ci | dichiarato | .github/workflows/main.yml:110 | python -u release/build.py macos-app | Build, code-sign, and notarize the macOS mitmproxy.app bundle. |  | `{"env": [{"name": "APPLE_ID", "at": ".github/workflows/main.yml:113"}, {"name": "APPLE_APP_PASSWORD", "at": ".github/workflows/main.yml:114"}, {"name": "APPLE_CERTIFICATE", "at": ".github/workflows/main.yml:104"}, {"name": "APPLE_CERTIFICATE_PASSWORD", "at": ".github/workflows/main.yml:105"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |
| builds | mitmproxy |  | . | python, -u, release/build.py, installbuilder-installer, msix-installer | ci | dichiarato | .github/workflows/main.yml:146 | python -u release/build.py installbuilder-installer msix-installer | Build the Windows InstallBuilder executable installer and Microsoft Store MSIX package. |  | `{"env": [{"name": "CI_BUILD_KEY", "at": ".github/workflows/main.yml:148"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | mitmproxy |  | . | docker, build, --tag, localtesting, release/docker | ci | dichiarato | .github/workflows/main.yml:190 | docker build --tag localtesting release/docker | Build the mitmproxy Docker container image from release/docker/Dockerfile and a prebuilt wheel. |  |  | not measured |  |  |  |  |  | release/docker/Dockerfile:1 |  |  |  |  |  |  |
| builds | docs |  | . | ./docs/build.py | ci | dichiarato | .github/workflows/main.yml:205 | run: ./docs/build.py | Generate API/options/filter fragments with docs/scripts/*.py and build the Hugo documentation site into docs/public. | .github/workflows/main.yml:211, docs/README.md:13 | `{"tools": [{"name": "hugo", "at": ".github/workflows/main.yml:201"}]}` | not measured |  |  |  |  |  | docs/src/config.toml:1 |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | port | port_in | ports | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | mitmweb UI | web | npm, start | proposal | proposto | Start the full mitmweb Python backend (proxy on 8080, Tornado API on 8081) together with the Vite live-reloading frontend. | No single script starts both mitmweb and the Vite dev server together; web/README.md documents starting uv run mitmweb first and npm start in web/ second. | yes | web |  |  | `[{"service": "mitmweb", "port": 8081, "port_in": "mitmproxy/tools/web/webaddons.py:92"}, {"service": "proxy", "port": 8080, "port_in": "mitmproxy/proxy/mode_specs.py:90"}]` | `[{"root": ".", "argv": ["uv", "run", "mitmweb"], "declared_in": "web/README.md:7"}]` | web/README.md:7, web/README.md:8, web/vite.config.ts:35 | not measured |
| debug | mitmproxy | mitmweb UI | . | python, -m, debugpy, --listen, 5678, -c, from mitmproxy.tools.main import mitmweb; mitmweb(), --set, web_debug=true | proposal | proposto | Run mitmweb under debugpy on port 5678 with Tornado web_debug enabled. | No debugger configuration is checked into the repository; debugpy is the standard Python attach convention and web_debug enables Tornado debug mode. |  | web | 8081 | mitmproxy/tools/web/webaddons.py:92 |  |  | pyproject.toml:105, mitmproxy/tools/main.py:170, mitmproxy/tools/web/webaddons.py:91 | not measured |
| debug | mitmproxy | mitmweb UI | web | node, --inspect, ./node_modules/vite/bin/vite.js | proposal | proposto | Start the Vite dev server with the Node.js inspector attached. | No debugger configuration is declared for web/; node --inspect is the standard Node.js debugger attach convention for Vite. |  | web |  |  |  |  | web/package.json:6, web/vite.config.ts:5 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MITMPROXY_SSLKEYLOGFILE | Path to write NSS TLS key log entries for decrypting captured traffic in Wireshark. | no | mitmproxy | starts, debug | mitmproxy/net/tls.py:148 | no | TLS master secret key logging |  |  |
| SSLKEYLOGFILE | Fallback path for TLS key logging when MITMPROXY_SSLKEYLOGFILE is unset. | no | mitmproxy | starts, debug | mitmproxy/net/tls.py:148 | no | TLS master secret key logging fallback |  |  |
| MITMPROXY_CASE_SENSITIVE_FILTERS | When set to 1, compiles flowfilter regular expressions case-sensitively instead of IGNORECASE. | no | mitmproxy | starts, tests | mitmproxy/flowfilter.py:59 | no | case-sensitive regex flow filters |  |  |
| MITMPROXY_EDITOR | Preferred external editor/viewer command spawned by the mitmproxy console TUI. | no | mitmproxy | starts | mitmproxy/tools/console/master.py:115, mitmproxy/tools/console/master.py:172 | no | console TUI external editor and viewer |  |  |
| EDITOR | Fallback external editor command used by the mitmproxy console TUI when MITMPROXY_EDITOR is unset. | no | mitmproxy | starts | mitmproxy/tools/console/master.py:117, mitmproxy/tools/console/master.py:174 | no | console TUI fallback external editor |  |  |
| PAGER | External pager command used by the console TUI when viewing message bodies. | no | mitmproxy | starts | mitmproxy/tools/console/master.py:173 | no | console TUI external read-only viewer |  |  |
| MITMPROXY_DEBUG_EXIT | Causes mitmproxy to exit after dumping system/thread debug info on SIGUSR1 or SIGUSR2. | no | mitmproxy | debug | mitmproxy/utils/debug.py:110, mitmproxy/utils/debug.py:124 | no | exit after SIGUSR1/SIGUSR2 debug info dump |  |  |
| PYTEST_CURRENT_TEST | Set automatically by pytest to filter cross-test log records and annotate asyncio tasks. | no | mitmproxy | tests | mitmproxy/log.py:73, mitmproxy/utils/asyncio_utils.py:46 | no | pytest test isolation checks |  |  |
| NODE_ENV | Controls whether Redux Toolkit enables immutability and serializability checks outside production. | no | mitmproxy | tests, starts, builds | web/src/js/ducks/store.ts:39 | no | Redux Toolkit development middleware checks |  |  |
| DOCS_ARCHIVE | Tag or version name enabling archive-mode output during Hugo and pdoc documentation builds. | no | docs | builds, release | docs/scripts/api-render.py:11, docs/src/config.toml:16 | no | versioned documentation archive build |  | `[{"where": "ci", "at": ".github/workflows/main.yml:213", "how": "reference"}]` |
| BUILD_VERSION | Version string embedded in locally built binary archives when GITHUB_REF is unset (defaults to dev). | no | mitmproxy | builds | release/build.py:95 | no | custom release archive version label | release/build.py:95 |  |
| CODECOV_TOKEN | Token authenticating CI test coverage uploads to Codecov. | yes | mitmproxy | release | .github/workflows/main.yml:65, .github/workflows/main.yml:177 | no | Codecov CI coverage upload |  | `[{"where": "ci", "at": ".github/workflows/main.yml:65", "how": "secret"}]` |
| APPLE_CERTIFICATE | Base64-encoded Apple Developer ID PKCS#12 code-signing certificate for macOS builds. | yes | mitmproxy | release | .github/workflows/main.yml:104 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:104", "how": "secret"}]` |
| APPLE_CERTIFICATE_PASSWORD | Password unlocking the macOS code-signing certificate imported into the CI keychain. | yes | mitmproxy | release | .github/workflows/main.yml:105 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:105", "how": "secret"}]` |
| APPLE_ID | Apple Developer account email used by notarytool to notarize mitmproxy.app. | no | mitmproxy | release | .github/workflows/main.yml:113 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:113", "how": "secret"}]` |
| APPLE_APP_PASSWORD | App-specific Apple ID password used by xcrun notarytool during macOS release builds. | yes | mitmproxy | release | .github/workflows/main.yml:114 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:114", "how": "secret"}]` |
| CI_BUILD_KEY | Fernet key decrypting release/installbuilder/license.xml.enc for Windows InstallBuilder builds. | yes | mitmproxy | release | release/build.py:305 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:148", "how": "secret"}]` |
| DOCKER_PASSWORD | Docker Hub password for pushing mitmproxy/mitmproxy images as mitmbot. | yes | mitmproxy | release | .github/workflows/main.yml:265 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:265", "how": "secret"}]` |
| TWINE_USERNAME | PyPI Twine username (__token__) used when uploading release wheels. | no | mitmproxy | release | release/deploy.py:73 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:318", "how": "literal"}]` |
| TWINE_PASSWORD | PyPI API token authenticating twine wheel uploads. | yes | mitmproxy | release | release/deploy.py:73 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:319", "how": "secret"}]` |
| AWS_ACCESS_KEY_ID | AWS access key ID used by release/deploy.py for S3 sync and CloudFront invalidation. | yes | mitmproxy | release | release/deploy.py:30 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:320", "how": "secret"}]` |
| AWS_SECRET_ACCESS_KEY | AWS secret access key authenticating S3 and CloudFront release deployments. | yes | mitmproxy | release | release/deploy.py:30 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:321", "how": "secret"}]` |
| AWS_DEFAULT_REGION | AWS region (us-west-2) for S3 and CloudFront deployment operations. | no | mitmproxy | release | release/deploy.py:30 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:322", "how": "literal"}]` |
| R2_ACCOUNT_ID | Cloudflare account ID forming the R2 S3-compatible endpoint URL. | yes | mitmproxy | release | release/deploy.py:55 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:327", "how": "secret"}]` |
| R2_ACCESS_KEY_ID | Cloudflare R2 access key ID for syncing tagged release binaries. | yes | mitmproxy | release | release/deploy.py:64 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:328", "how": "secret"}]` |
| R2_SECRET_ACCESS_KEY | Cloudflare R2 secret access key for syncing tagged release binaries. | yes | mitmproxy | release | release/deploy.py:65 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:329", "how": "secret"}]` |
| MSFT_APP_ID | Microsoft Store product ID (9NWNDLQMNZD7) targeted by MSIX submissions. | no | mitmproxy | release | release/deploy-microsoft-store.py:28 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:323", "how": "literal"}]` |
| MSFT_APP_FLIGHT | Optional Microsoft Store flight ID used on citest branch builds. | no | mitmproxy | release | release/deploy-microsoft-store.py:33 | no | Microsoft Store test flight deployment | release/deploy-microsoft-store.py:33 | `[{"where": "ci", "at": ".github/workflows/main.yml:367", "how": "literal"}]` |
| MSFT_TENANT_ID | Azure Entra ID tenant ID used to request a Microsoft Store submission token. | yes | mitmproxy | release | release/deploy-microsoft-store.py:37 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:324", "how": "secret"}]` |
| MSFT_CLIENT_ID | Azure Entra ID application client ID for Microsoft Store submissions. | yes | mitmproxy | release | release/deploy-microsoft-store.py:42 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:325", "how": "secret"}]` |
| MSFT_CLIENT_SECRET | Azure Entra ID client secret authenticating Microsoft Store Partner Center submissions. | yes | mitmproxy | release | release/deploy-microsoft-store.py:47 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:326", "how": "secret"}]` |
| GH_PUSH_TOKEN | GitHub token with permission to push release commits and tags to the protected main branch. | yes | mitmproxy | release | .github/workflows/release.yml:27 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:27", "how": "secret"}]` |
| GH_TOKEN | GitHub CLI token used by release/release.py to create releases and dispatch main.yml. | yes | mitmproxy | release | .github/workflows/release.yml:35 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:35", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mitmproxy | mitmweb UI | token | <form method="POST"> | mitmweb web UI login via startup-generated random token (printed in the console URL ?token=...) or configured --set web_password option, setting a signed mitmproxy-auth-<port> cookie. | mitmproxy/tools/web/templates/login.html:27 | mitmproxy/tools/web/app.py:259 | `{"from": "seed", "env": [], "at": "mitmproxy/tools/web/webaddons.py:27"}` | Authenticate and manage flows in mitmweb, Configure capture modes and execute commands in mitmweb, Save, replay and export captured flows |
| mitmproxy |  | token | if auth_scheme == "Bearer": | Automated HTTP API authentication to mitmweb using Authorization: Bearer <token> or the token query parameter. | mitmproxy/tools/web/app.py:253 | mitmproxy/tools/web/app.py:259 | `{"from": "seed", "env": [], "at": "mitmproxy/tools/web/webaddons.py:27"}` | Authenticate and manage flows in mitmweb |
| mitmproxy |  | basic | scheme, username, password = parse_http_basic_auth(auth_value) | Optional HTTP Basic Proxy-Authorization / Authorization and SOCKS5 username/password authentication enabled via --proxyauth (single user:pass, htpasswd file, or LDAP directory). | mitmproxy/addons/proxyauth.py:101 | mitmproxy/addons/proxyauth.py:102 | `{"from": "none", "env": []}` | Authenticate proxy clients against LDAP or credentials |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| examples/ folder (example addons, contrib scripts, and keys.yaml) | documentation and sample user addons, not part of the running mitmproxy runtime; also symlinked from docs/src/examples |
| test/ folder (pytest suite, benchmarks, offline test script, WireGuard test client binaries) | automated test suite and test fixtures rather than production runtime code |
| mitmproxy/contrib/ folder | vendored third-party libraries (wbxml, imghdr, Kaitai Struct TLS/DTLS parsers) |
| Reusable GitHub workflows in mhils/workflows | external repository referenced by .github/workflows/main.yml (build-wheel and check jobs) outside this checkout |
| mitmproxy_rs native Rust networking layer | external dependency installed from PyPI providing WireGuard, local redirector, TUN, UDP server, and OS process info implementations outside this repository |

### Of the graph

| what | class |
| --- | --- |
| Two modules share the same manifest name `mitmproxy`: the root Python distribution (pyproject.toml, root `.`) and the npm frontend (web/package.json, root `web`); they are distinguished by their `root`. | shared_module_name |
| Not all individual tests are enumerated in entry_points.test: the repository contains 185 pytest files under test/ (plus 8 test_*.py files under examples/contrib/ excluded by pyproject.toml testpaths = 'test') and 85 Jest *Spec.{ts,tsx,js} files under web/src/js/__tests__/. | not_enumerated |
| Not all mitmproxy console/addon commands and hooks are enumerated in entry_points.command and entry_points.hook: mitmproxy registers dozens of @command.command handlers and addon lifecycle hooks dynamically across 30+ default addons in mitmproxy/addons/. | not_enumerated |
| Tornado web API routes in mitmproxy/tools/web/app.py use regex URL patterns with optional `.json` suffixes (e.g. /flows(?:\.json)?, /options(?:\.json)?, /state(?:\.json)?) so the same routes work live and against static viewer JSON exports. | dynamic_url |
| mitmweb SPA constructs flow content and resource URLs dynamically via MessageUtils.getContentURL (web/src/js/flow/utils.ts:71) and WebsocketBackend.fetchData (`./${resource}`, web/src/js/backends/websocket.tsx:114). | dynamic_url |
| POST /options/save (mitmproxy/tools/web/app.py:818) is currently a commented-out no-op stub (`pass`), though still called by web/src/js/ducks/options.ts:84. | note |
| The Flask onboarding app (mitmproxy/addons/onboardingapp/__init__.py) does not bind its own TCP socket; it is mounted inside the proxy HTTP pipeline via asgiapp.WSGIApp whenever a proxied request targets onboarding_host (`mitm.it`). | note |
| mitmproxy/tools/web/index.html and mitmproxy/tools/web/static/*.{js,css} are committed Vite build outputs of web/; mitmproxy/tools/web/web_columns.py, web/src/js/ducks/_options_gen.ts, web/src/js/backends/consts.ts, and web/src/js/filt/{filt,command}.js are committed generated files. | generated_code |
| web/index.html:8 links src/css/vendor.less which does not exist in the repository. | missing_file |
| docs/src/examples is a symlink to the root examples/ folder. | symlink |
| Native WireGuard, local redirector, TUN interface, UDP server, and OS process info implementations live in the external Rust package `mitmproxy_rs` outside this repository. | outside_repository |
| Reusable GitHub Actions workflows (mhils/workflows/.github/workflows/python-build.yml and alls-green.yml) live outside this repository. | outside_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| mitmproxy | Linting (tox -e lint -> ruff check .), static type checking (tox -e mypy -> mypy), formatting/lockfile maintenance (tox -e fix -> ruff check --fix-only . and ruff format ., uv lock in autofix.yml), and release/deploy commands (./release/release.py, ./release/deploy.py, ./release/deploy-microsoft-store.py) | Declared in pyproject.toml, .github/workflows/main.yml, .github/workflows/autofix.yml, and .github/workflows/release.yml, outside the five command kinds. | other_kind |
| mitmproxy | Web UI formatting (npm run prettier -> prettier --write .) and lint autofix (npm run eslint -> eslint --fix .) in web/package.json | Declared in web/package.json:7-8, outside the five command kinds. | other_kind |
| docs | Documentation upload and bucket provisioning scripts (docs/upload-stable.sh, docs/upload-archive.sh, docs/setup.sh) | Deployment/release scripts in docs/ outside the five command kinds. | other_kind |
| docs | No automated test suite for the Hugo documentation site | CI builds docs/ via ./docs/build.py (.github/workflows/main.yml:205) but declares no test suite for docs/. | no_tests |
| docs | No debugger configuration for the Hugo documentation server | Hugo static site generation has no standard attach debugger configuration in the repository. | no_debug |
| mitmproxy | No browser end-to-end or live terminal UI tests for mitmweb UI, mitmproxy Console, Onboarding App, or Documentation Site | web/ tests run in Jest with jsdom (web/jest.config.js:4) and Python tests exercise Tornado, Flask, and urwid widgets in-process without driving a real browser or TTY. | no_ui_tests |
| mitmproxy | Vite development server port for web/ (npm start) | web/vite.config.ts sets server.host and proxy target 127.0.0.1:8081 but omits server.port, relying on Vite's default 5173. | port_not_declared |
| docs | Hugo documentation preview server port (hugo server -D) | docs/modd.conf:6 and docs/README.md:14 invoke hugo server -D without specifying --port, relying on Hugo's default 1313. | port_not_declared |
| mitmproxy | Reusable GitHub Actions and workflows under mhils/workflows (checkout, setup-uv, uv-sync, setup-python, python-build.yml, alls-green.yml) | Referenced from .github/workflows/main.yml and release.yml, but defined in an external GitHub repository outside this checkout. | outside_repository |
| mitmproxy | Release builds and multi-target deployments (macOS notarization, InstallBuilder license decryption, PyPI, Docker Hub, AWS S3/CloudFront, Cloudflare R2, Microsoft Store) | Require maintainer credentials and vendor accounts configured as GitHub Actions secrets; local runs and tests require none. | external_account_required |
