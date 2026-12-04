# Got (`got`)

Written by `python tests/references/case_pages.py` from the references in `examples/got/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/sindresorhus/got |
| commit | c196ad006b5c5c21717bafb93a384e68d2f33998 |
| licence | MIT |
| why | Got is a TypeScript ESM HTTP client library for Node.js (promise and stream APIs, its own HTTP/2 client and DNS cache, cacheable-request caching, pagination, hooks, diagnostics channels); the case proves a library published only as tsc output in dist/ that a prepare script builds on every install, with no lockfile (package-lock=false), node:test tests run through tsx under a 'test/*.ts' glob, type tests checked only by tsc, documentation examples and a package test that import the built dist/, a node:bench benchmark with its own HTTPS server, and a Node 26/24/22 CI matrix. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 47 |
| flows | 19 |
| flow steps | 132 |
| modules | 1 |
| entry points | 142 |
| routes joined to callers | 0 |
| external calls | 14 |
| stores | 7 |
| declared commands | 7 |
| proposed commands | 5 |
| environment variables | 6 |
| of which secret | 2 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Got | altro |  |  |  | Human-friendly HTTP request library for Node.js, written in TypeScript and published as tsc output, with its node:test suite, documentation examples, a node:bench benchmark and a GitHub Actions CI workflow. | . | `[{"at": "package.json:2", "has": "\"name\": \"got\""}, {"at": "package.json:4", "has": "Human-friendly and powerful HTTP request library for Node.js"}]` |  |  |  |  |  |
| HTTP client library | altro |  | Got |  | The TypeScript sources of the published package: the got function and its instances, the promise and stream interfaces, the request core, options, the HTTP/2 client, the DNS cache, pagination, errors, timeouts and diagnostics channels. npm ships only their compiled form, dist/source. | source | `[{"at": "source/index.ts:11", "has": "const got = create(defaults);"}, {"at": "package.json:25", "has": "\"dist/source\""}]` |  |  |  |  |  |
| Test suite | altro |  | Got |  | node:test suite of 124 top-level test files (test/*.ts, run through tsx), with helpers that start local HTTP, HTTPS, HTTP/2 and Unix socket servers, type tests checked by tsc and certificate and body fixtures. | test | `[{"at": "package.json:18", "has": "node --test --test-timeout=60000 'test/*.ts'"}, {"at": "test/helpers/test.ts:14", "has": "test as nodeTest"}]` |  |  |  |  |  |
| Benchmark | altro |  | Got |  | node:bench comparison of got (promise, stream, core) with request, node-fetch and node:https against a local HTTPS server on port 8081. | benchmark | `[{"at": "benchmark/index.ts:1", "has": "Start the HTTPS server with `node --import=tsx/esm benchmark/server.ts`"}, {"at": "benchmark/index.ts:7", "has": "import {bench as untypedBench} from 'node:bench';"}]` |  |  |  |  |  |
| Documentation examples | altro |  | Got |  | Six JavaScript examples that accompany the documentation; five import the built package from ../../dist/source/index.js and one imports got by name. xo ignores them; three are run by the tests. | documentation/examples | `[{"at": "package.json:115", "has": "documentation/examples/*"}, {"at": "documentation/examples/pagination.js:2", "has": "import got from '../../dist/source/index.js';"}]` |  |  |  |  |  |
| Package manifest | altro |  | Got |  | npm manifest with the exports to dist, the test, test:coverage, build, prepare and release scripts, the runtime and dev dependencies and the c8 and xo settings; .npmrc turns the lockfile off and the two tsconfig files drive type-checking and the build. | package.json, .npmrc, tsconfig.json, tsconfig.build.json | `[{"at": "package.json:22", "has": "\"prepare\": \"npm run build\""}, {"at": ".npmrc:1", "has": "package-lock=false"}, {"at": "tsconfig.build.json:2", "has": "\"extends\": \"./tsconfig.json\""}]` |  |  |  |  |  |
| CI workflow | altro |  | Got | Github Actions | GitHub Actions workflow that installs the dependencies (which builds the package through prepare) and runs npm run test on Node.js 26, 24 and 22 for every push and pull request. | .github/workflows/main.yml | `[{"at": ".github/workflows/main.yml:1", "has": "name: CI"}, {"at": ".github/workflows/main.yml:26", "has": "npm run test"}]` |  |  |  |  |  |
| Got instance API | funzionalità |  | HTTP client library |  | The default got instance and create(): the got(url, options) function, the get/post/put/patch/head/delete shortcuts, got.stream, got.extend with handlers and mutable defaults, and the public exports. | source/index.ts, source/create.ts, source/types.ts | `[{"at": "source/create.ts:194", "has": "const got: Got = ((url"}, {"at": "source/create.ts:197", "has": "got.extend = "}, {"at": "source/create.ts:418", "has": "got.stream = "}]` |  |  |  |  |  |
| Promise interface | funzionalità |  | HTTP client library |  | Wraps a request in a cancelable promise: buffers and parses the body, runs afterResponse hooks, restarts the request on retry, and offers the json/text/buffer shortcuts with optional Standard Schema validation. | source/as-promise, source/core/standard-schema.ts | `[{"at": "source/as-promise/index.ts:68", "has": "export default function asPromise"}, {"at": "source/as-promise/index.ts:268", "has": "request.once('retry'"}]` |  |  |  |  |  |
| Request stream core | funzionalità |  | HTTP client library |  | The Request duplex stream: sends the native request, uploads the body, follows redirects, applies cookies, wraps cacheable-request for caching, decompresses the response, reports progress, decides retries and their delay, and runs the request hooks. | source/core/index.ts, source/core/calculate-retry-delay.ts, source/core/utils/decompress-response.ts, source/core/utils/get-body-size.ts, source/core/utils/get-connection-header-tokens.ts, source/core/utils/is-client-request.ts, source/core/utils/is-non-replayable-body.ts, source/core/utils/is-unix-socket-url.ts, source/core/utils/proxy-events.ts, source/core/utils/strip-url-auth.ts, source/core/utils/weakable-map.ts | `[{"at": "source/core/index.ts:341", "has": "export default class Request extends Duplex"}, {"at": "source/core/index.ts:2818", "has": "private async _makeRequest()"}]` |  |  |  |  |  |
| Options normalization | funzionalità |  | HTTP client library |  | The Options class: validates and merges every option with the instance defaults, holds the default retry and pagination settings, builds the native request options and chooses the request function (http, https or the HTTP/2 client). | source/core/options.ts | `[{"at": "source/core/options.ts:1712", "has": "export default class Options"}, {"at": "source/core/options.ts:3739", "has": "getRequestFunction()"}]` |  |  |  |  |  |
| Response parsing | funzionalità |  | HTTP client library |  | Response type helpers: decodes the raw body as text, JSON or buffer according to responseType and encoding, and tells which responses have no body. | source/core/response.ts | `[{"at": "source/core/response.ts:204", "has": "export const parseBody"}]` |  |  |  |  |  |
| Pagination | funzionalità |  | HTTP client library |  | got.paginate, .each and .all: an async iterator that requests page after page, transforms each into items, filters them and stops at countLimit or requestLimit; by default the next page comes from the Link header. | source/create.ts::paginateEach, source/core/parse-link-header.ts | `[{"at": "source/create.ts:240", "has": "const paginateEach = (async function *"}, {"at": "source/core/parse-link-header.ts:40", "has": "export default function parseLinkHeader"}]` |  |  |  |  |  |
| HTTP/2 client | funzionalità |  | HTTP client library |  | The project's own HTTP/2 client on node:http2: negotiates h2 or http/1.1 with ALPN (with a protocol cache), keeps sessions in an Http2Agent and exposes an http.request-like interface. | source/core/utils/http2-client.ts | `[{"at": "source/core/utils/http2-client.ts:667", "has": "export class Http2Agent extends EventEmitter"}, {"at": "source/core/utils/http2-client.ts:1686", "has": "export const auto = async ("}]` |  |  |  |  |  |
| DNS cache | funzionalità |  | HTTP client library |  | The project's own DNS cache on node:dns: resolves A and AAAA records with their TTL, caches them in memory and falls back to dns.lookup; enabled with the dnsCache option. | source/core/utils/dns-cache.ts | `[{"at": "source/core/utils/dns-cache.ts:217", "has": "export default class DnsCache"}, {"at": "source/core/utils/dns-cache.ts:600", "has": "this.#resolver.resolve4(hostname, ttl)"}]` |  |  |  |  |  |
| Timeouts and timings | funzionalità |  | HTTP client library |  | Per-phase timeouts (lookup, connect, secureConnect, socket, send, response, read, request) and the timings of each request phase. | source/core/timed-out.ts, source/core/utils/timer.ts | `[{"at": "source/core/timed-out.ts:83", "has": "export default function timedOut"}, {"at": "source/core/utils/timer.ts:50", "has": "const timer = (request: ClientRequestWithTimings)"}]` |  |  |  |  |  |
| Errors | funzionalità |  | HTTP client library |  | RequestError and its subclasses (HTTPError, MaxRedirectsError, CacheError, UploadError, TimeoutError, ReadError, RetryError, AbortError, SchemaValidationError) with the request, response and timings attached; ParseError sits in source/core/response.ts. | source/core/errors.ts | `[{"at": "source/core/errors.ts:49", "has": "export class RequestError"}, {"at": "source/core/errors.ts:174", "has": "export class HTTPError"}]` |  |  |  |  |  |
| Diagnostics channels | funzionalità |  | HTTP client library |  | Seven node:diagnostics_channel channels (got:request:create, got:request:start, got:response:start, got:response:end, got:request:retry, got:request:error, got:response:redirect), published only when someone subscribes. | source/core/diagnostics-channel.ts | `[{"at": "source/core/diagnostics-channel.ts:7", "has": "diagnosticsChannel.channel('got:request:create')"}, {"at": "source/core/diagnostics-channel.ts:113", "has": "channel.publish("}]` |  |  |  |  |  |
| Test helpers and local servers | funzionalità |  | Test suite |  | The macro layer over node:test, the withServer family that starts Express HTTP, HTTPS (pem certificates), HTTP/2 and Unix socket servers with a got instance bound to them and optional fake timers, and runExample, which runs a documentation example against source/. | test/helpers | `[{"at": "test/helpers/with-server.ts:7", "has": "import got, {type Got, type ExtendOptions} from '../../source/index.js';"}, {"at": "test/helpers/create-http-test-server.ts:44", "has": "server.http.listen(0"}, {"at": "test/helpers/run-example.ts:11", "has": "export default async function runExample"}]` |  |  |  |  |  |
| Type tests | funzionalità |  | Test suite |  | expect-type assertions on the public types and hand-written module declarations for create-test-server, slow-stream and pem; outside the test/*.ts glob, so only tsc --noEmit checks them. | test/types | `[{"at": "test/types/exports.ts:1", "has": "import {expectTypeOf} from 'expect-type';"}, {"at": "test/types/create-test-server/index.d.ts:1", "has": "declare module 'create-test-server'"}]` |  |  |  |  |  |
| Test fixtures | filesystem |  | Test suite |  | Small body files the stream and upload tests read from disk; the folder also holds an expired test certificate and its key. | test/fixtures/ok, test/fixtures/stream-content-length | `[{"at": "test/post.ts:575", "has": "path.resolve('test/fixtures/ok')"}, {"at": "test/headers.ts:309", "has": "test/fixtures/stream-content-length"}]` |  |  |  |  |  |
| Documentation example tests | funzionalità |  | Test suite |  | Tests that run the pagination, advanced-creation and gh-got examples against local servers and check the code blocks of the pagination and plugin guides. | test/example-pagination.ts, test/example-pagination-guards.ts, test/example-size-limits.ts, test/example-size-limits-guards.ts, test/plugin-guide.ts, test/pagination-guide.ts, test/pagination-stop-example.ts | `[{"at": "test/example-pagination.ts:15", "has": "runExample('pagination.js'"}, {"at": "test/plugin-guide.ts:23", "has": "runExample('gh-got.js'"}]` |  |  |  |  |  |
| Package build test | funzionalità |  | Test suite |  | Tests that import the package by its own name, so they exercise the built dist/ through exports. | test/package-build.ts | `[{"at": "test/package-build.ts:5", "has": "import got, {AbortError} from 'got';"}]` |  |  |  |  |  |
| Benchmark server test | funzionalità |  | Test suite |  | Starts benchmark/server.ts and one sample of the got - promise benchmark as child processes, when ports 8080 and 8081 are free and Node.js supports --experimental-bench. | test/benchmark-server.ts | `[{"at": "test/benchmark-server.ts:10", "has": "the supplied HTTPS server serves the default benchmark URL"}, {"at": "test/benchmark-server.ts:17", "has": "for (const port of [8080, 8081])"}]` |  |  |  |  |  |
| Benchmark HTTPS server | servizio o API |  | Benchmark |  | HTTPS server with a self-signed localhost certificate from create-cert that answers every request with ok on port 8081. | benchmark/server.ts | `[{"at": "benchmark/server.ts:6", "has": "createCert({days: 365, commonName: 'localhost'})"}, {"at": "benchmark/server.ts:10", "has": ".listen(8081"}]` |  |  |  |  |  |
| Benchmark suite | funzionalità |  | Benchmark |  | node:bench cases that send 100 sequential requests per sample with got, request, node-fetch and node:https, plus the cost of normalizing got options. | benchmark/index.ts | `[{"at": "benchmark/index.ts:110", "has": "benchmark('got - promise'"}, {"at": "benchmark/index.ts:179", "has": "bench('got - normalize options'"}]` |  |  |  |  |  |
| Pagination example | applicazione |  | Documentation examples | Terminal | Script that pages through the commits of sindresorhus/got on the GitHub REST API and prints the first line of up to 50 commits of the last week. | documentation/examples/pagination.js | `[{"at": "documentation/examples/pagination.js:6", "has": "got.paginate('https://api.github.com/repos/sindresorhus/got/commits'"}, {"at": "documentation/examples/pagination.js:50", "has": "console.log(item.commit.message.split('\\n')[0]);"}]` |  |  |  |  |  |
| Instance composition example | applicazione |  | Documentation examples | Terminal | Script that merges six instances (logging, redirect control, size limits, no user agent, httpbin prefix, HMAC request signing) and uses them for a signed POST to httpbin and a size-limited download. | documentation/examples/advanced-creation.js | `[{"at": "documentation/examples/advanced-creation.js:106", "has": "const merged = got.extend("}, {"at": "documentation/examples/advanced-creation.js:116", "has": "merged.post('anything'"}]` |  |  |  |  |  |
| GitHub client plugin example | funzionalità |  | Documentation examples |  | Module that exports a got instance for the GitHub API with a token from the context or GITHUB_TOKEN, nicer errors and rate limit fields; the plugin guide builds it. | documentation/examples/gh-got.js | `[{"at": "documentation/examples/gh-got.js:16", "has": "prefixUrl: 'https://api.github.com'"}, {"at": "documentation/examples/gh-got.js:78", "has": "export default instance;"}]` |  |  |  |  |  |
| h2c example | applicazione |  | Documentation examples | Terminal | Script that starts a cleartext HTTP/2 server and requests it with an instance whose beforeRequest hook supplies an h2c session. | documentation/examples/h2c.js | `[{"at": "documentation/examples/h2c.js:36", "has": "options.h2session = getSession(options.url);"}, {"at": "documentation/examples/h2c.js:42", "has": "http2.createServer("}]` |  |  |  |  |  |
| Uppercase headers example | applicazione |  | Documentation examples | Terminal | Script that starts a local HTTP server and sends a request whose header names keep their case. | documentation/examples/uppercase-headers.js | `[{"at": "documentation/examples/uppercase-headers.js:58", "has": "await got(`http://localhost:${server.address().port}`"}, {"at": "documentation/examples/uppercase-headers.js:82", "has": ".listen(0, main);"}]` |  |  |  |  |  |
| RunKit example | applicazione |  | Documentation examples | Terminal | Snippet for the npm RunKit page that imports got by name and reads the position of the ISS from Open Notify. | documentation/examples/runkit-example.js | `[{"at": "documentation/examples/runkit-example.js:1", "has": "import got from 'got';"}, {"at": "documentation/examples/runkit-example.js:5", "has": "await got(issUrl).json()"}]` |  |  |  |  |  |
| Build output | filesystem | external |  |  | The dist folder that tsc writes (dist/source with JavaScript and declarations); ignored by Git, exported to callers and imported by the examples and the package build test. |  | `[{"at": "package.json:21", "has": "del-cli dist && tsc --project tsconfig.build.json"}, {"at": "package.json:11", "has": "\"default\": \"./dist/source/index.js\""}]` | package.json:21, tsconfig.json:4 |  |  |  |  |
| Calling program | applicazione | external |  |  | Any Node.js program that installs got from npm, imports it and receives its responses, streams, events and diagnostics messages. |  | `[{"at": "readme.md:78", "has": "import got from 'got';"}, {"at": "readme.md:80", "has": "await got.post('https://httpbin.org/anything'"}]` | readme.md:61, readme.md:78 | piattaforma di integrazione | Node.js program that imports got to make HTTP requests | in-process ESM import and calls of the got API, options, hooks and diagnostics channel subscriptions |  |
| Remote HTTP server | servizio o API | external |  |  | The server at the URL the calling program gives; it answers with status, headers and a body, redirects or errors. |  | `[{"at": "source/core/options.ts:3925", "has": "url.protocol === 'https:'"}, {"at": "source/core/index.ts:3169", "has": "function_!(url, this._requestOptions)"}]` | source/core/options.ts:3925, source/core/index.ts:3169 | piattaforma di integrazione | any HTTP/1.1, HTTPS or HTTP/2 server the calling program requests | HTTP requests over node:http, node:https, node:http2 or a Unix socket |  |
| DNS resolver | servizio o API | external |  |  | The system's DNS servers, queried through node:dns when the dnsCache option is on. |  | `[{"at": "source/core/utils/dns-cache.ts:241", "has": "new dnsPromises.Resolver()"}]` | source/core/utils/dns-cache.ts:241, source/core/utils/dns-cache.ts:600 | provider | hostname resolution for the DNS cache | node:dns Resolver resolve4/resolve6 queries with TTL and dns.lookup as fallback |  |
| Cache storage adapter | database | external |  |  | The cache option: an object with the Map interface or a Keyv store adapter in which cacheable-request keeps responses by RFC 7234 rules. |  | `[{"at": "source/core/options.ts:2670", "has": "set cache(value: string \| StorageAdapter \| boolean \| undefined)"}, {"at": "source/core/index.ts:2556", "has": "new CacheableRequest("}]` | source/core/options.ts:2670, source/core/index.ts:2556 | provider | storage of cached responses supplied by the calling program (a Map or a Keyv store adapter) | in-process get and set through cacheable-request and Keyv |  |
| Cookie jar | altro | external |  |  | The cookieJar option: an object with setCookie and getCookieString that keeps cookies between requests. |  | `[{"at": "source/core/options.ts:2324", "has": "set cookieJar(value"}, {"at": "source/core/index.ts:1501", "has": "setCookie(rawCookie, url!.toString())"}]` | source/core/options.ts:2324, source/core/index.ts:2882 | provider | cookie store supplied by the calling program, such as a tough-cookie CookieJar | in-process getCookieString and setCookie calls, promisified when callback-based |  |
| Terminal | dispositivo | external |  |  | The terminal on which the documentation examples print their output. |  | `[{"at": "documentation/examples/pagination.js:48", "has": "console.log('Last 50 commits from now to week ago:');"}]` | documentation/examples/pagination.js:48, documentation/examples/h2c.js:49 |  |  |  |  |
| Developer | attore | external |  |  | The contributor or maintainer who runs the tests, the build, the benchmark, the examples and the release. |  | `[{"at": "package.json:20", "has": "\"release\": \"np\""}, {"at": "benchmark/index.ts:1", "has": "and then run: node --import=tsx/esm --experimental-bench --bench benchmark/index.ts"}]` | package.json:18, package.json:20, benchmark/index.ts:1 |  |  |  |  |
| GitHub | servizio o API | external |  |  | Hosts sindresorhus/got, whose pushes and pull requests start the CI workflow. |  | `[{"at": "package.json:6", "has": "\"repository\": \"sindresorhus/got\""}, {"at": ".github/workflows/main.yml:21", "has": "actions/checkout@v7"}]` | package.json:6, package.json:7, .github/workflows/main.yml:21 | provider | source repository, pull requests and sponsorship | Git hosting and repository events | github |
| GitHub REST API | servizio o API | external |  |  | api.github.com, called only by two documentation examples; the tests replace it with a local server. |  | `[{"at": "documentation/examples/pagination.js:6", "has": "https://api.github.com/repos/sindresorhus/got/commits"}, {"at": "documentation/examples/gh-got.js:16", "has": "https://api.github.com"}]` | documentation/examples/pagination.js:6, documentation/examples/gh-got.js:16 | piattaforma di integrazione | source of the commits listed by the pagination example and target of the GitHub client plugin example | HTTPS JSON requests to api.github.com, with an optional token | github |
| httpbin | servizio o API | external |  |  | httpbin.org, which echoes the request back to the example. |  | `[{"at": "documentation/examples/advanced-creation.js:85", "has": "prefixUrl: 'https://httpbin.org/'"}]` | documentation/examples/advanced-creation.js:85, readme.md:80 | piattaforma di integrazione | public echo endpoint of the instance composition example and of the readme | HTTPS POST to httpbin.org/anything |  |
| DigitalOcean Spaces | servizio o API | external |  |  | The pop-iso.sfo2.cdn.digitaloceanspaces.com CDN. |  | `[{"at": "documentation/examples/advanced-creation.js:135", "has": "pop-iso.sfo2.cdn.digitaloceanspaces.com"}]` | documentation/examples/advanced-creation.js:135 | piattaforma di integrazione | host of the large file the instance composition example downloads to show the size limit | HTTPS GET of a Pop!_OS ISO, aborted after 1 MB | digitalocean |
| Open Notify | servizio o API | external |  |  | api.open-notify.org. |  | `[{"at": "documentation/examples/runkit-example.js:3", "has": "http://api.open-notify.org/iss-now.json"}]` | documentation/examples/runkit-example.js:3 | piattaforma di integrazione | source of the ISS position shown by the RunKit example | HTTP GET of iss-now.json |  |
| Github Actions | servizio o API | external |  |  | Runs the test job on ubuntu-latest for Node.js 26, 24 and 22. |  | `[{"at": ".github/workflows/main.yml:19", "has": "ubuntu-latest"}, {"at": ".github/workflows/main.yml:22", "has": "actions/setup-node@v7"}]` | .github/workflows/main.yml:2, .github/workflows/main.yml:10 | provider | CI runner for the test matrix | workflow YAML run on push and pull_request events | github.actions |
| npm | servizio o API | external |  |  | The npm registry from which CI installs the dependencies, to which np publishes got and from which callers install it. |  | `[{"at": ".github/workflows/main.yml:25", "has": "npm install"}, {"at": "readme.md:61", "has": "npm install got"}]` | .github/workflows/main.yml:25, readme.md:61, package.json:20 | provider | package registry of the dependencies and of the published package | npm install at build time; np publishes the package; callers install it | npm |

## 4. Flows

### HTTP request with the promise API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Got instance API, Request stream core, Options normalization, Timeouts and timings, Remote HTTP server, Promise interface, Response parsing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | got(url, options) or a shortcut such as got.post(url, {json}) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Calling program | the response, or its body with .json(), .text() or .buffer(), or a RequestError |
| state change | Remote HTTP server | the request received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Got instance API | URL and options | chiama | source/create.ts:194 | const got: Got = ((url |
| 2 | Got instance API | Request stream core | URL, options and instance defaults | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 3 | Request stream core | Options normalization | URL, options and defaults to validate and merge | chiama | source/core/index.ts:445 | new Options(url, options, defaults) |
| 4 | Got instance API | Promise interface | the request to wrap in a promise | chiama | source/create.ts:148 | asPromise(request) |
| 5 | Request stream core | Options normalization | the request function for the protocol | chiama | source/core/index.ts:3120 | options.getRequestFunction() |
| 6 | Request stream core | Timeouts and timings | the client request and the delays of each phase | chiama | source/core/index.ts:1949 | timedOut(request, requestTimeouts, url!) |
| 7 | Request stream core | Remote HTTP server | HTTP request with headers and body | chiama | source/core/index.ts:3169 | function_!(url, this._requestOptions) |
| 8 | Remote HTTP server | Request stream core | status, headers and body of the response | legge | source/core/index.ts:1923 | private async _onResponse(response: IncomingMessageWithTimings) |
| 9 | Request stream core | Promise interface | response event with the decompressed response | legge | source/as-promise/index.ts:104 | request.once('response' |
| 10 | Promise interface | Response parsing | raw body with responseType and encoding | chiama | source/as-promise/index.ts:118 | parseBody(response, options.responseType |
| 11 | Promise interface | Calling program | response object or parsed body | legge | source/as-promise/index.ts:101 | resolve(request.options.resolveBodyOnly |

### HTTP request with the stream API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Got instance API, Request stream core, Remote HTTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | got.stream(url, options) or got.stream.post(url), piped from or to another stream |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Calling program | a duplex stream that emits response, data, downloadProgress and uploadProgress |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Got instance API | URL and stream options | chiama | source/create.ts:418 | got.stream =  |
| 2 | Got instance API | Request stream core | URL and options with isStream set | chiama | source/create.ts:419 | makeRequest(url, options, defaults.options, true) |
| 3 | Request stream core | Remote HTTP server | HTTP request with the piped upload body | chiama | source/core/index.ts:3169 | function_!(url, this._requestOptions) |
| 4 | Remote HTTP server | Request stream core | response headers and body chunks | legge | source/core/index.ts:1923 | private async _onResponse(response: IncomingMessageWithTimings) |
| 5 | Request stream core | Calling program | decompressed body chunks and progress events | legge | source/core/index.ts:845 | this.push(data) |

### Redirect following

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Remote HTTP server, Request stream core, Options normalization, Calling program |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Remote HTTP server | a redirect status (301, 302, 303, 307, 308) with Location |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Remote HTTP server | the request repeated at the new location, until maxRedirects |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Remote HTTP server | Request stream core | 3xx response with a Location header | legge | source/core/index.ts:1244 | const isRedirect = Boolean(redirectLocation && redirectCodes.has(statusCode)) |
| 2 | Request stream core | Options normalization | options of the next hop, with method and credentials adjusted | chiama | source/core/index.ts:1552 | new Options(undefined, undefined, this.options) |
| 3 | Request stream core | Calling program | redirect event with the next options and the response | legge | source/core/index.ts:1753 | this.emit('redirect', updatedOptions, typedResponse) |
| 4 | Request stream core | Remote HTTP server | request to the new location | chiama | source/core/index.ts:1761 | await this._makeRequest(); |

### Automatic retry

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Remote HTTP server, Request stream core, Errors, Promise interface |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Remote HTTP server | a retriable status code or network error within retry.limit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Remote HTTP server | the request sent again after the delay of calculateRetryDelay or retry.calculateDelay |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Remote HTTP server | Request stream core | error status or network failure | legge | source/core/index.ts:1923 | private async _onResponse(response: IncomingMessageWithTimings) |
| 2 | Request stream core | Errors | the response of an unsuccessful status | chiama | source/core/index.ts:1781 | new HTTPError(typedResponse) |
| 3 | Request stream core | Promise interface | retry event with the attempt count and the error, after the computed delay | legge | source/as-promise/index.ts:268 | request.once('retry' |
| 4 | Promise interface | Request stream core | new request for the next attempt | chiama | source/as-promise/index.ts:75 | new Request(undefined, undefined, defaultOptions, retrySource) |
| 5 | Request stream core | Remote HTTP server | the same request again | chiama | source/core/index.ts:3169 | function_!(url, this._requestOptions) |

### Pagination of a listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Pagination, Got instance API, Request stream core, Remote HTTP server, Promise interface, Options normalization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | for await (const item of got.paginate(url, {pagination})) or got.paginate.all(url) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Calling program | the items of every page until paginate returns false, countLimit or requestLimit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Pagination | URL and pagination options | chiama | source/create.ts:410 | got.paginate = paginateEach |
| 2 | Pagination | Got instance API | request of the current page | chiama | source/create.ts:287 | await got(undefined, undefined, normalizedOptions) |
| 3 | Got instance API | Request stream core | options of the page | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 4 | Request stream core | Remote HTTP server | request of the page | chiama | source/core/index.ts:3169 | function_!(url, this._requestOptions) |
| 5 | Remote HTTP server | Request stream core | page body and Link header | legge | source/core/index.ts:1923 | private async _onResponse(response: IncomingMessageWithTimings) |
| 6 | Request stream core | Promise interface | page response | legge | source/as-promise/index.ts:104 | request.once('response' |
| 7 | Promise interface | Pagination | page response to transform into items | legge | source/create.ts:290 | await pagination.transform!(response) |
| 8 | Pagination | Options normalization | response whose Link header gives the next page | chiama | source/create.ts:333 | await pagination.paginate!({ |
| 9 | Options normalization | Pagination | raw Link header to parse | chiama | source/core/options.ts:1486 | parseLinkHeader(rawLinkHeader) |
| 10 | Pagination | Calling program | items of each page | legge | source/create.ts:308 | yield item as T; |

### Protocol negotiation over HTTP/2

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, hardware |
| nodes | Calling program, Got instance API, Request stream core, Options normalization, HTTP/2 client, Remote HTTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | got(url, {http2: true}) for an https: URL |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Remote HTTP server | request served over HTTP/2 when the server offers h2, otherwise over HTTP/1.1 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Got instance API | HTTPS URL with the http2 option | chiama | source/create.ts:194 | const got: Got = ((url |
| 2 | Got instance API | Request stream core | URL and options | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 3 | Request stream core | Options normalization | request for the request function of an https: URL | chiama | source/core/index.ts:3120 | options.getRequestFunction() |
| 4 | Options normalization | HTTP/2 client | choice of the HTTP/2 client when http2 is on or an h2session is given | usa | source/core/options.ts:3926 | http2Client.auto |
| 5 | Request stream core | HTTP/2 client | native request options with ALPN protocols h2 and http/1.1 | chiama | source/core/index.ts:3169 | function_!(url, this._requestOptions) |
| 6 | HTTP/2 client | Remote HTTP server | TLS handshake with ALPN | chiama | source/core/utils/http2-client.ts:389 | tls.connect(port, hostname, tlsOptions) |
| 7 | HTTP/2 client | Remote HTTP server | HTTP/2 session and stream, or an HTTP/1.1 request when h2 is not agreed | chiama | source/core/utils/http2-client.ts:929 | http2.connect(entry.origin |

### DNS lookup caching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Calling program, Options normalization, DNS cache, DNS resolver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | a request with the dnsCache option |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | DNS cache | addresses cached until their TTL ends, served to later connections |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Options normalization | dnsCache: true or a DnsCache instance | chiama | source/core/options.ts:2523 | set dnsCache(value |
| 2 | Options normalization | DNS cache | lookup function for the native request | chiama | source/core/options.ts:3717 | getDnsCacheLookup(internals.dnsCache) |
| 3 | DNS resolver | DNS cache | A and AAAA records with their TTL | legge | source/core/utils/dns-cache.ts:600 | this.#resolver.resolve4(hostname, ttl) |

### Response caching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, dati |
| nodes | Calling program, Got instance API, Request stream core, Cache storage adapter, Remote HTTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | got(url, {cache: new Map()}) or with a Keyv adapter |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Calling program | a response with isFromCache true or false |
| state change | Cache storage adapter | the response stored by its caching headers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Got instance API | request with the cache option | chiama | source/create.ts:194 | const got: Got = ((url |
| 2 | Got instance API | Request stream core | URL and options | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 3 | Request stream core | Cache storage adapter | cacheable responses keyed by method and URL | scrive | source/core/index.ts:2556 | new CacheableRequest( |
| 4 | Cache storage adapter | Request stream core | fresh cached response, emitted without a request | legge | source/core/index.ts:2746 | emit('cacheableResponse', response) |
| 5 | Request stream core | Remote HTTP server | request or revalidation when the entry is missing or stale | chiama | source/core/index.ts:2727 | cacheableStore.get((options as any).cache)!( |

### Cookie exchange

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Calling program, Got instance API, Request stream core, Cookie jar, Remote HTTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | got(url, {cookieJar}) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cookie jar | cookies of the response stored for later requests, redirects included |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Got instance API | request with the cookieJar option | chiama | source/create.ts:194 | const got: Got = ((url |
| 2 | Got instance API | Request stream core | URL and options | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 3 | Cookie jar | Request stream core | Cookie header for the URL | legge | source/core/index.ts:2882 | cookieJar.getCookieString(options.url!.toString()) |
| 4 | Request stream core | Remote HTTP server | request with the Cookie header | chiama | source/core/index.ts:3169 | function_!(url, this._requestOptions) |
| 5 | Remote HTTP server | Request stream core | set-cookie headers | legge | source/core/index.ts:1923 | private async _onResponse(response: IncomingMessageWithTimings) |
| 6 | Request stream core | Cookie jar | each set-cookie value with the response URL | scrive | source/core/index.ts:1501 | setCookie(rawCookie, url!.toString()) |

### Diagnostics channel publication

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Request stream core, Diagnostics channels, Calling program |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Request stream core | any request while a subscriber listens on a got:* channel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | Calling program | its subscriber (logging, tracing, metrics) receives the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request stream core | Diagnostics channels | request id, URL, method and headers at creation | chiama | source/core/index.ts:463 | publishRequestCreate(() => ({ |
| 2 | Request stream core | Diagnostics channels | response start, end, retry, redirect and error events with timings | chiama | source/core/index.ts:1350 | publishResponseStart(() => ({ |
| 3 | Diagnostics channels | Calling program | message on the got:* channel it subscribed to | chiama | source/core/diagnostics-channel.ts:113 | channel.publish( |

### Recent commit listing example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Pagination example, Pagination, Got instance API, Request stream core, GitHub REST API, Promise interface, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | the script documentation/examples/pagination.js is run after the build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | up to 50 commit titles of the last week |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Pagination example | start of the example script | attiva | documentation/examples/pagination.js:49 | for await (const item of iterator) |
| 2 | Pagination example | Pagination | commits URL with page-number paginate, Bourne transform, countLimit 50, backoff 1000 and requestLimit 10 | chiama | documentation/examples/pagination.js:6 | got.paginate( |
| 3 | Pagination | Got instance API | request of the current page | chiama | source/create.ts:287 | await got(undefined, undefined, normalizedOptions) |
| 4 | Got instance API | Request stream core | options of the page | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 5 | Request stream core | GitHub REST API | GET /repos/sindresorhus/got/commits?page=n | chiama | documentation/examples/pagination.js:6 | https://api.github.com/repos/sindresorhus/got/commits |
| 6 | GitHub REST API | Request stream core | page of commits as JSON | legge | source/core/index.ts:1923 | private async _onResponse(response: IncomingMessageWithTimings) |
| 7 | Request stream core | Promise interface | page response | legge | source/as-promise/index.ts:104 | request.once('response' |
| 8 | Promise interface | Pagination | page response to transform | legge | source/create.ts:290 | await pagination.transform!(response) |
| 9 | Pagination | Pagination example | commits while shouldContinue holds | legge | source/create.ts:308 | yield item as T; |
| 10 | Pagination example | Terminal | first line of each commit message | scrive | documentation/examples/pagination.js:50 | console.log(item.commit.message.split('\n')[0]); |

### Signed request example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Instance composition example, Got instance API, Request stream core, httpbin, Promise interface, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | the script documentation/examples/advanced-creation.js is run after the build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | the echoed headers, with a sign header and without user-agent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Instance composition example | start of the example script | attiva | documentation/examples/advanced-creation.js:116 | await merged.post('anything' |
| 2 | Instance composition example | Got instance API | six instances merged into one | chiama | documentation/examples/advanced-creation.js:106 | const merged = got.extend( |
| 3 | Instance composition example | Got instance API | POST anything with a body and a signing secret in the context | chiama | documentation/examples/advanced-creation.js:116 | merged.post('anything' |
| 4 | Got instance API | Request stream core | merged options and handlers | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 5 | Request stream core | httpbin | POST https://httpbin.org/anything with the sign header and no user agent | chiama | documentation/examples/advanced-creation.js:85 | prefixUrl: 'https://httpbin.org/' |
| 6 | httpbin | Request stream core | echo of the request as JSON | legge | source/core/index.ts:1923 | private async _onResponse(response: IncomingMessageWithTimings) |
| 7 | Request stream core | Promise interface | echo response | legge | source/as-promise/index.ts:104 | request.once('response' |
| 8 | Promise interface | Instance composition example | parsed JSON echo | legge | documentation/examples/advanced-creation.js:121 | }).json(); |
| 9 | Instance composition example | Terminal | headers httpbin received | scrive | documentation/examples/advanced-creation.js:123 | console.log(headers); |

### Download size limit example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Instance composition example, Got instance API, Request stream core, DigitalOcean Spaces, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | the script documentation/examples/advanced-creation.js is run after the build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | Exceeded the download limit of 1048576 bytes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Instance composition example | start of the example script | attiva | documentation/examples/advanced-creation.js:135 | await merged( |
| 2 | Instance composition example | Got instance API | ISO URL with a 1 MB downloadLimit in the context | chiama | documentation/examples/advanced-creation.js:135 | await merged( |
| 3 | Got instance API | Request stream core | merged options and handlers | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 4 | Request stream core | DigitalOcean Spaces | GET of the Pop!_OS ISO | chiama | documentation/examples/advanced-creation.js:135 | pop-iso.sfo2.cdn.digitaloceanspaces.com |
| 5 | DigitalOcean Spaces | Request stream core | ISO bytes | legge | source/core/index.ts:1923 | private async _onResponse(response: IncomingMessageWithTimings) |
| 6 | Request stream core | Instance composition example | downloadProgress events | chiama | documentation/examples/advanced-creation.js:56 | promiseOrStream.on('downloadProgress' |
| 7 | Instance composition example | Terminal | message of the download limit error | scrive | documentation/examples/advanced-creation.js:143 | console.log(error.message); |

### Cleartext HTTP/2 example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, h2c example, Got instance API, Request stream core, HTTP/2 client, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | the script documentation/examples/h2c.js is run after the build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | headers and body {} of the HTTP/2 response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | h2c example | start of the example script | attiva | documentation/examples/h2c.js:46 | server.listen(async () => { |
| 2 | h2c example | Got instance API | request of the local h2c URL | chiama | documentation/examples/h2c.js:48 | await instance(url) |
| 3 | Got instance API | Request stream core | URL and options | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 4 | h2c example | Request stream core | h2session set by the beforeRequest hook | scrive | documentation/examples/h2c.js:36 | options.h2session = getSession(options.url); |
| 5 | Request stream core | HTTP/2 client | request on the given session | chiama | source/core/index.ts:3169 | function_!(url, this._requestOptions) |
| 6 | HTTP/2 client | h2c example | HTTP/2 stream to the example's server | chiama | source/core/utils/http2-client.ts:1698 | return request(options, callback); |
| 7 | h2c example | Terminal | response headers and body | scrive | documentation/examples/h2c.js:49 | console.log(headers, body); |

### Test run in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, CI workflow, npm, Package manifest, Build output, Test suite, Type tests, Test helpers and local servers, Got instance API, Documentation example tests, Package build test, Benchmark server test |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push or pull_request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Github Actions | pass or fail of xo, tsc and the node:test suite on each Node.js version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push or pull request event | attiva | .github/workflows/main.yml:4 | pull_request |
| 2 | Github Actions | CI workflow | one test job per Node.js version (26, 24, 22) | attiva | .github/workflows/main.yml:14 | node-version: |
| 3 | GitHub | CI workflow | repository checkout | legge | .github/workflows/main.yml:21 | actions/checkout@v7 |
| 4 | npm | CI workflow | runtime and dev dependencies, resolved without a lockfile | legge | .github/workflows/main.yml:25 | npm install |
| 5 | CI workflow | Package manifest | npm install, whose prepare script builds the package | chiama | .github/workflows/main.yml:25 | npm install |
| 6 | Package manifest | Build output | dist/source compiled by tsc | scrive | package.json:21 | tsc --project tsconfig.build.json |
| 7 | CI workflow | Package manifest | npm run test | chiama | .github/workflows/main.yml:26 | npm run test |
| 8 | Type tests | Package manifest | type assertions checked by tsc --noEmit | legge | package.json:18 | tsc --noEmit |
| 9 | Package manifest | Test suite | top-level test files run by node --test through tsx | attiva | package.json:18 | NODE_OPTIONS='--import=tsx/esm' node --test |
| 10 | Test suite | Test helpers and local servers | a local server and a got instance per test | chiama | test/helpers.ts:5 | import withServer from './helpers/with-server.js'; |
| 11 | Test helpers and local servers | Got instance API | requests to the local servers | chiama | test/helpers/with-server.ts:7 | from '../../source/index.js' |
| 12 | Package manifest | Documentation example tests | example and guide tests in the test/*.ts glob | attiva | package.json:18 | 'test/*.ts' |
| 13 | Package manifest | Package build test | package build test in the test/*.ts glob | attiva | package.json:18 | 'test/*.ts' |
| 14 | Build output | Package build test | the built package, imported by its own name | legge | test/package-build.ts:5 | from 'got'; |
| 15 | Package manifest | Benchmark server test | benchmark server test in the test/*.ts glob | attiva | package.json:18 | 'test/*.ts' |

### Documentation example verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Documentation example tests, Test helpers and local servers, Pagination example, Instance composition example, GitHub client plugin example |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Documentation example tests | npm test runs test/example-*.ts, test/plugin-guide.ts and the guide tests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Documentation example tests | assertions on the output of each example |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation example tests | Test helpers and local servers | pagination.js with the GitHub URL replaced by a local server | chiama | test/example-pagination.ts:15 | runExample('pagination.js' |
| 2 | Documentation example tests | Test helpers and local servers | advanced-creation.js with httpbin replaced by a local server | chiama | test/example-size-limits.ts:35 | runExample('advanced-creation.js' |
| 3 | Documentation example tests | Test helpers and local servers | gh-got.js with api.github.com replaced by a local server | chiama | test/plugin-guide.ts:23 | runExample('gh-got.js' |
| 4 | Pagination example | Test helpers and local servers | example source text | legge | test/helpers/run-example.ts:12 | documentation/examples/${filename} |
| 5 | Instance composition example | Test helpers and local servers | example source text | legge | test/helpers/run-example.ts:12 | documentation/examples/${filename} |
| 6 | GitHub client plugin example | Test helpers and local servers | example source text | legge | test/helpers/run-example.ts:12 | documentation/examples/${filename} |
| 7 | Test helpers and local servers | Pagination example | script with the dist import rewritten to source/index.ts, run with node --import=tsx/esm --eval | attiva | test/helpers/run-example.ts:21 | '--import=tsx/esm', '--input-type=module', '--eval', script |
| 8 | Test helpers and local servers | Instance composition example | rewritten script run with SECRET set | attiva | test/helpers/run-example.ts:24 | SECRET |
| 9 | Test helpers and local servers | GitHub client plugin example | rewritten script run with tsx | attiva | test/helpers/run-example.ts:21 | '--eval', script |
| 10 | Test helpers and local servers | Documentation example tests | stdout of the example | legge | test/helpers/run-example.ts:27 | return stdout; |

### Package build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Package manifest, HTTP client library, Build output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | npm install (prepare) or npm run build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build output | dist/source/index.js and index.d.ts, the targets of exports |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Package manifest | npm install or npm run build | attiva | package.json:22 | "prepare": "npm run build" |
| 2 | HTTP client library | Package manifest | TypeScript sources of source/ compiled by tsc | legge | package.json:21 | tsc --project tsconfig.build.json |
| 3 | Package manifest | Build output | dist removed, then dist/source written with JavaScript and declarations | scrive | package.json:21 | del-cli dist && tsc |

### Package release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Package manifest, Build output, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | npm run release on the maintainer's machine |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | npm | a new got version on the registry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Package manifest | npm run release | attiva | package.json:20 | "release": "np" |
| 2 | Build output | Package manifest | files packed: dist/source | legge | package.json:25 | "dist/source" |
| 3 | Package manifest | npm | package tarball published by np | trasferisce | package.json:20 | "release": "np" |

### Benchmark run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Benchmark HTTPS server, Benchmark suite, Got instance API, Request stream core, Benchmark server test |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | the two commands of the comment at the top of benchmark/index.ts |
| comando | Benchmark server test | npm test runs test/benchmark-server.ts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Benchmark suite | operations per second of each case reported by node:bench |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Benchmark HTTPS server | node --import=tsx/esm benchmark/server.ts | attiva | benchmark/index.ts:1 | node --import=tsx/esm benchmark/server.ts |
| 2 | Developer | Benchmark suite | node --import=tsx/esm --experimental-bench --bench benchmark/index.ts | attiva | benchmark/index.ts:1 | --experimental-bench --bench benchmark/index.ts |
| 3 | Benchmark server test | Benchmark HTTPS server | server started as a child process | attiva | test/benchmark-server.ts:54 | 'benchmark/server.ts' |
| 4 | Benchmark server test | Benchmark suite | one sample of got - promise | attiva | test/benchmark-server.ts:72 | --bench-name-pattern=^got - promise$ |
| 5 | Benchmark suite | Got instance API | 100 sequential requests per sample | chiama | benchmark/index.ts:111 | await got(url, gotOptions); |
| 6 | Benchmark suite | Request stream core | requests through the Request class directly | chiama | benchmark/index.ts:119 | new Request(url, gotOptions) |
| 7 | Got instance API | Request stream core | URL and options | chiama | source/create.ts:106 | new Request(requestInput, requestOptions, defaultOptions) |
| 8 | Request stream core | Benchmark HTTPS server | HTTPS GET to 127.0.0.1:8081 with certificate checks off | chiama | benchmark/index.ts:28 | new URL('https://127.0.0.1:8081') |
| 9 | Benchmark HTTPS server | Request stream core | ok | legge | benchmark/server.ts:9 | response.end('ok'); |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| got | . | npm | package.json |  | typescript, javascript, json, yaml | `[{"tool": "node", "version": ">=22", "declared_in": "package.json:15"}, {"tool": "node", "version": "26", "declared_in": ".github/workflows/main.yml:15"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/main.yml:16"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/main.yml:17"}]` | node, esm, typescript, npm, node:http, node:https, node:http2, node:dns, node:diagnostics_channel, cacheable-request, keyv, decompress-response, @sindresorhus/is, responselike, lowercase-keys, type-fest, byte-counter, chunk-data, uint8array-extras, standard schema, node:test, tsx, c8, xo, del-cli, np, express, body-parser, pem, sinon, @sinonjs/fake-timers, expect-type, tough-cookie, get-stream, tempy, node:bench, create-cert, request, node-fetch, @hapi/bourne, github-actions, axios, bluebird, then-busboy, quick-lru, readable-stream, slow-stream, delay, create-test-server | `{"command": "xo && tsc --noEmit && NODE_OPTIONS='--import=tsx/esm' node --test --test-timeout=60000 'test/*.ts'", "declared_in": "package.json:18", "runner": "node:test", "source": "project"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| Github Actions | servizio o API | .github/workflows/main.yml:1 | github.actions | .github/workflows/main.yml |
| GitHub | servizio o API | package.json:6, package.json:7 | github | .github/workflows/main.yml:21 |
| npm | servizio o API | package.json:20, .npmrc:1 | npm | .github/workflows/main.yml:25, package.json:20 |
| Remote HTTP server | servizio o API | source/core/options.ts:3925 |  | source/core/index.ts:3169, source/core/utils/http2-client.ts:389, source/core/utils/http2-client.ts:929 |
| DNS resolver | servizio o API | source/core/utils/dns-cache.ts:241 |  | source/core/utils/dns-cache.ts:600 |
| GitHub REST API | servizio o API | documentation/examples/pagination.js:6, documentation/examples/gh-got.js:16 | github | documentation/examples/pagination.js:6, documentation/examples/gh-got.js:16, test/cache.ts:1113 |
| httpbin | servizio o API | documentation/examples/advanced-creation.js:85 |  | documentation/examples/advanced-creation.js:116 |
| DigitalOcean Spaces | servizio o API | documentation/examples/advanced-creation.js:135 | digitalocean | documentation/examples/advanced-creation.js:135 |
| Open Notify | servizio o API | documentation/examples/runkit-example.js:3 |  | documentation/examples/runkit-example.js:5 |

## 9. Entry points

### public_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| got | Default export: the got instance created from the default Options, with shortcuts, stream, paginate and extend | source/index.ts::got | source/index.ts:13 |
| got | create(defaults), which builds a new instance | source/create.ts::create | source/index.ts:29 |
| got | Options class and its types | source/core/options.ts::Options | source/index.ts:15 |
| got | Request duplex stream class and the request events and progress types | source/core/index.ts::Request | source/index.ts:19 |
| got | RequestError and every error subclass | source/core/errors.ts::RequestError | source/index.ts:20 |
| got | Diagnostics channel message types and publish helpers | source/core/diagnostics-channel.ts::publishRequestCreate | source/index.ts:22 |
| got | Default retry delay function | source/core/calculate-retry-delay.ts::calculateRetryDelay | source/index.ts:25 |
| got | Link header parser used by the default pagination | source/core/parse-link-header.ts::parseLinkHeader | source/index.ts:30 |
| got | Types of the promise interface | source/as-promise/types.ts::RequestPromise | source/index.ts:27 |

### main

| module | what | at |
| --- | --- | --- |
| got | HTTPS benchmark server on port 8081, started with node --import=tsx/esm benchmark/server.ts | benchmark/server.ts:10 |
| got | node:bench suite, started with node --import=tsx/esm --experimental-bench --bench benchmark/index.ts | benchmark/index.ts:110 |
| got | Pagination example, top-level await over got.paginate | documentation/examples/pagination.js:49 |
| got | Instance composition example, top-level await | documentation/examples/advanced-creation.js:116 |
| got | Cleartext HTTP/2 example, local server then request | documentation/examples/h2c.js:46 |
| got | Uppercase headers example, local server then request | documentation/examples/uppercase-headers.js:82 |
| got | RunKit example, top-level await | documentation/examples/runkit-example.js:5 |

### test

| module | at | runner | tests |
| --- | --- | --- | --- |
| got | test/abort.ts | node:test | 39 |
| got | test/after-response-retry-cancellation-guards.ts | node:test | 2 |
| got | test/after-response-retry-cancellation.ts | node:test | 2 |
| got | test/after-response-retry-signature-guards.ts | node:test | 1 |
| got | test/agent.ts | node:test | 11 |
| got | test/arguments.ts | node:test | 120 |
| got | test/benchmark-server.ts | node:test | 1 |
| got | test/body-view-comparison-guards.ts | node:test | 2 |
| got | test/body-view-comparison.ts | node:test | 1 |
| got | test/cache-response-ownership.ts | node:test | 1 |
| got | test/cache-write-errors.ts | node:test | 5 |
| got | test/cache-write-guards.ts | node:test | 1 |
| got | test/cache.ts | node:test | 92 |
| got | test/connection-header-tokens.ts | node:test | 4 |
| got | test/cookie-error-cancellation-guards.ts | node:test | 1 |
| got | test/cookies.ts | node:test | 54 |
| got | test/create.ts | node:test | 116 |
| got | test/custom-request-response-guards.ts | node:test | 1 |
| got | test/decompression-errors.ts | node:test | 1 |
| got | test/decompression-guards.ts | node:test | 3 |
| got | test/diagnostics-channel.ts | node:test | 42 |
| got | test/direct-response-read-timeout-guards.ts | node:test | 2 |
| got | test/direct-response-read-timeout.ts | node:test | 2 |
| got | test/direct-response-unused-upload-guards.ts | node:test | 5 |
| got | test/direct-response-unused-upload.ts | node:test | 1 |
| got | test/dns-cache-fallback.ts | node:test | 4 |
| got | test/dns-cache-integration.ts | node:test | 14 |
| got | test/dns-cache.ts | node:test | 66 |
| got | test/early-307-redirects.ts | node:test | 14 |
| got | test/encoding.ts | node:test | 9 |
| got | test/error-hook-cancellation-guards.ts | node:test | 2 |
| got | test/error-hook-cancellation.ts | node:test | 1 |
| got | test/error-hook-cleanup.ts | node:test | 1 |
| got | test/error-ownership-guards.ts | node:test | 3 |
| got | test/error-ownership.ts | node:test | 1 |
| got | test/error-stack-assignment-guards.ts | node:test | 2 |
| got | test/error-stack-assignment.ts | node:test | 2 |
| got | test/error.ts | node:test | 71 |
| got | test/example-pagination-guards.ts | node:test | 1 |
| got | test/example-pagination.ts | node:test | 1 |
| got | test/example-size-limits-guards.ts | node:test | 2 |
| got | test/example-size-limits.ts | node:test | 2 |
| got | test/extend-options-instance-guards.ts | node:test | 1 |
| got | test/extend-options-instance.ts | node:test | 4 |
| got | test/finished-custom-request-guards.ts | node:test | 1 |
| got | test/finished-custom-requests.ts | node:test | 3 |
| got | test/follow-up-mutation-order-guards.ts | node:test | 1 |
| got | test/follow-up-option-snapshots.ts | node:test | 5 |
| got | test/get-unix-socket-path.ts | node:test | 6 |
| got | test/gzip.ts | node:test | 37 |
| got | test/header-option-mutation-collisions.ts | node:test | 1 |
| got | test/header-option-mutation-guards.ts | node:test | 2 |
| got | test/header-proxy-ownership-guards.ts | node:test | 2 |
| got | test/header-proxy-ownership.ts | node:test | 1 |
| got | test/headers.ts | node:test | 60 |
| got | test/helpers.ts | node:test | 1 |
| got | test/hooks.ts | node:test | 232 |
| got | test/http.ts | node:test | 37 |
| got | test/http2-agent-ownership.ts | node:test | 7 |
| got | test/http2-early-response-uploads.ts | node:test | 3 |
| got | test/http2-protocol-cache.ts | node:test | 1 |
| got | test/http2-request-header-names-guards.ts | node:test | 1 |
| got | test/http2-request-header-names.ts | node:test | 2 |
| got | test/http2-request-host-guards.ts | node:test | 1 |
| got | test/http2-request-host.ts | node:test | 1 |
| got | test/https.ts | node:test | 190 |
| got | test/infinite-loop-issue.ts | node:test | 1 |
| got | test/late-agent-replacement-guards.ts | node:test | 3 |
| got | test/late-agent-replacement.ts | node:test | 1 |
| got | test/late-response-piping-guards.ts | node:test | 4 |
| got | test/late-response-piping.ts | node:test | 2 |
| got | test/merge-instances.ts | node:test | 15 |
| got | test/no-body-status-codes.ts | node:test | 10 |
| got | test/normalize-arguments.ts | node:test | 137 |
| got | test/options-accessors-guards.ts | node:test | 3 |
| got | test/package-build.ts | node:test | 2 |
| got | test/pagination-guide.ts | node:test | 1 |
| got | test/pagination-offset-example.ts | node:test | 1 |
| got | test/pagination-options.ts | node:test | 23 |
| got | test/pagination-prefix-only-guards.ts | node:test | 4 |
| got | test/pagination-prefix-only.ts | node:test | 3 |
| got | test/pagination-stop-example.ts | node:test | 1 |
| got | test/pagination.ts | node:test | 157 |
| got | test/parse-link-header.ts | node:test | 25 |
| got | test/plugin-guide.ts | node:test | 1 |
| got | test/post.ts | node:test | 69 |
| got | test/progress-final-cancellation.ts | node:test | 2 |
| got | test/progress-listener-errors.ts | node:test | 4 |
| got | test/progress-listener-initial-guards.ts | node:test | 1 |
| got | test/progress.ts | node:test | 35 |
| got | test/promise.ts | node:test | 57 |
| got | test/read-timeout-timer.ts | node:test | 3 |
| got | test/redirect-event-mutation-guards.ts | node:test | 5 |
| got | test/redirect-event-preparation-guards.ts | node:test | 2 |
| got | test/redirects.ts | node:test | 176 |
| got | test/request-timeout.ts | node:test | 24 |
| got | test/response-close.ts | node:test | 5 |
| got | test/response-parse.ts | node:test | 82 |
| got | test/response-type-example.ts | node:test | 1 |
| got | test/retry-attempt-count.ts | node:test | 17 |
| got | test/retry-cancellation-error-guards.ts | node:test | 1 |
| got | test/retry-cancellation-errors.ts | node:test | 1 |
| got | test/retry.ts | node:test | 125 |
| got | test/shortcut-accept-guards.ts | node:test | 2 |
| got | test/shortcut-accept.ts | node:test | 2 |
| got | test/shortcut-response-guards.ts | node:test | 3 |
| got | test/shortcut-response-ownership.ts | node:test | 2 |
| got | test/stream-retry-option-update-guards.ts | node:test | 1 |
| got | test/stream-retry-option-updates.ts | node:test | 6 |
| got | test/stream.ts | node:test | 144 |
| got | test/test-registration.ts | node:test | 2 |
| got | test/timed-out.ts | node:test | 6 |
| got | test/timeout.ts | node:test | 108 |
| got | test/timer-utils.ts | node:test | 23 |
| got | test/timing-error-completion-guards.ts | node:test | 2 |
| got | test/timing-error-completion.ts | node:test | 1 |
| got | test/timings.ts | node:test | 18 |
| got | test/unix-prefix-mutation-guards.ts | node:test | 2 |
| got | test/unix-prefix-mutations.ts | node:test | 1 |
| got | test/unix-socket.ts | node:test | 33 |
| got | test/upload-error-ownership-guards.ts | node:test | 1 |
| got | test/upload-error-ownership.ts | node:test | 5 |
| got | test/weakable-map.ts | node:test | 1 |
| got | test/zstd.ts | node:test | 10 |

### workflow

| module | what | at |
| --- | --- | --- |
| got | GitHub Actions CI on push and pull_request: npm install (which builds through prepare) and npm run test on Node.js 26, 24 and 22 | .github/workflows/main.yml:2 |

### lifecycle

| module | what | at |
| --- | --- | --- |
| got | prepare script: npm run build runs on every npm install in the checkout | package.json:22 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | checks out the repository with actions/checkout@v7 | .github/workflows/main.yml:21 |
| github.actions | installs the Node.js version of the matrix with actions/setup-node@v7 | .github/workflows/main.yml:22 |
| npm | installs the dependencies from the npm registry, without a lockfile | .github/workflows/main.yml:25 |
| npm | np publishes the package (release script) | package.json:20 |
| Remote HTTP server | sends the request through the chosen request function (http.request, https.request, the HTTP/2 client, a custom request or the cacheable-request wrapper) | source/core/index.ts:3169 |
| Remote HTTP server | opens a TLS connection offering h2 and http/1.1 by ALPN | source/core/utils/http2-client.ts:389 |
| Remote HTTP server | opens an HTTP/2 session for the origin | source/core/utils/http2-client.ts:929 |
| DNS resolver | resolves A or AAAA records with TTL for the DNS cache | source/core/utils/dns-cache.ts:600 |
| github | pages through GET https://api.github.com/repos/sindresorhus/got/commits | documentation/examples/pagination.js:6 |
| github | instance whose prefixUrl is https://api.github.com | documentation/examples/gh-got.js:16 |
| github | GET of api.github.com/repos/octocat/Spoon-Knife in a test marked test.skip | test/cache.ts:1113 |
| httpbin | signed POST to https://httpbin.org/anything | documentation/examples/advanced-creation.js:116 |
| digitalocean | GET of a Pop!_OS ISO from a DigitalOcean Spaces CDN, aborted past 1 MB | documentation/examples/advanced-creation.js:135 |
| Open Notify | GET of http://api.open-notify.org/iss-now.json | documentation/examples/runkit-example.js:5 |

## 12. Stores

| store | kind | declared_in | writes | reads | note |
| --- | --- | --- | --- | --- | --- |
| cache | caller-supplied response cache (Map interface or Keyv store adapter) | source/core/options.ts:2670 | source/core/index.ts:2556 | source/core/index.ts:2727, source/core/index.ts:2746 | cacheable-request stores and revalidates responses inside its own code; got wraps the native request function in it and keeps one wrapper per cache in cacheableStore. |
| cacheableStore | in-memory WeakableMap of cacheable-request wrappers per cache object | source/core/index.ts:179 | source/core/index.ts:2690 | source/core/index.ts:2552, source/core/index.ts:2727 |  |
| cookieJar | caller-supplied cookie jar (tough-cookie or a promise-based jar) | source/core/options.ts:2324 | source/core/index.ts:1501 | source/core/index.ts:2882 |  |
| dns-cache | in-memory Map of resolved addresses with expiry, or a store given to DnsCache | source/core/utils/dns-cache.ts:237 | source/core/utils/dns-cache.ts:528 | source/core/utils/dns-cache.ts:479, source/core/utils/dns-cache.ts:557 |  |
| http2-protocol-cache | module-level Map of the ALPN protocol agreed per origin | source/core/utils/http2-client.ts:96 | source/core/utils/http2-client.ts:132 | source/core/utils/http2-client.ts:349 |  |
| http2-sessions | Map of open HTTP/2 sessions per origin in each Http2Agent | source/core/utils/http2-client.ts:671 | source/core/utils/http2-client.ts:1050 | source/core/utils/http2-client.ts:808, source/core/utils/http2-client.ts:1027 |  |
| dist | build output folder written by tsc, ignored by Git | tsconfig.json:4 | package.json:21 | package.json:11, test/package-build.ts:5, documentation/examples/pagination.js:2 |  |

## 13. Configuration

| kind | declared_in | key | value | reads | note |
| --- | --- | --- | --- | --- | --- |
| package.json entry points | package.json:9 | exports | types ./dist/source/index.d.ts, default ./dist/source/index.js | test/package-build.ts:5, documentation/examples/runkit-example.js:1 |  |
| package.json published files | package.json:24 | files | dist/source |  |  |
| npm setting | .npmrc:1 | package-lock | false |  |  |
| TypeScript settings | tsconfig.json:2 | compilerOptions | extends @sindresorhus/tsconfig; outDir dist; target es2024; include source, test, benchmark | package.json:18 |  |
| TypeScript build settings | tsconfig.build.json:2 | tsconfig.build.json | extends tsconfig.json; rootDir .; types node; lib adds dom; include source only | package.json:21 |  |
| coverage settings | package.json:101 | c8 | reporters text, html and lcov; excludes test/** and dist/** | package.json:19 |  |
| linter settings | package.json:112 | xo | ignores documentation/examples/*; about 45 rules off | package.json:18 |  |
| environment variable | package.json:18 | NODE_OPTIONS | --import=tsx/esm, set by the test scripts | package.json:18, package.json:19 |  |
| environment variable | documentation/examples/advanced-creation.js:93 | SECRET |  | documentation/examples/advanced-creation.js:93 | Signing key of the instance composition example when the context gives none; test/helpers/run-example.ts:24 sets a test value. |
| environment variable | documentation/examples/gh-got.js:23 | GITHUB_TOKEN |  | documentation/examples/gh-got.js:23, test/cache.ts:1108 | Optional token of the GitHub client plugin example and of a skipped cache test. |
| environment variable | test/timeout.ts:841 | CI |  | test/timeout.ts:841 | Widens a timing margin in one timeout test; test/benchmark-server.ts:52 removes it for the child processes. |
| environment variable | test/http.ts:30 | TRAVIS_DIST |  | test/http.ts:30 | Skips the IPv6 tests on Travis bionic and focal images. |
| environment variable | test/retry.ts:2578 | TZ |  | test/retry.ts:2578 | Set and restored by a retry test that checks Retry-After dates across time zones. |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | shell | env | from_docs | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | got |  | . | npm, run, test | ci | dichiarato | .github/workflows/main.yml:26 | run: npm run test | Runs the package's test script (xo, tsc --noEmit, the node:test suite through tsx) on Node.js 26, 24 and 22 in CI. | node:test | integration | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:25"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/main.yml:22"}]}` | The matrix is at .github/workflows/main.yml:14-17 on ubuntu-latest; the job is not fail-fast. npm install runs the prepare script first, so dist/ exists when test/package-build.ts runs. | not measured |  |  |  |  |  |
| tests | got |  | . | xo, &&, tsc, --noEmit, &&, NODE_OPTIONS='--import=tsx/esm', node, --test, --test-timeout=60000, 'test/*.ts' | project | dichiarato | package.json:18 | node --test --test-timeout=60000 'test/*.ts' | Lints with xo, type-checks source, test and benchmark with tsc, then runs every top-level test file with node --test and the tsx loader. | node:test | integration |  | `{"tools": [{"name": "node", "at": "package.json:15"}], "commands": [{"name": "npm install", "at": ".github/workflows/main.yml:25"}], "env": [{"name": "NODE_OPTIONS", "at": "package.json:18"}]}` | The tests start their own local HTTP, HTTPS, HTTP/2 and Unix socket servers (test/helpers); test/package-build.ts needs the built dist/, and test/benchmark-server.ts needs ports 8080 and 8081 free and --experimental-bench, or it skips. The example tests (test/example-*.ts, test/plugin-guide.ts) run the Pagination example and the Instance composition example against local servers. | not measured | yes | `{"NODE_OPTIONS": "--import=tsx/esm"}` |  |  |  |
| tests | got |  | . | xo, &&, tsc, --noEmit, &&, NODE_OPTIONS='--import=tsx/esm', c8, node, --test, --test-timeout=60000, 'test/*.ts' | project | dichiarato | package.json:19 | c8 node --test --test-timeout=60000 'test/*.ts' | The same lint, type-check and test run under c8 coverage (npm run test:coverage). | node:test | integration |  | `{"tools": [{"name": "node", "at": "package.json:15"}], "commands": [{"name": "npm install", "at": ".github/workflows/main.yml:25"}], "env": [{"name": "NODE_OPTIONS", "at": "package.json:19"}]}` | c8 writes text, html and lcov reports and excludes test/** and dist/** (package.json:101-111). No workflow runs it. | not measured | yes | `{"NODE_OPTIONS": "--import=tsx/esm"}` |  |  |  |
| prepares | got |  | . | npm, install | ci | dichiarato | .github/workflows/main.yml:25 | run: npm install | Installs the dependencies before the tests in CI; npm then runs the prepare script, which builds dist/. |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/main.yml:22"}], "files": [{"name": ".npmrc", "at": ".npmrc:1"}]}` | .npmrc turns the lockfile off, so versions resolve from the ranges of package.json at each install. The install runs project code: prepare = npm run build = del-cli dist && tsc. | not measured |  |  |  |  |  |
| prepares | got |  | . | npm, run, build | project | dichiarato | package.json:22 | "prepare": "npm run build" | npm lifecycle script that builds the package after every npm install in the checkout and before npm publish. |  |  |  |  | It is what makes dist/ exist for test/package-build.ts and the documentation examples. | not measured |  |  |  |  |  |
| builds | got |  | . | del-cli, dist, &&, tsc, --project, tsconfig.build.json | project | dichiarato | package.json:21 | del-cli dist && tsc --project tsconfig.build.json | Deletes dist and compiles source/ to dist/source (JavaScript and declarations), the files exports and files point at. |  |  |  | `{"commands": [{"name": "npm install", "at": ".github/workflows/main.yml:25"}], "files": [{"name": "tsconfig.build.json", "at": "tsconfig.build.json:2"}]}` |  | not measured | yes |  |  |  |  |
| starts | got | Benchmark HTTPS server | . | node, --import=tsx/esm, benchmark/server.ts | project | dichiarato | benchmark/index.ts:1 | node --import=tsx/esm benchmark/server.ts | Starts the HTTPS server with a self-signed localhost certificate that the benchmark requests. |  |  |  | `{"tools": [{"name": "node", "at": "package.json:15"}], "commands": [{"name": "npm install", "at": ".github/workflows/main.yml:25"}]}` | Written only in the comment at the top of benchmark/index.ts; test/benchmark-server.ts:54 starts the same file with process.execPath and --import=tsx/esm. | not measured |  |  | yes | 8081 | benchmark/server.ts:10 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | before | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | got | Pagination example | . | node, documentation/examples/pagination.js | proposal | proposto | Lists the first line of up to 50 commits of the last week of sindresorhus/got from the GitHub REST API. | The example is an ESM script with top-level await that imports the built ../../dist/source/index.js and the devDependency @hapi/bourne; npm install builds dist/ through prepare, and nothing in the project names a command for it. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:25"}]` | `{"tools": [{"name": "node", "at": "package.json:15"}]}` | documentation/examples/pagination.js:2, documentation/examples/pagination.js:49, package.json:8, package.json:22, package.json:65 | Needs network access to api.github.com and is subject to its unauthenticated rate limit. | not measured |
| starts | got | Instance composition example | . | node, documentation/examples/advanced-creation.js | proposal | proposto | Sends a signed POST to httpbin.org and prints the echoed headers, then shows the 1 MB download limit on an ISO from DigitalOcean Spaces. | The example is an ESM script with top-level await that imports the built ../../dist/source/index.js, and nothing in the project names a command for it. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:25"}]` | `{"tools": [{"name": "node", "at": "package.json:15"}]}` | documentation/examples/advanced-creation.js:3, documentation/examples/advanced-creation.js:116, package.json:8, package.json:22 | Needs network access to httpbin.org and pop-iso.sfo2.cdn.digitaloceanspaces.com. | not measured |
| starts | got | h2c example | . | node, documentation/examples/h2c.js | proposal | proposto | Starts a cleartext HTTP/2 server on an ephemeral port, requests it over an h2c session and prints the headers and body. | The example is an ESM script that imports the built ../../dist/source/index.js and runs on its own local server, and nothing in the project names a command for it. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:25"}]` | `{"tools": [{"name": "node", "at": "package.json:15"}]}` | documentation/examples/h2c.js:2, documentation/examples/h2c.js:46, package.json:8, package.json:22 | server.listen() without a port: the port is chosen by the operating system and the script closes the server itself. | not measured |
| starts | got | Uppercase headers example | . | node, documentation/examples/uppercase-headers.js | proposal | proposto | Starts a local HTTP server on an ephemeral port and prints the headers it received with their original case. | The example is an ESM script that imports the built ../../dist/source/index.js and runs on its own local server, and nothing in the project names a command for it. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:25"}]` | `{"tools": [{"name": "node", "at": "package.json:15"}]}` | documentation/examples/uppercase-headers.js:2, documentation/examples/uppercase-headers.js:82, package.json:8, package.json:22 |  | not measured |
| starts | got | RunKit example | . | node, documentation/examples/runkit-example.js | proposal | proposto | Prints the current position of the ISS from api.open-notify.org. | The snippet imports got by name, which Node resolves inside the package through its own exports to the built dist/, and nothing in the project names a command for it. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:25"}]` | `{"tools": [{"name": "node", "at": "package.json:15"}]}` | documentation/examples/runkit-example.js:1, documentation/examples/runkit-example.js:5, package.json:9, package.json:22 | Needs network access to api.open-notify.org over plain HTTP. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_OPTIONS | Loads the tsx ESM loader so that node --test runs the TypeScript test files. | no | got | tests | package.json:18, package.json:19 | yes |  | `[{"where": "script", "at": "package.json:18", "how": "literal"}, {"where": "script", "at": "package.json:19", "how": "literal"}]` |  |
| SECRET | HMAC key with which the instance composition example signs its requests. | yes | got | tests, starts | documentation/examples/advanced-creation.js:93 | no |  | `[{"where": "script", "at": "test/helpers/run-example.ts:24", "how": "literal"}]` | request signing in the instance composition example when the context gives no secret |
| GITHUB_TOKEN | GitHub token sent as the authorization header when present; test/plugin-guide.ts:25 rewrites the read in gh-got.js into a literal test token instead of setting the variable. | yes | got | tests | documentation/examples/gh-got.js:23, test/cache.ts:1108 | no |  |  | authenticated GitHub API requests of the GitHub client plugin example and of a skipped cache test |
| CI | Widens the timing margin of one timeout test on CI; the benchmark server test removes it for its child processes. | no | got | tests | test/timeout.ts:841 | no |  |  |  |
| TRAVIS_DIST | Skips the IPv6 tests on the Travis bionic and focal images. | no | got | tests | test/http.ts:30 | no |  |  |  |
| TZ | Time zone, set and restored by a retry test that checks Retry-After dates across time zones. | no | got | tests | test/retry.ts:2578 | no |  | `[{"where": "script", "at": "test/retry.ts:2579", "how": "variable"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  | token | process.env.GITHUB_TOKEN | The GitHub client plugin example sends GITHUB_TOKEN (or a token from the request context) to api.github.com; it is optional, and the plugin guide test replaces it with a local server and a test value. | GitHub REST API | documentation/examples/gh-got.js:23 | `{"from": "external", "env": ["GITHUB_TOKEN"]}` |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Documentation, media and repository metadata (readme.md, documentation/*.md, documentation/migration-guides/, maintainer.md, license, .github/ISSUE_TEMPLATE/, .github/PULL_REQUEST_TEMPLATE.md, .github/security.md, media/, .editorconfig, .gitattributes, .gitignore) | Documentation, images and editor or Git settings rather than code; owned only by the root Got node (.). Two guides (documentation/4-pagination.md, documentation/lets-make-a-plugin.md) are also read as input by tests. |
| The 124 top-level test files one by one (2,683 test() calls written in their source, many inside loops) | Only the files with a distinct role (example and guide tests, the package build test, the benchmark server test) are nodes; the other test files are members of Test suite only. |
| Test fixtures test/fixtures/expired-certificate.pem and expired-certificate-key.pem | Certificate and key files are never cited; they are expired test material, listed only as part of the folder. |
| Which retry status codes, methods and error codes are retried by default | The defaults live in source/core/options.ts and are not drawn on the arrows; the retry flow says only that a retriable status or error starts it. |
| What np does beyond publishing (version bump, git tag, push to GitHub) | np is an external tool; no file of the repository configures it, so only the publication to npm is drawn. |
| Uppercase headers example and RunKit example in a flow | Both are nodes; their flows (a request to a local server, a GET of the ISS position) repeat the promise request flow and no test runs them. |

### Of the graph

| what | class |
| --- | --- |
| got is an in-process library: no server, route, screen or worker of its own; callers import dist/source/index.js. The runnable files are the benchmark server and suite and the documentation examples. | library_without_runtime_entry |
| exports, files, the examples and test/package-build.ts point at dist/, which only exists after tsc (npm run build, or prepare on npm install). | build_output_not_in_repository |
| .npmrc:1 sets package-lock=false and .gitignore drops yarn.lock: dependency versions are ranges resolved at install time. | no_lockfile |
| entry_points.test lists the 124 top-level test files of the 'test/*.ts' glob with the count of test( calls written in each (2,683 in all, test.skip and test.before included; many sit inside loops, so the number of tests run differs). test/types/*.ts are type tests checked only by tsc. | grouped_test_entries |
| routes is empty: the library offers none. The local servers of the tests declare several hundred ad-hoc routes (server.get('/'...)) and the benchmark server answers every method and path with ok; neither is a route of the product. | routes_not_enumerated |
| npm run release runs np on a maintainer's machine; no workflow publishes the package, and np's own steps (version, tag, push) are configured nowhere in the repository. | release_outside_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| got | got itself is a library: nothing starts it | package.json exports the built dist/source/index.js and declares no start script; a caller imports it. Only the benchmark server and the documentation examples run, and they are listed as starts of their interfaces. | not_started |
| got | no debug command declared for got, its benchmark or its examples | No launch configuration or --inspect script exists; the module is a library, and the benchmark and examples are short scripts with no documented way to attach. | no_debug |
| got | xo lint and tsc --noEmit inside the test scripts (package.json:18-19); the release npm run release = np (package.json:20); the benchmark node --import=tsx/esm --experimental-bench --bench benchmark/index.ts (written only in the comment at benchmark/index.ts:1) | Linting, type-checking, releasing and benchmarking are none of the five kinds; the first two run as part of npm test. | other_kind |
| got | h2c example, Uppercase headers example and RunKit example have no test | No test runs documentation/examples/h2c.js, uppercase-headers.js or runkit-example.js; only pagination.js, advanced-creation.js and gh-got.js are run, through test/helpers/run-example.ts. | no_ui_tests |
| got | Pagination example, Instance composition example and Benchmark HTTPS server have no interface test of their own | They are command-line scripts and a server without a screen; test/example-*.ts and test/benchmark-server.ts run them inside npm test and check their output, which the integration test entries cover. | no_ui_tests |
| got | documentation/examples/advanced-creation.js:119 writes a signing secret literally in the request context of the example | It is a demonstration value of the HMAC signing extension, given instead of the SECRET variable the example otherwise reads at line 93; its value is not copied here. | secret_in_source |
| got | test/helpers/run-example.ts:24 writes the SECRET value of the example tests and test/plugin-guide.ts:25 writes the GitHub token of the plugin guide test literally | Test values given in the code instead of coming from a variable; their values are not copied here. | secret_in_source |
| got | how the release with np proceeds (version bump, tag, publication) | np is a devDependency run from a maintainer's machine; no workflow or configuration file of the repository describes its steps. | not_established |
