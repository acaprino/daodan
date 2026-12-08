# Fastify Demo (`fastify-demo`)

Written by `python tests/references/case_pages.py` from the references in `examples/fastify-demo/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/fastify/demo |
| commit | 895908e4e706b896aa3991f3f6507617edddb1dd |
| licence | MIT |
| why | Official Fastify v5 Node.js and TypeScript reference application demonstrating plugin autoloading, TypeBox schema validation, cookie session authentication with role-based access control, Knex with MySQL and Postgrator SQL migrations, multipart task image uploads, Docker Compose, and Swagger UI API documentation. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 38 |
| flows | 18 |
| flow steps | 100 |
| modules | 1 |
| entry points | 88 |
| routes joined to callers | 50 |
| external calls | 9 |
| stores | 10 |
| declared commands | 18 |
| proposed commands | 2 |
| environment variables | 19 |
| of which secret | 3 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | where | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fastify Demo | altro |  |  |  | Official Fastify v5 TypeScript task management API with cookie sessions, role-based access control, MySQL persistence, local task image uploads, CSV export, Swagger UI, database scripts, and automated tests. | . | `[{"at": "package.json:2", "has": "\"name\": \"fastify-demo\""}, {"at": "README.md:1", "has": "Fastify Official Demo"}]` |  |  |  |  |  |  |  |
| API server | servizio o API |  | Fastify Demo |  | The Fastify HTTP server exposing the task management REST API, authentication, static uploads, and Swagger UI on port 3000. | src, @types, package.json, tsconfig.json, .env.example | `[{"at": "src/server.ts:32", "has": "const app = Fastify("}, {"at": "src/server.ts:70", "has": "process.env.PORT ?? 3000"}]` |  |  |  |  |  |  |  |
| Database | database |  | Fastify Demo | Mysql | The MySQL relational database schema defined by Postgrator SQL migrations, accessed via Knex and run locally with Docker Compose. | migrations, src/plugins/external/knex.ts, docker-compose.yml | `[{"at": "src/plugins/external/knex.ts:13", "has": "client: 'mysql2'"}, {"at": "docker-compose.yml:3", "has": "image: mysql:8.4"}]` |  |  |  |  |  |  |  |
| Database scripts | altro |  | Fastify Demo |  | Standalone TypeScript CLI scripts that create, migrate, seed, and drop the MySQL database. | scripts | `[{"at": "package.json:19", "has": "\"db:create\""}, {"at": "package.json:21", "has": "\"db:migrate\""}]` |  |  |  |  |  |  |  |
| Test suite | altro |  | Fastify Demo |  | Integration and unit tests built on node:test and fastify.inject covering routes, plugins, error handling, rate limiting, and scrypt hashing. | test | `[{"at": "package.json:15", "has": "\"test\": \"npm run db:seed && c8 npm run test:run\""}, {"at": "test/helper.ts:67", "has": "export async function build"}]` |  |  |  |  |  |  |  |
| Repository automation | altro |  | Fastify Demo |  | GitHub Actions workflows, Dependabot schedules, SonarCloud exclusions, ESLint rules, and npm installation settings. | .github, .sonarcloud.properties, eslint.config.js, .npmrc | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": "eslint.config.js:1", "has": "import neo from 'neostandard'"}]` |  |  |  |  |  |  |  |
| Server bootstrap | servizio o API |  | API server |  | Creates the Fastify instance, autoloads plugins and routes, configures CORS, Helmet, multipart limits, rate limiting, error and 404 handlers, graceful shutdown, and listens on TCP. | src/server.ts, src/app.ts, src/plugins/external/cors.ts, src/plugins/external/helmet.ts, src/plugins/external/multipart.ts, src/plugins/external/rate-limit.ts, src/plugins/external/sensible.ts | `[{"at": "src/app.ts:5", "has": "export default async function serviceApp"}, {"at": "src/server.ts:55", "has": "closeWithGrace("}]` |  |  |  |  |  |  |  |
| Home and API root routes | servizio o API |  | API server |  | Public root welcome endpoint and authenticated API greeting endpoint. | src/routes/home.ts, src/routes/api/index.ts | `[{"at": "src/routes/home.ts:19", "has": "Welcome to the official fastify demo!"}, {"at": "src/routes/api/index.ts:4", "has": "fastify.get('/',"}]` | GET /, GET /api |  |  |  |  |  |  |
| Authentication routes | servizio o API |  | API server |  | Validates email and password credentials, loads user roles, and establishes an authenticated session. | src/routes/api/auth/index.ts, src/schemas/auth.ts | `[{"at": "src/routes/api/auth/index.ts:10", "has": "'/login'"}, {"at": "src/schemas/auth.ts:4", "has": "export const CredentialsSchema"}]` | POST /api/auth/login |  |  |  |  |  |  |
| User routes | servizio o API |  | API server |  | Lets a signed-in user update their password under a 3-requests-per-minute rate limit and password complexity schema. | src/routes/api/users/index.ts, src/schemas/users.ts | `[{"at": "src/routes/api/users/index.ts:10", "has": "'/update-password'"}, {"at": "src/schemas/users.ts:10", "has": "export const UpdateCredentialsSchema"}]` | PUT /api/users/update-password |  |  |  |  |  |  |
| Task routes | servizio o API |  | API server |  | Authenticated endpoints for task CRUD, moderator task assignment, admin task deletion, task image upload/download/deletion, and gzipped CSV export. | src/routes/api/tasks/index.ts, src/schemas/tasks.ts, src/schemas/common.ts | `[{"at": "src/routes/api/tasks/index.ts:19", "has": "fastify.get("}, {"at": "src/routes/api/tasks/index.ts:308", "has": "'/download/csv'"}]` | GET /api/tasks, GET /api/tasks/:id, POST /api/tasks, PATCH /api/tasks/:id, DELETE /api/tasks/:id, POST /api/tasks/:id/assign, POST /api/tasks/:id/upload, GET /api/tasks/:filename/image, DELETE /api/tasks/:filename/image, GET /api/tasks/download/csv |  |  |  |  |  |  |
| Swagger UI | schermata |  | API server | Browser | Interactive OpenAPI v3 documentation interface served at /api/docs by @fastify/swagger and @fastify/swagger-ui. | src/plugins/external/swagger.ts | `[{"at": "src/plugins/external/swagger.ts:15", "has": "title: 'Fastify demo API'"}, {"at": "src/plugins/external/swagger.ts:28", "has": "routePrefix: '/api/docs'"}]` | GET /api/docs |  |  |  |  |  |  |
| Session and access control | autenticazione |  | API server |  | Cookie session plugin, /api/* authentication hook, moderator and admin role guards, and scrypt password hashing and comparison. | src/plugins/external/session.ts, src/routes/api/autohooks.ts, src/plugins/app/authorization.ts, src/plugins/app/password-manager.ts | `[{"at": "src/routes/api/autohooks.ts:9", "has": "if (!request.session.user)"}, {"at": "src/plugins/app/authorization.ts:12", "has": "function verifyAccess"}]` |  |  |  |  |  |  |  |
| Session | entità |  | API server | API server | Server-side @fastify/session record holding session.user (id, email, username, roles), referenced by a signed HTTP-only cookie. | src/plugins/external/session.ts, store:session/user | `[{"at": "src/plugins/external/session.ts:8", "has": "user: Auth"}, {"at": "src/plugins/external/session.ts:19", "has": "fastify.register(fastifySession,"}]` |  |  |  |  |  |  |  |
| Users repository | funzionalità |  | API server |  | Knex repository reading users and their joined roles and updating user password hashes. | src/plugins/app/users/users-repository.ts | `[{"at": "src/plugins/app/users/users-repository.ts:12", "has": "export function createUsersRepository"}]` |  |  |  |  |  |  |  |
| Tasks repository | funzionalità |  | API server |  | Knex repository paginating, finding, creating, updating, deleting, and streaming task rows. | src/plugins/app/tasks/tasks-repository.ts | `[{"at": "src/plugins/app/tasks/tasks-repository.ts:26", "has": "function createRepository"}]` |  |  |  |  |  |  |  |
| Uploaded task images | filesystem |  | API server |  | Local upload folder (uploads/tasks and uploads/tasks/temp) storing task image attachments, temporary rollback copies, and static files served under /uploads. | src/plugins/external/static.ts, src/plugins/app/file-manager.ts, src/plugins/app/tasks/tasks-file-manager.ts | `[{"at": "src/plugins/external/static.ts:14", "has": "prefix: `/${fastify.config.UPLOAD_DIRNAME}`"}, {"at": "src/plugins/app/tasks/tasks-file-manager.ts:23", "has": "const tempPath = path.join(uploadPath, 'temp')"}]` | GET /uploads/* |  |  |  |  |  |  |
| Health check | lavoro a orario |  | API server |  | Periodic monitor running every 5000 ms to check event-loop delay, memory limits, and MySQL responsiveness via SELECT 1. | src/plugins/external/under-pressure.ts | `[{"at": "src/plugins/external/under-pressure.ts:15", "has": "await fastify.knex.raw('SELECT 1')"}, {"at": "src/plugins/external/under-pressure.ts:24", "has": "healthCheckInterval: 5000"}]` |  |  |  |  |  |  |  |
| Environment configuration | filesystem |  | API server |  | Local .env file loaded by @fastify/env and tsx --env-file=.env; only the .env.example template is tracked in the repository. | src/plugins/external/env.ts, .env.example | `[{"at": "src/plugins/external/env.ts:93", "has": "dotenv: true"}, {"at": ".gitignore:79", "has": ".env"}]` |  |  |  |  |  |  |  |
| User | entità |  | Database | Database | SQL table storing user accounts with unique email, username, and scrypt password hash. | migrations/001.do.users.sql, migrations/001.undo.users.sql, store:mysql/users | `[{"at": "migrations/001.do.users.sql:1", "has": "CREATE TABLE users"}]` |  |  |  |  |  |  |  |
| Task | entità |  | Database | Database | SQL table storing tasks with name, author_id, optional assigned_user_id, optional image filename, and status. | migrations/002.do.tasks.sql, migrations/002.undo.tasks.sql, store:mysql/tasks | `[{"at": "migrations/002.do.tasks.sql:1", "has": "CREATE TABLE tasks"}]` |  |  |  |  |  |  |  |
| User task | entità |  | Database | Database | SQL join table linking users and tasks created by migration 003; not read or written by application code. | migrations/003.do.user_tasks.sql, migrations/003.undo.user_tasks.sql, store:mysql/user_tasks | `[{"at": "migrations/003.do.user_tasks.sql:1", "has": "CREATE TABLE user_tasks"}]` |  |  |  |  |  |  |  |
| Role | entità |  | Database | Database | SQL table storing named authorization roles (basic, moderator, admin). | migrations/004.do.roles.sql, migrations/004.undo.roles.sql, store:mysql/roles | `[{"at": "migrations/004.do.roles.sql:1", "has": "CREATE TABLE roles"}]` |  |  |  |  |  |  |  |
| User role | entità |  | Database | Database | SQL join table assigning roles to users with cascading deletes. | migrations/005.do.user_roles.sql, migrations/005.undo.user_roles.sql, store:mysql/user_roles | `[{"at": "migrations/005.do.user_roles.sql:1", "has": "CREATE TABLE user_roles"}]` |  |  |  |  |  |  |  |
| Schema version | entità |  | Database | Database | Postgrator tracking table recording applied SQL migrations. | scripts/migrate.ts, store:mysql/schemaversion | `[{"at": "scripts/migrate.ts:38", "has": "schemaTable: 'schemaversion'"}]` |  |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow that starts MySQL 8.4, installs dependencies, type-checks, lints, migrates, and runs tests on Node.js 22 and 24. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:27", "has": "build-and-test:"}, {"at": ".github/workflows/ci.yml:89", "has": "npm run db:migrate && npm run test"}]` |  |  |  |  |  |  |  |
| Lock threads workflow | lavoro a orario |  | Repository automation | Github Actions | Monthly scheduled and manually dispatchable workflow delegating issue and PR locking to fastify/workflows. | .github/workflows/lock-threads.yml | `[{"at": ".github/workflows/lock-threads.yml:5", "has": "cron: '0 0 1 * *'"}, {"at": ".github/workflows/lock-threads.yml:19", "has": "fastify/workflows/.github/workflows/lock-threads.yml"}]` |  |  |  |  |  |  |  |
| Dependency update settings | altro |  | Repository automation |  | Dependabot configuration scheduling weekly update checks for GitHub Actions and npm dependencies. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: \"github-actions\""}, {"at": ".github/dependabot.yml:18", "has": "package-ecosystem: \"npm\""}]` |  |  |  |  |  |  |  |
| SonarCloud settings | altro |  | Repository automation |  | SonarCloud configuration excluding tests and the seed script from static analysis. | .sonarcloud.properties | `[{"at": ".sonarcloud.properties:1", "has": "sonar.exclusions=test/**/*,scripts/seed-database.ts"}]` |  |  |  |  |  |  |  |
| Fastify reusable lock-threads workflow | servizio o API | unseen |  |  | Reusable workflow hosted in fastify/workflows that locks inactive issues and pull requests. |  | `[{"at": ".github/workflows/lock-threads.yml:19", "has": "fastify/workflows/.github/workflows/lock-threads.yml"}]` |  | GitHub repository fastify/workflows (.github/workflows/lock-threads.yml) | .github/workflows/lock-threads.yml:19 |  |  |  |  |
| API user | attore | external |  |  | Person or HTTP client calling the API endpoints (as anonymous, basic, moderator, or admin user) or browsing Swagger UI. |  | `[{"at": "src/routes/api/auth/index.ts:10", "has": "'/login'"}, {"at": "README.md:81", "has": "http://localhost:3000/api/docs"}]` |  |  | src/routes/api/auth/index.ts:10, README.md:81 |  |  |  |  |
| Developer | attore | external |  |  | Engineer who runs Docker Compose, database scripts, builds, tests, starts the server, or pushes commits. |  | `[{"at": "README.md:31", "has": "docker compose up"}, {"at": "package.json:14", "has": "\"dev\":"}]` |  |  | README.md:31, package.json:14 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser used to view Swagger UI at /api/docs or call HTTP endpoints. |  | `[{"at": "README.md:70", "has": "view it in the browser"}, {"at": "src/plugins/external/swagger.ts:28", "has": "routePrefix: '/api/docs'"}]` |  |  | README.md:70, README.md:81, src/plugins/external/swagger.ts:28 |  |  |  |  |
| Mysql | database | external |  |  | MySQL 8.4 database server storing users, roles, tasks, and migration state. |  | `[{"at": "docker-compose.yml:3", "has": "image: mysql:8.4"}, {"at": "src/plugins/external/knex.ts:13", "has": "client: 'mysql2'"}]` |  |  | docker-compose.yml:3, src/plugins/external/knex.ts:13, scripts/migrate.ts:12, .github/workflows/ci.yml:37 | mysql | provider | relational database server | TCP SQL connections via mysql2 and Knex |
| Docker Hub | altro | external |  |  | Default container registry supplying the mysql:8.4 image for local development and CI. |  | `[{"at": "docker-compose.yml:3", "has": "image: mysql:8.4"}, {"at": ".github/workflows/ci.yml:37", "has": "image: mysql:8.4"}]` |  |  | docker-compose.yml:3, .github/workflows/ci.yml:37 | docker-hub | provider | container image registry | image pull of mysql:8.4 by Docker Compose and GitHub Actions |
| Github Actions | servizio o API | external |  |  | Runs the CI test matrix and the monthly lock-threads workflow. |  | `[{"at": ".github/workflows/ci.yml:30", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/lock-threads.yml:4", "has": "schedule:"}]` |  |  | .github/workflows/ci.yml:30, .github/workflows/lock-threads.yml:4 | github.actions | provider | CI and workflow runner | workflow files triggered on push, pull request, schedule, and manual dispatch |
| Dependabot | servizio o API | external |  |  | GitHub bot opening pull requests for npm packages and GitHub Actions updates. |  | `[{"at": ".github/dependabot.yml:2", "has": "updates:"}]` |  |  | .github/dependabot.yml:2 | dependabot | provider | automated dependency updates | weekly manifest and workflow checks configured in .github/dependabot.yml |
| SonarCloud | servizio o API | external |  |  | External static analysis service configured to exclude tests and the database seed script. |  | `[{"at": ".sonarcloud.properties:1", "has": "sonar.exclusions="}]` |  |  | .sonarcloud.properties:1 | sonarcloud | provider | static code quality analysis | exclusions properties file read during external analysis runs |

