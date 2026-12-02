# Express (`express`)

Written by `python tests/references/case_pages.py` from the references in `examples/express/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/expressjs/express |
| commit | 43fca52d28a422c8be48fd489cbd4f2d6152bab6 |
| licence | MIT |
| why | The Express web framework for Node.js: a single npm package (lib/) with no lockfile, 25 example servers, 18 of which a Mocha suite drives in process through SuperTest, examples that need Redis or GitHub and packages the manifest does not declare, and CI that tests a Node.js matrix, uploads coverage and publishes to npm. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 58 |
| flows | 18 |
| flow steps | 63 |
| modules | 1 |
| entry points | 269 |
| routes joined to callers | 25 |
| external calls | 17 |
| stores | 18 |
| declared commands | 13 |
| proposed commands | 25 |
| environment variables | 4 |
| of which secret | 0 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Express | altro |  |  |  | The Express web framework for Node.js: the npm package in lib/, its runnable example servers, its test suite and its CI. | . | `[{"at": "package.json:2", "has": "\"name\": \"express\""}, {"at": "index.js:11", "has": "require('./lib/express')"}]` |  |  |  |  |  |  |
| Framework core | funzionalità |  | Express |  | The published library: the application factory and prototype, the request and response extensions, view lookup and shared helpers. | index.js, lib | `[{"at": "package.json:89", "has": "\"lib/\""}, {"at": "lib/express.js:36", "has": "function createApplication"}]` |  |  |  |  |  |  |
| Application | funzionalità |  | Framework core |  | createApplication and the app prototype: settings, middleware and route registration on the router package, request dispatch, render and listen. | lib/express.js, lib/application.js | `[{"at": "lib/application.js:152", "has": "app.handle = function handle"}, {"at": "lib/application.js:598", "has": "app.listen = function listen"}]` |  |  |  |  |  |  |
| Request extensions | funzionalità |  | Framework core |  | The request prototype: header access, content negotiation, query parsing, ranges, proxy-aware ip, protocol, host and freshness. | lib/request.js | `[{"at": "lib/request.js:127", "has": "req.accepts = function"}, {"at": "lib/request.js:230", "has": "defineGetter(req, 'query'"}]` |  |  |  |  |  |  |
| Response extensions | funzionalità |  | Framework core |  | The response prototype: send, json, jsonp, sendFile, download, cookies, redirects, format and render. | lib/response.js | `[{"at": "lib/response.js:126", "has": "res.send = function send"}, {"at": "lib/response.js:897", "has": "res.render = function render"}]` |  |  |  |  |  |  |
| View lookup and rendering | funzionalità |  | Framework core |  | The View class: finds a template under the views roots, loads the engine named by its extension and renders it. | lib/view.js | `[{"at": "lib/view.js:52", "has": "function View(name, options)"}, {"at": "lib/view.js:81", "has": "require(mod).__express"}]` |  |  |  |  |  |  |
| Shared utilities | funzionalità |  | Framework core |  | Helpers that compile the etag, query parser and trust proxy settings and normalise content types. | lib/utils.js | `[{"at": "lib/utils.js:249", "has": "function createETagGenerator"}, {"at": "lib/utils.js:267", "has": "function parseExtendedQueryString"}]` |  |  |  |  |  |  |
| Examples | altro |  | Express |  | Twenty-five small Express servers, one per folder, each started with node and listening on port 3000. | examples | `[{"at": "Readme.md:146", "has": "node examples/content-negotiation"}]` |  |  |  |  |  |  |
| Auth example | applicazione |  | Examples | Browser | Login form backed by express-session and pbkdf2-password hashes of a seeded in-memory user, guarding a restricted page. | examples/auth | `[{"at": "examples/auth/index.js:132", "has": "listen(3000)"}]` | GET /, GET /restricted, GET /logout, GET /login, POST /login |  |  |  |  |  |
| Content negotiation example | servizio o API |  | Examples |  | Serves a user list as HTML, plain text or JSON with res.format by the Accept header. | examples/content-negotiation | `[{"at": "examples/content-negotiation/index.js:44", "has": "listen(3000)"}]` | GET /, GET /users |  |  |  |  |  |
| Cookie sessions example | applicazione |  | Examples | Browser | Counts page views in a signed cookie-session. | examples/cookie-sessions | `[{"at": "examples/cookie-sessions/index.js:23", "has": "listen(3000)"}]` | GET / |  |  |  |  |  |
| Cookies example | applicazione |  | Examples | Browser | Remember-me checkbox form that sets, reads and clears a signed cookie. | examples/cookies | `[{"at": "examples/cookies/index.js:51", "has": "listen(3000)"}]` | GET /, GET /forget, POST / |  |  |  |  |  |
| Downloads example | applicazione |  | Examples | Browser | Lists files and sends them as attachments with res.download from its files folder. | examples/downloads | `[{"at": "examples/downloads/index.js:38", "has": "listen(3000)"}]` | GET /, GET /files/*file |  |  |  |  |  |
| EJS example | applicazione |  | Examples | Browser | Renders a user list with EJS registered for .html views, with static stylesheets. | examples/ejs | `[{"at": "examples/ejs/index.js:55", "has": "listen(3000)"}]` | GET / |  |  |  |  |  |
| Error pages example | applicazione |  | Examples | Browser | Renders 404, 403 and 500 error pages through error-handling middleware and content negotiation. | examples/error-pages | `[{"at": "examples/error-pages/index.js:101", "has": "listen(3000)"}]` | GET /, GET /404, GET /403, GET /500 |  |  |  |  |  |
| Error example | servizio o API |  | Examples |  | Shows a thrown error and next(err) reaching a custom error handler. | examples/error | `[{"at": "examples/error/index.js:51", "has": "listen(3000)"}]` | GET /, GET /next |  |  |  |  |  |
| Hello world example | applicazione |  | Examples | Browser | One route that answers Hello World. | examples/hello-world | `[{"at": "examples/hello-world/index.js:13", "has": "listen(3000)"}]` | GET / |  |  |  |  |  |
| Markdown example | applicazione |  | Examples | Browser | Registers a markdown view engine built on marked and renders a .md view. | examples/markdown | `[{"at": "examples/markdown/index.js:42", "has": "listen(3000)"}]` | GET /, GET /fail |  |  |  |  |  |
| Multi router example | servizio o API |  | Examples |  | Mounts two versioned routers under /api/v1 and /api/v2. | examples/multi-router | `[{"at": "examples/multi-router/index.js:16", "has": "listen(3000)"}]` | GET /, GET /api/v1/, GET /api/v1/users, GET /api/v2/, GET /api/v2/users |  |  |  |  |  |
| MVC example | applicazione |  | Examples | Browser | Controllers loaded from folders by lib/boot.js into routes, with EJS and Handlebars views, sessions, flash messages and method override over an in-memory user and pet store. | examples/mvc | `[{"at": "examples/mvc/index.js:93", "has": "listen(3000)"}]` | GET /, GET /users, GET /user/:user_id, GET /user/:user_id/edit, PUT /user/:user_id, GET /pet/:pet_id, GET /pet/:pet_id/edit, PUT /pet/:pet_id, POST /user/:user_id/pet |  |  |  |  |  |
| Online example | applicazione |  | Examples | Browser | Tracks visitors by user agent in Redis with the online package and lists the last five. | examples/online | `[{"at": "examples/online/index.js:59", "has": "listen(3000)"}]` | GET / |  |  |  |  |  |
| Params example | servizio o API |  | Examples |  | Shows app.param loading a user and a ranged route parameter. | examples/params | `[{"at": "examples/params/index.js:72", "has": "listen(3000)"}]` | GET /, GET /user/:user, GET /users/:from-:to |  |  |  |  |  |
| Resource example | servizio o API |  | Examples |  | Ad-hoc app.resource helper that maps index, range, show and destroy of an in-memory user list. | examples/resource | `[{"at": "examples/resource/index.js:93", "has": "listen(3000)"}]` | GET /, GET /users, GET /users/:a..:b{.:format}, GET /users/:id, DELETE /users/:id |  |  |  |  |  |
| Route map example | servizio o API |  | Examples |  | Ad-hoc app.map helper that turns a nested object into user and pet routes. | examples/route-map | `[{"at": "examples/route-map/index.js:73", "has": "listen(3000)"}]` | GET /users, DELETE /users, GET /users/:uid, GET /users/:uid/pets, DELETE /users/:uid/pets/:pid |  |  |  |  |  |
| Route middleware example | servizio o API |  | Examples |  | Chains route middleware that loads a user and restricts edits and deletes to the same user or an admin. | examples/route-middleware | `[{"at": "examples/route-middleware/index.js:88", "has": "listen(3000)"}]` | GET /, GET /user/:id, GET /user/:id/edit, DELETE /user/:id |  |  |  |  |  |
| Route separation example | applicazione |  | Examples | Browser | Site, user and post routes kept in separate modules, with EJS views and a user edit form. | examples/route-separation | `[{"at": "examples/route-separation/index.js:53", "has": "listen(3000)"}]` | GET /, GET /users, ALL /user/:id{/:op}, GET /user/:id, GET /user/:id/view, GET /user/:id/edit, PUT /user/:id/edit, GET /posts |  |  |  |  |  |
| Search example | applicazione |  | Examples | Browser | Search page whose script asks the server for the names stored in a Redis set seeded at start. | examples/search | `[{"at": "examples/search/index.js:80", "has": "listen(3000)"}]` | GET /search/{:query}, GET /client.js |  |  |  |  |  |
| Session example | applicazione |  | Examples | Browser | Counts page views in express-session, in memory (index.js) or in Redis through connect-redis (redis.js). | examples/session | `[{"at": "examples/session/index.js:35", "has": "listen(3000)"}]` | GET /, GET / |  |  |  |  |  |
| Static files example | applicazione |  | Examples | Browser | Serves its public folder with express.static at /, under /static and from public/css. | examples/static-files | `[{"at": "examples/static-files/index.js:38", "has": "listen(3000)"}]` | GET /static/* |  |  |  |  |  |
| Vhost example | applicazione |  | Examples | Browser | Routes example.com to a main app and its subdomains to a redirecting app with the vhost middleware. | examples/vhost | `[{"at": "examples/vhost/index.js:51", "has": "listen(3000)"}]` | GET /, GET /:sub |  |  |  |  |  |
| View constructor example | applicazione |  | Examples | Browser | Custom View class that fetches markdown views from raw.githubusercontent.com and renders them with marked. | examples/view-constructor | `[{"at": "examples/view-constructor/index.js:46", "has": "listen(3000)"}]` | GET /, GET /Readme.md |  |  |  |  |  |
| View locals example | applicazione |  | Examples | Browser | Passes data to views through render locals, req properties and res.locals. | examples/view-locals | `[{"at": "examples/view-locals/index.js:153", "has": "listen(3000)"}]` | GET /, GET /middleware, GET /middleware-locals |  |  |  |  |  |
| Web service example | servizio o API |  | Examples |  | JSON API guarded by an api-key query parameter, with JSON error and 404 handlers. | examples/web-service | `[{"at": "examples/web-service/index.js:115", "has": "listen(3000)"}]` | GET /api/users, GET /api/repos, GET /api/user/:name/repos |  |  |  |  |  |
| Pet | entità |  | MVC example |  | A pet with a name, held in the MVC example's in-memory array. | examples/mvc/db.js::pets | `[{"at": "examples/mvc/db.js:5", "has": "var pets = exports.pets = []"}]` |  |  |  |  |  |  |
| User | entità |  | MVC example |  | A user with a name and the pets they own, held in the MVC example's in-memory array. | examples/mvc/db.js::users | `[{"at": "examples/mvc/db.js:12", "has": "var users = exports.users = []"}]` |  |  |  |  |  |  |
| Test suite | funzionalità |  | Express |  | Mocha tests of the library and of the examples, run with test/support/env. | test | `[{"at": "package.json:94", "has": "mocha --require test/support/env"}]` |  |  |  |  |  |  |
| Unit tests | funzionalità |  | Test suite |  | One file per API of the app, request and response, each building an app with express() and calling it through SuperTest. | test/support, test/fixtures, test/Route.js, test/Router.js, test/app.all.js, test/app.engine.js, test/app.head.js, test/app.js, test/app.listen.js, test/app.locals.js, test/app.options.js, test/app.param.js, test/app.render.js, test/app.request.js, test/app.response.js, test/app.route.js, test/app.router.js, test/app.routes.error.js, test/app.use.js, test/config.js, test/exports.js, test/express.json.js, test/express.raw.js, test/express.static.js, test/express.text.js, test/express.urlencoded.js, test/middleware.basic.js, test/regression.js, test/req.accepts.js, test/req.acceptsCharsets.js, test/req.acceptsEncodings.js, test/req.acceptsLanguages.js, test/req.baseUrl.js, test/req.fresh.js, test/req.get.js, test/req.host.js, test/req.hostname.js, test/req.ip.js, test/req.ips.js, test/req.is.js, test/req.path.js, test/req.protocol.js, test/req.query.js, test/req.range.js, test/req.route.js, test/req.secure.js, test/req.signedCookies.js, test/req.stale.js, test/req.subdomains.js, test/req.xhr.js, test/res.append.js, test/res.attachment.js, test/res.clearCookie.js, test/res.cookie.js, test/res.download.js, test/res.format.js, test/res.get.js, test/res.json.js, test/res.jsonp.js, test/res.links.js, test/res.locals.js, test/res.location.js, test/res.redirect.js, test/res.render.js, test/res.send.js, test/res.sendFile.js, test/res.sendStatus.js, test/res.set.js, test/res.status.js, test/res.type.js, test/res.vary.js, test/utils.js, test/view.js | `[{"at": "test/app.js:9", "has": "var app = express();"}]` |  |  |  |  |  |  |
| Acceptance tests | funzionalità |  | Test suite |  | Tests that require eighteen example apps and send them requests through SuperTest. | test/acceptance | `[{"at": "test/acceptance/auth.js:1", "has": "require('../../examples/auth')"}]` |  |  |  |  |  |  |
| CI workflows | funzionalità |  | Express |  | GitHub Actions workflows and the Dependabot configuration. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "name: ci"}]` |  |  |  |  |  |  |
| Test and coverage workflows | funzionalità |  | CI workflows |  | Lint, the test matrix over Node.js versions on Ubuntu and Windows, and the merged coverage upload. | .github/workflows/ci.yml, .github/workflows/legacy.yml | `[{"at": ".github/workflows/ci.yml:80", "has": "npm run test-ci"}, {"at": ".github/workflows/legacy.yml:33", "has": "node-version: [16, 17]"}]` |  |  |  |  |  |  |
| npm release workflow | funzionalità |  | CI workflows |  | Publishes the package to npm when a GitHub release is published, with a dist-tag derived from the version. | .github/workflows/npm-publish.yml | `[{"at": ".github/workflows/npm-publish.yml:78", "has": "npm stage publish"}]` |  |  |  |  |  |  |
| Security analysis workflows | funzionalità |  | CI workflows |  | CodeQL analysis and the OpenSSF Scorecard, weekly and on pushes to master. | .github/workflows/codeql.yml, .github/workflows/scorecard.yml | `[{"at": ".github/workflows/codeql.yml:21", "has": "cron: \"0 0 * * 1\""}, {"at": ".github/workflows/scorecard.yml:40", "has": "ossf/scorecard-action"}]` |  |  |  |  |  |  |
| Dependabot configuration | funzionalità |  | CI workflows |  | Monthly update pull requests for GitHub Actions and for npm dependencies, ignoring major versions. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:12", "has": "package-ecosystem: npm"}]` |  |  |  |  |  |  |
| Application developer | attore | external |  |  | A person who installs express and builds a server with it. |  | `[{"at": "Readme.md:65", "has": "npm install express"}]` |  | lib/express.js:36, Readme.md:65 |  |  |  |  |
| Maintainer | attore | external |  |  | A maintainer who publishes a GitHub release, which starts the npm release. |  | `[{"at": ".github/workflows/npm-publish.yml:6", "has": "types: [published]"}]` |  | .github/workflows/npm-publish.yml:6 |  |  |  |  |
| API client | attore | external |  |  | A program or curl calling the JSON examples. |  | `[{"at": "examples/resource/index.js:70", "has": "curl http://localhost:3000/users"}]` |  | examples/resource/index.js:70 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that opens an example at localhost:3000. |  | `[{"at": "examples/hello-world/index.js:14", "has": "Express started on port 3000"}]` |  | examples/hello-world/index.js:13 |  |  |  |  |
| Redis | database | external |  |  | A local Redis server the search, online and Redis session examples connect to. |  | `[{"at": "examples/search/index.js:18", "has": "redis.createClient()"}]` |  | examples/search/index.js:18, examples/online/index.js:17, examples/session/redis.js:24 | redis | provider | store of the search sets, online users and sessions of three examples | Redis client on its default local address |
| GitHub | servizio o API | external |  |  | Serves the raw files of the expressjs/express repository. |  | `[{"at": "examples/view-constructor/github-view.js:39", "has": "raw.githubusercontent.com"}]` |  | examples/view-constructor/github-view.js:39 | github | provider | source of the markdown views of the view constructor example | HTTPS GET of raw files from raw.githubusercontent.com |
| Github Actions | servizio o API | external |  |  | The CI service that runs the workflows. |  | `[{"at": ".github/workflows/ci.yml:28", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml:3, .github/workflows/npm-publish.yml:3 | github.actions | provider | runs lint, tests, analysis and release | workflow files on repository events and schedules |
| Coveralls | servizio o API | external |  |  | Receives the merged coverage report. |  | `[{"at": ".github/workflows/ci.yml:115", "has": "coverallsapp/github-action"}]` |  | .github/workflows/ci.yml:115, .github/workflows/legacy.yml:99 | coveralls | provider | coverage reporting | coverallsapp GitHub action uploading an lcov file |
| GitHub CodeQL | servizio o API | external |  |  | Analyses the JavaScript and workflow code and stores scanning results. |  | `[{"at": ".github/workflows/codeql.yml:48", "has": "github/codeql-action/init"}]` |  | .github/workflows/codeql.yml:48, .github/workflows/scorecard.yml:70 | github.codeql | provider | code scanning | codeql-action init, analyze and upload-sarif |
| OpenSSF Scorecard | servizio o API | external |  |  | Rates the repository's supply-chain practices. |  | `[{"at": ".github/workflows/scorecard.yml:40", "has": "ossf/scorecard-action"}]` |  | .github/workflows/scorecard.yml:40 |  | provider | supply-chain security score | scorecard-action with published results |
| Dependabot | servizio o API | external |  |  | Opens update pull requests for actions and npm packages. |  | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: github-actions"}]` |  | .github/dependabot.yml:1 | dependabot | provider | dependency update pull requests | repository configuration file |
| npm registry | servizio o API | external |  |  | The public npm registry. |  | `[{"at": ".github/workflows/npm-publish.yml:31", "has": "https://registry.npmjs.org"}]` |  | .github/workflows/npm-publish.yml:31, .github/workflows/npm-publish.yml:78 | npm | provider | registry the package is installed from and published to | npm install, npm view and npm stage publish |
| Download files | filesystem | external |  |  | The files folder the downloads example sends from. |  | `[{"at": "examples/downloads/index.js:13", "has": "path.join(__dirname, 'files')"}]` |  | examples/downloads/index.js:13 |  |  |  |  |
| Static assets | filesystem | external |  |  | The public folders that express.static serves. |  | `[{"at": "examples/static-files/index.js:22", "has": "express.static(path.join(__dirname, 'public'))"}]` |  | examples/static-files/index.js:22 |  |  |  |  |
| View templates | filesystem | external |  |  | The views folders whose template files are looked up and read at render time. |  | `[{"at": "lib/application.js:135", "has": "resolve('views')"}, {"at": "lib/view.js:201", "has": "fs.statSync(path)"}]` |  | lib/application.js:135, lib/view.js:201 |  |  |  |  |

