# NiceGUI and FastAPI application (`nicegui-fastapi-template`)

Written by `python tests/references/case_pages.py` from the references in `examples/nicegui-fastapi-template/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jaehyeon-kim/nicegui-fastapi-template |
| commit | 2fad9e80bd714dd44acbde2641f32e0ad6eb4612 |
| licence | MIT |
| why | Single Python process combines NiceGUI pages with FastAPI HTTP endpoints and a shared SQLModel repository layer. PostgreSQL runs as a separate Docker Compose service. The browser pages call repositories directly, while API clients use independently declared routes. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 6 |
| flows | 4 |
| flow steps | 13 |
| modules | 1 |
| entry points | 4 |
| routes joined to callers | 6 |
| external calls | 3 |
| stores | 1 |
| declared commands | 6 |
| proposed commands | 0 |
| environment variables | 6 |
| of which secret | 3 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | what | proof | members | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NiceGUI and FastAPI application | applicazione |  |  | Hosts browser UI and HTTP API in a single Python process. | `[{"at": "app.py:48", "has": "ui.run("}]` | app.py, src |  |  |  |  |
| NiceGUI pages | schermata |  | NiceGUI and FastAPI application | Renders the browser interface and handles events in Python. | `[{"at": "src/frontend/pages/items.py:11", "has": "ui.page(\"/items\")"}]` | src/frontend |  |  |  |  |
| FastAPI endpoints | funzionalità |  | NiceGUI and FastAPI application | Registers the separate FastAPI route handlers. | `[{"at": "app.py:45", "has": "app.include_router(items.router"}]` | src/backend |  |  |  |  |
| Shared repositories | funzionalità |  | NiceGUI and FastAPI application | Uses SQLModel sessions for user and item data. | `[{"at": "src/repositories/item.py:103", "has": "db.add("}]` | src/repositories, src/db, src/models |  |  |  |  |
| Postgres database | database | external |  | PostgreSQL Compose database for the app's local data. | `[{"at": "docker-compose.yml:3", "has": "image: postgres:17"}]` |  | postgresql | provider | persistent SQL database | PostgreSQL connection |
| Browser or API user | attore | external |  | Opens a public page, signs in, or calls the documented HTTP API. | `[{"at": "README.md:145", "has": "http://localhost:8000"}]` |  |  |  |  |  |

## 4. Flows

### Start the shared web process

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Browser or API user, NiceGUI and FastAPI application, FastAPI endpoints, Shared repositories, Postgres database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Browser or API user | Runs the documented Python entry point. |

**Effects**

| node | what |
| --- | --- |
| NiceGUI and FastAPI application | Serves browser UI and API on port 8000. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser or API user | NiceGUI and FastAPI application | Python startup command | attiva | README.md:136 | python app.py |
| 2 | NiceGUI and FastAPI application | FastAPI endpoints | Registers the item API router | attiva | app.py:45 | app.include_router(items.router |
| 3 | NiceGUI and FastAPI application | Shared repositories | Initial database setup | chiama | app.py:20 | init_db.init() |
| 4 | Shared repositories | Postgres database | Create declared schema objects as needed | scrive | src/db/init_db.py:11 | SQLModel.metadata.create_all |

### Read the items page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser or API user, NiceGUI pages, Shared repositories, Postgres database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser or API user | Opens the authenticated items page. |

**Effects**

| node | what |
| --- | --- |
| NiceGUI pages | Displays that user's stored items. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser or API user | NiceGUI pages | Browser page selection | attiva | src/frontend/pages/items.py:11 | ui.page("/items") |
| 2 | NiceGUI pages | Shared repositories | Queries items through the local repository | chiama | src/frontend/pages/items.py:41 | item_repo.get_for_user |
| 3 | Postgres database | Shared repositories | Reads item records | legge | src/repositories/item.py:84 | db.exec( |

### Create an item through the HTTP API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser or API user, FastAPI endpoints, Shared repositories, Postgres database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser or API user | Posts an item through the application API with authorized identity. |

**Effects**

| node | what |
| --- | --- |
| Postgres database | Stores the item. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser or API user | FastAPI endpoints | Item create route | chiama | src/backend/endpoints/items.py:20 | router.post("/item/", |
| 2 | FastAPI endpoints | Shared repositories | Calls create for the authenticated user | chiama | src/backend/endpoints/items.py:28 | item_repo.create_for_user |
| 3 | Shared repositories | Postgres database | Persists the created item | scrive | src/repositories/item.py:104 | db.commit() |

### Sign in from the browser

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Browser or API user, NiceGUI pages, Shared repositories, Postgres database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser or API user | Submits the sign-in form. |

**Effects**

| node | what |
| --- | --- |
| NiceGUI pages | Establishes an application user session when authentication succeeds. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser or API user | NiceGUI pages | Browser sign-in page | attiva | src/frontend/pages/login.py:11 | ui.page("/login") |
| 2 | NiceGUI pages | Shared repositories | Checks the submitted credentials in the local repository | chiama | src/frontend/pages/login.py:54 | user_repo.authenticate |
| 3 | Postgres database | Shared repositories | Looks up the account | legge | src/repositories/user.py:21 | db.exec( |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| name | path | manifest |
| --- | --- | --- |
| nicegui-fastapi-template | . | requirements.txt |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nicegui-fastapi-template | module | app | web | yes | . | pip | requirements.txt |  | python, sql, yaml | NiceGUI, FastAPI, Uvicorn, SQLModel, PostgreSQL, Docker Compose | A NiceGUI web app with FastAPI endpoints in one process: login, users and items pages and a REST API over SQLModel repositories on PostgreSQL. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| Postgres database | database | docker-compose.yml:3 | postgresql | src/db/session.py:6, src/repositories/item.py:104 |

## 9. Entry points

### server

| module | at | port |
| --- | --- | --- |
| nicegui-fastapi-template | app.py:48 | 8000 |

### pages

| module | path | at |
| --- | --- | --- |
| nicegui-fastapi-template | / | src/frontend/pages/home.py:5 |
| nicegui-fastapi-template | /login | src/frontend/pages/login.py:11 |
| nicegui-fastapi-template | /items | src/frontend/pages/items.py:11 |

## 10. Routes and their callers

| method | path | handler | at |
| --- | --- | --- | --- |
| GET | /api/v1/items/ | src/backend/endpoints/items.py:12 | src/backend/endpoints/items.py:11 |
| POST | /api/v1/item/ | src/backend/endpoints/items.py:21 | src/backend/endpoints/items.py:20 |
| PUT | /api/v1/item/{item_id} | src/backend/endpoints/items.py:32 | src/backend/endpoints/items.py:31 |
| DELETE | /api/v1/item/{item_id} | src/backend/endpoints/items.py:46 | src/backend/endpoints/items.py:45 |
| POST | /api/v1/user/ | src/backend/endpoints/users.py:11 | src/backend/endpoints/users.py:10 |
| POST | /login/access-token | src/backend/endpoints/login.py:13 | src/backend/endpoints/login.py:12 |

## 11. Calls to external services

| kind | to | what | caller |
| --- | --- | --- | --- |
| SQLModel | Postgres database | Connects to the configured PostgreSQL database. | src/db/session.py:6 |
| SQLModel | Postgres database | Queries stored item records. | src/repositories/item.py:84 |
| SQLModel | Postgres database | Commits the created item. | src/repositories/item.py:104 |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| application database | postgresql | docker-compose.yml:3 | src/repositories/item.py:84, src/repositories/user.py:21 | src/db/init_db.py:11, src/repositories/item.py:104 |

## 13. Configuration

| what | at |
| --- | --- |
| The combined web app listens on port 8000. | app.py:50 |
| Local Compose database publishes port 5432. | docker-compose.yml:6 |
| The documented local setup derives an environment file from the template. | README.md:119 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | before | note | needs | port | port_in | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | nicegui-fastapi-template |  | . | uv, venv, venv | project | dichiarato | README.md:78 | uv venv venv | Creates the documented local virtual environment. | not measured | yes |  |  |  |  |  |  |
| prepares | nicegui-fastapi-template |  | . | uv, pip, install, -r, requirements.txt | project | dichiarato | README.md:90 | uv pip install -r requirements.txt | Installs the pinned Python dependencies through uv. | not measured | yes | `[{"root": ".", "argv": ["uv", "venv", "venv"], "declared_in": "README.md:78"}, {"root": ".", "argv": ["source", "venv/bin/activate"], "declared_in": "README.md:81", "shell": true}]` | Activate the environment in the shell that installs and launches the app. |  |  |  |  |
| prepares | nicegui-fastapi-template |  | . | pip, install, -r, requirements.txt | project | dichiarato | README.md:111 | pip install -r requirements.txt | Installs the pinned dependencies through the alternate pip path. | not measured | yes | `[{"root": ".", "argv": ["python", "-m", "venv", "venv"], "declared_in": "README.md:99"}, {"root": ".", "argv": ["source", "venv/bin/activate"], "declared_in": "README.md:102", "shell": true}]` |  |  |  |  |  |
| prepares | nicegui-fastapi-template |  | . | cp, .env.template, .env | project | dichiarato | README.md:119 | cp .env.template .env | Creates the documented local environment file from the template in a fresh checkout. | not measured | yes |  |  |  |  |  |  |
| prepares | nicegui-fastapi-template |  | . | docker-compose, up, -d | project | dichiarato | README.md:129 | docker-compose up -d | Starts the documented PostgreSQL fixture. | not measured | yes |  |  | `{"tools": [{"name": "Docker and Docker Compose", "at": "README.md:46"}]}` |  |  |  |
| starts | nicegui-fastapi-template | NiceGUI pages | . | python, app.py | project | dichiarato | README.md:136 | python app.py | Launches both NiceGUI and the FastAPI endpoints in one web process. | not measured | yes | `[{"root": ".", "argv": ["uv", "venv", "venv"], "declared_in": "README.md:78"}, {"root": ".", "argv": ["source", "venv/bin/activate"], "declared_in": "README.md:81", "shell": true}, {"root": ".", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": "README.md:90"}, {"root": ".", "argv": ["cp", ".env.template", ".env"], "declared_in": "README.md:119"}, {"root": ".", "argv": ["docker-compose", "up", "-d"], "declared_in": "README.md:129"}]` | The documented POSIX activation and app launch run in the same shell; the README also provides Windows activation. | `{"services": [{"name": "Postgres database reachable through the application configuration", "at": "src/db/session.py:6"}]}` | 8000 | app.py:50 | web |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units |
| --- | --- | --- | --- | --- | --- | --- |
| SECRET_KEY | Signing input for authentication. | yes | yes | src/core/config.py:6 |  | nicegui-fastapi-template |
| ACCESS_TOKEN_EXPIRE_MINUTES | Configures the token lifetime. | no | no | src/core/config.py:7 | src/core/config.py:7 | nicegui-fastapi-template |
| DATABASE_URL | Database connection string, which can include credentials. | yes | yes | src/core/config.py:8 |  | nicegui-fastapi-template |
| SCHEMA_NAME | Selects the application database schema. | no | yes | src/core/config.py:9 |  | nicegui-fastapi-template |
| FIRST_SUPERUSER | First-run administrator account input. | no | yes | src/core/config.py:10 |  | nicegui-fastapi-template |
| FIRST_SUPERUSER_PASSWORD | First-run administrator credential. | yes | yes | src/core/config.py:11 |  | nicegui-fastapi-template |

## 17. Logins

| unit | interface | method | has | what | account | at |
| --- | --- | --- | --- | --- | --- | --- |
| nicegui-fastapi-template | NiceGUI pages | form | user_repo.authenticate | The browser authenticates a registered user with the application sign-in form. | `{"from": "registration"}` | src/frontend/pages/login.py:54 |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Provisioned credentials and database state depend on deployment. | Only the names and configuration locations are part of the static reference. |

### Of the graph

| what | why |
| --- | --- |
| HTTP callers are outside the repository. | NiceGUI page handlers call Python repositories in-process, while HTTP endpoints are for external callers. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| nicegui-fastapi-template | No automated test command is declared. | The pinned repository contains application files and a manual README run guide. | no_tests |
| nicegui-fastapi-template | No distinct debugger launcher is declared. | The documented startup command runs the app with its development reload configuration. | no_debug |
