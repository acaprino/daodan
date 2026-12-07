# Hono (`hono`)

Written by `python tests/references/case_pages.py` from the references in `examples/hono/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/honojs/hono |
| commit | 717dc17cb80bff270ddc557614fe3c3e1b916a1f |
| licence | MIT |
| why | The Hono web framework on Web Standards: a pnpm workspace whose root npm package (also published to JSR from jsr.json) holds the router, middleware, helpers, JSX and RPC client, with eight runtime adapter packages under adapters/ that duplicate deprecated copies in src/adapter, runtime test suites for Deno, Bun, Node.js, workerd and Fastly, stand-alone benchmark packages with stale lockfiles, and nothing that a person starts, which the case proves as a library with zero starts and real tests, builds and releases. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 68 |
| flows | 21 |
| flow steps | 78 |
| modules | 17 |
| entry points | 73 |
| routes joined to callers | 10 |
| external calls | 16 |
| stores | 7 |
| declared commands | 52 |
| proposed commands | 0 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hono | altro |  |  |  | Small web framework built on Web Standards: an app object with routers, middleware, helpers, JSX and a typed RPC client, published as hono on npm and @hono/hono on JSR, with runtime adapter packages, tests, benchmarks and release automation. | . | `[{"at": "package.json:2", "has": "\"name\": \"hono\""}, {"at": "package.json:4", "has": "Web framework built on Web Standards"}]` |  |  |  |  |  |  |
| Core framework | funzionalità |  | Hono |  | The Hono application class, request dispatch, context, request wrapper, middleware composition and the routers. | src/index.ts, src/hono.ts, src/hono-base.ts, src/compose.ts, src/context.ts, src/request.ts, src/request, src/http-exception.ts, src/types.ts, src/router.ts, src/router, src/preset | `[{"at": "src/index.ts:53", "has": "export { Hono }"}, {"at": "src/hono.ts:16", "has": "export class Hono<"}]` |  |  |  |  |  |  |
| Application and request dispatch | funzionalità |  | Core framework |  | Route registration, app.fetch entry point, matching through the router, the Context and HonoRequest objects, middleware composition, not-found and error handlers, and the tiny and quick presets. | src/index.ts, src/hono.ts, src/hono-base.ts, src/compose.ts, src/context.ts, src/request.ts, src/request, src/http-exception.ts, src/types.ts, src/preset | `[{"at": "src/hono-base.ts:498", "has": "fetch: ("}, {"at": "src/compose.ts:15", "has": "export const compose"}, {"at": "src/context.ts:293", "has": "export class Context<"}]` |  |  |  |  |  |  |
| Routers | funzionalità |  | Core framework |  | Interchangeable routers: RegExpRouter, TrieRouter, SmartRouter (the default, picking between the first two), PatternRouter and LinearRouter. | src/router.ts, src/router | `[{"at": "src/router/smart-router/router.ts:4", "has": "export class SmartRouter"}, {"at": "src/hono.ts:30", "has": "new SmartRouter({"}]` |  |  |  |  |  |  |
| Middleware library | funzionalità |  | Hono |  | Built-in middleware exported as hono/<name> subpaths: authentication, security headers and checks, caching, static files, logging and request utilities. | src/middleware | `[{"at": "package.json:76", "has": "\"./basic-auth\""}, {"at": "src/middleware/cors/index.ts:63", "has": "export const cors"}]` |  |  |  |  |  |  |
| Authentication middleware | autenticazione |  | Middleware library |  | Basic, bearer token, JWT and JWK authentication middleware with the JWT sign, verify and JWKS utilities they use. | src/middleware/basic-auth, src/middleware/bearer-auth, src/middleware/jwt, src/middleware/jwk, src/utils/jwt, src/utils/basic-auth.ts | `[{"at": "src/middleware/basic-auth/index.ts:81", "has": "export const basicAuth"}, {"at": "src/middleware/jwk/jwk.ts:49", "has": "export const jwk"}, {"at": "src/utils/jwt/jws.ts:47", "has": "crypto.subtle.verify"}]` |  |  |  |  |  |  |
| Security middleware | funzionalità |  | Middleware library |  | CORS headers, CSRF origin checks, secure response headers, IP allow and deny lists and request body size limits. | src/middleware/cors, src/middleware/csrf, src/middleware/secure-headers, src/middleware/ip-restriction, src/middleware/body-limit | `[{"at": "src/middleware/csrf/index.ts:94", "has": "export const csrf"}, {"at": "src/middleware/secure-headers/secure-headers.ts:182", "has": "export const secureHeaders"}]` |  |  |  |  |  |  |
| Caching middleware | funzionalità |  | Middleware library |  | Response caching through the runtime's Web Cache API and ETag generation with 304 replies. | src/middleware/cache, src/middleware/etag | `[{"at": "src/middleware/cache/index.ts:183", "has": "export const cache"}, {"at": "src/middleware/etag/index.ts:78", "has": "export const etag"}]` |  |  |  |  |  |  |
| Static file middleware | funzionalità |  | Middleware library |  | Runtime-independent static file middleware: resolves the path, picks precompressed variants and the MIME type, and asks the runtime adapter for the content. | src/middleware/serve-static | `[{"at": "src/middleware/serve-static/index.ts:38", "has": "export const serveStatic"}, {"at": "src/middleware/serve-static/index.ts:99", "has": "await getContent(path, c)"}]` |  |  |  |  |  |  |
| Request and response middleware | funzionalità |  | Middleware library |  | General middleware: logger, request id, server timing, compression, timeouts, language detection, JSX layout renderer, mounting other apps, method handling, pretty JSON and trailing slashes. | src/middleware/combine, src/middleware/compress, src/middleware/context-storage, src/middleware/jsx-renderer, src/middleware/language, src/middleware/logger, src/middleware/method-not-allowed, src/middleware/method-override, src/middleware/mount, src/middleware/powered-by, src/middleware/pretty-json, src/middleware/request-id, src/middleware/timeout, src/middleware/timing, src/middleware/trailing-slash | `[{"at": "src/middleware/logger/index.ts:81", "has": "export const logger"}, {"at": "src/middleware/compress/index.ts:72", "has": "export const compress"}]` |  |  |  |  |  |  |
| Helpers | funzionalità |  | Hono |  | Helper modules exported as hono/<name>: streaming, WebSocket, static site generation, proxy, cookies, content negotiation, connection info, factory, testing and development tools. | src/helper | `[{"at": "src/helper/streaming/sse.ts:73", "has": "export const streamSSE"}, {"at": "src/helper/cookie/index.ts:99", "has": "export const setCookie"}]` |  |  |  |  |  |  |
| Streaming and WebSocket helpers | funzionalità |  | Helpers |  | Streamed text and Server-Sent Events responses, and the runtime-independent WebSocket upgrade helper the adapters implement. | src/helper/streaming, src/helper/websocket | `[{"at": "src/helper/streaming/stream.ts:7", "has": "export const stream"}, {"at": "src/helper/websocket/index.ts:121", "has": "export const defineWebSocketHelper"}]` |  |  |  |  |  |  |
| Static site generator | funzionalità |  | Helpers |  | toSSG: requests every static GET route of an app and writes the responses as files through a file-system module the runtime adapter gives. | src/helper/ssg | `[{"at": "src/helper/ssg/ssg.ts:375", "has": "export const toSSG"}, {"at": "src/helper/ssg/ssg.ts:336", "has": "fsModule.writeFile(filePath, content)"}]` |  |  |  |  |  |  |
| Proxy helper | funzionalità |  | Helpers |  | proxy(): forwards a request to another origin with fetch, removing hop-by-hop headers. | src/helper/proxy | `[{"at": "src/helper/proxy/index.ts:160", "has": "export const proxy"}, {"at": "src/helper/proxy/index.ts:177", "has": "(customFetch \|\| fetch)(req)"}]` |  |  |  |  |  |  |
| Request and development helpers | funzionalità |  | Helpers |  | Cookies, content negotiation, runtime detection and env access, connection info types, CSS-in-JS, html template tag, factory, matched routes, route listing and the typed test client. | src/helper/accepts, src/helper/adapter, src/helper/conninfo, src/helper/cookie, src/helper/css, src/helper/dev, src/helper/factory, src/helper/html, src/helper/route, src/helper/testing | `[{"at": "src/helper/adapter/index.ts:50", "has": "export const getRuntimeKey"}, {"at": "src/helper/testing/index.ts:17", "has": "export const testClient"}]` |  |  |  |  |  |  |
| Validator | funzionalità |  | Hono |  | validator middleware that reads json, form, query, param, header or cookie input, runs a validation function and types the validated data for handlers and the RPC client. | src/validator | `[{"at": "src/validator/validator.ts:46", "has": "export const validator"}]` |  |  |  |  |  |  |
| RPC client | funzionalità |  | Hono |  | hc: a typed HTTP client built from an app's route types, calling the app's routes with fetch and opening WebSockets. | src/client | `[{"at": "src/client/client.ts:151", "has": "export const hc"}, {"at": "src/client/client.ts:141", "has": "(opt?.fetch \|\| fetch)(url"}]` |  |  |  |  |  |  |
| JSX renderer | funzionalità |  | Hono |  | JSX runtime for server-side rendering and streaming, and a client DOM renderer with React-like hooks. | src/jsx | `[{"at": "src/jsx/base.ts:407", "has": "export const jsx"}]` |  |  |  |  |  |  |
| Server JSX rendering | funzionalità |  | JSX renderer |  | Renders JSX to HTML strings on the server, with Suspense and renderToReadableStream for streamed HTML. | src/jsx/base.ts, src/jsx/children.ts, src/jsx/components.ts, src/jsx/constants.ts, src/jsx/context.ts, src/jsx/index.ts, src/jsx/intrinsic-element, src/jsx/intrinsic-elements.ts, src/jsx/jsx-dev-runtime.ts, src/jsx/jsx-runtime.ts, src/jsx/streaming.ts, src/jsx/types.ts, src/jsx/utils.ts | `[{"at": "src/jsx/streaming.ts:157", "has": "export const renderToReadableStream"}]` |  |  |  |  |  |  |
| Client DOM runtime | funzionalità |  | JSX renderer | Browser | hono/jsx/dom: renders and hydrates JSX into the browser DOM, with hooks such as useState. | src/jsx/dom, src/jsx/hooks | `[{"at": "src/jsx/dom/client.ts:23", "has": "export const createRoot"}, {"at": "src/jsx/hooks/index.ts:182", "has": "export const useState"}]` |  |  |  |  |  |  |
| Shared utilities | funzionalità |  | Hono |  | Internal utilities: URL and path parsing, body parsing, cookies, MIME types, encoding, crypto, IP addresses, colours and HTTP statuses. | src/utils | `[{"at": "src/utils/url.ts:109", "has": "export const getPath"}]` |  |  |  |  |  |  |
| Built-in runtime adapters | funzionalità |  | Hono |  | Deprecated adapters still exported by the hono package (hono/aws-lambda, hono/bun, hono/cloudflare-workers, hono/cloudflare-pages, hono/deno, hono/lambda-edge, hono/netlify, hono/service-worker, hono/vercel), to be removed in v5 in favour of the @hono/* packages; Cloudflare Pages exists only here. | src/adapter | `[{"at": "src/adapter/aws-lambda/index.ts:5", "has": "@deprecated"}, {"at": "src/adapter/cloudflare-pages/handler.ts:38", "has": "export const handle"}]` |  |  |  |  |  |  |
| Runtime adapter packages | altro |  | Hono |  | Eight pnpm workspace packages @hono/<runtime> that connect a Hono app to a runtime or platform; each peers on hono and has its own build and tests. | adapters, pnpm-workspace.yaml | `[{"at": "pnpm-workspace.yaml:3", "has": "'adapters/*'"}, {"at": "docs/MAINTAINING.md:7", "has": "Runtime adapters live in `adapters/*`"}]` |  |  |  |  |  |  |
| AWS Lambda adapter | funzionalità |  | Runtime adapter packages |  | @hono/aws-lambda: turns API Gateway v1/v2, ALB and Lambda Function URL events into Requests, calls app.fetch and turns the Response back into a Lambda result, buffered or streamed. | adapters/aws-lambda | `[{"at": "adapters/aws-lambda/package.json:2", "has": "@hono/aws-lambda"}, {"at": "adapters/aws-lambda/src/handler.ts:243", "has": "export const handle"}]` |  |  |  |  |  |  |
| Bun adapter | funzionalità |  | Runtime adapter packages |  | @hono/bun: static files with Bun.file, static site generation with Bun.write, WebSocket upgrade and connection info for Bun.serve. | adapters/bun | `[{"at": "adapters/bun/package.json:2", "has": "@hono/bun"}, {"at": "adapters/bun/src/serve-static.ts:14", "has": "Bun.file(path)"}]` |  |  |  |  |  |  |
| Cloudflare Workers adapter | funzionalità |  | Runtime adapter packages |  | @hono/cloudflare-workers: static assets from the __STATIC_CONTENT KV namespace, WebSocket upgrade with WebSocketPair and connection info. | adapters/cloudflare-workers | `[{"at": "adapters/cloudflare-workers/package.json:2", "has": "@hono/cloudflare-workers"}, {"at": "adapters/cloudflare-workers/src/serve-static.ts:33", "has": "c.env.__STATIC_CONTENT"}]` |  |  |  |  |  |  |
| Deno adapter | funzionalità |  | Runtime adapter packages |  | @hono/deno (npm and JSR): static files with Deno.open, static site generation with Deno.writeFile, Deno.upgradeWebSocket and connection info. | adapters/deno | `[{"at": "adapters/deno/package.json:2", "has": "@hono/deno"}, {"at": "adapters/deno/src/serve-static.ts:18", "has": "await open(path)"}]` |  |  |  |  |  |  |
| Lambda@Edge adapter | funzionalità |  | Runtime adapter packages |  | @hono/lambda-edge: turns CloudFront viewer and origin events into Requests and the Response into a CloudFront result or forwarded request. | adapters/lambda-edge | `[{"at": "adapters/lambda-edge/package.json:2", "has": "@hono/lambda-edge"}, {"at": "adapters/lambda-edge/src/handler.ts:115", "has": "export const handle"}]` |  |  |  |  |  |  |
| Netlify adapter | funzionalità |  | Runtime adapter packages |  | @hono/netlify (npm and JSR): handler for Netlify Edge Functions passing the Netlify context as a binding, and connection info. | adapters/netlify | `[{"at": "adapters/netlify/package.json:2", "has": "@hono/netlify"}, {"at": "adapters/netlify/src/handler.ts:8", "has": "app.fetch(req, { context })"}]` |  |  |  |  |  |  |
| Service Worker adapter | funzionalità |  | Runtime adapter packages |  | @hono/service-worker: answers the fetch events of a browser Service Worker with the app, falling back to the network on 404. | adapters/service-worker | `[{"at": "adapters/service-worker/package.json:2", "has": "@hono/service-worker"}, {"at": "adapters/service-worker/src/index.ts:33", "has": "addEventListener('fetch', handle(app, options))"}]` |  |  |  |  |  |  |
| Vercel adapter | funzionalità |  | Runtime adapter packages |  | @hono/vercel: handler that passes Vercel's Request to app.fetch, and connection info. | adapters/vercel | `[{"at": "adapters/vercel/package.json:2", "has": "@hono/vercel"}, {"at": "adapters/vercel/src/handler.ts:7", "has": "return app.fetch(req)"}]` |  |  |  |  |  |  |
| Tests | altro |  | Hono |  | The automated tests: unit tests next to the sources and in build/, and the runtime test suites under runtime-tests/. | vitest.config.ts, tsconfig.spec.json, runtime-tests, bunfig.toml, build/fixtures, src/adapter/aws-lambda/conninfo.test.ts, src/adapter/aws-lambda/handler.test.ts, src/adapter/bun/conninfo.test.ts, src/adapter/bun/server.test.ts, src/adapter/bun/websocket.test.ts, src/adapter/cloudflare-pages/conninfo.test.ts, src/adapter/cloudflare-pages/handler.test.ts, src/adapter/cloudflare-workers/conninfo.test.ts, src/adapter/cloudflare-workers/serve-static.test.ts, src/adapter/cloudflare-workers/utils.test.ts, src/adapter/cloudflare-workers/websocket.test.ts, src/adapter/deno/conninfo.test.ts, src/adapter/deno/websocket.test.ts, src/adapter/lambda-edge/conninfo.test.ts, src/adapter/lambda-edge/handler.test.ts, src/adapter/netlify/conninfo.test.ts, src/adapter/service-worker/handler.test.ts, src/adapter/vercel/conninfo.test.ts, src/adapter/vercel/handler.test.ts, src/client/client.test.ts, src/client/types.test.ts, src/client/utils.test.ts, src/compose.test.ts, src/context.test.ts, src/helper/accepts/accepts.test.ts, src/helper/adapter/index.test.ts, src/helper/cookie/index.test.ts, src/helper/css/common.case.test.tsx, src/helper/css/index.test.tsx, src/helper/dev/index.test.ts, src/helper/factory/index.test.ts, src/helper/html/index.test.ts, src/helper/proxy/index.test.ts, src/helper/route/index.test.ts, src/helper/ssg/plugins.test.tsx, src/helper/ssg/ssg.test.tsx, src/helper/ssg/utils.test.ts, src/helper/streaming/sse.test.tsx, src/helper/streaming/stream.test.ts, src/helper/streaming/text.test.ts, src/helper/testing/index.test.ts, src/helper/websocket/index.test.ts, src/hono.test.ts, src/http-exception.test.ts, src/jsx/base.test.tsx, src/jsx/children.test.ts, src/jsx/components.test.tsx, src/jsx/context-isolation.test.ts, src/jsx/dom/client.test.tsx, src/jsx/dom/components.test.tsx, src/jsx/dom/context.test.tsx, src/jsx/dom/css.test.tsx, src/jsx/dom/hooks/index.test.tsx, src/jsx/dom/index.test.tsx, src/jsx/dom/intrinsic-element/components.test.tsx, src/jsx/dom/server.test.tsx, src/jsx/hooks/dom.test.tsx, src/jsx/hooks/string.test.tsx, src/jsx/index.test.tsx, src/jsx/intrinsic-element/components.test.tsx, src/jsx/jsx-runtime.test.tsx, src/jsx/streaming.test.tsx, src/jsx/utils.test.ts, src/middleware/basic-auth/index.test.ts, src/middleware/bearer-auth/index.test.ts, src/middleware/body-limit/index.test.ts, src/middleware/cache/index.test.ts, src/middleware/combine/index.test.ts, src/middleware/compress/index.test.ts, src/middleware/context-storage/index.test.ts, src/middleware/cors/index.test.ts, src/middleware/csrf/index.test.ts, src/middleware/etag/digest.test.ts, src/middleware/etag/index.test.ts, src/middleware/ip-restriction/index.test.ts, src/middleware/jsx-renderer/index.test.tsx, src/middleware/jwk/index.test.ts, src/middleware/jwt/index.test.ts, src/middleware/language/index.test.ts, src/middleware/logger/index.test.ts, src/middleware/method-not-allowed/index.test.ts, src/middleware/method-override/index.test.ts, src/middleware/mount/index.test.ts, src/middleware/powered-by/index.test.ts, src/middleware/pretty-json/index.test.ts, src/middleware/request-id/index.test.ts, src/middleware/secure-headers/index.test.ts, src/middleware/serve-static/index.test.ts, src/middleware/serve-static/path.test.ts, src/middleware/timeout/index.test.ts, src/middleware/timing/index.test.ts, src/middleware/trailing-slash/index.test.ts, src/preset/quick.test.ts, src/preset/tiny.test.ts, src/request.test.ts, src/router/common.case.test.ts, src/router/linear-router/router.test.ts, src/router/pattern-router/router.test.ts, src/router/reg-exp-router/prepared-router.test.ts, src/router/reg-exp-router/router.test.ts, src/router/smart-router/router.test.ts, src/router/trie-router/node.test.ts, src/router/trie-router/router.test.ts, src/types.test.ts, src/utils/accept.test.ts, src/utils/basic-auth.test.ts, src/utils/body.test.ts, src/utils/buffer.test.ts, src/utils/color.test.ts, src/utils/concurrent.test.ts, src/utils/cookie.test.ts, src/utils/crypto.test.ts, src/utils/encode.test.ts, src/utils/filepath.test.ts, src/utils/html.test.ts, src/utils/ipaddr.test.ts, src/utils/jwt/jwa.test.ts, src/utils/jwt/jwt.test.ts, src/utils/mime.test.ts, src/utils/mount.test.ts, src/utils/stream.test.ts, src/utils/types.test.ts, src/utils/url.test.ts, src/validator/utils.test.ts, src/validator/validator.test.ts | `[{"at": "vitest.config.ts:24", "has": "projects: ["}]` |  |  |  |  |  |  |
| Unit test suite | altro |  | Tests |  | Vitest projects main, jsx-runtime-default and jsx-runtime-dom over src/**/*.test.ts(x) and build/*.test.ts, after a tsc type check. | vitest.config.ts, tsconfig.spec.json, build/fixtures, src/adapter/aws-lambda/conninfo.test.ts, src/adapter/aws-lambda/handler.test.ts, src/adapter/bun/conninfo.test.ts, src/adapter/bun/server.test.ts, src/adapter/bun/websocket.test.ts, src/adapter/cloudflare-pages/conninfo.test.ts, src/adapter/cloudflare-pages/handler.test.ts, src/adapter/cloudflare-workers/conninfo.test.ts, src/adapter/cloudflare-workers/serve-static.test.ts, src/adapter/cloudflare-workers/utils.test.ts, src/adapter/cloudflare-workers/websocket.test.ts, src/adapter/deno/conninfo.test.ts, src/adapter/deno/websocket.test.ts, src/adapter/lambda-edge/conninfo.test.ts, src/adapter/lambda-edge/handler.test.ts, src/adapter/netlify/conninfo.test.ts, src/adapter/service-worker/handler.test.ts, src/adapter/vercel/conninfo.test.ts, src/adapter/vercel/handler.test.ts, src/client/client.test.ts, src/client/types.test.ts, src/client/utils.test.ts, src/compose.test.ts, src/context.test.ts, src/helper/accepts/accepts.test.ts, src/helper/adapter/index.test.ts, src/helper/cookie/index.test.ts, src/helper/css/common.case.test.tsx, src/helper/css/index.test.tsx, src/helper/dev/index.test.ts, src/helper/factory/index.test.ts, src/helper/html/index.test.ts, src/helper/proxy/index.test.ts, src/helper/route/index.test.ts, src/helper/ssg/plugins.test.tsx, src/helper/ssg/ssg.test.tsx, src/helper/ssg/utils.test.ts, src/helper/streaming/sse.test.tsx, src/helper/streaming/stream.test.ts, src/helper/streaming/text.test.ts, src/helper/testing/index.test.ts, src/helper/websocket/index.test.ts, src/hono.test.ts, src/http-exception.test.ts, src/jsx/base.test.tsx, src/jsx/children.test.ts, src/jsx/components.test.tsx, src/jsx/context-isolation.test.ts, src/jsx/dom/client.test.tsx, src/jsx/dom/components.test.tsx, src/jsx/dom/context.test.tsx, src/jsx/dom/css.test.tsx, src/jsx/dom/hooks/index.test.tsx, src/jsx/dom/index.test.tsx, src/jsx/dom/intrinsic-element/components.test.tsx, src/jsx/dom/server.test.tsx, src/jsx/hooks/dom.test.tsx, src/jsx/hooks/string.test.tsx, src/jsx/index.test.tsx, src/jsx/intrinsic-element/components.test.tsx, src/jsx/jsx-runtime.test.tsx, src/jsx/streaming.test.tsx, src/jsx/utils.test.ts, src/middleware/basic-auth/index.test.ts, src/middleware/bearer-auth/index.test.ts, src/middleware/body-limit/index.test.ts, src/middleware/cache/index.test.ts, src/middleware/combine/index.test.ts, src/middleware/compress/index.test.ts, src/middleware/context-storage/index.test.ts, src/middleware/cors/index.test.ts, src/middleware/csrf/index.test.ts, src/middleware/etag/digest.test.ts, src/middleware/etag/index.test.ts, src/middleware/ip-restriction/index.test.ts, src/middleware/jsx-renderer/index.test.tsx, src/middleware/jwk/index.test.ts, src/middleware/jwt/index.test.ts, src/middleware/language/index.test.ts, src/middleware/logger/index.test.ts, src/middleware/method-not-allowed/index.test.ts, src/middleware/method-override/index.test.ts, src/middleware/mount/index.test.ts, src/middleware/powered-by/index.test.ts, src/middleware/pretty-json/index.test.ts, src/middleware/request-id/index.test.ts, src/middleware/secure-headers/index.test.ts, src/middleware/serve-static/index.test.ts, src/middleware/serve-static/path.test.ts, src/middleware/timeout/index.test.ts, src/middleware/timing/index.test.ts, src/middleware/trailing-slash/index.test.ts, src/preset/quick.test.ts, src/preset/tiny.test.ts, src/request.test.ts, src/router/common.case.test.ts, src/router/linear-router/router.test.ts, src/router/pattern-router/router.test.ts, src/router/reg-exp-router/prepared-router.test.ts, src/router/reg-exp-router/router.test.ts, src/router/smart-router/router.test.ts, src/router/trie-router/node.test.ts, src/router/trie-router/router.test.ts, src/types.test.ts, src/utils/accept.test.ts, src/utils/basic-auth.test.ts, src/utils/body.test.ts, src/utils/buffer.test.ts, src/utils/color.test.ts, src/utils/concurrent.test.ts, src/utils/cookie.test.ts, src/utils/crypto.test.ts, src/utils/encode.test.ts, src/utils/filepath.test.ts, src/utils/html.test.ts, src/utils/ipaddr.test.ts, src/utils/jwt/jwa.test.ts, src/utils/jwt/jwt.test.ts, src/utils/mime.test.ts, src/utils/mount.test.ts, src/utils/stream.test.ts, src/utils/types.test.ts, src/utils/url.test.ts, src/validator/utils.test.ts, src/validator/validator.test.ts | `[{"at": "vitest.config.ts:41", "has": "name: 'main'"}, {"at": "package.json:14", "has": "tsc -p tsconfig.spec.json && vp test --run"}]` |  |  |  |  |  |  |
| Runtime test suites | altro |  | Tests |  | Tests of the framework on each runtime: Deno and Deno JSX (deno test), Bun (bun test), Node.js with @hono/node-server, workerd through wrangler, and Fastly Compute through a Vite plugin. | runtime-tests, bunfig.toml | `[{"at": "package.json:16", "has": "deno test --allow-read"}, {"at": "runtime-tests/workerd/index.test.ts:8", "has": "unstable_dev('./runtime-tests/workerd/index.ts'"}]` |  |  |  |  |  |  |
| workerd test worker | servizio o API |  | Runtime test suites |  | Small Hono app that the workerd tests start with wrangler's unstable_dev to check the runtime key, env bindings and colour detection. | runtime-tests/workerd/index.ts | `[{"at": "runtime-tests/workerd/index.ts:7", "has": "app.get('/'"}]` | GET /, GET /env, GET /color |  |  |  |  |  |
| Build and release tooling | altro |  | Hono |  | Package build, release scripts, CI workflows and performance measures. | package.json, jsr.json, package.cjs.json, vite.config.ts, tsconfig.json, tsconfig.base.json, tsconfig.build.json, build/dts-plugins.ts, build/release-adapter.ts, .github/workflows, .github/actions, codecov.yml, .tool-versions, pnpm-lock.yaml, perf-measures | `[{"at": "package.json:30", "has": "\"build\": \"pnpm run remove-dist && vp pack"}]` |  |  |  |  |  |  |
| Package build | altro |  | Build and release tooling |  | vp pack builds ESM, CJS and type declarations from src/ into dist/, checks that package.json and jsr.json export the same entries, and publint checks the package. | vite.config.ts, build/dts-plugins.ts, package.cjs.json, jsr.json, tsconfig.build.json, tsconfig.base.json, tsconfig.json | `[{"at": "vite.config.ts:339", "has": "pack: ["}, {"at": "vite.config.ts:84", "has": "validateExports(pkgJson.exports, jsrJson.exports"}]` |  |  |  |  |  |  |
| Adapter release script | altro |  | Build and release tooling |  | Bumps an adapter's version, commits, creates the @hono/<name>@<version> tag and pushes it. | build/release-adapter.ts | `[{"at": "build/release-adapter.ts:55", "has": "git tag -a ${tag} -m ${tag}"}, {"at": "package.json:38", "has": "\"release:adapter\""}]` |  |  |  |  |  |  |
| CI workflows | altro |  | Build and release tooling | Github Actions | GitHub Actions workflows: tests on every runtime, adapter tests, coverage upload, autofix, preview packages, performance checks, releases to npm and JSR and stale-issue closing. | .github/workflows, .github/actions, codecov.yml, .tool-versions | `[{"at": ".github/workflows/ci.yml:1", "has": "name: ci"}, {"at": ".github/workflows/release.yml:1", "has": "name: release"}]` |  |  |  |  |  |  |
| Performance measures | altro |  | Build and release tooling |  | Type-check cost (tsc and tsgo over a generated app) and bundle size measures reported by octocov. | perf-measures | `[{"at": "perf-measures/type-check/scripts/generate-app.ts:4", "has": "const count = 200"}, {"at": ".github/actions/perf-measures/action.yml:29", "has": "bun scripts/generate-app.ts"}]` |  |  |  |  |  |  |
| Benchmarks | altro |  | Hono |  | Stand-alone benchmarks of the HTTP server, app.fetch, routers, JSX rendering and query parsing, against other libraries. | benchmarks | `[{"at": "benchmarks/http-server/README.md:1", "has": "Hono HTTP Benchmark"}]` |  |  |  |  |  |  |
| HTTP server benchmark | altro |  | Benchmarks |  | Starts a generated Hono app with Bun for the current tree and a baseline git ref, loads it with bombardier and writes benchmark-results.md. | benchmarks/http-server | `[{"at": "benchmarks/http-server/benchmark.ts:37", "has": "import { Hono } from './src/index.ts'"}, {"at": "benchmarks/http-server/benchmark.ts:185", "has": "bombardier --fasthttp"}]` |  |  |  |  |  |  |
| Fetch benchmark | altro |  | Benchmarks |  | Measures app.fetch overhead in-process with mitata and compares the working tree with a git ref through compare.sh. | benchmarks/fetch | `[{"at": "benchmarks/fetch/compare.sh:29", "has": "HONO_JSON=1 HONO_LABEL"}]` |  |  |  |  |  |  |
| Router benchmarks | altro |  | Benchmarks |  | Compares Hono's routers with find-my-way, koa-router, medley, trek-router and others on Node.js, Bun and Deno. | benchmarks/routers, benchmarks/routers-deno | `[{"at": "benchmarks/routers/package.json:3", "has": "tsx ./src/bench.mts"}]` |  |  |  |  |  |  |
| JSX benchmarks | altro |  | Benchmarks |  | Compares hono/jsx rendering with React, Preact and nano-jsx, and times the DOM runtime's build(). | benchmarks/jsx, benchmarks/jsx-dom | `[{"at": "benchmarks/jsx/package.json:7", "has": "bun run src/benchmark.ts"}, {"at": "benchmarks/jsx-dom/benchmark.ts:1", "has": "bun benchmarks/jsx-dom/benchmark.ts"}]` |  |  |  |  |  |  |
| Query parameter benchmark | altro |  | Benchmarks |  | Compares Hono's query string parsing with fast-querystring and qs. | benchmarks/query-param | `[{"at": "benchmarks/query-param/package.json:3", "has": "tsx ./src/bench.mts"}]` |  |  |  |  |  |  |
| Benchmark utilities | altro |  | Benchmarks |  | Path extraction and loop micro-benchmarks with mitata. | benchmarks/utils | `[{"at": "benchmarks/utils/package.json:4", "has": "mitata"}]` |  |  |  |  |  |  |
| Application developer | attore | external |  |  | Writes a web application or API with Hono, chooses an adapter for the runtime it deploys to and calls helpers such as toSSG and hc. |  | `[{"at": "README.md:27", "has": "const app = new Hono()"}, {"at": "README.md:29", "has": "app.get('/', (c) => c.text('Hono!'))"}]` |  | README.md:27, README.md:29 |  |  |  |  |
| Maintainer | attore | external |  |  | Maintainer of the repository: pushes to main and next, opens pull requests, labels them, tags releases and runs the adapter release script. |  | `[{"at": "docs/MAINTAINING.md:40", "has": "pnpm run release:adapter bun patch"}, {"at": "docs/CONTRIBUTING.md:29", "has": "Pull requests are limited to maintainers"}]` |  | docs/MAINTAINING.md:40, docs/CONTRIBUTING.md:29 |  |  |  |  |
| HTTP client | attore | external |  |  | Any client (a browser, curl, another service) whose HTTP requests reach an application built with Hono. |  | `[{"at": "src/hono-base.ts:498", "has": "fetch: ("}]` |  | src/hono-base.ts:498 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser that runs the client DOM runtime and Service Workers built with the Service Worker adapter. |  | `[{"at": "src/jsx/dom/client.ts:23", "has": "export const createRoot"}, {"at": "adapters/service-worker/src/index.ts:33", "has": "addEventListener('fetch'"}]` |  | src/jsx/dom/client.ts:23, adapters/service-worker/src/index.ts:33 |  |  |  |  |
| AWS Lambda | servizio o API | external |  |  | AWS serverless functions that call the handler the AWS Lambda adapter exports. |  | `[{"at": "adapters/aws-lambda/src/handler.ts:243", "has": "export const handle"}]` |  | adapters/aws-lambda/src/handler.ts:243 | aws.lambda | provider | serverless host of the application | invokes the exported handler with API Gateway, ALB or Function URL events |
| AWS CloudFront (Lambda@Edge) | servizio o API | external |  |  | CloudFront distributions running Lambda@Edge functions built with the Lambda@Edge adapter. |  | `[{"at": "adapters/lambda-edge/src/handler.ts:115", "has": "export const handle"}]` |  | adapters/lambda-edge/src/handler.ts:115 | aws.cloudfront | provider | CDN that runs the application at the edge | invokes the exported handler with CloudFront request and response events |
| Cloudflare Workers | servizio o API | external |  |  | Cloudflare's edge runtime, emulated locally by workerd through wrangler in the runtime tests. |  | `[{"at": "adapters/cloudflare-workers/src/serve-static.ts:33", "has": "c.env.__STATIC_CONTENT"}]` |  | adapters/cloudflare-workers/src/serve-static.ts:33, runtime-tests/workerd/index.ts:18 | cloudflare.workers | provider | edge runtime of the application | calls the app's fetch as the module worker's default export; serves assets from the __STATIC_CONTENT KV binding |
| Cloudflare Pages | servizio o API | external |  |  | Cloudflare Pages Functions, supported only by the deprecated built-in adapter. |  | `[{"at": "src/adapter/cloudflare-pages/handler.ts:38", "has": "export const handle"}]` |  | src/adapter/cloudflare-pages/handler.ts:38 | cloudflare.pages | provider | host of Pages Functions running the application | calls the handler built by handle() with the Pages EventContext |
| Vercel | servizio o API | external |  |  | Vercel Functions running an app through the Vercel adapter. |  | `[{"at": "adapters/vercel/src/handler.ts:4", "has": "export const handle"}]` |  | adapters/vercel/src/handler.ts:4 | vercel | provider | serverless host of the application | calls the exported handler with a Request |
| Netlify | servizio o API | external |  |  | Netlify Edge Functions running an app through the Netlify adapter. |  | `[{"at": "adapters/netlify/src/handler.ts:4", "has": "export const handle"}]` |  | adapters/netlify/src/handler.ts:4 | netlify | provider | edge host of the application | calls the Edge Function handler with a Request and the Netlify context |
| Cache Storage | database | external |  |  | The runtime's Cache API storage (Cloudflare Workers, Deno) that the cache middleware reads and fills. |  | `[{"at": "src/middleware/cache/index.ts:300", "has": "caches.open(cacheName)"}]` |  | src/middleware/cache/index.ts:300 |  | provider | response cache of the runtime | Web Cache API: caches.open, match and put |
| Static files | filesystem | external |  |  | The application's folder of static files that the Bun and Deno adapters read for serveStatic. |  | `[{"at": "adapters/bun/src/serve-static.ts:14", "has": "Bun.file(path)"}]` |  | adapters/bun/src/serve-static.ts:14, adapters/deno/src/serve-static.ts:18 |  |  |  |  |
| Static site output folder | filesystem | external |  |  | Output folder (./static by default) where toSSG writes the generated pages. |  | `[{"at": "src/helper/ssg/ssg.ts:332", "has": "fsModule.mkdir(dirPath, { recursive: true })"}]` |  | src/helper/ssg/ssg.ts:336 |  |  |  |  |
| JWKS endpoint | autenticazione | external |  |  | The identity provider's JSON Web Key Set URL that the jwk middleware fetches. |  | `[{"at": "src/utils/jwt/jwt.ts:250", "has": "fetch(options.jwks_uri, init)"}]` |  | src/utils/jwt/jwt.ts:250 |  | provider | source of the public keys that verify JWTs | HTTPS GET of the configured JWKS URI |
| Upstream HTTP service | servizio o API | external |  |  | Any HTTP origin an application proxies to with the proxy helper. |  | `[{"at": "src/helper/proxy/index.ts:177", "has": "(customFetch \|\| fetch)(req)"}]` |  | src/helper/proxy/index.ts:177 |  | provider | origin the application forwards requests to | fetch of the rewritten request |
| Github Actions | servizio o API | external |  |  | Runs the CI, release, preview, performance, autofix and stale-issue workflows. |  | `[{"at": ".github/workflows/ci.yml:23", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml:23 | github.actions | provider | continuous integration and release runner | workflow files triggered by pushes, pull requests, tags and a schedule |
| GitHub | servizio o API | external |  |  | Hosts the repository; receives release tags, benchmark comments, autofix commits and stale-issue changes. |  | `[{"at": "build/release-adapter.ts:56", "has": "git push origin HEAD"}, {"at": ".github/workflows/perf.yml:97", "has": "createComment"}]` |  | build/release-adapter.ts:56, .github/workflows/perf.yml:97 | github | provider | repository hosting, issues and pull requests | git push of tags; workflow actions writing comments, issue labels and fix commits |
| Codecov | servizio o API | external |  |  | Receives the merged coverage of the Vitest, Deno and Bun jobs. |  | `[{"at": ".github/workflows/ci.yml:35", "has": "codecov/codecov-action"}]` |  | .github/workflows/ci.yml:35, codecov.yml:1 | codecov | provider | coverage reporting | codecov-action upload from CI |
| npm registry | servizio o API | external |  |  | Public npm registry where hono and the adapter packages are published. |  | `[{"at": ".github/workflows/release.yml:41", "has": "npm stage publish --provenance --access public"}]` |  | .github/workflows/release.yml:41, package.json:666 | npm | provider | registry of the hono and @hono/* packages | npm stage publish with provenance from the release workflow |
| JSR | servizio o API | external |  |  | The JavaScript Registry, where jsr.json and the adapters' deno.json are published. |  | `[{"at": ".github/workflows/release.yml:60", "has": "jsr:@david/publish-on-tag"}, {"at": ".github/workflows/release.yml:113", "has": "deno publish --allow-dirty"}]` |  | .github/workflows/release.yml:60, .github/workflows/release.yml:113 |  | provider | registry of @hono/hono and the Deno-compatible adapters | publish-on-tag and deno publish from the release workflow |
| pkg.pr.new | servizio o API | external |  |  | Publishes installable preview builds of main and of labelled pull requests. |  | `[{"at": ".github/workflows/cr.yml:50", "has": "pkg-pr-new publish --compact"}]` |  | .github/workflows/cr.yml:50 |  | provider | preview packages of commits and pull requests | pkg-pr-new publish from the cr workflow |

## 4. Flows

### HTTP request dispatch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | HTTP client, Application and request dispatch, Routers, Request and response middleware |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Application and request dispatch | app.fetch(request) for any method and path |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | HTTP client | the Response of the matched handlers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP client | Application and request dispatch | HTTP request as a Web Standard Request | attiva | src/hono-base.ts:498 | fetch: ( |
| 2 | Application and request dispatch | Routers | method and path to match | chiama | src/hono-base.ts:438 | this.router.match(method, path) |
| 3 | Application and request dispatch | Request and response middleware | context and next() through the composed chain | chiama | src/compose.ts:51 | await handler(context, () => dispatch(i + 1)) |
| 4 | Application and request dispatch | HTTP client | Response of the handler, or the not-found or error response | trasferisce | src/hono-base.ts:480 | return context.res |

### Request handling on AWS Lambda

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | AWS Lambda, AWS Lambda adapter, Application and request dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | AWS Lambda adapter | the Lambda invocation of handle(app) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | AWS Lambda | the API Gateway or ALB result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AWS Lambda | AWS Lambda adapter | API Gateway, ALB or Function URL event with the Lambda context | attiva | adapters/aws-lambda/src/handler.ts:243 | export const handle |
| 2 | AWS Lambda adapter | Application and request dispatch | Request built from the event, with event and contexts as bindings | chiama | adapters/aws-lambda/src/handler.ts:272 | app.fetch(req, { |
| 3 | AWS Lambda adapter | AWS Lambda | Lambda result with status, headers and body | trasferisce | adapters/aws-lambda/src/handler.ts:278 | processor.createResult(event, res |

### Request handling on Lambda@Edge

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | AWS CloudFront (Lambda@Edge), Lambda@Edge adapter, Application and request dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Lambda@Edge adapter | the Lambda@Edge invocation of handle(app) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | AWS CloudFront (Lambda@Edge) | the CloudFront response or request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AWS CloudFront (Lambda@Edge) | Lambda@Edge adapter | CloudFront viewer or origin event | attiva | adapters/lambda-edge/src/handler.ts:115 | export const handle |
| 2 | Lambda@Edge adapter | Application and request dispatch | Request built from the CloudFront record | chiama | adapters/lambda-edge/src/handler.ts:128 | app.fetch(createRequest(cf) |
| 3 | Lambda@Edge adapter | AWS CloudFront (Lambda@Edge) | CloudFront result, or the request forwarded to the origin | trasferisce | adapters/lambda-edge/src/handler.ts:145 | callbackResult ?? createResult(res) |

### Request handling on Vercel

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Vercel, Vercel adapter, Application and request dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Vercel adapter | the Vercel Function handler built by handle(app) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Application and request dispatch | the Response Vercel sends back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vercel | Vercel adapter | incoming Request | attiva | adapters/vercel/src/handler.ts:6 | (req: Request) |
| 2 | Vercel adapter | Application and request dispatch | the same Request | chiama | adapters/vercel/src/handler.ts:7 | return app.fetch(req) |

### Request handling on Netlify Edge Functions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Netlify, Netlify adapter, Application and request dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Netlify adapter | the Edge Function handler built by handle(app) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Application and request dispatch | the Response Netlify sends back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Netlify | Netlify adapter | incoming Request and the Netlify context | attiva | adapters/netlify/src/handler.ts:7 | return (req: Request, context: any) |
| 2 | Netlify adapter | Application and request dispatch | Request with the context as binding | chiama | adapters/netlify/src/handler.ts:8 | app.fetch(req, { context }) |

### Request handling in a Service Worker

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Service Worker adapter, Application and request dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Service Worker adapter | the browser dispatches a fetch event to the Service Worker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | the Response for the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Service Worker adapter | fetch event of a page request | attiva | adapters/service-worker/src/index.ts:33 | addEventListener('fetch', handle(app, options)) |
| 2 | Service Worker adapter | Application and request dispatch | the event's Request with the event as execution context | chiama | adapters/service-worker/src/handler.ts:29 | app.fetch(evt.request, {}, evt) |
| 3 | Service Worker adapter | Browser | the app's Response, or the network's when the app answers 404 | trasferisce | adapters/service-worker/src/handler.ts:26 | evt.respondWith( |

### Request handling on Cloudflare Pages

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cloudflare Pages, Built-in runtime adapters, Application and request dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Built-in runtime adapters | the Pages Function onRequest built by handle(app) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Application and request dispatch | the Response Pages sends back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cloudflare Pages | Built-in runtime adapters | Pages Function EventContext with the request | attiva | src/adapter/cloudflare-pages/handler.ts:38 | export const handle |
| 2 | Built-in runtime adapters | Application and request dispatch | the request with env and the event context | chiama | src/adapter/cloudflare-pages/handler.ts:43 | return app.fetch( |

### Static file serving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | HTTP client, Static file middleware, Bun adapter, Deno adapter, Cloudflare Workers adapter, Static files, Cloudflare Workers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Static file middleware | a request that reaches serveStatic |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | HTTP client | the file, or the next handler when it does not exist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP client | Static file middleware | GET request for a file path | attiva | src/middleware/serve-static/index.ts:38 | export const serveStatic |
| 2 | Static file middleware | Bun adapter | resolved file path to read | chiama | src/middleware/serve-static/index.ts:99 | await getContent(path, c) |
| 3 | Static file middleware | Deno adapter | resolved file path to read | chiama | src/middleware/serve-static/index.ts:99 | await getContent(path, c) |
| 4 | Static file middleware | Cloudflare Workers adapter | resolved asset key to read | chiama | src/middleware/serve-static/index.ts:99 | await getContent(path, c) |
| 5 | Static files | Bun adapter | file contents | legge | adapters/bun/src/serve-static.ts:14 | Bun.file(path) |
| 6 | Static files | Deno adapter | file contents | legge | adapters/deno/src/serve-static.ts:18 | await open(path) |
| 7 | Cloudflare Workers | Cloudflare Workers adapter | asset from the __STATIC_CONTENT KV namespace | legge | adapters/cloudflare-workers/src/serve-static.ts:33 | c.env.__STATIC_CONTENT |
| 8 | Static file middleware | HTTP client | file response with its MIME type | trasferisce | src/middleware/serve-static/index.ts:131 | return c.body(content) |

### JWT authentication with remote keys

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | HTTP client, Authentication middleware, JWKS endpoint |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication middleware | a request to a route guarded by jwk() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | HTTP client | 401 response, or the protected handler's response with the payload in the context |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP client | Authentication middleware | Authorization header or cookie with a JWT | attiva | src/middleware/jwk/jwk.ts:79 | const headerName |
| 2 | JWKS endpoint | Authentication middleware | JSON Web Key Set | legge | src/utils/jwt/jwt.ts:250 | fetch(options.jwks_uri, init) |
| 3 | Authentication middleware | HTTP client | 401 Unauthorized when the token is missing or does not verify | trasferisce | src/middleware/jwk/jwk.ts:127 | throw new HTTPException(401 |

### Response caching

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | HTTP client, Caching middleware, Cache Storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Caching middleware | a request that reaches cache() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cache Storage | the response stored for the next request |
| returned value | HTTP client | the response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP client | Caching middleware | GET request to a cached route | attiva | src/middleware/cache/index.ts:183 | export const cache |
| 2 | Cache Storage | Caching middleware | stored response for the request key | legge | src/middleware/cache/index.ts:301 | cache.match(key) |
| 3 | Caching middleware | Cache Storage | the handler's cacheable response | scrive | src/middleware/cache/index.ts:319 | cache.put(key, res) |
| 4 | Caching middleware | HTTP client | cached or fresh response | trasferisce | src/middleware/cache/index.ts:303 | return new Response(response.body, response) |

### Static site generation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application developer, Static site generator, Application and request dispatch, Static site output folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Static site generator | a build script that calls toSSG |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Static site output folder | the generated HTML and other files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Static site generator | toSSG(app, fs, options) call | attiva | src/helper/ssg/ssg.ts:375 | export const toSSG |
| 2 | Static site generator | Application and request dispatch | GET request for every static route | chiama | src/helper/ssg/ssg.ts:247 | app.fetch(forGetInfoURLRequest |
| 3 | Static site generator | Static site output folder | one file per route | scrive | src/helper/ssg/ssg.ts:336 | fsModule.writeFile(filePath, content) |

### Typed RPC call

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application developer, RPC client, Application and request dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | RPC client | client code calling a route through hc |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Application and request dispatch | the typed Response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | RPC client | hc<typeof app>(baseUrl) and a typed route call | attiva | src/client/client.ts:151 | export const hc |
| 2 | RPC client | Application and request dispatch | HTTP request with the typed path, query, JSON or form | chiama | src/client/client.ts:141 | (opt?.fetch \|\| fetch)(url |

### Request proxying to an upstream service

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Proxy helper, Upstream HTTP service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Proxy helper | a route handler that calls proxy(url, init) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Proxy helper | the upstream response returned to the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Proxy helper | Upstream HTTP service | rewritten request without hop-by-hop headers | chiama | src/helper/proxy/index.ts:177 | (customFetch \|\| fetch)(req) |
| 2 | Upstream HTTP service | Proxy helper | the upstream response | legge | src/helper/proxy/index.ts:177 | const res = await |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI workflows, Package build, Unit test suite, Runtime test suites, Runtime adapter packages, Application and request dispatch, workerd test worker, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | push or pull request outside adapters/** (ci) or touching adapters/** or src/** (ci-adapters) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Codecov | coverage of the run |
| returned value | CI workflows | the check results of the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | push to main or next, or a pull request | attiva | .github/workflows/ci.yml:3 | push: |
| 2 | Github Actions | CI workflows | jobs Main, Deno, Bun, Fastly Compute, Node.js and workerd | attiva | .github/workflows/ci.yml:42 | runs-on: ubuntu-latest |
| 3 | CI workflows | Package build | pnpm run build | attiva | .github/workflows/ci.yml:62 | pnpm run build |
| 4 | CI workflows | Unit test suite | pnpm run test | attiva | .github/workflows/ci.yml:63 | pnpm run test |
| 5 | CI workflows | Runtime test suites | deno test, bun test and vp test --project | attiva | .github/workflows/ci.yml:97 | deno test --coverage |
| 6 | CI workflows | Runtime adapter packages | pnpm run build:adapters and test:adapters | attiva | .github/workflows/ci-adapters.yml:48 | pnpm run test:adapters |
| 7 | Unit test suite | Application and request dispatch | app.request() assertions | chiama | src/hono.test.ts:90 | await app.request('/hello') |
| 8 | Runtime test suites | workerd test worker | worker started with unstable_dev | attiva | runtime-tests/workerd/index.test.ts:8 | unstable_dev( |
| 9 | CI workflows | Codecov | merged coverage reports | trasferisce | .github/workflows/ci.yml:35 | codecov/codecov-action |

### Release of the hono package

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI workflows, Package build, npm registry, JSR |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | push of a v* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | npm registry | a staged hono version |
| state change | JSR | a new @hono/hono version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | v* tag | attiva | .github/workflows/release.yml:6 | - 'v*' |
| 2 | Github Actions | CI workflows | jobs publish-to-npm and publish-to-jsr | attiva | .github/workflows/release.yml:14 | name: publish-to-npm |
| 3 | CI workflows | Package build | pnpm run build | attiva | .github/workflows/release.yml:39 | pnpm run build |
| 4 | CI workflows | npm registry | staged hono package with provenance | trasferisce | .github/workflows/release.yml:41 | npm stage publish --provenance --access public |
| 5 | CI workflows | JSR | @hono/hono from jsr.json | trasferisce | .github/workflows/release.yml:60 | jsr:@david/publish-on-tag |

### Release of an adapter package

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Adapter release script, GitHub, Github Actions, CI workflows, Runtime adapter packages, npm registry, JSR |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Adapter release script | pnpm run release:adapter <name> <bump> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | npm registry | a staged @hono/<name> version |
| state change | JSR | a new version of @hono/deno or @hono/netlify |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Adapter release script | pnpm run release:adapter <name> <bump> | attiva | package.json:38 | node ./build/release-adapter.ts |
| 2 | Adapter release script | GitHub | release commit and @hono/<name>@<version> tag | trasferisce | build/release-adapter.ts:56 | git push origin HEAD |
| 3 | GitHub | Github Actions | push of an @hono/* tag | attiva | .github/workflows/release.yml:7 | - '@hono/*' |
| 4 | Github Actions | CI workflows | job publish-adapter-to-npm | attiva | .github/workflows/release.yml:63 | name: publish-adapter-to-npm |
| 5 | CI workflows | Runtime adapter packages | build and pack of the tagged adapter | attiva | .github/workflows/release.yml:95 | run build |
| 6 | CI workflows | npm registry | staged adapter tarball with provenance | trasferisce | .github/workflows/release.yml:99 | npm stage publish |
| 7 | CI workflows | JSR | adapter with a deno.json, versioned from the tag | trasferisce | .github/workflows/release.yml:113 | deno publish --allow-dirty |

### Preview package publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI workflows, Package build, pkg.pr.new |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | push to main, or a pull request opened, updated or labelled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | pkg.pr.new | an installable preview of the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI workflows | push to main or a pull request labelled cr-tracked | attiva | .github/workflows/cr.yml:18 | cr-tracked |
| 2 | CI workflows | Package build | pnpm run build | attiva | .github/workflows/cr.yml:46 | pnpm run build |
| 3 | CI workflows | pkg.pr.new | built package of the commit | trasferisce | .github/workflows/cr.yml:50 | pkg-pr-new publish --compact |

### Performance check of a pull request

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, CI workflows, Performance measures, HTTP server benchmark, Application and request dispatch, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | pull request labelled perf, or synchronised while labelled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | a comment with the HTTP benchmark results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | perf label on a pull request | attiva | .github/workflows/perf.yml:26 | contains(github.event.pull_request.labels.*.name, 'perf') |
| 2 | Github Actions | CI workflows | jobs Type & Bundle size Check and HTTP Speed Check | attiva | .github/workflows/perf.yml:33 | uses: ./.github/actions/perf-measures |
| 3 | CI workflows | Performance measures | type-check and bundle size measurement | attiva | .github/actions/perf-measures/action.yml:29 | bun scripts/generate-app.ts |
| 4 | CI workflows | HTTP server benchmark | bun run benchmark.ts | attiva | .github/workflows/perf.yml:66 | bun run benchmark.ts |
| 5 | HTTP server benchmark | Application and request dispatch | generated app on the current and baseline sources | chiama | benchmarks/http-server/benchmark.ts:37 | import { Hono } from './src/index.ts' |
| 6 | CI workflows | GitHub | benchmark results comment on the pull request | trasferisce | .github/workflows/perf.yml:97 | createComment |

### Stale issue closing

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Github Actions, CI workflows, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CI workflows | every day at 00:00 UTC |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | issues marked stale or closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI workflows | daily schedule | attiva | .github/workflows/no-response.yml:5 | cron: '0 0 * * *' |
| 2 | CI workflows | GitHub | stale label and closing of inactive issues labelled not bug | scrive | .github/workflows/no-response.yml:16 | actions/stale |

### Automatic code fixes

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI workflows, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | pull request that is not a draft, or push to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | a fix commit on the branch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI workflows | pull request or push to main | attiva | .github/workflows/autofix.yml:4 | pull_request: |
| 2 | CI workflows | GitHub | commit with the lint and format fixes of pnpm run check:fix | scrive | .github/workflows/autofix.yml:35 | autofix-ci/action |

### Adapter code kept in two places

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | AWS Lambda adapter, Built-in runtime adapters, Bun adapter, Cloudflare Workers adapter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | AWS Lambda adapter | a change to an adapter's code |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Built-in runtime adapters | the deprecated copy that must follow the change |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AWS Lambda adapter | Built-in runtime adapters | AWS Lambda handler code | stessa informazione | src/adapter/aws-lambda/handler.ts:265 | export const handle |
| 2 | Bun adapter | Built-in runtime adapters | Bun static file serving code | stessa informazione | src/adapter/bun/serve-static.ts:11 | export const serveStatic |
| 3 | Cloudflare Workers adapter | Built-in runtime adapters | Cloudflare Workers static asset code | stessa informazione | src/adapter/cloudflare-workers/serve-static.ts:24 | export const serveStatic |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | adapters/aws-lambda | adapters/aws-lambda/package.json |
| npm-package | adapters/bun | adapters/bun/package.json |
| npm-package | adapters/cloudflare-workers | adapters/cloudflare-workers/package.json |
| npm-package | adapters/deno | adapters/deno/package.json |
| npm-package | adapters/lambda-edge | adapters/lambda-edge/package.json |
| npm-package | adapters/netlify | adapters/netlify/package.json |
| npm-package | adapters/service-worker | adapters/service-worker/package.json |
| npm-package | adapters/vercel | adapters/vercel/package.json |
| deno-project | . | jsr.json |
| deno-project | adapters/deno | adapters/deno/deno.json |
| deno-project | adapters/netlify | adapters/netlify/deno.json |
| deno-project | adapters/deno/test | adapters/deno/test/deno.json |
| deno-project | runtime-tests/deno | runtime-tests/deno/deno.json |
| deno-project | benchmarks/routers-deno | benchmarks/routers-deno/deno.json |
| npm-package | benchmarks/fetch | benchmarks/fetch/package.json |
| npm-package | benchmarks/jsx | benchmarks/jsx/package.json |
| npm-package | benchmarks/query-param | benchmarks/query-param/package.json |
| npm-package | benchmarks/routers | benchmarks/routers/package.json |
| npm-package | benchmarks/utils | benchmarks/utils/package.json |

## 6. Modules

| name | root | tool | manifest | also_manifests | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hono | . | pnpm | package.json | jsr.json | pnpm-lock.yaml | typescript, tsx | `[{"tool": "node", "version": "24.21.0", "declared_in": ".tool-versions:1"}, {"tool": "bun", "version": "1.2.19", "declared_in": ".tool-versions:2"}, {"tool": "deno", "version": "2.4.5", "declared_in": ".tool-versions:3"}, {"tool": "pnpm", "version": "12.6.0", "declared_in": ".tool-versions:4"}, {"tool": "pnpm", "version": "12.6.0", "declared_in": "package.json:710"}, {"tool": "node", "version": ">=16.9.0", "declared_in": "package.json:712"}, {"tool": "node", "version": "20.x", "declared_in": ".github/workflows/ci.yml:168"}, {"tool": "node", "version": "22.x", "declared_in": ".github/workflows/ci.yml:168"}, {"tool": "node", "version": "24.x", "declared_in": ".github/workflows/ci.yml:168"}]` | typescript, web-standards, vite-plus, vitest, rolldown, publint, tsgo, jsdom, msw, wrangler, workerd, @hono/node-server, vite-plugin-fastly-js-compute, zod, bun, deno, jsr, np, pkg-pr-new, editorconfig-checker |
| @hono/aws-lambda | adapters/aws-lambda | pnpm | adapters/aws-lambda/package.json |  | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=16.9.0", "declared_in": "adapters/aws-lambda/package.json:32"}]` | typescript, hono, vite-plus, publint, vitest, aws-lambda |
| @hono/bun | adapters/bun | pnpm | adapters/bun/package.json |  | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=16.9.0", "declared_in": "adapters/bun/package.json:32"}]` | typescript, hono, vite-plus, publint, bun, bun-serve, websocket |
| @hono/cloudflare-workers | adapters/cloudflare-workers | pnpm | adapters/cloudflare-workers/package.json |  | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=16.9.0", "declared_in": "adapters/cloudflare-workers/package.json:32"}]` | typescript, hono, vite-plus, publint, vitest, cloudflare-workers, wrangler, ws, websocket |
| @hono/deno | adapters/deno | pnpm | adapters/deno/package.json | adapters/deno/deno.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=16.9.0", "declared_in": "adapters/deno/package.json:33"}]` | typescript, hono, vite-plus, publint, vitest, deno, jsr, websocket |
| @hono/lambda-edge | adapters/lambda-edge | pnpm | adapters/lambda-edge/package.json |  | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=16.9.0", "declared_in": "adapters/lambda-edge/package.json:32"}]` | typescript, hono, vite-plus, publint, vitest, lambda-at-edge, cloudfront |
| @hono/netlify | adapters/netlify | pnpm | adapters/netlify/package.json | adapters/netlify/deno.json | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=16.9.0", "declared_in": "adapters/netlify/package.json:32"}]` | typescript, hono, vite-plus, publint, vitest, netlify-edge-functions, jsr |
| @hono/service-worker | adapters/service-worker | pnpm | adapters/service-worker/package.json |  | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=16.9.0", "declared_in": "adapters/service-worker/package.json:32"}]` | typescript, hono, vite-plus, publint, vitest, service-worker |
| @hono/vercel | adapters/vercel | pnpm | adapters/vercel/package.json |  | pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=16.9.0", "declared_in": "adapters/vercel/package.json:32"}]` | typescript, hono, vite-plus, publint, vitest, vercel |
|  | adapters/deno/test | deno | adapters/deno/test/deno.json |  |  | typescript | `[{"tool": "deno", "version": "2.4.5", "declared_in": ".tool-versions:3"}]` | deno, deno-test, hono |
|  | runtime-tests/deno | deno | runtime-tests/deno/deno.json |  | runtime-tests/deno/deno.lock | typescript, tsx | `[{"tool": "deno", "version": "2.4.5", "declared_in": ".tool-versions:3"}]` | deno, deno-test, @std/assert, @std/path, @std/testing, hono |
|  | benchmarks/routers-deno | deno | benchmarks/routers-deno/deno.json |  | benchmarks/routers-deno/deno.lock | typescript |  | deno, mitata, find-my-way, koa-router, koa-tree-router, @medley/router, trek-router, unpkg |
|  | benchmarks/fetch | npm | benchmarks/fetch/package.json |  |  | typescript, javascript, shell |  | mitata, bun, node, git-worktree |
| jsx | benchmarks/jsx | yarn | benchmarks/jsx/package.json |  | benchmarks/jsx/yarn.lock | typescript, tsx |  | benchmark, esbuild, react, react-dom, preact, preact-render-to-string, nano-jsx, hono |
|  | benchmarks/query-param | npm | benchmarks/query-param/package.json |  | benchmarks/query-param/package-lock.json | typescript |  | mitata, tsx, fast-querystring, qs |
|  | benchmarks/routers | bun | benchmarks/routers/package.json |  | benchmarks/routers/bun.lock | typescript |  | mitata, tsx, express, find-my-way, koa-router, koa-tree-router, @medley/router, memoirist, radix3, rou3, trek-router |
|  | benchmarks/utils | npm | benchmarks/utils/package.json |  |  | typescript, javascript |  | mitata |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| workspace dependency | @hono/aws-lambda | hono | adapters/aws-lambda/package.json:35 |
| workspace dependency | @hono/bun | hono | adapters/bun/package.json:35 |
| workspace dependency | @hono/cloudflare-workers | hono | adapters/cloudflare-workers/package.json:35 |
| workspace dependency | @hono/deno | hono | adapters/deno/package.json:36 |
| workspace dependency | @hono/lambda-edge | hono | adapters/lambda-edge/package.json:35 |
| workspace dependency | @hono/netlify | hono | adapters/netlify/package.json:35 |
| workspace dependency | @hono/service-worker | hono | adapters/service-worker/package.json:35 |
| workspace dependency | @hono/vercel | hono | adapters/vercel/package.json:35 |
| import map to local source | adapters/deno/test | hono | adapters/deno/test/deno.json:13 |
| import map to local source | runtime-tests/deno | hono | runtime-tests/deno/deno.json:12 |
| relative source import | benchmarks/routers-deno | hono | benchmarks/routers-deno/src/hono.mts:1 |
| relative source import | benchmarks/routers | hono | benchmarks/routers/src/hono.mts:1 |
| relative source import | benchmarks/query-param | hono | benchmarks/query-param/src/hono.mts:1 |
| relative source import | jsx | hono | benchmarks/jsx/src/hono.ts:1 |
| source path default | benchmarks/fetch | hono | benchmarks/fetch/bench.mts:21 |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| Github Actions | servizio o API | .github/workflows/ci.yml:23 | github.actions | .github/workflows |
| GitHub | servizio o API | package.json:663 | github | build/release-adapter.ts:56, .github/workflows/perf.yml:97, benchmarks/http-server/benchmark.ts:103, .github/workflows/perf.yml:60 |
| Codecov | servizio o API | codecov.yml:1, .github/workflows/ci.yml:35 | codecov | .github/workflows/ci.yml:35 |
| npm registry | servizio o API | package.json:666 | npm | .github/workflows/release.yml:41, .github/workflows/release.yml:99 |
| JSR | servizio o API | jsr.json:2, adapters/deno/deno.json:7, adapters/netlify/deno.json:7, runtime-tests/deno/deno.json:9 |  | .github/workflows/release.yml:60, .github/workflows/release.yml:113, .github/workflows/ci.yml:87 |
| pkg.pr.new | servizio o API | package.json:699 |  | .github/workflows/cr.yml:50 |
| unpkg | servizio o API | benchmarks/routers-deno/deno.json:3 |  | benchmarks/routers-deno/deno.json:3 |
| AWS Lambda | servizio o API | adapters/aws-lambda/package.json:4 | aws.lambda | adapters/aws-lambda/src/handler.ts:243, src/adapter/aws-lambda/handler.ts:265 |
| AWS CloudFront (Lambda@Edge) | servizio o API | adapters/lambda-edge/package.json:4 | aws.cloudfront | adapters/lambda-edge/src/handler.ts:115 |
| Cloudflare Workers | servizio o API | adapters/cloudflare-workers/package.json:4 | cloudflare.workers | adapters/cloudflare-workers/src/serve-static.ts:33, adapters/cloudflare-workers/src/websocket.ts:5, runtime-tests/workerd/index.test.ts:8 |
| Cloudflare Pages | servizio o API | src/adapter/cloudflare-pages/index.ts:1 | cloudflare.pages | src/adapter/cloudflare-pages/handler.ts:38 |
| Vercel | servizio o API | adapters/vercel/package.json:4 | vercel | adapters/vercel/src/handler.ts:4 |
| Netlify | servizio o API | adapters/netlify/package.json:4 | netlify | adapters/netlify/src/handler.ts:4 |
| JWKS endpoint | autenticazione | src/middleware/jwk/jwk.ts:52 |  | src/utils/jwt/jwt.ts:250 |
| Upstream HTTP service | servizio o API | src/helper/proxy/index.ts:160 |  | src/helper/proxy/index.ts:177 |
| Cache Storage | database | src/middleware/cache/index.ts:300 |  | src/middleware/cache/index.ts:301, src/middleware/cache/index.ts:319 |

## 9. Entry points

### public_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| hono | the application class with the default SmartRouter (RegExpRouter and TrieRouter) | src/hono.ts::Hono | src/hono.ts:16 |
| hono | app.fetch(request, env, executionCtx): the entry point every runtime calls | src/hono-base.ts::fetch | src/hono-base.ts:498 |
| hono | hono/tiny preset with PatternRouter | src/preset/tiny.ts::Hono | src/preset/tiny.ts:11 |
| hono | hono/quick preset | src/preset/quick.ts::Hono | src/preset/quick.ts:13 |
| hono | hono/client typed RPC client | src/client/client.ts::hc | src/client/client.ts:151 |
| hono | hono/validator input validation middleware | src/validator/validator.ts::validator | src/validator/validator.ts:46 |
| hono | hono/basic-auth | src/middleware/basic-auth/index.ts::basicAuth | src/middleware/basic-auth/index.ts:81 |
| hono | hono/bearer-auth | src/middleware/bearer-auth/index.ts::bearerAuth | src/middleware/bearer-auth/index.ts:105 |
| hono | hono/jwt | src/middleware/jwt/jwt.ts::jwt | src/middleware/jwt/jwt.ts:54 |
| hono | hono/jwk, with remote JWKS | src/middleware/jwk/jwk.ts::jwk | src/middleware/jwk/jwk.ts:49 |
| hono | hono/cors | src/middleware/cors/index.ts::cors | src/middleware/cors/index.ts:63 |
| hono | hono/csrf | src/middleware/csrf/index.ts::csrf | src/middleware/csrf/index.ts:94 |
| hono | hono/secure-headers | src/middleware/secure-headers/secure-headers.ts::secureHeaders | src/middleware/secure-headers/secure-headers.ts:182 |
| hono | hono/cache over the Web Cache API | src/middleware/cache/index.ts::cache | src/middleware/cache/index.ts:183 |
| hono | hono/serve-static base for the adapters | src/middleware/serve-static/index.ts::serveStatic | src/middleware/serve-static/index.ts:38 |
| hono | hono/logger | src/middleware/logger/index.ts::logger | src/middleware/logger/index.ts:81 |
| hono | hono/streaming Server-Sent Events | src/helper/streaming/sse.ts::streamSSE | src/helper/streaming/sse.ts:73 |
| hono | hono/ws base for the adapters' upgradeWebSocket | src/helper/websocket/index.ts::defineWebSocketHelper | src/helper/websocket/index.ts:121 |
| hono | hono/ssg static site generation | src/helper/ssg/ssg.ts::toSSG | src/helper/ssg/ssg.ts:375 |
| hono | hono/proxy | src/helper/proxy/index.ts::proxy | src/helper/proxy/index.ts:160 |
| hono | hono/testing typed test client | src/helper/testing/index.ts::testClient | src/helper/testing/index.ts:17 |
| hono | hono/jsx/streaming | src/jsx/streaming.ts::renderToReadableStream | src/jsx/streaming.ts:157 |
| hono | hono/jsx/dom/client | src/jsx/dom/client.ts::createRoot | src/jsx/dom/client.ts:23 |
| @hono/aws-lambda | Lambda handler; streamHandle at line 142 for response streaming | adapters/aws-lambda/src/handler.ts::handle | adapters/aws-lambda/src/handler.ts:243 |
| @hono/bun | static files for Bun; also upgradeWebSocket, websocket, toSSG, getConnInfo | adapters/bun/src/serve-static.ts::serveStatic | adapters/bun/src/serve-static.ts:8 |
| @hono/cloudflare-workers | static assets from KV; also upgradeWebSocket, getConnInfo | adapters/cloudflare-workers/src/serve-static.ts::serveStatic | adapters/cloudflare-workers/src/serve-static.ts:21 |
| @hono/deno | static files for Deno; also upgradeWebSocket, toSSG, getConnInfo | adapters/deno/src/serve-static.ts::serveStatic | adapters/deno/src/serve-static.ts:8 |
| @hono/lambda-edge | Lambda@Edge handler | adapters/lambda-edge/src/handler.ts::handle | adapters/lambda-edge/src/handler.ts:115 |
| @hono/netlify | Netlify Edge Function handler | adapters/netlify/src/handler.ts::handle | adapters/netlify/src/handler.ts:4 |
| @hono/service-worker | fetch event handler; fire() registers it | adapters/service-worker/src/handler.ts::handle | adapters/service-worker/src/handler.ts:18 |
| @hono/vercel | Vercel Function handler | adapters/vercel/src/handler.ts::handle | adapters/vercel/src/handler.ts:4 |

### route

| module | method | path | handler | at | note | literal |
| --- | --- | --- | --- | --- | --- | --- |
| hono | GET | / | runtime-tests/workerd/index.ts:7 | runtime-tests/workerd/index.ts:7 | workerd test worker |  |
| hono | GET | /env | runtime-tests/workerd/index.ts:9 | runtime-tests/workerd/index.ts:9 | workerd test worker; returns the NAME binding |  |
| hono | GET | /color | runtime-tests/workerd/index.ts:14 | runtime-tests/workerd/index.ts:14 | workerd test worker |  |
| hono | GET | / | benchmarks/http-server/benchmark.ts:43 | benchmarks/http-server/benchmark.ts:43 | benchmark app declared in a template string and written to .benchmark-temp at run time |  |
| hono | POST | /json | benchmarks/http-server/benchmark.ts:44 | benchmarks/http-server/benchmark.ts:44 | benchmark app template |  |
| hono | GET | /id/:id | benchmarks/http-server/benchmark.ts:45 | benchmarks/http-server/benchmark.ts:45 | benchmark app template | /id/:id |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| @hono/service-worker | fetch event of a browser Service Worker | adapters/service-worker/src/index.ts::fire | adapters/service-worker/src/index.ts:33 |

### scheduled

| module | what | at |
| --- | --- | --- |
| hono | daily stale-issue closing with actions/stale | .github/workflows/no-response.yml:5 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| hono | build/release-adapter.ts | build/release-adapter.ts:11 | node ./build/release-adapter.ts <name> <bump> (pnpm run release:adapter) |
| hono | benchmarks/http-server/benchmark.ts | benchmarks/http-server/benchmark.ts:22 | bun run benchmark.ts in benchmarks/http-server |
| hono | benchmarks/jsx-dom/benchmark.ts | benchmarks/jsx-dom/benchmark.ts:1 | bun benchmarks/jsx-dom/benchmark.ts from the root |
| hono | perf-measures/type-check/scripts/generate-app.ts | perf-measures/type-check/scripts/generate-app.ts:4 | bun scripts/generate-app.ts in perf-measures/type-check |
| hono | perf-measures/bundle-check/scripts/check-bundle-size.ts | perf-measures/bundle-check/scripts/check-bundle-size.ts:1 | bun perf-measures/bundle-check/scripts/check-bundle-size.ts |
| benchmarks/fetch | benchmarks/fetch/bench.mts | benchmarks/fetch/bench.mts:21 | bun bench.mts or node bench.mts; compare.sh for two refs |
| jsx | benchmarks/jsx/src/benchmark.ts | benchmarks/jsx/package.json:7 | bench:bun or bench:node |
| benchmarks/query-param | benchmarks/query-param/src/bench.mts | benchmarks/query-param/package.json:3 | bench:node or bench:bun |
| benchmarks/routers | benchmarks/routers/src/bench.mts | benchmarks/routers/package.json:3 | bench:node or bench:bun |
| benchmarks/routers-deno | benchmarks/routers-deno/src/bench.mts | benchmarks/routers-deno/src/bench.mts:1 | deno run of src/bench.mts (README) |

### test

| module | what | at | runner | tests |
| --- | --- | --- | --- | --- |
| hono | project main: src/**/*.test.ts(x) and build/**/*.test.ts | vitest.config.ts:41 | vitest | 128 |
| hono | project jsx-runtime-default: src/jsx/dom tests with the hono/jsx runtime | vitest.config.ts:54 | vitest |  |
| hono | project jsx-runtime-dom: src/jsx/dom tests with the hono/jsx/dom runtime | vitest.config.ts:67 | vitest |  |
| hono | project node: framework over @hono/node-server | runtime-tests/node/vitest.config.ts:9 | vitest |  |
| hono | project workerd: worker started by wrangler unstable_dev | runtime-tests/workerd/vitest.config.ts:6 | vitest |  |
| hono | project fastly: Fastly Compute through vite-plugin-fastly-js-compute | runtime-tests/fastly/vitest.config.ts:8 | vitest |  |
| hono | framework, middleware and JSX on Bun | runtime-tests/bun/index.test.tsx:19 | bun test |  |
| hono | JSX with the precompile and react-jsx configurations | runtime-tests/deno-jsx/jsx.test.tsx:1 | deno test |  |
| runtime-tests/deno | framework, middleware and streaming on Deno | runtime-tests/deno/hono.test.ts:9 | deno test |  |
| adapters/deno/test | Deno adapter tests on Deno against the local src/ | adapters/deno/test/deno.json:13 | deno test |  |
| @hono/aws-lambda | tests of adapters/aws-lambda/src after tsc | adapters/aws-lambda/package.json:18 | vitest |  |
| @hono/bun | tests of adapters/bun/src after tsc | adapters/bun/package.json:18 | bun test |  |
| @hono/cloudflare-workers | tests of adapters/cloudflare-workers/src after tsc | adapters/cloudflare-workers/package.json:18 | vitest |  |
| @hono/deno | tests of adapters/deno/src after tsc | adapters/deno/package.json:18 | vitest |  |
| @hono/lambda-edge | tests of adapters/lambda-edge/src after tsc | adapters/lambda-edge/package.json:18 | vitest |  |
| @hono/netlify | tests of adapters/netlify/src after tsc | adapters/netlify/package.json:18 | vitest |  |
| @hono/service-worker | tests of adapters/service-worker/src after tsc | adapters/service-worker/package.json:18 | vitest |  |
| @hono/vercel | tests of adapters/vercel/src after tsc | adapters/vercel/package.json:18 | vitest |  |

### workflow

| module | what | at |
| --- | --- | --- |
| hono | ci: check, build, tests on Node, Deno, Bun (Linux and Windows), Fastly, workerd, JSR dry run, coverage to Codecov | .github/workflows/ci.yml:2 |
| hono | ci-adapters: format, lint, build and test every adapter, Deno tests of @hono/deno | .github/workflows/ci-adapters.yml:2 |
| hono | release: v* tags to npm and JSR, @hono/* tags to npm and, with a deno.json, JSR | .github/workflows/release.yml:3 |
| hono | cr: preview packages on pkg.pr.new | .github/workflows/cr.yml:2 |
| hono | perf: type-check, bundle size and HTTP benchmark on labelled pull requests | .github/workflows/perf.yml:2 |
| hono | autofix.ci: pnpm run check:fix and a fix commit | .github/workflows/autofix.yml:3 |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
|  | hono | GET | / | runtime-tests/workerd/index.test.ts:22 | runtime-tests/workerd/index.ts:7 |
|  | hono | GET | /env | runtime-tests/workerd/index.test.ts:28 | runtime-tests/workerd/index.ts:9 |
|  | hono | GET | /color | runtime-tests/workerd/index.test.ts:34 | runtime-tests/workerd/index.ts:14 |
|  | hono | GET | /color | runtime-tests/workerd/index.test.ts:58 | runtime-tests/workerd/index.ts:14 |
|  | hono | GET | / | benchmarks/http-server/benchmark.ts:137 | benchmarks/http-server/benchmark.ts:43 |
|  | hono | GET | /id/:id | benchmarks/http-server/benchmark.ts:142 | benchmarks/http-server/benchmark.ts:45 |
|  | hono | POST | /json | benchmarks/http-server/benchmark.ts:148 | benchmarks/http-server/benchmark.ts:44 |
| bombardier load | hono | GET | / | benchmarks/http-server/benchmark.ts:185 | benchmarks/http-server/benchmark.ts:43 |
| bombardier load | hono | GET | /id/:id | benchmarks/http-server/benchmark.ts:186 | benchmarks/http-server/benchmark.ts:45 |
| bombardier load | hono | POST | /json | benchmarks/http-server/benchmark.ts:187 | benchmarks/http-server/benchmark.ts:44 |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| JWKS endpoint | fetch of the JWKS URI to get verification keys | src/utils/jwt/jwt.ts:250 |
| Upstream HTTP service | fetch of the forwarded request | src/helper/proxy/index.ts:177 |
| Cache Storage | caches.open, match and put | src/middleware/cache/index.ts:300 |
| cloudflare.workers | get of an asset from the __STATIC_CONTENT KV namespace | adapters/cloudflare-workers/src/utils.ts:45 |
| cloudflare.workers | local workerd started by wrangler unstable_dev | runtime-tests/workerd/index.test.ts:8 |
| codecov | upload of the merged coverage | .github/workflows/ci.yml:35 |
| JSR | jsr publish --dry-run | .github/workflows/ci.yml:87 |
| npm | npm stage publish of hono | .github/workflows/release.yml:41 |
| JSR | publish-on-tag of @hono/hono | .github/workflows/release.yml:60 |
| npm | npm stage publish of an adapter tarball | .github/workflows/release.yml:99 |
| JSR | deno publish of an adapter with a deno.json | .github/workflows/release.yml:113 |
| pkg.pr.new | pkg-pr-new publish --compact | .github/workflows/cr.yml:50 |
| github | download of the bombardier release binary | .github/workflows/perf.yml:60 |
| github | pull request comment with the benchmark results | .github/workflows/perf.yml:97 |
| github | git push of the release commit and tag | build/release-adapter.ts:56 |
| github | git fetch origin before checking out the baseline ref | benchmarks/http-server/benchmark.ts:103 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| cache/web-cache | runtime Cache API (caches) keyed by request URL | src/middleware/cache/index.ts:300 | database | src/middleware/cache/index.ts:319, src/middleware/cache/index.ts:321 | src/middleware/cache/index.ts:301 |
| files/static | application's static files on disk | src/middleware/serve-static/index.ts:38 | filesystem |  | adapters/bun/src/serve-static.ts:14, adapters/deno/src/serve-static.ts:18, src/adapter/bun/serve-static.ts:11, src/adapter/deno/serve-static.ts:11 |
| kv/__STATIC_CONTENT | Cloudflare Workers KV namespace of Workers Sites assets | adapters/cloudflare-workers/src/utils.ts:1 | database |  | adapters/cloudflare-workers/src/utils.ts:45 |
| files/ssg-output | output folder of toSSG (./static by default) | src/helper/ssg/ssg.ts:375 | filesystem | src/helper/ssg/ssg.ts:336, adapters/bun/src/ssg.ts:15, adapters/deno/src/ssg.ts:13 |  |
| memory/context-storage | AsyncLocalStorage holding the current Context | src/middleware/context-storage/index.ts:10 | entità | src/middleware/context-storage/index.ts::contextStorage | src/middleware/context-storage/index.ts::getContext |
| files/benchmark-results | benchmarks/http-server/benchmark-results.md | benchmarks/http-server/benchmark.ts:315 | filesystem | benchmarks/http-server/benchmark.ts:315 | .github/workflows/perf.yml:73 |
| files/perf-measures | generated type-check app and size and diagnostics JSON of perf-measures | .github/actions/perf-measures/action.yml:57 | filesystem | .github/actions/perf-measures/action.yml:30, .github/actions/perf-measures/action.yml:48 | .github/actions/perf-measures/action.yml:57 |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| environment variable or binding read by the runtime tests through env(c) | runtime-tests/node/vitest.config.ts:6, runtime-tests/workerd/index.test.ts:10, .github/workflows/ci.yml:97 | NAME | runtime-tests/workerd/index.ts:10, runtime-tests/deno/hono.test.ts:32, runtime-tests/bun/index.test.tsx:46 |
| environment variable that turns off coloured logger output | src/utils/color.ts:8 | NO_COLOR | src/utils/color.ts:23, src/utils/color.ts:48 |
| label of the type checker in perf-measures results | .github/actions/perf-measures/action.yml:34 | BENCHMARK_TS_IMPL_LABEL | perf-measures/type-check/scripts/process-results.ts:9 |
| source folder the fetch benchmark imports | benchmarks/fetch/compare.sh:29 | HONO_SRC | benchmarks/fetch/bench.mts:21 |
| label of a fetch benchmark run | benchmarks/fetch/compare.sh:29 | HONO_LABEL | benchmarks/fetch/bench.mts:22 |
| JSON output switch of the fetch benchmark | benchmarks/fetch/compare.sh:29 | HONO_JSON | benchmarks/fetch/bench.mts:23 |
| case filter of the fetch benchmark | benchmarks/fetch/bench.mts:58 | HONO_CASE | benchmarks/fetch/bench.mts:58 |
| runtime of compare.sh (bun by default) | benchmarks/fetch/compare.sh:14 | RUNTIME | benchmarks/fetch/compare.sh:29 |
| rounds of compare.sh (3 by default) | benchmarks/fetch/compare.sh:15 | ROUNDS | benchmarks/fetch/compare.sh:32 |
| paths of the custom metrics octocov reports | .github/actions/perf-measures/action.yml:57 | OCTOCOV_CUSTOM_METRICS_* | .github/actions/perf-measures/action.yml:53 |
| type check run before the Vitest tests | tsconfig.spec.json | tsconfig.spec.json | package.json:14 |
| versions of Node.js, Bun, Deno and pnpm used by every CI job | .tool-versions | .tool-versions | .github/workflows/ci.yml:47 |
| pnpm setting that turns off install scripts of esbuild, msw, sharp, unrs-resolver and workerd | pnpm-workspace.yaml:5 | allowBuilds |  |

## 14. Commands the project declares

| kind | unit | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | shell | also_in | from_docs | configured_in | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | hono |  | . | pnpm, run, test | ci | dichiarato | .github/workflows/ci.yml:63 | pnpm run test | Type-checks the tests and runs the Vitest projects main, jsx-runtime-default, jsx-runtime-dom and the runtime-tests projects with coverage, in the Main job. | vitest | unit | `[{"root": ".", "argv": ["pnpm", "run", "check"], "declared_in": ".github/workflows/ci.yml:58"}, {"root": ".", "argv": ["pnpm", "run", "build"], "declared_in": ".github/workflows/ci.yml:62"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:45"}, {"name": "bun", "at": ".github/workflows/ci.yml:48"}, {"name": "pnpm", "at": ".github/workflows/ci.yml:51"}, {"name": "workspace dependencies installed by pnpm/action-setup (run_install: true)", "at": ".github/workflows/ci.yml:54"}]}` | vitest.config.ts:25 adds runtime-tests/*/vitest.config.ts to the projects and the script passes no --project, so the node, workerd and fastly projects run here too (the Main job builds first, ci.yml:62); workerd starts a local worker through wrangler. | not measured |  |  |  |  |  |
| tests | hono |  | . | tsc, -p, tsconfig.spec.json, &&, vp, test, --run | project | dichiarato | package.json:14 | tsc -p tsconfig.spec.json && vp test --run | Type-checks the test files with tsc, then runs every Vitest project once through vite-plus. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}], "tools": [{"name": "node", "at": ".tool-versions:1"}, {"name": "pnpm", "at": ".tool-versions:4"}]}` | vitest.config.ts:24-25: the projects are main, jsx-runtime-default, jsx-runtime-dom and runtime-tests/*/vitest.config.ts (node, workerd, fastly). | not measured | yes |  |  |  |  |
| tests | hono |  | . | vp, test, --watch | project | dichiarato | package.json:15 | vp test --watch | Runs the Vitest projects in watch mode. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` | It keeps running and re-runs on file changes. | not measured |  |  |  |  |  |
| tests | hono |  | . | vp, test, --run, --coverage | project | dichiarato | package.json:32 | vp test --run --coverage | Runs the Vitest projects once with v8 coverage written to coverage/raw/default. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | pnpm, run, test, &&, pnpm, run, test:deno, &&, pnpm, run, test:bun | project | dichiarato | package.json:21 | pnpm run test && pnpm run test:deno && pnpm run test:bun | Runs the Vitest suite, then the Deno and Bun runtime tests. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}], "tools": [{"name": "node", "at": ".tool-versions:1"}, {"name": "pnpm", "at": ".tool-versions:4"}, {"name": "deno", "at": ".tool-versions:3"}, {"name": "bun", "at": ".tool-versions:2"}]}` | Three runners in sequence: vitest, deno test and bun test. | not measured | yes |  |  |  |  |
| tests | hono |  | . | deno, test, --allow-read, --allow-env, --allow-write, --allow-net, -c, runtime-tests/deno/deno.json, runtime-tests/deno, &&, deno, test, --no-lock, -c, runtime-tests/deno-jsx/deno.precompile.json, runtime-tests/deno-jsx, &&, deno, test, --no-lock, -c, runtime-tests/deno-jsx/deno.react-jsx.json, runtime-tests/deno-jsx | project | dichiarato | package.json:16 | deno test --allow-read --allow-env --allow-write --allow-net -c runtime-tests/deno/deno.json | Runs the Deno runtime tests and the Deno JSX tests with the precompile and react-jsx configurations. | deno test | integration |  | `{"tools": [{"name": "deno", "at": ".tool-versions:3"}]}` |  | not measured | yes |  |  |  |  |
| tests | runtime-tests/deno |  | . | env, NAME=Deno, deno, test, --coverage=coverage/raw/deno-runtime, --allow-read, --allow-env, --allow-write, --allow-net, -c, runtime-tests/deno/deno.json, runtime-tests/deno | ci | dichiarato | .github/workflows/ci.yml:97 | env NAME=Deno deno test --coverage=coverage/raw/deno-runtime | Runs the framework, middleware and streaming tests on Deno with coverage, in the Deno job. | deno test | integration |  | `{"env": [{"name": "NAME", "at": ".github/workflows/ci.yml:97"}], "tools": [{"name": "deno", "at": ".github/workflows/ci.yml:94"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | deno, test, -c, runtime-tests/deno-jsx/deno.precompile.json, --coverage=coverage/raw/deno-precompile-jsx, runtime-tests/deno-jsx | ci | dichiarato | .github/workflows/ci.yml:98 | deno test -c runtime-tests/deno-jsx/deno.precompile.json | Runs the JSX tests on Deno with the precompile JSX transform. | deno test | unit |  | `{"tools": [{"name": "deno", "at": ".github/workflows/ci.yml:94"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | deno, test, -c, runtime-tests/deno-jsx/deno.react-jsx.json, --coverage=coverage/raw/deno-react-jsx, runtime-tests/deno-jsx | ci | dichiarato | .github/workflows/ci.yml:99 | deno test -c runtime-tests/deno-jsx/deno.react-jsx.json | Runs the JSX tests on Deno with the react-jsx transform. | deno test | unit |  | `{"tools": [{"name": "deno", "at": ".github/workflows/ci.yml:94"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | pnpm, run, test:bun | ci | dichiarato | .github/workflows/ci.yml:122 | pnpm run test:bun | Runs the Bun runtime tests on Linux and on Windows. | bun test | integration |  | `{"tools": [{"name": "bun", "at": ".github/workflows/ci.yml:112"}, {"name": "pnpm", "at": ".github/workflows/ci.yml:115"}, {"name": "workspace dependencies installed by pnpm/action-setup (run_install: true)", "at": ".github/workflows/ci.yml:118"}]}` |  | not measured |  | .github/workflows/ci.yml:143 |  |  |  |
| tests | hono |  | . | bun, test, --jsx-import-source, ../../src/jsx, runtime-tests/bun | project | dichiarato | package.json:17 | bun test --jsx-import-source ../../src/jsx runtime-tests/bun | Runs the framework, middleware and JSX tests on Bun, with coverage from bunfig.toml. | bun test | integration |  | `{"tools": [{"name": "bun", "at": ".tool-versions:2"}], "files": [{"name": "bunfig.toml", "at": "bunfig.toml:2"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | pnpm, run, test:fastly | ci | dichiarato | .github/workflows/ci.yml:161 | pnpm run test:fastly | Runs the fastly Vitest project: the framework on Fastly Compute through vite-plugin-fastly-js-compute. | vitest | integration | `[{"root": ".", "argv": ["pnpm", "run", "build"], "declared_in": ".github/workflows/ci.yml:160"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:157"}, {"name": "bun", "at": ".github/workflows/ci.yml:150"}, {"name": "pnpm", "at": ".github/workflows/ci.yml:153"}, {"name": "workspace dependencies installed by pnpm/action-setup (run_install: true)", "at": ".github/workflows/ci.yml:156"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | vp, test, --run, --project, fastly | project | dichiarato | package.json:18 | vp test --run --project fastly | Runs only the fastly Vitest project. | vitest | integration |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | pnpm, run, test:node | ci | dichiarato | .github/workflows/ci.yml:185 | pnpm run test:node | Runs the node Vitest project: the framework on Node.js through @hono/node-server, on Node 20, 22 and 24 in CI. | vitest | integration | `[{"root": ".", "argv": ["pnpm", "run", "build"], "declared_in": ".github/workflows/ci.yml:184"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:171"}, {"name": "bun", "at": ".github/workflows/ci.yml:174"}, {"name": "pnpm", "at": ".github/workflows/ci.yml:177"}, {"name": "workspace dependencies installed by pnpm/action-setup (run_install: true)", "at": ".github/workflows/ci.yml:180"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | vp, test, --run, --project, node | project | dichiarato | package.json:19 | vp test --run --project node | Runs only the node Vitest project. | vitest | integration |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | pnpm, run, test:workerd | ci | dichiarato | .github/workflows/ci.yml:206 | pnpm run test:workerd | Runs the workerd Vitest project: the framework on workerd, starting runtime-tests/workerd/index.ts with wrangler's unstable_dev. | vitest | integration | `[{"root": ".", "argv": ["pnpm", "run", "build"], "declared_in": ".github/workflows/ci.yml:205"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:192"}, {"name": "bun", "at": ".github/workflows/ci.yml:195"}, {"name": "pnpm", "at": ".github/workflows/ci.yml:198"}, {"name": "workspace dependencies installed by pnpm/action-setup (run_install: true)", "at": ".github/workflows/ci.yml:201"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | vp, test, --run, --project, workerd | project | dichiarato | package.json:20 | vp test --run --project workerd | Runs only the workerd Vitest project. | vitest | integration |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured |  |  |  |  |  |
| tests | hono |  | . | pnpm, -r, --filter, ./adapters/*, run, test | project | dichiarato | package.json:37 | pnpm -r --filter \"./adapters/*\" run test | Runs the test script of every adapter package. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` | The Bun adapter's test script runs bun test instead of Vitest. | not measured |  |  |  |  |  |
| tests | hono |  | . | pnpm, run, test:adapters | ci | dichiarato | .github/workflows/ci-adapters.yml:48 | pnpm run test:adapters | Runs every adapter's tests after building hono and the adapters, in the Adapters job. | vitest | unit | `[{"root": ".", "argv": ["pnpm", "run", "build"], "declared_in": ".github/workflows/ci-adapters.yml:46"}, {"root": ".", "argv": ["pnpm", "run", "build:adapters"], "declared_in": ".github/workflows/ci-adapters.yml:47"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci-adapters.yml:31"}, {"name": "bun", "at": ".github/workflows/ci-adapters.yml:34"}, {"name": "pnpm", "at": ".github/workflows/ci-adapters.yml:37"}, {"name": "workspace dependencies installed by pnpm/action-setup (run_install: true)", "at": ".github/workflows/ci-adapters.yml:40"}]}` |  | not measured |  |  |  |  |  |
| tests | @hono/aws-lambda |  | adapters/aws-lambda | tsc, -p, tsconfig.json, &&, vp, test, --run | project | dichiarato | adapters/aws-lambda/package.json:18 | tsc -p tsconfig.json && vp test --run | Type-checks the aws-lambda adapter and runs its tests. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}, {"name": "pnpm run build", "at": ".github/workflows/ci-adapters.yml:46"}]}` | The adapter imports hono through the workspace link; CI builds hono first (ci-adapters.yml:46). | not measured | yes |  |  |  |  |
| tests | @hono/bun |  | adapters/bun | tsc, -p, tsconfig.json, &&, bun, test | project | dichiarato | adapters/bun/package.json:18 | tsc -p tsconfig.json && bun test | Type-checks the bun adapter and runs its tests. | bun test | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}, {"name": "pnpm run build", "at": ".github/workflows/ci-adapters.yml:46"}]}` | The adapter imports hono through the workspace link; CI builds hono first (ci-adapters.yml:46). | not measured | yes |  |  |  |  |
| tests | @hono/cloudflare-workers |  | adapters/cloudflare-workers | tsc, -p, tsconfig.json, &&, vp, test, --run | project | dichiarato | adapters/cloudflare-workers/package.json:18 | tsc -p tsconfig.json && vp test --run | Type-checks the cloudflare-workers adapter and runs its tests. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}, {"name": "pnpm run build", "at": ".github/workflows/ci-adapters.yml:46"}]}` | The adapter imports hono through the workspace link; CI builds hono first (ci-adapters.yml:46). | not measured | yes |  |  |  |  |
| tests | @hono/deno |  | adapters/deno | tsc, -p, tsconfig.json, &&, vp, test, --run | project | dichiarato | adapters/deno/package.json:18 | tsc -p tsconfig.json && vp test --run | Type-checks the deno adapter and runs its tests. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}, {"name": "pnpm run build", "at": ".github/workflows/ci-adapters.yml:46"}]}` | The adapter imports hono through the workspace link; CI builds hono first (ci-adapters.yml:46). | not measured | yes |  |  |  |  |
| tests | @hono/lambda-edge |  | adapters/lambda-edge | tsc, -p, tsconfig.json, &&, vp, test, --run | project | dichiarato | adapters/lambda-edge/package.json:18 | tsc -p tsconfig.json && vp test --run | Type-checks the lambda-edge adapter and runs its tests. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}, {"name": "pnpm run build", "at": ".github/workflows/ci-adapters.yml:46"}]}` | The adapter imports hono through the workspace link; CI builds hono first (ci-adapters.yml:46). | not measured | yes |  |  |  |  |
| tests | @hono/netlify |  | adapters/netlify | tsc, -p, tsconfig.json, &&, vp, test, --run | project | dichiarato | adapters/netlify/package.json:18 | tsc -p tsconfig.json && vp test --run | Type-checks the netlify adapter and runs its tests. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}, {"name": "pnpm run build", "at": ".github/workflows/ci-adapters.yml:46"}]}` | The adapter imports hono through the workspace link; CI builds hono first (ci-adapters.yml:46). | not measured | yes |  |  |  |  |
| tests | @hono/service-worker |  | adapters/service-worker | tsc, -p, tsconfig.json, &&, vp, test, --run | project | dichiarato | adapters/service-worker/package.json:18 | tsc -p tsconfig.json && vp test --run | Type-checks the service-worker adapter and runs its tests. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}, {"name": "pnpm run build", "at": ".github/workflows/ci-adapters.yml:46"}]}` | The adapter imports hono through the workspace link; CI builds hono first (ci-adapters.yml:46). | not measured | yes |  |  |  |  |
| tests | @hono/vercel |  | adapters/vercel | tsc, -p, tsconfig.json, &&, vp, test, --run | project | dichiarato | adapters/vercel/package.json:18 | tsc -p tsconfig.json && vp test --run | Type-checks the vercel adapter and runs its tests. | vitest | unit |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}, {"name": "pnpm run build", "at": ".github/workflows/ci-adapters.yml:46"}]}` | The adapter imports hono through the workspace link; CI builds hono first (ci-adapters.yml:46). | not measured | yes |  |  |  |  |
| tests | @hono/deno |  | adapters/deno | deno, test, --allow-read, --allow-env, --allow-write, --allow-net, -c, test/deno.json, test | project | dichiarato | adapters/deno/package.json:19 | deno test --allow-read --allow-env --allow-write --allow-net -c test/deno.json test | Runs the Deno adapter tests on Deno against the local src/ through test/deno.json. | deno test | unit |  | `{"tools": [{"name": "deno", "at": ".tool-versions:3"}]}` |  | not measured |  |  |  |  |  |
| tests | adapters/deno/test |  | adapters/deno | deno, test, --allow-read, --allow-env, --allow-write, --allow-net, -c, test/deno.json, test | project | dichiarato | adapters/deno/package.json:19 | deno test --allow-read --allow-env --allow-write --allow-net -c test/deno.json test | Runs the tests of this folder with its deno.json, from adapters/deno. | deno test | unit |  | `{"tools": [{"name": "deno", "at": ".tool-versions:3"}]}` | The same script as the @hono/deno entry: the folder is that script's target. | not measured |  |  |  |  |  |
| tests | @hono/deno |  | . | pnpm, --filter, @hono/deno, run, test:deno | ci | dichiarato | .github/workflows/ci-adapters.yml:52 | pnpm --filter @hono/deno run test:deno | Runs the Deno adapter tests on Deno in the Adapters job. | deno test | unit |  | `{"tools": [{"name": "deno", "at": ".github/workflows/ci-adapters.yml:49"}]}` |  | not measured |  |  |  |  |  |
| builds | hono |  | . | pnpm, run, build | ci | dichiarato | .github/workflows/ci.yml:62 | pnpm run build | Builds dist/ with vp pack and checks the package with publint. |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:45"}, {"name": "bun", "at": ".github/workflows/ci.yml:48"}, {"name": "pnpm", "at": ".github/workflows/ci.yml:51"}, {"name": "workspace dependencies installed by pnpm/action-setup (run_install: true)", "at": ".github/workflows/ci.yml:54"}]}` |  | not measured |  | .github/workflows/ci.yml:160, .github/workflows/ci.yml:184, .github/workflows/ci.yml:205, .github/workflows/ci-adapters.yml:46, .github/workflows/release.yml:39, .github/workflows/cr.yml:46 |  |  |  |
| builds | hono |  | . | pnpm, run, remove-dist, &&, vp, pack, &&, pnpm, run, copy:package.cjs.json, &&, publint | project | dichiarato | package.json:30 | pnpm run remove-dist && vp pack && pnpm run copy:package.cjs.json && publint | Removes dist/, builds ESM, CJS and declarations from src/ with vp pack, copies package.cjs.json into the CJS and types folders and runs publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}], "files": [{"name": "vite.config.ts", "at": "vite.config.ts:339"}]}` |  | not measured | yes |  |  |  |  |
| builds | hono | package.json:30 | . | vp, pack | project | dichiarato | package.json:30 | vp pack | Builds dist/, dist/cjs and dist/types from src/**/*.ts as vite.config.ts declares. |  |  |  | `{"files": [{"name": "vite.config.ts", "at": "vite.config.ts:339"}]}` |  | not measured |  |  |  |  |  |
| builds | hono | package.json:30 | . | cp, ./package.cjs.json, ./dist/cjs/package.json, &&, cp, ./package.cjs.json, ./dist/types/package.json | project | dichiarato | package.json:29 | cp ./package.cjs.json ./dist/cjs/package.json | Marks the CJS and types output folders as CommonJS. |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | hono |  | . | pnpm, run, remove-dist, &&, vp, pack, --watch, &&, pnpm, run, copy:package.cjs.json | project | dichiarato | package.json:31 | vp pack --watch | Rebuilds dist/ on every change. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` | vp pack --watch does not end, so the copy step after it runs only when the watcher stops. | not measured | yes |  |  |  |  |
| builds | hono |  | . | pnpm, -r, --filter, ./adapters/*, run, build | project | dichiarato | package.json:36 | pnpm -r --filter \"./adapters/*\" run build | Builds every adapter package. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured |  |  |  |  |  |
| builds | hono |  | . | pnpm, run, build:adapters | ci | dichiarato | .github/workflows/ci-adapters.yml:47 | pnpm run build:adapters | Builds every adapter package in the Adapters job. |  |  | `[{"root": ".", "argv": ["pnpm", "run", "build"], "declared_in": ".github/workflows/ci-adapters.yml:46"}]` |  |  | not measured |  |  |  |  |  |
| builds | hono |  | . | pnpm, --filter, ${{ steps.pkg.outputs.name }}, run, build | ci | dichiarato | .github/workflows/release.yml:95 | run build | Builds the adapter named by an @hono/<name>@<version> tag before packing it. |  |  |  |  | The package is chosen at run time from the tag (release.yml:92-94). | not measured | yes |  |  |  |  |
| builds | hono |  | . | pnpm, exec, tsc, --build | ci | dichiarato | .github/actions/perf-measures/action.yml:24 | pnpm exec tsc --build | Builds the TypeScript project references before the performance measures. |  |  |  |  |  | not measured | yes |  |  |  |  |
| builds | @hono/aws-lambda |  | adapters/aws-lambda | rm, -rf, dist, &&, vp, pack, &&, publint | project | dichiarato | adapters/aws-lambda/package.json:17 | rm -rf dist && vp pack && publint | Builds adapters/aws-lambda/dist (ESM and declarations) with vp pack and checks it with publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured | yes |  |  |  |  |
| builds | @hono/bun |  | adapters/bun | rm, -rf, dist, &&, vp, pack, &&, publint | project | dichiarato | adapters/bun/package.json:17 | rm -rf dist && vp pack && publint | Builds adapters/bun/dist (ESM and declarations) with vp pack and checks it with publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured | yes |  |  |  |  |
| builds | @hono/cloudflare-workers |  | adapters/cloudflare-workers | rm, -rf, dist, &&, vp, pack, &&, publint | project | dichiarato | adapters/cloudflare-workers/package.json:17 | rm -rf dist && vp pack && publint | Builds adapters/cloudflare-workers/dist (ESM and declarations) with vp pack and checks it with publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured | yes |  |  |  |  |
| builds | @hono/deno |  | adapters/deno | rm, -rf, dist, &&, vp, pack, &&, publint | project | dichiarato | adapters/deno/package.json:17 | rm -rf dist && vp pack && publint | Builds adapters/deno/dist (ESM and declarations) with vp pack and checks it with publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured | yes |  |  |  |  |
| builds | @hono/lambda-edge |  | adapters/lambda-edge | rm, -rf, dist, &&, vp, pack, &&, publint | project | dichiarato | adapters/lambda-edge/package.json:17 | rm -rf dist && vp pack && publint | Builds adapters/lambda-edge/dist (ESM and declarations) with vp pack and checks it with publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured | yes |  |  |  |  |
| builds | @hono/netlify |  | adapters/netlify | rm, -rf, dist, &&, vp, pack, &&, publint | project | dichiarato | adapters/netlify/package.json:17 | rm -rf dist && vp pack && publint | Builds adapters/netlify/dist (ESM and declarations) with vp pack and checks it with publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured | yes |  |  |  |  |
| builds | @hono/service-worker |  | adapters/service-worker | rm, -rf, dist, &&, vp, pack, &&, publint | project | dichiarato | adapters/service-worker/package.json:17 | rm -rf dist && vp pack && publint | Builds adapters/service-worker/dist (ESM and declarations) with vp pack and checks it with publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured | yes |  |  |  |  |
| builds | @hono/vercel |  | adapters/vercel | rm, -rf, dist, &&, vp, pack, &&, publint | project | dichiarato | adapters/vercel/package.json:17 | rm -rf dist && vp pack && publint | Builds adapters/vercel/dist (ESM and declarations) with vp pack and checks it with publint. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": "docs/CONTRIBUTING.md:36"}]}` |  | not measured | yes |  |  |  |  |
| builds | jsx |  | benchmarks/jsx | esbuild, --minify, --minify-syntax, --tree-shaking=true, --bundle, src/{hono,react,preact,nano}.ts, --outdir=dist | project | dichiarato | benchmarks/jsx/package.json:9 | esbuild --minify --minify-syntax --tree-shaking=true --bundle | Bundles the four JSX renderers to compare their sizes. |  |  |  |  |  | not measured | yes |  |  |  |  |
| prepares | hono |  | . | pnpm, install, --frozen-lockfile | project | dichiarato | docs/CONTRIBUTING.md:36 | pnpm install --frozen-lockfile | Installs the workspace dependencies from pnpm-lock.yaml for local development. |  |  |  | `{"tools": [{"name": "pnpm", "at": ".tool-versions:4"}, {"name": "node", "at": ".tool-versions:1"}, {"name": "bun", "at": ".tool-versions:2"}]}` |  | not measured |  |  | yes | pnpm-lock.yaml:1 | hono, @hono/aws-lambda, @hono/bun, @hono/cloudflare-workers, @hono/deno, @hono/lambda-edge, @hono/netlify, @hono/service-worker, @hono/vercel |
| prepares | hono |  | . | npm, install, -g, npm@11.17.0 | ci | dichiarato | .github/workflows/release.yml:38 | npm install -g npm@11.17.0 | Installs the npm version that has npm stage publish, before a release. |  |  |  |  |  | not measured |  | .github/workflows/release.yml:87 |  |  |  |
| prepares | hono |  | . | deno, install, --no-lock, --allow-scripts | ci | dichiarato | .github/workflows/release.yml:58 | deno install --no-lock --allow-scripts | Installs the dependencies Deno sees before the JSR publish of @hono/hono. |  |  |  | `{"tools": [{"name": "deno", "at": ".github/workflows/release.yml:55"}]}` | --allow-scripts runs the dependencies' install scripts. | not measured |  |  |  |  |  |
| prepares | benchmarks/routers |  | benchmarks/routers | bun, install, --frozen-lockfile | project | dichiarato | benchmarks/routers/README.md:19 | bun install --frozen-lockfile | Installs the compared router libraries for the router benchmark. |  |  |  | `{"tools": [{"name": "bun", "at": ".tool-versions:2"}]}` | bun.lock pins versions outside the ranges of package.json (express, find-my-way, koa-router, memoirist, rou3), so a frozen install is expected to refuse it. | not measured |  |  | yes | benchmarks/routers/bun.lock:1 |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NAME | Runtime name the runtime tests read through env(c) to check that environment variables and bindings reach the app. | no | hono, runtime-tests/deno | tests | runtime-tests/workerd/index.ts:10, runtime-tests/deno/hono.test.ts:32, runtime-tests/bun/index.test.tsx:46 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:97", "how": "literal"}, {"where": "script", "at": "runtime-tests/node/vitest.config.ts:6", "how": "literal"}, {"where": "script", "at": "runtime-tests/workerd/index.test.ts:10", "how": "literal"}, {"where": "script", "at": "runtime-tests/deno/hono.test.ts:9", "how": "literal"}, {"where": "script", "at": "runtime-tests/bun/index.test.tsx:19", "how": "literal"}]` |  |
| NO_COLOR | When present, the logger prints without colours; the colour tests set it to check that. | no | hono | tests | src/utils/color.ts:23, src/utils/color.ts:48 | no |  | `[{"where": "script", "at": "src/utils/color.test.ts:13", "how": "literal"}, {"where": "script", "at": "runtime-tests/workerd/index.test.ts:46", "how": "literal"}]` | coloured logger output when set |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, LICENSE, docs/ (contributing, maintaining, migration, code of conduct, logo images), the adapters' and benchmarks' README files, .github/ISSUE_TEMPLATE, .github/FUNDING.yml, .github/pull_request_template.md, .vscode/, .editorconfig and .gitignore have no node. | Documentation, images, issue templates, editor settings and git settings. |
| No flow follows WebSocket upgrades, Server-Sent Events, the validator, cookies or the other middleware one by one. | They are library functions an application composes; the map draws one flow per entry a person names and keeps the rest as nodes. |
| The application built with Hono is not a node of its own; Application developer and HTTP client stand for it. | The repository holds the framework, not an application: README.md:26-31 shows one only as an example. |
| No arrow from Routers back to Application and request dispatch for the matched handlers. | The match result is the return value of router.match (src/hono-base.ts:438): the call arrow already carries it. |
| Runtimes Node.js, Bun, Deno, Fastly Compute and workerd are not external nodes. | They are runtimes (dependencies), not services of others; Fastly Compute appears only through vite-plugin-fastly-js-compute in runtime-tests/fastly/vitest.config.ts:1. |
| The npm registry and JSR as sources of dependencies (pnpm install, deno test) have no arrow. | Only publishing is drawn; installation relies on the tools' default registries. |
| src/test-utils, excluded from coverage in vitest.config.ts:15, does not exist at this commit. | Missing folder; no node. |
| The octocov, autofix.ci and bombardier tools of the workflows are not external nodes. | Actions and tools that run inside Github Actions; the map keeps the services the project publishes or reports to. |

### Of the graph

| what | class |
| --- | --- |
| public_api lists the main symbols only: package.json exports 76 subpaths (jsr.json 99 entries, one per utils file) and each adapter exports several helpers | not_enumerated |
| the 128 colocated test files are counted under the main Vitest project, not listed one by one | not_enumerated |
| adapters/deno and adapters/netlify have both a package.json and a deno.json in one folder with the same package name; jsr.json describes the root package for JSR. Each is one module here, with the second manifest in also_manifests | two_manifests_one_module |
| each adapter also exists as a deprecated copy under src/adapter/<name>, part of the hono module; Cloudflare Pages exists only there | duplicated_code |
| the HTTP benchmark's routes are declared in a template string (benchmarks/http-server/benchmark.ts:37-52) that is written to .benchmark-temp and started with bun at run time | routes_in_template |
| applications built with Hono are not in the repository: the framework's routes, callers and stores are those of its tests and benchmarks; the middleware and helpers name stores (Cache Storage, static files, SSG output) that only an application configures | library |
| benchmarks/routers/bun.lock pins versions outside the ranges of benchmarks/routers/package.json (express, find-my-way, koa-router, memoirist, rou3) | stale_lockfile |
| benchmarks/routers-deno imports its compared routers with npm: specifiers in code; its deno.json only maps npm/ to unpkg.com | declared_in_source |
| vitest.config.ts:15 excludes src/test-utils from coverage, a folder that does not exist at this commit | missing_file |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| hono | hono is not started | a framework library imported by applications: no file of the repository starts it; README.md:37 points to npm create hono@latest, outside the repository | not_started |
| @hono/aws-lambda | @hono/aws-lambda is not started | adapter library that an application imports to run on its platform | not_started |
| @hono/bun | @hono/bun is not started | adapter library that an application imports to run on its platform | not_started |
| @hono/cloudflare-workers | @hono/cloudflare-workers is not started | adapter library that an application imports to run on its platform | not_started |
| @hono/deno | @hono/deno is not started | adapter library that an application imports to run on its platform | not_started |
| @hono/lambda-edge | @hono/lambda-edge is not started | adapter library that an application imports to run on its platform | not_started |
| @hono/netlify | @hono/netlify is not started | adapter library that an application imports to run on its platform | not_started |
| @hono/service-worker | @hono/service-worker is not started | adapter library that an application imports to run on its platform | not_started |
| @hono/vercel | @hono/vercel is not started | adapter library that an application imports to run on its platform | not_started |
| adapters/deno/test | adapters/deno/test is not started | test folder of the Deno adapter | not_started |
| runtime-tests/deno | runtime-tests/deno is not started | test folder of the Deno runtime tests | not_started |
| benchmarks/routers-deno | benchmarks/routers-deno is not started | benchmark scripts, run as benchmarks and not started as a service | not_started |
| benchmarks/fetch | benchmarks/fetch is not started | benchmark scripts, run as benchmarks and not started as a service | not_started |
| jsx | jsx is not started | benchmark scripts, run as benchmarks and not started as a service | not_started |
| benchmarks/query-param | benchmarks/query-param is not started | benchmark scripts, run as benchmarks and not started as a service | not_started |
| benchmarks/routers | benchmarks/routers is not started | benchmark scripts, run as benchmarks and not started as a service | not_started |
| benchmarks/utils | benchmarks/utils is not started | benchmark scripts, run as benchmarks and not started as a service | not_started |
| benchmarks/routers-deno | benchmarks/routers-deno has no tests | the folder holds benchmark scripts only | no_tests |
| benchmarks/fetch | benchmarks/fetch has no tests | the folder holds benchmark scripts only | no_tests |
| jsx | jsx has no tests | the folder holds benchmark scripts only | no_tests |
| benchmarks/query-param | benchmarks/query-param has no tests | the folder holds benchmark scripts only | no_tests |
| benchmarks/routers | benchmarks/routers has no tests | the folder holds benchmark scripts only | no_tests |
| benchmarks/utils | benchmarks/utils has no tests | the folder holds benchmark scripts only | no_tests |
|  | no whole-system start exists | Hono is a framework: the repository has no application, compose file or root script that starts anything | not_started |
| hono | no debug command or configuration is declared | .vscode/ holds only extensions.json and settings.json, and no module is started, so no attach can be proposed | no_debug |
|  | the system has no login | basic, bearer, JWT and JWK authentication are middleware for applications; no part of the repository asks anyone to sign in | no_login |
| hono | package.json:22-28 check, check:fix, lint, lint:fix, format, format:fix, editorconfig-checker (CI: ci.yml:58-59, ci-adapters.yml:44-45, autofix.yml:33); package.json:33-35 prerelease, release (np --no-publish), remove-dist; package.json:38 release:adapter; ci.yml:87 pnpm dlx jsr publish --dry-run; ci.yml:100-101 deno cache and deno coverage; release.yml:41, 60, 97-99, 111-113 publishing; cr.yml:50 pkg-pr-new publish; perf.yml:58-66 and .github/actions/perf-measures/action.yml:27-48 performance measures; benchmarks/http-server/benchmark.ts and benchmarks/jsx-dom/benchmark.ts | lint, format, release, publish, coverage and benchmark commands are none of the five kinds | other_kind |
| benchmarks/fetch | benchmarks/fetch/README.md:6-7 bun bench.mts and node bench.mts; compare.sh | benchmarks | other_kind |
| jsx | benchmarks/jsx/package.json:6-8 bench:node, bench:bun, bench:react-jsx:node | benchmarks | other_kind |
| benchmarks/query-param | benchmarks/query-param/package.json:3-4 bench:node, bench:bun | benchmarks | other_kind |
| benchmarks/routers | benchmarks/routers/package.json:3-6 bench:node, bench:bun, bench-includes-init:node, bench-includes-init:bun | benchmarks | other_kind |
| benchmarks/routers-deno | benchmarks/routers-deno/README.md:18 deno run --allow-read --allow-run src/bench.mts | benchmark | other_kind |
| hono | port of the app benchmarks/http-server/benchmark.ts starts with bun | the template calls no listen; the script fetches http://127.0.0.1:3000 (benchmark.ts:137), Bun's default port, which no configuration names | port_not_declared |
| hono | test credentials, tokens and keys written in test files: src/middleware/basic-auth/index.test.ts, src/middleware/bearer-auth/index.test.ts, src/middleware/jwt/index.test.ts, src/utils/jwt/jwt.test.ts, src/middleware/jwk/index.test.ts with the private RSA keys of src/middleware/jwk/keys.test.json, runtime-tests/bun/index.test.tsx, runtime-tests/deno/middleware.test.tsx, runtime-tests/fastly/index.test.ts and runtime-tests/node/index.test.ts | fixtures of the authentication tests; values not copied | secret_in_source |
| benchmarks/routers | whether bun install --frozen-lockfile works in benchmarks/routers | bun.lock pins express 4.21.2, find-my-way 9.3.0, koa-router 12.0.1, memoirist 0.4.0 and rou3 0.7.3, outside the ranges of package.json | not_established |
