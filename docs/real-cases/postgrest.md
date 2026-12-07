# PostgREST (`postgrest`)

Written by `python tests/references/case_pages.py` from the references in `examples/postgrest/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/PostgREST/postgrest |
| commit | ad0180282780070d4f8affe1fe3f557a3ca19c5a |
| licence | MIT |
| why | Haskell (Cabal and Stack, Nix-driven tooling) server that turns a Postgres schema into a REST API at run time: one cabal package with an internal hasql library, an admin server, a LISTEN/NOTIFY reload channel and commands that live in Nix shell scripts and GitHub Actions rather than in the manifest. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 54 |
| flows | 24 |
| flow steps | 152 |
| modules | 3 |
| entry points | 38 |
| routes joined to callers | 5 |
| external calls | 13 |
| stores | 7 |
| declared commands | 38 |
| proposed commands | 1 |
| environment variables | 88 |
| of which secret | 9 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PostgREST | altro |  |  |  | Standalone Haskell web server that reads the schema of a Postgres database and serves it as a REST API, with an admin server, a NOTIFY reload channel and Nix-driven development tooling. | src, test, nix, .github, docs, postgrest.cabal, stack.yaml, cabal.project, default.nix, shell.nix, flake.nix | `[{"at": "postgrest.cabal:4", "has": "REST API for any Postgres database"}, {"at": "postgrest.cabal:5", "has": "Reads the schema of a PostgreSQL database"}]` |  |  |  |  |  |
| API client | attore | external |  |  | Front end, service or HTTP tool that calls the generated REST API, optionally with a Bearer JWT. |  | `[{"at": "src/library/PostgREST/ApiRequest.hs:175", "has": "lookup hAuthorization (requestHeaders req)"}]` | src/library/PostgREST/ApiRequest.hs:113, src/library/PostgREST/ApiRequest.hs:175 |  |  |  |  |
| Database administrator | attore | external |  |  | Person who owns the Postgres schema, roles, grants and in-database settings, and sends NOTIFY messages to reload the schema cache or the configuration. |  | `[{"at": "docs/references/listener.rst:12", "has": "NOTIFY pgrst, 'reload schema'"}]` | docs/references/listener.rst:12, src/library/PostgREST/Config/Database.hs:106 |  |  |  |  |
| Operator | attore | external |  |  | Person or orchestrator that starts the postgrest binary, sends it Unix signals and probes the admin server. |  | `[{"at": "src/library/PostgREST/CLI.hs:150", "has": "Checks the health of PostgREST"}]` | src/library/PostgREST/CLI.hs:149, src/library/PostgREST/Unix.hs:31 |  |  |  |  |
| Developer | attore | external |  |  | Contributor who builds, tests, documents and releases PostgREST with the Nix toolbox and GitHub. |  | `[{"at": "nix/tools/cabalTools.nix:13", "has": "Build PostgREST interactively using cabal-install."}]` | nix/tools/cabalTools.nix:12, nix/tools/devTools.nix:49 |  |  |  |  |
| PostgREST server | applicazione |  | PostgREST |  | The postgrest executable: builds the application state, then runs the API server, the admin server, the database listener and the schema cache loader in one process. | src/executable/Main.hs, src/library/PostgREST/AppState.hs, src/library/PostgREST/AppState/Types.hs, src/library/PostgREST/Observation.hs, src/library/PostgREST/Observation/JwtCache.hs, src/library/PostgREST/Error.hs, src/library/PostgREST/Error/Types.hs, src/library/PostgREST/Network.hs, src/library/PostgREST/Version.hs, src/library/PostgREST/TimeIt.hs, src/library/PostgREST/Debounce.hs, src/library/PostgREST/Cache/Sieve.hs | `[{"at": "postgrest.cabal:280", "has": "executable postgrest"}, {"at": "src/library/PostgREST/CLI.hs:61", "has": "CmdRun -> App.run appState mainThreadIdRef"}]` |  |  |  |  |  |
| Command-line options | funzionalità |  | PostgREST server |  | optparse-applicative parser of the configuration file argument and the --version, --example, --dump-config, --dump-schema and --ready flags. | src/library/PostgREST/CLI.hs | `[{"at": "src/library/PostgREST/CLI.hs:144", "has": "O.long \"dump-schema\""}]` |  |  |  |  |  |
| Readiness client | funzionalità |  | PostgREST server |  | http-client call made by postgrest --ready against the admin server /ready endpoint, exiting with success or failure. | src/library/PostgREST/Client.hs | `[{"at": "src/library/PostgREST/Client.hs:67", "has": "\"/ready\""}]` |  |  |  |  |  |
| API server | servizio o API |  | PostgREST server |  | Warp HTTP server on server-host/server-port or a Unix socket that runs every API request through CORS, authentication, parsing, planning, one database transaction and response encoding. | src/library/PostgREST/App.hs | `[{"at": "src/library/PostgREST/App.hs:124", "has": "Warp.runSettingsSocket appServerSettings mainSocket app"}, {"at": "src/library/PostgREST/App.hs:182", "has": "postgrestResponse appState appConf maybeSchemaCache"}]` |  |  |  |  |  |
| Root and OpenAPI endpoint | servizio o API |  | API server |  | The root path: an OpenAPI 2.0 description of the exposed schema (according to openapi-mode), or the db-root-spec function when one is configured. | src/library/PostgREST/Response/OpenAPI.hs, src/library/PostgREST/Catalog/Query.hs | `[{"at": "src/library/PostgREST/ApiRequest.hs:183", "has": "Right ResourceSchema"}, {"at": "src/library/PostgREST/Response.hs:214", "has": "OpenAPI.encode versions conf sCache"}]` |  |  |  |  |  |
| Table and view endpoints | servizio o API |  | API server |  | One path segment per exposed table or view: GET and HEAD read, POST inserts, PUT upserts one row, PATCH updates, DELETE deletes, OPTIONS describes. | src/library/PostgREST/Plan/ReadPlan.hs, src/library/PostgREST/Plan/MutatePlan.hs, src/library/PostgREST/RangeQuery.hs | `[{"at": "src/library/PostgREST/ApiRequest.hs:184", "has": "[table] -> Right $ ResourceRelation table"}, {"at": "src/library/PostgREST/ApiRequest.hs:198", "has": "MutationCreate"}]` |  |  |  |  |  |
| Function endpoints | servizio o API |  | API server |  | /rpc/{function} paths that call an exposed database function: GET and HEAD for read-only calls, POST for any call, OPTIONS to describe it. | src/library/PostgREST/Plan/CallPlan.hs | `[{"at": "src/library/PostgREST/ApiRequest.hs:185", "has": "[\"rpc\", pName] -> Right $ ResourceRoutine pName"}, {"at": "src/library/PostgREST/ApiRequest.hs:193", "has": "(ResourceRoutine rout, \"POST\")"}]` |  |  |  |  |  |
| Request parser | funzionalità |  | API server |  | Turns the path, method, query string, Prefer headers and body into a resource, an action and request values. | src/library/PostgREST/ApiRequest.hs, src/library/PostgREST/ApiRequest/Payload.hs, src/library/PostgREST/ApiRequest/Preferences.hs, src/library/PostgREST/ApiRequest/QueryParams.hs, src/library/PostgREST/ApiRequest/Types.hs, src/library/PostgREST/MediaType.hs | `[{"at": "src/library/PostgREST/ApiRequest.hs:113", "has": "getResource conf $ pathInfo req"}]` |  |  |  |  |  |
| JWT authentication | autenticazione |  | API server |  | Validates the Bearer JWT (signature, exp, nbf, aud) and takes the database role from the configured claim, falling back to db-anon-role. | src/library/PostgREST/Auth.hs, src/library/PostgREST/Auth/Jwt.hs, src/library/PostgREST/Auth/Types.hs | `[{"at": "src/library/PostgREST/Auth.hs:29", "has": "parseClaims conf time =<< lookupJwtCache"}, {"at": "src/library/PostgREST/Auth/Jwt.hs:118", "has": "role defaults to anon if not specified in jwt"}]` |  |  |  |  |  |
| JWT cache | entità |  | API server |  | In-memory cache of decoded JWT claims, bounded by jwt-cache-max-entries. | src/library/PostgREST/Auth/JwtCache.hs | `[{"at": "src/library/PostgREST/Auth/JwtCache.hs:110", "has": "lookupJwtCache (JwtCacheState _ cacheState) k"}]` |  |  |  |  |  |
| CORS middleware | funzionalità |  | API server |  | wai-cors policy that answers preflight requests and adds CORS headers for the origins in server-cors-allowed-origins. | src/library/PostgREST/Cors.hs | `[{"at": "src/library/PostgREST/Cors.hs:21", "has": "Wai.cors (corsPolicy $ configServerCorsAllowedOrigins conf)"}]` |  |  |  |  |  |
| Query planner | funzionalità |  | API server |  | Resolves the action against the schema cache into a read, mutate or call plan, with embedded relationships and the negotiated media type. | src/library/PostgREST/Plan.hs, src/library/PostgREST/Plan/Types.hs, src/library/PostgREST/Plan/Negotiate.hs | `[{"at": "src/library/PostgREST/App.hs:236", "has": "Plan.actionPlan iAction conf apiReq sCache"}]` |  |  |  |  |  |
| SQL query builder | funzionalità |  | API server |  | Builds the SQL of a request: the transaction variables (role, claims, headers, search_path), the pre-request call and the main read, write or call statement. | src/library/PostgREST/Query.hs, src/library/PostgREST/Query/PreQuery.hs, src/library/PostgREST/Query/QueryBuilder.hs, src/library/PostgREST/Query/SqlFragment.hs, src/library/PostgREST/Query/Statements.hs | `[{"at": "src/library/PostgREST/Query.hs:56", "has": "PreQuery.txVarQuery plan conf authRes apiReq requestValues"}]` |  |  |  |  |  |
| Transaction runner | funzionalità |  | API server |  | Runs the transaction variables, the pre-request function and the main statement in one transaction, committed or rolled back per db-tx-end. | src/library/PostgREST/MainTx.hs | `[{"at": "src/library/PostgREST/MainTx.hs:235", "has": "runStatement (dynStmt mqTxVars HD.noResult)"}, {"at": "src/library/PostgREST/MainTx.hs:236", "has": "mqPreReq"}]` |  |  |  |  |  |
| Response encoder | funzionalità |  | API server |  | Turns the transaction result into the HTTP status, headers (Content-Range, Location, response GUCs) and body. | src/library/PostgREST/Response.hs, src/library/PostgREST/Response/GucHeader.hs, src/library/PostgREST/Response/Performance.hs | `[{"at": "src/library/PostgREST/App.hs:268", "has": "Response.actionResponse txResult apiReq requestValues"}]` |  |  |  |  |  |
| Admin server | servizio o API |  | PostgREST server |  | Second Warp server on admin-server-port or admin-server-unix-socket with /live, /ready, /schema_cache and /metrics. | src/library/PostgREST/Admin.hs | `[{"at": "src/library/PostgREST/Admin.hs:31", "has": "Warp.runSettingsSocket (adminServerSettings conf address) adminSocket adminApp"}, {"at": "src/library/PostgREST/Admin.hs:52", "has": "[\"ready\"]"}]` |  |  |  |  |  |
| Metrics | funzionalità |  | PostgREST server |  | prometheus-client counters and gauges fed by observations of the pool, the schema cache and the JWT cache, exported as text. | src/library/PostgREST/Metrics.hs, src/library/PostgREST/Metrics/JwtCache.hs, src/library/PostgREST/Metrics/Pool.hs, src/library/PostgREST/Metrics/SchemaCache.hs, src/library/PostgREST/Metrics/Types.hs | `[{"at": "src/library/PostgREST/Metrics.hs:74", "has": "metricsToText :: IO LBS.ByteString"}]` |  |  |  |  |  |
| Logger | funzionalità |  | PostgREST server |  | Writes Apache-format access logs to stdout and diagnostics to stderr, filtered by log-level. | src/library/PostgREST/Logger.hs, src/library/PostgREST/Logger/Apache.hs | `[{"at": "src/library/PostgREST/Logger.hs:9", "has": "Access logs get sent to stdout and server diagnostic get sent to stderr"}]` |  |  |  |  |  |
| Configuration loader | funzionalità |  | PostgREST server |  | Reads the configuration file, the PGRST_ environment variables and the in-database settings into AppConfig, and reloads it on demand. | src/library/PostgREST/Config.hs, src/library/PostgREST/Config/Database.hs, src/library/PostgREST/Config/JSPath.hs, src/library/PostgREST/Config/PgVersion.hs, src/library/PostgREST/Config/Proxy.hs, src/library/PostgREST/AppState/Reload.hs::readInDbConfig | `[{"at": "src/library/PostgREST/Config.hs:513", "has": "envVarName = \"PGRST_\" <> (toUpper . dashToUnderscore <$> toS key)"}, {"at": "src/library/PostgREST/AppState/Reload.hs:170", "has": "readInDbConfig :: Bool -> AppState -> IO ()"}]` |  |  |  |  |  |
| Schema cache loader | funzionalità |  | PostgREST server |  | Queries the Postgres version and the system catalog, replaces the schema cache, and retries with exponential backoff capped at 32 seconds. | src/library/PostgREST/AppState/Reload.hs::retryingSchemaCacheLoad | `[{"at": "src/library/PostgREST/AppState/Reload.hs:114", "has": "querySchemaCache pgVer conf"}, {"at": "src/library/PostgREST/AppState/Reload.hs:146", "has": "32 * oneSecondInUs"}]` |  |  |  |  |  |
| Schema cache | entità |  | PostgREST server |  | In-memory description of the exposed tables, views, columns, relationships, functions, representations and media handlers. | src/library/PostgREST/SchemaCache.hs, src/library/PostgREST/Catalog/Identifiers.hs, src/library/PostgREST/Catalog/Relationship.hs, src/library/PostgREST/Catalog/Representations.hs, src/library/PostgREST/Catalog/Routine.hs, src/library/PostgREST/Catalog/Table.hs | `[{"at": "src/library/PostgREST/SchemaCache.hs:122", "has": "querySchemaCache :: PgVersion -> AppConfig"}, {"at": "src/library/PostgREST/AppState/Types.hs:30", "has": "stateSchemaCache :: IORef (Maybe SchemaCache)"}]` |  |  |  |  |  |
| Database listener | coda |  | PostgREST server |  | Dedicated LISTEN connection on db-channel that reloads the schema cache or the configuration when a NOTIFY arrives, reconnecting with backoff. | src/library/PostgREST/AppState/Reload.hs::retryingListen, src/hasql/Hasql/Notifications.hs | `[{"at": "src/library/PostgREST/AppState/Reload.hs:274", "has": "SQL.listen db $ SQL.toPgIdentifier dbChannel"}, {"at": "src/library/PostgREST/AppState/Reload.hs:302", "has": "msg == \"reload schema\""}]` |  |  |  |  |  |
| Signal handlers | funzionalità |  | PostgREST server |  | SIGINT and SIGTERM stop the server, SIGUSR1 reloads the schema cache, SIGUSR2 reloads the configuration (not on Windows). | src/library/PostgREST/Unix.hs | `[{"at": "src/library/PostgREST/Unix.hs:31", "has": "install Signals.sigUSR1 usr1"}, {"at": "src/library/PostgREST/Unix.hs:32", "has": "install Signals.sigUSR2 usr2"}]` |  |  |  |  |  |
| Connection pool | funzionalità |  | PostgREST server |  | hasql pool of db-pool connections to Postgres with acquisition timeout, maximum lifetime and idle timeout. | src/library/PostgREST/AppState/Pool.hs | `[{"at": "src/library/PostgREST/AppState/Pool.hs:36", "has": "SQL.size configDbPoolSize"}, {"at": "src/library/PostgREST/AppState/Pool.hs:47", "has": "SQL.use statePool sess"}]` |  |  |  |  |  |
| Database client library | altro |  | PostgREST |  | Internal hasql library (connection, libpq bindings, encoders, decoders, pipeline, pool, transactions) built as the cabal sub-library hasql. | src/hasql | `[{"at": "postgrest.cabal:66", "has": "library hasql"}, {"at": "postgrest.cabal:136", "has": "postgresql-libpq"}]` |  |  |  |  |  |
| Test suites | altro |  | PostgREST |  | hspec suites (spec, observability, hasql-pool, hasql-statements), doctests, pytest IO tests, memory, load and pgbench tests with their SQL fixtures. | test | `[{"at": "postgrest.cabal:294", "has": "test-suite spec"}, {"at": "nix/tools/tests.nix:116", "has": "pytest --ignore=test/io/test_big_schema.py"}]` |  |  |  |  |  |
| Nix toolbox | altro |  | PostgREST |  | Nix expressions that pin GHC and Postgres versions and provide the postgrest-* shell scripts used to build, run, test, document and release. | nix, default.nix, shell.nix, flake.nix, flake.lock | `[{"at": "default.nix:121", "has": "devCabalOptions"}, {"at": "nix/tools/cabalTools.nix:19", "has": "cabal v2-build ${devCabalOptions}"}]` |  |  |  |  |  |
| CI workflows | altro |  | PostgREST |  | GitHub Actions workflows for checks, tests across Postgres versions, builds for several platforms, documentation and releases. | .github | `[{"at": ".github/workflows/test.yaml:104", "has": "postgrest-test-spec"}, {"at": ".github/workflows/build.yaml:58", "has": "nix-build -A postgrestStatic"}]` |  |  |  |  |  |
| Documentation site | applicazione |  | PostgREST | Browser | Sphinx reference, tutorials and how-tos of PostgREST, built by the Nix docs tools and by Read the Docs. | docs, .readthedocs.yaml | `[{"at": ".readthedocs.yaml:3", "has": "configuration: docs/conf.py"}, {"at": "nix/tools/docs.nix:45", "has": "sphinx-build --color -W -a -n . -b"}]` |  |  |  |  |  |
| Database | database |  | PostgREST | Postgres | The PostgreSQL database named by db-uri: the exposed schemas, the system catalog, the role settings and the transaction settings PostgREST reads and writes through its pool. | src/library/PostgREST/AppState/Pool.hs, src/library/PostgREST/Config/Database.hs | `[{"at": "src/library/PostgREST/Config.hs:324", "has": "optString \"db-uri\""}, {"at": "src/library/PostgREST/AppState.hs:72", "has": "pool <- initPool conf observer"}, {"at": "src/library/PostgREST/Config/Database.hs:106", "has": "FROM pg_catalog.pg_db_role_setting"}]` |  |  |  |  |  |
| Exposed tables, views and functions | entità |  | Database | Database | The tables, views and functions of the schemas named in db-schemas, which PostgREST reads, writes and calls on behalf of the request role. | store:postgres/db-schemas | `[{"at": "src/library/PostgREST/Config.hs:319", "has": "parseDbSchemas \"db-schemas\" \"db-schema\""}, {"at": "src/library/PostgREST/Query.hs:65", "has": "Statements.mainWrite mrReadPlan mrMutatePlan"}]` |  |  |  |  |  |
| Postgres system catalog | entità |  | Database | Database | pg_class, pg_attribute, pg_proc, pg_type and related catalog tables from which the schema cache and the OpenAPI privileges are read. | store:postgres/pg_catalog | `[{"at": "src/library/PostgREST/SchemaCache.hs:418", "has": "JOIN pg_namespace pn ON pn.oid = p.pronamespace"}, {"at": "src/library/PostgREST/SchemaCache.hs:606", "has": "FROM pg_attribute a"}]` |  |  |  |  |  |
| In-database configuration | entità |  | Database | Database | pgrst.* settings stored with ALTER ROLE ... SET, the optional db-pre-config function and per-role settings and isolation levels. | store:postgres/pg_db_role_setting | `[{"at": "src/library/PostgREST/Config/Database.hs:106", "has": "FROM pg_catalog.pg_db_role_setting"}, {"at": "src/library/PostgREST/Config/Database.hs:139", "has": "queryRoleSettings :: PgVersion"}]` |  |  |  |  |  |
| Request transaction settings | entità |  | Database | Database | Transaction-local settings role, request.jwt.claims, request.headers, request.method, request.path and search_path visible to SQL during the request. | store:postgres/request-gucs | `[{"at": "src/library/PostgREST/Query/PreQuery.hs:52", "has": "request.jwt.claims"}, {"at": "src/library/PostgREST/Query/PreQuery.hs:55", "has": "setConfigWithConstantName (\"role\", authRole)"}]` |  |  |  |  |  |
| Pre-request function | entità |  | Database | Database | Optional database function named in db-pre-request, called at the start of each API transaction to inspect headers and claims or reject the request. | store:postgres/db-pre-request | `[{"at": "src/library/PostgREST/Query/PreQuery.hs:69", "has": "preReqQuery preRequest = \"select \" <> fromQi preRequest <> \"()\""}, {"at": "src/library/PostgREST/Config.hs:310", "has": "optString \"db-pre-request\""}]` |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser that shows the HTML documentation, served locally with live reload or published on Read the Docs. |  | `[{"at": "nix/tools/docs.nix:104", "has": "server.serve(root=f\"../.docs-build/html/{locale}\")"}]` | nix/tools/docs.nix:104, nix/tools/docs.nix:111 |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL (versions 14 to 19 and OrioleDB in the Nix toolbox) holding the exposed schema, the roles and the in-database configuration. |  | `[{"at": "src/library/PostgREST/Config.hs:324", "has": "fromMaybe \"postgresql://\" <$> optString \"db-uri\""}]` | src/library/PostgREST/Config.hs:324, src/library/PostgREST/AppState/Pool.hs:34, default.nix:70 | postgresql | provider | the user's database whose schema becomes the API and which runs every request | libpq connections over TCP or a Unix socket from db-uri or PG* variables, through the internal hasql pool and a LISTEN connection |
| Prometheus | servizio o API | external |  |  | Monitoring system that scrapes the metrics exported by the admin server. |  | `[{"at": "src/library/PostgREST/Admin.hs:67", "has": "Content-Type is required for prome"}]` | src/library/PostgREST/Admin.hs:65, postgrest.cabal:249 | prometheus | provider | metrics scraper | HTTP scrape of GET /metrics on the admin server in the Prometheus text format |
| Github Actions | servizio o API | external |  |  | Runs the check, test, build, docs and release workflows on pushes, pull requests and tags. |  | `[{"at": ".github/actions/setup-nix/action.yaml:27", "has": "nix-env -f default.nix -iA $TOOLS"}]` | .github/workflows/ci.yaml:14, .github/actions/setup-nix/action.yaml:27 | github.actions | piattaforma di integrazione | continuous integration and release runner | workflows in .github/workflows that install the Nix tools and run them |
| GitHub | servizio o API | external |  |  | Hosts the repository and the release archives of each version. |  | `[{"at": ".github/workflows/release.yaml:112", "has": "gh release create \"${GITHUB_REF_NAME}\""}]` | .github/workflows/release.yaml:112 | github | piattaforma di integrazione | source repository and release host | gh CLI in the release workflow |
| Docker Hub | servizio o API | external |  |  | Receives the multi-architecture postgrest images and the Docker Hub description. |  | `[{"at": ".github/workflows/release.yaml:150", "has": "docker push \"$DOCKER_REPO/postgrest:${GITHUB_REF_NAME}-linux-arm64\""}]` | .github/workflows/release.yaml:150 | docker-hub | provider | container image registry | docker login and docker push from the release workflow |
| GitHub Container Registry | servizio o API | external |  |  | Receives the same multi-architecture images under ghcr.io. |  | `[{"at": ".github/workflows/release.yaml:205", "has": "registry: ghcr.io"}]` | .github/workflows/release.yaml:205 |  | provider | container image registry | docker login to ghcr.io and docker push from the release workflow |
| Codecov | servizio o API | external |  |  | Receives the HPC coverage report of the test run. |  | `[{"at": ".github/workflows/test.yaml:63", "has": "codecov/codecov-action"}]` | .github/workflows/test.yaml:63 | codecov | provider | code coverage reporting | codecov-action upload of coverage/codecov.json |
| Cachix | servizio o API | external |  |  | Binary cache that serves and stores built Nix store paths. |  | `[{"at": "nix/tools/devTools.nix:63", "has": "cachix push postgrest"}]` | .github/actions/setup-nix/action.yaml:19, nix/tools/devTools.nix:63, flake.nix:11 |  | provider | Nix binary cache | cachix-action in CI and cachix push from the developer tools, cache name postgrest |
| Read The Docs | servizio o API | external |  |  | Builds and hosts the documentation site. |  | `[{"at": ".readthedocs.yaml:6", "has": "requirements: docs/requirements.txt"}]` | .readthedocs.yaml:3, .readthedocs.yaml:6 | readthedocs | provider | documentation hosting | builds docs/conf.py with docs/requirements.txt from .readthedocs.yaml |
| Hackage | servizio o API | external |  |  | Package index from which cabal resolves the Haskell dependencies outside Nix. |  | `[{"at": "nix/tools/cabalTools.nix:41", "has": "Update cabal's package list from hackage.haskell.org"}]` | nix/tools/cabalTools.nix:41, nix/tools/cabalTools.nix:45 |  | provider | Haskell package index | cabal v2-update and dependency downloads |
| Configuration file | filesystem | external |  |  | Optional configurator-pg file given as the only positional argument, read at start and on configuration reload. |  | `[{"at": "src/library/PostgREST/CLI.hs:135", "has": "Path to configuration file"}]` | src/library/PostgREST/CLI.hs:133, src/library/PostgREST/Config.hs:273 |  |  |  |  |
| Secret and URI files | filesystem | external |  |  | Files named with @ in jwt-secret or db-uri, whose content replaces the setting. |  | `[{"at": "src/library/PostgREST/Config.hs:554", "has": "T.stripPrefix \"@\""}]` | src/library/PostgREST/Config.hs:554, src/library/PostgREST/Config.hs:603 |  |  |  |  |
| Unix domain sockets | filesystem | external |  |  | Socket files bound for the API and admin servers when server-unix-socket or admin-server-unix-socket is set. |  | `[{"at": "src/library/PostgREST/Unix.hs:58", "has": "createAndBindDomainSocket :: String -> FileMode -> IO NS.Socket"}]` | src/library/PostgREST/Unix.hs:58, src/library/PostgREST/Config.hs:347 |  |  |  |  |

## 4. Flows

### Table and view read

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | API client, API server, Request parser, Table and view endpoints, Query planner, Schema cache, SQL query builder, Transaction runner, Connection pool, Postgres, Exposed tables, views and functions, Response encoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API server | GET or HEAD /{relation} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Response encoder | rows returned in the negotiated media type with Content-Range |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API server | GET or HEAD /{relation} with filters, select and order in the query string | chiama | src/library/PostgREST/App.hs:124 | Warp.runSettingsSocket appServerSettings mainSocket app |
| 2 | API server | Request parser | WAI request and body | chiama | src/library/PostgREST/App.hs:235 | ApiRequest.userApi |
| 3 | Request parser | Table and view endpoints | relation name from the single path segment and the read action | chiama | src/library/PostgREST/ApiRequest.hs:197 | (ResourceRelation rel, "GET") -> Right . ActDb $ ActRelationRead (qi rel) False |
| 4 | Table and view endpoints | Query planner | relation read action and request values | chiama | src/library/PostgREST/App.hs:236 | Plan.actionPlan iAction conf apiReq sCache |
| 5 | Schema cache | Query planner | tables, columns and relationships for embedding | legge | src/library/PostgREST/App.hs:236 | Plan.actionPlan iAction conf apiReq sCache |
| 6 | Query planner | SQL query builder | wrapped read plan and count preference | chiama | src/library/PostgREST/Query.hs:61 | Statements.mainRead wrReadPlan countQuery preferCount |
| 7 | SQL query builder | Transaction runner | transaction variables and main read statement | chiama | src/library/PostgREST/App.hs:250 | MainTx.mainTx mainQ conf authResult apiReq plan sCache |
| 8 | Transaction runner | Connection pool | database session for the request | chiama | src/library/PostgREST/App.hs:257 | AppState.usePool appState dbSession |
| 9 | Connection pool | Postgres | SQL statements over a pooled libpq connection | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |
| 10 | Exposed tables, views and functions | Transaction runner | selected rows aggregated as JSON and the total count | legge | src/library/PostgREST/Query.hs:61 | Statements.mainRead wrReadPlan |
| 11 | Transaction runner | Response encoder | query result | chiama | src/library/PostgREST/App.hs:268 | Response.actionResponse txResult |

### Row insert, update, upsert and delete

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | API client, API server, Request parser, Table and view endpoints, Query planner, Schema cache, SQL query builder, Transaction runner, Connection pool, Postgres, Exposed tables, views and functions, Response encoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API server | POST, PUT, PATCH or DELETE /{relation} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Exposed tables, views and functions | rows written unless db-tx-end or Prefer asks for a rollback |
| shown value | Response encoder | 201, 200 or 204 with Location or the representation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API server | POST, PUT, PATCH or DELETE /{relation} with a JSON, CSV or form body | chiama | src/library/PostgREST/App.hs:124 | Warp.runSettingsSocket appServerSettings mainSocket app |
| 2 | API server | Request parser | WAI request, Prefer header and payload | chiama | src/library/PostgREST/App.hs:235 | ApiRequest.userApi |
| 3 | Request parser | Table and view endpoints | mutation action: create, single upsert, update or delete | chiama | src/library/PostgREST/ApiRequest.hs:199 | MutationSingleUpsert |
| 4 | Table and view endpoints | Query planner | mutation action and parsed payload | chiama | src/library/PostgREST/App.hs:236 | Plan.actionPlan iAction conf apiReq sCache |
| 5 | Schema cache | Query planner | columns, primary keys and defaults of the relation | legge | src/library/PostgREST/App.hs:236 | Plan.actionPlan iAction conf apiReq sCache |
| 6 | Query planner | SQL query builder | mutate plan and the read plan of the returned representation | chiama | src/library/PostgREST/Query.hs:65 | Statements.mainWrite mrReadPlan mrMutatePlan |
| 7 | SQL query builder | Transaction runner | transaction variables and main write statement | chiama | src/library/PostgREST/App.hs:250 | MainTx.mainTx mainQ conf authResult apiReq plan sCache |
| 8 | Transaction runner | Connection pool | database session for the request | chiama | src/library/PostgREST/App.hs:257 | AppState.usePool appState dbSession |
| 9 | Connection pool | Postgres | INSERT, UPDATE or DELETE over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |
| 10 | Transaction runner | Exposed tables, views and functions | inserted, upserted, updated or deleted rows | scrive | src/library/PostgREST/Query.hs:65 | Statements.mainWrite mrReadPlan mrMutatePlan (payRaw <$> vPayload requestValues) |
| 11 | Transaction runner | Response encoder | affected row count and optional representation | chiama | src/library/PostgREST/App.hs:268 | Response.actionResponse txResult |

### Database function call

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | API client, API server, Request parser, Function endpoints, Query planner, Schema cache, SQL query builder, Transaction runner, Connection pool, Postgres, Exposed tables, views and functions, Response encoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API server | GET, HEAD or POST /rpc/{function} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Response encoder | function result as JSON or the negotiated media type |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API server | GET or POST /rpc/{function} with arguments in the query string or the body | chiama | src/library/PostgREST/App.hs:124 | Warp.runSettingsSocket appServerSettings mainSocket app |
| 2 | API server | Request parser | WAI request and payload | chiama | src/library/PostgREST/App.hs:235 | ApiRequest.userApi |
| 3 | Request parser | Function endpoints | function name from /rpc/{function} and the invoke method | chiama | src/library/PostgREST/ApiRequest.hs:185 | ["rpc", pName] -> Right $ ResourceRoutine pName |
| 4 | Function endpoints | Query planner | routine action and arguments | chiama | src/library/PostgREST/App.hs:236 | Plan.actionPlan iAction conf apiReq sCache |
| 5 | Schema cache | Query planner | routine signatures, overloads and return types | legge | src/library/PostgREST/App.hs:236 | Plan.actionPlan iAction conf apiReq sCache |
| 6 | Query planner | SQL query builder | call plan with direct or JSON arguments | chiama | src/library/PostgREST/Query.hs:71 | Statements.mainCall crProc crCallPlan args |
| 7 | SQL query builder | Transaction runner | transaction variables and the function call statement | chiama | src/library/PostgREST/App.hs:250 | MainTx.mainTx mainQ conf authResult apiReq plan sCache |
| 8 | Transaction runner | Connection pool | database session for the request | chiama | src/library/PostgREST/App.hs:257 | AppState.usePool appState dbSession |
| 9 | Connection pool | Postgres | function call over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |
| 10 | Transaction runner | Exposed tables, views and functions | invocation of the database function | chiama | src/library/PostgREST/Query.hs:71 | Statements.mainCall crProc |
| 11 | Transaction runner | Response encoder | function result | chiama | src/library/PostgREST/App.hs:268 | Response.actionResponse txResult |

### OpenAPI description

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | API client, API server, Request parser, Root and OpenAPI endpoint, SQL query builder, Transaction runner, Connection pool, Postgres, Postgres system catalog, Response encoder, Schema cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API server | GET or HEAD / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Response encoder | Swagger 2.0 document with the application/openapi+json content type |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API server | GET / with Accept application/openapi+json or application/json | chiama | src/library/PostgREST/App.hs:124 | Warp.runSettingsSocket appServerSettings mainSocket app |
| 2 | API server | Request parser | WAI request for the empty path | chiama | src/library/PostgREST/App.hs:235 | ApiRequest.userApi |
| 3 | Request parser | Root and OpenAPI endpoint | schema resource unless openapi-mode is disabled or db-root-spec is set | chiama | src/library/PostgREST/ApiRequest.hs:183 | Right ResourceSchema |
| 4 | Root and OpenAPI endpoint | SQL query builder | inspect plan of the exposed schema | chiama | src/library/PostgREST/Query.hs:73 | CatalogQuery.accessibleTables tSchema |
| 5 | SQL query builder | Transaction runner | accessible tables, functions and schema description queries | chiama | src/library/PostgREST/App.hs:250 | MainTx.mainTx mainQ conf authResult apiReq plan sCache |
| 6 | Transaction runner | Connection pool | catalog queries chosen by openapi-mode | chiama | src/library/PostgREST/App.hs:257 | AppState.usePool appState dbSession |
| 7 | Connection pool | Postgres | catalog queries over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |
| 8 | Postgres system catalog | Transaction runner | tables and functions the request role may access | legge | src/library/PostgREST/Query.hs:73 | CatalogQuery.accessibleFuncs pgVer tSchema |
| 9 | Transaction runner | Response encoder | accessible objects and schema description | chiama | src/library/PostgREST/App.hs:268 | Response.actionResponse txResult |
| 10 | Schema cache | Response encoder | columns, relationships and routine parameters | legge | src/library/PostgREST/Response.hs:214 | OpenAPI.encode versions conf sCache |
| 11 | Response encoder | Root and OpenAPI endpoint | schema cache and accessible objects to encode | chiama | src/library/PostgREST/Response.hs:214 | OpenAPI.encode versions conf sCache x y z |

### JWT authentication and role switch

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | API client, API server, JWT authentication, JWT cache, Configuration loader, SQL query builder, Transaction runner, Request transaction settings, Connection pool, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API server | any API request with an Authorization Bearer header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Request transaction settings | the transaction runs as the role named in the token |
| shown value | JWT authentication | 401 with a PGRST30x error for an invalid, expired or wrong-audience token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API server | Authorization: Bearer JWT | chiama | src/library/PostgREST/ApiRequest.hs:175 | lookup hAuthorization (requestHeaders req) |
| 2 | API server | JWT authentication | bearer token of the request | chiama | src/library/PostgREST/App.hs:177 | Auth.getAuthResult appState |
| 3 | JWT authentication | JWT cache | token to decode or find among cached claims | chiama | src/library/PostgREST/Auth.hs:29 | lookupJwtCache (getJwtCacheState appState) token |
| 4 | Configuration loader | JWT authentication | jwt-secret or JWKS, jwt-aud and jwt-role-claim-key | legge | src/library/PostgREST/Auth.hs:26 | conf <- liftIO $ getConfig appState |
| 5 | JWT authentication | SQL query builder | role and claims of the validated token | usa | src/library/PostgREST/Query.hs:56 | PreQuery.txVarQuery plan conf authRes |
| 6 | SQL query builder | Transaction runner | set_config of role and request.jwt.claims | chiama | src/library/PostgREST/Query/PreQuery.hs:55 | setConfigWithConstantName ("role", authRole) |
| 7 | Transaction runner | Request transaction settings | role, request.jwt.claims, request.headers and search_path | scrive | src/library/PostgREST/MainTx.hs:235 | runStatement (dynStmt mqTxVars HD.noResult) |
| 8 | Transaction runner | Connection pool | database session for the request | chiama | src/library/PostgREST/App.hs:257 | AppState.usePool appState dbSession |
| 9 | Connection pool | Postgres | SET LOCAL statements over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |

### Anonymous role access

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, API server, JWT authentication, Configuration loader, SQL query builder, Transaction runner, Request transaction settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API server | any API request without a token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Request transaction settings | the transaction runs as db-anon-role |
| shown value | JWT authentication | JWT required error when db-anon-role is not set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API server | request without an Authorization header | chiama | src/library/PostgREST/App.hs:124 | Warp.runSettingsSocket appServerSettings mainSocket app |
| 2 | API server | JWT authentication | absent token | chiama | src/library/PostgREST/App.hs:178 | ApiRequest.userBearerAuth req |
| 3 | Configuration loader | JWT authentication | db-anon-role | legge | src/library/PostgREST/Auth/Jwt.hs:121 | configDbAnonRole |
| 4 | JWT authentication | SQL query builder | anonymous role and empty claims | usa | src/library/PostgREST/Query.hs:56 | PreQuery.txVarQuery plan conf authRes |
| 5 | SQL query builder | Transaction runner | set_config of the anonymous role | chiama | src/library/PostgREST/Query/PreQuery.hs:55 | setConfigWithConstantName ("role", authRole) |
| 6 | Transaction runner | Request transaction settings | role set to db-anon-role | scrive | src/library/PostgREST/MainTx.hs:235 | runStatement (dynStmt mqTxVars HD.noResult) |

### Pre-request hook

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | API server, SQL query builder, Transaction runner, Pre-request function, Request transaction settings, Connection pool, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API server | every API request when db-pre-request is set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Pre-request function | the function may raise to reject the request or set response headers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API server | SQL query builder | configured db-pre-request function name | chiama | src/library/PostgREST/App.hs:249 | configDbPreRequest |
| 2 | SQL query builder | Transaction runner | select of the pre-request function | chiama | src/library/PostgREST/Query/PreQuery.hs:69 | fromQi preRequest |
| 3 | Transaction runner | Pre-request function | call after the transaction variables and before the main statement | chiama | src/library/PostgREST/MainTx.hs:236 | traverse_ (\q -> runStatement $ dynStmt q HD.noResult) mqPreReq |
| 4 | Request transaction settings | Pre-request function | request.headers and request.jwt.claims | legge | src/library/PostgREST/Query/PreQuery.hs:50 | setConfigWithConstantNameJSON "request.headers" vHeaders |
| 5 | Transaction runner | Connection pool | database session for the request | chiama | src/library/PostgREST/App.hs:257 | AppState.usePool appState dbSession |
| 6 | Connection pool | Postgres | pre-request call over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |

### CORS preflight

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | API client, API server, CORS middleware, Configuration loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API server | OPTIONS on any path with an Origin header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | API client | preflight answered with the allowed methods and headers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API server | OPTIONS request with Origin and Access-Control-Request headers | chiama | src/library/PostgREST/App.hs:124 | Warp.runSettingsSocket appServerSettings mainSocket app |
| 2 | API server | CORS middleware | every request before authentication | chiama | src/library/PostgREST/App.hs:161 | . Cors.middleware appState |
| 3 | Configuration loader | CORS middleware | server-cors-allowed-origins | legge | src/library/PostgREST/Cors.hs:21 | configServerCorsAllowedOrigins conf |
| 4 | CORS middleware | API client | Access-Control-Allow headers for the request origin | trasferisce | src/library/PostgREST/Cors.hs:25 | lookup "origin" headers |

### Server startup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Operator, Command-line options, Configuration loader, Configuration file, Secret and URI files, PostgREST server, Signal handlers, Admin server, Database listener, Schema cache loader, API server, Unix domain sockets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line options | postgrest [FILENAME] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API server | listening on port 3000 by default |
| state change | Admin server | listening when admin-server-port or admin-server-unix-socket is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line options | postgrest with an optional configuration file path | attiva | src/library/PostgREST/CLI.hs:133 | O.strArgument |
| 2 | Command-line options | Configuration loader | configuration file path | chiama | src/library/PostgREST/CLI.hs:34 | Config.readAppConfig mempty cliPath Nothing mempty mempty |
| 3 | Configuration file | Configuration loader | configuration keys | legge | src/library/PostgREST/Config.hs:273 | loadConfig = try . C.load |
| 4 | Secret and URI files | Configuration loader | JWT secret and database URI given as @file | legge | src/library/PostgREST/Config.hs:280 | readSecretFile |
| 5 | Command-line options | PostgREST server | run command with the loaded configuration | attiva | src/library/PostgREST/CLI.hs:61 | CmdRun -> App.run appState mainThreadIdRef |
| 6 | PostgREST server | Signal handlers | handlers for SIGINT, SIGTERM, SIGUSR1 and SIGUSR2 | attiva | src/library/PostgREST/App.hs:98 | Unix.installSignalHandlers observer closeSockets |
| 7 | PostgREST server | Admin server | admin socket when an admin port or socket is configured | attiva | src/library/PostgREST/App.hs:100 | Admin.runAdmin appState adminSocket |
| 8 | PostgREST server | Database listener | listener thread on db-channel | attiva | src/library/PostgREST/App.hs:102 | runListener appState |
| 9 | PostgREST server | Schema cache loader | first schema cache load | attiva | src/library/PostgREST/App.hs:106 | AppState.schemaCacheLoader appState |
| 10 | PostgREST server | API server | main socket bound to server-host and server-port | attiva | src/library/PostgREST/App.hs:112 | bracket (initServerSocket conf) NS.close |
| 11 | API server | Unix domain sockets | socket file when server-unix-socket is set | scrive | src/library/PostgREST/App.hs:326 | initServerSocket AppConfig{..} |

### Schema cache load at startup

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico, dati |
| nodes | PostgREST server, Schema cache loader, Configuration loader, Connection pool, Postgres, Postgres system catalog, Schema cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | PostgREST server | postgrest start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Schema cache | schema cache loaded and API requests unblocked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PostgREST server | Schema cache loader | load request at start | attiva | src/library/PostgREST/App.hs:106 | AppState.schemaCacheLoader appState |
| 2 | Schema cache loader | Configuration loader | in-database configuration read when db-config is on | chiama | src/library/PostgREST/AppState/Reload.hs:107 | when configDbConfig $ readInDbConfig False appState |
| 3 | Schema cache loader | Connection pool | server version query and catalog queries in a read-only transaction | chiama | src/library/PostgREST/AppState/Reload.hs:114 | usePool appState (SQL.transactionNoRetry SQL.ReadCommitted SQL.Read $ querySchemaCache pgVer conf) |
| 4 | Connection pool | Postgres | catalog queries over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |
| 5 | Postgres system catalog | Schema cache loader | tables, views, columns, relationships, routines and media handlers | legge | src/library/PostgREST/SchemaCache.hs:126 | tabs <- sqlTimedStmt gucTbls conf |
| 6 | Schema cache loader | Schema cache | new schema cache | scrive | src/library/PostgREST/AppState/Reload.hs:127 | putSchemaCache appState $ Just sCache |

### Schema cache reload on NOTIFY

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo, tecnico |
| nodes | Database administrator, Postgres, Database listener, Schema cache loader, Connection pool, Postgres system catalog, Schema cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Database listener | NOTIFY on db-channel with 'reload schema' |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Schema cache | new tables, columns and functions become API paths |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database administrator | Postgres | NOTIFY pgrst, 'reload schema' after a schema change | attiva | docs/references/listener.rst:12 | NOTIFY pgrst, 'reload schema' |
| 2 | Postgres | Database listener | notification on the db-channel channel | trasferisce | src/library/PostgREST/AppState/Reload.hs:290 | SQL.waitForNotifications handleNotification db |
| 3 | Database listener | Schema cache loader | reload schema message or an empty payload | attiva | src/library/PostgREST/AppState/Reload.hs:302 | cacheReloader |
| 4 | Schema cache loader | Connection pool | catalog queries in a read-only transaction | chiama | src/library/PostgREST/AppState/Reload.hs:114 | querySchemaCache pgVer conf |
| 5 | Connection pool | Postgres | catalog queries over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |
| 6 | Postgres system catalog | Schema cache loader | current tables, relationships and routines | legge | src/library/PostgREST/SchemaCache.hs:126 | tabs <- sqlTimedStmt gucTbls conf |
| 7 | Schema cache loader | Schema cache | replaced schema cache | scrive | src/library/PostgREST/AppState/Reload.hs:127 | putSchemaCache appState $ Just sCache |

### Schema cache reload on SIGUSR1

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Operator, Signal handlers, Schema cache loader, Connection pool, Postgres, Postgres system catalog, Schema cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Signal handlers | SIGUSR1 sent to the postgrest process |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Schema cache | schema cache reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Signal handlers | SIGUSR1 | attiva | src/library/PostgREST/Unix.hs:31 | install Signals.sigUSR1 usr1 |
| 2 | Signal handlers | Schema cache loader | debounced reload request | attiva | src/library/PostgREST/App.hs:98 | (AppState.schemaCacheLoader appState) |
| 3 | Schema cache loader | Connection pool | catalog queries in a read-only transaction | chiama | src/library/PostgREST/AppState/Reload.hs:114 | querySchemaCache pgVer conf |
| 4 | Connection pool | Postgres | catalog queries over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |
| 5 | Postgres system catalog | Schema cache loader | current tables, relationships and routines | legge | src/library/PostgREST/SchemaCache.hs:126 | tabs <- sqlTimedStmt gucTbls conf |
| 6 | Schema cache loader | Schema cache | replaced schema cache | scrive | src/library/PostgREST/AppState/Reload.hs:127 | putSchemaCache appState $ Just sCache |

### Configuration reload

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo, tecnico |
| nodes | Database administrator, Operator, Postgres, Database listener, Signal handlers, Configuration loader, Connection pool, In-database configuration, Configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Database listener | NOTIFY on db-channel with 'reload config' |
| evento del sistema operativo | Signal handlers | SIGUSR2 sent to the postgrest process |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration loader | AppConfig replaced and the JWT cache and listener updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database administrator | Postgres | NOTIFY pgrst, 'reload config' after ALTER ROLE ... SET pgrst.* | attiva | docs/references/configuration.rst:142 | NOTIFY pgrst, 'reload config' |
| 2 | Postgres | Database listener | notification on the db-channel channel | trasferisce | src/library/PostgREST/AppState/Reload.hs:290 | SQL.waitForNotifications handleNotification db |
| 3 | Database listener | Configuration loader | reload config message | attiva | src/library/PostgREST/AppState/Reload.hs:303 | readInDbConfig False appState |
| 4 | Operator | Signal handlers | SIGUSR2 | attiva | src/library/PostgREST/Unix.hs:32 | install Signals.sigUSR2 usr2 |
| 5 | Signal handlers | Configuration loader | configuration reload request | attiva | src/library/PostgREST/App.hs:98 | (AppState.readInDbConfig False appState) |
| 6 | Configuration loader | Connection pool | query of the in-database settings and role settings | chiama | src/library/PostgREST/AppState/Reload.hs:176 | queryDbSettings (quoteQi <$> configDbPreConfig oldConf) |
| 7 | In-database configuration | Configuration loader | pgrst.* role settings and db-pre-config results | legge | src/library/PostgREST/Config/Database.hs:106 | FROM pg_catalog.pg_db_role_setting |
| 8 | Configuration file | Configuration loader | configuration keys read again | legge | src/library/PostgREST/AppState/Reload.hs:194 | readAppConfig dbSettings (configFilePath oldConf) |

### Liveness and readiness probes

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Admin server, PostgREST server, Schema cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin server | GET /live and GET /ready |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Admin server | 200 when ready, 503 while the schema cache is pending, 500 otherwise |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Admin server | GET /live or GET /ready | chiama | src/library/PostgREST/Admin.hs:50 | ["live"] -> |
| 2 | PostgREST server | Admin server | whether the main socket and thread are alive | legge | src/library/PostgREST/Admin.hs:47 | isMainAppLive <- checkMainAppLive |
| 3 | Schema cache | Admin server | loaded or pending state of the schema cache | legge | src/library/PostgREST/Admin.hs:54 | isLoaded <- AppState.isLoaded appState |

### Readiness check from the command line

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Command-line options, Readiness client, Configuration loader, Admin server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line options | postgrest --ready |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Readiness client | OK printed and exit 0, or an error and exit 1 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line options | postgrest --ready | attiva | src/library/PostgREST/CLI.hs:149 | O.long "ready" |
| 2 | Command-line options | Readiness client | client command with the loaded configuration | chiama | src/library/PostgREST/CLI.hs:41 | Client.ready conf |
| 3 | Configuration loader | Readiness client | admin-server-host and admin-server-port | legge | src/library/PostgREST/Client.hs:33 | configAdminServerHost, configAdminServerPort |
| 4 | Readiness client | Admin server | GET http://host:port/ready | chiama | src/library/PostgREST/Client.hs:37 | HC.httpLbs req client |

### Metrics scraping

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Prometheus, Admin server, Metrics, PostgREST server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin server | GET /metrics |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Admin server | metrics in the Prometheus text format |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Admin server | GET /metrics | chiama | src/library/PostgREST/Admin.hs:65 | ["metrics"] -> do |
| 2 | Admin server | Metrics | export of all registered samples | chiama | src/library/PostgREST/Admin.hs:66 | mets <- metricsToText |
| 3 | PostgREST server | Metrics | pool, schema cache and JWT cache observations | scrive | src/library/PostgREST/AppState.hs:67 | Metrics.observationMetrics metricsState |

### Schema cache inspection and dump

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo, dati |
| nodes | Operator, Admin server, Schema cache, Command-line options, Connection pool, Postgres, Postgres system catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin server | GET /schema_cache |
| comando | Command-line options | postgrest --dump-schema |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Command-line options | schema cache JSON printed on stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Admin server | GET /schema_cache | chiama | src/library/PostgREST/Admin.hs:62 | ["schema_cache"] -> do |
| 2 | Schema cache | Admin server | schema cache encoded as JSON | legge | src/library/PostgREST/Admin.hs:64 | maybe mempty JSON.encode sCache |
| 3 | Operator | Command-line options | postgrest --dump-schema | attiva | src/library/PostgREST/CLI.hs:144 | O.long "dump-schema" |
| 4 | Command-line options | Connection pool | schema cache queries in a read-only transaction | chiama | src/library/PostgREST/CLI.hs:70 | querySchemaCache pgVer conf |
| 5 | Connection pool | Postgres | catalog queries over libpq | chiama | src/library/PostgREST/AppState/Pool.hs:47 | SQL.use statePool sess |
| 6 | Postgres system catalog | Command-line options | tables, relationships and routines | legge | src/library/PostgREST/CLI.hs:79 | Right (sCache, _) -> return $ JSON.encode sCache |

### Configuration dump

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Operator, Command-line options, Configuration loader, Configuration file, In-database configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line options | postgrest --dump-config |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Command-line options | configuration printed on stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line options | postgrest --dump-config | attiva | src/library/PostgREST/CLI.hs:139 | O.long "dump-config" |
| 2 | Configuration file | Configuration loader | configuration keys | legge | src/library/PostgREST/Config.hs:273 | loadConfig = try . C.load |
| 3 | Command-line options | Configuration loader | in-database configuration read when db-config is on | chiama | src/library/PostgREST/CLI.hs:56 | when configDbConfig $ AppState.readInDbConfig True appState |
| 4 | In-database configuration | Configuration loader | pgrst.* role settings | legge | src/library/PostgREST/Config/Database.hs:106 | FROM pg_catalog.pg_db_role_setting |
| 5 | Configuration loader | Command-line options | resolved configuration as text | trasferisce | src/library/PostgREST/CLI.hs:57 | putStr . Config.toText =<< AppState.getConfig appState |

### Test suites against each Postgres version

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Cachix, Nix toolbox, Hackage, Postgres, Test suites, API server, PostgREST server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request on main or a release branch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Github Actions | test results for pg-14 to pg-18 and OrioleDB |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Nix toolbox | postgrest-with-pg-XX postgrest-test-* tools for each matrix version | chiama | .github/workflows/test.yaml:104 | postgrest-with-${{ matrix.pgVersion }} postgrest-test-spec |
| 2 | Cachix | Nix toolbox | prebuilt Nix store paths | trasferisce | .github/actions/setup-nix/action.yaml:19 | cachix/cachix-action |
| 3 | Nix toolbox | Hackage | cabal v2-update of the package list | chiama | nix/tools/cabalTools.nix:45 | cabal v2-update |
| 4 | Nix toolbox | Postgres | temporary cluster on a Unix socket loaded with SQL fixtures | attiva | nix/tools/withTools.nix:100 | pg_ctl -l "$tmpdir/db.log" -w start |
| 5 | Nix toolbox | Test suites | cabal v2-run test:spec, test:observability, test:hasql-* and pytest | chiama | nix/tools/tests.nix:33 | test:spec |
| 6 | Test suites | API server | hspec-wai requests against the application | chiama | test/spec/Main.hs:99 | return ((), postgrest appState) |
| 7 | Test suites | PostgREST server | IO tests start the postgrest binary with PGRST_ variables | attiva | test/io/postgrest.py:136 | command = [POSTGREST_BIN] |

### Coverage report upload

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Nix toolbox, Test suites, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Codecov | coverage report uploaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Nix toolbox | postgrest-coverage | chiama | .github/workflows/test.yaml:61 | run: postgrest-coverage |
| 2 | Nix toolbox | Test suites | IO and spec suites run with HPC tix files | chiama | nix/tools/tests.nix:197 | HPCTIXFILE="$tmpdir"/io.tix |
| 3 | Github Actions | Codecov | coverage/codecov.json | trasferisce | .github/workflows/test.yaml:65 | files: ./coverage/codecov.json |

### Static binary and Docker image build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Nix toolbox, PostgREST server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to main or a v* tag, or a release workflow call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Actions | binaries and Docker images stored as workflow artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Nix toolbox | nix-build of the static executable and its tests | chiama | .github/workflows/build.yaml:58 | nix-build -A postgrestStatic -A postgrestStatic.tests |
| 2 | Nix toolbox | PostgREST server | static executable built from postgrest.cabal | usa | nix/static.nix:55 | postgrestStatic = makeExecutableStatic |
| 3 | Github Actions | PostgREST server | stack build of the executable on FreeBSD, macOS and Windows | chiama | .github/workflows/build.yaml:172 | stack build --lock-file error-on-write --local-bin-path result --copy-bins |
| 4 | Nix toolbox | Github Actions | Docker image tarball with /bin/postgrest | trasferisce | .github/workflows/build.yaml:67 | nix-build -A docker.image |

### Release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push of a v* or devel tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | GitHub release created or the devel prerelease replaced |
| state change | Docker Hub | tagged and latest images published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push of a v* or devel tag | attiva | .github/workflows/release.yaml:7 | - v* |
| 2 | GitHub | Github Actions | tag push event | attiva | .github/workflows/release.yaml:4 | push: |
| 3 | Github Actions | GitHub | release archives for Linux, macOS, FreeBSD and Windows with the CHANGELOG extract | trasferisce | .github/workflows/release.yaml:112 | gh release create "${GITHUB_REF_NAME}" |
| 4 | Github Actions | Docker Hub | arm64 and amd64 images and the manifest | trasferisce | .github/workflows/release.yaml:150 | docker push "$DOCKER_REPO/postgrest:${GITHUB_REF_NAME}-linux-arm64" |
| 5 | Github Actions | GitHub Container Registry | arm64 and amd64 images and the manifest | trasferisce | .github/workflows/release.yaml:212 | docker push "ghcr.io/${GITHUB_REPOSITORY,,}:${GITHUB_REF_NAME}-linux-arm64" |

### Documentation build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Nix toolbox, Documentation site, Read The Docs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request touching docs/ or nix/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Read The Docs | documentation site rebuilt |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Nix toolbox | postgrest-docs-build | chiama | .github/workflows/docs.yaml:41 | run: postgrest-docs-build |
| 2 | Nix toolbox | Documentation site | sphinx-build of the HTML pages with warnings as errors | chiama | nix/tools/docs.nix:45 | sphinx-build --color -W -a -n . -b |
| 3 | Documentation site | Read The Docs | docs/conf.py and docs/requirements.txt | legge | .readthedocs.yaml:3 | configuration: docs/conf.py |

### Nix binary cache push

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Nix toolbox, Cachix |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Nix toolbox | postgrest-push-cachix |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cachix | store paths available to CI and other developers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Nix toolbox | postgrest-push-cachix | attiva | nix/tools/devTools.nix:49 | postgrest-push-cachix |
| 2 | Nix toolbox | Cachix | build artifacts of the project | trasferisce | nix/tools/devTools.nix:63 | cachix push postgrest |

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
| cabal-package | . | postgrest.cabal |
| stack-project | . | stack.yaml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | build | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| postgrest | . | cabal | postgrest.cabal | cabal.project.freeze | haskell, sql, python, nix, shell, yaml | `[{"tool": "ghc", "version": "9.10.3", "declared_in": "postgrest.cabal"}, {"tool": "ghc", "version": "9.10.3", "declared_in": "stack.yaml"}, {"tool": "ghc", "version": "ghc9123", "declared_in": "default.nix"}, {"tool": "ghc", "version": "9.10.3", "declared_in": ".github/workflows/build.yaml"}, {"tool": "ghc", "version": "9.12.3", "declared_in": ".github/workflows/build.yaml"}]` | haskell, ghc, cabal, stack, nix, warp, wai, wai-cors, hasql, postgresql-libpq, jose-jwt-botan, botan, swagger2, prometheus-client, http-client, configurator-pg, optparse-applicative, hspec, hspec-wai, doctest-parallel, quickcheck, pytest, syrupy, nginx, postgresql, orioledb, vegeta, hpc, weeder, treefmt, docker, github-actions, cachix | `{"command": "cabal v2-build ${devCabalOptions}", "declared_in": "nix/tools/cabalTools.nix:19"}` | `{"command": "cabal v2-run ${devCabalOptions} --verbose=0 -- postgrest", "declared_in": "nix/tools/cabalTools.nix:75", "port": 3000}` | `{"command": "cabal v2-run ${devCabalOptions} test:spec", "declared_in": "nix/tools/tests.nix:33", "runner": "hspec", "source": "project"}` |
| hsie | nix/hsie | nix | nix/hsie/default.nix | flake.lock | haskell, nix |  | haskell, ghc, ghc-exactprint, optparse-applicative, aeson, cassava, dot, nix | `{"command": "ghc -O -Werror -Wall -package ghc Main.hs -o Main", "declared_in": "nix/hsie/default.nix:22"}` |  |  |
| postgrest-docs | docs | pip | docs/requirements.txt |  | restructuredtext, python | `[{"tool": "python", "version": "3.12", "declared_in": ".readthedocs.yaml"}]` | sphinx, sphinx-rtd-theme, sphinx-rtd-dark-mode, sphinx-tabs, sphinx-copybutton, sphinxext-opengraph, sphinx-intl, plantuml, read-the-docs | `{"command": "sphinx-build --color -W -a -n . -b html ../.docs-build/html/default", "declared_in": "nix/tools/docs.nix:45"}` | `{"command": "postgrest-docs-serve", "declared_in": "nix/tools/docs.nix:110", "port": null}` |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| tool | hsie | postgrest | .github/workflows/check.yaml:36, nix/tools/devTools.nix:133 | .github/workflows/check.yaml:36 | hsie parses the Haskell sources of the postgrest package to check import aliases and draw module graphs |
| documentation | postgrest-docs | postgrest | nix/tools/docs.nix:35, .readthedocs.yaml:3 | nix/tools/docs.nix:35 | the Sphinx site documents the configuration and API of the postgrest package |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | src/library/PostgREST/Config.hs:324, postgrest.cabal:248, default.nix:70 | postgresql | src/library/PostgREST/AppState/Pool.hs::initPool, src/library/PostgREST/AppState/Reload.hs::retryingListen, nix/tools/withTools.nix:100 |  |
|  | servizio o API | postgrest.cabal:249, src/library/PostgREST/Admin.hs:67 | prometheus | src/library/PostgREST/Metrics.hs::metricsToText, src/library/PostgREST/Admin.hs::admin |  |
|  | servizio o API | .github/workflows/ci.yaml:14, .github/workflows/test.yaml:104 | github.actions | .github/workflows/ci.yaml, .github/workflows/test.yaml, .github/workflows/build.yaml, .github/workflows/release.yaml, .github/workflows/docs.yaml |  |
|  | servizio o API | .github/workflows/release.yaml:112 | github | .github/workflows/release.yaml |  |
|  | servizio o API | .github/workflows/release.yaml:150 | docker-hub | .github/workflows/release.yaml |  |
| GitHub Container Registry | servizio o API | .github/workflows/release.yaml:205 |  | .github/workflows/release.yaml | https://ghcr.io |
|  | servizio o API | .github/workflows/test.yaml:63 | codecov | .github/workflows/test.yaml |  |
| Cachix | servizio o API | flake.nix:11, .github/actions/setup-nix/action.yaml:19, nix/tools/devTools.nix:63 |  | .github/actions/setup-nix/action.yaml, nix/tools/devTools.nix | https://postgrest.cachix.org |
|  | servizio o API | .readthedocs.yaml:3 | readthedocs | docs/conf.py |  |
| Hackage | servizio o API | nix/tools/cabalTools.nix:41, cabal.project.freeze:1 |  | nix/tools/cabalTools.nix, .github/workflows/build.yaml | https://hackage.haskell.org |

## 9. Entry points

### route

| module | method | path | literal | handler | at | auth | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| postgrest | GET | / | [] -> | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:179 | JWT or db-anon-role |  |
| postgrest | HEAD | / | [] -> | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:179 | JWT or db-anon-role |  |
| postgrest | OPTIONS | / | [] -> | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:179 |  |  |
| postgrest | GET | /{relation} | [table] | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:184 | JWT or db-anon-role |  |
| postgrest | HEAD | /{relation} | [table] | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:184 | JWT or db-anon-role |  |
| postgrest | POST | /{relation} | [table] | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:184 | JWT or db-anon-role |  |
| postgrest | PUT | /{relation} | [table] | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:184 | JWT or db-anon-role |  |
| postgrest | PATCH | /{relation} | [table] | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:184 | JWT or db-anon-role |  |
| postgrest | DELETE | /{relation} | [table] | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:184 | JWT or db-anon-role |  |
| postgrest | OPTIONS | /{relation} | [table] | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:184 |  |  |
| postgrest | GET | /rpc/{function} | "rpc" | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:185 | JWT or db-anon-role |  |
| postgrest | HEAD | /rpc/{function} | "rpc" | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:185 | JWT or db-anon-role |  |
| postgrest | POST | /rpc/{function} | "rpc" | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:185 | JWT or db-anon-role |  |
| postgrest | OPTIONS | /rpc/{function} | "rpc" | src/library/PostgREST/ApiRequest.hs::getResource | src/library/PostgREST/ApiRequest.hs:185 |  |  |
| postgrest | ANY | /live | "live" | src/library/PostgREST/Admin.hs::admin | src/library/PostgREST/Admin.hs:50 |  | admin server; the handler matches the path only (Admin.hs:49), any method |
| postgrest | ANY | /ready | "ready" | src/library/PostgREST/Admin.hs::admin | src/library/PostgREST/Admin.hs:52 |  | admin server; the handler matches the path only (Admin.hs:49), any method |
| postgrest | ANY | /schema_cache | "schema_cache" | src/library/PostgREST/Admin.hs::admin | src/library/PostgREST/Admin.hs:62 |  | admin server; the handler matches the path only (Admin.hs:49), any method |
| postgrest | ANY | /metrics | "metrics" | src/library/PostgREST/Admin.hs::admin | src/library/PostgREST/Admin.hs:65 |  | admin server; the handler matches the path only (Admin.hs:49), any method |

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| postgrest | postgrest executable: raises the open files limit, parses the command line and runs the CLI | src/executable/Main.hs::main | src/executable/Main.hs:10 |
| postgrest | loadtest-pool benchmark of the internal hasql pool | test/bench/pool/Main.hs::main | test/bench/pool/Main.hs:20 |
| hsie | Haskell imports explorer used for alias checks and module graphs | nix/hsie/Main.hs::main | nix/hsie/Main.hs:114 |

### cli

| name | module | symbol | at |
| --- | --- | --- | --- |
| --version | postgrest | src/library/PostgREST/CLI.hs::readCLIShowHelp | src/library/PostgREST/CLI.hs:116 |
| --example | postgrest | src/library/PostgREST/CLI.hs::readCLIShowHelp | src/library/PostgREST/CLI.hs:122 |
| --dump-config | postgrest | src/library/PostgREST/CLI.hs::readCLIShowHelp | src/library/PostgREST/CLI.hs:139 |
| --dump-schema | postgrest | src/library/PostgREST/CLI.hs::readCLIShowHelp | src/library/PostgREST/CLI.hs:144 |
| --ready | postgrest | src/library/PostgREST/CLI.hs::readCLIShowHelp | src/library/PostgREST/CLI.hs:149 |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| postgrest | SIGINT and SIGTERM stop the server | src/library/PostgREST/Unix.hs::installSignalHandlers | src/library/PostgREST/Unix.hs:29 |
| postgrest | SIGUSR1 reloads the schema cache | src/library/PostgREST/Unix.hs::installSignalHandlers | src/library/PostgREST/Unix.hs:31 |
| postgrest | SIGUSR2 reloads the configuration | src/library/PostgREST/Unix.hs::installSignalHandlers | src/library/PostgREST/Unix.hs:32 |
| postgrest | NOTIFY on db-channel with an empty payload or 'reload schema' reloads the schema cache | src/library/PostgREST/AppState/Reload.hs::handleNotification | src/library/PostgREST/AppState/Reload.hs:302 |
| postgrest | NOTIFY on db-channel with 'reload config' reloads the configuration | src/library/PostgREST/AppState/Reload.hs::handleNotification | src/library/PostgREST/AppState/Reload.hs:303 |

### test

| module | at | runner | scope | note |
| --- | --- | --- | --- | --- |
| postgrest | test/spec/Main.hs | hspec | integration | test-suite spec: hspec-wai requests against the application and a temporary Postgres loaded with test/spec/fixtures |
| postgrest | test/observability/Main.hs | hspec | integration |  |
| postgrest | test/hasql/pool/Main.hs | hspec | integration |  |
| postgrest | test/hasql/statements/Main.hs | hspec | unit |  |
| postgrest | test/doc/Main.hs | doctest-parallel | unit |  |
| postgrest | test/io/test_sanity.py | pytest | integration | one of the pytest IO tests under test/io that start the postgrest binary |
| postgrest | test/memory/memory-tests.sh | bash | integration |  |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| healthcheck | postgrest | GET | /ready | src/library/PostgREST/Client.hs:67 | src/library/PostgREST/Admin.hs::admin |
| healthcheck | postgrest | GET | /ready | test/io/postgrest.py:87 | src/library/PostgREST/Admin.hs::admin |
| healthcheck | postgrest | GET | / | nix/tools/withTools.nix:215 | src/library/PostgREST/ApiRequest.hs::getResource |
| healthcheck | postgrest | HEAD | / | test/memory/memory-tests.sh:36 | src/library/PostgREST/ApiRequest.hs::getResource |
|  | postgrest | GET | / | nix/tools/devTools.nix:153 | src/library/PostgREST/ApiRequest.hs::getResource |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| postgresql | hasql pool of libpq connections built from db-uri | src/library/PostgREST/AppState/Pool.hs:34 |
| postgresql | dedicated LISTEN connection on db-channel | src/library/PostgREST/AppState/Reload.hs:262 |
| postgresql | schema cache queries of postgrest --dump-schema | src/library/PostgREST/CLI.hs:70 |
| postgresql | temporary Postgres cluster started with pg_ctl for the tests | nix/tools/withTools.nix:100 |
| codecov | uploads coverage/codecov.json | .github/workflows/test.yaml:63 |
| github | creates the GitHub release with the archives of every platform | .github/workflows/release.yaml:112 |
| docker-hub | pushes the multi-architecture images | .github/workflows/release.yaml:150 |
| GitHub Container Registry | pushes the multi-architecture images to ghcr.io | .github/workflows/release.yaml:212 |
| Cachix | reads (and on main writes) the postgrest binary cache | .github/actions/setup-nix/action.yaml:19 |
| Cachix | pushes build artifacts with cachix push postgrest | nix/tools/devTools.nix:63 |
| Hackage | cabal v2-update of the package index | nix/tools/cabalTools.nix:45 |
| Hackage | cabal build --only-dependencies downloads the Haskell dependencies | .github/workflows/build.yaml:216 |
| readthedocs | Read the Docs builds docs/conf.py | .readthedocs.yaml:3 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgres/db-schemas | user tables, views and functions of the schemas in db-schemas | src/library/PostgREST/Config.hs:319 | entità | src/library/PostgREST/Query/Statements.hs::mainWrite | src/library/PostgREST/Query/Statements.hs::mainRead, src/library/PostgREST/Query/Statements.hs::mainCall |
| postgres/pg_catalog | Postgres system catalog | src/library/PostgREST/SchemaCache.hs:418, src/library/PostgREST/SchemaCache.hs:606 | entità |  | src/library/PostgREST/SchemaCache.hs::querySchemaCache, src/library/PostgREST/Catalog/Query.hs::accessibleTables, src/library/PostgREST/Catalog/Query.hs::accessibleFuncs |
| postgres/db-pre-request | optional database function named in db-pre-request, called at the start of each API transaction | src/library/PostgREST/Config.hs:310 | entità |  | src/library/PostgREST/Query/PreQuery.hs::preReqQuery |
| postgres/pg_db_role_setting | Postgres role and database settings holding pgrst.* configuration | src/library/PostgREST/Config/Database.hs:106 | entità |  | src/library/PostgREST/Config/Database.hs::queryDbSettings, src/library/PostgREST/Config/Database.hs::queryRoleSettings |
| postgres/request-gucs | transaction-local settings (role, request.jwt.claims, request.headers, search_path) | src/library/PostgREST/Query/PreQuery.hs:52 | entità | src/library/PostgREST/Query/PreQuery.hs::txVarQuery | src/library/PostgREST/Query/PreQuery.hs::preReqQuery |
| memory/schema-cache | in-memory IORef | src/library/PostgREST/AppState/Types.hs:30 | entità | src/library/PostgREST/AppState/Types.hs::putSchemaCache | src/library/PostgREST/AppState/Types.hs::getSchemaCache, src/library/PostgREST/Admin.hs::admin |
| memory/jwt-cache | in-memory cache of decoded JWT claims | src/library/PostgREST/Auth/JwtCache.hs:87 | entità | src/library/PostgREST/Auth/JwtCache.hs::lookupJwtCache | src/library/PostgREST/Auth/JwtCache.hs::lookupJwtCache |

## 13. Configuration

| declared_in | key | reads | value |
| --- | --- | --- | --- |
| src/library/PostgREST/Config.hs:287 | PGRST_CLIENT_ERROR_VERBOSITY | src/library/PostgREST/Config.hs:507 | verbose |
| src/library/PostgREST/Config.hs:288 | PGRST_DB_AGGREGATES_ENABLED | src/library/PostgREST/Config.hs:507 | false |
| src/library/PostgREST/Config.hs:289, nix/tools/cabalTools.nix:54 | PGRST_DB_ANON_ROLE | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:290 | PGRST_DB_CHANNEL | src/library/PostgREST/Config.hs:507 | pgrst |
| src/library/PostgREST/Config.hs:291 | PGRST_DB_CHANNEL_ENABLED | src/library/PostgREST/Config.hs:507 | true |
| src/library/PostgREST/Config.hs:292 | PGRST_DB_EXTRA_SEARCH_PATH | src/library/PostgREST/Config.hs:507 | public |
| src/library/PostgREST/Config.hs:293 | PGRST_DB_HOISTED_TX_SETTINGS | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:295 | PGRST_DB_MAX_ROWS | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:297 | PGRST_DB_PIPELINE_MODE | src/library/PostgREST/Config.hs:507 | true |
| src/library/PostgREST/Config.hs:298 | PGRST_DB_PLAN_ENABLED | src/library/PostgREST/Config.hs:507 | false |
| src/library/PostgREST/Config.hs:299, nix/tools/cabalTools.nix:55 | PGRST_DB_POOL | src/library/PostgREST/Config.hs:507 | 10 |
| src/library/PostgREST/Config.hs:300, nix/tools/cabalTools.nix:56 | PGRST_DB_POOL_ACQUISITION_TIMEOUT | src/library/PostgREST/Config.hs:507 | 10 |
| src/library/PostgREST/Config.hs:301 | PGRST_DB_POOL_MAX_LIFETIME | src/library/PostgREST/Config.hs:507 | 1800 |
| src/library/PostgREST/Config.hs:304 | PGRST_DB_POOL_TIMEOUT | src/library/PostgREST/Config.hs:507 | 30 |
| src/library/PostgREST/Config.hs:307 | PGRST_DB_POOL_AUTOMATIC_RECOVERY | src/library/PostgREST/Config.hs:507 | true |
| src/library/PostgREST/Config.hs:310 | PGRST_DB_PRE_REQUEST | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:313 | PGRST_DB_PREPARED_STATEMENTS | src/library/PostgREST/Config.hs:507 | true |
| src/library/PostgREST/Config.hs:316 | PGRST_DB_ROOT_SPEC | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:319, nix/tools/withTools.nix:42 | PGRST_DB_SCHEMAS | src/library/PostgREST/Config.hs:507 | public |
| src/library/PostgREST/Config.hs:320 | PGRST_DB_CONFIG | src/library/PostgREST/Config.hs:507 | true |
| src/library/PostgREST/Config.hs:321 | PGRST_DB_PRE_CONFIG | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:322 | PGRST_DB_TX_END | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:324, nix/tools/withTools.nix:134 | PGRST_DB_URI | src/library/PostgREST/Config.hs:507, src/library/PostgREST/Config.hs:603 | postgresql:// |
| src/library/PostgREST/Config.hs:327 | PGRST_JWT_AUD | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:328 | PGRST_JWT_ROLE_CLAIM_KEY | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:329 | PGRST_JWT_SECRET | src/library/PostgREST/Config.hs:507, src/library/PostgREST/Config.hs:554 |  |
| src/library/PostgREST/Config.hs:332 | PGRST_JWT_SECRET_IS_BASE64 | src/library/PostgREST/Config.hs:507 | false |
| src/library/PostgREST/Config.hs:335 | PGRST_JWT_CACHE_MAX_ENTRIES | src/library/PostgREST/Config.hs:507 | 1000 |
| src/library/PostgREST/Config.hs:336 | PGRST_LOG_LEVEL | src/library/PostgREST/Config.hs:507 | error |
| src/library/PostgREST/Config.hs:337 | PGRST_LOG_QUERY | src/library/PostgREST/Config.hs:507 | false |
| src/library/PostgREST/Config.hs:338 | PGRST_OPENAPI_MODE | src/library/PostgREST/Config.hs:507 | follow-privileges |
| src/library/PostgREST/Config.hs:339 | PGRST_OPENAPI_SECURITY_ACTIVE | src/library/PostgREST/Config.hs:507 | false |
| src/library/PostgREST/Config.hs:340 | PGRST_OPENAPI_SERVER_PROXY_URI | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:341 | PGRST_SERVER_CORS_ALLOWED_ORIGINS | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:342 | PGRST_SERVER_HOST | src/library/PostgREST/Config.hs:507 | !4 |
| src/library/PostgREST/Config.hs:343 | PGRST_SERVER_PORT | src/library/PostgREST/Config.hs:507 | 3000 |
| src/library/PostgREST/Config.hs:344 | PGRST_SERVER_REUSEPORT | src/library/PostgREST/Config.hs:507 | false |
| src/library/PostgREST/Config.hs:345 | PGRST_SERVER_TRACE_HEADER | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:346 | PGRST_SERVER_TIMING_ENABLED | src/library/PostgREST/Config.hs:507 | false |
| src/library/PostgREST/Config.hs:347, nix/tools/withTools.nix:262 | PGRST_SERVER_UNIX_SOCKET | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:348 | PGRST_SERVER_UNIX_SOCKET_MODE | src/library/PostgREST/Config.hs:507 | 660 |
| src/library/PostgREST/Config.hs:349 | PGRST_URL_USE_LEGACY_TARGET_NAMES | src/library/PostgREST/Config.hs:507 | true |
| src/library/PostgREST/Config.hs:352 | PGRST_ADMIN_SERVER_HOST | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:355, nix/tools/cabalTools.nix:58 | PGRST_ADMIN_SERVER_PORT | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:356 | PGRST_ADMIN_SERVER_UNIX_SOCKET | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:357 | PGRST_ADMIN_SERVER_UNIX_SOCKET_MODE | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:360 | PGRST_INTERNAL_SCHEMA_CACHE_QUERY_SLEEP_BEFORE_QUERIES | src/library/PostgREST/Config.hs:507 |  |
| src/library/PostgREST/Config.hs:361 | PGRST_INTERNAL_SCHEMA_CACHE_QUERY_SLEEP | src/library/PostgREST/Config.hs:507 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | runner | scope | configured_in | before | needs | note | in_daodan | port | port_in | surface | also_in | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | postgrest |  |  | . | postgrest-with-${{ matrix.pgVersion }}, postgrest-test-spec | ci | dichiarato | .github/workflows/test.yaml:104 | postgrest-with-${{ matrix.pgVersion }} postgrest-test-spec | Runs the hspec-wai spec suite in CI against a temporary Postgres of each matrix version (pg 14 to 18 and OrioleDB) loaded with the spec fixtures. | yes | hspec | integration | postgrest.cabal:294 | `[{"root": ".", "argv": ["nix-env", "-f", "default.nix", "-iA", "$TOOLS"], "declared_in": ".github/actions/setup-nix/action.yaml:27"}, {"root": ".", "argv": ["postgrest-cabal-update"], "declared_in": ".github/workflows/test.yaml:100"}]` | `{"tools": [{"name": "nix", "at": ".github/actions/setup-nix/action.yaml:14"}, {"name": "postgresql", "at": "nix/tools/withTools.nix:100"}], "env": [{"name": "CACHIX_AUTH_TOKEN", "at": ".github/workflows/test.yaml:97"}], "files": [{"name": "test/spec/fixtures/load.sql", "at": "nix/tools/tests.nix:32"}]}` | postgrest-test-spec is a Nix script (nix/tools/tests.nix:25) that runs `cabal v2-run ${devCabalOptions} test:spec` under postgrest-with-pg-XX; devCabalOptions is defined at default.nix:121. | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | postgrest-with-${{ matrix.pgVersion }}, postgrest-test-observability | ci | dichiarato | .github/workflows/test.yaml:108 | postgrest-test-observability | Runs the observability hspec suite (metrics and logging) against each matrix Postgres version. | yes | hspec | integration | postgrest.cabal:387 | `[{"root": ".", "argv": ["postgrest-cabal-update"], "declared_in": ".github/workflows/test.yaml:100"}]` | `{"files": [{"name": "test/observability/fixtures/load.sql", "at": "nix/tools/tests.nix:46"}]}` |  | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | postgrest-with-${{ matrix.pgVersion }}, postgrest-test-hasql | ci | dichiarato | .github/workflows/test.yaml:112 | postgrest-test-hasql | Runs the hasql-pool and hasql-statements test suites of the internal hasql library against each matrix Postgres version. | yes | hspec | integration | postgrest.cabal:428 | `[{"root": ".", "argv": ["postgrest-cabal-update"], "declared_in": ".github/workflows/test.yaml:100"}]` |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | postgrest-with-${{ matrix.pgVersion }}, postgrest-test-io, -vv | ci | dichiarato | .github/workflows/test.yaml:116 | postgrest-test-io -vv | Builds the postgrest executable and runs the pytest IO suite that starts it with PGRST_ variables, signals and admin probes. | yes | pytest | integration | test/io/conftest.py:10 | `[{"root": ".", "argv": ["postgrest-cabal-update"], "declared_in": ".github/workflows/test.yaml:100"}]` | `{"tools": [{"name": "nginx", "at": "nix/tools/tests.nix:111"}, {"name": "python", "at": "nix/tools/tests.nix:93"}], "files": [{"name": "test/io/fixtures/load.sql", "at": "nix/tools/tests.nix:115"}]}` | postgrest-test-io (nix/tools/tests.nix:106) builds exe:postgrest with cabal, then runs pytest on test/io ignoring test_big_schema.py and test_replica.py. | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | postgrest-with-${{ matrix.pgVersion }}, postgrest-test-big-schema, -vv | ci | dichiarato | .github/workflows/test.yaml:120 | postgrest-test-big-schema -vv | Runs the IO tests of test/io/test_big_schema.py against a large schema fixture for each matrix Postgres version. | yes | pytest | integration |  | `[{"root": ".", "argv": ["postgrest-cabal-update"], "declared_in": ".github/workflows/test.yaml:100"}]` |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | postgrest-coverage | ci | dichiarato | .github/workflows/test.yaml:61 | run: postgrest-coverage | Runs the spec and IO suites with HPC instrumentation, checks unused code with weeder and writes coverage/codecov.json, which the next step uploads to Codecov. |  | hspec | integration |  | `[{"root": ".", "argv": ["postgrest-cabal-update"], "declared_in": ".github/workflows/test.yaml:58"}]` | `{"env": [{"name": "CODECOV_TOKEN", "at": ".github/workflows/test.yaml:66"}, {"name": "HPCTIXFILE", "at": "nix/tools/tests.nix:197"}]}` | Both hspec and pytest run inside this command (nix/tools/tests.nix:168). | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | nix-shell, --run, postgrest-test-doctests | ci | dichiarato | .github/workflows/test.yaml:70 | nix-shell --run postgrest-test-doctests | Runs the doctest examples written in the Haddock comments of the library. |  | doctest-parallel | unit | postgrest.cabal:458 |  |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | postgrest-test-spec-idempotence | ci | dichiarato | .github/workflows/test.yaml:74 | postgrest-test-spec-idempotence | Runs the spec suite twice against the same database to check that the tests leave it unchanged. |  | hspec | integration |  |  |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | postgrest-test-memory | ci | dichiarato | .github/workflows/test.yaml:139 | postgrest-test-memory | Builds a profiled postgrest and runs test/memory/memory-tests.sh, which sends large payloads and checks the total allocation that postgrest.prof reports against a limit (test/memory/memory-tests.sh:52). |  | bash | integration |  | `[{"root": ".", "argv": ["postgrest-cabal-update"], "declared_in": ".github/workflows/test.yaml:136"}]` |  | nix/tools/tests.nix:285 builds with --enable-profiling into dist-prof. | not measured |  |  |  |  |  |
| builds | postgrest |  |  | . | nix-build, -A, postgrestStatic, -A, postgrestStatic.tests | ci | dichiarato | .github/workflows/build.yaml:58 | nix-build -A postgrestStatic -A postgrestStatic.tests | Builds the statically linked Linux executable with Nix and runs its smoke tests; the result is uploaded as an artifact. |  |  |  |  |  | `{"env": [{"name": "CACHIX_AUTH_TOKEN", "at": ".github/workflows/build.yaml:55"}]}` |  | not measured |  |  |  |  |  |
| builds | postgrest |  |  | . | nix-build, -A, docker.image, --out-link, postgrest-docker-${{ matrix.artifact }}.tar.gz | ci | dichiarato | .github/workflows/build.yaml:67 | nix-build -A docker.image --out-link | Builds the Docker image tarball from the static executable with Nix. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |
| builds | postgrest |  |  | . | stack, build, --lock-file, error-on-write, --local-bin-path, result, --copy-bins | ci | dichiarato | .github/workflows/build.yaml:172 | stack build --lock-file error-on-write --local-bin-path result --copy-bins | Builds the postgrest executable with Stack on FreeBSD, macOS, Ubuntu arm64 and Windows. |  |  |  | stack.yaml:2 |  | `{"tools": [{"name": "ghc", "at": ".github/workflows/build.yaml:148"}, {"name": "stack", "at": ".github/workflows/build.yaml:149"}], "env": [{"name": "STACK_ROOT", "at": ".github/workflows/build.yaml:139"}]}` |  | not measured |  |  |  |  |  |
| prepares | postgrest |  |  | . | sudo, apt-get, install, -y, libbotan-3-dev, pkg-config | ci | dichiarato | .github/workflows/build.yaml:215 | sudo apt-get install -y libbotan-3-dev pkg-config | Installs the Botan 3 library and pkg-config needed by jose-jwt-botan before the cabal build. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |
| prepares | postgrest |  |  | . | cabal, build, --only-dependencies, --enable-tests, --enable-benchmarks | ci | dichiarato | .github/workflows/build.yaml:216 | cabal build --only-dependencies --enable-tests --enable-benchmarks | Downloads and builds the Hackage dependencies of all components, resolved against the Hackage index state that cabal.project.freeze pins. |  |  |  | cabal.project.freeze:1 |  | `{"tools": [{"name": "ghc", "at": ".github/workflows/build.yaml:197"}]}` |  | not measured |  |  |  |  |  |
| builds | postgrest |  |  | . | cabal, build, --enable-tests, --enable-benchmarks, all | ci | dichiarato | .github/workflows/build.yaml:218 | cabal build --enable-tests --enable-benchmarks all | Builds the library, executable, test suites and benchmarks with GHC 9.10.3 and 9.12.3. |  |  |  |  | `[{"root": ".", "argv": ["cabal", "build", "--only-dependencies", "--enable-tests", "--enable-benchmarks"], "declared_in": ".github/workflows/build.yaml:216"}]` |  |  | not measured |  |  |  |  |  |
| builds | postgrest-docs |  |  | docs | postgrest-docs-build | ci | dichiarato | .github/workflows/docs.yaml:41 | postgrest-docs-build | Builds the Sphinx documentation in HTML with warnings treated as errors. |  |  |  |  |  |  | nix/tools/docs.nix:45 runs sphinx-build in /docs (workingDir at nix/tools/docs.nix:38). | not measured |  |  |  |  |  |
| builds | postgrest |  |  | . | ${cabal-install}/bin/cabal, v2-build, ${devCabalOptions} | project | dichiarato | nix/tools/cabalTools.nix:19 | cabal v2-build ${devCabalOptions} | postgrest-build: builds the package with cabal-install inside the Nix shell. | yes |  |  |  |  |  | ${devCabalOptions} expands at default.nix:121; the script changes to the repository root (nix/overlays/checked-shell-script.nix:91). | not measured |  |  |  |  |  |
| prepares | postgrest |  |  | . | ${cabal-install}/bin/cabal, v2-update | project | dichiarato | nix/tools/cabalTools.nix:45 | cabal v2-update | postgrest-cabal-update: refreshes cabal's package list from Hackage. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |
| starts | postgrest |  |  | . | ${cabal-install}/bin/cabal, v2-run, ${devCabalOptions}, --verbose=0, --, postgrest | project | dichiarato | nix/tools/cabalTools.nix:75 | cabal v2-run ${devCabalOptions} --verbose=0 | postgrest-run: builds and runs postgrest with development defaults (anonymous role postgrest_test_anonymous, pool of 1, admin server on 3001). | yes |  |  |  |  | `{"env": [{"name": "PGRST_DB_ANON_ROLE", "at": "nix/tools/cabalTools.nix:54"}, {"name": "PGRST_DB_POOL", "at": "nix/tools/cabalTools.nix:55"}, {"name": "PGRST_DB_POOL_ACQUISITION_TIMEOUT", "at": "nix/tools/cabalTools.nix:56"}, {"name": "PGRST_JWT_SECRET", "at": "nix/tools/cabalTools.nix:57"}, {"name": "PGRST_ADMIN_SERVER_PORT", "at": "nix/tools/cabalTools.nix:58"}, {"name": "PGRST_DB_SCHEMAS", "at": "nix/tools/withTools.nix:42"}, {"name": "PGHOST", "at": "nix/tools/withTools.nix:69"}]}` | It needs a database: postgrest-with-pg-NN (one per Postgres version, nix/tools/withTools.nix:362) starts a temporary cluster, exports PGHOST and runs the command it is given (nix/tools/withTools.nix:160); db-uri defaults to postgresql:// (src/library/PostgREST/Config.hs:324) so libpq takes the PG* variables. | not measured | 3000 | src/library/PostgREST/Config.hs:379 |  |  |  |
| starts | postgrest |  |  | nix/tools/docker | /bin/postgrest | project | dichiarato | nix/tools/docker/default.nix:22 | Cmd = [ "/bin/postgrest" ]; | Entry command of the Docker image built by Nix: the static postgrest executable, configured through PGRST_ variables. |  |  |  |  | `[{"root": "nix/tools/docker", "argv": ["docker", "load", "-i", "${image}"], "declared_in": "nix/tools/docker/default.nix:37"}]` | `{"env": [{"name": "PGRST_DB_URI", "at": "src/library/PostgREST/Config.hs:324"}]}` |  | not measured | 3000 | nix/tools/docker/default.nix:25 |  |  |  |
| starts | postgrest-docs | Documentation site |  | docs | postgrest-docs-serve | project | dichiarato | nix/tools/docs.nix:110 | postgrest-docs-serve | Serves the documentation locally with live reload. |  |  |  |  |  |  |  | not measured |  |  | web |  |  |
| tests | postgrest |  | nix/tools/tests.nix | . | ${cabal-install}/bin/cabal, v2-run, ${devCabalOptions}, test:spec | project | dichiarato | nix/tools/tests.nix:33 | cabal v2-run ${devCabalOptions} test:spec | postgrest-test-spec: loads the spec fixtures into a temporary Postgres and runs the hspec spec suite. | yes | hspec | integration |  | `[{"root": ".", "argv": ["${withTools.withPg}", "-f", "test/spec/fixtures/load.sql"], "declared_in": "nix/tools/tests.nix:32"}]` |  |  | not measured |  |  |  | nix/tools/tests.nix:89, nix/tools/tests.nix:90 |  |
| tests | postgrest |  | nix/tools/tests.nix | . | ${cabal-install}/bin/cabal, v2-run, ${devCabalOptions}, test:doctests | project | dichiarato | nix/tools/tests.nix:75 | test:doctests | postgrest-test-doctests: runs the doctest suite without a database. | yes | doctest-parallel | unit |  |  |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  | nix/tools/tests.nix | . | pytest, --ignore=test/io/test_big_schema.py, --ignore=test/io/test_replica.py, -v, test/io | project | dichiarato | nix/tools/tests.nix:116 | pytest --ignore=test/io/test_big_schema.py --ignore=test/io/test_replica.py -v test/io | postgrest-test-io: builds the executable and runs the pytest IO suite against a temporary Postgres. |  | pytest | integration |  | `[{"root": ".", "argv": ["${cabal-install}/bin/cabal", "v2-build", "${devCabalOptions}", "exe:postgrest"], "declared_in": "nix/tools/tests.nix:114"}, {"root": ".", "argv": ["${withTools.withPg}", "-f", "test/io/fixtures/load.sql"], "declared_in": "nix/tools/tests.nix:115"}]` |  |  | not measured |  |  |  |  |  |
| builds | postgrest |  | nix/tools/tests.nix | . | ${cabal-install}/bin/cabal, v2-build, ${devCabalOptions}, exe:postgrest | project | dichiarato | nix/tools/tests.nix:114 | cabal v2-build ${devCabalOptions} exe:postgrest | Builds the postgrest executable before the IO, big-schema and replica pytest suites start it. | yes |  |  |  |  |  |  | not measured |  |  |  | nix/tools/tests.nix:129, nix/tools/tests.nix:144 |  |
| tests | postgrest |  | nix/tools/tests.nix | . | ${cabal-install}/bin/cabal, v2-run, ${devCabalOptions}, test:observability | project | dichiarato | nix/tools/tests.nix:47 | cabal v2-run ${devCabalOptions} test:observability | postgrest-test-observability: loads the observability fixtures into a temporary Postgres and runs the observability hspec suite. | yes | hspec | integration | postgrest.cabal:387 | `[{"root": ".", "argv": ["${withTools.withPg}", "-f", "test/observability/fixtures/load.sql"], "declared_in": "nix/tools/tests.nix:46"}]` |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  | nix/tools/tests.nix | . | ${cabal-install}/bin/cabal, v2-run, ${devCabalOptions}, test:hasql-pool | project | dichiarato | nix/tools/tests.nix:61 | cabal v2-run ${devCabalOptions} test:hasql-pool | postgrest-test-hasql, first suite: the tests of the internal hasql pool against a temporary Postgres. | yes | hspec | integration | postgrest.cabal:428 | `[{"root": ".", "argv": ["${withTools.withPg}"], "declared_in": "nix/tools/tests.nix:60"}]` |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  | nix/tools/tests.nix | . | ${cabal-install}/bin/cabal, v2-run, ${devCabalOptions}, test:hasql-statements | project | dichiarato | nix/tools/tests.nix:63 | cabal v2-run ${devCabalOptions} test:hasql-statements | postgrest-test-hasql, second suite: the statement tests of the internal hasql library against a temporary Postgres. | yes | hspec | integration |  | `[{"root": ".", "argv": ["${withTools.withPg}"], "declared_in": "nix/tools/tests.nix:62"}]` |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  | nix/tools/tests.nix | . | pytest, -v, test/io/test_big_schema.py | project | dichiarato | nix/tools/tests.nix:131 | pytest -v test/io/test_big_schema.py | postgrest-test-big-schema: runs the big-schema IO test against a temporary Postgres loaded with test/io/fixtures/big_schema.sql. |  | pytest | integration |  | `[{"root": ".", "argv": ["${cabal-install}/bin/cabal", "v2-build", "${devCabalOptions}", "exe:postgrest"], "declared_in": "nix/tools/tests.nix:129"}, {"root": ".", "argv": ["${withTools.withPg}", "-f", "test/io/fixtures/big_schema.sql"], "declared_in": "nix/tools/tests.nix:130"}]` |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  | nix/tools/tests.nix | . | pytest, -v, test/io/test_replica.py | project | dichiarato | nix/tools/tests.nix:146 | pytest -v test/io/test_replica.py | postgrest-test-replica: runs the replica IO test against a temporary primary with a streaming replica; no CI workflow runs it. |  | pytest | integration |  | `[{"root": ".", "argv": ["${cabal-install}/bin/cabal", "v2-build", "${devCabalOptions}", "exe:postgrest"], "declared_in": "nix/tools/tests.nix:144"}, {"root": ".", "argv": ["${withTools.withPg}", "--replica", "-f", "test/io/fixtures/replica.sql"], "declared_in": "nix/tools/tests.nix:145"}]` |  |  | not measured |  |  |  |  |  |
| builds | postgrest |  | nix/tools/tests.nix | . | ${cabal-install}/bin/cabal, --builddir="dist-prof", v2-build, --enable-profiling, --disable-shared, exe:postgrest | project | dichiarato | nix/tools/tests.nix:285 | v2-build --enable-profiling --disable-shared exe:postgrest | Builds a profiled postgrest into dist-prof for the memory tests. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |
| tests | postgrest |  | nix/tools/tests.nix | . | test/memory/memory-tests.sh | project | dichiarato | nix/tools/tests.nix:287 | test/memory/memory-tests.sh | postgrest-test-memory: starts the profiled postgrest on port 49421 and sends large JSON payloads with curl, against a temporary Postgres loaded with the spec fixtures. |  | bash | integration |  | `[{"root": ".", "argv": ["${cabal-install}/bin/cabal", "--builddir=\"dist-prof\"", "v2-build", "--enable-profiling", "--disable-shared", "exe:postgrest"], "declared_in": "nix/tools/tests.nix:285"}, {"root": ".", "argv": ["${withTools.withPg}", "-f", "test/spec/fixtures/load.sql"], "declared_in": "nix/tools/tests.nix:286"}]` |  | The script sets its PGRST_ variables at test/memory/memory-tests.sh:10-15 and starts postgrest with +RTS -p -h (test/memory/memory-tests.sh:25). | not measured |  |  |  |  |  |
| tests | postgrest |  |  | . | nix-build, -A, nixpkgs-nixos-test | ci | dichiarato | .github/workflows/build.yaml:78 | nix-build -A nixpkgs-nixos-test | Runs the NixOS VM test of nixpkgs against the static executable built from this branch, on x64 runners. |  | nixos-test | integration | default.nix:216 |  |  | The test itself is nixos/tests/postgrest.nix of nixpkgs (default.nix:216), outside the repository. | not measured |  |  |  |  |  |
| builds | postgrest |  |  | . | nix-build-uncached | ci | dichiarato | .github/workflows/build.yaml:96 | nix-build-uncached | Builds every attribute of default.nix on macOS, skipping what the binary cache already has. |  |  |  |  | `[{"root": ".", "argv": ["nix-env", "-f", "default.nix", "-iA", "nix-build-uncached"], "declared_in": ".github/workflows/build.yaml:93"}]` |  |  | not measured |  |  |  |  |  |
| builds | postgrest |  |  | . | nix-build-uncached, shell.nix | ci | dichiarato | .github/workflows/build.yaml:99 | nix-build-uncached shell.nix | Builds the development shell of shell.nix on macOS. |  |  |  |  | `[{"root": ".", "argv": ["nix-env", "-f", "default.nix", "-iA", "nix-build-uncached"], "declared_in": ".github/workflows/build.yaml:93"}]` |  |  | not measured |  |  |  |  |  |
| starts | postgrest |  |  | . | ${cabal-install}/bin/cabal, --builddir="dist-prof", v2-run, --enable-profiling, --disable-shared, exe:postgrest, --, +RTS, -p, -h, -RTS | project | dichiarato | nix/tools/cabalTools.nix:104 | v2-run --enable-profiling --disable-shared exe:postgrest | postgrest-profiled-run: runs a profiled build of postgrest that writes postgrest.prof for optimisation. | yes |  |  |  |  | `{"env": [{"name": "PGRST_DB_ANON_ROLE", "at": "nix/tools/cabalTools.nix:85"}, {"name": "PGRST_DB_POOL", "at": "nix/tools/cabalTools.nix:86"}, {"name": "PGRST_DB_POOL_ACQUISITION_TIMEOUT", "at": "nix/tools/cabalTools.nix:87"}]}` |  | not measured | 3000 | src/library/PostgREST/Config.hs:379 |  |  |  |
| debug | postgrest |  |  | . | ${cabal-install}/bin/cabal, v2-repl | project | dichiarato | nix/tools/cabalTools.nix:118 | cabal v2-repl | postgrest-repl: opens GHCi on the package through cabal v2-repl to interact with the PostgREST modules. | yes |  |  |  |  |  | The script's description is at nix/tools/cabalTools.nix:112. | not measured |  |  |  |  | yes |
| builds | hsie |  |  | nix/hsie | ghc, -O, -Werror, -Wall, -package, ghc, Main.hs, -o, Main | project | dichiarato | nix/hsie/default.nix:22 | -O -Werror -Wall -package ghc Main.hs -o Main | Builds the hsie import explorer with a GHC that Nix provides with its packages. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | whole_system | shell | port | port_in | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | . | postgrest-with-pg-18, -f, test/spec/fixtures/load.sql, postgrest-run | proposal | proposto | Starts a temporary Postgres 18 loaded with the spec fixtures and PostgREST in front of it on port 3000. | No file starts Postgres and PostgREST together; postgrest-with-pg-18 starts a temporary cluster with the fixtures, exports PGHOST and runs the command it is given, as postgrest-test-spec does, and postgrest-run starts the server against it. | yes | yes | 3000 | src/library/PostgREST/Config.hs:379 | default.nix:76, nix/tools/withTools.nix:21, nix/tools/withTools.nix:160, nix/tools/tests.nix:32, nix/tools/cabalTools.nix:75 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PGRST_CLIENT_ERROR_VERBOSITY | client-error-verbosity: how much error detail goes to API clients. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:366 |  |
| PGRST_DB_AGGREGATES_ENABLED | db-aggregates-enabled: allows aggregate functions in select. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:288 |  |
| PGRST_DB_ANON_ROLE | db-anon-role: database role used for requests without a JWT; without it such requests are refused. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no |  | `[{"where": "script", "at": "nix/tools/cabalTools.nix:67", "how": "literal"}]` |
| PGRST_DB_CHANNEL | db-channel: LISTEN channel for reload notifications. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:290 |  |
| PGRST_DB_CHANNEL_ENABLED | db-channel-enabled: turns the LISTEN listener on or off. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:291 | `[{"where": "script", "at": "test/io/conftest.py:68", "how": "literal"}]` |
| PGRST_DB_EXTRA_SEARCH_PATH | db-extra-search-path: schemas added to search_path of each request. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:292 |  |
| PGRST_DB_HOISTED_TX_SETTINGS | db-hoisted-tx-settings: role settings applied as transaction settings. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:542 |  |
| PGRST_DB_MAX_ROWS | db-max-rows: upper limit of rows returned by a request. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_MAX_ROWS | max-rows: older alias of db-max-rows. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_DB_PIPELINE_MODE | db-pipeline-mode: sends the request statements with libpq pipeline mode. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:297 |  |
| PGRST_DB_PLAN_ENABLED | db-plan-enabled: allows the execution plan media type. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:298 |  |
| PGRST_DB_POOL | db-pool: number of connections in the pool. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:299 | `[{"where": "script", "at": "nix/tools/cabalTools.nix:55", "how": "literal"}, {"where": "script", "at": "test/io/conftest.py:33", "how": "literal"}]` |
| PGRST_DB_POOL_ACQUISITION_TIMEOUT | db-pool-acquisition-timeout: seconds a request waits for a free connection. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:300 | `[{"where": "script", "at": "nix/tools/cabalTools.nix:56", "how": "literal"}]` |
| PGRST_DB_POOL_MAX_LIFETIME | db-pool-max-lifetime: seconds before a pooled connection is replaced. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:301 |  |
| PGRST_DB_POOL_TIMEOUT | db-pool-timeout: idle seconds before a pooled connection is closed. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:302 |  |
| PGRST_DB_POOL_MAX_IDLETIME | db-pool-max-idletime: alias of db-pool-timeout. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_DB_POOL_AUTOMATIC_RECOVERY | db-pool-automatic-recovery: retries the connection after losing the database. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:307 |  |
| PGRST_DB_PRE_REQUEST | db-pre-request: function called at the start of every request transaction. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_PRE_REQUEST | pre-request: older alias of db-pre-request. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_DB_PREPARED_STATEMENTS | db-prepared-statements: uses prepared statements (off behind transaction poolers). | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:313 |  |
| PGRST_DB_ROOT_SPEC | db-root-spec: function that answers the root path in place of the OpenAPI document. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_ROOT_SPEC | root-spec: older alias of db-root-spec. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_DB_SCHEMAS | db-schemas: schemas exposed as the API. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:393 | `[{"where": "script", "at": "nix/tools/withTools.nix:42", "how": "literal"}]` |
| PGRST_DB_SCHEMA | db-schema: older alias of db-schemas. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_DB_CONFIG | db-config: reads pgrst.* settings from the database. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:320 | `[{"where": "script", "at": "test/io/conftest.py:31", "how": "literal"}]` |
| PGRST_DB_PRE_CONFIG | db-pre-config: function whose settings feed the in-database configuration. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_DB_TX_END | db-tx-end: whether request transactions commit or roll back. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_DB_URI | db-uri: libpq connection string; it may carry the database password and can be read from a file with @path (src/library/PostgREST/Config.hs:603). | yes | postgrest | starts, tests | src/library/PostgREST/Config.hs:507, src/library/PostgREST/Config.hs:603 | no | src/library/PostgREST/Config.hs:324 | `[{"where": "script", "at": "nix/tools/withTools.nix:134", "how": "variable"}]` |
| PGRST_JWT_AUD | jwt-aud: audience a JWT must carry. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_JWT_ROLE_CLAIM_KEY | jwt-role-claim-key: JSPath of the claim that names the database role. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_ROLE_CLAIM_KEY | role-claim-key: older alias of jwt-role-claim-key. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_JWT_SECRET | jwt-secret: HMAC secret or JWK set that verifies JWTs, at least 32 characters (src/library/PostgREST/Config.hs:593), or @file. | yes | postgrest | starts, tests | src/library/PostgREST/Config.hs:507, src/library/PostgREST/Config.hs:554 | no |  | `[{"where": "script", "at": "nix/tools/cabalTools.nix:57", "how": "literal"}, {"where": "script", "at": "nix/tools/cabalTools.nix:88", "how": "literal"}, {"where": "script", "at": "nix/tools/loadtest.nix:108", "how": "literal"}, {"where": "script", "at": "test/memory/memory-tests.sh:14", "how": "literal"}]` |
| PGRST_JWT_SECRET_IS_BASE64 | jwt-secret-is-base64: decodes jwt-secret from base64. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:330 |  |
| PGRST_SECRET_IS_BASE64 | secret-is-base64: older alias of jwt-secret-is-base64. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_JWT_CACHE_MAX_ENTRIES | jwt-cache-max-entries: size of the decoded JWT cache. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:335 |  |
| PGRST_LOG_LEVEL | log-level: crit, error, warn, info or debug. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:436 | `[{"where": "script", "at": "test/io/conftest.py:32", "how": "literal"}]` |
| PGRST_LOG_QUERY | log-query: logs the SQL of each request. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:337 |  |
| PGRST_OPENAPI_MODE | openapi-mode: follow-privileges, ignore-privileges or disabled. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:419 |  |
| PGRST_OPENAPI_SECURITY_ACTIVE | openapi-security-active: adds the JWT security definition to the OpenAPI document. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:339 |  |
| PGRST_OPENAPI_SERVER_PROXY_URI | openapi-server-proxy-uri: public URL written in the OpenAPI document. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_SERVER_CORS_ALLOWED_ORIGINS | server-cors-allowed-origins: origins allowed by CORS; all when unset. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_SERVER_HOST | server-host: address the API binds to. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:545 | `[{"where": "script", "at": "test/io/postgrest.py:118", "how": "literal"}]` |
| PGRST_SERVER_PORT | server-port: TCP port of the API. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:379 | `[{"where": "script", "at": "test/io/postgrest.py:117", "how": "variable"}]` |
| PGRST_SERVER_REUSEPORT | server-reuseport: sets SO_REUSEPORT on the API socket. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:344 |  |
| PGRST_SERVER_TRACE_HEADER | server-trace-header: request header echoed back for tracing. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_SERVER_TIMING_ENABLED | server-timing-enabled: adds the Server-Timing response header. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:346 |  |
| PGRST_SERVER_UNIX_SOCKET | server-unix-socket: Unix socket path that replaces the TCP port. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no |  | `[{"where": "script", "at": "nix/tools/withTools.nix:262", "how": "variable"}, {"where": "script", "at": "test/io/postgrest.py:124", "how": "variable"}]` |
| PGRST_SERVER_UNIX_SOCKET_MODE | server-unix-socket-mode: permissions of the Unix socket file. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:405 |  |
| PGRST_URL_USE_LEGACY_TARGET_NAMES | url-use-legacy-target-names: keeps the older target naming in URLs. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:349 |  |
| PGRST_ADMIN_SERVER_HOST | admin-server-host: address of the admin server, server-host when unset. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no | src/library/PostgREST/Config.hs:353 |  |
| PGRST_ADMIN_SERVER_PORT | admin-server-port: port of the admin server (/live, /ready, /schema_cache, /metrics); off when unset. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no |  | `[{"where": "script", "at": "nix/tools/cabalTools.nix:58", "how": "literal"}, {"where": "script", "at": "test/io/postgrest.py:128", "how": "variable"}]` |
| PGRST_ADMIN_SERVER_UNIX_SOCKET | admin-server-unix-socket: Unix socket of the admin server. | no | postgrest | starts, tests | src/library/PostgREST/Config.hs:507 | no |  | `[{"where": "script", "at": "test/io/postgrest.py:133", "how": "variable"}]` |
| PGRST_ADMIN_SERVER_UNIX_SOCKET_MODE | admin-server-unix-socket-mode: permissions of the admin socket file. | no | postgrest | starts | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_INTERNAL_SCHEMA_CACHE_QUERY_SLEEP_BEFORE_QUERIES | internal setting that delays the schema cache queries, for tests. | no | postgrest | tests | src/library/PostgREST/Config.hs:507 | no |  |  |
| PGRST_INTERNAL_SCHEMA_CACHE_QUERY_SLEEP | internal setting that slows the schema cache load, for tests. | no | postgrest | tests | src/library/PostgREST/Config.hs:507 | no |  | `[{"where": "script", "at": "test/io/conftest.py:64", "how": "literal"}]` |
| PGHOST | libpq host or socket directory; postgrest-with-pg-XX points it at its temporary cluster. | no | postgrest | starts, tests | nix/tools/withTools.nix:62 | no |  | `[{"where": "script", "at": "nix/tools/withTools.nix:69", "how": "variable"}]` |
| PGUSER | libpq user name for the test cluster. | no | postgrest | starts, tests | nix/tools/withTools.nix:70 | no | nix/tools/withTools.nix:40 | `[{"where": "script", "at": "nix/tools/withTools.nix:40", "how": "literal"}]` |
| PGDATABASE | libpq database name of the test cluster. | no | postgrest | starts, tests | test/io/conftest.py:10 | no | nix/tools/withTools.nix:41 | `[{"where": "script", "at": "nix/tools/withTools.nix:41", "how": "literal"}]` |
| PGTZ | libpq time zone of the test sessions. | no | postgrest | tests | nix/tools/withTools.nix:43 | no | nix/tools/withTools.nix:43 | `[{"where": "script", "at": "nix/tools/withTools.nix:43", "how": "literal"}]` |
| PGOPTIONS | libpq session options of the test cluster (search_path). | no | postgrest | tests | nix/tools/withTools.nix:44 | no | nix/tools/withTools.nix:44 | `[{"where": "script", "at": "nix/tools/withTools.nix:44", "how": "literal"}]` |
| PGDATA | data directory of the temporary cluster started by pg_ctl. | no | postgrest | tests | nix/tools/withTools.nix:100 | no |  | `[{"where": "script", "at": "nix/tools/withTools.nix:68", "how": "variable"}]` |
| PGREPLICAHOST | host of the replica started with --replica, for the replica IO tests. | no | postgrest | tests | test/io/conftest.py:53 | no |  | `[{"where": "script", "at": "nix/tools/withTools.nix:132", "how": "variable"}]` |
| PGREPLICASLOT | replication slot of the test replica. | no | postgrest | tests | test/io/conftest.py:54 | no |  | `[{"where": "script", "at": "nix/tools/withTools.nix:133", "how": "variable"}]` |
| HPCTIXFILE | file where an HPC-instrumented postgrest writes its coverage counts. | no | postgrest | tests | test/io/postgrest.py:137 | no |  | `[{"where": "script", "at": "nix/tools/tests.nix:197", "how": "variable"}, {"where": "script", "at": "nix/overlays/checked-shell-script.nix:86", "how": "variable"}]` |
| FAKETIME_LIB | libfaketime library preloaded by postgrest-with-pgrst --faketime. | no | postgrest | tests | nix/tools/withTools.nix:253 | no | nix/tools/withTools.nix:253 |  |
| PGRST_CMD | PostgREST command that postgrest-with-pgrst starts (postgrest-run by default). | no | postgrest | tests | nix/tools/withTools.nix:264 | no | nix/tools/withTools.nix:254 |  |
| STACK_ROOT | Stack home kept in the workspace so it moves in and out of the FreeBSD VM. | no | postgrest | builds | .github/workflows/build.yaml:169 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yaml:139", "how": "variable"}]` |
| TARGET_BRANCH | branch the load test compares against its latest tag. | no | postgrest | tests | .github/workflows/test.yaml:166 | no |  | `[{"where": "ci", "at": ".github/workflows/test.yaml:164", "how": "variable"}]` |
| GITHUB_STEP_SUMMARY | runner file where the load test reports are appended. | no | postgrest | tests | .github/workflows/test.yaml:218 | no |  |  |
| GITHUB_PATH | runner file to which the Windows stack job appends the Postgres bin folder. | no | postgrest | builds | .github/workflows/build.yaml:130 | no |  |  |
| PGBIN | Postgres bin folder of the Windows runner, added to the path before the stack build. | no | postgrest | builds | .github/workflows/build.yaml:130 | no |  |  |
| GITHUB_BASE_REF | target branch of the pull request, from which commitlint checks the commits. | no | postgrest | tests | .github/workflows/check.yaml:57 | no |  | `[{"where": "ci", "at": ".github/workflows/check.yaml:54", "how": "variable"}]` |
| GITHUB_REF_NAME | pushed tag, checked against the version in postgrest.cabal and used to name the release and images. | no | postgrest | release | .github/workflows/release.yaml:39 | no |  |  |
| GITHUB_REPOSITORY | owner/name of the repository, lowercased into the ghcr.io image name. | no | postgrest | release | .github/workflows/release.yaml:211 | no |  |  |
| TOOLS | Nix attributes of the toolbox that the setup-nix action installs with nix-env. | no | postgrest | prepares, tests, builds | .github/actions/setup-nix/action.yaml:27 | no |  | `[{"where": "ci", "at": ".github/actions/setup-nix/action.yaml:26", "how": "reference"}]` |
| GH_TOKEN | GitHub App token used by gh and git in the bot steps (version bump, bot identity). | yes | postgrest | release | .github/workflows/bump-version.yaml:32 | no |  | `[{"where": "ci", "at": ".github/workflows/bump-version.yaml:32", "how": "reference"}, {"where": "ci", "at": ".github/actions/configure-bot/action.yaml:38", "how": "reference"}]` |
| CI_BOT_NAME | name of the GitHub App bot whose identity git takes. | no | postgrest | release | .github/actions/configure-bot/action.yaml:41 | no |  | `[{"where": "ci", "at": ".github/actions/configure-bot/action.yaml:39", "how": "reference"}]` |
| CI_BOT_ID | user id of the bot, written into the git commit email. | no | postgrest | release | .github/actions/configure-bot/action.yaml:44 | no |  | `[{"where": "script", "at": ".github/actions/configure-bot/action.yaml:41", "how": "variable"}]` |
| CACHIX_AUTH_TOKEN | Cachix token that lets CI push to the postgrest binary cache. | yes | postgrest | prepares, tests, builds | .github/workflows/test.yaml:55, .github/workflows/build.yaml:55, .github/workflows/docs.yaml:39, .github/workflows/check.yaml:31, .github/workflows/release.yaml:21, .github/workflows/bump-version.yaml:27, .github/workflows/linkcheck.yaml:21 | no |  | `[{"where": "ci", "at": ".github/workflows/test.yaml:55", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build.yaml:55", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci.yaml:16", "how": "secret"}]` |
| CODECOV_TOKEN | Codecov upload token. | yes | postgrest | tests | .github/workflows/test.yaml:66 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:31", "how": "secret"}]` |
| POSTGREST_SSH_KEY | SSH key given to the checkout of the tag job, which pushes the version or devel tag. | yes | postgrest | release | .github/workflows/ci.yaml:57 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:57", "how": "secret"}]` |
| RELEASE_ENABLED | repository variable that enables the tag job. | no | postgrest | release | .github/workflows/ci.yaml:47 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:47", "how": "variable"}]` |
| GITHUB_TOKEN | token gh uses to create the GitHub release. | yes | postgrest | release | .github/workflows/release.yaml:94 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:94", "how": "secret"}]` |
| DOCKER_REPO | Docker Hub repository the release images are pushed to. | no | postgrest | release | .github/workflows/release.yaml:150 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:128", "how": "variable"}]` |
| DOCKER_USER | Docker Hub user that logs in to push the images. | no | postgrest | release | .github/workflows/release.yaml:144 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:144", "how": "variable"}]` |
| DOCKER_PASS | Docker Hub password of DOCKER_USER. | yes | postgrest | release | .github/workflows/release.yaml:145 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:145", "how": "secret"}]` |
| POSTGREST_CI_APP_ID | id of the GitHub App the backport workflow acts as. | no | postgrest | release | .github/workflows/backport.yaml:36 | no |  | `[{"where": "ci", "at": ".github/workflows/backport.yaml:36", "how": "variable"}]` |
| POSTGREST_CI_PRIVATE_KEY | private key of the GitHub App used by the backport workflow. | yes | postgrest | release | .github/workflows/backport.yaml:37 | no |  | `[{"where": "ci", "at": ".github/workflows/backport.yaml:37", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| postgrest |  | token | lookup hAuthorization (requestHeaders req) | Bearer JWT signed with jwt-secret whose role claim names a database role created by the fixtures; postgrest-gen-jwt (nix/tools/devTools.nix:211) makes one. Without a token the request runs as db-anon-role. | src/library/PostgREST/ApiRequest.hs:175 | src/library/PostgREST/Auth/Jwt.hs:115 | `{"from": "fixture", "env": ["PGRST_JWT_SECRET"], "at": "test/spec/fixtures/roles.sql:4", "user": "postgrest_test_author", "documented_in": "nix/tools/devTools.nix:211"}` | JWT authentication and role switch, Table and view read, Row insert, update, upsert and delete, Database function call |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The concrete API paths and their columns, filters and relationships are not modelled one by one | Every /{relation} and /rpc/{function} path is created at run time from the tables, views and functions of the schemas in db-schemas (src/library/PostgREST/ApiRequest.hs:177-186); the repository holds only test fixtures, so the map keeps the three generic endpoint groups |
| static/ (sponsor images) and vendor/ (vendored hasql test files) are not members of any node | static/ holds only README images; vendor/ holds the upstream hasql test sources kept beside the internal library and is not built by postgrest.cabal |
| The NixOS module test (nixpkgs-nixos-test) is not modelled | default.nix:216 takes it from nixpkgs, outside the repository |
| Benchmarks and load tests (test/load, test/pgbench, the loadtest-pool benchmark) are inside Test suites with no flow of their own | They measure throughput against a running server and change no state of the system |

### Of the graph

| what | class |
| --- | --- |
| The concrete API paths are created at run time from the schema cache: every table or view of db-schemas becomes /{relation} and every function /rpc/{function} (src/library/PostgREST/ApiRequest.hs:177-186), so the routes are modelled as three generic patterns plus the four admin paths | dynamic_url |
| Every configuration key is also readable as PGRST_<KEY> with dashes turned into underscores (src/library/PostgREST/Config.hs:513), as a pgrst.<key> database setting (src/library/PostgREST/Config.hs:514) and from the configuration file; the alias keys (max-rows, db-pool-max-idletime, pre-request, root-spec, db-schema, role-claim-key, secret-is-base64) are listed only in commands.json | note |
| PGRST_APP_SETTINGS_* variables are open-ended: any suffix becomes an app.settings.* transaction setting (src/library/PostgREST/Config.hs:376) | note |
| The admin routes are served only when admin-server-port or admin-server-unix-socket is set, on a second socket (src/library/PostgREST/App.hs:94) | note |
| Only one IO test file is listed under entry_points.test: test/io holds the pytest suite with many test_*.py files, fixtures and snapshot files | not_enumerated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| postgrest | A literal JWT secret default is written at nix/tools/cabalTools.nix:57 and nix/tools/cabalTools.nix:88. | Development scripts set PGRST_JWT_SECRET to a fixed test value; the value is not copied here. | secret_in_source |
| postgrest | A literal JWT secret is written at nix/tools/loadtest.nix:108 and nix/tools/loadtest.nix:115. | The load test scripts sign requests with a fixed test secret; the value is not copied here. | secret_in_source |
| postgrest | A literal JWT secret is written at test/memory/memory-tests.sh:14 and test/io/config.py:14. | Test helpers use fixed test secrets; the values are not copied here. | secret_in_source |
| postgrest | Load tests postgrest-loadtest-against (.github/workflows/test.yaml:171) and postgrest-loadtest-pool (.github/workflows/test.yaml:218). | They measure throughput with vegeta and report to the step summary; they are benchmarks, not tests with a pass result per case. | other_kind |
| postgrest | Checks treefmt --ci (.github/workflows/check.yaml:34), hsie check-aliases (.github/workflows/check.yaml:36), postgrest-commitlint (.github/workflows/check.yaml:60), nix flake check (.github/workflows/test.yaml:241) and the docs spellcheck and dictcheck (.github/workflows/docs.yaml:58). | Formatting, lint and spelling checks are not tests, builds or starts. | other_kind |
| postgrest | Release steps: postgrest-release --skip-confirmation (.github/workflows/bump-version.yaml:33), gh release create (.github/workflows/release.yaml:112), docker push to Docker Hub and ghcr.io (.github/workflows/release.yaml:150), postgrest-push-cachix (nix/tools/devTools.nix:63). | Publishing is not one of the command kinds. | other_kind |
| postgrest-docs | postgrest-docs-serve (nix/tools/docs.nix:110) names no port. | The live-reload server takes its default port, which no file of the repository writes. | port_not_declared |
| postgrest-docs | The documentation has spelling and link checks but no test suite. | docs.yaml runs build, spellcheck and dictcheck only. | no_tests |
| hsie | hsie has no test suite. | nix/hsie/default.nix only compiles Main.hs. | no_tests |
| postgrest-docs | The Documentation site has no UI tests. | docs.yaml runs the build, spellcheck and dictcheck and linkcheck.yaml checks external links; no test drives the pages in a browser. | no_ui_tests |
| postgrest | The NixOS test of the package (default.nix:216) lives in nixpkgs. | Its code is not in this repository. | outside_repository |
| postgrest | PGRST_APP_SETTINGS_* variables are open-ended (src/library/PostgREST/Config.hs:376). | Any suffix becomes an app.settings.* transaction setting, so the names cannot be listed. | not_established |
