# OpenFGA (`openfga`)

Written by `python tests/references/case_pages.py` from the references in `examples/openfga/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/openfga/openfga |
| commit | a6d23adba6a686d94d337958816559acb191f4c1 |
| licence | Apache-2.0 |
| why | Single Go module running a Zanzibar-style authorization server: a gRPC API (OpenFGA and AuthZEN services) with an in-process grpc-gateway HTTP API whose route contract lives in the external openfga/api proto module, four pluggable datastores (memory, Postgres, MySQL, SQLite) with goose migrations, OIDC or preshared-key authentication, an embedded deprecated Playground page that frames play.fga.dev, and a cobra CLI (run, migrate, validate-models, version). |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 72 |
| flows | 26 |
| flow steps | 143 |
| modules | 1 |
| entry points | 42 |
| routes joined to callers | 30 |
| external calls | 15 |
| stores | 5 |
| declared commands | 34 |
| proposed commands | 0 |
| environment variables | 173 |
| of which secret | 16 |
| logins | 4 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OpenFGA | altro |  |  |  | Relationship-based authorization server: one Go binary with run, migrate, validate-models and version subcommands that serves a gRPC and HTTP permission API over pluggable datastores. | cmd, pkg, internal, assets, telemetry, go.mod | `[{"at": "go.mod:1", "has": "module github.com/openfga/openfga"}, {"at": "cmd/openfga/main.go:17", "has": "rootCmd.AddCommand(runCmd)"}]` |  |  |  |  |  |
| Authorization server | servizio o API |  | OpenFGA |  | The `openfga run` process: a gRPC server on 0.0.0.0:8081 registering the OpenFGA, AuthZEN, health and reflection services, plus optional HTTP gateway, playground, metrics and profiler listeners. | cmd/run, pkg/server/server.go, pkg/server/config | `[{"at": "cmd/run/run.go:1141", "has": "grpc.NewServer(serverOpts...)"}, {"at": "pkg/server/config/config.go:893", "has": "0.0.0.0:8081"}]` |  |  |  |  |  |
| Command-line interface | altro |  | OpenFGA |  | Cobra root command that reads flags, OPENFGA_-prefixed environment variables and config.yaml and dispatches to the subcommands. | cmd/openfga, cmd/root.go, cmd/util | `[{"at": "cmd/openfga/main.go:20", "has": "rootCmd.AddCommand(migrateCmd)"}, {"at": "cmd/root.go:23", "has": "viper.SetEnvPrefix(\"OPENFGA\")"}]` |  |  |  |  |  |
| Migration command | altro |  | Command-line interface |  | `openfga migrate` applies the embedded goose schema migrations of the chosen SQL engine up or down to a target version. | cmd/migrate, pkg/storage/migrate | `[{"at": "cmd/migrate/migrate.go:29", "has": "Use:   \"migrate\""}, {"at": "cmd/migrate/migrate.go:82", "has": "migrate.RunMigrations(cfg)"}]` |  |  |  |  |  |
| Model validation command | altro |  | Command-line interface |  | Beta `openfga validate-models` command that pages through every store and authorization model of a SQL datastore and prints the validation results as JSON. | cmd/validatemodels | `[{"at": "cmd/validatemodels/validate_models.go:27", "has": "validate-models"}, {"at": "cmd/validatemodels/validate_models.go:82", "has": "ValidateAllAuthorizationModels(ctx, db)"}]` |  |  |  |  |  |
| Version command | altro |  | Command-line interface |  | `openfga version` logs the build version, commit and date injected at link time. | cmd/version.go | `[{"at": "cmd/version.go:14", "has": "\"version\""}, {"at": "cmd/version.go:26", "has": "build.Version"}]` |  |  |  |  |  |
| HTTP gateway | gateway |  | Authorization server |  | grpc-gateway mux on 0.0.0.0:8080 that translates the HTTP/JSON API into calls to the local gRPC server, with a /healthz endpoint and CORS. | cmd/run/run.go::ServerContext.runHTTPServer | `[{"at": "cmd/run/run.go:785", "has": "RegisterOpenFGAServiceHandler"}, {"at": "pkg/server/config/config.go:899", "has": "0.0.0.0:8080"}]` |  |  |  |  |  |
| Store API | servizio o API |  | Authorization server |  | CreateStore, GetStore, ListStores and DeleteStore RPCs. | pkg/server/stores.go | `[{"at": "pkg/server/stores.go:22", "has": "func (s *Server) CreateStore"}, {"at": "pkg/server/stores.go:112", "has": "func (s *Server) ListStores"}]` |  |  |  |  |  |
| Authorization model API | servizio o API |  | Authorization server |  | WriteAuthorizationModel, ReadAuthorizationModel and ReadAuthorizationModels RPCs. | pkg/server/authorization_models.go | `[{"at": "pkg/server/authorization_models.go:53", "has": "func (s *Server) WriteAuthorizationModel"}]` |  |  |  |  |  |
| Relationship tuple API | servizio o API |  | Authorization server |  | Write, Read and ReadChanges RPCs over the relationship tuples of a store. | pkg/server/write.go, pkg/server/read.go, pkg/server/read_changes.go | `[{"at": "pkg/server/write.go:26", "has": "func (s *Server) Write"}, {"at": "pkg/server/read_changes.go:19", "has": "func (s *Server) ReadChanges"}]` |  |  |  |  |  |
| Query API | servizio o API |  | Authorization server |  | Check, BatchCheck, Expand, ListObjects, StreamedListObjects and ListUsers RPCs that answer authorization questions. | pkg/server/check.go, pkg/server/batch_check.go, pkg/server/expand.go, pkg/server/list_objects.go, pkg/server/list_users.go | `[{"at": "pkg/server/check.go:37", "has": "func (s *Server) Check"}, {"at": "pkg/server/list_objects.go:32", "has": "func (s *Server) ListObjects"}]` |  |  |  |  |  |
| Assertion API | servizio o API |  | Authorization server |  | WriteAssertions and ReadAssertions RPCs storing test assertions attached to an authorization model. | pkg/server/assertions.go | `[{"at": "pkg/server/assertions.go:22", "has": "func (s *Server) WriteAssertions"}]` |  |  |  |  |  |
| AuthZEN API | servizio o API |  | Authorization server |  | Experimental AuthZEN access evaluation, search and discovery endpoints, enabled per store by a feature flag and translated into Check, BatchCheck and ListUsers calls. | pkg/server/authzen.go, pkg/server/authzen_configuration.go | `[{"at": "cmd/run/run.go:1143", "has": "RegisterAuthZenServiceServer"}, {"at": "pkg/server/authzen.go:83", "has": "serverconfig.ExperimentalAuthZen"}]` |  |  |  |  |  |
| Health check | servizio o API |  | Authorization server |  | gRPC health service that reports SERVING when the datastore answers IsReady. | pkg/server/health | `[{"at": "cmd/run/run.go:1145", "has": "RegisterHealthServer"}, {"at": "pkg/server/health/health.go:31", "has": "func (o *Checker) Check"}]` |  |  |  |  |  |
| Authentication middleware | autenticazione |  | Authorization server |  | gRPC auth interceptor that runs the configured authenticator (none, preshared or oidc) on every request and stores the claims in the context. | internal/middleware/authn, internal/authn/authn.go | `[{"at": "cmd/run/run.go:647", "has": "authnmw.AuthFunc(authenticator)"}, {"at": "cmd/run/run.go:558", "has": "switch config.Authn.Method"}]` |  |  |  |  |  |
| Preshared key authenticator | autenticazione |  | Authentication middleware |  | Checks the Bearer token against the SHA-256 hashes of the configured preshared keys with a constant-time comparison. | internal/authn/presharedkey | `[{"at": "internal/authn/presharedkey/presharedkey.go:38", "has": "AuthFromMD(ctx, \"Bearer\")"}, {"at": "internal/authn/presharedkey/presharedkey.go:50", "has": "ConstantTimeCompare"}]` |  |  |  |  |  |
| OIDC token authenticator | autenticazione |  | Authentication middleware |  | Validates the Bearer JWT against the issuer's JWKS discovered from its OpenID configuration, checking issuer, audience, subjects and client ID claims. | internal/authn/oidc | `[{"at": "internal/authn/oidc/oidc.go:109", "has": "jwtParser.Parse(authHeader"}, {"at": "internal/authn/oidc/oidc.go:213", "has": "/.well-known/openid-configuration"}]` |  |  |  |  |  |
| Access control | autenticazione |  | Authorization server |  | Optional experimental access control that authorizes each API call by running Check and ListObjects for the caller's client ID against a dedicated access-control store and model. | internal/authz | `[{"at": "pkg/server/server.go:1142", "has": "s.authorizer.Authorize"}, {"at": "internal/authz/authz.go:405", "has": "a.server.Check(ctx, req)"}]` |  |  |  |  |  |
| Check engine | altro |  | Authorization server |  | Graph resolver that decides whether a user has a relation with an object by walking the model's rewrites and reading tuples. | internal/graph, internal/check, pkg/server/commands/check_command.go | `[{"at": "pkg/server/check.go:178", "has": "commands.NewCheckCommand("}, {"at": "pkg/server/commands/check_command.go:150", "has": "ResolveCheck"}]` |  |  |  |  |  |
| List objects engine | altro |  | Authorization server |  | Reverse expansion and pipeline engine that lists the objects of a type a user has a relation with. | pkg/server/commands/list_objects.go, pkg/server/commands/reverseexpand, internal/listobjects | `[{"at": "pkg/server/list_objects.go:79", "has": "commands.NewListObjectsQuery("}, {"at": "pkg/server/commands/list_objects.go:603", "has": "pipeline.NewBuilder"}]` |  |  |  |  |  |
| List users engine | altro |  | Authorization server |  | Expansion engine that lists the users having a relation with an object. | pkg/server/commands/listusers | `[{"at": "pkg/server/list_users.go:83", "has": "listusers.NewListUsersQuery"}]` |  |  |  |  |  |
| Expand query | altro |  | Authorization server |  | Builds the userset tree of a relation on an object one level deep. | pkg/server/commands/expand.go | `[{"at": "pkg/server/expand.go:54", "has": "commands.NewExpandQuery"}]` |  |  |  |  |  |
| Type system and model validation | altro |  | Authorization server |  | Parses and validates authorization models and resolves the model of a request into a type system. | pkg/typesystem | `[{"at": "pkg/server/commands/write_authzmodel.go:84", "has": "typesystem.NewAndValidate"}, {"at": "pkg/server/server.go:1085", "has": "resolveTypesystem"}]` |  |  |  |  |  |
| Authorization model cache | altro |  | Authorization server |  | In-memory caches of immutable authorization models and of their resolved type systems. | pkg/storage/storagewrappers/model_caching.go, pkg/typesystem/resolver.go | `[{"at": "pkg/server/server.go:1009", "has": "NewCachedOpenFGADatastore"}, {"at": "pkg/server/server.go:1029", "has": "MemoizedTypesystemResolverFunc"}]` |  |  |  |  |  |
| Query and iterator caches | altro |  | Authorization server |  | Per-request datastore wrappers that bound concurrent reads and cache check results and tuple iterators. | pkg/storage/storagewrappers/request.go | `[{"at": "pkg/server/commands/check_command.go:129", "has": "NewRequestStorageWrapperWithCache"}, {"at": "pkg/storage/storagewrappers/request.go:52", "has": "NewCachedDatastore"}]` |  |  |  |  |  |
| Cache controller | altro |  | Authorization server |  | Reads the latest changelog entry of a store to decide when cached check results and iterators are stale. | internal/cachecontroller | `[{"at": "internal/cachecontroller/cache_controller.go:150", "has": "DetermineInvalidationTime"}, {"at": "internal/cachecontroller/cache_controller.go:205", "has": "c.ds.ReadChanges"}]` |  |  |  |  |  |
| Playground page | schermata |  | Authorization server | Browser | Deprecated local page on port 3000 that frames the hosted playground and points it at this server's HTTP API; it runs only with authentication method none. | assets/playground/index.html, cmd/run/run.go::ServerContext.runPlaygroundServer | `[{"at": "cmd/run/run.go:858", "has": "assets.EmbedPlayground"}, {"at": "cmd/run/run.go:850", "has": "authMethod != \"none\""}]` |  |  |  |  |  |
| Metrics endpoint | servizio o API |  | Authorization server |  | Prometheus /metrics listener on 0.0.0.0:2112 exposing gRPC and datastore metrics. | cmd/run/run.go::promhttp.Handler | `[{"at": "cmd/run/run.go:1044", "has": "mux.Handle(\"/metrics\", promhttp.Handler())"}, {"at": "pkg/server/config/config.go:941", "has": "0.0.0.0:2112"}]` |  |  |  |  |  |
| Profiler endpoint | servizio o API |  | Authorization server |  | Optional pprof listener on :3001. | cmd/run/run.go::pprof.Index | `[{"at": "cmd/run/run.go:1019", "has": "/debug/pprof/"}, {"at": "pkg/server/config/config.go:937", "has": ":3001"}]` |  |  |  |  |  |
| Tracing exporter | altro |  | Authorization server |  | OpenTelemetry tracer provider exporting spans over OTLP gRPC, sampled by ratio. | internal/telemetry | `[{"at": "cmd/run/run.go:479", "has": "telemetry.MustNewTracerProvider"}, {"at": "internal/telemetry/tracing.go:171", "has": "otlptracegrpc.New"}]` |  |  |  |  |  |
| Authorization datastore | database |  | OpenFGA |  | Pluggable storage of stores, models, tuples, changelog and assertions, chosen by the datastore engine setting (memory by default, or postgres, mysql, sqlite). | pkg/storage, assets/assets.go | `[{"at": "cmd/run/run.go:521", "has": "switch config.Datastore.Engine"}, {"at": "pkg/server/config/config.go:882", "has": "\"memory\""}]` |  |  |  |  |  |
| In-memory datastore | database |  | Authorization datastore |  | Default process-local datastore; its data is lost on restart. | pkg/storage/memory | `[{"at": "pkg/storage/memory/memory.go:168", "has": "func New("}, {"at": "cmd/run/run.go:529", "has": "memory.New(opts...)"}]` |  |  |  |  |  |
| Postgres adapter | altro |  | Authorization datastore |  | Datastore implementation on a pgx connection pool, with an optional secondary read pool. | pkg/storage/postgres | `[{"at": "pkg/storage/postgres/postgres.go:230", "has": "func New(uri string"}]` |  |  |  |  |  |
| MySQL adapter | altro |  | Authorization datastore |  | Datastore implementation on database/sql with the MySQL driver. | pkg/storage/mysql | `[{"at": "pkg/storage/mysql/mysql.go:72", "has": "sql.Open(\"mysql\", uri)"}]` |  |  |  |  |  |
| SQLite adapter | altro |  | Authorization datastore |  | Datastore implementation on a SQLite database file. | pkg/storage/sqlite | `[{"at": "pkg/storage/sqlite/sqlite.go:111", "has": "sql.Open(\"sqlite\", uri)"}]` |  |  |  |  |  |
| Schema migrations | altro |  | Authorization datastore |  | Embedded goose SQL migrations per engine (postgres, mysql, sqlite). | assets/migrations | `[{"at": "pkg/storage/migrate/migrate.go:130", "has": "goose.SetBaseFS(assets.EmbedMigrations)"}]` |  |  |  |  |  |
| Stores | entità |  | Authorization datastore |  | Store table: id, name and soft-delete timestamp of each tenant store. | assets/migrations/postgres/001_initialize_schema.sql, pkg/storage/postgres/postgres.go::Datastore.CreateStore | `[{"at": "assets/migrations/postgres/001_initialize_schema.sql:26", "has": "CREATE TABLE store"}]` |  |  |  |  |  |
| Authorization models | entità |  | Authorization datastore |  | Immutable authorization model versions of each store. | assets/migrations/postgres/001_initialize_schema.sql, pkg/storage/postgres/postgres.go::Datastore.WriteAuthorizationModel | `[{"at": "assets/migrations/postgres/001_initialize_schema.sql:18", "has": "CREATE TABLE authorization_model"}]` |  |  |  |  |  |
| Relationship tuples | entità |  | Authorization datastore |  | Tuple table of object, relation and user with optional condition. | assets/migrations/postgres/001_initialize_schema.sql, pkg/storage/postgres/postgres.go::Datastore.ReadUserTuple | `[{"at": "assets/migrations/postgres/001_initialize_schema.sql:2", "has": "CREATE TABLE tuple"}]` |  |  |  |  |  |
| Changelog | entità |  | Authorization datastore |  | Append-only log of tuple writes and deletes, read by ReadChanges and the cache controller. | assets/migrations/postgres/001_initialize_schema.sql, pkg/storage/postgres/postgres.go::Datastore.ReadChanges | `[{"at": "assets/migrations/postgres/001_initialize_schema.sql:41", "has": "CREATE TABLE changelog"}]` |  |  |  |  |  |
| Assertions | entità |  | Authorization datastore |  | Assertions stored per store and authorization model. | assets/migrations/postgres/001_initialize_schema.sql, pkg/storage/postgres/postgres.go::Datastore.WriteAssertions | `[{"at": "assets/migrations/postgres/001_initialize_schema.sql:34", "has": "CREATE TABLE assertion"}]` |  |  |  |  |  |
| Test suite | altro |  | OpenFGA |  | Go unit, storage, matrix, functional and Docker tests; storage tests start MySQL and Postgres containers. | tests, pkg/testfixtures, internal/mocks, assets/tests | `[{"at": "Makefile:108", "has": "go test -race"}, {"at": "tests/functional_test.go:50", "has": "client.CreateStore("}]` |  |  |  |  |  |
| Container image | altro |  | OpenFGA |  | Two-stage image that builds the static openfga binary with grpc_health_probe and runs it as the entrypoint. | Dockerfile, Dockerfile.goreleaser | `[{"at": "Dockerfile:17", "has": "go build -o /bin/openfga ./cmd/openfga"}, {"at": "Dockerfile:32", "has": "ENTRYPOINT [\"/openfga\"]"}]` |  |  |  |  |  |
| Local compose stack | altro |  | OpenFGA |  | Docker Compose files running Postgres, a migrate job and the server, with an override adding the OpenTelemetry Collector, Jaeger, Prometheus and Grafana. | docker-compose.yaml, docker-compose.override.yaml, telemetry | `[{"at": "docker-compose.yaml:19", "has": "migrate:"}, {"at": "docker-compose.override.yaml:21", "has": "otel/opentelemetry-collector"}]` |  |  |  |  |  |
| Release packaging | altro |  | OpenFGA |  | GoReleaser configuration that builds the binaries and multi-arch images for Docker Hub and GHCR. | .goreleaser.yaml, .goreleaser-nightly.yaml | `[{"at": ".goreleaser.yaml:11", "has": "main: ./cmd/openfga"}, {"at": ".goreleaser.yaml:33", "has": "dockerfile: Dockerfile.goreleaser"}]` |  |  |  |  |  |
| Repository automation | altro |  | OpenFGA | Github Actions | GitHub Actions workflows for pull request checks, main branch tests, releases and security scanning. | .github/workflows | `[{"at": ".github/workflows/pull_request.yaml:59", "has": "make test-unit"}]` |  |  |  |  |  |
| Pull request checks | altro |  | Repository automation |  | Lint, unit, storage, matrix, Docker and benchmark tests, govulncheck and a GoReleaser dry run on every pull request. | .github/workflows/pull_request.yaml | `[{"at": ".github/workflows/pull_request.yaml:240", "has": "make test-docker"}, {"at": ".github/workflows/pull_request.yaml:201", "has": "--snapshot"}]` |  |  |  |  |  |
| Main branch tests | altro |  | Repository automation |  | Unit, storage, matrix and benchmark tests on pushes to main with coverage upload. | .github/workflows/main.yaml | `[{"at": ".github/workflows/main.yaml:37", "has": "make test-unit"}]` |  |  |  |  |  |
| Release workflows | altro |  | Repository automation |  | Tag-triggered GoReleaser release with image scanning and SLSA provenance, nightly images, release tagging and the Helm chart bump. | .github/workflows/release.yaml, .github/workflows/release-nightly.yaml, .github/workflows/create-release-tag.yaml, .github/workflows/create-helm-release-pr.yaml | `[{"at": ".github/workflows/release.yaml:66", "has": "release --clean --config .goreleaser.yaml"}, {"at": ".github/workflows/release-nightly.yaml:40", "has": ".goreleaser-nightly.yaml"}]` |  |  |  |  |  |
| Security scanning | altro |  | Repository automation |  | CodeQL analysis and OpenSSF Scorecard workflows. | .github/workflows/codeql.yml, .github/workflows/scorecard.yml | `[{"at": ".github/workflows/codeql.yml:77", "has": "codeql-action/init"}]` |  |  |  |  |  |
| Operator | attore | external |  |  | Person who configures and runs the server and its datastore migrations. |  | `[{"at": "cmd/run/run.go:127", "has": "NewRunCommand"}, {"at": "cmd/migrate/migrate.go:30", "has": "Run database schema migrations"}]` | cmd/run/run.go:127, cmd/migrate/migrate.go:30 |  |  |  |  |
| Client application | attore | external |  |  | Application or SDK that calls the gRPC or HTTP API to manage stores, models and tuples and to ask authorization questions. |  | `[{"at": "tests/functional_test.go:83", "has": "client.Check("}]` | tests/functional_test.go:83 |  |  |  |  |
| Developer | attore | external |  |  | Contributor who builds, tests and runs the server locally with the Makefile. |  | `[{"at": "Makefile:158", "has": "dev-run:"}]` | Makefile:158 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser that opens the playground page. |  | `[{"at": "cmd/run/run.go:886", "has": "mux.Handle(\"/\""}]` | cmd/run/run.go:886 |  |  |  |  |
| Configuration file | filesystem | external |  |  | Optional config.yaml that every subcommand reads at start from /etc/openfga, $HOME/.openfga or the working folder, below flags and OPENFGA_ variables. |  | `[{"at": "cmd/root.go:20", "has": "viper.SetConfigName(\"config\")"}, {"at": "cmd/run/run.go:406", "has": "viper.ReadInConfig()"}]` | cmd/root.go:20, cmd/root.go:27, cmd/run/run.go:406 |  |  |  |  |
| TLS certificate files | filesystem | external |  |  | Certificate and key files of the gRPC and HTTP servers when TLS is enabled, watched and reloaded while the server runs. |  | `[{"at": "cmd/run/flags.go:35", "has": "OPENFGA_GRPC_TLS_CERT"}, {"at": "cmd/run/run.go:1257", "has": "certwatcher.New(certPath, keyPath)"}]` | cmd/run/flags.go:35, cmd/run/run.go:1257 |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL server used when the datastore engine is postgres; also the database of the local compose stack. |  | `[{"at": "cmd/run/run.go:536", "has": "postgres.New(config.Datastore.URI"}, {"at": "docker-compose.yaml:3", "has": "postgres:17"}]` | cmd/run/run.go:536, docker-compose.yaml:3 | postgresql | provider | SQL datastore engine | pgx connection pool to the datastore URI |
| Mysql | database | external |  |  | MySQL server used when the datastore engine is mysql. |  | `[{"at": "cmd/run/run.go:531", "has": "mysql.New(config.Datastore.URI"}, {"at": "pkg/testfixtures/storage/mysql.go:24", "has": "mysql:8"}]` | cmd/run/run.go:531, pkg/testfixtures/storage/mysql.go:24 | mysql | provider | SQL datastore engine | database/sql connection to the datastore URI |
| SQLite | database | external |  |  | SQLite database file used when the datastore engine is sqlite. |  | `[{"at": "cmd/run/run.go:541", "has": "sqlite.New(config.Datastore.URI"}]` | cmd/run/run.go:541 | sqlite | provider | file datastore engine | embedded driver on a local database file |
| OpenID Connect provider | autenticazione | external |  |  | Identity provider whose issuer, audience and JWKS validate client tokens when the authentication method is oidc. |  | `[{"at": "internal/authn/oidc/oidc.go:214", "has": "http.NewRequest(\"GET\", wellKnown, nil)"}, {"at": "internal/authn/oidc/oidc.go:200", "has": "keyfunc.Get(oidc.JwksURI"}]` | internal/authn/oidc/oidc.go:214, internal/authn/oidc/oidc.go:200 |  | provider | token issuer | HTTPS discovery document and JWKS fetched by the server |
| OpenFGA Playground | applicazione | external |  |  | Hosted playground at play.fga.dev that the local page frames, passing it this server's HTTP address. |  | `[{"at": "assets/playground/index.html:12", "has": "play.fga.dev/sandbox/"}]` | assets/playground/index.html:12 | openfga | provider | hosted playground web application | iframe loaded by the local playground page |
| OpenTelemetry Collector | servizio o API | external |  |  | Collector of the compose override that receives OTLP spans, forwards them to Jaeger and scrapes the server's metrics. |  | `[{"at": "docker-compose.override.yaml:15", "has": "otel-collector:4317"}, {"at": "telemetry/otel-collector-config.yaml:17", "has": "openfga:2112"}]` | docker-compose.override.yaml:15, telemetry/otel-collector-config.yaml:17 | otel-collector | provider | trace and metrics pipeline | OTLP gRPC export from the server; Prometheus scrape of the metrics endpoint |
| Jaeger | servizio o API | external |  |  | Trace backend of the compose override. |  | `[{"at": "docker-compose.override.yaml:30", "has": "jaegertracing/all-in-one"}, {"at": "telemetry/otel-collector-config.yaml:25", "has": "jaeger:4317"}]` | docker-compose.override.yaml:30, telemetry/otel-collector-config.yaml:25 | jaeger | provider | trace storage and UI | OTLP gRPC from the collector |
| Prometheus | servizio o API | external |  |  | Metrics backend of the compose override. |  | `[{"at": "docker-compose.override.yaml:49", "has": "prom/prometheus"}, {"at": "telemetry/prometheus/prometheus.yml:10", "has": "otel-collector:2113"}]` | docker-compose.override.yaml:49, telemetry/prometheus/prometheus.yml:10 | prometheus | provider | metrics storage | scrapes the collector's Prometheus exporter |
| Grafana | servizio o API | external |  |  | Dashboards of the compose override, reading Prometheus. |  | `[{"at": "docker-compose.override.yaml:63", "has": "grafana/grafana"}, {"at": "telemetry/grafana/provisioning/datasources/datasources.yml:5", "has": "http://prometheus:9090"}]` | docker-compose.override.yaml:63, telemetry/grafana/provisioning/datasources/datasources.yml:5 | grafana | provider | metrics dashboards | Prometheus datasource |
| Github Actions | servizio o API | external |  |  | Runs the repository workflows. |  | `[{"at": ".github/workflows/pull_request.yaml:59", "has": "make test-unit"}]` | .github/workflows/pull_request.yaml:59 | github.actions | provider | CI and release runner | workflow files in .github/workflows |
| Codecov | servizio o API | external |  |  | Receives the coverage files of the unit, storage and matrix tests. |  | `[{"at": ".github/workflows/pull_request.yaml:62", "has": "codecov/codecov-action"}]` | .github/workflows/pull_request.yaml:62 | codecov | piattaforma di integrazione | coverage reports | codecov-action upload with CODECOV_TOKEN |
| Docker Hub | servizio o API | external |  |  | Registry of the openfga/openfga images. |  | `[{"at": ".github/workflows/release.yaml:41", "has": "Login to Docker Hub"}, {"at": ".goreleaser.yaml:36", "has": "openfga/openfga:latest-amd64"}]` | .github/workflows/release.yaml:41, .goreleaser.yaml:36 | docker-hub | provider | container registry | docker login with DOCKERHUB_USERNAME and DOCKERHUB_TOKEN, push by GoReleaser |
| GitHub Container Registry | servizio o API | external |  |  | Second registry of the release images (ghcr.io/openfga/openfga). |  | `[{"at": ".github/workflows/release.yaml:50", "has": "registry: ghcr.io"}, {"at": ".goreleaser.yaml:43", "has": "ghcr.io/openfga/openfga:latest-amd64"}]` | .github/workflows/release.yaml:50, .goreleaser.yaml:43 |  | provider | container registry | docker login with the workflow token, push by GoReleaser |
| Snyk | servizio o API | external |  |  | Scans the released image and feeds the results to code scanning. |  | `[{"at": ".github/workflows/release.yaml:116", "has": "snyk/actions/docker"}]` | .github/workflows/release.yaml:116 | snyk | piattaforma di integrazione | container vulnerability scan | snyk/actions/docker with SNYK_TOKEN |
| sigstore cosign | servizio o API | external |  |  | Signs the release artifacts. |  | `[{"at": ".github/workflows/release.yaml:54", "has": "sigstore/cosign-installer"}]` | .github/workflows/release.yaml:54 | sigstore | provider | artifact signing | cosign installed in the release job and driven by GoReleaser |
| SLSA GitHub generator | servizio o API | external |  |  | Generates SLSA provenance for the binaries and the container image. |  | `[{"at": ".github/workflows/release.yaml:148", "has": "slsa-framework/slsa-github-generator"}]` | .github/workflows/release.yaml:148 |  | provider | provenance attestation | reusable workflows called by the release workflow |

## 4. Flows

### Preshared key request authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Client application, Authentication middleware, Preshared key authenticator, Query API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication middleware | any API RPC passing the auth interceptor with method preshared |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Query API | request admitted, or rejected with Unauthenticated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Preshared key authenticator | preshared keys of authn.preshared.keys | attiva | cmd/run/run.go:564 | NewPresharedKeyAuthenticator(config.Authn.Keys) |
| 2 | Client application | Authentication middleware | API call with an Authorization Bearer key | chiama | cmd/run/run.go:647 | grpcauth.UnaryServerInterceptor |
| 3 | Authentication middleware | Preshared key authenticator | incoming request metadata | chiama | internal/middleware/authn/authn.go:14 | authenticator.Authenticate(ctx) |
| 4 | Preshared key authenticator | Authentication middleware | constant-time match of the hashed key, or Unauthenticated | trasferisce | internal/authn/presharedkey/presharedkey.go:50 | ConstantTimeCompare |
| 5 | Authentication middleware | Query API | request context carrying the auth claims | chiama | internal/middleware/authn/authn.go:19 | authclaims.ContextWithAuthClaims |

### OIDC token authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Client application, Authentication middleware, OIDC token authenticator, OpenID Connect provider, Query API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication middleware | any API RPC passing the auth interceptor with method oidc |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Query API | request admitted with claims, or rejected with Unauthenticated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | OIDC token authenticator | issuer, issuer aliases, audience, subjects and client ID claims | attiva | cmd/run/run.go:567 | oidc.NewRemoteOidcAuthenticator |
| 2 | OIDC token authenticator | OpenID Connect provider | GET of the issuer's /.well-known/openid-configuration | chiama | internal/authn/oidc/oidc.go:214 | http.NewRequest("GET", wellKnown, nil) |
| 3 | OpenID Connect provider | OIDC token authenticator | JWKS signing keys from jwks_uri | legge | internal/authn/oidc/oidc.go:200 | keyfunc.Get(oidc.JwksURI |
| 4 | Client application | Authentication middleware | API call with an Authorization Bearer JWT | chiama | cmd/run/run.go:647 | grpcauth.UnaryServerInterceptor |
| 5 | Authentication middleware | OIDC token authenticator | incoming request metadata | chiama | internal/middleware/authn/authn.go:14 | authenticator.Authenticate(ctx) |
| 6 | OIDC token authenticator | Authentication middleware | claims with subject, scopes and client ID | trasferisce | internal/authn/oidc/oidc.go:156 | oidc.ClientIDClaims |
| 7 | Authentication middleware | Query API | request context carrying the auth claims | chiama | internal/middleware/authn/authn.go:19 | authclaims.ContextWithAuthClaims |

### Access control of API calls

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Client application, Store API, Query API, Authentication middleware, Access control, Check engine, Relationship tuples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Query API | any API RPC while access control is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Query API | call allowed, or denied with PermissionDenied |
| shown value | Store API | ListStores limited to the client's stores |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Access control | access-control store ID and model ID | attiva | cmd/run/flags.go:21 | OPENFGA_ACCESS_CONTROL_STORE_ID |
| 2 | Client application | Query API | Check request on a store | chiama | tests/functional_test.go:83 | client.Check( |
| 3 | Query API | Access control | store ID and API method | chiama | pkg/server/server.go:1142 | s.authorizer.Authorize |
| 4 | Authentication middleware | Access control | client ID from the auth claims in the context | legge | internal/authz/authz.go:466 | checkAuthClaims |
| 5 | Access control | Query API | Check of the client's relation on the store in the access-control store | chiama | internal/authz/authz.go:405 | a.server.Check(ctx, req) |
| 6 | Client application | Store API | ListStores request | chiama | tests/functional_test.go:986 | client.ListStores( |
| 7 | Store API | Access control | lookup of the stores the client may reach | chiama | pkg/server/stores.go:128 | s.getAccessibleStores(ctx) |
| 8 | Access control | Query API | ListObjects of store objects for the client | chiama | internal/authz/authz.go:305 | a.server.ListObjects(ctx, req) |
| 9 | Query API | Check engine | check command for the access-control model | chiama | pkg/server/check.go:178 | commands.NewCheckCommand( |
| 10 | Relationship tuples | Check engine | access-control tuples of the client | legge | internal/graph/check.go:567 | ReadUserTuple |

### Store creation, listing and deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Client application, Store API, Access control, Postgres adapter, Stores |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Store API | /openfga.v1.OpenFGAService/CreateStore, ListStores and DeleteStore |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Stores | store created or soft-deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Store API | CreateStore request with a name | chiama | tests/functional_test.go:50 | client.CreateStore( |
| 2 | Store API | Access control | create-store authorization | chiama | pkg/server/stores.go:37 | s.checkCreateStoreAuthz(ctx) |
| 3 | Store API | Postgres adapter | new store with a generated ULID | chiama | pkg/server/commands/create_store.go:44 | CreateStore |
| 4 | Postgres adapter | Stores | store row | scrive | pkg/storage/postgres/postgres.go:1020 | Insert("store") |
| 5 | Stores | Store API | page of stores | legge | pkg/server/commands/list_stores.go:58 | ListStores |
| 6 | Client application | Store API | DeleteStore request | chiama | tests/functional_test.go:1023 | client.DeleteStore( |
| 7 | Store API | Postgres adapter | delete of the store by ID | chiama | pkg/server/commands/delete_store.go:51 | DeleteStore |
| 8 | Postgres adapter | Stores | deleted_at timestamp on the store row | scrive | pkg/storage/postgres/postgres.go:1158 | Update("store") |

### Authorization model write and read

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Client application, Authorization model API, Access control, Type system and model validation, Authorization models |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authorization model API | /openfga.v1.OpenFGAService/WriteAuthorizationModel and ReadAuthorizationModels |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Authorization models | new immutable model version |
| shown value | Client application | authorization model ID |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Authorization model API | WriteAuthorizationModel with type definitions and conditions | chiama | tests/functional_test.go:72 | client.WriteAuthorizationModel( |
| 2 | Authorization model API | Access control | store ID and WriteAuthorizationModel method | chiama | pkg/server/authorization_models.go:70 | s.checkAuthz |
| 3 | Authorization model API | Type system and model validation | model to validate | chiama | pkg/server/commands/write_authzmodel.go:84 | typesystem.NewAndValidate |
| 4 | Authorization model API | Authorization models | validated model with a new model ID | scrive | pkg/server/commands/write_authzmodel.go:89 | WriteAuthorizationModel |
| 5 | Client application | Authorization model API | ReadAuthorizationModels request | chiama | tests/functional_test.go:2010 | client.ReadAuthorizationModels( |
| 6 | Authorization models | Authorization model API | page of model versions | legge | pkg/server/commands/read_authzmodels.go:56 | ReadAuthorizationModels |

### Authorization model resolution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Query API, Authorization model cache, Authorization models, Type system and model validation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Query API | any query or write RPC that needs the store's model |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Authorization model cache | type system memoized for the store and model |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Query API | Authorization model cache | store ID and optional model ID | chiama | pkg/server/server.go:1087 | s.typesystemResolver(ctx, storeID, modelID) |
| 2 | Authorization models | Authorization model cache | latest model when none is pinned | legge | pkg/typesystem/resolver.go:67 | FindLatestAuthorizationModel |
| 3 | Authorization models | Authorization model cache | pinned model by ID | legge | pkg/typesystem/resolver.go:95 | ReadAuthorizationModel |
| 4 | Authorization model cache | Type system and model validation | model to compile into a type system | chiama | pkg/typesystem/resolver.go:108 | NewAndValidate(ctx, model) |
| 5 | Type system and model validation | Query API | resolved type system | trasferisce | pkg/server/check.go:172 | s.resolveTypesystem |

### Relationship tuple write

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Client application, Relationship tuple API, Type system and model validation, Access control, Postgres adapter, Relationship tuples, Changelog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Relationship tuple API | /openfga.v1.OpenFGAService/Write |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Relationship tuples | tuples inserted or deleted in one transaction |
| state change | Changelog | change entries appended |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Relationship tuple API | Write request with tuple writes and deletes | chiama | tests/functional_test.go:280 | client.Write( |
| 2 | Relationship tuple API | Type system and model validation | store and model to validate the tuples | chiama | pkg/server/write.go:47 | s.resolveTypesystem |
| 3 | Relationship tuple API | Access control | write authorization per module | chiama | pkg/server/write.go:53 | s.checkWriteAuthz |
| 4 | Relationship tuple API | Postgres adapter | validated tuple writes and deletes | chiama | pkg/server/commands/write.go:96 | c.datastore.Write( |
| 5 | Postgres adapter | Relationship tuples | tuple rows | scrive | pkg/storage/postgres/postgres.go:509 | Insert("tuple") |
| 6 | Postgres adapter | Changelog | write and delete change entries | scrive | pkg/storage/postgres/postgres.go:557 | Insert("changelog") |

### Permission check over HTTP

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Client application, HTTP gateway, Query API, Check engine, Query and iterator caches, Relationship tuples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HTTP gateway | POST /stores/{store_id}/check |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | allowed true or false |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | HTTP gateway | POST /stores/{store_id}/check JSON body | chiama | cmd/run/run_test.go:1733 | /stores/%s/check |
| 2 | HTTP gateway | Query API | CheckRequest over the local gRPC connection | chiama | cmd/run/run.go:785 | RegisterOpenFGAServiceHandler(ctx, mux, grpcConn) |
| 3 | Query API | Check engine | tuple key, contextual tuples and type system | chiama | pkg/server/check.go:178 | commands.NewCheckCommand( |
| 4 | Check engine | Query and iterator caches | reads through the request-scoped cached datastore | chiama | pkg/server/commands/check_command.go:129 | NewRequestStorageWrapperWithCache |
| 5 | Relationship tuples | Check engine | direct tuple of the user | legge | internal/graph/check.go:567 | ReadUserTuple |
| 6 | Relationship tuples | Check engine | userset tuples of the relation | legge | internal/graph/check.go:513 | ReadUsersetTuples |

### Batch permission check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Client application, Query API, Access control, Check engine, Relationship tuples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Query API | /openfga.v1.OpenFGAService/BatchCheck |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | result per correlation ID |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Query API | BatchCheck items with correlation IDs | chiama | pkg/server/batch_check.go:31 | func (s *Server) BatchCheck |
| 2 | Query API | Access control | store ID and BatchCheck method | chiama | pkg/server/batch_check.go:53 | s.checkAuthz |
| 3 | Query API | Check engine | one check per item, run concurrently | chiama | pkg/server/batch_check.go:128 | commands.NewBatchCheckCommand( |
| 4 | Relationship tuples | Check engine | userset tuples of each relation | legge | internal/graph/check.go:513 | ReadUsersetTuples |

### Object listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Client application, HTTP gateway, Query API, List objects engine, Check engine, Relationship tuples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Query API | /openfga.v1.OpenFGAService/ListObjects and StreamedListObjects |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | object IDs, all at once or streamed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | HTTP gateway | POST /stores/{store_id}/list-objects JSON body | chiama | cmd/run/run_test.go:1738 | /stores/%s/list-objects |
| 2 | HTTP gateway | Query API | ListObjectsRequest over the local gRPC connection | chiama | cmd/run/run.go:785 | RegisterOpenFGAServiceHandler |
| 3 | Client application | Query API | StreamedListObjects request | chiama | tests/listobjects/listobjects.go:151 | client.StreamedListObjects( |
| 4 | Query API | List objects engine | object type, relation, user and type system | chiama | pkg/server/list_objects.go:79 | commands.NewListObjectsQuery( |
| 5 | Relationship tuples | List objects engine | tuples starting with the user | legge | pkg/server/commands/reverseexpand/reverse_expand.go:612 | ReadStartingWithUser |
| 6 | List objects engine | Check engine | candidate object to confirm | chiama | pkg/server/commands/list_objects.go:460 | Execute(ctx, &CheckCommandParams{ |

### User listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Client application, Query API, Access control, List users engine, Relationship tuples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Query API | /openfga.v1.OpenFGAService/ListUsers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | users and usersets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Query API | ListUsers request with object, relation and user filters | chiama | tests/functional_test.go:1574 | client.ListUsers( |
| 2 | Query API | Access control | store ID and ListUsers method | chiama | pkg/server/list_users.go:65 | s.checkAuthz |
| 3 | Query API | List users engine | validated request and type system | chiama | pkg/server/list_users.go:83 | listusers.NewListUsersQuery |
| 4 | Relationship tuples | List users engine | tuples of the object and relation | legge | pkg/server/commands/listusers/list_users_rpc.go:491 | Read |

### Userset expansion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Client application, Query API, Expand query, Relationship tuples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Query API | /openfga.v1.OpenFGAService/Expand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | userset tree |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Query API | Expand request for an object and relation | chiama | tests/functional_test.go:1674 | client.Expand( |
| 2 | Query API | Expand query | tuple key and type system | chiama | pkg/server/expand.go:54 | commands.NewExpandQuery |
| 3 | Relationship tuples | Expand query | tuples of the relation | legge | pkg/server/commands/expand.go:162 | Read |

### Tuple read

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Client application, Relationship tuple API, Access control, Postgres adapter, Relationship tuples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Relationship tuple API | /openfga.v1.OpenFGAService/Read |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | page of tuples and continuation token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Relationship tuple API | Read request with an optional tuple filter | chiama | tests/functional_test.go:580 | client.Read( |
| 2 | Relationship tuple API | Access control | store ID and Read method | chiama | pkg/server/read.go:41 | s.checkAuthz |
| 3 | Relationship tuple API | Postgres adapter | filtered page request with continuation token | chiama | pkg/server/commands/read.go:106 | ReadPage |
| 4 | Relationship tuples | Postgres adapter | tuple rows of the store | legge | pkg/storage/postgres/postgres.go:379 | From("tuple") |

### Change feed read

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Client application, Relationship tuple API, Access control, Postgres adapter, Changelog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Relationship tuple API | /openfga.v1.OpenFGAService/ReadChanges |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | tuple changes and continuation token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Relationship tuple API | ReadChanges request with type filter and token | chiama | tests/functional_test.go:781 | client.ReadChanges( |
| 2 | Relationship tuple API | Access control | store ID and ReadChanges method | chiama | pkg/server/read_changes.go:48 | s.checkAuthz |
| 3 | Relationship tuple API | Postgres adapter | changes page request older than the horizon offset | chiama | pkg/server/commands/read_changes.go:112 | ReadChanges |
| 4 | Changelog | Postgres adapter | change entries in order | legge | pkg/storage/postgres/postgres.go:1260 | From("changelog") |

### Assertion write and read

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Client application, Assertion API, Type system and model validation, Assertions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Assertion API | /openfga.v1.OpenFGAService/WriteAssertions and ReadAssertions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Assertions | assertions replaced for the model |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client application | Assertion API | WriteAssertions for a model ID | chiama | tests/functional_test.go:2331 | client.WriteAssertions( |
| 2 | Assertion API | Type system and model validation | model to validate the assertion tuples | chiama | pkg/server/assertions.go:46 | s.resolveTypesystem |
| 3 | Assertion API | Assertions | assertions of the model | scrive | pkg/server/commands/write_assertions.go:98 | WriteAssertions |
| 4 | Client application | Assertion API | ReadAssertions for a model ID | chiama | tests/functional_test.go:2478 | client.ReadAssertions( |
| 5 | Assertions | Assertion API | stored assertions | legge | pkg/server/commands/read_assertions.go:39 | ReadAssertions |

### AuthZEN access evaluation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Operator, Client application, HTTP gateway, AuthZEN API, Query API, Check engine, Relationship tuples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HTTP gateway | POST /stores/{store_id}/access/v1/evaluation; the evaluations and search endpoints, whose verb the repository does not write |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | decision true or false, or search results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | AuthZEN API | authzen experimental flag | attiva | pkg/server/authzen.go:83 | ExperimentalAuthZen |
| 2 | Client application | HTTP gateway | POST /stores/{store_id}/access/v1/evaluation with subject, resource and action | chiama | tests/authzen/evaluation_test.go:1021 | NewRequest("POST", evalURL |
| 3 | HTTP gateway | AuthZEN API | AuthZEN request over the local gRPC connection | chiama | cmd/run/run.go:788 | RegisterAuthZenServiceHandler |
| 4 | AuthZEN API | Query API | CheckRequest built from subject, resource and action | chiama | pkg/server/authzen.go:228 | s.Check(ctx, checkReq) |
| 5 | AuthZEN API | Query API | BatchCheck for several evaluations | chiama | pkg/server/authzen.go:344 | s.BatchCheck(ctx, batchReq) |
| 6 | AuthZEN API | Query API | ListUsers for a subject search | chiama | pkg/server/authzen.go:464 | s.ListUsers(ctx |
| 7 | Query API | Check engine | check command | chiama | pkg/server/check.go:178 | commands.NewCheckCommand( |
| 8 | Relationship tuples | Check engine | tuples of the user | legge | internal/graph/check.go:567 | ReadUserTuple |

### AuthZEN discovery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Operator, Client application, HTTP gateway, AuthZEN API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HTTP gateway | GET /.well-known/authzen-configuration/{store_id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Client application | policy decision point metadata |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | AuthZEN API | AuthZEN base URL | attiva | pkg/server/authzen_configuration.go:25 | s.authzenBaseURL |
| 2 | Client application | HTTP gateway | GET /.well-known/authzen-configuration/{store_id} | chiama | tests/authzen/metadata_test.go:90 | /.well-known/authzen-configuration/ |
| 3 | HTTP gateway | AuthZEN API | GetConfiguration request | chiama | cmd/run/run.go:788 | RegisterAuthZenServiceHandler |
| 4 | AuthZEN API | Client application | absolute evaluation and search endpoint URLs of the store | trasferisce | pkg/server/authzen_configuration.go:33 | /access/v1/evaluation |

### Playground session

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Operator, Browser, Playground page, HTTP gateway, OpenFGA Playground, Store API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Playground page | GET /playground on port 3000 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | hosted playground bound to the local server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Playground page | playground enabled with authentication method none | attiva | cmd/run/run.go:1211 | s.runPlaygroundServer(config) |
| 2 | Browser | Playground page | GET /playground | chiama | cmd/run/run.go:888 | /playground |
| 3 | Playground page | HTTP gateway | TCP dial to learn the HTTP API address | chiama | cmd/run/run.go:871 | net.Dial("tcp", config.HTTP.Addr) |
| 4 | Playground page | Browser | page rendered with the HTTP server URL | trasferisce | cmd/run/run.go:889 | tmpl.Execute(w |
| 5 | Browser | OpenFGA Playground | iframe load of play.fga.dev/sandbox | chiama | assets/playground/index.html:12 | play.fga.dev |
| 6 | OpenFGA Playground | HTTP gateway | API calls to fga_api_host over http | chiama | assets/playground/index.html:12 | fga_api_host |
| 7 | HTTP gateway | Store API | store and model requests from the playground | chiama | cmd/run/run.go:785 | RegisterOpenFGAServiceHandler |

### Database schema migration

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo, dati |
| nodes | Operator, Migration command, Schema migrations, Postgres, Mysql, SQLite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Migration command | openfga migrate --datastore-engine ... --datastore-uri ... |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | schema at the target goose version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Migration command | openfga migrate with engine and URI | attiva | docker-compose.yaml:28 | migrate |
| 2 | Schema migrations | Migration command | embedded SQL files of the engine | legge | pkg/storage/migrate/migrate.go:130 | assets.EmbedMigrations |
| 3 | Migration command | Postgres | goose up to the latest or target version | scrive | pkg/storage/migrate/migrate.go:141 | goose.Up(db, migrationsPath) |
| 4 | Migration command | Mysql | schema migrations for the mysql engine | scrive | pkg/storage/migrate/migrate.go:57 | case "mysql" |
| 5 | Migration command | SQLite | schema migrations for the sqlite engine | scrive | pkg/storage/migrate/migrate.go:98 | case "sqlite" |

### Model validation across stores

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Operator, Model validation command, Postgres, Stores, Authorization models, Type system and model validation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Model validation command | openfga validate-models |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Model validation command | JSON list of validation results printed to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Model validation command | openfga validate-models with engine and URI | attiva | cmd/validatemodels/validate_models.go:27 | validate-models |
| 2 | Model validation command | Postgres | connection to the datastore URI | chiama | cmd/validatemodels/validate_models.go:67 | postgres.New(uri, cfg) |
| 3 | Stores | Model validation command | pages of 100 stores | legge | cmd/validatemodels/validate_models.go:108 | db.ListStores |
| 4 | Authorization models | Model validation command | pages of models of each store | legge | cmd/validatemodels/validate_models.go:127 | ReadAuthorizationModels |
| 5 | Model validation command | Type system and model validation | each model to validate | chiama | cmd/validatemodels/validate_models.go:134 | typesystem.NewAndValidate |

### Check cache invalidation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Query API, Check engine, Cache controller, Changelog, Query and iterator caches |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Query API | Check or BatchCheck with the check query cache enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Query and iterator caches | stale entries ignored after the last write |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Query API | Cache controller | store ID before a cached check | chiama | pkg/server/check.go:407 | DetermineInvalidationTime(ctx, storeID) |
| 2 | Check engine | Cache controller | store ID before reading cached results | chiama | pkg/server/commands/check_command.go:111 | DetermineInvalidationTime |
| 3 | Changelog | Cache controller | latest changes of the store | legge | internal/cachecontroller/cache_controller.go:205 | c.ds.ReadChanges |
| 4 | Cache controller | Query and iterator caches | invalidation markers for the store's iterators | scrive | internal/cachecontroller/cache_controller.go:364 | InvalidIteratorCacheKey |

### Metrics scraping

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Authorization server, Metrics endpoint, OpenTelemetry Collector, Prometheus, Grafana |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Metrics endpoint | GET /metrics on 0.0.0.0:2112 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Grafana | server dashboards |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authorization server | Metrics endpoint | gRPC server counters and histograms | scrive | cmd/run/run.go:633 | grpc_prometheus.NewServerMetrics |
| 2 | Metrics endpoint | OpenTelemetry Collector | scrape of openfga:2112/metrics | legge | telemetry/otel-collector-config.yaml:17 | openfga:2112 |
| 3 | OpenTelemetry Collector | Prometheus | metrics re-exported on otel-collector:2113 | legge | telemetry/prometheus/prometheus.yml:10 | otel-collector:2113 |
| 4 | Prometheus | Grafana | metric series | legge | telemetry/grafana/provisioning/datasources/datasources.yml:5 | http://prometheus:9090 |

### Trace export

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Authorization server, Tracing exporter, OpenTelemetry Collector, Jaeger |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authorization server | any RPC while tracing is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Jaeger | traces of the requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Tracing exporter | trace enabled, sample ratio and OTLP endpoint | attiva | docker-compose.override.yaml:13 | OPENFGA_TRACE_ENABLED=true |
| 2 | Authorization server | Tracing exporter | spans of every RPC | chiama | cmd/run/run.go:642 | otelgrpc.NewServerHandler() |
| 3 | Tracing exporter | OpenTelemetry Collector | OTLP gRPC spans | trasferisce | internal/telemetry/tracing.go:159 | otlptracegrpc.WithEndpoint(endpoint) |
| 4 | OpenTelemetry Collector | Jaeger | spans forwarded over OTLP | trasferisce | telemetry/otel-collector-config.yaml:25 | jaeger:4317 |

### Health probing

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Container image, Local compose stack, HTTP gateway, Health check, Authorization datastore |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Health check | /grpc.health.v1.Health/Check and GET /healthz |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Health check | SERVING or NOT_SERVING |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | Health check | grpc_health_probe on :8081 | chiama | Dockerfile:30 | grpc_health_probe |
| 2 | Local compose stack | Health check | grpc_health_probe on openfga:8081 | chiama | docker-compose.yaml:56 | -addr=openfga:8081 |
| 3 | HTTP gateway | Health check | GET /healthz mapped to the gRPC health client | chiama | cmd/run/run.go:773 | WithHealthzEndpoint |
| 4 | Health check | Authorization datastore | IsReady ping | chiama | pkg/server/health/health.go:34 | o.IsReady(ctx) |

### Pull request continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Pull request checks, Test suite, Container image, Codecov, Release packaging |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Pull request checks | pull_request or merge_group |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Codecov | coverage report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Pull request checks | pull request or merge group | attiva | .github/workflows/pull_request.yaml:4 | pull_request: |
| 2 | Github Actions | Pull request checks | ubuntu runner for each job | attiva | .github/workflows/pull_request.yaml:15 | runs-on: ubuntu-latest |
| 3 | Pull request checks | Test suite | make test-unit | chiama | .github/workflows/pull_request.yaml:59 | make test-unit |
| 4 | Pull request checks | Container image | docker build of openfga/openfga:dockertest | chiama | .github/workflows/pull_request.yaml:237 | openfga/openfga:dockertest |
| 5 | Pull request checks | Test suite | make test-docker against the built image | chiama | .github/workflows/pull_request.yaml:240 | make test-docker |
| 6 | Pull request checks | Codecov | coverage files | trasferisce | .github/workflows/pull_request.yaml:62 | codecov/codecov-action |
| 7 | Pull request checks | Release packaging | GoReleaser snapshot dry run | chiama | .github/workflows/pull_request.yaml:201 | --snapshot |

### Release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Release workflows, Release packaging, Docker Hub, GitHub Container Registry, Snyk, sigstore cosign, SLSA GitHub generator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release workflows | push of a tag matching v* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | new image tags published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Release workflows | push of a v* tag | attiva | .github/workflows/release.yaml:6 | "v*" |
| 2 | Github Actions | Release workflows | ubuntu runner for the release jobs | attiva | .github/workflows/release.yaml:14 | runs-on: ubuntu-latest |
| 3 | Release workflows | Release packaging | goreleaser release | chiama | .github/workflows/release.yaml:66 | release --clean --config .goreleaser.yaml |
| 4 | Release workflows | sigstore cosign | cosign installed for signing | usa | .github/workflows/release.yaml:54 | sigstore/cosign-installer |
| 5 | Release packaging | Docker Hub | openfga/openfga multi-arch images | trasferisce | .goreleaser.yaml:36 | openfga/openfga:latest-amd64 |
| 6 | Release packaging | GitHub Container Registry | ghcr.io/openfga/openfga images | trasferisce | .goreleaser.yaml:43 | ghcr.io/openfga/openfga |
| 7 | Release workflows | Snyk | scan of the openfga/openfga image | chiama | .github/workflows/release.yaml:116 | snyk/actions/docker |
| 8 | Release workflows | SLSA GitHub generator | binary subjects for provenance | chiama | .github/workflows/release.yaml:148 | generator_generic_slsa3.yml |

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
| go-module | . | go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/openfga/openfga | module | service |  | yes | . | go | go.mod | go.sum | go, sql, html, yaml | `[{"tool": "go", "version": "1.26.0", "declared_in": "go.mod:3"}, {"tool": "go", "version": "go1.27.4", "declared_in": "go.mod:5"}, {"tool": "go", "version": "1.27.4", "declared_in": "Dockerfile:3"}, {"tool": "golangci-lint", "version": "v2.15.0", "declared_in": ".github/workflows/pull_request.yaml:28"}]` | go, grpc, grpc-gateway, protobuf, cobra, viper, zap, pgx, go-sql-driver-mysql, modernc-sqlite, squirrel, goose, opentelemetry, prometheus, golang-jwt, keyfunc, cel, theine, rs-cors, testify, gomock, goreleaser, docker | `{"command": "openfga run", "declared_in": "docker-compose.yaml:38", "port": 8080}` | `{"command": "make test-unit", "declared_in": ".github/workflows/pull_request.yaml:59", "runner": "go test", "source": "ci"}` | The OpenFGA authorization server: a Zanzibar-style gRPC and HTTP API that stores authorization models and relationship tuples and answers check, list and expand queries, with the openfga command line. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | cmd/run/run.go:536, docker-compose.yaml:3, pkg/testfixtures/storage/postgres.go:27 | postgresql | pkg/storage/postgres/postgres.go::New, pkg/storage/migrate/migrate.go::RunMigrations |
|  | database | cmd/run/run.go:531, pkg/testfixtures/storage/mysql.go:24 | mysql | pkg/storage/mysql/mysql.go::New, pkg/storage/migrate/migrate.go::RunMigrations |
|  | database | cmd/run/run.go:541, pkg/storage/sqlite/sqlite.go:111 | sqlite | pkg/storage/sqlite/sqlite.go::New, pkg/storage/migrate/migrate.go::RunMigrations |
| OpenID Connect provider | autenticazione | internal/authn/oidc/oidc.go:213, cmd/run/flags.go:84 |  | internal/authn/oidc/oidc.go::fetchJWK |
|  | applicazione | assets/playground/index.html:12 | openfga | cmd/run/run.go::runPlaygroundServer |
|  | servizio o API | docker-compose.override.yaml:21, docker-compose.override.yaml:15, pkg/server/config/config.go:921 | otel-collector | internal/telemetry/tracing.go::MustNewTracerProvider |
|  | servizio o API | docker-compose.override.yaml:30, telemetry/otel-collector-config.yaml:25 | jaeger | telemetry/otel-collector-config.yaml |
|  | servizio o API | docker-compose.override.yaml:49, telemetry/prometheus/prometheus.yml:6 | prometheus | telemetry/prometheus/prometheus.yml |
|  | servizio o API | docker-compose.override.yaml:63 | grafana | telemetry/grafana/provisioning/datasources/datasources.yml |
|  | servizio o API | .github/workflows/pull_request.yaml:15, .github/workflows/release.yaml:14 | github.actions | .github/workflows |
|  | servizio o API | .github/workflows/pull_request.yaml:62 | codecov | .github/workflows/pull_request.yaml, .github/workflows/main.yaml |
|  | servizio o API | .goreleaser.yaml:36, .github/workflows/release.yaml:41, .github/workflows/release-nightly.yaml:28 | docker-hub | .goreleaser.yaml, .goreleaser-nightly.yaml |
| GitHub Container Registry | servizio o API | .goreleaser.yaml:43, .github/workflows/release.yaml:50 |  | .goreleaser.yaml |
|  | servizio o API | .github/workflows/release.yaml:116 | snyk | .github/workflows/release.yaml |
|  | servizio o API | .github/workflows/release.yaml:54 | sigstore | .github/workflows/release.yaml |
| SLSA GitHub generator | servizio o API | .github/workflows/release.yaml:148, .github/workflows/release.yaml:188 |  | .github/workflows/release.yaml |

## 9. Entry points

### command

| name | module | at | handler |
| --- | --- | --- | --- |
| openfga run | github.com/openfga/openfga | cmd/openfga/main.go:17 | cmd/run/run.go::NewRunCommand |
| openfga migrate | github.com/openfga/openfga | cmd/openfga/main.go:20 | cmd/migrate/migrate.go::NewMigrateCommand |
| openfga validate-models | github.com/openfga/openfga | cmd/openfga/main.go:23 | cmd/validatemodels/validate_models.go |
| openfga version | github.com/openfga/openfga | cmd/openfga/main.go:26 | cmd/version.go |

### route

| kind | module | method | path | declared_in | literal | handler | at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/CreateStore |  | CreateStore | pkg/server/stores.go::Server.CreateStore | pkg/server/stores.go:22 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/DeleteStore |  | DeleteStore | pkg/server/stores.go::Server.DeleteStore | pkg/server/stores.go:53 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/GetStore |  | GetStore | pkg/server/stores.go::Server.GetStore | pkg/server/stores.go:86 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ListStores |  | ListStores | pkg/server/stores.go::Server.ListStores | pkg/server/stores.go:112 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ReadAuthorizationModel |  | ReadAuthorizationModel | pkg/server/authorization_models.go::Server.ReadAuthorizationModel | pkg/server/authorization_models.go:26 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/WriteAuthorizationModel |  | WriteAuthorizationModel | pkg/server/authorization_models.go::Server.WriteAuthorizationModel | pkg/server/authorization_models.go:53 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ReadAuthorizationModels |  | ReadAuthorizationModels | pkg/server/authorization_models.go::Server.ReadAuthorizationModels | pkg/server/authorization_models.go:97 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/Write |  | Write | pkg/server/write.go::Server.Write | pkg/server/write.go:26 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/Read |  | Read | pkg/server/read.go::Server.Read | pkg/server/read.go:19 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ReadChanges |  | ReadChanges | pkg/server/read_changes.go::Server.ReadChanges | pkg/server/read_changes.go:19 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/Check |  | Check | pkg/server/check.go::Server.Check | pkg/server/check.go:37 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/BatchCheck |  | BatchCheck | pkg/server/batch_check.go::Server.BatchCheck | pkg/server/batch_check.go:31 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/Expand |  | Expand | pkg/server/expand.go::Server.Expand | pkg/server/expand.go:20 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ListObjects |  | ListObjects | pkg/server/list_objects.go::Server.ListObjects | pkg/server/list_objects.go:32 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/StreamedListObjects |  | StreamedListObjects | pkg/server/list_objects.go::Server.StreamedListObjects | pkg/server/list_objects.go:213 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ListUsers |  | ListUsers | pkg/server/list_users.go::Server.ListUsers | pkg/server/list_users.go:36 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/WriteAssertions |  | WriteAssertions | pkg/server/assertions.go::Server.WriteAssertions | pkg/server/assertions.go:22 |
| grpc | github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ReadAssertions |  | ReadAssertions | pkg/server/assertions.go::Server.ReadAssertions | pkg/server/assertions.go:67 |
| grpc | github.com/openfga/openfga | RPC | /grpc.health.v1.Health/Check | pkg/middleware/logging/logging.go:40 | RegisterHealthServer | pkg/server/health/health.go::Checker.Check | cmd/run/run.go:1145 |
| http-gateway | github.com/openfga/openfga | GET | /stores | cmd/run/run_test.go:427, cmd/openfga/main_test.go:234 | RegisterOpenFGAServiceHandler | pkg/server/stores.go::Server.ListStores | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores | cmd/run/run_test.go:354 | RegisterOpenFGAServiceHandler | pkg/server/stores.go::Server.CreateStore | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores/{store_id}/authorization-models | cmd/run/run_test.go:396 | RegisterOpenFGAServiceHandler | pkg/server/authorization_models.go::Server.WriteAuthorizationModel | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores/{store_id}/write | cmd/run/run_test.go:1758 | RegisterOpenFGAServiceHandler | pkg/server/write.go::Server.Write | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores/{store_id}/check | cmd/run/run_test.go:1733 | RegisterOpenFGAServiceHandler | pkg/server/check.go::Server.Check | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores/{store_id}/expand | cmd/run/run_test.go:1753 | RegisterOpenFGAServiceHandler | pkg/server/expand.go::Server.Expand | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores/{store_id}/list-objects | cmd/run/run_test.go:1738 | RegisterOpenFGAServiceHandler | pkg/server/list_objects.go::Server.ListObjects | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores/{store_id}/streamed-list-objects | cmd/run/run_test.go:410, cmd/run/run_test.go:1743 | RegisterOpenFGAServiceHandler | pkg/server/list_objects.go::Server.StreamedListObjects | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores/{store_id}/list-users | cmd/run/run_test.go:1748 | RegisterOpenFGAServiceHandler | pkg/server/list_users.go::Server.ListUsers | cmd/run/run.go:785 |
| http-gateway | github.com/openfga/openfga | POST | /stores/{store_id}/access/v1/evaluation | pkg/server/authzen_configuration.go:33, tests/authzen/evaluation_test.go:1021 | RegisterAuthZenServiceHandler | pkg/server/authzen.go::Server.Evaluation | cmd/run/run.go:788 |
| http-gateway | github.com/openfga/openfga | GET | /.well-known/authzen-configuration/{store_id} | cmd/run/run.go:994, tests/authzen/metadata_test.go:90 | RegisterAuthZenServiceHandler | pkg/server/authzen_configuration.go::Server.GetConfiguration | cmd/run/run.go:788 |
| http | github.com/openfga/openfga | GET | /healthz | cmd/run/run_test.go:330 | WithHealthzEndpoint | pkg/server/health/health.go::Checker.Check | cmd/run/run.go:773 |
| http | github.com/openfga/openfga | * | /playground |  | /playground | cmd/run/run.go::runPlaygroundServer | cmd/run/run.go:888 |
| http | github.com/openfga/openfga | * | /metrics |  | /metrics | cmd/run/run.go::promhttp.Handler | cmd/run/run.go:1044 |
| http | github.com/openfga/openfga | * | /debug/pprof/ |  | /debug/pprof/ | cmd/run/run.go::pprof.Index | cmd/run/run.go:1019 |
| http | github.com/openfga/openfga | * | /debug/pprof/cmdline |  | /debug/pprof/cmdline | cmd/run/run.go::pprof.Cmdline | cmd/run/run.go:1020 |
| http | github.com/openfga/openfga | * | /debug/pprof/profile |  | /debug/pprof/profile | cmd/run/run.go::pprof.Profile | cmd/run/run.go:1021 |
| http | github.com/openfga/openfga | * | /debug/pprof/symbol |  | /debug/pprof/symbol | cmd/run/run.go::pprof.Symbol | cmd/run/run.go:1022 |
| http | github.com/openfga/openfga | * | /debug/pprof/trace |  | /debug/pprof/trace | cmd/run/run.go::pprof.Trace | cmd/run/run.go:1023 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/CreateStore | tests/functional_test.go:50 | pkg/server/stores.go::Server.CreateStore |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/GetStore | tests/functional_test.go:959 | pkg/server/stores.go::Server.GetStore |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ListStores | tests/functional_test.go:986 | pkg/server/stores.go::Server.ListStores |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/DeleteStore | tests/functional_test.go:1023 | pkg/server/stores.go::Server.DeleteStore |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/WriteAuthorizationModel | tests/functional_test.go:72 | pkg/server/authorization_models.go::Server.WriteAuthorizationModel |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ReadAuthorizationModel | tests/functional_test.go:1941 | pkg/server/authorization_models.go::Server.ReadAuthorizationModel |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ReadAuthorizationModels | tests/functional_test.go:2010 | pkg/server/authorization_models.go::Server.ReadAuthorizationModels |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/Write | tests/functional_test.go:280 | pkg/server/write.go::Server.Write |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/Read | tests/functional_test.go:580 | pkg/server/read.go::Server.Read |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ReadChanges | tests/functional_test.go:781 | pkg/server/read_changes.go::Server.ReadChanges |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/Check | tests/functional_test.go:83 | pkg/server/check.go::Server.Check |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/Expand | tests/functional_test.go:1674 | pkg/server/expand.go::Server.Expand |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ListObjects | tests/functional_test.go:1350 | pkg/server/list_objects.go::Server.ListObjects |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/StreamedListObjects | tests/listobjects/listobjects.go:151 | pkg/server/list_objects.go::Server.StreamedListObjects |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ListUsers | tests/functional_test.go:1574 | pkg/server/list_users.go::Server.ListUsers |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/WriteAssertions | tests/functional_test.go:2331 | pkg/server/assertions.go::Server.WriteAssertions |
| github.com/openfga/openfga | RPC | /openfga.v1.OpenFGAService/ReadAssertions | tests/functional_test.go:2478 | pkg/server/assertions.go::Server.ReadAssertions |
| github.com/openfga/openfga | POST | /stores | cmd/run/run_test.go:354 | pkg/server/stores.go::Server.CreateStore |
| github.com/openfga/openfga | GET | /stores | cmd/run/run_test.go:427 | pkg/server/stores.go::Server.ListStores |
| github.com/openfga/openfga | GET | /stores | cmd/openfga/main_test.go:234 | pkg/server/stores.go::Server.ListStores |
| github.com/openfga/openfga | POST | /stores/{store_id}/authorization-models | cmd/run/run_test.go:396 | pkg/server/authorization_models.go::Server.WriteAuthorizationModel |
| github.com/openfga/openfga | POST | /stores/{store_id}/streamed-list-objects | cmd/run/run_test.go:410 | pkg/server/list_objects.go::Server.StreamedListObjects |
| github.com/openfga/openfga | POST | /stores/{store_id}/check | cmd/run/run_test.go:1733 | pkg/server/check.go::Server.Check |
| github.com/openfga/openfga | POST | /stores/{store_id}/list-objects | cmd/run/run_test.go:1738 | pkg/server/list_objects.go::Server.ListObjects |
| github.com/openfga/openfga | POST | /stores/{store_id}/list-users | cmd/run/run_test.go:1748 | pkg/server/list_users.go::Server.ListUsers |
| github.com/openfga/openfga | POST | /stores/{store_id}/expand | cmd/run/run_test.go:1753 | pkg/server/expand.go::Server.Expand |
| github.com/openfga/openfga | POST | /stores/{store_id}/write | cmd/run/run_test.go:1758 | pkg/server/write.go::Server.Write |
| github.com/openfga/openfga | POST | /stores/{store_id}/access/v1/evaluation | tests/authzen/evaluation_test.go:1021 | pkg/server/authzen.go::Server.Evaluation |
| github.com/openfga/openfga | GET | /.well-known/authzen-configuration/{store_id} | tests/authzen/metadata_test.go:90 | pkg/server/authzen_configuration.go::Server.GetConfiguration |
| github.com/openfga/openfga | GET | /healthz | cmd/run/run_test.go:330 | pkg/server/health/health.go::Checker.Check |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| postgresql | pgx connection pool to the datastore URI | pkg/storage/postgres/postgres.go:230 |
| mysql | database/sql connection with the MySQL driver | pkg/storage/mysql/mysql.go:72 |
| sqlite | database/sql connection to the SQLite file | pkg/storage/sqlite/sqlite.go:111 |
| postgresql | goose opens the database of the chosen engine to apply migrations | pkg/storage/migrate/migrate.go:113 |
| OpenID Connect provider | GET of the issuer's OpenID configuration | internal/authn/oidc/oidc.go:214 |
| OpenID Connect provider | JWKS fetch and refresh through keyfunc | internal/authn/oidc/oidc.go:200 |
| otel-collector | OTLP gRPC trace exporter | internal/telemetry/tracing.go:171 |
| openfga | iframe to the hosted playground at play.fga.dev | assets/playground/index.html:12 |
| codecov | coverage upload | .github/workflows/pull_request.yaml:62 |
| docker-hub | docker login before GoReleaser pushes images | .github/workflows/release.yaml:42 |
| GitHub Container Registry | docker login to ghcr.io | .github/workflows/release.yaml:48 |
| snyk | container image vulnerability scan | .github/workflows/release.yaml:116 |
| sigstore | cosign installation for signing | .github/workflows/release.yaml:54 |
| SLSA GitHub generator | binary provenance generation | .github/workflows/release.yaml:148 |
| jaeger | collector exports traces to Jaeger | telemetry/otel-collector-config.yaml:25 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| datastore/store | SQL table | assets/migrations/postgres/001_initialize_schema.sql:26, assets/migrations/mysql/001_initialize_schema.sql:24, assets/migrations/sqlite/005_initialize_schema.sql:31 | entità | pkg/storage/postgres/postgres.go::Datastore.CreateStore, pkg/storage/postgres/postgres.go::Datastore.DeleteStore, pkg/storage/mysql/mysql.go::Datastore.CreateStore, pkg/storage/sqlite/sqlite.go::Datastore.CreateStore, pkg/storage/memory/memory.go::MemoryBackend.CreateStore | pkg/storage/postgres/postgres.go::Datastore.ListStores, pkg/storage/mysql/mysql.go::Datastore.ListStores, pkg/storage/sqlite/sqlite.go::Datastore.ListStores, pkg/storage/memory/memory.go::MemoryBackend.ListStores |
| datastore/authorization_model | SQL table | assets/migrations/postgres/001_initialize_schema.sql:18, assets/migrations/mysql/001_initialize_schema.sql:16, assets/migrations/sqlite/005_initialize_schema.sql:23 | entità | pkg/storage/postgres/postgres.go::Datastore.WriteAuthorizationModel, pkg/storage/mysql/mysql.go::Datastore.WriteAuthorizationModel, pkg/storage/sqlite/sqlite.go::Datastore.WriteAuthorizationModel, pkg/storage/memory/memory.go::MemoryBackend.WriteAuthorizationModel | pkg/storage/postgres/postgres.go::Datastore.ReadAuthorizationModel, pkg/storage/mysql/mysql.go::Datastore.ReadAuthorizationModel, pkg/storage/sqlite/sqlite.go::Datastore.ReadAuthorizationModel, pkg/storage/memory/memory.go::MemoryBackend.ReadAuthorizationModel, pkg/typesystem/resolver.go::MemoizedTypesystemResolverFunc |
| datastore/tuple | SQL table | assets/migrations/postgres/001_initialize_schema.sql:2, assets/migrations/mysql/001_initialize_schema.sql:2, assets/migrations/sqlite/005_initialize_schema.sql:2 | entità | pkg/storage/postgres/postgres.go::Datastore.Write, pkg/storage/mysql/mysql.go::Datastore.Write, pkg/storage/sqlite/sqlite.go::Datastore.Write, pkg/storage/memory/memory.go::MemoryBackend.Write | pkg/storage/postgres/postgres.go::Datastore.ReadUserTuple, pkg/storage/mysql/mysql.go::Datastore.ReadUserTuple, pkg/storage/sqlite/sqlite.go::Datastore.ReadUserTuple, pkg/storage/memory/memory.go::MemoryBackend.ReadUserTuple, internal/graph/check.go::ReadUsersetTuples |
| datastore/changelog | SQL table | assets/migrations/postgres/001_initialize_schema.sql:41, assets/migrations/mysql/001_initialize_schema.sql:39, assets/migrations/sqlite/005_initialize_schema.sql:46 | entità | pkg/storage/postgres/postgres.go::Datastore.Write, pkg/storage/mysql/mysql.go::Datastore.Write, pkg/storage/sqlite/sqlite.go::Datastore.Write, pkg/storage/memory/memory.go::MemoryBackend.Write | pkg/storage/postgres/postgres.go::Datastore.ReadChanges, pkg/storage/mysql/mysql.go::Datastore.ReadChanges, pkg/storage/sqlite/sqlite.go::Datastore.ReadChanges, pkg/storage/memory/memory.go::MemoryBackend.ReadChanges, internal/cachecontroller/cache_controller.go::InMemoryCacheController.DetermineInvalidationTime |
| datastore/assertion | SQL table | assets/migrations/postgres/001_initialize_schema.sql:34, assets/migrations/mysql/001_initialize_schema.sql:32, assets/migrations/sqlite/005_initialize_schema.sql:39 | entità | pkg/storage/postgres/postgres.go::Datastore.WriteAssertions, pkg/storage/mysql/mysql.go::Datastore.WriteAssertions, pkg/storage/sqlite/sqlite.go::Datastore.WriteAssertions, pkg/storage/memory/memory.go::MemoryBackend.WriteAssertions | pkg/storage/postgres/postgres.go::Datastore.ReadAssertions, pkg/storage/mysql/mysql.go::Datastore.ReadAssertions, pkg/storage/sqlite/sqlite.go::Datastore.ReadAssertions, pkg/storage/memory/memory.go::MemoryBackend.ReadAssertions |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| cmd/run/flags.go:96, pkg/server/config/config.go:882, docker-compose.yaml:40 | OPENFGA_DATASTORE_ENGINE | cmd/run/run.go:521 |
| cmd/run/flags.go:99, cmd/migrate/flags.go:18 | OPENFGA_DATASTORE_URI | cmd/run/run.go:536, cmd/migrate/migrate.go:59 |
| cmd/run/flags.go:114, cmd/migrate/flags.go:24 | OPENFGA_DATASTORE_PASSWORD | cmd/migrate/migrate.go:64 |
| pkg/storage/postgres/postgres.go:143 | PGPASSFILE | pkg/storage/postgres/postgres.go:143 |
| cmd/run/flags.go:75, pkg/server/config/config.go:909 | OPENFGA_AUTHN_METHOD | cmd/run/run.go:558 |
| cmd/run/flags.go:78 | OPENFGA_AUTHN_PRESHARED_KEYS | cmd/run/run.go:564 |
| cmd/run/flags.go:84 | OPENFGA_AUTHN_OIDC_ISSUER | cmd/run/run.go:567 |
| cmd/run/flags.go:29, pkg/server/config/config.go:893 | OPENFGA_GRPC_ADDR | cmd/run/run.go:1149 |
| cmd/run/flags.go:46, pkg/server/config/config.go:898 | OPENFGA_HTTP_ENABLED | cmd/run/run.go:1165 |
| cmd/run/flags.go:49, pkg/server/config/config.go:899 | OPENFGA_HTTP_ADDR | cmd/run/run.go:810 |
| cmd/run/flags.go:144, docker-compose.yaml:43 | OPENFGA_PLAYGROUND_ENABLED | cmd/run/run.go:1210 |
| cmd/run/flags.go:153 | OPENFGA_PROFILER_ENABLED | cmd/run/run.go:1017 |
| cmd/run/flags.go:189, pkg/server/config/config.go:940 | OPENFGA_METRICS_ENABLED | cmd/run/run.go:1042 |
| cmd/run/flags.go:171, pkg/server/config/config.go:921, docker-compose.override.yaml:15 | OPENFGA_TRACE_OTLP_ENDPOINT | internal/telemetry/tracing.go:159 |
| cmd/run/flags.go:72 | OPENFGA_AUTHZEN_BASE_URL | pkg/server/authzen_configuration.go:25 |
| cmd/run/flags.go:15 | OPENFGA_EXPERIMENTALS | pkg/server/server.go:993 |
| cmd/root.go:20, cmd/root.go:27 | config.yaml | cmd/root.go:20 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | also_in | configured_in | before | needs | in_daodan | note | env | whole_system | port | port_in | ports | surface | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/openfga/openfga |  |  | . | make, test-unit | ci | dichiarato | .github/workflows/pull_request.yaml:59 | make test-unit | Runs go test -race with coverage on every package except the storage adapters, the functional tests, cmd/run and cmd/validatemodels. | go test | unit | .github/workflows/main.yaml:37 | Makefile:108 | `[{"root": ".", "argv": ["make", "generate-mocks"], "declared_in": "Makefile:106"}]` | `{"tools": [{"name": "go", "at": ".github/workflows/pull_request.yaml:22"}, {"name": "mockgen", "at": "Makefile:48"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  | Makefile | . | go, test, -race, -run, $FILTER, -coverprofile=coverageunit.tmp.out, -covermode=atomic, -count=1, -timeout=10m, $(go list ./... \| grep -vE '(pkg/storage/(sqlite\|mysql\|postgres\|memory\|migrate)\|openfga/tests\|cmd/run\|cmd/validatemodels)') | project | dichiarato | Makefile:108 | @go test -race | The go test run of make test-unit: every package except storage, tests, cmd/run and cmd/validatemodels (Makefile:114). | go test | unit |  |  |  | `{"tools": [{"name": "go", "at": ".github/workflows/pull_request.yaml:22"}, {"name": "mockgen", "at": "Makefile:48"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  |  | . | make, test-storage | ci | dichiarato | .github/workflows/pull_request.yaml:98 | make test-storage | Runs the storage integration tests of the sqlite, mysql, postgres, memory and migrate packages; the test fixtures start MySQL 8 and Postgres 17 containers. | go test | integration | .github/workflows/main.yaml:74 | Makefile:120 | `[{"root": ".", "argv": ["make", "generate-mocks"], "declared_in": "Makefile:118"}]` | `{"tools": [{"name": "go", "at": ".github/workflows/pull_request.yaml:22"}, {"name": "docker", "at": "pkg/testfixtures/storage/postgres.go:27"}], "services": [{"name": "mysql", "at": "pkg/testfixtures/storage/mysql.go:24"}, {"name": "postgres", "at": "pkg/testfixtures/storage/postgres.go:27"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  | Makefile | . | go, test, -race, -run, $FILTER, -coverprofile=coverageunit.tmp.out, -covermode=atomic, -count=1, -timeout=10m, ./pkg/storage/sqlite/..., ./pkg/storage/mysql/..., ./pkg/storage/postgres/..., ./pkg/storage/memory/..., ./pkg/storage/migrate/... | project | dichiarato | Makefile:120 | @go test -race | The go test run of make test-storage over the storage packages (STORAGE_PACKAGES, Makefile:88). | go test | integration |  |  |  | `{"tools": [{"name": "go", "at": ".github/workflows/pull_request.yaml:22"}, {"name": "docker", "at": "pkg/testfixtures/storage/postgres.go:27"}], "services": [{"name": "mysql", "at": "pkg/testfixtures/storage/mysql.go:24"}, {"name": "postgres", "at": "pkg/testfixtures/storage/postgres.go:27"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  |  | . | make, test-matrix | ci | dichiarato | .github/workflows/pull_request.yaml:137 | make test-matrix | Runs the functional and matrix tests of ./tests, cmd/run and cmd/validatemodels (check, list objects, list users, AuthZEN, the run command over gRPC and HTTP). | go test | integration | .github/workflows/main.yaml:111 | Makefile:132 | `[{"root": ".", "argv": ["make", "generate-mocks"], "declared_in": "Makefile:130"}]` | `{"tools": [{"name": "go", "at": ".github/workflows/pull_request.yaml:22"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  | Makefile | . | go, test, -race, -run, $FILTER, -coverprofile=coverageunit.tmp.out, -covermode=atomic, -count=1, -timeout=10m, ./tests/..., ./cmd/run/..., ./cmd/validatemodels/... | project | dichiarato | Makefile:132 | @go test -race | The go test run of make test-matrix over tests, cmd/run and cmd/validatemodels (MATRIX_PACKAGES, Makefile:89). | go test | integration |  |  |  | `{"tools": [{"name": "go", "at": ".github/workflows/pull_request.yaml:22"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  |  | . | make, test-docker | ci | dichiarato | .github/workflows/pull_request.yaml:240 | make test-docker | Runs the docker-tagged tests of ./cmd/openfga against the openfga/openfga:dockertest image; in CI the image is built by the workflow (line 237) and the Makefile skips its own docker build when CI is set. | go test | integration |  | Makefile:147 |  | `{"env": [{"name": "CI", "at": "Makefile:144"}], "tools": [{"name": "docker", "at": ".github/workflows/pull_request.yaml:229"}]}` | not measured | In CI the openfga/openfga:dockertest image is built by docker/build-push-action (.github/workflows/pull_request.yaml:232) and make skips its own docker build because CI is set (Makefile:144); run locally, make test-docker builds the image first (Makefile:145). |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  | Makefile | . | go, test, -v, -count=1, -timeout=5m, -tags=docker, ./cmd/openfga/... | project | dichiarato | Makefile:147 | @go test -v -count=1 -timeout=5m -tags=docker ./cmd/openfga/... | The go test run of make test-docker: the docker-tagged tests of cmd/openfga against the openfga/openfga:dockertest image. | go test | integration |  |  |  | `{"env": [{"name": "CI", "at": "Makefile:144"}], "tools": [{"name": "docker", "at": ".github/workflows/pull_request.yaml:229"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  |  | . | make, test | project | dichiarato | Makefile:93 | @go test -race | Runs every package's tests with cross-package coverage in one go test call; FILTER narrows the run. | go test | integration |  | Makefile:91 | `[{"root": ".", "argv": ["make", "generate-mocks"], "declared_in": "Makefile:91"}]` |  | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  |  | . | make, test-bench | ci | dichiarato | .github/workflows/main.yaml:153 | make test-bench | Runs the Go benchmarks of every package (go test -bench . -run=XXX) on pushes to main. | go test | unit | .github/workflows/pull_request.yaml:282 | Makefile:151 |  |  | not measured | benchmarks, not pass or fail tests |  |  |  |  |  |  |  |
| tests | github.com/openfga/openfga |  | Makefile | . | go, test, ./..., -bench, ., -benchtime, 1s, -timeout, 0, -run=XXX, -cpu, 1, -benchmem | project | dichiarato | Makefile:151 | @go test ./... -bench . -benchtime 1s -timeout 0 -run=XXX -cpu 1 -benchmem | The go test run of make test-bench: every benchmark, no tests. | go test | unit |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/openfga/openfga |  |  | . | make, build | project | dichiarato | Makefile:67 | @go build -v -o | Builds the openfga binary from ./cmd/openfga into BUILD_DIR (default ./dist). |  |  |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/openfga/openfga |  |  | . | make, install | project | dichiarato | Makefile:71 | @go install -v | Installs the openfga binary into GOPATH/bin. |  |  |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/openfga/openfga |  | Dockerfile:3 | . | go, build, -o, /bin/openfga, ./cmd/openfga | project | dichiarato | Dockerfile:17 | CGO_ENABLED=0 go build -o /bin/openfga ./cmd/openfga | Builds a static openfga binary with CGO disabled in the Chainguard Go 1.27.4 builder stage of the image. |  |  |  |  | `[{"root": ".", "argv": ["go", "mod", "download", "-x"], "declared_in": "Dockerfile:11"}]` |  | not measured | runs in the image WORKDIR /app (Dockerfile:5) with the repository bind-mounted | `{"CGO_ENABLED": "0"}` |  |  |  |  |  |  |
| builds | github.com/openfga/openfga |  |  | . | docker, build, -t, openfga/openfga:dockertest, . | project | dichiarato | Makefile:145 | docker build -t="openfga/openfga:dockertest" . | Builds the container image from the multi-stage Dockerfile (Go builder, static runtime with grpc_health_probe). |  |  |  | Dockerfile:3 |  | `{"tools": [{"name": "docker", "at": "Makefile:145"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/openfga/openfga |  |  | . | goreleaser, release, --clean, --config, .goreleaser.yaml, --snapshot, --skip, sign,publish,announce | ci | dichiarato | .github/workflows/pull_request.yaml:201 | --snapshot | GoReleaser snapshot dry run of the release binaries and images, without signing or publishing. |  |  |  | .goreleaser.yaml:9 | `[{"root": ".", "argv": ["make", "generate-mocks"], "declared_in": ".goreleaser.yaml:7"}]` |  | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/openfga/openfga |  |  | . | goreleaser, release, --clean, --config, .goreleaser.yaml | ci | dichiarato | .github/workflows/release.yaml:66 | release --clean --config .goreleaser.yaml | Release on a v* tag: builds binaries and multi-arch images, signs them with cosign and pushes to Docker Hub and ghcr.io. |  |  |  | .goreleaser.yaml:9 | `[{"root": ".", "argv": ["make", "generate-mocks"], "declared_in": ".goreleaser.yaml:7"}]` | `{"env": [{"name": "GORELEASER_GITHUB_TOKEN", "at": ".github/workflows/release.yaml:68"}, {"name": "DOCKERHUB_USERNAME", "at": ".github/workflows/release.yaml:44"}, {"name": "DOCKERHUB_TOKEN", "at": ".github/workflows/release.yaml:45"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/openfga/openfga |  |  | . | goreleaser, release, --clean, --config, .goreleaser-nightly.yaml | ci | dichiarato | .github/workflows/release-nightly.yaml:40 | release --clean --config .goreleaser-nightly.yaml | Nightly GoReleaser release with its own configuration. |  |  |  | .goreleaser-nightly.yaml:9 | `[{"root": ".", "argv": ["make", "generate-mocks"], "declared_in": ".goreleaser-nightly.yaml:7"}]` | `{"env": [{"name": "DOCKERHUB_USERNAME", "at": ".github/workflows/release-nightly.yaml:31"}, {"name": "DOCKERHUB_TOKEN", "at": ".github/workflows/release-nightly.yaml:32"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/openfga/openfga |  | Dockerfile:3 | . | go, mod, download, -x | project | dichiarato | Dockerfile:11 | go mod download -x | Downloads the Go module dependencies into the build cache of the image. |  |  |  |  |  | `{"files": [{"name": "go.sum", "at": "go.sum"}]}` | not measured | runs in the image WORKDIR /app (Dockerfile:5) with go.mod and go.sum bind-mounted |  |  |  |  |  |  |  |
| prepares | github.com/openfga/openfga |  |  | . | make, deps | project | dichiarato | Makefile:40 | @go mod tidy && go mod vendor | Tidies go.mod and vendors the dependencies. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/openfga/openfga |  |  | . | make, generate-mocks | project | dichiarato | Makefile:58 | @go generate ./... | Installs mockgen and runs go generate to produce the mock stubs the tests import. |  |  |  |  |  | `{"tools": [{"name": "mockgen", "at": "Makefile:48"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares |  |  | docker-compose.yaml:19 | . | openfga, migrate | project | dichiarato | docker-compose.yaml:28 | command: migrate | The compose migrate service applies the Postgres schema migrations once Postgres is healthy; the openfga service waits for it to complete. |  |  |  |  |  | `{"services": [{"name": "postgres", "at": "docker-compose.yaml:3"}], "env": [{"name": "OPENFGA_DATASTORE_ENGINE", "at": "docker-compose.yaml:26"}, {"name": "OPENFGA_DATASTORE_URI", "at": "docker-compose.yaml:27"}]}` | not measured |  |  | yes |  |  |  |  |  |
| prepares | github.com/openfga/openfga |  | Makefile | . | openfga, migrate, --datastore-engine, sqlite, --datastore-uri, /tmp/openfga.sqlite | project | dichiarato | Makefile:184 | openfga migrate --datastore-engine sqlite --datastore-uri '/tmp/openfga.sqlite' | Creates or migrates the SQLite file used by make dev-run DATASTORE=sqlite. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/openfga/openfga |  | Makefile | . | openfga, migrate, --datastore-engine, mysql, --datastore-uri, $OPENFGA_DATASTORE_URI | project | dichiarato | Makefile:170 | openfga migrate --datastore-engine mysql | Starts a MySQL 8 container and migrates it for make dev-run DATASTORE=mysql; the Makefile writes the connection URI with a literal credential. |  |  |  |  | `[{"root": ".", "argv": ["docker", "run", "-d", "--name", "mysql", "-p", "3306:3306", "-e", "MYSQL_ROOT_PASSWORD=$MYSQL_ROOT_PASSWORD", "-e", "MYSQL_DATABASE=openfga", "mysql:8"], "declared_in": "Makefile:168"}]` | `{"env": [{"name": "OPENFGA_DATASTORE_URI", "at": "Makefile:170"}, {"name": "MYSQL_ROOT_PASSWORD", "at": "Makefile:168"}, {"name": "MYSQL_DATABASE", "at": "Makefile:168"}], "tools": [{"name": "docker", "at": "Makefile:168"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/openfga/openfga |  | Makefile | . | openfga, migrate, --datastore-engine, postgres, --datastore-uri, $OPENFGA_DATASTORE_URI | project | dichiarato | Makefile:178 | openfga migrate --datastore-engine postgres | Starts a Postgres 17 container and migrates it for make dev-run DATASTORE=postgres; the Makefile writes the connection URI with a literal credential. |  |  |  |  | `[{"root": ".", "argv": ["docker", "run", "-d", "--name", "postgres", "-p", "5432:5432", "-e", "POSTGRES_USER=postgres", "-e", "POSTGRES_PASSWORD=$POSTGRES_PASSWORD", "postgres:17"], "declared_in": "Makefile:176"}]` | `{"env": [{"name": "OPENFGA_DATASTORE_URI", "at": "Makefile:178"}, {"name": "POSTGRES_USER", "at": "Makefile:176"}, {"name": "POSTGRES_PASSWORD", "at": "Makefile:176"}], "tools": [{"name": "docker", "at": "Makefile:176"}]}` | not measured |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | docker, compose, up | project | dichiarato | docker-compose.yaml:38 | command: run | Starts Postgres, the migrate job and OpenFGA (HTTP 8080, gRPC 8081, playground 3000, metrics 2112); the override file, read by default, builds the image locally and adds the OpenTelemetry Collector, Jaeger, Prometheus and Grafana with tracing and metrics on. |  |  |  |  | `[{"root": ".", "argv": ["openfga", "migrate"], "declared_in": "docker-compose.yaml:28"}]` | `{"services": [{"name": "postgres", "at": "docker-compose.yaml:3"}, {"name": "otel-collector", "at": "docker-compose.override.yaml:21"}, {"name": "jaeger", "at": "docker-compose.override.yaml:30"}, {"name": "prometheus", "at": "docker-compose.override.yaml:49"}, {"name": "grafana", "at": "docker-compose.override.yaml:63"}], "env": [{"name": "OPENFGA_DATASTORE_ENGINE", "at": "docker-compose.yaml:40"}, {"name": "OPENFGA_DATASTORE_URI", "at": "docker-compose.yaml:41"}, {"name": "OPENFGA_PLAYGROUND_ENABLED", "at": "docker-compose.yaml:43"}], "tools": [{"name": "docker", "at": "docker-compose.yaml:3"}]}` | not measured | docker compose reads docker-compose.override.yaml by default: it builds the image from the local Dockerfile (docker-compose.override.yaml:8) instead of pulling openfga/openfga:latest. |  | yes | 8080 | docker-compose.yaml:47 | `[{"service": "openfga", "port": 8080, "port_in": "docker-compose.yaml:47"}, {"service": "openfga", "port": 8081, "port_in": "docker-compose.yaml:48"}, {"service": "openfga", "port": 3000, "port_in": "docker-compose.yaml:49"}, {"service": "openfga", "port": 2112, "port_in": "docker-compose.yaml:50"}, {"service": "postgres", "port": 5432, "port_in": "docker-compose.yaml:9"}, {"service": "jaeger", "port": 16686, "port_in": "docker-compose.override.yaml:42"}, {"service": "prometheus", "port": 9090, "port_in": "docker-compose.override.yaml:51"}, {"service": "grafana", "port": 3001, "port_in": "docker-compose.override.yaml:65"}]` |  |  |
| starts | github.com/openfga/openfga |  |  | . | make, dev-run | project | dichiarato | Makefile:158 | dev-run: $(GO_BIN)/CompileDaemon $(GO_BIN)/openfga | Make target that installs CompileDaemon and openfga, then starts the server with hot reload on the datastore chosen by DATASTORE (in-memory by default), migrating it first for sqlite, mysql and postgres. |  |  |  |  |  | `{"env": [{"name": "DATASTORE", "at": "Makefile:160"}], "tools": [{"name": "CompileDaemon", "at": "Makefile:52"}]}` | not measured |  |  |  |  |  | `[{"service": "http", "port": 8080, "port_in": "pkg/server/config/config.go:899"}, {"service": "grpc", "port": 8081, "port_in": "pkg/server/config/config.go:893"}]` |  |  |
| starts | github.com/openfga/openfga |  | Makefile | . | CompileDaemon, -graceful-kill, -build=make install, -command=openfga run | project | dichiarato | Makefile:163 | CompileDaemon -graceful-kill -build='make install' -command='openfga run' | make dev-run: runs the server with hot reload on the in-memory datastore (HTTP 8080, gRPC 8081). |  |  |  |  |  | `{"tools": [{"name": "CompileDaemon", "at": "Makefile:52"}]}` | not measured |  |  |  | 8080 | pkg/server/config/config.go:899 | `[{"service": "http", "port": 8080, "port_in": "pkg/server/config/config.go:899"}, {"service": "grpc", "port": 8081, "port_in": "pkg/server/config/config.go:893"}]` |  |  |
| starts | github.com/openfga/openfga |  | Makefile | . | CompileDaemon, -graceful-kill, -build=make install, -command=openfga run --datastore-engine sqlite --datastore-uri /tmp/openfga.sqlite | project | dichiarato | Makefile:185 | openfga run --datastore-engine sqlite --datastore-uri /tmp/openfga.sqlite | make dev-run DATASTORE=sqlite: hot-reloaded server on a SQLite file. |  |  |  |  | `[{"root": ".", "argv": ["openfga", "migrate", "--datastore-engine", "sqlite", "--datastore-uri", "/tmp/openfga.sqlite"], "declared_in": "Makefile:184"}]` | `{"tools": [{"name": "CompileDaemon", "at": "Makefile:52"}]}` | not measured |  |  |  | 8080 | pkg/server/config/config.go:899 | `[{"service": "http", "port": 8080, "port_in": "pkg/server/config/config.go:899"}, {"service": "grpc", "port": 8081, "port_in": "pkg/server/config/config.go:893"}]` |  |  |
| starts | github.com/openfga/openfga |  | Makefile | . | CompileDaemon, -graceful-kill, -build=make install, -command=openfga run --datastore-engine mysql --datastore-uri $OPENFGA_DATASTORE_URI | project | dichiarato | Makefile:171 | --datastore-engine mysql | make dev-run DATASTORE=mysql: hot-reloaded server on the MySQL container. |  |  |  |  | `[{"root": ".", "argv": ["openfga", "migrate", "--datastore-engine", "mysql", "--datastore-uri", "$OPENFGA_DATASTORE_URI"], "declared_in": "Makefile:170"}]` | `{"env": [{"name": "OPENFGA_DATASTORE_URI", "at": "Makefile:171"}], "tools": [{"name": "CompileDaemon", "at": "Makefile:52"}, {"name": "docker", "at": "Makefile:168"}]}` | not measured |  |  |  | 8080 | pkg/server/config/config.go:899 | `[{"service": "http", "port": 8080, "port_in": "pkg/server/config/config.go:899"}, {"service": "grpc", "port": 8081, "port_in": "pkg/server/config/config.go:893"}]` |  |  |
| starts | github.com/openfga/openfga |  | Makefile | . | CompileDaemon, -graceful-kill, -build=make install, -command=openfga run --datastore-engine postgres --datastore-uri $OPENFGA_DATASTORE_URI | project | dichiarato | Makefile:179 | --datastore-engine postgres | make dev-run DATASTORE=postgres: hot-reloaded server on the Postgres container. |  |  |  |  | `[{"root": ".", "argv": ["openfga", "migrate", "--datastore-engine", "postgres", "--datastore-uri", "$OPENFGA_DATASTORE_URI"], "declared_in": "Makefile:178"}]` | `{"env": [{"name": "OPENFGA_DATASTORE_URI", "at": "Makefile:179"}], "tools": [{"name": "CompileDaemon", "at": "Makefile:52"}, {"name": "docker", "at": "Makefile:176"}]}` | not measured |  |  |  | 8080 | pkg/server/config/config.go:899 | `[{"service": "http", "port": 8080, "port_in": "pkg/server/config/config.go:899"}, {"service": "grpc", "port": 8081, "port_in": "pkg/server/config/config.go:893"}]` |  |  |
| starts | github.com/openfga/openfga |  |  | . | /openfga | project | dichiarato | Dockerfile:32 | ENTRYPOINT ["/openfga"] | The image's entry point; it exposes 8081 (gRPC), 8080 (HTTP) and 3000 (playground) and probes health with grpc_health_probe (Dockerfile:30). |  |  |  |  |  |  | not measured | The image sets no CMD: the run subcommand that starts the server is passed by the compose file (docker-compose.yaml:38); without it the binary prints its help. |  |  | 8080 | Dockerfile:22 | `[{"service": "grpc", "port": 8081, "port_in": "Dockerfile:21"}, {"service": "http", "port": 8080, "port_in": "Dockerfile:22"}, {"service": "playground", "port": 3000, "port_in": "Dockerfile:23"}]` |  |  |
| starts | github.com/openfga/openfga | Playground page |  | . | openfga, run | project | dichiarato | docker-compose.yaml:38 | command: run | Serves the deprecated local Playground page at /playground on port 3000; it starts only with the authentication method none (cmd/run/run.go:850) and frames play.fga.dev. |  |  |  |  |  | `{"env": [{"name": "OPENFGA_PLAYGROUND_ENABLED", "at": "docker-compose.yaml:43"}]}` | not measured | The compose file turns the page on with OPENFGA_PLAYGROUND_ENABLED=true (docker-compose.yaml:43); the server refuses to start it unless the authentication method is none (cmd/run/run.go:850). |  |  | 3000 | docker-compose.yaml:49 |  | web |  |
| debug | github.com/openfga/openfga |  |  | . |  | project | dichiarato | .vscode/launch.json:8 | "name": "Launch Package" | VS Code Go debug configuration that launches cmd/openfga/main.go with the run argument. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "go", "request": "launch", "mode": "auto", "program": "${workspaceFolder}/cmd/openfga/main.go", "args": ["run"]}` |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | units | used_for | read_in | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OPENFGA_EXPERIMENTALS | Experimental feature flags passed to the feature flag client (pkg/server/server.go:993); authzen enables the AuthZEN API (pkg/server/authzen.go:83). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:15 | cmd/run/run.go:139 |  |
| OPENFGA_ACCESS_CONTROL_ENABLED | Enables the access control feature that authorizes API calls against an OpenFGA store. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:18 | cmd/run/run.go:154 |  |
| OPENFGA_ACCESS_CONTROL_STORE_ID | Store ID of the OpenFGA store used as the access control store. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:21 | cmd/run/run.go:156 |  |
| OPENFGA_ACCESS_CONTROL_MODEL_ID | Model ID used in the access control store. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:24 | cmd/run/run.go:158 |  |
| OPENFGA_GRPC_ADDR | host:port of the gRPC server (default 0.0.0.0:8081). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:29 | pkg/server/config/config.go:893 |  |
| OPENFGA_GRPC_TLS_ENABLED | Enables TLS on the gRPC server. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:32 | cmd/run/run.go:164 |  |
| OPENFGA_GRPC_TLS_CERT | Absolute path of the certificate for the gRPC TLS connection. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:35 | cmd/run/run.go:166 |  |
| OPENFGA_GRPC_TLS_KEY | Absolute path of the TLS key file for the gRPC connection (a path, not the key). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:38 | cmd/run/run.go:168 |  |
| OPENFGA_GRPC_MAX_RECV_MSG_BYTES | Maximum size in bytes of a received gRPC message. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:43 | cmd/run/run.go:172 |  |
| OPENFGA_HTTP_ENABLED | Enables the HTTP gateway server (default true). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:46 | pkg/server/config/config.go:898 |  |
| OPENFGA_HTTP_ADDR | host:port of the HTTP server (default 0.0.0.0:8080). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:49 | pkg/server/config/config.go:899 |  |
| OPENFGA_HTTP_TLS_ENABLED | Enables TLS on the HTTP server. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:52 | cmd/run/run.go:178 |  |
| OPENFGA_HTTP_TLS_CERT | Absolute path of the certificate for the HTTP TLS connection. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:55 | cmd/run/run.go:180 |  |
| OPENFGA_HTTP_TLS_KEY | Absolute path of the TLS key file for the HTTP connection (a path, not the key). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:58 | cmd/run/run.go:182 |  |
| OPENFGA_HTTP_UPSTREAM_TIMEOUT | Timeout for proxying HTTP requests to the gRPC endpoint. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:63 | cmd/run/run.go:186 |  |
| OPENFGA_HTTP_UPSTREAMTIMEOUT | Second name bound to the same setting as OPENFGA_HTTP_UPSTREAM_TIMEOUT. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:63 | cmd/run/run.go:186 |  |
| OPENFGA_HTTP_CORS_ALLOWED_ORIGINS | CORS allowed origins of the HTTP server. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:66 | cmd/run/run.go:188 |  |
| OPENFGA_HTTP_CORSALLOWEDORIGINS | Second name bound to the same setting as OPENFGA_HTTP_CORS_ALLOWED_ORIGINS. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:66 | cmd/run/run.go:188 |  |
| OPENFGA_HTTP_CORS_ALLOWED_HEADERS | CORS allowed headers of the HTTP server. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:69 | cmd/run/run.go:190 |  |
| OPENFGA_HTTP_CORSALLOWEDHEADERS | Second name bound to the same setting as OPENFGA_HTTP_CORS_ALLOWED_HEADERS. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:69 | cmd/run/run.go:190 |  |
| OPENFGA_AUTHZEN_BASE_URL | Canonical absolute base URL published in the AuthZEN discovery metadata. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:72, pkg/server/authzen_configuration.go:25 | cmd/run/run.go:192 |  |
| OPENFGA_AUTHN_METHOD | Authentication method: none (default), preshared or oidc. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:75, cmd/run/run.go:558 | pkg/server/config/config.go:909 |  |
| OPENFGA_AUTHN_PRESHARED_KEYS | One or more preshared keys accepted as bearer tokens with the preshared method. | yes | no | github.com/openfga/openfga | starts | cmd/run/flags.go:78, cmd/run/run.go:564 | cmd/run/run.go:196 |  |
| OPENFGA_AUTHN_OIDC_AUDIENCE | OIDC audience of the accepted tokens. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:81 | cmd/run/run.go:198 |  |
| OPENFGA_AUTHN_OIDC_ISSUER | OIDC issuer that signs the tokens and from which the keys are fetched. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:84, cmd/run/run.go:567 | cmd/run/run.go:200 |  |
| OPENFGA_AUTHN_OIDC_ISSUER_ALIASES | Issuer DNS aliases accepted in the iss claim. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:87 | cmd/run/run.go:202 |  |
| OPENFGA_AUTHN_OIDC_SUBJECTS | Subjects accepted in the sub claim; empty allows every subject. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:90 | cmd/run/run.go:204 |  |
| OPENFGA_AUTHN_OIDC_CLIENT_ID_CLAIMS | Claims read for the client ID, in priority order (azp, client_id by default). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:93 | cmd/run/run.go:206 |  |
| OPENFGA_DATASTORE_ENGINE | Datastore engine: memory (default for run), postgres, mysql or sqlite; required by migrate (cmd/migrate/migrate.go:39). | no | no | github.com/openfga/openfga | starts, prepares | cmd/run/flags.go:96, cmd/migrate/flags.go:15, cmd/run/run.go:521, cmd/root.go:25, cmd/validatemodels/validate_models.go:53 | pkg/server/config/config.go:882 | `[{"where": "compose", "at": "docker-compose.yaml:26", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:40", "how": "literal"}]` |
| OPENFGA_DATASTORE_URI | Connection URI of the datastore for any engine other than memory; the compose file writes it with credentials, and the Makefile passes the same value as the --datastore-uri flag. | yes | no | github.com/openfga/openfga | starts, prepares | cmd/run/flags.go:99, cmd/migrate/flags.go:18, cmd/migrate/migrate.go:59, cmd/root.go:25, cmd/validatemodels/validate_models.go:54 | cmd/run/run.go:210 | `[{"where": "compose", "at": "docker-compose.yaml:27", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:41", "how": "literal"}]` |
| OPENFGA_DATASTORE_SECONDARY_URI | Connection URI of a secondary datastore (postgres and mysql). | yes | no | github.com/openfga/openfga | starts | cmd/run/flags.go:102 | cmd/run/run.go:212 |  |
| OPENFGA_DATASTORE_SECONDARY_USERNAME | Username for the secondary datastore, overriding the one in its URI. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:105 | cmd/run/run.go:218 |  |
| OPENFGA_DATASTORE_SECONDARY_PASSWORD | Password for the secondary datastore, overriding the one in its URI. | yes | no | github.com/openfga/openfga | starts | cmd/run/flags.go:108 | cmd/run/run.go:220 |  |
| OPENFGA_DATASTORE_USERNAME | Username for the datastore, overriding the one in the URI. | no | no | github.com/openfga/openfga | starts, prepares | cmd/run/flags.go:111, cmd/migrate/flags.go:21, cmd/migrate/migrate.go:63 | cmd/run/run.go:214 |  |
| OPENFGA_DATASTORE_PASSWORD | Password for the datastore, overriding the one in the URI. | yes | no | github.com/openfga/openfga | starts, prepares | cmd/run/flags.go:114, cmd/migrate/flags.go:24, cmd/migrate/migrate.go:64 | cmd/run/run.go:216 |  |
| OPENFGA_DATASTORE_MAX_CACHE_SIZE | Maximum number of authorization models cached in memory. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:117 | cmd/run/run.go:222 |  |
| OPENFGA_DATASTORE_MAXCACHESIZE | Second name bound to the same setting as OPENFGA_DATASTORE_MAX_CACHE_SIZE. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:117 | cmd/run/run.go:222 |  |
| OPENFGA_DATASTORE_MAX_TYPESYSTEM_CACHE_SIZE | Maximum number of type system models cached in memory. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:120 | cmd/run/run.go:224 |  |
| OPENFGA_DATASTORE_MAXTYPESYSTEMCACHESIZE | Second name bound to the same setting as OPENFGA_DATASTORE_MAX_TYPESYSTEM_CACHE_SIZE. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:120 | cmd/run/run.go:224 |  |
| OPENFGA_DATASTORE_MIN_OPEN_CONNS | Minimum number of open connections to the datastore. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:123 | cmd/run/run.go:226 |  |
| OPENFGA_DATASTORE_MAX_OPEN_CONNS | Maximum number of open connections to the datastore. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:126 | cmd/run/run.go:228 | `[{"where": "compose", "at": "docker-compose.yaml:42", "how": "literal"}]` |
| OPENFGA_DATASTORE_MAXOPENCONNS | Second name bound to the same setting as OPENFGA_DATASTORE_MAX_OPEN_CONNS. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:126 | cmd/run/run.go:228 |  |
| OPENFGA_DATASTORE_MIN_IDLE_CONNS | Minimum number of idle connections in the datastore pool. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:129 | cmd/run/run.go:230 |  |
| OPENFGA_DATASTORE_MAX_IDLE_CONNS | Maximum number of idle connections in the datastore pool. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:132 | cmd/run/run.go:232 |  |
| OPENFGA_DATASTORE_MAXIDLECONNS | Second name bound to the same setting as OPENFGA_DATASTORE_MAX_IDLE_CONNS. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:132 | cmd/run/run.go:232 |  |
| OPENFGA_DATASTORE_CONN_MAX_IDLE_TIME | Maximum time a datastore connection may stay idle. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:135 | cmd/run/run.go:234 |  |
| OPENFGA_DATASTORE_CONNMAXIDLETIME | Second name bound to the same setting as OPENFGA_DATASTORE_CONN_MAX_IDLE_TIME. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:135 | cmd/run/run.go:234 |  |
| OPENFGA_DATASTORE_CONN_MAX_LIFETIME | Maximum time a datastore connection may be reused. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:138 | cmd/run/run.go:236 |  |
| OPENFGA_DATASTORE_CONNMAXLIFETIME | Second name bound to the same setting as OPENFGA_DATASTORE_CONN_MAX_LIFETIME. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:138 | cmd/run/run.go:236 |  |
| OPENFGA_DATASTORE_METRICS_ENABLED | Enables SQL connection pool metrics. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:141 | cmd/run/run.go:238 | `[{"where": "compose", "at": "docker-compose.override.yaml:17", "how": "literal"}]` |
| OPENFGA_PLAYGROUND_ENABLED | Enables the local Playground page (default false). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:144, cmd/run/run.go:1210 | pkg/server/config/config.go:932 | `[{"where": "compose", "at": "docker-compose.yaml:43", "how": "literal"}]` |
| OPENFGA_PLAYGROUND_PORT | Port of the local Playground (default 3000). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:147 | pkg/server/config/config.go:933 |  |
| OPENFGA_PLAYGROUND_ADDR | host:port of the local Playground. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:150 | cmd/run/run.go:244 |  |
| OPENFGA_PROFILER_ENABLED | Enables the pprof profiler server (default false). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:153, cmd/run/run.go:1017 | pkg/server/config/config.go:936 |  |
| OPENFGA_PROFILER_ADDRESS | host:port of the pprof server (default :3001). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:156 | pkg/server/config/config.go:937 |  |
| OPENFGA_LOG_FORMAT | Log output format. | no | no | github.com/openfga/openfga | starts, prepares | cmd/run/flags.go:159, cmd/migrate/flags.go:35 | cmd/run/run.go:250 |  |
| OPENFGA_LOG_LEVEL | Log level. | no | no | github.com/openfga/openfga | starts, prepares | cmd/run/flags.go:162, cmd/migrate/flags.go:38 | cmd/run/run.go:252 |  |
| OPENFGA_LOG_TIMESTAMP_FORMAT | Timestamp format of log messages. | no | no | github.com/openfga/openfga | starts, prepares | cmd/run/flags.go:165, cmd/migrate/flags.go:41 | cmd/run/run.go:254 |  |
| OPENFGA_TIMEOUT | Timeout for the migrate command to connect to the database. | no | no | github.com/openfga/openfga | prepares | cmd/migrate/flags.go:29, cmd/migrate/migrate.go:61 | cmd/migrate/migrate.go:44 |  |
| OPENFGA_VERBOSE | Enables verbose migration logs. | no | no | github.com/openfga/openfga | prepares | cmd/migrate/flags.go:32, cmd/migrate/migrate.go:62 | cmd/migrate/migrate.go:45 |  |
| PGPASSFILE | Path of a libpq password file read by the Postgres adapter (a path, not the password). | no | no | github.com/openfga/openfga | starts, prepares | pkg/storage/postgres/postgres.go:143 |  |  |
| OPENFGA_TRACE_ENABLED | Enables tracing. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:168 | cmd/run/run.go:256 | `[{"where": "compose", "at": "docker-compose.override.yaml:13", "how": "literal"}]` |
| OPENFGA_TRACE_OTLP_ENDPOINT | Endpoint of the trace collector (default 0.0.0.0:4317). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:171 | pkg/server/config/config.go:921 | `[{"where": "compose", "at": "docker-compose.override.yaml:15", "how": "literal"}]` |
| OTEL_EXPORTER_OTLP_TRACES_ENDPOINT | OpenTelemetry name bound to the same setting as OPENFGA_TRACE_OTLP_ENDPOINT. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:171 | pkg/server/config/config.go:921 |  |
| OTEL_EXPORTER_OTLP_ENDPOINT | OpenTelemetry name bound to the same setting as OPENFGA_TRACE_OTLP_ENDPOINT. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:171 | pkg/server/config/config.go:921 |  |
| OPENFGA_TRACE_OTLP_TLS_ENABLED | Uses TLS for the trace collector connection. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:174 | cmd/run/run.go:260 |  |
| OPENFGA_TRACE_SAMPLE_RATIO | Fraction of traces to sample (1 all, 0 none). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:177 | cmd/run/run.go:262 | `[{"where": "compose", "at": "docker-compose.override.yaml:14", "how": "literal"}]` |
| OTEL_TRACES_SAMPLER_ARG | OpenTelemetry name bound to the same setting as OPENFGA_TRACE_SAMPLE_RATIO. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:177 | cmd/run/run.go:262 |  |
| OPENFGA_TRACE_SAMPLER | Trace sampler: always_on, always_off, traceidratio or a parentbased variant. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:180 | cmd/run/run.go:264 |  |
| OTEL_TRACES_SAMPLER | OpenTelemetry name bound to the same setting as OPENFGA_TRACE_SAMPLER. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:180 | cmd/run/run.go:264 |  |
| OPENFGA_TRACE_SERVICE_NAME | Service name included in sampled traces. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:183 | cmd/run/run.go:266 |  |
| OTEL_SERVICE_NAME | OpenTelemetry name bound to the same setting as OPENFGA_TRACE_SERVICE_NAME. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:183 | cmd/run/run.go:266 |  |
| OTEL_RESOURCE_ATTRIBUTES | Key-value pairs used as trace resource attributes. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:186 | cmd/run/run.go:268 |  |
| OPENFGA_METRICS_ENABLED | Enables Prometheus metrics on /metrics (default true). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:189, cmd/run/run.go:1042 | pkg/server/config/config.go:940 | `[{"where": "compose", "at": "docker-compose.override.yaml:18", "how": "literal"}]` |
| OPENFGA_METRICS_ADDR | host:port of the metrics server (default 0.0.0.0:2112). | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:192 | pkg/server/config/config.go:941 |  |
| OPENFGA_METRICS_ENABLE_RPC_HISTOGRAMS | Enables RPC latency histograms. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:195 | pkg/server/config/config.go:942 | `[{"where": "compose", "at": "docker-compose.override.yaml:16", "how": "literal"}]` |
| OPENFGA_MAX_CHECKS_PER_BATCH_CHECK | Maximum number of checks in a BatchCheck request. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:198 | cmd/run/run.go:278 |  |
| OPENFGA_MAX_CONCURRENT_CHECKS_PER_BATCH_CHECK | Maximum number of checks processed concurrently in a BatchCheck request. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:201 | cmd/run/run.go:276 |  |
| OPENFGA_MAX_TUPLES_PER_WRITE | Maximum number of tuples per Write transaction. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:204 | cmd/run/run.go:280 |  |
| OPENFGA_MAXTUPLESPERWRITE | Second name bound to the same setting as OPENFGA_MAX_TUPLES_PER_WRITE. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:204 | cmd/run/run.go:280 |  |
| OPENFGA_MAX_TYPES_PER_AUTHORIZATION_MODEL | Maximum number of type definitions per authorization model. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:207 | cmd/run/run.go:282 |  |
| OPENFGA_MAXTYPESPERAUTHORIZATIONMODEL | Second name bound to the same setting as OPENFGA_MAX_TYPES_PER_AUTHORIZATION_MODEL. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:207 | cmd/run/run.go:282 |  |
| OPENFGA_MAX_AUTHORIZATION_MODEL_SIZE_IN_BYTES | Maximum size in bytes of a persisted authorization model. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:210 | cmd/run/run.go:284 |  |
| OPENFGA_MAXAUTHORIZATIONMODELSIZEINBYTES | Second name bound to the same setting as OPENFGA_MAX_AUTHORIZATION_MODEL_SIZE_IN_BYTES. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:210 | cmd/run/run.go:284 |  |
| OPENFGA_MAX_CONCURRENT_READS_FOR_LIST_OBJECTS | Maximum concurrent datastore reads in one ListObjects or StreamedListObjects query. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:213 | cmd/run/run.go:288 |  |
| OPENFGA_MAXCONCURRENTREADSFORLISTOBJECTS | Second name bound to the same setting as OPENFGA_MAX_CONCURRENT_READS_FOR_LIST_OBJECTS. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:213 | cmd/run/run.go:288 |  |
| OPENFGA_MAX_CONCURRENT_READS_FOR_LIST_USERS | Maximum concurrent datastore reads in one ListUsers query. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:216 | cmd/run/run.go:286 |  |
| OPENFGA_MAXCONCURRENTREADSFORLISTUSERS | Second name bound to the same setting as OPENFGA_MAX_CONCURRENT_READS_FOR_LIST_USERS. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:216 | cmd/run/run.go:286 |  |
| OPENFGA_MAX_CONCURRENT_READS_FOR_CHECK | Maximum concurrent datastore reads in one Check query. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:219 | cmd/run/run.go:290 |  |
| OPENFGA_MAXCONCURRENTREADSFORCHECK | Second name bound to the same setting as OPENFGA_MAX_CONCURRENT_READS_FOR_CHECK. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:219 | cmd/run/run.go:290 |  |
| OPENFGA_MAX_CONDITION_EVALUATION_COST | Maximum CEL condition evaluation cost before a request errors. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:222 | cmd/run/run.go:292 |  |
| OPENFGA_MAXCONDITIONEVALUATIONCOST | Second name bound to the same setting as OPENFGA_MAX_CONDITION_EVALUATION_COST. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:222 | cmd/run/run.go:292 |  |
| OPENFGA_CHANGELOG_HORIZON_OFFSET | Offset in minutes from now; newer changes are left out of ReadChanges. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:225 | cmd/run/run.go:294 |  |
| OPENFGA_CHANGELOGHORIZONOFFSET | Second name bound to the same setting as OPENFGA_CHANGELOG_HORIZON_OFFSET. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:225 | cmd/run/run.go:294 |  |
| OPENFGA_RESOLVE_NODE_LIMIT | Maximum resolution depth before a query errors. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:228 | cmd/run/run.go:296 |  |
| OPENFGA_RESOLVENODELIMIT | Second name bound to the same setting as OPENFGA_RESOLVE_NODE_LIMIT. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:228 | cmd/run/run.go:296 |  |
| OPENFGA_RESOLVE_NODE_BREADTH_LIMIT | Nodes evaluated concurrently on one level of a Check resolution tree. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:231 | cmd/run/run.go:298 |  |
| OPENFGA_RESOLVENODEBREADTHLIMIT | Second name bound to the same setting as OPENFGA_RESOLVE_NODE_BREADTH_LIMIT. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:231 | cmd/run/run.go:298 |  |
| OPENFGA_LIST_OBJECTS_DEADLINE | Deadline for ListObjects and StreamedListObjects requests. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:234 | cmd/run/run.go:300 |  |
| OPENFGA_LISTOBJECTSDEADLINE | Second name bound to the same setting as OPENFGA_LIST_OBJECTS_DEADLINE. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:234 | cmd/run/run.go:300 |  |
| OPENFGA_LIST_OBJECTS_MAX_RESULTS | Maximum results of non-streaming ListObjects; 0 returns all. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:237 | cmd/run/run.go:302 |  |
| OPENFGA_LISTOBJECTSMAXRESULTS | Second name bound to the same setting as OPENFGA_LIST_OBJECTS_MAX_RESULTS. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:237 | cmd/run/run.go:302 |  |
| OPENFGA_LIST_OBJECTS_PIPELINE_ENABLED | Enables the ListObjects pipeline optimization. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:240 | cmd/run/run.go:304 |  |
| OPENFGA_LISTOBJECTSPIPELINEENABLED | Second name bound to the same setting as OPENFGA_LIST_OBJECTS_PIPELINE_ENABLED. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:240 | cmd/run/run.go:304 |  |
| OPENFGA_LIST_USERS_DEADLINE | Deadline for ListUsers requests; 0 means none. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:243 | cmd/run/run.go:306 |  |
| OPENFGA_LISTUSERSDEADLINE | Second name bound to the same setting as OPENFGA_LIST_USERS_DEADLINE. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:243 | cmd/run/run.go:306 |  |
| OPENFGA_LIST_USERS_MAX_RESULTS | Maximum results of ListUsers; 0 returns all. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:246 | cmd/run/run.go:308 |  |
| OPENFGA_LISTUSERSMAXRESULTS | Second name bound to the same setting as OPENFGA_LIST_USERS_MAX_RESULTS. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:246 | cmd/run/run.go:308 |  |
| OPENFGA_READ_CHANGES_MAX_PAGE_SIZE | Maximum page size of ReadChanges. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:249 | cmd/run/run.go:310 |  |
| OPENFGA_READCHANGESMAXPAGESIZE | Second name bound to the same setting as OPENFGA_READ_CHANGES_MAX_PAGE_SIZE. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:249 | cmd/run/run.go:310 |  |
| OPENFGA_CHECK_CACHE_LIMIT | Size limit of the check query and iterator caches. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:252 | cmd/run/run.go:312 |  |
| OPENFGA_CHECK_QUERY_CACHE_LIMIT | Deprecated size limit of the check cache; replaced by OPENFGA_CHECK_CACHE_LIMIT. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:256 | cmd/run/run.go:332 |  |
| OPENFGA_CACHE_CONTROLLER_ENABLED | Enables invalidation of the check query and iterator caches from recent tuple writes. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:259 | cmd/run/run.go:336 |  |
| OPENFGA_CACHE_CONTROLLER_TTL | Minimum interval between cache invalidations triggered by Check. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:262 | cmd/run/run.go:338 |  |
| OPENFGA_CACHE_TTL_JITTER_PERCENTAGE | Percentage of the base TTL added as random jitter to each cache entry. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:265 | cmd/run/run.go:340 |  |
| OPENFGA_CHECK_ITERATOR_CACHE_ENABLED | Enables caching of datastore iterators for Check. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:268 | cmd/run/run.go:318 |  |
| OPENFGA_CHECK_ITERATOR_CACHE_MAX_RESULTS | Tuples cached per key by the Check iterator cache. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:271 | cmd/run/run.go:320 |  |
| OPENFGA_CHECK_ITERATOR_CACHE_TTL | TTL of the Check iterator cache entries. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:274 | cmd/run/run.go:322 |  |
| OPENFGA_CHECK_QUERY_CACHE_ENABLED | Enables caching of Check sub-problem results. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:277 | cmd/run/run.go:330 |  |
| OPENFGA_CHECK_QUERY_CACHE_TTL | TTL of the check query cache entries. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:280 | cmd/run/run.go:334 |  |
| OPENFGA_LIST_OBJECTS_ITERATOR_CACHE_ENABLED | Enables caching of datastore iterators for ListObjects. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:283 | cmd/run/run.go:324 |  |
| OPENFGA_LIST_OBJECTS_ITERATOR_CACHE_MAX_RESULTS | Tuples cached per key by the ListObjects iterator cache. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:286 | cmd/run/run.go:326 |  |
| OPENFGA_LIST_OBJECTS_ITERATOR_CACHE_TTL | TTL of the ListObjects iterator cache entries. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:289 | cmd/run/run.go:328 |  |
| OPENFGA_SHARED_ITERATOR_ENABLED | Enables sharing datastore iterators between consumers. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:292 | cmd/run/run.go:314 |  |
| OPENFGA_SHARED_ITERATOR_LIMIT | Maximum number of shared iterators. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:295 | cmd/run/run.go:316 |  |
| OPENFGA_REQUEST_DURATION_DATASTORE_QUERY_COUNT_BUCKETS | Datastore query count buckets used to label request_duration_ms. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:298 | cmd/run/run.go:343 |  |
| OPENFGA_REQUEST_DURATION_DISPATCH_COUNT_BUCKETS | Dispatch count buckets used to label request_duration_ms. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:301 | pkg/server/config/config.go:880 |  |
| OPENFGA_CONTEXT_PROPAGATION_TO_DATASTORE | Propagates the request context to the datastore. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:304 | cmd/run/run.go:347 |  |
| OPENFGA_CHECK_DISPATCH_THROTTLING_ENABLED | Enables throttling of Check requests with many dispatches. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:307 | cmd/run/run.go:349 |  |
| OPENFGA_CHECK_DISPATCH_THROTTLING_FREQUENCY | How often throttled Check dispatches are released. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:310 | cmd/run/run.go:351 |  |
| OPENFGA_CHECK_DISPATCH_THROTTLING_THRESHOLD | Dispatches above which Check requests are throttled. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:313 | cmd/run/run.go:353 |  |
| OPENFGA_CHECK_DISPATCH_THROTTLING_MAX_THRESHOLD | Maximum dispatch threshold for Check throttling. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:316 | cmd/run/run.go:355 |  |
| OPENFGA_LIST_OBJECTS_DISPATCH_THROTTLING_ENABLED | Enables throttling of ListObjects requests with many dispatches. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:319 | cmd/run/run.go:357 |  |
| OPENFGA_LIST_OBJECTS_DISPATCH_THROTTLING_FREQUENCY | How often throttled ListObjects dispatches are released. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:322 | cmd/run/run.go:359 |  |
| OPENFGA_LIST_OBJECTS_DISPATCH_THROTTLING_THRESHOLD | Dispatches above which ListObjects requests are throttled. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:325 | cmd/run/run.go:361 |  |
| OPENFGA_LIST_OBJECTS_DISPATCH_THROTTLING_MAX_THRESHOLD | Maximum dispatch threshold for ListObjects throttling. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:328 | cmd/run/run.go:363 |  |
| OPENFGA_LIST_USERS_DISPATCH_THROTTLING_ENABLED | Enables throttling of ListUsers requests with many dispatches. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:331 | cmd/run/run.go:365 |  |
| OPENFGA_LIST_USERS_DISPATCH_THROTTLING_FREQUENCY | How often throttled ListUsers dispatches are released. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:334 | cmd/run/run.go:367 |  |
| OPENFGA_LIST_USERS_DISPATCH_THROTTLING_THRESHOLD | Dispatches above which ListUsers requests are throttled. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:337 | cmd/run/run.go:369 |  |
| OPENFGA_LIST_USERS_DISPATCH_THROTTLING_MAX_THRESHOLD | Maximum dispatch threshold for ListUsers throttling. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:340 | cmd/run/run.go:371 |  |
| OPENFGA_CHECK_DATASTORE_THROTTLE_THRESHOLD | Datastore requests of a Check allowed before throttling. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:343 | cmd/run/run.go:373 |  |
| OPENFGA_CHECK_DATASTORE_THROTTLE_DURATION | Time a throttled Check datastore request is suspended. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:346 | cmd/run/run.go:375 |  |
| OPENFGA_LIST_OBJECTS_DATASTORE_THROTTLE_THRESHOLD | Datastore requests of a ListObjects allowed before throttling. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:349 | cmd/run/run.go:377 |  |
| OPENFGA_LIST_OBJECTS_DATASTORE_THROTTLE_DURATION | Time a throttled ListObjects datastore request is suspended. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:352 | cmd/run/run.go:379 |  |
| OPENFGA_LIST_USERS_DATASTORE_THROTTLE_THRESHOLD | Datastore requests of a ListUsers allowed before throttling. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:355 | cmd/run/run.go:381 |  |
| OPENFGA_LIST_USERS_DATASTORE_THROTTLE_DURATION | Time a throttled ListUsers datastore request is suspended. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:358 | cmd/run/run.go:383 |  |
| OPENFGA_REQUEST_TIMEOUT | Request timeout; wins over the HTTP upstream timeout when both are set. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:361 | cmd/run/run.go:385 |  |
| OPENFGA_SHUTDOWN_TIMEOUT | How long the server waits for a graceful shutdown. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:364 | cmd/run/run.go:387 |  |
| OPENFGA_PLANNER_EVICTION_THRESHOLD | How long a planner key can stay unused before eviction. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:368 | cmd/run/run.go:389 |  |
| OPENFGA_PLANNER_CLEANUP_INTERVAL | How often the planner checks for stale keys. | no | no | github.com/openfga/openfga | starts | cmd/run/flags.go:370 | cmd/run/run.go:390 |  |
| MYSQL_ROOT_PASSWORD | Root password of the mysql:8 container started by make dev-run DATASTORE=mysql; read by the image, not by OpenFGA. | yes | yes |  | starts, prepares | Makefile:168 |  | `[{"where": "script", "at": "Makefile:168", "how": "literal"}]` |
| MYSQL_DATABASE | Database the mysql:8 container creates at start; read by the image. | no | no |  | starts, prepares | Makefile:168 |  | `[{"where": "script", "at": "Makefile:168", "how": "literal"}]` |
| POSTGRES_USER | Superuser name of the Postgres container; read by the postgres image. | no | no |  | starts, prepares | docker-compose.yaml:11, Makefile:176 |  | `[{"where": "compose", "at": "docker-compose.yaml:11", "how": "literal"}, {"where": "script", "at": "Makefile:176", "how": "literal"}]` |
| POSTGRES_PASSWORD | Superuser password of the Postgres container; read by the postgres image. | yes | yes |  | starts, prepares | docker-compose.yaml:12, Makefile:176 |  | `[{"where": "compose", "at": "docker-compose.yaml:12", "how": "literal"}, {"where": "script", "at": "Makefile:176", "how": "literal"}]` |
| CODECOV_TOKEN | Token of the Codecov coverage upload. | yes | no |  | tests | .github/workflows/pull_request.yaml:67, .github/workflows/main.yaml:45 |  | `[{"where": "ci", "at": ".github/workflows/pull_request.yaml:67", "how": "secret"}]` |
| DOCKERHUB_USERNAME | Docker Hub account of the image publication. | yes | yes |  | release | .github/workflows/release.yaml:44, .github/workflows/release-nightly.yaml:31 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:44", "how": "secret"}]` |
| DOCKERHUB_TOKEN | Docker Hub access token of the image publication. | yes | yes |  | release | .github/workflows/release.yaml:45, .github/workflows/release-nightly.yaml:32 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:45", "how": "secret"}]` |
| GORELEASER_GITHUB_TOKEN | GitHub token GoReleaser uses to create the release. | yes | yes |  | release | .github/workflows/release.yaml:68, .github/workflows/create-release-tag.yaml:63 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:68", "how": "secret"}]` |
| SNYK_TOKEN | Token of the Snyk image scan. | yes | no |  | release | .github/workflows/release.yaml:118 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:118", "how": "secret"}]` |
| RELEASER_APP_CLIENT_ID | Client ID of the GitHub App that opens the Helm chart release pull request. | yes | no |  | release | .github/workflows/create-helm-release-pr.yaml:67 |  | `[{"where": "ci", "at": ".github/workflows/create-helm-release-pr.yaml:67", "how": "secret"}]` |
| RELEASER_APP_PRIVATE_KEY | Private key of that GitHub App. | yes | no |  | release | .github/workflows/create-helm-release-pr.yaml:68 |  | `[{"where": "ci", "at": ".github/workflows/create-helm-release-pr.yaml:68", "how": "secret"}]` |
| GH_TOKEN | GitHub token for the gh CLI steps of the release and Helm release workflows. | yes | no |  | release | .github/workflows/release.yaml:173, .github/workflows/release.yaml:212, .github/workflows/create-helm-release-pr.yaml:81 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:173", "how": "secret"}]` |
| ARTIFACTS | GoReleaser artifacts JSON from the goreleaser step, read to compute binary hashes and the image digest. | no | yes |  | release | .github/workflows/release.yaml:84, .github/workflows/release.yaml:95 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:81", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yaml:95", "how": "variable"}]` |
| PROVENANCE | Name of the SLSA provenance file uploaded to and downloaded from the draft release. | no | yes |  | release | .github/workflows/release.yaml:177, .github/workflows/release.yaml:217 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:174", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yaml:213", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yaml:221", "how": "variable"}]` |
| IMAGE | Image name (openfga/openfga) whose provenance attestation cosign verifies. | no | yes |  | release | .github/workflows/release.yaml:254 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:247", "how": "literal"}]` |
| DIGEST | Digest of the published image, from the goreleaser job outputs. | no | yes |  | release | .github/workflows/release.yaml:254 |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:248", "how": "variable"}]` |
| TAG | Released version used to name the Helm chart release branch in the checked-out helm-charts repository. | no | yes |  | release | .github/workflows/create-helm-release-pr.yaml:87 |  | `[{"where": "ci", "at": ".github/workflows/create-helm-release-pr.yaml:82", "how": "variable"}]` |
| GITHUB_TOKEN | Workflow GitHub token: GoReleaser's token (the release job sets it from GORELEASER_GITHUB_TOKEN), the ghcr.io login, the benchmark comparison and the permission checks of the release-tag and Helm workflows. | yes | yes |  | release, tests | .github/workflows/release-nightly.yaml:42, .github/workflows/release.yaml:52, .github/workflows/release.yaml:68, .github/workflows/pull_request.yaml:333, .github/workflows/main.yaml:166, .github/workflows/create-release-tag.yaml:28, .github/workflows/create-helm-release-pr.yaml:28 |  | `[{"where": "ci", "at": ".github/workflows/release-nightly.yaml:42", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yaml:68", "how": "reference"}]` |
| CI | When set (by the CI runner), make test-docker skips building the openfga/openfga:dockertest image. | no | no | github.com/openfga/openfga | tests | Makefile:144 |  |  |
| DATASTORE | Datastore of make dev-run: in-memory (default), mysql, postgres or sqlite. | no | no | github.com/openfga/openfga | starts, prepares | Makefile:160 | Makefile:11 |  |
| BUILD_DIR | Output folder of make build (default ./dist). | no | no | github.com/openfga/openfga | builds | Makefile:67 | Makefile:7 |  |
| FILTER | go test -run pattern that narrows make test, test-unit, test-storage and test-matrix. | no | no | github.com/openfga/openfga | tests | Makefile:94, Makefile:109, Makefile:121, Makefile:133 |  |  |
| GO_BIN | Folder where the Makefile installs golangci-lint, mockgen, CompileDaemon and openfga (default GOPATH/bin). | no | no | github.com/openfga/openfga | prepares, starts, tests | Makefile:42, Makefile:46, Makefile:50, Makefile:158 | Makefile:8 |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/openfga/openfga |  | token | AuthFromMD(ctx, "Bearer") | With authn method preshared, every API call carries Authorization: Bearer and one of the configured keys, compared in constant time; there is no account, the operator chooses the keys. The default method is none (pkg/server/config/config.go:909), used by compose and make dev-run, and needs no credential. | internal/authn/presharedkey/presharedkey.go:38 | internal/authn/presharedkey/presharedkey.go:50 | `{"from": "none", "env": ["OPENFGA_AUTHN_METHOD", "OPENFGA_AUTHN_PRESHARED_KEYS"], "at": "cmd/run/run.go:564"}` | Preshared key request authentication, Access control of API calls |  |
| github.com/openfga/openfga |  | token | AuthFromMD(ctx, "Bearer") | Preshared keys written in the test configuration of cmd/run and tests/functional_test.go:351 to exercise the bearer check. | internal/authn/presharedkey/presharedkey.go:38 | internal/authn/presharedkey/presharedkey.go:50 | `{"from": "fixture", "env": [], "at": "cmd/run/run_test.go:249"}` | tests of github.com/openfga/openfga, Preshared key request authentication |  |
| github.com/openfga/openfga |  | external provider | grpcauth.AuthFromMD(requestContext, "Bearer") | With authn method oidc, a bearer JWT issued by the configured OpenID Connect provider is verified against the issuer's JWKS, audience, issuer aliases and allowed subjects; the client ID comes from the configured claims. | internal/authn/oidc/oidc.go:93 | internal/authn/oidc/oidc.go:109 | `{"from": "external", "env": ["OPENFGA_AUTHN_METHOD", "OPENFGA_AUTHN_OIDC_ISSUER", "OPENFGA_AUTHN_OIDC_AUDIENCE"], "at": "cmd/run/run.go:567"}` | OIDC token authentication, Access control of API calls | OpenID Connect provider |
| github.com/openfga/openfga |  | external provider | grpcauth.AuthFromMD(requestContext, "Bearer") | The cmd/run tests start a mock OIDC issuer (internal/mocks/mock_oidc_server.go:30) and sign their own tokens with it (cmd/run/run_test.go:570). | internal/authn/oidc/oidc.go:93 | internal/authn/oidc/oidc.go:109 | `{"from": "fixture", "env": [], "at": "cmd/run/run_test.go:566"}` | tests of github.com/openfga/openfga, OIDC token authentication | OpenID Connect provider |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The protobuf contract of the OpenFGA and AuthZEN services (request and response messages, google.api.http bindings) | it lives in the external module github.com/openfga/api/proto (go.mod:33); the APIs are modelled from the server handlers and the registrations in cmd/run/run.go |
| The fully qualified gRPC name of the AuthZEN service and the HTTP paths of the OpenFGA methods that no Go file calls over HTTP | neither is written in the Go code or tests of the repository; the editor request file docs/http/openfga.http writes seven of these paths but is documentation that no test or workflow runs, so it is not cited as proof |
| Non-code files: docs/, plans/, .github/instructions/, README.md, CHANGELOG.md, CONTRIBUTING.md, RELEASES.md, SECURITY.md, AGENTS.md, CLAUDE.md, openfga-logo.png and the Grafana dashboard JSON | documentation, plans, images and dashboard data rather than runtime parts |
| scripts/create-release-pr.sh and the Helm chart release workflow | release chores outside the server's runtime; no Helm chart is in this repository |
| The hosted playground at play.fga.dev | the local page only frames it; which API calls it makes is decided by code outside the repository |

### Of the graph

| what | class |
| --- | --- |
| the gRPC services and their HTTP bindings (google.api.http annotations) are declared in the external module github.com/openfga/api/proto (go.mod:33), not in this repository; the HTTP gateway routes listed here are only those whose method and path a test of the repository calls | external_contract |
| the HTTP method and path of GetStore, DeleteStore, ReadAuthorizationModel, ReadAuthorizationModels, Read, ReadChanges, BatchCheck, WriteAssertions and ReadAssertions are served by the gateway (cmd/run/run.go:785) but no Go file of the repository calls them over HTTP; the editor request file docs/http/openfga.http, which no test or workflow runs, writes the method and path of GetStore, DeleteStore, ReadChanges, Read, BatchCheck and the two model reads (lines 53, 59, 182, 201, 340, 69, 74) and none for the assertions; as documentation it is a hint, not a declaration of the binding, so these routes are not listed | external_contract |
| the fully qualified gRPC name of the AuthZEN service is not written in the repository, so its six methods are listed only by their HTTP gateway paths | external_contract |
| the HTTP verb of the AuthZEN endpoints /stores/{store_id}/access/v1/evaluations, /search/subject, /search/resource and /search/action (handlers Evaluations, SubjectSearch, ResourceSearch, ActionSearch in pkg/server/authzen.go, registered by RegisterAuthZenServiceHandler at cmd/run/run.go:788) is not written in the repository, so they are not listed as entry points; only evaluation (POST) and the discovery (GET) have a verb in the tests | external_contract |
| the hosted playground at play.fga.dev decides which HTTP routes it calls; its code is outside the repository | outside_repository |

### Of the commands

| unit | what | why | class | at |
| --- | --- | --- | --- | --- |
| github.com/openfga/openfga | the mysql docker run of make dev-run sets the root password as a literal | a credential written in a tracked file; the value is not copied here | secret_in_source | Makefile:168 |
| github.com/openfga/openfga | the mysql migrate of make dev-run passes a datastore URI with a literal credential | a credential written in a tracked file; the value is not copied here | secret_in_source | Makefile:170 |
| github.com/openfga/openfga | the mysql dev run passes a datastore URI with a literal credential | a credential written in a tracked file; the value is not copied here | secret_in_source | Makefile:171 |
| github.com/openfga/openfga | the postgres docker run of make dev-run sets the database password as a literal | a credential written in a tracked file; the value is not copied here | secret_in_source | Makefile:176 |
| github.com/openfga/openfga | the postgres migrate of make dev-run passes a datastore URI with a literal credential | a credential written in a tracked file; the value is not copied here | secret_in_source | Makefile:178 |
| github.com/openfga/openfga | the postgres dev run passes a datastore URI with a literal credential | a credential written in a tracked file; the value is not copied here | secret_in_source | Makefile:179 |
| github.com/openfga/openfga | the compose postgres service sets its password as a literal | a credential written in a tracked file; the value is not copied here | secret_in_source | docker-compose.yaml:12 |
| github.com/openfga/openfga | the compose migrate service sets OPENFGA_DATASTORE_URI with a literal credential | a credential written in a tracked file; the value is not copied here | secret_in_source | docker-compose.yaml:27 |
| github.com/openfga/openfga | the compose openfga service sets OPENFGA_DATASTORE_URI with a literal credential | a credential written in a tracked file; the value is not copied here | secret_in_source | docker-compose.yaml:41 |
| github.com/openfga/openfga | the Playground page has no browser test; cmd/run/run_test.go only calls the HTTP and gRPC APIs | no Playwright, Cypress or similar configuration exists in the repository | no_ui_tests | assets/playground/index.html:12 |
| github.com/openfga/openfga | golangci-lint (make lint at Makefile:80, and golangci-lint-action v2.15.0 at .github/workflows/pull_request.yaml:26), govulncheck (pull_request.yaml:210), CodeQL (codeql.yml:77), make clean and make help (Makefile:28, 25), and the release steps after GoReleaser (Snyk scan, SLSA provenance upload with gh release, slsa-verifier and cosign verify-attestation in release.yaml:116-254) are none of the five kinds | the commands kinds have no lint or scan kind | other_kind | Makefile:80 |
| github.com/openfga/openfga | the SLSA provenance generators (.github/workflows/release.yaml:148, 188), the undraft reusable workflow (release.yaml:200) and the Claude code review workflow (.github/workflows/claude-code-review.yaml:18) run code defined in other repositories; the Helm release workflow edits the openfga/helm-charts repository (create-helm-release-pr.yaml:75) | reusable workflows referenced by tag outside this checkout | outside_repository | .github/workflows/release.yaml:148 |