## 4. Flows

### Request dispatch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Browser, Application, Request extensions, Response extensions, Hello world example |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET / on a running app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | Hello World response, or a 404 from finalhandler |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Application | HTTP request | attiva | lib/application.js:152 | app.handle = function handle |
| 2 | Application | Request extensions | request given the app's request prototype | usa | lib/application.js:169 | Object.setPrototypeOf(req, this.request) |
| 3 | Application | Response extensions | response given the app's response prototype | usa | lib/application.js:170 | Object.setPrototypeOf(res, this.response) |
| 4 | Application | Hello world example | request matched to the GET / handler | chiama | lib/application.js:177 | this.router.handle(req, res, done) |
| 5 | Hello world example | Response extensions | response text | chiama | examples/hello-world/index.js:8 | res.send('Hello World') |
| 6 | Response extensions | Browser | HTTP response with length, type and ETag | trasferisce | lib/response.js:218 | this.end(chunk, encoding) |

### Application configuration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application developer, Application, Shared utilities |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | express() and app.set in the developer's program |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Shared utilities | compiled setting functions kept in app.settings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Application | express() call | attiva | lib/express.js:36 | function createApplication |
| 2 | Application | Shared utilities | etag, query parser and trust proxy settings | chiama | lib/application.js:368 | compileQueryParser(val) |

