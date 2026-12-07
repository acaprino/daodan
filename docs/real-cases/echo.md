# Echo (`echo`)

Written by `python tests/references/case_pages.py` from the references in `examples/echo/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/labstack/echo |
| commit | 59aacddc4a13904b8a80a76f1ec838c495b5feca |
| licence | MIT |
| why | Echo v5 is a single-module Go web framework library (router, context and binding, HTTP server start, a middleware subpackage and an echotest helper package) with no runnable example in the repository, so the case proves that a library with only tests, a Makefile and two CI workflows gets zero starts, real tests and a not_started gap. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 30 |
| flows | 11 |
| flow steps | 45 |
| modules | 1 |
| entry points | 10 |
| routes joined to callers | 0 |
| external calls | 6 |
| stores | 6 |
| declared commands | 17 |
| proposed commands | 0 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | where | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Echo | altro |  |  |  | Go web framework library (module github.com/labstack/echo/v5): router, request context and binding, HTTP server start, a middleware subpackage, an echotest helper package, its tests and its CI automation. | . | `[{"at": "go.mod:1", "has": "module github.com/labstack/echo/v5"}, {"at": "echo.go:5", "has": "Package echo implements high performance, minimalist Go web framework"}]` |  |  |  |  |  |  |
| Core framework | funzionalità |  | Echo |  | The root package echo: the Echo instance that dispatches requests, the router and groups, the request Context with binding, responses and errors, and the HTTP(S) server start. | bind.go, binder.go, binder_generic.go, context.go, context_generic.go, echo.go, group.go, httperror.go, ip.go, json.go, renderer.go, response.go, rfc9457.go, route.go, route_path.go, router.go, router_concurrent.go, scheme.go, server.go, version.go, vhost.go | `[{"at": "echo.go:69", "has": "type Echo struct"}, {"at": "version.go:8", "has": "Version = \"5.4.7\""}]` |  |  |  |  |  |  |
| HTTP server | servizio o API |  | Core framework |  | StartConfig: opens the TCP (or TLS) listener, serves the Echo handler with net/http and shuts down gracefully when its context ends. | server.go | `[{"at": "server.go:64", "has": "func (sc StartConfig) Start(ctx stdContext.Context, h http.Handler) error"}, {"at": "server.go:164", "has": "server.Serve(listener)"}]` |  |  |  |  |  |  |
| Request dispatch | funzionalità |  | Core framework |  | The Echo instance: route registration methods, pre and global middleware chains, static file routes and ServeHTTP, which routes a pooled Context, runs the chain and hands errors to the HTTP error handler. | echo.go | `[{"at": "echo.go:864", "has": "func (e *Echo) serveHTTP(w http.ResponseWriter, r *http.Request)"}, {"at": "echo.go:432", "has": "e.chain = applyMiddleware(dispatch, e.middleware...)"}]` |  |  |  |  |  |  |
| Router | funzionalità |  | Core framework |  | Radix-tree DefaultRouter with path parameters and wildcards, route info and reverse lookup, a concurrency-safe wrapper, route groups with their own middleware, and virtual-host dispatch. | router.go, route.go, route_path.go, router_concurrent.go, group.go, vhost.go | `[{"at": "router.go:65", "has": "type DefaultRouter struct"}, {"at": "router.go:920", "has": "func (r *DefaultRouter) Route(c *Context) HandlerFunc"}, {"at": "group.go:14", "has": "type Group struct"}]` |  |  |  |  |  |  |
| Request context and binding | funzionalità |  | Core framework |  | The per-request Context (parameters, query, form, cookies, values), binding of path, query, header and body data into structs or typed values, JSON serialization, and client IP and scheme extraction. | context.go, context_generic.go, bind.go, binder.go, binder_generic.go, json.go, ip.go, scheme.go | `[{"at": "context.go:460", "has": "func (c *Context) Bind(i any) error"}, {"at": "bind.go:137", "has": "func (b *DefaultBinder) Bind(c *Context, target any) error"}, {"at": "ip.go:256", "has": "func ExtractIPFromXFFHeader("}]` |  |  |  |  |  |  |
| Responses and errors | funzionalità |  | Core framework |  | The response writer wrapper, template rendering, HTTPError and the default and RFC 9457 problem-details error handlers. | response.go, renderer.go, httperror.go, rfc9457.go | `[{"at": "response.go:19", "has": "type Response struct"}, {"at": "httperror.go:104", "has": "func NewHTTPError(code int, message string) *HTTPError"}, {"at": "rfc9457.go:68", "has": "func ProblemDetailsHTTPErrorHandler(exposeError bool) HTTPErrorHandler"}]` |  |  |  |  |  |  |
| Middleware library | funzionalità |  | Echo |  | The package github.com/labstack/echo/v5/middleware: optional middleware that a host application registers with Use, Pre or on a group or route. | middleware/basic_auth.go, middleware/body_dump.go, middleware/body_limit.go, middleware/compress.go, middleware/context_timeout.go, middleware/cors.go, middleware/csrf.go, middleware/decompress.go, middleware/extractor.go, middleware/key_auth.go, middleware/method_override.go, middleware/middleware.go, middleware/proxy.go, middleware/rate_limiter.go, middleware/recover.go, middleware/redirect.go, middleware/request_id.go, middleware/request_logger.go, middleware/rewrite.go, middleware/secure.go, middleware/slash.go, middleware/static.go, middleware/static_other.go, middleware/util.go | `[{"at": "middleware/middleware.go:135", "has": "func DefaultSkipper(c *echo.Context) bool"}, {"at": "middleware/recover.go:43", "has": "func Recover() echo.MiddlewareFunc"}]` |  |  |  |  |  |  |
| Authentication middleware | autenticazione |  | Middleware library |  | HTTP Basic and key authentication: extract credentials from headers, query, form or cookies and ask a validator function given by the host application, answering 401 when it refuses. | middleware/basic_auth.go, middleware/key_auth.go, middleware/extractor.go | `[{"at": "middleware/basic_auth.go:87", "has": "func BasicAuth(fn BasicAuthValidator) echo.MiddlewareFunc"}, {"at": "middleware/key_auth.go:122", "has": "func KeyAuth(fn KeyAuthValidator) echo.MiddlewareFunc"}]` |  |  |  |  |  |  |
| Request guards | funzionalità |  | Middleware library |  | CORS, CSRF tokens, security headers, body size limit, request timeout, per-visitor rate limiting and HTTPS or www redirects. | middleware/cors.go, middleware/csrf.go, middleware/secure.go, middleware/body_limit.go, middleware/context_timeout.go, middleware/rate_limiter.go, middleware/redirect.go | `[{"at": "middleware/cors.go:137", "has": "func CORS(allowOrigins ...string) echo.MiddlewareFunc"}, {"at": "middleware/csrf.go:117", "has": "func CSRF() echo.MiddlewareFunc"}, {"at": "middleware/rate_limiter.go:86", "has": "func RateLimiter(store RateLimiterStore) echo.MiddlewareFunc"}]` |  |  |  |  |  |  |
| Visitor | entità |  | Request guards |  | A client identifier (the real IP by default) with its token-bucket limiter and last-seen time, kept in the in-memory visitors map of the rate limiter. | middleware/rate_limiter.go::Visitor, middleware/rate_limiter.go::RateLimiterMemoryStore | `[{"at": "middleware/rate_limiter.go:182", "has": "type Visitor struct"}, {"at": "middleware/rate_limiter.go:277", "has": "store.visitors[identifier] = limiter"}]` |  |  |  |  |  |  |
| Reverse proxy | gateway |  | Middleware library |  | Proxy middleware: balances requests over upstream targets (random or round robin), sets X-Real-IP and X-Forwarded-Proto, retries and forwards HTTP and WebSocket traffic with httputil.ReverseProxy. | middleware/proxy.go | `[{"at": "middleware/proxy.go:234", "has": "func Proxy(balancer ProxyBalancer) echo.MiddlewareFunc"}, {"at": "middleware/proxy.go:373", "has": "httputil.NewSingleHostReverseProxy(&targetURL)"}]` |  |  |  |  |  |  |
| Static files middleware | funzionalità |  | Middleware library |  | Static middleware: serves files from a root of a file system, with an index file, HTML5 fallback and optional directory listing. | middleware/static.go, middleware/static_other.go | `[{"at": "middleware/static.go:176", "has": "func Static(root string) echo.MiddlewareFunc"}, {"at": "middleware/static.go:288", "has": "currentFS.Open(filePath)"}]` |  |  |  |  |  |  |
| Logging and recovery middleware | funzionalità |  | Middleware library |  | Request logging through log/slog, panic recovery, request ID header and request and response body dump. | middleware/request_logger.go, middleware/recover.go, middleware/request_id.go, middleware/body_dump.go | `[{"at": "middleware/request_logger.go:395", "has": "func RequestLogger() echo.MiddlewareFunc"}, {"at": "middleware/request_id.go:30", "has": "func RequestID() echo.MiddlewareFunc"}]` |  |  |  |  |  |  |
| Rewriting and encoding middleware | funzionalità |  | Middleware library |  | Gzip compression and decompression, URL rewrite rules, trailing slash handling, method override and the shared skipper and rewrite helpers. | middleware/compress.go, middleware/decompress.go, middleware/rewrite.go, middleware/slash.go, middleware/method_override.go, middleware/middleware.go, middleware/util.go | `[{"at": "middleware/compress.go:60", "has": "func Gzip() echo.MiddlewareFunc"}, {"at": "middleware/rewrite.go:40", "has": "func Rewrite(rules map[string]string) echo.MiddlewareFunc"}]` |  |  |  |  |  |  |
| Test helpers | funzionalità |  | Echo |  | The package github.com/labstack/echo/v5/echotest: builds an echo.Context and response recorder from a ContextConfig and loads test data files, for the tests of host applications. | echotest/context.go, echotest/reader.go | `[{"at": "echotest/context.go:75", "has": "func (conf ContextConfig) ToContext(t *testing.T) *echo.Context"}, {"at": "echotest/reader.go:26", "has": "func LoadBytes(t *testing.T, name string"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Echo |  | Unit, example and benchmark tests of the three packages, run with go test (with the race detector in CI and in make race). | bind_cache_test.go, bind_field_error_test.go, bind_test.go, binder_error_response_test.go, binder_external_test.go, binder_generic_test.go, binder_test.go, context_generic_test.go, context_test.go, dispatch_pool_test.go, echo_test.go, echotest/context_external_test.go, echotest/context_test.go, echotest/reader_external_test.go, echotest/reader_test.go, group_method_handling_test.go, group_test.go, httperror_external_test.go, httperror_test.go, ip_test.go, json_test.go, middleware/basic_auth_test.go, middleware/body_dump_security_test.go, middleware/body_dump_test.go, middleware/body_limit_test.go, middleware/compress_proxy_test.go, middleware/compress_test.go, middleware/context_timeout_test.go, middleware/cors_test.go, middleware/csrf_test.go, middleware/decompress_test.go, middleware/extractor_test.go, middleware/key_auth_test.go, middleware/method_override_test.go, middleware/middleware_test.go, middleware/proxy_identity_test.go, middleware/proxy_scheme_test.go, middleware/proxy_security_test.go, middleware/proxy_test.go, middleware/randomstring_bench_test.go, middleware/randomstring_concurrent_test.go, middleware/rate_limiter_context_test.go, middleware/rate_limiter_test.go, middleware/recover_test.go, middleware/redirect_test.go, middleware/request_id_test.go, middleware/request_logger_test.go, middleware/rewrite_test.go, middleware/secure_test.go, middleware/slash_test.go, middleware/static_percent_test.go, middleware/static_test.go, middleware/util_test.go, perf_bench_test.go, query_fastpath_test.go, renderer_test.go, response_test.go, rfc9457_test.go, route_syntax_test.go, route_test.go, router_concurrent_test.go, router_decode_once_test.go, router_test.go, scheme_test.go, server_test.go, static_encoded_separator_test.go, static_path_security_test.go, vhost_test.go | `[{"at": "echo_test.go:59", "has": "e := New()"}, {"at": "perf_bench_test.go:37", "has": "func BenchmarkServeHTTP_Static(b *testing.B)"}]` |  |  |  |  |  |  |
| Test fixtures | filesystem |  | Test suite |  | Static files, images, a test TLS certificate and key, and JSON test data that the tests read from disk. | _fixture, middleware/testdata, echotest/testdata | `[{"at": "middleware/static_test.go:624", "has": "os.DirFS(\"../_fixture/dist\")"}, {"at": "server_test.go:289", "has": "_fixture/certs/cert.pem"}]` |  |  |  |  |  |  |
| Build and CI automation | altro |  | Echo |  | The two GitHub Actions workflows, the Makefile of local checks, the golangci-lint settings and the Codecov settings. | .github, Makefile, .golangci.yaml, codecov.yml | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": "Makefile:4", "has": ".DEFAULT_GOAL := check"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Build and CI automation | Github Actions | Workflow CI: the race-enabled test matrix with coverage upload, and on pull requests a benchmark comparison of the base and the new code with benchstat. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:82", "has": "go test -race --coverprofile=coverage.coverprofile --covermode=atomic ./..."}, {"at": ".github/workflows/ci.yml:142", "has": "benchstat previous/benchmark.txt new/benchmark.txt"}]` | .github/workflows/ci.yml:47 |  |  |  |  |  |
| Checks workflow | altro |  | Build and CI automation | Github Actions | Workflow Checks: golint, staticcheck and govulncheck over all packages on the latest Go. | .github/workflows/checks.yml | `[{"at": ".github/workflows/checks.yml:78", "has": "staticcheck ./..."}, {"at": ".github/workflows/checks.yml:84", "has": "govulncheck ./..."}]` | .github/workflows/checks.yml:35 |  |  |  |  |  |
| Makefile | altro |  | Build and CI automation |  | Local targets: check (lint, vet, race), init, test, benchmark and test_version, which runs make init check in a golang Docker image. | Makefile | `[{"at": "Makefile:5", "has": "check: lint vet race"}, {"at": "Makefile:32", "has": "docker run --rm -it -v $(shell pwd):/project golang:$(goversion)"}]` |  |  |  |  |  |  |
| Host application | applicazione | unseen |  |  | The program built on Echo: its handlers answer the requests the framework routes to them. |  | `[{"at": "README.md:109", "has": "go get github.com/labstack/echo/v5"}, {"at": "echo.go:36", "has": "e.Start(\":8080\")"}]` | README.md:109, echo.go:24 | A Go program outside this repository that imports github.com/labstack/echo/v5, registers its handlers, middleware and validators and starts the server. |  |  |  |  |
| API client | attore | external |  |  | A person or program sending HTTP requests to a server built on Echo. |  | `[{"at": "README.md:149", "has": "curl http://localhost:8080/"}]` | README.md:149 |  |  |  |  |  |
| Contributor | attore | external |  |  | A maintainer or contributor of Echo who runs the local checks and pushes or opens pull requests on master. |  | `[{"at": ".github/workflows/ci.yml:4", "has": "push:"}]` | .github/workflows/ci.yml:4, Makefile:5 |  |  |  |  |  |
| Static files directory | filesystem | external |  |  | The file system Echo serves static files from: by default the working directory of the host process, or any fs.FS the host gives. |  | `[{"at": "echo.go:406", "has": "NewDefaultFS(dir)"}]` | echo.go:402, echo.go:406 |  |  |  |  |  |
| TLS certificate files | filesystem | external |  |  | Certificate and key files that StartTLS reads, from the working directory unless CertFilesystem is set. |  | `[{"at": "server.go:74", "has": "os.DirFS(\".\")"}]` | server.go:74, server.go:173 |  |  |  |  |  |
| Upstream servers | servizio o API | external |  |  | The HTTP or WebSocket servers given as ProxyTarget URLs, to which the proxy middleware forwards requests. |  | `[{"at": "middleware/proxy.go:91", "has": "type ProxyTarget struct"}]` | middleware/proxy.go:91, middleware/proxy.go:373 |  | provider | backend targets behind the reverse proxy | HTTP and WebSocket forwarding from the proxy middleware |  |
| Github Actions | servizio o API | external |  |  | Hosted CI that runs the CI and Checks workflows on master pushes and pull requests. |  | `[{"at": ".github/workflows/ci.yml:47", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/ci.yml:47, .github/workflows/checks.yml:35 |  | provider | continuous integration runner | workflow files triggered on push, pull request and manual dispatch | github.actions |
| Codecov | servizio o API | external |  |  | Receives the coverage profile of the ubuntu job on the latest Go and checks the project and patch thresholds. |  | `[{"at": ".github/workflows/ci.yml:95", "has": "uses: *codecov_action"}]` | .github/workflows/ci.yml:95, codecov.yml:1 |  | provider | test coverage reporting | coverage upload by a CI action, thresholds in codecov.yml | codecov |

## 4. Flows

### Route registration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Host application, Request dispatch, Router |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Host application | the host program registers its routes before it starts the server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Router | the route is stored in the tree and its RouteInfo returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | Request dispatch | method, path, handler and route middleware | chiama | echo.go:553 | func (e *Echo) GET(path string, h HandlerFunc |
| 2 | Request dispatch | Router | route to insert in the radix tree | chiama | echo.go:782 | ri, err := e.router.Add(route) |

### HTTP request handling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, HTTP server, Request dispatch, Router, Host application, Request context and binding, Responses and errors |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HTTP server | any request on a route the host application registered |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | API client | the handler's response, or the status and message of the error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | HTTP server | HTTP request | chiama | server.go:164 | server.Serve(listener) |
| 2 | HTTP server | Request dispatch | request and response writer | chiama | server.go:109 | Handler:  h, |
| 3 | Request dispatch | Router | request path and method to match | chiama | echo.go:874 | c.handler = e.router.Route(c) |
| 4 | Request dispatch | Host application | Context of the matched route | chiama | echo.go:430 | return c.handler(c) |
| 5 | Host application | Request context and binding | struct to fill from path, query, headers and body | chiama | context.go:460 | func (c *Context) Bind(i any) error |
| 6 | Request dispatch | Responses and errors | error returned by the chain | chiama | echo.go:881 | e.HTTPErrorHandler(c, err) |
| 7 | Responses and errors | API client | status code and JSON error body | trasferisce | echo.go:518 | cErr = c.JSON(code, result) |

### Static file serving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Request dispatch, Static files middleware, Static files directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request dispatch | GET on a route registered with Static, StaticFS, File or FileFS |
| rotta | Static files middleware | any request through the Static middleware |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | API client | the file, an index page, or 404 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Request dispatch | GET under a static prefix | chiama | echo.go:701 | func StaticDirectoryHandler(fileSystem fs.FS |
| 2 | Static files directory | Request dispatch | file metadata and content | legge | echo.go:727 | fs.Stat(fileSystem, name) |
| 3 | Request dispatch | API client | file content or a redirect to the directory with a slash | trasferisce | echo.go:737 | return fsFile(c, name, fileSystem) |
| 4 | API client | Static files middleware | request for a path under the middleware root | chiama | middleware/static.go:183 | func StaticWithConfig(config StaticConfig) |
| 5 | Static files directory | Static files middleware | file or index file | legge | middleware/static.go:288 | currentFS.Open(filePath) |

### Request authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, Authentication middleware, Host application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication middleware | a request on a route or group guarded by BasicAuth or KeyAuth |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | API client | 401 when the validator refuses; otherwise the request goes on to the handler |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Authentication middleware | Authorization header with Basic credentials or a key | chiama | middleware/basic_auth.go:120 | c.Request().Header[echo.HeaderAuthorization] |
| 2 | Authentication middleware | Host application | user and password, or key and its source | chiama | middleware/basic_auth.go:138 | config.Validator(c, string(before), string(after)) |
| 3 | Authentication middleware | Host application | key extracted from header, query, form or cookie | chiama | middleware/key_auth.go:174 | config.Validator(c, key, source) |
| 4 | Authentication middleware | API client | 401 Unauthorized | trasferisce | middleware/basic_auth.go:153 | return echo.ErrUnauthorized |

### Request rate limiting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | API client, Request guards, Visitor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request guards | a request through the RateLimiter middleware |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Visitor | the visitor's token bucket is consumed and stale visitors are removed |
| valore restituito | API client | 429 when the bucket is empty |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Request guards | request identified by the real IP | chiama | middleware/rate_limiter.go:64 | id := ctx.RealIP() |
| 2 | Visitor | Request guards | limiter of the identifier | legge | middleware/rate_limiter.go:273 | limiter, exists := store.visitors[identifier] |
| 3 | Request guards | Visitor | new limiter and last-seen time | scrive | middleware/rate_limiter.go:277 | store.visitors[identifier] = limiter |
| 4 | Request guards | API client | 429 Too Many Requests | trasferisce | middleware/rate_limiter.go:71 | return ErrRateLimitExceeded.Wrap(err) |

### Request forwarding to upstream

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Reverse proxy, Upstream servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Reverse proxy | a request through the Proxy middleware |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | API client | the upstream's response, or 502 when no target answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Reverse proxy | HTTP or WebSocket request | chiama | middleware/proxy.go:243 | func ProxyWithConfig(config ProxyConfig) echo.MiddlewareFunc |
| 2 | Reverse proxy | Upstream servers | request with X-Real-IP and X-Forwarded-Proto set | chiama | middleware/proxy.go:338 | proxyHTTP(c, tgt, config, clientIP, scheme).ServeHTTP(res, req) |
| 3 | Upstream servers | API client | upstream response relayed by the reverse proxy | trasferisce | middleware/proxy.go:373 | httputil.NewSingleHostReverseProxy(&targetURL) |

### HTTP server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Host application, HTTP server, TLS certificate files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Host application | e.Start, StartConfig.Start or StartConfig.StartTLS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | HTTP server | listener open and banner logged; on SIGINT or SIGTERM a graceful shutdown of up to 10 seconds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host application | HTTP server | address and the Echo handler | attiva | echo.go:910 | return sc.Start(ctx, e) |
| 2 | TLS certificate files | HTTP server | certificate and private key | legge | server.go:173 | fs.ReadFile(certFilesystem, v) |

### Test run in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Github Actions, CI workflow, Test suite, Core framework, Middleware library, Test helpers, Test fixtures, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull_request on master, or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | CI workflow | pass or fail of nine jobs (three OS by three Go versions) |
| cambio di stato | Codecov | coverage of the ubuntu job on Go 1.27 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | push or pull request on master | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Github Actions | CI workflow | matrix job for one OS and Go version | attiva | .github/workflows/ci.yml:47 | runs-on: ${{ matrix.os }} |
| 3 | CI workflow | Test suite | go test with race detector and coverage | attiva | .github/workflows/ci.yml:82 | go test -race |
| 4 | Test suite | Core framework | requests served by a new Echo instance | chiama | echo_test.go:59 | e := New() |
| 5 | Test suite | Middleware library | middleware under test | chiama | middleware/basic_auth_test.go:188 | mw := BasicAuthWithConfig( |
| 6 | Test suite | Test helpers | context configuration with a JSON body | chiama | echotest/context_external_test.go:13 | c := echotest.ContextConfig{ |
| 7 | Test fixtures | Test suite | static files to serve | legge | middleware/static_test.go:624 | os.DirFS("../_fixture/dist") |
| 8 | CI workflow | Codecov | coverage profile | trasferisce | .github/workflows/ci.yml:95 | uses: *codecov_action |

### Benchmark comparison of a pull request

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Github Actions, CI workflow, Test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull_request on master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | CI workflow | benchstat table of the differences, advisory only |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | pull request on master | attiva | .github/workflows/ci.yml:7 | pull_request: |
| 2 | Github Actions | CI workflow | benchmark job after the tests | attiva | .github/workflows/ci.yml:103 | if: github.event_name == 'pull_request' |
| 3 | CI workflow | Test suite | benchmarks of the base and of the new checkout | attiva | .github/workflows/ci.yml:138 | go test -run="-" -bench=".*" -benchtime=100ms -count=8 ./... |

### Static analysis in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Github Actions, Checks workflow, Core framework, Middleware library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull_request on master, or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Checks workflow | pass or fail of lint, static analysis and vulnerability scan |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | push or pull request on master | attiva | .github/workflows/checks.yml:4 | push: |
| 2 | Github Actions | Checks workflow | check job on the latest Go | attiva | .github/workflows/checks.yml:35 | runs-on: ubuntu-latest |
| 3 | Checks workflow | Core framework | golint and staticcheck over all packages | usa | .github/workflows/checks.yml:78 | staticcheck ./... |
| 4 | Checks workflow | Middleware library | known vulnerabilities of the code and its dependencies | usa | .github/workflows/checks.yml:84 | govulncheck ./... |

### Local checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Makefile, Test suite, Core framework |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Makefile | make check (the default goal), make test, make race or make test_version |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Makefile | pass or fail of lint, vet and race tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Makefile | make or make check | attiva | Makefile:5 | check: lint vet race |
| 2 | Makefile | Core framework | staticcheck, golint and go vet over the package list | usa | Makefile:12 | @staticcheck ${PKG_LIST} |
| 3 | Makefile | Test suite | go test with the race detector | attiva | Makefile:22 | @go test -race ${PKG_LIST} |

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

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/labstack/echo/v5 | library | . | go | go.mod | go.sum | go, makefile, yaml | `[{"tool": "go", "version": "1.25.0", "declared_in": "go.mod:3"}, {"tool": "go", "version": "1.25", "declared_in": ".github/workflows/ci.yml:45"}, {"tool": "go", "version": "1.26", "declared_in": ".github/workflows/ci.yml:45"}, {"tool": "go", "version": "1.27", "declared_in": ".github/workflows/ci.yml:45"}, {"tool": "go", "version": "1.27", "declared_in": ".github/workflows/ci.yml:21"}, {"tool": "go", "version": "1.27", "declared_in": ".github/workflows/checks.yml:21"}, {"tool": "go", "version": "1.25", "declared_in": "Makefile:30"}]` | go, net/http, log/slog, golang.org/x/time/rate, testify, golang.org/x/net, make, github-actions, codecov, golint, staticcheck, govulncheck, benchstat, docker, golangci-lint | `{"command": "go test -race --coverprofile=coverage.coverprofile --covermode=atomic ./...", "declared_in": ".github/workflows/ci.yml:82", "runner": "go test", "source": "ci"}` | no | Echo, a Go web framework library: router, context and binding, HTTP server, middleware and test helpers. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/ci.yml:47, .github/workflows/checks.yml:35 | github.actions | .github/workflows/ci.yml, .github/workflows/checks.yml |  |
|  | servizio o API | .github/workflows/ci.yml:95, codecov.yml:1 | codecov | .github/workflows/ci.yml:95 |  |
|  | altro | Makefile:32 | docker-hub | Makefile:32 | golang:$(goversion) image pulled by make test_version |
| Go module proxy | servizio o API | go.mod:5, .github/workflows/checks.yml:72, .github/workflows/ci.yml:126, Makefile:8 |  | .github/workflows/checks.yml:72, .github/workflows/checks.yml:77, .github/workflows/checks.yml:83, .github/workflows/ci.yml:126, Makefile:8, Makefile:9 | module downloads and go install ...@latest; no file names the host |
| Upstream servers | servizio o API | middleware/proxy.go:91 |  | middleware/proxy.go:338, middleware/proxy.go:373 | ProxyTarget URLs given by the host application |

## 9. Entry points

### route

None.

### main

None.

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/labstack/echo/v5 | SIGINT or SIGTERM ends the context of Echo.Start and starts a graceful shutdown of up to 10 seconds | echo.go::Start | echo.go:908 |
| github.com/labstack/echo/v5 | end of the StartConfig context triggers server.Shutdown | server.go::gracefulShutdown | server.go:182 |

### test

| module | at | symbol | runner | note |
| --- | --- | --- | --- | --- |
| github.com/labstack/echo/v5 | binder_external_test.go:17 | binder_external_test.go::ExampleValueBinder_BindErrors | go test |  |
| github.com/labstack/echo/v5 | binder_external_test.go:55 | binder_external_test.go::ExampleValueBinder_BindError | go test |  |
| github.com/labstack/echo/v5 | binder_external_test.go:91 | binder_external_test.go::ExampleValueBinder_CustomFunc | go test |  |
| github.com/labstack/echo/v5 | httperror_external_test.go:15 | httperror_external_test.go::ExampleDefaultHTTPErrorHandler | go test |  |
| github.com/labstack/echo/v5 | echo_test.go:58 | echo_test.go::TestEcho | go test | representative: 486 Test functions in the root package |
| github.com/labstack/echo/v5 | middleware/basic_auth_test.go:19 | middleware/basic_auth_test.go::TestBasicAuth | go test | representative: 275 Test functions in package middleware |
| github.com/labstack/echo/v5 | echotest/reader_external_test.go:15 | echotest/reader_external_test.go::TestLoadBytesOK | go test | representative: 14 Test functions in package echotest |
| github.com/labstack/echo/v5 | perf_bench_test.go:37 | perf_bench_test.go::BenchmarkServeHTTP_Static | go test | representative: 51 Benchmark functions |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Upstream servers | forwards the HTTP or WebSocket request to the balanced target through httputil.ReverseProxy | middleware/proxy.go:338 |
| codecov | uploads the coverage profile of the ubuntu job on the latest Go | .github/workflows/ci.yml:95 |
| github.actions | actions/setup-go installs the matrix Go version | .github/workflows/ci.yml:53 |
| Go module proxy | go install golang.org/x/perf/cmd/benchstat@latest | .github/workflows/ci.yml:126 |
| Go module proxy | go install golang.org/x/vuln/cmd/govulncheck@latest (also golint and staticcheck at lines 72 and 77) | .github/workflows/checks.yml:83 |
| docker-hub | docker run pulls golang:$(goversion) | Makefile:32 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/router/tree | in-memory radix tree of routes of a DefaultRouter | router.go:65 | entità | router.go::Add, router.go::Remove, echo.go::add | router.go::Route, router.go::Routes |
| memory/middleware/rate_limiter/visitors | in-memory map of visitors and their token-bucket limiters in RateLimiterMemoryStore | middleware/rate_limiter.go:171, middleware/rate_limiter.go:237 | entità | middleware/rate_limiter.go::AllowContext, middleware/rate_limiter.go::cleanupStaleVisitors | middleware/rate_limiter.go::AllowContext |
| cookie/csrf | CSRF token cookie kept by the client and compared with the token sent in a header, form or query | middleware/csrf.go:245 | entità | middleware/csrf.go:245 | middleware/csrf.go:186 |
| files/static | file system served by Static, StaticFS, File and the Static middleware; the working directory by default | echo.go:402, echo.go:406 | filesystem |  | echo.go::StaticDirectoryHandler, context.go::fsFile, middleware/static.go:288 |
| files/tls | certificate and key files read by StartTLS, from the working directory unless CertFilesystem is set | server.go:74 | filesystem |  | server.go::filepathOrContent |
| files/_fixture | test fixtures: static files, images, a test certificate and key, and JSON test data (the .pem files were not opened) | _fixture, middleware/testdata, echotest/testdata | filesystem |  | middleware/static_test.go:624, server_test.go:289, echo_test.go:157, echotest/context_external_test.go:14 |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| Go struct given to NewWithConfig: logger, error handler, router, filesystem, binder, validator, renderer, JSON serializer, IP and scheme extractors, form memory, static path unescaping, group 404 routes | echo.go:260 | echo.Config | echo.go:355 |  |
| Go struct of the server start: address, banner and port logging, TLS, listener, graceful timeout and callbacks | server.go:26 | echo.StartConfig | server.go:100 |  |
| workflow environment variable naming the Go version of the checks, the benchmark job and the coverage upload | .github/workflows/ci.yml:21, .github/workflows/checks.yml:21 | LATEST_GO_VERSION | .github/workflows/ci.yml:94, .github/workflows/ci.yml:122, .github/workflows/checks.yml:43 | 1.27 |
| make variable choosing the golang Docker image of test_version | Makefile:30 | goversion | Makefile:32 | 1.25 |
| make variable expanded by go list into PKG_LIST, the package list of lint, vet, test, race and benchmark | Makefile:1, Makefile:2 | PKG | Makefile:12, Makefile:16, Makefile:19, Makefile:22, Makefile:25 | github.com/labstack/echo |
| Codecov project and patch status thresholds of 1% | codecov.yml:1 | codecov thresholds |  |  |
| golangci-lint v2 configuration enabling revive's exported rule; no workflow or Makefile target runs golangci-lint | .golangci.yaml:1 | golangci-lint settings |  |  |

## 14. Commands the project declares

| kind | unit | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | note | in_daodan | shell | also_in | before | from_docs | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/labstack/echo/v5 |  | . | go, test, -race, --coverprofile=coverage.coverprofile, --covermode=atomic, ./... | ci | dichiarato | .github/workflows/ci.yml:82 | go test -race --coverprofile=coverage.coverprofile --covermode=atomic ./... | Runs the tests of the three packages with the race detector and writes a coverage profile, on ubuntu, macos and windows with Go 1.25, 1.26 and 1.27. | go test | unit | `{"tools": [{"name": "go", "at": ".github/workflows/ci.yml:53"}]}` | The ubuntu job on Go 1.27 then uploads the profile to Codecov (.github/workflows/ci.yml:95). Several tests read files under _fixture/ and middleware/testdata/ relative to the package folder. | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 |  | . | go, test, -run="-", -bench=".*", -benchtime=100ms, -count=8, ./..., >, benchmark.txt | ci | dichiarato | .github/workflows/ci.yml:138 | go test -run="-" -bench=".*" -benchtime=100ms -count=8 ./... > benchmark.txt | Runs only the benchmarks, eight times each for 100ms, and saves the output for a benchstat comparison. | go test | unit | `{"tools": [{"name": "go", "at": ".github/workflows/ci.yml:120"}]}` | Pull requests only: CI runs it in a checkout of the base branch (previous/) and of the pull request (new/), then compares them with benchstat (.github/workflows/ci.yml:142); the comparison never fails the build. | not measured | yes | .github/workflows/ci.yml:133 | `[{"root": ".", "argv": ["go", "install", "golang.org/x/perf/cmd/benchstat@latest"], "declared_in": ".github/workflows/ci.yml:126"}]` |  |  |
| tests | github.com/labstack/echo/v5 |  | . | make, check | project | dichiarato | Makefile:5 | check: lint vet race | The default goal: staticcheck and golint, go vet, then the race-enabled tests of every package. | go test | unit | `{"tools": [{"name": "make", "at": "Makefile:4"}, {"name": "go", "at": "Makefile:2"}, {"name": "staticcheck", "at": "Makefile:12"}, {"name": "golint", "at": "Makefile:13"}], "commands": [{"name": "make init", "at": "Makefile:7"}]}` |  | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 |  | . | make, test | project | dichiarato | Makefile:18 | test: ## Run tests | Runs the tests of every package of the module in short mode. | go test | unit | `{"tools": [{"name": "make", "at": "Makefile:18"}, {"name": "go", "at": "Makefile:19"}]}` |  | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 | Makefile:18 | . | go, test, -short, ${PKG_LIST} | project | dichiarato | Makefile:19 | @go test -short ${PKG_LIST} | The line of make test: go test -short over the packages that go list returns. | go test | unit | `{"tools": [{"name": "go", "at": "Makefile:19"}]}` | ${PKG_LIST} is a make variable (Makefile:2, go list over github.com/labstack/echo/...), not an environment variable; no test checks testing.Short, so -short runs every test. | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 |  | . | make, race | project | dichiarato | Makefile:21 | race: ## Run tests with data race detector | Runs the tests of every package with the race detector. | go test | unit | `{"tools": [{"name": "make", "at": "Makefile:21"}, {"name": "go", "at": "Makefile:22"}]}` |  | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 | Makefile:21 | . | go, test, -race, ${PKG_LIST} | project | dichiarato | Makefile:22 | @go test -race ${PKG_LIST} | The line of make race: go test -race over the module's packages. | go test | unit | `{"tools": [{"name": "go", "at": "Makefile:22"}]}` | ${PKG_LIST} is a make variable (Makefile:2), not an environment variable. | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 |  | . | make, benchmark | project | dichiarato | Makefile:24 | benchmark: ## Run benchmarks | Runs only the benchmarks of every package, with memory statistics. | go test | unit | `{"tools": [{"name": "make", "at": "Makefile:24"}, {"name": "go", "at": "Makefile:25"}]}` |  | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 | Makefile:24 | . | go, test, -run="-", -benchmem, -bench=".*", ${PKG_LIST} | project | dichiarato | Makefile:25 | @go test -run="-" -benchmem -bench=".*" ${PKG_LIST} | The line of make benchmark. | go test | unit | `{"tools": [{"name": "go", "at": "Makefile:25"}]}` | ${PKG_LIST} is a make variable (Makefile:2), not an environment variable. | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 |  | . | make, test_version | project | dichiarato | Makefile:31 | test_version: | Runs make init check inside the golang Docker image of the chosen Go version (1.25 by default). | go test | unit | `{"tools": [{"name": "make", "at": "Makefile:31"}, {"name": "docker", "at": "Makefile:32"}], "env": [{"name": "goversion", "at": "Makefile:30"}]}` |  | not measured |  |  |  |  |  |
| tests | github.com/labstack/echo/v5 | Makefile:31 | . | docker, run, --rm, -it, -v, $(shell pwd):/project, golang:$(goversion), /bin/sh, -c, cd /project && make init check | project | dichiarato | Makefile:32 | docker run --rm -it -v $(shell pwd):/project golang:$(goversion) | The line of make test_version: mounts the checkout into a golang container and runs make init check there. | go test | unit | `{"tools": [{"name": "docker", "at": "Makefile:32"}], "env": [{"name": "goversion", "at": "Makefile:30"}]}` | $(shell pwd) and $(goversion) are make expansions; -it asks for a terminal. | not measured | yes |  |  |  |  |
| tests | github.com/labstack/echo/v5 |  | . | go, test, ./middleware/... | project | dichiarato | CLAUDE.md:30 | go test ./middleware/... | Runs the tests of the middleware package only. | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  |  |  | yes | go.mod:1 |
| tests | github.com/labstack/echo/v5 |  | . | go, test, -race, ./... | project | dichiarato | CLAUDE.md:31 | go test -race ./... | Runs the tests of every package with the race detector, without coverage. | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  |  |  | yes | go.mod:1 |
| prepares | github.com/labstack/echo/v5 |  | . | make, init | project | dichiarato | Makefile:7 | init: | Installs golint and staticcheck, which make check and make lint need. |  |  | `{"tools": [{"name": "make", "at": "Makefile:7"}, {"name": "go", "at": "Makefile:8"}]}` |  | not measured |  |  |  |  |  |
| prepares | github.com/labstack/echo/v5 | Makefile:7 | . | go, install, golang.org/x/lint/golint@latest | project | dichiarato | Makefile:8 | @go install golang.org/x/lint/golint@latest | Installs the latest golint into GOBIN. |  |  | `{"tools": [{"name": "go", "at": "Makefile:8"}]}` |  | not measured |  |  |  |  |  |
| prepares | github.com/labstack/echo/v5 | Makefile:7 | . | go, install, honnef.co/go/tools/cmd/staticcheck@latest | project | dichiarato | Makefile:9 | @go install honnef.co/go/tools/cmd/staticcheck@latest | Installs the latest staticcheck into GOBIN. |  |  | `{"tools": [{"name": "go", "at": "Makefile:9"}]}` |  | not measured |  |  |  |  |  |
| prepares | github.com/labstack/echo/v5 |  | . | go, install, golang.org/x/perf/cmd/benchstat@latest | ci | dichiarato | .github/workflows/ci.yml:126 | go install golang.org/x/perf/cmd/benchstat@latest | Installs benchstat before the benchmark comparison of a pull request. |  |  | `{"tools": [{"name": "go", "at": ".github/workflows/ci.yml:120"}]}` |  | not measured |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LATEST_GO_VERSION | Go version of the checks job and of the benchmark job, and the matrix entry whose ubuntu job uploads coverage. | no |  | tests | .github/workflows/ci.yml:94, .github/workflows/ci.yml:122, .github/workflows/checks.yml:43 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:21", "how": "literal"}, {"where": "ci", "at": ".github/workflows/checks.yml:21", "how": "literal"}]` |
| goversion | Tag of the golang Docker image that make test_version runs in; given on the make command line or in the environment. | no | github.com/labstack/echo/v5 | tests | Makefile:32 | no | Makefile:30 |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| No runnable example, demo or command is in the repository; the host application, its routes and handlers are outside it. | The func main in echo.go:24 is inside the package doc comment and README.md:149 runs `go run .` on an example program the repository does not hold. |
| Documentation files (README.md, CHANGELOG.md, API_CHANGES_V5.md, ROADMAP.md, SECURITY.md, ADOPTERS.md, CLAUDE.md, LICENSE, llms.txt, llms-full.txt, middleware/DEVELOPMENT.md, .github/ISSUE_TEMPLATE.md, .github/SUPPORT.md), funding files (.github/FUNDING.yml, funding.json), logos (.github/assets) and editor and git settings (.editorconfig, .gitattributes, .gitignore) have no node of their own. | Documentation, metadata and repository settings, not code that runs. |
| The CSRF, CORS, secure-headers, body-limit, timeout, redirect, logging, recovery, body-dump, compression, rewrite, slash and method-override middleware have no flow of their own. | Each only changes headers or wraps the request on the way to the handler; their behaviour is part of HTTP request handling and none has an entry or store of its own besides the CSRF cookie, which the host's browser keeps. |
| Request logs and the startup banner go to standard output through log/slog; there is no log store node. | echo.go:403 builds a JSON slog handler on os.Stdout; where the output goes is the host process's choice. |
| The Go module proxy that `go install ...@latest` and module download reach in CI, and the golang Docker image of `make test_version`, are not nodes. | No file of the project names a registry host; they are tool defaults (Makefile:32 names only the image golang:$(goversion)). |
| .golangci.yaml and codecov.yml settings: no flow runs golangci-lint. | No workflow or Makefile target calls golangci-lint; codecov.yml is read by the Codecov service, not by the project. |
| Test certificate and key under _fixture/certs were not opened. | .pem files are treated as secrets; only the test code that names them (server_test.go:289) was read. |

### Of the graph

| what | class |
| --- | --- |
| no route is declared in the repository: every route is registered at run time by the host application through Echo.GET, Add, Group or Static; Group.Use also registers RouteNotFound routes at the group's own prefix (group.go:48 and group.go:51) | routes_registered_by_host |
| no main package and no runnable example: the func main of echo.go:24 is in the package doc comment and README.md:148 runs go run . on a program that is not in the repository | no_entry_program |
| test entry points are not enumerated: 486 Test functions in the root package, 275 in middleware, 14 in echotest, 51 Benchmark functions; the four Example functions are listed | not_enumerated |
| go.mod requires github.com/stretchr/testify and golang.org/x/net but only _test.go files import them; golang.org/x/time/rate is the only external import of library code (middleware/rate_limiter.go:15) | test_only_dependency |
| the Makefile's PKG is github.com/labstack/echo while the module is github.com/labstack/echo/v5; go list github.com/labstack/echo/... is expected to match the v5 packages, not verified by running it | not_verified |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/labstack/echo/v5 | the module github.com/labstack/echo/v5 is a library and nothing in the repository starts it | it has no main package and no example program; the func main of echo.go:24 is in the package doc comment, and the README's go run . (README.md:148) needs a program the repository does not hold | not_started |
|  | no whole-system start | the system is a library used by host applications outside the repository; there is nothing to start together | not_started |
| github.com/labstack/echo/v5 | no debug command or configuration | no .vscode/launch.json, dlv or similar is in the repository, and the module is not started, so no debug start can rest on a starts entry | no_debug |
| github.com/labstack/echo/v5 | make lint (Makefile:11, staticcheck and golint), make vet (Makefile:15, go vet), make help (Makefile:27); in CI golint, staticcheck and govulncheck (.github/workflows/checks.yml:73, 78, 84), benchstat (.github/workflows/ci.yml:142) and the Codecov upload (.github/workflows/ci.yml:95) | lint, vet, vulnerability scan, help text, benchmark comparison and coverage upload are none of the five kinds | other_kind |
|  | the system has no login | BasicAuth and KeyAuth (middleware/basic_auth.go:87, middleware/key_auth.go:122) are library middleware that a host application mounts with its own validator; the repository runs no server that asks for credentials | no_login |
| github.com/labstack/echo/v5 | a test certificate and private key are committed under _fixture/certs (read at server_test.go:289) and test credentials are written in middleware/basic_auth_test.go and middleware/key_auth_test.go | test fixtures; the .pem files and the credential values were not opened or copied | secret_in_source |
| github.com/labstack/echo/v5 | no builds command is declared | neither the workflows nor the Makefile run go build; go test and go vet compile the packages as part of the tests and checks | not_established |
