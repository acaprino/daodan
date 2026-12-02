# Gin (`gin`)

Written by `python tests/references/case_pages.py` from the references in `examples/gin/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/gin-gonic/gin |
| commit | eb4d4b52e5a0cf794e915ac2a62f0b0e3c631fa8 |
| licence | MIT |
| why | Gin is a single-module Go HTTP web framework library (router, context, middleware, binding, rendering, JSON codecs chosen by build tags) whose examples live in another repository, so the case proves a library with zero starts, a Makefile-driven CI test matrix over build tags, and GoReleaser, CodeQL, Trivy and Dependabot automation. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 36 |
| flows | 17 |
| flow steps | 76 |
| modules | 1 |
| entry points | 61 |
| routes joined to callers | 0 |
| external calls | 9 |
| stores | 8 |
| declared commands | 6 |
| proposed commands | 0 |
| environment variables | 10 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gin | altro |  |  |  | The Gin HTTP web framework for Go (module github.com/gin-gonic/gin, v1.12.0): router, request context, middleware, request binding, response rendering, tests and the repository's CI and release automation. | . | `[{"at": "go.mod:1", "has": "module github.com/gin-gonic/gin"}, {"at": "version.go:8", "has": "v1.12.0"}]` |  |  |  |  |  |
| Core framework | funzionalità |  | Gin |  | The root package gin: the Engine, router groups, the radix route tree, the request Context, the response writer, run modes and debug output. | gin.go, routergroup.go, tree.go, path.go, fs.go, context.go, context_appengine.go, response_writer.go, errors.go, utils.go, deprecated.go, mode.go, debug.go, version.go, doc.go, test_helpers.go | `[{"at": "doc.go:2", "has": "Package gin implements a HTTP web framework"}]` |  |  |  |  |  |
| Engine | servizio o API |  | Core framework |  | The http.Handler of the framework: holds the per-method route trees, dispatches each request to its handler chain, answers 404 and 405, loads HTML templates, and runs an HTTP, HTTPS, QUIC, unix-socket or fd server. | gin.go | `[{"at": "gin.go:691", "has": "func (engine *Engine) ServeHTTP"}, {"at": "gin.go:566", "has": "func (engine *Engine) Run"}]` |  |  |  |  |  |
| Router groups | funzionalità |  | Core framework |  | Route declaration API (GET, POST, Handle, Any, Match, Group, Use) and the static file and directory handlers. | routergroup.go, fs.go | `[{"at": "routergroup.go:110", "has": "func (group *RouterGroup) handle"}, {"at": "routergroup.go:232", "has": "func (group *RouterGroup) Static"}]` |  |  |  |  |  |
| Route tree | funzionalità |  | Core framework |  | Radix tree per HTTP method that stores route patterns with :param and *catch-all segments, and path cleaning. | tree.go, path.go | `[{"at": "tree.go:135", "has": "func (n *node) addRoute"}, {"at": "tree.go:418", "has": "func (n *node) getValue"}]` |  |  |  |  |  |
| Request context | funzionalità |  | Core framework |  | Per-request Context: runs the handler chain, holds keys and errors, reads parameters, forms and files, resolves the client IP, binds the request and writes the response through the renderers. | context.go, context_appengine.go, response_writer.go, errors.go, utils.go, deprecated.go | `[{"at": "context.go:197", "has": "func (c *Context) Next()"}, {"at": "context.go:997", "has": "func (c *Context) ClientIP()"}]` |  |  |  |  |  |
| Mode and debug output | funzionalità |  | Core framework |  | Run mode (debug, release, test) read from GIN_MODE, and the debug printing of routes, templates and warnings. | mode.go, debug.go | `[{"at": "mode.go:53", "has": "mode := os.Getenv(EnvGinMode)"}, {"at": "debug.go:32", "has": "func debugPrintRoute"}]` |  |  |  |  |  |
| Middleware | funzionalità |  | Gin |  | Built-in handler middleware shipped with the framework: request logger, panic recovery and HTTP Basic auth. | logger.go, recovery.go, auth.go | `[{"at": "gin.go:253", "has": "engine.Use(Logger(), Recovery())"}]` |  |  |  |  |  |
| Request logger | funzionalità |  | Middleware |  | Logger middleware that writes one formatted line per request (time, status, latency, client IP, method, path) to gin.DefaultWriter. | logger.go | `[{"at": "logger.go:224", "has": "func Logger() HandlerFunc"}]` |  |  |  |  |  |
| Panic recovery | funzionalità |  | Middleware |  | Recovery middleware that recovers a panic in the handler chain, logs the stack and answers 500. | recovery.go | `[{"at": "recovery.go:35", "has": "func Recovery() HandlerFunc"}]` |  |  |  |  |  |
| HTTP Basic authentication | autenticazione |  | Middleware |  | BasicAuth middleware that checks the Authorization (or Proxy-Authorization) header against a map of accounts given by the host program. | auth.go | `[{"at": "auth.go:72", "has": "func BasicAuth(accounts Accounts) HandlerFunc"}]` |  |  |  |  |  |
| Request binding | funzionalità |  | Gin |  | Package binding: decodes query, form, multipart, header, URI, JSON, XML, YAML, TOML, MsgPack, ProtoBuf and BSON into Go structs and validates them with go-playground/validator. | binding | `[{"at": "binding/binding.go:95", "has": "func Default(method, contentType string) Binding"}, {"at": "binding/default_validator.go:95", "has": "validator.New()"}]` |  |  |  |  |  |
| Response rendering | funzionalità |  | Gin |  | Package render: writes JSON variants, XML, YAML, TOML, MsgPack, ProtoBuf, BSON, PDF, HTML templates, text, redirects, readers and raw data to the response writer. | render | `[{"at": "render/json.go:67", "has": "func WriteJSON"}]` |  |  |  |  |  |
| JSON codec | funzionalità |  | Gin |  | Package codec/json: the JSON API used by binding and rendering, chosen at build time among encoding/json, jsoniter, go-json and sonic. | codec/json | `[{"at": "codec/json/api.go:10", "has": "var API Core"}, {"at": "codec/json/json.go:5", "has": "//go:build !jsoniter && !go_json"}]` |  |  |  |  |  |
| Internal helpers | funzionalità |  | Gin |  | Internal packages: zero-copy string and byte conversion, and a file system wrapper for templates. | internal | `[{"at": "internal/bytesconv/bytesconv.go:5", "has": "package bytesconv"}]` |  |  |  |  |  |
| Default engine singleton | funzionalità |  | Gin |  | Package ginS: package-level functions over one lazily created gin.Default() engine. | ginS | `[{"at": "ginS/gins.go:16", "has": "return gin.Default()"}, {"at": "ginS/gins.go:141", "has": "func Run(addr ...string)"}]` |  |  |  |  |  |
| Test suite | altro |  | Gin |  | Go unit, integration and benchmark tests of every package (646 test functions), run with go test. | auth_test.go, benchmarks_test.go, binding/binding_msgpack_test.go, binding/binding_test.go, binding/default_validator_benchmark_test.go, binding/default_validator_test.go, binding/form_mapping_benchmark_test.go, binding/form_mapping_test.go, binding/json_test.go, binding/msgpack_test.go, binding/multipart_form_mapping_test.go, binding/toml_test.go, binding/validate_test.go, binding/xml_test.go, binding/yaml_test.go, context_file_test.go, context_test.go, debug_test.go, deprecated_test.go, errors_test.go, fs_test.go, ginS/gins_test.go, gin_integration_test.go, gin_test.go, githubapi_test.go, internal/bytesconv/bytesconv_test.go, internal/fs/fs_test.go, logger_test.go, middleware_test.go, mode_test.go, path_test.go, recovery_test.go, render/reader_test.go, render/render_msgpack_test.go, render/render_test.go, response_writer_test.go, routergroup_test.go, routes_test.go, tree_test.go, utils_test.go, testdata | `[{"at": "gin_integration_test.go:67", "has": "func TestRunEmpty"}, {"at": "benchmarks_test.go:14", "has": "func BenchmarkOneRoute"}]` |  |  |  |  |  |
| Test fixtures | filesystem |  | Test suite |  | Files the tests read: a self-signed TLS certificate and key, HTML templates, a protobuf message and a text file. | testdata | `[{"at": "gin_integration_test.go:163", "has": "./testdata/certificate/cert.pem"}, {"at": "context_file_test.go:14", "has": "testdata/test_file.txt"}]` |  |  |  |  |  |
| Build and CI automation | altro |  | Gin |  | Makefile targets, GitHub Actions workflows, lint, coverage, release and dependency-update settings. | .github, Makefile, .golangci.yml, .goreleaser.yaml, codecov.yml | `[{"at": "Makefile:12", "has": "test:"}, {"at": ".github/workflows/gin.yml:1", "has": "name: Run Tests"}]` |  |  |  |  |  |
| Makefile | altro |  | Build and CI automation |  | Make targets test, fmt, fmt-check, vet, lint, misspell, misspell-check, tools and help. | Makefile | `[{"at": "Makefile:12", "has": "test:"}, {"at": "Makefile:54", "has": "vet:"}]` |  |  |  |  |  |
| Test workflow | altro |  | Build and CI automation | Github Actions | Run Tests workflow: golangci-lint, then make test over Ubuntu and macOS, Go 1.26 and 1.27 and five TESTTAGS values, with coverage uploaded to Codecov. | .github/workflows/gin.yml, .golangci.yml, codecov.yml | `[{"at": ".github/workflows/gin.yml:81", "has": "make test"}, {"at": ".github/workflows/gin.yml:27", "has": "golangci-lint-action"}]` |  |  |  |  |  |
| Release workflow | altro |  | Build and CI automation | Github Actions | Goreleaser workflow on any tag: publishes a GitHub release with a grouped changelog (no binaries) and asks the Go module proxy to reindex. | .github/workflows/goreleaser.yml, .goreleaser.yaml | `[{"at": ".github/workflows/goreleaser.yml:24", "has": "goreleaser/goreleaser-action"}, {"at": ".goreleaser.yaml:7", "has": "skip: true"}]` |  |  |  |  |  |
| Security scan workflows | altro |  | Build and CI automation | Github Actions | CodeQL analysis of the Go code and Trivy file-system vulnerability scan, on push, pull request and schedule. | .github/workflows/codeql.yml, .github/workflows/trivy-scan.yml | `[{"at": ".github/workflows/codeql.yml:49", "has": "github/codeql-action/analyze"}, {"at": ".github/workflows/trivy-scan.yml:30", "has": "aquasecurity/trivy-action"}]` |  |  |  |  |  |
| Dependency update settings | altro |  | Build and CI automation |  | Dependabot configuration: daily updates of Go modules and grouped GitHub Actions. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: gomod"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | A person who works on Gin: runs the Makefile targets, pushes changes and tags releases. |  | `[{"at": "Makefile:12", "has": "test:"}]` | Makefile:12, README.md:98 |  |  |  |  |
| API consumer | attore | external |  |  | An HTTP client that sends requests to a server built with Gin. |  | `[{"at": "gin.go:691", "has": "func (engine *Engine) ServeHTTP"}]` | gin.go:691 |  |  |  |  |
| Host application | applicazione | external |  |  | The Go program that imports Gin, declares routes and handlers and starts the server; outside this repository (the examples moved to gin-gonic/examples). |  | `[{"at": "README.md:74", "has": "r := gin.Default()"}, {"at": "examples/README.md:3", "has": "moved as standalone repository"}]` | README.md:74, gin.go:250 | piattaforma di integrazione | program that embeds the framework and supplies the handlers | in-process Go API calls and handler callbacks |  |
| Application files on disk | filesystem | external |  |  | Files and folders the host program names: static directories, HTML templates, upload destinations and the unix socket. |  | `[{"at": "context.go:760", "has": "os.Create(dst)"}, {"at": "gin.go:298", "has": "ParseGlob(pattern)"}]` | context.go:760, routergroup.go:233, gin.go:298, gin.go:618 |  |  |  |  |
| Cloudflare | servizio o API | external |  |  | CDN in front of the server whose CF-Connecting-IP header the Engine can be told to trust. |  | `[{"at": "gin.go:92", "has": "PlatformCloudflare = \"CF-Connecting-IP\""}]` | gin.go:92 | provider | CDN in front of the server that reports the client IP | trusted request header CF-Connecting-IP | cloudflare |
| Google App Engine | servizio o API | external |  |  | Hosting platform whose X-Appengine-Remote-Addr header the Engine can be told to trust (default with the appengine build tag). |  | `[{"at": "gin.go:89", "has": "PlatformGoogleAppEngine = \"X-Appengine-Remote-Addr\""}]` | gin.go:89, context_appengine.go:10 | provider | hosting platform that reports the client IP | trusted request header X-Appengine-Remote-Addr | gcp.appengine |
| Flyio | servizio o API | external |  |  | Fly.io hosting platform whose Fly-Client-IP header the Engine can be told to trust. |  | `[{"at": "gin.go:94", "has": "PlatformFlyIO = \"Fly-Client-IP\""}]` | gin.go:94 | provider | hosting platform that reports the client IP | trusted request header Fly-Client-IP | flyio |
| GitHub | servizio o API | external |  |  | The source repository: pushes, pull requests and tags start the workflows; it receives releases, scan results and dependency pull requests. |  | `[{"at": ".goreleaser.yaml:23", "has": "use: github"}]` | .github/workflows/goreleaser.yml:24, .goreleaser.yaml:23, .github/workflows/trivy-scan.yml:41 | provider | source repository, releases and code-scanning results | repository events, release API and SARIF upload | github |
| Github Actions | servizio o API | external |  |  | CI runner of the test, release and security workflows. |  | `[{"at": ".github/workflows/gin.yml:54", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/gin.yml:54, .github/workflows/goreleaser.yml:13 | provider | continuous integration runner | workflow YAML run on repository events and schedules | github.actions |
| Codecov | servizio o API | external |  |  | Coverage service that receives the coverage profile of every CI test job. |  | `[{"at": ".github/workflows/gin.yml:84", "has": "codecov/codecov-action"}]` | .github/workflows/gin.yml:84, codecov.yml:1 | provider | test coverage reporting | upload action with OIDC from CI | codecov |
| Dependabot | servizio o API | external |  |  | GitHub's dependency bot that opens update pull requests for Go modules and Actions. |  | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: gomod"}]` | .github/dependabot.yml:1 | provider | automated dependency updates | repository configuration file read by the bot | dependabot |
| Go module proxy | servizio o API | external |  |  | proxy.golang.org: serves the modules to CI and is asked to reindex a new release for pkg.go.dev. |  | `[{"at": ".github/workflows/gin.yml:58", "has": "GOPROXY: https://proxy.golang.org"}]` | .github/workflows/gin.yml:58, .github/workflows/goreleaser.yml:33 | provider | Go module download and index | GOPROXY downloads and an HTTP reindex request |  |

## 4. Flows

### HTTP request dispatch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | API consumer, Engine, Route tree, Request context, Host application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API consumer | any HTTP request served by Engine.ServeHTTP |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Host application | the matched handlers run with the request context |
| returned value | API consumer | 404 Not Found, or 405 Method Not Allowed with an Allow header |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Engine | HTTP request | attiva | gin.go:691 | func (engine *Engine) ServeHTTP |
| 2 | Engine | Route tree | method and request path | chiama | gin.go:744 | root.getValue(rPath |
| 3 | Route tree | Engine | matched handler chain and path parameters | legge | gin.go:749 | c.handlers = value.handlers |
| 4 | Engine | Request context | pooled context with the handler chain | chiama | gin.go:751 | c.Next() |
| 5 | Request context | Host application | request context | chiama | context.go:201 | c.handlers[c.index](c) |
| 6 | Engine | API consumer | default 404 or 405 response | trasferisce | gin.go:788 | serveError(c, http.StatusNotFound |

### Route registration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Host application, Router groups, Default engine singleton, Engine, Route tree, Mode and debug output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Host application | RouterGroup.GET/POST/Handle or ginS.GET called while the program starts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Route tree | route added to the tree of its HTTP method |
| returned value | Mode and debug output | route line printed in debug mode |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | Router groups | method, relative path and handlers | chiama | routergroup.go:142 | func (group *RouterGroup) GET |
| 2 | Host application | Default engine singleton | method, path and handlers | chiama | ginS/gins.go:66 | func GET(relativePath |
| 3 | Default engine singleton | Router groups | method, path and handlers | chiama | ginS/gins.go:67 | return engine().GET |
| 4 | Router groups | Engine | absolute path and combined handler chain | chiama | routergroup.go:113 | group.engine.addRoute |
| 5 | Engine | Route tree | route pattern and handlers | scrive | gin.go:400 | root.addRoute(path, handlers) |
| 6 | Engine | Mode and debug output | registered route | chiama | gin.go:392 | debugPrintRoute(method, path, handlers) |

### Server start

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Host application, Engine, Default engine singleton, Application files on disk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Host application | Run, RunTLS, RunQUIC, RunUnix, RunFd or RunListener called by the program |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Engine | HTTP server listening on the resolved address until it fails |
| state change | Application files on disk | unix socket created by RunUnix and removed when it returns |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | Engine | listen address, or none to use PORT or :8080 | chiama | gin.go:566 | func (engine *Engine) Run |
| 2 | Host application | Default engine singleton | listen address | chiama | ginS/gins.go:141 | func Run(addr ...string) |
| 3 | Default engine singleton | Engine | listen address | chiama | ginS/gins.go:142 | return engine().Run |
| 4 | Engine | Application files on disk | unix socket file | scrive | gin.go:618 | net.Listen("unix", file) |

### Request binding and validation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Host application, Request context, Request binding, JSON codec |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Host application | c.ShouldBind, c.Bind or a format-specific variant called in a handler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Host application | struct filled from the request, or the binding or validation error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | Request context | pointer to the target struct | chiama | context.go:860 | func (c *Context) ShouldBind |
| 2 | Request context | Request binding | HTTP request and target struct | chiama | context.go:942 | return b.Bind(c.Request, obj) |
| 3 | Request binding | JSON codec | JSON request body | chiama | binding/json.go:45 | json.API.NewDecoder(r) |
| 4 | JSON codec | Request binding | decoded values | trasferisce | binding/json.go:45 | json.API.NewDecoder(r) |
| 5 | Request binding | Host application | filled struct or binding and validation error | trasferisce | binding/binding.go:126 | return Validator.ValidateStruct(obj) |

### Response rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Host application, Request context, Response rendering, JSON codec, API consumer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Host application | c.JSON, c.XML, c.YAML, c.HTML, c.Data or another render call in a handler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | rendered response body with its status and content type |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | Request context | status code and response object | chiama | context.go:1259 | func (c *Context) JSON |
| 2 | Request context | Response rendering | renderer for the chosen format | chiama | context.go:1210 | r.Render(c.Writer) |
| 3 | Response rendering | JSON codec | response object | chiama | render/json.go:69 | json.API.Marshal(obj) |
| 4 | JSON codec | Response rendering | encoded JSON | trasferisce | render/json.go:69 | json.API.Marshal(obj) |
| 5 | Response rendering | API consumer | response body with its content type | trasferisce | render/json.go:73 | w.Write(jsonBytes) |

### HTML template loading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Host application, Engine, Application files on disk, Response rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Host application | LoadHTMLGlob, LoadHTMLFiles or LoadHTMLFS called while the program starts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Response rendering | HTML renderer that c.HTML uses |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | Engine | glob pattern or file list | chiama | gin.go:295 | func (engine *Engine) LoadHTMLGlob |
| 2 | Application files on disk | Engine | HTML templates | legge | gin.go:298 | ParseGlob(pattern) |
| 3 | Engine | Response rendering | HTML renderer with the parsed templates | scrive | gin.go:340 | render.HTMLProduction{ |
| 4 | Application files on disk | Response rendering | HTML templates re-parsed on each render in debug mode | legge | render/html.go:79 | ParseFiles(r.Files...) |

### Static file serving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Host application, Router groups, API consumer, Application files on disk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Host application | Static, StaticFS, StaticFile or StaticFileFS called while the program starts |
| rotta | API consumer | GET or HEAD <prefix>/*filepath |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API consumer | the file, or 404 when it does not exist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | Router groups | URL prefix and directory | chiama | routergroup.go:233 | group.StaticFS(relativePath, Dir(root, false)) |
| 2 | API consumer | Router groups | GET or HEAD of a file path | attiva | routergroup.go:261 | c.Param("filepath") |
| 3 | Application files on disk | Router groups | requested file | legge | routergroup.go:263 | fs.Open(file) |
| 4 | Router groups | API consumer | file contents or 404 | trasferisce | routergroup.go:273 | fileServer.ServeHTTP |

### Uploaded file saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API consumer, Request context, Host application, Application files on disk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API consumer | multipart/form-data request with a file |
| comando | Host application | c.FormFile then c.SaveUploadedFile in a handler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application files on disk | uploaded file written to the destination, its folder created if missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Request context | multipart form file | trasferisce | context.go:707 | func (c *Context) FormFile |
| 2 | Host application | Request context | file header and destination path | chiama | context.go:733 | func (c *Context) SaveUploadedFile |
| 3 | Request context | Application files on disk | uploaded file contents | scrive | context.go:760 | os.Create(dst) |

### HTTP Basic authentication check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API consumer, HTTP Basic authentication, Request context |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API consumer | request to a route group guarded by gin.BasicAuth |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Request context | user name stored under gin.AuthUserKey |
| returned value | API consumer | 401 Unauthorized when the credentials do not match |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | HTTP Basic authentication | Authorization header | trasferisce | auth.go:56 | searchCredential(c.requestHeader("Authorization")) |
| 2 | HTTP Basic authentication | Request context | authenticated user name | scrive | auth.go:66 | c.Set(AuthUserKey, user) |
| 3 | HTTP Basic authentication | API consumer | 401 with WWW-Authenticate | trasferisce | auth.go:60 | c.AbortWithStatus(http.StatusUnauthorized) |

### Client IP resolution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Host application, Engine, Cloudflare, Request context, Google App Engine, Flyio |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Host application | SetTrustedProxies or Engine.TrustedPlatform set, then c.ClientIP called |
| rotta | Cloudflare | request forwarded with CF-Connecting-IP |
| rotta | Google App Engine | request forwarded with X-Appengine-Remote-Addr |
| rotta | Flyio | request forwarded with Fly-Client-IP |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Host application | client IP from the trusted platform header, a trusted proxy header or the remote address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | Engine | trusted proxies and trusted platform | chiama | gin.go:474 | func (engine *Engine) SetTrustedProxies |
| 2 | Cloudflare | Request context | CF-Connecting-IP header | trasferisce | context.go:1001 | c.requestHeader(c.engine.TrustedPlatform) |
| 3 | Google App Engine | Request context | X-Appengine-Remote-Addr header | trasferisce | context.go:1001 | c.requestHeader(c.engine.TrustedPlatform) |
| 4 | Flyio | Request context | Fly-Client-IP header | trasferisce | context.go:1001 | c.requestHeader(c.engine.TrustedPlatform) |
| 5 | Engine | Request context | trusted proxy CIDRs | legge | context.go:1033 | c.engine.isTrustedProxy(remoteIP) |
| 6 | Request context | Host application | client IP | trasferisce | context.go:997 | func (c *Context) ClientIP() |

### Request logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API consumer, Request logger, Request context |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API consumer | any request through gin.Logger, which gin.Default installs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Request logger | formatted log line written to gin.DefaultWriter (standard output) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Request logger | HTTP request | attiva | logger.go:274 | start := time.Now() |
| 2 | Request logger | Request context | rest of the handler chain | chiama | logger.go:279 | c.Next() |
| 3 | Request context | Request logger | status, size, client IP and private errors | legge | logger.go:299 | c.Writer.Status() |

### Panic recovery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API consumer, Panic recovery, Request context |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API consumer | any request through gin.Recovery, which gin.Default installs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Panic recovery | panic, request dump and stack written to gin.DefaultErrorWriter |
| returned value | API consumer | 500 Internal Server Error, or nothing for a broken connection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API consumer | Panic recovery | HTTP request | attiva | recovery.go:58 | return func(c *Context) |
| 2 | Panic recovery | Request context | rest of the handler chain | chiama | recovery.go:90 | c.Next() |
| 3 | Request context | Panic recovery | recovered panic value | trasferisce | recovery.go:60 | recover() |
| 4 | Panic recovery | API consumer | 500 Internal Server Error | trasferisce | recovery.go:115 | c.AbortWithStatus(http.StatusInternalServerError) |

### Run mode selection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Mode and debug output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | program started with GIN_MODE set or unset |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mode and debug output | debug, release or test mode, which turns debug printing on or off |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Mode and debug output | GIN_MODE value | attiva | mode.go:53 | mode := os.Getenv(EnvGinMode) |

### CI test matrix

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Test workflow, Go module proxy, Makefile, Test suite, Test fixtures, Core framework, Request binding, Response rendering, Default engine singleton, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | push or pull request to master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Test workflow | pass or fail of the lint job and of the 20 matrix test jobs |
| state change | Codecov | coverage uploaded with OS, Go version and tags as flags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push or pull request to master | trasferisce | .github/workflows/gin.yml:4 | push: |
| 2 | GitHub | Github Actions | repository event | attiva | .github/workflows/gin.yml:7 | pull_request: |
| 3 | Github Actions | Test workflow | matrix job | attiva | .github/workflows/gin.yml:54 | runs-on: ${{ matrix.os }} |
| 4 | Test workflow | Go module proxy | module downloads | chiama | .github/workflows/gin.yml:58 | GOPROXY: https://proxy.golang.org |
| 5 | Test workflow | Makefile | TESTTAGS of the matrix job | attiva | .github/workflows/gin.yml:81 | make test |
| 6 | Makefile | Test suite | go test of gin, binding, ginS and render with coverage | attiva | Makefile:16 | $(GO) test $(TESTTAGS) |
| 7 | Test fixtures | Test suite | TLS certificate, templates, protobuf message and sample file | legge | gin_integration_test.go:163 | ./testdata/certificate/cert.pem |
| 8 | Test suite | Core framework | test requests | chiama | gin_integration_test.go:69 | router := New() |
| 9 | Test suite | Request binding | binding cases | chiama | binding/binding_test.go:150 | func TestBindingDefault |
| 10 | Test suite | Response rendering | render cases | chiama | render/render_test.go:26 | func TestRenderJSON |
| 11 | Test suite | Default engine singleton | singleton cases | chiama | ginS/gins_test.go:21 | func TestGET |
| 12 | Test workflow | Codecov | coverage profile | trasferisce | .github/workflows/gin.yml:84 | codecov/codecov-action |

### Release publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Release workflow, Go module proxy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | push of any tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | GitHub release with the changelog, no binaries |
| state change | Go module proxy | new version fetched for pkg.go.dev |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | version tag | trasferisce | .github/workflows/goreleaser.yml:5 | tags: |
| 2 | GitHub | Github Actions | tag push | attiva | .github/workflows/goreleaser.yml:4 | push: |
| 3 | Github Actions | Release workflow | release job | attiva | .github/workflows/goreleaser.yml:24 | goreleaser/goreleaser-action |
| 4 | Release workflow | GitHub | release with grouped changelog | scrive | .github/workflows/goreleaser.yml:29 | release --clean |
| 5 | Release workflow | Go module proxy | reindex request for the new version | chiama | .github/workflows/goreleaser.yml:36 | curl -sSf |

### Source security scan

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | GitHub, Github Actions, Security scan workflows |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push or pull request to master |
| orario | Github Actions | Trivy daily at 00:00 UTC, CodeQL weekly on Friday 17:00 UTC |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | CodeQL and Trivy findings in the Security tab; the Trivy table step fails on findings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push or pull request to master | attiva | .github/workflows/codeql.yml:9 | push: |
| 2 | Github Actions | Security scan workflows | scheduled or event run | attiva | .github/workflows/trivy-scan.yml:12 | cron: "0 0 * * *" |
| 3 | Security scan workflows | GitHub | SARIF findings | scrive | .github/workflows/trivy-scan.yml:41 | upload-sarif |

### Dependency update proposals

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependency update settings, Dependabot, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | daily check of Go modules and GitHub Actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | pull requests that bump go.mod requirements or grouped actions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Dependabot | ecosystems and schedule | legge | .github/dependabot.yml:3 | package-ecosystem: gomod |
| 2 | Dependabot | GitHub | update pull requests | scrive | .github/dependabot.yml:6 | interval: daily |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | build_tags | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/gin-gonic/gin | . | go | go.mod | go.sum | go, makefile, protocol buffer, yaml | `[{"tool": "go", "version": "1.26.0", "declared_in": "go.mod:3"}, {"tool": "go", "version": "^1", "declared_in": ".github/workflows/gin.yml:25"}, {"tool": "go", "version": "1.26", "declared_in": ".github/workflows/gin.yml:39"}, {"tool": "go", "version": "1.27", "declared_in": ".github/workflows/gin.yml:39"}, {"tool": "go", "version": "^1", "declared_in": ".github/workflows/goreleaser.yml:22"}]` | go, net/http, quic-go/http3, golang.org/x/net/http2/h2c, encoding/json, json-iterator, goccy/go-json, bytedance/sonic, go-playground/validator, ugorji/go msgpack, protobuf, mongo-driver bson, goccy/go-yaml, pelletier/go-toml, gin-contrib/sse, html/template, mattn/go-isatty, testify, make, github-actions, golangci-lint, goreleaser, codeql, trivy, codecov, dependabot | `[{"tag": "nomsgpack", "declared_in": "binding/binding_nomsgpack.go:5"}, {"tag": "jsoniter", "declared_in": "codec/json/jsoniter.go:5"}, {"tag": "go_json", "declared_in": "codec/json/go_json.go:5"}, {"tag": "sonic", "declared_in": "codec/json/sonic.go:5"}, {"tag": "appengine", "declared_in": "context_appengine.go:5"}]` | `{"command": "make test", "declared_in": ".github/workflows/gin.yml:81", "runner": "go test", "source": "ci"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/gin.yml:54, .github/workflows/goreleaser.yml:13, .github/workflows/codeql.yml:20, .github/workflows/trivy-scan.yml:22 | github.actions | .github/workflows/gin.yml, .github/workflows/goreleaser.yml, .github/workflows/codeql.yml, .github/workflows/trivy-scan.yml |
|  | servizio o API | .goreleaser.yaml:23, .github/workflows/trivy-scan.yml:41, .github/workflows/codeql.yml:49 | github | .github/workflows/goreleaser.yml, .github/workflows/trivy-scan.yml, .github/workflows/codeql.yml |
|  | servizio o API | .github/workflows/gin.yml:84, codecov.yml:1 | codecov | .github/workflows/gin.yml:84 |
|  | servizio o API | .github/dependabot.yml:1 | dependabot | .github/dependabot.yml |
| Go module proxy | servizio o API | .github/workflows/gin.yml:58, .github/workflows/goreleaser.yml:33 |  | .github/workflows/gin.yml:58, .github/workflows/goreleaser.yml:33 |
|  | servizio o API | gin.go:92 | cloudflare | context.go:1001 |
|  | servizio o API | gin.go:89, context_appengine.go:10 | gcp.appengine | context.go:1001, context.go:1009 |
|  | servizio o API | gin.go:94 | flyio | context.go:1001 |

## 9. Entry points

### http_handler

| module | symbol | at | how |
| --- | --- | --- | --- |
| github.com/gin-gonic/gin | gin.go::ServeHTTP | gin.go:691 | Engine implements http.Handler; every request of a host program enters here |
| github.com/gin-gonic/gin | gin.go::HandleContext | gin.go:709 | re-enters the router with a rewritten request path |

### server

| module | symbol | at | how |
| --- | --- | --- | --- |
| github.com/gin-gonic/gin | gin.go::Run | gin.go:566 | HTTP on the given address, else :$PORT, else :8080 (utils.go:156) |
| github.com/gin-gonic/gin | gin.go::RunTLS | gin.go:588 | HTTPS with a certificate and key file |
| github.com/gin-gonic/gin | gin.go::RunUnix | gin.go:609 | HTTP on a unix socket file |
| github.com/gin-gonic/gin | gin.go::RunFd | gin.go:635 | HTTP on an inherited file descriptor |
| github.com/gin-gonic/gin | gin.go::RunQUIC | gin.go:658 | HTTP/3 over QUIC with quic-go |
| github.com/gin-gonic/gin | gin.go::RunListener | gin.go:673 | HTTP on a listener given by the host |
| github.com/gin-gonic/gin | ginS/gins.go::Run | ginS/gins.go:141 | Run of the package-level default engine |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| github.com/gin-gonic/gin | mode.go::init | mode.go:52 | reads GIN_MODE and sets the run mode |
| github.com/gin-gonic/gin | codec/json/json.go::init | codec/json/json.go:17 | sets json.API to encoding/json (default build) |
| github.com/gin-gonic/gin | codec/json/jsoniter.go::init | codec/json/jsoniter.go:18 | sets json.API to jsoniter (tag jsoniter) |
| github.com/gin-gonic/gin | codec/json/go_json.go::init | codec/json/go_json.go:18 | sets json.API to go-json (tag go_json) |
| github.com/gin-gonic/gin | codec/json/sonic.go::init | codec/json/sonic.go:18 | sets json.API to sonic (tag sonic on linux, windows, darwin) |

### event

| module | what | at |
| --- | --- | --- |
| github.com/gin-gonic/gin | push or pull request to master runs lint and the test matrix | .github/workflows/gin.yml:3 |
| github.com/gin-gonic/gin | push of any tag runs GoReleaser | .github/workflows/goreleaser.yml:3 |
| github.com/gin-gonic/gin | push or pull request to master runs CodeQL | .github/workflows/codeql.yml:8 |
| github.com/gin-gonic/gin | push, pull request or manual dispatch runs the Trivy scan | .github/workflows/trivy-scan.yml:3 |

### scheduled

| module | what | at | cron |
| --- | --- | --- | --- |
| github.com/gin-gonic/gin | CodeQL analysis every Friday at 17:00 UTC | .github/workflows/codeql.yml:15 | 0 17 * * 5 |
| github.com/gin-gonic/gin | Trivy scan every day at 00:00 UTC | .github/workflows/trivy-scan.yml:12 | 0 0 * * * |
| github.com/gin-gonic/gin | Dependabot daily updates of Go modules and GitHub Actions | .github/dependabot.yml:6 |  |

### test

| module | at | symbol | runner | count | note |
| --- | --- | --- | --- | --- | --- |
| github.com/gin-gonic/gin | auth_test.go:16 | auth_test.go::TestBasicAuth | go test | `{"tests": 9, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | benchmarks_test.go:14 | benchmarks_test.go::BenchmarkOneRoute | go test | `{"tests": 0, "benchmarks": 13}` |  |
| github.com/gin-gonic/gin | binding/binding_msgpack_test.go:19 | binding/binding_msgpack_test.go::TestBindingMsgPack | go test | `{"tests": 2, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/binding_test.go:150 | binding/binding_test.go::TestBindingDefault | go test | `{"tests": 59, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/default_validator_benchmark_test.go:13 | binding/default_validator_benchmark_test.go::BenchmarkSliceValidationError | go test | `{"tests": 0, "benchmarks": 1}` |  |
| github.com/gin-gonic/gin | binding/default_validator_test.go:12 | binding/default_validator_test.go::TestSliceValidationError | go test | `{"tests": 2, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/form_mapping_benchmark_test.go:32 | binding/form_mapping_benchmark_test.go::BenchmarkMapFormFull | go test | `{"tests": 0, "benchmarks": 2}` |  |
| github.com/gin-gonic/gin | binding/form_mapping_test.go:22 | binding/form_mapping_test.go::TestMappingBaseTypes | go test | `{"tests": 62, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/json_test.go:22 | binding/json_test.go::TestJSONBindingBindBody | go test | `{"tests": 3, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/msgpack_test.go:18 | binding/msgpack_test.go::TestMsgpackBindingBindBody | go test | `{"tests": 1, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/multipart_form_mapping_test.go:18 | binding/multipart_form_mapping_test.go::TestFormMultipartBindingBindOneFile | go test | `{"tests": 3, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/toml_test.go:14 | binding/toml_test.go::TestTOMLBindingBindBody | go test | `{"tests": 1, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/validate_test.go:112 | binding/validate_test.go::TestValidateNoValidationValues | go test | `{"tests": 5, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/xml_test.go:14 | binding/xml_test.go::TestXMLBindingBindBody | go test | `{"tests": 1, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | binding/yaml_test.go:14 | binding/yaml_test.go::TestYAMLBindingBindBody | go test | `{"tests": 1, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | context_file_test.go:12 | context_file_test.go::TestContextFileSimple | go test | `{"tests": 2, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | context_test.go:81 | context_test.go::TestContextFile | go test | `{"tests": 183, "benchmarks": 1}` |  |
| github.com/gin-gonic/gin | debug_test.go:23 | debug_test.go::TestIsDebugging | go test | `{"tests": 12, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | deprecated_test.go:17 | deprecated_test.go::TestBindWith | go test | `{"tests": 1, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | errors_test.go:17 | errors_test.go::TestError | go test | `{"tests": 3, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | fs_test.go:21 | fs_test.go::TestOnlyFilesFS_Open | go test | `{"tests": 5, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | ginS/gins_test.go:21 | ginS/gins_test.go::TestGET | go test | `{"tests": 19, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | gin_integration_test.go:67 | gin_integration_test.go::TestRunEmpty | go test | `{"tests": 23, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | gin_test.go:65 | gin_test.go::TestLoadHTMLGlobDebugMode | go test | `{"tests": 48, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | githubapi_test.go:290 | githubapi_test.go::TestShouldBindUri | go test | `{"tests": 5, "benchmarks": 3}` |  |
| github.com/gin-gonic/gin | internal/bytesconv/bytesconv_test.go:31 | internal/bytesconv/bytesconv_test.go::TestBytesToString | go test | `{"tests": 4, "benchmarks": 4}` | not run by make test: Makefile:7 keeps only the packages ending in gin, ginS, binding or render |
| github.com/gin-gonic/gin | internal/fs/fs_test.go:21 | internal/fs/fs_test.go::TestFileSystem_Open | go test | `{"tests": 2, "benchmarks": 0}` | not run by make test: Makefile:7 keeps only the packages ending in gin, ginS, binding or render |
| github.com/gin-gonic/gin | logger_test.go:22 | logger_test.go::TestLogger | go test | `{"tests": 17, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | middleware_test.go:17 | middleware_test.go::TestMiddlewareGeneralCase | go test | `{"tests": 8, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | mode_test.go:20 | mode_test.go::TestSetMode | go test | `{"tests": 4, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | path_test.go:72 | path_test.go::TestPathClean | go test | `{"tests": 4, "benchmarks": 2}` |  |
| github.com/gin-gonic/gin | recovery_test.go:19 | recovery_test.go::TestPanicClean | go test | `{"tests": 12, "benchmarks": 1}` |  |
| github.com/gin-gonic/gin | render/reader_test.go:15 | render/reader_test.go::TestReaderRenderNoHeaders | go test | `{"tests": 1, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | render/render_msgpack_test.go:19 | render/render_msgpack_test.go::TestRenderMsgPack | go test | `{"tests": 3, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | render/render_test.go:26 | render/render_test.go::TestRenderJSON | go test | `{"tests": 43, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | response_writer_test.go:19 | response_writer_test.go::TestResponseWriterFlushWithFlusher | go test | `{"tests": 14, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | routergroup_test.go:20 | routergroup_test.go::TestRouterGroupBasic | go test | `{"tests": 11, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | routes_test.go:92 | routes_test.go::TestRouteQuery | go test | `{"tests": 35, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | tree_test.go:92 | tree_test.go::TestCountParams | go test | `{"tests": 25, "benchmarks": 0}` |  |
| github.com/gin-gonic/gin | utils_test.go:23 | utils_test.go::BenchmarkParseAccept | go test | `{"tests": 13, "benchmarks": 1}` |  |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github.actions | actions/setup-go installs Go for the lint job | .github/workflows/gin.yml:23 |
| github.actions | golangci-lint-action v2.11 lints the module | .github/workflows/gin.yml:27 |
| github.actions | actions/setup-go installs the matrix Go version | .github/workflows/gin.yml:61 |
| Go module proxy | GOPROXY for module downloads of go test | .github/workflows/gin.yml:58 |
| codecov | uploads the coverage profile with OIDC and matrix flags | .github/workflows/gin.yml:84 |
| github | GoReleaser publishes the GitHub release with the changelog | .github/workflows/goreleaser.yml:24 |
| Go module proxy | requests the new tag from proxy.golang.org so pkg.go.dev reindexes it | .github/workflows/goreleaser.yml:36 |
| github | CodeQL analysis results to code scanning | .github/workflows/codeql.yml:49 |
| github | uploads Trivy SARIF results to the Security tab | .github/workflows/trivy-scan.yml:41 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/gin/route-trees | per-method radix trees of the Engine | gin.go:197 | entità | gin.go::addRoute | gin.go::handleHTTPRequest, gin.go::Routes, gin.go::updateRouteTrees |
| memory/gin/context-keys | per-request key/value map of the Context | context.go:79 | entità | context.go::Set, auth.go::BasicAuthForRealm | context.go::Get, logger.go::LoggerWithConfig |
| memory/gin/mode | package-level run mode, set from GIN_MODE at init | mode.go:49 | entità | mode.go::SetMode | mode.go::Mode, debug.go::IsDebugging |
| memory/binding/Validator | package-level struct validator, go-playground/validator by default | binding/binding.go:72 | entità | mode.go::DisableBindValidation | binding/binding.go::validate |
| memory/codec/json/API | package-level JSON codec chosen by build tag | codec/json/api.go:10 | entità | codec/json/json.go::init, codec/json/jsoniter.go::init, codec/json/go_json.go::init, codec/json/sonic.go::init | binding/json.go::decodeJSON, render/json.go::WriteJSON |
| files/host | files and folders the host program names: static folders, templates, uploads, unix socket | routergroup.go:233, gin.go:298, context.go:760, gin.go:618 | filesystem | context.go::SaveUploadedFile, gin.go::RunUnix | routergroup.go::createStaticHandler, gin.go::LoadHTMLGlob, gin.go::LoadHTMLFiles, render/html.go::loadTemplate, context.go::File |
| files/testdata | test fixtures: TLS certificate and key, templates, protobuf message, sample file | testdata | filesystem |  | gin_integration_test.go:163, context_file_test.go:14, render/render_test.go:662 |
| files/coverage | coverage.out, profile.out and tmp.out written by make test in the working folder | Makefile:13 | filesystem | Makefile:13, Makefile:32 | .github/workflows/gin.yml:84 |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| environment variable: run mode debug, release or test | mode.go:17 | GIN_MODE | mode.go:53 | debug |
| environment variable: port of Run when no address is given | utils.go:151 | PORT | utils.go:151 | 8080 |
| environment variable: dumb turns off colored log output | logger.go:260 | TERM | logger.go:260 |  |
| Make variable and CI environment: extra go test flags (tags, -race, ldflags) | Makefile:8, .github/workflows/gin.yml:57 | TESTTAGS | Makefile:15, Makefile:16 |  |
| Go build tag dropping MsgPack binding and rendering | binding/binding_nomsgpack.go:5 | nomsgpack | binding/msgpack.go:5, render/msgpack.go:5 |  |
| Go build tags choosing the JSON codec | codec/json/json.go:5 | jsoniter, go_json, sonic | codec/json/jsoniter.go:5, codec/json/go_json.go:5, codec/json/sonic.go:5 |  |
| Go build tag making Google App Engine the default trusted platform | context_appengine.go:5 | appengine | context_appengine.go:10 |  |
| exported package variables: outputs of debug, Logger and Recovery | mode.go:42 | DefaultWriter / DefaultErrorWriter | logger.go:253 |  |

## 14. Commands the project declares

| kind | unit | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | note | in_daodan | shell | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/gin-gonic/gin |  | . | make, test | ci | dichiarato | .github/workflows/gin.yml:81 | make test | Runs go test with coverage on the gin, binding, ginS and render packages in each of the 20 matrix jobs (Ubuntu and macOS, Go 1.26 and 1.27, five TESTTAGS values), after the golangci-lint job passes. | go test | unit | `{"env": [{"name": "TESTTAGS", "at": ".github/workflows/gin.yml:57"}, {"name": "GO111MODULE", "at": ".github/workflows/gin.yml:56"}, {"name": "GOPROXY", "at": ".github/workflows/gin.yml:58"}], "tools": [{"name": "go", "at": ".github/workflows/gin.yml:61"}, {"name": "make", "at": ".github/workflows/gin.yml:81"}]}` | TESTTAGS is one of "", "-tags nomsgpack", '--ldflags="-checklinkname=0" -tags sonic', "-tags go_json" and "-race" (.github/workflows/gin.yml:40-47); the test job needs the lint job (.github/workflows/gin.yml:32). gin_integration_test.go starts real servers on localhost ports 8080, 8443, 3123, 5150 and others. | not measured |  |  |
| tests | github.com/gin-gonic/gin |  | . | make, test | project | dichiarato | Makefile:12 | test: | Loops over the packages ending in gin, ginS, binding or render, runs go test -v with count coverage on each, stops on a failure and merges the profiles into coverage.out. | go test | unit | `{"tools": [{"name": "make", "at": "Makefile:12"}, {"name": "go", "at": "Makefile:16"}]}` | Makefile:7 filters go list ./..., so internal/bytesconv and internal/fs are never tested here. | not measured |  |  |
| tests | github.com/gin-gonic/gin | Makefile | . | $(GO), test, $(TESTTAGS), -v, -covermode=count, -coverprofile=profile.out, $$d | project | dichiarato | Makefile:16 | $(GO) test $(TESTTAGS) -v -covermode=count -coverprofile=profile.out $$d | Tests one package with the extra flags of TESTTAGS and writes its coverage profile. | go test | unit | `{"env": [{"name": "TESTTAGS", "at": "Makefile:15"}, {"name": "GO", "at": "Makefile:1"}], "tools": [{"name": "go", "at": "Makefile:16"}]}` | Runs when TESTTAGS is not empty; its output goes to tmp.out, which the loop prints and greps for failures. | not measured | yes |  |
| tests | github.com/gin-gonic/gin | Makefile | . | $(GO), test, -v, -covermode=count, -coverprofile=profile.out, $$d | project | dichiarato | Makefile:18 | $(GO) test -v -covermode=count -coverprofile=profile.out $$d | Tests one package without extra flags and writes its coverage profile. | go test | unit | `{"env": [{"name": "GO", "at": "Makefile:1"}], "tools": [{"name": "go", "at": "Makefile:18"}]}` | Runs when TESTTAGS is empty (its default, Makefile:8). | not measured | yes |  |
| tests | github.com/gin-gonic/gin |  | . | go, test, ./... | convention | dichiarato | go.mod:1 | module github.com/gin-gonic/gin | Go's own command for every package of the module, including internal/bytesconv and internal/fs that make test skips. | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | No file of the project runs it; it is the only command that reaches the internal packages' tests. | not measured |  | internal/fs/fs_test.go:21 |
| builds | github.com/gin-gonic/gin |  | . | go, build, ./... | convention | dichiarato | go.mod:1 | module github.com/gin-gonic/gin | Compiles every package of the library with the default encoding/json codec and MsgPack support. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | The library has no binary: .goreleaser.yaml:7 skips the build, and no workflow runs go build. | not measured |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TESTTAGS | Extra go test flags of make test: a build tag, -race or ldflags with the sonic tag. | no | github.com/gin-gonic/gin | tests | Makefile:15, Makefile:16 | no | Makefile:8 | `[{"where": "ci", "at": ".github/workflows/gin.yml:57", "how": "variable"}]` |  |
| GO | The go command make test calls; go unless overridden. | no | github.com/gin-gonic/gin | tests | Makefile:16, Makefile:18 | no | Makefile:1 |  |  |
| GO111MODULE | Forces module mode for the go command in the CI test jobs. | no | github.com/gin-gonic/gin | tests | .github/workflows/gin.yml:56 | no |  | `[{"where": "ci", "at": ".github/workflows/gin.yml:56", "how": "literal"}]` |  |
| GOPROXY | Module proxy the CI test jobs download dependencies from. | no | github.com/gin-gonic/gin | tests | .github/workflows/gin.yml:58 | no |  | `[{"where": "ci", "at": ".github/workflows/gin.yml:58", "how": "literal"}]` |  |
| GIN_MODE | Run mode of the framework (debug, release, test); empty means test under go test and debug otherwise. | no | github.com/gin-gonic/gin | tests | mode.go:53 | no | mode.go:59 |  |  |
| PORT | Port of Engine.Run when no address is given; :8080 otherwise. The integration tests set and clear it. | no | github.com/gin-gonic/gin | tests | utils.go:151 | no | utils.go:156 |  |  |
| TERM | The value dumb turns off colors in the Logger middleware output. | no | github.com/gin-gonic/gin | tests | logger.go:260 | no |  |  | colored log output |
| GITHUB_TOKEN | Token GoReleaser uses to create the GitHub release. | yes | github.com/gin-gonic/gin | release | .github/workflows/goreleaser.yml:31 | yes |  | `[{"where": "ci", "at": ".github/workflows/goreleaser.yml:31", "how": "secret"}]` |  |
| GITHUB_REPOSITORY | Repository owner/name of the tag push, lowercased into the proxy.golang.org reindex URL. GitHub Actions sets it; no file of the repository does. | no | github.com/gin-gonic/gin | release | .github/workflows/goreleaser.yml:36 | yes |  |  |  |
| GITHUB_REF_NAME | Name of the pushed tag, the version the proxy.golang.org reindex URL asks for. GitHub Actions sets it; no file of the repository does. | no | github.com/gin-gonic/gin | release | .github/workflows/goreleaser.yml:36 | yes |  |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| No example program, demo or runnable server is in the repository. | examples/README.md:3 says the examples moved to the separate gin-gonic/examples repository; the README quick start (README.md:98) runs a main.go the reader saves by hand. |
| Documentation folders and files (docs/doc.md, README.md, CHANGELOG.md, BENCHMARKS.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, ginS/README.md, examples/README.md, .github/ISSUE_TEMPLATE, .github/PULL_REQUEST_TEMPLATE.md) belong to no node below the whole system. | documentation and issue templates, not code or build configuration. |
| testdata/protoexample/test.pb.go is generated. | protoc-gen-go output (header 'Code generated by protoc-gen-go') of test.proto; no file of the project regenerates it. |
| The program that uses Gin, its handlers, routes and data are not part of this map. | Gin is a library: Host application stands for any importing program; every route, store and external service of a real server lives there. |
| Trivy, CodeQL, golangci-lint and GoReleaser are not nodes. | they are tools run inside the GitHub Actions jobs, not services the project connects to; their results reach GitHub (SARIF, release). |
| QUIC/HTTP3 (RunQUIC), RunTLS, RunFd and RunListener are folded into Server start; Server-Sent Events and streaming are folded into Response rendering. | variants of the same start and of the same response write, with the same nodes. |
| Makefile targets fmt, fmt-check, vet, lint, misspell, misspell-check, tools and help have no flow. | no workflow runs them; CI lints with golangci-lint (.github/workflows/gin.yml:27) instead. |

### Of the graph

| what | class |
| --- | --- |
| Gin is a library: it declares no route of its own; every route is registered by the host program (routergroup.go:110), so routes is empty and no caller can be joined | library_no_routes |
| examples/ holds only a README pointing to the separate gin-gonic/examples repository (examples/README.md:3) | outside_repository |
| 646 test and 28 benchmark functions in 40 files: test entries are one per file (first function, with counts), not one per function | not_enumerated |
| the routes the tests register (routes_test.go, githubapi_test.go, gin_integration_test.go and others) are test fixtures and were not listed | not_enumerated |
| internal/bytesconv and internal/fs have tests that make test and CI never run: Makefile:7 keeps only packages ending in gin, ginS, binding or render | note |
| testdata/protoexample/test.pb.go is protoc-gen-go output of test.proto; nothing in the project regenerates it | generated_file |
| testdata/certificate holds a self-signed test certificate and key used by gin_integration_test.go:163; not opened | secret_in_source |
| the trusted-platform externals (Cloudflare, Google App Engine, Fly.io) are header names the host program can opt into; nothing calls them | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/gin-gonic/gin | github.com/gin-gonic/gin is a library and is not started | no package of the module defines func main; Engine.Run (gin.go:566) is called by a program that imports Gin | not_started |
|  | no whole-system start exists | the repository holds no program; examples/README.md:3 says the examples moved to the gin-gonic/examples repository | not_started |
| github.com/gin-gonic/gin | the runnable examples and the README quick start program | examples live in github.com/gin-gonic/examples (examples/README.md:3); README.md:98 runs go run main.go on a file the reader writes, not in the checkout | outside_repository |
| github.com/gin-gonic/gin | the build-tag commands of docs/doc.md:89, 95, 101 and 109 (go build -tags=jsoniter\|go_json\|sonic\|nomsgpack .) | the documentation addresses the reader's own program that imports Gin (docs/doc.md:84, 112); that program is not in the checkout, and no file of the repository builds the module with these tags (CI only tests with them, .github/workflows/gin.yml:40-47) | outside_repository |
| github.com/gin-gonic/gin | no debug command is declared | no launch configuration or dlv command exists, and the module is a library that is not started | no_debug |
| github.com/gin-gonic/gin | golangci-lint v2.11 in CI (.github/workflows/gin.yml:27, configured by .golangci.yml); Makefile targets fmt (Makefile:39), fmt-check (Makefile:44), vet (Makefile:54), lint (Makefile:59), misspell (Makefile:67), misspell-check (Makefile:75), tools (Makefile:83, installs golint and misspell) and help (Makefile:94); GoReleaser release --clean (.github/workflows/goreleaser.yml:29); CodeQL (.github/workflows/codeql.yml:49) and Trivy scans (.github/workflows/trivy-scan.yml:30) | lint, format, spelling, release and security scanning are none of the five kinds | other_kind |
| github.com/gin-gonic/gin | hardcoded Basic Auth test credentials in auth_test.go (from line 18) and the committed test TLS key testdata/certificate/key.pem read at gin_integration_test.go:163 | test fixtures in the repository; the values and the key were not opened or copied | secret_in_source |
|  | the system has no login | gin.BasicAuth (auth.go:72) is a middleware a host program may mount; nothing in the repository mounts it outside the tests | no_login |
