# SQLite insert tutorial (`sqlmodel`)

Written by `python tests/references/case_pages.py` from the references in `examples/sqlmodel/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/fastapi/sqlmodel |
| commit | 8debceb2d5bf1574b92c0d86199767d5efe7028c |
| licence | MIT |
| why | Typed Python SQL models with SQLAlchemy and Pydantic, SQLite and FastAPI tutorials, and optional CI database fixtures. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 13 |
| flows | 2 |
| flow steps | 10 |
| modules | 1 |
| entry points | 6 |
| routes joined to callers | 2 |
| external calls | 1 |
| stores | 1 |
| declared commands | 12 |
| proposed commands | 2 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Example user | attore | external | Runs the tutorial script in a project environment. | `[{"at": "docs/tutorial/insert.md:250", "has": "uv run python app.py"}]` |  |  |  |  |  |
| SQLite insert tutorial | applicazione |  | Defines the Hero table and inserts example rows. | `[{"at": "docs_src/tutorial/insert/tutorial002.py:22", "has": "hero_1 = Hero("}]` | docs_src/tutorial/insert/tutorial002.py |  |  |  |  |
| SQLModel constructor | funzionalità |  | Initializes typed models using the compatibility initializer. | `[{"at": "sqlmodel/main.py:884", "has": "sqlmodel_init("}]` | sqlmodel/main.py, sqlmodel/_compat.py |  |  |  |  |
| SQLModel session | funzionalità |  | Extends SQLAlchemy Session and adapts typed query execution. | `[{"at": "sqlmodel/orm/session.py:81", "has": "super().execute("}]` | sqlmodel/orm/session.py |  |  |  |  |
| SQLAlchemy engine | servizio o API | external | Executes database operations using the selected dialect. | `[{"at": "sqlmodel/__init__.py:8", "has": "from sqlalchemy.engine import create_engine"}]` |  | provider | database toolkit | Python library call |  |
| Tutorial SQLite file | filesystem | external | Holds the tutorial table and committed rows in a local database file. | `[{"at": "docs_src/tutorial/insert/tutorial002.py:11", "has": "\"database.db\""}]` |  |  |  |  |  |
| Documentation preview | applicazione |  | Serves documentation through Zensical on loopback. | `[{"at": "scripts/docs.py:105", "has": "127.0.0.1:8008"}]` | scripts/docs.py, docs |  |  |  |  |
| FastAPI tutorial application | applicazione |  | Demonstrates two HTTP operations for a SQLite-backed Hero table. | `[{"at": "docs_src/tutorial/fastapi/simple_hero_api/tutorial001.py:23", "has": "app = FastAPI()"}]` | docs_src/tutorial/fastapi/simple_hero_api/tutorial001.py |  |  |  |  |
| Github Actions | servizio o API | external | Runs the compatibility test matrix. | `[{"at": ".github/workflows/test.yml:107", "has": "uv run bash scripts/test.sh"}]` |  | provider | continuous integration | repository events | github.actions |
| Test suite | altro |  | Runs pytest under coverage with selected database fixtures. | `[{"at": "scripts/test.sh:6", "has": "coverage run -m pytest tests"}]` | tests, scripts/test.sh, .github/workflows/test.yml, compose.yml |  |  |  |  |
| PostgreSQL test database | database | external | Optional postgres server supplied by Compose for CI tests. | `[{"at": "compose.yml:3", "has": "image: postgres:"}]` |  | provider | integration-test database | Compose fixture |  |
| MySQL test database | database | external | Optional mysql server supplied by Compose for CI tests. | `[{"at": "compose.yml:17", "has": "image: mysql:"}]` |  | provider | integration-test database | Compose fixture |  |
| MariaDB test database | database | external | Optional mariadb server supplied by Compose for CI tests. | `[{"at": "compose.yml:32", "has": "image: mariadb:"}]` |  | provider | integration-test database | Compose fixture |  |

## 4. Flows

### Insert rows into the tutorial database

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Example user, SQLite insert tutorial, SQLModel constructor, SQLModel session, SQLAlchemy engine, Tutorial SQLite file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Example user | Runs the SQLite insert example. |

**Effects**

| node | what |
| --- | --- |
| Tutorial SQLite file | Stores the committed tutorial rows. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Example user | SQLite insert tutorial | Run the example script | attiva | docs/tutorial/insert.md:250 | uv run python app.py |
| 2 | SQLite insert tutorial | SQLModel constructor | Initialize typed Hero model | chiama | docs_src/tutorial/insert/tutorial002.py:22 | hero_1 = Hero( |
| 3 | SQLite insert tutorial | SQLModel session | Stage a Hero for insertion | chiama | docs_src/tutorial/insert/tutorial002.py:27 | session.add(hero_1) |
| 4 | SQLite insert tutorial | SQLAlchemy engine | Create registered tables using SQLAlchemy metadata | chiama | docs_src/tutorial/insert/tutorial002.py:18 | SQLModel.metadata.create_all(engine) |
| 5 | SQLite insert tutorial | SQLModel session | Commit the units of work | chiama | docs_src/tutorial/insert/tutorial002.py:31 | session.commit() |
| 6 | SQLModel session | Tutorial SQLite file | Flush and commit inserts through the configured SQLite engine | scrive | docs_src/tutorial/insert/tutorial002.py:31 | session.commit() |

### Test against the declared database fixtures

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Github Actions, Test suite, PostgreSQL test database, MySQL test database, MariaDB test database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Github Actions | Starts the workflow test job. |

**Effects**

| node | what |
| --- | --- |
| Test suite | Exercises the library with SQLite by default and optional database-backed matrix jobs. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Test suite | Execute the coverage and pytest wrapper | attiva | .github/workflows/test.yml:107 | uv run bash scripts/test.sh |
| 2 | Test suite | PostgreSQL test database | Use postgres for the matching matrix job | chiama | compose.yml:3 | image: postgres: |
| 3 | Test suite | MySQL test database | Use mysql for the matching matrix job | chiama | compose.yml:17 | image: mysql: |
| 4 | Test suite | MariaDB test database | Use mariadb for the matching matrix job | chiama | compose.yml:32 | image: mariadb: |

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

| name | path | manifest |
| --- | --- | --- |
| sqlmodel | . | pyproject.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sqlmodel | . | uv | pyproject.toml | uv.lock | python | `[{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml:11"}]` | Python, SQLAlchemy, Pydantic, pytest, Zensical, FastAPI tutorials |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| SQLAlchemy engine | servizio o API | sqlmodel/__init__.py:8 |  |
| Github Actions | servizio o API | .github/workflows/test.yml:107 | github.actions |
| PostgreSQL test database | database | compose.yml:3 |  |
| MySQL test database | database | compose.yml:17 |  |
| MariaDB test database | database | compose.yml:32 |  |

## 9. Entry points

### library

| module | symbol | at |
| --- | --- | --- |
| sqlmodel | sqlmodel/main.py::SQLModel.__init__ | sqlmodel/main.py:866 |
| sqlmodel | sqlmodel/orm/session.py::Session.exec | sqlmodel/orm/session.py:64 |

### example

| module | symbol | at |
| --- | --- | --- |
| sqlmodel | docs_src/tutorial/insert/tutorial002.py::main | docs_src/tutorial/insert/tutorial002.py:34 |

### server

| name | module | at | port | port_in | symbol |
| --- | --- | --- | --- | --- | --- |
| Zensical documentation preview | sqlmodel | scripts/docs.py:105 | 8008 | scripts/docs.py:105 |  |
| FastAPI tutorial app | sqlmodel | docs_src/tutorial/fastapi/simple_hero_api/tutorial001.py:23 | 8000 | docs/tutorial/fastapi/simple-hero-api.md:150 | docs_src/tutorial/fastapi/simple_hero_api/tutorial001.py::app |

### test

| module | symbol | at |
| --- | --- | --- |
| sqlmodel | tests/test_main.py::test_sa_relationship_property | tests/test_main.py:101 |

## 10. Routes and their callers

| module | method | path | at | handler |
| --- | --- | --- | --- | --- |
| sqlmodel | POST | /heroes/ | docs_src/tutorial/fastapi/simple_hero_api/tutorial001.py:31 | docs_src/tutorial/fastapi/simple_hero_api/tutorial001.py:32 |
| sqlmodel | GET | /heroes/ | docs_src/tutorial/fastapi/simple_hero_api/tutorial001.py:40 | docs_src/tutorial/fastapi/simple_hero_api/tutorial001.py:41 |

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| SQLAlchemy session call | SQLAlchemy engine | Delegates typed statement execution through the underlying session. | sqlmodel/orm/session.py:64 | sqlmodel/orm/session.py:81 |

## 12. Stores

| store | kind | declared_in | writes |
| --- | --- | --- | --- |
| Tutorial SQLite file | SQLite database file | docs_src/tutorial/insert/tutorial002.py:11 | docs_src/tutorial/insert/tutorial002.py:31 |

## 13. Configuration

| what | at |
| --- | --- |
| Uses DATABASE_URL for test fixtures, defaulting to in-memory SQLite. | tests/conftest.py:35 |
| PostgreSQL test database host port 15432 on loopback. | compose.yml:9 |
| MySQL test database host port 13306 on loopback. | compose.yml:24 |
| MariaDB test database host port 13307 on loopback. | compose.yml:39 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | note | runner | scope | surface | from_docs | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | sqlmodel |  | . | uv, sync, --no-dev, --group, tests | ci | dichiarato | .github/workflows/test.yml:101 | uv sync --no-dev --group tests | Prepares the test dependency group for SQLite, MySQL and MariaDB. | not measured |  |  |  |  |  |  |  |
| prepares | sqlmodel |  | . | uv, sync, --no-dev, --group, tests, --group, tests-postgres | ci | dichiarato | .github/workflows/test.yml:101 | --group tests-postgres | Adds Psycopg for the PostgreSQL matrix jobs. | not measured |  |  |  |  |  |  |  |
| prepares | sqlmodel |  | . | docker, compose, up, --wait, --wait-timeout, 120, postgres | ci | dichiarato | .github/workflows/test.yml:104 | docker compose up --wait | Starts the selected integration-test database fixture. | not measured | PostgreSQL test database is optional, requires Docker Compose and listens on loopback port 15432. |  |  |  |  |  |  |
| prepares | sqlmodel |  | . | docker, compose, up, --wait, --wait-timeout, 120, mysql | ci | dichiarato | .github/workflows/test.yml:104 | docker compose up --wait | Starts the selected integration-test database fixture. | not measured | MySQL test database is optional, requires Docker Compose and listens on loopback port 13306. |  |  |  |  |  |  |
| prepares | sqlmodel |  | . | docker, compose, up, --wait, --wait-timeout, 120, mariadb | ci | dichiarato | .github/workflows/test.yml:104 | docker compose up --wait | Starts the selected integration-test database fixture. | not measured | MariaDB test database is optional, requires Docker Compose and listens on loopback port 13307. |  |  |  |  |  |  |
| tests | sqlmodel |  | . | uv, run, bash, scripts/test.sh | ci | dichiarato | .github/workflows/test.yml:107 | uv run bash scripts/test.sh | Runs pytest under coverage, combines results and writes reports. | not measured | Default test configuration uses SQLite. Set DATABASE_URL for the selected optional Compose fixture. CI runs both highest and lowest-direct dependency resolutions. | coverage run -m pytest | integration |  |  |  |  |
| prepares | sqlmodel |  | . | uv, sync, --locked, --no-dev, --group, docs | ci | dichiarato | .github/workflows/build-docs.yml:67 | uv sync --locked --no-dev --group docs | Prepares the locked documentation dependencies. | not measured |  |  |  |  |  |  |  |
| builds | sqlmodel |  | . | uv, run, ./scripts/docs.py, build | ci | dichiarato | .github/workflows/build-docs.yml:69 | uv run ./scripts/docs.py build | Builds the Zensical documentation. | not measured |  |  |  | web |  |  |  |
| builds | sqlmodel |  | . | uv, build | ci | dichiarato | .github/workflows/publish.yml:41 | uv build | Builds the source distribution and wheel using the PDM backend. | not measured |  |  |  |  |  |  |  |
| prepares | sqlmodel |  | . | uv, add, sqlmodel | project | dichiarato | README.md:70 | uv add sqlmodel | Adds the published library to a consumer project. | not measured | Run inside the consumer project. |  |  |  | yes |  |  |
| prepares | sqlmodel |  | . | uv, add, fastapi, uvicorn[standard] | project | dichiarato | docs/tutorial/fastapi/simple-hero-api.md:16 | uv add fastapi "uvicorn[standard]" | Adds the documented FastAPI tutorial dependencies to a consumer project. | not measured | Run inside the consumer project after adding SQLModel. |  |  |  | yes |  |  |
| starts | sqlmodel | FastAPI tutorial application | . | uv, run, fastapi, dev, main.py | project | dichiarato | docs/tutorial/fastapi/simple-hero-api.md:148 | uv run fastapi dev main.py | Runs the tutorial FastAPI app with reload. | not measured | Consumer example: create main.py from the tutorial and install the documented dependencies first. |  |  | web | yes | 8000 | docs/tutorial/fastapi/simple-hero-api.md:150 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | in_daodan | note | surface | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | sqlmodel |  | . | uv, run, python, docs_src/tutorial/insert/tutorial002.py | proposal | proposto | Runs the checked-in SQLite insert tutorial. | Uses the tracked version of the insert tutorial code instead of a consumer-created app.py. | docs/tutorial/insert.md:250, docs_src/tutorial/insert/tutorial002.py:34, docs_src/tutorial/insert/tutorial002.py:39 | not measured | Run from a writable working directory. It creates or updates database.db. |  |  |  |
| starts | sqlmodel | Documentation preview | . | uv, run, ./scripts/docs.py, live | proposal | proposto | Serves the documentation locally with live reload. | The build workflow invokes the same helper and the source declares the live subcommand. | .github/workflows/build-docs.yml:69, scripts/docs.py:100, scripts/docs.py:105 | not measured | Requires the docs dependency group. | web | 8008 | scripts/docs.py:105 |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DATABASE_URL | Selects the test database engine. Defaults to SQLite. Use test fixture connection settings only. | no | no | tests/conftest.py:35 | tests/conftest.py:35 | sqlmodel | tests |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Representative SQLite insert and FastAPI tutorial | SQLModel is an importable library. The HTTP routes and SQLite database file in this reference belong to the examples. External database processes are declared only as test fixtures. |

### Of the graph

| what | why |
| --- | --- |
| Representative SQLite insert and FastAPI tutorial | SQLModel is an importable library. The HTTP routes and SQLite database file in this reference belong to the examples. External database processes are declared only as test fixtures. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| sqlmodel | No standalone SQLModel service. | The package provides imported models and sessions. The runnable HTTP and SQLite examples are tutorials. | not_started |
