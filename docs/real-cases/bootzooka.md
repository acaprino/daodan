# Bootzooka (`bootzooka`)

Written by `python tests/references/case_pages.py` from the references in `examples/bootzooka/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/softwaremill/bootzooka |
| commit | b6028a0864f1b87bd30f68b8b6450803f35a340d |
| licence | Apache-2.0 |
| why | Scala 3 and sbt multi-project backend (Tapir, Ox, Magnum, Flyway, PostgreSQL, OpenTelemetry, Mailgun/SMTP) paired with a React/TypeScript/Vite SPA frontend using generated OpenAPI React Query hooks and a Helm chart |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 53 |
| flows | 22 |
| flow steps | 131 |
| modules | 5 |
| entry points | 79 |
| routes joined to callers | 11 |
| external calls | 6 |
| stores | 7 |
| declared commands | 32 |
| proposed commands | 3 |
| environment variables | 46 |
| of which secret | 8 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bootzooka | altro |  |  |  | Full-stack application scaffolding template combining a Scala 3/Tapir/Ox/PostgreSQL backend with a React/TypeScript/Vite SPA frontend, OpenTelemetry observability, Docker packaging, and a Kubernetes Helm chart. | . | `[{"at": "README.md:5", "has": "Bootzooka is a scaffolding project"}, {"at": "build.sbt:138", "has": "name := \"bootzooka\""}]` |  |  |  |  |  |  |
| Web UI | applicazione |  | Bootzooka | Browser | Single-page React 19 and TypeScript web application built with Vite, Tailwind CSS, React Router, and TanStack Query hooks generated from the backend OpenAPI specification. | ui | `[{"at": "ui/package.json:2", "has": "\"name\": \"bootzooka-ui\""}, {"at": "ui/src/App.tsx:17", "has": "export const App"}]` |  |  |  |  |  |  |
| Backend API | servizio o API |  | Bootzooka |  | Scala 3 HTTP backend on Tapir, Netty, Ox virtual threads, Magnum, and Flyway exposing the /api/v1 JSON API, Swagger UI docs, static SPA resources, and background email delivery loops. | backend | `[{"at": "build.sbt:143", "has": "lazy val backend: Project"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/Main.scala:10", "has": "object Main extends OxApp.Simple"}]` |  |  |  |  |  |  |
| Database | database |  | Bootzooka | Postgres | Relational database schema managed by Flyway migrations and accessed via HikariCP and Magnum transactions, holding users, API keys, password reset codes, and scheduled emails. | backend/src/main/resources/db/migration/V1__create_schema.sql, backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala, backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DBConfig.scala, backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/Magnum.scala | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala:41", "has": "def createTestMigrate"}, {"at": "backend/src/main/resources/db/migration/V1__create_schema.sql:2", "has": "CREATE TABLE \"users\""}]` |  |  |  |  |  |  |
| Deployment and packaging | altro |  | Bootzooka |  | Multi-project sbt build, Docker image packaging, local development startup scripts, Docker Compose observability stack, and Kubernetes Helm chart. | build.sbt, project, docker-compose.yml, helm, backend-start.sh, backend-start.bat, frontend-start.sh | `[{"at": "build.sbt:208", "has": "lazy val docker: Project"}, {"at": "docker-compose.yml:1", "has": "services:"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Bootzooka |  | GitHub Actions workflows for application and Helm chart CI/publishing plus automated dependency update and pull-request merge configurations. | .github, .mergify.yml, .scala-steward.conf | `[{"at": ".github/workflows/bootzooka-ci.yml:1", "has": "name: Bootzooka CI"}, {"at": ".github/workflows/bootzooka-helm-ci.yaml:1", "has": "name: Bootzooka Helm Chart CI"}]` |  |  |  |  |  |  |
| Documentation site | altro |  | Bootzooka |  | Jekyll-based project documentation and top-level README describing architecture, stack, development setup, testing, and production deployment. | docs, README.md | `[{"at": "docs/_config.yml:1", "has": "name: Bootzooka Documentation"}, {"at": "README.md:10", "has": "Bootzooka documentation"}]` |  |  |  |  |  |  |
| Welcome | schermata |  | Web UI | Browser | Public landing page greeting visitors with links to the documentation, GitHub repository, and SoftwareMill. | ui/src/pages/Welcome/Welcome.tsx | `[{"at": "ui/src/App.tsx:23", "has": "path=\"/\" element={<Welcome />}"}, {"at": "ui/src/pages/Welcome/Welcome.tsx:8", "has": "Welcome to Bootzooka!"}]` | GET / |  |  |  |  |  |
| Login | schermata |  | Web UI | Browser | Public-only sign-in form accepting login or email and password, storing the returned API key, loading the user profile, and linking to password recovery. | ui/src/pages/Login/index.tsx | `[{"at": "ui/src/App.tsx:26", "has": "path=\"/login\" element={<Login />}"}, {"at": "ui/src/pages/Login/index.tsx:90", "has": "<CardTitle>Login</CardTitle>"}]` | GET /login |  |  |  |  |  |
| Register | schermata |  | Web UI | Browser | Public-only registration form creating a new user account with Zod validation and storing the returned API key. | ui/src/pages/Register/index.tsx | `[{"at": "ui/src/App.tsx:27", "has": "path=\"/register\" element={<Register />}"}, {"at": "ui/src/pages/Register/index.tsx:81", "has": "<CardTitle>Register</CardTitle>"}]` | GET /register |  |  |  |  |  |
| Recover Password | schermata |  | Web UI | Browser | Public-only form allowing a user to submit a login or email address to trigger a password recovery email. | ui/src/pages/RecoverLostPassword/index.tsx | `[{"at": "ui/src/App.tsx:29", "has": "path=\"/recover-lost-password\""}, {"at": "ui/src/pages/RecoverLostPassword/index.tsx:60", "has": "<CardTitle>Recover Password</CardTitle>"}]` | GET /recover-lost-password |  |  |  |  |  |
| Secret Main | schermata |  | Web UI | Browser | Protected landing screen visible only to authenticated users. | ui/src/pages/SecretMain/SecretMain.tsx | `[{"at": "ui/src/App.tsx:35", "has": "path=\"/main\" element={<SecretMain />}"}, {"at": "ui/src/pages/SecretMain/SecretMain.tsx:5", "has": "Shhhh, this is a secret place."}]` | GET /main |  |  |  |  |  |
| Profile | schermata |  | Web UI | Browser | Protected user account screen hosting two forms: Profile details (login and email update) and Password details (current and new password update). | ui/src/pages/Profile | `[{"at": "ui/src/App.tsx:36", "has": "path=\"/profile\" element={<Profile />}"}, {"at": "ui/src/pages/Profile/components/ProfileDetails.tsx:49", "has": "<CardTitle>Profile details</CardTitle>"}, {"at": "ui/src/pages/Profile/components/PasswordDetails.tsx:70", "has": "<CardTitle>Password details</CardTitle>"}]` | GET /profile |  |  |  |  |  |
| Not Found | schermata |  | Web UI | Browser | Catch-all 404 screen shown for unmatched frontend paths, with navigation links back to the home page, SoftwareMill, and GitHub. | ui/src/pages/NotFound/NotFound.tsx | `[{"at": "ui/src/App.tsx:39", "has": "path=\"/*\" element={<NotFound />}"}, {"at": "ui/src/pages/NotFound/NotFound.tsx:16", "has": "<CardTitle>Ooops!</CardTitle>"}]` | GET /* |  |  |  |  |  |
| App shell and navigation | funzionalità |  | Web UI | Browser | Root layout, router, UserContext state reducer, ProtectedRoute and PublicOnlyRoute guards, desktop/mobile navigation bars with logout button, footer displaying backend build SHA, and session restoration hook. | ui/index.html, ui/src/main.tsx, ui/src/App.tsx, ui/src/components/AppLayout, ui/src/components/AppNavbar, ui/src/components/AppFooter, ui/src/components/ProtectedRoute, ui/src/components/PublicOnlyRoute, ui/src/components/ErrorMessage, ui/src/components/ui, ui/src/contexts, ui/src/hooks/auth.ts, ui/src/consts.ts, ui/src/lib | `[{"at": "ui/src/components/AppLayout/index.tsx:8", "has": "useUserCheck();"}, {"at": "ui/src/components/AppNavbar/index.tsx:46", "has": "usePostUserLogout"}, {"at": "ui/src/components/AppFooter/index.tsx:8", "has": "useGetAdminVersion"}]` |  |  |  |  |  |  |
| Generated API client | funzionalità |  | Web UI |  | TypeScript schemas and TanStack Query hooks generated by @openapi-codegen from backend/target/openapi.yaml, paired with apiFetcher which injects the Authorization Bearer token from localStorage and calls window.fetch. | ui/src/api, ui/openapi-codegen.config.ts | `[{"at": "ui/src/api/apiComponents.ts:2", "has": "Generated by @openapi-codegen"}, {"at": "ui/src/api/apiFetcher.ts:79", "has": "window.fetch("}]` |  |  |  |  |  |  |
| Browser API key | entità |  | Web UI | Browser | JSON-serialized API key persisted in browser localStorage under key 'apiKey', read on startup and on every API request to authenticate the user. | ui/src/hooks/auth.ts, ui/src/consts.ts, store:localStorage/apiKey | `[{"at": "ui/src/consts.ts:1", "has": "STORAGE_API_KEY = 'apiKey'"}, {"at": "ui/src/api/apiFetcher.ts:52", "has": "localStorage.getItem(STORAGE_API_KEY)"}]` |  |  |  |  |  |  |
| UI configuration | filesystem |  | Web UI |  | Vite environment configuration supplying VITE_APP_BASE_URL (rewritten at build/dev time to process.env.REACT_APP_BASE_URL) and dev server port 8081. | ui/.env.example, ui/vite.config.ts | `[{"at": "ui/.env.example:1", "has": "VITE_APP_BASE_URL"}, {"at": "ui/vite.config.ts:11", "has": "REACT_APP_BASE_URL"}]` |  |  |  |  |  |  |
| HTTP server and SPA hosting | servizio o API |  | Backend API |  | Tapir Netty synchronous HTTP server mounting all /api/v1 routes, CORS, OpenTelemetry tracing/metrics and trace-ID MDC interceptors, Swagger UI at /api/v1/docs, and static SPA files from classpath /webapp with index.html fallback. | backend/src/main/scala/com/softwaremill/bootzooka/Main.scala, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala, backend/src/main/scala/com/softwaremill/bootzooka/http, backend/src/main/scala/com/softwaremill/bootzooka/Fail.scala, backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/SetTraceIdInMDCInterceptor.scala, backend/src/main/scala/com/softwaremill/bootzooka/logging | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:56", "has": "SwaggerInterpreter("}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:67", "has": "staticResourcesGetServerEndpoint"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:77", "has": "NettySyncServer("}]` | GET /api/v1/docs, GET /* |  |  |  |  |  |
| User routes | servizio o API |  | Backend API |  | Tapir endpoints and UserService handling registration, sign-in, sign-out, profile lookup, login/email update, password change with Argon2id hashing, and registration counter metric. | backend/src/main/scala/com/softwaremill/bootzooka/user | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:63", "has": "val registerUserEndpoint"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:69", "has": "val loginEndpoint"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:29", "has": "def registerNewUser"}]` | POST /api/v1/user/register, POST /api/v1/user/login, POST /api/v1/user/logout, POST /api/v1/user/changepassword, GET /api/v1/user, POST /api/v1/user |  |  |  |  |  |
| Password reset routes | servizio o API |  | Backend API |  | Tapir endpoints and PasswordResetService creating one-time password reset codes, scheduling reset emails, and updating user passwords after validating a reset code. | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala:29", "has": "val passwordResetEndpoint"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala:34", "has": "val forgotPasswordEndpoint"}]` | POST /api/v1/passwordreset/forgot, POST /api/v1/passwordreset/reset |  |  |  |  |  |
| Version route | servizio o API |  | Backend API |  | Public endpoint returning the git commit SHA embedded at compile time by sbt-buildinfo. | backend/src/main/scala/com/softwaremill/bootzooka/admin | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/admin/VersionApi.scala:27", "has": "private val versionEndpoint"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/admin/VersionApi.scala:18", "has": "Version_OUT(BuildInfo.lastCommitHash)"}]` | GET /api/v1/admin/version |  |  |  |  |  |
| Token authentication | autenticazione |  | Backend API |  | Generic token authenticator verifying Bearer API keys and one-time password reset codes against PostgreSQL with expiry deletion and random delay against timing attacks, plus ApiKeyService lifecycle management. | backend/src/main/scala/com/softwaremill/bootzooka/security, backend/src/main/scala/com/softwaremill/bootzooka/util | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:16", "has": "class Auth[T]"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyService.scala:12", "has": "class ApiKeyService"}]` |  |  |  |  |  |  |
| Email batch sender | lavoro a orario |  | Backend API |  | Email rendering and delivery subsystem: renders plain-text templates when emails are scheduled, and runs a periodic Ox background loop polling batches from scheduled_emails every email-send-interval (default 1 second), delivering via Mailgun, SMTP, or DummyEmailSender, and deleting sent rows. | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala, backend/src/main/scala/com/softwaremill/bootzooka/email/sender, backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala, backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplateRenderer.scala, backend/src/main/scala/com/softwaremill/bootzooka/email/EmailConfig.scala, backend/src/main/resources/templates/email | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:39", "has": "foreverPeriodically(\"Exception when sending emails\")"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/email/sender/EmailSender.scala:10", "has": "def create("}]` |  |  |  |  |  |  |
| Email queue metrics job | lavoro a orario |  | Backend API |  | Periodic Ox background loop counting pending rows in scheduled_emails every email-send-interval and updating the OpenTelemetry bootzooka_email_queue_gauge metric. | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala::startProcesses, backend/src/main/scala/com/softwaremill/bootzooka/metrics/Metrics.scala | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:43", "has": "foreverPeriodically(\"Exception when counting emails\")"}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/metrics/Metrics.scala:17", "has": "bootzooka_email_queue_gauge"}]` |  |  |  |  |  |  |
| Backend configuration | filesystem |  | Backend API |  | HOCON configuration (application.conf) loaded by PureConfig with environment variable overrides, Logback configuration with OpenTelemetry appender, and Password4j salt settings. | backend/src/main/resources/application.conf, backend/src/main/resources/logback.xml, backend/src/main/resources/psw4j.properties, backend/src/main/scala/com/softwaremill/bootzooka/config | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/config/Config.scala:40", "has": "ConfigSource.default.loadOrThrow[Config]"}, {"at": "backend/src/main/resources/application.conf:1", "has": "api {"}]` |  |  |  |  |  |  |
| OpenAPI description generator | funzionalità |  | Backend API |  | Build-time Scala main entry point exporting Tapir endpoint definitions to backend/target/openapi.yaml for frontend code generation. | backend/src/main/scala/com/softwaremill/bootzooka/OpenAPIDescription.scala | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/OpenAPIDescription.scala:12", "has": "@main def writeOpenAPIDescription"}, {"at": "build.sbt:149", "has": "generateOpenAPIDescription :="}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | User account record storing id, login, lowercase login, lowercase email, Argon2id password hash, and creation timestamp in the users table. | backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala, store:database/users | `[{"at": "backend/src/main/resources/db/migration/V1__create_schema.sql:2", "has": "CREATE TABLE \"users\""}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala:46", "has": "@SqlName(\"users\")"}]` |  |  |  |  |  |  |
| API key | entità |  | Database | Database | Bearer authentication token record linking an opaque token id to a user_id with created_on and valid_until timestamps in the api_keys table. | backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyModel.scala, store:database/api_keys | `[{"at": "backend/src/main/resources/db/migration/V1__create_schema.sql:17", "has": "CREATE TABLE \"api_keys\""}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyModel.scala:22", "has": "@SqlName(\"api_keys\")"}]` |  |  |  |  |  |  |
| Password reset code | entità |  | Database | Database | One-time password recovery token stored in password_reset_codes with user_id foreign key and valid_until expiry timestamp. | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetCodeModel.scala, store:database/password_reset_codes | `[{"at": "backend/src/main/resources/db/migration/V1__create_schema.sql:30", "has": "CREATE TABLE \"password_reset_codes\""}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetCodeModel.scala:19", "has": "@SqlName(\"password_reset_codes\")"}]` |  |  |  |  |  |  |
| Scheduled email | entità |  | Database | Database | Outbox table row in scheduled_emails queuing outgoing registration, password reset, password change, and profile change notifications for asynchronous delivery. | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailModel.scala, store:database/scheduled_emails | `[{"at": "backend/src/main/resources/db/migration/V1__create_schema.sql:43", "has": "CREATE TABLE \"scheduled_emails\""}, {"at": "backend/src/main/scala/com/softwaremill/bootzooka/email/EmailModel.scala:18", "has": "private case class ScheduledEmails"}]` |  |  |  |  |  |  |
| sbt build and Docker packaging | altro |  | Deployment and packaging |  | sbt 2 build definition coordinating backend compilation, OpenAPI export, yarn frontend build and tests, project renaming command, dev startup scripts, and Docker image assembly via sbt-native-packager. | build.sbt, project, backend-start.sh, backend-start.bat, frontend-start.sh | `[{"at": "build.sbt:220", "has": "generateOpenAPIDescription, yarnTask.toTask(\" build\"), copyWebapp"}, {"at": "project/RenameProject.scala:139", "has": "Command(\"renameProject\""}]` |  |  |  |  |  |  |
| Docker Compose stack | altro |  | Deployment and packaging |  | Local three-container composition starting Bootzooka (port 8080), PostgreSQL 17.5 (port 25432), and Grafana LGTM observability stack (port 3000, OTLP port 4318). | docker-compose.yml | `[{"at": "docker-compose.yml:2", "has": "bootzooka:"}, {"at": "docker-compose.yml:21", "has": "bootzooka-db:"}, {"at": "docker-compose.yml:31", "has": "observability:"}]` |  |  |  |  |  |  |
| Helm chart | altro |  | Deployment and packaging |  | Kubernetes Helm chart deploying Bootzooka with ConfigMap, Secret, Service, optional Nginx Ingress, Bitnami PostgreSQL subchart dependency, and PostgreSQL connection test hook. | helm/bootzooka | `[{"at": "helm/bootzooka/Chart.yaml:4", "has": "name: bootzooka"}, {"at": "helm/bootzooka/templates/deployment.yaml:1", "has": "apiVersion: apps/v1"}]` |  |  |  |  |  |  |
| Bootzooka CI workflow | altro |  | Repository automation | Github Actions | CI/CD workflow generating OpenAPI spec, running sbt testFull and yarn build on PRs/pushes, and publishing Docker images to Docker Hub on master. | .github/workflows/bootzooka-ci.yml | `[{"at": ".github/workflows/bootzooka-ci.yml:48", "has": "run: sbt testFull"}, {"at": ".github/workflows/bootzooka-ci.yml:89", "has": "docker/Docker/publish"}]` |  |  |  |  |  |  |
| Helm CI workflow | altro |  | Repository automation | Github Actions | CI workflow linting, installing, and testing the Helm chart on kind Kubernetes clusters (v1.31.9, v1.32.5, v1.33.2) and verifying helm-docs output. | .github/workflows/bootzooka-helm-ci.yaml, .github/helm-ct.yml | `[{"at": ".github/workflows/bootzooka-helm-ci.yaml:53", "has": "run: ct lint"}, {"at": ".github/workflows/bootzooka-helm-ci.yaml:103", "has": "run: ct install"}]` |  |  |  |  |  |  |
| Dependency and PR automation | lavoro a orario |  | Repository automation | Github Actions | Scheduled Scala Steward and Dependabot updates alongside labeler, release-drafter, and Mergify auto-merge rules. | .github/workflows/scala-steward.yml, .github/dependabot.yml, .github/labeler.yml, .github/release-drafter.yaml, .mergify.yml, .scala-steward.conf | `[{"at": ".github/workflows/scala-steward.yml:6", "has": "cron: '0 0 * * *'"}, {"at": ".github/dependabot.yml:3", "has": "package-ecosystem: \"npm\""}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | Unauthenticated person browsing the Welcome page, registering a new account, signing in, or requesting a password reset email. |  | `[{"at": "ui/src/pages/Register/index.tsx:161", "has": "Create new account"}, {"at": "ui/src/pages/Login/index.tsx:149", "has": "Login"}]` |  | ui/src/pages/Welcome/Welcome.tsx:8, ui/src/pages/Register/index.tsx:81, ui/src/pages/Login/index.tsx:90 |  |  |  |  |
| Signed-in user | attore | external |  |  | Authenticated user viewing the protected main page, updating profile details, changing password, or signing out. |  | `[{"at": "ui/src/pages/Profile/components/ProfileDetails.tsx:91", "has": "Update profile details"}, {"at": "ui/src/pages/Profile/components/PasswordDetails.tsx:127", "has": "Update password details"}]` |  | ui/src/pages/SecretMain/SecretMain.tsx:5, ui/src/pages/Profile/components/ProfileDetails.tsx:91, ui/src/components/AppNavbar/index.tsx:67 |  |  |  |  |
| API client | attore | external |  |  | Direct HTTP consumer invoking /api/v1 endpoints (for example via Swagger UI or an external client), notably required to complete password reset via POST /api/v1/passwordreset/reset because the SPA has no reset screen. |  | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala:30", "has": "PasswordResetPath / \"reset\""}]` |  | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala:29, backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:56 |  |  |  |  |
| Developer | attore | external |  |  | Developer or operator running local backend/frontend dev servers, running tests, inspecting Swagger UI, or deploying via Docker Compose and Helm. |  | `[{"at": "backend-start.sh:12", "has": "sbt --server \"~backend/reStart\""}, {"at": "frontend-start.sh:4", "has": "yarn start"}]` |  | backend-start.sh:12, frontend-start.sh:4, README.md:37 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the React SPA, issuing fetch requests to the backend API, and persisting the API key in localStorage. |  | `[{"at": "ui/index.html:6", "has": "width=device-width"}, {"at": "ui/src/api/apiFetcher.ts:79", "has": "window.fetch("}]` |  | ui/index.html:6, ui/package.json:87, ui/src/api/apiFetcher.ts:52 |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL database server storing Bootzooka's tables (users, api_keys, password_reset_codes, scheduled_emails). |  | `[{"at": "backend/src/main/resources/application.conf:30", "has": "org.postgresql.Driver"}, {"at": "docker-compose.yml:22", "has": "postgres:17.5"}]` |  | backend/src/main/resources/application.conf:24, docker-compose.yml:22, helm/bootzooka/Chart.yaml:23 | postgresql | provider | relational database server | JDBC over TCP via HikariCP, Magnum, and Flyway migrations |
| Mailgun | servizio o API | external |  |  | Optional external email delivery API used when email.mailgun.enabled is true. |  | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:15", "has": ".post(uri\"${config.url}\")"}, {"at": "backend/src/main/resources/application.conf:41", "has": "https://api.eu.mailgun.net/v3/"}]` |  | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:13, backend/src/main/resources/application.conf:41 | mailgun | provider | outgoing e-mail API | HTTP POST with HTTP Basic API key authentication via sttp |
| SMTP mail server | servizio o API | external |  |  | Optional external SMTP/SMTPS relay used when email.smtp.enabled is true and Mailgun is disabled. |  | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:96", "has": "session.getTransport(\"smtps\")"}, {"at": "backend/src/main/resources/application.conf:55", "has": "enabled = false"}]` |  | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:66, backend/src/main/resources/application.conf:54, helm/bootzooka/values.yaml:38 |  | provider | outgoing e-mail server | SMTP or SMTPS over TCP via JavaMail |
| OpenTelemetry Collector | servizio o API | external |  |  | OTLP endpoint collecting HTTP/sttp traces, JVM/Tapir/custom metrics, and Logback logs when OTEL_SDK_DISABLED is false. |  | `[{"at": "backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68", "has": "AutoConfiguredOpenTelemetrySdk"}, {"at": "docker-compose.yml:15", "has": "OTEL_EXPORTER_OTLP_ENDPOINT"}]` |  | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/resources/logback.xml:15, docker-compose.yml:15 | otel-collector | provider | telemetry receiver for traces, metrics, and logs | OTLP over HTTP protobuf exported by the OpenTelemetry Java SDK |
| Grafana LGTM | servizio o API | external |  |  | All-in-one grafana/otel-lgtm container defined in docker-compose.yml for inspecting Bootzooka telemetry locally. |  | `[{"at": "docker-compose.yml:32", "has": "image: 'grafana/otel-lgtm'"}]` |  | docker-compose.yml:32 | grafana.lgtm | provider | local observability stack (Grafana, Prometheus, Loki, Tempo) | Docker Compose container bundling OTLP ingestion and Grafana dashboard on port 3000 |
| Docker Hub | altro | external |  |  | Registry providing eclipse-temurin:21, postgres:17.5, grafana/otel-lgtm, and bitnami/postgresql images, and hosting published softwaremill/bootzooka images. |  | `[{"at": "build.sbt:224", "has": "eclipse-temurin:21"}, {"at": ".github/workflows/bootzooka-ci.yml:82", "has": "Login to DockerHub"}]` |  | build.sbt:224, .github/workflows/bootzooka-ci.yml:82, docker-compose.yml:3 | docker-hub | provider | container image registry | base image pull at build and image push from CI |
| Github Actions | servizio o API | external |  |  | Hosted GitHub runner executing verification, Docker publishing, Helm kind testing, and daily Scala Steward jobs. |  | `[{"at": ".github/workflows/bootzooka-ci.yml:21", "has": "runs-on: ubuntu-24.04"}, {"at": ".github/workflows/bootzooka-helm-ci.yaml:22", "has": "runs-on: ubuntu-24.04"}]` |  | .github/workflows/bootzooka-ci.yml:21, .github/workflows/bootzooka-helm-ci.yaml:22, .github/workflows/scala-steward.yml:15 | github.actions | provider | CI/CD workflow runner | workflow YAML files executed on repository events and cron schedules |
| Dependabot | servizio o API | external |  |  | GitHub bot opening daily pull requests for npm packages in ui/. |  | `[{"at": ".github/dependabot.yml:4", "has": "directory: \"./ui\""}]` |  | .github/dependabot.yml:3 | dependabot | provider | automated frontend dependency updates | configuration file evaluated daily for ./ui npm dependencies |
| Mergify | altro | external |  |  | Bot deleting merged head branches and merging verified automated dependency pull requests. |  | `[{"at": ".mergify.yml:1", "has": "pull_request_rules:"}]` |  | .mergify.yml:1 | mergify | provider | pull request merge automation | rule configuration evaluated on GitHub pull requests |
| Nginx | gateway | external |  |  | External Ingress controller referenced by default in the Bootzooka Helm chart values. |  | `[{"at": "helm/bootzooka/values.yaml:74", "has": "kubernetes.io/ingress.class: nginx"}]` |  | helm/bootzooka/values.yaml:74, helm/bootzooka/templates/ingress.yaml:9 | nginx | provider | Kubernetes ingress controller | Ingress annotation routing external HTTP/TLS traffic to the Bootzooka Kubernetes Service |
| Bitnami Helm registry | altro | external |  |  | External chart repository providing the postgresql (^16) dependency chart for Bootzooka Kubernetes deployments. |  | `[{"at": "helm/bootzooka/Chart.yaml:25", "has": "oci://registry-1.docker.io/bitnamicharts"}]` |  | helm/bootzooka/Chart.yaml:25, .github/helm-ct.yml:5 |  | provider | Helm chart repository for the PostgreSQL subchart | OCI registry dependency in Chart.yaml and chart-testing repo list |

## 4. Flows

### User registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Register, Generated API client, User routes, User, Token authentication, API key, Scheduled email, Browser API key, App shell and navigation, Secret Main |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Register | Create new account form submission |
| rotta | User routes | POST /api/v1/user/register |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | new user record persisted |
| state change | API key | new API key persisted |
| state change | Scheduled email | registration confirmation email queued |
| state change | Browser API key | API key persisted in localStorage |
| shown value | Secret Main | protected main screen shown after sign-in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Register | login, email, and password form submission | attiva | ui/src/pages/Register/index.tsx:92 | mutate({ body: data }) |
| 2 | Register | Generated API client | registration payload | chiama | ui/src/pages/Register/index.tsx:59 | usePostUserRegister |
| 3 | Generated API client | User routes | POST /api/v1/user/register with credentials JSON | chiama | ui/src/api/apiComponents.ts:41 | url: "/user/register" |
| 4 | User | User routes | uniqueness check on login and email | legge | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:37 | userModel.findByLogin |
| 5 | User routes | User | new user row with Argon2id password hash | scrive | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:47 | userModel.insert(user) |
| 6 | User routes | Scheduled email | queued registration confirmation email | scrive | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:48 | emailScheduler.schedule |
| 7 | User routes | Token authentication | request to issue initial API key | chiama | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:49 | apiKeyService.create |
| 8 | Token authentication | API key | new API key row with expiry | scrive | backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyService.scala:19 | apiKeyModel.insert(apiKey) |
| 9 | Register | Browser API key | returned API key saved to localStorage | scrive | ui/src/pages/Register/index.tsx:61 | setApiKeyState({ apiKey }) |
| 10 | Browser API key | App shell and navigation | stored API key triggering profile fetch and PublicOnlyRoute redirect | legge | ui/src/hooks/auth.ts:15 | useApiKeyState() |
| 11 | App shell and navigation | Secret Main | navigation to /main once signed in | chiama | ui/src/components/PublicOnlyRoute/index.tsx:14 | navigate('/main') |

### User sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, Generated API client, User routes, User, Token authentication, API key, Browser API key, App shell and navigation, Secret Main |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Login form submission |
| rotta | User routes | POST /api/v1/user/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API key | new API key stored |
| state change | Browser API key | API key stored in localStorage |
| shown value | Secret Main | protected main screen shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | login or email and password submission | attiva | ui/src/pages/Login/index.tsx:102 | mutateAsync({ body: data }) |
| 2 | Login | Generated API client | credentials payload | chiama | ui/src/pages/Login/index.tsx:65 | usePostUserLogin |
| 3 | Generated API client | User routes | POST /api/v1/user/login | chiama | ui/src/api/apiComponents.ts:85 | url: "/user/login" |
| 4 | User | User routes | user lookup by lowercase login or email for Argon2id verification | legge | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:63 | userModel.findByLoginOrEmail |
| 5 | User routes | Token authentication | request to issue session API key | chiama | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:65 | apiKeyService.create |
| 6 | Token authentication | API key | new API key record | scrive | backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyService.scala:19 | apiKeyModel.insert(apiKey) |
| 7 | Login | Browser API key | returned API key saved to localStorage | scrive | ui/src/pages/Login/index.tsx:67 | setApiKeyState({ apiKey }) |
| 8 | Login | Generated API client | profile query with Bearer token | chiama | ui/src/pages/Login/index.tsx:71 | useGetUser( |
| 9 | Generated API client | User routes | GET /api/v1/user with Authorization Bearer header | chiama | ui/src/api/apiComponents.ts:225 | url: "/user" |
| 10 | User routes | Token authentication | Bearer API key verification | chiama | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:35 | auth(authData) |
| 11 | API key | Token authentication | API key validity and user_id | legge | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:25 | authTokenOps.findById(id) |
| 12 | User | User routes | user login, email, and createdOn | legge | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:59 | userModel.findById(id) |
| 13 | Login | App shell and navigation | LOG_IN dispatch populating UserContext | scrive | ui/src/pages/Login/index.tsx:81 | dispatch({ type: 'LOG_IN', user }) |
| 14 | App shell and navigation | Secret Main | redirect from public-only route to /main | chiama | ui/src/components/PublicOnlyRoute/index.tsx:14 | navigate('/main') |

### Session restoration and route protection

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Signed-in user, App shell and navigation, Browser API key, Generated API client, User routes, Token authentication, API key, User, Secret Main, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App shell and navigation | AppLayout mount running useUserCheck |
| rotta | User routes | GET /api/v1/user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Secret Main | protected screen rendered when authenticated |
| shown value | Login | redirect to sign-in screen when unauthenticated |
| state change | API key | expired API key pruned if encountered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | App shell and navigation | opening the app or a protected route | attiva | ui/src/components/AppLayout/index.tsx:8 | useUserCheck(); |
| 2 | Browser API key | App shell and navigation | persisted API key from localStorage | legge | ui/src/hooks/auth.ts:15 | useApiKeyState() |
| 3 | App shell and navigation | Generated API client | GET /user request with Bearer header | chiama | ui/src/hooks/auth.ts:18 | useGetUser( |
| 4 | Generated API client | User routes | GET /api/v1/user | chiama | ui/src/api/apiComponents.ts:225 | url: "/user" |
| 5 | User routes | Token authentication | Bearer API key check | chiama | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:46 | authedEndpoint(getUserEndpoint) |
| 6 | API key | Token authentication | stored API key lookup | legge | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:25 | authTokenOps.findById(id) |
| 7 | Token authentication | API key | deletion of expired API key | scrive | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:33 | authTokenOps.delete(token) |
| 8 | User | User routes | authenticated user profile | legge | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:59 | userModel.findById(id) |
| 9 | App shell and navigation | Secret Main | access granted to protected route when UserContext has a user | chiama | ui/src/components/ProtectedRoute/index.tsx:11 | <Outlet /> |
| 10 | App shell and navigation | Login | redirect to /login when unauthenticated | chiama | ui/src/components/ProtectedRoute/index.tsx:13 | <Navigate to="/login" |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, App shell and navigation, Browser API key, Generated API client, User routes, Token authentication, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and navigation | Logout button in navbar |
| rotta | User routes | POST /api/v1/user/logout |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API key | API key removed from database |
| state change | Browser API key | localStorage apiKey cleared and QueryClient cache reset |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | App shell and navigation | click on Logout in the navbar | attiva | ui/src/components/AppNavbar/index.tsx:68 | logout({ body: { apiKey } }) |
| 2 | Browser API key | App shell and navigation | current API key sent in request body | legge | ui/src/components/AppNavbar/index.tsx:41 | useApiKeyState() |
| 3 | Browser API key | Generated API client | Bearer token for Authorization header | legge | ui/src/api/apiFetcher.ts:52 | localStorage.getItem(STORAGE_API_KEY) |
| 4 | App shell and navigation | Generated API client | logout mutation call | chiama | ui/src/components/AppNavbar/index.tsx:46 | usePostUserLogout |
| 5 | Generated API client | User routes | POST /api/v1/user/logout | chiama | ui/src/api/apiComponents.ts:139 | url: "/user/logout" |
| 6 | User routes | Token authentication | Bearer authentication check and key invalidation | chiama | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:38 | userService.logout |
| 7 | API key | Token authentication | Bearer token lookup | legge | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:25 | authTokenOps.findById(id) |
| 8 | Token authentication | API key | deletion of invalidated API key | scrive | backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyService.scala:25 | apiKeyModel.delete(id) |
| 9 | App shell and navigation | Browser API key | clearing API key from localStorage | scrive | ui/src/components/AppNavbar/index.tsx:48 | setApiKeyState(null) |

### Password recovery request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Recover Password, Generated API client, Password reset routes, User, Password reset code, Scheduled email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recover Password | Reset Password form submission |
| rotta | Password reset routes | POST /api/v1/passwordreset/forgot |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Password reset code | one-time reset code persisted if user exists |
| state change | Scheduled email | password reset email queued for delivery |
| shown value | Recover Password | success toast displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Recover Password | login or email submission | attiva | ui/src/pages/RecoverLostPassword/index.tsx:73 | mutate({ body: data }) |
| 2 | Recover Password | Generated API client | forgot-password payload | chiama | ui/src/pages/RecoverLostPassword/index.tsx:42 | usePostPasswordresetForgot |
| 3 | Generated API client | Password reset routes | POST /api/v1/passwordreset/forgot | chiama | ui/src/api/apiComponents.ts:412 | url: "/passwordreset/forgot" |
| 4 | User | Password reset routes | user lookup by login or email | legge | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala:27 | userModel.findByLoginOrEmail |
| 5 | Password reset routes | Password reset code | one-time reset code row with valid_until | scrive | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala:38 | passwordResetCodeModel.insert |
| 6 | Password reset routes | Scheduled email | queued reset email containing formatted resetLink | scrive | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala:43 | emailScheduler.schedule |

### Password reset by code

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, Password reset routes, Token authentication, Password reset code, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Password reset routes | POST /api/v1/passwordreset/reset |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Password reset code | one-time reset code deleted |
| state change | User | user password hash replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Password reset routes | POST /api/v1/passwordreset/reset with reset code and new password | attiva | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala:30 | PasswordResetPath / "reset" |
| 2 | Password reset routes | Token authentication | one-time code verification | chiama | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala:50 | auth(code.asId[PasswordResetCode]) |
| 3 | Password reset code | Token authentication | reset code record and expiry check | legge | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:25 | authTokenOps.findById(id) |
| 4 | Token authentication | Password reset code | one-time consumption deleting valid or expired code | scrive | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:36 | authTokenOps.deleteWhenValid |
| 5 | Password reset routes | User | new Argon2id password hash | scrive | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala:52 | userModel.updatePassword |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Profile, Browser API key, Generated API client, User routes, Token authentication, API key, User, Scheduled email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile | Update password details form submission |
| rotta | User routes | POST /api/v1/user/changepassword |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | password hash updated |
| state change | API key | all prior API keys invalidated and a new key created |
| state change | Scheduled email | password change email queued |
| state change | Browser API key | localStorage updated with new API key |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile | current and new password submission | attiva | ui/src/pages/Profile/components/PasswordDetails.tsx:78 | mutate({ body }) |
| 2 | Profile | Generated API client | password change mutation | chiama | ui/src/pages/Profile/components/PasswordDetails.tsx:59 | usePostUserChangepassword |
| 3 | Browser API key | Generated API client | Bearer API key for Authorization header | legge | ui/src/api/apiFetcher.ts:52 | localStorage.getItem(STORAGE_API_KEY) |
| 4 | Generated API client | User routes | POST /api/v1/user/changepassword | chiama | ui/src/api/apiComponents.ts:186 | url: "/user/changepassword" |
| 5 | User routes | Token authentication | Bearer API key authentication | chiama | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:41 | authedEndpoint(changePasswordEndpoint) |
| 6 | API key | Token authentication | token verification | legge | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:25 | authTokenOps.findById(id) |
| 7 | User | User routes | stored user password hash for verification | legge | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:117 | userModel.findById(userId) |
| 8 | User routes | User | new Argon2id password hash | scrive | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:125 | userModel.updatePassword |
| 9 | User routes | Scheduled email | queued password change notification email | scrive | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:127 | emailScheduler.schedule |
| 10 | User routes | Token authentication | invalidate all existing keys and issue replacement key | chiama | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:130 | apiKeyService.invalidateAllForUser |
| 11 | Token authentication | API key | deletion of prior keys and insertion of new API key | scrive | backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyService.scala:29 | apiKeyModel.deleteAllForUser |
| 12 | Profile | Browser API key | replacement API key stored in localStorage | scrive | ui/src/pages/Profile/components/PasswordDetails.tsx:61 | setStorageApiKeyState({ apiKey: newApiKey }) |

### Profile update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Profile, Browser API key, Generated API client, User routes, Token authentication, API key, User, Scheduled email, App shell and navigation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile | Update profile details form submission |
| rotta | User routes | POST /api/v1/user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | login and/or email updated in database |
| state change | Scheduled email | profile change notification email queued when any field changed |
| state change | App shell and navigation | UserContext dispatch executed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile | updated login and email submission | attiva | ui/src/pages/Profile/components/ProfileDetails.tsx:57 | mutation.mutate({ body }) |
| 2 | Profile | Generated API client | profile update payload | chiama | ui/src/pages/Profile/components/ProfileDetails.tsx:30 | usePostUser( |
| 3 | Browser API key | Generated API client | Bearer API key for Authorization header | legge | ui/src/api/apiFetcher.ts:52 | localStorage.getItem(STORAGE_API_KEY) |
| 4 | Generated API client | User routes | POST /api/v1/user | chiama | ui/src/api/apiComponents.ts:324 | url: "/user", method: "post" |
| 5 | User routes | Token authentication | Bearer API key check | chiama | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:51 | authedEndpoint(updateUserEndpoint) |
| 6 | API key | Token authentication | token verification | legge | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:25 | authTokenOps.findById(id) |
| 7 | User | User routes | conflict check on target login and email | legge | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:76 | userModel.findByLogin |
| 8 | User routes | User | updated login and/or email columns | scrive | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:83 | userModel.updateLogin |
| 9 | User routes | Scheduled email | queued profile details change notification email | scrive | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:105 | emailScheduler.schedule |
| 10 | Profile | App shell and navigation | UPDATE_USER_DATA dispatch updating UserContext | scrive | ui/src/pages/Profile/components/ProfileDetails.tsx:32 | dispatch({ type: 'UPDATE_USER_DATA' |

### API key replication between database and browser

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | API key, Browser API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | API key | API key created, rotated, or deleted in api_keys |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser API key | matching API key held in browser localStorage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API key | Browser API key | opaque bearer API key string | stessa informazione | ui/src/hooks/auth.ts:12 | useLocalStorage<ApiKeyState \| null>(STORAGE_API_KEY) |

### Welcome page and SPA delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, HTTP server and SPA hosting, App shell and navigation, Welcome, Not Found |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HTTP server and SPA hosting | GET /* serving SPA resources |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Welcome | landing page displayed on / |
| shown value | Not Found | 404 screen displayed on unknown paths |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | HTTP server and SPA hosting | browser request for / or SPA path | attiva | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:67 | staticResourcesGetServerEndpoint |
| 2 | HTTP server and SPA hosting | App shell and navigation | index.html and static JS/CSS assets from classpath /webapp | trasferisce | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:70 | defaultFile(List("index.html")) |
| 3 | App shell and navigation | Welcome | client-side route match for / | chiama | ui/src/App.tsx:23 | path="/" element={<Welcome />} |
| 4 | App shell and navigation | Not Found | fallback route match for unmatched paths | chiama | ui/src/App.tsx:39 | path="/*" element={<NotFound />} |
| 5 | Welcome | Visitor | rendered welcome screen and external links | trasferisce | ui/src/pages/Welcome/Welcome.tsx:8 | Welcome to Bootzooka! |

### Protected area navigation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, App shell and navigation, Secret Main |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and navigation | Home link in AppNavbar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Secret Main | secret authenticated page displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | App shell and navigation | click on Home navbar item (/main) | attiva | ui/src/components/AppNavbar/index.tsx:26 | href: '/main' |
| 2 | App shell and navigation | Secret Main | protected route render of /main | chiama | ui/src/App.tsx:35 | path="/main" element={<SecretMain />} |
| 3 | Secret Main | Signed-in user | authenticated welcome message | trasferisce | ui/src/pages/SecretMain/SecretMain.tsx:5 | Shhhh, this is a secret place. |

### API documentation browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, HTTP server and SPA hosting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HTTP server and SPA hosting | GET /api/v1/docs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | HTTP server and SPA hosting | Swagger UI page and OpenAPI specification |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | HTTP server and SPA hosting | GET /api/v1/docs request | attiva | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:56 | SwaggerInterpreter( |
| 2 | HTTP server and SPA hosting | Developer | interactive Swagger UI and OpenAPI docs.yaml | trasferisce | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:57 | .fromEndpoints[Identity](endpointsForDocs |

### Build version lookup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, tecnico |
| nodes | Visitor, App shell and navigation, Generated API client, Version route |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App shell and navigation | AppFooter mount querying build version |
| rotta | Version route | GET /api/v1/admin/version |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | App shell and navigation | build commit SHA shown in footer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell and navigation | page load rendering AppFooter | attiva | ui/src/components/AppFooter/index.tsx:8 | useGetAdminVersion({}) |
| 2 | App shell and navigation | Generated API client | version query | chiama | ui/src/components/AppFooter/index.tsx:8 | useGetAdminVersion |
| 3 | Generated API client | Version route | GET /api/v1/admin/version | chiama | ui/src/api/apiComponents.ts:448 | url: "/admin/version" |
| 4 | Version route | App shell and navigation | JSON payload with BuildInfo.lastCommitHash | trasferisce | backend/src/main/scala/com/softwaremill/bootzooka/admin/VersionApi.scala:18 | Version_OUT(BuildInfo.lastCommitHash) |
| 5 | App shell and navigation | Visitor | footer version string and tooltip | trasferisce | ui/src/components/AppFooter/index.tsx:40 | Version: {mutation.data.buildSha} |

### Scheduled email batch delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Email batch sender, Scheduled email, Mailgun, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Email batch sender | foreverPeriodically loop every email-send-interval (default 1 second) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mailgun | outgoing email submitted when Mailgun is enabled |
| state change | SMTP mail server | outgoing email relayed when SMTP is enabled |
| state change | Scheduled email | sent rows deleted from scheduled_emails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduled email | Email batch sender | up to batch-size pending email rows | legge | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:30 | emailModel.find(config.batchSize) |
| 2 | Email batch sender | Mailgun | HTTP POST message form when Mailgun is enabled | chiama | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:15 | .post(uri"${config.url}") |
| 3 | Email batch sender | SMTP mail server | plain-text MIME email over SMTP/SMTPS when SMTP is enabled | chiama | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:99 | transport.sendMessage |
| 4 | Email batch sender | Scheduled email | deletion of delivered email rows | scrive | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:33 | emailModel.delete(emails.map(_.id)) |

### Telemetry export to OpenTelemetry Collector

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico, operativo |
| nodes | HTTP server and SPA hosting, User routes, Email queue metrics job, OpenTelemetry Collector, Grafana LGTM |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | HTTP server and SPA hosting | OpenTelemetry SDK initialization and request interception |
| orario | Email queue metrics job | periodic email queue gauge sampling |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OpenTelemetry Collector | OTLP traces, metrics, and logs received |
| shown value | Grafana LGTM | telemetry viewable in Grafana on port 3000 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP server and SPA hosting | OpenTelemetry Collector | HTTP traces, Tapir metrics, JVM runtime metrics, and Logback logs via OTLP/HTTP | trasferisce | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68 | AutoConfiguredOpenTelemetrySdk |
| 2 | User routes | OpenTelemetry Collector | bootzooka_registered_users_counter increments | trasferisce | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:25 | metrics.registeredUsersCounter.add(1) |
| 3 | Email queue metrics job | OpenTelemetry Collector | bootzooka_email_queue_gauge samples | trasferisce | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:45 | metrics.emailQueueGauge.set |
| 4 | OpenTelemetry Collector | Grafana LGTM | ingested metrics, logs, and traces stored in Prometheus, Loki, and Tempo | trasferisce | docker-compose.yml:15 | http://observability:4318 |

### Backend startup and schema migration

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Developer, HTTP server and SPA hosting, Backend configuration, Database, Postgres, Email batch sender, Email queue metrics job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | HTTP server and SPA hosting | Main.run startup sequence |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | database schema migrated via Flyway |
| state change | HTTP server and SPA hosting | Netty HTTP server listening on port 8080 |
| state change | Email batch sender | background email delivery loop running |
| state change | Email queue metrics job | background queue gauge loop running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | HTTP server and SPA hosting | process launch of com.softwaremill.bootzooka.Main | attiva | backend/src/main/scala/com/softwaremill/bootzooka/Main.scala:10 | object Main extends OxApp.Simple |
| 2 | Backend configuration | HTTP server and SPA hosting | PureConfig settings from application.conf and environment overrides | legge | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:39 | Config.read |
| 3 | HTTP server and SPA hosting | Database | HikariCP pool setup, Flyway migration, and SELECT 1 health check | chiama | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:44 | DB.createTestMigrate |
| 4 | Database | Postgres | Flyway DDL migration V1__create_schema.sql and connection test | scrive | backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala:58 | flyway.migrate() |
| 5 | HTTP server and SPA hosting | Email batch sender | start of periodic email sending fork | attiva | backend/src/main/scala/com/softwaremill/bootzooka/Main.scala:26 | deps.emailService.startProcesses() |
| 6 | HTTP server and SPA hosting | Email queue metrics job | start of periodic queue gauge fork | attiva | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:43 | foreverPeriodically("Exception when counting emails") |

### Email queue size metric sampling

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Email queue metrics job, Scheduled email, OpenTelemetry Collector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Email queue metrics job | foreverPeriodically loop every email-send-interval (default 1 second) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OpenTelemetry Collector | email queue depth gauge updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduled email | Email queue metrics job | count of pending rows in scheduled_emails | legge | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:44 | emailModel.count() |
| 2 | Email queue metrics job | OpenTelemetry Collector | bootzooka_email_queue_gauge value | trasferisce | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:45 | metrics.emailQueueGauge.set(count.toDouble) |

### OpenAPI client code generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, sbt build and Docker packaging, OpenAPI description generator, Generated API client, UI configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | sbt build and Docker packaging | sbt backend/generateOpenAPIDescription and yarn generate:openapi-types |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated API client | TypeScript types and React Query hooks regenerated in ui/src/api/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | sbt build and Docker packaging | sbt backend/generateOpenAPIDescription or backend-start.sh | attiva | build.sbt:149 | generateOpenAPIDescription := |
| 2 | sbt build and Docker packaging | OpenAPI description generator | invocation of writeOpenAPIDescription writing backend/target/openapi.yaml | chiama | build.sbt:156 | writeOpenAPIDescription |
| 3 | OpenAPI description generator | Generated API client | backend/target/openapi.yaml consumed by openapi-codegen to generate apiSchemas.ts and apiComponents.ts | trasferisce | ui/package.json:19 | openapi-codegen gen apiWeb |
| 4 | UI configuration | Generated API client | VITE_APP_BASE_URL injected as process.env.REACT_APP_BASE_URL | legge | ui/vite.config.ts:11 | env.VITE_APP_BASE_URL |

### Continuous integration and Docker image publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Bootzooka CI workflow, Github Actions, sbt build and Docker packaging, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Bootzooka CI workflow | push to master, tag v*, pull_request, or release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | softwaremill/bootzooka Docker image published on master |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Bootzooka CI workflow | git push, pull request, or GitHub release | attiva | .github/workflows/bootzooka-ci.yml:3 | on: |
| 2 | Bootzooka CI workflow | Github Actions | verify and publish jobs on ubuntu-24.04 | chiama | .github/workflows/bootzooka-ci.yml:21 | runs-on: ubuntu-24.04 |
| 3 | Github Actions | sbt build and Docker packaging | sbt backend/generateOpenAPIDescription, sbt testFull, yarn build, and docker/Docker/publish | chiama | .github/workflows/bootzooka-ci.yml:48 | run: sbt testFull |
| 4 | sbt build and Docker packaging | Docker Hub | eclipse-temurin:21 base image pull and softwaremill/bootzooka image push | trasferisce | .github/workflows/bootzooka-ci.yml:89 | docker/Docker/publish |

### Helm chart validation and Kubernetes deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Helm CI workflow, Github Actions, Helm chart, Bitnami Helm registry, Nginx, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Helm CI workflow | push or pull_request on helm/** or .github/** |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Helm chart | chart linted, installed in kind, tested against PostgreSQL, and docs verified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Helm CI workflow | push or pull request touching helm/** or .github/** | attiva | .github/workflows/bootzooka-helm-ci.yaml:6 | "helm/**" |
| 2 | Helm CI workflow | Github Actions | lint-chart, install-test-chart on kind, and validate-chart-docs jobs | chiama | .github/workflows/bootzooka-helm-ci.yaml:53 | run: ct lint |
| 3 | Github Actions | Helm chart | ct lint and ct install deploying chart and running PostgreSQL hook test | chiama | .github/workflows/bootzooka-helm-ci.yaml:103 | run: ct install |
| 4 | Helm chart | Bitnami Helm registry | postgresql ^16 subchart dependency | usa | helm/bootzooka/Chart.yaml:25 | oci://registry-1.docker.io/bitnamicharts |
| 5 | Helm chart | Nginx | Ingress routing rule for bootzooka.example.com | usa | helm/bootzooka/values.yaml:74 | kubernetes.io/ingress.class: nginx |
| 6 | Helm chart | Postgres | PostgreSQL connection test pod executing psql | chiama | helm/bootzooka/templates/tests/test-postgresql-connection.yaml:43 | psql --host $DB_HOST |

### Local multi-container startup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Docker Compose stack, Docker Hub, Backend API, Postgres, Grafana LGTM |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Docker Compose stack | docker compose up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backend API | Bootzooka web UI and API running on port 8080 |
| state change | Postgres | PostgreSQL running on host port 25432 |
| state change | Grafana LGTM | Grafana observability UI running on port 3000 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Docker Compose stack | docker compose up | attiva | docker-compose.yml:1 | services: |
| 2 | Docker Compose stack | Docker Hub | pull of softwaremill/bootzooka, postgres:17.5, and grafana/otel-lgtm images | usa | docker-compose.yml:3 | softwaremill/bootzooka:latest |
| 3 | Docker Compose stack | Backend API | Bootzooka container bound to port 8080 with DB and OTLP environment variables | attiva | docker-compose.yml:5 | '8080:8080' |
| 4 | Docker Compose stack | Postgres | bootzooka-db container bound to host port 25432 | attiva | docker-compose.yml:24 | '25432:5432' |
| 5 | Docker Compose stack | Grafana LGTM | observability container bound to port 3000 | attiva | docker-compose.yml:34 | '3000:3000' |

### Scheduled dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependency and PR automation, Github Actions, Dependabot, Mergify |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependency and PR automation | daily cron 00:00 UTC (Scala Steward) and 09:00 UTC (Dependabot) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Actions | Scala dependency PRs proposed |
| state change | Dependabot | npm dependency PRs proposed |
| state change | Mergify | eligible verified PRs merged and head branches deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency and PR automation | Github Actions | daily Scala Steward workflow run via reusable workflow | chiama | .github/workflows/scala-steward.yml:15 | scala-steward.yml@main |
| 2 | Dependency and PR automation | Dependabot | daily npm dependency update schedule for ./ui | usa | .github/dependabot.yml:6 | interval: "daily" |
| 3 | Dependency and PR automation | Mergify | auto-merge and branch-cleanup rules for verified dependency PRs | usa | .mergify.yml:13 | merge: |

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

| kind | path | manifest |
| --- | --- | --- |
| sbt-project | . | build.sbt |
| sbt-project | backend | build.sbt |
| sbt-project | ui | build.sbt |
| npm-package | ui | ui/package.json |
| helm-chart | helm/bootzooka | helm/bootzooka/Chart.yaml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | note | description | start | test | declared_name |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bootzooka | support | workspace |  | no | . | sbt | build.sbt |  | scala, shell, batchfile, yaml, markdown | `[{"tool": "sbt", "version": "2.1.1", "declared_in": "project/build.properties"}, {"tool": "scala", "version": "3.9.0", "declared_in": "build.sbt"}, {"tool": "java", "version": "21", "declared_in": "build.sbt"}]` | scala, sbt, sbt-buildinfo, sbt-native-packager, sbt-git, sbt-scalafmt, sbt-tpolecat, scalafix, docker, docker-compose, github.actions, dependabot, mergify, scala-steward, jekyll | Root sbt aggregator (backend, ui, docker); also declares virtual directoryless docker subproject in build.sbt:208 using sbt-native-packager. | Root sbt build that aggregates the backend, the UI wrapper and the Docker packaging, with the project-rename task. |  |  |  |
| backend | module | service |  | yes | backend | sbt | build.sbt |  | scala, sql, hocon, xml, ini, text | `[{"tool": "sbt", "version": "2.1.1", "declared_in": "project/build.properties"}, {"tool": "scala", "version": "3.9.0", "declared_in": "build.sbt"}, {"tool": "java", "version": "21", "declared_in": "build.sbt"}]` | scala, sbt, tapir, netty, ox, magnum, postgresql, hikaricp, flyway, sttp, jsoniter-scala, pureconfig, macwire, quicklens, password4j, argon2, javamail, mailgun, smtp, swagger-ui, openapi, opentelemetry, logback, slf4j, scalatest, otj-pg-embedded |  | Scala 3 HTTP API of Bootzooka (Tapir, Ox, Magnum on PostgreSQL) for user registration, login, password reset and emails, which also serves the built web app when packaged. | `{"command": "./backend-start.sh", "declared_in": "backend-start.sh:12", "port": 8080}` | `{"command": "sbt testFull", "declared_in": ".github/workflows/bootzooka-ci.yml:48", "runner": "scalatest", "source": "ci"}` |  |
| ui | support | tooling |  | no | ui | sbt | build.sbt |  | scala | `[{"tool": "sbt", "version": "2.1.1", "declared_in": "project/build.properties"}, {"tool": "scala", "version": "3.9.0", "declared_in": "build.sbt"}]` | sbt, yarn | sbt wrapper subproject declared at build.sbt:198 that delegates Test/test and Test/testFull to yarn test:ci and cleans ui/dist. | sbt wrapper subproject that runs the UI's yarn tests and cleans its build output from sbt. |  |  |  |
| bootzooka-ui | module | app | web | yes | ui | yarn | ui/package.json | ui/yarn.lock | typescript, javascript, html, css, json | `[{"tool": "node", "version": ">=22", "declared_in": "ui/package.json"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/bootzooka-ci.yml"}]` | typescript, react, react-router, vite, tanstack-query, react-hook-form, zod, tailwind, radix-ui, shadcn-ui, lucide-react, react-icons, sonner, immer, next-themes, usehooks, openapi-codegen, vitest, testing-library, jsdom, eslint, prettier, chokidar, concurrently, yarn |  | React, TypeScript and Vite single-page app of Bootzooka that calls the backend through generated OpenAPI hooks. | `{"command": "yarn start", "declared_in": "ui/package.json:11", "port": 8081}` | `{"command": "yarn test:ci", "declared_in": "ui/package.json:17", "runner": "vitest", "source": "project"}` |  |
|  | support | config |  | no | helm/bootzooka | helm | helm/bootzooka/Chart.yaml |  | yaml, gotemplate | `[{"tool": "helm", "version": "v3.17.1", "declared_in": ".github/workflows/bootzooka-helm-ci.yaml"}]` | helm, kubernetes, nginx, postgresql, chart-testing, kind, helm-docs | Chart.yaml declares name: bootzooka (same as root sbt project); named by its root helm/bootzooka. | Helm chart that deploys Bootzooka with PostgreSQL on Kubernetes. |  |  | bootzooka |

## 7. Edges between modules

| kind | from | to | declared_in | via | note |
| --- | --- | --- | --- | --- | --- |
| dependency | bootzooka | backend | build.sbt:141 | sbt_aggregate |  |
| dependency | bootzooka | ui | build.sbt:141 | sbt_aggregate |  |
| launches | ui | bootzooka-ui | build.sbt:201 | shell_delegation | sbt ui/test runs yarn test:ci --mode docker in ui/ |
| http | bootzooka-ui | backend | ui/openapi-codegen.config.ts:9 | http_api_and_openapi_codegen | bootzooka-ui generates React Query hooks from backend/target/openapi.yaml and calls /api/v1 endpoints |
| assets | bootzooka | bootzooka-ui | build.sbt:211 | static_bundle_packaging | docker sbt subproject copies ui/dist into classpath /webapp served by HttpApi |
| config | helm/bootzooka | bootzooka | helm/bootzooka/values.yaml:56 | container_deployment | deploys softwaremill/bootzooka Docker image |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | build.sbt:18, backend/src/main/resources/application.conf:24, docker-compose.yml:22, helm/bootzooka/Chart.yaml:23 | postgresql | backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala::DB.createTestMigrate, helm/bootzooka/templates/tests/test-postgresql-connection.yaml:43 |  |
|  | servizio o API | backend/src/main/resources/application.conf:41, backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:15 | mailgun | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala::MailgunEmailSender.apply | https://api.eu.mailgun.net/v3/${domain}/messages |
| SMTP mail server | servizio o API | build.sbt:74, backend/src/main/resources/application.conf:54, helm/bootzooka/values.yaml:38 |  | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala::SmtpEmailSender.send |  |
|  | servizio o API | build.sbt:35, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, docker-compose.yml:15 | otel-collector | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala::Dependencies.initializeOtel, backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala::HttpApi, backend/src/main/scala/com/softwaremill/bootzooka/metrics/Metrics.scala::Metrics, backend/src/main/resources/logback.xml:15 |  |
|  | servizio o API | docker-compose.yml:32 | grafana.lgtm | docker-compose.yml:15 |  |
|  | altro | build.sbt:224, .github/workflows/bootzooka-ci.yml:82, docker-compose.yml:3 | docker-hub | build.sbt:224, .github/workflows/bootzooka-ci.yml:89 |  |
|  | servizio o API | .github/workflows/bootzooka-ci.yml:21, .github/workflows/bootzooka-helm-ci.yaml:22, .github/workflows/scala-steward.yml:15 | github.actions | .github/workflows/bootzooka-ci.yml, .github/workflows/bootzooka-helm-ci.yaml, .github/workflows/scala-steward.yml |  |
|  | servizio o API | .github/dependabot.yml:3 | dependabot | .github/dependabot.yml |  |
|  | altro | .mergify.yml:1 | mergify | .mergify.yml |  |
|  | gateway | helm/bootzooka/values.yaml:74 | nginx | helm/bootzooka/templates/ingress.yaml:9 |  |
| Bitnami Helm registry | altro | helm/bootzooka/Chart.yaml:25, .github/helm-ct.yml:5 |  | helm/bootzooka/Chart.yaml:23 | oci://registry-1.docker.io/bitnamicharts |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at | prefix_at | auth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | backend | POST | /api/v1/user/register | UserPath / "register" | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::registerUserServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:64 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 |  |
|  | backend | POST | /api/v1/user/login | UserPath / "login" | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::loginServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:70 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 |  |
|  | backend | POST | /api/v1/user/logout | UserPath / "logout" | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::logoutServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:76 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 | bearer api key |
|  | backend | POST | /api/v1/user/changepassword | UserPath / "changepassword" | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::changePasswordServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:82 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 | bearer api key |
|  | backend | GET | /api/v1/user | .in(UserPath) | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::getUserServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:87 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 | bearer api key |
|  | backend | POST | /api/v1/user | .in(UserPath) | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::updateUserServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:92 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 | bearer api key |
|  | backend | POST | /api/v1/passwordreset/reset | PasswordResetPath / "reset" | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala::passwordResetServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala:30 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 |  |
|  | backend | POST | /api/v1/passwordreset/forgot | PasswordResetPath / "forgot" | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala::forgotPasswordServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala:35 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 |  |
|  | backend | GET | /api/v1/admin/version | AdminPath / "version" | backend/src/main/scala/com/softwaremill/bootzooka/admin/VersionApi.scala::versionServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/admin/VersionApi.scala:28 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:61 |  |
| Swagger UI and OpenAPI docs.yaml generated by Tapir | backend | GET | /api/v1/docs/* | SwaggerInterpreter( | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala::allEndpoints | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:56 |  |  |
| static SPA assets from classpath /webapp with fallback to index.html | backend | GET | /* | staticResourcesGetServerEndpoint | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala::allEndpoints | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:67 |  |  |

### page

| module | route | title | rendered_by | at | guard |
| --- | --- | --- | --- | --- | --- |
| bootzooka-ui | / | Welcome to Bootzooka! | ui/src/pages/Welcome/Welcome.tsx::Welcome | ui/src/App.tsx:23 |  |
| bootzooka-ui | /login | Login | ui/src/pages/Login/index.tsx::Login | ui/src/App.tsx:26 | ui/src/components/PublicOnlyRoute/index.tsx::PublicOnlyRoute |
| bootzooka-ui | /register | Register | ui/src/pages/Register/index.tsx::Register | ui/src/App.tsx:27 | ui/src/components/PublicOnlyRoute/index.tsx::PublicOnlyRoute |
| bootzooka-ui | /recover-lost-password | Recover Password | ui/src/pages/RecoverLostPassword/index.tsx::RecoverLostPassword | ui/src/App.tsx:29 | ui/src/components/PublicOnlyRoute/index.tsx::PublicOnlyRoute |
| bootzooka-ui | /main | Shhhh, this is a secret place. | ui/src/pages/SecretMain/SecretMain.tsx::SecretMain | ui/src/App.tsx:35 | ui/src/components/ProtectedRoute/index.tsx::ProtectedRoute |
| bootzooka-ui | /profile | Profile details / Password details | ui/src/pages/Profile/index.tsx::Profile | ui/src/App.tsx:36 | ui/src/components/ProtectedRoute/index.tsx::ProtectedRoute |
| bootzooka-ui | /* | Ooops! | ui/src/pages/NotFound/NotFound.tsx::NotFound | ui/src/App.tsx:39 |  |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| bootzooka-ui | Bootzooka | ui/src/components/AppNavbar/DesktopNavbar.tsx | ui/src/components/AppNavbar/DesktopNavbar.tsx:18 | navigates to / |
| bootzooka-ui | Welcome | ui/src/components/AppNavbar/index.tsx | ui/src/components/AppNavbar/index.tsx:20 | navigates to / |
| bootzooka-ui | Home | ui/src/components/AppNavbar/index.tsx | ui/src/components/AppNavbar/index.tsx:25 | navigates to /main |
| bootzooka-ui | Fork | ui/src/components/AppNavbar/index.tsx | ui/src/components/AppNavbar/index.tsx:30 | links to https://github.com/softwaremill/bootzooka |
| bootzooka-ui | Register | ui/src/components/AppNavbar/index.tsx | ui/src/components/AppNavbar/index.tsx:76 | navigates to /register (visitors only) |
| bootzooka-ui | Login | ui/src/components/AppNavbar/index.tsx | ui/src/components/AppNavbar/index.tsx:82 | navigates to /login (visitors only) |
| bootzooka-ui | {user.login} | ui/src/components/AppNavbar/index.tsx | ui/src/components/AppNavbar/index.tsx:61 | navigates to /profile (signed-in users only) |
| bootzooka-ui | Logout | ui/src/components/AppNavbar/index.tsx | ui/src/components/AppNavbar/index.tsx:68 | POST /api/v1/user/logout, clears localStorage apiKey and QueryClient cache |
| bootzooka-ui | Login | ui/src/pages/Login/index.tsx | ui/src/pages/Login/index.tsx:101 | POST /api/v1/user/login then GET /api/v1/user |
| bootzooka-ui | Forgot password? | ui/src/pages/Login/index.tsx | ui/src/pages/Login/index.tsx:152 | navigates to /recover-lost-password |
| bootzooka-ui | Create new account | ui/src/pages/Register/index.tsx | ui/src/pages/Register/index.tsx:92 | POST /api/v1/user/register and saves apiKey to localStorage |
| bootzooka-ui | Reset Password | ui/src/pages/RecoverLostPassword/index.tsx | ui/src/pages/RecoverLostPassword/index.tsx:73 | POST /api/v1/passwordreset/forgot |
| bootzooka-ui | Update profile details | ui/src/pages/Profile/components/ProfileDetails.tsx | ui/src/pages/Profile/components/ProfileDetails.tsx:57 | POST /api/v1/user |
| bootzooka-ui | Update password details | ui/src/pages/Profile/components/PasswordDetails.tsx | ui/src/pages/Profile/components/PasswordDetails.tsx:78 | POST /api/v1/user/changepassword and updates localStorage apiKey |
| bootzooka-ui | Home page | ui/src/pages/NotFound/NotFound.tsx | ui/src/pages/NotFound/NotFound.tsx:25 | navigates to / |

### generated_client

| module | symbol | at | calls |
| --- | --- | --- | --- |
| bootzooka-ui | ui/src/api/apiComponents.ts::usePostUserRegister | ui/src/api/apiComponents.ts:46 | POST /api/v1/user/register |
| bootzooka-ui | ui/src/api/apiComponents.ts::usePostUserLogin | ui/src/api/apiComponents.ts:94 | POST /api/v1/user/login |
| bootzooka-ui | ui/src/api/apiComponents.ts::usePostUserLogout | ui/src/api/apiComponents.ts:144 | POST /api/v1/user/logout |
| bootzooka-ui | ui/src/api/apiComponents.ts::usePostUserChangepassword | ui/src/api/apiComponents.ts:188 | POST /api/v1/user/changepassword |
| bootzooka-ui | ui/src/api/apiComponents.ts::useGetUser | ui/src/api/apiComponents.ts:285 | GET /api/v1/user |
| bootzooka-ui | ui/src/api/apiComponents.ts::usePostUser | ui/src/api/apiComponents.ts:326 | POST /api/v1/user |
| bootzooka-ui | ui/src/api/apiComponents.ts::usePostPasswordresetReset | ui/src/api/apiComponents.ts:370 | POST /api/v1/passwordreset/reset |
| bootzooka-ui | ui/src/api/apiComponents.ts::usePostPasswordresetForgot | ui/src/api/apiComponents.ts:414 | POST /api/v1/passwordreset/forgot |
| bootzooka-ui | ui/src/api/apiComponents.ts::useGetAdminVersion | ui/src/api/apiComponents.ts:504 | GET /api/v1/admin/version |

### email

| module | template | subject | rendered_by | at |
| --- | --- | --- | --- | --- |
| backend | backend/src/main/resources/templates/email/registrationConfirmation.txt | SoftwareMill Bootzooka - registration confirmation for user {{userName}} | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala::registrationConfirmation | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala:4 |
| backend | backend/src/main/resources/templates/email/resetPassword.txt | SoftwareMill Bootzooka password reset | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala::passwordReset | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala:7 |
| backend | backend/src/main/resources/templates/email/passwordChangeNotification.txt | SoftwareMill Bootzooka password change notification | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala::passwordChangeNotification | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala:10 |
| backend | backend/src/main/resources/templates/email/profileDetailsChangeNotification.txt | SoftwareMill Bootzooka profile details change notification | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala::profileDetailsChangeNotification | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailTemplates.scala:13 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| backend | backend/src/main/scala/com/softwaremill/bootzooka/Main.scala::Main | backend/src/main/scala/com/softwaremill/bootzooka/Main.scala:10 | main class of backend and Docker image (build.sbt:90, build.sbt:147, build.sbt:222) |
| backend | backend/src/main/scala/com/softwaremill/bootzooka/OpenAPIDescription.scala::writeOpenAPIDescription | backend/src/main/scala/com/softwaremill/bootzooka/OpenAPIDescription.scala:12 | invoked by sbt backend/generateOpenAPIDescription (build.sbt:156) |
| bootzooka-ui | ui/src/main.tsx | ui/src/main.tsx:5 | React SPA root mounted from ui/index.html:13 |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| bootzooka | sbt renameProject <package> <name> | project/RenameProject.scala::RenameProject | project/RenameProject.scala:139 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| backend | backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/SetTraceIdInMDCInterceptor.scala::SetTraceIdInMDCInterceptor | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:44 | on every HTTP request, placing OpenTelemetry traceId into Ox InheritableMDC |
| backend | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala::serverOptions | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:43 | OpenTelemetryTracing, CORSInterceptor, OpenTelemetryMetrics, and JSON default error handlers on every HTTP request |
| bootzooka-ui | ui/src/hooks/auth.ts::useUserCheck | ui/src/components/AppLayout/index.tsx:8 | on AppLayout mount and apiKey changes to load the signed-in user |
| helm/bootzooka | helm/bootzooka/templates/tests/test-postgresql-connection.yaml | helm/bootzooka/templates/tests/test-postgresql-connection.yaml:7 | Helm test hook verifying PostgreSQL connectivity with psql |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| backend | email batch sender loop | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala::sendBatch | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:39 | email.email-send-interval (default 1 second) | backend/src/main/scala/com/softwaremill/bootzooka/Main.scala:26 |
| backend | email queue gauge counter loop | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala::startProcesses | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:43 | email.email-send-interval (default 1 second) | backend/src/main/scala/com/softwaremill/bootzooka/Main.scala:26 |
| bootzooka | Scala Steward daily dependency update workflow | .github/workflows/scala-steward.yml | .github/workflows/scala-steward.yml:6 | 0 0 * * * (daily 00:00 UTC) |  |
| bootzooka-ui | Dependabot daily npm dependency update schedule | .github/dependabot.yml | .github/dependabot.yml:6 | daily 09:00 UTC |  |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| backend | backend/src/test/scala/com/softwaremill/bootzooka/email/EmailTemplatesTest.scala:6 | backend/src/test/scala/com/softwaremill/bootzooka/email/EmailTemplatesTest.scala::EmailTemplatesTest | scalatest |
| backend | backend/src/test/scala/com/softwaremill/bootzooka/email/sender/DummyEmailSenderTest.scala:6 | backend/src/test/scala/com/softwaremill/bootzooka/email/sender/DummyEmailSenderTest.scala::DummyEmailSenderTest | scalatest |
| backend | backend/src/test/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApiTest.scala:8 | backend/src/test/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApiTest.scala::PasswordResetApiTest | scalatest |
| backend | backend/src/test/scala/com/softwaremill/bootzooka/user/UserApiTest.scala:13 | backend/src/test/scala/com/softwaremill/bootzooka/user/UserApiTest.scala::UserApiTest | scalatest |
| backend | backend/src/test/scala/com/softwaremill/bootzooka/user/UserValidatorSpec.scala:6 | backend/src/test/scala/com/softwaremill/bootzooka/user/UserValidatorSpec.scala::UserValidatorSpec | scalatest |
| bootzooka-ui | ui/src/App.test.tsx:13 | ui/src/App.test.tsx | vitest |
| bootzooka-ui | ui/src/components/AppFooter/AppFooter.test.tsx:14 | ui/src/components/AppFooter/AppFooter.test.tsx | vitest |
| bootzooka-ui | ui/src/components/AppNavbar/AppNavbar.test.tsx:32 | ui/src/components/AppNavbar/AppNavbar.test.tsx | vitest |
| bootzooka-ui | ui/src/components/ProtectedRoute/ProtectedRoute.test.tsx:15 | ui/src/components/ProtectedRoute/ProtectedRoute.test.tsx | vitest |
| bootzooka-ui | ui/src/components/PublicOnlyRoute/PublicOnlyRoute.test.tsx:11 | ui/src/components/PublicOnlyRoute/PublicOnlyRoute.test.tsx | vitest |
| bootzooka-ui | ui/src/contexts/UserContext/UserContext.test.tsx:5 | ui/src/contexts/UserContext/UserContext.test.tsx | vitest |
| bootzooka-ui | ui/src/hooks/auth.test.tsx:18 | ui/src/hooks/auth.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/Login/Login.test.tsx:37 | ui/src/pages/Login/Login.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/NotFound/NotFound.test.tsx:5 | ui/src/pages/NotFound/NotFound.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/Profile/Profile.test.tsx:21 | ui/src/pages/Profile/Profile.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/Profile/components/PasswordDetails.test.tsx:84 | ui/src/pages/Profile/components/PasswordDetails.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/Profile/components/ProfileDetails.test.tsx:68 | ui/src/pages/Profile/components/ProfileDetails.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/RecoverLostPassword/RecoverLostPassword.test.tsx:15 | ui/src/pages/RecoverLostPassword/RecoverLostPassword.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/Register/Register.test.tsx:48 | ui/src/pages/Register/Register.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/SecretMain/SecretMain.test.tsx:4 | ui/src/pages/SecretMain/SecretMain.test.tsx | vitest |
| bootzooka-ui | ui/src/pages/Welcome/Welcome.test.tsx:5 | ui/src/pages/Welcome/Welcome.test.tsx | vitest |

## 10. Routes and their callers

| kind | module | method | path | caller | through | fetcher | handler | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | backend | POST | /api/v1/user/register | ui/src/pages/Register/index.tsx:59 | ui/src/api/apiComponents.ts::usePostUserRegister | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::registerUserServerEndpoint |  |
|  | backend | POST | /api/v1/user/login | ui/src/pages/Login/index.tsx:65 | ui/src/api/apiComponents.ts::usePostUserLogin | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::loginServerEndpoint |  |
|  | backend | POST | /api/v1/user/logout | ui/src/components/AppNavbar/index.tsx:46 | ui/src/api/apiComponents.ts::usePostUserLogout | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::logoutServerEndpoint |  |
|  | backend | POST | /api/v1/user/changepassword | ui/src/pages/Profile/components/PasswordDetails.tsx:59 | ui/src/api/apiComponents.ts::usePostUserChangepassword | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::changePasswordServerEndpoint |  |
|  | backend | GET | /api/v1/user | ui/src/hooks/auth.ts:18 | ui/src/api/apiComponents.ts::useGetUser | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::getUserServerEndpoint |  |
|  | backend | GET | /api/v1/user | ui/src/pages/Login/index.tsx:71 | ui/src/api/apiComponents.ts::useGetUser | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::getUserServerEndpoint |  |
|  | backend | POST | /api/v1/user | ui/src/pages/Profile/components/ProfileDetails.tsx:30 | ui/src/api/apiComponents.ts::usePostUser | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala::updateUserServerEndpoint |  |
|  | backend | POST | /api/v1/passwordreset/forgot | ui/src/pages/RecoverLostPassword/index.tsx:42 | ui/src/api/apiComponents.ts::usePostPasswordresetForgot | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala::forgotPasswordServerEndpoint |  |
|  | backend | GET | /api/v1/admin/version | ui/src/components/AppFooter/index.tsx:8 | ui/src/api/apiComponents.ts::useGetAdminVersion | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/admin/VersionApi.scala::versionServerEndpoint |  |
|  | backend | POST | /api/v1/passwordreset/reset | ui/src/api/apiComponents.ts:368 | ui/src/api/apiComponents.ts::usePostPasswordresetReset | ui/src/api/apiFetcher.ts:79 | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApi.scala::passwordResetServerEndpoint | generated hook has no screen caller in ui/src; invoked in backend tests by backend/src/test/scala/com/softwaremill/bootzooka/test/Requests.scala:81 |
| Kubernetes livenessProbe and readinessProbe on GET / | backend | GET | /* | helm/bootzooka/templates/deployment.yaml:38 |  |  | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala::allEndpoints |  |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| POST | /v3/${domain}/messages | mailgun | sends HTML/text email via Mailgun REST API using HTTP Basic auth (user 'api', password config.apiKey) | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:15 | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:32 |
|  |  | SMTP mail server | sends plain-text MIME email via JavaMail SMTP/SMTPS transport | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:99 | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:32 |
|  |  | postgresql | runs Flyway migrations and HikariCP JDBC pool connections against PostgreSQL | backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala:58 | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:44 |
|  |  | otel-collector | auto-configured OpenTelemetry SDK exporting traces, Tapir/JVM/custom metrics, and Logback logs over OTLP/HTTP | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68 | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:43, backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:48, backend/src/main/scala/com/softwaremill/bootzooka/metrics/Metrics.scala:7, backend/src/main/resources/logback.xml:15 |
|  |  | postgresql | Helm test pod running psql against PostgreSQL host and port | helm/bootzooka/templates/tests/test-postgresql-connection.yaml:43 |  |
|  |  | docker-hub | pushes softwaremill/bootzooka container image built from eclipse-temurin:21 | .github/workflows/bootzooka-ci.yml:89 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| database/users | PostgreSQL table | backend/src/main/resources/db/migration/V1__create_schema.sql:2, backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala:46 | entità | backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala::insert, backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala::updatePassword, backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala::updateLogin, backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala::updateEmail | backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala::findById, backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala::findByEmail, backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala::findByLogin, backend/src/main/scala/com/softwaremill/bootzooka/user/UserModel.scala::findByLoginOrEmail | `{"writes": ["backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala::registerNewUser", "backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala::changeUser", "backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala::changePassword", "backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala::resetPassword"], "reads": ["backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala::registerNewUser", "backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala::findById", "backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala::login", "backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala::changeUser", "backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala::changePassword", "backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala::forgotPassword"]}` |
| database/api_keys | PostgreSQL table | backend/src/main/resources/db/migration/V1__create_schema.sql:17, backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyModel.scala:22 | entità | backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyModel.scala::insert, backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyModel.scala::delete, backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyModel.scala::deleteAllForUser | backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyModel.scala::findById | `{"writes": ["backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyService.scala::create", "backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyService.scala::invalidate", "backend/src/main/scala/com/softwaremill/bootzooka/security/ApiKeyService.scala::invalidateAllForUser", "backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala::Auth"], "reads": ["backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala::Auth"]}` |
| database/password_reset_codes | PostgreSQL table | backend/src/main/resources/db/migration/V1__create_schema.sql:30, backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetCodeModel.scala:19 | entità | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetCodeModel.scala::insert, backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetCodeModel.scala::delete | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetCodeModel.scala::findById | `{"writes": ["backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala::forgotPassword", "backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala::Auth"], "reads": ["backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala::Auth"]}` |
| database/scheduled_emails | PostgreSQL outbox table | backend/src/main/resources/db/migration/V1__create_schema.sql:43, backend/src/main/scala/com/softwaremill/bootzooka/email/EmailModel.scala:18 | entità | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailModel.scala::insert, backend/src/main/scala/com/softwaremill/bootzooka/email/EmailModel.scala::delete | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailModel.scala::find, backend/src/main/scala/com/softwaremill/bootzooka/email/EmailModel.scala::count | `{"writes": ["backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala::schedule", "backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala::sendBatch"], "reads": ["backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala::sendBatch", "backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala::startProcesses"]}` |
| localStorage/apiKey | browser localStorage entry storing JSON {"apiKey": string \| null} | ui/src/consts.ts:1, ui/src/hooks/auth.ts:12 | entità | ui/src/pages/Login/index.tsx:67, ui/src/pages/Register/index.tsx:61, ui/src/components/AppNavbar/index.tsx:48, ui/src/pages/Profile/components/PasswordDetails.tsx:61 | ui/src/api/apiFetcher.ts:52, ui/src/hooks/auth.ts:15, ui/src/pages/Login/index.tsx:59, ui/src/components/AppNavbar/index.tsx:41, ui/src/pages/Profile/components/PasswordDetails.tsx:47 |  |
| memory/UserContext | React Context reducer holding signed-in UserDetails | ui/src/contexts/UserContext/UserContext.tsx:21 | entità | ui/src/hooks/auth.ts:28, ui/src/hooks/auth.ts:34, ui/src/pages/Login/index.tsx:81, ui/src/components/AppNavbar/index.tsx:50, ui/src/pages/Profile/components/ProfileDetails.tsx:32 | ui/src/components/ProtectedRoute/index.tsx:7, ui/src/components/PublicOnlyRoute/index.tsx:8, ui/src/components/AppNavbar/index.tsx:40, ui/src/pages/Profile/components/ProfileDetails.tsx:28 |  |
| memory/DummyEmailSender.sentEmails | in-memory LinkedBlockingQueue used when Mailgun and SMTP are both disabled | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/DummyEmailSender.scala:10 | coda | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/DummyEmailSender.scala::apply, backend/src/main/scala/com/softwaremill/bootzooka/email/sender/DummyEmailSender.scala::reset | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/DummyEmailSender.scala::findSentEmail |  |

## 13. Configuration

| declared_in | key | reads | value | note |
| --- | --- | --- | --- | --- |
| backend/src/main/resources/application.conf:3 | API_HOST | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:77 | 0.0.0.0 |  |
| backend/src/main/resources/application.conf:6 | API_PORT | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:77 | 8080 |  |
| backend/src/main/resources/application.conf:7 | PORT | backend/src/main/scala/com/softwaremill/bootzooka/http/HttpApi.scala:77 |  | overrides API_PORT if set |
| backend/src/main/resources/application.conf:12 | SQL_USERNAME | backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala:44 | postgres |  |
| backend/src/main/resources/application.conf:15 | SQL_PASSWORD | backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala:45 |  | secret; default literal at application.conf:14 |
| backend/src/main/resources/application.conf:18 | SQL_DBNAME | backend/src/main/resources/application.conf:24 | bootzooka |  |
| backend/src/main/resources/application.conf:20 | SQL_HOST | backend/src/main/resources/application.conf:24 | localhost |  |
| backend/src/main/resources/application.conf:22 | SQL_PORT | backend/src/main/resources/application.conf:24 | 5432 |  |
| backend/src/main/resources/application.conf:25 | DATABASE_URL | backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala:43 |  |  |
| backend/src/main/resources/application.conf:28 | MIGRATE_ON_START | backend/src/main/scala/com/softwaremill/bootzooka/infrastructure/DB.scala:58 | yes |  |
| backend/src/main/resources/application.conf:36 | MAILGUN_ENABLED | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/EmailSender.scala:10 | no |  |
| backend/src/main/resources/application.conf:39 | MAILGUN_DOMAIN | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:19 | XXXX.mailgun.org |  |
| backend/src/main/resources/application.conf:42 | MAILGUN_URL | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:15 |  |  |
| backend/src/main/resources/application.conf:45 | MAILGUN_API_KEY | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:14 |  | secret; default literal at application.conf:44 |
| backend/src/main/resources/application.conf:48 | MAILGUN_SENDER_NAME | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:19 | bootzooka |  |
| backend/src/main/resources/application.conf:51 | MAILGUN_SENDER_DISPLAY_NAME | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/MailgunEmailSender.scala:19 | Bootzooka |  |
| backend/src/main/resources/application.conf:56 | SMTP_ENABLED | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/EmailSender.scala:12 | no |  |
| backend/src/main/resources/application.conf:59 | SMTP_HOST | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:16 |  |  |
| backend/src/main/resources/application.conf:62 | SMTP_PORT | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:17 | 25 |  |
| backend/src/main/resources/application.conf:65 | SMTP_USERNAME | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:18 |  |  |
| backend/src/main/resources/application.conf:68 | SMTP_PASSWORD | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:19 |  | secret; default literal at application.conf:67 |
| backend/src/main/resources/application.conf:71 | SMTP_SSL_CONNECTION | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:21 | no |  |
| backend/src/main/resources/application.conf:74 | SMTP_VERIFY_SSL_CERTIFICATE | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:20 | yes |  |
| backend/src/main/resources/application.conf:77 | SMTP_ENCODING | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:23 | UTF-8 |  |
| backend/src/main/resources/application.conf:80 | SMTP_FROM | backend/src/main/scala/com/softwaremill/bootzooka/email/sender/SmtpEmailSender.scala:22 | info@bootzooka.com |  |
| backend/src/main/resources/application.conf:84 | EMAIL_BATCH_SIZE | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:30 | 10 |  |
| backend/src/main/resources/application.conf:87 | EMAIL_SEND_INTERVAL | backend/src/main/scala/com/softwaremill/bootzooka/email/EmailService.scala:52 | 1 second |  |
| backend/src/main/resources/application.conf:92 | PASSWORD_RESET_LINK_PATTERN | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala:46 | http://localhost:8081/password-reset?code=%s |  |
| backend/src/main/resources/application.conf:95 | PASSWORD_RESET_CODE_VALID | backend/src/main/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetService.scala:36 | 1 day |  |
| backend/src/main/resources/application.conf:100 | USER_DEFAULT_API_KEY_VALID | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:49 | 1 day |  |
| backend/src/main/resources/logback.xml:17 | LOG_LEVEL | backend/src/main/resources/logback.xml:17, backend/src/main/resources/logback.xml:22, backend/src/main/resources/logback.xml:27, backend/src/main/resources/logback.xml:32 |  |  |
| backend-start.sh:4, backend-start.bat:4, helm/bootzooka/templates/configmap.yaml:19 | OTEL_SDK_DISABLED | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 |  |  |
| docker-compose.yml:15, helm/bootzooka/templates/configmap.yaml:20 | OTEL_EXPORTER_OTLP_ENDPOINT | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 |  |  |
| backend-start.sh:7, backend-start.bat:7, docker-compose.yml:16, helm/bootzooka/templates/configmap.yaml:21 | OTEL_EXPORTER_OTLP_PROTOCOL | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 |  |  |
| backend-start.sh:9, docker-compose.yml:17, helm/bootzooka/templates/configmap.yaml:22 | OTEL_SERVICE_NAME | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 |  |  |
| docker-compose.yml:18, helm/bootzooka/templates/configmap.yaml:23 | OTEL_METRIC_EXPORT_INTERVAL | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 |  |  |
| docker-compose.yml:19 | OTEL_RESOURCE_ATTRIBUTES | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 |  |  |
| ui/.env.example:1 | VITE_APP_BASE_URL | ui/vite.config.ts:11, ui/src/api/apiFetcher.ts:5 | http://localhost:8080/api/v1 | rewritten to process.env.REACT_APP_BASE_URL by Vite define |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | targets | also_in | needs | in_daodan | whole_system | runner | scope | before | from_docs | evidence | note | configured_in | env | port | port_in | interactive | surface | shell | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | backend |  |  | . | sbt, backend/generateOpenAPIDescription | ci | dichiarato | .github/workflows/bootzooka-ci.yml:44 | sbt "backend/generateOpenAPIDescription" | Generates backend/target/openapi.yaml from Tapir endpoint descriptions for frontend code generation in CI. | backend, bootzooka-ui | .github/workflows/bootzooka-ci.yml:80 | `{"tools": [{"name": "java 21", "at": ".github/workflows/bootzooka-ci.yml:32"}, {"name": "sbt", "at": ".github/workflows/bootzooka-ci.yml:35"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | backend |  |  | . | sbt, backend/generateOpenAPIDescription | project | dichiarato | build.sbt:149 | generateOpenAPIDescription := | Generates backend/target/openapi.yaml from Tapir endpoint descriptions. | backend, bootzooka-ui | ui/README.md:17 | `{"tools": [{"name": "sbt", "at": "project/build.properties:1"}, {"name": "java 21", "at": "build.sbt:224"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | sbt, testFull | ci | dichiarato | .github/workflows/bootzooka-ci.yml:48 | run: sbt testFull | Runs the full backend ScalaTest suite (with embedded PostgreSQL) and frontend Vitest suite across all aggregated sbt projects in CI. |  |  | `{"tools": [{"name": "java 21", "at": ".github/workflows/bootzooka-ci.yml:32"}, {"name": "sbt", "at": ".github/workflows/bootzooka-ci.yml:35"}, {"name": "node 24", "at": ".github/workflows/bootzooka-ci.yml:40"}]}` | not measured | yes | scalatest+vitest | integration | `[{"root": ".", "argv": ["sbt", "backend/generateOpenAPIDescription"], "declared_in": ".github/workflows/bootzooka-ci.yml:44"}]` |  |  |  |  |  |  |  |  |  |  |  |
| tests | bootzooka |  |  | . | sbt, testFull | project | dichiarato | docs/devtips.md:21 | `testFull` | Runs all backend and frontend tests across the root sbt build. | backend, bootzooka-ui |  | `{"tools": [{"name": "sbt", "at": "project/build.properties:1"}, {"name": "yarn", "at": "build.sbt:122"}]}` | not measured |  | scalatest+vitest | integration | `[{"root": ".", "argv": ["sbt", "backend/generateOpenAPIDescription"], "declared_in": "build.sbt:149"}]` | yes |  |  |  |  |  |  |  |  |  |  |
| tests | bootzooka |  |  | . | sbt, test | convention | dichiarato | build.sbt:141 | .aggregate(backend, ui, docker) | Runs incremental sbt tests across aggregated backend and ui subprojects. | backend, bootzooka-ui | docs/testing.md:6 |  | not measured |  | scalatest+vitest | integration |  |  | backend/src/test/scala/com/softwaremill/bootzooka/user/UserApiTest.scala:13, ui/src/App.test.tsx:13 |  |  |  |  |  |  |  |  |  |
| tests | backend |  |  | . | sbt, backend/test | convention | dichiarato | build.sbt:143 | lazy val backend: Project | Runs the five backend ScalaTest unit and API integration suites against embedded PostgreSQL and Tapir stub server. |  | docs/devtips.md:23 | `{"tools": [{"name": "sbt", "at": "project/build.properties:1"}]}` | not measured |  | scalatest | integration |  |  | backend/src/test/scala/com/softwaremill/bootzooka/user/UserApiTest.scala:13, backend/src/test/scala/com/softwaremill/bootzooka/passwordreset/PasswordResetApiTest.scala:8 | No external PostgreSQL service is needed because TestEmbeddedPostgres starts otj-pg-embedded in process. |  |  |  |  |  |  |  |  |
| tests | ui |  |  | . | sbt, ui/test | project | dichiarato | build.sbt:200 | Test / test := | Runs frontend tests via the sbt ui subproject wrapper, which executes yarn install and yarn test:ci --mode docker in ui/. | bootzooka-ui |  | `{"tools": [{"name": "sbt", "at": "project/build.properties:1"}, {"name": "yarn", "at": "build.sbt:122"}]}` | not measured |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | ui |  |  | . | sbt, ui/testFull | project | dichiarato | build.sbt:204 | Test / testFull := | Runs unconditional frontend tests via the sbt ui subproject wrapper. | bootzooka-ui |  | `{"tools": [{"name": "sbt", "at": "project/build.properties:1"}, {"name": "yarn", "at": "build.sbt:122"}]}` | not measured |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bootzooka |  |  | . | sbt, compile | project | dichiarato | docs/devtips.md:20 | `compile` | Compiles the Scala 3 backend and sbt project sources. |  |  | `{"tools": [{"name": "sbt", "at": "project/build.properties:1"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| builds | bootzooka |  |  | . | sbt, docker/Docker/publishLocal | project | dichiarato | docs/production.md:8 | docker/Docker/publishLocal | Generates OpenAPI spec, builds the UI in docker mode, copies ui/dist to classpath /webapp, and builds the local softwaremill/bootzooka Docker image. |  |  | `{"tools": [{"name": "sbt", "at": "project/build.properties:1"}, {"name": "yarn", "at": "build.sbt:122"}, {"name": "docker", "at": "build.sbt:230"}]}` | not measured |  |  |  |  | yes |  |  | build.sbt:208 |  |  |  |  |  |  |  |
| starts | backend | Web UI |  | . | ./backend-start.sh | project | dichiarato | backend-start.sh:12 | sbt --server "~backend/reStart" | Starts the backend server in auto-reloading development mode with OpenTelemetry disabled by default. |  | README.md:37 | `{"services": [{"name": "postgresql", "at": "backend/src/main/resources/application.conf:24"}], "env": [{"name": "SQL_PASSWORD", "at": "backend/src/main/resources/application.conf:15"}], "tools": [{"name": "java 21", "at": "README.md:34"}, {"name": "sbt", "at": "project/build.properties:1"}]}` | not measured |  |  |  |  |  |  |  |  | `{"OTEL_SDK_DISABLED": "true", "OTEL_EXPORTER_OTLP_PROTOCOL": "http/protobuf", "OTEL_SERVICE_NAME": "bootzooka"}` | 8080 | backend/src/main/resources/application.conf:5 |  |  |  |  |
| starts | backend | Web UI |  | . | backend-start.bat | project | dichiarato | backend-start.bat:10 | sbt --server "~backend/reStart" | Starts the backend server in auto-reloading development mode on Windows. |  |  | `{"services": [{"name": "postgresql", "at": "backend/src/main/resources/application.conf:24"}], "env": [{"name": "SQL_PASSWORD", "at": "backend/src/main/resources/application.conf:15"}], "tools": [{"name": "java 21", "at": "README.md:34"}, {"name": "sbt", "at": "project/build.properties:1"}]}` | not measured |  |  |  |  |  |  |  |  | `{"OTEL_SDK_DISABLED": "true", "OTEL_EXPORTER_OTLP_PROTOCOL": "http/protobuf"}` | 8080 | backend/src/main/resources/application.conf:5 |  |  |  |  |
| starts | backend | Web UI | backend-start.sh | . | sbt, --server, ~backend/reStart | project | dichiarato | backend-start.sh:12 | sbt --server "~backend/reStart" | Runs sbt continuous backend/reStart, regenerating OpenAPI YAML and restarting the backend on source edits. |  | backend-start.bat:10, docs/devtips.md:24 | `{"services": [{"name": "postgresql", "at": "backend/src/main/resources/application.conf:24"}], "tools": [{"name": "sbt", "at": "project/build.properties:1"}]}` | not measured |  |  |  |  |  |  |  | build.sbt:169 |  | 8080 | backend/src/main/resources/application.conf:5 |  |  |  |  |
| starts | backend | Web UI |  | . | sbt, backend/run | convention | dichiarato | build.sbt:147 | Compile / mainClass := Some(mainClassName) | Runs the backend Main class once in a forked JVM on port 8080. |  |  | `{"services": [{"name": "postgresql", "at": "backend/src/main/resources/application.conf:24"}], "tools": [{"name": "sbt", "at": "project/build.properties:1"}]}` | not measured |  |  |  |  |  |  | Serves /api/v1 and Swagger UI at /api/v1/docs; static SPA resources are served from /webapp when packaged. |  |  | 8080 | backend/src/main/resources/application.conf:5 |  |  |  |  |
| prepares | bootzooka-ui |  | frontend-start.sh | ui | yarn, install | project | dichiarato | frontend-start.sh:3 | yarn install | Installs frontend npm dependencies into ui/node_modules. |  | build.sbt:122 | `{"files": [{"name": "ui/package.json", "at": "ui/package.json:1"}, {"name": "ui/yarn.lock", "at": "ui/yarn.lock:1"}], "tools": [{"name": "node >=22", "at": "ui/package.json:8"}, {"name": "yarn", "at": "frontend-start.sh:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bootzooka-ui |  |  | ui | yarn, generate:openapi-types | project | dichiarato | ui/package.json:19 | "generate:openapi-types": | Generates TypeScript schemas and TanStack Query hooks in ui/src/api/ from backend/target/openapi.yaml. |  |  | `{"files": [{"name": "backend/target/openapi.yaml", "at": "ui/package.json:19"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["sbt", "backend/generateOpenAPIDescription"], "declared_in": "build.sbt:149"}, {"root": "ui", "argv": ["yarn", "install"], "declared_in": "frontend-start.sh:3"}]` |  |  |  | ui/openapi-codegen.config.ts:6 |  |  |  |  |  |  |  |
| prepares | bootzooka-ui |  | ui/package.json | ui | npx, openapi-codegen, gen, apiWeb, --source, file, --relativePath, ../backend/target/openapi.yaml | project | dichiarato | ui/package.json:19 | npx openapi-codegen gen apiWeb | Underlying openapi-codegen command invoked by yarn generate:openapi-types. |  |  |  | not measured |  |  |  |  |  |  |  | ui/openapi-codegen.config.ts:24 |  |  |  |  |  |  |  |
| prepares | bootzooka-ui |  |  | ui | yarn, watch:openapi | project | dichiarato | ui/package.json:20 | "watch:openapi": | Watches ../backend/target/openapi.yaml with chokidar and re-runs yarn generate:openapi-types on changes. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bootzooka-ui |  |  | ui | yarn, build | ci | dichiarato | .github/workflows/bootzooka-ci.yml:52 | run: yarn build | Regenerates OpenAPI types, type-checks with tsc -b, and builds the production Vite bundle in CI. |  |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/bootzooka-ci.yml:40"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["sbt", "backend/generateOpenAPIDescription"], "declared_in": ".github/workflows/bootzooka-ci.yml:44"}, {"root": ".", "argv": ["sbt", "testFull"], "declared_in": ".github/workflows/bootzooka-ci.yml:48"}]` |  |  |  |  |  |  |  |  |  |  |  |
| builds | bootzooka-ui |  |  | ui | yarn, build | project | dichiarato | ui/package.json:12 | "build": "yarn generate:openapi-types && tsc -b && vite build" | Generates OpenAPI hooks, runs TypeScript project build (tsc -b), and emits production static files into ui/dist. |  | ui/README.md:35 | `{"env": [{"name": "VITE_APP_BASE_URL", "at": "ui/vite.config.ts:11"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["sbt", "backend/generateOpenAPIDescription"], "declared_in": "build.sbt:149"}, {"root": "ui", "argv": ["yarn", "install"], "declared_in": "frontend-start.sh:3"}]` |  |  |  |  |  |  |  |  |  |  |  |
| builds | bootzooka-ui |  | build.sbt | ui | yarn, build, --mode, docker | project | dichiarato | build.sbt:129 | " --mode docker" | Builds the frontend bundle with Vite docker mode (reading ui/.env.docker) for embedding in the backend Docker image. |  |  | `{"env": [{"name": "VITE_APP_BASE_URL", "at": "ui/vite.config.ts:11"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["sbt", "backend/generateOpenAPIDescription"], "declared_in": "build.sbt:220"}, {"root": "ui", "argv": ["yarn", "install"], "declared_in": "build.sbt:122"}]` |  |  |  |  |  |  |  |  |  |  |  |
| tests | bootzooka-ui |  |  | ui | yarn, test:ci | project | dichiarato | ui/package.json:17 | "test:ci": "CI=true vitest" | Runs the 16 Vitest component, hook, context, and page test files non-interactively in jsdom. |  |  |  | not measured |  | vitest | unit | `[{"root": "ui", "argv": ["yarn", "install"], "declared_in": "frontend-start.sh:3"}]` |  |  |  | ui/vitest.config.ts:4 | `{"CI": "true"}` |  |  |  |  |  |  |
| tests | bootzooka-ui |  |  | ui | yarn, test | project | dichiarato | ui/package.json:14 | "test": "vitest" | Starts Vitest in interactive watch mode. |  | ui/README.md:30 |  | not measured |  | vitest | unit |  |  |  |  | ui/vitest.config.ts:4 |  |  |  | yes |  |  |  |
| tests | bootzooka-ui |  |  | ui | yarn, test:ui | project | dichiarato | ui/package.json:15 | "test:ui": "vitest --ui" | Starts Vitest with its interactive browser test UI. |  |  |  | not measured |  | vitest | unit |  |  |  |  | ui/vitest.config.ts:4 |  |  |  | yes |  |  |  |
| tests | bootzooka-ui |  |  | ui | yarn, test:coverage | project | dichiarato | ui/package.json:16 | "test:coverage": "vitest run --coverage" | Runs Vitest once and collects V8 code coverage (excluding ui/src/api/*). |  |  |  | not measured |  | vitest | unit |  |  |  |  | ui/vitest.config.ts:13 |  |  |  |  |  |  |  |
| starts | bootzooka-ui | Web UI |  | . | ./frontend-start.sh | project | dichiarato | frontend-start.sh:4 | yarn start | Installs frontend dependencies and launches the Vite dev server on port 8081 alongside the OpenAPI watcher. |  | README.md:64, docs/getting-started.md:53 | `{"env": [{"name": "VITE_APP_BASE_URL", "at": "ui/vite.config.ts:11"}], "tools": [{"name": "node >=22", "at": "ui/package.json:8"}, {"name": "yarn", "at": "frontend-start.sh:3"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["sbt", "backend/generateOpenAPIDescription"], "declared_in": "build.sbt:149"}]` |  |  |  |  |  | 8081 | ui/vite.config.ts:16 |  | web |  |  |
| starts | bootzooka-ui | Web UI | frontend-start.sh | ui | yarn, start | project | dichiarato | ui/package.json:11 | "start": "yarn generate:openapi-types && concurrently vite \"yarn watch:openapi\"" | Generates OpenAPI hooks and concurrently runs the Vite dev server on port 8081 and the OpenAPI file watcher. |  | ui/package.json:21, ui/README.md:7 | `{"env": [{"name": "VITE_APP_BASE_URL", "at": "ui/vite.config.ts:11"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["sbt", "backend/generateOpenAPIDescription"], "declared_in": "build.sbt:149"}, {"root": "ui", "argv": ["yarn", "install"], "declared_in": "frontend-start.sh:3"}]` |  |  |  | ui/vite.config.ts:14 |  | 8081 | ui/vite.config.ts:16 |  | web |  |  |
| starts | bootzooka-ui | Web UI |  | ui | yarn, preview | project | dichiarato | ui/package.json:13 | "preview": "vite preview" | Serves the built ui/dist bundle locally using Vite preview. |  |  |  | not measured |  |  |  | `[{"root": "ui", "argv": ["yarn", "build"], "declared_in": "ui/package.json:12"}]` |  |  |  |  |  |  |  |  | web |  |  |
| tests | helm/bootzooka |  |  | . | ct, install, --config, .github/helm-ct.yml, --target-branch, ${{ github.event.repository.default_branch }} | ci | dichiarato | .github/workflows/bootzooka-helm-ci.yaml:103 | run: ct install --config .github/helm-ct.yml | Installs changed Helm charts in a kind Kubernetes cluster and runs Helm test hooks in CI. |  |  | `{"tools": [{"name": "kind", "at": ".github/workflows/bootzooka-helm-ci.yaml:75"}, {"name": "helm v3.17.1", "at": ".github/workflows/bootzooka-helm-ci.yaml:83"}, {"name": "python 3.x", "at": ".github/workflows/bootzooka-helm-ci.yaml:87"}, {"name": "chart-testing", "at": ".github/workflows/bootzooka-helm-ci.yaml:91"}]}` | not measured |  | chart-testing | integration |  |  |  |  | .github/helm-ct.yml:1 |  |  |  |  |  | yes |  |
| tests | helm/bootzooka |  |  | helm/bootzooka | helm, test, bootzooka | convention | dichiarato | helm/bootzooka/templates/tests/test-postgresql-connection.yaml:7 | "helm.sh/hook": test | Runs the Helm chart test pod that connects to PostgreSQL with psql. |  |  |  | not measured |  | helm test | integration |  |  | helm/bootzooka/templates/tests/test-postgresql-connection.yaml:43 |  |  |  |  |  |  |  |  |  |
| starts | helm/bootzooka | Web UI |  | helm | helm, install, --generate-name, bootzooka | project | dichiarato | docs/production.md:32 | helm install --generate-name bootzooka | Installs the Bootzooka Helm chart (and Bitnami PostgreSQL subchart when enabled) into a Kubernetes cluster. |  | helm/bootzooka/README.md:26 | `{"tools": [{"name": "helm", "at": "helm/bootzooka/Chart.yaml:1"}]}` | not measured |  |  |  |  | yes |  |  | helm/bootzooka/values.yaml:22 |  | 8080 | helm/bootzooka/values.yaml:68 |  | web |  |  |
| starts |  | Web UI |  | . | docker, compose, up | convention | dichiarato | docker-compose.yml:1 | services: | Starts Bootzooka (bundled backend + UI on 8080), PostgreSQL 17.5 (25432), and Grafana LGTM (3000) together in containers. |  |  | `{"tools": [{"name": "docker", "at": "docker-compose.yml:3"}]}` | not measured | yes |  |  |  |  |  |  |  |  | 8080 | docker-compose.yml:5 |  | web |  | `[{"service": "bootzooka", "port": 8080, "port_in": "docker-compose.yml:5"}, {"service": "bootzooka-db", "port": 25432, "port_in": "docker-compose.yml:24"}, {"service": "observability", "port": 3000, "port_in": "docker-compose.yml:34"}]` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | needs | rests_on | in_daodan | surface | before | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | backend | Web UI | . | sbt, set backend / run / javaOptions += "-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005", backend/run | proposal | proposto | Starts the forked backend JVM with a JDWP debugger listening on port 5005. | No debug command is declared; because build.sbt:171 forks backend/run, attaching JDWP requires passing -agentlib:jdwp via backend / run / javaOptions. | 8080 | backend/src/main/resources/application.conf:5 | `{"services": [{"name": "postgresql", "at": "backend/src/main/resources/application.conf:24"}], "tools": [{"name": "sbt", "at": "project/build.properties:1"}]}` | build.sbt:147, build.sbt:171, backend/src/main/scala/com/softwaremill/bootzooka/Main.scala:10, backend/src/main/resources/application.conf:5 | not measured |  |  |  |  |
| debug | bootzooka-ui | Web UI | ui | node, --inspect, ./node_modules/.bin/vite | proposal | proposto | Starts the Vite dev server under Node's V8 inspector on port 8081. | No frontend debug script is declared; Node --inspect is the documented way to attach a debugger to the Vite dev server process. | 8081 | ui/vite.config.ts:16 |  | ui/package.json:11, ui/vite.config.ts:16 | not measured | web | `[{"root": "ui", "argv": ["yarn", "install"], "declared_in": "frontend-start.sh:3"}, {"root": "ui", "argv": ["yarn", "generate:openapi-types"], "declared_in": "ui/package.json:19"}]` |  |  |
| starts |  | Web UI | . | ./frontend-start.sh | proposal | proposto | Starts the backend and frontend development servers together against a running PostgreSQL instance. | For local development outside Docker Compose, README.md:20 runs backend-start.sh (generating openapi.yaml and listening on 8080) followed by frontend-start.sh (Vite on 8081). | 8081 | ui/vite.config.ts:16 | `{"services": [{"name": "postgresql", "at": "backend/src/main/resources/application.conf:24"}], "env": [{"name": "SQL_PASSWORD", "at": "backend/src/main/resources/application.conf:15"}, {"name": "VITE_APP_BASE_URL", "at": "ui/vite.config.ts:11"}]}` | backend-start.sh:12, frontend-start.sh:4, README.md:20, ui/vite.config.ts:16 | not measured | web | `[{"root": ".", "argv": ["./backend-start.sh"], "declared_in": "backend-start.sh:12"}]` | yes | `[{"service": "backend", "port": 8080, "port_in": "backend/src/main/resources/application.conf:5"}, {"service": "bootzooka-ui", "port": 8081, "port_in": "ui/vite.config.ts:16"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API_HOST | Bind host address for the Tapir Netty HTTP server (default 0.0.0.0). | no | backend | starts | backend/src/main/resources/application.conf:3 | no | backend/src/main/resources/application.conf:2 | `[{"where": "compose", "at": "docker-compose.yml:14", "how": "literal"}]` |  |
| API_PORT | HTTP port for the backend server (default 8080). | no | backend | starts | backend/src/main/resources/application.conf:6 | no | backend/src/main/resources/application.conf:5 |  |  |
| PORT | Alternative HTTP port override taking precedence over API_PORT. | no | backend | starts | backend/src/main/resources/application.conf:7 | no | backend/src/main/resources/application.conf:5 |  |  |
| SQL_USERNAME | PostgreSQL username (default postgres). | no | backend, helm/bootzooka | starts, tests | backend/src/main/resources/application.conf:12, helm/bootzooka/templates/tests/test-postgresql-connection.yaml:33 | no | backend/src/main/resources/application.conf:11 | `[{"where": "compose", "at": "docker-compose.yml:9", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:15", "how": "reference"}]` |  |
| SQL_PASSWORD | PostgreSQL password used by HikariCP and Flyway. | yes | backend, helm/bootzooka | starts, tests | backend/src/main/resources/application.conf:15, helm/bootzooka/templates/tests/test-postgresql-connection.yaml:38 | no | backend/src/main/resources/application.conf:14 | `[{"where": "compose", "at": "docker-compose.yml:10", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/secrets.yaml:7", "how": "reference"}, {"where": "docs", "at": "README.md:37", "how": "literal"}]` |  |
| SQL_DBNAME | PostgreSQL database name (default bootzooka). | no | backend, helm/bootzooka | starts, tests | backend/src/main/resources/application.conf:18, helm/bootzooka/templates/tests/test-postgresql-connection.yaml:28 | no | backend/src/main/resources/application.conf:17 | `[{"where": "compose", "at": "docker-compose.yml:11", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:16", "how": "reference"}]` |  |
| SQL_HOST | PostgreSQL hostname (default localhost). | no | backend, helm/bootzooka | starts, tests | backend/src/main/resources/application.conf:20, helm/bootzooka/templates/tests/test-postgresql-connection.yaml:18 | no | backend/src/main/resources/application.conf:19 | `[{"where": "compose", "at": "docker-compose.yml:12", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:17", "how": "reference"}]` |  |
| SQL_PORT | PostgreSQL port (default 5432). | no | backend, helm/bootzooka | starts, tests | backend/src/main/resources/application.conf:22, helm/bootzooka/templates/tests/test-postgresql-connection.yaml:23 | no | backend/src/main/resources/application.conf:21 | `[{"where": "compose", "at": "docker-compose.yml:13", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:18", "how": "reference"}]` |  |
| DATABASE_URL | Full JDBC PostgreSQL URL overriding the URL built from SQL_HOST, SQL_PORT, and SQL_DBNAME. | yes | backend | starts | backend/src/main/resources/application.conf:25 | no | backend/src/main/resources/application.conf:24 |  |  |
| MIGRATE_ON_START | Controls whether Flyway schema migrations run automatically on startup (default true). | no | backend | starts | backend/src/main/resources/application.conf:28 | no | backend/src/main/resources/application.conf:27 |  |  |
| MAILGUN_ENABLED | Enables MailgunEmailSender when true (default false). | no | backend | starts | backend/src/main/resources/application.conf:36 | no | backend/src/main/resources/application.conf:35 |  | outgoing e-mail via Mailgun |
| MAILGUN_DOMAIN | Mailgun sending domain interpolated into the API URL and From address. | no | backend | starts | backend/src/main/resources/application.conf:39 | no | backend/src/main/resources/application.conf:38 |  | outgoing e-mail via Mailgun |
| MAILGUN_URL | Override for the Mailgun messages API endpoint URL. | no | backend | starts | backend/src/main/resources/application.conf:42 | no | backend/src/main/resources/application.conf:41 |  | outgoing e-mail via Mailgun |
| MAILGUN_API_KEY | Mailgun API key sent as HTTP Basic password. | yes | backend | starts | backend/src/main/resources/application.conf:45 | no | backend/src/main/resources/application.conf:44 |  | outgoing e-mail via Mailgun |
| MAILGUN_SENDER_NAME | Local part of the Mailgun From address (default bootzooka). | no | backend | starts | backend/src/main/resources/application.conf:48 | no | backend/src/main/resources/application.conf:47 |  | outgoing e-mail via Mailgun |
| MAILGUN_SENDER_DISPLAY_NAME | Display name of the Mailgun sender (default Bootzooka). | no | backend | starts | backend/src/main/resources/application.conf:51 | no | backend/src/main/resources/application.conf:50 |  | outgoing e-mail via Mailgun |
| SMTP_ENABLED | Enables SmtpEmailSender when Mailgun is disabled (default false; Helm defaults to true). | no | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:56 | no | backend/src/main/resources/application.conf:55 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:7", "how": "reference"}]` | outgoing e-mail via SMTP |
| SMTP_HOST | SMTP server hostname. | no | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:59 | no | backend/src/main/resources/application.conf:58 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:8", "how": "reference"}]` | outgoing e-mail via SMTP |
| SMTP_PORT | SMTP server port (default 25). | no | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:62 | no | backend/src/main/resources/application.conf:61 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:9", "how": "reference"}]` | outgoing e-mail via SMTP |
| SMTP_USERNAME | SMTP authentication username. | no | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:65 | no | backend/src/main/resources/application.conf:64 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:10", "how": "reference"}]` | outgoing e-mail via SMTP |
| SMTP_PASSWORD | SMTP authentication password. | yes | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:68 | no | backend/src/main/resources/application.conf:67 | `[{"where": "deployment", "at": "helm/bootzooka/templates/secrets.yaml:8", "how": "reference"}, {"where": "deployment", "at": "helm/bootzooka/values.yaml:46", "how": "literal"}]` | outgoing e-mail via SMTP |
| SMTP_SSL_CONNECTION | Selects SMTPS with STARTTLS instead of plain SMTP. | no | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:71 | no | backend/src/main/resources/application.conf:70 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:11", "how": "reference"}]` | outgoing e-mail via SMTPS |
| SMTP_VERIFY_SSL_CERTIFICATE | Controls TLS certificate verification on SMTPS connections (default true). | no | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:74 | no | backend/src/main/resources/application.conf:73 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:12", "how": "reference"}]` | outgoing e-mail via SMTPS |
| SMTP_ENCODING | Character encoding of outgoing SMTP messages (default UTF-8). | no | backend | starts | backend/src/main/resources/application.conf:77 | no | backend/src/main/resources/application.conf:76 |  | outgoing e-mail via SMTP |
| SMTP_FROM | From address for outgoing SMTP messages. | no | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:80 | no | backend/src/main/resources/application.conf:79 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:13", "how": "reference"}]` | outgoing e-mail via SMTP |
| EMAIL_BATCH_SIZE | Maximum number of scheduled emails fetched per sending cycle (default 10). | no | backend | starts | backend/src/main/resources/application.conf:84 | no | backend/src/main/resources/application.conf:83 |  |  |
| EMAIL_SEND_INTERVAL | Polling interval for the email batch sender and queue gauge loops (default 1 second). | no | backend | starts | backend/src/main/resources/application.conf:87 | no | backend/src/main/resources/application.conf:86 |  |  |
| PASSWORD_RESET_LINK_PATTERN | String.format pattern containing %s used to build password reset URLs in recovery emails. | no | backend, helm/bootzooka | starts | backend/src/main/resources/application.conf:92 | no | backend/src/main/resources/application.conf:91 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:14", "how": "reference"}]` |  |
| PASSWORD_RESET_CODE_VALID | Validity duration of one-time password reset codes (default 1 day). | no | backend | starts | backend/src/main/resources/application.conf:95 | no | backend/src/main/resources/application.conf:94 |  |  |
| USER_DEFAULT_API_KEY_VALID | Default lifetime of issued Bearer API keys (default 1 day). | no | backend | starts | backend/src/main/resources/application.conf:100 | no | backend/src/main/resources/application.conf:99 |  |  |
| LOG_LEVEL | Logback log level override for Bootzooka, sttp, Tapir, and root loggers. | no | backend | starts, tests | backend/src/main/resources/logback.xml:17, backend/src/main/resources/logback.xml:22, backend/src/main/resources/logback.xml:27, backend/src/main/resources/logback.xml:32 | no | backend/src/main/resources/logback.xml:17 |  |  |
| OTEL_SDK_DISABLED | Disables the OpenTelemetry SDK when set to true. | no | backend, helm/bootzooka | starts | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 | no |  | `[{"where": "script", "at": "backend-start.sh:4", "how": "literal"}, {"where": "script", "at": "backend-start.bat:4", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:19", "how": "reference"}]` | OpenTelemetry export |
| OTEL_EXPORTER_OTLP_ENDPOINT | Target OTLP endpoint URL for traces, metrics, and logs. | no | backend, helm/bootzooka | starts | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 | no |  | `[{"where": "compose", "at": "docker-compose.yml:15", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:20", "how": "reference"}]` | OpenTelemetry export |
| OTEL_EXPORTER_OTLP_PROTOCOL | OTLP wire protocol (http/protobuf). | no | backend, helm/bootzooka | starts | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 | no |  | `[{"where": "script", "at": "backend-start.sh:7", "how": "literal"}, {"where": "script", "at": "backend-start.bat:7", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:16", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:21", "how": "reference"}]` | OpenTelemetry export |
| OTEL_SERVICE_NAME | OpenTelemetry service.name attribute identifying Bootzooka. | no | backend, helm/bootzooka | starts | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 | no |  | `[{"where": "script", "at": "backend-start.sh:9", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:17", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:22", "how": "reference"}]` | OpenTelemetry export |
| OTEL_METRIC_EXPORT_INTERVAL | Interval between OpenTelemetry metric exports. | no | backend, helm/bootzooka | starts | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 | no |  | `[{"where": "compose", "at": "docker-compose.yml:18", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:23", "how": "reference"}]` | OpenTelemetry export |
| OTEL_RESOURCE_ATTRIBUTES | Additional OpenTelemetry resource attributes (service.instance.id, service.version). | no | backend | starts | backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:68, backend/src/main/scala/com/softwaremill/bootzooka/Dependencies.scala:80 | no |  | `[{"where": "compose", "at": "docker-compose.yml:19", "how": "literal"}]` | OpenTelemetry export |
| VITE_APP_BASE_URL | Base URL of the backend /api/v1 endpoints injected by Vite as process.env.REACT_APP_BASE_URL. | no | bootzooka-ui | starts, builds | ui/vite.config.ts:11, ui/src/api/apiFetcher.ts:5 | yes |  | `[{"where": "template", "at": "ui/.env.example:1", "how": "literal"}, {"where": "env file", "at": "ui/.env.docker", "how": "literal"}]` |  |
| POSTGRES_USER | PostgreSQL superuser created by the bootzooka-db container. | no |  | starts | docker-compose.yml:26 | no | docker-compose.yml:26 | `[{"where": "compose", "at": "docker-compose.yml:26", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | PostgreSQL superuser password for the database container. | yes |  | starts | docker-compose.yml:27 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:27", "how": "literal"}, {"where": "deployment", "at": "helm/bootzooka/values.yaml:11", "how": "literal"}, {"where": "docs", "at": "README.md:29", "how": "literal"}]` |  |
| POSTGRES_DB | Initial PostgreSQL database name created by the database container. | no |  | starts | docker-compose.yml:28 | no | docker-compose.yml:28 | `[{"where": "compose", "at": "docker-compose.yml:28", "how": "literal"}, {"where": "docs", "at": "README.md:29", "how": "literal"}]` |  |
| JAVA_OPTS | JVM flags passed to the sbt-native-packager launcher script in Kubernetes. | no | backend, helm/bootzooka | starts | helm/bootzooka/templates/configmap.yaml:6 | no | helm/bootzooka/values.yaml:60 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:6", "how": "reference"}]` |  |
| LOGBACK_JSON_ENCODE | Helm ConfigMap flag for JSON logback output (currently not referenced by backend/src/main/resources/logback.xml). | no | helm/bootzooka | starts | helm/bootzooka/templates/configmap.yaml:24 | no | helm/bootzooka/values.yaml:61 | `[{"where": "deployment", "at": "helm/bootzooka/templates/configmap.yaml:24", "how": "reference"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub username secret used by the publish CI job. | yes |  | release | .github/workflows/bootzooka-ci.yml:85 | yes |  | `[{"where": "ci", "at": ".github/workflows/bootzooka-ci.yml:85", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub access token secret used by the publish CI job. | yes |  | release | .github/workflows/bootzooka-ci.yml:86 | yes |  | `[{"where": "ci", "at": ".github/workflows/bootzooka-ci.yml:86", "how": "secret"}]` |  |
| SOFTWAREMILL_CI_PR_TOKEN | GitHub token secret passed to reusable auto-merge and Scala Steward workflows. | yes |  | release | .github/workflows/bootzooka-ci.yml:108, .github/workflows/scala-steward.yml:17 | yes |  | `[{"where": "ci", "at": ".github/workflows/bootzooka-ci.yml:108", "how": "secret"}, {"where": "ci", "at": ".github/workflows/scala-steward.yml:17", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| backend | Web UI | form | <form | A visitor registers on /register or signs in on /login with login or email and password; the API returns a Bearer API key stored in localStorage. | ui/src/pages/Login/index.tsx:98 | backend/src/main/scala/com/softwaremill/bootzooka/user/UserService.scala:64 | `{"from": "registration", "env": [], "at": "ui/src/pages/Register/index.tsx:59"}` | User sign-in, Session restoration and route protection, Protected area navigation, Profile update, Password change, User sign-out |
| backend |  | token | auth.bearer[String]() | Secured /api/v1/user endpoints authenticate requests with an Authorization: Bearer <apiKey> header obtained from registration or login. | backend/src/main/scala/com/softwaremill/bootzooka/http/Http.scala:58 | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:25 | `{"from": "registration", "env": [], "at": "backend/src/main/scala/com/softwaremill/bootzooka/user/UserApi.scala:63"}` | Session restoration and route protection, Profile update, Password change, User sign-out |
| backend |  | token | def newRegisteredUsed() | Backend integration tests dynamically register random users via Requests.newRegisteredUsed() against embedded PostgreSQL. | backend/src/test/scala/com/softwaremill/bootzooka/test/Requests.scala:28 | backend/src/main/scala/com/softwaremill/bootzooka/security/Auth.scala:25 | `{"from": "fixture", "env": [], "at": "backend/src/test/scala/com/softwaremill/bootzooka/test/Requests.scala:31"}` | tests of backend |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| No frontend screen or caller exists for POST /api/v1/passwordreset/reset | ui/src/App.tsx defines /recover-lost-password (calling POST /api/v1/passwordreset/forgot) but no /password-reset route; backend/src/main/resources/application.conf:91 formats email reset links to /password-reset?code=%s which falls through to NotFound, and usePostPasswordresetReset in ui/src/api/apiComponents.ts is unused. |
| Email delivery defaults to DummyEmailSender in-memory queue | Both email.mailgun.enabled and email.smtp.enabled default to false in backend/src/main/resources/application.conf, so external Mailgun and SMTP arrows execute only when enabled via configuration. |
| Helm chart publish-chart job ends after repository checkout | .github/workflows/bootzooka-helm-ci.yaml lines 126-140 define a publish-chart job that only runs actions/checkout@v2 without a chart-releaser step in this commit. |
| Reusable GitHub Actions workflows live outside the repository | .github/workflows/bootzooka-ci.yml and .github/workflows/scala-steward.yml invoke softwaremill/github-actions-workflows/.github/workflows/{label,auto-merge,scala-steward}.yml@main. |
| docker sbt subproject directory does not exist in git | build.sbt:208 defines lazy val docker = project in file("docker") with no tracked source files; it acts purely as an sbt-native-packager assembly project. |
| Root yarn.lock is an empty 4-line stub and top-level metadata files are tooling/documentation | Root yarn.lock contains no packages (the real lockfile is ui/yarn.lock), and LICENSE, .editorconfig, .gitignore, .git-blame-ignore-revs, .scalafix.conf, .scalafmt.conf, and banner.png are repository tooling/assets. |
| ui/.env.docker values were not inspected | ui/.env.docker is a committed non-template environment file used by sbt yarnTask (--mode docker); only its variable name (VITE_APP_BASE_URL) was extracted. |
| Profile details onSuccess dispatches empty UpdateUser_OUT response body to UserContext | backend POST /api/v1/user returns empty JSON UpdateUser_OUT(), whereas ui/src/pages/Profile/components/ProfileDetails.tsx:31 passes response data to dispatch({ type: 'UPDATE_USER_DATA', user: data }) instead of the submitted form fields. |

### Of the graph

| what | class |
| --- | --- |
| All Tapir API endpoints declare relative paths under UserPath/PasswordResetPath/AdminPath; the /api/v1 prefix is prepended dynamically in HttpApi.scala:61 | prefix_elsewhere |
| Frontend API calls pass through generated hooks in ui/src/api/apiComponents.ts (from backend/target/openapi.yaml) and apiFetcher.ts, which prepends process.env.REACT_APP_BASE_URL (rewritten from VITE_APP_BASE_URL in ui/vite.config.ts:11) | generated_client |
| POST /api/v1/passwordreset/reset has a generated hook (usePostPasswordresetReset) in ui/src/api/apiComponents.ts:370 but zero UI page callers; the password reset link template points to /password-reset?code=%s which hits NotFound in ui/src/App.tsx:39 | no_caller_in_repository |
| UserApi.endpoints, PasswordResetApi.endpoints, and VersionApi.endpoints are collected at compile time by MacWire wireList, and Dependencies.create uses MacWire autowire macro | compile_time_di |
| helm/bootzooka/Chart.yaml declares name: bootzooka, colliding with root sbt name := "bootzooka"; the Helm module is named by its root helm/bootzooka in this graph | shared_name |
| build.sbt:208 declares a fourth sbt subproject docker (project in file("docker")) whose directory does not exist in git; it packages backend + ui/dist into a Docker image | virtual_module |
| ui/src/pages/Profile/components/ProfileDetails.tsx:32 passes empty UpdateUser_OUT response data to dispatch({ type: 'UPDATE_USER_DATA', user: data }) rather than submitted form values | note |
| helm/bootzooka/templates/configmap.yaml:24 sets LOGBACK_JSON_ENCODE, which backend/src/main/resources/logback.xml does not read | unused_config |
| The values of ui/.env.docker were not read; only its variable name (VITE_APP_BASE_URL) was extracted | environment_file |
| Only the 5 ScalaTest suites and 16 Vitest files are listed in entry_points.test (21 test files); individual test cases inside each suite are not enumerated separately | test_cases_grouped_by_file |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| bootzooka-ui | Web UI has no browser end-to-end tests driving a live backend | All 16 Vitest files run in jsdom with mocked API hooks; no Playwright or Cypress suite exists. | no_ui_tests |
| bootzooka-ui | Port of yarn preview (vite preview) | ui/vite.config.ts:16 declares server.port 8081 for dev mode only, not preview.port. | port_not_declared |
| bootzooka-ui | ui/.env.docker holds VITE_APP_BASE_URL | Committed non-template environment file used by sbt yarnTask (--mode docker); only variable names were extracted, not values. | environment_file |
| backend | Default literal credentials at backend/src/main/resources/application.conf:14, 44, and 67 | Fallback literals for SQL_PASSWORD, MAILGUN_API_KEY, and SMTP_PASSWORD are written in application.conf; values were not read. | secret_in_source |
| bootzooka | Literal database passwords at docker-compose.yml:10 and 27 and in README.md:29 and 37 | Local development passwords for SQL_PASSWORD and POSTGRES_PASSWORD appear in docker-compose.yml and README.md; values in docker-compose.yml were not read. | secret_in_source |
| helm/bootzooka | Default literal passwords at helm/bootzooka/values.yaml:11 and 46 | Default Helm values for PostgreSQL and SMTP passwords are written in values.yaml; values were not read. | secret_in_source |
| bootzooka | sbt renameProject (project/RenameProject.scala:139), sbt backend/reStop (build.sbt:161), sbt docker/Docker/publish (.github/workflows/bootzooka-ci.yml:89), and sbt-scalafmt (project/plugins.sbt:7) | Scaffolding rename, background stop, release publishing, and formatting are outside the five command kinds. | other_kind |
| bootzooka-ui | yarn lint (ui/package.json:18) | Static ESLint check is outside the five command kinds. | other_kind |
| helm/bootzooka | ct list-changed, ct lint (.github/workflows/bootzooka-helm-ci.yaml:46, 53), helm-docs (.github/workflows/bootzooka-helm-ci.yaml:119), and helm repo add/update/fetch (docs/production.md:19-26) | Chart linting, documentation verification, and chart repository management are outside the five command kinds. | other_kind |
| bootzooka | Reusable GitHub Actions workflows for label, auto-merge, and Scala Steward | .github/workflows/bootzooka-ci.yml:94,100,106 and .github/workflows/scala-steward.yml:15 call softwaremill/github-actions-workflows@main. | outside_repository |
| helm/bootzooka | How the Helm chart is published to charts.softwaremill.com in CI | .github/workflows/bootzooka-helm-ci.yaml:126-140 defines a publish-chart job containing only actions/checkout@v2. | not_established |
