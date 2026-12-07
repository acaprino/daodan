# GORM (`gorm`)

Written by `python tests/references/case_pages.py` from the references in `examples/gorm/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/go-gorm/gorm |
| commit | ead4e04ba7c6a49654649131e587133b1d9f3eca |
| licence | MIT |
| why | Go ORM library with explicit dialect plugins, chainable query APIs, statement callbacks, transactions and migrations. A separate nested Go test module replaces gorm.io/gorm with the local checkout and tests SQLite, MySQL, MariaDB, PostgreSQL, SQL Server, TiDB and openGauss through a declared CI matrix. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 18 |
| flows | 6 |
| flow steps | 35 |
| modules | 2 |
| entry points | 14 |
| routes joined to callers | 0 |
| external calls | 10 |
| stores | 2 |
| declared commands | 15 |
| proposed commands | 0 |
| environment variables | 6 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GORM | altro |  |  | Go object-relational mapper with SQL statement construction, query and write callbacks, migration and transaction APIs. | . | `[{"at": "gorm.go:138", "has": "func Open("}]` |  |  |  |  |
| ORM database API | funzionalità |  | GORM | Public Go library API used by a host application. | gorm.go, chainable_api.go, finisher_api.go, generics.go | `[{"at": "finisher_api.go:174", "has": "func (db *DB) Find"}]` |  |  |  |  |
| Dialect and connection pool | funzionalità |  | GORM | Connects a caller-supplied dialect and exposes context-aware database operations through the connection pool. | gorm.go, interfaces.go, prepare_stmt.go | `[{"at": "gorm.go:211", "has": "config.Dialector.Initialize(db)"}]` |  |  |  |  |
| Statement callbacks | funzionalità |  | GORM | Executes the ordered callback chains for database operations and model hooks. | callbacks.go, callbacks | `[{"at": "callbacks/callbacks.go:52", "has": "queryCallback.Register(\"gorm:query\", Query)"}]` |  |  |  |  |
| Model schema and SQL clauses | funzionalità |  | GORM | Parses model metadata and assembles statement clauses and variables. | schema, clause, statement.go | `[{"at": "callbacks.go:111", "has": "stmt.Parse"}]` |  |  |  |  |
| Result scanner | funzionalità |  | GORM | Maps result rows from the configured database into the supplied Go destination. | scan.go | `[{"at": "callbacks/query.go:27", "has": "gorm.Scan(rows, db, 0)"}]` |  |  |  |  |
| Schema migrator | funzionalità |  | GORM | Applies model schema changes through the dialect migrator. | migrator.go, migrator | `[{"at": "migrator.go:24", "has": "db.Migrator().AutoMigrate"}]` |  |  |  |  |
| Integration test harness | funzionalità |  |  | Separate Go module selects and validates database engines with test models and migrations. | tests, tests/go.mod, tests/compose.yml | `[{"at": "tests/tests_test.go:52", "has": "func OpenTestConnection"}]` |  |  |  |  |
| Calling Go application | attore | external |  | Caller that embeds GORM and supplies a dialect, models and operations. |  | `[{"at": "gorm.go:138", "has": "func Open(dialector Dialector"}]` |  |  |  |  |
| Configured SQL database | database | external |  | Caller-configured SQL database behind the dialect and connection interface. |  | `[{"at": "interfaces.go:34", "has": "ExecContext"}]` | provider | Application persistence | SQL driver |  |
| Github Actions | servizio o API | external |  | Runs the pinned Go/database integration workflow. |  | `[{"at": ".github/workflows/tests.yml:39", "has": "./tests/tests_all.sh"}]` | provider | CI matrix | CI workflow | github.actions |
| SQLite test database | database | external |  | Embedded file-backed SQLite test database. |  | `[{"at": "tests/tests_test.go:101", "has": "sqlite.Open(filepath.Join"}]` | provider | Integration test database | Embedded SQLite file | sqlite |
| Mysql test service | database | external |  | Independent MySQL service used by integration tests. |  | `[{"at": ".github/workflows/tests.yml:51", "has": "image:"}]` | provider | Integration test database | SQL test service | mysql |
| MariaDB test service | database | external |  | Separate MariaDB service tested with GORM’s MySQL driver. |  | `[{"at": ".github/workflows/tests.yml:94", "has": "image:"}]` | provider | Integration test database | SQL test service | mariadb |
| Postgres test service | database | external |  | PostgreSQL service used by integration tests. |  | `[{"at": ".github/workflows/tests.yml:137", "has": "image:"}]` | provider | Integration test database | SQL test service | postgresql |
| Microsoft SQL Server test service | database | external |  | SQL Server service used by integration tests. |  | `[{"at": ".github/workflows/tests.yml:179", "has": "image:"}]` | provider | Integration test database | SQL test service | microsoft-sql-server |
| TiDB test service | database | external |  | TiDB service tested through the MySQL driver. |  | `[{"at": ".github/workflows/tests.yml:221", "has": "uses: Icemap/tidb-action"}]` | provider | Integration test database | SQL test service | tidb |
| openGauss test service | database | external |  | openGauss service tested through GORM’s GaussDB driver. |  | `[{"at": ".github/workflows/tests.yml:254", "has": "image:"}]` | provider | Integration test database | SQL test service | opengauss |

## 4. Flows

### Initialize database access

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Calling Go application, ORM database API, Dialect and connection pool, Configured SQL database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Go application | Calls the Go library with a configured database dialect. |

**Effects**

| node | what |
| --- | --- |
| ORM database API | Returns a GORM database session. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Go application | ORM database API | Caller supplied dialect and options | chiama | gorm.go:138 | func Open(dialector Dialector |
| 2 | ORM database API | Dialect and connection pool | Initialize the database dialect | attiva | gorm.go:211 | config.Dialector.Initialize(db) |
| 3 | Dialect and connection pool | Configured SQL database | Optional initial liveness check | chiama | gorm.go:244 | pinger.Ping() |
| 4 | Dialect and connection pool | ORM database API | Configured connection pool used by the session | trasferisce | gorm.go:237 | ConnPool: db.ConnPool |

### Query records and scan results

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Calling Go application, ORM database API, Statement callbacks, Model schema and SQL clauses, Configured SQL database, Result scanner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Go application | Calls the find method with models and conditions. |

**Effects**

| node | what |
| --- | --- |
| Calling Go application | Receives populated destination values. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Go application | ORM database API | Find with destination and conditions | chiama | finisher_api.go:174 | func (db *DB) Find |
| 2 | ORM database API | Statement callbacks | Execute query callbacks | chiama | finisher_api.go:182 | tx.callbacks.Query().Execute(tx) |
| 3 | Statement callbacks | Model schema and SQL clauses | Build query SQL | chiama | callbacks/query.go:16 | BuildQuerySQL(db) |
| 4 | Statement callbacks | Configured SQL database | Execute SQL query through the connection pool | chiama | callbacks/query.go:19 | ConnPool.QueryContext |
| 5 | Configured SQL database | Statement callbacks | Returned rows | legge | callbacks/query.go:19 | rows, err := |
| 6 | Statement callbacks | Result scanner | Scan rows into destination | chiama | callbacks/query.go:27 | gorm.Scan(rows, db, 0) |
| 7 | Result scanner | Calling Go application | Destination provided by application | trasferisce | finisher_api.go:181 | tx.Statement.Dest = dest |

### Create database records

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Calling Go application, ORM database API, Statement callbacks, Model schema and SQL clauses, Configured SQL database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Go application | Calls Create with a Go model. |

**Effects**

| node | what |
| --- | --- |
| Configured SQL database | Stores the inserted records when the operation succeeds. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Go application | ORM database API | Model passed to create | chiama | finisher_api.go:19 | func (db *DB) Create( |
| 2 | ORM database API | Statement callbacks | Execute create callback chain | chiama | finisher_api.go:26 | tx.callbacks.Create().Execute(tx) |
| 3 | Statement callbacks | Model schema and SQL clauses | Parse model metadata | chiama | callbacks.go:111 | stmt.Parse |
| 4 | Statement callbacks | Configured SQL database | Insert statement and bound values | scrive | callbacks/create.go:108 | ConnPool.ExecContext |

### Commit or roll back a transaction

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Calling Go application, ORM database API, Dialect and connection pool, Configured SQL database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Go application | Calls Transaction with a callback. |

**Effects**

| node | what |
| --- | --- |
| Calling Go application | Receives a transaction outcome after commit or rollback. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Go application | ORM database API | Run callback within a transaction | chiama | finisher_api.go:637 | func (db *DB) Transaction |
| 2 | ORM database API | Dialect and connection pool | Acquire transactional connection pool | chiama | finisher_api.go:701 | beginner.BeginTx |
| 3 | ORM database API | Dialect and connection pool | Commit on successful callback | chiama | finisher_api.go:671 | tx.Commit().Error |
| 4 | ORM database API | Dialect and connection pool | Rollback when the callback fails or panics | chiama | finisher_api.go:665 | tx.Rollback() |
| 5 | Dialect and connection pool | Configured SQL database | Commit through the configured driver | chiama | finisher_api.go:718 | committer.Commit() |

### Migrate caller models

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Calling Go application, ORM database API, Schema migrator, Model schema and SQL clauses, Configured SQL database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Go application | Calls AutoMigrate with the Go models. |

**Effects**

| node | what |
| --- | --- |
| Configured SQL database | Receives required schema changes through its migrator. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Go application | ORM database API | AutoMigrate API entry | chiama | migrator.go:23 | func (db *DB) AutoMigrate |
| 2 | ORM database API | Schema migrator | Delegate to dialect migrator | chiama | migrator.go:24 | db.Migrator().AutoMigrate |
| 3 | Schema migrator | Model schema and SQL clauses | Order model dependencies for migration | chiama | migrator/migrator.go:123 | m.ReorderModels |
| 4 | Configured SQL database | Schema migrator | Existing table metadata | legge | migrator/migrator.go:125 | queryTx.Migrator().HasTable |
| 5 | Schema migrator | Configured SQL database | Create a missing table | scrive | migrator/migrator.go:126 | execTx.Migrator().CreateTable |
| 6 | Schema migrator | Configured SQL database | Add a missing column | scrive | migrator/migrator.go:156 | execTx.Migrator().AddColumn |

### Test the database dialect matrix

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Integration test harness, ORM database API, SQLite test database, Mysql test service, MariaDB test service, Postgres test service, Microsoft SQL Server test service, TiDB test service, openGauss test service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Starts the configured test workflow jobs. |

**Effects**

| node | what |
| --- | --- |
| Integration test harness | Runs race-enabled Go suites in the root and integration modules. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Integration test harness | Launch the integration test harness | attiva | .github/workflows/tests.yml:39 | ./tests/tests_all.sh |
| 2 | Integration test harness | ORM database API | Recreate test model schemas | chiama | tests/tests_test.go:133 | DB.AutoMigrate |
| 3 | Integration test harness | SQLite test database | Run declared database fixture job | chiama | .github/workflows/tests.yml:39 | ./tests/tests_all.sh |
| 4 | Integration test harness | Mysql test service | Run declared database fixture job | chiama | .github/workflows/tests.yml:82 | ./tests/tests_all.sh |
| 5 | Integration test harness | MariaDB test service | Run declared database fixture job | chiama | .github/workflows/tests.yml:125 | ./tests/tests_all.sh |
| 6 | Integration test harness | Postgres test service | Run declared database fixture job | chiama | .github/workflows/tests.yml:168 | ./tests/tests_all.sh |
| 7 | Integration test harness | Microsoft SQL Server test service | Run declared database fixture job | chiama | .github/workflows/tests.yml:209 | ./tests/tests_all.sh |
| 8 | Integration test harness | TiDB test service | Run declared database fixture job | chiama | .github/workflows/tests.yml:242 | ./tests/tests_all.sh |
| 9 | Integration test harness | openGauss test service | Run declared database fixture job | chiama | .github/workflows/tests.yml:310 | ./tests/tests_all.sh |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

None.

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gorm.io/gorm | library | . | go | go.mod | go.sum | go | `[{"tool": "go", "version": "1.18", "declared_in": "go.mod:3"}]` | Go, GORM, database/sql | no | Go ORM library with dialect plugins, chainable queries, callbacks, associations, transactions and auto-migration. |
| gorm.io/gorm/tests | test | tests | go | tests/go.mod |  | go, shell, yaml | `[{"tool": "go", "version": "1.24.0", "declared_in": "tests/go.mod:3"}, {"tool": "go", "version": "stable or oldstable", "declared_in": ".github/workflows/tests.yml:19"}]` | Go, GORM, Testify, Docker Compose, SQLite, Mysql, Postgres, Microsoft SQL Server, TiDB, openGauss | no | Separate Go module with GORM's integration tests against SQLite, MySQL, PostgreSQL, SQL Server, TiDB and openGauss. |

## 7. Edges between modules

| kind | from | to | what | at |
| --- | --- | --- | --- | --- |
| replace | gorm.io/gorm/tests | gorm.io/gorm | Integration tests use the local GORM module instead of the published version. | tests/go.mod:40 |

## 8. External services and projects

| name | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- |
| Configured SQL database | database | gorm.go:211 | . |  |
| Github Actions | servizio o API | .github/workflows/tests.yml:39 | tests | github.actions |
| SQLite test database | database | tests/tests_test.go:101 | tests | sqlite |
| Mysql test service | database | .github/workflows/tests.yml:51 | tests | mysql |
| MariaDB test service | database | .github/workflows/tests.yml:94 | tests | mariadb |
| Postgres test service | database | .github/workflows/tests.yml:137 | tests | postgresql |
| Microsoft SQL Server test service | database | .github/workflows/tests.yml:179 | tests | microsoft-sql-server |
| TiDB test service | database | .github/workflows/tests.yml:221 | tests | tidb |
| openGauss test service | database | .github/workflows/tests.yml:254 | tests | opengauss |

## 9. Entry points

### library

| module | what | symbol | at |
| --- | --- | --- | --- |
| gorm.io/gorm | Opens a database session using a caller-supplied dialect. | gorm.go::Open | gorm.go:138 |
| gorm.io/gorm | Executes a query and scans rows into the destination. | finisher_api.go::Find | finisher_api.go:174 |
| gorm.io/gorm | Triggers the insert callback chain. | finisher_api.go::Create | finisher_api.go:19 |
| gorm.io/gorm | Runs a callback within a transaction. | finisher_api.go::Transaction | finisher_api.go:637 |
| gorm.io/gorm | Delegates schema migration to the dialect migrator. | migrator.go::AutoMigrate | migrator.go:23 |

### test

| module | what | at | runner | scope | symbol |
| --- | --- | --- | --- | --- | --- |
| gorm.io/gorm | Root statement tests. | statement_test.go | go test | unit |  |
| gorm.io/gorm/tests | Integration harness selects a database and migrates fixture models. | tests/tests_test.go:52 | go test | integration | tests/tests_test.go::OpenTestConnection |
| gorm.io/gorm/tests | sqlite database matrix job. | .github/workflows/tests.yml:39 | go test | integration |  |
| gorm.io/gorm/tests | mysql database matrix job. | .github/workflows/tests.yml:82 | go test | integration |  |
| gorm.io/gorm/tests | mariadb database matrix job. | .github/workflows/tests.yml:125 | go test | integration |  |
| gorm.io/gorm/tests | postgres database matrix job. | .github/workflows/tests.yml:168 | go test | integration |  |
| gorm.io/gorm/tests | sqlserver database matrix job. | .github/workflows/tests.yml:209 | go test | integration |  |
| gorm.io/gorm/tests | tidb database matrix job. | .github/workflows/tests.yml:242 | go test | integration |  |
| gorm.io/gorm/tests | gaussdb database matrix job. | .github/workflows/tests.yml:310 | go test | integration |  |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation | at |
| --- | --- | --- | --- | --- |
| SQL query | Configured SQL database | callbacks/query.go:19 | QueryContext |  |
| SQL execution | Configured SQL database | callbacks/create.go:108 | ExecContext |  |
| SQL transaction | Configured SQL database | finisher_api.go:701 | BeginTx |  |
| test fixture connection | SQLite test database | .github/workflows/tests.yml:39 | sqlite integration test | tests/tests_test.go:101 |
| test fixture connection | Mysql test service | .github/workflows/tests.yml:82 | mysql integration test | tests/tests_test.go:60 |
| test fixture connection | MariaDB test service | .github/workflows/tests.yml:125 | mariadb integration test | tests/tests_test.go:60 |
| test fixture connection | Postgres test service | .github/workflows/tests.yml:168 | postgres integration test | tests/tests_test.go:66 |
| test fixture connection | Microsoft SQL Server test service | .github/workflows/tests.yml:209 | sqlserver integration test | tests/tests_test.go:92 |
| test fixture connection | TiDB test service | .github/workflows/tests.yml:242 | tidb integration test | tests/tests_test.go:98 |
| test fixture connection | openGauss test service | .github/workflows/tests.yml:310 | gaussdb integration test | tests/tests_test.go:75 |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Caller-managed SQL rows | SQL | interfaces.go:34 | callbacks/query.go:19 | callbacks/create.go:108, callbacks/update.go:106 |
| Test SQLite file | sqlite | tests/tests_test.go:101 | tests/tests_test.go:101 | tests/tests_test.go:133 |

## 13. Configuration

| what | at |
| --- | --- |
| Library Go version directive. | go.mod:3 |
| Separate Go version directive for integration tests. | tests/go.mod:3 |
| Local replacement of the published GORM module for integration tests. | tests/go.mod:40 |
| Integration database chosen by the GORM_DIALECT variable. | tests/tests_test.go:54 |
| Local driver loop; MariaDB appears as a separate CI job using the mysql dialect. | tests/tests_all.sh:3 |
| Local database fixture services are defined by Docker Compose. | tests/compose.yml:3 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | needs | note | before | from_docs | configured_in | also_in | runner | scope | targets | whole_system | env | platform |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | gorm.io/gorm/tests | tests | go, get, -u, -t, ./... | project | dichiarato | tests/tests_all.sh:12 | go get -u -t ./... | Updates the test module dependencies before the suite in the project script. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}]}` | The command changes dependency selections and may write tests/go.mod or tests/go.sum. |  |  |  |  |  |  |  |  |  |  |
| prepares | gorm.io/gorm/tests | tests | go, mod, download | project | dichiarato | tests/tests_all.sh:13 | go mod download | Downloads the test module dependencies in the harness. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}]}` |  | `[{"argv": ["go", "get", "-u", "-t", "./..."], "root": "tests", "declared_in": "tests/tests_all.sh:12"}]` |  |  |  |  |  |  |  |  |  |
| prepares | gorm.io/gorm/tests | tests | go, mod, tidy | project | dichiarato | tests/tests_all.sh:14 | go mod tidy | Reconciles the integration module dependency declarations and checksums. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}]}` |  | `[{"argv": ["go", "get", "-u", "-t", "./..."], "root": "tests", "declared_in": "tests/tests_all.sh:12"}, {"argv": ["go", "mod", "download"], "root": "tests", "declared_in": "tests/tests_all.sh:13"}]` |  |  |  |  |  |  |  |  |  |
| prepares | gorm.io/gorm/tests | tests | docker-compose, up | project | dichiarato | tests/README.md:6 | docker-compose up | Starts the local integration database services described by the test guide. | not measured | `{"tools": [{"name": "Docker Compose", "at": "tests/tests_all.sh:32"}], "env": [{"name": "MSSQL_IMAGE", "at": "tests/compose.yml:21"}]}` | This guide command runs in the foreground. The suite script also starts a detached Compose stack outside CI. |  | yes | tests/compose.yml |  |  |  |  |  |  |  |
| prepares | gorm.io/gorm/tests | tests | docker, compose, up, -d, --wait | project | dichiarato | tests/tests_all.sh:32 | docker compose up -d --wait | Starts local database fixtures and waits for service readiness when the harness is outside CI. | not measured | `{"tools": [{"name": "Docker Compose", "at": "tests/tests_all.sh:32"}]}` | The script selects the SQL Server container image depending on the host architecture. |  |  | tests/compose.yml | tests/tests_all.sh:22 |  |  |  |  |  |  |
| tests | gorm.io/gorm | . | go, test, -race, -count=1, ./... | project | dichiarato | tests/tests_all.sh:45 | go test -race -count=1 ./... | Runs the root Go module tests with the race detector. This command does not descend into the nested Go test module. | not measured | `{"tools": [{"name": "Go toolchain", "at": "go.mod:3"}]}` |  |  |  |  |  | go test |  |  |  |  |  |
| tests | gorm.io/gorm/tests | tests | go, test, -race, -count=1, ./... | project | dichiarato | tests/tests_all.sh:49 | go test -race -count=1 ./... | Runs the integration module tests with the race detector against the configured fixture dialect. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}]}` | The integration test initialization migrates a dedicated fixture database. Without a dialect selection it opens local SQLite. | `[{"argv": ["go", "get", "-u", "-t", "./..."], "root": "tests", "declared_in": "tests/tests_all.sh:12"}, {"argv": ["go", "mod", "download"], "root": "tests", "declared_in": "tests/tests_all.sh:13"}, {"argv": ["go", "mod", "tidy"], "root": "tests", "declared_in": "tests/tests_all.sh:14"}]` |  |  |  | go test | integration | gorm.io/gorm |  |  |  |
| tests |  | tests | ./tests_all.sh | project | dichiarato | tests/README.md:9 | ./tests_all.sh | Runs the documented local full suite from the tests directory of a conventional checkout named gorm. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}, {"name": "Bash", "at": "tests/tests_all.sh:1"}, {"name": "Docker Compose", "at": "tests/tests_all.sh:32"}]}` | Run the script from the repository root as in CI when a checkout uses a different directory name. Outside CI the script may start database fixtures and update test dependencies. |  | yes | tests/compose.yml | tests/tests_all.sh:38, tests/tests_all.sh:45, tests/tests_all.sh:49 | go test | integration |  | yes |  |  |
| tests |  | . | ./tests/tests_all.sh | ci | dichiarato | .github/workflows/tests.yml:39 | ./tests/tests_all.sh | Runs the root and integration test modules for the SQLite CI job. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}, {"name": "Bash", "at": "tests/tests_all.sh:1"}]}` | Uses a local temporary SQLite file. The job does not provision a database container. |  |  |  |  | go test | integration |  | yes | `{"GITHUB_ACTION": "true", "GORM_DIALECT": "sqlite"}` | linux |
| tests |  | . | ./tests/tests_all.sh | ci | dichiarato | .github/workflows/tests.yml:82 | ./tests/tests_all.sh | Runs the root and integration test modules for the MySQL CI job. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}, {"name": "Bash", "at": "tests/tests_all.sh:1"}], "services": [{"name": "Mysql test service", "at": ".github/workflows/tests.yml:51"}], "env": [{"name": "GORM_DSN", "at": ".github/workflows/tests.yml:82"}]}` | MySQL versions 9, 8 and 5.7. The CI-configured fixture service exposes runner port 9910. |  |  |  | .github/workflows/tests.yml:51 | go test | integration |  | yes | `{"GITHUB_ACTION": "true", "GORM_DIALECT": "mysql"}` | linux |
| tests |  | . | ./tests/tests_all.sh | ci | dichiarato | .github/workflows/tests.yml:125 | ./tests/tests_all.sh | Runs the root and integration test modules for the MariaDB CI job. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}, {"name": "Bash", "at": "tests/tests_all.sh:1"}], "services": [{"name": "MariaDB test service", "at": ".github/workflows/tests.yml:94"}], "env": [{"name": "GORM_DSN", "at": ".github/workflows/tests.yml:125"}]}` | MariaDB latest through the MySQL driver. The CI-configured fixture service exposes runner port 9910. |  |  |  | .github/workflows/tests.yml:94 | go test | integration |  | yes | `{"GITHUB_ACTION": "true", "GORM_DIALECT": "mysql"}` | linux |
| tests |  | . | ./tests/tests_all.sh | ci | dichiarato | .github/workflows/tests.yml:168 | ./tests/tests_all.sh | Runs the root and integration test modules for the PostgreSQL CI job. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}, {"name": "Bash", "at": "tests/tests_all.sh:1"}], "services": [{"name": "Postgres test service", "at": ".github/workflows/tests.yml:137"}], "env": [{"name": "GORM_DSN", "at": ".github/workflows/tests.yml:168"}]}` | PostgreSQL latest, 15, 14 and 13. The CI-configured fixture service exposes runner port 9920. |  |  |  | .github/workflows/tests.yml:137 | go test | integration |  | yes | `{"GITHUB_ACTION": "true", "GORM_DIALECT": "postgres"}` | linux |
| tests |  | . | ./tests/tests_all.sh | ci | dichiarato | .github/workflows/tests.yml:209 | ./tests/tests_all.sh | Runs the root and integration test modules for the SQL Server CI job. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}, {"name": "Bash", "at": "tests/tests_all.sh:1"}], "services": [{"name": "Microsoft SQL Server test service", "at": ".github/workflows/tests.yml:179"}], "env": [{"name": "GORM_DSN", "at": ".github/workflows/tests.yml:209"}]}` | SQL Server 2022. The CI-configured fixture service exposes runner port 9930. |  |  |  | .github/workflows/tests.yml:179 | go test | integration |  | yes | `{"GITHUB_ACTION": "true", "GORM_DIALECT": "sqlserver"}` | linux |
| tests |  | . | ./tests/tests_all.sh | ci | dichiarato | .github/workflows/tests.yml:242 | ./tests/tests_all.sh | Runs the root and integration test modules for the TiDB CI job. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}, {"name": "Bash", "at": "tests/tests_all.sh:1"}], "services": [{"name": "TiDB test service", "at": ".github/workflows/tests.yml:221"}], "env": [{"name": "GORM_DSN", "at": ".github/workflows/tests.yml:242"}]}` | TiDB v6.5.0 through the MySQL driver. The CI-configured fixture service exposes runner port 9940. |  |  |  | .github/workflows/tests.yml:221 | go test | integration |  | yes | `{"GITHUB_ACTION": "true", "GORM_DIALECT": "tidb"}` | linux |
| tests |  | . | ./tests/tests_all.sh | ci | dichiarato | .github/workflows/tests.yml:310 | ./tests/tests_all.sh | Runs the root and integration test modules for the GaussDB CI job. | not measured | `{"tools": [{"name": "Go toolchain compatible with the integration module", "at": "tests/go.mod:3"}, {"name": "Bash", "at": "tests/tests_all.sh:1"}], "services": [{"name": "openGauss test service", "at": ".github/workflows/tests.yml:254"}], "env": [{"name": "GORM_DSN", "at": ".github/workflows/tests.yml:310"}]}` | openGauss 7.0.0 RC image through the GaussDB driver. The CI-configured fixture service exposes runner port 9950. |  |  |  | .github/workflows/tests.yml:254, .github/workflows/tests.yml:272 | go test | integration |  | yes | `{"GITHUB_ACTION": "true", "GORM_DIALECT": "gaussdb"}` | linux |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | read_in | default_in | units | used_for | secret | required | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GORM_DIALECT | Selects a database driver. Without a filter the shell harness loops through its declared dialects, and direct Go tests default to SQLite. | tests/tests_all.sh:39, tests/tests_test.go:54 | tests/tests_test.go:99 | gorm.io/gorm/tests | tests | no | no | `[{"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:39"}, {"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:82"}, {"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:125"}, {"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:168"}, {"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:209"}, {"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:242"}, {"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:310"}]` |
| GORM_DSN | Optional connection string override for test fixtures. It may contain database credentials; CI supplies connection details for service-backed jobs. | tests/tests_test.go:53, tests/connpool_test.go:91 |  | gorm.io/gorm/tests | tests | yes | no | `[{"where": "ci", "how": "reference", "at": ".github/workflows/tests.yml:82"}, {"where": "ci", "how": "reference", "at": ".github/workflows/tests.yml:125"}, {"where": "ci", "how": "reference", "at": ".github/workflows/tests.yml:168"}, {"where": "ci", "how": "reference", "at": ".github/workflows/tests.yml:209"}, {"where": "ci", "how": "reference", "at": ".github/workflows/tests.yml:242"}, {"where": "ci", "how": "reference", "at": ".github/workflows/tests.yml:310"}]` |
| GITHUB_ACTION | A nonempty value skips the local Docker Compose setup. CI provides its own database fixtures. | tests/tests_all.sh:19 |  | gorm.io/gorm/tests | prepares, tests | no | no | `[{"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:39"}]` |
| GORM_VERBOSE | A nonempty value enables verbose Go test flags in both module runs. | tests/tests_all.sh:43 | tests/tests_all.sh:45 | gorm.io/gorm/tests | tests | no | no |  |
| DEBUG | Selects informational or silent database logging for the test connection. | tests/tests_test.go:111 |  | gorm.io/gorm/tests | tests | no | no |  |
| MSSQL_IMAGE | Sets the SQL Server image family for the local Compose fixture. The script selects a value for its platform. | tests/compose.yml:21 |  | gorm.io/gorm/tests | prepares, tests | no | no | `[{"where": "script", "how": "literal", "at": "tests/tests_all.sh:22"}, {"where": "script", "how": "literal", "at": "tests/tests_all.sh:32"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| No production database address or schema is part of the library. | Calling applications configure dialects, connections and models. |
| No web or desktop surface. | The project exposes Go APIs and a separate test module. |
| Integration database access is represented by service and dialect names. | The suite uses isolated test databases; this reference does not include credentials. |

### Of the graph

| what | why |
| --- | --- |
| No application HTTP routes or server startup for the ORM library. | Calling Go applications use the public API and supply the dialect and connection. |
| Production schema and database addresses are not known. | The library delegates database selection and schema to its callers. |
| Integration credential values are out of scope. | The configured jobs identify database and test harness; data source values are test-environment inputs. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| gorm.io/gorm | No separate executable build command is declared. | The project publishes a Go library; the declared CI step compiles packages as part of testing. | not_established |
|  | No dedicated debugger entry point is declared. | The harness offers Go test verbosity and a database logger setting. | no_debug |
|  | The library has no application login flow. | Host applications furnish a connection configuration. Service-backed integration jobs use separate fixture credentials. | no_login |
| gorm.io/gorm/tests | Test fixture service settings and connection strings contain credential fields. | The workflow and Compose configuration identify the service and its input names. This reference omits all credential values. | secret_in_source |
