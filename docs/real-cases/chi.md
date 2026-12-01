# chi (`chi`)

Written by `python tests/references/case_pages.py` from the references in `examples/chi/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/go-chi/chi.git |
| commit | c64ed7d6635f33a8b2feaff7dcfa55677023ac7d |
| licence | MIT |
| why | Zero-dependency Go HTTP router library with a middleware subpackage, ten root-module example programs under underscore-prefixed _examples/, two nested Go modules (_examples/rest and _examples/versions) pinning published chi releases, generated docgen route docs, a !tinygo build tag, and a Go version matrix CI workflow. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 43 |
| flows | 16 |
| flow steps | 63 |
| modules | 3 |
| entry points | 232 |
| routes joined to callers | 3 |
| external calls | 4 |
| stores | 6 |
| declared commands | 20 |
| proposed commands | 2 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chi | altro |  |  |  | Zero-dependency Go HTTP router library (github.com/go-chi/chi/v5) with a standard net/http middleware subpackage, standalone example servers (including two nested Go modules), unit tests and CI automation. | . | `[{"at": "go.mod:1", "has": "module github.com/go-chi/chi/v5"}, {"at": "chi.go:1", "has": "Package chi is a small, idiomatic and composable router"}]` |  |  |  |  |  |  |
| Core router | funzionalità |  | chi |  | The root Go package implementing the chi Router and Routes interfaces, radix-trie HTTP multiplexer, pooled routing context and middleware chaining. | chi.go, mux.go, tree.go, context.go, chain.go | `[{"at": "chi.go:68", "has": "type Router interface"}, {"at": "mux.go:21", "has": "type Mux struct"}]` |  |  |  |  |  |  |
| Route multiplexer and radix tree | funzionalità |  | Core router |  | HTTP route registration, subrouter mounting, Patricia radix-trie path and regexp matching, custom HTTP method registration and Walk traversal. | chi.go, mux.go, tree.go | `[{"at": "mux.go:63", "has": "func (mx *Mux) ServeHTTP"}, {"at": "tree.go:70", "has": "func RegisterMethod"}, {"at": "tree.go:882", "has": "func Walk("}]` |  |  |  |  |  |  |
| Routing context and middleware chain | funzionalità |  | Core router |  | Pooled per-request routing Context tracking URL parameters and matched route patterns, plus Chain and ChainHandler middleware composition. | context.go, chain.go | `[{"at": "context.go:45", "has": "type Context struct"}, {"at": "chain.go:6", "has": "func Chain("}]` |  |  |  |  |  |  |
| Middleware library | funzionalità |  | chi |  | Optional net/http middleware subpackage (github.com/go-chi/chi/v5/middleware) for logging, recovery, authentication, compression, throttling, timeouts, client IP resolution, path manipulation and runtime profiling. | middleware/basic_auth.go, middleware/clean_path.go, middleware/client_ip.go, middleware/compress.go, middleware/content_charset.go, middleware/content_encoding.go, middleware/content_type.go, middleware/deprecation.go, middleware/get_head.go, middleware/heartbeat.go, middleware/logger.go, middleware/maybe.go, middleware/middleware.go, middleware/nocache.go, middleware/page_route.go, middleware/path_rewrite.go, middleware/profiler.go, middleware/realip.go, middleware/recoverer.go, middleware/request_id.go, middleware/request_size.go, middleware/route_headers.go, middleware/strip.go, middleware/sunset.go, middleware/supress_notfound.go, middleware/terminal.go, middleware/throttle.go, middleware/timeout.go, middleware/url_format.go, middleware/value.go, middleware/wrap_writer.go | `[{"at": "middleware/middleware.go:1", "has": "package middleware"}, {"at": "middleware/logger.go:39", "has": "func Logger("}]` |  |  |  |  |  |  |
| HTTP Basic authentication | autenticazione |  | Middleware library |  | Middleware verifying HTTP Basic credentials against a map using constant-time password comparison and replying 401 with WWW-Authenticate on failure. | middleware/basic_auth.go | `[{"at": "middleware/basic_auth.go:10", "has": "func BasicAuth("}, {"at": "middleware/basic_auth.go:20", "has": "subtle.ConstantTimeCompare"}]` |  |  |  |  |  |  |
| Profiler subrouter | servizio o API |  | Middleware library |  | Mountable subrouter exposing Go net/http/pprof profiling endpoints and expvar variables with NoCache applied; excluded on tinygo builds. | middleware/profiler.go | `[{"at": "middleware/profiler.go:1", "has": "//go:build !tinygo"}, {"at": "middleware/profiler.go:22", "has": "func Profiler() http.Handler"}]` | GET /, * /pprof, * /pprof/*, * /pprof/cmdline, * /pprof/profile, * /pprof/symbol, * /pprof/trace, * /vars, * /pprof/goroutine, * /pprof/threadcreate, * /pprof/mutex, * /pprof/heap, * /pprof/block, * /pprof/allocs |  |  |  |  |  |
| Request logging and recovery | funzionalità |  | Middleware library |  | Request ID injection, wrapped ResponseWriter byte and status capture, ANSI-aware stdout request logging, and panic recovery with stack trace printing to stderr. | middleware/logger.go, middleware/recoverer.go, middleware/request_id.go, middleware/terminal.go, middleware/wrap_writer.go | `[{"at": "middleware/request_id.go:67", "has": "func RequestID("}, {"at": "middleware/logger.go:44", "has": "func RequestLogger("}, {"at": "middleware/recoverer.go:22", "has": "func Recoverer("}]` |  |  |  |  |  |  |
| Client IP and request guards | funzionalità |  | Middleware library |  | Trusted client IP extraction, concurrency throttling with backlog, request deadlines, body-size limits, content header whitelists, NoCache, and RFC Deprecation and Sunset headers. | middleware/client_ip.go, middleware/content_charset.go, middleware/content_encoding.go, middleware/content_type.go, middleware/deprecation.go, middleware/nocache.go, middleware/realip.go, middleware/request_size.go, middleware/sunset.go, middleware/throttle.go, middleware/timeout.go | `[{"at": "middleware/client_ip.go:60", "has": "func ClientIPFromHeader("}, {"at": "middleware/throttle.go:35", "has": "func Throttle("}, {"at": "middleware/timeout.go:32", "has": "func Timeout("}]` |  |  |  |  |  |  |
| Path, compression and routing helpers | funzionalità |  | Middleware library |  | Response compression, path cleaning and slash redirection, URL format suffixes, heartbeat health checks, header-based routing, GET-to-HEAD routing, conditional middleware and context value helpers. | middleware/clean_path.go, middleware/compress.go, middleware/get_head.go, middleware/heartbeat.go, middleware/maybe.go, middleware/middleware.go, middleware/page_route.go, middleware/path_rewrite.go, middleware/route_headers.go, middleware/strip.go, middleware/supress_notfound.go, middleware/url_format.go, middleware/value.go | `[{"at": "middleware/compress.go:45", "has": "func Compress("}, {"at": "middleware/heartbeat.go:12", "has": "func Heartbeat("}, {"at": "middleware/route_headers.go:42", "has": "func RouteHeaders()"}]` |  |  |  |  |  |  |
| REST example API | servizio o API |  | chi |  | Standalone nested Go module (rest-example) demonstrating a JSON REST API for articles and admin endpoints on port 3333 with chi, render and docgen. | _examples/rest | `[{"at": "_examples/rest/go.mod:1", "has": "module rest-example"}, {"at": "_examples/rest/main.go:111", "has": "http.ListenAndServe(\":3333\", r)"}]` |  |  |  |  |  |  |
| REST example: server | servizio o API |  | REST example API |  | Server entry point configuring middleware, JSON content type, error responder, root utility routes, -routes docgen CLI mode and port 3333 listener. | _examples/rest/main.go::main, _examples/rest/main.go::init | `[{"at": "_examples/rest/main.go:55", "has": "func main()"}, {"at": "_examples/rest/main.go:70", "has": "r.Get(\"/ping\""}]` | GET /, GET /ping, GET /panic |  |  |  |  |  |
| REST example: article routes | servizio o API |  | REST example API |  | CRUD and search handlers for articles under /articles, with ArticleCtx loading an article by ID or slug onto the request context. | _examples/rest/main.go::ListArticles, _examples/rest/main.go::CreateArticle, _examples/rest/main.go::SearchArticles, _examples/rest/main.go::ArticleCtx, _examples/rest/main.go::GetArticle, _examples/rest/main.go::UpdateArticle, _examples/rest/main.go::DeleteArticle, _examples/rest/main.go::paginate | `[{"at": "_examples/rest/main.go:79", "has": "r.Route(\"/articles\""}, {"at": "_examples/rest/main.go:124", "has": "func ArticleCtx("}]` | GET /articles, POST /articles, GET /articles/search, GET /articles/{articleID}, PUT /articles/{articleID}, DELETE /articles/{articleID}, GET /articles/{articleSlug:[a-z-]+} |  |  |  |  |  |
| REST example: admin routes | servizio o API |  | REST example API |  | Mounted /admin subrouter guarded by the AdminOnly context check returning 403 Forbidden unless acl.admin is true. | _examples/rest/main.go::adminRouter, _examples/rest/main.go::AdminOnly | `[{"at": "_examples/rest/main.go:97", "has": "r.Mount(\"/admin\", adminRouter())"}, {"at": "_examples/rest/main.go:235", "has": "func AdminOnly("}]` | GET /admin, GET /admin/accounts, GET /admin/users/{userId} |  |  |  |  |  |
| REST example: in-memory store | database |  | REST example API |  | In-memory mock persistence functions operating on package-level fixture slices of articles and users. | _examples/rest/main.go::dbNewArticle, _examples/rest/main.go::dbGetArticle, _examples/rest/main.go::dbGetArticleBySlug, _examples/rest/main.go::dbUpdateArticle, _examples/rest/main.go::dbRemoveArticle, _examples/rest/main.go::dbGetUser | `[{"at": "_examples/rest/main.go:469", "has": "func dbNewArticle("}, {"at": "_examples/rest/main.go:513", "has": "func dbGetUser("}]` |  |  |  |  |  |  |
| REST example: Article | entità |  | REST example API | REST example: in-memory store | Article domain struct and mutable in-memory fixture slice seeded with five entries. | _examples/rest/main.go::Article, _examples/rest/main.go::articles, store:rest-example memory/articles | `[{"at": "_examples/rest/main.go:447", "has": "type Article struct"}, {"at": "_examples/rest/main.go:455", "has": "var articles = []*Article{"}]` |  |  |  |  |  |  |
| REST example: User | entità |  | REST example API | REST example: in-memory store | User domain struct and read-only in-memory fixture slice used to embed author details into ArticleResponse payloads. | _examples/rest/main.go::User, _examples/rest/main.go::users, store:rest-example memory/users | `[{"at": "_examples/rest/main.go:440", "has": "type User struct"}, {"at": "_examples/rest/main.go:464", "has": "var users = []*User{"}]` |  |  |  |  |  |  |
| REST example: generated route docs | filesystem |  | REST example API |  | Generated JSON and Markdown route documentation snapshots produced by docgen when running the REST example with -routes. | _examples/rest/routes.json, _examples/rest/routes.md | `[{"at": "_examples/rest/main.go:4", "has": "Also check routes.json for the generated docs"}, {"at": "_examples/rest/routes.md:3", "has": "Welcome to the chi/_examples/rest generated docs."}]` |  |  |  |  |  |  |
| Versioned API example | servizio o API |  | chi |  | Standalone nested Go module (versions) demonstrating multi-version API routing (/v1, /v2, /v3), streaming lists and per-version presenters on port 3333. | _examples/versions | `[{"at": "_examples/versions/go.mod:1", "has": "module versions"}, {"at": "_examples/versions/main.go:48", "has": "http.ListenAndServe(\":3333\", r)"}]` |  |  |  |  |  |  |
| Versioned API: routes | servizio o API |  | Versioned API example |  | HTTP server mounting the shared articleRouter under /v3, /v2 and /v1 with version context middleware, simulated v1 random errors and channel-based article streaming. | _examples/versions/main.go | `[{"at": "_examples/versions/main.go:30", "has": "r.Route(\"/v3\""}, {"at": "_examples/versions/main.go:60", "has": "func articleRouter()"}]` | GET /v3/articles, GET /v3/articles/{articleID}, GET /v2/articles, GET /v2/articles/{articleID}, GET /v1/articles, GET /v1/articles/{articleID} |  |  |  |  |  |
| Versioned API: Article | entità |  | Versioned API example |  | Shared Article data model and domain error definitions used across API versions v1, v2 and v3. | _examples/versions/data/article.go, _examples/versions/data/errors.go | `[{"at": "_examples/versions/data/article.go:4", "has": "type Article struct"}, {"at": "_examples/versions/data/errors.go:11", "has": "ErrUnauthorized"}]` |  |  |  |  |  |  |
| Versioned API: version presenters | funzionalità |  | Versioned API example |  | Version-specific render.Renderer presenters shaping Article payloads for v1, v2 and v3, including auth-gated custom_data in v3. | _examples/versions/presenter/v1/article.go, _examples/versions/presenter/v2/article.go, _examples/versions/presenter/v3/article.go | `[{"at": "_examples/versions/presenter/v1/article.go:10", "has": "type Article struct"}, {"at": "_examples/versions/presenter/v3/article.go:30", "has": "r.Context().Value(\"auth\")"}]` |  |  |  |  |  |  |
| Root-module examples | altro |  | chi |  | Ten standalone example main packages under _examples/ belonging to the root module (skipped by ./... because of the leading underscore). | _examples/custom-handler, _examples/custom-method, _examples/fileserver, _examples/graceful, _examples/hello-world, _examples/limits, _examples/logging, _examples/pathvalue, _examples/router-walk, _examples/todos-resource | `[{"at": "_examples/README.md:1", "has": "chi examples"}, {"at": "_examples/hello-world/main.go:10", "has": "func main()"}]` |  |  |  |  |  |  |
| Hello world example | servizio o API |  | Root-module examples |  | Minimal HTTP server using RequestID, Logger and Recoverer on port 3333. | _examples/hello-world/main.go | `[{"at": "_examples/hello-world/main.go:16", "has": "r.Get(\"/\""}, {"at": "_examples/hello-world/main.go:20", "has": "http.ListenAndServe(\":3333\", r)"}]` | GET / |  |  |  |  |  |
| Custom handler example | servizio o API |  | Root-module examples |  | Example HTTP server wrapping an error-returning handler type that responds 503 on error. | _examples/custom-handler/main.go | `[{"at": "_examples/custom-handler/main.go:10", "has": "type Handler func("}, {"at": "_examples/custom-handler/main.go:22", "has": "r.Method(\"GET\", \"/\""}]` | GET / |  |  |  |  |  |
| Custom HTTP method example | servizio o API |  | Root-module examples |  | Example HTTP server registering custom HTTP methods LINK, UNLINK and WOOHOO via chi.RegisterMethod on port 3333. | _examples/custom-method/main.go | `[{"at": "_examples/custom-method/main.go:11", "has": "chi.RegisterMethod(\"LINK\")"}, {"at": "_examples/custom-method/main.go:23", "has": "r.MethodFunc(\"LINK\", \"/link\""}]` | GET /, LINK /link, WOOHOO /woo, * /everything |  |  |  |  |  |
| File server example | servizio o API |  | Root-module examples |  | Example HTTP server serving static files from the ./data directory under /files on port 3333. | _examples/fileserver/main.go | `[{"at": "_examples/fileserver/main.go:41", "has": "FileServer(r, \"/files\", filesDir)"}, {"at": "_examples/fileserver/main.go:48", "has": "func FileServer("}]` | GET /, GET /files, GET /files/* |  |  |  |  |  |
| File server static data | filesystem |  | File server example |  | Local data directory containing notes.txt served over HTTP by the fileserver example. | _examples/fileserver/data | `[{"at": "_examples/fileserver/main.go:40", "has": "filepath.Join(workDir, \"data\")"}, {"at": "_examples/fileserver/data/notes.txt:1", "has": "Notessszzz"}]` |  |  |  |  |  |  |
| Graceful shutdown example | servizio o API |  | Root-module examples |  | Example HTTP server on 0.0.0.0:3333 listening for SIGINT and SIGTERM and draining active requests with a 30-second shutdown timeout. | _examples/graceful/main.go | `[{"at": "_examples/graceful/main.go:19", "has": "0.0.0.0:3333"}, {"at": "_examples/graceful/main.go:22", "has": "signal.NotifyContext"}]` | GET /, GET /slow |  |  |  |  |  |
| Limits example | servizio o API |  | Root-module examples |  | Example HTTP server on port 3333 demonstrating Timeout (2.5s and 30s) and Throttle(1) middleware groups. | _examples/limits/main.go | `[{"at": "_examples/limits/main.go:43", "has": "middleware.Timeout(2500 * time.Millisecond)"}, {"at": "_examples/limits/main.go:69", "has": "middleware.Throttle(1)"}]` | GET /, GET /ping, GET /panic, GET /slow, GET /throttled |  |  |  |  |  |
| PathValue example | servizio o API |  | Root-module examples |  | Example HTTP server on port 3333 reading chi URL parameters via Go 1.22+ http.Request.PathValue. | _examples/pathvalue/main.go | `[{"at": "_examples/pathvalue/main.go:14", "has": "r.Get(\"/users/{userID}\""}, {"at": "_examples/pathvalue/main.go:21", "has": "r.PathValue(\"userID\")"}]` | GET /users/{userID} |  |  |  |  |  |
| Todos resource example | servizio o API |  | Root-module examples |  | Example HTTP server on port 3333 organizing /users and /todos subrouters as struct resource types. | _examples/todos-resource | `[{"at": "_examples/todos-resource/main.go:26", "has": "r.Mount(\"/users\""}, {"at": "_examples/todos-resource/main.go:27", "has": "r.Mount(\"/todos\""}]` | GET /, GET /users, POST /users, PUT /users, GET /users/{id}, PUT /users/{id}, DELETE /users/{id}, GET /todos, POST /todos, PUT /todos, GET /todos/{id}, PUT /todos/{id}, DELETE /todos/{id}, GET /todos/{id}/sync |  |  |  |  |  |
| Router walk CLI example | funzionalità |  | Root-module examples |  | Command-line program that registers sample routes and prints them to stdout via chi.Walk without starting an HTTP server. | _examples/router-walk/main.go | `[{"at": "_examples/router-walk/main.go:34", "has": "chi.Walk(r, walkFunc)"}]` | GET /, GET /road/left, POST /road/right, PUT /ping |  |  |  |  |  |
| Logging example stub | altro |  | Root-module examples |  | Empty main function redirecting readers to the external github.com/go-chi/httplog repository. | _examples/logging/main.go | `[{"at": "_examples/logging/main.go:3", "has": "https://github.com/go-chi/httplog"}]` |  |  |  |  |  |  |
| Test suite | altro |  | chi |  | Go testing suite covering the root router package and middleware subpackage with unit tests, benchmarks, testable examples and a local HTTP/2 TLS test. | context_test.go, mux_test.go, path_value_test.go, pattern_test.go, tree_test.go, middleware/basic_auth_test.go, middleware/clean_path_test.go, middleware/client_ip_bench_test.go, middleware/client_ip_example_test.go, middleware/client_ip_test.go, middleware/compress_test.go, middleware/content_charset_test.go, middleware/content_encoding_test.go, middleware/content_type_test.go, middleware/deprecation_test.go, middleware/get_head_test.go, middleware/heartbeat_test.go, middleware/logger_test.go, middleware/maybe_test.go, middleware/middleware_test.go, middleware/path_rewrite_test.go, middleware/realip_test.go, middleware/recoverer_test.go, middleware/request_id_test.go, middleware/request_size_test.go, middleware/route_headers_test.go, middleware/strip_test.go, middleware/sunset_test.go, middleware/supress_notfound_test.go, middleware/terminal_test.go, middleware/throttle_test.go, middleware/url_format_test.go, middleware/value_test.go, middleware/wrap_writer_readfrom_test.go, middleware/wrap_writer_test.go, testdata | `[{"at": "mux_test.go:16", "has": "func TestMuxBasic("}, {"at": "middleware/middleware_test.go:81", "has": "func TestWrapWriterHTTP2("}]` |  |  |  |  |  |  |
| Test TLS certificates | filesystem |  | Test suite |  | Self-signed TLS certificate and key directory read by TestWrapWriterHTTP2 to serve an HTTP/2 test listener on port 7072. | testdata | `[{"at": "middleware/middleware_test.go:22", "has": "testdataDir = path.Join("}, {"at": "middleware/middleware_test.go:117", "has": "server.ListenAndServeTLS"}]` |  |  |  |  |  |  |
| Build and CI automation | altro |  | chi |  | Makefile targets, GitHub Actions CI matrix workflow and repository sponsorship configuration. | .github, Makefile | `[{"at": ".github/workflows/ci.yml:11", "has": "name: Test"}, {"at": "Makefile:9", "has": "test:"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Build and CI automation | Github Actions | GitHub Actions test workflow running go get -d -t ./... and make test across Go 1.24.x through 1.27.x on Ubuntu and Windows. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:23", "has": "go-version: [1.24.x, 1.25.x, 1.26.x, 1.27.x]"}, {"at": ".github/workflows/ci.yml:42", "has": "make test"}]` |  |  |  |  |  |  |
| Makefile | altro |  | Build and CI automation |  | Build and task file defining test, test-router, test-middleware, docs (docsify-cli over missing ./docs) and banner targets. | Makefile | `[{"at": "Makefile:14", "has": "go test -race -v ."}, {"at": "Makefile:22", "has": "npx docsify-cli serve ./docs"}]` |  |  |  |  |  |  |
| Funding settings | altro |  | Build and CI automation |  | GitHub Sponsors metadata declaring maintainer funding target pkieltyka. | .github/FUNDING.yml | `[{"at": ".github/FUNDING.yml:3", "has": "github: [pkieltyka]"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | Software engineer integrating chi into a Go service, running tests or examples locally, inspecting pprof diagnostics or pushing repository changes. |  | `[{"at": "CONTRIBUTING.md:20", "has": "Run `go test`"}, {"at": "_examples/README.md:22", "has": "go run *.go"}]` |  | CONTRIBUTING.md:20, _examples/README.md:22, .github/workflows/ci.yml:2 |  |  |  |  |
| API consumer | attore | external |  |  | Person or HTTP client sending requests (such as curl calls) to a chi-powered server or example API. |  | `[{"at": "_examples/README.md:24", "has": "curl -v http://localhost:3333/"}, {"at": "_examples/rest/main.go:16", "has": "curl http://localhost:3333/articles"}]` |  | _examples/README.md:24, _examples/rest/main.go:13, _examples/fileserver/main.go:9 |  |  |  |  |
| Github Actions | servizio o API | external |  |  | Hosted CI service executing the Ubuntu and Windows Go test matrix on pushes and pull requests. |  | `[{"at": ".github/workflows/ci.yml:26", "has": "runs-on: ${{ matrix.os }}"}]` |  | .github/workflows/ci.yml:11, .github/workflows/ci.yml:26 | github.actions | provider | continuous integration runner | workflow file triggered on push and pull request events |

## 4. Flows

### HTTP request routing and middleware dispatch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | API consumer, Route multiplexer and radix tree, Routing context and middleware chain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Route multiplexer and radix tree | Mux.ServeHTTP invoked for any HTTP request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | response from matched handler, 404 Not Found, or 405 Method Not Allowed with Allow header |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Route multiplexer and radix tree | incoming HTTP request | attiva | mux.go:63 | func (mx *Mux) ServeHTTP |
| 2 | Route multiplexer and radix tree | Routing context and middleware chain | pooled routing context acquisition and reset | chiama | mux.go:81 | rctx = mx.pool.Get().(*Context) |
| 3 | Route multiplexer and radix tree | Routing context and middleware chain | middleware stack wrapping routeHTTP | chiama | mux.go:526 | mx.handler = chain(mx.middlewares |
| 4 | Routing context and middleware chain | Route multiplexer and radix tree | matched URL parameters and route pattern | legge | mux.go:485 | rctx.URLParams.Keys |
| 5 | Route multiplexer and radix tree | API consumer | endpoint handler response or 404/405 status | trasferisce | mux.go:491 | h.ServeHTTP(w, r) |

### HTTP Basic authentication check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | API consumer, HTTP Basic authentication, Route multiplexer and radix tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HTTP Basic authentication | HTTP request passing through middleware.BasicAuth |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Route multiplexer and radix tree | authorized request continues down the handler chain |
| returned value | API consumer | 401 Unauthorized response when credentials are missing or invalid |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | HTTP Basic authentication | Authorization Basic credentials header | attiva | middleware/basic_auth.go:13 | r.BasicAuth() |
| 2 | HTTP Basic authentication | Route multiplexer and radix tree | authenticated HTTP request passed to next handler | chiama | middleware/basic_auth.go:25 | next.ServeHTTP(w, r) |
| 3 | HTTP Basic authentication | API consumer | 401 Unauthorized with WWW-Authenticate realm challenge | trasferisce | middleware/basic_auth.go:31 | WWW-Authenticate |

### Request logging, tracing and panic recovery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API consumer, Request logging and recovery, Route multiplexer and radix tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request logging and recovery | HTTP request wrapped by RequestID, Logger and Recoverer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Request logging and recovery | formatted request log line written to stdout and panic stack trace written to stderr |
| returned value | API consumer | normal response or 500 Internal Server Error on recovered panic |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Request logging and recovery | incoming HTTP request and optional X-Request-Id header | attiva | middleware/request_id.go:70 | r.Header.Get(RequestIDHeader) |
| 2 | Request logging and recovery | Route multiplexer and radix tree | request with ID and LogEntry plus wrapped ResponseWriter | chiama | middleware/logger.go:55 | next.ServeHTTP(ww, WithLogEntry(r, entry)) |
| 3 | Request logging and recovery | API consumer | HTTP 500 response when a downstream handler panics | trasferisce | middleware/recoverer.go:40 | http.StatusInternalServerError |

### Runtime profiling and variable inspection

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico, operativo |
| nodes | Developer, Profiler subrouter, Route multiplexer and radix tree, Client IP and request guards |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profiler subrouter | GET / and /pprof/*, /vars on mounted middleware.Profiler() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | pprof diagnostic output or expvar metrics with no-cache headers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Profiler subrouter | request to /pprof/* or /vars | attiva | middleware/profiler.go:33 | pprof.Index |
| 2 | Profiler subrouter | Route multiplexer and radix tree | subrouter registration of pprof and expvar handlers | usa | middleware/profiler.go:23 | chi.NewRouter() |
| 3 | Profiler subrouter | Client IP and request guards | NoCache middleware applied to diagnostic responses | chiama | middleware/profiler.go:24 | r.Use(NoCache) |
| 4 | Profiler subrouter | Developer | CPU/heap/goroutine profiles, trace data or expvar JSON | trasferisce | middleware/profiler.go:38 | expvar.Handler() |

### Article CRUD in the REST example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API consumer, REST example: server, REST example: article routes, REST example: in-memory store, REST example: Article, REST example: User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | REST example: article routes | GET/POST /articles, GET /articles/search, GET/PUT/DELETE /articles/{articleID}, GET /articles/{articleSlug} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | REST example: Article | in-memory articles slice updated on create, update or delete |
| returned value | API consumer | JSON representation of articles with embedded user role and elapsed field |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | REST example: server | HTTP request to /articles endpoints on port 3333 | attiva | _examples/rest/main.go:111 | http.ListenAndServe(":3333", r) |
| 2 | REST example: server | REST example: article routes | dispatched /articles request | chiama | _examples/rest/main.go:79 | r.Route("/articles" |
| 3 | REST example: article routes | REST example: in-memory store | article lookup by ID or slug | chiama | _examples/rest/main.go:130 | dbGetArticle(articleID) |
| 4 | REST example: article routes | REST example: in-memory store | article creation, update or deletion | chiama | _examples/rest/main.go:163 | dbNewArticle(article) |
| 5 | REST example: in-memory store | REST example: Article | created, updated or removed article record | scrive | _examples/rest/main.go:471 | articles = append(articles, article) |
| 6 | REST example: Article | REST example: in-memory store | stored articles for listing, search and lookup | legge | _examples/rest/main.go:476 | for _, a := range articles |
| 7 | REST example: User | REST example: in-memory store | author user fixture by UserID | legge | _examples/rest/main.go:514 | for _, u := range users |
| 8 | REST example: in-memory store | REST example: article routes | article and author user data for response rendering | trasferisce | _examples/rest/main.go:364 | dbGetUser(resp.UserID) |
| 9 | REST example: article routes | API consumer | JSON article or article list response, or 400/404/422 error payload | trasferisce | _examples/rest/main.go:179 | NewArticleResponse(article) |

### Administrator route access in the REST example

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | API consumer, REST example: server, REST example: admin routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | REST example: admin routes | GET /admin, GET /admin/accounts, GET /admin/users/{userId} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | 403 Forbidden (no middleware sets acl.admin) or admin index/accounts/user text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | REST example: server | GET request under /admin | attiva | _examples/rest/main.go:97 | r.Mount("/admin", adminRouter()) |
| 2 | REST example: server | REST example: admin routes | mounted subrouter dispatch | chiama | _examples/rest/main.go:221 | r.Use(AdminOnly) |
| 3 | REST example: admin routes | API consumer | 403 Forbidden when acl.admin is absent, or admin text response | trasferisce | _examples/rest/main.go:239 | http.StatusForbidden |

### Route documentation generation in the REST example

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, REST example: server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | REST example: server | go run . -routes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | generated Markdown route documentation printed to stdout and process exits without starting the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | REST example: server | -routes command-line flag | attiva | _examples/rest/main.go:53 | flag.Bool("routes" |
| 2 | REST example: server | Developer | Markdown route tree printed to stdout via docgen | trasferisce | _examples/rest/main.go:104 | docgen.MarkdownRoutesDoc |

### Versioned article rendering and streaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API consumer, Versioned API: routes, Versioned API: Article, Versioned API: version presenters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Versioned API: routes | GET /v{1,2,3}/articles and GET /v{1,2,3}/articles/{articleID} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | version-shaped article payload, streamed list, or simulated random error on v1 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Versioned API: routes | GET request to /v1, /v2 or /v3 articles endpoints | attiva | _examples/versions/main.go:30 | r.Route("/v3" |
| 2 | Versioned API: routes | Versioned API: Article | in-memory article construction | usa | _examples/versions/main.go:77 | &data.Article{ |
| 3 | Versioned API: routes | Versioned API: version presenters | article wrapped in v1, v2 or v3 presenter | chiama | _examples/versions/main.go:91 | v3.NewArticleResponse(article) |
| 4 | Versioned API: version presenters | Versioned API: Article | embedded base article fields | usa | _examples/versions/presenter/v3/article.go:13 | *data.Article |
| 5 | Versioned API: routes | API consumer | streamed channel list or single versioned JSON/XML article | trasferisce | _examples/versions/main.go:100 | render.Respond(w, r, articles) |

### Authenticated field visibility in API v3

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API consumer, Versioned API: routes, Versioned API: version presenters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Versioned API: routes | GET /v3/articles/{articleID}?auth=true |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | v3 Article JSON/XML exposing custom_data only when ?auth is non-empty |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Versioned API: routes | GET /v3/articles/1 with optional ?auth query flag | attiva | _examples/versions/main.go:119 | r.URL.Query().Get("auth") |
| 2 | Versioned API: routes | Versioned API: version presenters | request context carrying auth boolean | chiama | _examples/versions/main.go:139 | render.Render(w, r, payload) |
| 3 | Versioned API: version presenters | API consumer | custom_data included only when auth context key is present | trasferisce | _examples/versions/presenter/v3/article.go:30 | r.Context().Value("auth") |

### Static file serving in the fileserver example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API consumer, File server example, File server static data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | File server example | GET /files and GET /files/* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | directory listing or contents of _examples/fileserver/data/notes.txt |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | File server example | GET request for /files or /files/* | attiva | _examples/fileserver/main.go:41 | FileServer(r, "/files", filesDir) |
| 2 | File server static data | File server example | directory listing and notes.txt file contents from ./data | legge | _examples/fileserver/main.go:40 | filepath.Join(workDir, "data") |
| 3 | File server example | API consumer | 301 redirect from /files to /files/ or static file bytes | trasferisce | _examples/fileserver/main.go:62 | http.FileServer(root) |

### Request timeout and concurrency throttling in the limits example

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API consumer, Limits example, Client IP and request guards |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Limits example | GET /slow and GET /throttled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | processed response, 504 on deadline exceeded, or throttle rejection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Limits example | GET request to /slow or /throttled | attiva | _examples/limits/main.go:91 | http.ListenAndServe(":3333", r) |
| 2 | Limits example | Client IP and request guards | 2.5s and 30s deadline enforcement via Timeout | chiama | _examples/limits/main.go:43 | middleware.Timeout(2500 * time.Millisecond) |
| 3 | Limits example | Client IP and request guards | single in-flight request ceiling via Throttle(1) | chiama | _examples/limits/main.go:69 | middleware.Throttle(1) |
| 4 | Limits example | API consumer | 200 processed output, 429 Too Many Requests or 504 Gateway Timeout | trasferisce | _examples/limits/main.go:76 | w.WriteHeader(504) |

### Graceful server shutdown on OS signals

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Developer, Graceful shutdown example, Route multiplexer and radix tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Graceful shutdown example | SIGINT or SIGTERM delivered to the server process |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Graceful shutdown example | HTTP server stops accepting new connections and drains in-flight requests up to 30 seconds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Graceful shutdown example | SIGINT or SIGTERM process signal | attiva | _examples/graceful/main.go:22 | signal.NotifyContext |
| 2 | Graceful shutdown example | Route multiplexer and radix tree | in-flight request routing on / and /slow | chiama | _examples/graceful/main.go:46 | chi.NewRouter() |
| 3 | Graceful shutdown example | Developer | graceful server drain with 30-second timeout | trasferisce | _examples/graceful/main.go:40 | server.Shutdown(shutdownCtx) |

### Todos and users resource routing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API consumer, Todos resource example, Route multiplexer and radix tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Todos resource example | HTTP requests to /users/* and /todos/* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | plain-text stub response from resource method handlers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Todos resource example | HTTP requests under /users and /todos | attiva | _examples/todos-resource/main.go:29 | http.ListenAndServe(":3333", r) |
| 2 | Todos resource example | Route multiplexer and radix tree | subrouter mounting of usersResource and todosResource | chiama | _examples/todos-resource/main.go:27 | r.Mount("/todos" |
| 3 | Todos resource example | API consumer | stub plain-text resource response | trasferisce | _examples/todos-resource/todos.go:32 | todos list of stuff.. |

### Custom HTTP method registration and dispatch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API consumer, Custom HTTP method example, Route multiplexer and radix tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Custom HTTP method example | package init registering LINK, UNLINK and WOOHOO |
| rotta | Custom HTTP method example | LINK /link, WOOHOO /woo, GET / and * /everything |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | 200 response for registered custom HTTP methods |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Custom HTTP method example | Route multiplexer and radix tree | LINK, UNLINK and WOOHOO method registration at init | chiama | _examples/custom-method/main.go:11 | chi.RegisterMethod("LINK") |
| 2 | API consumer | Custom HTTP method example | LINK /link, WOOHOO /woo or /everything HTTP request | attiva | _examples/custom-method/main.go:23 | r.MethodFunc("LINK", "/link" |
| 3 | Custom HTTP method example | API consumer | custom method response text | trasferisce | _examples/custom-method/main.go:24 | custom link method |

### Route tree walk and printout

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Router walk CLI example, Route multiplexer and radix tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Router walk CLI example | go run main.go in _examples/router-walk |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | registered routes printed line by line to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Router walk CLI example | CLI invocation of router-walk example | attiva | _examples/router-walk/main.go:11 | func main() |
| 2 | Router walk CLI example | Route multiplexer and radix tree | recursive route tree walk via chi.Walk | chiama | _examples/router-walk/main.go:34 | chi.Walk(r, walkFunc) |
| 3 | Router walk CLI example | Developer | method and normalized path printed to stdout | trasferisce | _examples/router-walk/main.go:30 | fmt.Printf("%s %s\n", method, route) |

### Automated test matrix in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, Makefile, Test suite, Test TLS certificates, Core router, Middleware library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | push or pull_request on any branch outside docs/** |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | pass or fail status across 8 Go-version and OS matrix jobs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | git push or pull request outside docs/** | attiva | .github/workflows/ci.yml:2 | push: |
| 2 | Github Actions | CI workflow | matrix job across Go 1.24.x-1.27.x and Ubuntu/Windows | attiva | .github/workflows/ci.yml:23 | go-version: [1.24.x, 1.25.x, 1.26.x, 1.27.x] |
| 3 | CI workflow | Makefile | make test invocation after go get -d -t ./... | attiva | .github/workflows/ci.yml:42 | make test |
| 4 | Makefile | Test suite | go test -race -v . and ./middleware after clearing test cache | attiva | Makefile:14 | go test -race -v . |
| 5 | Test suite | Core router | router, tree, context and pattern assertions | chiama | mux_test.go:99 | m := NewRouter() |
| 6 | Test suite | Middleware library | middleware unit, benchmark and example assertions | chiama | middleware/middleware_test.go:43 | r.Use(New(&customMiddleware{})) |
| 7 | Test TLS certificates | Test suite | self-signed certificate and key for HTTP/2 WrapResponseWriter test | legge | middleware/middleware_test.go:117 | server.ListenAndServeTLS |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| go-module | _examples/rest | _examples/rest/go.mod |
| go-module | _examples/versions | _examples/versions/go.mod |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test | start |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/go-chi/chi/v5 | . | go | go.mod |  | go, makefile | `[{"tool": "go", "version": "1.24", "declared_in": "go.mod:5"}, {"tool": "go", "version": "1.24.x", "declared_in": ".github/workflows/ci.yml:23"}, {"tool": "go", "version": "1.25.x", "declared_in": ".github/workflows/ci.yml:23"}, {"tool": "go", "version": "1.26.x", "declared_in": ".github/workflows/ci.yml:23"}, {"tool": "go", "version": "1.27.x", "declared_in": ".github/workflows/ci.yml:23"}]` | go, chi, net/http, pprof, expvar, make, github-actions, docsify-cli, tinygo | `{"command": "make test", "declared_in": ".github/workflows/ci.yml:42", "runner": "go test", "source": "ci"}` |  |
| rest-example | _examples/rest | go | _examples/rest/go.mod | _examples/rest/go.sum | go | `[{"tool": "go", "version": "1.22", "declared_in": "_examples/rest/go.mod:3"}]` | go, chi, go-chi/docgen, go-chi/render, net/http |  | `{"command": "go run main.go", "declared_in": "_examples/rest/main.go:9", "port": 3333}` |
| versions | _examples/versions | go | _examples/versions/go.mod | _examples/versions/go.sum | go | `[{"tool": "go", "version": "1.16", "declared_in": "_examples/versions/go.mod:3"}]` | go, chi, go-chi/render, net/http |  | `{"command": "go run *.go", "declared_in": "_examples/README.md:22", "port": 3333}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/ci.yml:11 | github.actions | .github/workflows/ci.yml |
| Go module proxy | servizio o API | .github/workflows/ci.yml:41, _examples/rest/go.mod:6, _examples/versions/go.mod:6 |  | .github/workflows/ci.yml:41 |
| npm registry | servizio o API | Makefile:22 |  | Makefile:22 |

## 9. Entry points

### route

| module | method | path | handler | at | middleware | note | target | literal | prefix_at | auth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/go-chi/chi/v5 | GET | / | middleware/profiler.go:26 | middleware/profiler.go:26 | middleware/nocache.go::NoCache | inside mountable middleware.Profiler() subrouter; redirects 301 to /pprof/ |  |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof | middleware/profiler.go:29 | middleware/profiler.go:29 | middleware/nocache.go::NoCache | inside middleware.Profiler(); redirects 301 to /pprof/ |  |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/* | middleware/profiler.go:33 | middleware/profiler.go:33 | middleware/nocache.go::NoCache |  | net/http/pprof.Index |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/cmdline | middleware/profiler.go:34 | middleware/profiler.go:34 | middleware/nocache.go::NoCache |  | net/http/pprof.Cmdline |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/profile | middleware/profiler.go:35 | middleware/profiler.go:35 | middleware/nocache.go::NoCache |  | net/http/pprof.Profile |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/symbol | middleware/profiler.go:36 | middleware/profiler.go:36 | middleware/nocache.go::NoCache |  | net/http/pprof.Symbol |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/trace | middleware/profiler.go:37 | middleware/profiler.go:37 | middleware/nocache.go::NoCache |  | net/http/pprof.Trace |  |  |  |
| github.com/go-chi/chi/v5 | * | /vars | middleware/profiler.go:38 | middleware/profiler.go:38 | middleware/nocache.go::NoCache |  | expvar.Handler |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/goroutine | middleware/profiler.go:40 | middleware/profiler.go:40 | middleware/nocache.go::NoCache |  | net/http/pprof.Handler("goroutine") |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/threadcreate | middleware/profiler.go:41 | middleware/profiler.go:41 | middleware/nocache.go::NoCache |  | net/http/pprof.Handler("threadcreate") |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/mutex | middleware/profiler.go:42 | middleware/profiler.go:42 | middleware/nocache.go::NoCache |  | net/http/pprof.Handler("mutex") |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/heap | middleware/profiler.go:43 | middleware/profiler.go:43 | middleware/nocache.go::NoCache |  | net/http/pprof.Handler("heap") |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/block | middleware/profiler.go:44 | middleware/profiler.go:44 | middleware/nocache.go::NoCache |  | net/http/pprof.Handler("block") |  |  |  |
| github.com/go-chi/chi/v5 | * | /pprof/allocs | middleware/profiler.go:45 | middleware/profiler.go:45 | middleware/nocache.go::NoCache |  | net/http/pprof.Handler("allocs") |  |  |  |
| github.com/go-chi/chi/v5 | GET | / | _examples/custom-handler/main.go::customHandler | _examples/custom-handler/main.go:22 |  |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | / | _examples/custom-method/main.go:20 | _examples/custom-method/main.go:20 | middleware/request_id.go::RequestID, middleware/logger.go::Logger |  |  |  |  |  |
| github.com/go-chi/chi/v5 | LINK | /link | _examples/custom-method/main.go:23 | _examples/custom-method/main.go:23 | middleware/request_id.go::RequestID, middleware/logger.go::Logger |  |  |  |  |  |
| github.com/go-chi/chi/v5 | WOOHOO | /woo | _examples/custom-method/main.go:26 | _examples/custom-method/main.go:26 | middleware/request_id.go::RequestID, middleware/logger.go::Logger |  |  |  |  |  |
| github.com/go-chi/chi/v5 | * | /everything | _examples/custom-method/main.go:29 | _examples/custom-method/main.go:29 | middleware/request_id.go::RequestID, middleware/logger.go::Logger |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | / | _examples/fileserver/main.go:33 | _examples/fileserver/main.go:33 | middleware/logger.go::Logger |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /files | _examples/fileserver/main.go:54 | _examples/fileserver/main.go:54 | middleware/logger.go::Logger |  |  | r.Get(path | _examples/fileserver/main.go:41 |  |
| github.com/go-chi/chi/v5 | GET | /files/* | _examples/fileserver/main.go:59 | _examples/fileserver/main.go:59 | middleware/logger.go::Logger |  |  | r.Get(path | _examples/fileserver/main.go:41 |  |
| github.com/go-chi/chi/v5 | GET | / | _examples/graceful/main.go:51 | _examples/graceful/main.go:51 | middleware/request_id.go::RequestID, middleware/logger.go::Logger |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /slow | _examples/graceful/main.go:55 | _examples/graceful/main.go:55 | middleware/request_id.go::RequestID, middleware/logger.go::Logger |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | / | _examples/hello-world/main.go:16 | _examples/hello-world/main.go:16 | middleware/request_id.go::RequestID, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | / | _examples/limits/main.go:28 | _examples/limits/main.go:28 | middleware/request_id.go::RequestID, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /ping | _examples/limits/main.go:32 | _examples/limits/main.go:32 | middleware/request_id.go::RequestID, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /panic | _examples/limits/main.go:36 | _examples/limits/main.go:36 | middleware/request_id.go::RequestID, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /slow | _examples/limits/main.go:45 | _examples/limits/main.go:45 | middleware/request_id.go::RequestID, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer, middleware/timeout.go::Timeout |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /throttled | _examples/limits/main.go:71 | _examples/limits/main.go:71 | middleware/request_id.go::RequestID, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer, middleware/timeout.go::Timeout, middleware/throttle.go::Throttle |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /users/{userID} | _examples/pathvalue/main.go::pathValueHandler | _examples/pathvalue/main.go:14 |  |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | / | _examples/router-walk/main.go:13 | _examples/router-walk/main.go:13 |  | walked by chi.Walk only; server is not started |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /road/left | _examples/router-walk/main.go:18 | _examples/router-walk/main.go:18 |  | walked by chi.Walk only; server is not started |  | /left | _examples/router-walk/main.go:17 |  |
| github.com/go-chi/chi/v5 | POST | /road/right | _examples/router-walk/main.go:21 | _examples/router-walk/main.go:21 |  | walked by chi.Walk only; server is not started |  | /right | _examples/router-walk/main.go:17 |  |
| github.com/go-chi/chi/v5 | PUT | /ping | _examples/router-walk/main.go::Ping | _examples/router-walk/main.go:26 |  | walked by chi.Walk only; server is not started |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | / | _examples/todos-resource/main.go:22 | _examples/todos-resource/main.go:22 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  |  |  |  |
| github.com/go-chi/chi/v5 | GET | /users | _examples/todos-resource/users.go::List | _examples/todos-resource/users.go:16 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:26 |  |
| github.com/go-chi/chi/v5 | POST | /users | _examples/todos-resource/users.go::Create | _examples/todos-resource/users.go:17 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:26 |  |
| github.com/go-chi/chi/v5 | PUT | /users | _examples/todos-resource/users.go::Delete | _examples/todos-resource/users.go:18 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:26 |  |
| github.com/go-chi/chi/v5 | GET | /users/{id} | _examples/todos-resource/users.go::Get | _examples/todos-resource/users.go:22 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:26 |  |
| github.com/go-chi/chi/v5 | PUT | /users/{id} | _examples/todos-resource/users.go::Update | _examples/todos-resource/users.go:23 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:26 |  |
| github.com/go-chi/chi/v5 | DELETE | /users/{id} | _examples/todos-resource/users.go::Delete | _examples/todos-resource/users.go:24 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:26 |  |
| github.com/go-chi/chi/v5 | GET | /todos | _examples/todos-resource/todos.go::List | _examples/todos-resource/todos.go:16 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:27 |  |
| github.com/go-chi/chi/v5 | POST | /todos | _examples/todos-resource/todos.go::Create | _examples/todos-resource/todos.go:17 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:27 |  |
| github.com/go-chi/chi/v5 | PUT | /todos | _examples/todos-resource/todos.go::Delete | _examples/todos-resource/todos.go:18 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:27 |  |
| github.com/go-chi/chi/v5 | GET | /todos/{id} | _examples/todos-resource/todos.go::Get | _examples/todos-resource/todos.go:22 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:27 |  |
| github.com/go-chi/chi/v5 | PUT | /todos/{id} | _examples/todos-resource/todos.go::Update | _examples/todos-resource/todos.go:23 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:27 |  |
| github.com/go-chi/chi/v5 | DELETE | /todos/{id} | _examples/todos-resource/todos.go::Delete | _examples/todos-resource/todos.go:24 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | / | _examples/todos-resource/main.go:27 |  |
| github.com/go-chi/chi/v5 | GET | /todos/{id}/sync | _examples/todos-resource/todos.go::Sync | _examples/todos-resource/todos.go:25 | middleware/request_id.go::RequestID, middleware/realip.go::RealIP, middleware/logger.go::Logger, middleware/recoverer.go::Recoverer |  |  | /sync | _examples/todos-resource/main.go:27 |  |
| rest-example | GET | / | _examples/rest/main.go:66 | _examples/rest/main.go:66 |  |  |  |  |  |  |
| rest-example | GET | /ping | _examples/rest/main.go:70 | _examples/rest/main.go:70 |  |  |  |  |  |  |
| rest-example | GET | /panic | _examples/rest/main.go:74 | _examples/rest/main.go:74 |  |  |  |  |  |  |
| rest-example | GET | /articles | _examples/rest/main.go::ListArticles | _examples/rest/main.go:80 | _examples/rest/main.go::paginate |  |  | / | _examples/rest/main.go:79 |  |
| rest-example | POST | /articles | _examples/rest/main.go::CreateArticle | _examples/rest/main.go:81 |  |  |  | / | _examples/rest/main.go:79 |  |
| rest-example | GET | /articles/search | _examples/rest/main.go::SearchArticles | _examples/rest/main.go:82 |  |  |  | /search | _examples/rest/main.go:79 |  |
| rest-example | GET | /articles/{articleID} | _examples/rest/main.go::GetArticle | _examples/rest/main.go:86 | _examples/rest/main.go::ArticleCtx |  |  | / | _examples/rest/main.go:84 |  |
| rest-example | PUT | /articles/{articleID} | _examples/rest/main.go::UpdateArticle | _examples/rest/main.go:87 | _examples/rest/main.go::ArticleCtx |  |  | / | _examples/rest/main.go:84 |  |
| rest-example | DELETE | /articles/{articleID} | _examples/rest/main.go::DeleteArticle | _examples/rest/main.go:88 | _examples/rest/main.go::ArticleCtx |  |  | / | _examples/rest/main.go:84 |  |
| rest-example | GET | /articles/{articleSlug:[a-z-]+} | _examples/rest/main.go::GetArticle | _examples/rest/main.go:92 | _examples/rest/main.go::ArticleCtx |  |  | /{articleSlug:[a-z-]+} | _examples/rest/main.go:79 |  |
| rest-example | GET | /admin | _examples/rest/main.go:222 | _examples/rest/main.go:222 | _examples/rest/main.go::AdminOnly |  |  | / | _examples/rest/main.go:97 | context key acl.admin |
| rest-example | GET | /admin/accounts | _examples/rest/main.go:225 | _examples/rest/main.go:225 | _examples/rest/main.go::AdminOnly |  |  | /accounts | _examples/rest/main.go:97 | context key acl.admin |
| rest-example | GET | /admin/users/{userId} | _examples/rest/main.go:228 | _examples/rest/main.go:228 | _examples/rest/main.go::AdminOnly |  |  | /users/{userId} | _examples/rest/main.go:97 | context key acl.admin |
| versions | GET | /v3/articles | _examples/versions/main.go::listArticles | _examples/versions/main.go:62 | _examples/versions/main.go::apiVersionCtx |  |  | / | _examples/versions/main.go:32 |  |
| versions | GET | /v3/articles/{articleID} | _examples/versions/main.go::getArticle | _examples/versions/main.go:64 | _examples/versions/main.go::apiVersionCtx |  |  | / | _examples/versions/main.go:32 |  |
| versions | GET | /v2/articles | _examples/versions/main.go::listArticles | _examples/versions/main.go:62 | _examples/versions/main.go::apiVersionCtx |  |  | / | _examples/versions/main.go:38 |  |
| versions | GET | /v2/articles/{articleID} | _examples/versions/main.go::getArticle | _examples/versions/main.go:64 | _examples/versions/main.go::apiVersionCtx |  |  | / | _examples/versions/main.go:38 |  |
| versions | GET | /v1/articles | _examples/versions/main.go::listArticles | _examples/versions/main.go:62 | _examples/versions/main.go::randomErrorMiddleware, _examples/versions/main.go::apiVersionCtx |  |  | / | _examples/versions/main.go:45 |  |
| versions | GET | /v1/articles/{articleID} | _examples/versions/main.go::getArticle | _examples/versions/main.go:64 | _examples/versions/main.go::randomErrorMiddleware, _examples/versions/main.go::apiVersionCtx |  |  | / | _examples/versions/main.go:45 |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| github.com/go-chi/chi/v5 | _examples/custom-handler/main.go::main | _examples/custom-handler/main.go:20 | go run *.go in _examples/custom-handler (listens on :3333) |
| github.com/go-chi/chi/v5 | _examples/custom-method/main.go::main | _examples/custom-method/main.go:16 | go run *.go in _examples/custom-method (listens on :3333) |
| github.com/go-chi/chi/v5 | _examples/fileserver/main.go::main | _examples/fileserver/main.go:28 | go run main.go in _examples/fileserver (listens on :3333) |
| github.com/go-chi/chi/v5 | _examples/graceful/main.go::main | _examples/graceful/main.go:17 | go run *.go in _examples/graceful (listens on 0.0.0.0:3333) |
| github.com/go-chi/chi/v5 | _examples/hello-world/main.go::main | _examples/hello-world/main.go:10 | go run *.go in _examples/hello-world (listens on :3333) |
| github.com/go-chi/chi/v5 | _examples/limits/main.go::main | _examples/limits/main.go:21 | go run *.go in _examples/limits (listens on :3333) |
| github.com/go-chi/chi/v5 | _examples/logging/main.go::main | _examples/logging/main.go:7 | empty stub pointing to github.com/go-chi/httplog |
| github.com/go-chi/chi/v5 | _examples/pathvalue/main.go::main | _examples/pathvalue/main.go:10 | go run *.go in _examples/pathvalue (listens on :3333) |
| github.com/go-chi/chi/v5 | _examples/router-walk/main.go::main | _examples/router-walk/main.go:11 | go run *.go in _examples/router-walk (CLI printout via chi.Walk) |
| github.com/go-chi/chi/v5 | _examples/todos-resource/main.go::main | _examples/todos-resource/main.go:14 | go run *.go in _examples/todos-resource (listens on :3333) |
| rest-example | _examples/rest/main.go::main | _examples/rest/main.go:55 | go run main.go (listens on :3333) or go run . -routes (prints docgen Markdown) |
| versions | _examples/versions/main.go::main | _examples/versions/main.go:22 | go run *.go in _examples/versions (listens on :3333) |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| github.com/go-chi/chi/v5 | middleware/logger.go::init | middleware/logger.go:172 | package init setting DefaultLogger on os.Stdout with color disabled on Windows |
| github.com/go-chi/chi/v5 | middleware/request_id.go::init | middleware/request_id.go:46 | package init building process-unique hostname/base62 prefix for RequestID |
| github.com/go-chi/chi/v5 | middleware/terminal.go::init | middleware/terminal.go:37 | package init probing os.Stdout character device mode for IsTTY |
| github.com/go-chi/chi/v5 | middleware/middleware_test.go::init | middleware/middleware_test.go:20 | test package init resolving testdataDir relative to middleware_test.go |
| github.com/go-chi/chi/v5 | _examples/custom-method/main.go::init | _examples/custom-method/main.go:10 | package init registering custom HTTP methods LINK, UNLINK and WOOHOO |
| rest-example | _examples/rest/main.go::init | _examples/rest/main.go:258 | package init overriding render.Respond to sanitize error responses |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/go-chi/chi/v5 | OS interrupt signals SIGINT and SIGTERM triggering 30-second graceful shutdown | _examples/graceful/main.go::main | _examples/graceful/main.go:22 |

### test

| kind | module | at | symbol | runner |
| --- | --- | --- | --- | --- |
|  | github.com/go-chi/chi/v5 | context_test.go:27 | context_test.go::TestRoutePattern | go test |
|  | github.com/go-chi/chi/v5 | context_test.go:100 | context_test.go::TestReplaceWildcardsConsecutive | go test |
|  | github.com/go-chi/chi/v5 | context_test.go:109 | context_test.go::TestContext_Clone | go test |
|  | github.com/go-chi/chi/v5 | middleware/basic_auth_test.go:15 | middleware/basic_auth_test.go::TestBasicAuth | go test |
|  | github.com/go-chi/chi/v5 | middleware/clean_path_test.go:11 | middleware/clean_path_test.go::TestCleanPath | go test |
| benchmark | github.com/go-chi/chi/v5 | middleware/client_ip_bench_test.go:18 | middleware/client_ip_bench_test.go::BenchmarkWalkXFF | go test |
| benchmark | github.com/go-chi/chi/v5 | middleware/client_ip_bench_test.go:41 | middleware/client_ip_bench_test.go::BenchmarkWalkXFF_RightmostStop | go test |
| example | github.com/go-chi/chi/v5 | middleware/client_ip_example_test.go:40 | middleware/client_ip_example_test.go::Example_clientIP | go test |
| example | github.com/go-chi/chi/v5 | middleware/client_ip_example_test.go:91 | middleware/client_ip_example_test.go::Example_clientIPFromXFFTrustedProxies | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:12 | middleware/client_ip_test.go::TestClientIPFromHeader | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:55 | middleware/client_ip_test.go::TestClientIPFromXFF_SingleTrustedHop | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:95 | middleware/client_ip_test.go::TestClientIPFromXFF_TrustedPrefixes | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:176 | middleware/client_ip_test.go::TestClientIPFromXFF_PanicsOnBadPrefix | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:185 | middleware/client_ip_test.go::TestClientIPFromXFF_PanicsOnNoPrefixes | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:194 | middleware/client_ip_test.go::TestClientIPFromHeader_PanicsOnBadPrefix | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:205 | middleware/client_ip_test.go::TestClientIP_TrustedPeer | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:242 | middleware/client_ip_test.go::TestClientIPFromXFFTrustedProxies | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:297 | middleware/client_ip_test.go::TestClientIPFromXFFTrustedProxies_PanicsOnZero | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:306 | middleware/client_ip_test.go::TestClientIPFromRemoteAddr | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:336 | middleware/client_ip_test.go::TestClientIPLastWriteWins | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:382 | middleware/client_ip_test.go::TestGetClientIPAddr_Unset | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:392 | middleware/client_ip_test.go::TestGetClientIPAddr_RoundTrip | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:422 | middleware/client_ip_test.go::TestAdvisory_GHSA_3fxj_6jh8_hvhx | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:467 | middleware/client_ip_test.go::TestAdvisory_GHSA_9g5q_2w5x_hmxf | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:501 | middleware/client_ip_test.go::TestAdvisory_GHSA_rjr7_jggh_pgcp | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:548 | middleware/client_ip_test.go::TestAdvisory_GHSA_j6qf_3m9c_vwj3 | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:588 | middleware/client_ip_test.go::TestXFF_MultipleHeadersMerged | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:616 | middleware/client_ip_test.go::TestClientIPFromHeader_MultiValueLastWins | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:670 | middleware/client_ip_test.go::TestXFF_V4MappedIPv6BypassesTrustedV4Prefix | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:713 | middleware/client_ip_test.go::TestXFF_IPv6ZoneIDBypassesTrustedV6Prefix | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:730 | middleware/client_ip_test.go::TestClientIPFromRemoteAddr_V4MappedIsUnmapped | go test |
|  | github.com/go-chi/chi/v5 | middleware/client_ip_test.go:761 | middleware/client_ip_test.go::TestXFF_FailClosedOnUnparseable | go test |
|  | github.com/go-chi/chi/v5 | middleware/compress_test.go:16 | middleware/compress_test.go::TestCompressor | go test |
|  | github.com/go-chi/chi/v5 | middleware/compress_test.go:112 | middleware/compress_test.go::TestCompressorDefaultTextTypes | go test |
|  | github.com/go-chi/chi/v5 | middleware/compress_test.go:136 | middleware/compress_test.go::TestCompressorWildcards | go test |
|  | github.com/go-chi/chi/v5 | middleware/content_charset_test.go:13 | middleware/content_charset_test.go::TestContentCharset | go test |
|  | github.com/go-chi/chi/v5 | middleware/content_charset_test.go:126 | middleware/content_charset_test.go::TestSplit | go test |
|  | github.com/go-chi/chi/v5 | middleware/content_charset_test.go:145 | middleware/content_charset_test.go::TestContentEncoding | go test |
|  | github.com/go-chi/chi/v5 | middleware/content_charset_test.go:161 | middleware/content_charset_test.go::TestContentCharsetMediaParameters | go test |
|  | github.com/go-chi/chi/v5 | middleware/content_encoding_test.go:12 | middleware/content_encoding_test.go::TestContentEncodingMiddleware | go test |
|  | github.com/go-chi/chi/v5 | middleware/content_type_test.go:12 | middleware/content_type_test.go::TestContentType | go test |
|  | github.com/go-chi/chi/v5 | middleware/deprecation_test.go:12 | middleware/deprecation_test.go::TestDeprecation | go test |
|  | github.com/go-chi/chi/v5 | middleware/get_head_test.go:11 | middleware/get_head_test.go::TestGetHead | go test |
|  | github.com/go-chi/chi/v5 | middleware/heartbeat_test.go:11 | middleware/heartbeat_test.go::TestHeartbeat | go test |
|  | github.com/go-chi/chi/v5 | middleware/logger_test.go:21 | middleware/logger_test.go::TestRequestLogger | go test |
|  | github.com/go-chi/chi/v5 | middleware/logger_test.go:38 | middleware/logger_test.go::TestRequestLoggerReadFrom | go test |
|  | github.com/go-chi/chi/v5 | middleware/maybe_test.go:9 | middleware/maybe_test.go::TestMaybeBuildsMiddlewareOnce | go test |
|  | github.com/go-chi/chi/v5 | middleware/middleware_test.go:40 | middleware/middleware_test.go::TestNew | go test |
|  | github.com/go-chi/chi/v5 | middleware/middleware_test.go:72 | middleware/middleware_test.go::Test_contextKey_String | go test |
|  | github.com/go-chi/chi/v5 | middleware/middleware_test.go:81 | middleware/middleware_test.go::TestWrapWriterHTTP2 | go test |
|  | github.com/go-chi/chi/v5 | middleware/path_rewrite_test.go:11 | middleware/path_rewrite_test.go::TestPathRewrite | go test |
|  | github.com/go-chi/chi/v5 | middleware/realip_test.go:11 | middleware/realip_test.go::TestXRealIP | go test |
|  | github.com/go-chi/chi/v5 | middleware/realip_test.go:35 | middleware/realip_test.go::TestXForwardForIP | go test |
|  | github.com/go-chi/chi/v5 | middleware/realip_test.go:68 | middleware/realip_test.go::TestXForwardForXRealIPPrecedence | go test |
|  | github.com/go-chi/chi/v5 | middleware/realip_test.go:93 | middleware/realip_test.go::TestInvalidIP | go test |
|  | github.com/go-chi/chi/v5 | middleware/recoverer_test.go:19 | middleware/recoverer_test.go::TestRecoverer | go test |
|  | github.com/go-chi/chi/v5 | middleware/recoverer_test.go:48 | middleware/recoverer_test.go::TestRecovererNoColor | go test |
|  | github.com/go-chi/chi/v5 | middleware/recoverer_test.go:78 | middleware/recoverer_test.go::TestRecovererAbortHandler | go test |
|  | github.com/go-chi/chi/v5 | middleware/request_id_test.go:20 | middleware/request_id_test.go::TestRequestID | go test |
|  | github.com/go-chi/chi/v5 | middleware/request_size_test.go:14 | middleware/request_size_test.go::TestRequestSize | go test |
|  | github.com/go-chi/chi/v5 | middleware/route_headers_test.go:10 | middleware/route_headers_test.go::TestRouteHeaders | go test |
|  | github.com/go-chi/chi/v5 | middleware/route_headers_test.go:187 | middleware/route_headers_test.go::TestPattern | go test |
|  | github.com/go-chi/chi/v5 | middleware/strip_test.go:13 | middleware/strip_test.go::TestStripSlashes | go test |
|  | github.com/go-chi/chi/v5 | middleware/strip_test.go:56 | middleware/strip_test.go::TestStripSlashesInRoute | go test |
|  | github.com/go-chi/chi/v5 | middleware/strip_test.go:102 | middleware/strip_test.go::TestRedirectSlashes | go test |
|  | github.com/go-chi/chi/v5 | middleware/strip_test.go:203 | middleware/strip_test.go::TestStripSlashesWithNilContext | go test |
|  | github.com/go-chi/chi/v5 | middleware/strip_test.go:241 | middleware/strip_test.go::TestStripPrefix | go test |
|  | github.com/go-chi/chi/v5 | middleware/strip_test.go:276 | middleware/strip_test.go::TestRedirectSlashes_PreventBackslashRelativeOpenRedirect | go test |
|  | github.com/go-chi/chi/v5 | middleware/sunset_test.go:12 | middleware/sunset_test.go::TestSunset | go test |
|  | github.com/go-chi/chi/v5 | middleware/supress_notfound_test.go:12 | middleware/supress_notfound_test.go::TestSupressNotFoundMount | go test |
|  | github.com/go-chi/chi/v5 | middleware/supress_notfound_test.go:83 | middleware/supress_notfound_test.go::TestSupressNotFoundRoutePattern | go test |
|  | github.com/go-chi/chi/v5 | middleware/terminal_test.go:8 | middleware/terminal_test.go::Test_cW | go test |
|  | github.com/go-chi/chi/v5 | middleware/throttle_test.go:17 | middleware/throttle_test.go::TestThrottleBacklog | go test |
|  | github.com/go-chi/chi/v5 | middleware/throttle_test.go:58 | middleware/throttle_test.go::TestThrottleClientTimeout | go test |
|  | github.com/go-chi/chi/v5 | middleware/throttle_test.go:90 | middleware/throttle_test.go::TestThrottleTriggerGatewayTimeout | go test |
|  | github.com/go-chi/chi/v5 | middleware/throttle_test.go:144 | middleware/throttle_test.go::TestThrottleMaximum | go test |
|  | github.com/go-chi/chi/v5 | middleware/throttle_test.go:202 | middleware/throttle_test.go::TestThrottleRetryAfter | go test |
|  | github.com/go-chi/chi/v5 | middleware/throttle_test.go:264 | middleware/throttle_test.go::TestThrottleRetryAfterRounding | go test |
|  | github.com/go-chi/chi/v5 | middleware/throttle_test.go:291 | middleware/throttle_test.go::TestThrottleCustomStatusCode | go test |
| benchmark | github.com/go-chi/chi/v5 | middleware/throttle_test.go:342 | middleware/throttle_test.go::BenchmarkThrottle | go test |
|  | github.com/go-chi/chi/v5 | middleware/url_format_test.go:11 | middleware/url_format_test.go::TestURLFormat | go test |
|  | github.com/go-chi/chi/v5 | middleware/url_format_test.go:52 | middleware/url_format_test.go::TestURLFormatInSubRouter | go test |
|  | github.com/go-chi/chi/v5 | middleware/value_test.go:11 | middleware/value_test.go::TestWithValue | go test |
|  | github.com/go-chi/chi/v5 | middleware/wrap_writer_readfrom_test.go:15 | middleware/wrap_writer_readfrom_test.go::TestWrapResponseWriterReadFromStatus | go test |
|  | github.com/go-chi/chi/v5 | middleware/wrap_writer_test.go:25 | middleware/wrap_writer_test.go::TestWrapResponseWriterStatusWhenFlushed | go test |
|  | github.com/go-chi/chi/v5 | middleware/wrap_writer_test.go:116 | middleware/wrap_writer_test.go::TestBasicWritesTeesWritesWithoutDiscard | go test |
|  | github.com/go-chi/chi/v5 | middleware/wrap_writer_test.go:136 | middleware/wrap_writer_test.go::TestBasicWriterDiscardsWritesToOriginalResponseWriter | go test |
|  | github.com/go-chi/chi/v5 | middleware/wrap_writer_test.go:181 | middleware/wrap_writer_test.go::TestHttpFancyWriterReadFromByteCountWithTee | go test |
|  | github.com/go-chi/chi/v5 | middleware/wrap_writer_test.go:204 | middleware/wrap_writer_test.go::TestHttpFancyWriterReadFromHonorsDiscard | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:16 | mux_test.go::TestMuxBasic | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:208 | mux_test.go::TestMuxMounts | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:245 | mux_test.go::TestMuxPlain | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:266 | mux_test.go::TestMuxEmptyRoutes | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:285 | mux_test.go::TestMuxTrailingSlash | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:316 | mux_test.go::TestMuxNestedNotFound | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:394 | mux_test.go::TestMethodNotAllowed | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:435 | mux_test.go::TestMuxNestedMethodNotAllowed | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:501 | mux_test.go::TestMuxComplicatedNotFound | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:593 | mux_test.go::TestMuxWith | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:646 | mux_test.go::TestMuxHandlePatternValidation | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:738 | mux_test.go::TestRouterFromMuxWith | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:758 | mux_test.go::TestMuxMiddlewareStack | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:833 | mux_test.go::TestMuxRouteGroups | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:889 | mux_test.go::TestMuxBig | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1100 | mux_test.go::TestMuxSubroutesBasic | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1181 | mux_test.go::TestMuxSubroutes | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1296 | mux_test.go::TestSingleHandler | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1340 | mux_test.go::TestServeHTTPExistingContext | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1396 | mux_test.go::TestNestedGroups | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1452 | mux_test.go::TestMiddlewarePanicOnLateUse | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1474 | mux_test.go::TestMountingExistingPath | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1489 | mux_test.go::TestMountingSimilarPattern | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1522 | mux_test.go::TestMountingSelf | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1553 | mux_test.go::TestMuxEmptyParams | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1573 | mux_test.go::TestMuxMissingParams | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1595 | mux_test.go::TestMuxWildcardRoute | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1608 | mux_test.go::TestMuxWildcardRouteCheckTwo | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1621 | mux_test.go::TestMuxRegexp | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1637 | mux_test.go::TestMuxRegexp2 | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1653 | mux_test.go::TestMuxRegexp3 | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1694 | mux_test.go::TestMuxSubrouterWildcardParam | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1726 | mux_test.go::TestMuxContextIsThreadSafe | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1762 | mux_test.go::TestEscapedURLParams | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1802 | mux_test.go::TestCustomHTTPMethod | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1848 | mux_test.go::TestQueryHTTPMethod | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1899 | mux_test.go::TestMuxMatch | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1937 | mux_test.go::TestMuxMatch_HasBasePath | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1952 | mux_test.go::TestMuxMatch_DoesNotHaveBasePath | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:1963 | mux_test.go::TestMuxFind | go test |
|  | github.com/go-chi/chi/v5 | mux_test.go:2047 | mux_test.go::TestServerBaseContext | go test |
| benchmark | github.com/go-chi/chi/v5 | mux_test.go:2113 | mux_test.go::BenchmarkMux | go test |
|  | github.com/go-chi/chi/v5 | path_value_test.go:10 | path_value_test.go::TestPathValue | go test |
|  | github.com/go-chi/chi/v5 | pattern_test.go:9 | pattern_test.go::TestPattern | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:12 | tree_test.go::TestTree | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:156 | tree_test.go::TestTreeMoar | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:272 | tree_test.go::TestTreeRegexp | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:338 | tree_test.go::TestTreeRegexpRecursive | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:389 | tree_test.go::TestTreeRegexMatchWholeParam | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:419 | tree_test.go::TestTreeFindPattern | go test |
| benchmark | github.com/go-chi/chi/v5 | tree_test.go:489 | tree_test.go::BenchmarkTreeGet | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:512 | tree_test.go::TestWalker | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:525 | tree_test.go::TestWalkInlineMiddlewaresAcrossSubrouter | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:582 | tree_test.go::TestWalkRouteWithHandlerAndSubrouter | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:614 | tree_test.go::TestRoutesHidesMountStub | go test |
|  | github.com/go-chi/chi/v5 | tree_test.go:663 | tree_test.go::TestWalkMiddlewaresAcrossGroupAndRoute | go test |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| 301 redirect from /files to /files/ | github.com/go-chi/chi/v5 | GET | /files/* | _examples/fileserver/main.go:54 | _examples/fileserver/main.go:59 |
| 301 redirect from / to /pprof/ | github.com/go-chi/chi/v5 | * | /pprof/* | middleware/profiler.go:27 | middleware/profiler.go:33 |
| 301 redirect from /pprof to /pprof/ | github.com/go-chi/chi/v5 | * | /pprof/* | middleware/profiler.go:30 | middleware/profiler.go:33 |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github.actions | actions/setup-go installing matrix Go version | .github/workflows/ci.yml:30 |
| github.actions | actions/checkout cloning repository under GOPATH/src/github.com/<repository> | .github/workflows/ci.yml:36 |
| Go module proxy | go get -d -t ./... fetching module dependencies in CI (no-op for zero-dependency root module) | .github/workflows/ci.yml:41 |
| npm registry | npx docsify-cli serve ./docs fetching docsify-cli if not cached | Makefile:22 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| memory/rest-example/articles | in-memory Go slice fixture seeded with five Article records | _examples/rest/main.go:455 | entità | _examples/rest/main.go::dbNewArticle, _examples/rest/main.go::dbUpdateArticle, _examples/rest/main.go::dbRemoveArticle | _examples/rest/main.go::ListArticles, _examples/rest/main.go::SearchArticles, _examples/rest/main.go::dbGetArticle, _examples/rest/main.go::dbGetArticleBySlug, _examples/rest/main.go::dbUpdateArticle, _examples/rest/main.go::dbRemoveArticle | `{"writes": ["_examples/rest/main.go::CreateArticle", "_examples/rest/main.go::UpdateArticle", "_examples/rest/main.go::DeleteArticle"], "reads": ["_examples/rest/main.go::ArticleCtx", "_examples/rest/main.go::GetArticle"]}` |
| memory/rest-example/users | read-only in-memory Go slice fixture seeded with two User records | _examples/rest/main.go:464 | entità |  | _examples/rest/main.go::dbGetUser | `{"reads": ["_examples/rest/main.go::NewArticleResponse"]}` |
| memory/chi/methodMap | package-level HTTP method bitmask lookup maps extended by RegisterMethod | tree.go:42, tree.go:55 | entità | tree.go::RegisterMethod | mux.go::Method, mux.go::Find, mux.go::routeHTTP, mux.go::methodNotAllowedHandler, tree.go::RegisterMethod, tree.go::setEndpoint, tree.go::routes | `{"writes": ["_examples/custom-method/main.go::init"]}` |
| files/_examples/fileserver/data | static files directory served under /files by http.FileServer | _examples/fileserver/main.go:40, _examples/fileserver/data/notes.txt | filesystem |  | _examples/fileserver/main.go::FileServer |  |
| files/_examples/rest/routes | generated docgen route documentation snapshots (routes.json and routes.md); generated via stdout redirection from -routes | _examples/rest/routes.json, _examples/rest/routes.md, _examples/rest/main.go:104 | filesystem |  |  |  |
| files/testdata | self-signed test TLS certificate and key directory used by TestWrapWriterHTTP2 (files not opened) | middleware/middleware_test.go:22 | filesystem |  | middleware/middleware_test.go::TestWrapWriterHTTP2 |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| environment variable set in CI workflow and referenced in CONTRIBUTING.md | .github/workflows/ci.yml:15, CONTRIBUTING.md:10 | GOPATH | .github/workflows/ci.yml:19, .github/workflows/ci.yml:38 |  |
| CLI boolean flag in rest-example printing docgen Markdown route docs instead of starting the server | _examples/rest/main.go:53 | -routes | _examples/rest/main.go:102 | no |
| Go build tag excluding middleware.Profiler on TinyGo builds | middleware/profiler.go:1 | !tinygo |  |  |
| exported mutable package variable naming the incoming request ID header | middleware/request_id.go:25 | RequestIDHeader | middleware/request_id.go:70 | X-Request-Id |
| exported mutable package variable holding the middleware used by Logger | middleware/logger.go:20, middleware/logger.go:177 | DefaultLogger | middleware/logger.go:40 |  |

## 14. Commands the project declares

| kind | unit | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | in_daodan | note | from_docs | port | surface | port_in | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/go-chi/chi/v5 |  | . | make, test | ci | dichiarato | .github/workflows/ci.yml:42 | make test | Runs the root router and middleware test suites with the race detector across Go 1.24.x-1.27.x on Ubuntu and Windows in CI. | go test | unit | `[{"root": ".", "argv": ["go", "get", "-d", "-t", "./..."], "declared_in": ".github/workflows/ci.yml:41"}]` | `{"env": [{"name": "GOPATH", "at": ".github/workflows/ci.yml:15"}], "tools": [{"name": "go", "at": ".github/workflows/ci.yml:30"}, {"name": "make", "at": ".github/workflows/ci.yml:42"}]}` | not measured |  |  |  |  |  |  |
| tests | github.com/go-chi/chi/v5 |  | . | make, test | project | dichiarato | Makefile:9 | test: | Clears the Go test cache and runs test-router and test-middleware. | go test | unit |  | `{"tools": [{"name": "make", "at": "Makefile:9"}, {"name": "go", "at": "Makefile:10"}]}` | not measured |  |  |  |  |  |  |
| tests | github.com/go-chi/chi/v5 | Makefile | . | go, test, -race, -v, . | project | dichiarato | Makefile:14 | go test -race -v . | Runs the root chi router package tests with race detection. | go test | unit |  | `{"tools": [{"name": "go", "at": "Makefile:14"}]}` | not measured |  |  |  |  |  |  |
| tests | github.com/go-chi/chi/v5 | Makefile | . | go, test, -race, -v, ./middleware | project | dichiarato | Makefile:18 | go test -race -v ./middleware | Runs the middleware subpackage tests (including an HTTP/2 TLS listener on :7072 using testdata/ certificates) with race detection. | go test | unit |  | `{"tools": [{"name": "go", "at": "Makefile:18"}]}` | not measured | TestWrapWriterHTTP2 binds :7072 over TLS using testdata/ (middleware/middleware_test.go:113,117). |  |  |  |  |  |
| prepares | github.com/go-chi/chi/v5 |  | . | go, get, -d, -t, ./... | ci | dichiarato | .github/workflows/ci.yml:41 | go get -d -t ./... | Downloads Go module dependencies for root packages before running tests in CI. |  |  |  | `{"env": [{"name": "GOPATH", "at": ".github/workflows/ci.yml:15"}], "tools": [{"name": "go", "at": ".github/workflows/ci.yml:30"}]}` | not measured | Root go.mod has zero external dependencies; _examples/README.md:20 also documents go get -v -d -u ./... for fetching example dependencies. |  |  |  |  |  |
| prepares | github.com/go-chi/chi/v5 | Makefile | . | go, clean, -testcache | project | dichiarato | Makefile:10 | go clean -testcache | Clears cached Go test results before running make test. |  |  |  | `{"tools": [{"name": "go", "at": "Makefile:10"}]}` | not measured |  |  |  |  |  |  |
| prepares | rest-example |  | _examples/rest | go, run, ., -routes | project | dichiarato | _examples/rest/main.go:5 | go run . -routes | Prints docgen Markdown route documentation for the REST example to stdout. |  |  |  | `{"tools": [{"name": "go", "at": "_examples/rest/go.mod:3"}]}` | not measured | Output must be redirected manually to update _examples/rest/routes.md; docgen.JSONRoutesDoc for routes.json is commented out at _examples/rest/main.go:103. | yes |  |  |  |  |
| starts | github.com/go-chi/chi/v5 |  | . | make, docs | project | dichiarato | Makefile:21 | docs: | Invokes the Makefile docs target to serve documentation with docsify-cli. |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:21"}, {"name": "npx", "at": "Makefile:22"}]}` | not measured | Targets ./docs, which does not exist at this commit. |  |  | web |  |  |
| starts | github.com/go-chi/chi/v5 | Makefile | . | npx, docsify-cli, serve, ./docs | project | dichiarato | Makefile:22 | npx docsify-cli serve ./docs | Serves ./docs using docsify-cli. |  |  |  | `{"tools": [{"name": "npx", "at": "Makefile:22"}]}` | not measured | ./docs does not exist at this commit and no Node/npm version or manifest is declared. |  |  | web |  |  |
| starts | github.com/go-chi/chi/v5 |  | _examples/fileserver | go, run, main.go | project | dichiarato | _examples/fileserver/main.go:5 | go run main.go | Starts the static file server example on port 3333 serving ./data under /files. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured |  | yes | 3333 | web | _examples/fileserver/main.go:43 |  |
| starts | github.com/go-chi/chi/v5 |  | _examples/hello-world | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Starts the hello-world example HTTP server on port 3333. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured |  | yes | 3333 | web | _examples/hello-world/main.go:20 | yes |
| starts | github.com/go-chi/chi/v5 |  | _examples/custom-handler | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Starts the custom-handler example HTTP server on port 3333. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured |  | yes | 3333 | web | _examples/custom-handler/main.go:23 | yes |
| starts | github.com/go-chi/chi/v5 |  | _examples/custom-method | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Starts the custom-method example HTTP server on port 3333. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured |  | yes | 3333 | web | _examples/custom-method/main.go:32 | yes |
| starts | github.com/go-chi/chi/v5 |  | _examples/graceful | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Starts the graceful-shutdown example HTTP server on 0.0.0.0:3333. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured |  | yes | 3333 | web | _examples/graceful/main.go:19 | yes |
| starts | github.com/go-chi/chi/v5 |  | _examples/limits | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Starts the timeout and throttle limits example HTTP server on port 3333. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured |  | yes | 3333 | web | _examples/limits/main.go:91 | yes |
| starts | github.com/go-chi/chi/v5 |  | _examples/pathvalue | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Starts the PathValue example HTTP server on port 3333. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured |  | yes | 3333 | web | _examples/pathvalue/main.go:16 | yes |
| starts | github.com/go-chi/chi/v5 |  | _examples/todos-resource | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Starts the todos-resource example HTTP server on port 3333. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured |  | yes | 3333 | web | _examples/todos-resource/main.go:29 | yes |
| starts | github.com/go-chi/chi/v5 |  | _examples/router-walk | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Runs the router-walk CLI example to print registered routes via chi.Walk and exit. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:5"}]}` | not measured | Command-line utility that listens on no port. | yes |  |  |  | yes |
| starts | rest-example |  | _examples/rest | go, run, main.go | project | dichiarato | _examples/rest/main.go:9 | go run main.go | Starts the nested rest-example HTTP API server on port 3333. |  |  |  | `{"tools": [{"name": "go", "at": "_examples/rest/go.mod:3"}]}` | not measured | _examples/README.md:22 also documents go run *.go. | yes | 3333 | web | _examples/rest/main.go:111 |  |
| starts | versions |  | _examples/versions | go, run, *.go | project | dichiarato | _examples/README.md:22 | go run *.go | Starts the nested versions example HTTP API server on port 3333. |  |  |  | `{"tools": [{"name": "go", "at": "_examples/versions/go.mod:3"}]}` | not measured | _examples/versions/main.go:14-17 imports github.com/go-chi/chi/v5/_examples/versions/... instead of the local module name versions from _examples/versions/go.mod:1. | yes | 3333 | web | _examples/versions/main.go:48 | yes |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | port | port_in | surface | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | rest-example | _examples/rest | dlv, debug, . | proposal | proposto | Starts the rest-example HTTP server under the Delve debugger. | Delve (dlv debug) is the documented Go debugging convention for a runnable main package; rest-example declares no debug configuration. | 3333 | _examples/rest/main.go:111 | web | `{"tools": [{"name": "go", "at": "_examples/rest/go.mod:3"}, {"name": "dlv", "at": "_examples/rest/go.mod:3"}]}` | _examples/rest/main.go:55, _examples/rest/main.go:111, _examples/rest/go.mod:1 | dlv is not listed in go.mod and must be installed separately. | not measured |
| debug | versions | _examples/versions | dlv, debug, . | proposal | proposto | Starts the versions example HTTP server under the Delve debugger. | Delve (dlv debug) is the documented Go debugging convention for a runnable main package; versions declares no debug configuration. | 3333 | _examples/versions/main.go:48 | web | `{"tools": [{"name": "go", "at": "_examples/versions/go.mod:3"}, {"name": "dlv", "at": "_examples/versions/go.mod:3"}]}` | _examples/versions/main.go:22, _examples/versions/main.go:48, _examples/versions/go.mod:1 | dlv must be installed separately, and _examples/versions/main.go:14-17 imports github.com/go-chi/chi/v5/_examples/versions/... rather than module versions. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GOPATH | Workspace directory set in CI to place the checkout under src/github.com/<repository> before running go get and make test. | no | github.com/go-chi/chi/v5 | tests, prepares | .github/workflows/ci.yml:19, .github/workflows/ci.yml:38 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:15", "how": "reference"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation and repository files (README.md, CHANGELOG.md, CONTRIBUTING.md, LICENSE, SECURITY.md, .gitignore) and _examples/README.md and _examples/chi.svg have no node of their own. | Documentation, licence, logo asset and git settings. |
| Nested example modules _examples/rest and _examples/versions have no arrow to Core router or Middleware library in this checkout. | Their go.mod files pin published releases github.com/go-chi/chi/v5 v5.2.4 and v5.1.0 with no replace directive, so Go builds them against the published module proxy copy rather than the local root package. |
| The Go module proxy and npm registry are not external nodes. | go get -d -t ./... in CI and npx docsify-cli in Makefile:22 rely on tool defaults; no file of the project names a registry host. |
| Makefile:22 (docs target: npx docsify-cli serve ./docs) has no flow or docs node. | The ./docs directory does not exist at this commit and no Node/npm manifest is present. |
| REST example: generated route docs (_examples/rest/routes.json and routes.md) are not written directly to disk by Go code. | _examples/rest/main.go:104 prints MarkdownRoutesDoc to stdout (with JSONRoutesDoc commented out at line 103); writing the files requires manual shell redirection. |
| Test TLS certificates under testdata/ were not opened. | The directory contains .pem certificate and key files used by TestWrapWriterHTTP2; only the test code referencing testdataDir was read. |
| None of the ten root-module examples under _examples/ or the two nested modules are compiled or tested by CI. | Makefile:10 runs tests only on . and ./middleware, and Go's ./... pattern skips directories whose names start with an underscore. |
| Versioned API example's internal imports do not match its declared module path. | _examples/versions/go.mod:1 declares module versions, whereas _examples/versions/main.go:14-17 and presenter/v1..v3/article.go import github.com/go-chi/chi/v5/_examples/versions/... |

### Of the graph

| what | class |
| --- | --- |
| the root module github.com/go-chi/chi/v5 has zero external dependencies and no go.sum; nested modules _examples/rest and _examples/versions require published releases v5.2.4 and v5.1.0 without replace directives, so module_edges is empty | nested_module_published_dep |
| _examples/versions/go.mod:1 declares module versions, yet _examples/versions/main.go:14-17 and presenter/v1..v3/article.go import github.com/go-chi/chi/v5/_examples/versions/..., which does not resolve to the local module path | import_path_mismatch |
| the ten root-module examples under _examples/ are skipped by Go's ./... pattern because their parent folder begins with an underscore; make test and CI only test . and ./middleware | skipped_by_pattern |
| Makefile:22 (docs target) invokes npx docsify-cli serve ./docs, but ./docs does not exist at this commit and no package.json or Node version is declared | missing_file |
| subrouter prefixes via r.Route and r.Mount separate prefix declarations from leaf route registrations across multiple lines or files (_examples/rest, _examples/versions, _examples/todos-resource, _examples/router-walk, _examples/fileserver) | prefix_elsewhere |
| none of the 68 declared routes have an HTTP client caller in the repository; only 3 server-side 301 redirects exist in _examples/fileserver and middleware/profiler.go | no_caller_in_repository |
| zero external runtime services or databases are called by any Go code; external_calls lists only CI GitHub Actions steps, go get and the Makefile npx invocation | note |
| _examples/rest/routes.json and _examples/rest/routes.md are generated docgen outputs; _examples/rest/main.go:104 prints Markdown to stdout (with JSONRoutesDoc commented out at line 103) rather than writing files directly | generated_file |
| _examples/versions/data/errors.go::PresentError has no caller in _examples/versions/main.go, and presenter/v2/article.go:24 and presenter/v3/article.go:27 format URLs (/v2?id=, /v3/?id=) that do not match the registered /v{2,3}/articles/{articleID} routes | no_caller_in_repository |
| _examples/todos-resource/todos.go:18 and _examples/todos-resource/users.go:18 bind PUT / to rs.Delete | note |
| _examples/logging/main.go is an empty stub redirecting readers to github.com/go-chi/httplog | note |
| testdata/ holds self-signed test TLS certificate and key files read by middleware/middleware_test.go:117; they were not opened | secret_in_source |
| middleware/basic_auth_test.go:12, 34 and 39 hold hardcoded Basic Auth test credentials; their values were not copied | secret_in_source |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/go-chi/chi/v5 | the root module github.com/go-chi/chi/v5 is a library and is not started directly | only the standalone demo programs under _examples/ define func main(); the root chi and middleware packages are imported by host Go applications | not_started |
|  | no whole-system start exists | chi is a router library whose runnable example servers are independent demos that all bind port 3333 and cannot run together | not_started |
| github.com/go-chi/chi/v5 | no debug command is declared for the root module or its _examples/ demos | the root module is a library (no .vscode/launch.json or dlv command exists); individual demos or tests would need dlv debug or dlv test manually | no_debug |
| rest-example | rest-example has no test files | _examples/rest contains no *_test.go files | no_tests |
| versions | versions has no test files | _examples/versions contains no *_test.go files | no_tests |
| github.com/go-chi/chi/v5 | port of make docs / npx docsify-cli serve ./docs (Makefile:22) | Makefile:22 passes no --port flag, leaving the port to docsify-cli's default | port_not_declared |
| github.com/go-chi/chi/v5 | Makefile:2 (all banner target) and CONTRIBUTING.md:22 (goimports -w . formatter) | informational echo target and code formatting command: none of the five kinds | other_kind |
| github.com/go-chi/chi/v5 | hardcoded Basic Auth test credentials at middleware/basic_auth_test.go:12, 34 and 39, and committed self-signed test TLS certificate and key under testdata/ read at middleware/middleware_test.go:117 | test fixtures committed in the repository; credential values and .pem files were not opened or copied | secret_in_source |
|  | the system has no login flow or user accounts | middleware.BasicAuth is an unmounted library middleware, _examples/rest AdminOnly checks an unset acl.admin context key, and _examples/versions only checks a ?auth= query parameter stub | no_login |
| github.com/go-chi/chi/v5 | whether make docs (Makefile:22: npx docsify-cli serve ./docs) can run | the ./docs folder does not exist at this commit and no package.json or Node version is declared | not_established |
| github.com/go-chi/chi/v5 | no CI or Makefile target compiles or verifies any _examples/ program | Makefile:10 tests only . and ./middleware, and Go's ./... pattern skips underscore-prefixed _examples/ | not_established |
| versions | whether _examples/versions compiles cleanly under Go module mode | _examples/versions/go.mod:1 declares module versions with github.com/go-chi/chi/v5 v5.1.0 and no replace directive, while _examples/versions/main.go:14-17 imports github.com/go-chi/chi/v5/_examples/versions/... | not_established |
| github.com/go-chi/chi/v5 | _examples/logging/main.go starts nothing | its main() body is empty and only points readers to external github.com/go-chi/httplog | not_established |
