# Full Stack FastAPI Template (`app-full-stack-fastapi`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-app-full-stack-fastapi/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/fastapi/full-stack-fastapi-template |
| commit | aabb90126964a164e02aff39e7c385bb0598236d |
| licence | MIT |
| why | Python FastAPI back end in a uv workspace and a React TypeScript front end in a Bun workspace at the same root, joined by a generated OpenAPI client and by build outputs written into the back end |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 51 |
| flows | 45 |
| flow steps | 192 |
| modules | 5 |
| entry points | 133 |
| routes joined to callers | 20 |
| external calls | 11 |
| stores | 14 |
| declared commands | 52 |
| proposed commands | 0 |
| environment variables | 30 |
| of which secret | 8 |
| logins | 6 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | routes | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Full Stack FastAPI Template | altro |  |  |  | The full-stack web application template of FastAPI: a Python backend with a REST API and PostgreSQL, a React frontend served by the same backend, emails, tests and deployment files. | . | `[{"at": "frontend/src/components/Common/Footer.tsx:25", "has": "Full Stack FastAPI Template"}, {"at": "package.json:2", "has": "fastapi-full-stack-template"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | Someone who has not signed in yet: signs up, logs in, asks for a password recovery. |  | `[{"at": "frontend/src/routes/signup.tsx:90", "has": "Create an account"}, {"at": "frontend/src/routes/login.tsx:38", "has": "isLoggedIn()"}]` | frontend/src/routes/login.tsx, frontend/src/routes/signup.tsx, frontend/src/routes/recover-password.tsx |  |  |  |  |  |
| Signed-in user | attore | external |  |  | Someone who has signed in: manages their own items, profile, password and account. |  | `[{"at": "frontend/src/routes/_layout.tsx:15", "has": "isLoggedIn()"}, {"at": "backend/app/api/deps.py:49", "has": "CurrentUser"}]` | frontend/src/routes/_layout.tsx, backend/app/api/deps.py |  |  |  |  |  |
| Superuser | attore | external |  |  | The user with is_superuser: sees the Admin page, manages all users and sees everyone's items. |  | `[{"at": "backend/app/api/deps.py:52", "has": "get_current_active_superuser"}, {"at": "frontend/src/components/Sidebar/AppSidebar.tsx:23", "has": "is_superuser"}]` | backend/app/api/deps.py, frontend/src/components/Sidebar/AppSidebar.tsx |  |  |  |  |  |
| Developer | attore | external |  |  | Someone who works on the project: starts the local environment, generates the client, exports the emails, starts the releases. |  | `[{"at": "package.json:9", "has": "bun run --filter frontend dev"}, {"at": ".vscode/launch.json:8", "has": "Python Debugger"}]` | package.json, .vscode/launch.json, .pre-commit-config.yaml |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that loads the React app, keeps the token and the theme in localStorage and calls the API. |  | `[{"at": "frontend/index.html:11", "has": "<div id=\"root\">"}, {"at": "frontend/playwright.config.ts:42", "has": "Desktop Chrome"}]` | frontend/index.html, frontend/playwright.config.ts |  |  |  |  |  |
| Backend | servizio o API |  | Full Stack FastAPI Template | Docker Compose, FastAPI Cloud | The FastAPI server: offers the REST API under /api/v1, serves the built frontend, sends the emails and prepares the database. | backend | `[{"at": "backend/app/main.py:21", "has": "app = FastAPI("}, {"at": "backend/pyproject.toml:82", "has": "app.main:app"}, {"at": "backend/Dockerfile:65", "has": "\"fastapi\", \"run\""}]` |  |  |  |  |  |  |
| Application entry point | funzionalità |  | Backend |  | The entry point: creates the FastAPI app, turns Sentry on, sets CORS, mounts the routes under /api/v1 and serves the frontend at /. | backend/app/main.py, backend/app/api/main.py | `[{"at": "backend/app/main.py:35", "has": "app.include_router(api_router, prefix=settings.API_V1_STR)"}, {"at": "backend/app/main.py:36", "has": "app.frontend(\"/\", directory=FRONTEND_DIR)"}]` |  | GET / |  |  |  |  |
| Login API | servizio o API |  | Backend |  | The login routes: token from email and password, token test, password recovery and reset. | backend/app/api/routes/login.py | `[{"at": "backend/app/api/routes/login.py:23", "has": "@router.post(\"/login/access-token\")"}, {"at": "backend/app/api/routes/login.py:77", "has": "@router.post(\"/reset-password/\")"}, {"at": "backend/app/api/main.py:7", "has": "login.router"}]` |  | POST /api/v1/login/access-token, POST /api/v1/login/test-token, POST /api/v1/password-recovery/{email}, POST /api/v1/reset-password/, POST /api/v1/password-recovery-html-content/{email} |  |  |  |  |
| Users API | servizio o API |  | Backend |  | The user routes: sign-up, profile and password of the signed-in user, list and administration of all users for the superuser. | backend/app/api/routes/users.py | `[{"at": "backend/app/api/routes/users.py:29", "has": "APIRouter(prefix=\"/users\""}, {"at": "backend/app/api/routes/users.py:146", "has": "@router.post(\"/signup\""}, {"at": "backend/app/api/main.py:8", "has": "users.router"}]` |  | GET /api/v1/users/, POST /api/v1/users/, GET /api/v1/users/me, PATCH /api/v1/users/me, DELETE /api/v1/users/me, PATCH /api/v1/users/me/password, POST /api/v1/users/signup, GET /api/v1/users/{user_id}, PATCH /api/v1/users/{user_id}, DELETE /api/v1/users/{user_id} |  |  |  |  |
| Items API | servizio o API |  | Backend |  | The item routes: list, read, create, update and delete, limited to the owner except for the superuser. | backend/app/api/routes/items.py | `[{"at": "backend/app/api/routes/items.py:10", "has": "APIRouter(prefix=\"/items\""}, {"at": "backend/app/api/main.py:10", "has": "items.router"}]` |  | GET /api/v1/items/, POST /api/v1/items/, GET /api/v1/items/{id}, PUT /api/v1/items/{id}, DELETE /api/v1/items/{id} |  |  |  |  |
| Utils API | servizio o API |  | Backend |  | The utility routes: test email for the superuser and health check. | backend/app/api/routes/utils.py | `[{"at": "backend/app/api/routes/utils.py:8", "has": "APIRouter(prefix=\"/utils\""}, {"at": "backend/app/api/routes/utils.py:29", "has": "/health-check/"}]` |  | POST /api/v1/utils/test-email/, GET /api/v1/utils/health-check/ |  |  |  |  |
| Private development API | servizio o API |  | Backend |  | The route that creates a user without authentication, mounted only when FASTAPI_ENV is development: the tests use it. | backend/app/api/routes/private.py | `[{"at": "backend/app/api/routes/private.py:23", "has": "@router.post(\"/users/\""}, {"at": "backend/app/api/main.py:13", "has": "settings.FASTAPI_ENV == \"development\""}]` |  | POST /api/v1/private/users/ |  |  |  |  |
| Authentication | autenticazione |  | Backend |  | The check of who is calling: JWT tokens signed with SECRET_KEY, current user, superuser, password hashes with Argon2 and bcrypt, reset tokens. | backend/app/api/deps.py, backend/app/core/security.py, backend/app/utils.py::generate_password_reset_token, backend/app/utils.py::verify_password_reset_token | `[{"at": "backend/app/api/deps.py:30", "has": "def get_current_user"}, {"at": "backend/app/core/security.py:22", "has": "def create_access_token"}, {"at": "backend/app/utils.py:105", "has": "def generate_password_reset_token"}]` |  |  |  |  |  |  |
| Email sending | funzionalità |  | Backend |  | Builds the emails from the HTML templates with Jinja2 and sends them through SMTP: test, password recovery, new account. | backend/app/utils.py | `[{"at": "backend/app/utils.py:34", "has": "def send_email"}, {"at": "backend/app/utils.py:25", "has": "def render_email_template"}]` |  |  |  |  |  |  |
| HTML email templates | filesystem |  | Backend |  | The three HTML files of the emails, exported by React Email and read by the backend at every send. | backend/app/email-templates | `[{"at": "backend/app/utils.py:27", "has": "\"email-templates\""}, {"at": "packages/react-email/package.json:9", "has": "--outDir ../../backend/app/email-templates"}]` |  |  |  |  |  |  |
| Settings | altro |  | Backend |  | The settings of the backend, read from the environment variables with pydantic-settings and checked at start. | backend/app/core/config.py | `[{"at": "backend/app/core/config.py:15", "has": "class Settings(BaseSettings)"}, {"at": "backend/app/core/config.py:91", "has": "settings = Settings()"}]` |  |  |  |  |  |  |
| Database preparation | funzionalità |  | Backend |  | The script that comes before the start: applies the Alembic migrations and creates the first superuser. | backend/scripts/prestart.sh, backend/app/initial_data.py, backend/app/core/db.py::init_db | `[{"at": "backend/scripts/prestart.sh:7", "has": "alembic upgrade head"}, {"at": "backend/scripts/prestart.sh:10", "has": "python app/initial_data.py"}, {"at": "backend/app/initial_data.py:13", "has": "init_db(session)"}]` |  |  |  |  |  |  |
| Backend tests | altro |  | Backend |  | The pytest tests of the routes and of the data operations, with the scripts that run them and measure the coverage. | backend/tests, backend/scripts/test.sh, backend/scripts/tests-start.sh | `[{"at": "backend/scripts/test.sh:6", "has": "coverage run -m pytest tests/"}, {"at": "backend/tests/conftest.py:29", "has": "TestClient(app)"}]` |  |  |  |  |  |  |
| Frontend | applicazione |  | Full Stack FastAPI Template | Browser | The single-page React app: login, dashboard, items, settings and user administration. | frontend | `[{"at": "frontend/src/main.tsx:47", "has": "ReactDOM.createRoot"}, {"at": "frontend/index.html:12", "has": "./src/main.tsx"}, {"at": "frontend/package.json:7", "has": "\"dev\": \"vite\""}]` |  |  |  |  |  |  |
| Log In | schermata |  | Frontend | Browser | The /login page: email and password, with the links to the password recovery and to the sign-up. | frontend/src/routes/login.tsx | `[{"at": "frontend/src/routes/login.tsx:35", "has": "createFileRoute(\"/login\")"}, {"at": "frontend/src/routes/login.tsx:47", "has": "Log In - FastAPI Template"}]` |  |  |  |  |  |  |
| Sign Up | schermata |  | Frontend | Browser | The /signup page: name, email, password and confirmation to create an account. | frontend/src/routes/signup.tsx | `[{"at": "frontend/src/routes/signup.tsx:42", "has": "createFileRoute(\"/signup\")"}, {"at": "frontend/src/routes/signup.tsx:54", "has": "Sign Up - FastAPI Template"}]` |  |  |  |  |  |  |
| Password Recovery | schermata |  | Frontend | Browser | The /recover-password page: the email to send the reset link to. | frontend/src/routes/recover-password.tsx | `[{"at": "frontend/src/routes/recover-password.tsx:33", "has": "createFileRoute(\"/recover-password\")"}, {"at": "frontend/src/routes/recover-password.tsx:88", "has": "Password Recovery"}]` |  |  |  |  |  |  |
| Reset Password | schermata |  | Frontend | Browser | The /reset-password page, opened from the link of the email with the token: new password and confirmation. | frontend/src/routes/reset-password.tsx | `[{"at": "frontend/src/routes/reset-password.tsx:49", "has": "createFileRoute(\"/reset-password\")"}, {"at": "frontend/src/routes/reset-password.tsx:107", "has": "Reset Password"}]` |  |  |  |  |  |  |
| Dashboard | schermata |  | Frontend | Browser | The / page after the login: the greeting with the name or the email of the user. | frontend/src/routes/_layout/index.tsx | `[{"at": "frontend/src/routes/_layout/index.tsx:5", "has": "createFileRoute(\"/_layout/\")"}, {"at": "frontend/src/routes/_layout/index.tsx:10", "has": "Dashboard - FastAPI Template"}]` |  |  |  |  |  |  |
| Items | schermata |  | Frontend | Browser | The /items page: the table of the items with Add Item and, for each row, Edit Item and Delete Item. | frontend/src/routes/_layout/items.tsx, frontend/src/components/Items, frontend/src/components/Pending/PendingItems.tsx | `[{"at": "frontend/src/routes/_layout/items.tsx:20", "has": "createFileRoute(\"/_layout/items\")"}, {"at": "frontend/src/routes/_layout/items.tsx:25", "has": "Items - FastAPI Template"}, {"at": "frontend/src/routes/_layout/items.tsx:65", "has": "<AddItem />"}]` |  |  |  |  |  |  |
| Admin | schermata |  | Frontend | Browser | The /admin page, only for the superuser: the table of the users with Add User, Edit User and Delete User. | frontend/src/routes/_layout/admin.tsx, frontend/src/components/Admin, frontend/src/components/Pending/PendingUsers.tsx | `[{"at": "frontend/src/routes/_layout/admin.tsx:20", "has": "createFileRoute(\"/_layout/admin\")"}, {"at": "frontend/src/routes/_layout/admin.tsx:33", "has": "Admin - FastAPI Template"}, {"at": "frontend/src/routes/_layout/admin.tsx:24", "has": "is_superuser"}]` |  |  |  |  |  |  |
| User Settings | schermata |  | Frontend | Browser | The /settings page with three tabs: My profile, Password and Danger zone. | frontend/src/routes/_layout/settings.tsx, frontend/src/components/UserSettings | `[{"at": "frontend/src/routes/_layout/settings.tsx:15", "has": "createFileRoute(\"/_layout/settings\")"}, {"at": "frontend/src/routes/_layout/settings.tsx:39", "has": "User Settings"}, {"at": "frontend/src/routes/_layout/settings.tsx:12", "has": "Danger zone"}]` |  |  |  |  |  |  |
| Sidebar | schermata |  | Frontend | Browser | The frame of the reserved pages: Dashboard, Items and Admin menu, theme choice, user menu with User Settings and Log Out. | frontend/src/routes/_layout.tsx, frontend/src/components/Sidebar, frontend/src/components/Common/Appearance.tsx, frontend/src/components/theme-provider.tsx | `[{"at": "frontend/src/routes/_layout.tsx:26", "has": "<AppSidebar />"}, {"at": "frontend/src/components/Sidebar/AppSidebar.tsx:17", "has": "path: \"/items\""}, {"at": "frontend/src/components/Sidebar/User.tsx:90", "has": "Log Out"}]` |  |  |  |  |  |  |
| Session | autenticazione |  | Frontend |  | The session in the frontend: login, sign-up and logout, current user, token given to the API client and return to the login on a 401 or 403 response. | frontend/src/hooks/useAuth.ts, frontend/src/main.tsx | `[{"at": "frontend/src/hooks/useAuth.ts:18", "has": "const useAuth"}, {"at": "frontend/src/main.tsx:19", "has": "localStorage.getItem(\"access_token\")"}]` |  |  |  |  |  |  |
| API client | altro |  | Frontend |  | The TypeScript client generated by @hey-api/openapi-ts from the OpenAPI schema of the backend: one class per group of routes, on axios. It stands between the pages and the routes. | frontend/src/client, frontend/openapi-ts.config.ts | `[{"at": "frontend/src/client/sdk.gen.ts:1", "has": "auto-generated by @hey-api/openapi-ts"}, {"at": "frontend/openapi-ts.config.ts:5", "has": "output: \"./src/client\""}]` |  |  |  |  |  |  |
| Access token | entità |  | Frontend | Browser | The JWT token of the user, kept in localStorage under the key access_token. | store:localStorage/access_token | `[{"at": "frontend/src/hooks/useAuth.ts:45", "has": "localStorage.setItem(\"access_token\""}, {"at": "backend/app/models.py:114", "has": "class Token"}]` |  |  |  |  |  |  |
| Theme | entità |  | Frontend | Browser | The chosen theme (light, dark or system), kept in localStorage under the key vite-ui-theme. | store:localStorage/vite-ui-theme | `[{"at": "frontend/src/main.tsx:49", "has": "storageKey=\"vite-ui-theme\""}, {"at": "frontend/src/components/theme-provider.tsx:96", "has": "localStorage.setItem(storageKey, theme)"}]` |  |  |  |  |  |  |
| End-to-end tests | altro |  | Frontend |  | The Playwright tests that drive the pages in Chromium, with their container and the helpers for the private API and for Mailpit. | frontend/tests, frontend/playwright.config.ts, frontend/Dockerfile.playwright | `[{"at": "frontend/playwright.config.ts:15", "has": "testDir: './tests'"}, {"at": "frontend/package.json:12", "has": "bunx playwright test"}]` |  |  |  |  |  |  |
| Database | database |  | Full Stack FastAPI Template | Postgres | The app database on PostgreSQL: the SQLModel models, the Alembic migrations, the connection and the operations on the users. | backend/app/models.py, backend/app/alembic, backend/alembic.ini, backend/app/core/db.py, backend/app/crud.py | `[{"at": "backend/app/core/db.py:7", "has": "create_engine(str(settings.DATABASE_URL)"}, {"at": "backend/app/alembic/env.py:25", "has": "target_metadata = SQLModel.metadata"}, {"at": "compose.yml:64", "has": "@db:5432/app"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | A user: email, name, password hash, active, superuser, creation date. | backend/app/models.py::User, store:postgres/user, store:react-query/currentUser, store:react-query/users | `[{"at": "backend/app/models.py:51", "has": "class User(UserBase, table=True)"}, {"at": "frontend/src/hooks/useAuth.ts:24", "has": "queryKey: [\"currentUser\"]"}]` |  |  |  |  |  |  |
| Item | entità |  | Database | Database | An item: title, description, owner, creation date; it is deleted with its owner. | backend/app/models.py::Item, store:postgres/item, store:react-query/items | `[{"at": "backend/app/models.py:87", "has": "class Item(ItemBase, table=True)"}, {"at": "backend/app/models.py:91", "has": "ondelete=\"CASCADE\""}]` |  |  |  |  |  |  |
| Email sources | altro |  | Full Stack FastAPI Template |  | The React Email package: the three templates written in React, with the Jinja placeholders, the local preview and the export to HTML. | packages/react-email | `[{"at": "packages/react-email/package.json:2", "has": "\"name\": \"emails\""}, {"at": "packages/react-email/emails/reset_password.tsx:17", "has": "{{ link }}"}]` |  |  |  |  |  |  |
| Scripts and workflows | altro |  | Full Stack FastAPI Template |  | The scripts of the project, the GitHub Actions workflows and the pre-commit hooks: client generation, tests, release, release notes. | scripts, .github, .pre-commit-config.yaml, hooks | `[{"at": "scripts/generate-client.sh:10", "has": "generate-client"}, {"at": ".github/workflows/test-backend.yml:34", "has": "scripts/tests-start.sh"}, {"at": ".pre-commit-config.yaml:64", "has": "bash ./scripts/generate-client.sh"}]` |  |  |  |  |  |  |
| Built frontend folder | filesystem | external |  |  | The folder backend/app/frontend, written by the Vite build and read by the backend to serve the app; it is not in the repository. |  | `[{"at": "frontend/vite.config.ts:10", "has": "outDir: \"../backend/app/frontend\""}, {"at": "backend/app/main.py:11", "has": "Path(__file__).parent / \"frontend\""}]` | frontend/vite.config.ts:10, backend/app/main.py:11, backend/Dockerfile:54 |  |  |  |  |  |
| Postgres | database | external |  | Docker Compose | The PostgreSQL 18 server, the db service of Compose with the volume app-db-data. |  | `[{"at": "compose.yml:21", "has": "image: postgres:18"}, {"at": "backend/pyproject.toml:15", "has": "psycopg[binary]"}]` | compose.yml, backend/pyproject.toml, backend/app/core/db.py |  | postgresql | provider | relational database of the application | SQL connection with psycopg through SQLModel, at the address of DATABASE_URL |
| Traefik | gateway | external |  | Docker Compose | The reverse proxy, the proxy service of Compose: receives the requests and sends them to the backend and to Adminer according to the labels of the services. |  | `[{"at": "compose.yml:4", "has": "image: traefik:v3.7"}, {"at": "compose.yml:84", "has": "traefik.http.routers.backend-http.rule"}]` | compose.yml, compose.override.yml, compose.deploy.yml |  | traefik | provider | reverse proxy and HTTPS termination in front of the backend and of Adminer | rules read from the Docker labels of the services |
| Adminer | servizio o API | external |  | Docker Compose | The web interface to look at and change the database, the adminer service of Compose. |  | `[{"at": "compose.yml:35", "has": "image: adminer"}, {"at": "compose.yml:44", "has": "adminer.${DOMAIN:-localhost}"}]` | compose.yml, compose.override.yml, compose.deploy.yml |  | adminer | provider | database administration from the browser | container beside the database, reached at the adminer subdomain |
| Mailpit | servizio o API | external |  | Docker Compose | The test SMTP server of the local environment: holds the emails and shows them on port 8025. |  | `[{"at": "compose.override.yml:72", "has": "image: axllent/mailpit"}, {"at": "compose.override.yml:67", "has": "SMTP_HOST: \"mailpit\""}]` | compose.override.yml, frontend/tests/utils/mailpit.ts |  | mailpit | provider | catching the emails in development and in the tests | SMTP from the backend on port 1025, HTTP API from the tests on port 8025 |
| SMTP server | servizio o API | external |  |  | The outgoing mail server named by SMTP_HOST: the project names no provider. |  | `[{"at": "backend/app/utils.py:56", "has": "message.send(to=email_to, smtp=smtp_options)"}, {"at": "backend/app/core/config.py:45", "has": "SMTP_HOST"}]` | backend/app/core/config.py, backend/app/utils.py, compose.yml |  |  | provider | sending the emails | mail protocol |
| Sentry | servizio o API | external |  |  | The service that collects the errors and the traces of the backend, when SENTRY_DSN is set and the environment is not development. |  | `[{"at": "backend/app/main.py:19", "has": "sentry_sdk.init(dsn=str(settings.SENTRY_DSN)"}, {"at": "backend/pyproject.toml:18", "has": "sentry-sdk[fastapi]"}]` | backend/app/main.py, backend/pyproject.toml, backend/app/core/config.py |  | sentry | provider | collecting the errors and the traces of the backend | SDK initialised at start with the DSN |
| Let's Encrypt | servizio o API | external |  |  | The authority that issues the HTTPS certificates to Traefik in the release with Docker Compose. |  | `[{"at": "compose.deploy.yml:28", "has": "certificatesresolvers.le.acme.tlschallenge=true"}, {"at": "compose.deploy.yml:57", "has": "tls.certresolver=le"}]` | compose.deploy.yml |  | lets-encrypt | provider | HTTPS certificates | ACME with the TLS challenge, done by Traefik |
| Docker Compose | altro | external |  |  | The tool that builds the image of the backend and starts and connects the containers: proxy, db, adminer, backend and, locally, mailpit and playwright. |  | `[{"at": "compose.yml:75", "has": "dockerfile: backend/Dockerfile"}, {"at": "scripts/test.sh:10", "has": "docker compose up -d"}]` | compose.yml, compose.override.yml, compose.deploy.yml, backend/Dockerfile |  | docker | provider | starting and connecting the containers locally, in the tests and in the release on one's own server | compose files read by the docker compose command |
| FastAPI Cloud | servizio o API | external |  |  | The platform on which the Deploy workflow publishes the application. |  | `[{"at": ".github/workflows/deploy.yml:51", "has": "uv run fastapi deploy"}, {"at": ".fastapicloudignore:2", "has": "!backend/app/frontend/"}]` | .github/workflows/deploy.yml, .fastapicloudignore |  | fastapi-cloud | provider | hosting of the application | fastapi deploy command from a workflow, with the token and the app id in the secrets of the repository |
| GitHub Actions | servizio o API | external |  |  | The service that runs the workflows of the repository: tests, checks, releases, release notes. |  | `[{"at": ".github/workflows/test-backend.yml:13", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/deploy.yml:9", "has": "workflow_dispatch"}]` | .github/workflows |  | github.actions | provider | continuous integration and release | workflows started by repository events or by hand |
| Smokeshow | servizio o API | external |  |  | The service that publishes the HTML coverage report of the backend tests. |  | `[{"at": ".github/workflows/smokeshow.yml:40", "has": "uv run smokeshow upload backend/htmlcov"}, {"at": "pyproject.toml:9", "has": "smokeshow"}]` | .github/workflows/smokeshow.yml, pyproject.toml |  |  | provider | publication of the coverage report | upload from a workflow with a key in the secrets of the repository |

## 4. Flows

### Login with email and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log In, Session, Login API, User, Authentication, Access token, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log In | submit of the form with the Log In button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Access token | the token saved in localStorage |
| value shown | Dashboard | the Dashboard opened; with wrong credentials an error notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log In | email and password | attiva | frontend/src/routes/login.tsx:74 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | Log In | Session | the credentials of the form | chiama | frontend/src/routes/login.tsx:67 | loginMutation.mutate(data) |
| 3 | Session | Login API | email and password as an OAuth2 form | chiama | frontend/src/hooks/useAuth.ts:42 | LoginService.loginAccessToken |
| 4 | User | Login API | the user looked up by email, with the password hash | legge | backend/app/api/routes/login.py:30 | crud.authenticate |
| 5 | Login API | Authentication | the id of the user and the expiry of the token | chiama | backend/app/api/routes/login.py:39 | security.create_access_token |
| 6 | Session | Access token | the JWT token received | scrive | frontend/src/hooks/useAuth.ts:45 | localStorage.setItem("access_token" |
| 7 | Session | Dashboard | the navigation to / | attiva | frontend/src/hooks/useAuth.ts:51 | navigate({ to: "/" }) |

### Registration of a new account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign Up, Session, Users API, User, Log In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign Up | submit of the form with the Sign Up button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | a new row in the user table |
| value shown | Log In | the login page; with an email already registered an error notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign Up | name, email, password and confirmation | attiva | frontend/src/routes/signup.tsx:86 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | Sign Up | Session | the data of the form without the confirmation | chiama | frontend/src/routes/signup.tsx:79 | signUpMutation.mutate(submitData) |
| 3 | Session | Users API | email, password and name | chiama | frontend/src/hooks/useAuth.ts:31 | UsersService.registerUser |
| 4 | User | Users API | the user with the same email, if any | legge | backend/app/api/routes/users.py:151 | crud.get_user_by_email |
| 5 | Users API | User | the new user with the hashed password | scrive | backend/app/api/routes/users.py:158 | crud.create_user |
| 6 | Session | Log In | the navigation to /login | attiva | frontend/src/hooks/useAuth.ts:33 | navigate({ to: "/login" }) |

### Password recovery

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Password Recovery, Login API, User, Authentication, Email sending, HTML email templates, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password Recovery | submit of the form with the Continue button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | SMTP server | the email with the link, only if the email is registered |
| value shown | Password Recovery | the notice Password recovery email sent successfully, the same in every case |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Password Recovery | the email of the account | attiva | frontend/src/routes/recover-password.tsx:84 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | Password Recovery | Login API | the email in the path | chiama | frontend/src/routes/recover-password.tsx:61 | LoginService.recoverPassword |
| 3 | User | Login API | the user with that email | legge | backend/app/api/routes/login.py:58 | crud.get_user_by_email |
| 4 | Login API | Authentication | the email to put in the reset token | chiama | backend/app/api/routes/login.py:63 | generate_password_reset_token |
| 5 | Login API | Email sending | recipient, subject and HTML body | chiama | backend/app/api/routes/login.py:67 | send_email( |
| 6 | HTML email templates | Email sending | the template reset_password.html | legge | backend/app/utils.py:75 | template_name="reset_password.html" |
| 7 | Email sending | SMTP server | the email with the reset link | trasferisce | backend/app/utils.py:56 | message.send(to=email_to, smtp=smtp_options) |

### Password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Email sending, Reset Password, Login API, Authentication, User, Log In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Reset Password | opening of the link /reset-password?token= received by email |
| controllo dell'interfaccia | Reset Password | submit of the form with the Reset Password button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the password changed |
| value shown | Log In | the login page after the notice Password updated successfully; with an invalid token an error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Email sending | Reset Password | the link with the token, written in the email | trasferisce | backend/app/utils.py:73 | /reset-password?token={token} |
| 2 | Visitor | Reset Password | the new password and the confirmation | attiva | frontend/src/routes/reset-password.tsx:103 | onSubmit={form.handleSubmit(onSubmit)} |
| 3 | Reset Password | Login API | the token and the new password | chiama | frontend/src/routes/reset-password.tsx:86 | LoginService.resetPassword |
| 4 | Login API | Authentication | the token to verify | chiama | backend/app/api/routes/login.py:82 | verify_password_reset_token |
| 5 | User | Login API | the user with the email of the token | legge | backend/app/api/routes/login.py:85 | crud.get_user_by_email |
| 6 | Login API | User | the new password hash | scrive | backend/app/api/routes/login.py:92 | crud.update_user |
| 7 | Reset Password | Log In | the navigation to /login | attiva | frontend/src/routes/reset-password.tsx:90 | navigate({ to: "/login" }) |

### Logout

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Sidebar, Session, Access token, Log In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sidebar | Log Out entry of the user menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Access token | the token removed from localStorage |
| value shown | Log In | the login page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Sidebar | the choice of Log Out in the user menu | attiva | frontend/src/components/Sidebar/User.tsx:88 | onClick={handleLogout} |
| 2 | Sidebar | Session | the logout request | chiama | frontend/src/components/Sidebar/User.tsx:55 | logout() |
| 3 | Session | Access token | the removal of the token | scrive | frontend/src/hooks/useAuth.ts:57 | localStorage.removeItem("access_token") |
| 4 | Session | Log In | the navigation to /login | attiva | frontend/src/hooks/useAuth.ts:58 | navigate({ to: "/login" }) |

### Token check on API requests

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Session, Access token, API client, Users API, Authentication, Settings, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Session | configuration of the client when the app starts |
| rotta | Users API | every route that declares CurrentUser or the superuser, for example GET /api/v1/users/me |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Authentication | the current user given to the route, or a 403, 404 or 400 error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session | API client | the base URL and the function that gives the token | usa | frontend/src/main.tsx:17 | client.setConfig |
| 2 | Access token | Session | the token for the Authorization header | legge | frontend/src/main.tsx:19 | localStorage.getItem("access_token") |
| 3 | API client | Users API | the request with the Bearer token | chiama | frontend/src/client/sdk.gen.ts:155 | url: '/api/v1/users/me' |
| 4 | Users API | Authentication | the token of the request | usa | backend/app/api/routes/users.py:125 | current_user: CurrentUser |
| 5 | Settings | Authentication | the SECRET_KEY the token is signed with | legge | backend/app/api/deps.py:33 | settings.SECRET_KEY |
| 6 | User | Authentication | the user with the id written in the token | legge | backend/app/api/deps.py:41 | session.get(User, token_data.sub) |

### Return to login on a 401 or 403 response

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Session, Access token, Log In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Session | a 401 or 403 response to a read or to a change (onError of QueryCache and MutationCache) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Access token | the token removed from localStorage |
| value shown | Log In | the login page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session | Access token | the removal of the token | scrive | frontend/src/main.tsx:27 | localStorage.removeItem("access_token") |
| 2 | Session | Log In | the page change to /login | attiva | frontend/src/main.tsx:28 | window.location.href = "/login" |

### Protection of the reserved pages

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Sidebar, Session, Access token, Log In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sidebar | opening of a page under /_layout (beforeLoad): /, /items, /admin, /settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Log In | the login page in place of the page asked for, when the token is missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sidebar | Session | the question whether a token is there | chiama | frontend/src/routes/_layout.tsx:15 | isLoggedIn() |
| 2 | Access token | Session | the presence of the token | legge | frontend/src/hooks/useAuth.ts:15 | localStorage.getItem("access_token") |
| 3 | Sidebar | Log In | the redirect to /login | attiva | frontend/src/routes/_layout.tsx:17 | to: "/login" |

### Current user data

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Dashboard, Session, Users API, Authentication |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Dashboard | opening of the page /; the same read serves the Sidebar, User Settings and Admin |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Dashboard | the greeting with the name or the email of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Dashboard | the opening of / | attiva | frontend/src/routes/_layout/index.tsx:5 | createFileRoute("/_layout/") |
| 2 | Dashboard | Session | the request for the current user | usa | frontend/src/routes/_layout/index.tsx:17 | useAuth() |
| 3 | Session | Users API | the read of /users/me | chiama | frontend/src/hooks/useAuth.ts:25 | UsersService.readUserMe |
| 4 | Users API | Authentication | the token of the request | usa | backend/app/api/routes/users.py:125 | current_user: CurrentUser |

### Minimum password length

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Database, Sign Up, Reset Password, User Settings, Admin, Log In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Database | the rule min_length=8 of the models UserCreate, UserRegister, UserUpdate, UpdatePassword and NewPassword |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Sign Up | the message Password must be at least 8 characters, written by hand in every form |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Sign Up | at least 8 characters | stessa informazione | backend/app/models.py:27 | min_length=8 |
| 2 | Database | Reset Password | at least 8 characters | stessa informazione | frontend/src/routes/reset-password.tsx:37 | .min(8 |
| 3 | Database | User Settings | at least 8 characters | stessa informazione | frontend/src/components/UserSettings/ChangePassword.tsx:29 | .min(8 |
| 4 | Database | Admin | at least 8 characters | stessa informazione | frontend/src/components/Admin/AddUser.tsx:41 | .min(8 |
| 5 | Database | Log In | at least 8 characters | stessa informazione | frontend/src/routes/login.tsx:30 | .min(8 |

### Item list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Sidebar, Items, Items API, Item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sidebar | Items entry of the menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Items | the table of the items, or the message You don't have any items yet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Sidebar | the choice of the Items entry | attiva | frontend/src/components/Sidebar/Main.tsx:48 | <RouterLink to={item.path} |
| 2 | Sidebar | Items | the navigation to /items | attiva | frontend/src/components/Sidebar/AppSidebar.tsx:17 | path: "/items" |
| 3 | Items | Items API | the request for the first 100 items | chiama | frontend/src/routes/_layout/items.tsx:15 | ItemsService.readItems |
| 4 | Item | Items API | the items of the user, or all of them for the superuser | legge | backend/app/api/routes/items.py:36 | select(Item) |

### Item creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Items, Items API, Item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Items | Add Item button, then Save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Item | a new row in the item table, with the owner_id of the user |
| value shown | Items | the notice Item created successfully and the table reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Items | title and description in the Add Item dialog | attiva | frontend/src/components/Items/AddItem.tsx:88 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | Items | Items API | title and description | chiama | frontend/src/components/Items/AddItem.tsx:56 | ItemsService.createItem |
| 3 | Items API | Item | the new item with its owner | scrive | backend/app/api/routes/items.py:69 | session.add(item) |

### Item update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Items, Items API, Item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Items | Edit Item entry of a row's menu, then Save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Item | title and description changed |
| value shown | Items | the notice Item updated successfully and the table reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Items | title and description in the Edit Item dialog | attiva | frontend/src/components/Items/EditItem.tsx:89 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | Items | Items API | the id of the item and the changed fields | chiama | frontend/src/components/Items/EditItem.tsx:62 | ItemsService.updateItem |
| 3 | Item | Items API | the item to change, with its owner | legge | backend/app/api/routes/items.py:86 | session.get(Item, id) |
| 4 | Items API | Item | the updated fields | scrive | backend/app/api/routes/items.py:93 | session.add(item) |

### Item deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Items, Items API, Item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Items | Delete Item entry of a row's menu, then Delete |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Item | the row deleted |
| value shown | Items | the notice The item was deleted successfully and the table reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Items | the confirmation in the Delete Item dialog | attiva | frontend/src/components/Items/DeleteItem.tsx:65 | onSubmit={handleSubmit(onSubmit)} |
| 2 | Items | Items API | the id of the item | chiama | frontend/src/components/Items/DeleteItem.tsx:34 | ItemsService.deleteItem |
| 3 | Item | Items API | the item to delete, with its owner | legge | backend/app/api/routes/items.py:106 | session.get(Item, id) |
| 4 | Items API | Item | the deletion of the row | scrive | backend/app/api/routes/items.py:111 | session.delete(item) |

### Theme choice

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Sidebar, Theme |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sidebar | Appearance menu; the same menu is in the login pages |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme | the theme saved in localStorage and applied to the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Sidebar | the choice of Light, Dark or System in the Appearance menu | attiva | frontend/src/components/Common/Appearance.tsx:47 | onClick={() => setTheme("light")} |
| 2 | Sidebar | Theme | the chosen theme | scrive | frontend/src/components/theme-provider.tsx:96 | localStorage.setItem(storageKey, theme) |
| 3 | Theme | Sidebar | the saved theme, at start | legge | frontend/src/components/theme-provider.tsx:38 | localStorage.getItem(storageKey) |

### Profile update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, User Settings, Users API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User Settings | Edit button, then Save, in the My profile tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | name and email changed |
| value shown | User Settings | the notice User updated successfully; with an email already in use an error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | User Settings | name and email in the My profile tab | attiva | frontend/src/components/UserSettings/UserInformation.tsx:88 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | User Settings | Users API | name and email | chiama | frontend/src/components/UserSettings/UserInformation.tsx:53 | UsersService.updateUserMe |
| 3 | User | Users API | another user with the same email, if any | legge | backend/app/api/routes/users.py:90 | crud.get_user_by_email |
| 4 | Users API | User | name and email updated | scrive | backend/app/api/routes/users.py:97 | session.add(current_user) |

### Password change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, User Settings, Users API, Authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User Settings | Update Password button in the Password tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the password changed |
| value shown | User Settings | the notice Password updated successfully; with a wrong current password, or one equal to the new, an error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | User Settings | current password, new password and confirmation in the Password tab | attiva | frontend/src/components/UserSettings/ChangePassword.tsx:73 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | User Settings | Users API | current and new password | chiama | frontend/src/components/UserSettings/ChangePassword.tsx:56 | UsersService.updatePasswordMe |
| 3 | Users API | Authentication | the current password to compare with the hash and the new one to hash | chiama | backend/app/api/routes/users.py:110 | verify_password(body.current_password |
| 4 | Users API | User | the new password hash | scrive | backend/app/api/routes/users.py:119 | session.add(current_user) |

### Deletion of one's own account

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, User Settings, Users API, User, Session, Access token, Log In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User Settings | Delete Account button in the Danger zone tab, then Delete |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the user deleted; to a superuser the API answers 403 |
| value shown | Log In | the login page after the notice Your account has been successfully deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | User Settings | the confirmation in the Confirmation Required dialog | attiva | frontend/src/components/UserSettings/DeleteConfirmation.tsx:51 | onSubmit={handleSubmit(onSubmit)} |
| 2 | User Settings | Users API | the request to delete one's own user | chiama | frontend/src/components/UserSettings/DeleteConfirmation.tsx:28 | UsersService.deleteUserMe |
| 3 | Users API | User | the deletion of the user; their items go with them in the database | scrive | backend/app/api/routes/users.py:141 | session.delete(current_user) |
| 4 | User Settings | Session | the logout request | chiama | frontend/src/components/UserSettings/DeleteConfirmation.tsx:31 | logout() |
| 5 | Session | Access token | the removal of the token | scrive | frontend/src/hooks/useAuth.ts:57 | localStorage.removeItem("access_token") |
| 6 | Session | Log In | the navigation to /login | attiva | frontend/src/hooks/useAuth.ts:58 | navigate({ to: "/login" }) |

### User list

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Superuser, Sidebar, Admin, Users API, Authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sidebar | Admin entry of the menu, shown only to the superuser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Admin | the table of the users; someone who is not a superuser goes back to the Dashboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Superuser | Sidebar | the choice of the Admin entry | attiva | frontend/src/components/Sidebar/Main.tsx:48 | <RouterLink to={item.path} |
| 2 | Sidebar | Admin | the navigation to /admin | attiva | frontend/src/components/Sidebar/AppSidebar.tsx:24 | path: "/admin" |
| 3 | Admin | Users API | the read of the current user, to know whether they are a superuser | chiama | frontend/src/routes/_layout/admin.tsx:23 | UsersService.readUserMe |
| 4 | Admin | Users API | the request for the first 100 users | chiama | frontend/src/routes/_layout/admin.tsx:15 | UsersService.readUsers |
| 5 | Users API | Authentication | the check that the caller is a superuser | usa | backend/app/api/routes/users.py:34 | get_current_active_superuser |
| 6 | User | Users API | the users, newest first, and their count | legge | backend/app/api/routes/users.py:46 | select(User) |

### User creation from the Admin page

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Superuser, Admin, Users API, User, Email sending, HTML email templates, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin | Add User button, then Save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | a new row in the user table |
| event emitted | SMTP server | the New account email, only when the emails are configured |
| value shown | Admin | the notice User created successfully and the table reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Superuser | Admin | email, name, password and roles in the Add User dialog | attiva | frontend/src/components/Admin/AddUser.tsx:107 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | Admin | Users API | the data of the new user | chiama | frontend/src/components/Admin/AddUser.tsx:75 | UsersService.createUser |
| 3 | User | Users API | the user with the same email, if any | legge | backend/app/api/routes/users.py:61 | crud.get_user_by_email |
| 4 | Users API | User | the new user with the hashed password | scrive | backend/app/api/routes/users.py:68 | crud.create_user |
| 5 | Users API | Email sending | email, user name and password of the new account | chiama | backend/app/api/routes/users.py:73 | send_email( |
| 6 | HTML email templates | Email sending | the template new_account.html | legge | backend/app/utils.py:93 | template_name="new_account.html" |
| 7 | Email sending | SMTP server | the welcome email with the credentials | trasferisce | backend/app/utils.py:56 | message.send(to=email_to, smtp=smtp_options) |

### User update

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Superuser, Admin, Users API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin | Edit User entry of a row's menu, then Save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the data of the user changed |
| value shown | Admin | the notice User updated successfully and the table reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Superuser | Admin | the changed fields in the Edit User dialog | attiva | frontend/src/components/Admin/EditUser.tsx:110 | onSubmit={form.handleSubmit(onSubmit)} |
| 2 | Admin | Users API | the id of the user and the changed fields | chiama | frontend/src/components/Admin/EditUser.tsx:78 | UsersService.updateUser |
| 3 | User | Users API | the user to change | legge | backend/app/api/routes/users.py:197 | session.get(User, user_id) |
| 4 | Users API | User | the updated fields and, if given, the new hashed password | scrive | backend/app/api/routes/users.py:210 | crud.update_user |

### User deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Superuser, Admin, Users API, User, Item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin | Delete User entry of a row's menu, then Delete |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the user deleted |
| state change | Item | their items deleted |
| value shown | Admin | the notice The user was deleted successfully and the table reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Superuser | Admin | the confirmation in the Delete User dialog | attiva | frontend/src/components/Admin/DeleteUser.tsx:65 | onSubmit={handleSubmit(onSubmit)} |
| 2 | Admin | Users API | the id of the user | chiama | frontend/src/components/Admin/DeleteUser.tsx:34 | UsersService.deleteUser |
| 3 | User | Users API | the user to delete | legge | backend/app/api/routes/users.py:221 | session.get(User, user_id) |
| 4 | Users API | Item | the deletion of the items of the user | scrive | backend/app/api/routes/users.py:228 | delete(Item) |
| 5 | Users API | User | the deletion of the user | scrive | backend/app/api/routes/users.py:230 | session.delete(user) |

### Database inspection with Adminer

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Developer, Traefik, Adminer, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Traefik | HTTP request to adminer.<domain>; locally also port 8080 of Adminer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Postgres | tables and rows of the database shown and changed by Adminer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Traefik | the request to the adminer subdomain | usa | compose.yml:44 | adminer.${DOMAIN:-localhost} |
| 2 | Traefik | Adminer | the request routed to port 8080 | trasferisce | compose.yml:47 | traefik.http.services.adminer.loadbalancer.server.port=8080 |
| 3 | Adminer | Postgres | the queries written in the browser | usa | compose.yml:37 | - db |

### Test email

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Superuser, Utils API, Authentication, Email sending, HTML email templates, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Utils API | POST /api/v1/utils/test-email/; no page of the frontend calls it |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | SMTP server | the Test email message to the given address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Superuser | Utils API | the address to send the test to | chiama | backend/app/api/routes/utils.py:12 | "/test-email/" |
| 2 | Utils API | Authentication | the check that the caller is a superuser | usa | backend/app/api/routes/utils.py:13 | get_current_active_superuser |
| 3 | Utils API | Email sending | recipient, subject and HTML body | chiama | backend/app/api/routes/utils.py:21 | send_email( |
| 4 | HTML email templates | Email sending | the template test_email.html | legge | backend/app/utils.py:64 | template_name="test_email.html" |
| 5 | Email sending | SMTP server | the test email | trasferisce | backend/app/utils.py:56 | message.send(to=email_to, smtp=smtp_options) |

### Preview of the recovery email

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Superuser, Login API, Authentication, User, Email sending, HTML email templates |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Login API | POST /api/v1/password-recovery-html-content/{email}; no page of the frontend calls it |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Login API | the HTML of the recovery email, without sending it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Superuser | Login API | the email of the user | chiama | backend/app/api/routes/login.py:101 | /password-recovery-html-content/{email} |
| 2 | Login API | Authentication | the check that the caller is a superuser | usa | backend/app/api/routes/login.py:102 | get_current_active_superuser |
| 3 | User | Login API | the user with that email | legge | backend/app/api/routes/login.py:109 | crud.get_user_by_email |
| 4 | Login API | Authentication | the email to put in the reset token | chiama | backend/app/api/routes/login.py:116 | generate_password_reset_token |
| 5 | Login API | Email sending | email and token to build the body | chiama | backend/app/api/routes/login.py:117 | generate_reset_password_email |
| 6 | HTML email templates | Email sending | the template reset_password.html | legge | backend/app/utils.py:75 | template_name="reset_password.html" |

### Emails caught by Mailpit in development

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Email sending, Mailpit, Developer, End-to-end tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Email sending | backend started with compose.override.yml, which points SMTP_HOST at mailpit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Mailpit | the emails held, read by the developer and by the tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Email sending | Mailpit | every email, to the host SMTP_HOST that the local stack points at mailpit, port 1025 without TLS | trasferisce | backend/app/utils.py:47 | "host": settings.SMTP_HOST |
| 2 | Developer | Mailpit | the reading of the emails from the web interface | usa | compose.override.yml:74 | 8025:8025 |
| 3 | Mailpit | End-to-end tests | the search for the email and its HTML | legge | frontend/tests/utils/mailpit.ts:20 | /api/v1/search |

### Error reporting to Sentry

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Application entry point, Settings, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application entry point | import of app.main with SENTRY_DSN set and an environment other than development |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | Sentry | errors and traces of the backend |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Application entry point | SENTRY_DSN and FASTAPI_ENV | legge | backend/app/main.py:18 | settings.SENTRY_DSN and settings.FASTAPI_ENV != "development" |
| 2 | Application entry point | Sentry | errors and traces of the requests | trasferisce | backend/app/main.py:19 | sentry_sdk.init |

### Frontend pages served by the backend

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Application entry point, Built frontend folder, Frontend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Application entry point | GET / and every path outside /api/v1 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Frontend | the app loaded from the same origin as the API |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Application entry point | the request for / and for the files of the app | chiama | backend/app/main.py:36 | app.frontend("/", directory=FRONTEND_DIR) |
| 2 | Built frontend folder | Application entry point | index.html and the built files | legge | backend/app/main.py:11 | Path(__file__).parent / "frontend" |
| 3 | Browser | Frontend | the start of the React app in the page | attiva | frontend/index.html:12 | ./src/main.tsx |

### Database preparation before the start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Database preparation, Database, Settings, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database preparation | bash scripts/prestart.sh, in a container of the backend or with uv run, before starting or testing the application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | the schema updated |
| state change | User | the first superuser created, if it was missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database preparation | Database | the Alembic migrations up to the last one | scrive | backend/scripts/prestart.sh:7 | alembic upgrade head |
| 2 | Settings | Database preparation | email and password of the first superuser | legge | backend/app/core/db.py:29 | settings.FIRST_SUPERUSER |
| 3 | User | Database preparation | the superuser with that email, if any | legge | backend/app/core/db.py:25 | select(User).where(User.email == settings.FIRST_SUPERUSER) |
| 4 | Database preparation | User | the first superuser | scrive | backend/app/core/db.py:33 | crud.create_user |

### Container health checks

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Docker Compose, Utils API, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Utils API | healthcheck of the backend service every 10 seconds |
| orario | Postgres | healthcheck of the db service every 10 seconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Compose | the health state of the two containers; the backend starts only with a healthy db |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker Compose | Utils API | a GET request with curl | chiama | compose.yml:68 | http://localhost:8000/api/v1/utils/health-check/ |
| 2 | Docker Compose | Postgres | the pg_isready command | chiama | compose.yml:23 | pg_isready -U postgres -d app |

### Request routing with Traefik

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, hardware |
| nodes | Browser, Traefik, Backend, Adminer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Traefik | every HTTP request to the host of the domain or to the adminer subdomain |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Backend | the request arrived at the backend |
| value returned | Adminer | the request arrived at Adminer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Traefik | the HTTP requests on port 80 | trasferisce | compose.yml:14 | --entrypoints.http.address=:80 |
| 2 | Traefik | Backend | the requests for the domain, to port 8000 | trasferisce | compose.yml:84 | traefik.http.routers.backend-http.rule=Host(`${DOMAIN:-localhost}`) |
| 3 | Traefik | Adminer | the requests for the adminer subdomain | trasferisce | compose.yml:44 | traefik.http.routers.adminer-http.rule |

### HTTPS certificates from Let's Encrypt

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Traefik, Let's Encrypt |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Traefik | start of the proxy with compose.deploy.yml, where the https routers use the resolver le |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Traefik | the certificates saved in the volume traefik-certificates and HTTP redirected to HTTPS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Traefik | Let's Encrypt | the request for the certificates of the domain and of adminer, with the TLS challenge | chiama | compose.deploy.yml:28 | --certificatesresolvers.le.acme.tlschallenge=true |

### Local environment start

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Developer, Docker Compose, Backend, Postgres, Mailpit, Traefik, Adminer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Docker Compose | docker compose watch, or docker compose up, with compose.yml and compose.override.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backend | the backend listening on port 8000, reloading when the code changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Docker Compose | the start command with synchronisation of the sources | attiva | compose.override.yml:47 | watch: |
| 2 | Docker Compose | Postgres | the start of the database, awaited healthy | attiva | compose.yml:53 | condition: service_healthy |
| 3 | Docker Compose | Backend | the fastapi dev command with FASTAPI_ENV development | attiva | compose.override.yml:43 | - dev |
| 4 | Docker Compose | Mailpit | the start of the test mail server | attiva | compose.override.yml:72 | image: axllent/mailpit |
| 5 | Docker Compose | Traefik | the start of the proxy with its interface on port 8090 | attiva | compose.override.yml:7 | 8090:8080 |
| 6 | Docker Compose | Adminer | the start of the database web interface on port 8080 | attiva | compose.override.yml:32 | 8080:8080 |

### API client generation

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Developer, Scripts and workflows, Application entry point, API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Scripts and workflows | bash ./scripts/generate-client.sh, also as the pre-commit hook generate-frontend-sdk |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API client | the files of frontend/src/client regenerated and formatted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Scripts and workflows | a commit that touches the backend, or the command by hand | attiva | .pre-commit-config.yaml:64 | bash ./scripts/generate-client.sh |
| 2 | Scripts and workflows | Application entry point | the request for the OpenAPI schema, with FASTAPI_ENV development | chiama | scripts/generate-client.sh:7 | app.main.app.openapi() |
| 3 | Scripts and workflows | API client | the code generated from frontend/openapi.json | scrive | scripts/generate-client.sh:10 | bun run --filter frontend generate-client |

### API contract in several places

| field | value |
| --- | --- |
| area | development and release |
| types | dati |
| nodes | Login API, Users API, Items API, Utils API, Private development API, Database, API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Users API | a route or a model of the backend changed: the copy in the client is updated only by regenerating it |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API client | paths and types copied into the generated code, kept in the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Login API | API client | method and path of the login routes | stessa informazione | frontend/src/client/sdk.gen.ts:31 | url: '/api/v1/login/access-token' |
| 2 | Users API | API client | method and path of the user routes | stessa informazione | frontend/src/client/sdk.gen.ts:204 | url: '/api/v1/users/signup' |
| 3 | Items API | API client | method and path of the item routes | stessa informazione | frontend/src/client/sdk.gen.ts:297 | url: '/api/v1/items/' |
| 4 | Utils API | API client | method and path of the utility routes | stessa informazione | frontend/src/client/sdk.gen.ts:281 | url: '/api/v1/utils/health-check/' |
| 5 | Private development API | API client | method and path of the private development route | stessa informazione | frontend/src/client/sdk.gen.ts:376 | url: '/api/v1/private/users/' |
| 6 | Database | API client | the fields of UserPublic, ItemPublic and of the other models | stessa informazione | frontend/src/client/types.gen.ts:218 | export type UserPublic |

### Backend image build

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Docker Compose, Backend, Frontend, Built frontend folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Docker Compose | docker compose build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backend | the image backend:latest with the built frontend inside |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker Compose | Backend | the build of the image from the Dockerfile of the backend | attiva | compose.yml:75 | dockerfile: backend/Dockerfile |
| 2 | Backend | Frontend | the build of the frontend in a Bun stage | usa | backend/Dockerfile:16 | RUN bun run build |
| 3 | Frontend | Built frontend folder | the files built by Vite | scrive | frontend/vite.config.ts:10 | outDir: "../backend/app/frontend" |
| 4 | Built frontend folder | Backend | the copy of the folder into the final image | legge | backend/Dockerfile:54 | COPY --from=frontend-build /app/backend/app/frontend |

### Email template export

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Developer, Email sources, HTML email templates |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Email sources | bun run email:export |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | HTML email templates | the HTML files rewritten, to be kept in the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Email sources | the export command | attiva | packages/react-email/package.json:9 | "export": |
| 2 | Email sources | HTML email templates | the three templates rendered to HTML with the Jinja placeholders | scrive | packages/react-email/package.json:9 | email export --outDir ../../backend/app/email-templates |

### Backend tests in CI

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | GitHub Actions, Scripts and workflows, Docker Compose, Database preparation, Backend tests, Application entry point, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Scripts and workflows | workflow Test Backend: push to master or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Backend tests | the outcome of the tests and the coverage report in backend/htmlcov, which must be at least 90% |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Scripts and workflows | a push to master or a pull request | attiva | .github/workflows/test-backend.yml:7 | pull_request |
| 2 | Scripts and workflows | Docker Compose | the start of db and mailpit | chiama | .github/workflows/test-backend.yml:29 | docker compose up -d --wait db mailpit |
| 3 | Scripts and workflows | Database preparation | the start of the script | chiama | .github/workflows/test-backend.yml:31 | uv run bash scripts/prestart.sh |
| 4 | Scripts and workflows | Backend tests | the start of the tests with the title of the coverage | chiama | .github/workflows/test-backend.yml:34 | uv run bash scripts/tests-start.sh |
| 5 | Backend tests | Application entry point | the requests to the routes, with TestClient | chiama | backend/tests/conftest.py:29 | TestClient(app) |
| 6 | Backend tests | Database | the test data, removed at the end | scrive | backend/tests/conftest.py:20 | delete(Item) |

### Coverage publication on Smokeshow

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | GitHub Actions, Scripts and workflows, Smokeshow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Scripts and workflows | workflow Smokeshow: completion of the workflow Test Backend |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | Smokeshow | the report published and the coverage status on the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Scripts and workflows | the end of the workflow Test Backend | attiva | .github/workflows/smokeshow.yml:5 | workflows: [Test Backend] |
| 2 | Scripts and workflows | Smokeshow | the HTML coverage report | trasferisce | .github/workflows/smokeshow.yml:40 | uv run smokeshow upload backend/htmlcov |

### End-to-end tests in CI

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | GitHub Actions, Scripts and workflows, Docker Compose, End-to-end tests, Log In, Private development API, User, Mailpit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Scripts and workflows | workflow Playwright Tests: push to master, pull request that touches backend, frontend or the compose files, or start by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | End-to-end tests | the outcome of the tests and the blob reports, merged into one HTML report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Scripts and workflows | a push to master, a pull request or a start by hand | attiva | .github/workflows/playwright.yml:7 | pull_request |
| 2 | Scripts and workflows | Docker Compose | the start of the playwright container, in four shards | chiama | .github/workflows/playwright.yml:81 | docker compose run --rm playwright bunx playwright test |
| 3 | Docker Compose | End-to-end tests | the container built from Dockerfile.playwright, with backend and mailpit | attiva | compose.override.yml:80 | dockerfile: frontend/Dockerfile.playwright |
| 4 | End-to-end tests | Log In | the login of the superuser, saved for the other tests | usa | frontend/tests/auth.setup.ts:7 | page.goto("/login") |
| 5 | End-to-end tests | Private development API | the test users to create | chiama | frontend/tests/utils/privateApi.ts:17 | PrivateService.createUser |
| 6 | Private development API | User | the test user | scrive | backend/app/api/routes/private.py:35 | session.add(user) |
| 7 | Mailpit | End-to-end tests | the search for the recovery email | legge | frontend/tests/utils/mailpit.ts:20 | /api/v1/search |

### Docker Compose check in CI

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | GitHub Actions, Scripts and workflows, Docker Compose, Utils API, Application entry point |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Scripts and workflows | workflow Test Docker Compose: push to master or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Scripts and workflows | the outcome: backend and frontend answer in the built stack |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Scripts and workflows | a push to master or a pull request | attiva | .github/workflows/test-docker-compose.yml:7 | pull_request |
| 2 | Scripts and workflows | Docker Compose | the build and the start of backend and adminer | chiama | .github/workflows/test-docker-compose.yml:24 | docker compose up -d --wait backend adminer |
| 3 | Scripts and workflows | Utils API | a request to the health check | chiama | .github/workflows/test-docker-compose.yml:26 | curl http://localhost:8000/api/v1/utils/health-check |
| 4 | Scripts and workflows | Application entry point | a request to the home page | chiama | .github/workflows/test-docker-compose.yml:28 | curl http://localhost:8000 |

### Pre-commit checks in CI

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | GitHub Actions, Scripts and workflows, Frontend, Backend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Scripts and workflows | workflow pre-commit: pull request; the same hooks run locally at every commit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Scripts and workflows | the outcome of the hooks and, if files change, a formatting commit on the pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Scripts and workflows | a pull request | attiva | .github/workflows/pre-commit.yml:4 | pull_request |
| 2 | Scripts and workflows | Frontend | the Biome check on the files of the frontend | chiama | .pre-commit-config.yaml:29 | entry: npm run lint |
| 3 | Scripts and workflows | Backend | the Ruff, mypy and ty checks on the backend | chiama | .pre-commit-config.yaml:50 | entry: uv run mypy backend/app |

### Release to FastAPI Cloud

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | GitHub Actions, Scripts and workflows, Frontend, Database preparation, FastAPI Cloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Scripts and workflows | workflow Deploy: push to master or start by hand, not in the repository of the template |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | FastAPI Cloud | the new version published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Scripts and workflows | a push to master or a start by hand | attiva | .github/workflows/deploy.yml:9 | workflow_dispatch |
| 2 | Scripts and workflows | Frontend | the build with an empty VITE_API_URL | chiama | .github/workflows/deploy.yml:33 | bun run --filter frontend build |
| 3 | Scripts and workflows | Database preparation | the start of the script on the production database | chiama | .github/workflows/deploy.yml:42 | uv run bash scripts/prestart.sh |
| 4 | Scripts and workflows | FastAPI Cloud | the application with the built frontend | trasferisce | .github/workflows/deploy.yml:51 | uv run fastapi deploy |

### Release with Docker Compose

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Developer, GitHub Actions, Scripts and workflows, Docker Compose, Database preparation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | workflow Deploy with Docker Compose, started by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Compose | proxy, db, adminer and backend started on the server, with automatic restart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub Actions | the start of the workflow by hand | attiva | .github/workflows/deploy-docker-compose.yml:4 | workflow_dispatch |
| 2 | GitHub Actions | Scripts and workflows | the run on a self-hosted runner | attiva | .github/workflows/deploy-docker-compose.yml:17 | runs-on: self-hosted |
| 3 | Scripts and workflows | Docker Compose | the build of the images with compose.deploy.yml | chiama | .github/workflows/deploy-docker-compose.yml:37 | docker compose -f compose.yml -f compose.deploy.yml build |
| 4 | Scripts and workflows | Database preparation | the start of the script in a container of the backend | chiama | .github/workflows/deploy-docker-compose.yml:39 | run --rm backend bash scripts/prestart.sh |
| 5 | Scripts and workflows | Docker Compose | the start of the services | chiama | .github/workflows/deploy-docker-compose.yml:41 | docker compose -f compose.yml -f compose.deploy.yml up -d |

### Release preparation

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Developer, GitHub Actions, Scripts and workflows |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | workflow Prepare Release, started by hand |
| evento del repository | Scripts and workflows | workflow Create Draft Release: a merged pull request with the release label |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Scripts and workflows | release-notes.md updated in a pull request, then a draft release with the notes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub Actions | the kind of bump and the date | attiva | .github/workflows/prepare-release.yml:4 | workflow_dispatch |
| 2 | GitHub Actions | Scripts and workflows | the version bump in the release notes | attiva | .github/workflows/prepare-release.yml:48 | scripts/prepare_release.py prepare |
| 3 | GitHub Actions | Scripts and workflows | the closing of the release pull request | attiva | .github/workflows/create-draft-release.yml:40 | scripts/prepare_release.py release-notes |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |
| development and release | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | frontend | frontend/package.json |
| npm-package | packages/react-email | packages/react-email/package.json |
| python-project | . | pyproject.toml |
| python-project | backend | backend/pyproject.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | workspace_members | languages | toolchains | technologies | start | test | lint | note | source_roots | generated | build | generate | export | label | packages | entrypoint | start_dev | prestart | migrations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fastapi-full-stack-template | . | bun | package.json | bun.lock | frontend, packages/react-email |  | `[{"tool": "bun", "version": "1.3.12", "declared_in": ".github/workflows/playwright.yml:59"}, {"tool": "bun", "version": "1", "declared_in": "backend/Dockerfile:1"}]` | bun | `{"command": "bun run --filter frontend dev", "declared_in": "package.json:9", "port": null}` | `{"command": "bun run --filter frontend test", "declared_in": "package.json:11"}` | `{"command": "bun run --filter frontend lint", "declared_in": "package.json:10"}` | the root of the Bun workspace: it holds no source, its scripts only forward to frontend and emails |  |  |  |  |  |  |  |  |  |  |  |
| frontend | frontend | bun | frontend/package.json | bun.lock |  | typescript, tsx, markup, css | `[{"tool": "bun", "version": "1.3.12", "declared_in": ".github/workflows/playwright.yml:59"}, {"tool": "bun", "version": "1", "declared_in": "backend/Dockerfile:1"}, {"tool": "playwright", "version": "v1.64.1-noble", "declared_in": "frontend/Dockerfile.playwright:1"}]` | react, vite, typescript, tanstack-router, tanstack-query, tanstack-table, tailwindcss, radix-ui, shadcn, react-hook-form, zod, axios, hey-api-openapi-ts, playwright, biome, bun, sonner, lucide-react, dotenv, docker | `{"command": "vite", "declared_in": "frontend/package.json:7", "port": 5173, "port_in": "frontend/playwright.config.ts:4"}` | `{"command": "bunx playwright test", "declared_in": "frontend/package.json:12", "needs": "the back end with FASTAPI_ENV=development, its database prepared, Mailpit, and FIRST_SUPERUSER and FIRST_SUPERUSER_PASSWORD in the environment"}` | `{"command": "biome check --write --unsafe --no-errors-on-unmatched --files-ignore-unknown=true ./", "declared_in": "frontend/package.json:9"}` |  | frontend/src, frontend/tests | frontend/src/client, frontend/src/routeTree.gen.ts | `{"command": "tsc -p tsconfig.build.json && vite build", "declared_in": "frontend/package.json:8", "out_dir": "backend/app/frontend", "out_dir_in": "frontend/vite.config.ts:10"}` | `{"command": "openapi-ts", "declared_in": "frontend/package.json:11", "input": "frontend/openapi.json (git-ignored)", "output": "frontend/src/client"}` |  |  |  |  |  |  |  |
| emails | packages/react-email | bun | packages/react-email/package.json | bun.lock |  | tsx | `[{"tool": "bun", "version": "1.3.12", "declared_in": ".github/workflows/playwright.yml:59"}]` | react-email, react, typescript, biome, bun | `{"command": "email dev --port 3333", "declared_in": "packages/react-email/package.json:7", "port": 3333}` |  | `{"command": "biome check --write --unsafe --no-errors-on-unmatched --files-ignore-unknown=true ./", "declared_in": "packages/react-email/package.json:8"}` |  | packages/react-email/emails, packages/react-email/ui |  | `{"command": "email build", "declared_in": "packages/react-email/package.json:6"}` |  | `{"command": "email export --outDir ../../backend/app/email-templates", "declared_in": "packages/react-email/package.json:9", "out_dir": "backend/app/email-templates"}` |  |  |  |  |  |  |
|  | . | uv | pyproject.toml | uv.lock | backend | python, shell | `[{"tool": "python", "version": "3.14", "declared_in": ".python-version:1"}, {"tool": "uv", "version": "latest-known", "declared_in": ".github/workflows/pre-commit.yml:51"}]` | uv, typer, prek, zizmor, smokeshow, typos |  |  | `{"command": "uv run prek run --from-ref origin/${GITHUB_BASE_REF} --to-ref HEAD --show-diff-on-failure", "declared_in": ".github/workflows/pre-commit.yml:62"}` |  | scripts |  |  |  |  | root of the uv workspace (no [project] table, so no name) |  |  |  |  |  |
| app | backend | uv | backend/pyproject.toml | uv.lock |  | python, shell, markup, mako | `[{"tool": "python", "version": ">=3.14,<4.0", "declared_in": "backend/pyproject.toml:5"}, {"tool": "python", "version": "py314", "declared_in": "backend/pyproject.toml:41"}, {"tool": "python", "version": "3.14", "declared_in": ".python-version:1"}, {"tool": "python", "version": "3.14", "declared_in": "backend/Dockerfile:19"}, {"tool": "uv", "version": "0.9.26", "declared_in": "backend/Dockerfile:25"}, {"tool": "bun", "version": "1", "declared_in": "backend/Dockerfile:1"}]` | fastapi, starlette, uvicorn, sqlmodel, sqlalchemy, pydantic, pydantic-settings, python-multipart, email-validator, alembic, psycopg, pyjwt, pwdlib, jinja, emails, sentry-sdk, httpx, pytest, coverage, ruff, mypy, ty, hatchling, uv, docker | `{"command": "fastapi run --workers 4", "declared_in": "backend/Dockerfile:65", "port": 8000, "port_in": "compose.yml:81"}` | `{"command": "bash scripts/tests-start.sh", "declared_in": "backend/scripts/tests-start.sh:5", "runs": "FASTAPI_ENV=development coverage run -m pytest tests/", "runs_in": "backend/scripts/test.sh:6", "needs": "PostgreSQL reachable at DATABASE_URL with the migrations applied (scripts/prestart.sh)"}` | `{"command": "bash scripts/lint.sh", "declared_in": "backend/scripts/lint.sh:6"}` |  | backend | backend/app/email-templates |  |  |  |  | app | `{"value": "app.main:app", "declared_in": "backend/pyproject.toml:82"}` | `{"command": "fastapi dev --host 0.0.0.0", "declared_in": "compose.override.yml:42", "port": 8000, "port_in": "compose.override.yml:36"}` | `{"command": "bash scripts/prestart.sh", "declared_in": "backend/scripts/prestart.sh:7"}` | `{"tool": "alembic", "script_location": "backend/app/alembic", "declared_in": "backend/alembic.ini:5"}` |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| bun workspace member | fastapi-full-stack-template | frontend |  | package.json:5 |  |
| bun workspace member | fastapi-full-stack-template | emails |  | package.json:6 | the glob packages/* |
| uv workspace member | . | app |  | pyproject.toml:13 |  |
| http | frontend | app | compose.override.yml:91, backend/Dockerfile:14, .github/workflows/deploy.yml:36 | frontend/src/main.tsx:18 | VITE_API_URL as the base URL of the generated client; empty means the same origin as the page |
| generated client | frontend | app | frontend/openapi-ts.config.ts:4, frontend/package.json:11, .pre-commit-config.yaml:64 | scripts/generate-client.sh:7 | the OpenAPI schema of app.main.app, written to frontend/openapi.json and turned into frontend/src/client by openapi-ts |
| static files | app | frontend | frontend/vite.config.ts:10, backend/Dockerfile:54, .fastapicloudignore:2 | backend/app/main.py:36 | the Vite build of the front end, written into backend/app/frontend and served by FastAPI at / |
| image build | app | frontend | compose.yml:75 | backend/Dockerfile:16 | the first stage of the back end's Dockerfile installs and builds the front end with Bun |
| generated files | app | emails | packages/react-email/package.json:9 | backend/app/utils.py:27 | the HTML exported by React Email into backend/app/email-templates, rendered by the back end with Jinja2 |
| link in an e-mail | app | frontend | backend/app/core/config.py:26, compose.deploy.yml:50 | backend/app/utils.py:73 | FRONTEND_HOST + /reset-password?token=, a page of the front end |
| shared configuration | emails | frontend |  | packages/react-email/biome.json:2 | extends ../../frontend/biome.json |
| test helper | frontend | app | backend/app/api/main.py:13, compose.override.yml:66 | frontend/tests/utils/privateApi.ts:17 | the Playwright tests create users through the private route, which exists only with FASTAPI_ENV=development |

## 8. External services and projects

| name | type | declared_in | registry | version | used_by | note |
| --- | --- | --- | --- | --- | --- | --- |
|  | database | compose.yml:21, backend/pyproject.toml:15, backend/app/core/config.py:31 | postgresql | 18 | backend/app/core/db.py:7, backend/app/api/deps.py::get_db, backend/app/alembic/env.py::run_migrations_online, backend/app/initial_data.py::init, backend/tests/conftest.py::db |  |
|  | gateway | compose.yml:4, compose.override.yml:4, compose.deploy.yml:3 | traefik | v3.7 |  |  |
|  | servizio o API | compose.yml:35, compose.override.yml:30, compose.deploy.yml:37 | adminer |  |  |  |
|  | servizio o API | compose.override.yml:72 | mailpit |  | frontend/tests/utils/mailpit.ts::waitForEmailHtml, compose.override.yml:67 |  |
| SMTP server | servizio o API | backend/app/core/config.py:45, compose.yml:60, backend/pyproject.toml:11 |  |  | backend/app/utils.py::send_email |  |
|  | servizio o API | backend/pyproject.toml:18, backend/app/core/config.py:30, compose.yml:65 | sentry |  | backend/app/main.py:19 |  |
|  | servizio o API | compose.deploy.yml:28 | lets-encrypt |  |  |  |
|  | altro | compose.yml, compose.override.yml, compose.deploy.yml, backend/Dockerfile, frontend/Dockerfile.playwright | docker |  |  |  |
|  | servizio o API | .github/workflows/deploy.yml:51, .fastapicloudignore | fastapi-cloud |  |  |  |
|  | servizio o API | .github/workflows | github.actions |  |  |  |
| Smokeshow | servizio o API | .github/workflows/smokeshow.yml:40, pyproject.toml:9 |  |  |  |  |
| Dependabot | servizio o API | .github/dependabot.yml |  |  |  |  |
| bun.sh | servizio o API | frontend/Dockerfile.playwright:8 |  |  |  | the install script of Bun, downloaded while the Playwright image is built |
| container image registries (Docker Hub, GHCR, MCR) | servizio o API | backend/Dockerfile:1, backend/Dockerfile:19, backend/Dockerfile:25, frontend/Dockerfile.playwright:1, compose.yml:4, compose.yml:21, compose.yml:35, compose.override.yml:72 |  |  |  |  |
| github.com/fastapi/fastapi | altro | frontend/src/components/Common/Footer.tsx:7 |  |  | frontend/src/components/Common/Footer.tsx:31 | a link of the footer, opened in a new tab: no call |
| x.com/fastapi | altro | frontend/src/components/Common/Footer.tsx:10 |  |  | frontend/src/components/Common/Footer.tsx:31 | a link of the footer |
| linkedin.com/company/fastapi | altro | frontend/src/components/Common/Footer.tsx:13 |  |  | frontend/src/components/Common/Footer.tsx:31 | a link of the footer |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | tag | auth | body | middleware | prefix_at | only_when | only_when_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | app | POST | /api/v1/login/access-token | backend/app/api/routes/login.py::login_access_token | backend/app/api/routes/login.py:23 | "/login/access-token" | login | none | form (OAuth2PasswordRequestForm) |  |  |  |  |
|  | app | POST | /api/v1/login/test-token | backend/app/api/routes/login.py::test_token | backend/app/api/routes/login.py:45 | "/login/test-token" | login | current user |  | backend/app/api/deps.py::get_current_user |  |  |  |
|  | app | POST | /api/v1/password-recovery/{email} | backend/app/api/routes/login.py::recover_password | backend/app/api/routes/login.py:53 | "/password-recovery/{email}" | login | none |  |  |  |  |  |
|  | app | POST | /api/v1/reset-password/ | backend/app/api/routes/login.py::reset_password | backend/app/api/routes/login.py:77 | "/reset-password/" | login | none (the reset token is in the body) |  |  |  |  |  |
|  | app | POST | /api/v1/password-recovery-html-content/{email} | backend/app/api/routes/login.py::recover_password_html_content | backend/app/api/routes/login.py:101 | "/password-recovery-html-content/{email}" | login | superuser |  | backend/app/api/deps.py::get_current_active_superuser |  |  |  |
|  | app | GET | /api/v1/users/ | backend/app/api/routes/users.py::read_users | backend/app/api/routes/users.py:33 | "/" | users | superuser |  | backend/app/api/deps.py::get_current_active_superuser | backend/app/api/routes/users.py:29 |  |  |
|  | app | POST | /api/v1/users/ | backend/app/api/routes/users.py::create_user | backend/app/api/routes/users.py:55 | "/" | users | superuser |  | backend/app/api/deps.py::get_current_active_superuser | backend/app/api/routes/users.py:29 |  |  |
|  | app | PATCH | /api/v1/users/me | backend/app/api/routes/users.py::update_user_me | backend/app/api/routes/users.py:81 | "/me" | users | current user |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/users.py:29 |  |  |
|  | app | PATCH | /api/v1/users/me/password | backend/app/api/routes/users.py::update_password_me | backend/app/api/routes/users.py:103 | "/me/password" | users | current user |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/users.py:29 |  |  |
|  | app | GET | /api/v1/users/me | backend/app/api/routes/users.py::read_user_me | backend/app/api/routes/users.py:124 | "/me" | users | current user |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/users.py:29 |  |  |
|  | app | DELETE | /api/v1/users/me | backend/app/api/routes/users.py::delete_user_me | backend/app/api/routes/users.py:132 | "/me" | users | current user, refused to a superuser |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/users.py:29 |  |  |
|  | app | POST | /api/v1/users/signup | backend/app/api/routes/users.py::register_user | backend/app/api/routes/users.py:146 | "/signup" | users | none |  |  | backend/app/api/routes/users.py:29 |  |  |
|  | app | GET | /api/v1/users/{user_id} | backend/app/api/routes/users.py::read_user_by_id | backend/app/api/routes/users.py:162 | "/{user_id}" | users | current user: oneself, or anyone for a superuser |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/users.py:29 |  |  |
|  | app | PATCH | /api/v1/users/{user_id} | backend/app/api/routes/users.py::update_user | backend/app/api/routes/users.py:183 | "/{user_id}" | users | superuser |  | backend/app/api/deps.py::get_current_active_superuser | backend/app/api/routes/users.py:29 |  |  |
|  | app | DELETE | /api/v1/users/{user_id} | backend/app/api/routes/users.py::delete_user | backend/app/api/routes/users.py:214 | "/{user_id}" | users | superuser, not on oneself |  | backend/app/api/deps.py::get_current_active_superuser | backend/app/api/routes/users.py:29 |  |  |
|  | app | POST | /api/v1/utils/test-email/ | backend/app/api/routes/utils.py::test_email | backend/app/api/routes/utils.py:12 | "/test-email/" | utils | superuser |  | backend/app/api/deps.py::get_current_active_superuser | backend/app/api/routes/utils.py:8 |  |  |
|  | app | GET | /api/v1/utils/health-check/ | backend/app/api/routes/utils.py::health_check | backend/app/api/routes/utils.py:29 | "/health-check/" | utils | none |  |  | backend/app/api/routes/utils.py:8 |  |  |
|  | app | GET | /api/v1/items/ | backend/app/api/routes/items.py::read_items | backend/app/api/routes/items.py:13 | "/" | items | current user: own items, or all for a superuser |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/items.py:10 |  |  |
|  | app | GET | /api/v1/items/{id} | backend/app/api/routes/items.py::read_item | backend/app/api/routes/items.py:48 | "/{id}" | items | current user: owner or superuser |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/items.py:10 |  |  |
|  | app | POST | /api/v1/items/ | backend/app/api/routes/items.py::create_item | backend/app/api/routes/items.py:61 | "/" | items | current user |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/items.py:10 |  |  |
|  | app | PUT | /api/v1/items/{id} | backend/app/api/routes/items.py::update_item | backend/app/api/routes/items.py:75 | "/{id}" | items | current user: owner or superuser |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/items.py:10 |  |  |
|  | app | DELETE | /api/v1/items/{id} | backend/app/api/routes/items.py::delete_item | backend/app/api/routes/items.py:99 | "/{id}" | items | current user: owner or superuser |  | backend/app/api/deps.py::get_current_user | backend/app/api/routes/items.py:10 |  |  |
|  | app | POST | /api/v1/private/users/ | backend/app/api/routes/private.py::create_user | backend/app/api/routes/private.py:23 | "/users/" | private | none |  |  | backend/app/api/routes/private.py:13 | FASTAPI_ENV == "development" | backend/app/api/main.py:13 |
| framework route: the OpenAPI schema FastAPI serves | app | GET | /api/v1/openapi.json |  | backend/app/main.py:23 | /openapi.json |  | none |  |  |  |  |  |
| framework route: the built front end served from backend/app/frontend, for / and what is below it outside /api/v1 | app | GET | / |  | backend/app/main.py:36 | app.frontend("/" |  | none |  |  |  |  |  |

### page

| module | route | template | rendered_by | at | title | guard | used_by | search | layout | includes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frontend | /login | frontend/src/routes/login.tsx | frontend/src/routes/login.tsx::Login | frontend/src/routes/login.tsx:35 | Log In - FastAPI Template | redirects to / when a token is stored | frontend/src/hooks/useAuth.ts:33, frontend/src/hooks/useAuth.ts:58, frontend/src/main.tsx:28, frontend/src/routes/_layout.tsx:17, frontend/src/routes/reset-password.tsx:57, frontend/src/routes/reset-password.tsx:90, frontend/src/routes/signup.tsx:179, frontend/src/routes/recover-password.tsx:122, frontend/src/routes/reset-password.tsx:158 |  |  |  |
| frontend | /signup | frontend/src/routes/signup.tsx | frontend/src/routes/signup.tsx::SignUp | frontend/src/routes/signup.tsx:42 | Sign Up - FastAPI Template | redirects to / when a token is stored | frontend/src/routes/login.tsx:134 |  |  |  |
| frontend | /recover-password | frontend/src/routes/recover-password.tsx | frontend/src/routes/recover-password.tsx::RecoverPassword | frontend/src/routes/recover-password.tsx:33 | Recover Password - FastAPI Template | redirects to / when a token is stored | frontend/src/routes/login.tsx:109 |  |  |  |
| frontend | /reset-password | frontend/src/routes/reset-password.tsx | frontend/src/routes/reset-password.tsx::ResetPassword | frontend/src/routes/reset-password.tsx:49 | Reset Password - FastAPI Template | redirects to / when a token is stored, to /login when the search has no token | backend/app/utils.py:73 | token |  |  |
| frontend | / | frontend/src/routes/_layout/index.tsx | frontend/src/routes/_layout/index.tsx::Dashboard | frontend/src/routes/_layout/index.tsx:5 | Dashboard - FastAPI Template |  | frontend/src/hooks/useAuth.ts:51, frontend/src/routes/login.tsx:40, frontend/src/routes/signup.tsx:47, frontend/src/routes/recover-password.tsx:38, frontend/src/routes/reset-password.tsx:54, frontend/src/routes/_layout/admin.tsx:26, frontend/src/components/Sidebar/AppSidebar.tsx:16, frontend/src/components/Common/Logo.tsx:59, frontend/src/components/Common/NotFound.tsx:23, frontend/src/components/Common/ErrorComponent.tsx:22, backend/app/utils.py:99 |  | frontend/src/routes/_layout.tsx |  |
| frontend | /items | frontend/src/routes/_layout/items.tsx | frontend/src/routes/_layout/items.tsx::Items | frontend/src/routes/_layout/items.tsx:20 | Items - FastAPI Template |  | frontend/src/components/Sidebar/AppSidebar.tsx:17 |  | frontend/src/routes/_layout.tsx |  |
| frontend | /admin | frontend/src/routes/_layout/admin.tsx | frontend/src/routes/_layout/admin.tsx::Admin | frontend/src/routes/_layout/admin.tsx:20 | Admin - FastAPI Template | reads GET /api/v1/users/me and redirects to / when the user is not a superuser | frontend/src/components/Sidebar/AppSidebar.tsx:24 |  | frontend/src/routes/_layout.tsx |  |
| frontend | /settings | frontend/src/routes/_layout/settings.tsx | frontend/src/routes/_layout/settings.tsx::UserSettings | frontend/src/routes/_layout/settings.tsx:15 | Settings - FastAPI Template |  | frontend/src/components/Sidebar/User.tsx:82 |  | frontend/src/routes/_layout.tsx |  |
| frontend | /, /items, /admin and /settings (pathless layout /_layout) | frontend/src/routes/_layout.tsx | frontend/src/routes/_layout.tsx::Layout | frontend/src/routes/_layout.tsx:12 |  | redirects to /login when no token is stored |  |  |  |  |
| frontend | every route (root: outlet, not-found page, error page) | frontend/src/routes/__root.tsx | frontend/src/routes/__root.tsx::Route | frontend/src/routes/__root.tsx:7 |  |  |  |  |  | frontend/src/components/Common/NotFound.tsx, frontend/src/components/Common/ErrorComponent.tsx |

### action

| label | in | at | handler | does | rendered_at |
| --- | --- | --- | --- | --- | --- |
| Log In | frontend/src/routes/login.tsx | frontend/src/routes/login.tsx:127 | frontend/src/routes/login.tsx::onSubmit | POST /api/v1/login/access-token, stores the token, then page / |  |
| Forgot your password? | frontend/src/routes/login.tsx | frontend/src/routes/login.tsx:109 |  | page /recover-password |  |
| Sign up | frontend/src/routes/login.tsx | frontend/src/routes/login.tsx:134 |  | page /signup |  |
| Sign Up | frontend/src/routes/signup.tsx | frontend/src/routes/signup.tsx:168 | frontend/src/routes/signup.tsx::onSubmit | POST /api/v1/users/signup, then page /login |  |
| Log in | frontend/src/routes/signup.tsx | frontend/src/routes/signup.tsx:179 |  | page /login |  |
| Continue | frontend/src/routes/recover-password.tsx | frontend/src/routes/recover-password.tsx:111 | frontend/src/routes/recover-password.tsx::onSubmit | POST /api/v1/password-recovery/{email} |  |
| Log in | frontend/src/routes/recover-password.tsx | frontend/src/routes/recover-password.tsx:122 |  | page /login |  |
| Reset Password | frontend/src/routes/reset-password.tsx | frontend/src/routes/reset-password.tsx:147 | frontend/src/routes/reset-password.tsx::onSubmit | POST /api/v1/reset-password/ with the token of the URL, then page /login |  |
| Log in | frontend/src/routes/reset-password.tsx | frontend/src/routes/reset-password.tsx:158 |  | page /login |  |
| Appearance: Light, Dark, System (pages before the login) | frontend/src/components/Common/Appearance.tsx | frontend/src/components/Common/Appearance.tsx:85 |  | writes the theme to localStorage (vite-ui-theme), in the browser |  |
| FastAPI logo | frontend/src/components/Common/Logo.tsx | frontend/src/components/Common/Logo.tsx:59 |  | page / |  |
| Dashboard | frontend/src/components/Sidebar/AppSidebar.tsx | frontend/src/components/Sidebar/AppSidebar.tsx:16 |  | page / | frontend/src/components/Sidebar/Main.tsx:48 |
| Items | frontend/src/components/Sidebar/AppSidebar.tsx | frontend/src/components/Sidebar/AppSidebar.tsx:17 |  | page /items | frontend/src/components/Sidebar/Main.tsx:48 |
| Admin (superuser only) | frontend/src/components/Sidebar/AppSidebar.tsx | frontend/src/components/Sidebar/AppSidebar.tsx:24 |  | page /admin | frontend/src/components/Sidebar/Main.tsx:48 |
| Appearance: Light, Dark, System (sidebar) | frontend/src/components/Common/Appearance.tsx | frontend/src/components/Common/Appearance.tsx:47 |  | writes the theme to localStorage (vite-ui-theme), in the browser |  |
| User Settings | frontend/src/components/Sidebar/User.tsx | frontend/src/components/Sidebar/User.tsx:82 |  | page /settings |  |
| Log Out | frontend/src/components/Sidebar/User.tsx | frontend/src/components/Sidebar/User.tsx:88 | frontend/src/components/Sidebar/User.tsx::handleLogout | removes the token from localStorage, then page /login; no call to the API |  |
| sidebar toggle | frontend/src/routes/_layout.tsx | frontend/src/routes/_layout.tsx:29 |  | opens or collapses the sidebar, in the browser |  |
| Add Item | frontend/src/components/Items/AddItem.tsx | frontend/src/components/Items/AddItem.tsx:75 |  | opens the Add Item dialog |  |
| Save (Add Item) | frontend/src/components/Items/AddItem.tsx | frontend/src/components/Items/AddItem.tsx:132 | frontend/src/components/Items/AddItem.tsx::onSubmit | POST /api/v1/items/, then reloads the items |  |
| Copy ID | frontend/src/components/Items/columns.tsx | frontend/src/components/Items/columns.tsx:22 |  | copies the id of the item to the clipboard, in the browser |  |
| row menu of an item | frontend/src/components/Items/ItemActionsMenu.tsx | frontend/src/components/Items/ItemActionsMenu.tsx:24 |  | opens the menu with Edit Item and Delete Item |  |
| Edit Item | frontend/src/components/Items/EditItem.tsx | frontend/src/components/Items/EditItem.tsx:80 |  | opens the Edit Item dialog |  |
| Save (Edit Item) | frontend/src/components/Items/EditItem.tsx | frontend/src/components/Items/EditItem.tsx:134 | frontend/src/components/Items/EditItem.tsx::onSubmit | PUT /api/v1/items/{id}, then reloads the items |  |
| Delete Item | frontend/src/components/Items/DeleteItem.tsx | frontend/src/components/Items/DeleteItem.tsx:56 |  | opens the Delete Item dialog |  |
| Delete (Delete Item) | frontend/src/components/Items/DeleteItem.tsx | frontend/src/components/Items/DeleteItem.tsx:80 | frontend/src/components/Items/DeleteItem.tsx::onSubmit | DELETE /api/v1/items/{id}, then reloads every query |  |
| first, previous, next and last page of a table | frontend/src/components/Common/DataTable.tsx | frontend/src/components/Common/DataTable.tsx:154 |  | changes the page of the table, in the browser: the rows are already loaded |  |
| Add User | frontend/src/components/Admin/AddUser.tsx | frontend/src/components/Admin/AddUser.tsx:94 |  | opens the Add User dialog |  |
| Save (Add User) | frontend/src/components/Admin/AddUser.tsx | frontend/src/components/Admin/AddUser.tsx:226 | frontend/src/components/Admin/AddUser.tsx::onSubmit | POST /api/v1/users/, then reloads the users |  |
| row menu of a user (not on oneself) | frontend/src/components/Admin/UserActionsMenu.tsx | frontend/src/components/Admin/UserActionsMenu.tsx:30 |  | opens the menu with Edit User and Delete User |  |
| Edit User | frontend/src/components/Admin/EditUser.tsx | frontend/src/components/Admin/EditUser.tsx:101 |  | opens the Edit User dialog |  |
| Save (Edit User) | frontend/src/components/Admin/EditUser.tsx | frontend/src/components/Admin/EditUser.tsx:228 | frontend/src/components/Admin/EditUser.tsx::onSubmit | PATCH /api/v1/users/{user_id}, then reloads the users |  |
| Delete User | frontend/src/components/Admin/DeleteUser.tsx | frontend/src/components/Admin/DeleteUser.tsx:56 |  | opens the Delete User dialog |  |
| Delete (Delete User) | frontend/src/components/Admin/DeleteUser.tsx | frontend/src/components/Admin/DeleteUser.tsx:81 | frontend/src/components/Admin/DeleteUser.tsx::onSubmit | DELETE /api/v1/users/{user_id}, then reloads every query |  |
| My profile, Password, Danger zone (tabs) | frontend/src/routes/_layout/settings.tsx | frontend/src/routes/_layout/settings.tsx:48 |  | shows one of the three panels, in the browser |  |
| Edit (My profile) | frontend/src/components/UserSettings/UserInformation.tsx | frontend/src/components/UserSettings/UserInformation.tsx:160 |  | makes the name and the e-mail editable, in the browser |  |
| Save (My profile) | frontend/src/components/UserSettings/UserInformation.tsx | frontend/src/components/UserSettings/UserInformation.tsx:143 | frontend/src/components/UserSettings/UserInformation.tsx::onSubmit | PATCH /api/v1/users/me, then reloads every query |  |
| Cancel (My profile) | frontend/src/components/UserSettings/UserInformation.tsx | frontend/src/components/UserSettings/UserInformation.tsx:153 | frontend/src/components/UserSettings/UserInformation.tsx::onCancel | restores the form, in the browser |  |
| Update Password | frontend/src/components/UserSettings/ChangePassword.tsx | frontend/src/components/UserSettings/ChangePassword.tsx:133 | frontend/src/components/UserSettings/ChangePassword.tsx::onSubmit | PATCH /api/v1/users/me/password |  |
| Delete Account | frontend/src/components/UserSettings/DeleteConfirmation.tsx | frontend/src/components/UserSettings/DeleteConfirmation.tsx:46 |  | opens the Confirmation Required dialog |  |
| Delete (Confirmation Required) | frontend/src/components/UserSettings/DeleteConfirmation.tsx | frontend/src/components/UserSettings/DeleteConfirmation.tsx:68 | frontend/src/components/UserSettings/DeleteConfirmation.tsx::onSubmit | DELETE /api/v1/users/me, then removes the token and page /login |  |
| Go Back (page not found) | frontend/src/components/Common/NotFound.tsx | frontend/src/components/Common/NotFound.tsx:23 |  | page / |  |
| Go Home (error page) | frontend/src/components/Common/ErrorComponent.tsx | frontend/src/components/Common/ErrorComponent.tsx:22 |  | page / |  |
| GitHub, X, LinkedIn (footer) | frontend/src/components/Common/Footer.tsx | frontend/src/components/Common/Footer.tsx:29 |  | opens an external page in a new tab |  |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| app | backend/app/api/deps.py::get_db | backend/app/api/deps.py:21 | FastAPI dependency SessionDep: one database session for each request that declares it |
| app | backend/app/api/deps.py::get_current_user | backend/app/api/deps.py:30 | FastAPI dependency CurrentUser: decodes the bearer token and loads the user, before the handler |
| app | backend/app/api/deps.py::get_current_active_superuser | backend/app/api/deps.py:52 | FastAPI dependency of the superuser routes, after get_current_user |
| app | backend/app/main.py::CORSMiddleware | backend/app/main.py:27 | on every request: allows the origin FRONTEND_HOST |
| app | backend/app/core/config.py::Settings._enforce_non_default_secrets | backend/app/core/config.py:80 | when the settings are built, at import: refuses the placeholder secrets outside development |
| frontend | frontend/src/routes/_layout.tsx::beforeLoad | frontend/src/routes/_layout.tsx:14 | before /, /items, /admin and /settings: redirects to /login without a token |
| frontend | frontend/src/routes/_layout/admin.tsx::beforeLoad | frontend/src/routes/_layout/admin.tsx:22 | before /admin: reads the current user and redirects to / when not a superuser |
| frontend | frontend/src/routes/login.tsx::beforeLoad | frontend/src/routes/login.tsx:37 | before /login: redirects to / with a token |
| frontend | frontend/src/routes/signup.tsx::beforeLoad | frontend/src/routes/signup.tsx:44 | before /signup: redirects to / with a token |
| frontend | frontend/src/routes/recover-password.tsx::beforeLoad | frontend/src/routes/recover-password.tsx:35 | before /recover-password: redirects to / with a token |
| frontend | frontend/src/routes/reset-password.tsx::beforeLoad | frontend/src/routes/reset-password.tsx:52 | before /reset-password: redirects to / with a token, to /login without the token of the link |
| frontend | frontend/src/main.tsx::handleApiError | frontend/src/main.tsx:22 | on the error of any query or mutation: on 401 or 403 removes the token and goes to /login |
| frontend | frontend/src/main.tsx::client.setConfig | frontend/src/main.tsx:17 | once at start: gives the generated client its base URL and the function that reads the token |

### main

| module | declared_in | symbol | how |
| --- | --- | --- | --- |
| app | backend/pyproject.toml:82 | backend/app/main.py::app | the FastAPI CLI (fastapi run, fastapi dev) imports app.main:app, named by [tool.fastapi] entrypoint |
| app | backend/scripts/prestart.sh:10 | backend/app/initial_data.py::main | python app/initial_data.py, the second step of scripts/prestart.sh |
| app | backend/scripts/prestart.sh:7 | backend/app/alembic/env.py::run_migrations_online | alembic upgrade head, the first step of scripts/prestart.sh |
| frontend | frontend/index.html:12 | frontend/src/main.tsx | the module script of frontend/index.html |
| . | .github/workflows/prepare-release.yml:48 | scripts/prepare_release.py::app | uv run python scripts/prepare_release.py prepare, current-version or release-notes, from two workflows |
| . | .pre-commit-config.yaml:72 | scripts/add_latest_release_date.py::main | pre-commit hook add-release-date, when release-notes.md changes |
| . | .pre-commit-config.yaml:64 | scripts/generate-client.sh | bash ./scripts/generate-client.sh, by hand, in the Playwright workflow and as a pre-commit hook |
| . | scripts/test.sh:11 | scripts/test.sh | builds the stack, prepares the database and runs the back-end tests inside the backend container; no file calls it |
| . | scripts/test-local.sh:16 | scripts/test-local.sh | local variant of scripts/test.sh using docker-compose without tearing the stack down; no file calls it |
|  | hooks/post_gen_project.py:5 | hooks/post_gen_project.py | a project generator's hook; no file of the repository runs it |

### scheduled

| module | what | at | every | runs_in | note |
| --- | --- | --- | --- | --- | --- |
| app | container healthcheck of the backend service: curl of GET /api/v1/utils/health-check/ | compose.yml:68 | 10 seconds | Docker Compose | the product itself has no scheduled job |
|  | container healthcheck of the db service: pg_isready | compose.yml:23 | 10 seconds | Docker Compose |  |

### event

| what | at | runs_in |
| --- | --- | --- |
| Test Backend: push to master or a pull request | .github/workflows/test-backend.yml:4 | GitHub Actions |
| Playwright Tests: push to master, a pull request or by hand; the tests run only when backend, frontend or the compose files changed | .github/workflows/playwright.yml:4 | GitHub Actions |
| Test Docker Compose: push to master or a pull request | .github/workflows/test-docker-compose.yml:4 | GitHub Actions |
| pre-commit: a pull request | .github/workflows/pre-commit.yml:4 | GitHub Actions |
| Smokeshow: the workflow Test Backend completed | .github/workflows/smokeshow.yml:4 | GitHub Actions |
| Deploy: push to master (not for release-notes.md alone) or by hand, never in the template's own repository | .github/workflows/deploy.yml:4 | GitHub Actions |
| Deploy with Docker Compose: by hand, on a self-hosted runner | .github/workflows/deploy-docker-compose.yml:4 | GitHub Actions |
| Prepare Release: by hand, with the bump and the date | .github/workflows/prepare-release.yml:4 | GitHub Actions |
| Create Draft Release: a merged pull request labelled release | .github/workflows/create-draft-release.yml:4 | GitHub Actions |
| Zizmor: push to master, a pull request or by hand | .github/workflows/zizmor.yml:4 | GitHub Actions |
| Bump pre-commit hooks: the first day of each month at 12:00 UTC, or by hand | .github/workflows/bump-pre-commit-hooks.yml:5 | GitHub Actions |
| Issue Manager: every day at 17:21 UTC, on a comment, on a label, or by hand | .github/workflows/issue-manager.yml:5 | GitHub Actions |
| Add to Project: an issue opened or reopened, or a pull request | .github/workflows/add-to-project.yml:4 | GitHub Actions |
| Conflict detector: a push, or a pull request synchronized | .github/workflows/detect-conflicts.yml:3 | GitHub Actions |
| Guard Dependencies: a pull request to master that touches pyproject.toml or uv.lock | .github/workflows/guard-dependencies.yml:4 | GitHub Actions |
| Dependabot: monthly updates of the GitHub Actions, uv and bun dependencies | .github/dependabot.yml:7 | Dependabot |
| pre-commit hooks at each commit: Biome, Ruff, mypy, ty, the generated client, the release date, zizmor | .pre-commit-config.yaml:25 | the developer's machine (prek) |

### test

| module | at | runner | tests | scope | note |
| --- | --- | --- | --- | --- | --- |
| app | backend/tests/api/routes/test_login.py:16 | pytest | 9 | integration |  |
| app | backend/tests/api/routes/test_users.py:15 | pytest | 27 | integration |  |
| app | backend/tests/api/routes/test_items.py:10 | pytest | 11 | integration |  |
| app | backend/tests/api/routes/test_private.py:8 | pytest | 1 | integration |  |
| app | backend/tests/crud/test_user.py:11 | pytest | 10 | integration |  |
| frontend | frontend/tests/auth.setup.ts:6 | playwright | 1 | ui | the setup project: logs in as the first superuser and saves the storage state |
| frontend | frontend/tests/login.spec.ts:19 | playwright | 9 | ui |  |
| frontend | frontend/tests/sign-up.spec.ts:27 | playwright | 11 | ui |  |
| frontend | frontend/tests/reset-password.spec.ts:10 | playwright | 6 | ui |  |
| frontend | frontend/tests/items.spec.ts:11 | playwright | 9 | ui |  |
| frontend | frontend/tests/admin.spec.ts:7 | playwright | 12 | ui |  |
| frontend | frontend/tests/user-settings.spec.ts:9 | playwright | 14 | ui |  |

## 10. Routes and their callers

| kind | module | method | path | from | caller | handler | client | only_when | address |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | app | POST | /api/v1/login/access-token | frontend | frontend/src/hooks/useAuth.ts:42 | backend/app/api/routes/login.py::login_access_token | `{"symbol": "frontend/src/client/sdk.gen.ts::LoginService.loginAccessToken", "at": "frontend/src/client/sdk.gen.ts:31"}` |  |  |
|  | app | POST | /api/v1/password-recovery/{email} | frontend | frontend/src/routes/recover-password.tsx:61 | backend/app/api/routes/login.py::recover_password | `{"symbol": "frontend/src/client/sdk.gen.ts::LoginService.recoverPassword", "at": "frontend/src/client/sdk.gen.ts:62"}` |  |  |
|  | app | POST | /api/v1/reset-password/ | frontend | frontend/src/routes/reset-password.tsx:86 | backend/app/api/routes/login.py::reset_password | `{"symbol": "frontend/src/client/sdk.gen.ts::LoginService.resetPassword", "at": "frontend/src/client/sdk.gen.ts:75"}` |  |  |
|  | app | GET | /api/v1/users/me | frontend | frontend/src/hooks/useAuth.ts:25 | backend/app/api/routes/users.py::read_user_me | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.readUserMe", "at": "frontend/src/client/sdk.gen.ts:155"}` |  |  |
|  | app | GET | /api/v1/users/me | frontend | frontend/src/routes/_layout/admin.tsx:23 | backend/app/api/routes/users.py::read_user_me | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.readUserMe", "at": "frontend/src/client/sdk.gen.ts:155"}` |  |  |
|  | app | POST | /api/v1/users/signup | frontend | frontend/src/hooks/useAuth.ts:31 | backend/app/api/routes/users.py::register_user | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.registerUser", "at": "frontend/src/client/sdk.gen.ts:204"}` |  |  |
|  | app | GET | /api/v1/users/ | frontend | frontend/src/routes/_layout/admin.tsx:15 | backend/app/api/routes/users.py::read_users | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.readUsers", "at": "frontend/src/client/sdk.gen.ts:109"}` |  |  |
|  | app | POST | /api/v1/users/ | frontend | frontend/src/components/Admin/AddUser.tsx:75 | backend/app/api/routes/users.py::create_user | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.createUser", "at": "frontend/src/client/sdk.gen.ts:123"}` |  |  |
|  | app | PATCH | /api/v1/users/{user_id} | frontend | frontend/src/components/Admin/EditUser.tsx:78 | backend/app/api/routes/users.py::update_user | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.updateUser", "at": "frontend/src/client/sdk.gen.ts:250"}` |  |  |
|  | app | DELETE | /api/v1/users/{user_id} | frontend | frontend/src/components/Admin/DeleteUser.tsx:34 | backend/app/api/routes/users.py::delete_user | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.deleteUser", "at": "frontend/src/client/sdk.gen.ts:222"}` |  |  |
|  | app | PATCH | /api/v1/users/me | frontend | frontend/src/components/UserSettings/UserInformation.tsx:53 | backend/app/api/routes/users.py::update_user_me | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.updateUserMe", "at": "frontend/src/client/sdk.gen.ts:169"}` |  |  |
|  | app | PATCH | /api/v1/users/me/password | frontend | frontend/src/components/UserSettings/ChangePassword.tsx:56 | backend/app/api/routes/users.py::update_password_me | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.updatePasswordMe", "at": "frontend/src/client/sdk.gen.ts:187"}` |  |  |
|  | app | DELETE | /api/v1/users/me | frontend | frontend/src/components/UserSettings/DeleteConfirmation.tsx:28 | backend/app/api/routes/users.py::delete_user_me | `{"symbol": "frontend/src/client/sdk.gen.ts::UsersService.deleteUserMe", "at": "frontend/src/client/sdk.gen.ts:141"}` |  |  |
|  | app | GET | /api/v1/items/ | frontend | frontend/src/routes/_layout/items.tsx:15 | backend/app/api/routes/items.py::read_items | `{"symbol": "frontend/src/client/sdk.gen.ts::ItemsService.readItems", "at": "frontend/src/client/sdk.gen.ts:297"}` |  |  |
|  | app | POST | /api/v1/items/ | frontend | frontend/src/components/Items/AddItem.tsx:56 | backend/app/api/routes/items.py::create_item | `{"symbol": "frontend/src/client/sdk.gen.ts::ItemsService.createItem", "at": "frontend/src/client/sdk.gen.ts:311"}` |  |  |
|  | app | PUT | /api/v1/items/{id} | frontend | frontend/src/components/Items/EditItem.tsx:62 | backend/app/api/routes/items.py::update_item | `{"symbol": "frontend/src/client/sdk.gen.ts::ItemsService.updateItem", "at": "frontend/src/client/sdk.gen.ts:357"}` |  |  |
|  | app | DELETE | /api/v1/items/{id} | frontend | frontend/src/components/Items/DeleteItem.tsx:34 | backend/app/api/routes/items.py::delete_item | `{"symbol": "frontend/src/client/sdk.gen.ts::ItemsService.deleteItem", "at": "frontend/src/client/sdk.gen.ts:329"}` |  |  |
| test helper | app | POST | /api/v1/private/users/ | frontend | frontend/tests/utils/privateApi.ts:17 | backend/app/api/routes/private.py::create_user | `{"symbol": "frontend/src/client/sdk.gen.ts::PrivateService.createUser", "at": "frontend/src/client/sdk.gen.ts:376"}` | FASTAPI_ENV == "development" |  |
| container healthcheck | app | GET | /api/v1/utils/health-check/ | Docker Compose (healthcheck) | compose.yml:68 | backend/app/api/routes/utils.py::health_check |  |  | http://localhost:8000/api/v1/utils/health-check/ |
| smoke check | app | GET | / | GitHub Actions (Test Docker Compose) | .github/workflows/test-docker-compose.yml:28 |  |  |  | http://localhost:8000 |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
|  |  | SMTP server | sends one e-mail (test, password recovery or new account) through SMTP_HOST and SMTP_PORT, with TLS, SSL, user and password when set | backend/app/utils.py:56 | backend/app/utils.py::send_email |
|  |  | sentry | starts the Sentry SDK with tracing, when SENTRY_DSN is set and FASTAPI_ENV is not development | backend/app/main.py:19 |  |
|  |  | postgresql | the SQLAlchemy engine on DATABASE_URL, with the psycopg driver; every session of the routes, of the initial data and of the tests uses it | backend/app/core/db.py:7 |  |
|  |  | postgresql | the connection of the Alembic migrations, on the same DATABASE_URL | backend/app/alembic/env.py:68 |  |
| GET | /api/v1/search | mailpit | the Playwright tests look for the e-mail sent to an address | frontend/tests/utils/mailpit.ts:19 |  |
| GET | /view/{ID}.html | mailpit | the Playwright tests read the HTML of that e-mail, to take the reset link | frontend/tests/utils/mailpit.ts:29 |  |
|  |  | mailpit | in the local stack the back end's SMTP host is Mailpit, port 1025 without TLS: the same send as to the SMTP server | compose.override.yml:67 |  |
|  |  | lets-encrypt | Traefik asks for the certificates with the ACME TLS challenge; the project's code makes no call | compose.deploy.yml:28 |  |
|  |  | fastapi-cloud | uv run fastapi deploy, with the token and the app id from the repository's secrets | .github/workflows/deploy.yml:51 |  |
|  |  | Smokeshow | uploads the HTML coverage report of the back-end tests | .github/workflows/smokeshow.yml:40 |  |
|  |  | bun.sh | downloads and runs the install script of Bun while the Playwright image is built | frontend/Dockerfile.playwright:8 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through | invalidated_by |
| --- | --- | --- | --- | --- | --- | --- | --- |
| postgres/user | postgres table (SQLModel, the table name comes from the class name) | backend/app/models.py:51, backend/app/alembic/versions/e2412789c190_initialize_models.py:22 | entità | backend/app/crud.py::create_user, backend/app/crud.py::update_user, backend/app/crud.py::authenticate, backend/app/api/routes/users.py::update_user_me, backend/app/api/routes/users.py::update_password_me, backend/app/api/routes/users.py::delete_user_me, backend/app/api/routes/users.py::delete_user, backend/app/api/routes/private.py::create_user, backend/tests/conftest.py::db | backend/app/crud.py::get_user_by_email, backend/app/api/deps.py::get_current_user, backend/app/api/routes/users.py::read_users, backend/app/api/routes/users.py::read_user_by_id, backend/app/api/routes/users.py::update_user, backend/app/api/routes/users.py::delete_user, backend/app/core/db.py::init_db | `{"writes": ["backend/app/api/routes/users.py::create_user", "backend/app/api/routes/users.py::register_user", "backend/app/api/routes/users.py::update_user", "backend/app/api/routes/login.py::reset_password", "backend/app/api/routes/login.py::login_access_token", "backend/app/core/db.py::init_db", "backend/tests/utils/user.py::create_random_user", "backend/tests/utils/user.py::authentication_token_from_email"], "reads": ["backend/app/api/routes/login.py::login_access_token", "backend/app/api/routes/login.py::recover_password", "backend/app/api/routes/login.py::reset_password", "backend/app/api/routes/login.py::recover_password_html_content", "backend/app/api/routes/users.py::create_user", "backend/app/api/routes/users.py::update_user_me", "backend/app/api/routes/users.py::register_user", "backend/app/api/routes/users.py::update_user"]}` |  |
| postgres/item | postgres table, deleted with its owner (foreign key user.id with ON DELETE CASCADE) | backend/app/models.py:87, backend/app/alembic/versions/e2412789c190_initialize_models.py:35 | entità | backend/app/api/routes/items.py::create_item, backend/app/api/routes/items.py::update_item, backend/app/api/routes/items.py::delete_item, backend/app/api/routes/users.py::delete_user, backend/app/crud.py::create_item, backend/tests/conftest.py::db | backend/app/api/routes/items.py::read_items, backend/app/api/routes/items.py::read_item, backend/app/api/routes/items.py::update_item, backend/app/api/routes/items.py::delete_item | `{"writes": ["backend/tests/utils/item.py::create_random_item"], "reads": []}` |  |
| localStorage/access_token | browser localStorage: the JWT of the user | frontend/src/hooks/useAuth.ts:45 | entità | frontend/src/hooks/useAuth.ts:45, frontend/src/hooks/useAuth.ts:57, frontend/src/main.tsx:27 | frontend/src/hooks/useAuth.ts:15, frontend/src/main.tsx:19 |  |  |
| localStorage/vite-ui-theme | browser localStorage: light, dark or system | frontend/src/main.tsx:49, frontend/src/components/theme-provider.tsx:34 | entità | frontend/src/components/theme-provider.tsx:96 | frontend/src/components/theme-provider.tsx:38 |  |  |
| react-query/currentUser | TanStack Query cache: the user of GET /api/v1/users/me | frontend/src/hooks/useAuth.ts:24 | entità | frontend/src/hooks/useAuth.ts:25 | frontend/src/routes/_layout/index.tsx:17, frontend/src/routes/_layout/settings.tsx:27, frontend/src/routes/_layout/admin.tsx:40, frontend/src/components/Sidebar/AppSidebar.tsx:21, frontend/src/components/Admin/UserActionsMenu.tsx:21, frontend/src/components/UserSettings/UserInformation.tsx:35 |  | frontend/src/components/UserSettings/DeleteConfirmation.tsx:35, frontend/src/components/UserSettings/UserInformation.tsx:60, frontend/src/components/Admin/DeleteUser.tsx:46, frontend/src/components/Items/DeleteItem.tsx:46 |
| react-query/users | TanStack Query cache: the first 100 users of GET /api/v1/users/ | frontend/src/routes/_layout/admin.tsx:16 | entità | frontend/src/routes/_layout/admin.tsx:15 | frontend/src/routes/_layout/admin.tsx:41 |  | frontend/src/components/Admin/AddUser.tsx:83, frontend/src/components/Admin/EditUser.tsx:86, frontend/src/hooks/useAuth.ts:37, frontend/src/components/Admin/DeleteUser.tsx:46, frontend/src/components/UserSettings/UserInformation.tsx:60, frontend/src/components/Items/DeleteItem.tsx:46 |
| react-query/items | TanStack Query cache: the first 100 items of GET /api/v1/items/ | frontend/src/routes/_layout/items.tsx:16 | entità | frontend/src/routes/_layout/items.tsx:15 | frontend/src/routes/_layout/items.tsx:32 |  | frontend/src/components/Items/AddItem.tsx:64, frontend/src/components/Items/EditItem.tsx:70, frontend/src/components/Items/DeleteItem.tsx:46, frontend/src/components/Admin/DeleteUser.tsx:46, frontend/src/components/UserSettings/UserInformation.tsx:60 |
| files/backend/app/email-templates | three HTML files with Jinja placeholders, kept in the repository | backend/app/utils.py:27 | filesystem | packages/react-email/package.json:9 | backend/app/utils.py::render_email_template | `{"writes": [], "reads": ["backend/app/utils.py::generate_test_email", "backend/app/utils.py::generate_reset_password_email", "backend/app/utils.py::generate_new_account_email"]}` |  |
| files/backend/app/frontend | the built front end, git-ignored | frontend/vite.config.ts:10, backend/app/main.py:11 | filesystem | frontend/vite.config.ts:10 | backend/app/main.py:36, backend/Dockerfile:54 |  |  |
| files/frontend/openapi.json | the OpenAPI schema of the back end, a build input, git-ignored | frontend/openapi-ts.config.ts:4 | filesystem | scripts/generate-client.sh:7, scripts/generate-client.sh:9 | frontend/openapi-ts.config.ts:4 |  |  |
| files/frontend/playwright/.auth/user.json | the browser storage state of the logged-in superuser, for the Playwright tests | frontend/tests/auth.setup.ts:4 | filesystem | frontend/tests/auth.setup.ts:12 | frontend/playwright.config.ts:43 |  |  |
| files/backend/htmlcov | the HTML coverage report of the back-end tests | backend/scripts/test.sh:8 | filesystem | backend/scripts/test.sh:8 | .github/workflows/test-backend.yml:41, .github/workflows/smokeshow.yml:40 |  |  |
| docker volume/app-db-data | the data of PostgreSQL | compose.yml:88 | filesystem | compose.yml:29 | compose.yml:29 |  |  |
| docker volume/traefik-certificates | the certificates Traefik obtains | compose.deploy.yml:61 | filesystem | compose.deploy.yml:26 | compose.deploy.yml:12 |  |  |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| setting with a default, the prefix of every route | backend/app/core/config.py:22 | API_V1_STR | /api/v1 | backend/app/main.py:23, backend/app/main.py:35, backend/app/api/deps.py:17 |
| secret, required | backend/app/core/config.py:23, compose.yml:57, .github/workflows/deploy.yml:47, .github/workflows/deploy-docker-compose.yml:22 | SECRET_KEY |  | backend/app/core/security.py:25, backend/app/api/deps.py:33, backend/app/utils.py:112, backend/app/utils.py:121, backend/app/core/config.py:81 |
| setting with a default | backend/app/core/config.py:25 | ACCESS_TOKEN_EXPIRE_MINUTES | 60 * 24 * 8 | backend/app/api/routes/login.py:37 |
| setting with a default | backend/app/core/config.py:26, compose.deploy.yml:50 | FRONTEND_HOST | http://localhost:5173 | backend/app/main.py:29, backend/app/utils.py:73, backend/app/utils.py:99 |
| setting: development or unset | backend/app/core/config.py:27, compose.override.yml:66, backend/scripts/test.sh:6, scripts/generate-client.sh:7 | FASTAPI_ENV |  | backend/app/api/main.py:13, backend/app/main.py:18, backend/app/core/config.py:74 |
| setting, required | backend/app/core/config.py:29, compose.yml:56, .github/workflows/deploy.yml:46, .github/workflows/deploy-docker-compose.yml:21 | PROJECT_NAME |  | backend/app/main.py:22, backend/app/utils.py:61, backend/app/utils.py:71, backend/app/utils.py:90, backend/app/core/config.py:54 |
| setting, optional | backend/app/core/config.py:30, compose.yml:65, .github/workflows/deploy-docker-compose.yml:30 | SENTRY_DSN |  | backend/app/main.py:18, backend/app/main.py:19 |
| secret, required; postgres:// and postgresql:// become postgresql+psycopg:// | backend/app/core/config.py:31, compose.yml:64, .github/workflows/deploy.yml:45 | DATABASE_URL |  | backend/app/core/db.py:7, backend/app/alembic/env.py:34, backend/app/core/config.py:82 |
| secret of the compose files: the password of the db service, placed into DATABASE_URL | compose.yml:31, compose.yml:64, .github/workflows/deploy-docker-compose.yml:29 | POSTGRES_PASSWORD |  |  |
| setting, optional; with EMAILS_FROM_EMAIL it turns the e-mails on | backend/app/core/config.py:45, compose.yml:60, compose.override.yml:67, .github/workflows/deploy-docker-compose.yml:25 | SMTP_HOST |  | backend/app/utils.py:47, backend/app/core/config.py:62 |
| setting with a default | backend/app/core/config.py:44, compose.override.yml:68 | SMTP_PORT | 587 | backend/app/utils.py:47 |
| setting with a default | backend/app/core/config.py:42, compose.override.yml:69 | SMTP_TLS | yes | backend/app/utils.py:48 |
| setting with a default | backend/app/core/config.py:43 | SMTP_SSL | no | backend/app/utils.py:50 |
| setting, optional | backend/app/core/config.py:46, compose.yml:61, .github/workflows/deploy-docker-compose.yml:26 | SMTP_USER |  | backend/app/utils.py:52, backend/app/utils.py:53 |
| secret, optional | backend/app/core/config.py:47, compose.yml:62, .github/workflows/deploy-docker-compose.yml:27 | SMTP_PASSWORD |  | backend/app/utils.py:54, backend/app/utils.py:55 |
| setting, optional | backend/app/core/config.py:48, compose.yml:63, .github/workflows/deploy-docker-compose.yml:28 | EMAILS_FROM_EMAIL |  | backend/app/utils.py:41, backend/app/utils.py:45, backend/app/core/config.py:62 |
| setting, optional: the project name when unset | backend/app/core/config.py:49 | EMAILS_FROM_NAME |  | backend/app/utils.py:45, backend/app/core/config.py:53 |
| setting with a default | backend/app/core/config.py:57 | EMAIL_RESET_TOKEN_EXPIRE_HOURS | 48 | backend/app/utils.py:80, backend/app/utils.py:106 |
| setting with a default, used by the tests | backend/app/core/config.py:64 | EMAIL_TEST_USER | test@example.com | backend/tests/conftest.py:41 |
| setting, required | backend/app/core/config.py:65, compose.yml:58, compose.override.yml:88, .github/workflows/deploy.yml:48, .github/workflows/deploy-docker-compose.yml:23 | FIRST_SUPERUSER |  | backend/app/core/db.py:25, backend/app/core/db.py:29, backend/tests/utils/utils.py:19, frontend/tests/config.ts:18 |
| secret, required | backend/app/core/config.py:66, compose.yml:59, compose.override.yml:89, .github/workflows/deploy.yml:49, .github/workflows/deploy-docker-compose.yml:24 | FIRST_SUPERUSER_PASSWORD |  | backend/app/core/db.py:30, backend/tests/utils/utils.py:20, frontend/tests/config.ts:19, backend/app/core/config.py:85 |
| pydantic-settings: the settings are also read from the file one level above backend, which this reference does not open | backend/app/core/config.py:18 | env_file |  | backend/app/core/config.py:91 |
| build-time variable of Vite: the base URL of the API, empty for the same origin | frontend/src/vite-env.d.ts:4, backend/Dockerfile:14, compose.override.yml:91, .github/workflows/deploy.yml:36 | VITE_API_URL |  | frontend/src/main.tsx:18, frontend/tests/utils/privateApi.ts:7 |
| environment of the Playwright tests: the page under test; unset, the tests start the Vite server on localhost:5173 | compose.override.yml:90 | PLAYWRIGHT_BASE_URL |  | frontend/playwright.config.ts:4, frontend/playwright.config.ts:88 |
| environment of the Playwright tests: the HTTP address of Mailpit | compose.override.yml:92 | MAILPIT_HOST |  | frontend/tests/utils/mailpit.ts:20, frontend/tests/utils/mailpit.ts:30 |
| environment of the Playwright tests: retries, one worker, blob reporter | compose.override.yml:95 | CI |  | frontend/playwright.config.ts:19, frontend/playwright.config.ts:21, frontend/playwright.config.ts:23, frontend/playwright.config.ts:25, frontend/playwright.config.ts:93 |
| variable of the compose files: the host Traefik routes, localhost when unset | compose.yml:44, compose.yml:84, compose.deploy.yml:41, compose.deploy.yml:50, compose.deploy.yml:53, .github/workflows/deploy-docker-compose.yml:20 | DOMAIN |  |  |
| secrets of the repository, for the deploy to FastAPI Cloud | .github/workflows/deploy.yml:53, .github/workflows/deploy.yml:54 | FASTAPI_CLOUD_TOKEN, FASTAPI_CLOUD_APP_ID |  |  |
| secret of the repository, for the coverage upload | .github/workflows/smokeshow.yml:47 | SMOKESHOW_AUTH_KEY |  |  |
| framework configuration | backend/pyproject.toml:82 | tool.fastapi.entrypoint | app.main:app |  |
| framework configuration of Vite | frontend/vite.config.ts:10 | build.outDir | ../backend/app/frontend |  |
| path alias, written twice | frontend/vite.config.ts:15, frontend/tsconfig.json:22 | alias @ | frontend/src |  |
| Alembic configuration | backend/alembic.ini:5 | script_location | app/alembic |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | runner | scope | needs | before | in_daodan | env | note | port | port_in | from_docs | surface | also_in | launcher | interactive | targets | configured_in | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | app |  |  | backend | uv, run, bash, scripts/tests-start.sh, Coverage for ${{ github.sha }} | ci | dichiarato | .github/workflows/test-backend.yml:34 | uv run bash scripts/tests-start.sh | Runs the pytest tests of the backend with coverage, on the database started with Compose and already migrated. | yes | pytest | integration | `{"services": [{"name": "postgres", "at": ".github/workflows/test-backend.yml:29"}, {"name": "mailpit", "at": ".github/workflows/test-backend.yml:29"}], "env": [{"name": "PROJECT_NAME", "at": "backend/app/core/config.py:29"}, {"name": "SECRET_KEY", "at": "backend/app/core/config.py:23"}, {"name": "DATABASE_URL", "at": "backend/app/core/config.py:31"}, {"name": "FIRST_SUPERUSER", "at": "backend/app/core/config.py:65"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "backend/app/core/config.py:66"}], "tools": [{"name": "python (.python-version)", "at": ".github/workflows/test-backend.yml:23"}, {"name": "uv", "at": ".github/workflows/test-backend.yml:25"}, {"name": "docker compose", "at": ".github/workflows/test-backend.yml:29"}]}` | `[{"root": ".", "argv": ["docker", "compose", "down", "-v", "--remove-orphans"], "declared_in": ".github/workflows/test-backend.yml:28"}, {"root": ".", "argv": ["docker", "compose", "up", "-d", "--wait", "db", "mailpit"], "declared_in": ".github/workflows/test-backend.yml:29"}, {"root": "backend", "argv": ["uv", "run", "bash", "scripts/prestart.sh"], "declared_in": ".github/workflows/test-backend.yml:31"}]` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | app |  | backend/scripts/test.sh | backend | coverage, run, -m, pytest, tests/ | project | dichiarato | backend/scripts/test.sh:6 | coverage run -m pytest tests/ | The runner's own command, inside scripts/test.sh: pytest under coverage on the tests folder, with the private route on; the script then prints the report and writes htmlcov. |  | pytest | integration | `{"services": [{"name": "postgres", "at": "backend/app/core/db.py:7"}], "env": [{"name": "FASTAPI_ENV", "at": "backend/scripts/test.sh:6"}, {"name": "PROJECT_NAME", "at": "backend/app/core/config.py:29"}, {"name": "SECRET_KEY", "at": "backend/app/core/config.py:23"}, {"name": "DATABASE_URL", "at": "backend/app/core/config.py:31"}, {"name": "FIRST_SUPERUSER", "at": "backend/app/core/config.py:65"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "backend/app/core/config.py:66"}], "commands": [{"name": "bash scripts/prestart.sh", "at": "backend/scripts/prestart.sh:7"}]}` |  | not measured | `{"FASTAPI_ENV": "development"}` |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | app |  |  | . | docker, compose, exec, -T, backend, bash, scripts/tests-start.sh, $@ | project | dichiarato | scripts/test.sh:11 | docker compose exec -T backend bash scripts/tests-start.sh | The root script: builds the images, prepares the database, starts the stack and runs the backend tests inside the backend container. | yes | pytest | integration | `{"env": [{"name": "PROJECT_NAME", "at": "compose.yml:56"}, {"name": "SECRET_KEY", "at": "compose.yml:57"}, {"name": "FIRST_SUPERUSER", "at": "compose.yml:58"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "compose.yml:59"}, {"name": "POSTGRES_PASSWORD", "at": "compose.yml:31"}], "tools": [{"name": "docker compose", "at": "scripts/test.sh:7"}]}` | `[{"root": ".", "argv": ["docker", "compose", "build"], "declared_in": "scripts/test.sh:7"}, {"root": ".", "argv": ["docker", "compose", "down", "-v", "--remove-orphans"], "declared_in": "scripts/test.sh:8"}, {"root": ".", "argv": ["docker", "compose", "run", "--rm", "backend", "bash", "scripts/prestart.sh"], "declared_in": "scripts/test.sh:9"}, {"root": ".", "argv": ["docker", "compose", "up", "-d"], "declared_in": "scripts/test.sh:10"}]` | not measured |  | after the tests the script stops the stack and removes the volumes: docker compose down -v --remove-orphans (scripts/test.sh:12) |  |  |  |  |  |  |  |  |  |  |  |
| tests | app |  |  | . | docker-compose, exec, -T, backend, bash, scripts/tests-start.sh, $@ | project | dichiarato | scripts/test-local.sh:16 | docker-compose exec -T backend bash scripts/tests-start.sh | The local variant of the same script, written with the old docker-compose command and without the final shutdown. | yes | pytest | integration | `{"tools": [{"name": "docker-compose", "at": "scripts/test-local.sh:13"}]}` | `[{"root": ".", "argv": ["docker-compose", "down", "-v", "--remove-orphans"], "declared_in": "scripts/test-local.sh:6"}, {"root": ".", "argv": ["sudo", "find", ".", "-type", "d", "-name", "__pycache__", "-exec", "rm", "-r", "{}", "\\+"], "declared_in": "scripts/test-local.sh:10"}, {"root": ".", "argv": ["docker-compose", "build"], "declared_in": "scripts/test-local.sh:13"}, {"root": ".", "argv": ["docker-compose", "run", "--rm", "backend", "bash", "scripts/prestart.sh"], "declared_in": "scripts/test-local.sh:14"}, {"root": ".", "argv": ["docker-compose", "up", "-d"], "declared_in": "scripts/test-local.sh:15"}]` | not measured |  | the second step of before (sudo find ... rm) runs only when uname -s is Linux (scripts/test-local.sh:8) |  |  |  |  |  |  |  |  |  |  |  |
| starts | app |  |  | backend | fastapi, run, --workers, 4 | project | dichiarato | backend/Dockerfile:65 | CMD ["fastapi", "run", "--workers", "4"] | The command of the image: starts the FastAPI backend with four workers; the app to start is app.main:app, written in pyproject.toml. |  |  |  | `{"services": [{"name": "postgres", "at": "compose.yml:52"}], "env": [{"name": "PROJECT_NAME", "at": "compose.yml:56"}, {"name": "SECRET_KEY", "at": "compose.yml:57"}, {"name": "FIRST_SUPERUSER", "at": "compose.yml:58"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "compose.yml:59"}, {"name": "DATABASE_URL", "at": "compose.yml:64"}], "commands": [{"name": "bash scripts/prestart.sh", "at": "backend/scripts/prestart.sh:7"}]}` |  | not measured |  |  | 8000 | compose.yml:81 |  |  |  |  |  |  |  |  |  |
| starts | app |  |  | backend | uv, run, fastapi, dev | project | dichiarato | development.md:23 | uv run fastapi dev | The start of the backend in development outside Docker, from the backend folder: only the documentation writes it; no file of code declares this command with uv. |  |  |  | `{"services": [{"name": "postgres", "at": "development.md:10"}, {"name": "mailpit", "at": "development.md:10"}], "env": [{"name": "PROJECT_NAME", "at": "backend/app/core/config.py:29"}, {"name": "SECRET_KEY", "at": "backend/app/core/config.py:23"}, {"name": "DATABASE_URL", "at": "backend/app/core/config.py:31"}, {"name": "FIRST_SUPERUSER", "at": "backend/app/core/config.py:65"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "backend/app/core/config.py:66"}]}` | `[{"root": ".", "argv": ["docker", "compose", "up", "-d", "db", "mailpit"], "declared_in": "development.md:10"}, {"root": "backend", "argv": ["uv", "sync"], "declared_in": "development.md:16"}, {"root": "backend", "argv": ["uv", "run", "bash", "scripts/prestart.sh"], "declared_in": "development.md:17"}]` | not measured |  |  | 8000 | development.md:37 | yes |  |  |  |  |  |  |  |  |
| starts | app |  |  | backend | fastapi, dev, --host, 0.0.0.0 | project | dichiarato | compose.override.yml:42 | - fastapi | The command of the backend service in the local stack: starts the backend in development mode, reloading when the code changes. |  |  |  | `{"services": [{"name": "postgres", "at": "compose.yml:52"}, {"name": "mailpit", "at": "compose.override.yml:67"}], "env": [{"name": "FASTAPI_ENV", "at": "compose.override.yml:66"}, {"name": "SMTP_HOST", "at": "compose.override.yml:67"}, {"name": "SMTP_PORT", "at": "compose.override.yml:68"}, {"name": "SMTP_TLS", "at": "compose.override.yml:69"}, {"name": "PROJECT_NAME", "at": "compose.yml:56"}, {"name": "SECRET_KEY", "at": "compose.yml:57"}, {"name": "FIRST_SUPERUSER", "at": "compose.yml:58"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "compose.yml:59"}, {"name": "DATABASE_URL", "at": "compose.yml:64"}], "commands": [{"name": "bash scripts/prestart.sh", "at": "backend/scripts/prestart.sh:7"}]}` |  | not measured |  |  | 8000 | compose.override.yml:36 |  |  |  |  |  |  |  |  |  |
| starts | app | Frontend |  | backend | fastapi, run, --workers, 4 | project | dichiarato | backend/Dockerfile:65 | CMD ["fastapi", "run", "--workers", "4"] | The interface as it runs in production and in the CI tests: the backend serves the built frontend at the root of the same port. |  |  |  | `{"commands": [{"name": "builds of frontend", "at": "backend/Dockerfile:16"}, {"name": "bash scripts/prestart.sh", "at": "backend/scripts/prestart.sh:7"}], "files": [{"name": "backend/app/frontend (the build of the frontend)", "at": "backend/app/main.py:36"}], "services": [{"name": "postgres", "at": "compose.yml:52"}]}` |  | not measured |  |  | 8000 | compose.yml:81 |  | web |  |  |  |  |  |  |  |
| builds | app |  |  | . | docker, compose, build | ci | dichiarato | .github/workflows/test-docker-compose.yml:21 | docker compose build | Builds the image of the backend, whose first stage also installs and builds the frontend. |  |  |  | `{"tools": [{"name": "docker compose", "at": ".github/workflows/test-docker-compose.yml:21"}]}` |  | not measured |  |  |  |  |  |  | .github/workflows/playwright.yml:77 |  |  |  |  |  |  |
| builds | app |  |  | . | docker, compose, build | project | dichiarato | scripts/test.sh:7 | docker compose build | The same command, first step of the root test script. |  |  |  | `{"tools": [{"name": "docker compose", "at": "scripts/test.sh:7"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | docker, compose, -f, compose.yml, -f, compose.deploy.yml, build | ci | dichiarato | .github/workflows/deploy-docker-compose.yml:37 | docker compose -f compose.yml -f compose.deploy.yml build | Builds the images for the release on one's own server, with the production compose files. |  |  |  | `{"env": [{"name": "DOMAIN", "at": ".github/workflows/deploy-docker-compose.yml:20"}, {"name": "PROJECT_NAME", "at": ".github/workflows/deploy-docker-compose.yml:21"}, {"name": "SECRET_KEY", "at": ".github/workflows/deploy-docker-compose.yml:22"}, {"name": "FIRST_SUPERUSER", "at": ".github/workflows/deploy-docker-compose.yml:23"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": ".github/workflows/deploy-docker-compose.yml:24"}, {"name": "POSTGRES_PASSWORD", "at": ".github/workflows/deploy-docker-compose.yml:29"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| debug | app |  |  | backend | uvicorn, app.main:app, --reload | project | dichiarato | .vscode/launch.json:11 | "module": "uvicorn" | The debug configuration of VS Code: starts uvicorn as a module under debugpy, from the backend folder, with the environment file of the root. |  |  |  | `{"services": [{"name": "postgres", "at": "backend/app/core/db.py:7"}], "tools": [{"name": "debugpy (Python extension of VS Code)", "at": ".vscode/launch.json:9"}]}` |  | not measured |  | the configuration writes no port: uvicorn's default stays |  |  |  |  |  | `{"tool": "vscode", "type": "debugpy", "request": "launch", "module": "uvicorn", "name": "Debug FastAPI Project backend: Python Debugger"}` |  |  |  |  |  |
| tests | frontend | Frontend |  | . | docker, compose, run, --rm, playwright, bunx, playwright, test, --fail-on-flaky-tests, --trace=retain-on-failure, --shard=${{ matrix.shardIndex }}/${{ matrix.shardTotal }} | ci | dichiarato | .github/workflows/playwright.yml:81 | docker compose run --rm playwright bunx playwright test | Runs the Playwright tests in the playwright container, in four shards, against the backend that serves the built frontend. | yes | playwright | ui | `{"services": [{"name": "backend", "at": "compose.override.yml:85"}, {"name": "mailpit", "at": "compose.override.yml:86"}, {"name": "postgres", "at": "compose.yml:52"}], "env": [{"name": "FIRST_SUPERUSER", "at": "compose.override.yml:88"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "compose.override.yml:89"}, {"name": "PLAYWRIGHT_BASE_URL", "at": "compose.override.yml:90"}, {"name": "VITE_API_URL", "at": "compose.override.yml:91"}, {"name": "MAILPIT_HOST", "at": "compose.override.yml:92"}], "tools": [{"name": "bun 1.3.12", "at": ".github/workflows/playwright.yml:59"}, {"name": "python (.python-version)", "at": ".github/workflows/playwright.yml:62"}, {"name": "uv", "at": ".github/workflows/playwright.yml:69"}]}` | `[{"root": "backend", "argv": ["uv", "sync"], "declared_in": ".github/workflows/playwright.yml:72"}, {"root": "frontend", "argv": ["bun", "ci"], "declared_in": ".github/workflows/playwright.yml:74"}, {"root": ".", "argv": ["bash", "scripts/generate-client.sh"], "declared_in": ".github/workflows/playwright.yml:76"}, {"root": ".", "argv": ["docker", "compose", "build"], "declared_in": ".github/workflows/playwright.yml:77"}, {"root": ".", "argv": ["docker", "compose", "down", "-v", "--remove-orphans"], "declared_in": ".github/workflows/playwright.yml:78"}, {"root": ".", "argv": ["docker", "compose", "run", "--rm", "backend", "bash", "scripts/prestart.sh"], "declared_in": ".github/workflows/playwright.yml:79"}]` | not measured |  |  | 8000 | compose.override.yml:90 |  | web |  |  |  |  |  |  |  |
| tests | frontend | Frontend |  | frontend | bunx, playwright, test | project | dichiarato | frontend/package.json:12 | "test": "bunx playwright test" | The test script of the frontend: runs the Playwright tests; without PLAYWRIGHT_BASE_URL it starts the Vite server on 5173 by itself. |  | playwright | ui | `{"services": [{"name": "backend with FASTAPI_ENV development (private route)", "at": "frontend/tests/utils/privateApi.ts:17"}, {"name": "mailpit", "at": "frontend/tests/utils/mailpit.ts:20"}], "env": [{"name": "FIRST_SUPERUSER", "at": "frontend/tests/config.ts:18"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "frontend/tests/config.ts:19"}, {"name": "VITE_API_URL", "at": "frontend/tests/utils/privateApi.ts:7"}, {"name": "MAILPIT_HOST", "at": "frontend/tests/utils/mailpit.ts:20"}, {"name": "PLAYWRIGHT_BASE_URL", "at": "frontend/playwright.config.ts:4"}], "commands": [{"name": "starts of frontend (Playwright starts it itself when PLAYWRIGHT_BASE_URL is missing)", "at": "frontend/playwright.config.ts:91"}], "tools": [{"name": "the Playwright browsers (Chromium)", "at": "frontend/playwright.config.ts:42"}]}` |  | not measured |  |  | 5173 | frontend/playwright.config.ts:4 |  | web |  |  |  |  |  |  |  |
| tests | fastapi-full-stack-template | Frontend |  | . | bun, run, --filter, frontend, test | project | dichiarato | package.json:11 | "test": "bun run --filter frontend test" | The test script of the root: forwards to the test script of the frontend. |  | playwright | ui |  |  | not measured |  |  |  |  |  | web |  |  |  |  |  |  |  |
| tests | frontend | Frontend |  | frontend | bunx, playwright, test, --ui | project | dichiarato | frontend/package.json:13 | "test:ui": "bunx playwright test --ui" | The same tests in Playwright's interactive window: it needs a screen and a person. |  | playwright | ui |  |  | not measured |  |  |  |  |  | web |  |  | yes |  |  |  |  |
| tests | fastapi-full-stack-template | Frontend |  | . | bun, run, --filter, frontend, test:ui | project | dichiarato | package.json:12 | "test:ui": "bun run --filter frontend test:ui" | The test:ui script of the root: forwards to the one of the frontend. |  | playwright | ui |  |  | not measured |  |  |  |  |  | web |  |  | yes |  |  |  |  |
| starts | frontend | Frontend |  | frontend | vite | project | dichiarato | frontend/package.json:7 | "dev": "vite" | The Vite development server of the frontend; it calls the backend at the address of VITE_API_URL. |  |  |  | `{"services": [{"name": "backend", "at": "frontend/src/main.tsx:18"}], "env": [{"name": "VITE_API_URL", "at": "frontend/src/main.tsx:18"}]}` |  | not measured |  | 5173 is Vite's default port: vite.config.ts does not write it; playwright.config.ts, launch.json and FRONTEND_HOST take it for granted | 5173 | frontend/playwright.config.ts:4 |  | web |  |  |  |  |  |  |  |
| starts | fastapi-full-stack-template | Frontend |  | . | bun, run, --filter, frontend, dev | project | dichiarato | package.json:9 | "dev": "bun run --filter frontend dev" | The dev script of the root: forwards to the dev script of the frontend. |  |  |  |  |  | not measured |  |  | 5173 | frontend/playwright.config.ts:4 |  | web |  |  |  |  |  |  |  |
| starts | frontend | Frontend |  | frontend | bun, run, dev | project | dichiarato | frontend/playwright.config.ts:91 | command: 'bun run dev' | The server Playwright starts before the tests when PLAYWRIGHT_BASE_URL is missing: the dev script of the frontend. |  |  |  |  |  | not measured |  |  | 5173 | frontend/playwright.config.ts:4 |  | web |  |  |  |  |  |  |  |
| starts | frontend | Frontend |  | frontend | vite, preview | project | dichiarato | frontend/package.json:10 | "preview": "vite preview" | Serves the build of the frontend locally with Vite. |  |  |  | `{"commands": [{"name": "builds of frontend", "at": "frontend/package.json:8"}]}` |  | not measured |  | no file says the port; the build goes to ../backend/app/frontend (vite.config.ts:10) |  |  |  | web |  |  |  |  |  |  |  |
| builds | frontend |  |  | frontend | tsc, -p, tsconfig.build.json, &&, vite, build | project | dichiarato | frontend/package.json:8 | "build": "tsc -p tsconfig.build.json && vite build" | Checks the types without the tests and builds the frontend into backend/app/frontend. | yes |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | frontend |  |  | frontend | bun, run, build | project | dichiarato | backend/Dockerfile:16 | RUN bun run build | The build of the frontend inside the first stage of the backend Dockerfile, with VITE_API_URL defaulting to empty. |  |  |  | `{"env": [{"name": "VITE_API_URL", "at": "backend/Dockerfile:14"}]}` | `[{"root": "frontend", "argv": ["bun", "install"], "declared_in": "backend/Dockerfile:10"}]` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | frontend |  |  | . | bun, run, --filter, frontend, build | ci | dichiarato | .github/workflows/deploy.yml:33 | bun run --filter frontend build | The build of the frontend in the release workflow, with an empty VITE_API_URL so that it uses the same origin as the API. |  |  |  | `{"env": [{"name": "VITE_API_URL", "at": ".github/workflows/deploy.yml:36"}], "tools": [{"name": "bun 1.3.12", "at": ".github/workflows/deploy.yml:29"}]}` | `[{"root": ".", "argv": ["bun", "ci"], "declared_in": ".github/workflows/deploy.yml:31"}]` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| debug | frontend | Frontend |  | frontend |  | project | dichiarato | .vscode/launch.json:23 | Debug Frontend: Launch Chrome against http://localhost:5173 | The debug configuration of VS Code: opens Chrome on the development server already started, with the frontend folder as the root of the sources. |  |  |  | `{"commands": [{"name": "starts of frontend", "at": "frontend/package.json:7"}], "tools": [{"name": "Chrome", "at": ".vscode/launch.json:21"}]}` |  | not measured |  | it is not a command: the configuration has no words to run, only the URL and the root | 5173 | .vscode/launch.json:24 |  | web |  | `{"tool": "vscode", "type": "chrome", "request": "launch", "url": "http://localhost:5173", "name": "Debug Frontend: Launch Chrome against http://localhost:5173"}` |  |  |  |  |  |
| starts | emails |  |  | packages/react-email | email, dev, --port, 3333 | project | dichiarato | packages/react-email/package.json:7 | "dev": "email dev --port 3333" | The local preview of the email templates, by React Email. |  |  |  |  |  | not measured |  |  | 3333 | packages/react-email/package.json:7 |  | web |  |  |  |  |  |  |  |
| starts | fastapi-full-stack-template |  |  | . | bun, run, --filter, emails, dev | project | dichiarato | package.json:13 | "email:dev": "bun run --filter emails dev" | The email:dev script of the root: forwards to the dev script of the emails package. |  |  |  |  |  | not measured |  |  | 3333 | packages/react-email/package.json:7 |  | web |  |  |  |  |  |  |  |
| builds | emails |  |  | packages/react-email | email, build | project | dichiarato | packages/react-email/package.json:6 | "build": "email build" | The build of the React Email preview. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | emails |  |  | packages/react-email | email, export, --outDir, ../../backend/app/email-templates | project | dichiarato | packages/react-email/package.json:9 | "export": "email export --outDir ../../backend/app/email-templates" | Exports the templates to HTML into the folder the backend reads at every send. |  |  |  |  |  | not measured |  | the three exported files are in the repository: it needs running again only when a template changes |  |  |  |  |  |  |  | app |  |  |  |
| prepares | fastapi-full-stack-template |  |  | . | bun, run, --filter, emails, export | project | dichiarato | package.json:14 | "email:export": "bun run --filter emails export" | The email:export script of the root: forwards to the export of the emails package. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | app |  |  |  |
| prepares | app |  |  | backend | uv, run, bash, scripts/prestart.sh | ci | dichiarato | .github/workflows/test-backend.yml:31 | uv run bash scripts/prestart.sh | Prepares the database before the tests: applies the migrations and creates the first superuser. |  |  |  | `{"services": [{"name": "postgres", "at": ".github/workflows/test-backend.yml:29"}], "env": [{"name": "PROJECT_NAME", "at": "backend/app/core/config.py:29"}, {"name": "SECRET_KEY", "at": "backend/app/core/config.py:23"}, {"name": "DATABASE_URL", "at": "backend/app/core/config.py:31"}, {"name": "FIRST_SUPERUSER", "at": "backend/app/core/config.py:65"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "backend/app/core/config.py:66"}], "tools": [{"name": "python (.python-version)", "at": ".github/workflows/test-backend.yml:23"}, {"name": "uv", "at": ".github/workflows/test-backend.yml:25"}]}` | `[{"root": ".", "argv": ["docker", "compose", "down", "-v", "--remove-orphans"], "declared_in": ".github/workflows/test-backend.yml:28"}, {"root": ".", "argv": ["docker", "compose", "up", "-d", "--wait", "db", "mailpit"], "declared_in": ".github/workflows/test-backend.yml:29"}]` | not measured |  | in the Deploy workflow the same command prepares the production database, with the variables taken from the secrets of the repository |  |  |  |  | .github/workflows/deploy.yml:42 |  |  |  |  |  |  |
| prepares | app |  |  | . | docker, compose, run, --rm, backend, bash, scripts/prestart.sh | ci | dichiarato | .github/workflows/test-docker-compose.yml:23 | docker compose run --rm backend bash scripts/prestart.sh | Prepares the database in a container of the backend, before starting the stack. |  |  |  | `{"env": [{"name": "PROJECT_NAME", "at": "compose.yml:56"}, {"name": "SECRET_KEY", "at": "compose.yml:57"}, {"name": "FIRST_SUPERUSER", "at": "compose.yml:58"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "compose.yml:59"}, {"name": "POSTGRES_PASSWORD", "at": "compose.yml:31"}], "services": [{"name": "postgres", "at": "compose.yml:52"}]}` | `[{"root": ".", "argv": ["docker", "compose", "build"], "declared_in": ".github/workflows/test-docker-compose.yml:21"}, {"root": ".", "argv": ["docker", "compose", "down", "-v", "--remove-orphans"], "declared_in": ".github/workflows/test-docker-compose.yml:22"}]` | not measured |  |  |  |  |  |  | .github/workflows/playwright.yml:79 |  |  |  |  |  |  |
| prepares | app |  |  | . | docker, compose, -f, compose.yml, -f, compose.deploy.yml, run, --rm, backend, bash, scripts/prestart.sh | ci | dichiarato | .github/workflows/deploy-docker-compose.yml:39 | run --rm backend bash scripts/prestart.sh | Prepares the production database in the release on one's own server. |  |  |  | `{"env": [{"name": "DOMAIN", "at": ".github/workflows/deploy-docker-compose.yml:20"}, {"name": "PROJECT_NAME", "at": ".github/workflows/deploy-docker-compose.yml:21"}, {"name": "SECRET_KEY", "at": ".github/workflows/deploy-docker-compose.yml:22"}, {"name": "FIRST_SUPERUSER", "at": ".github/workflows/deploy-docker-compose.yml:23"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": ".github/workflows/deploy-docker-compose.yml:24"}, {"name": "POSTGRES_PASSWORD", "at": ".github/workflows/deploy-docker-compose.yml:29"}]}` | `[{"root": ".", "argv": ["docker", "compose", "-f", "compose.yml", "-f", "compose.deploy.yml", "build"], "declared_in": ".github/workflows/deploy-docker-compose.yml:37"}]` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | docker, compose, run, --rm, backend, bash, scripts/prestart.sh | project | dichiarato | scripts/test.sh:9 | docker compose run --rm backend bash scripts/prestart.sh | The same step, in the root test script. |  |  |  |  | `[{"root": ".", "argv": ["docker", "compose", "build"], "declared_in": "scripts/test.sh:7"}, {"root": ".", "argv": ["docker", "compose", "down", "-v", "--remove-orphans"], "declared_in": "scripts/test.sh:8"}]` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  | backend/scripts/prestart.sh | backend | alembic, upgrade, head | project | dichiarato | backend/scripts/prestart.sh:7 | alembic upgrade head | The first command of prestart.sh: applies the Alembic migrations up to the last one. |  |  |  | `{"services": [{"name": "postgres", "at": "backend/app/alembic/env.py:34"}], "env": [{"name": "DATABASE_URL", "at": "backend/app/core/config.py:31"}, {"name": "PROJECT_NAME", "at": "backend/app/core/config.py:29"}, {"name": "SECRET_KEY", "at": "backend/app/core/config.py:23"}, {"name": "FIRST_SUPERUSER", "at": "backend/app/core/config.py:65"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "backend/app/core/config.py:66"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | backend/alembic.ini:5 |  |  |
| prepares | app |  | backend/scripts/prestart.sh | backend | python, app/initial_data.py | project | dichiarato | backend/scripts/prestart.sh:10 | python app/initial_data.py | The second command of prestart.sh: creates the first superuser, if it is missing. |  |  |  | `{"services": [{"name": "postgres", "at": "backend/app/core/db.py:7"}], "env": [{"name": "DATABASE_URL", "at": "backend/app/core/db.py:7"}, {"name": "PROJECT_NAME", "at": "backend/app/core/config.py:29"}, {"name": "SECRET_KEY", "at": "backend/app/core/config.py:23"}, {"name": "FIRST_SUPERUSER", "at": "backend/app/core/db.py:29"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "backend/app/core/db.py:30"}], "commands": [{"name": "alembic upgrade head", "at": "backend/scripts/prestart.sh:7"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bash, scripts/generate-client.sh | ci | dichiarato | .github/workflows/playwright.yml:76 | bash scripts/generate-client.sh | Regenerates the API client of the frontend from the OpenAPI schema of the backend, before building the images for the Playwright tests. |  |  |  | `{"tools": [{"name": "bun 1.3.12", "at": ".github/workflows/playwright.yml:59"}, {"name": "python (.python-version)", "at": ".github/workflows/playwright.yml:62"}, {"name": "uv", "at": ".github/workflows/playwright.yml:69"}]}` | `[{"root": "backend", "argv": ["uv", "sync"], "declared_in": ".github/workflows/playwright.yml:72"}, {"root": "frontend", "argv": ["bun", "ci"], "declared_in": ".github/workflows/playwright.yml:74"}]` | not measured |  | the script writes the schema to frontend/openapi.json, calls the generate-client script of the frontend and then bun run lint |  |  |  |  |  |  |  | app, frontend |  |  |  |
| prepares | . |  |  | . | bash, ./scripts/generate-client.sh | project | dichiarato | .pre-commit-config.yaml:64 | entry: bash ./scripts/generate-client.sh | The same script as the pre-commit hook generate-frontend-sdk, when the backend or the client configuration changes. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | app, frontend |  |  |  |
| prepares | . |  | scripts/generate-client.sh | backend | uv, run, python, -c, import app.main; import json; print(json.dumps(app.main.app.openapi())), >, ../openapi.json | project | dichiarato | scripts/generate-client.sh:7 | print(json.dumps(app.main.app.openapi())) | The command of the script that writes the OpenAPI schema: imports the app of the backend, with the private route on, without starting it. | yes |  |  | `{"env": [{"name": "PROJECT_NAME", "at": "backend/app/core/config.py:29"}, {"name": "SECRET_KEY", "at": "backend/app/core/config.py:23"}, {"name": "DATABASE_URL", "at": "backend/app/core/config.py:31"}, {"name": "FIRST_SUPERUSER", "at": "backend/app/core/config.py:65"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "backend/app/core/config.py:66"}]}` |  | not measured | `{"FASTAPI_ENV": "development"}` | the script enters backend (line 6) and then moves the file to frontend (line 9) |  |  |  |  |  |  |  | app, frontend |  |  |  |
| prepares | . |  | scripts/generate-client.sh | . | bun, run, --filter, frontend, generate-client | project | dichiarato | scripts/generate-client.sh:10 | bun run --filter frontend generate-client | The command of the script that generates the client: calls the generate-client script of the frontend on the schema just written. |  |  |  | `{"files": [{"name": "frontend/openapi.json", "at": "scripts/generate-client.sh:9"}]}` |  | not measured |  | afterwards the script formats the generated code with bun run lint (line 11) |  |  |  |  |  |  |  | frontend |  |  |  |
| prepares | app |  |  | backend | uv, sync | ci | dichiarato | .github/workflows/playwright.yml:72 | uv sync | Installs the Python dependencies of the backend into the environment of the uv workspace. |  |  |  | `{"tools": [{"name": "python (.python-version)", "at": ".github/workflows/playwright.yml:62"}, {"name": "uv", "at": ".github/workflows/playwright.yml:69"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | uv, sync, --frozen, --no-install-workspace, --package, app | project | dichiarato | backend/Dockerfile:46 | uv sync --frozen --no-install-workspace --package app | The first Python install step in the backend image: installs third-party dependencies from the lock file without installing the workspace package yet. |  |  |  |  |  | not measured |  | runs inside RUN --mount with uv.lock and pyproject.toml of the root |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | uv, sync, --frozen, --package, app | project | dichiarato | backend/Dockerfile:61 | uv sync --frozen --package app | The second Python install step in the backend image: installs the backend workspace package itself from the lock file. |  |  |  |  |  | not measured |  | runs inside RUN --mount with uv.lock and pyproject.toml of the root |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | uv, sync, --all-packages | ci | dichiarato | .github/workflows/pre-commit.yml:57 | uv sync --all-packages | Installs the dependencies of the whole uv workspace, root and backend, before the pre-commit hooks. |  |  |  | `{"tools": [{"name": "python (.python-version)", "at": ".github/workflows/pre-commit.yml:47"}, {"name": "uv", "at": ".github/workflows/pre-commit.yml:49"}]}` |  | not measured |  | the Smokeshow workflow installs only the group it needs: uv sync --all-packages --no-dev --group github-actions (.github/workflows/smokeshow.yml:33) |  |  |  |  |  |  |  | ., app |  |  |  |
| prepares | frontend |  |  | frontend | bun, ci | ci | dichiarato | .github/workflows/playwright.yml:74 | bun ci | Installs the dependencies of the frontend from the lock file, from the frontend folder. |  |  |  | `{"tools": [{"name": "bun 1.3.12", "at": ".github/workflows/playwright.yml:59"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | fastapi-full-stack-template |  |  | . | bun, ci | ci | dichiarato | .github/workflows/deploy.yml:31 | bun ci | Installs from the root the dependencies of the whole Bun workspace, from the lock file. |  |  |  | `{"tools": [{"name": "bun 1.3.12", "at": ".github/workflows/deploy.yml:29"}]}` |  | not measured |  |  |  |  |  |  | .github/workflows/pre-commit.yml:59, .github/workflows/playwright.yml:108 |  |  | frontend, emails |  |  |  |
| prepares | frontend |  |  | frontend | bun, install | project | dichiarato | frontend/Dockerfile.playwright:17 | RUN bun install | The install of the frontend dependencies in the two images: the one of the Playwright tests and the first stage of the one of the backend. |  |  |  |  |  | not measured |  | in both images it runs in /app/frontend, after copying package.json and bun.lock of the root and package.json of the frontend |  |  |  |  | backend/Dockerfile:10 |  |  |  |  |  |  |
| prepares | frontend |  |  | frontend | openapi-ts | project | dichiarato | frontend/package.json:11 | "generate-client": "openapi-ts" | The generate-client script of the frontend: generates frontend/src/client from openapi.json. |  |  |  | `{"files": [{"name": "frontend/openapi.json", "at": "frontend/openapi-ts.config.ts:4"}], "commands": [{"name": "the OpenAPI schema written by scripts/generate-client.sh", "at": "scripts/generate-client.sh:7"}]}` |  | not measured |  | the generated client is in the repository: it needs running again only when the routes or the models of the backend change |  |  |  |  |  |  |  |  | frontend/openapi-ts.config.ts:4 |  |  |
| starts |  |  |  | . | docker, compose, up, -d, --wait, backend, adminer | ci | dichiarato | .github/workflows/test-docker-compose.yml:24 | docker compose up -d --wait backend adminer | Starts backend and Adminer, and with them the database, and waits until they are healthy: the backend serves API and frontend on 8000. |  |  |  | `{"env": [{"name": "PROJECT_NAME", "at": "compose.yml:56"}, {"name": "SECRET_KEY", "at": "compose.yml:57"}, {"name": "FIRST_SUPERUSER", "at": "compose.yml:58"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "compose.yml:59"}, {"name": "POSTGRES_PASSWORD", "at": "compose.yml:31"}], "tools": [{"name": "docker compose", "at": ".github/workflows/test-docker-compose.yml:21"}]}` | `[{"root": ".", "argv": ["docker", "compose", "build"], "declared_in": ".github/workflows/test-docker-compose.yml:21"}, {"root": ".", "argv": ["docker", "compose", "down", "-v", "--remove-orphans"], "declared_in": ".github/workflows/test-docker-compose.yml:22"}, {"root": ".", "argv": ["docker", "compose", "run", "--rm", "backend", "bash", "scripts/prestart.sh"], "declared_in": ".github/workflows/test-docker-compose.yml:23"}]` | not measured |  |  | 8000 | compose.override.yml:36 |  |  |  |  |  |  |  | yes | `[{"service": "backend", "port": 8000, "port_in": "compose.override.yml:36"}, {"service": "adminer", "port": 8080, "port_in": "compose.override.yml:32"}, {"service": "db", "port": 5432, "port_in": "compose.override.yml:28"}]` |
| starts |  |  |  | . | docker, compose, up, -d | project | dichiarato | scripts/test.sh:10 | docker compose up -d | Starts all the services of the root compose files: proxy, db, adminer, backend, mailpit and playwright. |  |  |  | `{"env": [{"name": "PROJECT_NAME", "at": "compose.yml:56"}, {"name": "SECRET_KEY", "at": "compose.yml:57"}, {"name": "FIRST_SUPERUSER", "at": "compose.yml:58"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "compose.yml:59"}, {"name": "POSTGRES_PASSWORD", "at": "compose.yml:31"}], "tools": [{"name": "docker compose", "at": "scripts/test.sh:7"}]}` | `[{"root": ".", "argv": ["docker", "compose", "build"], "declared_in": "scripts/test.sh:7"}, {"root": ".", "argv": ["docker", "compose", "down", "-v", "--remove-orphans"], "declared_in": "scripts/test.sh:8"}, {"root": ".", "argv": ["docker", "compose", "run", "--rm", "backend", "bash", "scripts/prestart.sh"], "declared_in": "scripts/test.sh:9"}]` | not measured |  |  | 8000 | compose.override.yml:36 |  |  |  |  |  |  |  | yes | `[{"service": "backend", "port": 8000, "port_in": "compose.override.yml:36"}, {"service": "proxy", "port": 80, "port_in": "compose.override.yml:6"}, {"service": "proxy (Traefik dashboard)", "port": 8090, "port_in": "compose.override.yml:7"}, {"service": "adminer", "port": 8080, "port_in": "compose.override.yml:32"}, {"service": "db", "port": 5432, "port_in": "compose.override.yml:28"}, {"service": "mailpit", "port": 8025, "port_in": "compose.override.yml:74"}, {"service": "mailpit (SMTP)", "port": 1025, "port_in": "compose.override.yml:75"}, {"service": "playwright (report)", "port": 9323, "port_in": "compose.override.yml:100"}]` |
| starts |  |  |  | . | docker, compose, -f, compose.yml, -f, compose.deploy.yml, up, -d | ci | dichiarato | .github/workflows/deploy-docker-compose.yml:41 | docker compose -f compose.yml -f compose.deploy.yml up -d | The production start on one's own server: proxy with HTTPS, db, adminer and backend, without the development services. |  |  |  | `{"env": [{"name": "DOMAIN", "at": ".github/workflows/deploy-docker-compose.yml:20"}, {"name": "PROJECT_NAME", "at": ".github/workflows/deploy-docker-compose.yml:21"}, {"name": "SECRET_KEY", "at": ".github/workflows/deploy-docker-compose.yml:22"}, {"name": "FIRST_SUPERUSER", "at": ".github/workflows/deploy-docker-compose.yml:23"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": ".github/workflows/deploy-docker-compose.yml:24"}, {"name": "SMTP_HOST", "at": ".github/workflows/deploy-docker-compose.yml:25"}, {"name": "SMTP_USER", "at": ".github/workflows/deploy-docker-compose.yml:26"}, {"name": "SMTP_PASSWORD", "at": ".github/workflows/deploy-docker-compose.yml:27"}, {"name": "EMAILS_FROM_EMAIL", "at": ".github/workflows/deploy-docker-compose.yml:28"}, {"name": "POSTGRES_PASSWORD", "at": ".github/workflows/deploy-docker-compose.yml:29"}, {"name": "SENTRY_DSN", "at": ".github/workflows/deploy-docker-compose.yml:30"}]}` | `[{"root": ".", "argv": ["docker", "compose", "-f", "compose.yml", "-f", "compose.deploy.yml", "build"], "declared_in": ".github/workflows/deploy-docker-compose.yml:37"}, {"root": ".", "argv": ["docker", "compose", "-f", "compose.yml", "-f", "compose.deploy.yml", "run", "--rm", "backend", "bash", "scripts/prestart.sh"], "declared_in": ".github/workflows/deploy-docker-compose.yml:39"}]` | not measured |  |  | 443 | compose.deploy.yml:9 |  |  |  |  |  |  |  | yes | `[{"service": "proxy", "port": 80, "port_in": "compose.deploy.yml:7"}, {"service": "proxy", "port": 443, "port_in": "compose.deploy.yml:9"}]` |
| starts |  |  |  | . | docker, compose, watch | project | dichiarato | development.md:61 | docker compose watch | The local start with synchronisation, written only in the documentation: it uses the develop.watch section of compose.override.yml, which copies the sources of the backend into the container and rebuilds the image when frontend or dependencies change. |  |  |  | `{"env": [{"name": "PROJECT_NAME", "at": "compose.yml:56"}, {"name": "SECRET_KEY", "at": "compose.yml:57"}, {"name": "FIRST_SUPERUSER", "at": "compose.yml:58"}, {"name": "FIRST_SUPERUSER_PASSWORD", "at": "compose.yml:59"}, {"name": "POSTGRES_PASSWORD", "at": "compose.yml:31"}]}` | `[{"root": ".", "argv": ["docker", "compose", "run", "--rm", "backend", "bash", "scripts/prestart.sh"], "declared_in": "development.md:60"}]` | not measured |  |  | 8000 | compose.override.yml:36 | yes |  |  |  |  |  | compose.override.yml:47 | yes |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | note | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROJECT_NAME | The name of the project: title of the API, subject and sender of the emails. | no | app | tests, starts, prepares, debug, release | backend/app/core/config.py:29 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yml:56", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy.yml:46", "how": "variable"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:21", "how": "variable"}]` | the code has no default, but the .env file of the root, kept in the repository, gives it a value in every local run and in the CI tests; the value was not read |  |
| SECRET_KEY | The key that signs the access tokens and the password reset tokens; the placeholder value is refused outside development. | yes | app | tests, starts, prepares, debug, release | backend/app/core/config.py:23 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yml:57", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy.yml:47", "how": "secret"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:22", "how": "secret"}]` | the code has no default, but the .env file of the root, kept in the repository, gives it a value in every local run and in the CI tests; the value was not read |  |
| DATABASE_URL | The address of PostgreSQL with user and password; in Compose it is built from POSTGRES_PASSWORD and points at the db service. | yes | app | tests, starts, prepares, debug, release | backend/app/core/config.py:31 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yml:64", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy.yml:45", "how": "secret"}]` | the code has no default, but the .env file of the root, kept in the repository, gives it a value in every local run and in the CI tests; the value was not read |  |
| POSTGRES_PASSWORD | The password of the postgres user of the db service: only the compose files read it, for the database container and for DATABASE_URL of the backend. | yes |  | tests, starts, prepares, release | compose.yml:31, compose.yml:64 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:29", "how": "secret"}]` | the code has no default, but the .env file of the root, kept in the repository, gives it a value in every local run and in the CI tests; the value was not read |  |
| FIRST_SUPERUSER | The email of the first superuser, created by the database preparation; the backend tests and the Playwright tests use it to log in. | no | app, frontend | tests, starts, prepares, debug, release | backend/app/core/config.py:65, frontend/tests/config.ts:18 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yml:58", "how": "reference"}, {"where": "compose", "at": "compose.override.yml:88", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy.yml:48", "how": "variable"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:23", "how": "variable"}]` | the code has no default, but the .env file of the root, kept in the repository, gives it a value in every local run and in the CI tests; the value was not read |  |
| FIRST_SUPERUSER_PASSWORD | The password of the first superuser; the placeholder value is refused outside development. | yes | app, frontend | tests, starts, prepares, debug, release | backend/app/core/config.py:66, frontend/tests/config.ts:19 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yml:59", "how": "reference"}, {"where": "compose", "at": "compose.override.yml:89", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy.yml:49", "how": "secret"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:24", "how": "secret"}]` | the code has no default, but the .env file of the root, kept in the repository, gives it a value in every local run and in the CI tests; the value was not read |  |
| FASTAPI_ENV | The environment: with development the private route is mounted, Sentry stays off and the placeholder secrets only give a warning. | no | app | tests, starts, prepares | backend/app/core/config.py:27 | no | backend/app/core/config.py:27 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.override.yml:66", "how": "literal"}, {"where": "script", "at": "backend/scripts/test.sh:6", "how": "literal"}, {"where": "script", "at": "scripts/generate-client.sh:7", "how": "literal"}]` | the .env file of the root gives it a value, not read: on that value depends whether a local run mounts the private route |  |
| API_V1_STR | The prefix of all the routes of the API. | no | app | tests, starts | backend/app/core/config.py:22 | no | backend/app/core/config.py:22 |  |  |  |
| ACCESS_TOKEN_EXPIRE_MINUTES | The lifetime of the access token. | no | app | starts | backend/app/core/config.py:25 | no | backend/app/core/config.py:25 |  |  |  |
| FRONTEND_HOST | The origin of the frontend: allowed by CORS and put in the links of the emails. | no | app | starts, release | backend/app/core/config.py:26 | no | backend/app/core/config.py:26 | `[{"where": "compose", "at": "compose.deploy.yml:50", "how": "reference"}]` |  |  |
| SENTRY_DSN | The address of the Sentry project: without it error reporting stays off and the backend starts all the same. | no | app | starts, release | backend/app/core/config.py:30 | no | backend/app/core/config.py:30 | `[{"where": "compose", "at": "compose.yml:65", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:30", "how": "variable"}]` |  | error reporting |
| SMTP_HOST | The host of the mail server: without it the emails stay off and the backend starts all the same; in the local stack it is Mailpit. | no | app | tests, starts, release | backend/app/core/config.py:45 | no | backend/app/core/config.py:45 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yml:60", "how": "reference"}, {"where": "compose", "at": "compose.override.yml:67", "how": "literal"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:25", "how": "variable"}]` | the .env file of the root gives it a value, not read; an empty value does not count, because the settings ignore empty variables (backend/app/core/config.py:19) | email sending |
| SMTP_PORT | The port of the mail server. | no | app | tests, starts | backend/app/core/config.py:44 | no | backend/app/core/config.py:44 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.override.yml:68", "how": "literal"}]` | the .env file of the root gives it a value, not read; an empty value does not count, because the settings ignore empty variables (backend/app/core/config.py:19) |  |
| SMTP_TLS | Whether the mail goes out with TLS. | no | app | tests, starts | backend/app/core/config.py:42 | no | backend/app/core/config.py:42 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.override.yml:69", "how": "literal"}]` | the .env file of the root gives it a value, not read; an empty value does not count, because the settings ignore empty variables (backend/app/core/config.py:19) |  |
| SMTP_SSL | Whether the mail goes out with SSL, when TLS is off. | no | app | starts | backend/app/core/config.py:43 | no | backend/app/core/config.py:43 |  |  |  |
| SMTP_USER | The user of the mail server, if it asks for one. | no | app | starts, release | backend/app/core/config.py:46 | no | backend/app/core/config.py:46 | `[{"where": "compose", "at": "compose.yml:61", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:26", "how": "variable"}]` |  |  |
| SMTP_PASSWORD | The password of the mail server, if it asks for one. | yes | app | starts, release | backend/app/core/config.py:47 | no | backend/app/core/config.py:47 | `[{"where": "compose", "at": "compose.yml:62", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:27", "how": "secret"}]` |  |  |
| EMAILS_FROM_EMAIL | The address of the sender: without it the emails stay off even with SMTP_HOST. | no | app | tests, starts, release | backend/app/core/config.py:48 | no | backend/app/core/config.py:48 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yml:63", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:28", "how": "variable"}]` | the .env file of the root gives it a value, not read; an empty value does not count, because the settings ignore empty variables (backend/app/core/config.py:19) | email sending |
| EMAILS_FROM_NAME | The name of the sender; when it is missing it is the name of the project. | no | app | starts | backend/app/core/config.py:49 | no | backend/app/core/config.py:54 |  |  |  |
| EMAIL_RESET_TOKEN_EXPIRE_HOURS | The hours the password reset link is valid for. | no | app | starts | backend/app/core/config.py:57 | no | backend/app/core/config.py:57 |  |  |  |
| EMAIL_TEST_USER | The email of the normal user the backend tests create and use. | no | app | tests | backend/app/core/config.py:64 | no | backend/app/core/config.py:64 |  |  |  |
| DOMAIN | The domain Traefik routes to the backend and, with adminer in front, to Adminer: only the compose files read it; compose.deploy.yml wants it set (compose.deploy.yml:41). | no |  | starts, release | compose.yml:44, compose.yml:84, compose.deploy.yml:41, compose.deploy.yml:50, compose.deploy.yml:53 | no | compose.yml:84 | `[{"where": "ci", "at": ".github/workflows/deploy-docker-compose.yml:20", "how": "variable"}]` |  |  |
| VITE_API_URL | The base address of the API, fixed when Vite builds or serves the frontend; empty means the same origin as the page. The test helper for the private API reads it too (frontend/tests/utils/privateApi.ts:7). | no | frontend | tests, starts, builds, release | frontend/src/main.tsx:18, frontend/tests/utils/privateApi.ts:7 | no | frontend/src/main.tsx:18 | `[{"where": "compose", "at": "compose.override.yml:91", "how": "literal"}, {"where": "ci", "at": ".github/workflows/deploy.yml:36", "how": "literal"}, {"where": "dockerfile", "at": "backend/Dockerfile:14", "how": "literal"}, {"where": "env file", "at": "frontend/.env", "how": "literal"}]` | the file frontend/.env, kept in the repository, gives it the local value, which Vite and the Playwright tests read; the value was not read |  |
| PLAYWRIGHT_BASE_URL | The page the Playwright tests open; when it is missing Playwright starts the Vite server and uses that. | no | frontend | tests | frontend/playwright.config.ts:4 | no | frontend/playwright.config.ts:4 | `[{"where": "compose", "at": "compose.override.yml:90", "how": "literal"}]` |  |  |
| MAILPIT_HOST | The HTTP address of Mailpit for the Playwright tests that read the recovery email: without it those tests fail. | no | frontend | tests | frontend/tests/utils/mailpit.ts:20, frontend/tests/utils/mailpit.ts:30 | yes |  | `[{"where": "env file", "at": "frontend/.env", "how": "literal"}, {"where": "compose", "at": "compose.override.yml:92", "how": "literal"}]` | outside Compose only the file frontend/.env, kept in the repository, gives it a value: Playwright loads it with dotenv (frontend/playwright.config.ts:2); the value was not read |  |
| CI | Tells Playwright it runs in CI: forbids test.only, retries twice, one worker, blob report. | no | frontend | tests | frontend/playwright.config.ts:19 | no |  | `[{"where": "compose", "at": "compose.override.yml:95", "how": "reference"}]` |  |  |
| PLAYWRIGHT_HTML_HOST | The address on which Playwright serves the HTML report from the container: Playwright reads it, no line of the project does. | no |  | tests | compose.override.yml:94 | no |  | `[{"where": "compose", "at": "compose.override.yml:94", "how": "literal"}]` |  |  |
| FASTAPI_CLOUD_TOKEN | The token for the release to FastAPI Cloud: only the fastapi deploy command of the Deploy workflow needs it. | yes |  | release | .github/workflows/deploy.yml:53 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy.yml:53", "how": "secret"}]` |  |  |
| FASTAPI_CLOUD_APP_ID | The id of the app on FastAPI Cloud, kept among the secrets of the repository: only the release needs it. | yes |  | release | .github/workflows/deploy.yml:54 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy.yml:54", "how": "secret"}]` |  |  |
| SMOKESHOW_AUTH_KEY | The key to publish the coverage report on Smokeshow: only the Smokeshow workflow needs it. | yes |  | release | .github/workflows/smokeshow.yml:47 | yes |  | `[{"where": "ci", "at": ".github/workflows/smokeshow.yml:47", "how": "secret"}]` |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| app | Frontend | form | createFileRoute("/login") | The Log In page with email and password: the first superuser, created by the database preparation (python app/initial_data.py), is the account a local run always has. | frontend/src/routes/login.tsx:35 | backend/app/api/routes/login.py:30 | `{"from": "seed", "env": ["FIRST_SUPERUSER", "FIRST_SUPERUSER_PASSWORD"], "at": "backend/app/core/db.py:33"}` | tests of frontend, Login with email and password, Current user data, Item list, Item creation, Item update, Item deletion, Theme choice, Profile update, Password change, Logout, User list, User creation from the Admin page, User update, User deletion | it is the only account that opens the Admin page; it cannot delete itself (users.py:137). The Playwright tests log in with it once and save the session (frontend/tests/auth.setup.ts:12) |  |
| app | Frontend | form | createFileRoute("/login") | The same page with a normal user the Playwright tests create through the private route, with random email and password. | frontend/src/routes/login.tsx:35 | backend/app/api/routes/login.py:30 | `{"from": "fixture", "env": [], "at": "frontend/tests/utils/privateApi.ts:17"}` | tests of frontend, Deletion of one's own account | the private route exists only with FASTAPI_ENV development (backend/app/api/main.py:13); email and password are made in the test (frontend/tests/utils/random.ts), not in a variable |  |
| app | Frontend | form | createFileRoute("/login") | The Log In page with a normal user created from the Sign Up page (frontend/src/routes/signup.tsx:42), without email confirmation. | frontend/src/routes/login.tsx:35 | backend/app/api/routes/login.py:30 | `{"from": "registration", "env": [], "at": "backend/app/api/routes/users.py:158"}` | Deletion of one's own account | registration itself redirects to /login without signing the user in (frontend/src/hooks/useAuth.ts:33) |  |
| app |  | token | @router.post("/login/access-token") | The API alone: email and password, as an OAuth2 form, give a JWT token to send as Bearer; the first superuser is the account that is always there. | backend/app/api/routes/login.py:23 | backend/app/api/deps.py:32 | `{"from": "seed", "env": ["FIRST_SUPERUSER", "FIRST_SUPERUSER_PASSWORD"], "at": "backend/app/core/db.py:33"}` | tests of app, Token check on API requests, Test email, Preview of the recovery email | the backend tests take the token of the superuser this way (backend/tests/utils/utils.py:22); the two routes of the test email and of the preview ask for a superuser and have no page |  |
| app |  | token | OAuth2PasswordBearer | The same token for the normal user of the backend tests, which create it with the email of EMAIL_TEST_USER and a random password. | backend/app/api/deps.py:16 | backend/app/api/deps.py:32 | `{"from": "fixture", "env": ["EMAIL_TEST_USER"], "at": "backend/tests/utils/user.py:42"}` | tests of app |  |  |
|  | Adminer | form | image: adminer | The login form of Adminer: it asks for server, user and password of the database, and PostgreSQL checks them. | compose.yml:35 |  | `{"from": "seed", "env": ["POSTGRES_PASSWORD"], "at": "compose.yml:31"}` | Database inspection with Adminer | the user is postgres and the database is app (compose.yml:23 and 32), the server is the db service; the database container creates the user at its first start with the password of POSTGRES_PASSWORD. No line of the project verifies the login: checked_at is missing | Postgres |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The machine the release with Docker Compose runs on is not a node. | deploy-docker-compose.yml only says runs-on: self-hosted: no file names the server, its system or the domain, which comes from the variable DOMAIN. |
| The provider of the outgoing mail has no name: the node is SMTP server. | SMTP_HOST, SMTP_USER and EMAILS_FROM_EMAIL are environment variables with no value in the code; only locally compose.override.yml points them at Mailpit. |
| The folder backend/app/frontend and the file frontend/openapi.json are members of no node. | A command produces them (vite build, scripts/generate-client.sh) and git ignores them: they are not in the commit. The first is the external node Built frontend folder, the second is only in the data of the arrow that generates the client. |
| The items of a user who deletes their own account have no deletion arrow. | DELETE /users/me deletes only the user (users.py:141): the items go by ondelete CASCADE and cascade_delete of the model (models.py:55 and 91), that is in the database and in the ORM, with no line of code of the route. |
| The passing of the data from the React Query cache to the pages has no arrows. | useQuery and useSuspenseQuery give the data to the components and invalidateQueries makes them read again: it is the behaviour of the library, not a call of the project. The keys currentUser, users and items are representations of User and Item. |
| The update of the password hash during the login has no arrow. | The write is in crud.authenticate (crud.py:55-59), inside the same call the read arrow cites: the route has no line of its own. |
| The 401 or 403 response that starts the return to the login is not an arrow from the backend. | It is the outcome of any call, caught by onError of QueryCache and MutationCache (main.tsx:31-38): no line ties one route to that handler. |
| Six routes have no page that calls them: POST /login/test-token, POST /password-recovery-html-content/{email}, GET /users/{user_id}, GET /items/{id}, POST /utils/test-email/, GET /utils/health-check/. | The generated client has the methods, but no file of frontend/src outside client uses them. The backend tests call test-token, GET /users/{user_id} and GET /items/{id}; Compose and the CI call the health check; the preview of the recovery email and the test email have no caller in the repository. |
| In the flow Docker Compose check in CI the arrow to Utils API is not a verified call to the route. | test-docker-compose.yml:26 asks for /api/v1/utils/health-check without the final slash, while the route is /health-check/ (routes/utils.py:29): whether a redirect to the route or the frontend served at / answers is decided by the framework at run time, and curl without -f does not fail the step in either case. |
| The flows of the repository maintenance workflows are not drawn: Issue Manager, Add to Project, Conflict detector, Guard Dependencies, Zizmor, Bump pre-commit hooks, Dependabot. | They serve the repository of the template on GitHub, not the product: they are in the members of Scripts and workflows (.github). Two have a schedule (cron in issue-manager.yml and bump-pre-commit-hooks.yml), which runs on GitHub Actions and not in the system: the product has no scheduled job. |
| hooks/post_gen_project.py is a member of Scripts and workflows but no flow uses it. | It is a hook of a project generator that rewrites the line endings of the .sh files: no file of the repository starts it. |
| Folders with no node: img, .agents, .claude, .vscode; documentation files at the root (README.md, development.md, deployment.md, deployment-docker-compose.md, CONTRIBUTING.md, release-notes.md). | Documentation and tooling: img holds the images of the README, .agents and .claude are instructions for assistants with symbolic links into .venv, .vscode is the debug configuration of the editor. |
| frontend/src/client and frontend/src/routeTree.gen.ts are generated code. | The first is the node API client, the second the route tree written by the TanStack Router plugin: they stay in the repository, but are not written by hand. |
| The app on FastAPI Cloud and the project on Sentry cannot be seen. | The app id, the token and the DSN are secrets or variables of the repository on GitHub: the code only names them. |
| The node Smokeshow has no registry id. | The id tried (smokeshow) is not in the service registry. |

### Of the graph

| what | class |
| --- | --- |
| every call of the front end to the API goes through the generated client: a page calls a static method (UsersService.readUserMe) and the method, in frontend/src/client/sdk.gen.ts, holds verb and URL; the client folder is generated and skipped as generated code, yet the join of a page to a route passes only through it | generated_client |
| the path of a route is in three places: settings.API_V1_STR (/api/v1, a setting with a default, read in main.py:35), the prefix of the router (APIRouter(prefix="/users")) and the decorator; login.py has no prefix and writes the whole tail in the decorator | router_prefix |
| the route POST /api/v1/private/users/ is mounted only when settings.FASTAPI_ENV is development (backend/app/api/main.py:13): it exists in the local stack and in the tests, not in a deploy, yet the checked-in client has PrivateService | conditional_route |
| authentication is not a call: a handler declares a parameter of type CurrentUser or SessionDep, or dependencies=[Depends(get_current_active_superuser)], and FastAPI calls deps.py before the handler | dependency_injection |
| the base URL of the API is import.meta.env.VITE_API_URL, fixed when Vite builds: empty in the image and in the deploy (same origin), http://backend:8000 in the Playwright container; its local value is in a file this reference does not open | address_from_environment |
| the pages are files: frontend/src/routeTree.gen.ts is written by the TanStack Router plugin of Vite from the names under frontend/src/routes; _layout is a pathless layout, so routes/_layout/items.tsx is the page /items; the string in createFileRoute repeats the id, not always the URL (/_layout/ is /) | file_based_routing |
| navigation is client side: links (RouterLink to=), navigate(), redirect() in beforeLoad and one window.location.href; the sidebar builds its links from a list of objects (AppSidebar.tsx:15-25) rendered in Main.tsx:48, so the target of a link is a variable | dynamic_target |
| the data of a page come from TanStack Query: a queryFn writes a cache key (currentUser, users, items), components read it through useQuery or useSuspenseQuery, mutations invalidate it; DeleteUser, DeleteItem and UserInformation call invalidateQueries() with no key, which reloads every key | framework_data |
| the link of the password recovery e-mail (backend/app/utils.py:73) is FRONTEND_HOST + /reset-password?token=: a string of the back end that names a page of the front end, with the host from a setting | cross_module_link |
| Mailpit's GET /api/v1/search (frontend/tests/utils/mailpit.ts:20) has the same prefix as the app's routes but is another system, at MAILPIT_HOST: joined to a route of the app it is false | forbidden_link |
| UsersService.createUser (POST /api/v1/users/) and PrivateService.createUser (POST /api/v1/private/users/) have the same method name, and both handlers are called create_user: a join by name alone is ambiguous | same_name_two_routes |
| six methods of the generated client have no caller in the app: testToken, recoverPasswordHtmlContent, readUserById, readItem, testEmail, healthCheck; their routes are entry points without a caller in the front end | unused_client_method |
| the back-end tests call the routes in process with TestClient, 53 calls with paths built as f"{settings.API_V1_STR}/users/{user_id}": they are listed as tests, not as joined callers | not_enumerated |
| .github/workflows/test-docker-compose.yml:26 curls /api/v1/utils/health-check without the final slash, while the route is /health-check/: whether it is answered by a redirect or falls to the front end served at / is decided by the framework at run time, so it is not joined | trailing_slash |
| app.frontend("/", directory=FRONTEND_DIR) serves a folder that is not in the repository (the Vite build); what it answers for a path that is neither a file nor under /api/v1, and so whether a page URL such as /items opened directly reaches the app, is the framework's behaviour and was not verified | framework_behaviour |
| GET /docs and GET /redoc are FastAPI's default pages (development.md names /docs): no line of the project writes them | framework_behaviour |
| an item is deleted with its owner by the database (ON DELETE CASCADE, models.py:91) and by the ORM (cascade_delete, models.py:55): DELETE /api/v1/users/me writes the table item with no line that names it | implicit_write |
| the table names user and item are not written in models.py: SQLModel takes them from the class names; they are written only in the first migration | implicit_name |
| the e-mail templates are read by a file name passed as a parameter (render_email_template(template_name=...)): the three names are literals in the three generate_ functions | wrapper_call |
| the SMTP server has no name and no address in the repository; in the local stack it is Mailpit; with SMTP_HOST or EMAILS_FROM_EMAIL unset, send_email fails an assert (utils.py:40) and only the route that creates a user checks emails_enabled first | note |
| PrivateUserCreate.is_verified is accepted by the private route and never used; crud.create_item is used only by the tests | note |
| frontend/index.html links /vite.svg as an icon and frontend/public has no such file | note |
| run_and_observe needs PostgreSQL, the migrations applied and the required settings (PROJECT_NAME, SECRET_KEY, DATABASE_URL, FIRST_SUPERUSER, FIRST_SUPERUSER_PASSWORD); with their placeholder values the back end starts only with FASTAPI_ENV=development; the e-mail flows need Mailpit; the UI tests need a built or served front end and a browser | needs_services |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| emails | The emails package has no tests. | packages/react-email holds only the templates (emails) and their components (ui): no test file, no runner among the dependencies. | no_tests |
| . | The root of the uv workspace (scripts) has no tests. | scripts/prepare_release.py and scripts/add_latest_release_date.py have no tests; backend/tests/scripts has only an empty __init__.py. | no_tests |
| . | The root of the uv workspace is not started. | It is a virtual root: it holds command-line scripts for the workflows and for the hooks (release, client generation, tests), not a service. | not_started |
| frontend | The frontend has only interface tests. | frontend/tests are Playwright tests; package.json has neither vitest nor jest, and no test file is under frontend/src. | no_unit_tests |
| fastapi-full-stack-template | The npm root has only interface tests, and not its own. | Its test and test:ui scripts forward to the Playwright tests of the frontend (package.json:11-12); the root has no sources. | no_unit_tests |
| emails | No debug command for the email preview, neither declared nor proposed. | The start is the email command of React Email: no file says which runtime it runs on nor how a debugger attaches to it, and a proposal would be guessed. | no_debug |
| fastapi-full-stack-template | No debug command for the npm root. | Its starts forward to the frontend and to the emails: the declared debug is the one of the frontend (.vscode/launch.json). | no_debug |
| frontend | The port of vite preview is written nowhere: the entry has port null. | frontend/package.json:10 writes only vite preview, vite.config.ts has no preview section and no other file names the port: the tool's default stays. | port_not_declared |
| app | The port of the debug configuration of the backend (uvicorn under debugpy) is not written: the entry has port null. | .vscode/launch.json:11-15 passes uvicorn only app.main:app and --reload: uvicorn's default port stays, which no file of the project ties to this start. | port_not_declared |
| app | Check and formatting of the backend: mypy app, ty check app, ruff check app, ruff format app --check (backend/scripts/lint.sh:6-9); ruff check app scripts --fix, ruff format app scripts (backend/scripts/format.sh:4-5). | Lint and format: none of the five kinds. | other_kind |
| frontend | Check and formatting of the frontend: the lint script, biome check --write --unsafe ... ./ (frontend/package.json:9). | Lint and format: none of the five kinds. | other_kind |
| emails | Check and formatting of the emails: the lint script, biome check --write --unsafe ... ./ (packages/react-email/package.json:8). | Lint and format: none of the five kinds. | other_kind |
| fastapi-full-stack-template | The lint script of the npm root, bun run --filter frontend lint (package.json:10); scripts/generate-client.sh:11 (bun run lint) and the pre-commit hook local-biome-check (npm run lint, .pre-commit-config.yaml:29) call it. | Lint and format: none of the five kinds. | other_kind |
| . | Commands of the uv root for checks and release: uv run prek run ... (.github/workflows/pre-commit.yml:62) and the hooks of .pre-commit-config.yaml; uv run python scripts/prepare_release.py prepare, current-version and release-notes (.github/workflows/prepare-release.yml:48, create-draft-release.yml:39-40); uv run python scripts/add_latest_release_date.py (.pre-commit-config.yaml:72); uv run fastapi deploy (.github/workflows/deploy.yml:51); uv run smokeshow upload backend/htmlcov (.github/workflows/smokeshow.yml:40); uv run coverage report --fail-under=90, from the backend folder (.github/workflows/test-backend.yml:44). | Checks, release and publication of reports: none of the five kinds. | other_kind |
| app | Of the .env file of the root the names of the variables were read, not the values: eleven names (FASTAPI_ENV, PROJECT_NAME, SECRET_KEY, FIRST_SUPERUSER, FIRST_SUPERUSER_PASSWORD, SMTP_HOST, EMAILS_FROM_EMAIL, SMTP_TLS, SMTP_PORT, POSTGRES_PASSWORD, DATABASE_URL), all in environment with set_in env file. | It is a file of values kept in the repository: the backend reads it as env_file (backend/app/core/config.py:18), the Playwright tests read it (frontend/tests/config.ts:8) and so does the debug configuration (.vscode/launch.json:18), and no test workflow sets those variables. The values are not in this reference: if they are placeholders, the backend starts only with FASTAPI_ENV=development (config.py:74-77), and which value FASTAPI_ENV has in that file was not read. | environment_file |
| frontend | Of the file frontend/.env the names of the variables were read, not the values: two names (VITE_API_URL, MAILPIT_HOST), both in environment with set_in env file. | It is a file of values kept in the repository: Vite reads it for the development server and for the build, Playwright loads it with dotenv (frontend/playwright.config.ts:2); development.md:43 says it points the frontend at the local backend, and the Deploy workflow overrides VITE_API_URL with an empty value (.github/workflows/deploy.yml:35-36). The addresses written there are not in this reference. | environment_file |
| frontend | Whether bunx playwright test, run from the frontend folder without Compose, reaches backend and Mailpit with the addresses of frontend/.env. | playwright.config.ts starts only the Vite server; backend, database and Mailpit must already run, and outside compose.override.yml VITE_API_URL and MAILPIT_HOST come from frontend/.env, whose values were not read. | not_established |
