# Posting (`posting`)

Written by `python tests/references/case_pages.py` from the references in `examples/posting/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/darrenburns/posting |
| commit | 32c45669032342cf9b95d5758af47a0d93de0ad7 |
| licence | Apache-2.0 |
| why | Terminal API client in one repository with two products, the Go rewrite Posting 3 (TUI, headless run, import and Unix-socket remote control for agents) and the Python Textual Posting 2 sharing the root with it, plus an MkDocs site and demo servers; it proves two ecosystems at one root and a TUI with a local IPC surface. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 57 |
| flows | 18 |
| flow steps | 94 |
| modules | 2 |
| entry points | 88 |
| routes joined to callers | 26 |
| external calls | 17 |
| stores | 11 |
| declared commands | 36 |
| proposed commands | 3 |
| environment variables | 20 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Posting | altro |  |  |  | Terminal API client: the Go rewrite Posting 3 (TUI, headless run, import and remote control), the Python Textual Posting 2 kept in the same tree, the MkDocs website, demo servers and release automation. | . | `[{"at": "go.mod:1", "has": "module github.com/darrenburns/posting/v3"}, {"at": "pyproject.toml:2", "has": "name = \"posting\""}]` |  |  |  |  |  |  |
| Posting 3 | applicazione |  | Posting | Terminal | Go terminal HTTP, GraphQL, gRPC and WebSocket client built on Terma; one binary with the TUI and the run, import, remote and locate subcommands. | cmd/posting, internal, skills | `[{"at": "cmd/posting/main.go:1", "has": "Command posting is the Posting 3 terminal HTTP client"}, {"at": "cmd/posting/main.go:125", "has": "terma.Run(app)"}]` |  |  |  |  |  |  |
| Request editor | schermata |  | Posting 3 | Terminal | Request tabs with the URL bar, method and kind (HTTP, GraphQL, gRPC, WebSocket), headers, query, body, auth, options and the send and save actions. | internal/ui/app.go, internal/ui/actions.go, internal/ui/session.go, internal/ui/session_tabs.go, internal/ui/request_view.go, internal/ui/urlbar.go, internal/ui/kv_editor.go, internal/ui/scroll_form.go, internal/ui/smart_input.go, internal/ui/completion.go, internal/ui/url_completion.go, internal/ui/url_history.go, internal/ui/kinds.go, internal/ui/kind_graphql.go, internal/ui/kind_grpc.go, internal/ui/kind_websocket.go, internal/ui/multipart.go, internal/ui/upload_path.go, internal/ui/header_names.go, internal/ui/external.go, internal/ui/curl.go, internal/ui/controls.go | `[{"at": "internal/ui/request_view.go:12", "has": "type requestPanel struct"}, {"at": "internal/ui/actions.go:26", "has": "id: \"send-request\""}]` |  |  |  |  |  |  |
| Response viewer | schermata |  | Posting 3 | Terminal | Response panel: status, body with JSON prettifying, search and image preview, headers, cookies, trace, stream messages and saving the body to a file. | internal/ui/response_view.go, internal/ui/response_body_keys.go, internal/ui/response_body_search.go, internal/ui/response_image.go, internal/ui/response_json.go, internal/ui/response_messages.go, internal/ui/response_save.go, internal/ui/response_table_copy.go, internal/ui/highlight.go, internal/ui/summary.go | `[{"at": "internal/ui/response_view.go:36", "has": "func (p responsePanel) Build"}]` |  |  |  |  |  |  |
| Collection browser | schermata |  | Posting 3 | Terminal | Sidebar tree of the collection's folders and requests, with search and reload when files change on disk. | internal/ui/sidebar.go::buildTree, internal/ui/tree_search.go, internal/ui/watch.go | `[{"at": "internal/ui/sidebar.go:42", "has": "func buildTree(c *model.Collection)"}]` |  |  |  |  |  |  |
| History tab | schermata |  | Posting 3 | Terminal | Sidebar tab listing previously sent requests and their responses for the collection, newest first. | internal/ui/sidebar.go::historyView, internal/ui/history.go | `[{"at": "internal/ui/sidebar.go:336", "has": "type historyView struct"}]` |  |  |  |  |  |  |
| Command palette | schermata |  | Posting 3 | Terminal | Palette of commands: environments, themes, layout, curl import and export, variables, help and request actions. | internal/ui/overlays.go::openPalette, internal/ui/commands.go, internal/ui/logo_menu.go, internal/ui/themes.go, internal/ui/environments.go | `[{"at": "internal/ui/overlays.go:58", "has": "func (a *App) openPalette()"}]` |  |  |  |  |  |  |
| Save request dialog | schermata |  | Posting 3 | Terminal | Overlay asking for the name and folder of a request saved for the first time. | internal/ui/overlays.go::saveOverlay | `[{"at": "internal/ui/overlays.go:585", "has": "type saveOverlay struct"}]` |  |  |  |  |  |  |
| Request senders | funzionalità |  | Posting 3 |  | Clients that send a request by kind: HTTP (with digest auth, uploads, SSE and TLS client certificates), gRPC with reflection and streams, and WebSocket. | internal/client, internal/model, internal/curl, internal/grpcurl | `[{"at": "internal/client/client.go:50", "has": "type Sender interface"}, {"at": "internal/client/bykind.go:11", "has": "type ByKind struct"}]` |  |  |  |  |  |  |
| OAuth 2 client | autenticazione |  | Posting 3 |  | Obtains OAuth 2.0 bearer tokens for requests (authorization code with PKCE in the browser, client credentials, refresh) and keeps them in the OS credential store. | internal/client/oauth.go, internal/ui/oauth.go | `[{"at": "internal/client/oauth.go:99", "has": "func (o *OAuth) authorize("}]` |  |  |  |  |  |  |
| Remote control server | servizio o API |  | Posting 3 |  | Unix-socket JSON server inside a running TUI that answers posting remote: list, show, open, send, save requests, switch environments and read the last response. | internal/remote/server.go, internal/remote/protocol.go, internal/remote/owner_unix.go, internal/remote/owner_other.go, internal/ui/remote.go | `[{"at": "internal/remote/server.go:48", "has": "net.Listen(\"unix\", path)"}, {"at": "internal/ui/remote.go:26", "has": "func (a *App) handleRemote("}]` | RPC /info, RPC /requests, RPC /show, RPC /open, RPC /send, RPC /response, RPC /env, RPC /save |  |  |  |  |  |
| Run command | servizio o API |  | Posting 3 | Terminal | posting run: sends one request file or a whole collection folder without the UI and prints a pass/fail report, optionally as JSON. | cmd/posting/run.go | `[{"at": "cmd/posting/run.go:150", "has": "func runCommand("}]` |  |  |  |  |  |  |
| Import command | servizio o API |  | Posting 3 | Terminal | posting import: converts an OpenAPI document, a Postman collection (with environments) or a Bruno folder into a Posting collection. | cmd/posting/import.go, internal/importing | `[{"at": "cmd/posting/import.go:94", "has": "func importCommand("}]` |  |  |  |  |  |  |
| Remote command | servizio o API |  | Posting 3 | Terminal | posting remote: finds running instances by their sockets and sends them commands; also prints the embedded agent skill. | cmd/posting/remote.go, internal/remote/client.go, skills | `[{"at": "cmd/posting/remote.go:199", "has": "func remoteCommand("}, {"at": "skills/skills.go:10", "has": "go:embed using-posting/SKILL.md"}]` |  |  |  |  |  |  |
| Response history files | filesystem |  | Posting 3 |  | One JSON file per collection under $XDG_DATA_HOME/posting/history, holding the last sent requests and responses under a lock file. | internal/history | `[{"at": "internal/history/history.go:35", "has": "+\".json\""}]` |  |  |  |  |  |  |
| Environment memory | filesystem |  | Posting 3 |  | environments.json in the data directory: the environment last chosen in each collection. | internal/env/memory.go | `[{"at": "internal/paths/paths.go:46", "has": "environments.json"}]` |  |  |  |  |  |  |
| Instance sockets | filesystem |  | Posting 3 |  | Private directory ($XDG_RUNTIME_DIR/posting or a per-user temporary one) holding one <pid>.sock per running instance. | internal/paths/paths.go::SocketDir | `[{"at": "internal/paths/paths.go:51", "has": "func SocketDir() string"}]` |  |  |  |  |  |  |
| Posting 2 | applicazione |  | Posting | Terminal | The Python Textual version of the client (2.11.2), kept in src/posting and maintained on the 2.x branch. | src/posting | `[{"at": "src/posting/app.py:1313", "has": "class Posting(App[None]"}, {"at": "pyproject.toml:50", "has": "posting = \"posting.__main__:cli\""}]` |  |  |  |  |  |  |
| Main screen | schermata |  | Posting 2 | Terminal | Textual main screen with the collection browser, request editor, response area and history browser. | src/posting/app.py, src/posting/widgets | `[{"at": "src/posting/app.py:122", "has": "class MainScreen(Screen[None]):"}]` |  |  |  |  |  |  |
| Request scripts | funzionalità |  | Posting 2 |  | Loads the setup, on_request and on_response Python scripts a request names, relative to the collection, and runs them. | src/posting/scripts.py | `[{"at": "src/posting/scripts.py:174", "has": "spec_from_file_location"}]` |  |  |  |  |  |  |
| Collection importers | funzionalità |  | Posting 2 |  | Converters from OpenAPI, Postman and curl into Posting 2 requests. | src/posting/importing | `[{"at": "src/posting/importing/open_api.py:382", "has": "def import_openapi_spec("}]` |  |  |  |  |  |  |
| Posting 2 command line | servizio o API |  | Posting 2 | Terminal | Click group of Posting 2: the default TUI start, locate, import and sponsors. | src/posting/__main__.py | `[{"at": "src/posting/__main__.py:45", "has": "@click.group(cls=DefaultGroup"}]` |  |  |  |  |  |  |
| Collection directory | filesystem |  | Posting |  | Folder of *.posting.yaml request files (default $XDG_DATA_HOME/posting/default), read and written by both versions. | internal/collection, src/posting/collection.py, internal/paths/paths.go::DefaultCollectionDir | `[{"at": "internal/collection/dir.go:44", "has": "func (d Dir) Load()"}, {"at": "internal/paths/paths.go:37", "has": "DefaultCollectionDir"}]` |  |  |  |  |  |  |
| Request | entità |  | Collection directory | Collection directory | A saved request: method or kind, URL, headers, body, auth, options and scripts, one YAML file each. | internal/model/request.go, src/posting/collection.py::RequestModel | `[{"at": "internal/model/request.go:184", "has": "type Request struct"}, {"at": "src/posting/collection.py:156", "has": "class RequestModel(BaseModel)"}]` |  |  |  |  |  |  |
| Environment files | filesystem |  | Posting |  | dotenv files (posting.env, NAME.env, NAME.local.env) giving the variables substituted into requests. | internal/env/dotenv.go, src/posting/variables.py, src/posting/environments.py | `[{"at": "internal/env/dotenv.go:253", "has": "func Load(files []string)"}]` |  |  |  |  |  |  |
| Config file | filesystem |  | Posting |  | config.yaml under $XDG_CONFIG_HOME/posting (or $POSTING_CONFIG_FILE), shared by both versions, with POSTING_* variables overriding it. | internal/config, internal/paths/paths.go::ConfigFile, src/posting/config.py, src/posting/locations.py | `[{"at": "internal/paths/paths.go:33", "has": "config.yaml"}, {"at": "internal/config/config.go:163", "has": "func Load()"}]` |  |  |  |  |  |  |
| Themes directory | filesystem |  | Posting |  | User theme YAML files under $XDG_DATA_HOME/posting/themes. | internal/themes, src/posting/themes.py, internal/paths/paths.go::ThemeDir | `[{"at": "internal/themes/themes.go:73", "has": "func LoadDir(dir string)"}]` |  |  |  |  |  |  |
| History database | database |  | Posting | SQLite | Posting 2's per-collection SQLite history file under $XDG_DATA_HOME/posting/history. | src/posting/history.py | `[{"at": "src/posting/history.py:58", "has": "sqlite3.connect(self.path"}]` |  |  |  |  |  |  |
| Recorded response | entità |  | History database | History database | A request and its response recorded by Posting 2 in the responses table. | src/posting/history.py::HistoryRecord | `[{"at": "src/posting/history.py:65", "has": "CREATE TABLE IF NOT EXISTS responses"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Posting | Browser, Github Pages | MkDocs Material website (posting.sh) with guides, a custom homepage, palettes and the Posting 3 screens embedded as HTML. | docs, mkdocs.yml | `[{"at": "mkdocs.yml:1", "has": "site_name: Posting"}, {"at": "mkdocs.yml:63", "has": "docs/scripts/dev_styles.py"}]` |  |  |  |  |  |  |
| gRPC demo server | servizio o API |  | Posting |  | Local plaintext gRPC playground with server reflection and the four RPC shapes, plus a collection that calls it. | examples/grpc | `[{"at": "examples/grpc/main.go:40", "has": "net.Listen(\"tcp\", *address)"}]` | RPC /demo.v1.Greeter/SayHello, RPC /demo.v1.Greeter/StreamGreetings, RPC /demo.v1.Greeter/CollectNames, RPC /demo.v1.Greeter/Chat |  |  |  |  |  |
| Sample API demo | servizio o API |  | Posting |  | Small fake HTTP API with canned answers on 127.0.0.1:8765 and the sample-api collection used for the README demo. | demo/server.py, demo/sample-api | `[{"at": "demo/server.py:94", "has": "ThreadingHTTPServer((\"127.0.0.1\", port), Handler)"}]` | GET /health, GET /users, GET /users/{id}, GET /auth/me, GET /orders, POST /users, POST /graphql, POST /auth/login, POST /orders, POST /{path}, PATCH /{path}, DELETE /{path} |  |  |  |  |  |
| README demo recording | altro |  | Posting |  | Script and VHS tape that build Posting 3, start the sample API and record docs/assets/readme.gif. | demo/record.sh, demo/readme.tape | `[{"at": "demo/record.sh:24", "has": "vhs demo/readme.tape"}]` |  |  |  |  |  |  |
| Posting 2 test suite | altro |  | Posting |  | pytest suite of Posting 2 with Textual SVG snapshot tests, sample collections, configs, environments and themes. | tests | `[{"at": "tests/test_snapshots.py:50", "has": "snap_compare(POSTING_MAIN"}]` |  |  |  |  |  |  |
| Agent environment setup | altro |  | Posting |  | Setup for coding-agent sandboxes: installs the go.mod Go version, downloads modules and warms the build cache; a Codex environment file. | .agents/setup, .codex/environments/environment.toml | `[{"at": ".agents/setup:51", "has": "step \"Build\" go build ./..."}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Posting | Github Actions | GitHub Actions workflows, the GoReleaser configuration and the Makefile. | .github/workflows, .goreleaser.yaml, Makefile | `[{"at": ".github/workflows/test.yml:1", "has": "name: Continuous Integration"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | Continuous Integration: gofmt check, go build, vet and test on Linux and macOS, a GoReleaser check and snapshot build, and the Python test suite with coverage. | .github/workflows/test.yml | `[{"at": ".github/workflows/test.yml:30", "has": "go test ./..."}]` |  |  |  |  |  |  |
| Coverage comment workflow | altro |  | Repository automation | Github Actions | Follow-up workflow that posts the coverage comment on a pull request after CI succeeds. | .github/workflows/coverage.yml | `[{"at": ".github/workflows/coverage.yml:3", "has": "name: Post Coverage Comment"}]` |  |  |  |  |  |  |
| Release workflow | altro |  | Repository automation | Github Actions | On a v* tag, GoReleaser builds Posting 3 for Linux, macOS and Windows, publishes the GitHub release and the posting@beta cask, then the cask is installed and checked on macOS. | .github/workflows/release.yml, .goreleaser.yaml | `[{"at": ".github/workflows/release.yml:28", "has": "args: release --clean"}, {"at": ".goreleaser.yaml:5", "has": "main: ./cmd/posting"}]` |  |  |  |  |  |  |
| Docs deploy workflow | altro |  | Repository automation | Github Actions | On a push to main, builds the MkDocs site and pushes it to GitHub Pages. | .github/workflows/docs.yml | `[{"at": ".github/workflows/docs.yml:28", "has": "mkdocs gh-deploy --force"}]` |  |  |  |  |  |  |
| Make targets | altro |  | Repository automation |  | Makefile targets: Python tests (parallel and serial), snapshot update, docs homepage screens and the README demo. | Makefile | `[{"at": "Makefile:19", "has": "docs-screens:"}]` |  |  |  |  |  |  |
| API developer | attore | external |  |  | A person who builds, sends and saves API requests in the terminal. |  | `[{"at": "cmd/posting/main.go:75", "has": "Usage: posting [options]"}]` |  | cmd/posting/main.go:75, src/posting/__main__.py:45 |  |  |  |  |
| Coding agent or script | attore | external |  |  | A coding agent or a script that drives Posting without the UI: posting run, or posting remote against a running instance. |  | `[{"at": "cmd/posting/remote.go:40", "has": "skill             Print a skill that teaches coding agents"}]` |  | cmd/posting/remote.go:40, cmd/posting/run.go:24 |  |  |  |  |
| Maintainer | attore | external |  |  | The maintainer who pushes release tags and regenerates documentation media. |  | `[{"at": ".github/workflows/release.yml:6", "has": "tags: [\"v*\"]"}]` |  | .github/workflows/release.yml:6, Makefile:19 |  |  |  |  |
| Terminal | dispositivo | external |  |  | The terminal emulator both versions draw in. |  | `[{"at": "cmd/posting/main.go:125", "has": "terma.Run(app)"}]` |  | cmd/posting/main.go:125, src/posting/app.py:1313 |  |  |  |  |
| Browser | dispositivo | external |  |  | The user's web browser: it shows the documentation site and the OAuth 2 sign-in page. |  | `[{"at": "internal/client/oauth.go:344", "has": "o.openURL(authURL)"}]` |  | mkdocs.yml:2, internal/client/oauth.go:344 |  |  |  |  |
| Target APIs | servizio o API | external |  |  | Whatever HTTP, GraphQL, gRPC or WebSocket servers the user's requests name (the samples use jsonplaceholder.typicode.com). |  | `[{"at": "internal/client/http.go:216", "has": "httpClient.Do(httpReq)"}]` |  | internal/client/http.go:216, internal/client/grpc.go:519, internal/client/websocket.go:180, src/posting/app.py:478 | piattaforma di integrazione | APIs under test that receive the user's requests | HTTP, gRPC and WebSocket calls built from the collection and environment |  |
| OAuth 2 authorization server | autenticazione | external |  |  | The authorization and token endpoints a request's OAuth 2 settings name. |  | `[{"at": "internal/client/oauth.go:356", "has": "config.Exchange(ctx, out.code"}]` |  | internal/client/oauth.go:255, internal/client/oauth.go:356 | provider | issuer of the bearer tokens requests carry | authorization code with PKCE through the browser and a loopback redirect, client credentials and refresh over HTTPS |  |
| OS credential store | servizio o API | external |  |  | The platform keychain or secret service where OAuth tokens are kept under the service name posting.oauth2. |  | `[{"at": "internal/client/oauth.go:45", "has": "keyring.Set(\"posting.oauth2\", key, value)"}]` |  | internal/client/oauth.go:44, go.mod:15 | provider | storage of OAuth tokens | go-keyring calls to the operating system's credential store |  |
| External editor and pager | altro | external |  |  | The programs named by $EDITOR and $PAGER (or the config) that edit a body or page a response. |  | `[{"at": "internal/ui/external.go:40", "has": "exec.Command(args[0]"}]` |  | internal/ui/external.go:40, internal/config/config.go:152 | provider | editing request bodies and paging responses outside the TUI | subprocess on a temporary file while the TUI suspends |  |
| Import sources | filesystem | external |  |  | OpenAPI documents, Postman collection and environment exports and Bruno folders given to an import. |  | `[{"at": "cmd/posting/import.go:246", "has": "io.ReadAll(io.LimitReader(f, maxImportSize+1))"}]` |  | cmd/posting/import.go:246, src/posting/importing/open_api.py:387 |  |  |  |  |
| Local files of the user | filesystem | external |  |  | Files a request names or a person picks: upload bodies, .proto schemas, TLS CA bundles, client certificates and keys, and response bodies saved to a path. |  | `[{"at": "internal/client/upload.go:169", "has": "os.Open(segment.path)"}]` |  | internal/client/upload.go:169, internal/client/grpc_schema.go:257, internal/client/tls.go:36, internal/ui/response_save.go:64 |  |  |  |  |
| SQLite | database | external |  |  | SQLite engine used by Posting 2 for its history files. |  | `[{"at": "src/posting/history.py:5", "has": "import sqlite3"}]` |  | src/posting/history.py:5, src/posting/history.py:58 | provider | engine of the Posting 2 response history | Python sqlite3 in process on a local file | sqlite |
| GitHub | servizio o API | external |  |  | Hosts the repository, its pull requests and releases, and the darrenburns/homebrew-homebrew tap repository. |  | `[{"at": ".goreleaser.yaml:40", "has": "name: homebrew-homebrew"}]` |  | .goreleaser.yaml:38, .github/workflows/coverage.yml:24 | provider | repository, releases, pull request comments and the Homebrew tap | repository events, GoReleaser publishing and a coverage comment action | github |
| Github Actions | servizio o API | external |  |  | Runs the CI, coverage comment, release and docs workflows. |  | `[{"at": ".github/workflows/test.yml:18", "has": "runs-on: ${{ matrix.os }}"}]` |  | .github/workflows/test.yml:3, .github/workflows/release.yml:4 | provider | CI, release and documentation runner | workflow files triggered by pushes, pull requests, tags and workflow runs | github.actions |
| Github Pages | servizio o API | external |  |  | Serves the built documentation site at posting.sh. |  | `[{"at": ".github/workflows/docs.yml:28", "has": "mkdocs gh-deploy --force"}]` |  | .github/workflows/docs.yml:28, docs/CNAME:1 | provider | hosting of the documentation site | mkdocs gh-deploy pushes the built site to the gh-pages branch | github.pages |
| Homebrew | servizio o API | external |  |  | Package manager through which the posting@beta cask is installed. |  | `[{"at": ".github/workflows/release.yml:49", "has": "brew install darrenburns/homebrew/posting@beta"}]` |  | .goreleaser.yaml:36, .github/workflows/release.yml:49 | provider | distribution of the Posting 3 beta to macOS users | cask generated by GoReleaser into a tap, installed with brew |  |

## 4. Flows

### Request sending

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API developer, Request editor, Environment files, Request senders, Local files of the user, Target APIs, Response viewer, Response history files, History tab |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API developer | ctrl+j or alt+enter on a request |

**Effects**

| node | what |
| --- | --- |
| Response viewer | status, headers and body shown |
| Response history files | entry appended to the collection's history |
| History tab | entry listed |
| Target APIs | request received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Request editor | send keystroke on the open request | attiva | internal/ui/actions.go:26 | id: "send-request" |
| 2 | Environment files | Request editor | variables of the active environment | legge | internal/ui/app.go:667 | a.requestVariables(req) |
| 3 | Request editor | Request senders | request snapshot with resolved variables | chiama | internal/ui/session.go:678 | sender.Send(ctx, call) |
| 4 | Local files of the user | Request senders | upload bodies, proto schemas and TLS certificate files the request names | legge | internal/client/upload.go:169 | os.Open(segment.path) |
| 5 | Request senders | Target APIs | HTTP, gRPC or WebSocket request and its response | chiama | internal/client/http.go:216 | httpClient.Do(httpReq) |
| 6 | Request editor | Response viewer | response of the exchange | trasferisce | internal/ui/session.go:770 | s.response.Set(resp) |
| 7 | Request editor | Response history files | history entry of the exchange | scrive | internal/ui/history.go:131 | store.Append(entry) |
| 8 | Request editor | History tab | new history entry | trasferisce | internal/ui/history.go:136 | a.setHistory(append( |

### OAuth 2 authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API developer, Request editor, Request senders, OAuth 2 client, OS credential store, OAuth 2 authorization server, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API developer | sending a request whose auth is OAuth 2 |

**Effects**

| node | what |
| --- | --- |
| OS credential store | token stored for the next requests |
| Request senders | request carries the bearer token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Request editor | send keystroke on the open request | attiva | internal/ui/actions.go:26 | id: "send-request" |
| 2 | Request editor | Request senders | request snapshot with resolved variables | chiama | internal/ui/session.go:678 | sender.Send(ctx, call) |
| 3 | Request senders | OAuth 2 client | request whose auth is OAuth 2 | chiama | internal/client/http.go:86 | h.OAuth.authorize( |
| 4 | OS credential store | OAuth 2 client | stored token | legge | internal/client/oauth.go:138 | o.store.Get(key) |
| 5 | OAuth 2 client | OAuth 2 authorization server | client credentials grant | chiama | internal/client/oauth.go:170 | cc.Token(ctx) |
| 6 | OAuth 2 client | Browser | authorization URL with PKCE challenge | attiva | internal/client/oauth.go:344 | o.openURL(authURL) |
| 7 | Browser | OAuth 2 authorization server | user's sign-in and consent | chiama | internal/client/oauth.go:341 | config.AuthCodeURL(state |
| 8 | OAuth 2 authorization server | OAuth 2 client | authorization code on the loopback redirect | trasferisce | internal/client/oauth.go:289 | net.Listen("tcp", redirect.Host) |
| 9 | OAuth 2 client | OAuth 2 authorization server | authorization code and PKCE verifier | chiama | internal/client/oauth.go:356 | config.Exchange(ctx, out.code |
| 10 | OAuth 2 client | OS credential store | access and refresh token | scrive | internal/client/oauth.go:190 | o.store.Set(key, string(data)) |
| 11 | OAuth 2 client | Request senders | bearer token for the request | trasferisce | internal/client/oauth.go:202 | model.AuthBearer |

### Request saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | API developer, Request editor, Save request dialog, Request, Collection browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API developer | ctrl+s on a request |

**Effects**

| node | what |
| --- | --- |
| Request | *.posting.yaml written atomically |
| Collection browser | tree shows the saved request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Request editor | save keystroke | attiva | internal/ui/actions.go:30 | id: "save-request" |
| 2 | Request editor | Save request dialog | unsaved request with a proposed name and folder | attiva | internal/ui/app.go:790 | a.overlay.Set("save") |
| 3 | Save request dialog | Request | new request file | scrive | internal/ui/overlays.go:576 | a.createRequest(req) |
| 4 | Request editor | Request | updated request file | scrive | internal/ui/app.go:815 | a.store.Save(req) |
| 5 | Request editor | Collection browser | request added or replaced in the tree | trasferisce | internal/ui/app.go:845 | a.refreshTree() |

### Collection opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API developer, Posting 3, Config file, Environment files, Environment memory, Collection directory, Themes directory, Instance sockets, Collection browser, Response history files, History tab |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API developer | posting --collection DIR --env NAME |

**Effects**

| node | what |
| --- | --- |
| Collection browser | collection tree shown |
| History tab | history listed |
| Instance sockets | socket ready for posting remote |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Posting 3 | collection folder and environment names | attiva | cmd/posting/main.go:91 | fs.StringVar(&opts.collection, "collection" |
| 2 | Config file | Posting 3 | settings | legge | cmd/posting/main.go:151 | config.Load() |
| 3 | Environment files | Posting 3 | environment files given or found | legge | cmd/posting/main.go:171 | environmentFiles(opts.envFiles, envDirs) |
| 4 | Environment memory | Posting 3 | environment last used in this collection | legge | cmd/posting/main.go:176 | memory.Recall(dir) |
| 5 | Collection directory | Posting 3 | request files of the collection | legge | cmd/posting/main.go:186 | store.Load() |
| 6 | Themes directory | Posting 3 | user themes | legge | cmd/posting/main.go:193 | themes.LoadDir(settings.ThemeDirectory) |
| 7 | Posting 3 | Instance sockets | socket of this instance | scrive | cmd/posting/main.go:140 | remote.Listen(paths.SocketDir() |
| 8 | Posting 3 | Collection browser | loaded collection and settings | chiama | cmd/posting/main.go:119 | ui.New(cfg) |
| 9 | Response history files | History tab | past exchanges of the collection | legge | internal/ui/app.go:254 | cfg.History.Load() |

### Collection reload

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Collection directory, Collection browser, Request editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Collection directory | request files change on disk (polled signature) |

**Effects**

| node | what |
| --- | --- |
| Request editor | unedited tabs show the files' new content |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Collection directory | Collection browser | changed request files | legge | internal/ui/watch.go:33 | root, _ := w.Load() |
| 2 | Collection browser | Request editor | new versions of unedited open requests | trasferisce | internal/ui/watch.go:34 | a.replaceCollection(root) |

### Environment switch

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | API developer, Command palette, Environment files, Environment memory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API developer | an environment picked in the palette |

**Effects**

| node | what |
| --- | --- |
| Command palette | active environment switched |
| Environment memory | choice remembered for the next launch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Command palette | chosen environment | attiva | internal/ui/environments.go:236 | a.switchEnvironment(files) |
| 2 | Environment files | Command palette | variables of each candidate environment | legge | internal/ui/environments.go:238 | a.env.source.Load(files) |
| 3 | Command palette | Environment memory | chosen environment for this collection | scrive | internal/ui/environments.go:199 | a.env.remember(files) |

### Body editing in an external editor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API developer, Request editor, External editor and pager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API developer | f4 in a body or text area |

**Effects**

| node | what |
| --- | --- |
| Request editor | text replaced by the edited file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Request editor | f4 on a text area | attiva | internal/ui/external.go:86 | Key: "f4", Name: "Editor" |
| 2 | Request editor | External editor and pager | text in a temporary file | chiama | internal/ui/external.go:40 | exec.Command(args[0] |
| 3 | External editor and pager | Request editor | edited text | trasferisce | internal/ui/external.go:59 | a.runOnText(a.settings.Editor |

### Headless collection run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Coding agent or script, Run command, Config file, Collection directory, Environment files, Request senders, Target APIs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Coding agent or script | posting run PATH [--json] [--fail-fast] |

**Effects**

| node | what |
| --- | --- |
| Coding agent or script | report and exit status |
| Target APIs | requests received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Coding agent or script | Run command | request file or folder, environments and flags | attiva | cmd/posting/main.go:63 | case "run": |
| 2 | Config file | Run command | settings, refused if invalid | legge | cmd/posting/run.go:170 | config.Load() |
| 3 | Collection directory | Run command | selected request files | legge | cmd/posting/run.go:268 | (collection.Dir{Root: target}).Load() |
| 4 | Environment files | Run command | environment variables | legge | cmd/posting/run.go:182 | env.Load(files) |
| 5 | Run command | Request senders | each request with variables and captures of earlier ones | chiama | cmd/posting/run.go:323 | sender.Send(ctx, client.Call{ |
| 6 | Request senders | Target APIs | HTTP, gRPC or WebSocket request and its response | chiama | internal/client/http.go:216 | httpClient.Do(httpReq) |
| 7 | Run command | Coding agent or script | pass/fail report, text or JSON | trasferisce | cmd/posting/run.go:234 | printRunReport(report, opts.json |

### Collection import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API developer, Import command, Import sources, Collection directory, Environment files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API developer | posting import [--type FORMAT] [-o DIR] SOURCE [ENVIRONMENT...] |

**Effects**

| node | what |
| --- | --- |
| Collection directory | new collection written |
| Environment files | env files written beside it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Import command | source paths, format and output folder | attiva | cmd/posting/main.go:57 | case "import": |
| 2 | Import sources | Import command | OpenAPI, Postman or Bruno content | legge | cmd/posting/import.go:246 | io.ReadAll(io.LimitReader(f, maxImportSize+1)) |
| 3 | Import command | Collection directory | converted request files | scrive | cmd/posting/import.go:126 | importing.Write(result, output) |
| 4 | Import command | Environment files | environments converted from the source | scrive | internal/importing/write.go:94 | environmentFile(e.Name) |

### Remote control of a running instance

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Coding agent or script, Remote command, Instance sockets, Remote control server, Request editor, Request senders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Coding agent or script | posting remote send\|open\|save\|show\|response\|env\|requests |

**Effects**

| node | what |
| --- | --- |
| Request editor | request shown, sent or saved in the running TUI |
| Remote command | result printed for the agent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Coding agent or script | Remote command | remote subcommand and request reference | attiva | cmd/posting/main.go:61 | case "remote": |
| 2 | Instance sockets | Remote command | running instances and their collections | legge | cmd/posting/remote.go:215 | remote.Instances(ctx, paths.SocketDir()) |
| 3 | Remote command | Remote control server | JSON command on the Unix socket | chiama | cmd/posting/remote.go:259 | remote.Call(ctx, instance.Socket, req, result) |
| 4 | Remote control server | Request editor | request to open, send or save in a tab | chiama | internal/ui/remote.go:46 | a.sendRemote(ctx, req) |
| 5 | Request editor | Request senders | request snapshot with resolved variables | chiama | internal/ui/session.go:678 | sender.Send(ctx, call) |
| 6 | Remote control server | Remote command | JSON reply with the tab, environments or exchange | trasferisce | internal/remote/server.go:135 | json.NewEncoder(w).Encode(reply) |

### gRPC playground call

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API developer, gRPC demo server, Request editor, Request senders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API developer | go run ./examples/grpc, then a request of examples/grpc/collection |

**Effects**

| node | what |
| --- | --- |
| gRPC demo server | calls answered with replies and metadata |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | gRPC demo server | go run of the demo | attiva | examples/grpc/main.go:2 | go run ./examples/grpc |
| 2 | API developer | Request editor | send keystroke on the open request | attiva | internal/ui/actions.go:26 | id: "send-request" |
| 3 | Request editor | Request senders | request snapshot with resolved variables | chiama | internal/ui/session.go:678 | sender.Send(ctx, call) |
| 4 | Request senders | gRPC demo server | reflection query and unary or streaming calls | chiama | examples/grpc/collection/01-unary.posting.yaml:4 | grpc://127.0.0.1:50051 |

### Request sending in Posting 2

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API developer, Main screen, Environment files, Request scripts, Collection directory, Target APIs, Recorded response |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API developer | ctrl+j or alt+enter in Posting 2 |

**Effects**

| node | what |
| --- | --- |
| Main screen | response shown |
| Recorded response | row inserted in the history database |
| Target APIs | request received |
| Request scripts | user scripts run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Main screen | send keystroke | attiva | src/posting/app.py:128 | "send_request" |
| 2 | Environment files | Main screen | environment variables | legge | src/posting/app.py:1420 | load_variables( |
| 3 | Main screen | Request scripts | script paths of the request | chiama | src/posting/app.py:312 | execute_script( |
| 4 | Collection directory | Request scripts | Python script files of the collection | legge | src/posting/scripts.py:174 | spec_from_file_location |
| 5 | Main screen | Target APIs | HTTP request through httpx | chiama | src/posting/app.py:478 | client.send( |
| 6 | Main screen | Recorded response | request and response | scrive | src/posting/app.py:572 | self.history_store.record(event.response, event.request) |

### Collection import in Posting 2

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API developer, Posting 2 command line, Collection importers, Import sources, Collection directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API developer | posting import --type openapi\|postman SPEC (Posting 2) |

**Effects**

| node | what |
| --- | --- |
| Collection directory | new collection written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API developer | Posting 2 command line | spec path, type and output | attiva | src/posting/__main__.py:96 | @cli.command(name="import") |
| 2 | Posting 2 command line | Collection importers | OpenAPI or Postman spec path | chiama | src/posting/__main__.py:126 | import_openapi_spec(spec_path) |
| 3 | Import sources | Collection importers | OpenAPI document | legge | src/posting/importing/open_api.py:387 | open(spec_path, "r") |
| 4 | Posting 2 command line | Collection directory | converted request files | scrive | src/posting/__main__.py:134 | collection.save_to_disk(output_path) |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CI workflow, Posting 3, Posting 2 test suite, Posting 2, Coverage comment workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main or a pull request |

**Effects**

| node | what |
| --- | --- |
| Posting 3 | built and tested |
| Posting 2 | tested |
| GitHub | coverage comment on the pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CI workflow | push to main or pull request | attiva | .github/workflows/test.yml:5 | push: |
| 2 | CI workflow | Posting 3 | gofmt, build, vet and tests | chiama | .github/workflows/test.yml:30 | go test ./... |
| 3 | CI workflow | Posting 2 test suite | Python tests with coverage | chiama | .github/workflows/test.yml:67 | uv run make test-ci |
| 4 | Posting 2 test suite | Posting 2 | pytest run with coverage of the posting package | chiama | Makefile:15 | pytest --cov=posting tests/ |
| 5 | CI workflow | Coverage comment workflow | completed CI run | attiva | .github/workflows/coverage.yml:7 | workflows: ["Continuous Integration"] |
| 6 | Coverage comment workflow | GitHub | coverage comment | scrive | .github/workflows/coverage.yml:24 | python-coverage-comment-action@v3 |

### Posting 3 release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release workflow, Posting 3, GitHub, Homebrew |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | push of a v* tag |

**Effects**

| node | what |
| --- | --- |
| GitHub | release and posting@beta cask published |
| Homebrew | cask verified on macOS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release workflow | v* tag | attiva | .github/workflows/release.yml:6 | tags: ["v*"] |
| 2 | Release workflow | Posting 3 | cross-compiled binaries | chiama | .goreleaser.yaml:5 | main: ./cmd/posting |
| 3 | Release workflow | GitHub | release archives, checksums and the cask commit | scrive | .github/workflows/release.yml:28 | args: release --clean |
| 4 | Release workflow | Homebrew | install and version check of the published cask | chiama | .github/workflows/release.yml:49 | brew install darrenburns/homebrew/posting@beta |

### Documentation publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Docs deploy workflow, Documentation site, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main |

**Effects**

| node | what |
| --- | --- |
| Github Pages | posting.sh updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Docs deploy workflow | push to main | attiva | .github/workflows/docs.yml:3 | push: |
| 2 | Docs deploy workflow | Documentation site | MkDocs build | chiama | .github/workflows/docs.yml:28 | mkdocs gh-deploy --force |
| 3 | Docs deploy workflow | Github Pages | built site on the gh-pages branch | scrive | .github/workflows/docs.yml:28 | mkdocs gh-deploy --force |

### Homepage screen capture

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Make targets, Posting 3, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | make docs-screens |

**Effects**

| node | what |
| --- | --- |
| Documentation site | screen partials regenerated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Make targets | make docs-screens | attiva | Makefile:19 | docs-screens: |
| 2 | Make targets | Posting 3 | scene rendering test with HOMEPAGE_OUT | chiama | Makefile:20 | go test ./internal/ui -run TestGenerateHomepageScenes |
| 3 | Make targets | Documentation site | SVG captures turned into HTML partials | scrive | Makefile:20 | python3 docs/scripts/home_screens.py |

### README demo recording

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Make targets, README demo recording, Posting 3, Sample API demo, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | make readme-demo |

**Effects**

| node | what |
| --- | --- |
| Documentation site | docs/assets/readme.gif re-recorded |
| Sample API demo | demo requests answered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Make targets | make readme-demo | attiva | Makefile:24 | readme-demo: |
| 2 | Make targets | README demo recording | record script | chiama | Makefile:25 | demo/record.sh |
| 3 | README demo recording | Posting 3 | build of the demo binary | chiama | demo/record.sh:15 | go build -ldflags |
| 4 | README demo recording | Sample API demo | fake API started in the background | attiva | demo/readme.tape:17 | python3 demo/server.py & |
| 5 | Posting 3 | Sample API demo | demo requests of the sample-api collection | chiama | demo/readme.tape:19 | posting -c demo/sample-api -e local |
| 6 | README demo recording | Documentation site | recorded GIF | scrive | demo/readme.tape:6 | Output docs/assets/readme.gif |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| python-project | . | pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | note | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/darrenburns/posting/v3 | module | app | tui | yes | . | go | go.mod | go.sum | go, protobuf, yaml, markdown | `[{"tool": "go", "version": "1.25.5", "declared_in": "go.mod:3"}, {"tool": "go", "version": "1.25.5", "declared_in": "go.work:1"}, {"tool": "goreleaser", "version": "~> v2", "declared_in": ".github/workflows/test.yml:43"}]` | go, terma, ultraviolet, grpc, protobuf, protocompile, gorilla-websocket, golang-oauth2, go-keyring, chroma, yaml.v3, jsonpath, goreleaser, go-workspace, golang-x-image, uniseg, pkcs8, charmbracelet-x-ansi, golang-x-sys, genproto, github.actions, homebrew, make, vhs | Posting 3: one binary (cmd/posting) with the TUI and the run, import, remote, locate and version subcommands; examples/grpc is a second main package of the same module; skills embeds SKILL.md; go.work (use .) makes the root a one-member Go workspace. | Posting 3, the Go terminal API client: a TUI with headless run, import and remote control commands. |
| posting | module | app | tui | yes | . | uv | pyproject.toml | uv.lock | python, css, yaml, jinja | `[{"tool": "python", "version": ">= 3.11", "declared_in": "pyproject.toml:26"}, {"tool": "python", "version": "3.11.7", "declared_in": ".python-version:1"}, {"tool": "uv", "version": "0.6.3", "declared_in": ".github/workflows/test.yml:60"}]` | python, textual, textual-autocomplete, click, click-default-group, httpx, pydantic, pydantic-settings, python-dotenv, watchfiles, pyyaml, openapi-pydantic, xdg-base-dirs, hatchling, pytest, pytest-textual-snapshot, syrupy, pytest-xdist, pytest-cov, mkdocs-material, pyperclip, sqlite, textual-dev, pyinstrument, jinja, mkdocs, uv, make, github.actions, github-pages | Posting 2 (2.11.2), the Python Textual version, in the same folder as the Go module; its build is hatchling with packages = ["src/posting"]; the docs dependency group serves the MkDocs site. | Posting 2, the Python Textual terminal API client, with the MkDocs documentation site and the demo server. |

## 7. Edges between modules

| kind | from | to | declared_in | what | via |
| --- | --- | --- | --- | --- | --- |
| assets | posting | github.com/darrenburns/posting/v3 | internal/paths/paths.go:2 | Both versions read and write the same XDG config file, default collection, themes and history directory; no manifest declares it. | shared_files |

## 8. External services and projects

| name | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- |
| Target APIs | servizio o API | internal/client/http.go:216, src/posting/app.py:442 | internal/client/http.go::HTTP.Send, internal/client/grpc.go::GRPC.Send, internal/client/websocket.go::WebSocket.Send, src/posting/app.py::MainScreen.send_request |  |
| OAuth 2 authorization server | autenticazione | go.mod:14, internal/client/oauth.go:255 | internal/client/oauth.go::OAuth.authorize, internal/client/oauth.go::OAuth.browserToken |  |
| OS credential store | servizio o API | go.mod:12, internal/client/oauth.go:44 | internal/client/oauth.go::keyringTokens.Get, internal/client/oauth.go::keyringTokens.Set, internal/client/oauth.go::keyringTokens.Delete |  |
| External editor and pager | altro | internal/config/config.go:152, src/posting/config.py:190 | internal/ui/external.go::App.runOnText |  |
|  | database | src/posting/history.py:5 | src/posting/history.py::HistoryStore._connect | sqlite |
|  | servizio o API | .goreleaser.yaml:38, .github/workflows/coverage.yml:24 | .github/workflows/release.yml, .github/workflows/coverage.yml, .github/workflows/test.yml | github |
|  | servizio o API | .github/workflows/test.yml:1, .github/workflows/release.yml:1, .github/workflows/docs.yml:1, .github/workflows/coverage.yml:3 | .github/workflows/test.yml, .github/workflows/release.yml, .github/workflows/docs.yml, .github/workflows/coverage.yml | github.actions |
|  | servizio o API | .github/workflows/docs.yml:28, docs/CNAME:1 | .github/workflows/docs.yml | github.pages |
| Homebrew | servizio o API | .goreleaser.yaml:36, .github/workflows/release.yml:49 | .goreleaser.yaml, .github/workflows/release.yml |  |

## 9. Entry points

### main

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| posting | go_main | github.com/darrenburns/posting/v3 | cmd/posting/main.go:35 | cmd/posting/main.go::run |
| examples/grpc | go_main | github.com/darrenburns/posting/v3 | examples/grpc/main.go:33 | examples/grpc/main.go::newServer |
| posting | console_script | posting | pyproject.toml:50 | src/posting/__main__.py::cli |
| python -m posting | module_main | posting | src/posting/__main__.py:213 | src/posting/__main__.py::cli |
| demo/server.py | script |  | demo/server.py:92 | demo/server.py::Handler |
| docs/scripts/home_screens.py | script |  | docs/scripts/home_screens.py:7 | docs/scripts/home_screens.py |
| docs/scripts/dev_styles.py | mkdocs_hook |  | mkdocs.yml:63 | docs/scripts/dev_styles.py |
| demo/record.sh | script |  | Makefile:25 | demo/record.sh |
| .agents/setup | script |  | .agents/setup:1 | .agents/setup |

### command

| name | module | at | handler |
| --- | --- | --- | --- |
| posting import | github.com/darrenburns/posting/v3 | cmd/posting/main.go:57 | cmd/posting/import.go::importCommand |
| posting locate | github.com/darrenburns/posting/v3 | cmd/posting/main.go:59 | cmd/posting/main.go::locate |
| posting remote | github.com/darrenburns/posting/v3 | cmd/posting/main.go:61 | cmd/posting/remote.go::remoteCommand |
| posting run | github.com/darrenburns/posting/v3 | cmd/posting/main.go:63 | cmd/posting/run.go::runCommand |
| posting version | github.com/darrenburns/posting/v3 | cmd/posting/main.go:65 | cmd/posting/main.go::run |
| posting remote skill | github.com/darrenburns/posting/v3 | cmd/posting/remote.go:210 | skills/skills.go::UsingPosting |
| posting (default) | posting | src/posting/__main__.py:64 | src/posting/__main__.py::default |
| posting locate | posting | src/posting/__main__.py:80 | src/posting/__main__.py::locate |
| posting import | posting | src/posting/__main__.py:96 | src/posting/__main__.py::import_spec |
| posting sponsors | posting | src/posting/__main__.py:177 | src/posting/__main__.py::sponsors |

### screen

| name | module | at | symbol |
| --- | --- | --- | --- |
| Workspace (request editor, response viewer, sidebar) | github.com/darrenburns/posting/v3 | internal/ui/app.go:921 | internal/ui/app.go::App.Build |
| Command palette | github.com/darrenburns/posting/v3 | internal/ui/overlays.go:58 | internal/ui/overlays.go::App.openPalette |
| Help overlay | github.com/darrenburns/posting/v3 | internal/ui/overlays.go:466 | internal/ui/overlays.go::helpOverlay |
| Save request dialog | github.com/darrenburns/posting/v3 | internal/ui/overlays.go:585 | internal/ui/overlays.go::saveOverlay |
| Variables overlay | github.com/darrenburns/posting/v3 | internal/ui/overlays.go:813 | internal/ui/overlays.go::variablesOverlay |
| Confirmation overlay | github.com/darrenburns/posting/v3 | internal/ui/overlays.go:978 | internal/ui/overlays.go::confirmOverlay |
| MainScreen | posting | src/posting/app.py:122 | src/posting/app.py::MainScreen |
| HelpScreen | posting | src/posting/help_screen.py:48 | src/posting/help_screen.py::HelpScreen |
| JumpOverlay | posting | src/posting/jump_overlay.py:16 | src/posting/jump_overlay.py::JumpOverlay |
| VariablesModal | posting | src/posting/widgets/variables_modal.py:12 | src/posting/widgets/variables_modal.py::VariablesModal |
| NewRequestModal | posting | src/posting/widgets/collection/new_request_modal.py:58 | src/posting/widgets/collection/new_request_modal.py::NewRequestModal |
| LoadEnvFileDialog | posting | src/posting/widgets/load_env_file_dialog.py:214 | src/posting/widgets/load_env_file_dialog.py::LoadEnvFileDialog |
| ConfirmationModal | posting | src/posting/widgets/confirmation.py:12 | src/posting/widgets/confirmation.py::ConfirmationModal |
| KeyValueCopyModal | posting | src/posting/widgets/key_value_copy_modal.py:15 | src/posting/widgets/key_value_copy_modal.py::KeyValueCopyModal |

### action

| module | label | in | at | handler |
| --- | --- | --- | --- | --- |
| github.com/darrenburns/posting/v3 | Send (ctrl+j, alt+enter) | internal/ui/actions.go | internal/ui/actions.go:26 | internal/ui/app.go::App.send |
| github.com/darrenburns/posting/v3 | Search requests (ctrl+g) | internal/ui/actions.go | internal/ui/actions.go:28 | internal/ui/actions.go::App.actions |
| github.com/darrenburns/posting/v3 | Toggle gRPC stream or WebSocket (alt+j) | internal/ui/actions.go | internal/ui/actions.go:29 | internal/ui/app.go::App.toggleStream |
| github.com/darrenburns/posting/v3 | Save (ctrl+s) | internal/ui/actions.go | internal/ui/actions.go:30 | internal/ui/app.go::App.saveRequest |
| github.com/darrenburns/posting/v3 | New tab (ctrl+n) | internal/ui/actions.go | internal/ui/actions.go:31 | internal/ui/app.go::App.newTab |
| github.com/darrenburns/posting/v3 | Commands (ctrl+p) | internal/ui/actions.go | internal/ui/actions.go:32 | internal/ui/overlays.go::App.openPalette |
| github.com/darrenburns/posting/v3 | Editor (f4) | internal/ui/external.go | internal/ui/external.go:86 | internal/ui/external.go::App.openInEditor |
| github.com/darrenburns/posting/v3 | Pager (f3) | internal/ui/external.go | internal/ui/external.go:85 | internal/ui/external.go::App.openInPager |
| github.com/darrenburns/posting/v3 | Switch environment (palette item) | internal/ui/environments.go | internal/ui/environments.go:236 | internal/ui/environments.go::App.switchEnvironment |
| posting | Send request (ctrl+j, alt+enter) | src/posting/app.py | src/posting/app.py:127 | src/posting/app.py::MainScreen.send_request |
| posting | Save request | src/posting/app.py | src/posting/app.py:779 | src/posting/app.py::MainScreen.action_save_request |

### event

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| collection file polling | interval | github.com/darrenburns/posting/v3 | internal/ui/watch.go:25 | internal/ui/watch.go::App.watchCollection |
| SIGINT/SIGTERM during posting run | os_signal | github.com/darrenburns/posting/v3 | cmd/posting/run.go:201 | cmd/posting/run.go::runCommand |
| OAuth loopback redirect | local_http_listener | github.com/darrenburns/posting/v3 | internal/client/oauth.go:289 | internal/client/oauth.go::OAuth.browserToken |
| environment files change | file_watch | posting | src/posting/app.py:1434 | src/posting/app.py::Posting.reload_variables |
| collection folder change | file_watch | posting | src/posting/app.py:1448 | src/posting/app.py::Posting |

### ipc

| kind | module | protocol | at | handler | caller |
| --- | --- | --- | --- | --- | --- |
| unix_domain_socket | github.com/darrenburns/posting/v3 | one JSON Request and one JSON Reply per connection on <socket dir>/<pid>.sock | internal/remote/server.go:48 | internal/remote/server.go::Server.serveConn | internal/remote/client.go::Call |

### route

| module | method | path | at | handler | literal |
| --- | --- | --- | --- | --- | --- |
| github.com/darrenburns/posting/v3 | RPC | info | internal/remote/protocol.go:24 | internal/remote/server.go::Server.serveConn | "info" |
| github.com/darrenburns/posting/v3 | RPC | requests | internal/remote/protocol.go:26 | internal/ui/remote.go::App.handleRemote | "requests" |
| github.com/darrenburns/posting/v3 | RPC | show | internal/remote/protocol.go:28 | internal/ui/remote.go::App.handleRemote | "show" |
| github.com/darrenburns/posting/v3 | RPC | open | internal/remote/protocol.go:30 | internal/ui/remote.go::App.handleRemote | "open" |
| github.com/darrenburns/posting/v3 | RPC | send | internal/remote/protocol.go:33 | internal/ui/remote.go::App.handleRemote | "send" |
| github.com/darrenburns/posting/v3 | RPC | response | internal/remote/protocol.go:35 | internal/ui/remote.go::App.handleRemote | "response" |
| github.com/darrenburns/posting/v3 | RPC | env | internal/remote/protocol.go:38 | internal/ui/remote.go::App.handleRemote | "env" |
| github.com/darrenburns/posting/v3 | RPC | save | internal/remote/protocol.go:41 | internal/ui/remote.go::App.handleRemote | "save" |
| github.com/darrenburns/posting/v3 | RPC | /demo.v1.Greeter/SayHello | examples/grpc/main.go:72 | examples/grpc/main.go::newServer | SayHello |
| github.com/darrenburns/posting/v3 | RPC | /demo.v1.Greeter/StreamGreetings | examples/grpc/main.go:88 | examples/grpc/main.go::newServer | StreamGreetings |
| github.com/darrenburns/posting/v3 | RPC | /demo.v1.Greeter/CollectNames | examples/grpc/main.go:114 | examples/grpc/main.go::newServer | CollectNames |
| github.com/darrenburns/posting/v3 | RPC | /demo.v1.Greeter/Chat | examples/grpc/main.go:137 | examples/grpc/main.go::newServer | Chat |
|  | GET | /health | demo/server.py:53 | demo/server.py::Handler.do_GET |  |
|  | GET | /users | demo/server.py:55 | demo/server.py::Handler.do_GET |  |
|  | GET | /users/{id} | demo/server.py:57 | demo/server.py::Handler.do_GET | /users/ |
|  | GET | /auth/me | demo/server.py:59 | demo/server.py::Handler.do_GET |  |
|  | GET | /orders* | demo/server.py:61 | demo/server.py::Handler.do_GET | /orders |
|  | POST | /users | demo/server.py:68 | demo/server.py::Handler.do_POST |  |
|  | POST | /graphql | demo/server.py:71 | demo/server.py::Handler.do_POST |  |
|  | POST | /auth/login | demo/server.py:78 | demo/server.py::Handler.do_POST |  |
|  | POST | /orders | demo/server.py:80 | demo/server.py::Handler.do_POST |  |
|  | POST | /* | demo/server.py:83 | demo/server.py::Handler.do_POST | self.respond(204) |
|  | PATCH | /* | demo/server.py:85 | demo/server.py::Handler.do_PATCH | def do_PATCH |
|  | DELETE | /* | demo/server.py:88 | demo/server.py::Handler.do_DELETE | def do_DELETE |

### test

| name | module | runner | at |
| --- | --- | --- | --- |
| go test ./... (unit tests beside every package) | github.com/darrenburns/posting/v3 | go test | internal/client/http_test.go:1 |
| internal/ui (Terma SVG snapshot tests in internal/ui/testdata) | github.com/darrenburns/posting/v3 | go test | internal/ui/commands_test.go:182 |
| TestGenerateHomepageScenes (docs screens, only with HOMEPAGE_OUT) | github.com/darrenburns/posting/v3 | go test | internal/ui/homepage_scenes_test.go:119 |
| examples/grpc server test | github.com/darrenburns/posting/v3 | go test | examples/grpc/main_test.go:1 |
| importer fuzz seeds | github.com/darrenburns/posting/v3 | go test | internal/importing/openapi/testdata/fuzz/FuzzParameterRoundtrip/295b3d32146579ad |
| Textual snapshot tests | posting | pytest | tests/test_snapshots.py:43 |
| unit and pilot tests | posting | pytest | tests/test_curl_import.py:1 |

### ci

| name | module | at |
| --- | --- | --- |
| Continuous Integration / go (ubuntu, macos) | github.com/darrenburns/posting/v3 | .github/workflows/test.yml:13 |
| Continuous Integration / goreleaser | github.com/darrenburns/posting/v3 | .github/workflows/test.yml:32 |
| Continuous Integration / python | posting | .github/workflows/test.yml:50 |
| Post Coverage Comment | posting | .github/workflows/coverage.yml:12 |
| Release / release | github.com/darrenburns/posting/v3 | .github/workflows/release.yml:14 |
| Release / homebrew | github.com/darrenburns/posting/v3 | .github/workflows/release.yml:33 |
| docs / deploy | posting | .github/workflows/docs.yml:9 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| github.com/darrenburns/posting/v3 | RPC | info | internal/remote/client.go:60 | internal/remote/server.go::Server.serveConn |
| github.com/darrenburns/posting/v3 | RPC | info | cmd/posting/remote.go:231 | internal/remote/server.go::Server.serveConn |
| github.com/darrenburns/posting/v3 | RPC | requests | cmd/posting/remote.go:259 | internal/ui/remote.go::App.handleRemote |
| github.com/darrenburns/posting/v3 | RPC | show | cmd/posting/remote.go:259 | internal/ui/remote.go::App.handleRemote |
| github.com/darrenburns/posting/v3 | RPC | open | cmd/posting/remote.go:259 | internal/ui/remote.go::App.handleRemote |
| github.com/darrenburns/posting/v3 | RPC | send | cmd/posting/remote.go:259 | internal/ui/remote.go::App.handleRemote |
| github.com/darrenburns/posting/v3 | RPC | response | cmd/posting/remote.go:259 | internal/ui/remote.go::App.handleRemote |
| github.com/darrenburns/posting/v3 | RPC | env | cmd/posting/remote.go:259 | internal/ui/remote.go::App.handleRemote |
| github.com/darrenburns/posting/v3 | RPC | save | cmd/posting/remote.go:259 | internal/ui/remote.go::App.handleRemote |
| github.com/darrenburns/posting/v3 | RPC | /demo.v1.Greeter/SayHello | examples/grpc/collection/01-unary.posting.yaml:6 | examples/grpc/main.go::newServer |
| github.com/darrenburns/posting/v3 | RPC | /demo.v1.Greeter/StreamGreetings | examples/grpc/collection/02-server-stream.posting.yaml:6 | examples/grpc/main.go::newServer |
| github.com/darrenburns/posting/v3 | RPC | /demo.v1.Greeter/CollectNames | examples/grpc/collection/03-client-stream.posting.yaml:6 | examples/grpc/main.go::newServer |
| github.com/darrenburns/posting/v3 | RPC | /demo.v1.Greeter/Chat | examples/grpc/collection/04-bidi-stream.posting.yaml:6 | examples/grpc/main.go::newServer |
|  | GET | /health | demo/sample-api/health.posting.yaml:3 | demo/server.py::Handler.do_GET |
|  | GET | /users | demo/sample-api/users/list-users.posting.yaml:6 | demo/server.py::Handler.do_GET |
|  | GET | /users/{id} | demo/sample-api/users/get-user.posting.yaml:3 | demo/server.py::Handler.do_GET |
|  | GET | /auth/me | demo/sample-api/auth/me.posting.yaml:2 | demo/server.py::Handler.do_GET |
|  | GET | /orders* | demo/sample-api/orders/list-orders.posting.yaml:2 | demo/server.py::Handler.do_GET |
|  | GET | /orders* | demo/sample-api/orders/get-order.posting.yaml:2 | demo/server.py::Handler.do_GET |
|  | POST | /users | demo/sample-api/users/create-user.posting.yaml:4 | demo/server.py::Handler.do_POST |
|  | POST | /graphql | demo/sample-api/graphql/get-user.posting.yaml:4 | demo/server.py::Handler.do_POST |
|  | POST | /auth/login | demo/sample-api/auth/login.posting.yaml:4 | demo/server.py::Handler.do_POST |
|  | POST | /orders | demo/sample-api/orders/create-order.posting.yaml:3 | demo/server.py::Handler.do_POST |
|  | POST | /* | demo/sample-api/auth/logout.posting.yaml:3 | demo/server.py::Handler.do_POST |
|  | PATCH | /* | demo/sample-api/users/update-user.posting.yaml:3 | demo/server.py::Handler.do_PATCH |
|  | DELETE | /* | demo/sample-api/users/delete-user.posting.yaml:4 | demo/server.py::Handler.do_DELETE |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Target APIs | sends HTTP and GraphQL requests (and SSE) with net/http | internal/client/http.go:216 |
| Target APIs | opens a gRPC connection for reflection, unary and streaming calls | internal/client/grpc.go:519 |
| Target APIs | dials a WebSocket with gorilla/websocket | internal/client/websocket.go:180 |
| Target APIs | Posting 2 sends the request with httpx.AsyncClient | src/posting/app.py:478 |
| OAuth 2 authorization server | client credentials token request | internal/client/oauth.go:170 |
| OAuth 2 authorization server | refresh token request | internal/client/oauth.go:174 |
| OAuth 2 authorization server | authorization code exchange with the PKCE verifier | internal/client/oauth.go:356 |
| Browser | opens the authorization URL in the user's browser | internal/client/oauth.go:344 |
| OS credential store | reads a stored token (service posting.oauth2) | internal/client/oauth.go:44 |
| OS credential store | stores a token | internal/client/oauth.go:45 |
| OS credential store | forgets a token | internal/client/oauth.go:46 |
| External editor and pager | runs $EDITOR or $PAGER on a temporary file | internal/ui/external.go:40 |
| sqlite | opens the per-collection history database | src/posting/history.py:58 |
| github | GoReleaser publishes the release and commits the cask to darrenburns/homebrew-homebrew | .github/workflows/release.yml:28 |
| Homebrew | installs the published posting@beta cask and checks its version | .github/workflows/release.yml:49 |
| github | posts the coverage comment on the pull request | .github/workflows/coverage.yml:24 |
| github.pages | pushes the built MkDocs site to gh-pages | .github/workflows/docs.yml:28 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| collection/request_files | *.posting.yaml files under the collection directory (default $XDG_DATA_HOME/posting/default) | internal/collection/dir.go:44, internal/paths/paths.go:37, src/posting/collection.py:500 | entità | internal/collection/dir.go::Dir.write, internal/collection/dir.go::Dir.Delete, internal/importing/write.go::Write, src/posting/collection.py::RequestModel.save_to_disk, src/posting/collection.py::Collection.save_to_disk | internal/collection/dir.go::Dir.Load, internal/collection/dir.go::Dir.Signature, src/posting/collection.py::Collection.from_directory | `{"writes": ["internal/ui/app.go::App.writeRequest", "internal/ui/app.go::App.createRequest", "internal/ui/app.go::App.deleteRequests", "cmd/posting/import.go::importCommand", "src/posting/app.py::MainScreen.action_save_request", "src/posting/__main__.py::import_spec"], "reads": ["cmd/posting/main.go::appConfig", "cmd/posting/run.go::loadRunRequests", "internal/ui/watch.go::App.watchCollection", "src/posting/__main__.py::make_posting"]}` |
| collection/env_files | dotenv files (posting.env, NAME.env, NAME.local.env) in the working, collection and config directories | internal/env/dotenv.go:253, src/posting/variables.py:36 | filesystem | internal/importing/write.go::Write, src/posting/importing/postman.py::create_env_file | internal/env/dotenv.go::Load, internal/env/dotenv.go::Discover, src/posting/variables.py::load_variables | `{"writes": ["cmd/posting/import.go::importCommand", "src/posting/__main__.py::import_spec"], "reads": ["cmd/posting/main.go::appConfig", "cmd/posting/run.go::runCommand", "internal/ui/environments.go::App.environmentItems", "src/posting/app.py::Posting.reload_variables"]}` |
| collection/scripts | Python setup, on_request and on_response scripts a Posting 2 request names, relative to the collection | src/posting/scripts.py:174 | filesystem |  | src/posting/scripts.py::_import_script_as_module | `{"reads": ["src/posting/app.py::MainScreen.send_request"]}` |
| config/config.yaml | YAML settings at $XDG_CONFIG_HOME/posting/config.yaml or $POSTING_CONFIG_FILE | internal/paths/paths.go:33, src/posting/config.py:235 | filesystem | src/posting/__main__.py::create_config_file | internal/config/config.go::load, src/posting/config.py::Settings | `{"reads": ["cmd/posting/main.go::appConfig", "cmd/posting/run.go::runCommand", "src/posting/__main__.py::make_posting"]}` |
| data/themes | user theme YAML files in $XDG_DATA_HOME/posting/themes | internal/paths/paths.go:40 | filesystem |  | internal/themes/themes.go::LoadDir, src/posting/themes.py::load_user_themes |  |
| data/history/<sha256>.json | Posting 3 response history, one JSON file per collection, guarded by a .lock file | internal/history/history.go:35, internal/paths/paths.go:43 | filesystem | internal/history/history.go::Store.write | internal/history/history.go::Store.read | `{"writes": ["internal/ui/history.go::App.appendHistory", "internal/ui/history.go::App.queueHistory"], "reads": ["internal/ui/app.go::New"]}` |
| data/history/<sha256>.sqlite3/responses | Posting 2 response history, SQLite table responses in one file per collection | src/posting/history.py:51, src/posting/history.py:65 | entità | src/posting/history.py::HistoryStore.record, src/posting/history.py::HistoryStore.delete, src/posting/history.py::HistoryStore.clear | src/posting/history.py::HistoryStore.entries, src/posting/history.py::HistoryStore.load |  |
| data/environments.json | environment last chosen per collection | internal/paths/paths.go:46 | filesystem | internal/env/memory.go::Memory.Remember | internal/env/memory.go::Memory.Recall | `{"writes": ["internal/ui/environments.go::App.switchEnvironment"], "reads": ["cmd/posting/main.go::appConfig"]}` |
| runtime/posting/<pid>.sock | Unix sockets of running instances in $XDG_RUNTIME_DIR/posting or $TMPDIR/posting-<uid> | internal/paths/paths.go:51, internal/remote/server.go:45 | filesystem | internal/remote/server.go::Listen, internal/remote/server.go::Server.Close | internal/remote/client.go::Instances | `{"writes": ["cmd/posting/main.go::listenForRemote"], "reads": ["cmd/posting/remote.go::remoteCommand"]}` |
| keyring/posting.oauth2 | OAuth tokens in the OS credential store, keyed per OAuth configuration | internal/client/oauth.go:44 | external | internal/client/oauth.go::keyringTokens.Set, internal/client/oauth.go::keyringTokens.Delete | internal/client/oauth.go::keyringTokens.Get | `{"writes": ["internal/client/oauth.go::OAuth.authorize", "internal/client/oauth.go::OAuth.Forget"], "reads": ["internal/client/oauth.go::OAuth.authorize"]}` |
| files/saved_responses | response bodies saved by the user to a file of their choice | internal/ui/response_save.go:64 | filesystem | internal/ui/response_save.go |  |  |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| internal/paths/paths.go:27, src/posting/config.py:235 | POSTING_CONFIG_FILE | internal/paths/paths.go:27, src/posting/config.py:235 | Path of the config file instead of $XDG_CONFIG_HOME/posting/config.yaml; both versions read it. |
| internal/config/config.go:199, src/posting/config.py:125 | POSTING_* | internal/config/config.go:199, src/posting/config.py:125 | Any setting of config.yaml as a variable (POSTING_ prefix, nested keys); Go parses them as YAML, Posting 2 through pydantic-settings env_prefix. |
| internal/paths/paths.go:13 | XDG_CONFIG_HOME | internal/paths/paths.go:63 | Root of the config directory; Posting 2 reads it through xdg-base-dirs. |
| internal/paths/paths.go:16 | XDG_DATA_HOME | internal/paths/paths.go:63 | Root of the default collection, themes, history and environment memory. |
| internal/paths/paths.go:52 | XDG_RUNTIME_DIR | internal/paths/paths.go:52 | Directory of the instance sockets; a per-user temporary directory otherwise. |
| cmd/posting/remote.go:225 | POSTING_INSTANCE | cmd/posting/remote.go:225 | Instance (pid or socket path) posting remote talks to when --instance is absent. |
| internal/config/config.go:153, src/posting/config.py:205 | EDITOR | internal/config/config.go:153, src/posting/config.py:205 | Default external editor. |
| internal/config/config.go:152, src/posting/config.py:190 | PAGER | internal/config/config.go:152, src/posting/config.py:190 | Default external pager. |
| internal/config/config.go:305 | TERM_PROGRAM, TERM, GHOSTTY_RESOURCES_DIR | internal/config/config.go:305, internal/config/config.go:310, src/posting/app.py:1624 | Terminal detection: Nerd Font glyphs on Ghostty, Apple Terminal workarounds in Posting 2. |
| internal/env/dotenv.go:450, src/posting/variables.py:66 | host environment | internal/env/dotenv.go:450, src/posting/variables.py:66 | With use_host_environment every process variable is available to requests as ${NAME}. |
| internal/ui/homepage_scenes_test.go:120 | HOMEPAGE_OUT | internal/ui/homepage_scenes_test.go:120 | Output folder of the docs screen captures; set by make docs-screens. |
| internal/ui/send_focus_test.go:82 | POSTING_UI_FOCUS_SVG | internal/ui/send_focus_test.go:82 | Optional path where a UI test writes an SVG for inspection. |
| demo/record.sh:10 | DEMO_HOME | demo/readme.tape:17 | Temporary home of the README recording, holding the built binary, config and data. |
| .agents/setup:47 | GOTOOLCHAIN | .agents/setup:47 | Set to local by the agent setup so Go does not download another toolchain. |
| .github/workflows/test.yml:10 | PYTEST_ADDOPTS | .github/workflows/test.yml:10 | Colour output of pytest in CI. |
| .github/workflows/release.yml:31, .goreleaser.yaml:41 | HOMEBREW_TAP_GITHUB_TOKEN | .goreleaser.yaml:41 | Secret token GoReleaser uses to push the cask to the tap repository. |
| .github/workflows/release.yml:30, .github/workflows/test.yml:71, .github/workflows/coverage.yml:26 | GITHUB_TOKEN | .github/workflows/release.yml:30 | Actions token for the release and the coverage comment. |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | note | shell | configured_in | from_docs | also_in | runner | scope | before | surface | evidence | interactive | port | port_in | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/darrenburns/posting/v3 |  |  | . | .agents/setup | project | dichiarato | .agents/setup:2 | Prepares an Amp orb for Posting 3 | Prepares an agent sandbox: installs the Go version of go.mod, downloads modules, builds and warms the test build cache. | `{"tools": [{"name": "curl", "at": ".agents/setup:33"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/darrenburns/posting/v3 |  | .agents/setup | . | go, mod, download | project | dichiarato | .agents/setup:50 | step "Download Go modules" go mod download | Downloads the Go modules of go.mod. | `{"tools": [{"name": "go", "at": ".agents/setup:49"}]}` | not measured | Run through the script's step function, after the script exports GOTOOLCHAIN=local at line 47. |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/darrenburns/posting/v3 |  | .agents/setup | . | go, test, -count=1, -run, '^$', ./... | project | dichiarato | .agents/setup:53 | go test -count=1 -run '^$' ./... | Compiles every test binary without running a test, so the first go test is fast. | `{"tools": [{"name": "go", "at": ".agents/setup:49"}]}` | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/darrenburns/posting/v3 |  |  | . | go, build, ./... | ci | dichiarato | .github/workflows/test.yml:28 | go build ./... | Builds every package of the Go module on Ubuntu and macOS. | `{"tools": [{"name": "go", "at": ".github/workflows/test.yml:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/darrenburns/posting/v3 |  | .agents/setup | . | go, build, ./... | project | dichiarato | .agents/setup:51 | step "Build" go build ./... | Builds every package in the agent setup. | `{"tools": [{"name": "go", "at": ".agents/setup:49"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/darrenburns/posting/v3 |  |  | . | goreleaser, build, --snapshot, --clean | ci | dichiarato | .github/workflows/test.yml:48 | args: build --snapshot --clean | Cross-compiles the posting binary for Linux, macOS and Windows on amd64 and arm64 without publishing. | `{"tools": [{"name": "go", "at": ".github/workflows/test.yml:21"}, {"name": "goreleaser", "at": ".github/workflows/test.yml:45"}]}` | not measured | Run by goreleaser/goreleaser-action@v6 with version ~> v2; the builds section of .goreleaser.yaml sets CGO_ENABLED=0 and -X main.version. |  | .goreleaser.yaml:5 |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/darrenburns/posting/v3 |  |  | . | go, build, -o, posting, ./cmd/posting | project | dichiarato | CONTRIBUTING.md:39 | go build -o posting ./cmd/posting | Builds the posting binary at the repository root. |  | not measured |  |  |  | yes | docs/guide/index.md:46 |  |  |  |  |  |  |  |  |  |
| builds | github.com/darrenburns/posting/v3 |  | demo/record.sh | . | go, build, -ldflags, "-X main.version=${version:-3.0.0-beta.0}", -o, "$DEMO_HOME/bin/posting", ./cmd/posting | project | dichiarato | demo/record.sh:15 | go build -ldflags | Builds the binary used for the README recording, stamped with the latest v3 tag. | `{"env": [{"name": "DEMO_HOME", "at": "demo/record.sh:10"}], "tools": [{"name": "git", "at": "demo/record.sh:14"}]}` | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/darrenburns/posting/v3 |  |  | . | go, test, ./... | ci | dichiarato | .github/workflows/test.yml:30 | go test ./... | Runs the Go tests of every package, including the Terma SVG snapshot tests of internal/ui and the gRPC demo test. | `{"tools": [{"name": "go", "at": ".github/workflows/test.yml:21"}]}` | not measured | CONTRIBUTING.md:58 documents the same command; the matrix runs it on ubuntu-latest and macos-latest. |  |  |  |  | go test | unit | `[{"root": ".", "argv": ["gofmt", "-l", "cmd", "internal"], "declared_in": ".github/workflows/test.yml:26"}, {"root": ".", "argv": ["go", "build", "./..."], "declared_in": ".github/workflows/test.yml:28"}, {"root": ".", "argv": ["go", "vet", "./..."], "declared_in": ".github/workflows/test.yml:29"}]` |  |  |  |  |  |  |
| tests | github.com/darrenburns/posting/v3 | Request editor |  | . | go, test, ./internal/ui | convention | dichiarato | go.mod:1 | module github.com/darrenburns/posting/v3 | Runs the UI tests of Posting 3, which drive the app headlessly through Terma and compare SVG snapshots in internal/ui/testdata. |  | not measured |  |  |  |  |  | go test | ui |  | tui | internal/ui/commands_test.go:182 |  |  |  |  |
| tests | github.com/darrenburns/posting/v3 |  |  | . | go, test, ./examples/grpc, -v | project | dichiarato | examples/grpc/README.md:92 | go test ./examples/grpc -v | Starts the gRPC playground on a free local port and runs the example collection against it. |  | not measured |  |  |  | yes |  | go test | integration |  |  | examples/grpc/main_test.go:23 |  |  |  |  |
| starts | github.com/darrenburns/posting/v3 | Posting 3 |  | . | go, run, ./cmd/posting | project | dichiarato | CONTRIBUTING.md:33 | go run ./cmd/posting | Starts the Posting 3 TUI with the default collection; it also opens its remote control socket. |  | not measured | A TUI that listens on no TCP port; the remote control socket is <socket dir>/<pid>.sock. |  |  | yes |  |  |  |  | tui |  | yes |  |  |  |
| starts | github.com/darrenburns/posting/v3 | Posting 3 |  | . | go, run, ./cmd/posting, --collection, tests/sample-collections/, --env, tests/sample-envs/sample_base.env, --env, tests/sample-envs/sample_extra.env | project | dichiarato | CONTRIBUTING.md:46 | go run ./cmd/posting --collection tests/sample-collections/ | Starts the Posting 3 TUI on the repository's sample collection with two layered environment files. |  | not measured | The sample requests target jsonplaceholder.typicode.com and other public hosts. |  | tests/sample-envs/sample_base.env | yes |  |  |  |  | tui |  | yes |  |  |  |
| starts | github.com/darrenburns/posting/v3 | Remote control server |  | . | go, run, ./cmd/posting | project | dichiarato | CONTRIBUTING.md:33 | go run ./cmd/posting | Starts the remote control server, which is part of every Posting 3 TUI started with remote_control enabled (the default). |  | not measured | The server is not a separate process: run() listens on the Unix socket when remote_control.enabled, true by default (cmd/posting/main.go:113, internal/config/config.go:156, docs/guide/remote_control.md:129); socket in $XDG_RUNTIME_DIR/posting or $TMPDIR/posting-<uid>, no TCP port. |  |  | yes |  |  |  |  | tui |  | yes |  |  |  |
| starts | github.com/darrenburns/posting/v3 | Run command |  | . | posting, run, api/health.posting.yaml, --json | project | dichiarato | docs/guide/running.md:8 | posting run api/health.posting.yaml --json | Sends one saved request without the UI and prints the JSON report. |  | not measured | api/health.posting.yaml is an example path of the guide, not a file of the repository; posting is the installed or built binary. |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/darrenburns/posting/v3 | Import command |  | . | posting, import, api.yaml, -o, ./my-api | project | dichiarato | docs/guide/importing.md:8 | posting import api.yaml -o ./my-api | Imports an OpenAPI document into a new collection folder. |  | not measured | api.yaml is an example path; internal/importing/openapi/testdata/petstore.yaml is a document of the repository that fits. |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/darrenburns/posting/v3 | Remote command |  | . | posting, remote, requests | project | dichiarato | docs/guide/remote_control.md:14 | posting remote requests | Lists the saved requests of the running instance's collection through its socket. | `{"services": [{"name": "a running Posting 3 TUI (go run ./cmd/posting)", "at": "cmd/posting/main.go:113"}], "env": [{"name": "POSTING_INSTANCE", "at": "cmd/posting/remote.go:225"}]}` | not measured | POSTING_INSTANCE is optional and only picks one of several running instances. |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/darrenburns/posting/v3 | gRPC demo server |  | . | go, run, ./examples/grpc | project | dichiarato | examples/grpc/README.md:16 | go run ./examples/grpc | Starts the local gRPC playground with reflection on 127.0.0.1:50051. |  | not measured | -addr changes the address (examples/grpc/README.md:30). |  |  | yes | examples/grpc/main.go:2 |  |  |  |  |  |  | 50051 | examples/grpc/main.go:34 |  |
| starts | github.com/darrenburns/posting/v3 | Posting 3 |  | . | go, run, ./cmd/posting, --collection, examples/grpc/collection | project | dichiarato | examples/grpc/README.md:22 | go run ./cmd/posting --collection examples/grpc/collection | Starts Posting 3 on the collection that calls the gRPC playground. | `{"services": [{"name": "gRPC demo server (go run ./examples/grpc)", "at": "examples/grpc/README.md:16"}]}` | not measured |  |  | examples/grpc/collection/01-unary.posting.yaml | yes |  |  |  |  | tui |  | yes |  |  |  |
| prepares | posting |  |  | . | uv, python, install | ci | dichiarato | .github/workflows/test.yml:62 | uv python install | Installs the Python version of .python-version. | `{"files": [{"name": ".python-version", "at": ".github/workflows/test.yml:62"}], "tools": [{"name": "uv", "at": ".github/workflows/test.yml:58"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | posting |  |  | . | uv, sync, --all-extras, --dev | ci | dichiarato | .github/workflows/test.yml:64 | uv sync --all-extras --dev | Installs the locked dependencies with every extra and the dev group (which includes test and docs). | `{"files": [{"name": "uv.lock", "at": ".github/workflows/test.yml:64"}], "tools": [{"name": "uv", "at": ".github/workflows/test.yml:58"}]}` | not measured |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["uv", "python", "install"], "declared_in": ".github/workflows/test.yml:62"}]` |  |  |  |  |  |  |
| prepares | posting |  |  | . | uv, sync | project | dichiarato | CONTRIBUTING.md:83 | uv sync | Installs Posting 2 and its default dependency groups. |  | not measured |  |  | uv.lock | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | posting |  |  | . | uv, sync, --group, docs | project | dichiarato | CONTRIBUTING.md:65 | uv sync --group docs | Installs the MkDocs Material dependencies of the website. |  | not measured |  |  | pyproject.toml:67 | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | posting |  |  | . | pip, install, mkdocs-material | ci | dichiarato | .github/workflows/docs.yml:27 | pip install mkdocs-material | Installs MkDocs Material for the docs deployment. | `{"tools": [{"name": "python", "at": ".github/workflows/docs.yml:19"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | posting |  |  | . | source, .venv/bin/activate.fish | project | dichiarato | .codex/environments/environment.toml:6 | source .venv/bin/activate.fish | Activates the uv virtual environment in the Codex environment's fish shell. |  | not measured | .venv is created by uv sync and is not in the repository (.gitignore). | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | posting | Posting 2 |  | . | uv, run, make, test-ci | ci | dichiarato | .github/workflows/test.yml:67 | uv run make test-ci | Runs the Posting 2 pytest suite, Textual snapshot tests included, with coverage. | `{"tools": [{"name": "uv", "at": ".github/workflows/test.yml:58"}, {"name": "make", "at": "Makefile:14"}], "env": [{"name": "PYTEST_ADDOPTS", "at": ".github/workflows/test.yml:10"}]}` | not measured |  |  |  |  |  | pytest | ui | `[{"root": ".", "argv": ["uv", "python", "install"], "declared_in": ".github/workflows/test.yml:62"}, {"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/test.yml:64"}]` | tui |  |  |  |  |  |
| tests | posting | Posting 2 | Makefile | . | pytest, --cov=posting, tests/, --cov-report, term-missing | project | dichiarato | Makefile:15 | pytest --cov=posting tests/ --cov-report term-missing | The pytest line of make test-ci. |  | not measured | $(run) and $(ARGS) are defined by no file; under uv run make they expand to nothing. |  |  |  |  | pytest | ui |  | tui |  |  |  |  |  |
| tests | posting | Posting 2 |  | . | make, test | project | dichiarato | Makefile:3 | test: | Runs the parallel tests with 24 xdist workers, then the tests marked serial, with combined coverage. | `{"tools": [{"name": "make", "at": "Makefile:3"}]}` | not measured | CONTRIBUTING.md:97 runs it as uv run make test. |  |  |  |  | pytest | ui |  | tui |  |  |  |  |  |
| tests | posting | Posting 2 | Makefile | . | pytest, --cov=posting, tests/, -n, 24, -m, not serial | project | dichiarato | Makefile:4 | -n 24 -m "not serial" | Parallel part of make test. |  | not measured |  |  |  |  |  | pytest | ui |  | tui |  |  |  |  |  |
| tests | posting | Posting 2 | Makefile | . | pytest, --cov-report, term-missing, --cov-append, --cov=posting, tests/, -m, serial | project | dichiarato | Makefile:5 | -m serial $(ARGS) | Serial part of make test. |  | not measured |  |  |  |  |  | pytest | ui |  | tui |  |  |  |  |  |
| tests | posting | Posting 2 |  | . | make, test-snapshot-update | project | dichiarato | Makefile:8 | test-snapshot-update: | Runs the same tests and rewrites the SVG snapshots that changed. |  | not measured | It accepts new snapshots; CONTRIBUTING.md:104 asks to inspect the report first. |  |  |  |  | pytest | ui |  | tui |  |  |  |  |  |
| starts | posting | Posting 2 |  | . | uv, run, posting | project | dichiarato | CONTRIBUTING.md:84 | uv run posting | Starts the Posting 2 TUI from source. |  | not measured | This is the default command of the Posting 2 command line; a TUI with no port. |  |  | yes |  |  |  | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": "CONTRIBUTING.md:83"}]` | tui |  | yes |  |  |  |
| debug | posting | Posting 2 |  | . | uv, run, posting | project | dichiarato | CONTRIBUTING.md:90 | TEXTUAL=devtools,debug uv run posting | Starts Posting 2 connected to the Textual development console, in debug mode. | `{"services": [{"name": "Textual devtools console (textual console from textual-dev)", "at": "pyproject.toml:54"}]}` | not measured |  |  |  | yes |  |  |  |  | tui |  | yes |  |  | `{"TEXTUAL": "devtools,debug"}` |
| starts | posting | Documentation site |  | . | uv, run, mkdocs, serve | project | dichiarato | CONTRIBUTING.md:66 | uv run mkdocs serve | Serves the documentation site locally with live reload. |  | not measured |  |  | mkdocs.yml:1 | yes |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--group", "docs"], "declared_in": "CONTRIBUTING.md:65"}]` | web |  |  |  |  |  |
| builds | posting |  |  | . | uv, run, mkdocs, build, --strict | project | dichiarato | CONTRIBUTING.md:72 | uv run mkdocs build --strict | Builds the documentation site and fails on warnings. |  | not measured |  |  | mkdocs.yml:1 | yes |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--group", "docs"], "declared_in": "CONTRIBUTING.md:65"}]` |  |  |  |  |  |  |
| starts | posting | Sample API demo |  | . | python3, demo/server.py | project | dichiarato | demo/readme.tape:17 | python3 demo/server.py & | Starts the fake sample API on 127.0.0.1:8765 for the sample-api collection. |  | not measured | The tape starts it in the background with &; the port can be given as the first argument (demo/server.py:3). demo/server.py belongs to no package of either module; it lies under the Python project's root. | no |  |  |  |  |  |  |  |  |  | 8765 | demo/server.py:93 |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | interactive | surface | note | rests_on | in_daodan | whole_system | port | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/darrenburns/posting/v3 | Posting 3 | . | dlv, debug, --headless, --listen=:2345, ./cmd/posting | proposal | proposto | Starts the Posting 3 TUI under Delve in headless mode for a debugger to attach on port 2345. | Delve is Go's debugger convention; headless mode keeps the terminal for the TUI, which a plain dlv debug would share with the debugger prompt. | yes | tui | dlv is not declared by the project; the port is the proposal's choice. | CONTRIBUTING.md:33, cmd/posting/main.go:35 | not measured |  |  |  |
| starts |  | Posting 3 | . | go, run, ./cmd/posting, -c, demo/sample-api, -e, local | proposal | proposto | Starts the whole local demo: the sample API in the background and Posting 3 on its collection with the local environment. | No file starts every part together; the README recording runs exactly this pair (the server, then posting -c demo/sample-api -e local), here with go run instead of the built binary. | yes | tui |  | demo/readme.tape:17, demo/readme.tape:19, demo/server.py:93, CONTRIBUTING.md:33 | not measured | yes |  | `{"services": [{"name": "Sample API demo (python3 demo/server.py)", "at": "demo/readme.tape:17"}]}` |
| starts | posting | Posting 2 command line | . | uv, run, posting, locate, config | proposal | proposto | Runs a non-interactive subcommand of the Posting 2 command line. | The Posting 2 Click group has no documented subcommand run besides the default TUI; locate config only prints the config path. |  |  |  | pyproject.toml:50, src/posting/__main__.py:76, src/posting/__main__.py:81 | not measured |  |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| POSTING_CONFIG_FILE | Path of the config file instead of config.yaml in the XDG config directory. | no | github.com/darrenburns/posting/v3, posting | starts, tests | internal/paths/paths.go:27, src/posting/config.py:235 | no | config file elsewhere | internal/paths/paths.go:33 |  |
| XDG_CONFIG_HOME | Root of the config directory. | no | github.com/darrenburns/posting/v3, posting | starts, tests | internal/paths/paths.go:13, src/posting/locations.py:31 | no | config directory elsewhere | internal/paths/paths.go:13 | `[{"where": "script", "at": "demo/readme.tape:17", "how": "reference"}]` |
| XDG_DATA_HOME | Root of the default collection, themes, history and environment memory. | no | github.com/darrenburns/posting/v3, posting | starts, tests | internal/paths/paths.go:16, src/posting/locations.py:14 | no | data directory elsewhere | internal/paths/paths.go:16 | `[{"where": "script", "at": "demo/readme.tape:17", "how": "reference"}]` |
| XDG_RUNTIME_DIR | Directory of the remote control sockets. | no | github.com/darrenburns/posting/v3 | starts | internal/paths/paths.go:52 | no | sockets outside the temporary directory | internal/paths/paths.go:59 |  |
| POSTING_INSTANCE | Chooses which running instance posting remote talks to. | no | github.com/darrenburns/posting/v3 | starts | cmd/posting/remote.go:225 | no | choosing among several running instances |  |  |
| EDITOR | Default external editor for request bodies. | no | github.com/darrenburns/posting/v3, posting | starts | internal/config/config.go:153, src/posting/config.py:205 | no | editing in an external editor |  |  |
| PAGER | Default pager for responses. | no | github.com/darrenburns/posting/v3, posting | starts | internal/config/config.go:152, src/posting/config.py:190 | no | paging responses |  |  |
| TERM_PROGRAM | Terminal detection: Nerd Font glyphs on Ghostty, Apple Terminal workarounds in Posting 2. | no | github.com/darrenburns/posting/v3, posting | starts | internal/config/config.go:305, src/posting/app.py:1624 | no | terminal-specific rendering |  |  |
| TERM | Detects Ghostty for Nerd Font glyphs. | no | github.com/darrenburns/posting/v3 | starts | internal/config/config.go:305 | no | Nerd Font icons |  |  |
| GHOSTTY_RESOURCES_DIR | Detects Ghostty for Nerd Font glyphs. | no | github.com/darrenburns/posting/v3 | starts | internal/config/config.go:310 | no | Nerd Font icons |  |  |
| TEXTUAL | Read by Textual: devtools,debug connects Posting 2 to the development console. | no | posting | debug | CONTRIBUTING.md:90 | no | Textual devtools |  | `[{"where": "docs", "at": "CONTRIBUTING.md:90", "how": "literal"}]` |
| HOMEPAGE_OUT | Folder where TestGenerateHomepageScenes writes the docs screen captures; without it the test is skipped. | no | github.com/darrenburns/posting/v3 | tests | internal/ui/homepage_scenes_test.go:120 | no | docs screen capture |  | `[{"where": "script", "at": "Makefile:20", "how": "literal"}]` |
| POSTING_UI_FOCUS_SVG | Optional path where a UI test writes an SVG for inspection. | no | github.com/darrenburns/posting/v3 | tests | internal/ui/send_focus_test.go:82 | no | test SVG dump |  |  |
| DEMO_HOME | Temporary home of the README recording, holding the built binary, its config and data. | no | github.com/darrenburns/posting/v3 | builds | demo/record.sh:15, demo/readme.tape:17 | yes |  |  | `[{"where": "script", "at": "demo/record.sh:10", "how": "literal"}]` |
| GOTOOLCHAIN | Set to local so Go uses the toolchain the setup installed. | no | github.com/darrenburns/posting/v3 | prepares | .agents/setup:47 | no | no toolchain download |  | `[{"where": "script", "at": ".agents/setup:47", "how": "literal"}]` |
| PYTEST_ADDOPTS | Adds --color=yes to pytest in CI. | no | posting | tests | .github/workflows/test.yml:10 | no | coloured test output |  | `[{"where": "ci", "at": ".github/workflows/test.yml:10", "how": "literal"}]` |
| GITHUB_TOKEN | Actions token for the coverage comment and the GitHub release. | yes |  | tests, release | .github/workflows/test.yml:71, .github/workflows/coverage.yml:26, .github/workflows/release.yml:30 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/test.yml:71", "how": "secret"}, {"where": "ci", "at": ".github/workflows/coverage.yml:26", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:30", "how": "secret"}]` |
| HOMEBREW_TAP_GITHUB_TOKEN | Token GoReleaser uses to push the posting@beta cask to the tap repository. | yes |  | release | .goreleaser.yaml:41 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:31", "how": "secret"}]` |
| HOMEBREW_NO_AUTO_UPDATE | Stops brew from updating itself before installing the cask. | no |  | release | .github/workflows/release.yml:46 | no | faster cask check |  | `[{"where": "ci", "at": ".github/workflows/release.yml:46", "how": "literal"}]` |
| RELEASE_TAG | Tag the installed cask's version is compared with. | no |  | release | .github/workflows/release.yml:51 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:47", "how": "variable"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Posting 3 overlays without their own node: help, variables editor, curl export and import, response save, confirmation, jump mode, theme and layout choices | they are parts of the Command palette and Request editor members (overlays.go, curl.go, response_save.go) and cross no boundary of their own besides the clipboard and the saved response file (Local files of the user) |
| Posting 2 screens and modals other than the main screen (help screen, jump overlay, variables modal, command palette, new request modal) and Posting 2 request saving, curl import and environment switching | Posting 2 is maintained on the 2.x branch; it is modelled at the level of its main screen, CLI, importers, scripts and history, and these screens are members of Main screen |
| clipboard used for curl import and export (Posting 3 through the terminal, Posting 2 through pyperclip) | the exact transport is inside Terma and pyperclip, outside the repository; no node is drawn |
| the remote 'skill' and 'list' subcommands and 'posting locate' | they only print the embedded skills/using-posting/SKILL.md, the instances found in the socket directory, or the XDG paths; no flow of their own |
| which servers the Target APIs and the OAuth 2 authorization server are | they are whatever each request file names; the sample collections point at jsonplaceholder.typicode.com and example hosts |
| docs/guide, docs/research, docs/releases, docs/assets, docs/home-image.afdesign, README.md, CONTRIBUTING.md, NOTICE, LICENSE | documentation, media and licences; they are members of Documentation site or excluded, not runtime code |
| internal/ui/testdata, tests/__snapshots__ and .coverage | generated SVG snapshots of the UI tests and a committed coverage database, not code |
| Go unit tests (111 _test.go files beside the packages) have no node | they sit inside the package folders that Posting 3's nodes own; the CI flow reaches them through go test ./... |

### Of the graph

| what | class |
| --- | --- |
| Posting is a terminal client with no HTTP server of its own; its routes are the RPC commands of the Unix-socket remote control, plus the two demo servers: examples/grpc, a main package of the Go module, and demo/server.py, which belongs to no package | no_http_routes |
| Requests go to whatever hosts the user's request files and environments name; Target APIs and the OAuth 2 server are not fixed services | user_defined_targets |
| client.ByKind chooses the HTTP, gRPC or WebSocket sender at run time from the request kind | dynamic_dispatch |
| POSTING_* variables map to any nested setting, and use_host_environment exposes every process variable to requests; the full list of names is open | dynamic_env_lookup |
| UI actions are listed for the main keybindings only; the command palette items (overlays.go paletteItems) and per-widget Terma keybinds, around 100, are not enumerated | not_enumerated |
| Posting 2 user scripts (setup, on_request, on_response) are arbitrary Python files of the user's collection loaded with importlib | dynamic_import |
| the OAuth loopback redirect listens on the host and port of the request's redirect URI; its path is user-configured | user_defined_targets |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/darrenburns/posting/v3 | gofmt check (test.yml:24-27), go vet ./... (test.yml:29), goreleaser check (test.yml:44), goreleaser release --clean (release.yml:28), the Homebrew cask install check (release.yml:49-52), goreleaser release --snapshot --clean (documented at CONTRIBUTING.md:130), make docs-screens (Makefile:19-20) and make readme-demo (Makefile:24-25) | lint, release and documentation-media commands are none of the five kinds | other_kind |
| posting | mkdocs gh-deploy --force (docs.yml:28) and the python-coverage-comment-action steps (test.yml:69, coverage.yml:24) | deployment and reporting, none of the five kinds | other_kind |
| github.com/darrenburns/posting/v3 | demo/sample-api/local.env and staging.env (BASE_URL, API_TOKEN, PASSWORD); tests/sample-envs/sample_base.env (POST_ID, USER_ID, TODO_ID, FILE, ONLY_BASE) and sample_extra.env (FILE, POST_ID, ONLY_EXTRA) | tracked Posting environment files of request variables passed with --env; only their names were read, not their values | environment_file |
|  | Posting has no sign-in of its own | it is a local client; OAuth 2 and the other auth settings sign requests in to the user's target APIs, and the remote control socket is protected by a private 0700 directory and 0600 socket, not by a login; the Sample API demo's POST /auth/login returns a canned token and no route checks it (demo/server.py:78) | no_login |
| github.com/darrenburns/posting/v3 | Run command, Import command, Remote command, Remote control server, gRPC demo server | they are not driven as interfaces; cmd/posting/run_test.go, import_test.go, remote_test.go and examples/grpc/main_test.go call their functions directly inside go test ./... | no_ui_tests |
| posting | Documentation site and Sample API demo | no test opens the site or calls demo/server.py; Makefile docs-screens only regenerates screen captures | no_ui_tests |
| posting | uv run mkdocs serve | no file of the project names the port; MkDocs' default applies | port_not_declared |
| github.com/darrenburns/posting/v3 | the names of the POSTING_* settings variables | every key of config.yaml can be set as POSTING_<KEY> (internal/config/config.go:199, src/posting/config.py:125); the set is open, so environment lists only the fixed names | not_established |
| posting | $(run) and $(ARGS) in the Makefile test targets | no file defines them; CI calls make through uv run, so they expand to nothing, and a person may pass them on the make command line | not_established |
| github.com/darrenburns/posting/v3 | the release workflow | it needs HOMEBREW_TAP_GITHUB_TOKEN for the darrenburns/homebrew-homebrew tap and the goreleaser environment of the repository | external_account_required |
| github.com/darrenburns/posting/v3 | the Homebrew tap repository darrenburns/homebrew-homebrew and the 2.x branch where Posting 2 is maintained | GoReleaser writes the cask to another repository (.goreleaser.yaml:38-40) and CONTRIBUTING.md:79 sends Python fixes to another branch | outside_repository |
