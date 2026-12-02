# Biff (`biff`)

Written by `python tests/references/case_pages.py` from the references in `examples/biff/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jacobobryant/biff |
| commit | bb789b6bdd2008767f6649865c7e8174e1832d5e |
| licence | MIT |
| why | Clojure deps.edn full-stack web framework (Biff 2.0.6) organized as a 15-library monorepo with a shared deps/deps.edn version catalog, runnable demos and an Incus e2e app, integrating Ring/Reitit/Jetty, Datastar SSE hypermedia, SQLite (sqlite3def and Litestream S3 replication), XTDB (optional S3 and Kafka), Tailwind CSS, email-code authentication (Turnstile/reCAPTCHA/hCaptcha), an admin dashboard, Aero config, and the biff.run/biff.tasks CLI runner. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 78 |
| flows | 21 |
| flow steps | 120 |
| modules | 19 |
| entry points | 123 |
| routes joined to callers | 35 |
| external calls | 22 |
| stores | 20 |
| declared commands | 36 |
| proposed commands | 3 |
| environment variables | 12 |
| of which secret | 3 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Biff | altro |  |  |  | Modular full-stack Clojure web framework monorepo comprising 15 libraries, a shared dependency catalog, runnable web demos, CLI developer tooling, and an Incus end-to-end test suite. | . | `[{"at": "README.md:1", "has": "Biff: full-stack Clojure web framework"}, {"at": "dev/config.edn:3", "has": "2.0.6"}]` |  |  |  |  |  |  |  |
| Core & Configuration | funzionalità |  | Biff |  | Foundational libraries providing module lifecycle management, Malli schema validation, Aero and config.env loading, pure effect state machines, shared helpers, and the defaults bundle. | libs/core/src, libs/config/src, libs/fx/src, libs/fx/resources, libs/stuff/src, libs/defaults | `[{"at": "libs/core/src/com/biffweb/core/impl/system.clj:82", "has": "(defn start"}, {"at": "libs/config/src/com/biffweb/config.clj:66", "has": "(defn- start"}]` |  |  |  |  |  |  |  |
| Web & Realtime Framework | servizio o API |  | Biff |  | Ring, Reitit, and Jetty virtual-thread HTTP server with security/session middleware and Datastar Brotli-compressed SSE live rendering. | libs/ring/src, libs/ring/resources, libs/datastar/src | `[{"at": "libs/ring/src/com/biffweb/ring/impl/server.clj:48", "has": "ring.adapter.jetty/run-jetty"}, {"at": "libs/datastar/src/com/biffweb/datastar/impl.clj:324", "has": "(defn wrap-sse-render"}]` |  |  |  |  |  |  |  |
| Graph & Database Adapters | funzionalità |  | Biff |  | EQL graph query resolver engine paired with SQLite and XTDB v2 database adapters, authorization diffs, and key-value backends. | libs/graph/src, libs/graph/resources, libs/graph/dev, libs/sqlite/src, libs/xtdb/src | `[{"at": "libs/graph/src/com/biffweb/graph.clj:112", "has": "(defn query"}, {"at": "libs/sqlite/src/com/biffweb/sqlite/impl/system.clj:57", "has": "(defn module"}, {"at": "libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:89", "has": "(defn module"}]` |  |  |  |  |  |  |  |
| SQLite database | database |  | Biff | SQLite | WAL-mode SQLite persistence managed through HikariCP read pool, single write connection, sqlite3def declarative migrations, and optional Litestream S3 replication. | libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj, libs/sqlite/src/com/biffweb/sqlite/impl/execute.clj, libs/sqlite/src/com/biffweb/sqlite/impl/kv.clj, libs/sqlite/src/com/biffweb/sqlite/impl/schema.clj, libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj | `[{"at": "libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj:20", "has": "jdbc:sqlite:"}, {"at": "libs/sqlite/src/com/biffweb/sqlite/impl/defaults.clj:4", "has": "storage/sqlite/main.db"}]` |  |  |  |  |  |  |  |
| XTDB database | database |  | Biff | XTDB | In-process XTDB v2 bitemporal database with HikariCP connection pool, transaction listener, and optional S3 object storage and Kafka transaction log. | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj, libs/xtdb/src/com/biffweb/xtdb/impl/tx.clj, libs/xtdb/src/com/biffweb/xtdb/impl/kv.clj | `[{"at": "libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:62", "has": "xt.node/start-node"}]` |  |  |  |  |  |  |  |
| Background Workers | funzionalità |  | Biff |  | In-memory priority job queues and Chime-backed scheduled task execution. | libs/background/src | `[{"at": "libs/background/src/com/biffweb/background/impl.clj:13", "has": "(defn- start-scheduled-tasks"}, {"at": "libs/background/src/com/biffweb/background/impl.clj:67", "has": "(defn- start-queues"}]` |  |  |  |  |  |  |  |
| Authentication | autenticazione |  | Biff | Browser | Passwordless email one-time code sign-in and sign-up library with optional Turnstile, reCAPTCHA, or hCaptcha verification and CSRF protection. | libs/authenticate/src | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/system.clj:60", "has": "(defn routes"}]` |  |  |  |  |  |  |  |
| Admin dashboard | applicazione |  | Biff | Browser | Embeddable administrative web interface with usage metrics, searchable user directory, impersonation links, Tufte profiling views, Telemere error alerting, and JVM/disk telemetry. | libs/admin/src, libs/admin/resources, libs/admin/dev | `[{"at": "libs/admin/src/com/biffweb/admin/impl/module.clj:31", "has": "(defn module"}]` |  |  |  |  |  |  |  |
| Auth demo | applicazione |  | Biff | Browser | Standalone Jetty and Reitit demonstration web application for biff.authenticate with an in-memory atom store, stdout email printer, and nREPL server. | libs/authenticate/demo | `[{"at": "libs/authenticate/demo/demo.clj:113", "has": "(defn -main"}]` |  |  |  |  |  |  |  |
| Datastar chat demo | applicazione |  | Biff | Browser | Standalone Jetty live multi-channel chat application showcasing biff.datastar Brotli SSE patching and per-tab state. | libs/datastar/demo | `[{"at": "libs/datastar/demo/com/biffweb/datastar/demo.clj:424", "has": "(defn -main"}]` |  |  |  |  |  |  |  |
| Core demo | applicazione |  | Biff | Browser | Minimal Jetty web application demonstrating biff.core module initialization, start order, and Malli schema registration. | libs/core/demo | `[{"at": "libs/core/demo/com/example.clj:30", "has": "(defn -main"}]` |  |  |  |  |  |  |  |
| CLI task runner & tooling | applicazione |  | Biff |  | Clojure CLI task runner (biff.run), reusable app and library tasks (biff.tasks), and monorepo maintenance tasks for docs, version syncing, and Clojars releases. | libs/run/src, libs/run/demo, libs/tasks/src, libs/tasks/resources, dev, deps, bin | `[{"at": "dev/tasks.clj:5", "has": "(def tasks"}, {"at": "libs/run/src/com/biffweb/run.clj:77", "has": "(defn main"}]` |  |  |  |  |  |  |  |
| Test suites & E2E fixture | altro |  | Biff |  | Kaocha unit tests spanning 14 libraries plus the Incus container end-to-end test harness and minimal HTTP/nREPL fixture app. | tests.edn, libs/admin/test, libs/authenticate/test, libs/background/test, libs/config/test, libs/core/test, libs/datastar/test, libs/fx/test, libs/graph/test, libs/ring/test, libs/run/test, libs/sqlite/test, libs/stuff/test, libs/tasks/test, libs/xtdb/test, libs/tasks/dev/tasks.clj, libs/tasks/dev/com/biffweb/tasks/e2e.clj, libs/tasks/dev/com/biffweb/tasks/e2e-app | `[{"at": "tests.edn:1", "has": "#kaocha/v1"}, {"at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:397", "has": "(defn test-e2e"}]` |  |  |  |  |  |  |  |
| Repository automation | altro |  | Biff |  | GitHub Actions code-quality workflow across Linux, macOS, and Windows runners, clj-kondo hooks/config, cljfmt formatting rules, and a pending workflow in libs/fx. | .github, .clj-kondo, .cljfmt.edn, libs/fx/pending-workflows | `[{"at": ".github/workflows/code-quality.yml:1", "has": "name: code quality"}, {"at": ".cljfmt.edn:1", "has": ":align-form-columns?"}]` |  |  |  |  |  |  |  |
| Configuration loader | funzionalità |  | Core & Configuration |  | Reads config.edn with Aero, resolving #biff/env and redacted #biff/secret tags from system properties, process environment, and config.env. | libs/config/src/com/biffweb/config.clj, libs/stuff/src/com/biffweb/stuff/secret.clj | `[{"at": "libs/config/src/com/biffweb/config.clj:74", "has": "aero/read-config"}]` |  |  |  |  |  |  |  |
| Config environment file | filesystem |  | Core & Configuration |  | Optional local config.env and config.prod.env files read by biff.config and generated from TEMPLATE files by biff.tasks init. | libs/config/src/com/biffweb/config.clj, libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/TEMPLATE.config.env, libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/TEMPLATE.config.prod.env | `[{"at": "libs/config/src/com/biffweb/config.clj:44", "has": "(slurp \"config.env\")"}, {"at": "libs/tasks/src/com/biffweb/tasks/impl/init.clj:135", "has": "TEMPLATE.config.env"}]` |  |  |  |  |  |  |  |
| Module lifecycle & effects | funzionalità |  | Core & Configuration |  | Starts and stops ordered modules, validates keys against the Malli registry, broadcasts :biff.core/on-tx hooks, and executes pure effect state machines. | libs/core/src/com/biffweb/core/impl/system.clj, libs/core/src/com/biffweb/core/impl/validation.clj, libs/fx/src/com/biffweb/fx/impl.clj, libs/fx/src/com/biffweb/fx/impl/pipeline.clj | `[{"at": "libs/core/src/com/biffweb/core/impl/system.clj:6", "has": ":biff.core/on-tx"}, {"at": "libs/fx/src/com/biffweb/fx/impl.clj:15", "has": ":biff.fx/http"}]` |  |  |  |  |  |  |  |
| Ring HTTP server & middleware | servizio o API |  | Web & Realtime Framework |  | Jetty virtual-thread server and Reitit router with Fetch-Metadata CSRF protection, encrypted cookie/memory sessions, SSL/HSTS, Muuntaja negotiation, and static resources. | libs/ring/src/com/biffweb/ring/impl/server.clj, libs/ring/src/com/biffweb/ring/impl/middleware.clj, libs/ring/src/com/biffweb/ring/impl/path.clj | `[{"at": "libs/ring/src/com/biffweb/ring/impl/server.clj:60", "has": "VirtualThreadPool"}, {"at": "libs/ring/src/com/biffweb/ring/impl/middleware.clj:48", "has": "(defn wrap-csrf-protection"}]` |  |  |  |  |  |  |  |
| Datastar SSE middleware | funzionalità |  | Web & Realtime Framework |  | Parses Datastar signals, derives scoped UUIDv5 tab IDs, maintains long-lived Brotli-compressed SSE streams, and pushes DOM patches on refresh or :biff.core/on-tx. | libs/datastar/src/com/biffweb/datastar/impl.clj, libs/datastar/src/com/biffweb/datastar/impl/uuid.clj | `[{"at": "libs/datastar/src/com/biffweb/datastar/impl.clj:354", "has": ":biff.ring/site-middleware [wrap-sse-render]"}, {"at": "libs/datastar/src/com/biffweb/datastar/impl.clj:241", "has": "(defn refresh"}]` |  |  |  |  |  |  |  |
| Graph query engine | funzionalità |  | Graph & Database Adapters |  | Resolves EQL attribute and join queries across batched resolvers with per-query caching and middleware hooks. | libs/graph/src/com/biffweb/graph.clj, libs/graph/src/com/biffweb/graph/impl/query.clj, libs/graph/src/com/biffweb/graph/impl/resolver.clj, libs/graph/src/com/biffweb/graph/impl/ctx.clj | `[{"at": "libs/graph/src/com/biffweb/graph.clj:112", "has": "(defn query"}]` |  |  |  |  |  |  |  |
| SQLite adapter | funzionalità |  | Graph & Database Adapters |  | Generates SQLite graph resolvers, validates and coerces HoneySQL queries, enforces authorization diffs, and runs declarative schema migrations. | libs/sqlite/src/com/biffweb/sqlite.clj, libs/sqlite/src/com/biffweb/sqlite/impl/authorize.clj, libs/sqlite/src/com/biffweb/sqlite/impl/resolver.clj, libs/sqlite/src/com/biffweb/sqlite/impl/validate.clj, libs/sqlite/src/com/biffweb/sqlite/impl/coerce.clj | `[{"at": "libs/sqlite/src/com/biffweb/sqlite/impl/authorize.clj:37", "has": "(def input-schema"}, {"at": "libs/sqlite/src/com/biffweb/sqlite/impl/system.clj:32", "has": "resolver/make-resolvers"}]` |  |  |  |  |  |  |  |
| XTDB adapter | funzionalità |  | Graph & Database Adapters |  | Expands Biff transaction ops, validates Malli schemas, enforces authorization diffs, and exposes batched XTDB graph resolvers. | libs/xtdb/src/com/biffweb/xtdb.clj, libs/xtdb/src/com/biffweb/xtdb/impl/authorize.clj, libs/xtdb/src/com/biffweb/xtdb/impl/resolver.clj | `[{"at": "libs/xtdb/src/com/biffweb/xtdb/impl/authorize.clj:62", "has": "(defn authorized-write"}, {"at": "libs/xtdb/src/com/biffweb/xtdb/impl/tx.clj:166", "has": "(defn expand-ops"}]` |  |  |  |  |  |  |  |
| SQLite KV store | entità |  | SQLite database | SQLite database | The biff_sqlite_kv SQLite table storing Nippy-serialized key-value records partitioned by namespace. | libs/sqlite/src/com/biffweb/sqlite/impl/kv.clj, store:sqlite/biff-sqlite-kv | `[{"at": "libs/sqlite/src/com/biffweb/sqlite/impl/kv.clj:11", "has": "(def columns"}, {"at": "libs/sqlite/src/com/biffweb/sqlite/impl/kv.clj:32", "has": ":insert-into   :biff-sqlite-kv"}]` |  |  |  |  |  |  |  |
| SQLite database file | filesystem |  | SQLite database |  | Local SQLite file (default storage/sqlite/main.db), generated schema file (resources/schema.sql), and Litestream config (storage/litestream/litestream.yml). | libs/sqlite/src/com/biffweb/sqlite/impl/defaults.clj, libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj | `[{"at": "libs/sqlite/src/com/biffweb/sqlite/impl/defaults.clj:4", "has": "storage/sqlite/main.db"}, {"at": "libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj:69", "has": "(spit schema-path full-sql)"}]` |  |  |  |  |  |  |  |
| XTDB KV store | entità |  | XTDB database | XTDB database | The biff-xtdb-kv XTDB table storing Nippy-serialized key-value documents partitioned by namespace. | libs/xtdb/src/com/biffweb/xtdb/impl/kv.clj, store:xtdb/biff-xtdb-kv | `[{"at": "libs/xtdb/src/com/biffweb/xtdb/impl/kv.clj:19", "has": ":put-docs :biff-xtdb-kv"}]` |  |  |  |  |  |  |  |
| XTDB local storage | filesystem |  | XTDB database |  | Local XTDB storage, transaction log, and remote object-store cache directories under storage/xtdb2/. | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj | `[{"at": "libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:34", "has": "storage/xtdb2/storage"}, {"at": "libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:42", "has": "storage/xtdb2/log"}]` |  |  |  |  |  |  |  |
| Job queue | coda |  | Background Workers |  | In-memory PriorityBlockingQueue instances drained by fixed thread pools with :biff.background.fx/submit-jobs effect integration. | libs/background/src/com/biffweb/background/impl.clj, store:memory/background-queues | `[{"at": "libs/background/src/com/biffweb/background/impl.clj:28", "has": "PriorityBlockingQueue."}, {"at": "libs/background/src/com/biffweb/background/impl.clj:76", "has": "(defn submit-jobs"}]` |  |  |  |  |  |  |  |
| Task scheduler | lavoro a orario |  | Background Workers |  | Chime scheduler executing module-registered :biff.background/tasks on their declared time sequences. | libs/background/src/com/biffweb/background/impl.clj | `[{"at": "libs/background/src/com/biffweb/background/impl.clj:16", "has": "chime/chime-at"}]` |  |  |  |  |  |  |  |
| Sign in / sign up | schermata |  | Authentication | Browser | Server-rendered sign-in email entry form and 6-digit verification code entry form served at /signin. | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:214", "has": "(defn signin-page"}, {"at": "libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:221", "has": "signin-page-path"}]` | GET /signin |  |  |  |  |  |  |
| Authentication routes | servizio o API |  | Authentication |  | Reitit handlers that generate and email 6-digit codes, verify hashed codes with retry/expiry limits, create or load users, and clear sessions. | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj, libs/authenticate/src/com/biffweb/authenticate/impl/system.clj | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:163", "has": "/_biff/auth/send-code"}, {"at": "libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:165", "has": "/_biff/auth/signout"}]` | POST /_biff/auth/send-code, POST /_biff/auth/verify-code, POST /_biff/auth/signout |  |  |  |  |  |  |
| Captcha verification | funzionalità |  | Authentication |  | Provider configurations and :biff.fx/http verification pipelines for Cloudflare Turnstile, Google reCAPTCHA v2/v3, and hCaptcha. | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:11", "has": "turnstile-verify"}, {"at": "libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:47", "has": "recaptcha-verify"}, {"at": "libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:96", "has": "hcaptcha-verify"}]` |  |  |  |  |  |  |  |
| Sign-in code record | entità |  | Authentication | SQLite database, XTDB database | SHA-256 hashed verification code, creation timestamp, failed-attempt counter, and saved form params stored under :biff.auth/signin. | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj, store:kv/biff.auth:signin | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:79", "has": ":biff.core/kv-set :biff.auth/signin"}]` |  |  |  |  |  |  |  |
| User session | entità |  | Authentication | Browser | Ring HTTP session (encrypted cookie or memory store) carrying :uid for authenticated users and :anon-uid for anonymous Datastar tabs. | libs/ring/src/com/biffweb/ring/impl/middleware.clj, store:cookies/session | `[{"at": "libs/ring/src/com/biffweb/ring/impl/middleware.clj:138", "has": "cookie/cookie-store"}, {"at": "libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:143", "has": "(assoc :uid user-id)"}]` |  |  |  |  |  |  |  |
| Admin access guard | autenticazione |  | Admin dashboard |  | Middleware checking session :uid against :biff.admin/admin-user-id, returning 401/403 or the Admin Setup helper page when unconfigured. | libs/admin/src/com/biffweb/admin/impl/util.clj, libs/admin/src/com/biffweb/admin/impl/ui.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/util.clj:5", "has": "(defn wrap-admin-access"}, {"at": "libs/admin/src/com/biffweb/admin/impl/ui.clj:55", "has": "(defn admin-setup-page"}]` |  |  |  |  |  |  |  |
| Metrics page | schermata |  | Admin dashboard | Browser | Admin dashboard tab displaying 30-day DAU, WAU, daily signups, and optional daily revenue computed from host callbacks. | libs/admin/src/com/biffweb/admin/impl/metrics.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/metrics.clj:121", "has": "/_biff/admin"}]` | GET /_biff/admin |  |  |  |  |  |  |
| Users page | schermata |  | Admin dashboard | Browser | Paginated, searchable user directory with one-click impersonation sign-in link generation. | libs/admin/src/com/biffweb/admin/impl/users.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/users.clj:166", "has": "\"/users\""}]` | GET /_biff/admin/users |  |  |  |  |  |  |
| Admin impersonation routes | servizio o API |  | Admin dashboard |  | Generates 32-byte 5-minute single-use impersonation codes and exchanges them for a session as the target user. | libs/admin/src/com/biffweb/admin/impl/users.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/users.clj:164", "has": "/_biff/admin/signin/:code"}, {"at": "libs/admin/src/com/biffweb/admin/impl/users.clj:167", "has": "/generate-signin-code"}]` | POST /_biff/admin/generate-signin-code, GET /_biff/admin/signin/:code |  |  |  |  |  |  |
| Performance page | schermata |  | Admin dashboard | Browser | Displays formatted Tufte profiling tables for the last 7 UTC days across HTTP routes and graph resolvers. | libs/admin/src/com/biffweb/admin/impl/profiling.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/profiling.clj:138", "has": "\"/performance\""}]` | GET /_biff/admin/performance |  |  |  |  |  |  |
| Errors page | schermata |  | Admin dashboard | Browser | Lists recent application exceptions from the past 72 hours, shows full stack traces, and triggers a test error alert. | libs/admin/src/com/biffweb/admin/impl/alerts.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/alerts.clj:203", "has": "\"/errors\""}, {"at": "libs/admin/src/com/biffweb/admin/impl/alerts.clj:206", "has": "\"/test-alert\""}]` | GET /_biff/admin/errors, GET /_biff/admin/stacktrace/:index, POST /_biff/admin/test-alert |  |  |  |  |  |  |
| System resources page | schermata |  | Admin dashboard | Browser | Displays live JVM heap usage, disk usage for user.dir, and OS CPU load average. | libs/admin/src/com/biffweb/admin/impl/resource.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/resource.clj:70", "has": "\"/system\""}]` | GET /_biff/admin/system |  |  |  |  |  |  |
| Admin static assets | filesystem |  | Admin dashboard |  | Compiled Tailwind stylesheet and clipboard helper JavaScript served from classpath resources. | libs/admin/resources/com/biffweb/admin/main.css, libs/admin/resources/com/biffweb/admin/main.js, libs/admin/src/com/biffweb/admin/impl/ui.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/ui.clj:83", "has": "/_biff/admin/main.css"}, {"at": "libs/admin/src/com/biffweb/admin/impl/ui.clj:84", "has": "/_biff/admin/main.js"}]` | GET /_biff/admin/main.css, GET /_biff/admin/main.js |  |  |  |  |  |  |
| Hourly profiling flush | lavoro a orario |  | Admin dashboard |  | Scheduled hourly background task flushing in-memory Tufte pstats into the KV store under :biff.admin/pstats. | libs/admin/src/com/biffweb/admin/impl/profiling.clj, libs/admin/src/com/biffweb/admin/impl/module.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/module.clj:40", "has": "profiling/hourly-schedule"}, {"at": "libs/admin/src/com/biffweb/admin/impl/profiling.clj:70", "has": "(defn flush-pstats!"}]` |  |  |  |  |  |  |  |
| Error alert handler | funzionalità |  | Admin dashboard |  | Telemere signal handler forwarding tools.logging errors, keeping the last 20 errors in memory, rate-limiting email alerts to once per 5 minutes, and persisting batches to KV. | libs/admin/src/com/biffweb/admin/impl/alerts.clj | `[{"at": "libs/admin/src/com/biffweb/admin/impl/alerts.clj:105", "has": "tel/add-handler! :biff.admin/alerts"}, {"at": "libs/admin/src/com/biffweb/admin/impl/alerts.clj:36", "has": "(defn- handle-error"}]` |  |  |  |  |  |  |  |
| Profiling statistics | entità |  | Admin dashboard | SQLite database, XTDB database | Daily Tufte timing statistics accumulated in :biff.admin/pstats atom and flushed to KV namespace :biff.admin/pstats. | libs/admin/src/com/biffweb/admin/impl/profiling.clj, store:kv/biff.admin:pstats, store:memory/admin-pstats | `[{"at": "libs/admin/src/com/biffweb/admin/impl/profiling.clj:76", "has": "kv-set ctx :biff.admin/pstats"}]` |  |  |  |  |  |  |  |
| Recorded exceptions | entità |  | Admin dashboard | SQLite database, XTDB database | Recent exception summaries and stack traces held in :biff.admin/alert-state and persisted per hostname in KV namespace :biff.admin/errors. | libs/admin/src/com/biffweb/admin/impl/alerts.clj, store:kv/biff.admin:errors, store:memory/admin-alert-state | `[{"at": "libs/admin/src/com/biffweb/admin/impl/alerts.clj:92", "has": "kv-set ctx :biff.admin/errors"}]` |  |  |  |  |  |  |  |
| Admin impersonation code | entità |  | Admin dashboard | SQLite database, XTDB database | Short-lived impersonation token mapped to target user ID and generation timestamp in KV namespace :biff.admin/signin-code. | libs/admin/src/com/biffweb/admin/impl/users.clj, store:kv/biff.admin:signin-code | `[{"at": "libs/admin/src/com/biffweb/admin/impl/users.clj:34", "has": ":biff.core/kv-set :biff.admin/signin-code"}]` |  |  |  |  |  |  |  |
| Auth demo welcome page | schermata |  | Auth demo | Browser | Protected welcome screen showing the signed-in user ID with a Sign out form, redirecting visitors to /signin. | libs/authenticate/demo/demo.clj | `[{"at": "libs/authenticate/demo/demo.clj:63", "has": "(defn app-page"}, {"at": "libs/authenticate/demo/demo.clj:102", "has": "home-page"}]` | GET /, GET /app |  |  |  |  |  |  |
| Auth demo store | entità |  | Auth demo | Auth demo | In-memory atom holding demo users and KV entries for the Auth demo application. | libs/authenticate/demo/demo/store.clj, store:memory/auth-demo-store | `[{"at": "libs/authenticate/demo/demo/store.clj:4", "has": "(atom {:users {} :kv {}})"}]` |  |  |  |  |  |  |  |
| Chat room page | schermata |  | Datastar chat demo | Browser | Live Datastar chat interface with channel selector, new-channel form, scrolling message feed, and message composer. | libs/datastar/demo/com/biffweb/datastar/demo.clj | `[{"at": "libs/datastar/demo/com/biffweb/datastar/demo.clj:247", "has": "(defn- chat-page"}, {"at": "libs/datastar/demo/com/biffweb/datastar/demo.clj:272", "has": "biff.datastar demo chat"}]` | GET / |  |  |  |  |  |  |
| Chat action endpoints | servizio o API |  | Datastar chat demo |  | Datastar signal POST handlers switching per-tab channel selection, creating channels, and appending messages. | libs/datastar/demo/com/biffweb/datastar/demo.clj | `[{"at": "libs/datastar/demo/com/biffweb/datastar/demo.clj:338", "has": "(def routes"}]` | POST /channel, POST /channels, POST /messages |  |  |  |  |  |  |
| Chat state store | entità |  | Datastar chat demo | Datastar chat demo | Malli-validated atom storing channels, messages, and per-tab selected channels, triggering Datastar SSE refresh on mutation. | libs/datastar/demo/com/biffweb/datastar/demo.clj, store:memory/datastar-demo-state | `[{"at": "libs/datastar/demo/com/biffweb/datastar/demo.clj:398", "has": "(atom default-app-state)"}, {"at": "libs/datastar/demo/com/biffweb/datastar/demo.clj:410", "has": "(biff.datastar/refresh ctx)"}]` |  |  |  |  |  |  |  |
| Core demo landing page | schermata |  | Core demo | Browser | Simple HTML landing page served by Jetty inside the biff.core module lifecycle demo. | libs/core/demo/com/example/app/landing_page.clj, libs/core/demo/com/example/lib/ring.clj, libs/core/demo/com/example/lib/config.clj, libs/core/demo/com/example/modules.clj, libs/core/demo/com/example.clj | `[{"at": "libs/core/demo/com/example/app/landing_page.clj:3", "has": "(defn landing-page"}, {"at": "libs/core/demo/com/example/app/landing_page.clj:10", "has": "[:get \"/\"] landing-page"}]` | GET / |  |  |  |  |  |  |
| Development & quality tasks | funzionalità |  | CLI task runner & tooling |  | CLI tasks for initializing projects, watching and reloading dev code, compiling Tailwind CSS, formatting with cljfmt, linting with clj-kondo, running Kaocha tests, managing dependencies, and starting nREPL. | libs/tasks/src/com/biffweb/tasks.clj, libs/tasks/src/com/biffweb/tasks/app.clj, libs/tasks/src/com/biffweb/tasks/lib.clj, libs/tasks/src/com/biffweb/tasks/impl/base.clj, libs/tasks/src/com/biffweb/tasks/impl/dev.clj, libs/tasks/src/com/biffweb/tasks/impl/init.clj, libs/tasks/src/com/biffweb/tasks/impl/css.clj, libs/tasks/src/com/biffweb/tasks/impl/format.clj, libs/tasks/src/com/biffweb/tasks/impl/lint.clj, libs/tasks/src/com/biffweb/tasks/impl/test.clj, libs/tasks/src/com/biffweb/tasks/impl/code_quality.clj, libs/tasks/src/com/biffweb/tasks/impl/update.clj, libs/tasks/src/com/biffweb/tasks/impl/add.clj, libs/tasks/src/com/biffweb/tasks/impl/nrepl.clj, libs/tasks/src/com/biffweb/tasks/impl/reload.clj, libs/tasks/src/com/biffweb/tasks/impl/agent.clj, libs/tasks/src/com/biffweb/tasks/impl/util.clj | `[{"at": "libs/tasks/src/com/biffweb/tasks/impl/code_quality.clj:10", "has": "(defn lib-code-quality"}, {"at": "libs/tasks/src/com/biffweb/tasks/impl/dev.clj:38", "has": "(defn dev"}]` |  |  |  |  |  |  |  |
| Build & release tasks | funzionalità |  | CLI task runner & tooling |  | Tasks building library JARs and application uberjars with tools.build, generating API Markdown docs, syncing monorepo deps/aliases, and publishing the 15 libraries to Clojars. | libs/tasks/src/com/biffweb/tasks/impl/publish.clj, libs/tasks/src/com/biffweb/tasks/impl/uberjar.clj, libs/tasks/src/com/biffweb/tasks/impl/docs.clj, dev/tasks.clj, dev/tasks/publish_all.clj, dev/tasks/docs.clj, dev/tasks/sync_deps.clj, dev/tasks/sync_aliases.clj, dev/tasks/profile_ns.clj, dev/tasks/profile_requires.clj, dev/config.edn, deps/deps.edn, bin/update-version | `[{"at": "dev/tasks/publish_all.clj:21", "has": "(defn publish-all"}, {"at": "libs/tasks/src/com/biffweb/tasks/impl/publish.clj:192", "has": "(defn publish"}, {"at": "libs/tasks/src/com/biffweb/tasks/impl/uberjar.clj:9", "has": "(defn uberjar"}]` |  |  |  |  |  |  |  |
| Server provisioning & deployment | funzionalità |  | CLI task runner & tooling |  | SSH-based server provisioning (Java, Clojure, trench, systemd unit, Caddy reverse proxy, UFW firewall), git-push deployment, soft nREPL reload, remote log tailing, and nREPL tunneling. | libs/tasks/src/com/biffweb/tasks/impl/prod.clj, libs/tasks/src/com/biffweb/tasks/impl/deploy.clj, libs/tasks/resources/com/biffweb/tasks/server-setup.sh | `[{"at": "libs/tasks/src/com/biffweb/tasks/impl/prod.clj:20", "has": "(defn prod-setup"}, {"at": "libs/tasks/src/com/biffweb/tasks/impl/deploy.clj:102", "has": "(defn deploy"}]` |  |  |  |  |  |  |  |
| Downloaded tool binaries | filesystem |  | CLI task runner & tooling |  | Version-checked standalone executables cached in target/bin/ (tailwindcss, cljfmt, clj-kondo, litestream, sqlite3def). | libs/stuff/src/com/biffweb/stuff/bin.clj | `[{"at": "libs/stuff/src/com/biffweb/stuff/bin.clj:206", "has": "Failed to install correct version of binary"}]` |  |  |  |  |  |  |  |
| E2E fixture app | servizio o API |  | Test suites & E2E fixture |  | Minimal Java HttpServer and nREPL fixture application used by test-e2e to exercise local and container deployment tasks. | libs/tasks/dev/com/biffweb/tasks/e2e-app | `[{"at": "libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:18", "has": "(defn -main"}]` | GET / |  |  |  |  |  |  |
| End user | attore | external |  |  | Person signing in with an email verification code or using a Biff web application or demo. |  | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:217", "has": "Sign in / sign up"}]` |  | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:217, libs/datastar/demo/com/biffweb/datastar/demo.clj:218 |  |  |  |  |  |
| Administrator | attore | external |  |  | Operator with :biff.admin/admin-user-id privileges monitoring metrics, users, performance, errors, and system resources. |  | `[{"at": "libs/admin/src/com/biffweb/admin/impl/util.clj:6", "has": "admin-user-id"}]` |  | libs/admin/src/com/biffweb/admin/impl/util.clj:5, libs/admin/src/com/biffweb/admin/impl/ui.clj:43 |  |  |  |  |  |
| Developer | attore | external |  |  | Engineer developing, testing, formatting, publishing Biff libraries, or provisioning and deploying a Biff application. |  | `[{"at": "README.md:32", "has": "clj -M:run dev"}]` |  | dev/tasks.clj:5, README.md:32 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering HTML pages, holding session cookies, running Datastar SSE connections, and loading captcha widgets. |  | `[{"at": "libs/admin/src/com/biffweb/admin/impl/ui.clj:17", "has": "width=device-width"}]` |  | libs/admin/src/com/biffweb/admin/impl/ui.clj:16, libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:96, libs/datastar/demo/com/biffweb/datastar/demo.clj:57 |  |  |  |  |  |
| SQLite | database | external |  |  | Embedded SQLite database engine storing application tables and the biff_sqlite_kv table. |  | `[{"at": "libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj:20", "has": "jdbc:sqlite:"}]` |  | libs/sqlite/deps.edn:12, libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj:20 | sqlite | provider | embedded relational database engine | in-process JDBC via sqlite-jdbc and HikariCP |  |
| XTDB | database | external |  |  | Embedded XTDB v2 database engine supporting SQL/XTQL queries and transactional document storage. |  | `[{"at": "libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:62", "has": "xt.node/start-node"}]` |  | libs/xtdb/deps.edn:6, libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:62 | xtdb | provider | embedded bitemporal database engine | in-process XTDB v2 node and JDBC pool |  |
| AWS S3 | database | external |  |  | S3 or S3-compatible bucket receiving Litestream SQLite WAL replicas and XTDB remote storage objects. |  | `[{"at": "libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:73", "has": "type: s3"}, {"at": "libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:37", "has": "[:s3 {:bucket"}]` |  | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:73, libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:37 | aws.s3 | provider | remote object storage for database replication and XTDB blocks | S3 API via Litestream replicate/restore and XTDB remote object store |  |
| Apache Kafka | coda | external |  |  | Optional Kafka broker cluster backing the XTDB transaction log when :biff.xtdb/log is :kafka. |  | `[{"at": "libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:44", "has": ":kafka {:bootstrap-servers"}]` |  | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:44 | apache_kafka | provider | optional distributed transaction log for XTDB | Kafka producer/consumer configured in XTDB node log settings |  |
| Cloudflare Turnstile | servizio o API | external |  |  | Optional Turnstile widget and verification endpoint supported by biff.authenticate. |  | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:9", "has": "challenges.cloudflare.com/turnstile/v0/siteverify"}]` |  | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:9, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:28 | cloudflare.turnstile | provider | bot-protection captcha verification | browser widget script and server-side HTTPS POST to siteverify |  |
| Google reCAPTCHA | servizio o API | external |  |  | Optional Google reCAPTCHA v2/v3 widget and score verification endpoint supported by biff.authenticate. |  | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:45", "has": "google.com/recaptcha/api/siteverify"}]` |  | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:45, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:71 | google.recaptcha | provider | bot-protection captcha verification | browser widget script and server-side HTTPS POST to siteverify |  |
| hCaptcha | servizio o API | external |  |  | Optional hCaptcha widget and verification endpoint supported by biff.authenticate. |  | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:94", "has": "hcaptcha.com/siteverify"}]` |  | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:94, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:111 | hcaptcha | provider | bot-protection captcha verification | browser widget script and server-side HTTPS POST to siteverify |  |
| jsDelivr | servizio o API | external |  |  | Public CDN serving starfederation/datastar@v1.0.1 to the Datastar chat demo page. |  | `[{"at": "libs/datastar/demo/com/biffweb/datastar/demo.clj:52", "has": "cdn.jsdelivr.net/gh/starfederation/datastar"}]` |  | libs/datastar/demo/com/biffweb/datastar/demo.clj:52 |  | provider | CDN delivering the Datastar client script | browser ES module script tag |  |
| GitHub | servizio o API | external |  |  | GitHub Releases hosting tailwindcss, cljfmt, clj-kondo, litestream, sqlite3def, trenchman, and the Clojure Linux installer. |  | `[{"at": "libs/tasks/src/com/biffweb/tasks/impl/css.clj:32", "has": "github.com/tailwindlabs/tailwindcss/releases/download"}, {"at": "libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:33", "has": "github.com/benbjohnson/litestream/releases/download"}]` |  | libs/tasks/src/com/biffweb/tasks/impl/css.clj:32, libs/tasks/src/com/biffweb/tasks/impl/format.clj:127, libs/tasks/src/com/biffweb/tasks/impl/lint.clj:28, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:33, libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj:30, libs/tasks/resources/com/biffweb/tasks/server-setup.sh:25 | github | provider | release host for CLI tool binaries and install scripts | HTTPS download of versioned release archives |  |
| Clojars | servizio o API | external |  |  | Artifact registry checked for existing releases and targeted when publishing the 15 com.biffweb libraries. |  | `[{"at": "libs/tasks/src/com/biffweb/tasks/impl/publish.clj:11", "has": "https://clojars.org/repo"}, {"at": "libs/tasks/src/com/biffweb/tasks/impl/publish.clj:75", "has": "https://clojars.org/api/artifacts/"}]` |  | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:11, libs/tasks/src/com/biffweb/tasks/impl/publish.clj:75 |  | provider | Clojure library Maven repository | HTTPS artifact metadata lookup and Maven JAR deployment via deps-deploy |  |
| Github Actions | servizio o API | external |  |  | Runs clojure -M:run code-quality and verifies a clean git diff on every push across 5 OS/arch runners. |  | `[{"at": ".github/workflows/code-quality.yml:26", "has": "clojure -M:run code-quality"}]` |  | .github/workflows/code-quality.yml:1, .github/workflows/code-quality.yml:26 | github.actions | provider | continuous integration runner | workflow YAML triggered on push across Linux, macOS, and Windows runners |  |
| Caddy | gateway | external |  |  | Reverse proxy configured on provisioned Debian/Ubuntu servers to forward domain traffic to localhost:$PORT. |  | `[{"at": "libs/tasks/resources/com/biffweb/tasks/server-setup.sh:126", "has": "reverse_proxy localhost:$PORT"}]` |  | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:119, libs/tasks/resources/com/biffweb/tasks/server-setup.sh:126 | caddy | provider | production reverse proxy with automatic HTTPS | installed and configured via /etc/caddy/Caddyfile by server-setup.sh |  |
| Cloudsmith | servizio o API | external |  |  | Package repository used by server-setup.sh to install Caddy via apt-get. |  | `[{"at": "libs/tasks/resources/com/biffweb/tasks/server-setup.sh:115", "has": "dl.cloudsmith.io/public/caddy/stable/debian.deb.txt"}]` |  | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:115 | cloudsmith | provider | APT repository hosting Caddy packages | HTTPS download of GPG key and APT source list during server setup |  |
| Incus | altro | external |  |  | Container hypervisor launched by test-e2e to test prod-setup, deploy, prod-restart, prod-logs, and prod-nrepl. |  | `[{"at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:279", "has": "\"incus\" \"launch\""}]` |  | libs/tasks/dev/com/biffweb/tasks/e2e.clj:279, libs/tasks/dev/com/biffweb/tasks/e2e.clj:405 |  | provider | system container runtime for end-to-end deployment tests | local incus CLI managing Debian 13 and Ubuntu 24.04 containers |  |
| Remote production server | altro | unseen |  |  | Target Linux server provisioned over SSH by prod-setup and updated via git push, scp, systemctl, and trench. |  | `[{"at": "libs/tasks/src/com/biffweb/tasks/impl/deploy.clj:56", "has": "ssh://"}]` |  | libs/tasks/src/com/biffweb/tasks/impl/prod.clj:20, libs/tasks/src/com/biffweb/tasks/impl/deploy.clj:55 |  |  |  |  | Ubuntu or Debian server pointed to by :biff.tasks/domain outside this repository |
| Host email delivery | servizio o API | unseen |  |  | Pluggable email delivery callback invoked by biff.authenticate for sign-in codes and by biff.admin for error alert batches. |  | `[{"at": "libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:85", "has": ":biff.auth/send-email"}, {"at": "libs/admin/src/com/biffweb/admin/impl/alerts.clj:81", "has": "(send-email ctx"}]` |  | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:85, libs/admin/src/com/biffweb/admin/impl/alerts.clj:81 |  |  |  |  | Caller-supplied :biff.auth/send-email and :biff.admin/send-email callback outside this repository (printed to stdout in Auth demo) |

## 4. Flows

### Email code sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | End user, Sign in / sign up, Authentication routes, Captcha verification, Sign-in code record, Host email delivery, Auth demo store, User session, Auth demo welcome page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in / sign up | Email form Continue button and verification form Verify button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Sign-in code record | code stored then deleted on successful verification |
| state change | User session | session updated with :uid |
| shown value | Auth demo welcome page | signed-in welcome page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Sign in / sign up | email address submission | attiva | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:152 | send-code-path |
| 2 | Sign in / sign up | Authentication routes | POST /_biff/auth/send-code with email and captcha response | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:163 | /_biff/auth/send-code |
| 3 | Authentication routes | Captcha verification | captcha response token | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:66 | :biff.auth/captcha-verify |
| 4 | Authentication routes | Sign-in code record | SHA-256 code hash, timestamp, zero failed attempts, and params | scrive | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:79 | :biff.core/kv-set :biff.auth/signin |
| 5 | Authentication routes | Host email delivery | 6-digit sign-in code email | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:85 | :biff.auth/send-email |
| 6 | Authentication routes | Sign in / sign up | redirect to /signin?sent-to=email | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:93 | :sent-to email |
| 7 | End user | Sign in / sign up | 6-digit verification code submission | attiva | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:175 | verify-code-path |
| 8 | Sign in / sign up | Authentication routes | POST /_biff/auth/verify-code with email and code | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:164 | /_biff/auth/verify-code |
| 9 | Sign-in code record | Authentication routes | stored code hash, created-at, and failed-attempts count | legge | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:100 | :biff.core/kv-get :biff.auth/signin |
| 10 | Authentication routes | Sign-in code record | deletion on success or incremented failed-attempts on mismatch | scrive | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:117 | :biff.core/kv-set :biff.auth/signin email nil |
| 11 | Auth demo store | Authentication routes | existing user ID for email | legge | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:119 | :biff.auth/get-user-id |
| 12 | Authentication routes | Auth demo store | new user record when email is unregistered | scrive | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:136 | :biff.auth/create-user |
| 13 | Authentication routes | User session | authenticated :uid session key | scrive | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:143 | (assoc :uid user-id) |
| 14 | Authentication routes | Auth demo welcome page | redirect to /app | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:141 | "location" app-path |
| 15 | User session | Auth demo welcome page | signed-in user ID | legge | libs/authenticate/demo/demo.clj:64 | [:session :uid] |
| 16 | Auth demo welcome page | End user | welcome page displaying user ID | trasferisce | libs/authenticate/demo/demo.clj:78 | You are signed in. |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | End user, Auth demo welcome page, Authentication routes, User session, Sign in / sign up |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Auth demo welcome page | Sign out submit button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User session | session cleared |
| shown value | Sign in / sign up | sign-in screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Auth demo welcome page | click on Sign out | attiva | libs/authenticate/demo/demo.clj:90 | Sign out |
| 2 | Auth demo welcome page | Authentication routes | POST /_biff/auth/signout with CSRF token | chiama | libs/authenticate/demo/demo.clj:79 | biff.auth/signout-path |
| 3 | Authentication routes | User session | empty session map | scrive | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:149 | :session {} |
| 4 | Authentication routes | Auth demo welcome page | redirect to / | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:148 | "location" "/" |
| 5 | Auth demo welcome page | Sign in / sign up | redirect from / to /signin | chiama | libs/authenticate/demo/demo.clj:96 | "location" "/signin" |

### Captcha verification

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Sign in / sign up, Captcha verification, Cloudflare Turnstile, Google reCAPTCHA, hCaptcha |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign in / sign up | GET /signin rendering captcha script and POST /_biff/auth/send-code verifying token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Captcha verification | boolean verification decision for send-code-handler |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in / sign up | Cloudflare Turnstile | Turnstile widget script request | usa | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:28 | challenges.cloudflare.com/turnstile/v0/api.js |
| 2 | Sign in / sign up | Google reCAPTCHA | reCAPTCHA widget script request | usa | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:71 | google.com/recaptcha/api.js |
| 3 | Sign in / sign up | hCaptcha | hCaptcha widget script request | usa | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:111 | js.hcaptcha.com/1/api.js |
| 4 | Sign in / sign up | Captcha verification | captcha response token from submitted form | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:19 | :cf-turnstile-response |
| 5 | Captcha verification | Cloudflare Turnstile | secret and cf-turnstile-response to siteverify | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:15 | turnstile-url |
| 6 | Captcha verification | Google reCAPTCHA | secret and g-recaptcha-response to siteverify | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:51 | recaptcha-url |
| 7 | Captcha verification | hCaptcha | secret and h-captcha-response to siteverify | chiama | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:100 | hcaptcha-url |

### Admin dashboard access check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Admin access guard, User session, Metrics page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin access guard | GET /_biff/admin/* protected by wrap-admin-access |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Metrics page | admin dashboard rendered for matching admin user |
| returned value | Admin access guard | 401, 403, or setup page when unauthenticated or unconfigured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin access guard | request to /_biff/admin | attiva | libs/admin/src/com/biffweb/admin/impl/metrics.clj:121 | util/wrap-admin-access |
| 2 | User session | Admin access guard | current session :uid | legge | libs/admin/src/com/biffweb/admin/impl/util.clj:7 | (:uid session) |
| 3 | Admin access guard | Metrics page | authorized admin request when :uid matches :biff.admin/admin-user-id | chiama | libs/admin/src/com/biffweb/admin/impl/util.clj:24 | (handler ctx) |
| 4 | Admin access guard | Administrator | 401 Unauthorized, 403 Forbidden, or Admin Setup page | trasferisce | libs/admin/src/com/biffweb/admin/impl/util.clj:16 | ui/admin-setup-page |

### Admin dashboard inspection

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Metrics page, Users page, Performance page, Errors page, System resources page, Admin static assets, Profiling statistics, Recorded exceptions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Metrics page | GET /_biff/admin |
| rotta | Users page | GET /_biff/admin/users |
| rotta | Performance page | GET /_biff/admin/performance |
| rotta | Errors page | GET /_biff/admin/errors |
| rotta | System resources page | GET /_biff/admin/system |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Administrator | HTML dashboard tabs with live metrics, users, profiling, errors, and resource usage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Metrics page | navigation to /_biff/admin | attiva | libs/admin/src/com/biffweb/admin/impl/ui.clj:30 | /_biff/admin |
| 2 | Metrics page | Admin static assets | requests for main.css and main.js | chiama | libs/admin/src/com/biffweb/admin/impl/ui.clj:20 | /_biff/admin/main.css |
| 3 | Administrator | Users page | navigation or search query to /_biff/admin/users | attiva | libs/admin/src/com/biffweb/admin/impl/users.clj:96 | /_biff/admin/users |
| 4 | Administrator | Performance page | navigation to /_biff/admin/performance | attiva | libs/admin/src/com/biffweb/admin/impl/ui.clj:33 | /_biff/admin/performance |
| 5 | Profiling statistics | Performance page | 7-day Tufte profiling stats from memory and KV | legge | libs/admin/src/com/biffweb/admin/impl/profiling.clj:122 | recent-pstats-data |
| 6 | Administrator | Errors page | navigation to /_biff/admin/errors and /_biff/admin/stacktrace/:index | attiva | libs/admin/src/com/biffweb/admin/impl/alerts.clj:131 | /_biff/admin/stacktrace/ |
| 7 | Recorded exceptions | Errors page | 72-hour exception list from memory and KV | legge | libs/admin/src/com/biffweb/admin/impl/alerts.clj:139 | (recent-errors ctx) |
| 8 | Administrator | System resources page | navigation to /_biff/admin/system | attiva | libs/admin/src/com/biffweb/admin/impl/ui.clj:35 | /_biff/admin/system |
| 9 | System resources page | Administrator | RAM, disk, and CPU load cards | trasferisce | libs/admin/src/com/biffweb/admin/impl/resource.clj:63 | get-resource-usage |

### Admin user impersonation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users page, Admin impersonation routes, Admin impersonation code, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users page | Copy sign-in link button |
| rotta | Admin impersonation routes | GET /_biff/admin/signin/:code |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Admin impersonation code | single-use code created then consumed |
| state change | User session | session switches :uid to target user and redirects to / |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users page | click on Copy sign-in link for a user | attiva | libs/admin/src/com/biffweb/admin/impl/users.clj:126 | Copy sign-in link |
| 2 | Users page | Admin impersonation routes | POST /_biff/admin/generate-signin-code with target user-id | chiama | libs/admin/src/com/biffweb/admin/impl/users.clj:117 | /_biff/admin/generate-signin-code |
| 3 | Admin impersonation routes | Admin impersonation code | 32-byte random code, target user ID, and timestamp | scrive | libs/admin/src/com/biffweb/admin/impl/users.clj:34 | :biff.core/kv-set :biff.admin/signin-code |
| 4 | Admin impersonation routes | Users page | redirect with generated signin-url query parameter | chiama | libs/admin/src/com/biffweb/admin/impl/users.clj:43 | /_biff/admin/users?signin-url= |
| 5 | Administrator | Admin impersonation routes | GET /_biff/admin/signin/:code | attiva | libs/admin/src/com/biffweb/admin/impl/users.clj:164 | /_biff/admin/signin/:code |
| 6 | Admin impersonation code | Admin impersonation routes | stored user ID and generation timestamp | legge | libs/admin/src/com/biffweb/admin/impl/users.clj:48 | :biff.core/kv-get :biff.admin/signin-code |
| 7 | Admin impersonation routes | Admin impersonation code | deletion of consumed code | scrive | libs/admin/src/com/biffweb/admin/impl/users.clj:56 | :biff.core/kv-set |
| 8 | Admin impersonation routes | User session | target user :uid written into session | scrive | libs/admin/src/com/biffweb/admin/impl/users.clj:62 | (assoc session :uid (:user-id entry)) |

### Error alert batching and persistence

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, tecnico |
| nodes | Administrator, Errors page, Error alert handler, Recorded exceptions, Host email delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Errors page | Test alert form posting to POST /_biff/admin/test-alert |
| messaggio | Error alert handler | Telemere :error log signal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recorded exceptions | recent exceptions stored in memory and KV |
| state change | Host email delivery | alert email dispatched at most once every 5 minutes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Errors page | click on Test alert | attiva | libs/admin/src/com/biffweb/admin/impl/alerts.clj:155 | Test alert |
| 2 | Errors page | Error alert handler | logged error signal via clojure.tools.logging and Telemere | chiama | libs/admin/src/com/biffweb/admin/impl/alerts.clj:196 | log/error |
| 3 | Error alert handler | Recorded exceptions | formatted exception entry appended to in-memory ring buffer and persisted per hostname in KV | scrive | libs/admin/src/com/biffweb/admin/impl/alerts.clj:92 | kv-set ctx :biff.admin/errors |
| 4 | Error alert handler | Host email delivery | rate-limited batch of up to 20 error stack traces | chiama | libs/admin/src/com/biffweb/admin/impl/alerts.clj:81 | (send-email ctx |

### Hourly profiling flush

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Task scheduler, Hourly profiling flush, Profiling statistics, SQLite KV store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Task scheduler | Chime hourly UTC schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SQLite KV store | daily profiling statistics saved under :biff.admin/pstats |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Task scheduler | Hourly profiling flush | hourly UTC schedule trigger | attiva | libs/admin/src/com/biffweb/admin/impl/module.clj:40 | profiling/hourly-schedule |
| 2 | Profiling statistics | Hourly profiling flush | accumulated in-memory Tufte pstats map | legge | libs/admin/src/com/biffweb/admin/impl/profiling.clj:73 | swap-vals! pstats |
| 3 | Hourly profiling flush | SQLite KV store | daily pstats persisted via :biff.core/kv-set | scrive | libs/admin/src/com/biffweb/admin/impl/profiling.clj:76 | kv-set ctx :biff.admin/pstats |

### Realtime chat messaging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Chat room page, jsDelivr, Chat action endpoints, Chat state store, Datastar SSE middleware |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat room page | Send message form submitting to POST /messages |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chat state store | message appended to selected channel |
| shown value | Chat room page | live DOM update broadcast to connected browser tabs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Chat room page | page open and message submission | attiva | libs/datastar/demo/com/biffweb/datastar/demo.clj:220 | @post(el.dataset.action) |
| 2 | Chat room page | jsDelivr | Datastar client bundle script load | usa | libs/datastar/demo/com/biffweb/datastar/demo.clj:58 | datastar-script-url |
| 3 | Chat room page | Chat action endpoints | POST /messages with display name, channel ID, and message text signals | chiama | libs/datastar/demo/com/biffweb/datastar/demo.clj:342 | send-message-path |
| 4 | Chat action endpoints | Chat state store | new message map appended to channel | scrive | libs/datastar/demo/com/biffweb/datastar/demo.clj:322 | [:channels channel-id :messages] |
| 5 | Chat state store | Datastar SSE middleware | state watch refresh notification | attiva | libs/datastar/demo/com/biffweb/datastar/demo.clj:410 | (biff.datastar/refresh ctx) |
| 6 | Chat state store | Chat room page | updated channel messages rendered on SSE re-render | legge | libs/datastar/demo/com/biffweb/datastar/demo.clj:353 | ::state-value @(::state request) |
| 7 | Datastar SSE middleware | Chat room page | Brotli-compressed datastar-patch-elements HTML fragment | trasferisce | libs/datastar/src/com/biffweb/datastar/impl.clj:303 | patch-elements-event |
| 8 | Chat room page | End user | live updated message list and cleared composer input | trasferisce | libs/datastar/demo/com/biffweb/datastar/demo.clj:333 | patch-signals {::message-text ""} |

### Chat channel creation and switching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Chat room page, Chat action endpoints, Chat state store, Datastar SSE middleware |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat room page | Channel selector and Create channel form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chat state store | tab-scoped channel updated and new channel added |
| shown value | Chat room page | selected channel messages shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Chat room page | channel dropdown change or new channel form submission | attiva | libs/datastar/demo/com/biffweb/datastar/demo.clj:129 | :data-on:change |
| 2 | Chat room page | Chat action endpoints | POST /channel or POST /channels with channel signals | chiama | libs/datastar/demo/com/biffweb/datastar/demo.clj:340 | set-channel-path |
| 3 | Chat action endpoints | Chat state store | new channel entry and updated per-tab channel ID | scrive | libs/datastar/demo/com/biffweb/datastar/demo.clj:308 | [:tab-state tab-id :channel-id] |
| 4 | Chat state store | Datastar SSE middleware | refresh signal waking SSE loop | attiva | libs/datastar/demo/com/biffweb/datastar/demo.clj:410 | (biff.datastar/refresh ctx) |
| 5 | Datastar SSE middleware | Chat room page | re-rendered channel view | trasferisce | libs/datastar/src/com/biffweb/datastar/impl.clj:295 | (handler request) |

### Core demo page request

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Core demo landing page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Core demo landing page | GET / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Core demo landing page | HTML welcome response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Core demo landing page | GET / request | attiva | libs/core/demo/com/example/app/landing_page.clj:10 | [:get "/"] landing-page |
| 2 | Core demo landing page | End user | HTML greeting containing :com.example/app-name | trasferisce | libs/core/demo/com/example/app/landing_page.clj:6 | Welcome to  |

### Authorized SQLite write and graph query

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Ring HTTP server & middleware, Graph query engine, SQLite adapter, SQLite database, Module lifecycle & effects, Datastar SSE middleware |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Ring HTTP server & middleware | HTTP request invoking graph query or authorized SQLite write |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SQLite database | authorized row change committed |
| state change | Datastar SSE middleware | SSE epoch incremented so connected browsers refresh |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ring HTTP server & middleware | Graph query engine | EQL query with request context | chiama | libs/graph/src/com/biffweb/graph.clj:112 | (defn query |
| 2 | Graph query engine | SQLite adapter | batched resolver lookup by primary or unique key | chiama | libs/sqlite/src/com/biffweb/sqlite/impl/system.clj:32 | resolver/make-resolvers |
| 3 | SQLite database | SQLite adapter | coerced SQL rows via HikariCP read pool | legge | libs/sqlite/src/com/biffweb/sqlite/impl/execute.clj:69 | (execute-fn read-pool |
| 4 | Ring HTTP server & middleware | SQLite adapter | authorized write statement | chiama | libs/sqlite/src/com/biffweb/sqlite/impl/system.clj:26 | authorize/authorized-write |
| 5 | SQLite adapter | SQLite database | validated SQLite mutation on serialized write connection | scrive | libs/sqlite/src/com/biffweb/sqlite/impl/execute.clj:64 | (execute-fn write-conn |
| 6 | SQLite adapter | Module lifecycle & effects | :biff.core/on-tx notification after write commit | chiama | libs/sqlite/src/com/biffweb/sqlite/impl/execute.clj:67 | (run-on-tx! ctx) |
| 7 | Module lifecycle & effects | Datastar SSE middleware | refresh broadcast to open SSE connections | chiama | libs/datastar/src/com/biffweb/datastar/impl.clj:355 | :biff.core/on-tx           #'refresh |

### Authorized XTDB transaction and query

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Graph query engine, XTDB adapter, XTDB database, Module lifecycle & effects, Datastar SSE middleware |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Graph query engine | biff.graph/query or biff.xtdb/authorized-write call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | XTDB database | authorized document transaction committed |
| state change | Datastar SSE middleware | SSE refresh triggered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Graph query engine | XTDB adapter | batched entity lookup by table ID | chiama | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:98 | resolver/make-resolvers |
| 2 | XTDB database | XTDB adapter | SQL/XTQL query rows through HikariCP pool | legge | libs/xtdb/src/com/biffweb/xtdb/impl/tx.clj:22 | (defn q |
| 3 | XTDB adapter | XTDB database | authorized expanded transaction ops | scrive | libs/xtdb/src/com/biffweb/xtdb/impl/authorize.clj:70 | tx/submit-tx |
| 4 | XTDB adapter | Module lifecycle & effects | :biff.core/on-tx callback with latest system-time | chiama | libs/xtdb/src/com/biffweb/xtdb/impl/tx.clj:44 | (on-tx (assoc ctx :biff.xtdb/latest-system-time |
| 5 | Module lifecycle & effects | Datastar SSE middleware | refresh notification | chiama | libs/core/src/com/biffweb/core/impl/system.clj:9 | (on-tx ctx) |

### SQLite schema migration and Litestream S3 replication

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, tecnico |
| nodes | Module lifecycle & effects, SQLite database, Downloaded tool binaries, GitHub, SQLite database file, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Module lifecycle & effects | biff.core/start starting :biff.sqlite/module |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SQLite database file | schema.sql applied and main.db restored or initialized |
| state change | AWS S3 | SQLite WAL replicated to S3 bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Module lifecycle & effects | SQLite database | module startup sequence | attiva | libs/sqlite/src/com/biffweb/sqlite/impl/system.clj:10 | (defn- start |
| 2 | SQLite database | Downloaded tool binaries | check or install litestream and sqlite3def binaries | chiama | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:48 | stuff.bin/ensure-binary |
| 3 | Downloaded tool binaries | GitHub | HTTPS download of litestream and sqlite3def release archives | chiama | libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj:30 | github.com/sqldef/sqldef/releases/download |
| 4 | SQLite database | SQLite database file | generated litestream.yml and schema.sql applied to main.db | scrive | libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj:70 | process/exec sqldef-path db-path |
| 5 | AWS S3 | SQLite database | initial restore when local main.db does not exist | legge | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:89 | bin-path "restore" |
| 6 | SQLite database | AWS S3 | continuous WAL replication via litestream replicate | scrive | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:97 | bin-path "replicate" |

### XTDB remote S3 and Kafka persistence

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Module lifecycle & effects, XTDB database, XTDB local storage, AWS S3, Apache Kafka |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Module lifecycle & effects | biff.core/start starting :biff.xtdb/module |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | XTDB local storage | local XTDB directories initialized |
| state change | AWS S3 | XTDB storage blocks synced when remote storage enabled |
| state change | Apache Kafka | XTDB transaction log topic written when Kafka log enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Module lifecycle & effects | XTDB database | startup with expanded XTDB node configuration | attiva | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:59 | (defn- start |
| 2 | XTDB database | XTDB local storage | local storage, log, or remote disk cache files | scrive | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:29 | storage/xtdb2/storage-cache |
| 3 | XTDB database | AWS S3 | remote XTDB object-store blocks when storage is :remote | scrive | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:37 | [:s3 {:bucket |
| 4 | XTDB database | Apache Kafka | XTDB transaction log records when log is :kafka | scrive | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:44 | :kafka {:bootstrap-servers |

### Background priority job execution

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Module lifecycle & effects, Job queue, Error alert handler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Module lifecycle & effects | biff.background/submit-jobs or :biff.background.fx/submit-jobs effect |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Job queue | queued jobs drained in priority order by worker pool |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Module lifecycle & effects | Job queue | jobs submitted via :biff.background.fx/submit-jobs | scrive | libs/background/src/com/biffweb/background/impl.clj:82 | (.add queue %) |
| 2 | Job queue | Module lifecycle & effects | highest-priority job polled by worker thread for consumer fn | legge | libs/background/src/com/biffweb/background/impl.clj:34 | (.poll queue 1 TimeUnit/SECONDS) |
| 3 | Job queue | Error alert handler | unhandled consumer exception logged via tools.logging | chiama | libs/background/src/com/biffweb/background/impl.clj:41 | Exception while consuming background job |

### Configuration loading at startup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Module lifecycle & effects, Configuration loader, Config environment file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Module lifecycle & effects | biff.core/start starting :biff.config/module |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Module lifecycle & effects | system context enriched with config values and JVM system properties set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Module lifecycle & effects | Configuration loader | module startup invocation | attiva | libs/config/src/com/biffweb/config.clj:66 | (defn- start |
| 2 | Config environment file | Configuration loader | key-value pairs parsed from optional config.env | legge | libs/config/src/com/biffweb/config.clj:44 | (slurp "config.env") |
| 3 | Configuration loader | Module lifecycle & effects | merged Aero config map with redacted secret-delays | trasferisce | libs/config/src/com/biffweb/config.clj:76 | (merge ctx (remove-nil-values config)) |

### CI code quality verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Repository automation, Development & quality tasks, Downloaded tool binaries, GitHub, Build & release tasks, Test suites & E2E fixture |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push event running .github/workflows/code-quality.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Repository automation | CI green only if format, docs, lint, tests pass and git diff is empty |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | git push triggering code-quality workflow | attiva | .github/workflows/code-quality.yml:4 | push: |
| 2 | Github Actions | Repository automation | matrix execution across 5 Ubuntu, macOS, and Windows runners | chiama | .github/workflows/code-quality.yml:16 | runs-on: ${{ matrix.runner }} |
| 3 | Repository automation | Development & quality tasks | clojure -M:run code-quality command | chiama | .github/workflows/code-quality.yml:26 | clojure -M:run code-quality |
| 4 | Development & quality tasks | Downloaded tool binaries | ensure cljfmt and clj-kondo binaries | chiama | libs/tasks/src/com/biffweb/tasks/impl/lint.clj:43 | stuff.bin/ensure-binary |
| 5 | Downloaded tool binaries | GitHub | download cljfmt and clj-kondo releases | chiama | libs/tasks/src/com/biffweb/tasks/impl/lint.clj:28 | github.com/clj-kondo/clj-kondo/releases/download |
| 6 | Development & quality tasks | Build & release tasks | docs task regenerating API markdown files | chiama | libs/tasks/src/com/biffweb/tasks/impl/code_quality.clj:13 | (run-task "docs") |
| 7 | Development & quality tasks | Test suites & E2E fixture | Kaocha unit test run across all 14 libraries | chiama | libs/tasks/src/com/biffweb/tasks/impl/code_quality.clj:15 | (run-task "test") |

### Monorepo library release to Clojars

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build & release tasks, Configuration loader, Clojars |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build & release tasks | clojure -M:run publish |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Clojars | all 15 com.biffweb library artifacts published at version 2.0.6 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build & release tasks | clojure -M:run publish command | attiva | dev/tasks.clj:20 | "publish" |
| 2 | Configuration loader | Build & release tasks | Clojars username, secret, GPG key ID, and version 2.0.6 | legge | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:200 | util/read-config |
| 3 | Build & release tasks | Clojars | GET /api/artifacts/{group}/{lib} published-version check | chiama | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:85 | (hato/get url |
| 4 | Build & release tasks | Clojars | signed JAR and POM deployed to https://clojars.org/repo | scrive | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:164 | deps-deploy/deploy options |

### Production server provisioning and deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Server provisioning & deployment, Development & quality tasks, Remote production server, GitHub, Cloudsmith, Caddy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Server provisioning & deployment | clojure -M:run prod-setup and clojure -M:run deploy [--soft] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Remote production server | systemd app service provisioned, repository updated, and app restarted or soft-reloaded |
| state change | Caddy | HTTPS reverse proxy configured for :biff.tasks/domain |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Server provisioning & deployment | clojure -M:run prod-setup and deploy commands | attiva | libs/tasks/src/com/biffweb/tasks/app.clj:10 | "deploy" |
| 2 | Server provisioning & deployment | Development & quality tasks | css --minify compilation before deploy | chiama | libs/tasks/src/com/biffweb/tasks/impl/deploy.clj:117 | (biff.run/run-task "css" "--minify") |
| 3 | Server provisioning & deployment | Remote production server | scp and SSH execution of server-setup.sh, git force push, scp of untracked files, and systemctl restart or trench eval | chiama | libs/tasks/src/com/biffweb/tasks/impl/deploy.clj:77 | "git" "push" "--force" |
| 4 | Remote production server | GitHub | download Clojure Linux installer and trenchman release | chiama | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:38 | github.com/athos/trenchman/releases/download |
| 5 | Remote production server | Cloudsmith | download Caddy APT repository list and GPG key | chiama | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:115 | dl.cloudsmith.io/public/caddy/stable/debian.deb.txt |
| 6 | Remote production server | Caddy | Caddyfile reverse_proxy localhost:$PORT reload | scrive | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:126 | reverse_proxy localhost:$PORT |

### Incus end-to-end task verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Test suites & E2E fixture, E2E fixture app, Incus, Server provisioning & deployment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Test suites & E2E fixture | clojure -M:run test-e2e |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Test suites & E2E fixture | verifies all local and production biff.tasks workflows end-to-end, then destroys temporary Incus containers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Test suites & E2E fixture | clojure -M:run test-e2e in libs/tasks | attiva | libs/tasks/dev/tasks.clj:7 | "test-e2e" |
| 2 | Test suites & E2E fixture | E2E fixture app | local task execution (add, update, init, css, format, lint, test, docs, uberjar, dev, nrepl) and HTTP/nREPL checks | chiama | libs/tasks/dev/com/biffweb/tasks/e2e.clj:181 | http://localhost:18080 |
| 3 | Test suites & E2E fixture | Incus | launch privileged Debian 13 and Ubuntu 24.04 containers | chiama | libs/tasks/dev/com/biffweb/tasks/e2e.clj:279 | "incus" "launch" |
| 4 | Test suites & E2E fixture | Server provisioning & deployment | run prod-setup, deploy, prod-restart, prod-logs, prod-nrepl, and deploy --soft against containers | chiama | libs/tasks/dev/com/biffweb/tasks/e2e.clj:292 | "prod-setup" |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| clojure-deps | . | deps.edn |
| clojure-deps | deps | deps/deps.edn |
| clojure-deps | libs/admin | libs/admin/deps.edn |
| clojure-deps | libs/authenticate | libs/authenticate/deps.edn |
| clojure-deps | libs/background | libs/background/deps.edn |
| clojure-deps | libs/config | libs/config/deps.edn |
| clojure-deps | libs/core | libs/core/deps.edn |
| clojure-deps | libs/datastar | libs/datastar/deps.edn |
| clojure-deps | libs/defaults | libs/defaults/deps.edn |
| clojure-deps | libs/fx | libs/fx/deps.edn |
| clojure-deps | libs/graph | libs/graph/deps.edn |
| clojure-deps | libs/ring | libs/ring/deps.edn |
| clojure-deps | libs/run | libs/run/deps.edn |
| clojure-deps | libs/run/demo | libs/run/demo/deps.edn |
| clojure-deps | libs/sqlite | libs/sqlite/deps.edn |
| clojure-deps | libs/stuff | libs/stuff/deps.edn |
| clojure-deps | libs/tasks | libs/tasks/deps.edn |
| clojure-deps | libs/tasks/dev/com/biffweb/tasks/e2e-app | libs/tasks/dev/com/biffweb/tasks/e2e-app/deps.edn |
| clojure-deps | libs/xtdb | libs/xtdb/deps.edn |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test | start |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | clojure-deps | deps.edn |  | clojure, shell | `[{"tool": "java", "version": "21", "declared_in": ".github/workflows/code-quality.yml:22"}, {"tool": "clojure", "version": "latest", "declared_in": ".github/workflows/code-quality.yml:25"}]` | clojure, tools.deps, kaocha, clj-kondo, cljfmt, rewrite-edn, rewrite-clj, malli, telemere, chassis, ring, jetty, slf4j, github-actions, bash | `{"command": "clojure -M:run code-quality", "declared_in": ".github/workflows/code-quality.yml:26", "runner": "kaocha", "source": "ci"}` |  |
|  | deps | clojure-deps | deps/deps.edn |  | clojure |  | clojure, tools.deps, aero, babashka.fs, babashka.process, antq, cider-nrepl, codox, brotli4j, honeysql, next.jdbc, beholder, nippy, telemere, tufte, xtdb, hikaricp, chassis, cljfmt, hato, tools.build, chime, kaocha, malli, muuntaja, reitit, nrepl, sqlite, ring, jetty, rewrite-clj, deps-deploy, tick, cheshire, encore, refactor-nrepl |  |  |
| com.biffweb/admin | libs/admin | clojure-deps | libs/admin/deps.edn |  | clojure, css, javascript |  | clojure, ring, reitit, chassis, tailwind-css, tufte, telemere, encore, tick, tools.logging, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/admin/deps.edn:13", "runner": "kaocha", "source": "project"}` |  |
| com.biffweb/authenticate | libs/authenticate | clojure-deps | libs/authenticate/deps.edn |  | clojure |  | clojure, ring, ring-anti-forgery, ring-defaults, reitit, jetty, chassis, hato, tick, nrepl, cider-nrepl, slf4j, cloudflare-turnstile, google-recaptcha, hcaptcha, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/authenticate/deps.edn:11", "runner": "kaocha", "source": "project"}` | `{"command": "clj -M:demo", "declared_in": "libs/authenticate/deps.edn:14", "port": 8080}` |
| com.biffweb/background | libs/background | clojure-deps | libs/background/deps.edn |  | clojure |  | clojure, chime, tools.logging, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/background/deps.edn:7", "runner": "kaocha", "source": "project"}` |  |
| com.biffweb/config | libs/config | clojure-deps | libs/config/deps.edn |  | clojure |  | clojure, aero, dotenv, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/config/deps.edn:4", "runner": "kaocha", "source": "project"}` |  |
| com.biffweb/core | libs/core | clojure-deps | libs/core/deps.edn |  | clojure |  | clojure, malli, tools.logging, jetty, tools.namespace, slf4j, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/core/deps.edn:6", "runner": "kaocha", "source": "project"}` | `{"command": "clj -M:demo -m com.example", "declared_in": "libs/core/deps.edn:9", "port": 8080}` |
| com.biffweb/datastar | libs/datastar | clojure-deps | libs/datastar/deps.edn |  | clojure |  | clojure, datastar, sse, brotli4j, ring, ring-json, jetty, chassis, malli, data.json, tools.logging, slf4j, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/datastar/deps.edn:12", "runner": "kaocha", "source": "project"}` | `{"command": "clj -M:demo", "declared_in": "libs/datastar/deps.edn:15", "port": 8080}` |
| com.biffweb/defaults | libs/defaults | clojure-deps | libs/defaults/deps.edn |  | clojure |  | clojure, tools.deps |  |  |
| com.biffweb/fx | libs/fx | clojure-deps | libs/fx/deps.edn |  | clojure | `[{"tool": "clojure", "version": "latest", "declared_in": "libs/fx/pending-workflows/test.yml:18"}]` | clojure, hato, clj-kondo, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/fx/deps.edn:4", "runner": "kaocha", "source": "project"}` |  |
| com.biffweb/graph | libs/graph | clojure-deps | libs/graph/deps.edn |  | clojure |  | clojure, eql, telemere, clj-kondo, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/graph/deps.edn:5", "runner": "kaocha", "source": "project"}` |  |
| com.biffweb/ring | libs/ring | clojure-deps | libs/ring/deps.edn |  | clojure, css |  | clojure, ring, ring-defaults, jetty, reitit, muuntaja, nippy, tools.logging, clj-kondo, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/ring/deps.edn:10", "runner": "kaocha", "source": "project"}` |  |
| com.biffweb/run | libs/run | clojure-deps | libs/run/deps.edn |  | clojure |  | clojure, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/run/deps.edn:2", "runner": "kaocha", "source": "project"}` |  |
|  | libs/run/demo | clojure-deps | libs/run/demo/deps.edn |  | clojure |  | clojure |  |  |
| com.biffweb/sqlite | libs/sqlite | clojure-deps | libs/sqlite/deps.edn |  | clojure |  | clojure, sqlite, sqlite-jdbc, next.jdbc, hikaricp, honeysql, malli, nippy, tools.logging, camel-snake-kebab, sqldef, litestream, s3, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/sqlite/deps.edn:17", "runner": "kaocha", "source": "project"}` |  |
| com.biffweb/stuff | libs/stuff | clojure-deps | libs/stuff/deps.edn |  | clojure |  | clojure, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/stuff/deps.edn:2", "runner": "kaocha", "source": "project"}` |  |
| com.biffweb/tasks | libs/tasks | clojure-deps | libs/tasks/deps.edn |  | clojure, shell |  | clojure, babashka.fs, babashka.process, rewrite-edn, rewrite-clj, cider-nrepl, nrepl, antq, beholder, hato, tools.build, kaocha, data.json, tools.namespace, deps-deploy, tailwind-css, clj-kondo, cljfmt, caddy, systemd, ufw, ssh, incus, bash | `{"command": "clojure -M:run test", "declared_in": "libs/tasks/deps.edn:21", "runner": "kaocha", "source": "project"}` |  |
|  | libs/tasks/dev/com/biffweb/tasks/e2e-app | clojure-deps | libs/tasks/dev/com/biffweb/tasks/e2e-app/deps.edn |  | clojure, css |  | clojure, nrepl, tailwind-css, kaocha, httpserver | `{"command": "clojure -M:run test", "declared_in": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:134", "runner": "kaocha", "source": "project"}` | `{"command": "clojure -M:run dev", "declared_in": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:172", "port": 18080}` |
| com.biffweb/xtdb | libs/xtdb | clojure-deps | libs/xtdb/deps.edn |  | clojure |  | clojure, xtdb, hikaricp, honeysql, next.jdbc, nippy, s3, kafka, kaocha | `{"command": "clojure -M:run test", "declared_in": "libs/xtdb/deps.edn:14", "runner": "kaocha", "source": "project"}` |  |

## 7. Edges between modules

| kind | from | to | declared_in | scope |
| --- | --- | --- | --- | --- |
| path dependency | . | com.biffweb/admin | deps.edn:35 | dev |
| path dependency | . | com.biffweb/authenticate | deps.edn:36 | dev |
| path dependency | . | com.biffweb/background | deps.edn:37 | dev |
| path dependency | . | com.biffweb/config | deps.edn:38 | dev |
| path dependency | . | com.biffweb/core | deps.edn:39 | dev |
| path dependency | . | com.biffweb/datastar | deps.edn:40 | dev |
| path dependency | . | com.biffweb/fx | deps.edn:41 | dev |
| path dependency | . | com.biffweb/graph | deps.edn:42 | dev |
| path dependency | . | com.biffweb/ring | deps.edn:43 | dev |
| path dependency | . | com.biffweb/sqlite | deps.edn:44 | dev |
| path dependency | . | com.biffweb/tasks | deps.edn:45 | dev |
| path dependency | . | com.biffweb/xtdb | deps.edn:46 | dev |
| path dependency | deps | com.biffweb/tasks | deps/deps.edn:50 | dev |
| path dependency | com.biffweb/admin | com.biffweb/core | libs/admin/deps.edn:3 | runtime |
| path dependency | com.biffweb/admin | com.biffweb/fx | libs/admin/deps.edn:4 | runtime |
| path dependency | com.biffweb/admin | com.biffweb/stuff | libs/admin/deps.edn:5 | runtime |
| path dependency | com.biffweb/admin | com.biffweb/tasks | libs/admin/deps.edn:14 | dev |
| path dependency | com.biffweb/authenticate | com.biffweb/fx | libs/authenticate/deps.edn:3 | runtime |
| path dependency | com.biffweb/authenticate | com.biffweb/stuff | libs/authenticate/deps.edn:4 | runtime |
| path dependency | com.biffweb/authenticate | com.biffweb/tasks | libs/authenticate/deps.edn:12 | dev |
| path dependency | com.biffweb/background | com.biffweb/core | libs/background/deps.edn:4 | runtime |
| path dependency | com.biffweb/background | com.biffweb/fx | libs/background/deps.edn:5 | runtime |
| path dependency | com.biffweb/background | com.biffweb/tasks | libs/background/deps.edn:8 | dev |
| path dependency | com.biffweb/config | com.biffweb/stuff | libs/config/deps.edn:3 | runtime |
| path dependency | com.biffweb/config | com.biffweb/tasks | libs/config/deps.edn:5 | dev |
| path dependency | com.biffweb/core | com.biffweb/stuff | libs/core/deps.edn:5 | runtime |
| path dependency | com.biffweb/core | com.biffweb/tasks | libs/core/deps.edn:7 | dev |
| path dependency | com.biffweb/datastar | com.biffweb/core | libs/datastar/deps.edn:5 | runtime |
| path dependency | com.biffweb/datastar | com.biffweb/tasks | libs/datastar/deps.edn:13 | dev |
| path dependency | com.biffweb/defaults | com.biffweb/core | libs/defaults/deps.edn:1 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/config | libs/defaults/deps.edn:2 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/fx | libs/defaults/deps.edn:3 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/graph | libs/defaults/deps.edn:4 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/sqlite | libs/defaults/deps.edn:5 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/ring | libs/defaults/deps.edn:6 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/datastar | libs/defaults/deps.edn:7 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/background | libs/defaults/deps.edn:8 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/authenticate | libs/defaults/deps.edn:9 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/admin | libs/defaults/deps.edn:10 | runtime |
| path dependency | com.biffweb/defaults | com.biffweb/tasks | libs/defaults/deps.edn:12 | dev |
| path dependency | com.biffweb/fx | com.biffweb/core | libs/fx/deps.edn:3 | runtime |
| path dependency | com.biffweb/fx | com.biffweb/tasks | libs/fx/deps.edn:5 | dev |
| path dependency | com.biffweb/graph | com.biffweb/core | libs/graph/deps.edn:3 | runtime |
| path dependency | com.biffweb/graph | com.biffweb/fx | libs/graph/deps.edn:4 | runtime |
| path dependency | com.biffweb/graph | com.biffweb/tasks | libs/graph/deps.edn:6 | dev |
| path dependency | com.biffweb/ring | com.biffweb/core | libs/ring/deps.edn:3 | runtime |
| path dependency | com.biffweb/ring | com.biffweb/tasks | libs/ring/deps.edn:11 | dev |
| path dependency | com.biffweb/run | com.biffweb/tasks | libs/run/deps.edn:3 | dev |
| path dependency | libs/run/demo | com.biffweb/run | libs/run/demo/deps.edn:3 | dev |
| path dependency | com.biffweb/sqlite | com.biffweb/core | libs/sqlite/deps.edn:3 | runtime |
| path dependency | com.biffweb/sqlite | com.biffweb/fx | libs/sqlite/deps.edn:4 | runtime |
| path dependency | com.biffweb/sqlite | com.biffweb/graph | libs/sqlite/deps.edn:5 | runtime |
| path dependency | com.biffweb/sqlite | com.biffweb/stuff | libs/sqlite/deps.edn:6 | runtime |
| path dependency | com.biffweb/sqlite | com.biffweb/tasks | libs/sqlite/deps.edn:18 | dev |
| path dependency | com.biffweb/stuff | com.biffweb/tasks | libs/stuff/deps.edn:3 | dev |
| path dependency | com.biffweb/tasks | com.biffweb/core | libs/tasks/deps.edn:8 | runtime |
| path dependency | com.biffweb/tasks | com.biffweb/run | libs/tasks/deps.edn:12 | runtime |
| path dependency | com.biffweb/tasks | com.biffweb/config | libs/tasks/deps.edn:13 | runtime |
| path dependency | com.biffweb/tasks | com.biffweb/stuff | libs/tasks/deps.edn:14 | runtime |
| path dependency | libs/tasks/dev/com/biffweb/tasks/e2e-app | com.biffweb/tasks | libs/tasks/dev/com/biffweb/tasks/e2e-app/deps.edn:8 | dev |
| path dependency | com.biffweb/xtdb | com.biffweb/core | libs/xtdb/deps.edn:3 | runtime |
| path dependency | com.biffweb/xtdb | com.biffweb/fx | libs/xtdb/deps.edn:4 | runtime |
| path dependency | com.biffweb/xtdb | com.biffweb/graph | libs/xtdb/deps.edn:5 | runtime |
| path dependency | com.biffweb/xtdb | com.biffweb/tasks | libs/xtdb/deps.edn:19 | dev |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | libs/sqlite/deps.edn:12, libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj:20 | sqlite | libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj::start-read-pool, libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj::start-write-conn, libs/sqlite/src/com/biffweb/sqlite/impl/execute.clj::execute |  |
|  | database | libs/xtdb/deps.edn:6, libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:62 | xtdb | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj::start, libs/xtdb/src/com/biffweb/xtdb/impl/tx.clj::execute-tx, libs/xtdb/src/com/biffweb/xtdb/impl/tx.clj::q |  |
|  | database | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:73, libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:37 | aws.s3 | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::restore!, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::start-replicate!, libs/xtdb/src/com/biffweb/xtdb/impl/system.clj::expand-config |  |
|  | coda | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:44 | apache_kafka | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj::expand-config |  |
|  | servizio o API | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:9, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:28 | cloudflare.turnstile | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj::turnstile-verify, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj::turnstile-head | https://challenges.cloudflare.com/turnstile/v0/siteverify |
|  | servizio o API | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:45, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:71 | google.recaptcha | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj::recaptcha-verify, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj::recaptcha-head | https://www.google.com/recaptcha/api/siteverify |
|  | servizio o API | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:94, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:111 | hcaptcha | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj::hcaptcha-verify, libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj::hcaptcha-head | https://hcaptcha.com/siteverify |
| jsDelivr | servizio o API | libs/datastar/demo/com/biffweb/datastar/demo.clj:52 |  | libs/datastar/demo/com/biffweb/datastar/demo.clj::page-head | https://cdn.jsdelivr.net/gh/starfederation/datastar@v1.0.1/bundles/datastar.js |
|  | servizio o API | libs/tasks/src/com/biffweb/tasks/impl/css.clj:32, libs/tasks/src/com/biffweb/tasks/impl/format.clj:127, libs/tasks/src/com/biffweb/tasks/impl/lint.clj:28, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:33, libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj:30, libs/tasks/resources/com/biffweb/tasks/server-setup.sh:25, libs/tasks/resources/com/biffweb/tasks/server-setup.sh:38 | github | libs/tasks/src/com/biffweb/tasks/impl/css.clj::ensure-tailwind-binary!, libs/tasks/src/com/biffweb/tasks/impl/format.clj::ensure-cljfmt-binary!, libs/tasks/src/com/biffweb/tasks/impl/lint.clj::ensure-clj-kondo-binary!, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::ensure-litestream-binary!, libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj::ensure-sqldef-binary!, libs/tasks/resources/com/biffweb/tasks/server-setup.sh | https://github.com |
| Clojars | servizio o API | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:11, libs/tasks/src/com/biffweb/tasks/impl/publish.clj:75 |  | libs/tasks/src/com/biffweb/tasks/impl/publish.clj::published-version?, libs/tasks/src/com/biffweb/tasks/impl/publish.clj::deploy! | https://clojars.org/repo |
|  | servizio o API | .github/workflows/code-quality.yml:1, libs/fx/pending-workflows/test.yml:1 | github.actions | .github/workflows/code-quality.yml, libs/fx/pending-workflows/test.yml |  |
|  | gateway | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:119 | caddy | libs/tasks/resources/com/biffweb/tasks/server-setup.sh |  |
|  | servizio o API | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:115 | cloudsmith | libs/tasks/resources/com/biffweb/tasks/server-setup.sh | https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt |
| Incus | altro | libs/tasks/dev/com/biffweb/tasks/e2e.clj:279 |  | libs/tasks/dev/com/biffweb/tasks/e2e.clj::run-production-tasks!, libs/tasks/dev/com/biffweb/tasks/e2e.clj::test-e2e |  |

## 9. Entry points

### route

| module | method | path | literal | handler | at | prefix_at | auth |
| --- | --- | --- | --- | --- | --- | --- | --- |
| com.biffweb/admin | GET | /_biff/admin | "" | libs/admin/src/com/biffweb/admin/impl/metrics.clj::page | libs/admin/src/com/biffweb/admin/impl/metrics.clj:122 | libs/admin/src/com/biffweb/admin/impl/metrics.clj:121 | wrap-admin-access |
| com.biffweb/admin | GET | /_biff/admin/users | /users | libs/admin/src/com/biffweb/admin/impl/users.clj::page | libs/admin/src/com/biffweb/admin/impl/users.clj:166 | libs/admin/src/com/biffweb/admin/impl/users.clj:165 | wrap-admin-access |
| com.biffweb/admin | POST | /_biff/admin/generate-signin-code | /generate-signin-code | libs/admin/src/com/biffweb/admin/impl/users.clj::generate-signin-code-handler | libs/admin/src/com/biffweb/admin/impl/users.clj:167 | libs/admin/src/com/biffweb/admin/impl/users.clj:165 | wrap-admin-access |
| com.biffweb/admin | GET | /_biff/admin/signin/:code |  | libs/admin/src/com/biffweb/admin/impl/users.clj::signin-handler | libs/admin/src/com/biffweb/admin/impl/users.clj:164 |  |  |
| com.biffweb/admin | GET | /_biff/admin/performance | /performance | libs/admin/src/com/biffweb/admin/impl/profiling.clj::page | libs/admin/src/com/biffweb/admin/impl/profiling.clj:138 | libs/admin/src/com/biffweb/admin/impl/profiling.clj:137 | wrap-admin-access |
| com.biffweb/admin | GET | /_biff/admin/errors | /errors | libs/admin/src/com/biffweb/admin/impl/alerts.clj::page | libs/admin/src/com/biffweb/admin/impl/alerts.clj:203 | libs/admin/src/com/biffweb/admin/impl/alerts.clj:202 | wrap-admin-access |
| com.biffweb/admin | GET | /_biff/admin/stacktrace/:index | /stacktrace/:index | libs/admin/src/com/biffweb/admin/impl/alerts.clj::stacktrace-page-handler | libs/admin/src/com/biffweb/admin/impl/alerts.clj:204 | libs/admin/src/com/biffweb/admin/impl/alerts.clj:202 | wrap-admin-access |
| com.biffweb/admin | POST | /_biff/admin/test-alert | /test-alert | libs/admin/src/com/biffweb/admin/impl/alerts.clj::test-alert-handler | libs/admin/src/com/biffweb/admin/impl/alerts.clj:206 | libs/admin/src/com/biffweb/admin/impl/alerts.clj:202 | wrap-admin-access |
| com.biffweb/admin | GET | /_biff/admin/system | /system | libs/admin/src/com/biffweb/admin/impl/resource.clj::page | libs/admin/src/com/biffweb/admin/impl/resource.clj:70 | libs/admin/src/com/biffweb/admin/impl/resource.clj:69 | wrap-admin-access |
| com.biffweb/admin | GET | /_biff/admin/main.css |  | libs/admin/src/com/biffweb/admin/impl/ui.clj::stylesheet-handler | libs/admin/src/com/biffweb/admin/impl/ui.clj:83 |  |  |
| com.biffweb/admin | GET | /_biff/admin/main.js |  | libs/admin/src/com/biffweb/admin/impl/ui.clj::javascript-handler | libs/admin/src/com/biffweb/admin/impl/ui.clj:84 |  |  |
| com.biffweb/authenticate | GET | /signin | signin-page-path | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:221 |  |  |
| com.biffweb/authenticate | POST | /_biff/auth/send-code |  | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::send-code-handler | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:163 |  |  |
| com.biffweb/authenticate | POST | /_biff/auth/verify-code |  | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::verify-code-handler | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:164 |  |  |
| com.biffweb/authenticate | POST | /_biff/auth/signout |  | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::signout-handler | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:165 |  |  |
| com.biffweb/authenticate | GET | / |  | libs/authenticate/demo/demo.clj::home-page | libs/authenticate/demo/demo.clj:102 |  |  |
| com.biffweb/authenticate | GET | /app |  | libs/authenticate/demo/demo.clj::app-page | libs/authenticate/demo/demo.clj:103 |  | session :uid |
| com.biffweb/datastar | GET | / | chat-page-path | libs/datastar/demo/com/biffweb/datastar/demo.clj::chat-page | libs/datastar/demo/com/biffweb/datastar/demo.clj:339 |  |  |
| com.biffweb/datastar | POST | /channel | set-channel-path | libs/datastar/demo/com/biffweb/datastar/demo.clj::set-channel-handler | libs/datastar/demo/com/biffweb/datastar/demo.clj:340 |  |  |
| com.biffweb/datastar | POST | /channels | create-channel-path | libs/datastar/demo/com/biffweb/datastar/demo.clj::create-channel-handler | libs/datastar/demo/com/biffweb/datastar/demo.clj:341 |  |  |
| com.biffweb/datastar | POST | /messages | send-message-path | libs/datastar/demo/com/biffweb/datastar/demo.clj::send-message-handler | libs/datastar/demo/com/biffweb/datastar/demo.clj:342 |  |  |
| com.biffweb/core | GET | / |  | libs/core/demo/com/example/app/landing_page.clj::landing-page | libs/core/demo/com/example/app/landing_page.clj:10 |  |  |
| libs/tasks/dev/com/biffweb/tasks/e2e-app | GET | / |  | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj::handler | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:21 |  |  |

### page

| module | title | rendered_by | at | route |
| --- | --- | --- | --- | --- |
| com.biffweb/admin | Admin (Metrics) | libs/admin/src/com/biffweb/admin/impl/metrics.clj::page | libs/admin/src/com/biffweb/admin/impl/metrics.clj:111 | /_biff/admin |
| com.biffweb/admin | Admin (Users) | libs/admin/src/com/biffweb/admin/impl/users.clj::page | libs/admin/src/com/biffweb/admin/impl/users.clj:153 | /_biff/admin/users |
| com.biffweb/admin | Admin (Performance) | libs/admin/src/com/biffweb/admin/impl/profiling.clj::page | libs/admin/src/com/biffweb/admin/impl/profiling.clj:133 | /_biff/admin/performance |
| com.biffweb/admin | Admin (Errors) | libs/admin/src/com/biffweb/admin/impl/alerts.clj::page | libs/admin/src/com/biffweb/admin/impl/alerts.clj:160 | /_biff/admin/errors |
| com.biffweb/admin | Stack Trace | libs/admin/src/com/biffweb/admin/impl/alerts.clj::stacktrace-page-handler | libs/admin/src/com/biffweb/admin/impl/alerts.clj:172 | /_biff/admin/stacktrace/:index |
| com.biffweb/admin | Admin (System) | libs/admin/src/com/biffweb/admin/impl/resource.clj::page | libs/admin/src/com/biffweb/admin/impl/resource.clj:65 | /_biff/admin/system |
| com.biffweb/admin | Admin Setup | libs/admin/src/com/biffweb/admin/impl/ui.clj::admin-setup-page | libs/admin/src/com/biffweb/admin/impl/ui.clj:55 |  |
| com.biffweb/authenticate | Sign in / sign up | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:214 | /signin |
| com.biffweb/authenticate | Biff Auth Demo | libs/authenticate/demo/demo.clj::app-page | libs/authenticate/demo/demo.clj:63 | /app |
| com.biffweb/datastar | biff.datastar demo | libs/datastar/demo/com/biffweb/datastar/demo.clj::chat-page | libs/datastar/demo/com/biffweb/datastar/demo.clj:247 | / |
| com.biffweb/core | Core demo landing page | libs/core/demo/com/example/app/landing_page.clj::landing-page | libs/core/demo/com/example/app/landing_page.clj:3 | / |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| com.biffweb/admin | Metrics | libs/admin/src/com/biffweb/admin/impl/ui.clj | libs/admin/src/com/biffweb/admin/impl/ui.clj:30 | GET /_biff/admin |
| com.biffweb/admin | Users | libs/admin/src/com/biffweb/admin/impl/ui.clj | libs/admin/src/com/biffweb/admin/impl/ui.clj:31 | GET /_biff/admin/users |
| com.biffweb/admin | Performance | libs/admin/src/com/biffweb/admin/impl/ui.clj | libs/admin/src/com/biffweb/admin/impl/ui.clj:32 | GET /_biff/admin/performance |
| com.biffweb/admin | Errors | libs/admin/src/com/biffweb/admin/impl/ui.clj | libs/admin/src/com/biffweb/admin/impl/ui.clj:34 | GET /_biff/admin/errors |
| com.biffweb/admin | System | libs/admin/src/com/biffweb/admin/impl/ui.clj | libs/admin/src/com/biffweb/admin/impl/ui.clj:35 | GET /_biff/admin/system |
| com.biffweb/admin | Search | libs/admin/src/com/biffweb/admin/impl/users.clj | libs/admin/src/com/biffweb/admin/impl/users.clj:96 | GET /_biff/admin/users?user-search= |
| com.biffweb/admin | Copy sign-in link | libs/admin/src/com/biffweb/admin/impl/users.clj | libs/admin/src/com/biffweb/admin/impl/users.clj:117 | POST /_biff/admin/generate-signin-code |
| com.biffweb/admin | Test alert | libs/admin/src/com/biffweb/admin/impl/alerts.clj | libs/admin/src/com/biffweb/admin/impl/alerts.clj:147 | POST /_biff/admin/test-alert |
| com.biffweb/admin | View stack trace | libs/admin/src/com/biffweb/admin/impl/alerts.clj | libs/admin/src/com/biffweb/admin/impl/alerts.clj:131 | GET /_biff/admin/stacktrace/:index |
| com.biffweb/authenticate | Continue | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:152 | POST /_biff/auth/send-code |
| com.biffweb/authenticate | Verify | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:175 | POST /_biff/auth/verify-code |
| com.biffweb/authenticate | Use a different email | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:200 | GET /signin |
| com.biffweb/authenticate | Sign out | libs/authenticate/demo/demo.clj | libs/authenticate/demo/demo.clj:79 | POST /_biff/auth/signout |
| com.biffweb/datastar | Channel selector | libs/datastar/demo/com/biffweb/datastar/demo.clj | libs/datastar/demo/com/biffweb/datastar/demo.clj:129 | POST /channel |
| com.biffweb/datastar | Create channel | libs/datastar/demo/com/biffweb/datastar/demo.clj | libs/datastar/demo/com/biffweb/datastar/demo.clj:153 | POST /channels |
| com.biffweb/datastar | Send | libs/datastar/demo/com/biffweb/datastar/demo.clj | libs/datastar/demo/com/biffweb/datastar/demo.clj:220 | POST /messages |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| . | dev/tasks.clj::-main | dev/tasks.clj:32 | clojure -M:run <task> (deps.edn:54) |
| . | bin/update-version | bin/update-version:1 | bash helper replacing version strings across tracked files |
| com.biffweb/admin | libs/admin/dev/tasks.clj::-main | libs/admin/dev/tasks.clj:11 | clojure -M:run <task> inside libs/admin (libs/admin/deps.edn:15) |
| com.biffweb/authenticate | libs/authenticate/demo/demo.clj::-main | libs/authenticate/demo/demo.clj:113 | clj -M:demo inside libs/authenticate (libs/authenticate/deps.edn:21) |
| com.biffweb/core | libs/core/demo/com/example.clj::-main | libs/core/demo/com/example.clj:30 | clj -M:demo -m com.example or REPL (start) inside libs/core |
| com.biffweb/datastar | libs/datastar/demo/com/biffweb/datastar/demo.clj::-main | libs/datastar/demo/com/biffweb/datastar/demo.clj:424 | clj -M:demo inside libs/datastar (libs/datastar/deps.edn:21) |
| com.biffweb/graph | libs/graph/dev/com/biffweb/graph/tasks.clj::-main | libs/graph/dev/com/biffweb/graph/tasks.clj:10 | clojure -M:run <task> inside libs/graph (libs/graph/deps.edn:8) |
| libs/run/demo | libs/run/demo/dev/tasks.clj::-main | libs/run/demo/dev/tasks.clj:10 | clj -M:run <task> inside libs/run/demo (libs/run/demo/deps.edn:4) |
| com.biffweb/tasks | libs/tasks/src/com/biffweb/tasks/app.clj::-main | libs/tasks/src/com/biffweb/tasks/app.clj:32 | entrypoint for Biff application task collections |
| com.biffweb/tasks | libs/tasks/src/com/biffweb/tasks/lib.clj::-main | libs/tasks/src/com/biffweb/tasks/lib.clj:16 | entrypoint for Biff library task collections |
| com.biffweb/tasks | libs/tasks/dev/tasks.clj::-main | libs/tasks/dev/tasks.clj:11 | clojure -M:run <task> inside libs/tasks (libs/tasks/deps.edn:22) |
| com.biffweb/tasks | libs/tasks/resources/com/biffweb/tasks/server-setup.sh | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:1 | copied and executed as root over SSH by prod-setup |
| libs/tasks/dev/com/biffweb/tasks/e2e-app | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj::-main | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:18 | clj -M:prod, clojure -M:run dev, or java -jar target/jar/app.jar |
| libs/tasks/dev/com/biffweb/tasks/e2e-app | libs/tasks/dev/com/biffweb/tasks/e2e-app/dev/tasks.clj::-main | libs/tasks/dev/com/biffweb/tasks/e2e-app/dev/tasks.clj:9 | clojure -M:run <task> inside e2e-app |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | clojure -M:run docs | dev/tasks/docs.clj::docs | dev/tasks.clj:8 |
| . | clojure -M:run profile-ns | dev/tasks/profile_ns.clj::profile-ns | dev/tasks.clj:12 |
| . | clojure -M:run profile-requires | dev/tasks/profile_requires.clj::profile-requires | dev/tasks.clj:16 |
| . | clojure -M:run publish [--local] | dev/tasks/publish_all.clj::publish-all | dev/tasks.clj:20 |
| . | clojure -M:run sync-aliases | dev/tasks/sync_aliases.clj::sync-aliases | dev/tasks.clj:24 |
| . | clojure -M:run sync-deps | dev/tasks/sync_deps.clj::sync-deps | dev/tasks.clj:28 |
| com.biffweb/admin | clojure -M:run css | libs/tasks/src/com/biffweb/tasks/impl/css.clj::css | libs/admin/dev/tasks.clj:7 |
| com.biffweb/graph | clojure -M:run errors | libs/graph/dev/com/biffweb/graph/tasks/errors.clj::error-examples | libs/graph/dev/com/biffweb/graph/tasks.clj:7 |
| com.biffweb/tasks | clojure -M:run test-e2e | libs/tasks/dev/com/biffweb/tasks/e2e.clj::test-e2e | libs/tasks/dev/tasks.clj:7 |
| com.biffweb/tasks | clojure -M:run add\|format\|lint\|nrepl\|test\|update | libs/tasks/src/com/biffweb/tasks/impl/base.clj::base-tasks | libs/tasks/src/com/biffweb/tasks/impl/base.clj:3 |
| com.biffweb/tasks | clojure -M:run css\|deploy\|dev\|prod-setup\|prod-logs\|prod-nrepl\|prod-restart\|init\|uberjar\|code-quality | libs/tasks/src/com/biffweb/tasks/app.clj::tasks | libs/tasks/src/com/biffweb/tasks/app.clj:5 |
| com.biffweb/tasks | clojure -M:run docs\|publish\|code-quality | libs/tasks/src/com/biffweb/tasks/lib.clj::tasks | libs/tasks/src/com/biffweb/tasks/lib.clj:5 |
| libs/run/demo | clj -M:run a\|b | libs/run/demo/dev/tasks.clj::tasks | libs/run/demo/dev/tasks.clj:4 |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| com.biffweb/admin | flushes in-memory Tufte pstats to KV store | libs/admin/src/com/biffweb/admin/impl/profiling.clj::flush-pstats! | libs/admin/src/com/biffweb/admin/impl/module.clj:40 | hourly (UTC, via Chime) |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| com.biffweb/admin | libs/admin/src/com/biffweb/admin/impl/alerts.clj::handle-error | libs/admin/src/com/biffweb/admin/impl/alerts.clj:105 | on Telemere :error log signals |
| com.biffweb/admin | libs/admin/src/com/biffweb/admin/impl/profiling.clj::wrap-profiling | libs/admin/src/com/biffweb/admin/impl/module.clj:44 | around Reitit Ring handlers |
| com.biffweb/admin | libs/admin/src/com/biffweb/admin/impl/profiling.clj::wrap-resolver-profiling | libs/admin/src/com/biffweb/admin/impl/module.clj:42 | around biff.graph resolvers |
| com.biffweb/admin | libs/admin/src/com/biffweb/admin/impl/util.clj::wrap-admin-access | libs/admin/src/com/biffweb/admin/impl/util.clj:5 | before admin dashboard routes |
| com.biffweb/datastar | libs/datastar/src/com/biffweb/datastar/impl.clj::wrap-sse-render | libs/datastar/src/com/biffweb/datastar/impl.clj:354 | on site requests to parse signals and serve SSE streams |
| com.biffweb/datastar | libs/datastar/src/com/biffweb/datastar/impl.clj::refresh | libs/datastar/src/com/biffweb/datastar/impl.clj:355 | on :biff.core/on-tx after SQLite or XTDB writes |
| com.biffweb/ring | libs/ring/src/com/biffweb/ring/impl/middleware.clj::wrap-csrf-protection | libs/ring/src/com/biffweb/ring/impl/middleware.clj:172 | on site routes using Fetch Metadata and Origin/Host checks |
| com.biffweb/ring | libs/ring/src/com/biffweb/ring/impl/middleware.clj::wrap-session | libs/ring/src/com/biffweb/ring/impl/middleware.clj:173 | on site routes for cookie or memory sessions |
| com.biffweb/ring | libs/ring/src/com/biffweb/ring/impl/middleware.clj::wrap-internal-error | libs/ring/src/com/biffweb/ring/impl/middleware.clj:197 | around all requests to catch exceptions and render error responses |
| com.biffweb/tasks | libs/tasks/src/com/biffweb/tasks/impl/dev.clj::start-file-watcher! | libs/tasks/src/com/biffweb/tasks/impl/dev.clj:48 | in dev mode to hot-reload changed Clojure files via Beholder |

### test

| module | at | runner | count | symbol |
| --- | --- | --- | --- | --- |
| com.biffweb/admin | libs/admin/test/com/biffweb/admin_test.clj:1 | kaocha | 13 |  |
| com.biffweb/authenticate | libs/authenticate/test/com/biffweb/authenticate_test.clj:1 | kaocha | 39 |  |
| com.biffweb/background | libs/background/test/com/biffweb/background_test.clj:1 | kaocha | 4 |  |
| com.biffweb/config | libs/config/test/com/biffweb/config_test.clj:1 | kaocha | 5 |  |
| com.biffweb/core | libs/core/test/com/biffweb/core_test.clj:1 | kaocha | 7 |  |
| com.biffweb/datastar | libs/datastar/test/com/biffweb/datastar_test.clj:1 | kaocha | 14 |  |
| com.biffweb/fx | libs/fx/test/com/biffweb/fx_test.clj:1 | kaocha | 15 |  |
| com.biffweb/graph | libs/graph/test/com/biffweb/graph_test.clj:1 | kaocha | 17 |  |
| com.biffweb/ring | libs/ring/test/com/biffweb/ring_test.clj:1 | kaocha | 19 |  |
| com.biffweb/run | libs/run/test/com/biffweb/run_test.clj:1 | kaocha | 7 |  |
| com.biffweb/sqlite | libs/sqlite/test/com/biffweb/sqlite_test.clj:1 | kaocha | 19 |  |
| com.biffweb/sqlite | libs/sqlite/test/com/biffweb/sqlite/schema_test.clj:1 | kaocha | 1 |  |
| com.biffweb/sqlite | libs/sqlite/test/com/biffweb/sqlite/impl/litestream_test.clj:1 | kaocha | 3 |  |
| com.biffweb/sqlite | libs/sqlite/test/com/biffweb/sqlite/impl/sqldef_test.clj:1 | kaocha | 2 |  |
| com.biffweb/stuff | libs/stuff/test/com/biffweb/stuff_test.clj:1 | kaocha | 7 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks_test.clj:1 | kaocha | 3 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/add_test.clj:1 | kaocha | 1 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/code_quality_test.clj:1 | kaocha | 2 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/css_test.clj:1 | kaocha | 4 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/deploy_test.clj:1 | kaocha | 1 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/dev_test.clj:1 | kaocha | 2 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/docs_test.clj:1 | kaocha | 1 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/format_test.clj:1 | kaocha | 3 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/init_test.clj:1 | kaocha | 7 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/lint_test.clj:1 | kaocha | 2 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/nrepl_test.clj:1 | kaocha | 2 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/prod_test.clj:1 | kaocha | 2 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/publish_test.clj:1 | kaocha | 6 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/test_test.clj:1 | kaocha | 1 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/uberjar_test.clj:1 | kaocha | 1 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/update_test.clj:1 | kaocha | 4 |  |
| com.biffweb/tasks | libs/tasks/test/com/biffweb/tasks/impl/util_test.clj:1 | kaocha | 8 |  |
| com.biffweb/tasks | libs/tasks/dev/com/biffweb/tasks/e2e.clj:397 | com.biffweb.tasks.e2e |  | libs/tasks/dev/com/biffweb/tasks/e2e.clj::test-e2e |
| libs/tasks/dev/com/biffweb/tasks/e2e-app | libs/tasks/dev/com/biffweb/tasks/e2e-app/test/com/example/app_test.clj:1 | kaocha | 1 |  |
| com.biffweb/xtdb | libs/xtdb/test/com/biffweb/xtdb_test.clj:1 | kaocha | 8 |  |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
|  | com.biffweb/admin | GET | /_biff/admin/main.css | libs/admin/src/com/biffweb/admin/impl/ui.clj:20 | libs/admin/src/com/biffweb/admin/impl/ui.clj::stylesheet-handler |
|  | com.biffweb/admin | GET | /_biff/admin/main.js | libs/admin/src/com/biffweb/admin/impl/ui.clj:21 | libs/admin/src/com/biffweb/admin/impl/ui.clj::javascript-handler |
|  | com.biffweb/admin | GET | /_biff/admin | libs/admin/src/com/biffweb/admin/impl/ui.clj:30 | libs/admin/src/com/biffweb/admin/impl/metrics.clj::page |
|  | com.biffweb/admin | GET | /_biff/admin/users | libs/admin/src/com/biffweb/admin/impl/ui.clj:31 | libs/admin/src/com/biffweb/admin/impl/users.clj::page |
|  | com.biffweb/admin | GET | /_biff/admin/performance | libs/admin/src/com/biffweb/admin/impl/ui.clj:33 | libs/admin/src/com/biffweb/admin/impl/profiling.clj::page |
|  | com.biffweb/admin | GET | /_biff/admin/errors | libs/admin/src/com/biffweb/admin/impl/ui.clj:34 | libs/admin/src/com/biffweb/admin/impl/alerts.clj::page |
|  | com.biffweb/admin | GET | /_biff/admin/system | libs/admin/src/com/biffweb/admin/impl/ui.clj:35 | libs/admin/src/com/biffweb/admin/impl/resource.clj::page |
|  | com.biffweb/admin | GET | /_biff/admin/users | libs/admin/src/com/biffweb/admin/impl/users.clj:96 | libs/admin/src/com/biffweb/admin/impl/users.clj::page |
| pagination link | com.biffweb/admin | GET | /_biff/admin/users | libs/admin/src/com/biffweb/admin/impl/users.clj:82 | libs/admin/src/com/biffweb/admin/impl/users.clj::page |
|  | com.biffweb/admin | POST | /_biff/admin/generate-signin-code | libs/admin/src/com/biffweb/admin/impl/users.clj:117 | libs/admin/src/com/biffweb/admin/impl/users.clj::generate-signin-code-handler |
| redirect | com.biffweb/admin | GET | /_biff/admin/users | libs/admin/src/com/biffweb/admin/impl/users.clj:43 | libs/admin/src/com/biffweb/admin/impl/users.clj::page |
| copied sign-in URL | com.biffweb/admin | GET | /_biff/admin/signin/:code | libs/admin/src/com/biffweb/admin/impl/users.clj:44 | libs/admin/src/com/biffweb/admin/impl/users.clj::signin-handler |
|  | com.biffweb/admin | GET | /_biff/admin/stacktrace/:index | libs/admin/src/com/biffweb/admin/impl/alerts.clj:131 | libs/admin/src/com/biffweb/admin/impl/alerts.clj::stacktrace-page-handler |
|  | com.biffweb/admin | POST | /_biff/admin/test-alert | libs/admin/src/com/biffweb/admin/impl/alerts.clj:147 | libs/admin/src/com/biffweb/admin/impl/alerts.clj::test-alert-handler |
| redirect | com.biffweb/admin | GET | /_biff/admin/errors | libs/admin/src/com/biffweb/admin/impl/alerts.clj:199 | libs/admin/src/com/biffweb/admin/impl/alerts.clj::page |
|  | com.biffweb/authenticate | POST | /_biff/auth/send-code | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:152 | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::send-code-handler |
|  | com.biffweb/authenticate | POST | /_biff/auth/verify-code | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:175 | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::verify-code-handler |
|  | com.biffweb/authenticate | GET | /signin | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:200 | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page |
| redirect | com.biffweb/authenticate | GET | /signin | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:63 | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page |
| redirect | com.biffweb/authenticate | GET | /signin | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:77 | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page |
| redirect | com.biffweb/authenticate | GET | /signin | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:93 | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page |
| redirect | com.biffweb/authenticate | GET | /signin | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:95 | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page |
| redirect | com.biffweb/authenticate | GET | /signin | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:123 | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page |
| redirect | com.biffweb/authenticate | GET | /app | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:141 | libs/authenticate/demo/demo.clj::app-page |
| redirect | com.biffweb/authenticate | GET | / | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:148 | libs/authenticate/demo/demo.clj::home-page |
|  | com.biffweb/authenticate | POST | /_biff/auth/signout | libs/authenticate/demo/demo.clj:79 | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::signout-handler |
| redirect | com.biffweb/authenticate | GET | /signin | libs/authenticate/demo/demo.clj:92 | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page |
| redirect | com.biffweb/authenticate | GET | /signin | libs/authenticate/demo/demo.clj:96 | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj::signin-page |
|  | com.biffweb/datastar | POST | /channel | libs/datastar/demo/com/biffweb/datastar/demo.clj:130 | libs/datastar/demo/com/biffweb/datastar/demo.clj::set-channel-handler |
|  | com.biffweb/datastar | POST | /channels | libs/datastar/demo/com/biffweb/datastar/demo.clj:154 | libs/datastar/demo/com/biffweb/datastar/demo.clj::create-channel-handler |
|  | com.biffweb/datastar | POST | /messages | libs/datastar/demo/com/biffweb/datastar/demo.clj:221 | libs/datastar/demo/com/biffweb/datastar/demo.clj::send-message-handler |
| Datastar SSE reconnect GET with ?biff-datastar-sse=true | com.biffweb/datastar | GET | / | libs/datastar/src/com/biffweb/datastar/impl.clj:196 | libs/datastar/demo/com/biffweb/datastar/demo.clj::chat-page |
| curl against uberjar on port 18081 | libs/tasks/dev/com/biffweb/tasks/e2e-app | GET | / | libs/tasks/dev/com/biffweb/tasks/e2e.clj:153 | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj::handler |
| curl against dev server on port 18080 | libs/tasks/dev/com/biffweb/tasks/e2e-app | GET | / | libs/tasks/dev/com/biffweb/tasks/e2e.clj:181 | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj::handler |
| curl inside Incus container on port 8080 | libs/tasks/dev/com/biffweb/tasks/e2e-app | GET | / | libs/tasks/dev/com/biffweb/tasks/e2e.clj:316 | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj::handler |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| POST | /turnstile/v0/siteverify | cloudflare.turnstile | verifies Turnstile captcha token via :biff.fx/http | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:13 | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:66 |
| GET | /turnstile/v0/api.js | cloudflare.turnstile | browser script tag loading Turnstile widget | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:28 |  |
| POST | /recaptcha/api/siteverify | google.recaptcha | verifies reCAPTCHA v2/v3 token via :biff.fx/http | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:49 | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:66 |
| GET | /recaptcha/api.js | google.recaptcha | browser script tag loading reCAPTCHA widget | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:71 |  |
| POST | /siteverify | hcaptcha | verifies hCaptcha token via :biff.fx/http | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:98 | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:66 |
| GET | /1/api.js | hcaptcha | browser script tag loading hCaptcha widget | libs/authenticate/src/com/biffweb/authenticate/impl/captcha.clj:111 |  |
| GET | /gh/starfederation/datastar@v1.0.1/bundles/datastar.js | jsDelivr | browser ES module script loading Datastar client | libs/datastar/demo/com/biffweb/datastar/demo.clj:58 |  |
| GET | /api/artifacts/{group}/{lib} | Clojars | checks whether library version is already published on Clojars | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:85 |  |
| PUT | /repo | Clojars | uploads library JAR, POM, and GPG signatures via deps-deploy | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:164 |  |
| GET |  | github | downloads tailwindcss standalone binary from GitHub Releases | libs/tasks/src/com/biffweb/tasks/impl/css.clj:32 |  |
| GET |  | github | downloads cljfmt binary or standalone jar from GitHub Releases | libs/tasks/src/com/biffweb/tasks/impl/format.clj:127 |  |
| GET |  | github | downloads clj-kondo binary archive from GitHub Releases | libs/tasks/src/com/biffweb/tasks/impl/lint.clj:28 |  |
| GET |  | github | downloads litestream binary archive from GitHub Releases | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:33 |  |
| GET |  | github | downloads sqlite3def binary archive from GitHub Releases | libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj:30 |  |
|  |  | aws.s3 | restores SQLite database from S3 replica on startup if local file is missing | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:89 |  |
|  |  | aws.s3 | continuously replicates SQLite WAL changes to S3 bucket | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:97 |  |
|  |  | aws.s3 | configures XTDB remote object store on S3 | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:37 |  |
|  |  | apache_kafka | configures XTDB transaction log on Kafka topic | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:44 |  |
| GET |  | github | downloads Clojure CLI Linux installer script | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:25 |  |
| GET |  | github | downloads trenchman nREPL CLI binary | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:38 |  |
| GET |  | cloudsmith | downloads Caddy APT repository config and GPG key | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:115 |  |
|  |  | Incus | launches privileged Debian 13 and Ubuntu 24.04 containers for e2e tests | libs/tasks/dev/com/biffweb/tasks/e2e.clj:279 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| sqlite/biff-sqlite-kv | SQLite table storing Nippy-frozen KV entries | libs/sqlite/src/com/biffweb/sqlite/impl/kv.clj:11 | entità | libs/sqlite/src/com/biffweb/sqlite/impl/kv.clj::set-value | libs/sqlite/src/com/biffweb/sqlite/impl/kv.clj::get-value, libs/sqlite/src/com/biffweb/sqlite/impl/kv.clj::list-keys |
| xtdb/biff-xtdb-kv | XTDB table storing Nippy-frozen KV documents | libs/xtdb/src/com/biffweb/xtdb/impl/kv.clj:6 | entità | libs/xtdb/src/com/biffweb/xtdb/impl/kv.clj::set-value | libs/xtdb/src/com/biffweb/xtdb/impl/kv.clj::get-value, libs/xtdb/src/com/biffweb/xtdb/impl/kv.clj::list-keys |
| kv/biff.auth:signin | KV namespace holding hashed email verification codes, timestamps, failed attempts, and saved params | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:79 | entità | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::send-code-handler, libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::verify-code-handler | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::verify-code-handler |
| kv/biff.admin:pstats | KV namespace holding daily Tufte profiling snapshots | libs/admin/src/com/biffweb/admin/impl/profiling.clj:76 | entità | libs/admin/src/com/biffweb/admin/impl/profiling.clj::flush-pstats!, libs/admin/src/com/biffweb/admin/impl/profiling.clj::get-stored-pstats | libs/admin/src/com/biffweb/admin/impl/profiling.clj::get-stored-pstats |
| kv/biff.admin:errors | KV namespace holding recent exceptions indexed by hostname | libs/admin/src/com/biffweb/admin/impl/alerts.clj:92 | entità | libs/admin/src/com/biffweb/admin/impl/alerts.clj::handle-error | libs/admin/src/com/biffweb/admin/impl/alerts.clj::stored-errors |
| kv/biff.admin:signin-code | KV namespace holding 5-minute single-use admin impersonation codes | libs/admin/src/com/biffweb/admin/impl/users.clj:34 | entità | libs/admin/src/com/biffweb/admin/impl/users.clj::generate-signin-code-handler, libs/admin/src/com/biffweb/admin/impl/users.clj::signin-handler | libs/admin/src/com/biffweb/admin/impl/users.clj::signin-handler |
| memory/admin-pstats | in-memory Clojure atom accumulating per-day Tufte pstats | libs/admin/src/com/biffweb/admin/impl/module.clj:36 | entità | libs/admin/src/com/biffweb/admin/impl/profiling.clj::profile!, libs/admin/src/com/biffweb/admin/impl/profiling.clj::flush-pstats! | libs/admin/src/com/biffweb/admin/impl/profiling.clj::current-pstats-data, libs/admin/src/com/biffweb/admin/impl/profiling.clj::flush-pstats! |
| memory/admin-alert-state | in-memory Clojure atom tracking last 20 errors and 5-minute email rate limit | libs/admin/src/com/biffweb/admin/impl/alerts.clj:103 | entità | libs/admin/src/com/biffweb/admin/impl/alerts.clj::handle-error | libs/admin/src/com/biffweb/admin/impl/alerts.clj::recent-errors, libs/admin/src/com/biffweb/admin/impl/alerts.clj::handle-error |
| memory/background-queues | in-memory PriorityBlockingQueue pool | libs/background/src/com/biffweb/background/impl.clj:28 | coda | libs/background/src/com/biffweb/background/impl.clj::submit-jobs | libs/background/src/com/biffweb/background/impl.clj::consume |
| memory/datastar-sse-state | ReentrantLock, Condition, and epoch atoms coordinating Datastar SSE connections | libs/datastar/src/com/biffweb/datastar/impl.clj:218 | entità | libs/datastar/src/com/biffweb/datastar/impl.clj::refresh, libs/datastar/src/com/biffweb/datastar/impl.clj::disconnect | libs/datastar/src/com/biffweb/datastar/impl.clj::wait-for-refresh, libs/datastar/src/com/biffweb/datastar/impl.clj::streaming-response-body |
| memory/auth-demo-store | in-memory atom storing users and KV entries for Auth demo | libs/authenticate/demo/demo/store.clj:4 | entità | libs/authenticate/demo/demo/store.clj::atom-store | libs/authenticate/demo/demo/store.clj::atom-store |
| memory/datastar-demo-state | in-memory Malli-validated atom storing channels, messages, and per-tab selection | libs/datastar/demo/com/biffweb/datastar/demo.clj:398 | entità | libs/datastar/demo/com/biffweb/datastar/demo.clj::set-channel-handler, libs/datastar/demo/com/biffweb/datastar/demo.clj::create-channel-handler, libs/datastar/demo/com/biffweb/datastar/demo.clj::send-message-handler | libs/datastar/demo/com/biffweb/datastar/demo.clj::wrap-state, libs/datastar/demo/com/biffweb/datastar/demo.clj::chat-page |
| cookies/session | Ring session (encrypted cookie store or in-memory store) holding :uid and :anon-uid | libs/ring/src/com/biffweb/ring/impl/middleware.clj:138 | entità | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::verify-code-handler, libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj::signout-handler, libs/admin/src/com/biffweb/admin/impl/users.clj::signin-handler, libs/datastar/src/com/biffweb/datastar/impl.clj::ensure-scope-id | libs/admin/src/com/biffweb/admin/impl/util.clj::wrap-admin-access, libs/authenticate/demo/demo.clj::app-page, libs/datastar/src/com/biffweb/datastar/impl.clj::ensure-scope-id |
| files/sqlite-db | SQLite database file (default storage/sqlite/main.db) | libs/sqlite/src/com/biffweb/sqlite/impl/defaults.clj:4 | filesystem | libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj::start, libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj::start-write-conn, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::restore! | libs/sqlite/src/com/biffweb/sqlite/impl/pool.clj::start-read-pool, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::start-replicate! |
| files/sqlite-schema | generated SQL DDL file (default resources/schema.sql) | libs/sqlite/src/com/biffweb/sqlite/impl/defaults.clj:5 | filesystem | libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj::start | libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj::start |
| files/litestream-config | generated Litestream YAML config (default storage/litestream/litestream.yml) | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:65 | filesystem | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::write-config! | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::restore!, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::start-replicate! |
| files/xtdb-storage | XTDB storage, log, and remote cache folders under storage/xtdb2/ | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj:34 | filesystem | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj::start | libs/xtdb/src/com/biffweb/xtdb/impl/system.clj::start |
| files/target-bin | downloaded CLI tool binaries in target/bin/ (tailwindcss, cljfmt, clj-kondo, litestream, sqlite3def) | libs/stuff/src/com/biffweb/stuff/bin.clj:15 | filesystem | libs/stuff/src/com/biffweb/stuff/bin.clj::ensure-binary | libs/tasks/src/com/biffweb/tasks/impl/css.clj::css, libs/tasks/src/com/biffweb/tasks/impl/format.clj::format, libs/tasks/src/com/biffweb/tasks/impl/lint.clj::lint, libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj::start, libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj::start |
| files/config-env | optional local config.env and config.prod.env files | libs/config/src/com/biffweb/config.clj:44, libs/tasks/src/com/biffweb/tasks/impl/init.clj:135 | filesystem | libs/tasks/src/com/biffweb/tasks/impl/init.clj::ensure-config-files | libs/config/src/com/biffweb/config.clj::get-env |
| files/api-docs | generated API Markdown files in docs/api/ and bundled .biff/docs/ + .agents/skills/ | libs/tasks/src/com/biffweb/tasks/impl/docs.clj:74, libs/tasks/src/com/biffweb/tasks/impl/init.clj:75 | filesystem | libs/tasks/src/com/biffweb/tasks/impl/docs.clj::docs, dev/tasks/docs.clj::docs, libs/tasks/src/com/biffweb/tasks/impl/init.clj::init | libs/tasks/src/com/biffweb/tasks/impl/init.clj::ensure-docs! |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
|  | dev/config.edn:5 | CLOJARS_USERNAME | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:168 |  |
|  | dev/config.edn:6 | CLOJARS_PASSWORD | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:167 |  |
|  | dev/config.edn:7 | GPG_SIGN_KEY_ID | libs/tasks/src/com/biffweb/tasks/impl/publish.clj:169 |  |
|  | libs/config/src/com/biffweb/config.clj:69 | BIFF_PROFILE | libs/config/src/com/biffweb/config.clj:69 |  |
|  | libs/config/src/com/biffweb/config.clj:71 | BIFF_ENV | libs/config/src/com/biffweb/config.clj:71 |  |
|  | libs/authenticate/demo/demo.clj:114, libs/core/demo/com/example/lib/config.clj:10, libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19, libs/tasks/resources/com/biffweb/tasks/server-setup.sh:69 | PORT | libs/authenticate/demo/demo.clj:114, libs/core/demo/com/example/lib/config.clj:10, libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19 |  |
|  | libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/config.edn:8 | SERVER | libs/tasks/src/com/biffweb/tasks/impl/prod.clj:25, libs/tasks/src/com/biffweb/tasks/impl/deploy.clj:108 |  |
|  | libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/TEMPLATE.config.env:1, libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/TEMPLATE.config.prod.env:1 | MODE |  |  |
|  | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:56 | LITESTREAM_ACCESS_KEY_ID | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:80 |  |
|  | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:57 | LITESTREAM_SECRET_ACCESS_KEY | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:81 |  |
|  | libs/stuff/src/com/biffweb/stuff/bin.clj:56 | PATH | libs/stuff/src/com/biffweb/stuff/bin.clj:56 |  |
|  | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:17 | DEBIAN_FRONTEND | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:20 |  |
| config default | libs/tasks/src/com/biffweb/tasks/impl/util.clj:15, libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/config.edn:12 | :biff.tasks/tailwind-version | libs/tasks/src/com/biffweb/tasks/impl/css.clj:54 | 4.3.5 |
| config default | libs/tasks/src/com/biffweb/tasks/impl/util.clj:16, libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/config.edn:3 | :biff.tasks/cljfmt-version | libs/tasks/src/com/biffweb/tasks/impl/format.clj:167 | 0.16.4 |
| config default | libs/tasks/src/com/biffweb/tasks/impl/util.clj:17, libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/config.edn:2 | :biff.tasks/clj-kondo-version | libs/tasks/src/com/biffweb/tasks/impl/lint.clj:52 | 2026.05.25 |
| config default | libs/sqlite/src/com/biffweb/sqlite/impl/defaults.clj:6 | :biff.sqlite/sqldef-version | libs/sqlite/src/com/biffweb/sqlite/impl/sqldef.clj:39 | 3.10.1 |
| config default | libs/sqlite/src/com/biffweb/sqlite/impl/defaults.clj:7 | :biff.sqlite/litestream-version | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:41 | 0.5.9 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | runner | scope | configured_in | needs | note | in_daodan | targets | port | also_in | port_in | ports | surface | interactive | from_docs | env | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | clojure, -M:run, code-quality | ci | dichiarato | .github/workflows/code-quality.yml:26 | clojure -M:run code-quality | Runs the full CI code-quality pipeline (update clj-kondo configs, cljfmt format, API docs generation, clj-kondo lint, and Kaocha tests across all 14 libraries). | yes | kaocha | unit | tests.edn:1 | `{"tools": [{"name": "java", "at": ".github/workflows/code-quality.yml:22"}, {"name": "clojure", "at": ".github/workflows/code-quality.yml:25"}]}` | CI follows this with git diff --quiet --exit-code (.github/workflows/code-quality.yml:27) to verify formatting, docs, and clj-kondo imports stay up to date. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests |  |  | libs/tasks/src/com/biffweb/tasks/impl/code_quality.clj | . | clojure, -M:run, test | project | dichiarato | libs/tasks/src/com/biffweb/tasks/impl/code_quality.clj:15 | (run-task "test") | Runs the aggregated Kaocha unit test suite covering all 14 tested Biff libraries (230 deftests). | yes | kaocha | unit | tests.edn:1 | `{"tools": [{"name": "java", "at": ".github/workflows/code-quality.yml:22"}, {"name": "clojure", "at": ".github/workflows/code-quality.yml:25"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | libs/tasks/src/com/biffweb/tasks/impl/code_quality.clj | . | clojure, -M:run, update, --clj-kondo-files-only | project | dichiarato | libs/tasks/src/com/biffweb/tasks/impl/code_quality.clj:11 | (run-task "update" "--clj-kondo-files-only") | Downloads clj-kondo if needed and refreshes .clj-kondo dependency configs and cache. |  |  |  |  | `{"env": [{"name": "PATH", "at": "libs/stuff/src/com/biffweb/stuff/bin.clj:56"}], "tools": [{"name": "clojure", "at": ".github/workflows/code-quality.yml:25"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | clojure, -M:run, sync-aliases | project | dichiarato | dev/tasks.clj:24 | "sync-aliases" | Merges library :run alias paths, dependencies, and JVM options into the root deps.edn. |  |  |  |  | `{"tools": [{"name": "clojure", "at": ".github/workflows/code-quality.yml:25"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | clojure, -M:run, sync-deps | project | dichiarato | dev/tasks.clj:28 | "sync-deps" | Synchronizes dependency versions between deps/deps.edn and all other deps.edn manifests. |  |  |  |  | `{"tools": [{"name": "clojure", "at": ".github/workflows/code-quality.yml:25"}]}` |  | not measured | ., deps, com.biffweb/admin, com.biffweb/authenticate, com.biffweb/background, com.biffweb/config, com.biffweb/core, com.biffweb/datastar, com.biffweb/fx, com.biffweb/graph, com.biffweb/ring, com.biffweb/sqlite, com.biffweb/tasks, libs/tasks/dev/com/biffweb/tasks/e2e-app, com.biffweb/xtdb |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | clojure, -M:run, publish, --local | project | dichiarato | dev/tasks.clj:20 | "publish" | Builds JARs and POMs for all 15 com.biffweb libraries and installs them into the local Maven repository. |  |  |  |  | `{"tools": [{"name": "java", "at": ".github/workflows/code-quality.yml:22"}, {"name": "clojure", "at": ".github/workflows/code-quality.yml:25"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| debug | . |  |  | . | clojure, -M:run, nrepl | project | dichiarato | libs/tasks/src/com/biffweb/tasks/impl/base.clj:10 | "nrepl" | Starts a Clojure nREPL server with CIDER middleware for interactive debugging across the monorepo. |  |  |  |  | `{"tools": [{"name": "clojure", "at": ".github/workflows/code-quality.yml:25"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/admin |  |  | libs/admin | clojure, -M:run, test | project | dichiarato | libs/admin/deps.edn:15 | :main-opts   ["-m" "tasks"] | Runs the 13 Kaocha unit tests of com.biffweb/admin. |  | kaocha | unit | libs/admin/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | com.biffweb/admin |  |  | libs/admin | clojure, -M:run, css | project | dichiarato | libs/admin/dev/tasks.clj:7 | "css" | Compiles libs/admin/dev/tailwind.css into resources/com/biffweb/admin/main.css using Tailwind CSS. |  |  |  | libs/admin/dev/config.edn:3 | `{"env": [{"name": "PATH", "at": "libs/stuff/src/com/biffweb/stuff/bin.clj:56"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/authenticate |  |  | libs/authenticate | clojure, -M:run, test | project | dichiarato | libs/authenticate/deps.edn:13 | com.biffweb.tasks.lib | Runs the 39 Kaocha unit tests of com.biffweb/authenticate. |  | kaocha | unit | libs/authenticate/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | com.biffweb/authenticate | Auth demo |  | libs/authenticate | clj, -M:demo | project | dichiarato | libs/authenticate/deps.edn:14 | :demo {:extra-paths ["demo"] | Starts the biff.authenticate demo Jetty web server on port 8080 (overridable via PORT) and an nREPL server on port 7888. |  |  |  |  | `{"env": [{"name": "PORT", "at": "libs/authenticate/demo/demo.clj:114"}]}` |  | not measured |  | 8080 | libs/authenticate/README.md:32 | libs/authenticate/demo/demo.clj:114 | `[{"service": "http", "port": 8080, "port_in": "libs/authenticate/demo/demo.clj:114"}, {"service": "nrepl", "port": 7888, "port_in": "libs/authenticate/demo/demo.clj:120"}]` | web |  |  |  |  |
| debug | com.biffweb/authenticate | Auth demo |  | libs/authenticate | clj, -M:demo | project | dichiarato | libs/authenticate/demo/demo.clj:120 | nrepl/-main "--port" "7888" | Auth demo starts an embedded CIDER nREPL server on port 7888 alongside the Jetty web server. |  |  |  |  |  |  | not measured |  | 7888 |  | libs/authenticate/demo/demo.clj:120 |  | web |  |  |  |  |
| tests | com.biffweb/background |  |  | libs/background | clojure, -M:run, test | project | dichiarato | libs/background/deps.edn:9 | com.biffweb.tasks.lib | Runs the 4 Kaocha unit tests of com.biffweb/background. |  | kaocha | unit | libs/background/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/config |  |  | libs/config | clojure, -M:run, test | project | dichiarato | libs/config/deps.edn:6 | com.biffweb.tasks.lib | Runs the 5 Kaocha unit tests of com.biffweb/config. |  | kaocha | unit | libs/config/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/core |  |  | libs/core | clojure, -M:run, test | project | dichiarato | libs/core/deps.edn:8 | com.biffweb.tasks.lib | Runs the 7 Kaocha unit tests of com.biffweb/core. |  | kaocha | unit | libs/core/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | com.biffweb/core | Core demo |  | libs/core | clj, -A:demo | project | dichiarato | libs/core/README.md:33 | clj -A:demo | Opens an interactive REPL with the Core demo classpath to evaluate (require '[com.example :as example]) and (example/start). |  |  |  | libs/core/deps.edn:9 | `{"env": [{"name": "PORT", "at": "libs/core/demo/com/example/lib/config.clj:10"}]}` |  | not measured |  | 8080 |  | libs/core/demo/com/example/lib/config.clj:10 |  | web | yes | yes |  |  |
| tests | com.biffweb/datastar |  |  | libs/datastar | clojure, -M:run, test | project | dichiarato | libs/datastar/deps.edn:14 | com.biffweb.tasks.lib | Runs the 14 Kaocha unit tests of com.biffweb/datastar. |  | kaocha | unit | libs/datastar/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | com.biffweb/datastar | Datastar chat demo |  | libs/datastar | clj, -M:demo | project | dichiarato | libs/datastar/deps.edn:15 | :demo {:extra-paths ["demo"] | Starts the Datastar realtime multi-channel chat demo Jetty server on port 8080. |  |  |  |  |  |  | not measured |  | 8080 | libs/datastar/README.md:55 | libs/datastar/demo/com/biffweb/datastar/demo.clj:412 |  | web |  |  |  |  |
| tests | com.biffweb/fx |  |  | libs/fx | clojure, -M:run, test | project | dichiarato | libs/fx/deps.edn:6 | com.biffweb.tasks.lib | Runs the 15 Kaocha unit tests of com.biffweb/fx. |  | kaocha | unit | libs/fx/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/graph |  |  | libs/graph | clojure, -M:run, test | project | dichiarato | libs/graph/deps.edn:8 | com.biffweb.graph.tasks | Runs the 17 Kaocha unit tests of com.biffweb/graph. |  | kaocha | unit | libs/graph/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/ring |  |  | libs/ring | clojure, -M:run, test | project | dichiarato | libs/ring/deps.edn:12 | com.biffweb.tasks.lib | Runs the 19 Kaocha unit tests of com.biffweb/ring. |  | kaocha | unit | libs/ring/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/run |  |  | libs/run | clojure, -M:run, test | project | dichiarato | libs/run/deps.edn:4 | com.biffweb.tasks.lib | Runs the 7 Kaocha unit tests of com.biffweb/run. |  | kaocha | unit | libs/run/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | libs/run/demo |  |  | libs/run/demo | clj, -M:run, a, --message, hello | project | dichiarato | libs/run/README.md:50 | clj -M:run a --message hello | Invokes sample task A in the biff.run CLI demo. |  |  |  | libs/run/demo/deps.edn:4 |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |
| tests | com.biffweb/sqlite |  |  | libs/sqlite | clojure, -M:run, test | project | dichiarato | libs/sqlite/deps.edn:19 | com.biffweb.tasks.lib | Runs the 25 Kaocha unit tests of com.biffweb/sqlite across 4 test namespaces. |  | kaocha | unit | libs/sqlite/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/stuff |  |  | libs/stuff | clojure, -M:run, test | project | dichiarato | libs/stuff/deps.edn:4 | com.biffweb.tasks.lib | Runs the 7 Kaocha unit tests of com.biffweb/stuff. |  | kaocha | unit | libs/stuff/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/tasks |  |  | libs/tasks | clojure, -M:run, test | project | dichiarato | libs/tasks/deps.edn:22 | :main-opts   ["-m" "tasks"] | Runs the 50 Kaocha unit tests of com.biffweb/tasks across 17 test namespaces. |  | kaocha | unit | libs/tasks/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.biffweb/tasks |  |  | libs/tasks | clojure, -M:run, test-e2e | project | dichiarato | libs/tasks/dev/tasks.clj:7 | "test-e2e" | Runs the full local and Incus container (Debian 13 and Ubuntu 24.04) end-to-end verification of all biff.tasks commands against e2e-app. |  | com.biffweb.tasks.e2e | integration |  | `{"tools": [{"name": "incus", "at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:398"}, {"name": "git", "at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:95"}, {"name": "ssh", "at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:288"}, {"name": "curl", "at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:152"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | libs/tasks/dev/com/biffweb/tasks/e2e-app |  |  | libs/tasks/dev/com/biffweb/tasks/e2e-app | clojure, -M:run, init | project | dichiarato | libs/tasks/dev/com/biffweb/tasks/e2e.clj:111 | (task! work-dir "init") | Initializes config.env/config.prod.env from templates, downloads pinned clj-kondo/cljfmt/tailwindcss binaries, and syncs .biff/docs and .agents/skills. |  |  |  |  |  | In checkout e2e-app/deps.edn contains placeholder TASKS_ROOT which e2e.clj rewrites to libs/tasks before executing tasks. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | libs/tasks/dev/com/biffweb/tasks/e2e-app |  |  | libs/tasks/dev/com/biffweb/tasks/e2e-app | clojure, -M:run, css, --minify | project | dichiarato | libs/tasks/dev/com/biffweb/tasks/e2e.clj:124 | (task! work-dir "css" "--minify") | Compiles and minifies e2e-app Tailwind CSS into target/resources/public/css/main.css. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | libs/tasks/dev/com/biffweb/tasks/e2e-app |  |  | libs/tasks/dev/com/biffweb/tasks/e2e-app | clojure, -M:run, uberjar | project | dichiarato | libs/tasks/dev/com/biffweb/tasks/e2e.clj:141 | (task! work-dir "uberjar") | AOT-compiles com.example.app, builds minified CSS, and packages target/jar/app.jar. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | libs/tasks/dev/com/biffweb/tasks/e2e-app |  |  | libs/tasks/dev/com/biffweb/tasks/e2e-app | clojure, -M:run, test | project | dichiarato | libs/tasks/dev/com/biffweb/tasks/e2e.clj:134 | (task-output! work-dir "test") | Runs the Kaocha sample unit test of e2e-app. |  | kaocha | unit | libs/tasks/dev/com/biffweb/tasks/e2e-app/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | libs/tasks/dev/com/biffweb/tasks/e2e-app | E2E fixture app |  | libs/tasks/dev/com/biffweb/tasks/e2e-app | clojure, -M:run, dev | project | dichiarato | libs/tasks/dev/com/biffweb/tasks/e2e.clj:172 | ["clojure" "-M:run" "dev"] | Starts the e2e fixture app in dev mode with Tailwind CSS watcher, Beholder hot-reloading, HTTP server on port 18080, and nREPL on port 17888. |  |  |  |  | `{"env": [{"name": "PORT", "at": "libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19"}]}` |  | not measured |  | 18080 |  | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19 | `[{"service": "http", "port": 18080, "port_in": "libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19"}, {"service": "nrepl", "port": 17888, "port_in": "libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:23"}]` | web |  |  |  |  |
| starts | libs/tasks/dev/com/biffweb/tasks/e2e-app | E2E fixture app |  | libs/tasks/dev/com/biffweb/tasks/e2e-app | clj, -M:prod | project | dichiarato | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:87 | clj -M:prod | Starts the e2e fixture app using its production alias (on systemd servers server-setup.sh sets PORT starting at 8080). |  |  |  | libs/tasks/dev/com/biffweb/tasks/e2e-app/deps.edn:6 | `{"env": [{"name": "PORT", "at": "libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19"}]}` |  | not measured |  | 18080 |  | libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19 |  | web |  |  |  |  |
| starts | libs/tasks/dev/com/biffweb/tasks/e2e-app | E2E fixture app |  | libs/tasks/dev/com/biffweb/tasks/e2e-app | java, -jar, target/jar/app.jar | project | dichiarato | libs/tasks/dev/com/biffweb/tasks/e2e.clj:145 | ["java" "-jar" "target/jar/app.jar"] | Starts the packaged uberjar of e2e-app on port 18081 (set via PORT). |  |  |  |  | `{"env": [{"name": "PORT", "at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:147"}]}` |  | not measured |  | 18081 |  | libs/tasks/dev/com/biffweb/tasks/e2e.clj:147 |  | web |  |  | `{"PORT": "18081"}` | `[{"root": "libs/tasks/dev/com/biffweb/tasks/e2e-app", "argv": ["clojure", "-M:run", "uberjar"], "declared_in": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:141"}]` |
| debug | libs/tasks/dev/com/biffweb/tasks/e2e-app | E2E fixture app |  | libs/tasks/dev/com/biffweb/tasks/e2e-app | clojure, -M:run, nrepl, --bind, localhost | project | dichiarato | libs/tasks/dev/com/biffweb/tasks/e2e.clj:197 | "clojure" "-M:run" "nrepl" | Starts a local CIDER nREPL server for e2e-app on port 17888. |  |  |  |  |  |  | not measured |  | 17888 |  | libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/config.edn:10 |  | web |  |  |  |  |
| tests | com.biffweb/xtdb |  |  | libs/xtdb | clojure, -M:run, test | project | dichiarato | libs/xtdb/deps.edn:20 | com.biffweb.tasks.lib | Runs the 8 Kaocha unit tests of com.biffweb/xtdb. |  | kaocha | unit | libs/xtdb/tests.edn:1 |  |  | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | surface | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | com.biffweb/core | Core demo | libs/core | clj, -M:demo, -m, com.example | proposal | proposto | Starts the Core demo Jetty server non-interactively on port 8080 (overridable via PORT). | libs/core/deps.edn defines a :demo alias without :main-opts while libs/core/demo/com/example.clj defines -main that calls (start) and blocks. | 8080 | libs/core/demo/com/example/lib/config.clj:10 | web | `{"env": [{"name": "PORT", "at": "libs/core/demo/com/example/lib/config.clj:10"}]}` | libs/core/deps.edn:9, libs/core/demo/com/example.clj:30, libs/core/demo/com/example/lib/config.clj:10 | not measured |
| debug | com.biffweb/core | Core demo | libs/core | clj, -J-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -M:demo, -m, com.example | proposal | proposto | Starts the Core demo with a JVM JDWP debugger listener on port 5005. | JDWP agentlib is the standard JVM debugger attachment convention for a Clojure process with no declared debug command. | 5005 |  | web |  | libs/core/deps.edn:9, libs/core/demo/com/example.clj:30 | not measured |
| debug | com.biffweb/datastar | Datastar chat demo | libs/datastar | clj, -J-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -M:demo | proposal | proposto | Starts the Datastar chat demo with a JVM JDWP debugger listener on port 5005. | JDWP agentlib is the standard JVM debugger attachment convention for a Clojure process with no declared debug command. | 5005 |  | web |  | libs/datastar/deps.edn:15, libs/datastar/demo/com/biffweb/datastar/demo.clj:424 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CLOJARS_USERNAME | Clojars account username required when publishing library releases. | no | . | release | dev/config.edn:5 | yes |  |  |  |
| CLOJARS_PASSWORD | Clojars deploy token wrapped in #biff/secret, required when publishing library releases. | yes | . | release | dev/config.edn:6 | yes |  |  |  |
| GPG_SIGN_KEY_ID | Optional GPG key identifier used by deps-deploy to sign published JAR and POM artifacts. | no | . | release | dev/config.edn:7 | no |  |  | GPG signing of published Clojars artifacts |
| PORT | HTTP listening port for the Auth demo (default 8080), Core demo (default 8080), and e2e-app (default 18080). | no | com.biffweb/authenticate, com.biffweb/core, libs/tasks/dev/com/biffweb/tasks/e2e-app | starts, tests | libs/authenticate/demo/demo.clj:114, libs/core/demo/com/example/lib/config.clj:10, libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19 | no | libs/authenticate/demo/demo.clj:114, libs/core/demo/com/example/lib/config.clj:10, libs/tasks/dev/com/biffweb/tasks/e2e-app/src/com/example/app.clj:19 | `[{"where": "script", "at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:147", "how": "literal"}, {"where": "script", "at": "libs/tasks/resources/com/biffweb/tasks/server-setup.sh:86", "how": "reference"}]` |  |
| BIFF_PROFILE | Selects the Aero profile keyword when loading config.edn. | no | com.biffweb/config, com.biffweb/tasks | starts, tests, prepares, release | libs/config/src/com/biffweb/config.clj:69 | no |  |  | Aero configuration profile selection |
| BIFF_ENV | Backward-compatible fallback for BIFF_PROFILE when loading config.edn. | no | com.biffweb/config, com.biffweb/tasks | starts, tests, prepares, release | libs/config/src/com/biffweb/config.clj:71 | no |  |  | legacy Aero configuration profile fallback |
| SERVER | Hostname or IP address injected into :biff.tasks/domain for e2e-app server tasks. | no | libs/tasks/dev/com/biffweb/tasks/e2e-app | tests, release | libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/config.edn:8 | no |  | `[{"where": "script", "at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:246", "how": "reference"}]` | remote host target for prod-setup, deploy, prod-restart, prod-logs, and prod-nrepl |
| MODE | Sample environment entry rendered into config.env and config.prod.env by biff.tasks init during e2e tests. | no | libs/tasks/dev/com/biffweb/tasks/e2e-app | prepares, starts | libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/TEMPLATE.config.env:1 | no |  | `[{"where": "template", "at": "libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/TEMPLATE.config.env:1", "how": "literal"}, {"where": "template", "at": "libs/tasks/dev/com/biffweb/tasks/e2e-app/resources/TEMPLATE.config.prod.env:1", "how": "literal"}]` | e2e fixture config.env template verification |
| LITESTREAM_ACCESS_KEY_ID | S3 access key ID passed into the Litestream subprocess environment from :biff.sqlite/litestream-access-key-id. | yes | com.biffweb/sqlite | starts | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:80 | no |  | `[{"where": "script", "at": "libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:56", "how": "reference"}]` | Litestream S3 SQLite replication |
| LITESTREAM_SECRET_ACCESS_KEY | S3 secret access key passed into the Litestream subprocess environment from :biff.sqlite/litestream-secret-access-key. | yes | com.biffweb/sqlite | starts | libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:81 | no |  | `[{"where": "script", "at": "libs/sqlite/src/com/biffweb/sqlite/impl/litestream.clj:57", "how": "reference"}]` | Litestream S3 SQLite replication |
| PATH | System PATH searched by biff.stuff.bin/ensure-binary before downloading tailwindcss, cljfmt, clj-kondo, litestream, or sqlite3def. | no | com.biffweb/stuff, com.biffweb/tasks, com.biffweb/sqlite | tests, starts, builds, prepares | libs/stuff/src/com/biffweb/stuff/bin.clj:56 | no |  | `[{"where": "script", "at": "libs/tasks/dev/com/biffweb/tasks/e2e.clj:247", "how": "reference"}]` | locating pre-installed CLI binaries before downloading into target/bin |
| DEBIAN_FRONTEND | Set to noninteractive inside server-setup.sh so apt-get installs packages unattended. | no | com.biffweb/tasks | prepares | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:17 | no | libs/tasks/resources/com/biffweb/tasks/server-setup.sh:17 | `[{"where": "script", "at": "libs/tasks/resources/com/biffweb/tasks/server-setup.sh:17", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| com.biffweb/authenticate | Auth demo | form | signin-page-path | Passwordless email sign-in/sign-up with a 6-digit one-time code; in Auth demo any email except fail@example.com passes captcha and prints the code to stdout. | libs/authenticate/src/com/biffweb/authenticate/impl/frontend.clj:221 | libs/authenticate/src/com/biffweb/authenticate/impl/backend.clj:115 | `{"from": "registration", "env": [], "at": "libs/authenticate/demo/demo/store.clj:11", "documented_in": "libs/authenticate/README.md:35"}` | Email code sign-in, User sign-out |
| com.biffweb/admin | Admin dashboard | token | /_biff/admin/signin/:code | Single-use 5-minute impersonation link generated from the admin Users page; accessing Admin dashboard itself requires session :uid matching :biff.admin/admin-user-id (libs/admin/src/com/biffweb/admin/impl/util.clj:18). | libs/admin/src/com/biffweb/admin/impl/users.clj:164 | libs/admin/src/com/biffweb/admin/impl/users.clj:51 | `{"from": "none", "env": [], "at": "libs/admin/src/com/biffweb/admin/impl/users.clj:34"}` | Admin user impersonation |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation folders and files (docs/, RELEASES/, README.md, AGENTS.md, CHANGELOG.md, LICENSE, and libs/*/docs/) | Documentation only, not runtime code; excluded from runtime nodes (though libs/tasks/src/com/biffweb/tasks/impl/init.clj packages repository Markdown files into the tasks JAR at publish time). |
| Email delivery transport for sign-in codes and admin error alerts | biff.authenticate and biff.admin accept caller-provided :biff.auth/send-email and :biff.admin/send-email functions; no SMTP or transactional email provider is hardcoded in Biff 2.0.6, and Auth demo prints emails to stdout. |
| Admin metrics and user data sources | biff.admin obtains users, usage events, and optional revenue events through caller-supplied callbacks (:biff.admin/get-users, :biff.admin/get-usage-events, :biff.admin/get-revenue-events) rather than querying a fixed table. |
| Admin dashboard standalone entry point | libs/admin provides embeddable Reitit routes and a biff.core module, but has no standalone -main or :demo alias in this repository. |
| biff-starter application repository | README.md:30 instructs users to clone https://github.com/jacobobryant/biff-starter; that starter template lives in a separate repository outside this checkout. |

### Of the graph

| what | class |
| --- | --- |
| 231 individual deftest functions across 34 test files are summarized per test file in entry_points.test rather than enumerated individually | not_enumerated |
| Reitit routes in libs/admin nest under /_biff/admin in each impl namespace, and libs/authenticate binds signin-page-path via a var so route paths span two lines | prefix_elsewhere |
| biff.fx pipelines (send-code-handler, verify-code-handler, captcha verifiers, admin signin handlers) dispatch side effects dynamically via :biff.fx/handlers maps merged at runtime | dynamic_dispatch |
| biff.graph resolves queries dynamically via registered resolver maps and middleware rather than direct function calls | dynamic_dispatch |
| biff.authenticate and biff.admin rely on host-provided callbacks (:biff.auth/send-email, :biff.auth/get-user-id, :biff.auth/create-user, :biff.admin/send-email, :biff.admin/get-users, :biff.admin/get-usage-events, :biff.admin/get-revenue-events, :biff.core/kv-get, :biff.core/kv-set) | indirect_call |
| biff.admin routes are mounted by host apps and have no standalone server entrypoint in this repository | no_caller_in_repository |
| libs/core/demo GET / has no in-repo HTTP caller; it is opened manually or from the REPL | no_caller_in_repository |
| libs/tasks/dev/com/biffweb/tasks/e2e-app/deps.edn uses the placeholder :local/root "TASKS_ROOT", rewritten dynamically by libs/tasks/dev/com/biffweb/tasks/e2e.clj:89 before running tasks | dynamic_config |
| libs/defaults/deps.edn:13 sets :main-opts ["-m" "tasks"] even though libs/defaults/dev/ has no tasks.clj | note |
| libs/fx/pending-workflows/test.yml:30 invokes clojure -X:test outside .github/workflows/, and libs/fx/deps.edn defines no :test alias | note |
| deps/deps.edn lists newer dependency versions than individual libs/*/deps.edn files at this commit (sync-deps had not been run after updating deps/deps.edn) | version_mismatch |
| End-to-end tests (clojure -M:run test-e2e) require a local Incus daemon, SSH, and outbound network access for Debian/Ubuntu apt, Cloudsmith, and GitHub downloads | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | Monorepo root has no standalone service start command | Biff is a library monorepo; individual demos in libs/authenticate, libs/datastar, and libs/core start independently and all default to port 8080. | not_started |
| deps | deps/ is a shared dependency catalog, not a runnable service | deps/deps.edn holds centralized versions synced by dev/tasks/sync_deps.clj. | not_started |
| deps | deps/ has no test suite | deps/ contains only deps.edn and .clj-kondo imports. | no_tests |
| com.biffweb/admin | com.biffweb/admin has no standalone start command | Admin dashboard provides embeddable Reitit routes and a biff.core module, with no -main or :demo alias in this repository. | not_started |
| com.biffweb/admin | Admin dashboard has no browser UI tests | libs/admin/test/com/biffweb/admin_test.clj tests handlers and HTML helpers in-process without a browser. | no_ui_tests |
| com.biffweb/authenticate | Auth demo has no browser UI tests | libs/authenticate/test/com/biffweb/authenticate_test.clj tests routes and rendering in-process without driving a browser. | no_ui_tests |
| com.biffweb/datastar | Datastar chat demo has no browser UI tests | libs/datastar/test/com/biffweb/datastar_test.clj tests SSE middleware and signals in-process without driving a browser. | no_ui_tests |
| com.biffweb/core | Core demo has no browser UI tests | libs/core/test/com/biffweb/core_test.clj tests module lifecycle and validation only. | no_ui_tests |
| com.biffweb/defaults | com.biffweb/defaults has no tests | libs/defaults is a pure dependency-aggregator library with no src/ or test/ directory. | no_tests |
| com.biffweb/defaults | com.biffweb/defaults is not started | Meta-library aggregating 10 Biff libraries. | not_started |
| com.biffweb/background | com.biffweb/background is a library, not a standalone process | Exports scheduled-task and queue modules consumed by host apps. | not_started |
| com.biffweb/config | com.biffweb/config is a library, not a standalone process | Exports Aero/config.env loader module consumed by host apps. | not_started |
| com.biffweb/fx | com.biffweb/fx is a library, not a standalone process | Exports pure state-machine and effect pipeline helpers. | not_started |
| com.biffweb/graph | com.biffweb/graph is a library, not a standalone process | Exports EQL graph query engine. | not_started |
| com.biffweb/ring | com.biffweb/ring is a library, not a standalone process | Exports Ring/Reitit/Jetty server and middleware modules. | not_started |
| com.biffweb/run | com.biffweb/run is a library, not a standalone process | Exports task dispatch entrypoint used by project dev/tasks.clj files. | not_started |
| libs/run/demo | libs/run/demo has no tests | Minimal CLI demonstration showing two sample tasks a and b. | no_tests |
| libs/run/demo | libs/run/demo has no debug command | Short-lived CLI demo printing arguments and exiting. | no_debug |
| com.biffweb/sqlite | com.biffweb/sqlite is a library, not a standalone process | Exports SQLite connection pool, sqldef, and Litestream modules. | not_started |
| com.biffweb/stuff | com.biffweb/stuff is a library, not a standalone process | Exports shared utility namespaces. | not_started |
| com.biffweb/tasks | com.biffweb/tasks is a CLI task library, not a long-running service | Exports CLI tasks run on demand via clojure -M:run <task>. | not_started |
| com.biffweb/xtdb | com.biffweb/xtdb is a library, not a standalone process | Exports XTDB v2 node and resolver modules. | not_started |
| . | nREPL port for root clojure -M:run nrepl | dev/config.edn sets no :biff.tasks/nrepl-port, so nrepl chooses an ephemeral port unless passed via CLI arguments. | port_not_declared |
| com.biffweb/admin | Admin dashboard has no seeded admin account in the repository | Host applications supply :biff.admin/admin-user-id and user authentication; without :biff.admin/admin-user-id set, /_biff/admin shows the Admin Setup page. | no_test_account |
| . | Monorepo maintenance, formatting, linting, profiling, and release tasks: docs, profile-ns, profile-requires, publish, format, lint, add, update, bin/update-version | Formatting, linting, documentation, profiling, and Clojars publishing are outside the five command kinds. | other_kind |
| com.biffweb/graph | clojure -M:run errors (libs/graph/dev/com/biffweb/graph/tasks.clj:7) | Generates docs/error-examples.md documentation. | other_kind |
| com.biffweb/tasks | App/lib operational and release tasks: add, format, lint, update, docs, publish, deploy, prod-setup, prod-logs, prod-nrepl, prod-restart | Dependency management, formatting, linting, docs, publishing, and remote server administration are outside the five local command kinds. | other_kind |
| com.biffweb/fx | libs/fx/pending-workflows/test.yml runs clojure -X:test | The workflow is parked outside .github/workflows/ and libs/fx/deps.edn does not define a :test alias. | not_established |
| . | Biff starter application (biff-starter) referenced in README.md:30 | The starter application lives in a separate repository (https://github.com/jacobobryant/biff-starter) outside this checkout. | outside_repository |