### Template rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, EJS example, Response extensions, Application, View lookup and rendering, View templates |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET / on the EJS example |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | the users page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | EJS example | GET / | attiva | examples/ejs/index.js:45 | app.get('/' |
| 2 | EJS example | Response extensions | view name and users | chiama | examples/ejs/index.js:46 | res.render('users' |
| 3 | Response extensions | Application | view name, locals and callback | chiama | lib/response.js:920 | app.render(view, opts, done) |
| 4 | Application | View lookup and rendering | view name, views root and engines | chiama | lib/application.js:552 | view = new View(name |
| 5 | View templates | View lookup and rendering | template file found under the views root | legge | lib/view.js:201 | fs.statSync(path) |
| 6 | View lookup and rendering | Response extensions | rendered HTML | trasferisce | lib/response.js:916 | self.send(str) |
| 7 | Response extensions | Browser | HTML page | trasferisce | lib/response.js:218 | this.end(chunk, encoding) |

### File download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Downloads example, Response extensions, Download files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | a download link of the downloads page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | the file saved by the browser, or a 404 message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Downloads example | GET /files/<path> | attiva | examples/downloads/index.js:26 | app.get('/files/*file' |
| 2 | Downloads example | Response extensions | file path and root folder | chiama | examples/downloads/index.js:27 | res.download( |
| 3 | Download files | Response extensions | file contents | legge | lib/response.js:405 | send(req, pathname, opts) |
| 4 | Response extensions | Browser | attachment with Content-Disposition | trasferisce | lib/response.js:1011 | file.pipe(res) |

### Static file serving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Static files example, Static assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET /hello.txt, /js/app.js, /static/... or /style.css |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | the static file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Static files example | GET of a public path | attiva | examples/static-files/index.js:22 | app.use(express.static |
| 2 | Static assets | Static files example | public file | legge | examples/static-files/index.js:30 | app.use('/static', express.static |
| 3 | Static files example | Browser | file with its content type | trasferisce | examples/static-files/index.js:36 | express.static(path.join(__dirname, 'public', 'css')) |

### Login to the restricted area

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Browser, Auth example |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | Login button of the login form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | the restricted page, or a redirect to /login with an error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Auth example | username and password form | attiva | examples/auth/views/login.ejs:7 | action="/login" |
| 2 | Auth example | Browser | regenerated session cookie and redirect | trasferisce | examples/auth/index.js:111 | req.session.regenerate |
| 3 | Browser | Auth example | GET /restricted with the session cookie | attiva | examples/auth/index.js:88 | app.get('/restricted', restrict |

### API key check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, Web service example |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | GET /api/users, /api/repos or /api/user/:name/repos |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API client | the JSON list or an error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Web service example | request under /api with an api-key query parameter | attiva | examples/web-service/index.js:30 | app.use('/api' |
| 2 | Web service example | API client | JSON data, or a JSON 400 or 401 error | trasferisce | examples/web-service/index.js:102 | res.send({ error: err.message }) |

### Name search by species

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Search example, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | typing in the search box |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | the names shown under the box |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Search example | typed query | attiva | examples/search/public/client.js:8 | xhr.open('GET', '/search/' |
| 2 | Search example | Redis | set name | chiama | examples/search/index.js:54 | db.sMembers(query) |
| 3 | Redis | Search example | members of the set | legge | examples/search/index.js:55 | .then((vals) |
| 4 | Search example | Browser | JSON array of names | trasferisce | examples/search/index.js:55 | res.send(vals) |

### Search index seeding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Search example, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Search example | start of examples/search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Redis | the two sets filled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Search example | Redis | ferret and cat sets | scrive | examples/search/index.js:37 | db.sAdd('ferret', 'tobi') |

### Online user list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Online example, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | the list of users online |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Online example | page request with a user agent | attiva | examples/online/index.js:50 | app.get('/' |
| 2 | Online example | Redis | visitor's user agent | scrive | examples/online/index.js:32 | online.add(req.headers['user-agent']) |
| 3 | Redis | Online example | last five active visitors | legge | examples/online/index.js:51 | online.last(5 |
| 4 | Online example | Browser | count and list of visitors online | trasferisce | examples/online/index.js:53 | Users online: |

### Page view count in a Redis session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Session example, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET / on examples/session/redis.js |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Redis | the session saved |
| returned value | Browser | the count shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Session example | page request with the session cookie | attiva | examples/session/redis.js:27 | app.get('/' |
| 2 | Session example | Redis | session with its view count | scrive | examples/session/redis.js:24 | store: new RedisStore |
| 3 | Session example | Browser | view count | trasferisce | examples/session/redis.js:35 | res.send(body |

### Markdown view from GitHub

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, View constructor example, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET / or GET /Readme.md |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Browser | the Readme as HTML |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | View constructor example | GET /Readme.md | attiva | examples/view-constructor/index.js:39 | app.get('/Readme.md' |
| 2 | View constructor example | GitHub | path of the raw file on master | chiama | examples/view-constructor/github-view.js:45 | https.request(opts |
| 3 | GitHub | View constructor example | raw markdown text | legge | examples/view-constructor/github-view.js:48 | buf += str |
| 4 | View constructor example | Browser | HTML rendered by marked | trasferisce | examples/view-constructor/index.js:20 | fn(null, html) |

### Pet renaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, MVC example, Pet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | submit of the pet edit form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Pet | the pet renamed in memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | MVC example | new pet name | attiva | examples/mvc/controllers/pet/views/edit.ejs:12 | _method=put |
| 2 | MVC example | Pet | pet name | scrive | examples/mvc/controllers/pet/index.js:28 | req.pet.name = body.pet.name |
| 3 | MVC example | Browser | redirect to the pet page with a flash message | trasferisce | examples/mvc/controllers/pet/index.js:30 | res.redirect('/pet/' |

### Pet addition to a user

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, MVC example, Pet, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | submit of the add pet form on the user edit page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Pet | the pet stored |
| state change | User | the user owns it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | MVC example | pet name for a user | attiva | examples/mvc/controllers/user/views/edit.hbs:19 | /pet" method="post" |
| 2 | MVC example | Pet | new pet | scrive | examples/mvc/controllers/user-pet/index.js:18 | db.pets.push(pet) |
| 3 | MVC example | User | pet added to the user's list | scrive | examples/mvc/controllers/user-pet/index.js:19 | user.pets.push(pet) |

### Test run in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Test and coverage workflows, Unit tests, Acceptance tests, Application, Examples, Coveralls |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to master, develop, 4.x, 5.x or 5.0, or a pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Coveralls | coverage report updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Test and coverage workflows | push, pull request or manual run | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Test and coverage workflows | Unit tests | npm run test-ci under nyc | chiama | .github/workflows/ci.yml:80 | npm run test-ci |
| 3 | Test and coverage workflows | Acceptance tests | mocha over test/acceptance/ | chiama | package.json:94 | test/acceptance/ |
| 4 | Unit tests | Application | requests to apps built with express() | chiama | test/app.js:9 | var app = express(); |
| 5 | Acceptance tests | Examples | requests to the required example apps | chiama | test/acceptance/auth.js:1 | require('../../examples/auth') |
| 6 | Test and coverage workflows | Coveralls | merged lcov report | trasferisce | .github/workflows/ci.yml:115 | coverallsapp/github-action |

### Package release to npm

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, npm release workflow, npm registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | a GitHub release published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | npm registry | the version staged for publication under latest, next or latest-<major> |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | npm release workflow | published GitHub release | attiva | .github/workflows/npm-publish.yml:6 | types: [published] |
| 2 | npm registry | npm release workflow | current latest version of express | legge | .github/workflows/npm-publish.yml:58 | execFileSync('npm', ['view', name, 'version'] |
| 3 | npm release workflow | npm registry | staged package with its dist-tag | trasferisce | .github/workflows/npm-publish.yml:78 | npm stage publish |

### Security analysis

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Security analysis workflows, GitHub CodeQL, OpenSSF Scorecard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | Monday cron of codeql.yml and scorecard.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub CodeQL | code scanning alerts updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Security analysis workflows | weekly schedule or push to master | attiva | .github/workflows/codeql.yml:21 | cron: |
| 2 | Security analysis workflows | GitHub CodeQL | JavaScript and Actions sources | chiama | .github/workflows/codeql.yml:48 | github/codeql-action/init |
| 3 | Security analysis workflows | OpenSSF Scorecard | repository checkout | chiama | .github/workflows/scorecard.yml:40 | ossf/scorecard-action |
| 4 | Security analysis workflows | GitHub CodeQL | Scorecard SARIF results | trasferisce | .github/workflows/scorecard.yml:70 | upload-sarif |

### Dependency update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot configuration, Dependabot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot configuration | monthly interval |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Dependabot | update pull requests opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot configuration | Dependabot | monthly schedule for actions and npm, majors ignored | usa | .github/dependabot.yml:12 | package-ecosystem: npm |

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

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| express | . | npm | package.json |  | javascript, ejs, handlebars, html, css, markdown, yaml | `[{"tool": "node", "version": ">= 18", "declared_in": "package.json:83"}, {"tool": "node", "version": "18", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "19", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "20", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "21", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "23", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "25", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "26", "declared_in": ".github/workflows/ci.yml:49"}, {"tool": "node", "version": "lts/*", "declared_in": ".github/workflows/ci.yml:36"}, {"tool": "node", "version": "16", "declared_in": ".github/workflows/legacy.yml:33"}, {"tool": "node", "version": "17", "declared_in": ".github/workflows/legacy.yml:33"}, {"tool": "node", "version": "lts/*", "declared_in": ".github/workflows/npm-publish.yml:30"}, {"tool": "npm", "version": "latest", "declared_in": ".github/workflows/npm-publish.yml:35"}]` | node.js, express, router, body-parser, serve-static, send, finalhandler, qs, debug, mocha, supertest, nyc, eslint, ejs, hbs, marked, express-session, cookie-session, cookie-parser, connect-redis, redis, online, morgan, method-override, vhost, pbkdf2-password, github-actions, codeql, openssf-scorecard, coveralls, dependabot, npm | `{"command": "npm run test-ci", "declared_in": ".github/workflows/ci.yml:80", "runner": "mocha", "source": "ci"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/ci.yml:1, .github/workflows/legacy.yml:1, .github/workflows/npm-publish.yml:1, .github/workflows/codeql.yml:12, .github/workflows/scorecard.yml:5 | github.actions | .github/workflows/ci.yml, .github/workflows/legacy.yml, .github/workflows/npm-publish.yml, .github/workflows/codeql.yml, .github/workflows/scorecard.yml |
|  | servizio o API | .github/workflows/ci.yml:115, .github/workflows/legacy.yml:99 | coveralls | .github/workflows/ci.yml:115, .github/workflows/legacy.yml:99 |
|  | servizio o API | .github/workflows/codeql.yml:48, .github/workflows/scorecard.yml:70 | github.codeql | .github/workflows/codeql.yml:48, .github/workflows/codeql.yml:74, .github/workflows/scorecard.yml:70 |
| OpenSSF Scorecard | servizio o API | .github/workflows/scorecard.yml:40 |  | .github/workflows/scorecard.yml:40 |
|  | servizio o API | .github/dependabot.yml:1 | dependabot | .github/dependabot.yml |
| npm registry | servizio o API | .github/workflows/npm-publish.yml:31, package.json:34, .npmrc:1 | npm | .github/workflows/ci.yml:39, .github/workflows/ci.yml:71, .github/workflows/legacy.yml:55, .github/workflows/npm-publish.yml:35, .github/workflows/npm-publish.yml:58, .github/workflows/npm-publish.yml:78 |
|  | database | examples/search/index.js:18, examples/online/index.js:17, examples/session/redis.js:13 | redis | examples/search/index.js, examples/online/index.js, examples/session/redis.js |
|  | servizio o API | examples/view-constructor/github-view.js:39 | github | examples/view-constructor/github-view.js:45 |

## 9. Entry points

### route

| interface | module | method | path | handler | at | literal | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Auth example | express | GET | / | examples/auth/index.js:84 | examples/auth/index.js:84 |  |  |
| Auth example | express | GET | /restricted | examples/auth/index.js:88 | examples/auth/index.js:88 |  |  |
| Auth example | express | GET | /logout | examples/auth/index.js:92 | examples/auth/index.js:92 |  |  |
| Auth example | express | GET | /login | examples/auth/index.js:100 | examples/auth/index.js:100 |  |  |
| Auth example | express | POST | /login | examples/auth/index.js:104 | examples/auth/index.js:104 |  |  |
| Content negotiation example | express | GET | / | examples/content-negotiation/index.js:9 | examples/content-negotiation/index.js:9 |  |  |
| Content negotiation example | express | GET | /users | examples/content-negotiation/index.js:40 | examples/content-negotiation/index.js:40 |  |  |
| Cookie sessions example | express | GET | / | examples/cookie-sessions/index.js:16 | examples/cookie-sessions/index.js:16 |  |  |
| Cookies example | express | GET | / | examples/cookies/index.js:24 | examples/cookies/index.js:24 |  |  |
| Cookies example | express | GET | /forget | examples/cookies/index.js:34 | examples/cookies/index.js:34 |  |  |
| Cookies example | express | POST | / | examples/cookies/index.js:39 | examples/cookies/index.js:39 |  |  |
| Downloads example | express | GET | / | examples/downloads/index.js:15 | examples/downloads/index.js:15 |  |  |
| Downloads example | express | GET | /files/*file | examples/downloads/index.js:26 | examples/downloads/index.js:26 |  |  |
| EJS example | express | GET | / | examples/ejs/index.js:45 | examples/ejs/index.js:45 |  |  |
| Error pages example | express | GET | / | examples/error-pages/index.js:30 | examples/error-pages/index.js:30 |  |  |
| Error pages example | express | GET | /404 | examples/error-pages/index.js:34 | examples/error-pages/index.js:34 |  |  |
| Error pages example | express | GET | /403 | examples/error-pages/index.js:41 | examples/error-pages/index.js:41 |  |  |
| Error pages example | express | GET | /500 | examples/error-pages/index.js:48 | examples/error-pages/index.js:48 |  |  |
| Error example | express | GET | / | examples/error/index.js:29 | examples/error/index.js:29 |  |  |
| Error example | express | GET | /next | examples/error/index.js:34 | examples/error/index.js:34 |  |  |
| Hello world example | express | GET | / | examples/hello-world/index.js:7 | examples/hello-world/index.js:7 |  |  |
| Markdown example | express | GET | / | examples/markdown/index.js:32 | examples/markdown/index.js:32 |  |  |
| Markdown example | express | GET | /fail | examples/markdown/index.js:36 | examples/markdown/index.js:36 |  |  |
| Multi router example | express | GET | / | examples/multi-router/index.js:10 | examples/multi-router/index.js:10 |  |  |
| Multi router example | express | GET | /api/v1/ | examples/multi-router/controllers/api_v1.js:7 | examples/multi-router/controllers/api_v1.js:7 | apiv1.get('/' |  |
| Multi router example | express | GET | /api/v1/users | examples/multi-router/controllers/api_v1.js:11 | examples/multi-router/controllers/api_v1.js:11 | /users |  |
| Multi router example | express | GET | /api/v2/ | examples/multi-router/controllers/api_v2.js:7 | examples/multi-router/controllers/api_v2.js:7 | apiv2.get('/' |  |
| Multi router example | express | GET | /api/v2/users | examples/multi-router/controllers/api_v2.js:11 | examples/multi-router/controllers/api_v2.js:11 | /users |  |
| MVC example | express | GET | / | examples/mvc/controllers/main/index.js:3 | examples/mvc/lib/boot.js:59 | url = '/' | generated by examples/mvc/lib/boot.js from the exported function names of each controller folder |
| MVC example | express | GET | /users | examples/mvc/controllers/user/index.js:24 | examples/mvc/lib/boot.js:43 | '/' + name + 's' |  |
| MVC example | express | GET | /user/:user_id | examples/mvc/controllers/user/index.js:32 | examples/mvc/lib/boot.js:39 | '/' + name + '/:' + name + '_id' |  |
| MVC example | express | GET | /user/:user_id/edit | examples/mvc/controllers/user/index.js:28 | examples/mvc/lib/boot.js:47 | '_id/edit' |  |
| MVC example | express | PUT | /user/:user_id | examples/mvc/controllers/user/index.js:36 | examples/mvc/lib/boot.js:51 | '/' + name + '/:' + name + '_id' |  |
| MVC example | express | GET | /pet/:pet_id | examples/mvc/controllers/pet/index.js:18 | examples/mvc/lib/boot.js:39 | '/' + name + '/:' + name + '_id' |  |
| MVC example | express | GET | /pet/:pet_id/edit | examples/mvc/controllers/pet/index.js:22 | examples/mvc/lib/boot.js:47 | '_id/edit' |  |
| MVC example | express | PUT | /pet/:pet_id | examples/mvc/controllers/pet/index.js:26 | examples/mvc/lib/boot.js:51 | '/' + name + '/:' + name + '_id' |  |
| MVC example | express | POST | /user/:user_id/pet | examples/mvc/controllers/user-pet/index.js:12 | examples/mvc/lib/boot.js:55 | url = '/' + name |  |
| Online example | express | GET | / | examples/online/index.js:50 | examples/online/index.js:50 |  |  |
| Params example | express | GET | / | examples/params/index.js:47 | examples/params/index.js:47 |  |  |
| Params example | express | GET | /user/:user | examples/params/index.js:55 | examples/params/index.js:55 |  |  |
| Params example | express | GET | /users/:from-:to | examples/params/index.js:63 | examples/params/index.js:63 |  |  |
| Resource example | express | GET | / | examples/resource/index.js:78 | examples/resource/index.js:78 |  |  |
| Resource example | express | GET | /users | examples/resource/index.js:42 | examples/resource/index.js:14 | this.get(path | generated by the ad-hoc app.resource helper (examples/resource/index.js:13) |
| Resource example | express | GET | /users/:a..:b{.:format} | examples/resource/index.js:15 | examples/resource/index.js:15 | /:a..:b{.:format} |  |
| Resource example | express | GET | /users/:id | examples/resource/index.js:45 | examples/resource/index.js:21 | /:id |  |
| Resource example | express | DELETE | /users/:id | examples/resource/index.js:22 | examples/resource/index.js:22 | /:id |  |
| Route map example | express | GET | /users | examples/route-map/index.js:32 | examples/route-map/index.js:56 |  | generated by the ad-hoc app.map helper (examples/route-map/index.js:14) |
| Route map example | express | DELETE | /users | examples/route-map/index.js:40 | examples/route-map/index.js:56 |  | generated by the ad-hoc app.map helper (examples/route-map/index.js:14) |
| Route map example | express | GET | /users/:uid | examples/route-map/index.js:36 | examples/route-map/index.js:59 | /:uid |  |
| Route map example | express | GET | /users/:uid/pets | examples/route-map/index.js:46 | examples/route-map/index.js:61 | /pets |  |
| Route map example | express | DELETE | /users/:uid/pets/:pid | examples/route-map/index.js:50 | examples/route-map/index.js:63 | /:pid |  |
| Route middleware example | express | GET | / | examples/route-middleware/index.js:70 | examples/route-middleware/index.js:70 |  |  |
| Route middleware example | express | GET | /user/:id | examples/route-middleware/index.js:74 | examples/route-middleware/index.js:74 |  |  |
| Route middleware example | express | GET | /user/:id/edit | examples/route-middleware/index.js:78 | examples/route-middleware/index.js:78 |  |  |
| Route middleware example | express | DELETE | /user/:id | examples/route-middleware/index.js:82 | examples/route-middleware/index.js:82 |  |  |
| Route separation example | express | GET | / | examples/route-separation/site.js:3 | examples/route-separation/index.js:36 |  |  |
| Route separation example | express | GET | /users | examples/route-separation/user.js:10 | examples/route-separation/index.js:40 |  |  |
| Route separation example | express | ALL | /user/:id{/:op} | examples/route-separation/user.js:14 | examples/route-separation/index.js:41 |  |  |
| Route separation example | express | GET | /user/:id | examples/route-separation/user.js:26 | examples/route-separation/index.js:42 |  |  |
| Route separation example | express | GET | /user/:id/view | examples/route-separation/user.js:26 | examples/route-separation/index.js:43 |  |  |
| Route separation example | express | GET | /user/:id/edit | examples/route-separation/user.js:33 | examples/route-separation/index.js:44 |  |  |
| Route separation example | express | PUT | /user/:id/edit | examples/route-separation/user.js:40 | examples/route-separation/index.js:45 |  |  |
| Route separation example | express | GET | /posts | examples/route-separation/post.js:11 | examples/route-separation/index.js:49 |  |  |
| Search example | express | GET | /search/{:query} | examples/search/index.js:52 | examples/search/index.js:52 |  |  |
| Search example | express | GET | /client.js | examples/search/index.js:69 | examples/search/index.js:69 |  | unreachable in practice: express.static(public) at examples/search/index.js:21 serves public/client.js first, and the handler sends examples/search/client.js, which does not exist |
| Session example | express | GET | / | examples/session/index.js:22 | examples/session/index.js:22 |  |  |
| Session example | express | GET | / | examples/session/redis.js:27 | examples/session/redis.js:27 |  |  |
| Static files example | express | GET | /static/* | examples/static-files/index.js:30 | examples/static-files/index.js:30 |  | express.static mount; the same folder is also served at / and public/css at / |
| Vhost example | express | GET | / | examples/vhost/index.js:25 | examples/vhost/index.js:25 |  | answered only for host example.com; *.example.com goes to a redirecting app (examples/vhost/index.js:46) |
| Vhost example | express | GET | /:sub | examples/vhost/index.js:29 | examples/vhost/index.js:29 |  |  |
| View constructor example | express | GET | / | examples/view-constructor/index.js:32 | examples/view-constructor/index.js:32 |  |  |
| View constructor example | express | GET | /Readme.md | examples/view-constructor/index.js:39 | examples/view-constructor/index.js:39 |  |  |
| View locals example | express | GET | / | examples/view-locals/index.js:26 | examples/view-locals/index.js:26 |  |  |
| View locals example | express | GET | /middleware | examples/view-locals/index.js:64 | examples/view-locals/index.js:64 |  |  |
| View locals example | express | GET | /middleware-locals | examples/view-locals/index.js:102 | examples/view-locals/index.js:102 |  |  |
| Web service example | express | GET | /api/users | examples/web-service/index.js:75 | examples/web-service/index.js:75 |  |  |
| Web service example | express | GET | /api/repos | examples/web-service/index.js:80 | examples/web-service/index.js:80 |  |  |
| Web service example | express | GET | /api/user/:name/repos | examples/web-service/index.js:85 | examples/web-service/index.js:85 |  |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| express | examples/auth/index.js | examples/auth/index.js:132 | node examples/auth: listens on port 3000 when run directly (not when required by a test) |
| express | examples/content-negotiation/index.js | examples/content-negotiation/index.js:44 | node examples/content-negotiation: listens on port 3000 when run directly (not when required by a test) |
| express | examples/cookie-sessions/index.js | examples/cookie-sessions/index.js:23 | node examples/cookie-sessions: listens on port 3000 when run directly (not when required by a test) |
| express | examples/cookies/index.js | examples/cookies/index.js:51 | node examples/cookies: listens on port 3000 when run directly (not when required by a test) |
| express | examples/downloads/index.js | examples/downloads/index.js:38 | node examples/downloads: listens on port 3000 when run directly (not when required by a test) |
| express | examples/ejs/index.js | examples/ejs/index.js:55 | node examples/ejs: listens on port 3000 when run directly (not when required by a test) |
| express | examples/error-pages/index.js | examples/error-pages/index.js:101 | node examples/error-pages: listens on port 3000 when run directly (not when required by a test) |
| express | examples/error/index.js | examples/error/index.js:51 | node examples/error: listens on port 3000 when run directly (not when required by a test) |
| express | examples/hello-world/index.js | examples/hello-world/index.js:13 | node examples/hello-world: listens on port 3000 when run directly (not when required by a test) |
| express | examples/markdown/index.js | examples/markdown/index.js:42 | node examples/markdown: listens on port 3000 when run directly (not when required by a test) |
| express | examples/multi-router/index.js | examples/multi-router/index.js:16 | node examples/multi-router: listens on port 3000 when run directly (not when required by a test) |
| express | examples/mvc/index.js | examples/mvc/index.js:93 | node examples/mvc: listens on port 3000 when run directly (not when required by a test) |
| express | examples/online/index.js | examples/online/index.js:59 | node examples/online: listens on port 3000 when run directly (not when required by a test) |
| express | examples/params/index.js | examples/params/index.js:72 | node examples/params: listens on port 3000 when run directly (not when required by a test) |
| express | examples/resource/index.js | examples/resource/index.js:93 | node examples/resource: listens on port 3000 when run directly (not when required by a test) |
| express | examples/route-map/index.js | examples/route-map/index.js:73 | node examples/route-map: listens on port 3000 when run directly (not when required by a test) |
| express | examples/route-middleware/index.js | examples/route-middleware/index.js:88 | node examples/route-middleware: listens on port 3000 when run directly (not when required by a test) |
| express | examples/route-separation/index.js | examples/route-separation/index.js:53 | node examples/route-separation: listens on port 3000 when run directly (not when required by a test) |
| express | examples/search/index.js | examples/search/index.js:80 | node examples/search: listens on port 3000 when run directly (not when required by a test) |
| express | examples/session/index.js | examples/session/index.js:35 | node examples/session: listens on port 3000 when run directly (not when required by a test) |
| express | examples/static-files/index.js | examples/static-files/index.js:38 | node examples/static-files: listens on port 3000 when run directly (not when required by a test) |
| express | examples/vhost/index.js | examples/vhost/index.js:51 | node examples/vhost: listens on port 3000 when run directly (not when required by a test) |
| express | examples/view-constructor/index.js | examples/view-constructor/index.js:46 | node examples/view-constructor: listens on port 3000 when run directly (not when required by a test) |
| express | examples/view-locals/index.js | examples/view-locals/index.js:153 | node examples/view-locals: listens on port 3000 when run directly (not when required by a test) |
| express | examples/web-service/index.js | examples/web-service/index.js:115 | node examples/web-service: listens on port 3000 when run directly (not when required by a test) |
| express | examples/session/redis.js | examples/session/redis.js:38 | node examples/session/redis.js: always listens on port 3000, with sessions in Redis |

### library_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| express | express(): creates an application function with the app, request and response prototypes | lib/express.js::createApplication | lib/express.js:36 |
| express | express.application | lib/express.js::application | lib/express.js:62 |
| express | express.request | lib/express.js::request | lib/express.js:63 |
| express | express.response | lib/express.js::response | lib/express.js:64 |
| express | express.Route | lib/express.js::Route | lib/express.js:70 |
| express | express.Router | lib/express.js::Router | lib/express.js:71 |
| express | express.json | lib/express.js::json | lib/express.js:77 |
| express | express.raw | lib/express.js::raw | lib/express.js:78 |
| express | express.static | lib/express.js::static | lib/express.js:79 |
| express | express.text | lib/express.js::text | lib/express.js:80 |
| express | express.urlencoded | lib/express.js::urlencoded | lib/express.js:81 |
| express | app.use | lib/application.js::use | lib/application.js:190 |
| express | app.route | lib/application.js::route | lib/application.js:256 |
| express | app.engine | lib/application.js::engine | lib/application.js:294 |
| express | app.param | lib/application.js::param | lib/application.js:322 |
| express | app.set | lib/application.js::set | lib/application.js:351 |
| express | app.path | lib/application.js::path | lib/application.js:399 |
| express | app.enabled | lib/application.js::enabled | lib/application.js:420 |
| express | app.disabled | lib/application.js::disabled | lib/application.js:439 |
| express | app.enable | lib/application.js::enable | lib/application.js:451 |
| express | app.disable | lib/application.js::disable | lib/application.js:463 |
| express | app.all | lib/application.js::all | lib/application.js:494 |
| express | app.render | lib/application.js::render | lib/application.js:522 |
| express | app.listen | lib/application.js::listen | lib/application.js:598 |
| express | req.header | lib/request.js::header | lib/request.js:64 |
| express | req.accepts | lib/request.js::accepts | lib/request.js:127 |
| express | req.acceptsEncodings | lib/request.js::acceptsEncodings | lib/request.js:140 |
| express | req.acceptsCharsets | lib/request.js::acceptsCharsets | lib/request.js:171 |
| express | req.acceptsLanguages | lib/request.js::acceptsLanguages | lib/request.js:185 |
| express | req.range | lib/request.js::range | lib/request.js:214 |
| express | req.query | lib/request.js::query | lib/request.js:230 |
| express | req.is | lib/request.js::is | lib/request.js:269 |
| express | req.protocol | lib/request.js::protocol | lib/request.js:297 |
| express | req.secure | lib/request.js::secure | lib/request.js:326 |
| express | req.ip | lib/request.js::ip | lib/request.js:340 |
| express | req.ips | lib/request.js::ips | lib/request.js:357 |
| express | req.subdomains | lib/request.js::subdomains | lib/request.js:383 |
| express | req.path | lib/request.js::path | lib/request.js:403 |
| express | req.host | lib/request.js::host | lib/request.js:418 |
| express | req.hostname | lib/request.js::hostname | lib/request.js:444 |
| express | req.fresh | lib/request.js::fresh | lib/request.js:469 |
| express | req.stale | lib/request.js::stale | lib/request.js:497 |
| express | req.xhr | lib/request.js::xhr | lib/request.js:508 |
| express | res.status | lib/response.js::status | lib/response.js:65 |
| express | res.links | lib/response.js::links | lib/response.js:98 |
| express | res.send | lib/response.js::send | lib/response.js:126 |
| express | res.json | lib/response.js::json | lib/response.js:236 |
| express | res.jsonp | lib/response.js::jsonp | lib/response.js:264 |
| express | res.sendStatus | lib/response.js::sendStatus | lib/response.js:325 |
| express | res.sendFile | lib/response.js::sendFile | lib/response.js:375 |
| express | res.download | lib/response.js::download | lib/response.js:437 |
| express | res.type | lib/response.js::type | lib/response.js:508 |
| express | res.format | lib/response.js::format | lib/response.js:574 |
| express | res.attachment | lib/response.js::attachment | lib/response.js:609 |
| express | res.append | lib/response.js::append | lib/response.js:635 |
| express | res.header | lib/response.js::header | lib/response.js:671 |
| express | res.get | lib/response.js::get | lib/response.js:702 |
| express | res.clearCookie | lib/response.js::clearCookie | lib/response.js:715 |
| express | res.cookie | lib/response.js::cookie | lib/response.js:748 |
| express | res.location | lib/response.js::location | lib/response.js:797 |
| express | res.redirect | lib/response.js::redirect | lib/response.js:815 |
| express | res.vary | lib/response.js::vary | lib/response.js:878 |
| express | res.render | lib/response.js::render | lib/response.js:897 |
| express | app.get, app.post and one method per HTTP verb of node:http, delegating to the router | lib/application.js::methods | lib/application.js:471 |

### test

| module | at | runner | scope | drives |
| --- | --- | --- | --- | --- |
| express | test/Route.js | mocha | unit |  |
| express | test/Router.js | mocha | unit |  |
| express | test/app.all.js | mocha | unit |  |
| express | test/app.engine.js | mocha | unit |  |
| express | test/app.head.js | mocha | unit |  |
| express | test/app.js | mocha | unit |  |
| express | test/app.listen.js | mocha | unit |  |
| express | test/app.locals.js | mocha | unit |  |
| express | test/app.options.js | mocha | unit |  |
| express | test/app.param.js | mocha | unit |  |
| express | test/app.render.js | mocha | unit |  |
| express | test/app.request.js | mocha | unit |  |
| express | test/app.response.js | mocha | unit |  |
| express | test/app.route.js | mocha | unit |  |
| express | test/app.router.js | mocha | unit |  |
| express | test/app.routes.error.js | mocha | unit |  |
| express | test/app.use.js | mocha | unit |  |
| express | test/config.js | mocha | unit |  |
| express | test/exports.js | mocha | unit |  |
| express | test/express.json.js | mocha | unit |  |
| express | test/express.raw.js | mocha | unit |  |
| express | test/express.static.js | mocha | unit |  |
| express | test/express.text.js | mocha | unit |  |
| express | test/express.urlencoded.js | mocha | unit |  |
| express | test/middleware.basic.js | mocha | unit |  |
| express | test/regression.js | mocha | unit |  |
| express | test/req.accepts.js | mocha | unit |  |
| express | test/req.acceptsCharsets.js | mocha | unit |  |
| express | test/req.acceptsEncodings.js | mocha | unit |  |
| express | test/req.acceptsLanguages.js | mocha | unit |  |
| express | test/req.baseUrl.js | mocha | unit |  |
| express | test/req.fresh.js | mocha | unit |  |
| express | test/req.get.js | mocha | unit |  |
| express | test/req.host.js | mocha | unit |  |
| express | test/req.hostname.js | mocha | unit |  |
| express | test/req.ip.js | mocha | unit |  |
| express | test/req.ips.js | mocha | unit |  |
| express | test/req.is.js | mocha | unit |  |
| express | test/req.path.js | mocha | unit |  |
| express | test/req.protocol.js | mocha | unit |  |
| express | test/req.query.js | mocha | unit |  |
| express | test/req.range.js | mocha | unit |  |
| express | test/req.route.js | mocha | unit |  |
| express | test/req.secure.js | mocha | unit |  |
| express | test/req.signedCookies.js | mocha | unit |  |
| express | test/req.stale.js | mocha | unit |  |
| express | test/req.subdomains.js | mocha | unit |  |
| express | test/req.xhr.js | mocha | unit |  |
| express | test/res.append.js | mocha | unit |  |
| express | test/res.attachment.js | mocha | unit |  |
| express | test/res.clearCookie.js | mocha | unit |  |
| express | test/res.cookie.js | mocha | unit |  |
| express | test/res.download.js | mocha | unit |  |
| express | test/res.format.js | mocha | unit |  |
| express | test/res.get.js | mocha | unit |  |
| express | test/res.json.js | mocha | unit |  |
| express | test/res.jsonp.js | mocha | unit |  |
| express | test/res.links.js | mocha | unit |  |
| express | test/res.locals.js | mocha | unit |  |
| express | test/res.location.js | mocha | unit |  |
| express | test/res.redirect.js | mocha | unit |  |
| express | test/res.render.js | mocha | unit |  |
| express | test/res.send.js | mocha | unit |  |
| express | test/res.sendFile.js | mocha | unit |  |
| express | test/res.sendStatus.js | mocha | unit |  |
| express | test/res.set.js | mocha | unit |  |
| express | test/res.status.js | mocha | unit |  |
| express | test/res.type.js | mocha | unit |  |
| express | test/res.vary.js | mocha | unit |  |
| express | test/utils.js | mocha | unit |  |
| express | test/view.js | mocha | unit |  |
| express | test/acceptance/auth.js | mocha | integration | examples/auth |
| express | test/acceptance/content-negotiation.js | mocha | integration | examples/content-negotiation |
| express | test/acceptance/cookie-sessions.js | mocha | integration | examples/cookie-sessions |
| express | test/acceptance/cookies.js | mocha | integration | examples/cookies |
| express | test/acceptance/downloads.js | mocha | integration | examples/downloads |
| express | test/acceptance/ejs.js | mocha | integration | examples/ejs |
| express | test/acceptance/error-pages.js | mocha | integration | examples/error-pages |
| express | test/acceptance/error.js | mocha | integration | examples/error |
| express | test/acceptance/hello-world.js | mocha | integration | examples/hello-world |
| express | test/acceptance/markdown.js | mocha | integration | examples/markdown |
| express | test/acceptance/multi-router.js | mocha | integration | examples/multi-router |
| express | test/acceptance/mvc.js | mocha | integration | examples/mvc |
| express | test/acceptance/params.js | mocha | integration | examples/params |
| express | test/acceptance/resource.js | mocha | integration | examples/resource |
| express | test/acceptance/route-map.js | mocha | integration | examples/route-map |
| express | test/acceptance/route-separation.js | mocha | integration | examples/route-separation |
| express | test/acceptance/vhost.js | mocha | integration | examples/vhost |
| express | test/acceptance/web-service.js | mocha | integration | examples/web-service |

### workflow

| module | what | at |
| --- | --- | --- |
| express | lint, Node.js 18-26 test matrix on Ubuntu and Windows, coverage merge and upload; on push to release branches, pull request and manual run | .github/workflows/ci.yml:1 |
| express | the same tests on Node.js 16 and 17 | .github/workflows/legacy.yml:1 |
| express | npm stage publish when a GitHub release is published | .github/workflows/npm-publish.yml:1 |
| express | CodeQL analysis of javascript and actions | .github/workflows/codeql.yml:12 |
| express | OpenSSF Scorecard with SARIF upload | .github/workflows/scorecard.yml:5 |

### scheduled

| module | what | at | schedule |
| --- | --- | --- | --- |
| express | weekly CodeQL analysis | .github/workflows/codeql.yml:21 | 0 0 * * 1 |
| express | weekly Scorecard analysis | .github/workflows/scorecard.yml:13 | 16 21 * * 1 |
| express | Dependabot updates of GitHub Actions | .github/dependabot.yml:6 | monthly |
| express | Dependabot updates of npm dependencies, majors ignored | .github/dependabot.yml:15 | monthly at 23:00 Europe/London |

### event

| module | what | at |
| --- | --- | --- |
| express | GitHub release published starts the npm release | .github/workflows/npm-publish.yml:6 |

### startup

| module | what | symbol | at |
| --- | --- | --- | --- |
| express | connects to Redis and fills the ferret and cat sets before listening | examples/search/index.js::initializeRedis | examples/search/index.js:78 |
| express | reads examples/mvc/controllers and mounts one sub-app of generated routes per folder | examples/mvc/lib/boot.js | examples/mvc/index.js:76 |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| XMLHttpRequest | express | GET | /search/{:query} | examples/search/public/client.js:8 | examples/search/index.js:52 |
| script tag, answered by express.static first | express | GET | /client.js | examples/search/public/index.html:19 | examples/search/index.js:69 |
| form | express | POST | /login | examples/auth/views/login.ejs:7 | examples/auth/index.js:104 |
| link | express | GET | /logout | examples/auth/index.js:89 | examples/auth/index.js:92 |
| link | express | GET | /restricted | examples/auth/index.js:118 | examples/auth/index.js:88 |
| link | express | GET | /files/*file | examples/downloads/index.js:17 | examples/downloads/index.js:26 |
| link | express | GET | /forget | examples/cookies/index.js:26 | examples/cookies/index.js:34 |
| form without action | express | POST | / | examples/cookies/index.js:28 | examples/cookies/index.js:39 |
| link | express | GET | /users | examples/route-separation/views/index.ejs:6 | examples/route-separation/user.js:10 |
| link | express | GET | /posts | examples/route-separation/views/index.ejs:7 | examples/route-separation/post.js:11 |
| link | express | GET | /user/:id | examples/route-separation/views/users/index.ejs:8 | examples/route-separation/user.js:26 |
| link | express | GET | /user/:id/edit | examples/route-separation/views/users/index.ejs:9 | examples/route-separation/user.js:33 |
| form POST with ?_method=put | express | PUT | /user/:id/edit | examples/route-separation/views/users/edit.ejs:6 | examples/route-separation/user.js:40 |
| link | express | GET | /500 | examples/error-pages/views/index.ejs:14 | examples/error-pages/index.js:48 |
| link | express | GET | /404 | examples/error-pages/views/index.ejs:15 | examples/error-pages/index.js:34 |
| link | express | GET | /403 | examples/error-pages/views/index.ejs:16 | examples/error-pages/index.js:41 |
| link | express | GET | /user/:user_id | examples/mvc/controllers/user/views/list.hbs:14 | examples/mvc/controllers/user/index.js:32 |
| link | express | GET | /user/:user_id/edit | examples/mvc/controllers/user/views/show.hbs:10 | examples/mvc/controllers/user/index.js:28 |
| form POST with ?_method=put | express | PUT | /user/:user_id | examples/mvc/controllers/user/views/edit.hbs:11 | examples/mvc/controllers/user/index.js:36 |
| form | express | POST | /user/:user_id/pet | examples/mvc/controllers/user/views/edit.hbs:19 | examples/mvc/controllers/user-pet/index.js:12 |
| link | express | GET | /pet/:pet_id | examples/mvc/controllers/user/views/show.hbs:24 | examples/mvc/controllers/pet/index.js:18 |
| link | express | GET | /pet/:pet_id/edit | examples/mvc/controllers/pet/views/show.ejs:11 | examples/mvc/controllers/pet/index.js:22 |
| form POST with ?_method=put | express | PUT | /pet/:pet_id | examples/mvc/controllers/pet/views/edit.ejs:12 | examples/mvc/controllers/pet/index.js:26 |
| redirect | express | GET | /users | examples/mvc/controllers/main/index.js:4 | examples/mvc/controllers/user/index.js:24 |
| redirect | express | GET | /login | examples/auth/index.js:85 | examples/auth/index.js:100 |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | HTTPS GET of a raw file from raw.githubusercontent.com/expressjs/express/master | examples/view-constructor/github-view.js:45 |
| redis | connects the client | examples/search/index.js:33 |
| redis | SADD of the ferret and cat sets | examples/search/index.js:37 |
| redis | SMEMBERS of the queried set | examples/search/index.js:54 |
| redis | records the visitor through the online package | examples/online/index.js:32 |
| redis | reads the last five visitors through the online package | examples/online/index.js:51 |
| redis | connect-redis session store | examples/session/redis.js:24 |
| coveralls | uploads the merged lcov.info | .github/workflows/ci.yml:115 |
| coveralls | uploads the merged lcov.info of the legacy matrix | .github/workflows/legacy.yml:99 |
| github.codeql | initialises CodeQL for javascript and actions | .github/workflows/codeql.yml:48 |
| github.codeql | runs the analysis and uploads results | .github/workflows/codeql.yml:74 |
| OpenSSF Scorecard | runs the scorecard and publishes results | .github/workflows/scorecard.yml:40 |
| github.codeql | uploads results.sarif to code scanning | .github/workflows/scorecard.yml:70 |
| npm | npm install of the dependencies | .github/workflows/ci.yml:71 |
| npm | installs npm@latest | .github/workflows/npm-publish.yml:35 |
| npm | npm view of the current latest version | .github/workflows/npm-publish.yml:58 |
| npm | npm stage publish with the computed dist-tag | .github/workflows/npm-publish.yml:78 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/express/view-cache | per-app cache of View objects, filled when the view cache setting is on (default in production) | lib/application.js:62 | entità | lib/application.js:569 | lib/application.js:545 |
| memory/mvc/pets | in-memory array of pets | examples/mvc/db.js:5 | entità | examples/mvc/controllers/pet/index.js:28, examples/mvc/controllers/user-pet/index.js:18 | examples/mvc/controllers/pet/index.js:12 |
| memory/mvc/users | in-memory array of users with their pets | examples/mvc/db.js:12 | entità | examples/mvc/controllers/user/index.js:38, examples/mvc/controllers/user-pet/index.js:19 | examples/mvc/controllers/user/index.js:16, examples/mvc/controllers/user/index.js:25, examples/mvc/controllers/user-pet/index.js:14 |
| memory/resource/users | in-memory array of users | examples/resource/index.js:30 | entità | examples/resource/index.js:50 | examples/resource/index.js:43, examples/resource/index.js:46, examples/resource/index.js:54 |
| memory/route-separation/users | in-memory array of users | examples/route-separation/user.js:5 | entità | examples/route-separation/user.js:44 | examples/route-separation/user.js:11, examples/route-separation/user.js:16 |
| memory/auth/users | in-memory user map seeded with one user whose salt and hash are computed at start | examples/auth/index.js:43 | entità | examples/auth/index.js:53 | examples/auth/index.js:62 |
| memory/web-service/data | read-only in-memory repos, users and user repos | examples/web-service/index.js:53, examples/web-service/index.js:59, examples/web-service/index.js:65 | entità |  | examples/web-service/index.js:76, examples/web-service/index.js:81, examples/web-service/index.js:87 |
| session/auth/user | express-session default memory store | examples/auth/index.js:22 | entità | examples/auth/index.js:115 | examples/auth/index.js:76 |
| session/mvc/messages | express-session default memory store | examples/mvc/index.js:40 | entità | examples/mvc/index.js:29, examples/mvc/index.js:72 | examples/mvc/index.js:54 |
| session/session/views | express-session default memory store | examples/session/index.js:16 | entità | examples/session/index.js:25, examples/session/index.js:27 | examples/session/index.js:24 |
| cookie/cookie-sessions/count | signed cookie-session | examples/cookie-sessions/index.js:13 | entità | examples/cookie-sessions/index.js:17 | examples/cookie-sessions/index.js:17 |
| cookie/cookies/remember | cookie with a one-minute max age | examples/cookies/index.js:43 | entità | examples/cookies/index.js:43, examples/cookies/index.js:35 | examples/cookies/index.js:25 |
| redis/search/sets | Redis sets ferret and cat | examples/search/index.js:18 | database | examples/search/index.js:37 | examples/search/index.js:54 |
| redis/online/visitors | Redis keys of the online package | examples/online/index.js:21 | database | examples/online/index.js:32 | examples/online/index.js:51 |
| redis/session/sessions | connect-redis session store | examples/session/redis.js:24 | database | examples/session/redis.js:32 | examples/session/redis.js:29 |
| files/downloads | files sent with res.download | examples/downloads/index.js:13, examples/downloads/files | filesystem |  | examples/downloads/index.js:27 |
| files/public | public folders served by express.static | examples/static-files/public, examples/ejs/public, examples/mvc/public, examples/route-separation/public, examples/search/public | filesystem |  | examples/static-files/index.js:22, examples/static-files/index.js:30, examples/static-files/index.js:36, examples/ejs/index.js:31, examples/mvc/index.js:37, examples/route-separation/index.js:32, examples/search/index.js:21 |
| files/views | template files under the views setting, looked up by View and read by the engine | lib/application.js:135 | filesystem |  | lib/view.js:201, examples/markdown/index.js:18 |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| environment variable: the env setting (default development); production turns the view cache on; the tests set test | lib/application.js:91, test/support/env.js:2 | NODE_ENV | lib/application.js:91, lib/application.js:138, examples/route-map/index.js:10, examples/error-pages/index.js:11, examples/cookies/index.js:13 |
| environment variable read by the depd dependency, set by the tests to silence body-parser and express deprecations | test/support/env.js:3 | NO_DEPRECATION | lib/response.js:17 |
| defaults of the app settings: x-powered-by, etag, env, query parser, subdomain offset, trust proxy, view, views, jsonp callback name | lib/application.js:94, lib/application.js:99, lib/application.js:136 | app settings | lib/application.js:160, lib/request.js:231 |
| npm settings: package-lock=false, min-release-age=7, ignore-scripts=true, allow-git=none | .npmrc:1, .npmrc:2, .npmrc:3, .npmrc:4 | .npmrc | .github/workflows/ci.yml:71 |
| environment variable of the publish step, from the dist-tag computed from package.json | .github/workflows/npm-publish.yml:77 | NPM_DIST_TAG | .github/workflows/npm-publish.yml:78 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | runner | scope | also_in | before | needs | note | from_docs | configured_in | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | express |  | . | npm, run, test-ci | ci | dichiarato | .github/workflows/ci.yml:80 | npm run test-ci | Runs the whole Mocha suite under nyc on Node.js 18 to 26 (16 and 17 in legacy.yml), on Ubuntu and Windows, writing coverage/lcov.info. | not measured | mocha | unit | .github/workflows/legacy.yml:64 | `[{"root": ".", "argv": ["npm", "config", "set", "loglevel", "error"], "declared_in": ".github/workflows/ci.yml:67"}, {"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:71"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:61"}, {"name": "bash", "at": ".github/workflows/ci.yml:79"}], "commands": [{"name": "npm install", "at": ".github/workflows/ci.yml:71"}]}` | The suite holds the unit tests of test/ and the 18 acceptance files of test/acceptance/, which require example apps and call them in process through SuperTest. |  |  |  |  |
| tests | express |  | . | nyc, --exclude, examples, --exclude, test, --exclude, benchmarks, --reporter=lcovonly, --reporter=text, npm, test | project | dichiarato | package.json:95 | "test-ci": "nyc --exclude examples | Runs npm test under nyc with an lcov and a text coverage report. | not measured | mocha | unit |  |  | `{"tools": [{"name": "node", "at": "package.json:83"}], "commands": [{"name": "npm install", "at": "Readme.md:168"}]}` | It excludes a benchmarks folder that does not exist at this commit. |  |  |  |  |
| tests | express |  | . | mocha, --require, test/support/env, --reporter, spec, --check-leaks, test/, test/acceptance/ | project | dichiarato | package.json:94 | mocha --require test/support/env --reporter spec | Runs the unit tests and the acceptance tests of the examples with Mocha, NODE_ENV set to test by test/support/env. | not measured | mocha | unit |  |  | `{"tools": [{"name": "node", "at": "package.json:83"}], "commands": [{"name": "npm install", "at": "Readme.md:168"}]}` | npm test runs it (Readme.md:174). |  |  |  |  |
| tests | express |  | . | nyc, --exclude, examples, --exclude, test, --exclude, benchmarks, --reporter=html, --reporter=text, npm, test | project | dichiarato | package.json:96 | "test-cov" | Runs npm test under nyc with an HTML and a text coverage report. | not measured | mocha | unit |  |  | `{"tools": [{"name": "node", "at": "package.json:83"}], "commands": [{"name": "npm install", "at": "Readme.md:168"}]}` |  |  |  |  |  |
| tests | express |  | . | mocha, --require, test/support/env, --reporter, tap, --check-leaks, test/, test/acceptance/ | project | dichiarato | package.json:97 | --reporter tap | Runs the same suite with the TAP reporter. | not measured | mocha | unit |  |  | `{"tools": [{"name": "node", "at": "package.json:83"}], "commands": [{"name": "npm install", "at": "Readme.md:168"}]}` |  |  |  |  |  |
| prepares | express |  | . | npm, install | ci | dichiarato | .github/workflows/ci.yml:71 | run: npm install | Installs the dependencies and devDependencies before the tests in CI. | not measured |  |  | .github/workflows/legacy.yml:55 |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:61"}], "files": [{"name": ".npmrc", "at": ".npmrc:3"}]}` | .npmrc turns install scripts off and the lockfile off. |  |  |  |  |
| prepares | express |  | . | npm, install, --ignore-scripts, --include=dev | ci | dichiarato | .github/workflows/ci.yml:39 | npm install --ignore-scripts --include=dev | Installs the dependencies without scripts before lint in CI. | not measured |  |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:34"}]}` |  |  |  |  |  |
| prepares | express |  | . | npm, config, set, loglevel, error | ci | dichiarato | .github/workflows/ci.yml:67 | npm config set loglevel error | Lowers npm's log level before installing in CI. | not measured |  |  | .github/workflows/legacy.yml:51 |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:61"}]}` |  |  |  |  |  |
| prepares | express |  | . | npm, install | project | dichiarato | Readme.md:140 | npm install | Installs the dependencies before running the examples or the tests. | not measured |  |  | Readme.md:168 |  | `{"tools": [{"name": "node", "at": "package.json:83"}]}` |  | yes | .npmrc:1 |  |  |
| prepares | express |  | . | npm, install, redis, online | project | dichiarato | examples/online/index.js:7 | npm install redis online | Installs the two packages the online example needs and package.json does not declare. | not measured |  |  |  |  | `{"tools": [{"name": "node", "at": "package.json:83"}]}` |  | yes |  |  |  |
| prepares | express |  | . | npm, install, redis | project | dichiarato | examples/search/index.js:7 | npm install redis | Installs the redis client the search example needs and package.json does not declare. | not measured |  |  | examples/session/index.js:7 |  | `{"tools": [{"name": "node", "at": "package.json:83"}]}` | The comment is also at the top of examples/session/index.js, which uses the memory store and needs no Redis. | yes |  |  |  |
| prepares | express |  | . | sudo, apt-get, -y, install, lcov | ci | dichiarato | .github/workflows/ci.yml:102 | sudo apt-get -y install lcov | Installs lcov to merge the coverage reports of the matrix. | not measured |  |  | .github/workflows/legacy.yml:86 |  |  |  |  |  |  |  |
| starts | express | Content negotiation example | . | node, examples/content-negotiation | project | dichiarato | Readme.md:146 | node examples/content-negotiation | Starts the content negotiation example: Serves a user list as HTML, plain text or JSON with res.format by the Accept header. | not measured |  |  |  |  | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  | yes | examples/content-negotiation/index.js:44 | 3000 | examples/content-negotiation/index.js:44 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | in_daodan | rests_on | port | port_in | needs | surface | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | express | Auth example | . | node, examples/auth | proposal | proposto | Starts the auth example: Login form backed by express-session and pbkdf2-password hashes of a seeded in-memory user, guarding a restricted page. | Readme.md runs an example as node examples/<name>; examples/auth/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/auth/index.js:132 | 3000 | examples/auth/index.js:132 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Cookie sessions example | . | node, examples/cookie-sessions | proposal | proposto | Starts the cookie sessions example: Counts page views in a signed cookie-session. | Readme.md runs an example as node examples/<name>; examples/cookie-sessions/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/cookie-sessions/index.js:23 | 3000 | examples/cookie-sessions/index.js:23 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Cookies example | . | node, examples/cookies | proposal | proposto | Starts the cookies example: Remember-me checkbox form that sets, reads and clears a signed cookie. | Readme.md runs an example as node examples/<name>; examples/cookies/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/cookies/index.js:51 | 3000 | examples/cookies/index.js:51 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Downloads example | . | node, examples/downloads | proposal | proposto | Starts the downloads example: Lists files and sends them as attachments with res.download from its files folder. | Readme.md runs an example as node examples/<name>; examples/downloads/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/downloads/index.js:38 | 3000 | examples/downloads/index.js:38 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | EJS example | . | node, examples/ejs | proposal | proposto | Starts the ejs example: Renders a user list with EJS registered for .html views, with static stylesheets. | Readme.md runs an example as node examples/<name>; examples/ejs/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/ejs/index.js:55 | 3000 | examples/ejs/index.js:55 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Error pages example | . | node, examples/error-pages | proposal | proposto | Starts the error pages example: Renders 404, 403 and 500 error pages through error-handling middleware and content negotiation. | Readme.md runs an example as node examples/<name>; examples/error-pages/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/error-pages/index.js:101 | 3000 | examples/error-pages/index.js:101 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Error example | . | node, examples/error | proposal | proposto | Starts the error example: Shows a thrown error and next(err) reaching a custom error handler. | Readme.md runs an example as node examples/<name>; examples/error/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/error/index.js:51 | 3000 | examples/error/index.js:51 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  |  |
| starts | express | Hello world example | . | node, examples/hello-world | proposal | proposto | Starts the hello world example: One route that answers Hello World. | Readme.md runs an example as node examples/<name>; examples/hello-world/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/hello-world/index.js:13 | 3000 | examples/hello-world/index.js:13 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Markdown example | . | node, examples/markdown | proposal | proposto | Starts the markdown example: Registers a markdown view engine built on marked and renders a .md view. | Readme.md runs an example as node examples/<name>; examples/markdown/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/markdown/index.js:42 | 3000 | examples/markdown/index.js:42 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Multi router example | . | node, examples/multi-router | proposal | proposto | Starts the multi router example: Mounts two versioned routers under /api/v1 and /api/v2. | Readme.md runs an example as node examples/<name>; examples/multi-router/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/multi-router/index.js:16 | 3000 | examples/multi-router/index.js:16 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  |  |
| starts | express | MVC example | . | node, examples/mvc | proposal | proposto | Starts the mvc example: Controllers loaded from folders by lib/boot.js into routes, with EJS and Handlebars views, sessions, flash messages and method override over an in-memory user and pet store. | Readme.md runs an example as node examples/<name>; examples/mvc/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/mvc/index.js:93 | 3000 | examples/mvc/index.js:93 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Online example | . | node, examples/online | proposal | proposto | Starts the online example: Tracks visitors by user agent in Redis with the online package and lists the last five. | Readme.md runs an example as node examples/<name>; examples/online/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/online/index.js:59 | 3000 | examples/online/index.js:59 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}, {"name": "npm install redis online", "at": "examples/online/index.js:7"}], "tools": [{"name": "node", "at": "package.json:83"}], "services": [{"name": "redis-server", "at": "examples/online/index.js:8"}]}` | web |  |
| starts | express | Params example | . | node, examples/params | proposal | proposto | Starts the params example: Shows app.param loading a user and a ranged route parameter. | Readme.md runs an example as node examples/<name>; examples/params/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/params/index.js:72 | 3000 | examples/params/index.js:72 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  |  |
| starts | express | Resource example | . | node, examples/resource | proposal | proposto | Starts the resource example: Ad-hoc app.resource helper that maps index, range, show and destroy of an in-memory user list. | Readme.md runs an example as node examples/<name>; examples/resource/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/resource/index.js:93 | 3000 | examples/resource/index.js:93 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  |  |
| starts | express | Route map example | . | node, examples/route-map | proposal | proposto | Starts the route map example: Ad-hoc app.map helper that turns a nested object into user and pet routes. | Readme.md runs an example as node examples/<name>; examples/route-map/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/route-map/index.js:73 | 3000 | examples/route-map/index.js:73 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  |  |
| starts | express | Route middleware example | . | node, examples/route-middleware | proposal | proposto | Starts the route middleware example: Chains route middleware that loads a user and restricts edits and deletes to the same user or an admin. | Readme.md runs an example as node examples/<name>; examples/route-middleware/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/route-middleware/index.js:88 | 3000 | examples/route-middleware/index.js:88 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  |  |
| starts | express | Route separation example | . | node, examples/route-separation | proposal | proposto | Starts the route separation example: Site, user and post routes kept in separate modules, with EJS views and a user edit form. | Readme.md runs an example as node examples/<name>; examples/route-separation/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/route-separation/index.js:53 | 3000 | examples/route-separation/index.js:53 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Search example | . | node, examples/search | proposal | proposto | Starts the search example: Search page whose script asks the server for the names stored in a Redis set seeded at start. | Readme.md runs an example as node examples/<name>; examples/search/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/search/index.js:80 | 3000 | examples/search/index.js:80 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}, {"name": "npm install redis", "at": "examples/search/index.js:7"}], "tools": [{"name": "node", "at": "package.json:83"}], "services": [{"name": "redis-server", "at": "examples/search/index.js:8"}]}` | web |  |
| starts | express | Session example | . | node, examples/session | proposal | proposto | Starts the session example: Counts page views in express-session with its default memory store (index.js). | Readme.md runs an example as node examples/<name>; examples/session/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/session/index.js:35 | 3000 | examples/session/index.js:35 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web | examples/session/redis.js, the Redis variant, is not given as a start: see the not_established gap. |
| starts | express | Static files example | . | node, examples/static-files | proposal | proposto | Starts the static files example: Serves its public folder with express.static at /, under /static and from public/css. | Readme.md runs an example as node examples/<name>; examples/static-files/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/static-files/index.js:38 | 3000 | examples/static-files/index.js:38 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Vhost example | . | node, examples/vhost | proposal | proposto | Starts the vhost example: Routes example.com to a main app and its subdomains to a redirecting app with the vhost middleware. | Readme.md runs an example as node examples/<name>; examples/vhost/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/vhost/index.js:51 | 3000 | examples/vhost/index.js:51 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}], "files": [{"name": "/etc/hosts entries for foo.example.com, bar.example.com and example.com pointing to 127.0.0.1", "at": "examples/vhost/index.js:12"}]}` | web | The apps answer only for the hosts example.com and *.example.com; a request to localhost gets a 404. |
| starts | express | View constructor example | . | node, examples/view-constructor | proposal | proposto | Starts the view constructor example: Custom View class that fetches markdown views from raw.githubusercontent.com and renders them with marked. | Readme.md runs an example as node examples/<name>; examples/view-constructor/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/view-constructor/index.js:46 | 3000 | examples/view-constructor/index.js:46 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}], "services": [{"name": "GitHub", "at": "examples/view-constructor/github-view.js:39"}]}` | web |  |
| starts | express | View locals example | . | node, examples/view-locals | proposal | proposto | Starts the view locals example: Passes data to views through render locals, req properties and res.locals. | Readme.md runs an example as node examples/<name>; examples/view-locals/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/view-locals/index.js:153 | 3000 | examples/view-locals/index.js:153 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` | web |  |
| starts | express | Web service example | . | node, examples/web-service | proposal | proposto | Starts the web service example: JSON API guarded by an api-key query parameter, with JSON error and 404 handlers. | Readme.md runs an example as node examples/<name>; examples/web-service/index.js listens on 3000 when run directly. | not measured | Readme.md:146, examples/web-service/index.js:115 | 3000 | examples/web-service/index.js:115 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  |  |
| debug | express | Content negotiation example | . | node, --inspect, examples/content-negotiation | proposal | proposto | Starts the documented example with the Node.js inspector open for a debugger to attach. | No debug configuration exists; --inspect is Node.js's own way to attach a debugger, and the same works for any example. | not measured | Readme.md:146, examples/content-negotiation/index.js:44, package.json:83 | 3000 | examples/content-negotiation/index.js:44 | `{"commands": [{"name": "npm install", "at": "Readme.md:140"}], "tools": [{"name": "node", "at": "package.json:83"}]}` |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_ENV | The app's env setting: development by default, production turns the view cache on, and the tests set test to silence logs. | no | express | tests, starts | lib/application.js:91, examples/route-map/index.js:10, examples/error-pages/index.js:11, examples/cookies/index.js:13 | no | lib/application.js:91 | `[{"where": "script", "at": "test/support/env.js:2", "how": "literal"}]` |  |
| NO_DEPRECATION | Read by the depd dependency that lib/response.js creates; the tests set it to silence body-parser and express deprecations. | no | express | tests | lib/response.js:17 | no |  | `[{"where": "script", "at": "test/support/env.js:3", "how": "literal"}]` | deprecation warnings of body-parser and express |
| DEBUG | Read by the debug dependency to choose which namespaces it prints. | no | express | starts, tests, debug | lib/application.js:17, lib/view.js:16 | no |  |  | debug logging of the express:application and express:view namespaces |
| NPM_DIST_TAG | The npm dist-tag (next, latest or latest-<major>) computed from package.json by the step before publishing. | no | express | release | .github/workflows/npm-publish.yml:78 | yes |  | `[{"where": "ci", "at": ".github/workflows/npm-publish.yml:77", "how": "reference"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| express | Auth example | form | action="/login" | Username and password form; the in-memory user tj is seeded at start with a pbkdf2 hash of a password written in the code. | examples/auth/views/login.ejs:7 | examples/auth/index.js:70 | `{"from": "seed", "env": [], "at": "examples/auth/index.js:43", "user": "tj", "documented_in": "examples/auth/views/login.ejs:6"}` | Login to the restricted area, tests of express |
| express |  | api key | var key | An api-key query parameter checked against three keys written in the web service example. | examples/web-service/index.js:31 | examples/web-service/index.js:37 | `{"from": "seed", "env": [], "at": "examples/web-service/index.js:49"}` | API key check, tests of express |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Readme.md, History.md, LICENSE, examples/README.md and the root dotfiles (.editorconfig, .eslintrc.yml, .eslintignore, .gitignore, .npmrc) have no node. | Documentation, licence and tooling configuration. |
| The router, body-parser, serve-static, send, finalhandler and the other runtime dependencies that do the routing, body parsing and file sending have no node. | They are dependencies, not parts of the system; the arrows stop at the lib/ line that calls them. |
| Flows of the other fourteen examples (cookies, cookie sessions, content negotiation, error pages, params, route map and the rest) are not drawn one by one. | Each repeats Request dispatch with its own handler; their routes are listed on their nodes. |
| The arrows from each acceptance test to its example are drawn once, to Examples. | Eighteen files repeat the same require-and-request pattern (119 request(app) calls); the graph lists them. |
| The online and search examples cannot run after npm install alone. | They require the packages redis and online, which package.json does not declare (examples/online/index.js:7 says to install them), and a local Redis server. |
| Whether examples/session/redis.js works with the declared connect-redis ^8.0.1 is not established. | It calls require('connect-redis')(session), the factory of older majors; the installed package was not read. |
| The memory session store of express-session used by the auth, MVC and session examples has no node. | It is the dependency's default in-process store; no file of the project names it. |

### Of the graph

| what | class |
| --- | --- |
| the 119 request(app) calls of the 18 files of test/acceptance are not joined to the example routes one by one; each file requires one example (test/acceptance/auth.js:1) | callers_not_enumerated |
| the MVC example's routes are built at start by examples/mvc/lib/boot.js from the names of the functions each controller folder exports; route-map and resource build theirs with ad-hoc app.map and app.resource helpers: their at lines hold the path pieces as literal | generated_routes |
| examples/online and examples/search require redis and online, which package.json does not declare (examples/online/index.js:7, examples/search/index.js:7) | undeclared_dependency |
| examples/session/redis.js:13 calls require('connect-redis')(session) while package.json:66 asks for connect-redis ^8.0.1; whether that major still exports the factory was not established | dependency_api_mismatch |
| examples/search/index.js:70 sends examples/search/client.js, which does not exist; express.static at line 21 answers /client.js from public/ first | missing_file |
| view engines are loaded by lib/view.js:81 with require(extension name), so ejs and hbs have no import in the examples that use them | dynamic_require |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| express | the library in lib/ is not started by itself | index.js only exports lib/express.js; a server exists only in a program that calls express() and listen, as each example does | not_started |
|  | no whole-system start exists | the examples are independent demos that all listen on port 3000 and cannot run together | not_started |
| express | eslint . (package.json:92, run by npm run lint at .github/workflows/ci.yml:42), eslint . --fix (package.json:93), the lcov merge (.github/workflows/ci.yml:112), the dist-tag script and npm stage publish (.github/workflows/npm-publish.yml:49, :78) and npm install -g npm@latest (.github/workflows/npm-publish.yml:35) | lint, coverage reporting and release are none of the five kinds | other_kind |
| express | session and cookie signing secrets written in examples/auth/index.js:25, examples/session/index.js:19, examples/session/redis.js:23, examples/mvc/index.js:43, examples/cookie-sessions/index.js:13 and examples/cookies/index.js:19 | the examples pass literal secrets to express-session, cookie-session and cookie-parser instead of reading a variable | secret_in_source |
| express | the password of the seeded user at examples/auth/index.js:50 (also shown at examples/auth/views/login.ejs:6) and the API keys at examples/web-service/index.js:49 | demo credentials are literals in the code | secret_in_source |
| express | the Redis server used by the online, search and Redis session examples | redis.createClient() (examples/search/index.js:18, examples/online/index.js:17) and new RedisStore (examples/session/redis.js:24) take no address, so the clients' default local address is used | port_not_declared |
| express | examples/session/redis.js (listens on 3000 at examples/session/redis.js:38) is not given as a start | it calls require('connect-redis')(session) at examples/session/redis.js:13, the factory form of older connect-redis majors, while package.json:66 asks for ^8.0.1, and it passes no Redis client to the store; it also needs a local Redis server (examples/session/index.js:8) | not_established |
| express | Auth example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/auth.js calls it in process through SuperTest | no_ui_tests |
| express | Cookie sessions example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/cookie-sessions.js calls it in process through SuperTest | no_ui_tests |
| express | Cookies example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/cookies.js calls it in process through SuperTest | no_ui_tests |
| express | Downloads example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/downloads.js calls it in process through SuperTest | no_ui_tests |
| express | EJS example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/ejs.js calls it in process through SuperTest | no_ui_tests |
| express | Error pages example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/error-pages.js calls it in process through SuperTest | no_ui_tests |
| express | Hello world example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/hello-world.js calls it in process through SuperTest | no_ui_tests |
| express | Markdown example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/markdown.js calls it in process through SuperTest | no_ui_tests |
| express | MVC example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/mvc.js calls it in process through SuperTest | no_ui_tests |
| express | Online example has no test that drives it in a browser | no browser test tool is declared; it has no acceptance test either | no_ui_tests |
| express | Route separation example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/route-separation.js calls it in process through SuperTest | no_ui_tests |
| express | Search example has no test that drives it in a browser | no browser test tool is declared; it has no acceptance test either | no_ui_tests |
| express | Session example has no test that drives it in a browser | no browser test tool is declared; it has no acceptance test either | no_ui_tests |
| express | Static files example has no test that drives it in a browser | no browser test tool is declared; it has no acceptance test either | no_ui_tests |
| express | Vhost example has no test that drives it in a browser | no browser test tool is declared; test/acceptance/vhost.js calls it in process through SuperTest | no_ui_tests |
| express | View constructor example has no test that drives it in a browser | no browser test tool is declared; it has no acceptance test either | no_ui_tests |
| express | View locals example has no test that drives it in a browser | no browser test tool is declared; it has no acceptance test either | no_ui_tests |