## 4. Flows

### User sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API user, Authentication routes, Users repository, User, Role, User role, Session and access control, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication routes | POST /api/auth/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | session stores user identity and roles |
| returned value | API user | 200 with session cookie on valid credentials, or 401 on invalid credentials |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Authentication routes | email and password credentials on POST /api/auth/login | attiva | src/routes/api/auth/index.ts:10 | '/login' |
| 2 | Authentication routes | Users repository | email lookup within a database transaction | chiama | src/routes/api/auth/index.ts:30 | usersRepository.findByEmail(email, trx) |
| 3 | User | Users repository | user id, username, email, and stored password hash | legge | src/plugins/app/users/users-repository.ts:17 | (trx ?? knex)('users') |
| 4 | Authentication routes | Session and access control | submitted password and stored scrypt hash for verification | chiama | src/routes/api/auth/index.ts:33 | passwordManager.compare( |
| 5 | Authentication routes | Users repository | role lookup by user email | chiama | src/routes/api/auth/index.ts:38 | usersRepository.findUserRolesByEmail(email, trx) |
| 6 | Role | Users repository | role names | legge | src/plugins/app/users/users-repository.ts:32 | trx('roles') |
| 7 | User role | Users repository | user-to-role links | legge | src/plugins/app/users/users-repository.ts:34 | .join('user_roles', |
| 8 | Users repository | Authentication routes | user account and role names | trasferisce | src/routes/api/auth/index.ts:38 | const roles = await usersRepository.findUserRolesByEmail(email, trx) |
| 9 | Authentication routes | Session | authenticated user profile and role names saved to session | scrive | src/routes/api/auth/index.ts:47 | await request.session.save() |
| 10 | Authentication routes | API user | signed HTTP-only session cookie and JSON login status | trasferisce | src/routes/api/auth/index.ts:49 | return { success: true } |

### Password update

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API user, Session and access control, Session, User routes, Users repository, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User routes | PUT /api/users/update-password (rate-limited to 3 per minute) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | stored password hash replaced |
| returned value | API user | 200 confirmation, 400 on invalid or identical password, 401 on wrong current password, or 429 on rate limit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Session and access control | PUT /api/users/update-password with session cookie and password payload | attiva | src/routes/api/autohooks.ts:4 | fastify.addHook('onRequest' |
| 2 | Session | Session and access control | signed-in user identity | legge | src/routes/api/autohooks.ts:9 | if (!request.session.user) |
| 3 | Session and access control | User routes | authenticated request passed past onRequest guard | chiama | src/routes/api/users/index.ts:10 | '/update-password' |
| 4 | Session | User routes | email of the signed-in user | legge | src/routes/api/users/index.ts:36 | const { email } = request.session.user |
| 5 | User routes | Users repository | lookup of current user by session email | chiama | src/routes/api/users/index.ts:38 | usersRepository.findByEmail(email) |
| 6 | User | Users repository | stored user record and current password hash | legge | src/plugins/app/users/users-repository.ts:17 | (trx ?? knex)('users') |
| 7 | User routes | Session and access control | current password check and new password scrypt hashing | chiama | src/routes/api/users/index.ts:58 | passwordManager.hash(newPassword) |
| 8 | User routes | Users repository | new scrypt hash for the user email | chiama | src/routes/api/users/index.ts:59 | usersRepository.updatePassword(email, hashedPassword) |
| 9 | Users repository | User | updated password column | scrive | src/plugins/app/users/users-repository.ts:27 | .update({ password: hashedPassword }) |
| 10 | User routes | API user | confirmation message or 400/401/429 error response | trasferisce | src/routes/api/users/index.ts:61 | Password updated successfully |

### API request authentication and role authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | API user, Session and access control, Session, Home and API root routes, Task routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Session and access control | onRequest hook across /api/* and preHandler role guards |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API user | 401 without session, 403 without moderator/admin role, or request proceeds to route handler |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Session and access control | HTTP request to any /api/* route other than /api/auth/login | attiva | src/routes/api/autohooks.ts:5 | request.url.startsWith('/api/auth/login') |
| 2 | Session | Session and access control | session user and role list | legge | src/plugins/app/authorization.ts:13 | this.session.user.roles.includes(role) |
| 3 | Session and access control | Home and API root routes | authenticated request to GET /api | chiama | src/routes/api/index.ts:4 | fastify.get('/', ({ session |
| 4 | Session and access control | Task routes | authenticated and role-checked request to /api/tasks/* | chiama | src/routes/api/tasks/index.ts:129 | request.isAdmin(reply) |
| 5 | Session and access control | API user | 401 unauthorized or 403 forbidden response when checks fail | trasferisce | src/routes/api/autohooks.ts:10 | reply.unauthorized( |

### Service welcome check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Home and API root routes, Session and access control, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home and API root routes | GET / and GET /api |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API user | 200 JSON welcome message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Home and API root routes | public GET / request | attiva | src/routes/home.ts:8 | '/', |
| 2 | API user | Session and access control | authenticated GET /api request | attiva | src/routes/api/autohooks.ts:4 | fastify.addHook('onRequest' |
| 3 | Session | Session and access control | signed-in session user | legge | src/routes/api/autohooks.ts:9 | if (!request.session.user) |
| 4 | Session and access control | Home and API root routes | authenticated request to GET /api | chiama | src/routes/api/index.ts:4 | fastify.get('/', ({ session |
| 5 | Session | Home and API root routes | username for personalized greeting | legge | src/routes/api/index.ts:7 | session.user.username |
| 6 | Home and API root routes | API user | JSON welcome or greeting message | trasferisce | src/routes/home.ts:19 | Welcome to the official fastify demo! |

### API documentation browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Swagger UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Swagger UI | GET /api/docs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Swagger UI | interactive Swagger UI displaying tagged API endpoints |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Swagger UI | opening of /api/docs in the browser | attiva | src/plugins/external/swagger.ts:28 | routePrefix: '/api/docs' |
| 2 | Swagger UI | API user | interactive OpenAPI v3 specification and explorer page | trasferisce | src/plugins/external/swagger.ts:15 | title: 'Fastify demo API' |

### Task creation, listing, and update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Session and access control, Session, Task routes, Tasks repository, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Task routes | GET /api/tasks, GET /api/tasks/:id, POST /api/tasks, PATCH /api/tasks/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | task row created or updated |
| returned value | API user | 201 with task id, 200 with task(s), or 404 when not found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Session and access control | requests to GET/POST /api/tasks and GET/PATCH /api/tasks/:id | attiva | src/routes/api/autohooks.ts:4 | fastify.addHook('onRequest' |
| 2 | Session | Session and access control | signed-in session user | legge | src/routes/api/autohooks.ts:9 | if (!request.session.user) |
| 3 | Session and access control | Task routes | authenticated task request | chiama | src/routes/api/tasks/index.ts:19 | fastify.get( |
| 4 | Session | Task routes | author_id of the signed-in user on task creation | legge | src/routes/api/tasks/index.ts:77 | author_id: request.session.user.id |
| 5 | Task routes | Tasks repository | pagination query, task id lookup, creation payload, or patch fields | chiama | src/routes/api/tasks/index.ts:81 | tasksRepository.create(newTask) |
| 6 | Tasks repository | Task | inserted or updated task row | scrive | src/plugins/app/tasks/tasks-repository.ts:79 | knex<Task>('tasks').insert(newTask) |
| 7 | Task | Tasks repository | filtered paginated task list or single task row | legge | src/plugins/app/tasks/tasks-repository.ts:34 | .knex<Task & { total: number }>('tasks') |
| 8 | Tasks repository | Task routes | created task id, paginated results, or task record | trasferisce | src/routes/api/tasks/index.ts:31 | return tasksRepository.paginate(request.query) |
| 9 | Task routes | API user | JSON task payload, paginated list, or 404 not found | trasferisce | src/routes/api/tasks/index.ts:85 | return { id } |

### Task image upload, retrieval, and deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Session and access control, Session, Task routes, Tasks repository, Task, Uploaded task images |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Task routes | POST /api/tasks/:id/upload, GET /api/tasks/:filename/image, DELETE /api/tasks/:filename/image |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | task filename column set or cleared transactionally |
| state change | Uploaded task images | image file saved, replaced with temp rollback, or removed from uploads/tasks |
| returned value | API user | 200 confirmation or image bytes, 204 on delete, or 400/404 on validation or missing resource |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Session and access control | multipart image upload, image GET, or image DELETE request | attiva | src/routes/api/autohooks.ts:4 | fastify.addHook('onRequest' |
| 2 | Session | Session and access control | signed-in session user | legge | src/routes/api/autohooks.ts:9 | if (!request.session.user) |
| 3 | Session and access control | Task routes | authenticated image route request | chiama | src/routes/api/tasks/index.ts:177 | '/:id/upload' |
| 4 | Task routes | Tasks repository | task lookup, filename update, or filename clearing inside transaction | chiama | src/routes/api/tasks/index.ts:225 | tasksRepository.update(id, { filename: newFilename }, trx) |
| 5 | Task | Tasks repository | existing task and filename | legge | src/plugins/app/tasks/tasks-repository.ts:72 | .knex<Task>('tasks') |
| 6 | Tasks repository | Task | updated or nulled task filename | scrive | src/plugins/app/tasks/tasks-repository.ts:98 | .update({ filename: value }) |
| 7 | Task routes | Uploaded task images | JPEG or PNG image written, temporarily moved on replace, or unlinked on delete | scrive | src/routes/api/tasks/index.ts:227 | tasksFileManager.upload(newFilename, file) |
| 8 | Uploaded task images | Task routes | stored task image file sent via reply.sendFile | legge | src/routes/api/tasks/index.ts:263 | return reply.sendFile( |
| 9 | Task routes | API user | upload confirmation, binary image stream, or 204 deletion response | trasferisce | src/routes/api/tasks/index.ts:229 | File uploaded successfully |

### Task CSV export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | API user, Session and access control, Session, Task routes, Tasks repository, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Task routes | GET /api/tasks/download/csv |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | API user | application/gzip download of tasks.csv.gz |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Session and access control | GET /api/tasks/download/csv request | attiva | src/routes/api/autohooks.ts:4 | fastify.addHook('onRequest' |
| 2 | Session | Session and access control | signed-in session user | legge | src/routes/api/autohooks.ts:9 | if (!request.session.user) |
| 3 | Session and access control | Task routes | authenticated export request | chiama | src/routes/api/tasks/index.ts:308 | '/download/csv' |
| 4 | Task routes | Tasks repository | stream request for all task rows | chiama | src/routes/api/tasks/index.ts:319 | tasksRepository.createStream() |
| 5 | Task | Tasks repository | streamed task rows | legge | src/plugins/app/tasks/tasks-repository.ts:110 | knex.select('*').from('tasks').stream() |
| 6 | Tasks repository | Task routes | database query stream | trasferisce | src/routes/api/tasks/index.ts:319 | const queryStream = tasksRepository.createStream() |
| 7 | Task routes | API user | gzipped tasks.csv.gz attachment stream | trasferisce | src/routes/api/tasks/index.ts:332 | queryStream.pipe(csvTransform).pipe(createGzip()) |

### Privileged task assignment and deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | API user, Session and access control, Session, Task routes, Tasks repository, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Task routes | POST /api/tasks/:id/assign (moderator) and DELETE /api/tasks/:id (admin) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | task assignee changed or task row deleted |
| returned value | API user | 200 updated task, 204 deleted, 403 when lacking role, or 404 when missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Session and access control | POST /api/tasks/:id/assign or DELETE /api/tasks/:id request | attiva | src/routes/api/tasks/index.ts:157 | request.isModerator(reply) |
| 2 | Session | Session and access control | user role list checked for moderator or admin role | legge | src/plugins/app/authorization.ts:13 | this.session.user.roles.includes(role) |
| 3 | Session and access control | Task routes | authorized moderator or admin request | chiama | src/routes/api/tasks/index.ts:129 | request.isAdmin(reply) |
| 4 | Task routes | Tasks repository | task lookup, assigned_user_id update, or task deletion by id | chiama | src/routes/api/tasks/index.ts:168 | tasksRepository.update(id, { assigned_user_id: userId ?? null }) |
| 5 | Task | Tasks repository | existing task record | legge | src/plugins/app/tasks/tasks-repository.ts:67 | (trx ?? knex)<Task>('tasks').where({ id }).first() |
| 6 | Tasks repository | Task | updated assigned_user_id or deleted task row | scrive | src/plugins/app/tasks/tasks-repository.ts:104 | knex<Task>('tasks').where({ id }).delete() |
| 7 | Task routes | API user | updated task JSON, 204 no content, or 403/404 error | trasferisce | src/routes/api/tasks/index.ts:137 | reply.code(204).send(null) |

### Session user identity copy

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | User, Role, User role, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Session | POST /api/auth/login copies identity and roles from MySQL into the in-memory session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | cached snapshot of user identity and roles kept until session expiration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Session | user id, email, and username copied at sign-in | stessa informazione | src/routes/api/auth/index.ts:40 | request.session.user = { |
| 2 | Role | Session | role names cached in session at sign-in | stessa informazione | src/routes/api/auth/index.ts:44 | roles: roles.map((role) => role.name) |
| 3 | User role | Session | user-to-role membership snapshot cached in session | stessa informazione | src/routes/api/auth/index.ts:38 | findUserRolesByEmail(email, trx) |

### Server startup and graceful shutdown

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Server bootstrap, Environment configuration, Database, Mysql, Uploaded task images, Swagger UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server bootstrap | src/server.ts init() via npm run dev or npm run start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server bootstrap | Fastify server listening on PORT (default 3000) with closeWithGrace handler installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Server bootstrap | npm run dev or npm run start command | attiva | package.json:14 | tsx --env-file=.env ./src/server.ts |
| 2 | Environment configuration | Server bootstrap | validated database, cookie, rate-limit, and upload settings from .env and process.env | legge | src/plugins/external/env.ts:93 | dotenv: true |
| 3 | Server bootstrap | Database | Knex MySQL connection pool creation and onClose teardown registration | chiama | src/plugins/external/knex.ts:26 | fastify.decorate('knex', knex(opts)) |
| 4 | Database | Mysql | pooled MySQL2 client connections | chiama | src/plugins/external/knex.ts:13 | client: 'mysql2' |
| 5 | Server bootstrap | Uploaded task images | creation of uploads, uploads/tasks, and uploads/tasks/temp folders if missing | scrive | src/plugins/app/tasks/tasks-file-manager.ts:25 | fileManager.ensureDir(uploadPath) |
| 6 | Server bootstrap | Swagger UI | registration of OpenAPI generator and /api/docs UI routes | chiama | src/plugins/external/swagger.ts:27 | fastify.register(fastifySwaggerUi, |

### Periodic health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Health check, Database, Mysql |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Health check | healthCheckInterval every 5000 ms in @fastify/under-pressure |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Health check | marks server healthy or triggers 503 Service Unavailable with retry-after 50s |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Health check | Database | SELECT 1 liveness query every 5000 ms | chiama | src/plugins/external/under-pressure.ts:15 | await fastify.knex.raw('SELECT 1') |
| 2 | Database | Mysql | SQL ping over Knex pool | chiama | src/plugins/external/knex.ts:13 | client: 'mysql2' |

### Local database container startup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Database, Docker Hub, Mysql |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database | docker compose up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mysql | MySQL 8.4 listening on port 3306 with persistent db_data volume |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Database | docker compose up command | attiva | README.md:31 | docker compose up |
| 2 | Database | Docker Hub | pull of mysql:8.4 image | usa | docker-compose.yml:3 | image: mysql:8.4 |
| 3 | Database | Mysql | container start exposing port 3306 with volume db_data | attiva | docker-compose.yml:10 | - 3306:3306 |

### Database setup, migration, and seeding

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Developer, Database scripts, Environment configuration, Session and access control, Database, Mysql, Schema version, User, Role, User role |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database scripts | npm run db:create, db:migrate, db:seed, db:drop |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | MySQL database created, migrated to latest SQL version, seeded, or dropped |
| state change | Schema version | applied migration versions recorded by Postgrator |
| state change | User | basic, moderator, and admin users seeded |
| state change | Role | basic, moderator, and admin roles seeded |
| state change | User role | hierarchical user-role assignments seeded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Database scripts | npm run db:create, db:migrate, db:seed, or db:drop | attiva | package.json:21 | "db:migrate": |
| 2 | Environment configuration | Database scripts | MYSQL_* connection settings and CAN_*_DATABASE safety flags from .env | legge | scripts/migrate.ts:14 | host: process.env.MYSQL_HOST |
| 3 | Database scripts | Session and access control | scryptHash call to hash seeded user password | chiama | scripts/seed-database.ts:2 | import { scryptHash } |
| 4 | Database scripts | Database | database creation, drop, table truncation, and Postgrator migration execution | scrive | scripts/migrate.ts:41 | await postgrator.migrate() |
| 5 | Database | Mysql | DDL and DML statements over mysql2 connection | scrive | scripts/create-database.ts:26 | CREATE DATABASE IF NOT EXISTS |
| 6 | Database scripts | Schema version | applied migration records | scrive | scripts/migrate.ts:38 | schemaTable: 'schemaversion' |
| 7 | Database scripts | User | seeded basic, moderator, and admin user rows | scrive | scripts/seed-database.ts:50 | const users = [ |
| 8 | Database scripts | Role | seeded basic, moderator, and admin role rows | scrive | scripts/seed-database.ts:70 | INSERT INTO roles |
| 9 | Database scripts | User role | hierarchical role assignments for seeded users | scrive | scripts/seed-database.ts:80 | INSERT INTO user_roles |

### Continuous integration build and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, Docker Hub, Mysql, Database scripts, Test suite, API server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | push to main, next, or v* branches, or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | pass or fail of type-check, lint, migration, and integration test suite across Node 22 and 24 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to main, next, or v* branches, or pull request | attiva | .github/workflows/ci.yml:3 | on: |
| 2 | Github Actions | CI workflow | matrix job for Node.js 22 and 24 | attiva | .github/workflows/ci.yml:33 | node-version: [22, 24] |
| 3 | CI workflow | Docker Hub | pull of mysql:8.4 service container image | usa | .github/workflows/ci.yml:37 | image: mysql:8.4 |
| 4 | CI workflow | Mysql | MySQL 8.4 service container started on port 3306 | attiva | .github/workflows/ci.yml:39 | - 3306:3306 |
| 5 | CI workflow | Database scripts | db:migrate and db:seed execution before tests | attiva | .github/workflows/ci.yml:89 | npm run db:migrate && npm run test |
| 6 | CI workflow | Test suite | test run with c8 coverage via npm run test | attiva | .github/workflows/ci.yml:89 | npm run db:migrate && npm run test |
| 7 | Test suite | API server | in-process Fastify instance boot and HTTP route injections | chiama | test/helper.ts:70 | app.register(fp(serviceApp), config()) |

### Scheduled thread locking

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Lock threads workflow, Fastify reusable lock-threads workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Lock threads workflow | cron 0 0 1 * * (first day of every month at 00:00 UTC) and workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Fastify reusable lock-threads workflow | locks inactive GitHub issues and pull requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Lock threads workflow | monthly schedule on the 1st at 00:00 UTC or manual workflow_dispatch | attiva | .github/workflows/lock-threads.yml:5 | cron: '0 0 1 * *' |
| 2 | Lock threads workflow | Fastify reusable lock-threads workflow | invocation with issues and pull-requests write permissions | chiama | .github/workflows/lock-threads.yml:19 | fastify/workflows/.github/workflows/lock-threads.yml |

### Weekly dependency update check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependency update settings, Dependabot, Fastify Demo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | weekly Dependabot schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Dependabot | pull requests updating npm packages and GitHub Actions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Dependabot | weekly schedule, cooldown, groups, and ignored packages | legge | .github/dependabot.yml:9 | interval: "weekly" |
| 2 | Fastify Demo | Dependabot | package.json and .github/workflows/* dependency versions | legge | .github/dependabot.yml:18 | package-ecosystem: "npm" |

### Static quality scan configuration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | SonarCloud settings, SonarCloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | SonarCloud | external SonarCloud scan reading .sonarcloud.properties |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | SonarCloud | static analysis report excluding test/**/* and scripts/seed-database.ts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SonarCloud settings | SonarCloud | exclusion patterns for tests and seed script | legge | .sonarcloud.properties:1 | sonar.exclusions=test/**/*,scripts/seed-database.ts |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fastify-demo | module | service |  | yes | . | npm | package.json |  | typescript, javascript, sql | `[{"tool": "node", "version": "22", "declared_in": ".github/workflows/ci.yml:33"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/ci.yml:33"}]` | nodejs, typescript, javascript, sql, fastify, fastify-autoload, fastify-cookie, fastify-cors, fastify-env, fastify-helmet, fastify-multipart, fastify-rate-limit, fastify-sensible, fastify-session, fastify-static, fastify-swagger, fastify-swagger-ui, fastify-type-provider-typebox, fastify-under-pressure, fastify-plugin, typebox, ajv, knex, mysql, mysql2, postgrator, close-with-grace, csv-stringify, sanitize-filename, pino, pino-pretty, node-test, tsx, c8, eslint, neostandard, docker-compose, github.actions, dependabot, sonarcloud | `{"command": "npm run dev", "declared_in": "package.json:14", "port": 3000}` | `{"command": "npm run build", "declared_in": "package.json:12"}` | `{"command": "npm run test", "declared_in": "package.json:15", "runner": "node:test"}` | Fastify reference REST API for task management with cookie sessions, role-based access, MySQL through Knex, file uploads and Swagger documentation. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | docker-compose.yml:3, package.json:58, src/plugins/external/knex.ts:13, .github/workflows/ci.yml:37 | mysql | src/plugins/external/knex.ts:26, src/plugins/external/under-pressure.ts:15, src/plugins/app/users/users-repository.ts::createUsersRepository, src/plugins/app/tasks/tasks-repository.ts::createRepository, scripts/create-database.ts::createDatabase, scripts/drop-database.ts::dropDatabase, scripts/migrate.ts::doMigration, scripts/seed-database.ts::seed |
|  | altro | docker-compose.yml:3, .github/workflows/ci.yml:37 | docker-hub | docker-compose.yml, .github/workflows/ci.yml |
|  | servizio o API | .github/workflows/ci.yml:30, .github/workflows/lock-threads.yml:19 | github.actions | .github/workflows/ci.yml, .github/workflows/lock-threads.yml |
|  | servizio o API | .github/dependabot.yml:2 | dependabot | .github/dependabot.yml |
|  | servizio o API | .sonarcloud.properties:1 | sonarcloud | .sonarcloud.properties |
| Fastify reusable lock-threads workflow | servizio o API | .github/workflows/lock-threads.yml:19 |  | .github/workflows/lock-threads.yml |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at | prefix_at | auth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | fastify-demo | GET | / | '/' | src/routes/home.ts:18 | src/routes/home.ts:8 |  |  |
|  | fastify-demo | GET | /api | '/' | src/routes/api/index.ts:4 | src/routes/api/index.ts:4 | src/app.ts:28 | session (src/routes/api/autohooks.ts:9) |
|  | fastify-demo | POST | /api/auth/login | '/login' | src/routes/api/auth/index.ts:26 | src/routes/api/auth/index.ts:10 | src/app.ts:28 | public (exempted at src/routes/api/autohooks.ts:5) |
|  | fastify-demo | PUT | /api/users/update-password | '/update-password' | src/routes/api/users/index.ts:34 | src/routes/api/users/index.ts:10 | src/app.ts:28 | session (src/routes/api/autohooks.ts:9); route rate limit 3/min |
|  | fastify-demo | GET | /api/tasks | '/' | src/routes/api/tasks/index.ts:30 | src/routes/api/tasks/index.ts:20 | src/app.ts:28 | session |
|  | fastify-demo | GET | /api/tasks/:id | '/:id' | src/routes/api/tasks/index.ts:49 | src/routes/api/tasks/index.ts:36 | src/app.ts:28 | session |
|  | fastify-demo | POST | /api/tasks | '/' | src/routes/api/tasks/index.ts:74 | src/routes/api/tasks/index.ts:62 | src/app.ts:28 | session |
|  | fastify-demo | PATCH | /api/tasks/:id | '/:id' | src/routes/api/tasks/index.ts:104 | src/routes/api/tasks/index.ts:90 | src/app.ts:28 | session |
|  | fastify-demo | DELETE | /api/tasks/:id | '/:id' | src/routes/api/tasks/index.ts:131 | src/routes/api/tasks/index.ts:117 | src/app.ts:28 | session + admin role (src/routes/api/tasks/index.ts:129) |
|  | fastify-demo | POST | /api/tasks/:id/assign | '/:id/assign' | src/routes/api/tasks/index.ts:159 | src/routes/api/tasks/index.ts:142 | src/app.ts:28 | session + moderator role (src/routes/api/tasks/index.ts:157) |
|  | fastify-demo | POST | /api/tasks/:id/upload | '/:id/upload' | src/routes/api/tasks/index.ts:194 | src/routes/api/tasks/index.ts:177 | src/app.ts:28 | session |
|  | fastify-demo | GET | /api/tasks/:filename/image | '/:filename/image' | src/routes/api/tasks/index.ts:255 | src/routes/api/tasks/index.ts:242 | src/app.ts:28 | session |
|  | fastify-demo | DELETE | /api/tasks/:filename/image | '/:filename/image' | src/routes/api/tasks/index.ts:287 | src/routes/api/tasks/index.ts:274 | src/app.ts:28 | session |
|  | fastify-demo | GET | /api/tasks/download/csv | '/download/csv' | src/routes/api/tasks/index.ts:318 | src/routes/api/tasks/index.ts:308 | src/app.ts:28 | session |
| Swagger UI and OpenAPI JSON/YAML routes registered by @fastify/swagger-ui on the root instance | fastify-demo | GET | /api/docs | '/api/docs' |  | src/plugins/external/swagger.ts:28 |  |  |
| Static files served by @fastify/static under prefix /${UPLOAD_DIRNAME} (default /uploads) | fastify-demo | GET | /uploads/* | UPLOAD_DIRNAME |  | src/plugins/external/static.ts:14 |  |  |

### page

| module | title | rendered_by | at | route |
| --- | --- | --- | --- | --- |
| fastify-demo | Fastify demo API (Swagger UI) | src/plugins/external/swagger.ts:27 | src/plugins/external/swagger.ts:28 | /api/docs |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| fastify-demo | src/server.ts::init | src/server.ts:49 | tsx --env-file=.env ./src/server.ts (package.json:14) or node dist/server.js (package.json:11) |
| fastify-demo | src/app.ts::serviceApp | src/app.ts:5 | root Fastify plugin registered by src/server.ts:52 and test/helper.ts:70 |
| fastify-demo | scripts/create-database.ts::createDatabase | scripts/create-database.ts:7 | npm run db:create (package.json:19) |
| fastify-demo | scripts/drop-database.ts::dropDatabase | scripts/drop-database.ts:7 | npm run db:drop (package.json:20) |
| fastify-demo | scripts/migrate.ts::doMigration | scripts/migrate.ts:11 | npm run db:migrate (package.json:21) |
| fastify-demo | scripts/seed-database.ts::seed | scripts/seed-database.ts:8 | npm run db:seed (package.json:22) |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| fastify-demo | src/routes/api/autohooks.ts:4 | src/routes/api/autohooks.ts:4 | onRequest hook cascaded across all /api/* routes (skipping /api/auth/login), rejecting unauthenticated requests with 401 |
| fastify-demo | src/plugins/app/authorization.ts::isAdmin | src/plugins/app/authorization.ts:22 | preHandler on DELETE /api/tasks/:id (src/routes/api/tasks/index.ts:129) |
| fastify-demo | src/plugins/app/authorization.ts::isModerator | src/plugins/app/authorization.ts:18 | preHandler on POST /api/tasks/:id/assign (src/routes/api/tasks/index.ts:157) |
| fastify-demo | src/app.ts:34 | src/app.ts:34 | global Fastify error handler formatting 4xx and 500 JSON responses |
| fastify-demo | src/app.ts:59 | src/app.ts:59 | rate-limited (3 per 500 ms) global 404 not-found handler |
| fastify-demo | src/plugins/external/knex.ts:28 | src/plugins/external/knex.ts:28 | onClose hook destroying the Knex MySQL connection pool |
| fastify-demo | src/server.ts:55 | src/server.ts:55 | close-with-grace process signal handler closing the Fastify server |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| fastify-demo | Periodic MySQL liveness check (SELECT 1) and process pressure check via @fastify/under-pressure | src/plugins/external/under-pressure.ts:13 | src/plugins/external/under-pressure.ts:24 | 5000 milliseconds |
|  | Monthly GitHub Actions schedule locking inactive issues and pull requests |  | .github/workflows/lock-threads.yml:5 | 0 0 1 * * |

### test

| module | what | at | runner |
| --- | --- | --- | --- |
| fastify-demo | should correctly handle CORS preflight requests | test/app/cors.test.ts:5 | node:test |
| fastify-demo | UPLOAD_DIRNAME should not contain .. | test/app/env.test.ts:6 | node:test |
| fastify-demo | UPLOAD_DIRNAME.default should be a valid dirname | test/app/env.test.ts:20 | node:test |
| fastify-demo | should call errorHandler | test/app/error-handler.test.ts:7 | node:test |
| fastify-demo | should call notFoundHandler | test/app/not-found-handler.test.ts:5 | node:test |
| fastify-demo | should be rate limited (404) | test/app/not-found-handler.test.ts:17 | node:test |
| fastify-demo | should be rate limited | test/app/rate-limit.test.ts:5 | node:test |
| fastify-demo | scrypt works standalone | test/plugins/scrypt.test.ts:6 | node:test |
| fastify-demo | GET / | test/routes/home.test.ts:5 | node:test |
| fastify-demo | GET /api with no login | test/routes/api/api.test.ts:5 | node:test |
| fastify-demo | GET /api with cookie | test/routes/api/api.test.ts:17 | node:test |
| fastify-demo | Transaction should rollback on error | test/routes/api/auth/auth.test.ts:7 | node:test |
| fastify-demo | should return 400 if credentials payload is invalid | test/routes/api/auth/auth.test.ts:36 | node:test |
| fastify-demo | should authenticate with valid credentials | test/routes/api/auth/auth.test.ts:56 | node:test |
| fastify-demo | should not authenticate with invalid credentials | test/routes/api/auth/auth.test.ts:74 | node:test |
| fastify-demo | should return a list of tasks with no pagination filter | test/routes/api/tasks/tasks.test.ts:99 | node:test |
| fastify-demo | should paginate by page and limit | test/routes/api/tasks/tasks.test.ts:121 | node:test |
| fastify-demo | should filter tasks by assigned_user_id | test/routes/api/tasks/tasks.test.ts:142 | node:test |
| fastify-demo | should filter tasks by status | test/routes/api/tasks/tasks.test.ts:162 | node:test |
| fastify-demo | should paginate and filter tasks by author_id and status | test/routes/api/tasks/tasks.test.ts:181 | node:test |
| fastify-demo | should return empty array and total = 0 if no tasks | test/routes/api/tasks/tasks.test.ts:206 | node:test |
| fastify-demo | should return a task | test/routes/api/tasks/tasks.test.ts:227 | node:test |
| fastify-demo | should return 404 if task is not found | test/routes/api/tasks/tasks.test.ts:248 | node:test |
| fastify-demo | should return 400 if task creation payload is invalid | test/routes/api/tasks/tasks.test.ts:263 | node:test |
| fastify-demo | should create a new task | test/routes/api/tasks/tasks.test.ts:279 | node:test |
| fastify-demo | should return 400 if task update payload is invalid | test/routes/api/tasks/tasks.test.ts:301 | node:test |
| fastify-demo | should update an existing task | test/routes/api/tasks/tasks.test.ts:318 | node:test |
| fastify-demo | should return 404 if task is not found for update | test/routes/api/tasks/tasks.test.ts:346 | node:test |
| fastify-demo | should delete an existing task | test/routes/api/tasks/tasks.test.ts:372 | node:test |
| fastify-demo | should return 404 if task is not found for deletion | test/routes/api/tasks/tasks.test.ts:390 | node:test |
| fastify-demo | should return 400 if task assignment payload is invalid | test/routes/api/tasks/tasks.test.ts:405 | node:test |
| fastify-demo | should assign a task to a user and persist the changes | test/routes/api/tasks/tasks.test.ts:421 | node:test |
| fastify-demo | should unassign a task from a user and persist the changes | test/routes/api/tasks/tasks.test.ts:450 | node:test |
| fastify-demo | should return 403 if not a moderator | test/routes/api/tasks/tasks.test.ts:478 | node:test |
| fastify-demo | should return 404 if task is not found | test/routes/api/tasks/tasks.test.ts:490 | node:test |
| fastify-demo | should create upload directories at boot if not exist | test/routes/api/tasks/tasks.test.ts:543 | node:test |
| fastify-demo | should upload a valid image for a task | test/routes/api/tasks/tasks.test.ts:553 | node:test |
| fastify-demo | should return 404 if task not found | test/routes/api/tasks/tasks.test.ts:572 | node:test |
| fastify-demo | should return 404 if file not found | test/routes/api/tasks/tasks.test.ts:591 | node:test |
| fastify-demo | should reject an invalid file type | test/routes/api/tasks/tasks.test.ts:610 | node:test |
| fastify-demo | should reject if file size exceeds limit (truncated) | test/routes/api/tasks/tasks.test.ts:626 | node:test |
| fastify-demo | File upload transaction should rollback on error | test/routes/api/tasks/tasks.test.ts:653 | node:test |
| fastify-demo | should retrieve the uploaded image based on task id and filename | test/routes/api/tasks/tasks.test.ts:690 | node:test |
| fastify-demo | should return 404 error for nonexistent filename | test/routes/api/tasks/tasks.test.ts:707 | node:test |
| fastify-demo | should remove an existing image for a task | test/routes/api/tasks/tasks.test.ts:750 | node:test |
| fastify-demo | should return 404 for nonexistent task with filename for deletion | test/routes/api/tasks/tasks.test.ts:768 | node:test |
| fastify-demo | should return 204 for nonexistent file in upload dir | test/routes/api/tasks/tasks.test.ts:781 | node:test |
| fastify-demo | File deletion transaction should rollback on error | test/routes/api/tasks/tasks.test.ts:807 | node:test |
| fastify-demo | should stream a gzipped CSV file | test/routes/api/tasks/tasks.test.ts:841 | node:test |
| fastify-demo | Should enforce rate limiting on password updates | test/routes/api/users/users.test.ts:36 | node:test |
| fastify-demo | Should update the password successfully | test/routes/api/users/users.test.ts:85 | node:test |
| fastify-demo | Should return 400 if the new password is the same as current password | test/routes/api/users/users.test.ts:98 | node:test |
| fastify-demo | Should return 400 if newPassword does not match required pattern | test/routes/api/users/users.test.ts:111 | node:test |
| fastify-demo | Should return 401 if current password is incorrect | test/routes/api/users/users.test.ts:124 | node:test |
| fastify-demo | Should return 401 if user does not exist in the database | test/routes/api/users/users.test.ts:137 | node:test |
| fastify-demo | Should handle errors gracefully and return 500 | test/routes/api/users/users.test.ts:174 | node:test |

## 10. Routes and their callers

| module | method | path | caller | handler | in_process |
| --- | --- | --- | --- | --- | --- |
| fastify-demo | GET | / | test/routes/home.test.ts:7 | src/routes/home.ts:18 | yes |
| fastify-demo | OPTIONS | / | test/app/cors.test.ts:8 | src/plugins/external/cors.ts:3 | yes |
| fastify-demo | GET | / | test/app/rate-limit.test.ts:9 | src/routes/home.ts:18 | yes |
| fastify-demo | GET | / | test/app/rate-limit.test.ts:17 | src/routes/home.ts:18 | yes |
| fastify-demo | GET | /api | test/routes/api/api.test.ts:8 | src/routes/api/index.ts:4 | yes |
| fastify-demo | GET | /api | test/routes/api/api.test.ts:20 | src/routes/api/index.ts:4 | yes |
| fastify-demo | POST | /api/auth/login | test/helper.ts:29 | src/routes/api/auth/index.ts:26 | yes |
| fastify-demo | POST | /api/auth/login | test/routes/api/auth/auth.test.ts:17 | src/routes/api/auth/index.ts:26 | yes |
| fastify-demo | POST | /api/auth/login | test/routes/api/auth/auth.test.ts:44 | src/routes/api/auth/index.ts:26 | yes |
| fastify-demo | POST | /api/auth/login | test/routes/api/auth/auth.test.ts:59 | src/routes/api/auth/index.ts:26 | yes |
| fastify-demo | POST | /api/auth/login | test/routes/api/auth/auth.test.ts:96 | src/routes/api/auth/index.ts:26 | yes |
| fastify-demo | POST | /api/auth/login | test/routes/api/users/users.test.ts:39 | src/routes/api/auth/index.ts:26 | yes |
| fastify-demo | POST | /api/auth/login | test/routes/api/users/users.test.ts:139 | src/routes/api/auth/index.ts:26 | yes |
| fastify-demo | PUT | /api/users/update-password | test/routes/api/users/users.test.ts:17 | src/routes/api/users/index.ts:34 | yes |
| fastify-demo | PUT | /api/users/update-password | test/routes/api/users/users.test.ts:54 | src/routes/api/users/index.ts:34 | yes |
| fastify-demo | PUT | /api/users/update-password | test/routes/api/users/users.test.ts:69 | src/routes/api/users/index.ts:34 | yes |
| fastify-demo | PUT | /api/users/update-password | test/routes/api/users/users.test.ts:157 | src/routes/api/users/index.ts:34 | yes |
| fastify-demo | GET | /api/tasks | test/routes/api/tasks/tasks.test.ts:102 | src/routes/api/tasks/index.ts:30 | yes |
| fastify-demo | GET | /api/tasks | test/routes/api/tasks/tasks.test.ts:123 | src/routes/api/tasks/index.ts:30 | yes |
| fastify-demo | GET | /api/tasks | test/routes/api/tasks/tasks.test.ts:145 | src/routes/api/tasks/index.ts:30 | yes |
| fastify-demo | GET | /api/tasks | test/routes/api/tasks/tasks.test.ts:164 | src/routes/api/tasks/index.ts:30 | yes |
| fastify-demo | GET | /api/tasks | test/routes/api/tasks/tasks.test.ts:183 | src/routes/api/tasks/index.ts:30 | yes |
| fastify-demo | GET | /api/tasks | test/routes/api/tasks/tasks.test.ts:211 | src/routes/api/tasks/index.ts:30 | yes |
| fastify-demo | GET | /api/tasks/:id | test/routes/api/tasks/tasks.test.ts:238 | src/routes/api/tasks/index.ts:49 | yes |
| fastify-demo | GET | /api/tasks/:id | test/routes/api/tasks/tasks.test.ts:251 | src/routes/api/tasks/index.ts:49 | yes |
| fastify-demo | POST | /api/tasks | test/routes/api/tasks/tasks.test.ts:270 | src/routes/api/tasks/index.ts:74 | yes |
| fastify-demo | POST | /api/tasks | test/routes/api/tasks/tasks.test.ts:286 | src/routes/api/tasks/index.ts:74 | yes |
| fastify-demo | PATCH | /api/tasks/:id | test/routes/api/tasks/tasks.test.ts:309 | src/routes/api/tasks/index.ts:104 | yes |
| fastify-demo | PATCH | /api/tasks/:id | test/routes/api/tasks/tasks.test.ts:332 | src/routes/api/tasks/index.ts:104 | yes |
| fastify-demo | PATCH | /api/tasks/:id | test/routes/api/tasks/tasks.test.ts:353 | src/routes/api/tasks/index.ts:104 | yes |
| fastify-demo | DELETE | /api/tasks/:id | test/routes/api/tasks/tasks.test.ts:376 | src/routes/api/tasks/index.ts:131 | yes |
| fastify-demo | DELETE | /api/tasks/:id | test/routes/api/tasks/tasks.test.ts:393 | src/routes/api/tasks/index.ts:131 | yes |
| fastify-demo | POST | /api/tasks/:id/assign | test/routes/api/tasks/tasks.test.ts:412 | src/routes/api/tasks/index.ts:159 | yes |
| fastify-demo | POST | /api/tasks/:id/assign | test/routes/api/tasks/tasks.test.ts:432 | src/routes/api/tasks/index.ts:159 | yes |
| fastify-demo | POST | /api/tasks/:id/assign | test/routes/api/tasks/tasks.test.ts:462 | src/routes/api/tasks/index.ts:159 | yes |
| fastify-demo | POST | /api/tasks/:id/assign | test/routes/api/tasks/tasks.test.ts:481 | src/routes/api/tasks/index.ts:159 | yes |
| fastify-demo | POST | /api/tasks/:id/assign | test/routes/api/tasks/tasks.test.ts:493 | src/routes/api/tasks/index.ts:159 | yes |
| fastify-demo | POST | /api/tasks/:id/upload | test/routes/api/tasks/tasks.test.ts:559 | src/routes/api/tasks/index.ts:194 | yes |
| fastify-demo | POST | /api/tasks/:id/upload | test/routes/api/tasks/tasks.test.ts:578 | src/routes/api/tasks/index.ts:194 | yes |
| fastify-demo | POST | /api/tasks/:id/upload | test/routes/api/tasks/tasks.test.ts:597 | src/routes/api/tasks/index.ts:194 | yes |
| fastify-demo | POST | /api/tasks/:id/upload | test/routes/api/tasks/tasks.test.ts:616 | src/routes/api/tasks/index.ts:194 | yes |
| fastify-demo | POST | /api/tasks/:id/upload | test/routes/api/tasks/tasks.test.ts:643 | src/routes/api/tasks/index.ts:194 | yes |
| fastify-demo | POST | /api/tasks/:id/upload | test/routes/api/tasks/tasks.test.ts:670 | src/routes/api/tasks/index.ts:194 | yes |
| fastify-demo | GET | /api/tasks/:filename/image | test/routes/api/tasks/tasks.test.ts:694 | src/routes/api/tasks/index.ts:255 | yes |
| fastify-demo | GET | /api/tasks/:filename/image | test/routes/api/tasks/tasks.test.ts:710 | src/routes/api/tasks/index.ts:255 | yes |
| fastify-demo | DELETE | /api/tasks/:filename/image | test/routes/api/tasks/tasks.test.ts:754 | src/routes/api/tasks/index.ts:287 | yes |
| fastify-demo | DELETE | /api/tasks/:filename/image | test/routes/api/tasks/tasks.test.ts:771 | src/routes/api/tasks/index.ts:287 | yes |
| fastify-demo | DELETE | /api/tasks/:filename/image | test/routes/api/tasks/tasks.test.ts:793 | src/routes/api/tasks/index.ts:287 | yes |
| fastify-demo | DELETE | /api/tasks/:filename/image | test/routes/api/tasks/tasks.test.ts:817 | src/routes/api/tasks/index.ts:287 | yes |
| fastify-demo | GET | /api/tasks/download/csv | test/routes/api/tasks/tasks.test.ts:857 | src/routes/api/tasks/index.ts:318 | yes |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| mysql | creates Knex MySQL2 connection pool (min 2, max 10) and destroys it on server close | src/plugins/external/knex.ts:26 |
| mysql | executes periodic SELECT 1 health check every 5000 ms | src/plugins/external/under-pressure.ts:15 |
| mysql | executes CREATE DATABASE IF NOT EXISTS for MYSQL_DATABASE | scripts/create-database.ts:26 |
| mysql | executes DROP DATABASE IF EXISTS for MYSQL_DATABASE | scripts/drop-database.ts:26 |
| mysql | runs Postgrator SQL migrations and updates schemaversion table | scripts/migrate.ts:41 |
| mysql | truncates all tables in MYSQL_DATABASE and inserts seeded users, roles, and user_roles | scripts/seed-database.ts:41 |
| docker-hub | pulls mysql:8.4 image for local database container | docker-compose.yml:3 |
| docker-hub | pulls mysql:8.4 image for CI service container | .github/workflows/ci.yml:37 |
| Fastify reusable lock-threads workflow | invokes fastify/workflows/.github/workflows/lock-threads.yml on monthly schedule | .github/workflows/lock-threads.yml:19 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| mysql/users | SQL table | migrations/001.do.users.sql:1 | entità | src/plugins/app/users/users-repository.ts::updatePassword, scripts/seed-database.ts::seedUsers, scripts/seed-database.ts::truncateTables, test/routes/api/tasks/tasks.test.ts::createUser, test/routes/api/users/users.test.ts::createUser, test/routes/api/users/users.test.ts::deleteUser | src/plugins/app/users/users-repository.ts::findByEmail, src/plugins/app/users/users-repository.ts::findUserRolesByEmail | `{"writes": ["src/routes/api/users/index.ts:59"], "reads": ["src/routes/api/auth/index.ts:30", "src/routes/api/auth/index.ts:38", "src/routes/api/users/index.ts:38"]}` |
| mysql/tasks | SQL table | migrations/002.do.tasks.sql:1 | entità | src/plugins/app/tasks/tasks-repository.ts::create, src/plugins/app/tasks/tasks-repository.ts::update, src/plugins/app/tasks/tasks-repository.ts::deleteFilename, src/plugins/app/tasks/tasks-repository.ts::delete, scripts/seed-database.ts::truncateTables, test/routes/api/tasks/tasks.test.ts::createTask, test/routes/api/tasks/tasks.test.ts::uploadImageForTask | src/plugins/app/tasks/tasks-repository.ts::paginate, src/plugins/app/tasks/tasks-repository.ts::findById, src/plugins/app/tasks/tasks-repository.ts::findByFilename, src/plugins/app/tasks/tasks-repository.ts::createStream | `{"writes": ["src/routes/api/tasks/index.ts:81", "src/routes/api/tasks/index.ts:106", "src/routes/api/tasks/index.ts:132", "src/routes/api/tasks/index.ts:168", "src/routes/api/tasks/index.ts:225", "src/routes/api/tasks/index.ts:292"], "reads": ["src/routes/api/tasks/index.ts:31", "src/routes/api/tasks/index.ts:51", "src/routes/api/tasks/index.ts:162", "src/routes/api/tasks/index.ts:211", "src/routes/api/tasks/index.ts:258", "src/routes/api/tasks/index.ts:319"]}` |
| mysql/user_tasks | SQL join table (unused by application routes or repositories) | migrations/003.do.user_tasks.sql:1 | entità | scripts/seed-database.ts::truncateTables |  |  |
| mysql/roles | SQL table | migrations/004.do.roles.sql:1 | entità | scripts/seed-database.ts::seedUsers, scripts/seed-database.ts::truncateTables | src/plugins/app/users/users-repository.ts::findUserRolesByEmail | `{"reads": ["src/routes/api/auth/index.ts:38"]}` |
| mysql/user_roles | SQL join table | migrations/005.do.user_roles.sql:1 | entità | scripts/seed-database.ts::seedUsers, scripts/seed-database.ts::truncateTables | src/plugins/app/users/users-repository.ts::findUserRolesByEmail | `{"reads": ["src/routes/api/auth/index.ts:38"]}` |
| mysql/schemaversion | Postgrator migration tracking SQL table | scripts/migrate.ts:38 | entità | scripts/migrate.ts::doMigration, scripts/seed-database.ts::truncateTables | scripts/migrate.ts::doMigration |  |
| session/user | In-memory @fastify/session store keyed by signed HTTP-only cookie (COOKIE_NAME) | src/plugins/external/session.ts:8, src/plugins/external/session.ts:19 | entità | src/routes/api/auth/index.ts:40 | src/routes/api/autohooks.ts:9, src/plugins/app/authorization.ts::verifyAccess, src/routes/api/index.ts:7, src/routes/api/tasks/index.ts:77, src/routes/api/users/index.ts:36 |  |
| files/uploads/tasks | Local directory (${UPLOAD_DIRNAME}/${UPLOAD_TASKS_DIRNAME}, default uploads/tasks) storing uploaded task JPEG/PNG images | src/plugins/external/static.ts:7, src/plugins/app/tasks/tasks-file-manager.ts:16 | filesystem | src/plugins/app/tasks/tasks-file-manager.ts::upload, src/plugins/app/tasks/tasks-file-manager.ts::moveOldToTemp, src/plugins/app/tasks/tasks-file-manager.ts::moveTempToOld, src/plugins/app/tasks/tasks-file-manager.ts::delete, src/plugins/app/file-manager.ts::upload, src/plugins/app/file-manager.ts::move, src/plugins/app/file-manager.ts::unlink, src/plugins/app/file-manager.ts::ensureDir | src/routes/api/tasks/index.ts:263, src/plugins/external/static.ts:12 |  |
| files/uploads/tasks/temp | Temporary backup subdirectory for task image replacement rollback | src/plugins/app/tasks/tasks-file-manager.ts:23 | filesystem | src/plugins/app/tasks/tasks-file-manager.ts::moveOldToTemp, src/plugins/app/tasks/tasks-file-manager.ts::moveTempToOld | src/plugins/app/tasks/tasks-file-manager.ts::moveTempToOld |  |
| files/.env | Local dotenv file loaded at startup by @fastify/env and tsx --env-file=.env (untracked; .env.example is its template) | src/plugins/external/env.ts:93, .env.example | filesystem | .github/workflows/ci.yml:76 | src/plugins/external/env.ts:93, package.json:14, package.json:19, package.json:20, package.json:21, package.json:22 |  |

## 13. Configuration

| declared_in | key | reads | value | note |
| --- | --- | --- | --- | --- |
| src/plugins/external/env.ts:36, .env.example:10 | MYSQL_HOST | src/plugins/external/knex.ts:15, scripts/create-database.ts:9, scripts/drop-database.ts:9, scripts/migrate.ts:14, scripts/seed-database.ts:11 | localhost |  |
| src/plugins/external/env.ts:40, .env.example:11 | MYSQL_PORT | src/plugins/external/knex.ts:19, scripts/create-database.ts:10, scripts/drop-database.ts:10, scripts/migrate.ts:15, scripts/seed-database.ts:12 | 3306 |  |
| src/plugins/external/env.ts:50, .env.example:12, docker-compose.yml:6 | MYSQL_DATABASE | src/plugins/external/knex.ts:18, scripts/create-database.ts:26, scripts/drop-database.ts:26, scripts/migrate.ts:16, scripts/seed-database.ts:13 |  |  |
| src/plugins/external/env.ts:44, .env.example:13, docker-compose.yml:7 | MYSQL_USER | src/plugins/external/knex.ts:16, scripts/create-database.ts:11, scripts/drop-database.ts:11, scripts/migrate.ts:17, scripts/seed-database.ts:14 |  |  |
| src/plugins/external/env.ts:47, .env.example:14, docker-compose.yml:8 | MYSQL_PASSWORD | src/plugins/external/knex.ts:17, scripts/create-database.ts:12, scripts/drop-database.ts:12, scripts/migrate.ts:18, scripts/seed-database.ts:15 |  |  |
| docker-compose.yml:5, .github/workflows/ci.yml:41 | MYSQL_ROOT_PASSWORD |  |  |  |
| src/plugins/external/env.ts:55, .env.example:21 | COOKIE_SECRET | src/plugins/external/session.ts:20 |  |  |
| src/plugins/external/env.ts:58, .env.example:22 | COOKIE_NAME | src/plugins/external/session.ts:21, test/helper.ts:39, test/helper.ts:58 |  |  |
| src/plugins/external/env.ts:61 | COOKIE_SECURED | src/plugins/external/session.ts:23 | yes |  |
| src/plugins/external/env.ts:65, .env.example:23 | RATE_LIMIT_MAX | src/plugins/external/rate-limit.ts:6 | 100 |  |
| src/plugins/external/env.ts:71 | UPLOAD_DIRNAME | src/plugins/external/static.ts:7, src/plugins/external/static.ts:14, src/plugins/app/tasks/tasks-file-manager.ts:19, src/routes/api/tasks/index.ts:266 | uploads |  |
| src/plugins/external/env.ts:77 | UPLOAD_TASKS_DIRNAME | src/plugins/app/tasks/tasks-file-manager.ts:20, src/routes/api/tasks/index.ts:267 | tasks |  |
| @types/node/environment.d.ts:4, src/plugins/external/env.ts:6 | PORT | src/server.ts:70 | 3000 | typed on fastify.config but absent from @fastify/env schema; read directly from process.env.PORT |
| @types/node/environment.d.ts:5, .env.example:18 | LOG_LEVEL | src/server.ts:29 | silent |  |
| @types/node/environment.d.ts:6, .env.example:17 | FASTIFY_CLOSE_GRACE_DELAY | src/server.ts:56 | 500 |  |
| .env.example:5 | CAN_CREATE_DATABASE | scripts/create-database.ts:3 |  |  |
| .env.example:6 | CAN_DROP_DATABASE | scripts/drop-database.ts:3 |  |  |
| .env.example:7, .github/workflows/ci.yml:88 | CAN_SEED_DATABASE | scripts/seed-database.ts:4 |  |  |
| .env.example:3 | NODE_ENV |  | production | set in .env.example; src/server.ts:11 explicitly comments against branching on NODE_ENV |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | from_docs | configured_in | port | port_in | shell | before | runner | scope | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | fastify-demo |  |  | . | npm, i, --ignore-scripts | ci | dichiarato | .github/workflows/ci.yml:62 | npm i --ignore-scripts | Installs npm dependencies without executing lifecycle scripts in CI. | `{"files": [{"name": "package.json", "at": ".github/workflows/ci.yml:62"}], "tools": [{"name": "node", "at": ".github/workflows/ci.yml:56"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | fastify-demo |  |  | . | npm, install | project | dichiarato | README.md:18 | npm install | Installs npm dependencies locally (honoring ignore-scripts=true in .npmrc). | `{"files": [{"name": "package.json", "at": "package.json:1"}], "tools": [{"name": "node", "at": "README.md:7"}]}` | not measured | yes | .npmrc:1 |  |  |  |  |  |  |  |
| prepares | fastify-demo |  |  | . | docker, compose, up | project | dichiarato | README.md:31 | docker compose up | Starts the local MySQL 8.4 container defined in docker-compose.yml in the foreground. | `{"env": [{"name": "MYSQL_DATABASE", "at": "docker-compose.yml:6"}, {"name": "MYSQL_USER", "at": "docker-compose.yml:7"}, {"name": "MYSQL_PASSWORD", "at": "docker-compose.yml:8"}], "files": [{"name": "docker-compose.yml", "at": "docker-compose.yml:1"}], "tools": [{"name": "docker", "at": "README.md:29"}]}` | not measured | yes | docker-compose.yml:1 | 3306 | docker-compose.yml:10 |  |  |  |  |  |
| prepares | fastify-demo |  |  | . | docker, compose, up, -d | project | dichiarato | README.md:36 | docker compose up -d | Starts the local MySQL 8.4 container in detached mode. | `{"env": [{"name": "MYSQL_DATABASE", "at": "docker-compose.yml:6"}, {"name": "MYSQL_USER", "at": "docker-compose.yml:7"}, {"name": "MYSQL_PASSWORD", "at": "docker-compose.yml:8"}], "files": [{"name": "docker-compose.yml", "at": "docker-compose.yml:1"}], "tools": [{"name": "docker", "at": "README.md:29"}]}` | not measured | yes | docker-compose.yml:1 | 3306 | docker-compose.yml:10 |  |  |  |  |  |
| prepares | fastify-demo |  |  | . | COOKIE_SECRET=$(openssl, rand, -hex, 32), &&, echo, "COOKIE_SECRET=$COOKIE_SECRET", >>, $GITHUB_ENV | ci | dichiarato | .github/workflows/ci.yml:72 | COOKIE_SECRET=$(openssl rand -hex 32) | Generates a random 32-byte hex COOKIE_SECRET and exports it to GITHUB_ENV in CI. | `{"tools": [{"name": "openssl", "at": ".github/workflows/ci.yml:72"}]}` | not measured |  |  |  |  | yes |  |  |  |  |
| prepares | fastify-demo |  |  | . | touch, .env | ci | dichiarato | .github/workflows/ci.yml:76 | touch .env | Creates an empty .env file in CI so tsx --env-file=.env scripts do not fail. |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | fastify-demo |  |  | . | tsx, --env-file=.env, ./scripts/create-database.ts | project | dichiarato | package.json:19 | "db:create": "tsx --env-file=.env ./scripts/create-database.ts" | Creates the MySQL database if it does not exist (npm run db:create; requires CAN_CREATE_DATABASE=1). | `{"services": [{"name": "mysql", "at": "scripts/create-database.ts:8"}], "env": [{"name": "CAN_CREATE_DATABASE", "at": "scripts/create-database.ts:3"}, {"name": "MYSQL_HOST", "at": "scripts/create-database.ts:9"}, {"name": "MYSQL_PORT", "at": "scripts/create-database.ts:10"}, {"name": "MYSQL_USER", "at": "scripts/create-database.ts:11"}, {"name": "MYSQL_PASSWORD", "at": "scripts/create-database.ts:12"}, {"name": "MYSQL_DATABASE", "at": "scripts/create-database.ts:26"}], "files": [{"name": ".env", "at": "package.json:19"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | fastify-demo |  |  | . | tsx, --env-file=.env, ./scripts/drop-database.ts | project | dichiarato | package.json:20 | "db:drop": "tsx --env-file=.env ./scripts/drop-database.ts" | Drops the MySQL database if it exists (npm run db:drop; requires CAN_DROP_DATABASE=1). | `{"services": [{"name": "mysql", "at": "scripts/drop-database.ts:8"}], "env": [{"name": "CAN_DROP_DATABASE", "at": "scripts/drop-database.ts:3"}, {"name": "MYSQL_HOST", "at": "scripts/drop-database.ts:9"}, {"name": "MYSQL_PORT", "at": "scripts/drop-database.ts:10"}, {"name": "MYSQL_USER", "at": "scripts/drop-database.ts:11"}, {"name": "MYSQL_PASSWORD", "at": "scripts/drop-database.ts:12"}, {"name": "MYSQL_DATABASE", "at": "scripts/drop-database.ts:26"}], "files": [{"name": ".env", "at": "package.json:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | fastify-demo |  |  | . | tsx, --env-file=.env, ./scripts/migrate.ts | project | dichiarato | package.json:21 | "db:migrate": "tsx --env-file=.env ./scripts/migrate.ts" | Applies SQL migrations in migrations/ using Postgrator (npm run db:migrate). | `{"services": [{"name": "mysql", "at": "scripts/migrate.ts:12"}], "env": [{"name": "MYSQL_HOST", "at": "scripts/migrate.ts:14"}, {"name": "MYSQL_PORT", "at": "scripts/migrate.ts:15"}, {"name": "MYSQL_DATABASE", "at": "scripts/migrate.ts:16"}, {"name": "MYSQL_USER", "at": "scripts/migrate.ts:17"}, {"name": "MYSQL_PASSWORD", "at": "scripts/migrate.ts:18"}], "files": [{"name": ".env", "at": "package.json:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | fastify-demo |  |  | . | tsx, --env-file=.env, ./scripts/seed-database.ts | project | dichiarato | package.json:22 | "db:seed": "tsx --env-file=.env ./scripts/seed-database.ts" | Truncates all tables and seeds basic, moderator, and admin accounts and roles (npm run db:seed; requires CAN_SEED_DATABASE=1). | `{"services": [{"name": "mysql", "at": "scripts/seed-database.ts:9"}], "env": [{"name": "CAN_SEED_DATABASE", "at": "scripts/seed-database.ts:4"}, {"name": "MYSQL_HOST", "at": "scripts/seed-database.ts:11"}, {"name": "MYSQL_PORT", "at": "scripts/seed-database.ts:12"}, {"name": "MYSQL_DATABASE", "at": "scripts/seed-database.ts:13"}, {"name": "MYSQL_USER", "at": "scripts/seed-database.ts:14"}, {"name": "MYSQL_PASSWORD", "at": "scripts/seed-database.ts:15"}], "files": [{"name": ".env", "at": "package.json:22"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| builds | fastify-demo |  |  | . | npm, run, build, --, --noEmit | ci | dichiarato | .github/workflows/ci.yml:65 | npm run build -- --noEmit | Type-checks TypeScript sources in CI without emitting JavaScript output. | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:56"}]}` | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["npm", "i", "--ignore-scripts"], "declared_in": ".github/workflows/ci.yml:62"}]` |  |  |  |
| builds | fastify-demo |  |  | . | tsc | project | dichiarato | package.json:12 | "build": "tsc" | Compiles TypeScript sources under src/ to dist/ (npm run build). | `{"files": [{"name": "tsconfig.json", "at": "tsconfig.json:1"}]}` | not measured |  | tsconfig.json:1 |  |  |  |  |  |  |  |
| builds | fastify-demo |  |  | . | tsc, -w | project | dichiarato | package.json:13 | "watch": "tsc -w" | Compiles TypeScript sources continuously in watch mode (npm run watch). | `{"files": [{"name": "tsconfig.json", "at": "tsconfig.json:1"}]}` | not measured |  | tsconfig.json:1 |  |  |  |  |  |  |  |
| tests | fastify-demo |  |  | . | npm, run, db:migrate, &&, npm, run, test | ci | dichiarato | .github/workflows/ci.yml:89 | npm run db:migrate && npm run test | Runs database migrations, seeds MySQL, and executes all node:test integration and unit tests under c8 coverage in CI. | `{"services": [{"name": "mysql", "at": ".github/workflows/ci.yml:36"}], "env": [{"name": "MYSQL_HOST", "at": ".github/workflows/ci.yml:80"}, {"name": "MYSQL_PORT", "at": ".github/workflows/ci.yml:81"}, {"name": "MYSQL_DATABASE", "at": ".github/workflows/ci.yml:82"}, {"name": "MYSQL_USER", "at": ".github/workflows/ci.yml:83"}, {"name": "MYSQL_PASSWORD", "at": ".github/workflows/ci.yml:84"}, {"name": "COOKIE_SECRET", "at": ".github/workflows/ci.yml:73"}, {"name": "COOKIE_NAME", "at": ".github/workflows/ci.yml:86"}, {"name": "RATE_LIMIT_MAX", "at": ".github/workflows/ci.yml:87"}, {"name": "CAN_SEED_DATABASE", "at": ".github/workflows/ci.yml:88"}], "tools": [{"name": "node", "at": ".github/workflows/ci.yml:56"}]}` | not measured |  |  |  |  | yes | `[{"root": ".", "argv": ["npm", "i", "--ignore-scripts"], "declared_in": ".github/workflows/ci.yml:62"}, {"root": ".", "argv": ["npm", "run", "build", "--", "--noEmit"], "declared_in": ".github/workflows/ci.yml:65"}, {"root": ".", "argv": ["npm", "run", "lint"], "declared_in": ".github/workflows/ci.yml:68"}, {"root": ".", "argv": ["COOKIE_SECRET=$(openssl", "rand", "-hex", "32)", "&&", "echo", "\"COOKIE_SECRET=$COOKIE_SECRET\"", ">>", "$GITHUB_ENV"], "declared_in": ".github/workflows/ci.yml:72"}, {"root": ".", "argv": ["touch", ".env"], "declared_in": ".github/workflows/ci.yml:76"}]` | node:test | integration |  |
| tests | fastify-demo |  |  | . | npm, run, db:seed, &&, c8, npm, run, test:run | project | dichiarato | package.json:15 | "test": "npm run db:seed && c8 npm run test:run" | Seeds the MySQL database and runs the full test suite with c8 coverage (npm run test). | `{"services": [{"name": "mysql", "at": "src/plugins/external/knex.ts:13"}], "env": [{"name": "CAN_SEED_DATABASE", "at": "scripts/seed-database.ts:4"}, {"name": "MYSQL_HOST", "at": "src/plugins/external/env.ts:36"}, {"name": "MYSQL_PORT", "at": "src/plugins/external/env.ts:40"}, {"name": "MYSQL_USER", "at": "src/plugins/external/env.ts:44"}, {"name": "MYSQL_PASSWORD", "at": "src/plugins/external/env.ts:47"}, {"name": "MYSQL_DATABASE", "at": "src/plugins/external/env.ts:50"}, {"name": "COOKIE_SECRET", "at": "src/plugins/external/env.ts:55"}, {"name": "COOKIE_NAME", "at": "src/plugins/external/env.ts:58"}, {"name": "RATE_LIMIT_MAX", "at": "test/app/rate-limit.test.ts:8"}], "files": [{"name": ".env", "at": "package.json:22"}]}` | not measured |  |  |  |  | yes |  | node:test | integration | test/app/rate-limit.test.ts expects RATE_LIMIT_MAX=4; database must be migrated beforehand. |
| tests | fastify-demo |  | package.json | . | glob, -c, tsx --test, ./test/**/*.ts | project | dichiarato | package.json:16 | "test:run": "glob -c \"tsx --test\" \"./test/**/*.ts\"" | Executes all test files under test/ using tsx and Node.js built-in test runner without reseeding (npm run test:run). | `{"services": [{"name": "mysql", "at": "src/plugins/external/knex.ts:13"}], "env": [{"name": "MYSQL_HOST", "at": "src/plugins/external/env.ts:36"}, {"name": "MYSQL_PORT", "at": "src/plugins/external/env.ts:40"}, {"name": "MYSQL_USER", "at": "src/plugins/external/env.ts:44"}, {"name": "MYSQL_PASSWORD", "at": "src/plugins/external/env.ts:47"}, {"name": "MYSQL_DATABASE", "at": "src/plugins/external/env.ts:50"}, {"name": "COOKIE_SECRET", "at": "src/plugins/external/env.ts:55"}, {"name": "COOKIE_NAME", "at": "src/plugins/external/env.ts:58"}, {"name": "RATE_LIMIT_MAX", "at": "test/app/rate-limit.test.ts:8"}]}` | not measured |  |  |  |  |  |  | node:test | integration |  |
| starts | fastify-demo | Swagger UI |  | . | tsx, --env-file=.env, ./src/server.ts | project | dichiarato | package.json:14 | "dev": "tsx --env-file=.env ./src/server.ts" | Starts the Fastify REST API server and Swagger UI (/api/docs) in development mode directly via tsx (npm run dev). | `{"services": [{"name": "mysql", "at": "src/plugins/external/knex.ts:13"}], "env": [{"name": "MYSQL_USER", "at": "src/plugins/external/env.ts:44"}, {"name": "MYSQL_PASSWORD", "at": "src/plugins/external/env.ts:47"}, {"name": "MYSQL_DATABASE", "at": "src/plugins/external/env.ts:50"}, {"name": "COOKIE_SECRET", "at": "src/plugins/external/env.ts:55"}, {"name": "COOKIE_NAME", "at": "src/plugins/external/env.ts:58"}], "files": [{"name": ".env", "at": "package.json:14"}]}` | not measured |  |  | 3000 | src/server.ts:70 |  |  |  |  |  |
| starts | fastify-demo | Swagger UI |  | . | npm, run, build, &&, node, dist/server.js | project | dichiarato | package.json:11 | "start": "npm run build && node dist/server.js" | Compiles TypeScript to dist/ and starts the Fastify API server and Swagger UI in production mode (npm run start). | `{"services": [{"name": "mysql", "at": "src/plugins/external/knex.ts:13"}], "env": [{"name": "MYSQL_USER", "at": "src/plugins/external/env.ts:44"}, {"name": "MYSQL_PASSWORD", "at": "src/plugins/external/env.ts:47"}, {"name": "MYSQL_DATABASE", "at": "src/plugins/external/env.ts:50"}, {"name": "COOKIE_SECRET", "at": "src/plugins/external/env.ts:55"}, {"name": "COOKIE_NAME", "at": "src/plugins/external/env.ts:58"}]}` | not measured |  |  | 3000 | src/server.ts:70 | yes |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | port_in | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Swagger UI | . | npm, run, dev | proposal | proposto | Starts MySQL via Docker Compose, migrates and seeds the database, and launches the Fastify API server and Swagger UI. | No single file starts both MySQL and the Fastify server: docker-compose.yml runs only the MySQL 8.4 database, which must be migrated and seeded before launching the API server. | yes | 3000 | src/server.ts:70 | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "README.md:18"}, {"root": ".", "argv": ["docker", "compose", "up", "-d"], "declared_in": "README.md:36"}, {"root": ".", "argv": ["npm", "run", "db:migrate"], "declared_in": "package.json:21"}, {"root": ".", "argv": ["npm", "run", "db:seed"], "declared_in": "package.json:22"}]` | `{"services": [{"name": "mysql", "at": "docker-compose.yml:3"}], "env": [{"name": "MYSQL_USER", "at": "src/plugins/external/env.ts:44"}, {"name": "MYSQL_PASSWORD", "at": "src/plugins/external/env.ts:47"}, {"name": "MYSQL_DATABASE", "at": "src/plugins/external/env.ts:50"}, {"name": "COOKIE_SECRET", "at": "src/plugins/external/env.ts:55"}, {"name": "COOKIE_NAME", "at": "src/plugins/external/env.ts:58"}, {"name": "CAN_SEED_DATABASE", "at": "scripts/seed-database.ts:4"}], "files": [{"name": ".env", "at": "package.json:14"}]}` | docker-compose.yml:1, package.json:14, package.json:21, package.json:22, src/server.ts:70 | not measured |
| debug | fastify-demo | Swagger UI | . | node, --inspect, dist/server.js | proposal | proposto | Starts the compiled Fastify server with the Node.js V8 inspector attached. | The project declares no debug script or IDE launch config; attaching via node --inspect on the compiled dist/server.js entry follows the standard Node.js runtime convention. |  | 3000 | src/server.ts:70 | `[{"root": ".", "argv": ["npm", "run", "build"], "declared_in": "package.json:12"}]` | `{"services": [{"name": "mysql", "at": "src/plugins/external/knex.ts:13"}], "env": [{"name": "MYSQL_USER", "at": "src/plugins/external/env.ts:44"}, {"name": "MYSQL_PASSWORD", "at": "src/plugins/external/env.ts:47"}, {"name": "MYSQL_DATABASE", "at": "src/plugins/external/env.ts:50"}, {"name": "COOKIE_SECRET", "at": "src/plugins/external/env.ts:55"}, {"name": "COOKIE_NAME", "at": "src/plugins/external/env.ts:58"}]}` | package.json:11, package.json:12, src/server.ts:70 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL_HOST | Hostname of the MySQL server; defaults to localhost in the Fastify app, read without fallback by database scripts. | no | fastify-demo | starts, tests, prepares, debug | src/plugins/external/env.ts:36, src/plugins/external/knex.ts:15, scripts/create-database.ts:9, scripts/drop-database.ts:9, scripts/migrate.ts:14, scripts/seed-database.ts:11 | no | src/plugins/external/env.ts:38 | `[{"where": "template", "at": ".env.example:10", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:80", "how": "literal"}]` |
| MYSQL_PORT | TCP port of the MySQL server; defaults to 3306 in @fastify/env. | no | fastify-demo | starts, tests, prepares, debug | src/plugins/external/env.ts:40, src/plugins/external/knex.ts:19, scripts/create-database.ts:10, scripts/drop-database.ts:10, scripts/migrate.ts:15, scripts/seed-database.ts:12 | no | src/plugins/external/env.ts:42 | `[{"where": "template", "at": ".env.example:11", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:81", "how": "literal"}]` |
| MYSQL_DATABASE | Name of the MySQL database. | no | fastify-demo | starts, tests, prepares, debug | src/plugins/external/env.ts:50, src/plugins/external/knex.ts:18, docker-compose.yml:6, scripts/create-database.ts:26, scripts/drop-database.ts:26, scripts/migrate.ts:16, scripts/seed-database.ts:13 | yes |  | `[{"where": "template", "at": ".env.example:12", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:6", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:42", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:82", "how": "literal"}]` |
| MYSQL_USER | Username for authenticating to MySQL. | no | fastify-demo | starts, tests, prepares, debug | src/plugins/external/env.ts:44, src/plugins/external/knex.ts:16, docker-compose.yml:7, scripts/create-database.ts:11, scripts/drop-database.ts:11, scripts/migrate.ts:17, scripts/seed-database.ts:14 | yes |  | `[{"where": "template", "at": ".env.example:13", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:7", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:43", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:83", "how": "literal"}]` |
| MYSQL_PASSWORD | Password for authenticating to MySQL. | yes | fastify-demo | starts, tests, prepares, debug | src/plugins/external/env.ts:47, src/plugins/external/knex.ts:17, docker-compose.yml:8, scripts/create-database.ts:12, scripts/drop-database.ts:12, scripts/migrate.ts:18, scripts/seed-database.ts:15 | yes |  | `[{"where": "template", "at": ".env.example:14", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:8", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:44", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:84", "how": "literal"}]` |
| MYSQL_ROOT_PASSWORD | Root password required by the mysql:8.4 container image in Docker Compose and CI. | yes |  | prepares, tests | docker-compose.yml:5, .github/workflows/ci.yml:41 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:5", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:41", "how": "literal"}]` |
| COOKIE_SECRET | Secret key of at least 32 characters used by @fastify/session to sign session cookies. | yes | fastify-demo | starts, tests, debug | src/plugins/external/env.ts:55, src/plugins/external/session.ts:20 | yes |  | `[{"where": "template", "at": ".env.example:21", "how": "empty"}, {"where": "ci", "at": ".github/workflows/ci.yml:73", "how": "variable"}]` |
| COOKIE_NAME | Name of the HTTP-only session cookie. | no | fastify-demo | starts, tests, debug | src/plugins/external/env.ts:58, src/plugins/external/session.ts:21, test/helper.ts:39 | yes |  | `[{"where": "template", "at": ".env.example:22", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:86", "how": "literal"}]` |
| COOKIE_SECURED | Sets the Secure attribute on the session cookie (defaults to true; must be false for plain HTTP browser sessions). | no | fastify-demo | starts, tests, debug | src/plugins/external/env.ts:61, src/plugins/external/session.ts:23 | no | src/plugins/external/env.ts:63 |  |
| RATE_LIMIT_MAX | Maximum requests per minute for global rate limiting (defaults to 100; tests expect 4). | no | fastify-demo | starts, tests, debug | src/plugins/external/env.ts:65, src/plugins/external/rate-limit.ts:6 | no | src/plugins/external/env.ts:67 | `[{"where": "template", "at": ".env.example:23", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:87", "how": "literal"}]` |
| UPLOAD_DIRNAME | Root directory name (and static URL prefix) for uploaded files; defaults to uploads and rejects '..'. | no | fastify-demo | starts, tests, debug | src/plugins/external/env.ts:71, src/plugins/external/static.ts:7, src/plugins/app/tasks/tasks-file-manager.ts:19, src/routes/api/tasks/index.ts:266 | no | src/plugins/external/env.ts:75 |  |
| UPLOAD_TASKS_DIRNAME | Subdirectory under UPLOAD_DIRNAME storing task images; defaults to tasks. | no | fastify-demo | starts, tests, debug | src/plugins/external/env.ts:77, src/plugins/app/tasks/tasks-file-manager.ts:20, src/routes/api/tasks/index.ts:267 | no | src/plugins/external/env.ts:79 |  |
| PORT | TCP port the Fastify HTTP server listens on; defaults to 3000. | no | fastify-demo | starts, debug | src/server.ts:70 | no | src/server.ts:70 |  |
| LOG_LEVEL | Pino log level when stdout is not a TTY; defaults to silent. | no | fastify-demo | starts, debug | src/server.ts:29 | no | src/server.ts:29 | `[{"where": "template", "at": ".env.example:18", "how": "literal"}]` |
| FASTIFY_CLOSE_GRACE_DELAY | Graceful shutdown delay in milliseconds passed to close-with-grace; defaults to 500. | no | fastify-demo | starts, debug | src/server.ts:56 | no | src/server.ts:56 | `[{"where": "template", "at": ".env.example:17", "how": "literal"}]` |
| CAN_CREATE_DATABASE | Safety guard that must equal 1 to permit scripts/create-database.ts to run. | no | fastify-demo | prepares | scripts/create-database.ts:3 | yes |  | `[{"where": "template", "at": ".env.example:5", "how": "literal"}]` |
| CAN_DROP_DATABASE | Safety guard that must equal 1 to permit scripts/drop-database.ts to run. | no | fastify-demo | prepares | scripts/drop-database.ts:3 | yes |  | `[{"where": "template", "at": ".env.example:6", "how": "literal"}]` |
| CAN_SEED_DATABASE | Safety guard that must equal 1 to permit scripts/seed-database.ts (and npm run test) to truncate and seed MySQL. | no | fastify-demo | prepares, tests | scripts/seed-database.ts:4 | yes |  | `[{"where": "template", "at": ".env.example:7", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:88", "how": "literal"}]` |
| NODE_ENV | Set to production in .env.example for Node.js/ecosystem behavior; src/server.ts explicitly avoids branching on it. | no | fastify-demo | starts | .env.example:3 | no |  | `[{"where": "template", "at": ".env.example:3", "how": "literal"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fastify-demo |  | form | '/login' | JSON email/password login as the seeded basic user, issuing a signed session cookie. | src/routes/api/auth/index.ts:10 | src/routes/api/auth/index.ts:33 | `{"from": "seed", "env": [], "at": "scripts/seed-database.ts:51", "user": "basic@example.com"}` | tests of fastify-demo, User sign-in, API request authentication and role authorization, Password update, Service welcome check, Task creation, listing, and update, Task image upload, retrieval, and deletion, Task CSV export |
| fastify-demo |  | form | '/login' | JSON email/password login as the seeded moderator user (roles: basic, moderator) required for task assignment. | src/routes/api/auth/index.ts:10 | src/routes/api/auth/index.ts:33 | `{"from": "seed", "env": [], "at": "scripts/seed-database.ts:52", "user": "moderator@example.com"}` | tests of fastify-demo, Privileged task assignment and deletion |
| fastify-demo |  | form | '/login' | JSON email/password login as the seeded admin user (roles: basic, moderator, admin) required for task deletion. | src/routes/api/auth/index.ts:10 | src/routes/api/auth/index.ts:33 | `{"from": "seed", "env": [], "at": "scripts/seed-database.ts:53", "user": "admin@example.com"}` | tests of fastify-demo, Privileged task assignment and deletion |
| fastify-demo |  | form | '/login' | Ephemeral user accounts inserted directly into MySQL by test/routes/api/users/users.test.ts for password-update tests. | src/routes/api/auth/index.ts:10 | src/routes/api/auth/index.ts:33 | `{"from": "fixture", "env": [], "at": "test/routes/api/users/users.test.ts:7"}` | tests of fastify-demo |
| fastify-demo |  | token | if (!request.session.user) | Signed HTTP-only session cookie (named by COOKIE_NAME) obtained from POST /api/auth/login and verified by src/routes/api/autohooks.ts on every /api/* route. | src/routes/api/autohooks.ts:9 | src/routes/api/autohooks.ts:9 | `{"from": "seed", "env": [], "at": "scripts/seed-database.ts:51", "user": "basic@example.com"}` | tests of fastify-demo, API request authentication and role authorization, Service welcome check, Password update, Task creation, listing, and update, Task image upload, retrieval, and deletion, Task CSV export, Privileged task assignment and deletion |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The npm registry is not modeled as an external node. | npm install uses the default public registry; no project file declares a custom registry URL. |
| The SonarCloud scan workflow itself is not present in the repository. | Only .sonarcloud.properties exists in the checkout; scanning is triggered externally via the SonarCloud GitHub integration. |
| The user_tasks SQL table (migrations/003.do.user_tasks.sql) participates in no application flow. | No route, repository, or script reads or writes user_tasks; tasks store author_id and assigned_user_id directly on the tasks table. |
| GET /api (src/routes/api/index.ts:7) returns a documentation link pointing to /documentation, which does not match any route. | Swagger UI is mounted at /api/docs in src/plugins/external/swagger.ts:28; /documentation yields 404. |
| Static direct access to GET /uploads/* via @fastify/static has no dedicated flow or caller in the repository. | src/plugins/external/static.ts mounts uploads under /uploads, while task image routes serve images through GET /api/tasks/:filename/image using reply.sendFile. |
| README.md, LICENSE, src/plugins/README.md, src/routes/README.md, and .gitignore have no dedicated nodes. | Documentation and git metadata at the repository root and subfolders. |

### Of the graph

| what | class |
| --- | --- |
| All route prefixes (/api, /api/auth, /api/users, /api/tasks) and plugin registrations are derived dynamically from folder paths by @fastify/autoload (src/app.ts:12, src/app.ts:20, src/app.ts:27), so full route paths do not appear as single literals in the handler files | prefix_elsewhere |
| No browser or external HTTP client exists in the repository; all joined callers in routes[] are in-process fastify.inject calls from the test suite (test/helper.ts and test/**/*.test.ts) | no_caller_in_repository |
| GET /api/docs (Swagger UI) and GET /uploads/* (@fastify/static) have no callers in the repository | no_caller_in_repository |
| GET /api (src/routes/api/index.ts:7) prints a link to /documentation, whereas Swagger UI is actually mounted at /api/docs (src/plugins/external/swagger.ts:28) | note |
| migrations/003.do.user_tasks.sql defines a user_tasks table that is never read or written by src/ or scripts/ (except truncation in scripts/seed-database.ts:41) | note |
| scripts/seed-database.ts:29-41 truncates every table returned by SHOW TABLES, which also truncates Postgrator's schemaversion table when db:seed runs after db:migrate | note |
| src/plugins/external/cors.ts:4 allows methods GET, POST, PUT, DELETE but omits PATCH even though PATCH /api/tasks/:id exists (src/routes/api/tasks/index.ts:89) | note |
| src/routes/api/autohooks.ts is loaded by @fastify/autoload with autoHooks: true and cascadeHooks: true (src/app.ts:29-30), applying its onRequest guard to /api/* routes while skipping /api/auth/login by URL prefix; root-level /api/docs bypasses it | framework_callback |
| Running the application or tests requires a live MySQL 8.4 instance (docker-compose.yml:3) plus a local .env file containing MYSQL_* and COOKIE_SECRET (at least 32 characters) | needs_live_service |
| package.json declares no lockfile in git (.gitignore:136-139 ignores all lockfiles), and package.json:5 declares main as app.js which does not exist | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| fastify-demo | Swagger UI (/api/docs) has no browser or UI tests. | All 56 tests in test/ use in-process fastify.inject calls against API endpoints and plugins; none opens /api/docs in a browser. | no_ui_tests |
| fastify-demo | npm run lint (package.json:17, .github/workflows/ci.yml:68) and npm run lint:fix (package.json:18). | ESLint code linting and auto-fixing commands do not belong to tests, starts, builds, prepares, or debug. | other_kind |
| fastify-demo | Hardcoded MySQL password literals in docker-compose.yml:5, .github/workflows/ci.yml:41, .github/workflows/ci.yml:44, .github/workflows/ci.yml:84, and .env.example:14. | Development and CI MySQL passwords are written literally in configuration files; values were not read or copied. | secret_in_source |
| fastify-demo | Hardcoded password literals in scripts/seed-database.ts:55, test/helper.ts:34, test/plugins/scrypt.test.ts:15, test/routes/api/auth/auth.test.ts:22, test/routes/api/tasks/tasks.test.ts:65, and test/routes/api/users/users.test.ts:25. | Seed and test accounts use literal passwords written in TypeScript source rather than environment variables; values were not read or copied. | secret_in_source |
| fastify-demo | Reusable workflow fastify/workflows/.github/workflows/lock-threads.yml (.github/workflows/lock-threads.yml:19) and SonarCloud scan execution (.sonarcloud.properties:1). | Their commands and execution definitions live outside this repository. | outside_repository |
| fastify-demo | Local .env file values and HTTP vs HTTPS session cookie setup. | .env is untracked (.gitignore:79), .env.example:21 leaves COOKIE_SECRET empty (requires >=32 chars per README.md:25), and COOKIE_SECURED defaults to true (src/plugins/external/env.ts:63), which prevents browsers from storing cookies over plain local HTTP unless overridden. | not_established |
