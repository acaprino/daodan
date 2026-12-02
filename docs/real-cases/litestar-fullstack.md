# Litestar Fullstack (`litestar-fullstack`)

Written by `python tests/references/case_pages.py` from the references in `examples/litestar-fullstack/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/litestar-org/litestar-fullstack |
| commit | 1e88da3c6709c2290831f8a4657b9cb012bd72c3 |
| licence | MIT |
| why | Full-stack Litestar reference app with PostgreSQL-backed litestar-queues worker, litestar-security (sessions, MFA, passkeys, GitHub OAuth, API keys), litestar-mcp, AsyncAPI live events, Vite/React/TanStack Router SPA, and React Email templates. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 65 |
| flows | 24 |
| flow steps | 149 |
| modules | 3 |
| entry points | 220 |
| routes joined to callers | 55 |
| external calls | 17 |
| stores | 34 |
| declared commands | 67 |
| proposed commands | 3 |
| environment variables | 95 |
| of which secret | 12 |
| logins | 6 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Litestar Fullstack | altro |  |  |  | Full-stack Litestar reference application combining a Python ASGI API, PostgreSQL-backed background queue worker, MCP server, React/TanStack Router SPA, and React Email templates. | src, tools, docs, .github, manage.py, Makefile, pyproject.toml | `[{"at": "README.md:9", "has": "Litestar"}, {"at": "pyproject.toml:36", "has": "name = \"app\""}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Litestar Fullstack | Browser | Single-page React 19 application built with Vite, TanStack Router, TanStack Query, Tailwind CSS, and a Hey API OpenAPI client. | src/js/web | `[{"at": "src/js/web/package.json:2", "has": "\"litestar-fullstack-spa\""}, {"at": "src/js/web/vite.config.ts:15", "has": "litestar("}]` |  |  |  |  |  |  |
| Backend server | servizio o API |  | Litestar Fullstack |  | Litestar ASGI application running on Granian with autowired domain controllers, first-party security, queues, AsyncAPI, Vite SPA hosting, and MCP endpoints. | src/py/app/server, src/py/app/config.py, src/py/app/lib, src/py/app/utils, src/py/app/domain, src/py/app/__main__.py, src/py/app/__init__.py, src/py/app/__metadata__.py, manage.py | `[{"at": "src/py/app/server/asgi.py:9", "has": "def create_app()"}, {"at": "src/py/app/server/plugins.py:34", "has": "def build_plugins"}]` |  |  |  |  |  |  |
| Queue worker | coda |  | Litestar Fullstack |  | PostgreSQL-backed litestar-queues worker consuming default, emails, reports, and maintenance queues either embedded in ASGI lifespan or via standalone app queues run. | src/py/app/domain/accounts/jobs, src/py/app/domain/system/jobs, tools/deploy/docker/Dockerfile.worker | `[{"at": "src/py/app/lib/settings.py:174", "has": "QUEUES_NAMES"}, {"at": "tools/deploy/docker/Dockerfile.worker:149", "has": "\"app\", \"queues\", \"run\""}]` |  |  |  |  |  |  |
| Database | database |  | Litestar Fullstack | Postgres | SQLAlchemy 2 and Advanced Alchemy data layer with Alembic migrations, role fixtures, and 25 PostgreSQL tables for accounts, security, teams, audit logs, and queues. | src/py/app/db | `[{"at": "src/py/app/db/migrations/env.py:10", "has": "from app.db import models"}, {"at": "src/py/app/lib/settings.py:147", "has": "SQLAlchemyAsyncConfig("}]` |  |  |  |  |  |  |
| Email templates | funzionalità |  | Litestar Fullstack |  | React Email TypeScript templates compiled by Bun into static HTML files bundled into the backend package. | src/js/templates | `[{"at": "src/js/templates/package.json:2", "has": "@litestar-spa/email-templates"}, {"at": "src/js/templates/build-emails.ts:17", "has": "static/email"}]` |  |  |  |  |  |  |
| CLI | altro |  | Litestar Fullstack |  | Litestar and Click command-line interface exposing server, queue worker, database migration, user/role management, asset/typegen, security, and MCP commands. | src/py/app/cli, src/py/app/__main__.py, manage.py | `[{"at": "pyproject.toml:48", "has": "app = \"app.__main__:run_cli\""}, {"at": "src/py/app/cli/commands.py:28", "has": "name=\"users\""}]` |  |  |  |  |  |  |
| Deployment & tooling | altro |  | Litestar Fullstack |  | Build orchestration, Sphinx documentation, CI/CD workflows, Docker images and Compose stacks, Kubernetes manifest generator, and Railway deployment scripts. | tools, Makefile, docs, .github | `[{"at": "Makefile:249", "has": "build-wheel:"}, {"at": ".github/workflows/ci.yaml:1", "has": "name: Tests and Linting"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Litestar Fullstack |  | Backend pytest unit and PostgreSQL/RustFS integration suites alongside frontend Vitest component and route tests. | src/py/tests, src/js/web/tests | `[{"at": "pyproject.toml:212", "has": "testpaths = [\"src/py/tests\"]"}, {"at": "src/js/web/vitest.config.ts:13", "has": "tests/**/*.{test,spec}.{ts,tsx}"}]` |  |  |  |  |  |  |
| Public pages | schermata |  | Web app | Browser | Unauthenticated landing, about, privacy, and terms screens rendered inside the public layout. | src/js/web/src/routes/index.tsx, src/js/web/src/routes/_public.tsx, src/js/web/src/routes/_public/landing.tsx, src/js/web/src/routes/_public/about.tsx, src/js/web/src/routes/_public/privacy.tsx, src/js/web/src/routes/_public/terms.tsx, src/js/web/src/components/landing/landing-page.tsx, src/js/web/src/layouts/public-layout.tsx, src/js/web/index.html | `[{"at": "src/js/web/src/routes/_public/landing.tsx:1", "has": "createFileRoute"}, {"at": "src/js/web/index.html:10", "has": "Litestar App"}]` | GET /, GET /landing, GET /about, GET /privacy, GET /terms |  |  |  |  |  |
| Sign-in and registration screens | schermata |  | Web app | Browser | Authentication screens for password login, passkey login, GitHub OAuth sign-in and callback, MFA verification, sign-up, email verification, and password recovery. | src/js/web/src/routes/_public/login.tsx, src/js/web/src/routes/_public/signup.tsx, src/js/web/src/routes/_public/mfa-challenge.tsx, src/js/web/src/routes/_public/forgot-password.tsx, src/js/web/src/routes/_public/reset-password.tsx, src/js/web/src/routes/_public/verify-email.tsx, src/js/web/src/routes/_public/auth/github/callback.tsx, src/js/web/src/components/auth | `[{"at": "src/js/web/src/routes/_public/login.tsx:5", "has": "/_public/login"}, {"at": "src/js/web/src/routes/_public/mfa-challenge.tsx:1", "has": "useMutation"}]` | GET /login, GET /signup, GET /mfa-challenge, GET /forgot-password, GET /reset-password, GET /verify-email, GET /auth/github/callback |  |  |  |  |  |
| Workspace home | schermata |  | Web app | Browser | Authenticated workspace shell and home dashboard listing the user's teams. | src/js/web/src/routes/_app.tsx, src/js/web/src/routes/_app/home.tsx, src/js/web/src/layouts/app-layout.tsx, src/js/web/src/components/app-sidebar.tsx, src/js/web/src/components/team-switcher.tsx | `[{"at": "src/js/web/src/routes/_app.tsx:5", "has": "createFileRoute(\"/_app\")"}, {"at": "src/js/web/src/routes/_app/home.tsx:8", "has": "listTeamsOptions"}]` | GET /home |  |  |  |  |  |
| Teams screens | schermata |  | Web app | Browser | Team listing, creation with tags, team detail with member removal and invitation sending, and invitation accept/reject screens. | src/js/web/src/routes/_app/teams.tsx, src/js/web/src/routes/_app/teams/index.tsx, src/js/web/src/routes/_app/teams/new.tsx, src/js/web/src/routes/_app/teams/$teamId.tsx, src/js/web/src/routes/_app/teams/$teamId/index.tsx, src/js/web/src/routes/_app/teams/$teamId/invitations/$invitationId/accept.tsx, src/js/web/src/components/teams | `[{"at": "src/js/web/src/routes/_app/teams/$teamId/index.tsx:22", "has": "/_app/teams/$teamId/"}, {"at": "src/js/web/src/components/teams/create-team-form.tsx:27", "has": "createTeamMutation"}]` | GET /teams, GET /teams/new, GET /teams/$teamId, GET /teams/$teamId/invitations/$invitationId/accept |  |  |  |  |  |
| Profile and security settings | schermata |  | Web app | Browser | Account profile picture upload, connected OAuth accounts, TOTP MFA setup/removal, WebAuthn passkey management, and personal API key management screens. | src/js/web/src/routes/_app/profile/index.tsx, src/js/web/src/routes/_app/settings/security.tsx, src/js/web/src/routes/_app/settings/api-keys.tsx, src/js/web/src/components/profile, src/js/web/src/components/mfa, src/js/web/src/components/settings, src/js/web/src/components/user-avatar.tsx | `[{"at": "src/js/web/src/routes/_app/profile/index.tsx:23", "has": "/_app/profile/"}, {"at": "src/js/web/src/components/settings/api-keys-section.tsx:16", "has": "listApiKeysOptions"}]` | GET /profile, GET /settings/security, GET /settings/api-keys |  |  |  |  |  |
| Admin console screens | schermata |  | Web app | Browser | Superuser administration console for dashboard statistics, user and team editing, audit log filtering, and live queue task monitoring and cancellation. | src/js/web/src/routes/_app/admin.tsx, src/js/web/src/routes/_app/admin/index.tsx, src/js/web/src/routes/_app/admin/users/index.tsx, src/js/web/src/routes/_app/admin/users/$userId.tsx, src/js/web/src/routes/_app/admin/teams/index.tsx, src/js/web/src/routes/_app/admin/teams/$teamId.tsx, src/js/web/src/routes/_app/admin/audit.tsx, src/js/web/src/routes/_app/admin/queues.tsx, src/js/web/src/components/admin, src/js/web/src/components/queues/queue-activity-monitor.tsx | `[{"at": "src/js/web/src/routes/_app/admin.tsx:4", "has": "/_app/admin"}, {"at": "src/js/web/src/routes/_app/admin/queues.tsx:20", "has": "/_app/admin/queues"}]` | GET /admin, GET /admin/users, GET /admin/users/$userId, GET /admin/teams, GET /admin/teams/$teamId, GET /admin/audit, GET /admin/queues |  |  |  |  |  |
| SPA API client and auth store | funzionalità |  | Web app |  | Generated OpenAPI client setup with CSRF header injection, 401/403 interceptors, WebAuthn ceremony helper, and Zustand authentication state store. | src/js/web/src/lib/api-client.ts, src/js/web/src/lib/auth.ts, src/js/web/src/lib/api, src/js/web/src/main.tsx | `[{"at": "src/js/web/src/lib/api-client.ts:89", "has": "configureApiClient"}, {"at": "src/js/web/src/lib/auth.ts:54", "has": "useAuthStore"}]` |  |  |  |  |  |  |
| Browser storage | entità |  | Web app | Browser | Client-side state kept in browser cookies (session, binding, XSRF-TOKEN), localStorage (auth-storage, theme), and sessionStorage (github_auth_redirect). | src/js/web/src/lib/auth.ts::useAuthStore, src/js/web/src/lib/theme-context.tsx::ThemeProvider, store:browser/auth-storage, store:browser/theme, store:browser/github_auth_redirect, store:cookies/app-session, store:cookies/XSRF-TOKEN | `[{"at": "src/js/web/src/lib/auth.ts:225", "has": "\"auth-storage\""}, {"at": "src/js/web/src/lib/theme-context.tsx:19", "has": "localStorage.getItem(\"theme\")"}]` |  |  |  |  |  |  |
| Authentication and security layer | autenticazione |  | Backend server |  | Declarative litestar-security layer handling local sessions, CSRF, Argon2 password policy, TOTP MFA, WebAuthn passkeys, GitHub OAuth, API key auth, step-up verification, role resolution, rate limiting, and audit event recording. | src/py/app/domain/accounts/security, src/py/app/lib/secrets.py | `[{"at": "src/py/app/domain/accounts/security/_config.py:197", "has": "def build_security_config"}, {"at": "src/py/app/domain/accounts/security/_authorization.py:50", "has": "class RoleResolver"}]` | POST /api/access/register, POST /api/access/login, POST /api/access/login/mfa, POST /api/access/logout, POST /api/access/verification, POST /api/access/verification/confirm, POST /api/access/password/recovery, POST /api/access/password/reset, POST /api/access/step-up/{action}, POST /api/access/mfa/totp/enroll, POST /api/access/mfa/totp/verify, POST /api/access/mfa/totp/{method_id}/remove, POST /api/access/mfa/recovery-codes/replace, GET /api/access/passkeys, POST /api/access/passkeys/registration/options, POST /api/access/passkeys/registration/verify, POST /api/access/passkeys/authentication/options, POST /api/access/passkeys/authentication/verify, POST /api/access/passkeys/{credential_id}/remove, GET /api/auth/oauth/github/login, GET /api/auth/oauth/github/callback, POST /api/auth/oauth/github/link |  |  |  |  |  |
| Profile and API key routes | servizio o API |  | Backend server |  | Self-service API endpoints for user profile inspection and updates, password rotation, account deletion, profile picture storage, and personal API key minting/rotation/revocation. | src/py/app/domain/accounts/controllers/_profile.py, src/py/app/domain/accounts/controllers/_api_key.py, src/py/app/domain/accounts/services | `[{"at": "src/py/app/domain/accounts/controllers/_profile.py:33", "has": "class ProfileController"}, {"at": "src/py/app/domain/accounts/controllers/_api_key.py:22", "has": "class ApiKeyController"}]` | GET /api/me, PATCH /api/me, PATCH /api/me/password, DELETE /api/me, POST /api/me/avatar, GET /api/me/avatar, DELETE /api/me/avatar, GET /api/me/api-keys, POST /api/me/api-keys, POST /api/me/api-keys/{key_id}/rotate, DELETE /api/me/api-keys/{key_id} |  |  |  |  |  |
| Teams and tags routes | servizio o API |  | Backend server |  | REST API controllers and services for workspace teams, role-guarded memberships, durable email-backed invitations, and tag catalog entries. | src/py/app/domain/teams, src/py/app/domain/tags | `[{"at": "src/py/app/domain/teams/controllers/_team.py:20", "has": "class TeamController"}, {"at": "src/py/app/domain/tags/controllers/_tag.py:56", "has": "class TagController"}]` | GET /api/teams, POST /api/teams, GET /api/teams/{team_id}, PATCH /api/teams/{team_id}, DELETE /api/teams/{team_id}, POST /api/teams/{team_id}/members, DELETE /api/teams/{team_id}/members, PATCH /api/teams/{team_id}/members/{user_id}, POST /api/teams/{team_id}/invitations, GET /api/teams/{team_id}/invitations, DELETE /api/teams/{team_id}/invitations/{invitation_id}, POST /api/teams/{team_id}/invitations/{invitation_id}/accept, POST /api/teams/{team_id}/invitations/{invitation_id}/reject, GET /api/tags, GET /api/tags/{tag_id}, POST /api/tags, PATCH /api/tags/{tag_id}, DELETE /api/tags/{tag_id} |  |  |  |  |  |
| Admin and role routes | servizio o API |  | Backend server |  | Superuser-guarded API routes for dashboard metrics, user and team administration, RBAC role management, audit log inspection, and queue task inspection/cancellation. | src/py/app/domain/admin, src/py/app/domain/accounts/controllers/_user.py, src/py/app/domain/accounts/controllers/_role.py | `[{"at": "src/py/app/domain/admin/controllers/_dashboard.py:17", "has": "class DashboardController"}, {"at": "src/py/app/domain/accounts/controllers/_role.py:28", "has": "class RoleController"}]` | GET /api/admin/dashboard/stats, GET /api/admin/dashboard/activity, GET /api/admin/users/, GET /api/admin/users/{user_id}, PATCH /api/admin/users/{user_id}, DELETE /api/admin/users/{user_id}, GET /api/admin/teams/, GET /api/admin/teams/{team_id}, PATCH /api/admin/teams/{team_id}, DELETE /api/admin/teams/{team_id}, GET /api/admin/audit/, GET /api/admin/audit/{log_id}, GET /api/admin/audit/user/{user_id}, GET /api/admin/audit/target/{target_type}/{target_id}, GET /api/admin/queues/tasks, POST /api/admin/queues/tasks/{task_id}/cancel, GET /api/users, GET /api/users/{user_id}, POST /api/users, PATCH /api/users/{user_id}, DELETE /api/users/{user_id}, GET /api/roles, GET /api/roles/{role_id}, POST /api/roles, PATCH /api/roles/{role_id}, DELETE /api/roles/{role_id}, POST /api/roles/{role_slug}/assign, POST /api/roles/{role_slug}/revoke |  |  |  |  |  |
| System, queue, and MCP endpoints | servizio o API |  | Backend server |  | Health check, public auth capability config, user-scoped queue task endpoints, SSE/WebSocket queue event stream, AsyncAPI schema, and API-key-protected MCP JSON-RPC server. | src/py/app/domain/system/controllers, src/py/app/server/core.py, src/py/app/server/plugins.py, src/py/app/config.py | `[{"at": "src/py/app/domain/system/controllers/_system.py:22", "has": "class SystemController"}, {"at": "src/py/app/config.py:79", "has": "mcp = _settings.mcp.get_config"}]` | GET /health, GET /api/config/auth, GET /api/queues/tasks, POST /api/queues/reports/team-summary/{team_id}, GET /api/queues/events, POST /mcp, GET /asyncapi/asyncapi.json |  |  |  |  |  |
| Email delivery service | funzionalità |  | Backend server |  | Loads compiled HTML templates, interpolates escaped placeholders, and sends multipart emails via litestar-email (console, SMTP, or Resend). | src/py/app/lib/email | `[{"at": "src/py/app/lib/email/service.py:43", "has": "class AppEmailService"}, {"at": "src/py/app/lib/email/service.py:98", "has": "self._mailer.send_message"}]` |  |  |  |  |  |  |
| Object storage adapter | funzionalità |  | Backend server |  | Registers the obstore S3Store backend under the uploads key when S3 environment settings are configured. | src/py/app/lib/storage.py | `[{"at": "src/py/app/lib/storage.py:26", "has": "def build_s3_store"}, {"at": "src/py/app/lib/storage.py:51", "has": "def register_storage_backend"}]` |  |  |  |  |  |  |
| Compiled email HTML files | filesystem |  | Backend server |  | Compiled HTML email templates written by build-emails.ts to src/py/app/server/static/email/ and read at runtime by AppEmailService. | src/py/app/lib/email/service.py::AppEmailService._load_template, store:files/static-email-html | `[{"at": "src/py/app/lib/email/service.py:52", "has": "\"server\" / \"static\" / \"email\""}, {"at": "src/js/templates/build-emails.ts:17", "has": "../../py/app/server/static/email"}]` |  |  |  |  |  |  |
| Environment file | filesystem |  | Backend server |  | Optional .env configuration file loaded at process start by Settings.from_env via python-dotenv; only example templates and test/docker env files are tracked. | .env.local.example | `[{"at": "src/py/app/lib/settings.py:730", "has": "load_dotenv(env_file"}, {"at": ".env.local.example:1", "has": "# App Configuration"}]` |  |  |  |  |  |  |
| Email delivery jobs | coda |  | Queue worker |  | Five queued email dispatch tasks (verification, password reset, reset confirmation, welcome, team invitation) on the emails queue with exponential retry backoff. | src/py/app/domain/accounts/jobs/_email.py | `[{"at": "src/py/app/domain/accounts/jobs/_email.py:24", "has": "\"email.send_verification\""}, {"at": "src/py/app/domain/accounts/jobs/_email.py:145", "has": "\"email.send_team_invitation\""}]` |  |  |  |  |  |  |
| Team summary report job | coda |  | Queue worker |  | Queued background task on the reports queue computing team member and tag counts while emitting live progress events. | src/py/app/domain/system/jobs/_report.py | `[{"at": "src/py/app/domain/system/jobs/_report.py:68", "has": "\"reports.export_team_summary\""}]` |  |  |  |  |  |  |
| OAuth token refresh job | lavoro a orario |  | Queue worker |  | Scheduled maintenance task running every 15 minutes to refresh expiring encrypted GitHub OAuth access tokens via httpx. | src/py/app/domain/accounts/jobs/_oauth_refresh.py | `[{"at": "src/py/app/domain/accounts/jobs/_oauth_refresh.py:94", "has": "cron=\"*/15 * * * *\""}]` |  |  |  |  |  |  |
| Auth cleanup and canary jobs | lavoro a orario |  | Queue worker |  | Scheduled maintenance tasks pruning expired tokens, challenges, sessions, and AppStore records hourly and emitting a 5-minute scheduler canary heartbeat. | src/py/app/domain/system/jobs/_maintenance.py | `[{"at": "src/py/app/domain/system/jobs/_maintenance.py:46", "has": "cron=\"0 * * * *\""}, {"at": "src/py/app/domain/system/jobs/_maintenance.py:65", "has": "cron=\"*/5 * * * *\""}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | User accounts, avatar FileObject references, RBAC roles, role assignments, and linked OAuth account records. | src/py/app/db/models/_user.py, src/py/app/db/models/_role.py, src/py/app/db/models/_user_role.py, src/py/app/db/models/_oauth_account.py, store:postgres/user_account, store:postgres/role, store:postgres/user_account_role, store:postgres/user_account_oauth | `[{"at": "src/py/app/db/models/_user.py:24", "has": "class User"}, {"at": "src/py/app/db/models/_oauth_account.py:17", "has": "class UserOAuthAccount"}]` |  |  |  |  |  |  |
| Security credentials and sessions | entità |  | Database | Database | PostgreSQL-backed server-side sessions, rate-limit store, verification/reset purpose tokens, TOTP factors and recovery codes, WebAuthn passkeys, step-up grants, OAuth transactions, and hashed API keys. | src/py/app/db/models/_security.py, store:postgres/app_store, store:postgres/auth_session, store:postgres/auth_purpose_token, store:postgres/auth_mfa_factor, store:postgres/auth_mfa_recovery_code, store:postgres/auth_mfa_login_challenge, store:postgres/auth_step_up_grant, store:postgres/auth_passkey, store:postgres/auth_passkey_challenge, store:postgres/auth_oauth_transaction, store:postgres/auth_api_key | `[{"at": "src/py/app/db/models/_security.py:21", "has": "class AppStore"}, {"at": "src/py/app/db/models/_security.py:252", "has": "class APIKey"}]` |  |  |  |  |  |  |
| Team | entità |  | Database | Database | Workspace teams, team memberships and owner/admin/member roles, pending invitations, and tag catalog associations. | src/py/app/db/models/_team.py, src/py/app/db/models/_team_member.py, src/py/app/db/models/_team_invitation.py, src/py/app/db/models/_tag.py, src/py/app/db/models/_team_tag.py, store:postgres/team, store:postgres/team_member, store:postgres/team_invitation, store:postgres/tag, store:postgres/team_tag | `[{"at": "src/py/app/db/models/_team.py:19", "has": "class Team"}, {"at": "src/py/app/db/models/_team_invitation.py:18", "has": "class TeamInvitation"}]` |  |  |  |  |  |  |
| Audit log | entità |  | Database | Database | Immutable security, administrative, and MCP tool-call audit log entries with sensitive fields redacted. | src/py/app/db/models/_audit_log.py, store:postgres/audit_log | `[{"at": "src/py/app/db/models/_audit_log.py:17", "has": "class AuditLog"}]` |  |  |  |  |  |  |
| Queue tables | entità |  | Database | Database | PostgreSQL tables backing litestar-queues task state, event history, maintenance leases, and task reservations. | src/py/app/db/models/_queues.py, store:postgres/queue_task, store:postgres/queue_task_event_history, store:postgres/queue_maintenance, store:postgres/queue_task_reservation | `[{"at": "src/py/app/db/models/_queues.py:12", "has": "QueueTaskModel as QueueTask"}]` |  |  |  |  |  |  |
| CI and documentation workflows | altro |  | Deployment & tooling | Github Actions | GitHub Actions workflows running Python/frontend validation, OpenAPI/AsyncAPI typegen, wheel verification, pytest matrix, CodeQL, PR title linting, and Sphinx docs deployment. | .github/workflows/ci.yaml, .github/workflows/docs.yaml, .github/workflows/pr-title.yaml, tools/build_docs.py, docs | `[{"at": ".github/workflows/ci.yaml:22", "has": "validate:"}, {"at": ".github/workflows/docs.yaml:1", "has": "Documentation Building"}]` |  |  |  |  |  |  |
| Docker and container setup | altro |  | Deployment & tooling |  | Multi-stage Dockerfiles (standard, dev, distroless, worker) and Docker Compose definitions for local infrastructure and full-stack container runs. | tools/deploy/docker | `[{"at": "tools/deploy/docker/docker-compose.yml:1", "has": "services:"}, {"at": "tools/deploy/docker/Dockerfile.distroless:145", "has": "\"app\", \"run\""}]` |  |  |  |  |  |  |
| Kubernetes manifests | altro |  | Deployment & tooling | Kubernetes | Jinja2 Kubernetes templates and deploy.py script for API, worker, Nginx SPA, PostgreSQL StatefulSet, HPA, Ingress, ConfigMap, and Secrets. | tools/deploy/k8s | `[{"at": "tools/deploy/k8s/deploy.py:42", "has": "KUBECTL_CMD = \"kubectl\""}, {"at": "tools/deploy/k8s/templates/api-deployment.yaml.j2:4", "has": "name: api"}]` |  |  |  |  |  |  |
| Railway deployment scripts | altro |  | Deployment & tooling | Railway | Shell scripts and environment template provisioning Railway PostgreSQL, app, optional worker, and environment variables. | tools/deploy/railway | `[{"at": "tools/deploy/railway/deploy.sh:87", "has": "Dockerfile.distroless"}, {"at": "tools/deploy/railway/env-setup.sh:56", "has": "railway variable set"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | An unauthenticated person browsing public pages, registering an account, verifying email, or signing in. |  | `[{"at": "src/js/web/src/components/auth/user-login-form.tsx:95", "has": "Sign In"}]` |  | src/js/web/src/routes/_public/login.tsx:5, src/js/web/src/components/auth/user-signup-form.tsx:81 |  |  |  |  |
| Signed-in user | attore | external |  |  | An authenticated application user managing profile, avatar, MFA, passkeys, API keys, teams, and team reports. |  | `[{"at": "src/js/web/src/routes/_app/profile/index.tsx:51", "has": "Profile settings"}]` |  | src/js/web/src/routes/_app.tsx:8, src/js/web/src/routes/_app/profile/index.tsx:51 |  |  |  |  |
| Team admin | attore | external |  |  | A team owner or admin inviting members, removing members, and updating team settings. |  | `[{"at": "src/py/app/domain/teams/controllers/_team_invitation.py:45", "has": "requires_team_role(\"admin\")"}]` |  | src/py/app/domain/teams/controllers/_team_invitation.py:45, src/py/app/domain/teams/controllers/_team_member.py:26 |  |  |  |  |
| Superuser | attore | external |  |  | An administrator with the superuser role operating the admin console, RBAC roles, audit logs, and queue tasks. |  | `[{"at": "src/py/app/domain/admin/controllers/_dashboard.py:23", "has": "requires_role(\"superuser\")"}]` |  | src/js/web/src/routes/_app/admin.tsx:6, src/py/app/domain/admin/controllers/_dashboard.py:23 |  |  |  |  |
| MCP client | attore | external |  |  | An external AI or automation client calling /mcp JSON-RPC resources and tools with a personal API key. |  | `[{"at": "src/py/app/lib/settings.py:372", "has": "MCP_BASE_PATH"}]` |  | src/py/app/config.py:79, src/py/tests/integration/mcp/test_mcp_jsonrpc.py:45 |  |  |  |  |
| Developer | attore | external |  |  | A developer or operator installing dependencies, running tests, generating types, building wheels, and deploying containers. |  | `[{"at": "Makefile:182", "has": "test:"}]` |  | Makefile:51, README.md:57 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser executing the React SPA, WebAuthn passkey ceremonies, SSE/WebSocket queue streams, and cookie/localStorage state. |  | `[{"at": "src/js/web/index.html:6", "has": "width=device-width"}]` |  | src/js/web/index.html:6, src/js/web/src/lib/auth.ts:1 |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL 17 database hosting all application tables, server-side sessions, rate-limit keys, and litestar-queues jobs. |  | `[{"at": "tools/deploy/docker/docker-compose.yml:3", "has": "image: postgres:17"}]` |  | src/py/app/lib/settings.py:96, tools/deploy/docker/docker-compose.yml:3 | postgresql | provider | primary relational database, session store, and queue backend | asyncpg SQLAlchemy connection and LISTEN/NOTIFY |
| GitHub OAuth | autenticazione | external |  |  | GitHub OAuth2 identity provider for sign-in, account linking, and scheduled access-token refresh. |  | `[{"at": "src/py/app/domain/accounts/security/_config.py:405", "has": "GitHubOAuthProvider("}, {"at": "src/py/app/domain/accounts/jobs/_oauth_refresh.py:37", "has": "https://github.com/login/oauth/access_token"}]` |  | src/py/app/domain/accounts/security/_config.py:405, src/py/app/domain/accounts/jobs/_oauth_refresh.py:37 | github.oauth | provider | optional third-party sign-in and OAuth token issuer | browser OAuth2 redirect flow and token refresh HTTP calls |
| Resend | servizio o API | external |  |  | Optional Resend email delivery API used when EMAIL_BACKEND=resend. |  | `[{"at": "src/py/app/lib/settings.py:531", "has": "ResendConfig("}]` |  | src/py/app/lib/settings.py:531, tools/deploy/railway/.env.railway.example:33 | resend | provider | transactional email API backend | HTTPS API calls via litestar-email ResendConfig |
| SMTP mail server | servizio o API | external |  |  | Configurable SMTP relay (or local Mailpit in development) used when EMAIL_BACKEND=smtp. |  | `[{"at": "src/py/app/lib/settings.py:521", "has": "SMTPConfig("}]` |  | src/py/app/lib/settings.py:521, .env.local.example:39 |  | provider | outgoing transactional email server | SMTP protocol via litestar-email SMTPConfig |
| Mailpit | servizio o API | external |  |  | Mailpit container catching outgoing SMTP emails during local development. |  | `[{"at": "tools/deploy/docker/docker-compose.yml:28", "has": "axllent/mailpit:latest"}]` |  | tools/deploy/docker/docker-compose.yml:28, tools/deploy/docker/docker-compose.infra.yml:28 | mailpit | provider | local development SMTP catcher and web inbox | SMTP on port 11025 and web UI on port 18025 in Docker Compose |
| AWS S3 compatible object storage | database | external |  |  | S3-compatible object storage bucket storing uploaded profile picture binaries under avatars/{user_id}/. |  | `[{"at": "src/py/app/lib/storage.py:40", "has": "return S3Store("}]` |  | src/py/app/lib/storage.py:40, src/py/app/lib/settings.py:553 | aws.s3 | provider | object storage for user profile avatars | S3 HTTP API via obstore S3Store |
| RustFS | database | external |  |  | RustFS container providing the local S3 endpoint and uploads bucket for avatar uploads in development and integration tests. |  | `[{"at": "tools/deploy/docker/docker-compose.infra.yml:48", "has": "rustfs/rustfs:1.0.4"}]` |  | tools/deploy/docker/docker-compose.infra.yml:48, src/py/tests/conftest.py:123 |  | provider | local S3-compatible object storage container for development and integration tests | S3 API on port 19000 and console on port 19001 in Docker Compose and pytest-databases |
| Google Fonts | servizio o API | external |  |  | fonts.googleapis.com and fonts.gstatic.com serving the Inter and Syne web fonts to the SPA. |  | `[{"at": "src/js/web/index.html:9", "has": "fonts.googleapis.com"}]` |  | src/js/web/index.html:9 |  | provider | web font stylesheet and font asset host | stylesheet link loaded by the browser from index.html |
| Github Actions | servizio o API | external |  |  | Runs validation, frontend/wheel builds, Python 3.12-3.15 test matrix, CodeQL, PR title checks, and docs publishing. |  | `[{"at": ".github/workflows/ci.yaml:23", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yaml, .github/workflows/docs.yaml, .github/workflows/pr-title.yaml | github.actions | provider | CI/CD workflow runner | workflow YAML files triggered on push, pull request, and release |
| Github Pages | servizio o API | external |  |  | Hosts the built Sphinx documentation published to the gh-pages branch. |  | `[{"at": ".github/workflows/docs.yaml:51", "has": "github-pages-deploy-action"}]` |  | .github/workflows/docs.yaml:51 | github.pages | provider | static documentation hosting | branch deployment via github-pages-deploy-action |
| GitHub CodeQL | servizio o API | external |  |  | Scans Python source code for security issues after tests pass in CI. |  | `[{"at": ".github/workflows/ci.yaml:220", "has": "github/codeql-action/init"}]` |  | .github/workflows/ci.yaml:220 | github.codeql | provider | static security analysis | GitHub Actions codeql-action on Python sources |
| Dependabot | servizio o API | external |  |  | Proposes weekly grouped updates for uv, Bun, Docker, and GitHub Actions dependencies. |  | `[{"at": ".github/dependabot.yaml:12", "has": "package-ecosystem: uv"}]` |  | .github/dependabot.yaml | dependabot | provider | automated dependency updates | repository configuration read weekly by GitHub Dependabot |
| SonarCloud | servizio o API | external |  |  | External static quality analysis configured via .sonarcloud.properties. |  | `[{"at": ".sonarcloud.properties:2", "has": "sonar.python.version"}]` |  | .sonarcloud.properties, README.md:13 | sonarcloud | provider | code quality and security analysis | project properties file and quality badges |
| Docker Hub | altro | external |  |  | Registry supplying python, oven/bun, postgres, axllent/mailpit, rustfs/rustfs, curlimages/curl, and nginx images. |  | `[{"at": "tools/deploy/docker/Dockerfile:24", "has": "oven/bun:1.4.5"}]` |  | tools/deploy/docker/Dockerfile:7, tools/deploy/docker/docker-compose.yml:3 | docker-hub | provider | container base image registry | image pull during Docker builds and Compose startup |
| GitHub Container Registry | altro | external |  |  | ghcr.io registry supplying the pinned uv binary image during Docker builds. |  | `[{"at": "tools/deploy/docker/Dockerfile:23", "has": "ghcr.io/astral-sh/uv:0.13.8"}]` |  | tools/deploy/docker/Dockerfile:23 |  | provider | container image registry for uv binary | Docker multi-stage COPY from ghcr.io/astral-sh/uv |
| Google Container Registry | altro | external |  |  | gcr.io registry supplying the nonroot Debian distroless base image for production API and worker containers. |  | `[{"at": "tools/deploy/docker/Dockerfile.distroless:8", "has": "gcr.io/distroless/cc-debian12:nonroot"}]` |  | tools/deploy/docker/Dockerfile.distroless:8, tools/deploy/docker/Dockerfile.worker:21 | google-container-registry | provider | distroless runtime base image registry | Docker FROM pull of gcr.io/distroless/cc-debian12:nonroot |
| Kubernetes | servizio o API | external |  |  | Target Kubernetes cluster hosting API, worker, Nginx web pods, PostgreSQL StatefulSet, HPA, and Ingress. |  | `[{"at": "tools/deploy/k8s/templates/api-deployment.yaml.j2:1", "has": "apiVersion: apps/v1"}]` |  | tools/deploy/k8s/deploy.py:42 | kubernetes | provider | container orchestration platform | kubectl apply of rendered Jinja2 manifests |
| Nginx | gateway | external |  |  | Optional Nginx frontend pod configured in Kubernetes templates to serve compiled SPA assets. |  | `[{"at": "tools/deploy/k8s/templates/web-deployment.yaml.j2:26", "has": "nginx:1.25-alpine"}]` |  | tools/deploy/k8s/templates/web-deployment.yaml.j2:26, tools/deploy/k8s/templates/nginx-config.yaml.j2:37 | nginx | provider | static SPA web server in Kubernetes deployment | nginx:1.25-alpine container serving /index.html and /healthz |
| Railway | servizio o API | external |  |  | Managed PaaS platform hosting PostgreSQL, the distroless web container, and optional dedicated worker container. |  | `[{"at": "tools/deploy/railway/deploy.sh:80", "has": "railway add --database postgres"}]` |  | tools/deploy/railway/deploy.sh:60, tools/deploy/railway/.env.railway.example:7 | railway | provider | cloud application hosting platform | Railway CLI provisioning and service deployment |

## 4. Flows

### Account registration and email verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration screens, SPA API client and auth store, Authentication and security layer, User, Security credentials and sessions, Queue tables, Audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Sign-up form submission on /signup |
| rotta | Sign-in and registration screens | Opening /verify-email with token query parameter |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | User account created and marked verified |
| state change | Queue tables | Verification email job queued |
| state change | Audit log | Security audit event persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration screens | sign-up form submission | attiva | src/js/web/src/components/auth/user-signup-form.tsx:81 | handleSignup |
| 2 | Sign-in and registration screens | SPA API client and auth store | registration payload | chiama | src/js/web/src/components/auth/user-signup-form.tsx:62 | registerMutation.mutateAsync |
| 3 | SPA API client and auth store | Authentication and security layer | POST /api/access/register with CSRF header | chiama | src/js/web/src/lib/api-client.ts:109 | request.headers.set |
| 4 | Authentication and security layer | User | new user account and default application-access role | scrive | src/py/app/domain/accounts/security/_account.py:65 | class AccountStore |
| 5 | Authentication and security layer | Security credentials and sessions | hashed email verification purpose token | scrive | src/py/app/domain/accounts/security/_config.py:249 | PurposeTokenCodec |
| 6 | Authentication and security layer | Queue tables | enqueued email.send_verification job | scrive | src/py/app/domain/accounts/security/_config.py:185 | await queues.enqueue |
| 7 | Authentication and security layer | Audit log | sanitized registration security event | scrive | src/py/app/domain/accounts/security/_audit.py:121 | db_session.add(audit_log) |
| 8 | Visitor | Sign-in and registration screens | verification link token on /verify-email | attiva | src/js/web/src/routes/_public/verify-email.tsx:13 | localVerificationConfirmMutation |
| 9 | Sign-in and registration screens | Authentication and security layer | POST /api/access/verification/confirm | chiama | src/js/web/src/routes/_public/verify-email.tsx:36 | localVerificationConfirmMutation |
| 10 | Security credentials and sessions | Authentication and security layer | verification purpose token state | legge | src/py/app/domain/accounts/security/_config.py:249 | PurposeTokenCodec |
| 11 | Authentication and security layer | User | verified account flag | scrive | src/py/app/domain/accounts/security/_account.py:301 | "is_verified": True |

### Password and MFA sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration screens, SPA API client and auth store, Authentication and security layer, Profile and API key routes, User, Security credentials and sessions, Audit log, Browser storage, Workspace home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Sign In submit button on /login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Security credentials and sessions | Server-side session persisted in PostgreSQL |
| state change | Browser storage | Session cookie and localStorage auth flag set |
| shown value | Workspace home | Authenticated workspace dashboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration screens | email and password credentials | attiva | src/js/web/src/components/auth/user-login-form.tsx:56 | handleLogin |
| 2 | Sign-in and registration screens | SPA API client and auth store | login action | chiama | src/js/web/src/components/auth/user-login-form.tsx:42 | await login( |
| 3 | SPA API client and auth store | Authentication and security layer | POST /api/access/login | chiama | src/js/web/src/lib/auth.ts:78 | localSessionLogin( |
| 4 | User | Authentication and security layer | account record, Argon2 password hash, roles, and MFA status | legge | src/py/app/domain/accounts/security/_account.py:92 | _find_account |
| 5 | Authentication and security layer | Security credentials and sessions | server-side session, binding record, or MFA challenge | scrive | src/py/app/domain/accounts/security/_config.py:138 | ServerSideSessionConfig |
| 6 | Authentication and security layer | Audit log | login security event | scrive | src/py/app/domain/accounts/security/_audit.py:121 | db_session.add(audit_log) |
| 7 | Sign-in and registration screens | Authentication and security layer | TOTP or recovery code via POST /api/access/login/mfa | chiama | src/js/web/src/routes/_public/mfa-challenge.tsx:13 | localSessionMfaLoginMutation |
| 8 | Security credentials and sessions | Authentication and security layer | pending MFA challenge and TOTP secret | legge | src/py/app/domain/accounts/security/_config.py:287 | MFAChallengeStore |
| 9 | SPA API client and auth store | Profile and API key routes | GET /api/me after session established | chiama | src/js/web/src/lib/auth.ts:106 | accountProfile() |
| 10 | User | Profile and API key routes | authenticated user profile | legge | src/py/app/domain/accounts/controllers/_profile.py:59 | users_service.get(current_user.id) |
| 11 | SPA API client and auth store | Browser storage | isAuthenticated flag in localStorage auth-storage | scrive | src/js/web/src/lib/auth.ts:108 | isAuthenticated: true |
| 12 | Sign-in and registration screens | Workspace home | navigation to /home or target redirect | chiama | src/js/web/src/components/auth/user-login-form.tsx:48 | navigate({ to: redirectTarget }) |

### Passkey sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration screens, SPA API client and auth store, Browser, Authentication and security layer, Security credentials and sessions, Browser storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Passkey sign-in button on /login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Security credentials and sessions | Passkey challenge consumed and session created |
| state change | Browser storage | Authenticated session cookie established |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration screens | click on passkey sign-in button | attiva | src/js/web/src/components/auth/passkey-signin-button.tsx:25 | loginWithPasskey() |
| 2 | Sign-in and registration screens | SPA API client and auth store | passkey login request | chiama | src/js/web/src/components/auth/passkey-signin-button.tsx:17 | state.loginWithPasskey |
| 3 | SPA API client and auth store | Authentication and security layer | POST /api/access/passkeys/authentication/options | chiama | src/js/web/src/lib/auth.ts:136 | passkeyAuthenticationOptions |
| 4 | Authentication and security layer | Security credentials and sessions | WebAuthn authentication challenge | scrive | src/py/app/domain/accounts/security/_config.py:306 | challenge_store=passkey_store |
| 5 | SPA API client and auth store | Browser | WebAuthn assertion ceremony via SimpleWebAuthn | chiama | src/js/web/src/lib/auth.ts:145 | startAuthentication( |
| 6 | SPA API client and auth store | Authentication and security layer | signed WebAuthn assertion via POST /api/access/passkeys/authentication/verify | chiama | src/js/web/src/lib/auth.ts:146 | passkeyAuthenticationVerify |
| 7 | Security credentials and sessions | Authentication and security layer | stored passkey public key and challenge | legge | src/py/app/domain/accounts/security/_passkey.py:34 | class PasskeyStore |
| 8 | Authentication and security layer | Browser storage | authenticated session cookie | scrive | src/js/web/src/lib/auth.ts:159 | get().checkAuth() |

### GitHub OAuth sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration screens, Browser storage, Authentication and security layer, Security credentials and sessions, GitHub OAuth, User, SPA API client and auth store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Continue with GitHub button on /login or /signup |
| rotta | Authentication and security layer | GET /api/auth/oauth/github/callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | User account provisioned or linked with encrypted OAuth tokens |
| state change | Security credentials and sessions | Session established and OAuth transaction consumed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration screens | click on GitHub sign-in button | attiva | src/js/web/src/components/auth/user-login-form.tsx:112 | GitHubSignInButton |
| 2 | Sign-in and registration screens | Browser storage | post-login redirect path in sessionStorage | scrive | src/js/web/src/components/auth/github-signin-button.tsx:30 | sessionStorage.setItem |
| 3 | Sign-in and registration screens | Authentication and security layer | browser redirect to GET /api/auth/oauth/github/login | chiama | src/js/web/src/components/auth/github-signin-button.tsx:18 | /api/auth/oauth/github/login |
| 4 | Authentication and security layer | Security credentials and sessions | encrypted OAuth state transaction | scrive | src/py/app/domain/accounts/security/_config.py:375 | OAuthTransactionStore |
| 5 | Authentication and security layer | GitHub OAuth | OAuth2 authorization redirect and code exchange | chiama | src/py/app/domain/accounts/security/_config.py:405 | GitHubOAuthProvider |
| 6 | GitHub OAuth | Authentication and security layer | callback redirect to /api/auth/oauth/github/callback with code and state | chiama | src/py/app/domain/accounts/security/_config.py:411 | /oauth/github/callback |
| 7 | Security credentials and sessions | Authentication and security layer | OAuth state transaction | legge | src/py/app/domain/accounts/security/_oauth.py:83 | class OAuthTransactionStore |
| 8 | Authentication and security layer | User | provisioned or linked user and encrypted GitHub OAuth tokens | scrive | src/py/app/domain/accounts/security/_config.py:388 | OAuthAccountStore |
| 9 | Authentication and security layer | Sign-in and registration screens | redirect to /auth/github/callback | chiama | src/py/app/domain/accounts/security/_config.py:98 | /auth/github/callback |
| 10 | Sign-in and registration screens | SPA API client and auth store | checkAuth session hydration | chiama | src/js/web/src/routes/_public/auth/github/callback.tsx:55 | await checkAuth() |
| 11 | Browser storage | Sign-in and registration screens | stored redirect destination | legge | src/js/web/src/routes/_public/auth/github/callback.tsx:62 | sessionStorage.getItem |

### Password recovery and reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration screens, Authentication and security layer, Security credentials and sessions, Queue tables, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Forgot password form and reset password form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Queue tables | Password reset email job enqueued |
| state change | User | Password hash replaced and existing sessions invalidated via security_epoch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration screens | account email on /forgot-password | attiva | src/js/web/src/routes/_public/forgot-password.tsx:15 | localPasswordRecoveryMutation |
| 2 | Sign-in and registration screens | Authentication and security layer | POST /api/access/password/recovery | chiama | src/js/web/src/routes/_public/forgot-password.tsx:39 | localPasswordRecoveryMutation |
| 3 | Authentication and security layer | Security credentials and sessions | password reset purpose token | scrive | src/py/app/domain/accounts/security/_config.py:249 | PurposeTokenCodec |
| 4 | Authentication and security layer | Queue tables | enqueued email.send_password_reset job | scrive | src/py/app/domain/accounts/security/_config.py:101 | email.send_password_reset |
| 5 | Visitor | Sign-in and registration screens | reset token and new password on /reset-password | attiva | src/js/web/src/routes/_public/reset-password.tsx:16 | localPasswordResetMutation |
| 6 | Sign-in and registration screens | Authentication and security layer | POST /api/access/password/reset | chiama | src/js/web/src/routes/_public/reset-password.tsx:65 | localPasswordResetMutation |
| 7 | Security credentials and sessions | Authentication and security layer | reset token verification state | legge | src/py/app/domain/accounts/security/_account.py:55 | _PASSWORD_RESET_REJECTIONS |
| 8 | Authentication and security layer | User | new Argon2 password hash and incremented security_epoch | scrive | src/py/app/domain/accounts/security/_account.py:148 | replace_password_and_bump_epoch |

### MFA and passkey enrollment with step-up

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Profile and security settings, Browser, Authentication and security layer, Security credentials and sessions, Audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and security settings | MFA and passkey controls on /profile and /settings/security |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Security credentials and sessions | MFA factor, recovery codes, or passkey credential stored or removed |
| state change | Audit log | Security audit event recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and security settings | password confirmation and MFA or passkey action | attiva | src/js/web/src/components/mfa/mfa-setup-dialog.tsx:10 | useStepUpGrant |
| 2 | Profile and security settings | Authentication and security layer | POST /api/access/step-up/{action} | chiama | src/js/web/src/lib/api/hooks/auth.ts:2 | securityStepUpMutation |
| 3 | Authentication and security layer | Security credentials and sessions | step-up grant record | scrive | src/py/app/domain/accounts/security/_config.py:213 | StepUpGrantStore |
| 4 | Profile and security settings | Authentication and security layer | TOTP enroll/verify/remove or recovery code replacement calls | chiama | src/js/web/src/components/mfa/mfa-setup-dialog.tsx:55 | mfaEnrollTotpMutation |
| 5 | Profile and security settings | Browser | WebAuthn passkey registration ceremony | chiama | src/js/web/src/components/settings/passkeys-section.tsx:56 | startRegistration( |
| 6 | Profile and security settings | Authentication and security layer | passkey registration/list/removal calls under /api/access/passkeys | chiama | src/js/web/src/components/settings/passkeys-section.tsx:27 | passkeyRegistrationVerifyMutation |
| 7 | Authentication and security layer | Security credentials and sessions | encrypted TOTP secret, hashed recovery codes, or WebAuthn passkey | scrive | src/py/app/domain/accounts/security/_mfa.py:64 | class MFAFactorStore |
| 8 | Authentication and security layer | Audit log | MFA or passkey security event | scrive | src/py/app/domain/accounts/security/_audit.py:121 | db_session.add(audit_log) |

### Personal API key lifecycle

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Profile and security settings, Profile and API key routes, Security credentials and sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and security settings | API key management controls on /settings/api-keys |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Security credentials and sessions | Personal API key minted, rotated, or revoked in auth_api_key |
| shown value | Profile and security settings | Reveal-once API key secret or updated key list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and security settings | create, rotate, or revoke API key action | attiva | src/js/web/src/components/settings/api-keys-section.tsx:17 | createApiKeyMutation |
| 2 | Profile and security settings | Profile and API key routes | GET/POST/DELETE /api/me/api-keys requests | chiama | src/js/web/src/components/settings/api-keys-section.tsx:16 | listApiKeysOptions |
| 3 | Security credentials and sessions | Profile and API key routes | user-owned API key metadata | legge | src/py/app/domain/accounts/controllers/_api_key.py:41 | store.list_for_user |
| 4 | Profile and API key routes | Security credentials and sessions | hashed API key secret, 24h rotation overlap, or revocation timestamp | scrive | src/py/app/domain/accounts/controllers/_api_key.py:60 | api_key_service.issue( |

### Team creation and member invitation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team admin, Teams screens, Teams and tags routes, Team, Queue tables |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Teams screens | Create team form on /teams/new and Invite member dialog on /teams/$teamId |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Team | Team, membership, or pending invitation persisted |
| state change | Queue tables | Invitation email task queued on emails queue |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team admin | Teams screens | new team form or invite member dialog submission | attiva | src/js/web/src/components/teams/create-team-form.tsx:83 | handleCreateTeam |
| 2 | Teams screens | Teams and tags routes | GET /api/tags and POST /api/teams | chiama | src/js/web/src/components/teams/create-team-form.tsx:27 | createTeamMutation |
| 3 | Team | Teams and tags routes | existing tags and team details | legge | src/py/app/domain/teams/controllers/_team_invitation.py:60 | teams_service.get(team_id) |
| 4 | Teams and tags routes | Team | new team, owner membership, tags, or team invitation row | scrive | src/py/app/domain/teams/controllers/_team_invitation.py:61 | team_invitations_service.invite |
| 5 | Teams screens | Teams and tags routes | POST /api/teams/{team_id}/invitations | chiama | src/js/web/src/components/teams/invite-member-dialog.tsx:53 | createTeamInvitationMutation |
| 6 | Teams and tags routes | Queue tables | QueuedBackgroundTask for email.send_team_invitation | scrive | src/py/app/domain/teams/controllers/_team_invitation.py:72 | QueuedBackgroundTask( |

### Team invitation response

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Teams screens, Teams and tags routes, Team |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Teams screens | Accept or Reject button on /teams/$teamId/invitations/$invitationId/accept |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Team | User added to team_member or invitation marked rejected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Teams screens | accept or decline invitation action | attiva | src/js/web/src/routes/_app/teams/$teamId/invitations/$invitationId/accept.tsx:13 | acceptTeamInvitationMutation |
| 2 | Teams screens | Teams and tags routes | POST /api/teams/{team_id}/invitations/{invitation_id}/accept or /reject | chiama | src/py/app/domain/teams/controllers/_team_invitation.py:118 | AcceptTeamInvitation |
| 3 | Team | Teams and tags routes | pending invitation matching user email | legge | src/py/app/domain/teams/controllers/_team_invitation.py:131 | accept_invitation |
| 4 | Teams and tags routes | Team | accepted invitation status and new TeamMember row | scrive | src/py/app/domain/teams/controllers/_team_invitation.py:131 | accept_invitation |

### Team summary report and live queue stream

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Signed-in user, System, queue, and MCP endpoints, Queue tables, Team summary report job, Team, Admin console screens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | System, queue, and MCP endpoints | POST /api/queues/reports/team-summary/{team_id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Queue tables | Completed report summary and event history stored |
| shown value | Admin console screens | Real-time task progress events displayed in QueueActivityMonitor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | System, queue, and MCP endpoints | POST /api/queues/reports/team-summary/{team_id} | attiva | src/py/app/domain/system/controllers/_queue.py:54 | EnqueueTeamSummaryReport |
| 2 | System, queue, and MCP endpoints | Queue tables | enqueued reports.export_team_summary task | scrive | src/py/app/domain/system/controllers/_queue.py:72 | queue_service.enqueue( |
| 3 | Queue tables | Team summary report job | claimed report task with team_id | legge | src/py/app/domain/system/jobs/_report.py:67 | reports.export_team_summary |
| 4 | Team | Team summary report job | team record, member count, and tag count | legge | src/py/app/domain/system/jobs/_report.py:45 | select(m.Team) |
| 5 | Team summary report job | Queue tables | progress updates and summary result payload | scrive | src/py/app/domain/system/jobs/_report.py:62 | context.progress( |
| 6 | System, queue, and MCP endpoints | Admin console screens | live SSE/WebSocket QueueTaskEvent stream from /api/queues/events | trasferisce | src/js/web/src/components/queues/queue-activity-monitor.tsx:99 | channels.stream(QUEUE_EVENTS_CHANNEL |

### MCP resource and tool invocation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | MCP client, System, queue, and MCP endpoints, Authentication and security layer, Security credentials and sessions, Profile and API key routes, Teams and tags routes, Audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | System, queue, and MCP endpoints | POST /mcp JSON-RPC endpoint |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Audit log | MCP tool call start and completion audited |
| returned value | MCP client | JSON-RPC resource or tool response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | System, queue, and MCP endpoints | JSON-RPC request to /mcp with Bearer API key | attiva | src/py/app/config.py:79 | auth=required("api-key") |
| 2 | System, queue, and MCP endpoints | Authentication and security layer | API key credential and application-access check | chiama | src/py/app/config.py:79 | require_application_access |
| 3 | Security credentials and sessions | Authentication and security layer | hashed API key record and scopes | legge | src/py/app/domain/accounts/security/_api_key.py:165 | class APIKeyIdentityResolver |
| 4 | System, queue, and MCP endpoints | Profile and API key routes | user_profile MCP resource read | chiama | src/py/app/domain/accounts/controllers/_profile.py:49 | mcp_resource="user_profile" |
| 5 | System, queue, and MCP endpoints | Teams and tags routes | teams_list, team_detail, tags_catalog resources and create_tag tool | chiama | src/py/app/domain/tags/controllers/_tag.py:107 | mcp_tool="create_tag" |
| 6 | System, queue, and MCP endpoints | Audit log | redacted before/after MCP tool-call audit events | scrive | src/py/app/server/core.py:92 | await sink.emit(event) |

### Profile avatar upload and serving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Signed-in user, Profile and security settings, Profile and API key routes, Object storage adapter, AWS S3 compatible object storage, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and security settings | Avatar upload and delete controls on /profile |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | AWS S3 compatible object storage | Avatar image object stored or deleted |
| state change | User | User avatar FileObject pointer updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and security settings | image file upload or remove click | attiva | src/js/web/src/components/profile/avatar-section.tsx:7 | useUploadAvatar |
| 2 | Profile and security settings | Profile and API key routes | POST/GET/DELETE /api/me/avatar | chiama | src/js/web/src/lib/api/hooks/profile.ts:3 | accountAvatarUploadMutation |
| 3 | Profile and API key routes | Object storage adapter | validated JPEG/PNG/GIF/WebP bytes | chiama | src/py/app/domain/accounts/services/_user.py:450 | avatar.save_async(data) |
| 4 | Object storage adapter | AWS S3 compatible object storage | object PUT or DELETE on uploads bucket | scrive | src/py/app/lib/storage.py:40 | return S3Store( |
| 5 | AWS S3 compatible object storage | Profile and API key routes | stored avatar bytes for GET /api/me/avatar | legge | src/py/app/domain/accounts/controllers/_profile.py:163 | get_content_async() |
| 6 | Profile and API key routes | User | FileObject metadata reference on user_account | scrive | src/py/app/domain/accounts/services/_user.py:451 | user.avatar = avatar |

### Account profile update and self-deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Profile and API key routes, User, Security credentials and sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile and API key routes | PATCH /api/me, PATCH /api/me/password, and DELETE /api/me |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | User profile modified or account deleted |
| state change | Security credentials and sessions | Sessions revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and API key routes | PATCH /api/me, PATCH /api/me/password, or DELETE /api/me | attiva | src/py/app/domain/accounts/controllers/_profile.py:62 | AccountProfileUpdate |
| 2 | User | Profile and API key routes | current password hash for re-authentication | legge | src/py/app/domain/accounts/services/_user.py:411 | find_with_password |
| 3 | Profile and API key routes | User | updated profile attributes, rotated password hash, or account deletion | scrive | src/py/app/domain/accounts/controllers/_profile.py:111 | users_service.delete(current_user.id |
| 4 | Profile and API key routes | Security credentials and sessions | revocation of active sessions on password change or deletion | scrive | src/py/app/domain/accounts/services/_user.py:394 | revoke_all_for_user |

### Transactional email delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Queue tables, Email delivery jobs, Email delivery service, Compiled email HTML files, SMTP mail server, Resend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Email delivery jobs | Tasks claimed from the emails queue by the worker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SMTP mail server | Transactional email dispatched via SMTP |
| state change | Resend | Transactional email dispatched via Resend API |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Queue tables | Email delivery jobs | claimed email.send_* task payload | legge | src/py/app/domain/accounts/jobs/_email.py:23 | @task( |
| 2 | Email delivery jobs | Email delivery service | recipient and template parameters | chiama | src/py/app/domain/accounts/jobs/_email.py:50 | send_verification_email |
| 3 | Compiled email HTML files | Email delivery service | precompiled HTML template text | legge | src/py/app/lib/email/service.py:257 | template_path.read_text |
| 4 | Email delivery service | SMTP mail server | multipart HTML and plain-text email when EMAIL_BACKEND=smtp | trasferisce | src/py/app/lib/settings.py:521 | SMTPConfig( |
| 5 | Email delivery service | Resend | multipart email API payload when EMAIL_BACKEND=resend | trasferisce | src/py/app/lib/settings.py:531 | ResendConfig( |

### Scheduled OAuth token refresh

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | OAuth token refresh job, User, GitHub OAuth |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | OAuth token refresh job | Cron schedule */15 * * * * on maintenance queue |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | Refreshed AES-GCM-encrypted GitHub OAuth tokens saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | OAuth token refresh job | expiring encrypted OAuth accounts from user_account_oauth | legge | src/py/app/domain/accounts/jobs/_oauth_refresh.py:65 | list_expiring( |
| 2 | OAuth token refresh job | GitHub OAuth | POST refresh_token grant to github.com/login/oauth/access_token | chiama | src/py/app/domain/accounts/jobs/_oauth_refresh.py:147 | client.post( |
| 3 | OAuth token refresh job | User | re-encrypted refreshed token set with optimistic token_version check | scrive | src/py/app/domain/accounts/jobs/_oauth_refresh.py:168 | replace_tokens( |

### Google Fonts loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Visitor, Public pages, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public pages | Loading index.html in the browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Public pages | Web fonts applied across the SPA |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Public pages | SPA document load | attiva | src/js/web/index.html:10 | Litestar App |
| 2 | Public pages | Google Fonts | Inter and Syne font stylesheets | usa | src/js/web/index.html:9 | fonts.googleapis.com |

### Admin console and audit inspection

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Superuser, Admin console screens, Admin and role routes, User, Team, Audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin console screens | Admin console views and edit forms under /admin |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | User updated or deleted by superuser |
| state change | Team | Team updated or deleted by superuser |
| state change | Audit log | Administrative action logged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Superuser | Admin console screens | navigation and edits in /admin | attiva | src/js/web/src/routes/_app/admin.tsx:6 | user?.isSuperuser |
| 2 | Admin console screens | Admin and role routes | requests to /api/admin/dashboard, /users, /teams, and /audit | chiama | src/js/web/src/components/admin/stats-cards.tsx:4 | getDashboardStatsOptions |
| 3 | User | Admin and role routes | user accounts and counts | legge | src/py/app/domain/admin/controllers/_user.py:36 | AdminListUsers |
| 4 | Team | Admin and role routes | teams and counts | legge | src/py/app/domain/admin/controllers/_team.py:34 | AdminListTeams |
| 5 | Audit log | Admin and role routes | paginated audit log entries | legge | src/py/app/domain/admin/controllers/_audit.py:44 | audit_service.find_logs |
| 6 | Admin and role routes | User | admin user updates or deletion | scrive | src/py/app/domain/admin/controllers/_user.py:67 | AdminUpdateUser |
| 7 | Admin and role routes | Team | admin team updates or deletion | scrive | src/py/app/domain/admin/controllers/_team.py:62 | AdminUpdateTeam |
| 8 | Admin and role routes | Audit log | admin user/team change audit record | scrive | src/py/app/domain/admin/controllers/_user.py:85 | log_admin_user_update |

### Admin queue monitoring and cancellation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Superuser, Admin console screens, Admin and role routes, Queue tables |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin console screens | Queue tasks table and Cancel button on /admin/queues |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Queue tables | Queued or running task marked cancelled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Superuser | Admin console screens | queue filter or cancel task click on /admin/queues | attiva | src/js/web/src/routes/_app/admin/queues.tsx:188 | cancelTask.mutate |
| 2 | Admin console screens | Admin and role routes | GET /api/admin/queues/tasks and POST /api/admin/queues/tasks/{task_id}/cancel | chiama | src/js/web/src/routes/_app/admin/queues.tsx:43 | adminListQueueTasksOptions |
| 3 | Queue tables | Admin and role routes | filtered task records | legge | src/py/app/domain/admin/controllers/_queue.py:53 | queue_service.list_tasks( |
| 4 | Admin and role routes | Queue tables | task cancellation status update | scrive | src/py/app/domain/admin/controllers/_queue.py:88 | queue_service.cancel_task( |

### CLI user and role provisioning

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Developer, CLI, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | app users create-user, promote-to-superuser, and create-roles |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | Users or roles provisioned directly in PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI | app users create-user, promote-to-superuser, or create-roles command | attiva | src/py/app/cli/commands.py:44 | name="create-user" |
| 2 | CLI | User | verified user account, superuser flag, or default role fixtures | scrive | src/py/app/cli/commands.py:134 | accounts.users.provision( |

### Scheduled auth cleanup and scheduler canary

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Auth cleanup and canary jobs, Security credentials and sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Auth cleanup and canary jobs | Hourly cleanup cron 0 * * * * and 5-minute canary cron */5 * * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Security credentials and sessions | Expired security records pruned from PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Auth cleanup and canary jobs | Security credentials and sessions | deletion of expired purpose tokens, MFA/passkey challenges, OAuth transactions, step-up grants, sessions, and AppStore entries | scrive | src/py/app/domain/system/jobs/_maintenance.py:32 | _delete_expired_rows |

### System health check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Kubernetes, System, queue, and MCP endpoints, Database, Queue tables |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | System, queue, and MCP endpoints | GET /health |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | System, queue, and MCP endpoints | HTTP 200 online or HTTP 503 degraded health status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubernetes | System, queue, and MCP endpoints | startup, liveness, and readiness HTTP probe to GET /health | chiama | tools/deploy/k8s/templates/api-deployment.yaml.j2:70 | path: /health |
| 2 | Database | System, queue, and MCP endpoints | SELECT 1 database connectivity probe | legge | src/py/app/domain/system/controllers/_system.py:85 | text("select 1") |
| 3 | Queue tables | System, queue, and MCP endpoints | queue backend task listing probe | legge | src/py/app/domain/system/controllers/_system.py:93 | queue_service.list_tasks(limit=1) |

### Type generation, asset compilation, and wheel build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Deployment & tooling, Email templates, Compiled email HTML files, CLI, Web app, Backend server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Deployment & tooling | make build-wheel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Compiled email HTML files | Static HTML email templates written |
| state change | Backend server | Distributable wheel built in dist/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Deployment & tooling | make build-wheel command | attiva | Makefile:249 | build-wheel: build-emails build-assets |
| 2 | Deployment & tooling | Email templates | bun run build for React Email templates | attiva | Makefile:257 | cd src/js/templates |
| 3 | Email templates | Compiled email HTML files | rendered static HTML email templates | scrive | src/js/templates/build-emails.ts:72 | writeFileSync(resolve(OUTPUT_DIR |
| 4 | Deployment & tooling | CLI | app assets generate-types and app assets build | attiva | Makefile:364 | app assets generate-types |
| 5 | CLI | Web app | OpenAPI/AsyncAPI generated SDK and Vite production bundle | scrive | src/py/app/lib/settings.py:447 | src/lib/generated |
| 6 | Deployment & tooling | Backend server | uv build --wheel bundling Python package, SPA, and email assets | scrive | Makefile:251 | uv build --wheel --clear |

### CI validation, tests, and documentation deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI and documentation workflows, Test suite, GitHub CodeQL, Github Pages, SonarCloud, Dependabot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and documentation workflows | Push to main, pull request, or published release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Test suite | Lint, typecheck, wheel, Vitest, and pytest pass/fail checks |
| state change | Github Pages | Updated documentation site published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI and documentation workflows | push, pull request, or release event | attiva | .github/workflows/ci.yaml:4 | pull_request: |
| 2 | CI and documentation workflows | Test suite | Vitest frontend tests and pytest Python 3.12-3.15 matrix | attiva | .github/workflows/ci.yaml:162 | pytest src/py/tests |
| 3 | CI and documentation workflows | GitHub CodeQL | Python static security analysis | chiama | .github/workflows/ci.yaml:239 | codeql-action/analyze |
| 4 | CI and documentation workflows | Github Pages | built Sphinx HTML documentation | scrive | .github/workflows/docs.yaml:51 | github-pages-deploy-action |
| 5 | CI and documentation workflows | SonarCloud | code quality analysis configuration | usa | .sonarcloud.properties:2 | sonar.python.version |
| 6 | Dependabot | CI and documentation workflows | weekly grouped dependency update PRs | attiva | .github/dependabot.yaml:8 | interval: weekly |

### Container stack startup and cloud deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Docker and container setup, Docker Hub, GitHub Container Registry, Google Container Registry, Postgres, Mailpit, RustFS, Backend server, Queue worker, Environment file, Kubernetes manifests, Kubernetes, Nginx, Railway deployment scripts, Railway |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Docker and container setup | Docker Compose targets in Makefile |
| comando | Kubernetes manifests | tools/deploy/k8s/deploy.py |
| comando | Railway deployment scripts | tools/deploy/railway/deploy.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backend server | API and SPA container running on port 8000 |
| state change | Queue worker | Background worker consuming PostgreSQL queues |
| state change | Kubernetes | Cluster workloads reconciled |
| state change | Railway | Cloud services deployed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Docker and container setup | make start-infra, make start-all-docker, or make start-all-docker-dev | attiva | Makefile:307 | docker compose -f $(COMPOSE_APP) |
| 2 | Docker and container setup | Docker Hub | python, bun, postgres, mailpit, rustfs, and curl images | usa | tools/deploy/docker/docker-compose.infra.yml:48 | rustfs/rustfs:1.0.4 |
| 3 | Docker and container setup | GitHub Container Registry | uv binary image | usa | tools/deploy/docker/Dockerfile.distroless:20 | ghcr.io/astral-sh/uv:0.13.8 |
| 4 | Docker and container setup | Google Container Registry | distroless cc-debian12 nonroot base image | usa | tools/deploy/docker/Dockerfile.distroless:8 | gcr.io/distroless/cc-debian12:nonroot |
| 5 | Environment file | Backend server | runtime environment settings from .env | legge | src/py/app/lib/settings.py:730 | load_dotenv(env_file |
| 6 | Docker and container setup | Postgres | database container startup on port 15432 | attiva | tools/deploy/docker/docker-compose.yml:5 | "15432:5432" |
| 7 | Docker and container setup | Mailpit | SMTP catcher container on ports 11025 and 18025 | attiva | tools/deploy/docker/docker-compose.yml:30 | "18025:8025" |
| 8 | Docker and container setup | RustFS | S3 object storage container and uploads bucket init | attiva | tools/deploy/docker/docker-compose.infra.yml:50 | "19000:9000" |
| 9 | Docker and container setup | Backend server | distroless or dev ASGI container on port 8000 | attiva | tools/deploy/docker/docker-compose.yml:56 | "8000:8000" |
| 10 | Docker and container setup | Queue worker | dedicated worker container running app queues run | attiva | tools/deploy/docker/docker-compose.yml:65 | "app", "queues", "run" |
| 11 | Developer | Kubernetes manifests | tools/deploy/k8s/deploy.py invocation | attiva | tools/deploy/k8s/deploy.py:42 | KUBECTL_CMD = "kubectl" |
| 12 | Kubernetes manifests | Kubernetes | rendered API, worker, PostgreSQL, and web manifests | scrive | tools/deploy/k8s/templates/api-deployment.yaml.j2:4 | name: api |
| 13 | Kubernetes manifests | Nginx | optional static SPA web pod configuration | attiva | tools/deploy/k8s/templates/web-deployment.yaml.j2:26 | nginx:1.25-alpine |
| 14 | Developer | Railway deployment scripts | tools/deploy/railway/deploy.sh invocation | attiva | tools/deploy/railway/deploy.sh:175 | railway up |
| 15 | Railway deployment scripts | Railway | PostgreSQL, app, and optional worker service deployment | scrive | tools/deploy/railway/deploy.sh:88 | app database upgrade --no-prompt |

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
| python-project | . | pyproject.toml |
| npm-package | src/js/web | src/js/web/package.json |
| npm-package | src/js/templates | src/js/templates/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| app | . | uv | pyproject.toml | uv.lock | python, shell, makefile, dockerfile, yaml, jinja, mako, ini, toml, rst, markdown | `[{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml:38"}, {"tool": "python", "version": "3.13", "declared_in": "Makefile:53"}, {"tool": "python", "version": "3.12-3.15", "declared_in": ".github/workflows/ci.yaml:132"}, {"tool": "uv", "version": "0.13.8", "declared_in": ".github/workflows/ci.yaml:36"}]` | python, litestar, granian, litestar-granian, sqlalchemy, advanced-alchemy, alembic, mako, asyncpg, postgresql, litestar-security, argon2, webauthn, totp, oauth2, litestar-queues, litestar-autowire, litestar-email, litestar-mcp, litestar-asyncapi, litestar-vite, obstore, structlog, msgspec, click, rich, cryptography, httpx, python-dotenv, anyio, uvloop, pytest, pytest-xdist, pytest-databases, polyfactory, aiosqlite, sphinx, ruff, mypy, pyright, slotscheck, codespell, zizmor, pre-commit, docker, kubernetes, nginx, railway, uv | `{"command": "uv run app run", "declared_in": "README.md:62", "port": 8000}` | `{"command": "uv run pytest src/py/tests --quiet", "declared_in": "Makefile:184", "runner": "pytest", "source": "project"}` |
| litestar-fullstack-spa | src/js/web | bun | src/js/web/package.json | src/js/web/bun.lock | typescript, html, css, json, markdown | `[{"tool": "bun", "version": "1.4.5", "declared_in": ".github/workflows/ci.yaml:48"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/ci.yaml:42"}]` | typescript, react, vite, litestar-vite-plugin, tanstack-router, tanstack-query, tanstack-table, tailwindcss, radix-ui, react-hook-form, zod, zustand, framer-motion, lucide-react, sonner, simplewebauthn, qrcode.react, openapi-ts, biome, vitest, testing-library, jsdom, bun | `{"command": "bun run dev", "declared_in": "src/js/web/package.json:7", "port": 3006}` | `{"command": "bun run test", "declared_in": "src/js/web/package.json:13", "runner": "vitest", "source": "project"}` |
| @litestar-spa/email-templates | src/js/templates | bun | src/js/templates/package.json | src/js/templates/bun.lock | typescript, json, toml | `[{"tool": "bun", "version": "1.4.5", "declared_in": ".github/workflows/ci.yaml:48"}]` | typescript, react, react-email, bun |  |  |

## 7. Edges between modules

| kind | from | to | what | via |
| --- | --- | --- | --- | --- |
| http-client | litestar-fullstack-spa | app | SPA calls backend REST endpoints via OpenAPI-generated Hey API hooks and streams AsyncAPI queue events from /api/queues/events. | src/js/web/openapi-ts.config.ts:4 |
| asset-bundle | app | litestar-fullstack-spa | VitePlugin generates the TypeScript SDK and channel metadata under src/js/web/src/lib/generated/ and serves the built SPA bundle from src/py/app/server/static/web/. | src/py/app/lib/settings.py:442 |
| compiled-templates | @litestar-spa/email-templates | app | build-emails.ts compiles React Email TSX components to static HTML files under src/py/app/server/static/email/ loaded by AppEmailService. | src/js/templates/build-emails.ts:17 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | pyproject.toml:22, src/py/app/lib/settings.py:96, tools/deploy/docker/docker-compose.yml:3 | postgresql | src/py/app/config.py:25, src/py/app/db/migrations/env.py:70, src/py/app/domain/system/controllers/_system.py::SystemController._probe_database |  |
|  | autenticazione | src/py/app/domain/accounts/security/_config.py:94, src/py/app/domain/accounts/security/_config.py:405, src/py/app/domain/accounts/jobs/_oauth_refresh.py:37 | github.oauth | src/py/app/domain/accounts/security/_config.py::_github_registration, src/py/app/domain/accounts/jobs/_oauth_refresh.py::run_refresh_oauth_tokens | https://github.com |
|  | servizio o API | src/py/app/lib/settings.py:511, src/py/app/lib/settings.py:531, tools/deploy/railway/.env.railway.example:33 | resend | src/py/app/lib/email/service.py::AppEmailService.send_email |  |
| SMTP mail server | servizio o API | src/py/app/lib/settings.py:521, .env.local.example:39 |  | src/py/app/lib/email/service.py::AppEmailService.send_email |  |
|  | servizio o API | tools/deploy/docker/docker-compose.yml:28, tools/deploy/docker/docker-compose.infra.yml:28 | mailpit | Makefile:288 |  |
|  | database | src/py/app/lib/storage.py:15, src/py/app/lib/settings.py:547 | aws.s3 | src/py/app/lib/storage.py::build_s3_store, src/py/app/domain/accounts/services/_user.py::UserService.upload_avatar, src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_avatar |  |
| RustFS | database | tools/deploy/docker/docker-compose.infra.yml:48, src/py/tests/conftest.py:123 |  | tools/deploy/docker/docker-compose.infra.yml:88, src/py/tests/conftest.py:49 |  |
| Google Fonts | servizio o API | src/js/web/index.html:7, src/js/web/index.html:9 |  | src/js/web/index.html | https://fonts.googleapis.com |
|  | servizio o API | .github/workflows/ci.yaml:1, .github/workflows/docs.yaml:1, .github/workflows/pr-title.yaml:1 | github.actions | .github/workflows/ci.yaml, .github/workflows/docs.yaml, .github/workflows/pr-title.yaml |  |
|  | servizio o API | .github/workflows/docs.yaml:51 | github.pages | .github/workflows/docs.yaml |  |
|  | servizio o API | .github/workflows/ci.yaml:220 | github.codeql | .github/workflows/ci.yaml |  |
|  | servizio o API | .github/dependabot.yaml:1 | dependabot | .github/dependabot.yaml |  |
|  | servizio o API | .sonarcloud.properties:1 | sonarcloud | .sonarcloud.properties |  |
|  | altro | tools/deploy/docker/Dockerfile:7, tools/deploy/docker/Dockerfile:24, tools/deploy/docker/docker-compose.yml:3 | docker-hub | tools/deploy/docker/Dockerfile, tools/deploy/docker/Dockerfile.dev, tools/deploy/docker/Dockerfile.distroless, tools/deploy/docker/Dockerfile.worker |  |
| GitHub Container Registry | altro | tools/deploy/docker/Dockerfile:23 |  | tools/deploy/docker/Dockerfile, tools/deploy/docker/Dockerfile.dev, tools/deploy/docker/Dockerfile.distroless, tools/deploy/docker/Dockerfile.worker | https://ghcr.io |
|  | altro | tools/deploy/docker/Dockerfile.distroless:8, tools/deploy/docker/Dockerfile.worker:21 | google-container-registry | tools/deploy/docker/Dockerfile.distroless, tools/deploy/docker/Dockerfile.worker | https://gcr.io |
|  | servizio o API | tools/deploy/k8s/deploy.py:42, tools/deploy/k8s/templates/api-deployment.yaml.j2:1 | kubernetes | tools/deploy/k8s/deploy.py |  |
|  | gateway | tools/deploy/k8s/templates/web-deployment.yaml.j2:26, tools/deploy/k8s/templates/nginx-config.yaml.j2:7 | nginx | tools/deploy/k8s/templates/web-deployment.yaml.j2 |  |
|  | servizio o API | tools/deploy/railway/deploy.sh:42, tools/deploy/railway/env-setup.sh:39 | railway | tools/deploy/railway/deploy.sh, tools/deploy/railway/env-setup.sh |  |
|  | servizio o API | tools/post_builds.py:12 | github | tools/post_builds.py::package_standalone_app | https://github.com |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at | auth | mcp_resource | mcp_tool | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | app | GET | /api/me/api-keys | ListApiKeys | src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.list_api_keys | src/py/app/domain/accounts/controllers/_api_key.py:29 | session |  |  |  |
|  | app | POST | /api/me/api-keys | CreateApiKey | src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.create_api_key | src/py/app/domain/accounts/controllers/_api_key.py:43 | session + reauth |  |  |  |
|  | app | POST | /api/me/api-keys/{key_id:str}/rotate | /{key_id:str}/rotate | src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.rotate_api_key | src/py/app/domain/accounts/controllers/_api_key.py:67 | session + reauth |  |  |  |
|  | app | DELETE | /api/me/api-keys/{key_id:str} | /{key_id:str} | src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.revoke_api_key | src/py/app/domain/accounts/controllers/_api_key.py:111 | session + reauth |  |  |  |
|  | app | GET | /api/me | get | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_profile | src/py/app/domain/accounts/controllers/_profile.py:43 | session or api-key | user_profile |  |  |
|  | app | PATCH | /api/me | AccountProfileUpdate | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.update_profile | src/py/app/domain/accounts/controllers/_profile.py:62 | session |  |  |  |
|  | app | PATCH | /api/me/password | /password | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.update_password | src/py/app/domain/accounts/controllers/_profile.py:77 | session + reauth |  |  |  |
|  | app | DELETE | /api/me | AccountDelete | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.remove_account | src/py/app/domain/accounts/controllers/_profile.py:98 | session + reauth |  |  |  |
|  | app | POST | /api/me/avatar | /avatar | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.upload_avatar | src/py/app/domain/accounts/controllers/_profile.py:115 | session |  |  |  |
|  | app | GET | /api/me/avatar | /avatar | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_avatar | src/py/app/domain/accounts/controllers/_profile.py:142 | session |  |  |  |
|  | app | DELETE | /api/me/avatar | /avatar | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.delete_avatar | src/py/app/domain/accounts/controllers/_profile.py:178 | session |  |  |  |
|  | app | GET | /api/roles | ListRoles | src/py/app/domain/accounts/controllers/_role.py::RoleController.list_roles | src/py/app/domain/accounts/controllers/_role.py:41 | superuser |  |  |  |
|  | app | GET | /api/roles/{role_id:uuid} | /{role_id:uuid} | src/py/app/domain/accounts/controllers/_role.py::RoleController.get_role | src/py/app/domain/accounts/controllers/_role.py:55 | superuser |  |  |  |
|  | app | POST | /api/roles | CreateRole | src/py/app/domain/accounts/controllers/_role.py::RoleController.create_role | src/py/app/domain/accounts/controllers/_role.py:69 | superuser |  |  |  |
|  | app | PATCH | /api/roles/{role_id:uuid} | /{role_id:uuid} | src/py/app/domain/accounts/controllers/_role.py::RoleController.update_role | src/py/app/domain/accounts/controllers/_role.py:79 | superuser |  |  |  |
|  | app | DELETE | /api/roles/{role_id:uuid} | /{role_id:uuid} | src/py/app/domain/accounts/controllers/_role.py::RoleController.delete_role | src/py/app/domain/accounts/controllers/_role.py:100 | superuser |  |  |  |
|  | app | POST | /api/roles/{role_slug:str}/assign | /{role_slug:str}/assign | src/py/app/domain/accounts/controllers/_role.py::RoleController.assign_role | src/py/app/domain/accounts/controllers/_role.py:116 | superuser |  |  |  |
|  | app | POST | /api/roles/{role_slug:str}/revoke | /{role_slug:str}/revoke | src/py/app/domain/accounts/controllers/_role.py::RoleController.revoke_role | src/py/app/domain/accounts/controllers/_role.py:135 | superuser |  |  |  |
|  | app | GET | /api/users | ListUsers | src/py/app/domain/accounts/controllers/_user.py::UserController.list_users | src/py/app/domain/accounts/controllers/_user.py:30 | superuser |  |  |  |
|  | app | GET | /api/users/{user_id:uuid} | /{user_id:uuid} | src/py/app/domain/accounts/controllers/_user.py::UserController.get_user | src/py/app/domain/accounts/controllers/_user.py:44 | superuser |  |  |  |
|  | app | POST | /api/users | CreateUser | src/py/app/domain/accounts/controllers/_user.py::UserController.create_user | src/py/app/domain/accounts/controllers/_user.py:58 | superuser |  |  |  |
|  | app | PATCH | /api/users/{user_id:uuid} | /{user_id:uuid} | src/py/app/domain/accounts/controllers/_user.py::UserController.update_user | src/py/app/domain/accounts/controllers/_user.py:68 | superuser |  |  |  |
|  | app | DELETE | /api/users/{user_id:uuid} | /{user_id:uuid} | src/py/app/domain/accounts/controllers/_user.py::UserController.delete_user | src/py/app/domain/accounts/controllers/_user.py:91 | superuser |  |  |  |
|  | app | GET | /api/admin/audit/ | / | src/py/app/domain/admin/controllers/_audit.py::AuditController.list_logs | src/py/app/domain/admin/controllers/_audit.py:31 | superuser |  |  |  |
|  | app | GET | /api/admin/audit/{log_id:uuid} | /{log_id:uuid} | src/py/app/domain/admin/controllers/_audit.py::AuditController.get_log | src/py/app/domain/admin/controllers/_audit.py:47 | superuser |  |  |  |
|  | app | GET | /api/admin/audit/user/{user_id:uuid} | /user/{user_id:uuid} | src/py/app/domain/admin/controllers/_audit.py::AuditController.get_user_logs | src/py/app/domain/admin/controllers/_audit.py:61 | superuser |  |  |  |
|  | app | GET | /api/admin/audit/target/{target_type:str}/{target_id:str} | /target/{target_type:str}/{target_id:str} | src/py/app/domain/admin/controllers/_audit.py::AuditController.get_target_logs | src/py/app/domain/admin/controllers/_audit.py:83 | superuser |  |  |  |
|  | app | GET | /api/admin/dashboard/stats | /stats | src/py/app/domain/admin/controllers/_dashboard.py::DashboardController.get_stats | src/py/app/domain/admin/controllers/_dashboard.py:29 | superuser |  |  |  |
|  | app | GET | /api/admin/dashboard/activity | /activity | src/py/app/domain/admin/controllers/_dashboard.py::DashboardController.get_activity | src/py/app/domain/admin/controllers/_dashboard.py:37 | superuser |  |  |  |
|  | app | GET | /api/admin/queues/tasks | /tasks | src/py/app/domain/admin/controllers/_queue.py::AdminQueueController.list_tasks | src/py/app/domain/admin/controllers/_queue.py:29 | superuser |  |  |  |
|  | app | POST | /api/admin/queues/tasks/{task_id:str}/cancel | /tasks/{task_id:str}/cancel | src/py/app/domain/admin/controllers/_queue.py::AdminQueueController.cancel_task | src/py/app/domain/admin/controllers/_queue.py:67 | superuser |  |  |  |
|  | app | GET | /api/admin/teams/ | / | src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.list_teams | src/py/app/domain/admin/controllers/_team.py:34 | superuser |  |  |  |
|  | app | GET | /api/admin/teams/{team_id:uuid} | /{team_id:uuid} | src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.get_team | src/py/app/domain/admin/controllers/_team.py:48 | superuser |  |  |  |
|  | app | PATCH | /api/admin/teams/{team_id:uuid} | /{team_id:uuid} | src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.update_team | src/py/app/domain/admin/controllers/_team.py:62 | superuser |  |  |  |
|  | app | DELETE | /api/admin/teams/{team_id:uuid} | /{team_id:uuid} | src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.delete_team | src/py/app/domain/admin/controllers/_team.py:90 | superuser |  |  |  |
|  | app | GET | /api/admin/users/ | / | src/py/app/domain/admin/controllers/_user.py::AdminUsersController.list_users | src/py/app/domain/admin/controllers/_user.py:36 | superuser |  |  |  |
|  | app | GET | /api/admin/users/{user_id:uuid} | /{user_id:uuid} | src/py/app/domain/admin/controllers/_user.py::AdminUsersController.get_user | src/py/app/domain/admin/controllers/_user.py:50 | superuser |  |  |  |
|  | app | PATCH | /api/admin/users/{user_id:uuid} | /{user_id:uuid} | src/py/app/domain/admin/controllers/_user.py::AdminUsersController.update_user | src/py/app/domain/admin/controllers/_user.py:67 | superuser |  |  |  |
|  | app | DELETE | /api/admin/users/{user_id:uuid} | /{user_id:uuid} | src/py/app/domain/admin/controllers/_user.py::AdminUsersController.delete_user | src/py/app/domain/admin/controllers/_user.py:99 | superuser |  |  |  |
|  | app | GET | /api/queues/tasks | /tasks | src/py/app/domain/system/controllers/_queue.py::UserQueueController.list_my_tasks | src/py/app/domain/system/controllers/_queue.py:30 | session or api-key |  | list_my_tasks |  |
|  | app | POST | /api/queues/reports/team-summary/{team_id:uuid} | /reports/team-summary/{team_id:uuid} | src/py/app/domain/system/controllers/_queue.py::UserQueueController.enqueue_team_report | src/py/app/domain/system/controllers/_queue.py:56 | session or api-key + team member |  | enqueue_team_report |  |
|  | app | GET | /health | /health | src/py/app/domain/system/controllers/_system.py::SystemController.check_system_health | src/py/app/domain/system/controllers/_system.py:32 | public | system_health |  |  |
|  | app | GET | /api/config/auth | /api/config/auth | src/py/app/domain/system/controllers/_system.py::SystemController.get_auth_config | src/py/app/domain/system/controllers/_system.py:67 | public (issues CSRF cookie) |  |  |  |
|  | app | GET | /api/tags | get | src/py/app/domain/tags/controllers/_tag.py::TagController.list_tags | src/py/app/domain/tags/controllers/_tag.py:66 | session or api-key | tags_catalog |  |  |
|  | app | GET | /api/tags/{tag_id:uuid} | /{tag_id:uuid} | src/py/app/domain/tags/controllers/_tag.py::TagController.get_tag | src/py/app/domain/tags/controllers/_tag.py:87 | session |  |  |  |
|  | app | POST | /api/tags | post | src/py/app/domain/tags/controllers/_tag.py::TagController.create_tag | src/py/app/domain/tags/controllers/_tag.py:103 | session or api-key |  | create_tag |  |
|  | app | PATCH | /api/tags/{tag_id:uuid} | /{tag_id:uuid} | src/py/app/domain/tags/controllers/_tag.py::TagController.update_tag | src/py/app/domain/tags/controllers/_tag.py:127 | superuser |  |  |  |
|  | app | DELETE | /api/tags/{tag_id:uuid} | /{tag_id:uuid} | src/py/app/domain/tags/controllers/_tag.py::TagController.delete_tag | src/py/app/domain/tags/controllers/_tag.py:146 | superuser |  |  |  |
|  | app | GET | /api/teams | get | src/py/app/domain/teams/controllers/_team.py::TeamController.list_teams | src/py/app/domain/teams/controllers/_team.py:30 | session or api-key | teams_list |  |  |
|  | app | POST | /api/teams | CreateTeam | src/py/app/domain/teams/controllers/_team.py::TeamController.create_team | src/py/app/domain/teams/controllers/_team.py:50 | session |  |  |  |
|  | app | GET | /api/teams/{team_id:uuid} | /{team_id:uuid} | src/py/app/domain/teams/controllers/_team.py::TeamController.get_team | src/py/app/domain/teams/controllers/_team.py:70 | session or api-key + team member | team_detail |  |  |
|  | app | PATCH | /api/teams/{team_id:uuid} | /{team_id:uuid} | src/py/app/domain/teams/controllers/_team.py::TeamController.update_team | src/py/app/domain/teams/controllers/_team.py:91 | session + team admin |  |  |  |
|  | app | DELETE | /api/teams/{team_id:uuid} | /{team_id:uuid} | src/py/app/domain/teams/controllers/_team.py::TeamController.delete_team | src/py/app/domain/teams/controllers/_team.py:115 | session + team owner |  |  |  |
|  | app | POST | /api/teams/{team_id:uuid}/invitations | post | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.create_team_invitation | src/py/app/domain/teams/controllers/_team_invitation.py:42 | session + team admin |  |  |  |
|  | app | GET | /api/teams/{team_id:uuid}/invitations | get | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.list_team_invitations | src/py/app/domain/teams/controllers/_team_invitation.py:81 | session + team member |  |  |  |
|  | app | DELETE | /api/teams/{team_id:uuid}/invitations/{invitation_id:uuid} | /{invitation_id:uuid} | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.delete_team_invitation | src/py/app/domain/teams/controllers/_team_invitation.py:105 | session + team admin |  |  |  |
|  | app | POST | /api/teams/{team_id:uuid}/invitations/{invitation_id:uuid}/accept | /{invitation_id:uuid}/accept | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.accept_team_invitation | src/py/app/domain/teams/controllers/_team_invitation.py:118 | session |  |  |  |
|  | app | POST | /api/teams/{team_id:uuid}/invitations/{invitation_id:uuid}/reject | /{invitation_id:uuid}/reject | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.reject_team_invitation | src/py/app/domain/teams/controllers/_team_invitation.py:134 | session |  |  |  |
|  | app | POST | /api/teams/{team_id:uuid}/members | AddMemberToTeam | src/py/app/domain/teams/controllers/_team_member.py::TeamMemberController.add_member_to_team | src/py/app/domain/teams/controllers/_team_member.py:33 | session + team admin |  |  |  |
|  | app | DELETE | /api/teams/{team_id:uuid}/members | RemoveMemberFromTeam | src/py/app/domain/teams/controllers/_team_member.py::TeamMemberController.remove_member_from_team | src/py/app/domain/teams/controllers/_team_member.py:52 | session + team admin |  |  |  |
|  | app | PATCH | /api/teams/{team_id:uuid}/members/{user_id:uuid} | /{user_id:uuid} | src/py/app/domain/teams/controllers/_team_member.py::TeamMemberController.update_team_member | src/py/app/domain/teams/controllers/_team_member.py:71 | session + team admin |  |  |  |
| plugin route (litestar-security LocalAuth) | app | POST | /api/access/register | /api/access/register |  | src/py/tests/integration/accounts/routes/test_access.py:56 |  |  |  | src/py/app/domain/accounts/security/_config.py:263 |
| plugin route (litestar-security LocalAuth) | app | POST | /api/access/login | /api/access/login |  | src/py/tests/integration/accounts/routes/test_access.py:87 |  |  |  | src/py/app/domain/accounts/security/_config.py:263 |
| plugin route (litestar-security MFA) | app | POST | /api/access/login/mfa | /api/access/login/mfa |  | src/py/tests/integration/accounts/routes/test_mfa.py:76 |  |  |  | src/py/app/domain/accounts/security/_config.py:288 |
| plugin route (litestar-security LocalAuth) | app | POST | /api/access/logout | /api/access/logout |  | src/py/tests/integration/accounts/routes/test_access.py:115 |  |  |  | src/py/app/domain/accounts/security/_config.py:263 |
| plugin route (litestar-security LocalAuth) | app | POST | /api/access/verification | /api/access/verification |  | src/py/tests/integration/accounts/routes/test_access.py:147 |  |  |  | src/py/app/domain/accounts/security/_config.py:263 |
| plugin route (litestar-security LocalAuth) | app | POST | /api/access/verification/confirm | /api/access/verification/confirm |  | src/py/tests/integration/accounts/routes/test_access.py:80 |  |  |  | src/py/app/domain/accounts/security/_config.py:263 |
| plugin route (litestar-security LocalAuth) | app | POST | /api/access/password/recovery | /api/access/password/recovery |  | src/py/tests/integration/accounts/routes/test_access.py:154 |  |  |  | src/py/app/domain/accounts/security/_config.py:263 |
| plugin route (litestar-security LocalAuth) | app | POST | /api/access/password/reset | localPasswordResetMutation |  | src/js/web/src/routes/_public/reset-password.tsx:65 |  |  |  | src/py/app/domain/accounts/security/_config.py:263 |
| plugin route (litestar-security StepUp) | app | POST | /api/access/step-up/{action} | /api/access/step-up/totp-enroll |  | src/py/tests/integration/accounts/routes/test_mfa.py:29 |  |  |  | src/py/app/domain/accounts/security/_config.py:285 |
| plugin route (litestar-security MFA) | app | POST | /api/access/mfa/totp/enroll | /api/access/mfa/totp/enroll |  | src/py/tests/integration/accounts/routes/test_mfa.py:37 |  |  |  | src/py/app/domain/accounts/security/_config.py:288 |
| plugin route (litestar-security MFA) | app | POST | /api/access/mfa/totp/verify | /api/access/mfa/totp/verify |  | src/py/tests/integration/accounts/routes/test_mfa.py:49 |  |  |  | src/py/app/domain/accounts/security/_config.py:288 |
| plugin route (litestar-security MFA) | app | POST | /api/access/mfa/totp/{method_id}/remove | /api/access/mfa/totp/{method_id}/remove |  | src/py/tests/integration/accounts/routes/test_mfa.py:111 |  |  |  | src/py/app/domain/accounts/security/_config.py:288 |
| plugin route (litestar-security MFA) | app | POST | /api/access/mfa/recovery-codes/replace | mfaReplaceRecoveryCodesMutation |  | src/js/web/src/components/profile/mfa-section.tsx:59 |  |  |  | src/py/app/domain/accounts/security/_config.py:288 |
| plugin route (litestar-security Passkeys) | app | GET | /api/access/passkeys | /api/access/passkeys |  | src/py/tests/integration/accounts/routes/test_passkey.py:26 |  |  |  | src/py/app/domain/accounts/security/_config.py:314 |
| plugin route (litestar-security Passkeys) | app | POST | /api/access/passkeys/registration/options | /api/access/passkeys/registration/options |  | src/py/tests/integration/accounts/routes/test_passkey.py:37 |  |  |  | src/py/app/domain/accounts/security/_config.py:314 |
| plugin route (litestar-security Passkeys) | app | POST | /api/access/passkeys/registration/verify | /api/access/passkeys/registration/verify |  | src/py/tests/integration/accounts/routes/test_passkey.py:45 |  |  |  | src/py/app/domain/accounts/security/_config.py:314 |
| plugin route (litestar-security Passkeys) | app | POST | /api/access/passkeys/authentication/options | /api/access/passkeys/authentication/options |  | src/py/tests/integration/accounts/routes/test_passkey.py:53 |  |  |  | src/py/app/domain/accounts/security/_config.py:314 |
| plugin route (litestar-security Passkeys) | app | POST | /api/access/passkeys/authentication/verify | /api/access/passkeys/authentication/verify |  | src/py/tests/integration/accounts/routes/test_passkey.py:62 |  |  |  | src/py/app/domain/accounts/security/_config.py:314 |
| plugin route (litestar-security Passkeys) | app | POST | /api/access/passkeys/{credential_id}/remove | passkeyRemoveMutation |  | src/js/web/src/components/settings/passkeys-section.tsx:28 |  |  |  | src/py/app/domain/accounts/security/_config.py:314 |
| plugin route (litestar-security OAuth) | app | GET | /api/auth/oauth/github/login | /api/auth/oauth/github/login |  | src/py/tests/integration/accounts/routes/test_oauth.py:56 |  |  |  | src/py/app/domain/accounts/security/_config.py:398 |
| plugin route (litestar-security OAuth) | app | GET | /api/auth/oauth/github/callback | /api/auth/oauth/github/callback |  | src/py/tests/integration/accounts/routes/test_oauth.py:141 |  |  |  | src/py/app/domain/accounts/security/_config.py:411 |
| plugin route (litestar-security OAuth) | app | POST | /api/auth/oauth/github/link | /api/auth/oauth/github/link |  | src/py/tests/integration/accounts/routes/test_oauth.py:245 |  |  |  | src/py/app/domain/accounts/security/_config.py:398 |
| AsyncAPI queue events channel (litestar-queues / litestar-asyncapi) | app | WS | /api/queues/events | /api/queues/events |  | src/py/app/lib/settings.py:177 |  |  |  | src/py/app/config.py:54 |
| SSE stream (litestar-queues) | app | GET | /api/queues/events/sse/global | /api/queues/events/sse/global |  | src/py/tests/integration/asyncapi/test_asyncapi_channels.py:50 |  |  |  | src/py/app/lib/settings.py:281 |
| WebSocket stream (litestar-queues) | app | WS | /api/queues/events/global | /api/queues/events/global |  | src/py/tests/integration/asyncapi/test_asyncapi_channels.py:64 |  |  |  | src/py/app/lib/settings.py:281 |
| AsyncAPI schema (litestar-asyncapi) | app | GET | /asyncapi/asyncapi.json | /asyncapi/asyncapi.json |  | src/py/tests/integration/asyncapi/test_asyncapi_channels.py:23 |  |  |  | src/py/app/config.py:46 |
| MCP JSON-RPC endpoint (litestar-mcp) | app | POST | /mcp | /mcp |  | src/py/tests/integration/mcp/test_mcp_jsonrpc.py:45 | api-key |  |  | src/py/app/config.py:79 |

### page

| kind | module | route | at |
| --- | --- | --- | --- |
|  | litestar-fullstack-spa | / | src/js/web/src/routes/index.tsx:4 |
| catch-all 404 page | litestar-fullstack-spa | /$ | src/js/web/src/routes/$.tsx:4 |
| public layout route | litestar-fullstack-spa | /_public | src/js/web/src/routes/_public.tsx:4 |
|  | litestar-fullstack-spa | /landing | src/js/web/src/routes/_public/landing.tsx:4 |
|  | litestar-fullstack-spa | /about | src/js/web/src/routes/_public/about.tsx:10 |
|  | litestar-fullstack-spa | /privacy | src/js/web/src/routes/_public/privacy.tsx:4 |
|  | litestar-fullstack-spa | /terms | src/js/web/src/routes/_public/terms.tsx:4 |
|  | litestar-fullstack-spa | /login | src/js/web/src/routes/_public/login.tsx:5 |
|  | litestar-fullstack-spa | /signup | src/js/web/src/routes/_public/signup.tsx:5 |
|  | litestar-fullstack-spa | /mfa-challenge | src/js/web/src/routes/_public/mfa-challenge.tsx:16 |
|  | litestar-fullstack-spa | /forgot-password | src/js/web/src/routes/_public/forgot-password.tsx:18 |
|  | litestar-fullstack-spa | /reset-password | src/js/web/src/routes/_public/reset-password.tsx:19 |
|  | litestar-fullstack-spa | /verify-email | src/js/web/src/routes/_public/verify-email.tsx:15 |
|  | litestar-fullstack-spa | /auth/github/callback | src/js/web/src/routes/_public/auth/github/callback.tsx:13 |
| authenticated layout guard | litestar-fullstack-spa | /_app | src/js/web/src/routes/_app.tsx:5 |
|  | litestar-fullstack-spa | /home | src/js/web/src/routes/_app/home.tsx:10 |
|  | litestar-fullstack-spa | /profile | src/js/web/src/routes/_app/profile/index.tsx:23 |
|  | litestar-fullstack-spa | /settings/security | src/js/web/src/routes/_app/settings/security.tsx:7 |
|  | litestar-fullstack-spa | /settings/api-keys | src/js/web/src/routes/_app/settings/api-keys.tsx:5 |
|  | litestar-fullstack-spa | /teams | src/js/web/src/routes/_app/teams/index.tsx:7 |
|  | litestar-fullstack-spa | /teams/new | src/js/web/src/routes/_app/teams/new.tsx:7 |
|  | litestar-fullstack-spa | /teams/$teamId | src/js/web/src/routes/_app/teams/$teamId/index.tsx:22 |
|  | litestar-fullstack-spa | /teams/$teamId/invitations/$invitationId/accept | src/js/web/src/routes/_app/teams/$teamId/invitations/$invitationId/accept.tsx:15 |
| superuser layout guard | litestar-fullstack-spa | /_app/admin | src/js/web/src/routes/_app/admin.tsx:4 |
|  | litestar-fullstack-spa | /admin | src/js/web/src/routes/_app/admin/index.tsx:7 |
|  | litestar-fullstack-spa | /admin/users | src/js/web/src/routes/_app/admin/users/index.tsx:6 |
|  | litestar-fullstack-spa | /admin/users/$userId | src/js/web/src/routes/_app/admin/users/$userId.tsx:13 |
|  | litestar-fullstack-spa | /admin/teams | src/js/web/src/routes/_app/admin/teams/index.tsx:6 |
|  | litestar-fullstack-spa | /admin/teams/$teamId | src/js/web/src/routes/_app/admin/teams/$teamId.tsx:13 |
|  | litestar-fullstack-spa | /admin/audit | src/js/web/src/routes/_app/admin/audit.tsx:6 |
|  | litestar-fullstack-spa | /admin/queues | src/js/web/src/routes/_app/admin/queues.tsx:20 |

### email

| module | template | rendered_by | at |
| --- | --- | --- | --- |
| @litestar-spa/email-templates | src/js/templates/src/emails/email-verification.tsx | src/py/app/lib/email/service.py::AppEmailService.send_verification_email | src/py/app/lib/email/service.py:121 |
| @litestar-spa/email-templates | src/js/templates/src/emails/welcome.tsx | src/py/app/lib/email/service.py::AppEmailService.send_welcome_email | src/py/app/lib/email/service.py:144 |
| @litestar-spa/email-templates | src/js/templates/src/emails/password-reset.tsx | src/py/app/lib/email/service.py::AppEmailService.send_password_reset_email | src/py/app/lib/email/service.py:172 |
| @litestar-spa/email-templates | src/js/templates/src/emails/password-reset-confirmation.tsx | src/py/app/lib/email/service.py::AppEmailService.send_password_reset_confirmation_email | src/py/app/lib/email/service.py:195 |
| @litestar-spa/email-templates | src/js/templates/src/emails/team-invitation.tsx | src/py/app/lib/email/service.py::AppEmailService.send_team_invitation_email | src/py/app/lib/email/service.py:221 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| app | src/py/app/__main__.py::run_cli | src/py/app/__main__.py:37 | console script `app` declared in pyproject.toml:48 |
| app | src/py/app/server/asgi.py::create_app | src/py/app/server/asgi.py:9 | LITESTAR_APP ASGI application factory |
| app | manage.py::start_app | manage.py:4 | Django-style convenience wrapper invoking run_cli |
| app | src/py/app/db/migrations/env.py | src/py/app/db/migrations/env.py:87 | Alembic migration runner |
| litestar-fullstack-spa | src/js/web/src/main.tsx | src/js/web/src/main.tsx:62 | React SPA root mounted by src/js/web/index.html:14 |
| @litestar-spa/email-templates | src/js/templates/build-emails.ts::buildTemplates | src/js/templates/build-emails.ts:40 | Bun script rendering React Email templates to static HTML |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| app | app users create-user | src/py/app/cli/commands.py::create_user | src/py/app/cli/commands.py:44 |
| app | app users promote-to-superuser | src/py/app/cli/commands.py::promote_to_superuser | src/py/app/cli/commands.py:93 |
| app | app users create-roles | src/py/app/cli/commands.py::create_default_roles | src/py/app/cli/commands.py:112 |

### job

| module | what | symbol | at |
| --- | --- | --- | --- |
| app | email.send_verification on queue emails | src/py/app/domain/accounts/jobs/_email.py::send_verification_email_task | src/py/app/domain/accounts/jobs/_email.py:23 |
| app | email.send_password_reset on queue emails | src/py/app/domain/accounts/jobs/_email.py::send_password_reset_email_task | src/py/app/domain/accounts/jobs/_email.py:53 |
| app | email.send_password_reset_confirmation on queue emails | src/py/app/domain/accounts/jobs/_email.py::send_password_reset_confirmation_email_task | src/py/app/domain/accounts/jobs/_email.py:88 |
| app | email.send_welcome on queue emails | src/py/app/domain/accounts/jobs/_email.py::send_welcome_email_task | src/py/app/domain/accounts/jobs/_email.py:118 |
| app | email.send_team_invitation on queue emails | src/py/app/domain/accounts/jobs/_email.py::send_team_invitation_email_task | src/py/app/domain/accounts/jobs/_email.py:144 |
| app | reports.export_team_summary on queue reports | src/py/app/domain/system/jobs/_report.py::export_team_summary | src/py/app/domain/system/jobs/_report.py:67 |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| app | accounts.refresh_oauth_tokens (cron */15 * * * * on maintenance) | src/py/app/domain/accounts/jobs/_oauth_refresh.py::refresh_oauth_tokens | src/py/app/domain/accounts/jobs/_oauth_refresh.py:91 | */15 * * * * |
| app | system.cleanup_auth_tokens (cron 0 * * * * on maintenance) | src/py/app/domain/system/jobs/_maintenance.py::cleanup_auth_tokens | src/py/app/domain/system/jobs/_maintenance.py:43 | 0 * * * * |
| app | system.scheduler_canary (cron */5 * * * * on maintenance) | src/py/app/domain/system/jobs/_maintenance.py::scheduler_canary | src/py/app/domain/system/jobs/_maintenance.py:62 | */5 * * * * |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| app | src/py/app/server/core.py::ApplicationCore.on_app_init | src/py/app/server/core.py:184 | during Litestar app initialization |
| app | src/py/app/server/core.py::ApplicationCore.on_cli_init | src/py/app/server/core.py:174 | during Litestar CLI initialization |
| app | src/py/app/server/core.py::build_mcp_audit_hooks | src/py/app/server/core.py:58 | before and after every MCP tool call |
| app | src/py/app/domain/accounts/security/_authorization.py::RoleResolver.resolve | src/py/app/domain/accounts/security/_authorization.py:55 | when resolving global and tenant roles for an authenticated principal |
| app | src/py/app/domain/accounts/security/_authorization.py::require_application_access | src/py/app/domain/accounts/security/_authorization.py:122 | guard on all domain routes, queue stream, and MCP endpoints |
| app | src/py/app/lib/settings.py::QueueSettings._authorize_queue_stream_channel | src/py/app/lib/settings.py:304 | authorizing SSE/WebSocket queue stream subscriptions |
| litestar-fullstack-spa | src/js/web/src/lib/api-client.ts::configureApiClient | src/js/web/src/lib/api-client.ts:89 | request CSRF injection and 401/403 error interception |
| litestar-fullstack-spa | src/js/web/src/routes/_app.tsx | src/js/web/src/routes/_app.tsx:7 | beforeLoad auth check redirecting unauthenticated users to /login |
| litestar-fullstack-spa | src/js/web/src/routes/_app/admin.tsx | src/js/web/src/routes/_app/admin.tsx:5 | beforeLoad superuser check redirecting non-superusers to /home |

### test

| module | at | runner |
| --- | --- | --- |
| app | src/py/tests/integration/accounts/routes/test_access.py | pytest |
| app | src/py/tests/integration/accounts/routes/test_api_key.py | pytest |
| app | src/py/tests/integration/accounts/routes/test_mfa.py | pytest |
| app | src/py/tests/integration/accounts/routes/test_oauth.py | pytest |
| app | src/py/tests/integration/accounts/routes/test_passkey.py | pytest |
| app | src/py/tests/integration/accounts/routes/test_profile_avatar.py | pytest |
| app | src/py/tests/integration/accounts/routes/test_users.py | pytest |
| app | src/py/tests/integration/accounts/security/test_stores.py | pytest |
| app | src/py/tests/integration/accounts/services/test_user_service.py | pytest |
| app | src/py/tests/integration/asyncapi/test_asyncapi_channels.py | pytest |
| app | src/py/tests/integration/mcp/test_mcp_jsonrpc.py | pytest |
| app | src/py/tests/integration/queues/test_postgres_queues.py | pytest |
| app | src/py/tests/integration/system/routes/test_health.py | pytest |
| app | src/py/tests/integration/system/routes/test_health_resilience.py | pytest |
| app | src/py/tests/integration/teams/routes/test_invitations.py | pytest |
| app | src/py/tests/integration/teams/routes/test_members.py | pytest |
| app | src/py/tests/integration/teams/routes/test_teams.py | pytest |
| app | src/py/tests/integration/teams/services/test_team_service.py | pytest |
| app | src/py/tests/integration/test_email_urls.py | pytest |
| app | src/py/tests/unit/accounts/test_accounts_controllers.py | pytest |
| app | src/py/tests/unit/accounts/test_accounts_services.py | pytest |
| app | src/py/tests/unit/accounts/test_authorization_resolver.py | pytest |
| app | src/py/tests/unit/accounts/test_security_accounts.py | pytest |
| app | src/py/tests/unit/accounts/test_security_config.py | pytest |
| app | src/py/tests/unit/accounts/test_security_conformance.py | pytest |
| app | src/py/tests/unit/accounts/test_security_stores.py | pytest |
| app | src/py/tests/unit/admin/test_dashboard_and_queue.py | pytest |
| app | src/py/tests/unit/domain/test_jobs.py | pytest |
| app | src/py/tests/unit/lib/test_email_service.py | pytest |
| app | src/py/tests/unit/lib/test_exceptions.py | pytest |
| app | src/py/tests/unit/lib/test_log.py | pytest |
| app | src/py/tests/unit/lib/test_mcp.py | pytest |
| app | src/py/tests/unit/lib/test_queues.py | pytest |
| app | src/py/tests/unit/lib/test_schema.py | pytest |
| app | src/py/tests/unit/lib/test_settings.py | pytest |
| app | src/py/tests/unit/lib/test_storage.py | pytest |
| app | src/py/tests/unit/models/test_team_service_utils.py | pytest |
| app | src/py/tests/unit/system/test_system_controller.py | pytest |
| app | src/py/tests/unit/tags/test_tags.py | pytest |
| app | src/py/tests/unit/teams/test_guards.py | pytest |
| app | src/py/tests/unit/teams/test_team_service.py | pytest |
| app | src/py/tests/unit/test_cli.py | pytest |
| app | src/py/tests/unit/test_core_foundation.py | pytest |
| app | src/py/tests/unit/utils/test_env.py | pytest |
| litestar-fullstack-spa | src/js/web/tests/components/admin/audit-log-table.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/auth/auth-form.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/auth/user-login-form.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/auth/user-signup-form.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/mfa/mfa-disable-dialog.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/profile/avatar-section.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/queues/queue-activity-monitor.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/settings/api-keys-section.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/settings/passkeys-section.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/teams/create-team-form.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/teams/team-list.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/ui/data-table.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/components/ui/password-strength.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/lib/api-client.test.ts | vitest |
| litestar-fullstack-spa | src/js/web/tests/lib/auth.test.ts | vitest |
| litestar-fullstack-spa | src/js/web/tests/lib/avatar.test.ts | vitest |
| litestar-fullstack-spa | src/js/web/tests/lib/validation.test.ts | vitest |
| litestar-fullstack-spa | src/js/web/tests/routes/_app/admin.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/routes/_app/home.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/routes/_app/teams/$teamId/index.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/routes/_app/teams/$teamId/invitations/$invitationId/accept.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/routes/_public/auth/github/callback.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/routes/_public/forgot-password.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/routes/_public/reset-password.test.tsx | vitest |
| litestar-fullstack-spa | src/js/web/tests/routes/_public/verify-email.test.tsx | vitest |

## 10. Routes and their callers

| kind | module | method | path | caller | handler | via |
| --- | --- | --- | --- | --- | --- | --- |
|  | litestar-fullstack-spa | GET | /api/config/auth | src/js/web/src/lib/api/hooks/auth.ts:8 | src/py/app/domain/system/controllers/_system.py::SystemController.get_auth_config | publicAuthConfigOptions |
|  | litestar-fullstack-spa | POST | /api/access/step-up/{action} | src/js/web/src/lib/api/hooks/auth.ts:15 |  | securityStepUpMutation |
|  | litestar-fullstack-spa | POST | /api/access/login | src/js/web/src/lib/auth.ts:78 |  | localSessionLogin |
|  | litestar-fullstack-spa | POST | /api/access/logout | src/js/web/src/lib/auth.ts:190 |  | localSessionLogout |
|  | litestar-fullstack-spa | GET | /api/me | src/js/web/src/lib/auth.ts:106 | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_profile | accountProfile |
|  | litestar-fullstack-spa | GET | /api/me | src/js/web/src/lib/auth.ts:176 | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_profile | accountProfile |
|  | litestar-fullstack-spa | GET | /api/me | src/js/web/src/lib/auth.ts:199 | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_profile | accountProfile |
|  | litestar-fullstack-spa | POST | /api/access/passkeys/authentication/options | src/js/web/src/lib/auth.ts:136 |  | passkeyAuthenticationOptions |
|  | litestar-fullstack-spa | POST | /api/access/passkeys/authentication/verify | src/js/web/src/lib/auth.ts:146 |  | passkeyAuthenticationVerify |
| browser redirect | litestar-fullstack-spa | GET | /api/auth/oauth/github/login | src/js/web/src/components/auth/github-signin-button.tsx:18 |  |  |
|  | litestar-fullstack-spa | POST | /api/access/register | src/js/web/src/components/auth/user-signup-form.tsx:42 |  | localRegisterMutation |
|  | litestar-fullstack-spa | POST | /api/access/login/mfa | src/js/web/src/routes/_public/mfa-challenge.tsx:31 |  | localSessionMfaLoginMutation |
|  | litestar-fullstack-spa | POST | /api/access/password/recovery | src/js/web/src/routes/_public/forgot-password.tsx:39 |  | localPasswordRecoveryMutation |
|  | litestar-fullstack-spa | POST | /api/access/password/reset | src/js/web/src/routes/_public/reset-password.tsx:65 |  | localPasswordResetMutation |
|  | litestar-fullstack-spa | POST | /api/access/verification/confirm | src/js/web/src/routes/_public/verify-email.tsx:36 |  | localVerificationConfirmMutation |
|  | litestar-fullstack-spa | POST | /api/access/mfa/totp/enroll | src/js/web/src/components/mfa/mfa-setup-dialog.tsx:55 |  | mfaEnrollTotpMutation |
|  | litestar-fullstack-spa | POST | /api/access/mfa/totp/verify | src/js/web/src/components/mfa/mfa-setup-dialog.tsx:56 |  | mfaVerifyTotpEnrollmentMutation |
|  | litestar-fullstack-spa | POST | /api/access/mfa/totp/{method_id}/remove | src/js/web/src/components/mfa/mfa-disable-dialog.tsx:23 |  | mfaRemoveTotpMutation |
|  | litestar-fullstack-spa | POST | /api/access/mfa/recovery-codes/replace | src/js/web/src/components/profile/mfa-section.tsx:59 |  | mfaReplaceRecoveryCodesMutation |
|  | litestar-fullstack-spa | GET | /api/access/passkeys | src/js/web/src/components/settings/passkeys-section.tsx:25 |  | passkeyListOptions |
|  | litestar-fullstack-spa | POST | /api/access/passkeys/registration/options | src/js/web/src/components/settings/passkeys-section.tsx:26 |  | passkeyRegistrationOptionsMutation |
|  | litestar-fullstack-spa | POST | /api/access/passkeys/registration/verify | src/js/web/src/components/settings/passkeys-section.tsx:27 |  | passkeyRegistrationVerifyMutation |
|  | litestar-fullstack-spa | POST | /api/access/passkeys/{credential_id}/remove | src/js/web/src/components/settings/passkeys-section.tsx:28 |  | passkeyRemoveMutation |
|  | litestar-fullstack-spa | GET | /api/me/api-keys | src/js/web/src/components/settings/api-keys-section.tsx:16 | src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.list_api_keys | listApiKeysOptions |
|  | litestar-fullstack-spa | POST | /api/me/api-keys | src/js/web/src/components/settings/api-keys-section.tsx:17 | src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.create_api_key | createApiKeyMutation |
|  | litestar-fullstack-spa | POST | /api/me/api-keys/{key_id:str}/rotate | src/js/web/src/components/settings/api-keys-section.tsx:18 | src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.rotate_api_key | rotateApiKeyMutation |
|  | litestar-fullstack-spa | DELETE | /api/me/api-keys/{key_id:str} | src/js/web/src/components/settings/api-keys-section.tsx:19 | src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.revoke_api_key | revokeApiKeyMutation |
|  | litestar-fullstack-spa | POST | /api/me/avatar | src/js/web/src/lib/api/hooks/profile.ts:9 | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.upload_avatar | accountAvatarUploadMutation |
|  | litestar-fullstack-spa | DELETE | /api/me/avatar | src/js/web/src/lib/api/hooks/profile.ts:21 | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.delete_avatar | accountAvatarDeleteMutation |
| img src via user.avatarUrl | litestar-fullstack-spa | GET | /api/me/avatar | src/js/web/src/components/user-avatar.tsx:31 | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_avatar |  |
|  | litestar-fullstack-spa | GET | /api/teams | src/js/web/src/components/app-sidebar.tsx:41 | src/py/app/domain/teams/controllers/_team.py::TeamController.list_teams | listTeamsOptions |
|  | litestar-fullstack-spa | GET | /api/teams | src/js/web/src/components/teams/team-list.tsx:45 | src/py/app/domain/teams/controllers/_team.py::TeamController.list_teams | listTeamsOptions |
|  | litestar-fullstack-spa | GET | /api/teams | src/js/web/src/routes/_app/home.tsx:16 | src/py/app/domain/teams/controllers/_team.py::TeamController.list_teams | listTeamsOptions |
|  | litestar-fullstack-spa | POST | /api/teams | src/js/web/src/components/teams/create-team-form.tsx:27 | src/py/app/domain/teams/controllers/_team.py::TeamController.create_team | createTeamMutation |
|  | litestar-fullstack-spa | GET | /api/tags | src/js/web/src/components/teams/create-team-form.tsx:31 | src/py/app/domain/tags/controllers/_tag.py::TagController.list_tags | listTagsOptions |
|  | litestar-fullstack-spa | GET | /api/teams/{team_id:uuid} | src/js/web/src/routes/_app/teams/$teamId/index.tsx:31 | src/py/app/domain/teams/controllers/_team.py::TeamController.get_team | getTeamOptions |
|  | litestar-fullstack-spa | GET | /api/teams/{team_id:uuid} | src/js/web/src/routes/_app/teams/$teamId/invitations/$invitationId/accept.tsx:75 | src/py/app/domain/teams/controllers/_team.py::TeamController.get_team | getTeamOptions |
|  | litestar-fullstack-spa | GET | /api/teams/{team_id:uuid}/invitations | src/js/web/src/routes/_app/teams/$teamId/index.tsx:34 | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.list_team_invitations | listTeamInvitationsOptions |
|  | litestar-fullstack-spa | POST | /api/teams/{team_id:uuid}/invitations | src/js/web/src/components/teams/invite-member-dialog.tsx:53 | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.create_team_invitation | createTeamInvitationMutation |
|  | litestar-fullstack-spa | DELETE | /api/teams/{team_id:uuid}/invitations/{invitation_id:uuid} | src/js/web/src/routes/_app/teams/$teamId/index.tsx:53 | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.delete_team_invitation | deleteTeamInvitationMutation |
|  | litestar-fullstack-spa | DELETE | /api/teams/{team_id:uuid}/members | src/js/web/src/routes/_app/teams/$teamId/index.tsx:46 | src/py/app/domain/teams/controllers/_team_member.py::TeamMemberController.remove_member_from_team | removeMemberFromTeamMutation |
|  | litestar-fullstack-spa | POST | /api/teams/{team_id:uuid}/invitations/{invitation_id:uuid}/accept | src/js/web/src/routes/_app/teams/$teamId/invitations/$invitationId/accept.tsx:80 | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.accept_team_invitation | acceptTeamInvitationMutation |
|  | litestar-fullstack-spa | POST | /api/teams/{team_id:uuid}/invitations/{invitation_id:uuid}/reject | src/js/web/src/routes/_app/teams/$teamId/invitations/$invitationId/accept.tsx:98 | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.reject_team_invitation | rejectTeamInvitationMutation |
|  | litestar-fullstack-spa | GET | /api/admin/dashboard/stats | src/js/web/src/components/admin/stats-cards.tsx:7 | src/py/app/domain/admin/controllers/_dashboard.py::DashboardController.get_stats | getDashboardStatsOptions |
|  | litestar-fullstack-spa | GET | /api/admin/dashboard/activity | src/js/web/src/components/admin/recent-activity.tsx:7 | src/py/app/domain/admin/controllers/_dashboard.py::DashboardController.get_activity | getRecentActivityOptions |
|  | litestar-fullstack-spa | GET | /api/admin/users/ | src/js/web/src/components/admin/user-table.tsx:19 | src/py/app/domain/admin/controllers/_user.py::AdminUsersController.list_users | adminListUsersOptions |
|  | litestar-fullstack-spa | GET | /api/admin/users/{user_id:uuid} | src/js/web/src/routes/_app/admin/users/$userId.tsx:25 | src/py/app/domain/admin/controllers/_user.py::AdminUsersController.get_user | adminGetUserOptions |
|  | litestar-fullstack-spa | PATCH | /api/admin/users/{user_id:uuid} | src/js/web/src/routes/_app/admin/users/$userId.tsx:29 | src/py/app/domain/admin/controllers/_user.py::AdminUsersController.update_user | adminUpdateUserMutation |
|  | litestar-fullstack-spa | GET | /api/admin/teams/ | src/js/web/src/components/admin/team-table.tsx:19 | src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.list_teams | adminListTeamsOptions |
|  | litestar-fullstack-spa | GET | /api/admin/teams/{team_id:uuid} | src/js/web/src/routes/_app/admin/teams/$teamId.tsx:25 | src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.get_team | adminGetTeamOptions |
|  | litestar-fullstack-spa | PATCH | /api/admin/teams/{team_id:uuid} | src/js/web/src/routes/_app/admin/teams/$teamId.tsx:29 | src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.update_team | adminUpdateTeamMutation |
|  | litestar-fullstack-spa | GET | /api/admin/audit/ | src/js/web/src/components/admin/audit-log-table.tsx:24 | src/py/app/domain/admin/controllers/_audit.py::AuditController.list_logs | adminListAuditLogsOptions |
|  | litestar-fullstack-spa | GET | /api/admin/queues/tasks | src/js/web/src/routes/_app/admin/queues.tsx:43 | src/py/app/domain/admin/controllers/_queue.py::AdminQueueController.list_tasks | adminListQueueTasksOptions |
|  | litestar-fullstack-spa | POST | /api/admin/queues/tasks/{task_id:str}/cancel | src/js/web/src/routes/_app/admin/queues.tsx:55 | src/py/app/domain/admin/controllers/_queue.py::AdminQueueController.cancel_task | adminCancelQueueTaskMutation |
| AsyncAPI typed realtime stream (WS with SSE fallback) | litestar-fullstack-spa | WS | /api/queues/events | src/js/web/src/components/queues/queue-activity-monitor.tsx:99 |  |  |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | postgresql | SELECT 1 database health probe | src/py/app/domain/system/controllers/_system.py:85 |
| POST | /login/oauth/access_token | github.oauth | refreshes expiring GitHub OAuth2 tokens via httpx.AsyncClient | src/py/app/domain/accounts/jobs/_oauth_refresh.py:147 |
|  |  | github.oauth | OAuth2 authorization code sign-in and account linking via GitHubOAuthProvider | src/py/app/domain/accounts/security/_config.py:405 |
|  |  | SMTP mail server | sends transactional HTML/text emails when EMAIL_BACKEND=smtp | src/py/app/lib/email/service.py:98 |
|  |  | resend | sends transactional HTML/text emails via Resend API when EMAIL_BACKEND=resend | src/py/app/lib/email/service.py:98 |
|  |  | aws.s3 | uploads validated profile avatar bytes to S3 uploads bucket via obstore | src/py/app/domain/accounts/services/_user.py:450 |
|  |  | aws.s3 | fetches profile avatar bytes from S3 uploads bucket | src/py/app/domain/accounts/controllers/_profile.py:163 |
|  |  | aws.s3 | deletes orphaned or removed avatar objects from S3 uploads bucket | src/py/app/domain/accounts/services/_user.py:456 |
| PUT | /uploads | RustFS | initializes the local uploads bucket in RustFS via curl --aws-sigv4 | tools/deploy/docker/docker-compose.infra.yml:88 |
| GET |  | Google Fonts | loads Inter and Syne web font stylesheets in the browser | src/js/web/index.html:9 |
|  |  | GitHub Container Registry | copies pinned uv binary from ghcr.io/astral-sh/uv:0.13.8 | tools/deploy/docker/Dockerfile.distroless:20 |
|  |  | google-container-registry | pulls gcr.io/distroless/cc-debian12:nonroot base image | tools/deploy/docker/Dockerfile.distroless:8 |
|  |  | docker-hub | pulls python:3.13-slim-bookworm and oven/bun:1.4.5 base images | tools/deploy/docker/Dockerfile:24 |
| GET |  | github | downloads PyApp v0.14.0 release tarball for standalone packaging | tools/post_builds.py:50 |
|  |  | railway | deploys application and worker containers via Railway CLI | tools/deploy/railway/deploy.sh:175 |
|  |  | kubernetes | applies rendered Kubernetes manifests via kubectl | tools/deploy/k8s/deploy.py:42 |
|  |  | github.pages | publishes built Sphinx docs to gh-pages branch | .github/workflows/docs.yaml:51 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgres/user_account | PostgreSQL table | src/py/app/db/models/_user.py:24, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:252 | entità | src/py/app/domain/accounts/security/_account.py::AccountStore, src/py/app/domain/accounts/controllers/_profile.py::ProfileController.update_profile, src/py/app/domain/accounts/controllers/_profile.py::ProfileController.remove_account, src/py/app/domain/accounts/services/_user.py::UserService.upload_avatar, src/py/app/domain/accounts/controllers/_user.py::UserController.create_user, src/py/app/domain/admin/controllers/_user.py::AdminUsersController.update_user, src/py/app/cli/commands.py::_create_user_async | src/py/app/domain/accounts/security/_account.py::AccountStore.find_for_login, src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_profile, src/py/app/domain/admin/controllers/_user.py::AdminUsersController.list_users, src/py/app/domain/admin/services/_dashboard.py |
| postgres/role | PostgreSQL table | src/py/app/db/models/_role.py:13, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:207 | entità | src/py/app/domain/accounts/controllers/_role.py::RoleController.create_role, src/py/app/cli/commands.py::load_database_fixtures | src/py/app/domain/accounts/controllers/_role.py::RoleController.list_roles, src/py/app/domain/accounts/services/_role.py |
| postgres/user_account_role | PostgreSQL association table | src/py/app/db/models/_user_role.py:18, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:609 | entità | src/py/app/domain/accounts/controllers/_role.py::RoleController.assign_role, src/py/app/domain/accounts/controllers/_role.py::RoleController.revoke_role, src/py/app/cli/commands.py::_create_default_roles_async | src/py/app/domain/accounts/security/_authorization.py::RoleResolver.resolve |
| postgres/user_account_oauth | PostgreSQL table | src/py/app/db/models/_oauth_account.py:17, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:582 | entità | src/py/app/domain/accounts/security/_oauth.py::OAuthAccountStore, src/py/app/domain/accounts/jobs/_oauth_refresh.py::run_refresh_oauth_tokens | src/py/app/domain/accounts/security/_oauth.py::OAuthAccountStore, src/py/app/domain/accounts/jobs/_oauth_refresh.py::run_refresh_oauth_tokens |
| postgres/app_store | PostgreSQL key-value store for sessions and rate limiting | src/py/app/db/models/_security.py:21, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:67 | entità | src/py/app/domain/accounts/security/_config.py::build_session_store, src/py/app/domain/accounts/security/_rate_limit.py::build_rate_limiter, src/py/app/domain/system/jobs/_maintenance.py::_delete_expired_store_entries | src/py/app/domain/accounts/security/_config.py::build_session_store, src/py/app/domain/accounts/security/_rate_limit.py::build_rate_limiter |
| postgres/auth_session | PostgreSQL table | src/py/app/db/models/_security.py:27, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:513 | entità | src/py/app/domain/accounts/security/_account.py::AccountStore, src/py/app/domain/accounts/services/_user.py::UserService.set_password, src/py/app/domain/system/jobs/_maintenance.py::_delete_expired_rows | src/py/app/domain/accounts/security/_account.py::AccountStore |
| postgres/auth_purpose_token | PostgreSQL table | src/py/app/db/models/_security.py:54, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:485 | entità | src/py/app/domain/accounts/security/_account.py::AccountStore, src/py/app/domain/system/jobs/_maintenance.py::_delete_expired_rows | src/py/app/domain/accounts/security/_account.py::AccountStore |
| postgres/auth_mfa_factor | PostgreSQL table | src/py/app/db/models/_security.py:81, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:333 | entità | src/py/app/domain/accounts/security/_mfa.py::MFAFactorStore | src/py/app/domain/accounts/security/_mfa.py::MFAFactorStore |
| postgres/auth_mfa_recovery_code | PostgreSQL table | src/py/app/db/models/_security.py:114, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:383 | entità | src/py/app/domain/accounts/security/_mfa.py::MFAFactorStore | src/py/app/domain/accounts/security/_mfa.py::MFAFactorStore |
| postgres/auth_mfa_login_challenge | PostgreSQL table | src/py/app/db/models/_security.py:133, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:362 | entità | src/py/app/domain/accounts/security/_mfa.py::MFAChallengeStore, src/py/app/domain/system/jobs/_maintenance.py::_delete_expired_rows | src/py/app/domain/accounts/security/_mfa.py::MFAChallengeStore |
| postgres/auth_step_up_grant | PostgreSQL table | src/py/app/db/models/_security.py:152, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:81 | entità | src/py/app/domain/accounts/security/_mfa.py::StepUpGrantStore, src/py/app/domain/system/jobs/_maintenance.py::_delete_expired_rows | src/py/app/domain/accounts/security/_mfa.py::StepUpGrantStore |
| postgres/auth_passkey | PostgreSQL table | src/py/app/db/models/_security.py:170, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:434 | entità | src/py/app/domain/accounts/security/_passkey.py::PasskeyStore | src/py/app/domain/accounts/security/_passkey.py::PasskeyStore |
| postgres/auth_passkey_challenge | PostgreSQL table | src/py/app/db/models/_security.py:198, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:461 | entità | src/py/app/domain/accounts/security/_passkey.py::PasskeyStore, src/py/app/domain/system/jobs/_maintenance.py::_delete_expired_rows | src/py/app/domain/accounts/security/_passkey.py::PasskeyStore |
| postgres/auth_oauth_transaction | PostgreSQL table | src/py/app/db/models/_security.py:221, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:401 | entità | src/py/app/domain/accounts/security/_oauth.py::OAuthTransactionStore, src/py/app/domain/system/jobs/_maintenance.py::_delete_expired_rows | src/py/app/domain/accounts/security/_oauth.py::OAuthTransactionStore |
| postgres/auth_api_key | PostgreSQL table | src/py/app/db/models/_security.py:252, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:304 | entità | src/py/app/domain/accounts/security/_api_key.py::APIKeyStore, src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.create_api_key, src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.rotate_api_key, src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.revoke_api_key | src/py/app/domain/accounts/security/_api_key.py::APIKeyStore, src/py/app/domain/accounts/security/_api_key.py::APIKeyIdentityResolver, src/py/app/domain/accounts/controllers/_api_key.py::ApiKeyController.list_api_keys |
| postgres/team | PostgreSQL table | src/py/app/db/models/_team.py:19, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:236 | entità | src/py/app/domain/teams/controllers/_team.py::TeamController.create_team, src/py/app/domain/teams/controllers/_team.py::TeamController.update_team, src/py/app/domain/teams/controllers/_team.py::TeamController.delete_team, src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.update_team, src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.delete_team | src/py/app/domain/teams/controllers/_team.py::TeamController.list_teams, src/py/app/domain/teams/controllers/_team.py::TeamController.get_team, src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.list_teams, src/py/app/domain/system/jobs/_report.py::run_export_team_summary |
| postgres/team_member | PostgreSQL table | src/py/app/db/models/_team_member.py:19, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:558 | entità | src/py/app/domain/teams/controllers/_team_member.py::TeamMemberController.add_member_to_team, src/py/app/domain/teams/controllers/_team_member.py::TeamMemberController.remove_member_from_team, src/py/app/domain/teams/controllers/_team_member.py::TeamMemberController.update_team_member, src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.accept_team_invitation | src/py/app/domain/accounts/security/_authorization.py::RoleResolver.resolve, src/py/app/domain/system/jobs/_report.py::run_export_team_summary |
| postgres/team_invitation | PostgreSQL table | src/py/app/db/models/_team_invitation.py:18, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:540 | entità | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.create_team_invitation, src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.delete_team_invitation, src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.accept_team_invitation, src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.reject_team_invitation | src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.list_team_invitations |
| postgres/tag | PostgreSQL table | src/py/app/db/models/_tag.py:19, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:222 | entità | src/py/app/domain/tags/controllers/_tag.py::TagController.create_tag, src/py/app/domain/tags/controllers/_tag.py::TagController.update_tag, src/py/app/domain/tags/controllers/_tag.py::TagController.delete_tag | src/py/app/domain/tags/controllers/_tag.py::TagController.list_tags, src/py/app/domain/tags/controllers/_tag.py::TagController.get_tag |
| postgres/team_tag | PostgreSQL association table | src/py/app/db/models/_team_tag.py:6, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:575 | entità | src/py/app/domain/teams/services/_team.py | src/py/app/domain/system/jobs/_report.py::run_export_team_summary |
| postgres/audit_log | PostgreSQL table | src/py/app/db/models/_audit_log.py:17, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:280 | entità | src/py/app/domain/accounts/security/_audit.py::AuditLogEventSink.emit, src/py/app/domain/admin/controllers/_user.py::AdminUsersController.update_user, src/py/app/domain/admin/controllers/_user.py::AdminUsersController.delete_user, src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.update_team, src/py/app/domain/admin/controllers/_team.py::AdminTeamsController.delete_team, src/py/app/server/core.py::build_mcp_audit_hooks | src/py/app/domain/admin/controllers/_audit.py::AuditController.list_logs, src/py/app/domain/admin/controllers/_dashboard.py::DashboardController.get_activity |
| postgres/queue_task | PostgreSQL litestar-queues task table | src/py/app/db/models/_queues.py:12, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:116 | coda | src/py/app/domain/accounts/security/_config.py::build_notification_handler, src/py/app/domain/teams/controllers/_team_invitation.py::TeamInvitationController.create_team_invitation, src/py/app/domain/system/controllers/_queue.py::UserQueueController.enqueue_team_report, src/py/app/domain/admin/controllers/_queue.py::AdminQueueController.cancel_task | src/py/app/domain/admin/controllers/_queue.py::AdminQueueController.list_tasks, src/py/app/domain/system/controllers/_queue.py::UserQueueController.list_my_tasks, src/py/app/domain/system/controllers/_system.py::SystemController._probe_queue, src/py/app/lib/settings.py::QueueSettings._is_task_requester |
| postgres/queue_task_event_history | PostgreSQL litestar-queues event history table | src/py/app/db/models/_queues.py:6, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:155 | entità | src/py/app/lib/settings.py::QueueSettings._backend_config | src/py/app/lib/settings.py::QueueSettings._events_config |
| postgres/queue_maintenance | PostgreSQL litestar-queues maintenance lease table | src/py/app/db/models/_queues.py:9, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:105 | entità | src/py/app/lib/settings.py::QueueSettings._backend_config | src/py/app/lib/settings.py::QueueSettings._backend_config |
| postgres/queue_task_reservation | PostgreSQL litestar-queues reservation table | src/py/app/db/models/_queues.py:15, src/py/app/db/migrations/versions/2026-11-28_initial_35c8b934d863.py:196 | entità | src/py/app/lib/settings.py::QueueSettings._backend_config | src/py/app/lib/settings.py::QueueSettings._backend_config |
| s3/uploads | S3 object storage bucket (RustFS locally) | src/py/app/lib/storage.py:22, tools/deploy/docker/docker-compose.infra.yml:83 | database | src/py/app/domain/accounts/services/_user.py::UserService.upload_avatar, src/py/app/domain/accounts/services/_user.py::UserService.remove_avatar | src/py/app/domain/accounts/controllers/_profile.py::ProfileController.get_avatar |
| cookies/app-session | HTTP-only session cookie (or __Host-app-session when COOKIE_SECURE=true) | src/py/app/domain/accounts/security/_config.py:139 | entità | src/py/app/domain/accounts/security/_config.py::build_session_middleware | src/py/app/domain/accounts/security/_config.py::build_session_middleware |
| cookies/app-binding | Session binding cookie (or __Host-app-binding when COOKIE_SECURE=true) | src/py/app/domain/accounts/security/_config.py:253 | entità | src/py/app/domain/accounts/security/_config.py::_build_local_auth | src/py/app/domain/accounts/security/_config.py::_build_local_auth |
| cookies/XSRF-TOKEN | CSRF double-submit cookie | src/py/app/domain/accounts/security/_config.py:159 | entità | src/py/app/domain/accounts/security/_config.py::build_csrf_config | src/js/web/src/lib/api-client.ts::configureApiClient |
| browser/auth-storage | localStorage Zustand auth persistence | src/js/web/src/lib/auth.ts:225 | entità | src/js/web/src/lib/auth.ts::useAuthStore | src/js/web/src/lib/auth.ts::useAuthStore |
| browser/theme | localStorage UI theme preference | src/js/web/src/lib/theme-context.tsx:19 | entità | src/js/web/src/lib/theme-context.tsx::ThemeProvider | src/js/web/src/lib/theme-context.tsx::ThemeProvider |
| browser/github_auth_redirect | sessionStorage post-OAuth redirect path | src/js/web/src/components/auth/github-signin-button.tsx:30 | entità | src/js/web/src/components/auth/github-signin-button.tsx | src/js/web/src/routes/_public/auth/github/callback.tsx:62 |
| files/static-email-html | compiled HTML email templates in src/py/app/server/static/email/ | src/js/templates/build-emails.ts:17, src/py/app/lib/email/service.py:52 | filesystem | src/js/templates/build-emails.ts::buildTemplate | src/py/app/lib/email/service.py::AppEmailService._load_template |
| files/static-web-bundle | compiled Vite SPA bundle in src/py/app/server/static/web/ | src/py/app/lib/settings.py:81 | filesystem | Makefile:245 | src/py/app/lib/settings.py::ViteSettings.get_config |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
|  | src/py/app/lib/settings.py:572 | SECRET_KEY | src/py/app/domain/accounts/security/_config.py:156, src/py/app/domain/accounts/security/_config.py:249, src/py/app/domain/accounts/security/_config.py:442 |
|  | src/py/app/lib/settings.py:96 | DATABASE_URL | src/py/app/lib/settings.py:124 |
|  | src/py/app/lib/settings.py:569 | APP_URL | src/py/app/lib/email/service.py:63, src/py/app/domain/teams/controllers/_team_invitation.py:67, src/py/app/domain/accounts/security/_config.py:411 |
|  | src/py/app/lib/settings.py:474 | LITESTAR_HOST |  |
|  | src/py/app/lib/settings.py:475 | LITESTAR_PORT |  |
|  | src/py/app/lib/settings.py:570 | LITESTAR_DEBUG | src/py/app/server/core.py:193 |
|  | src/py/app/lib/settings.py:479 | LITESTAR_TRUSTED_PROXIES | src/py/app/server/core.py:210, src/py/app/domain/accounts/security/_config.py:244 |
|  | src/py/app/lib/settings.py:574 | ALLOWED_CORS_ORIGINS | src/py/app/lib/settings.py:597, src/py/app/domain/accounts/security/_config.py:455 |
|  | src/py/app/lib/settings.py:356, src/py/app/lib/settings.py:575 | COOKIE_SECURE | src/py/app/domain/accounts/security/_config.py:234 |
|  | src/py/app/lib/settings.py:357 | SESSION_MAX_AGE | src/py/app/domain/accounts/security/_config.py:140 |
|  | src/py/app/lib/settings.py:359 | PASSKEY_RP_ID | src/py/app/domain/accounts/security/_config.py:303 |
|  | src/py/app/lib/settings.py:362 | PASSKEY_ORIGINS | src/py/app/domain/accounts/security/_config.py:332 |
|  | src/py/app/lib/settings.py:364 | REGISTRATION_REQUIRE_VERIFICATION | src/py/app/domain/accounts/security/_config.py:261, src/py/app/domain/system/controllers/_system.py:78 |
|  | src/py/app/lib/settings.py:168 | QUEUES_PLACEMENT | src/py/app/lib/settings.py:249 |
|  | src/py/app/lib/settings.py:170 | QUEUES_MAX_CONCURRENCY | src/py/app/lib/settings.py:250 |
|  | src/py/app/lib/settings.py:172 | QUEUES_POLL_INTERVAL | src/py/app/lib/settings.py:252 |
|  | src/py/app/lib/settings.py:177 | QUEUES_STREAM_PATH | src/py/app/config.py:54, src/py/app/lib/settings.py:282 |
|  | src/py/app/lib/settings.py:371 | MCP_ENABLED | src/py/app/server/core.py:205, src/py/app/server/plugins.py:63 |
|  | src/py/app/lib/settings.py:372 | MCP_BASE_PATH | src/py/app/lib/settings.py:405 |
|  | src/py/app/lib/settings.py:501 | EMAIL_BACKEND | src/py/app/lib/settings.py:520 |
|  | src/py/app/lib/settings.py:504 | EMAIL_SMTP_HOST | src/py/app/lib/settings.py:522 |
|  | src/py/app/lib/settings.py:505 | EMAIL_SMTP_PORT | src/py/app/lib/settings.py:523 |
|  | src/py/app/lib/settings.py:506 | EMAIL_SMTP_USER | src/py/app/lib/settings.py:524 |
|  | src/py/app/lib/settings.py:507 | EMAIL_SMTP_PASSWORD | src/py/app/lib/settings.py:525 |
|  | src/py/app/lib/settings.py:511 | RESEND_API_KEY | src/py/app/lib/settings.py:531 |
|  | src/py/app/lib/settings.py:581 | GITHUB_OAUTH2_CLIENT_ID | src/py/app/domain/accounts/security/_config.py:406, src/py/app/domain/accounts/jobs/_oauth_refresh.py:113 |
|  | src/py/app/lib/settings.py:582 | GITHUB_OAUTH2_CLIENT_SECRET | src/py/app/domain/accounts/security/_config.py:407, src/py/app/domain/accounts/jobs/_oauth_refresh.py:113 |
|  | src/py/app/lib/settings.py:547 | STORAGE_S3_ENDPOINT | src/py/app/lib/storage.py:35 |
|  | src/py/app/lib/settings.py:548 | STORAGE_S3_ACCESS_KEY | src/py/app/lib/storage.py:43 |
|  | src/py/app/lib/settings.py:549 | STORAGE_S3_SECRET_KEY | src/py/app/lib/storage.py:44 |
|  | src/py/app/lib/settings.py:550 | STORAGE_S3_BUCKET | src/py/app/lib/storage.py:41 |
|  | src/py/app/lib/settings.py:426, src/py/app/lib/settings.py:579 | VITE_DEV_MODE | src/py/app/lib/settings.py:439 |
|  | src/js/web/src/main.tsx:20 | VITE_API_URL | src/js/web/src/main.tsx:20 |
| optional local env file loaded by python-dotenv | src/py/app/lib/settings.py:727 | .env |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | runner | scope | before | needs | in_daodan | configured_in | interactive | also_in | targets | env | from_docs | ports | port | port_in | surface | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | app |  |  | . | uv, run, --no-sync, --no-build, pytest, src/py/tests, -m, '', --cov=src/py/app, --cov-report=xml | ci | dichiarato | .github/workflows/ci.yaml:162 | pytest src/py/tests -m '' --cov=src/py/app --cov-report=xml | Runs the full Python unit and integration test suite in CI with coverage against pytest-databases Docker PostgreSQL and RustFS containers. | yes | pytest | integration | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:156"}, {"root": ".", "argv": ["make", "build-emails"], "declared_in": ".github/workflows/ci.yaml:159"}]` | `{"services": [{"name": "postgres", "at": "src/py/tests/conftest.py:48"}, {"name": "rustfs", "at": "src/py/tests/conftest.py:49"}], "tools": [{"name": "python", "at": ".github/workflows/ci.yaml:142"}, {"name": "uv", "at": ".github/workflows/ci.yaml:147"}, {"name": "bun", "at": ".github/workflows/ci.yaml:153"}, {"name": "docker", "at": "src/py/tests/conftest.py:47"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | app |  |  | . | make, test | project | dichiarato | Makefile:182 | test: | Runs the backend pytest test suite via the Makefile target. |  | pytest | integration |  | `{"services": [{"name": "postgres", "at": "src/py/tests/conftest.py:48"}, {"name": "rustfs", "at": "src/py/tests/conftest.py:49"}], "tools": [{"name": "uv", "at": "Makefile:184"}, {"name": "docker", "at": "src/py/tests/conftest.py:47"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | app |  | Makefile | . | uv, run, pytest, src/py/tests, --quiet | project | dichiarato | Makefile:184 | uv run pytest src/py/tests --quiet | Runs pytest over src/py/tests using pyproject.toml xdist and coverage options. |  | pytest | integration |  | `{"services": [{"name": "postgres", "at": "src/py/tests/conftest.py:48"}, {"name": "rustfs", "at": "src/py/tests/conftest.py:49"}], "tools": [{"name": "uv", "at": "Makefile:184"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | app |  |  | . | make, test-all | project | dichiarato | Makefile:188 | test-all: | Runs all backend pytest cases without marker filtering. |  | pytest | integration |  | `{"services": [{"name": "postgres", "at": "src/py/tests/conftest.py:48"}, {"name": "rustfs", "at": "src/py/tests/conftest.py:49"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | app |  | Makefile | . | uv, run, pytest, src/py/tests, -m, '', --quiet | project | dichiarato | Makefile:190 | uv run pytest src/py/tests -m '' --quiet | Inner command of make test-all executing all pytest markers. | yes | pytest | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | app |  | Makefile | . | uv, run, pytest, src/py/tests, --cov, --quiet | project | dichiarato | Makefile:176 | uv run pytest src/py/tests --cov --quiet | Runs backend tests with coverage generation for HTML and XML reports (make coverage). |  | pytest | integration |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | litestar-fullstack-spa |  |  | src/js/web | bun, run, test | ci | dichiarato | .github/workflows/ci.yaml:115 | bun run test | Runs the frontend Vitest suite in CI after generating the OpenAPI/AsyncAPI TypeScript SDK. |  | vitest | unit | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:107"}, {"root": "src/js/web", "argv": ["bun", "install", "--frozen-lockfile", "--ignore-scripts"], "declared_in": ".github/workflows/ci.yaml:108"}, {"root": ".", "argv": ["make", "types"], "declared_in": ".github/workflows/ci.yaml:112"}]` | `{"tools": [{"name": "bun", "at": ".github/workflows/ci.yaml:103"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | litestar-fullstack-spa |  |  | src/js/web | vitest, run | project | dichiarato | src/js/web/package.json:13 | "test": "vitest run" | Runs the React component, hook, and route unit tests in jsdom via Vitest. |  | vitest | unit | `[{"root": "src/js/web", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Makefile:59"}, {"root": ".", "argv": ["make", "types"], "declared_in": "Makefile:361"}]` |  | not measured | src/js/web/vitest.config.ts:4 |  |  |  |  |  |  |  |  |  |  |
| tests | litestar-fullstack-spa |  |  | src/js/web | vitest | project | dichiarato | src/js/web/package.json:14 | "test:watch": "vitest" | Runs Vitest in interactive watch mode for the frontend SPA. |  | vitest | unit |  |  | not measured | src/js/web/vitest.config.ts:4 | yes |  |  |  |  |  |  |  |  |  |
| tests | litestar-fullstack-spa |  |  | src/js/web | vitest, run, --coverage | project | dichiarato | src/js/web/package.json:15 | "test:coverage": "vitest run --coverage" | Runs frontend Vitest tests with V8 code coverage. |  | vitest | unit |  |  | not measured | src/js/web/vitest.config.ts:14 |  |  |  |  |  |  |  |  |  |  |
| tests | app |  |  | . | make, frontend-check | project | dichiarato | Makefile:194 | frontend-check: | Runs Biome read-only lint checks and the Vitest suite in src/js/web from the repository root. |  | vitest | unit |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | uv, sync, --all-groups, --frozen, --no-build | ci | dichiarato | .github/workflows/ci.yaml:51 | uv sync --all-groups --frozen --no-build | Installs all locked Python dependencies and dev/test/docs groups in CI. |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:1"}, {"name": "uv.lock", "at": ".github/workflows/ci.yaml:19"}], "tools": [{"name": "uv", "at": ".github/workflows/ci.yaml:36"}]}` | not measured |  |  | .github/workflows/ci.yaml:107, .github/workflows/ci.yaml:156, .github/workflows/ci.yaml:192, .github/workflows/ci.yaml:236, .github/workflows/docs.yaml:37 |  |  |  |  |  |  |  |  |
| prepares | litestar-fullstack-spa |  |  | src/js/web | bun, install, --frozen-lockfile, --ignore-scripts | ci | dichiarato | .github/workflows/ci.yaml:54 | bun install --frozen-lockfile --ignore-scripts | Installs locked SPA frontend dependencies with lifecycle scripts disabled in CI. |  |  |  |  | `{"files": [{"name": "src/js/web/package.json", "at": "src/js/web/package.json:1"}, {"name": "src/js/web/bun.lock", "at": ".github/workflows/ci.yaml:54"}], "tools": [{"name": "bun", "at": ".github/workflows/ci.yaml:48"}]}` | not measured |  |  | .github/workflows/ci.yaml:108 |  |  |  |  |  |  |  |  |
| prepares | @litestar-spa/email-templates |  |  | src/js/templates | bun, install, --frozen-lockfile, --ignore-scripts | ci | dichiarato | .github/workflows/ci.yaml:109 | cd src/js/templates && bun install --frozen-lockfile --ignore-scripts | Installs locked React Email template dependencies in CI. |  |  |  |  | `{"files": [{"name": "src/js/templates/package.json", "at": "src/js/templates/package.json:1"}], "tools": [{"name": "bun", "at": ".github/workflows/ci.yaml:103"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | make, install | project | dichiarato | Makefile:51 | install: destroy clean | Creates a fresh Python 3.13 virtualenv, syncs uv dependencies, and runs bun install for both frontend and email template packages. |  |  |  |  | `{"tools": [{"name": "uv", "at": "Makefile:53"}, {"name": "bun", "at": "Makefile:56"}]}` | not measured |  |  |  | app, litestar-fullstack-spa, @litestar-spa/email-templates |  |  |  |  |  |  |  |
| prepares | app |  | Makefile | . | uv, sync, --all-extras, --dev | project | dichiarato | Makefile:55 | uv sync --all-extras --dev | Syncs Python dependencies and dev groups into .venv. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | litestar-fullstack-spa |  | Makefile | src/js/web | bun, install, --frozen-lockfile | project | dichiarato | Makefile:59 | cd src/js/web && bun install --frozen-lockfile | Installs locked SPA frontend dependencies locally. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @litestar-spa/email-templates |  | Makefile | src/js/templates | bun, install, --frozen-lockfile | project | dichiarato | Makefile:60 | cd src/js/templates && bun install --frozen-lockfile | Installs locked email template dependencies locally. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | litestar-fullstack-spa |  |  | src/js/web | bun, install, --frozen-lockfile, --ignore-scripts | project | dichiarato | tools/deploy/docker/Dockerfile:59 | RUN bun install --frozen-lockfile --ignore-scripts | Installs locked SPA dependencies inside Docker builder stages. |  |  |  |  |  | not measured |  |  | tools/deploy/docker/Dockerfile.dev:56, tools/deploy/docker/Dockerfile.distroless:54 |  |  |  |  |  |  |  |  |
| prepares | @litestar-spa/email-templates |  |  | src/js/templates | bun, install, --frozen-lockfile, --ignore-scripts | project | dichiarato | tools/deploy/docker/Dockerfile:62 | RUN bun install --frozen-lockfile --ignore-scripts | Installs locked email template dependencies inside Docker builder stages. |  |  |  |  |  | not measured |  |  | tools/deploy/docker/Dockerfile.dev:59, tools/deploy/docker/Dockerfile.distroless:57, tools/deploy/docker/Dockerfile.worker:65 |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | make, types | ci | dichiarato | .github/workflows/ci.yaml:74 | run: make types | Exports OpenAPI and AsyncAPI schemas and generates the TypeScript SDK and channel metadata in CI. |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:51"}, {"root": "src/js/web", "argv": ["bun", "install", "--frozen-lockfile", "--ignore-scripts"], "declared_in": ".github/workflows/ci.yaml:54"}]` |  | not measured |  |  | .github/workflows/ci.yaml:112 | app, litestar-fullstack-spa |  |  |  |  |  |  |  |
| prepares | app |  |  | . | make, types | project | dichiarato | Makefile:361 | types: | Generates OpenAPI/AsyncAPI TypeScript types, Hey API client, and TanStack Query hooks into src/js/web/src/lib/generated/. |  |  |  |  |  | not measured |  |  |  | app, litestar-fullstack-spa |  |  |  |  |  |  |  |
| prepares | app |  | Makefile | . | uv, run, app, assets, generate-types | project | dichiarato | Makefile:364 | uv run app assets generate-types | Runs Litestar Vite TypeGen to emit openapi.json, TypeScript SDK, route helpers, and AsyncAPI channels. | yes |  |  |  |  | not measured | src/js/web/openapi-ts.config.ts:1 |  |  | app, litestar-fullstack-spa | `{"TMPDIR": "$(PWD)/tmp"}` |  |  |  |  |  |  |
| prepares | app |  |  | . | app, assets, generate-types | project | dichiarato | tools/deploy/docker/Dockerfile:81 | app assets generate-types | Generates TypeScript API client and channel types inside Docker builds before bundling the SPA. |  |  |  |  |  | not measured |  |  | tools/deploy/docker/Dockerfile.dev:77, tools/deploy/docker/Dockerfile.distroless:74 | app, litestar-fullstack-spa |  |  |  |  |  |  |  |
| prepares | app |  |  | . | make, build-emails | ci | dichiarato | .github/workflows/ci.yaml:159 | run: make build-emails | Compiles React Email templates to static HTML in CI before running pytest. |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:156"}]` |  | not measured |  |  |  | app, @litestar-spa/email-templates |  |  |  |  |  |  |  |
| prepares | app |  |  | . | make, build-emails | project | dichiarato | Makefile:255 | build-emails: | Installs email template dependencies if needed and renders React Email templates to src/py/app/server/static/email/. |  |  |  |  |  | not measured |  |  |  | app, @litestar-spa/email-templates |  |  |  |  |  |  |  |
| prepares | app |  |  | . | app, database, upgrade, --no-prompt | project | dichiarato | tools/deploy/docker/docker-compose.yml:77 | command: ["app", "database", "upgrade", "--no-prompt"] | Applies Alembic database migrations non-interactively in Docker Compose and Railway pre-deploy. |  |  |  |  | `{"services": [{"name": "postgres", "at": "tools/deploy/docker/docker-compose.yml:81"}], "env": [{"name": "DATABASE_URL", "at": "src/py/app/lib/settings.py:96"}]}` | not measured | src/py/app/db/migrations/env.py:87 |  | tools/deploy/docker/docker-compose.override.yml:43, tools/deploy/railway/deploy.sh:88 |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | uv, run, app, database, upgrade | project | dichiarato | README.md:61 | uv run app database upgrade | Applies Alembic migrations to the local PostgreSQL database before starting the app. |  |  |  |  | `{"services": [{"name": "postgres", "at": "tools/deploy/docker/docker-compose.infra.yml:2"}], "env": [{"name": "DATABASE_URL", "at": "src/py/app/lib/settings.py:96"}]}` | not measured | src/py/app/db/migrations/env.py:87 |  | docs/usage/installation.rst:37, docs/usage/development.rst:28 |  |  | yes |  |  |  |  |  |
| prepares | app |  |  | . | uv, run, app, users, create-user | project | dichiarato | README.md:68 | uv run app users create-user | Creates a verified local user or superuser account from the terminal. |  |  |  |  | `{"services": [{"name": "postgres", "at": "src/py/app/lib/settings.py:96"}], "env": [{"name": "DATABASE_URL", "at": "src/py/app/lib/settings.py:96"}]}` | not measured | src/py/app/cli/commands.py:44 |  |  |  |  | yes |  |  |  |  |  |
| prepares | app |  |  | . | app, users, create-roles | project | dichiarato | src/py/app/cli/commands.py:112 | name="create-roles" | Loads default role fixtures (Application Access, Superuser) and assigns the default role to active users. |  |  |  |  | `{"services": [{"name": "postgres", "at": "src/py/app/lib/settings.py:96"}], "files": [{"name": "src/py/app/db/fixtures/role.json", "at": "src/py/app/cli/commands.py:39"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | make, start-infra | project | dichiarato | Makefile:266 | start-infra: | Starts local Docker infrastructure services: PostgreSQL 17, Mailpit, RustFS S3 storage, and the uploads bucket initializer. |  |  |  |  | `{"tools": [{"name": "docker", "at": "Makefile:268"}]}` | not measured |  |  |  |  |  |  | `[{"service": "db", "port": 15432, "port_in": "tools/deploy/docker/docker-compose.infra.yml:5"}, {"service": "mailpit", "port": 18025, "port_in": "tools/deploy/docker/docker-compose.infra.yml:30"}, {"service": "mailpit-smtp", "port": 11025, "port_in": "tools/deploy/docker/docker-compose.infra.yml:31"}, {"service": "storage", "port": 19000, "port_in": "tools/deploy/docker/docker-compose.infra.yml:50"}, {"service": "storage-console", "port": 19001, "port_in": "tools/deploy/docker/docker-compose.infra.yml:51"}]` |  |  |  |  |
| prepares | app |  | Makefile | . | docker, compose, -f, tools/deploy/docker/docker-compose.infra.yml, up, -d, --force-recreate | project | dichiarato | Makefile:268 | docker compose -f $(COMPOSE_INFRA) up -d --force-recreate | Docker Compose command invoked by make start-infra to launch PostgreSQL, Mailpit, and RustFS. |  |  |  |  | `{"tools": [{"name": "docker", "at": "Makefile:268"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | docker, compose, -f, tools/deploy/docker/docker-compose.infra.yml, run, --rm, storage-init | project | dichiarato | docs/usage/object-storage.rst:73 | docker compose -f tools/deploy/docker/docker-compose.infra.yml run --rm storage-init | Creates the uploads S3 bucket on the local RustFS container. |  |  |  |  | `{"services": [{"name": "rustfs", "at": "tools/deploy/docker/docker-compose.infra.yml:77"}], "tools": [{"name": "docker", "at": "docs/usage/object-storage.rst:73"}]}` | not measured | tools/deploy/docker/docker-compose.infra.yml:74 |  |  |  |  | yes |  |  |  |  |  |
| prepares | app |  |  | . | uv, run, --no-sync, --no-build, app, security, routes | ci | dichiarato | .github/workflows/ci.yaml:70 | app security routes | Verifies compiled security route policies in CI. |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:51"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app |  |  | . | uv, run, --no-sync, --no-build, app, mcp, export-tool-spec, --strict-bounds | ci | dichiarato | .github/workflows/ci.yaml:71 | app mcp export-tool-spec --strict-bounds | Verifies the exported MCP tool schema and strict description bounds in CI. |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:51"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | litestar-fullstack-spa |  |  | src/js/web | bun, run, build | ci | dichiarato | .github/workflows/ci.yaml:115 | bun run build | Builds the production Vite SPA bundle and runs TypeScript type checking in CI. |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:107"}, {"root": "src/js/web", "argv": ["bun", "install", "--frozen-lockfile", "--ignore-scripts"], "declared_in": ".github/workflows/ci.yaml:108"}, {"root": ".", "argv": ["make", "types"], "declared_in": ".github/workflows/ci.yaml:112"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | litestar-fullstack-spa |  |  | src/js/web | vite, build, &&, tsc | project | dichiarato | src/js/web/package.json:8 | "build": "vite build && tsc" | Compiles the React SPA production assets with Vite and checks TypeScript types. | yes |  |  | `[{"root": "src/js/web", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Makefile:59"}, {"root": ".", "argv": ["make", "types"], "declared_in": "Makefile:361"}]` |  | not measured | src/js/web/vite.config.ts:8 |  |  |  |  |  |  |  |  |  |  |
| builds | @litestar-spa/email-templates |  |  | src/js/templates | bun, run, build-emails.ts | project | dichiarato | src/js/templates/package.json:7 | "build": "bun run build-emails.ts" | Renders the five React Email TSX templates into static HTML files in src/py/app/server/static/email/. |  |  |  |  |  | not measured |  |  | tools/deploy/docker/Dockerfile:77, tools/deploy/docker/Dockerfile.dev:73, tools/deploy/docker/Dockerfile.distroless:71, tools/deploy/docker/Dockerfile.worker:77 |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | make, build-assets | project | dichiarato | Makefile:243 | build-assets: types | Generates frontend types and builds the SPA production bundle via Litestar Vite CLI. |  |  |  | `[{"root": ".", "argv": ["make", "types"], "declared_in": "Makefile:361"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  | Makefile | . | uv, run, app, assets, build | project | dichiarato | Makefile:245 | uv run app assets build | Builds frontend SPA assets into src/py/app/server/static/web/. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | app, assets, build | project | dichiarato | tools/deploy/docker/Dockerfile:82 | app assets build | Builds compiled SPA static assets inside Docker builder stages. |  |  |  |  |  | not measured |  |  | tools/deploy/docker/Dockerfile.dev:78, tools/deploy/docker/Dockerfile.distroless:75 |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | make, build-wheel | ci | dichiarato | .github/workflows/ci.yaml:119 | make build-wheel | Builds the Python wheel bundling compiled SPA and email assets in CI. |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:107"}, {"root": ".", "argv": ["make", "types"], "declared_in": ".github/workflows/ci.yaml:112"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | make, build-wheel | project | dichiarato | Makefile:249 | build-wheel: build-emails build-assets | Builds email templates, SPA bundle, and the uv_build wheel in dist/. |  |  |  | `[{"root": ".", "argv": ["make", "build-emails"], "declared_in": "Makefile:255"}, {"root": ".", "argv": ["make", "build-assets"], "declared_in": "Makefile:243"}]` |  | not measured |  |  | Makefile:240 |  |  |  |  |  |  |  |  |
| builds | app |  | Makefile | . | uv, build, --wheel, --clear | project | dichiarato | Makefile:251 | uv build --wheel --clear | Packages the app Python wheel with bundled static assets using uv_build. |  |  |  |  |  | not measured |  |  | tools/deploy/docker/Dockerfile:83, tools/deploy/docker/Dockerfile.distroless:76, tools/deploy/docker/Dockerfile.worker:80 |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | make, docs | ci | dichiarato | .github/workflows/ci.yaml:195 | run: make docs | Builds Sphinx HTML documentation in CI with warnings treated as errors. |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/ci.yaml:192"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | uv, run, --no-sync, --no-build, python, tools/build_docs.py, docs-build | ci | dichiarato | .github/workflows/docs.yaml:43 | python tools/build_docs.py docs-build | Builds and stages Sphinx documentation for GitHub Pages deployment. |  |  |  | `[{"root": ".", "argv": ["uv", "sync", "--all-groups", "--frozen", "--no-build"], "declared_in": ".github/workflows/docs.yaml:37"}]` |  | not measured |  |  | .github/workflows/docs.yaml:47 |  |  |  |  |  |  |  |  |
| builds | app |  | Makefile | . | uv, run, sphinx-build, -M, html, docs, docs/_build/, -E, -a, -j, auto, -W, --keep-going | project | dichiarato | Makefile:220 | uv run sphinx-build -M html docs docs/_build/ | Builds Sphinx HTML documentation strictly under docs/_build/ (make docs). |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | python, tools/manage_assets.py, --build-assets | project | dichiarato | tools/manage_assets.py:46 | --build-assets | Helper script invoking bun run build in src/js/web. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | python, tools/post_builds.py, --wheel-file, dist/app.whl, --out-dir, dist, --name, app | project | dichiarato | tools/post_builds.py:108 | Manage Package Post-Build Processes | Packages the built wheel into a standalone PyApp executable using Rust Cargo. |  |  |  |  | `{"tools": [{"name": "uv", "at": "tools/post_builds.py:24"}, {"name": "cargo", "at": "tools/post_builds.py:68"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | docker, build, -f, tools/deploy/docker/Dockerfile, . | convention | dichiarato | tools/deploy/docker/Dockerfile:1 | docker/dockerfile:1.7 | Builds the standard Debian production container image. |  |  |  |  | `{"tools": [{"name": "docker", "at": "tools/deploy/docker/Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | docker, build, -f, tools/deploy/docker/Dockerfile.distroless, . | convention | dichiarato | tools/deploy/docker/Dockerfile.distroless:1 | docker/dockerfile:1.7 | Builds the distroless production API and SPA container image. |  |  |  |  | `{"tools": [{"name": "docker", "at": "tools/deploy/docker/Dockerfile.distroless:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | docker, build, -f, tools/deploy/docker/Dockerfile.dev, . | convention | dichiarato | tools/deploy/docker/Dockerfile.dev:1 | docker/dockerfile:1.7 | Builds the development hot-reload container image. |  |  |  |  | `{"tools": [{"name": "docker", "at": "tools/deploy/docker/Dockerfile.dev:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  |  | . | docker, build, -f, tools/deploy/docker/Dockerfile.worker, . | convention | dichiarato | tools/deploy/docker/Dockerfile.worker:1 | docker/dockerfile:1.7 | Builds the dedicated distroless litestar-queues worker container image. |  |  |  |  | `{"tools": [{"name": "docker", "at": "tools/deploy/docker/Dockerfile.worker:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | app | Web app |  | . | uv, run, app, run | project | dichiarato | README.md:62 | uv run app run | Starts the Litestar Granian ASGI server serving the API, embedded ASGI queue worker (by default), and SPA (or Vite proxy in dev mode) on port 8000. |  |  |  | `[{"root": ".", "argv": ["make", "install"], "declared_in": "Makefile:51"}, {"root": ".", "argv": ["make", "start-infra"], "declared_in": "Makefile:266"}, {"root": ".", "argv": ["make", "build-emails"], "declared_in": "Makefile:255"}, {"root": ".", "argv": ["uv", "run", "app", "database", "upgrade"], "declared_in": "README.md:61"}]` | `{"services": [{"name": "postgres", "at": "src/py/app/lib/settings.py:96"}], "env": [{"name": "DATABASE_URL", "at": "src/py/app/lib/settings.py:96"}, {"name": "SECRET_KEY", "at": "src/py/app/lib/settings.py:572"}]}` | not measured | src/py/app/lib/settings.py:475 |  | docs/usage/startup.rst:13, docs/usage/startup.rst:31 |  |  | yes |  | 8000 | src/py/app/lib/settings.py:475 | web |  |
| starts | app | Web app |  | . | app, run, --host, 0.0.0.0 | project | dichiarato | tools/deploy/docker/Dockerfile:122 | CMD ["app", "run", "--host", "0.0.0.0"] | Starts the production Litestar Granian server inside the container on 0.0.0.0:8000. |  |  |  |  | `{"services": [{"name": "postgres", "at": "tools/deploy/docker/docker-compose.yml:53"}], "env": [{"name": "DATABASE_URL", "at": "src/py/app/lib/settings.py:96"}, {"name": "SECRET_KEY", "at": "src/py/app/lib/settings.py:572"}, {"name": "LITESTAR_APP", "at": "tools/deploy/docker/Dockerfile:96"}]}` | not measured |  |  | tools/deploy/docker/Dockerfile.distroless:145 |  |  |  |  | 8000 | tools/deploy/docker/Dockerfile:119 | web |  |
| starts | app | Web app |  | . | app, run, --host, 0.0.0.0, --reload | project | dichiarato | tools/deploy/docker/Dockerfile.dev:84 | CMD ["app", "run", "--host", "0.0.0.0", "--reload"] | Starts the development Litestar server with hot reload in Dockerfile.dev. |  |  |  |  | `{"services": [{"name": "postgres", "at": "tools/deploy/docker/docker-compose.yml:53"}], "env": [{"name": "LITESTAR_APP", "at": "tools/deploy/docker/Dockerfile.dev:22"}]}` | not measured |  |  |  |  |  |  |  | 8000 | tools/deploy/docker/Dockerfile.dev:81 | web |  |
| starts | app | Web app |  | . | app, run, --reload, --host, 0.0.0.0, --port, 8000 | project | dichiarato | tools/deploy/docker/docker-compose.override.yml:23 | command: ["app", "run", "--reload", "--host", "0.0.0.0", "--port", "8000"] | Starts the development app container with hot reload and Vite dev server port 3006. |  |  |  |  | `{"services": [{"name": "postgres", "at": "tools/deploy/docker/docker-compose.yml:53"}], "env": [{"name": "VITE_DEV_MODE", "at": "tools/deploy/docker/docker-compose.override.yml:21"}, {"name": "VITE_PORT", "at": "tools/deploy/docker/docker-compose.override.yml:22"}]}` | not measured |  |  |  |  |  |  | `[{"service": "app", "port": 8000, "port_in": "tools/deploy/docker/docker-compose.override.yml:17"}, {"service": "vite", "port": 3006, "port_in": "tools/deploy/docker/docker-compose.override.yml:18"}]` | 8000 | tools/deploy/docker/docker-compose.override.yml:23 | web |  |
| starts | app |  |  | . | app, queues, run | project | dichiarato | tools/deploy/docker/docker-compose.yml:65 | command: ["app", "queues", "run"] | Starts the headless PostgreSQL-backed litestar-queues background worker container (no port exposed). |  |  |  |  | `{"services": [{"name": "postgres", "at": "tools/deploy/docker/docker-compose.yml:68"}], "env": [{"name": "DATABASE_URL", "at": "src/py/app/lib/settings.py:96"}, {"name": "SECRET_KEY", "at": "src/py/app/lib/settings.py:572"}, {"name": "QUEUES_PLACEMENT", "at": "tools/deploy/docker/Dockerfile.worker:133"}]}` | not measured |  |  | tools/deploy/docker/docker-compose.override.yml:30, tools/deploy/docker/Dockerfile.worker:149 |  |  |  |  |  |  |  |  |
| starts | app |  |  | . | uv, run, app, queues, run | project | dichiarato | README.md:89 | uv run app queues run | Starts a standalone local litestar-queues worker process when QUEUES_PLACEMENT=external. |  |  |  |  | `{"services": [{"name": "postgres", "at": "src/py/app/lib/settings.py:96"}], "env": [{"name": "DATABASE_URL", "at": "src/py/app/lib/settings.py:96"}, {"name": "QUEUES_PLACEMENT", "at": "README.md:86"}]}` | not measured |  |  | docs/usage/queues-and-mcp.rst:13, docs/usage/startup.rst:37 |  |  | yes |  |  |  |  |  |
| starts | app |  |  | . | make, docs-serve | project | dichiarato | Makefile:213 | docs-serve: docs-clean | Serves Sphinx documentation locally with live reload on port 8002. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | 8002 | Makefile:215 | web |  |
| starts | app |  | Makefile | . | uv, run, sphinx-autobuild, docs, docs/_build/, -j, auto, --watch, app, --watch, docs, --watch, tests, --watch, CONTRIBUTING.rst, --port, 8002 | project | dichiarato | Makefile:215 | uv run sphinx-autobuild docs docs/_build/ | Inner command of make docs-serve starting sphinx-autobuild on port 8002. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | 8002 | Makefile:215 | web |  |
| starts | litestar-fullstack-spa | Web app |  | src/js/web | vite | project | dichiarato | src/js/web/package.json:7 | "dev": "vite" | Starts the Vite development server for the React SPA (normally managed by Litestar VitePlugin on VITE_PORT=3006). |  |  |  | `[{"root": "src/js/web", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Makefile:59"}, {"root": ".", "argv": ["make", "types"], "declared_in": "Makefile:361"}]` | `{"env": [{"name": "VITE_PORT", "at": ".env.local.example:30"}, {"name": "VITE_API_URL", "at": "src/js/web/src/main.tsx:20"}]}` | not measured | src/js/web/vite.config.ts:8 |  |  |  |  |  |  | 3006 | .env.local.example:30 | web |  |
| starts | litestar-fullstack-spa | Web app |  | src/js/web | vite, preview | project | dichiarato | src/js/web/package.json:12 | "preview": "vite preview" | Serves the built Vite production bundle locally for preview. |  |  |  | `[{"root": "src/js/web", "argv": ["bun", "run", "build"], "declared_in": "src/js/web/package.json:8"}]` |  | not measured | src/js/web/vite.config.ts:8 |  |  |  |  |  |  |  |  | web |  |
| starts |  | Web app |  | . | make, start-all-docker | project | dichiarato | Makefile:305 | start-all-docker: | Builds and starts the full production distroless Docker Compose stack (PostgreSQL, Mailpit, migrator, app, and dedicated queue worker). |  |  |  |  | `{"tools": [{"name": "docker", "at": "Makefile:307"}]}` | not measured |  |  |  |  |  |  | `[{"service": "app", "port": 8000, "port_in": "tools/deploy/docker/docker-compose.yml:56"}, {"service": "db", "port": 15432, "port_in": "tools/deploy/docker/docker-compose.yml:5"}, {"service": "mailpit", "port": 18025, "port_in": "tools/deploy/docker/docker-compose.yml:30"}, {"service": "mailpit-smtp", "port": 11025, "port_in": "tools/deploy/docker/docker-compose.yml:31"}]` | 8000 | tools/deploy/docker/docker-compose.yml:56 | web | yes |
| starts |  | Web app | Makefile | . | docker, compose, -f, tools/deploy/docker/docker-compose.yml, up, -d, --build, --force-recreate | project | dichiarato | Makefile:307 | docker compose -f $(COMPOSE_APP) up -d --build --force-recreate | Inner Docker Compose command of make start-all-docker. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | 8000 | tools/deploy/docker/docker-compose.yml:56 | web | yes |
| starts |  | Web app |  | . | make, start-all-docker-dev | project | dichiarato | Makefile:331 | start-all-docker-dev: | Builds and starts the full development Docker Compose stack with hot reload, Vite dev server, migrator, and dedicated worker. |  |  |  |  | `{"tools": [{"name": "docker", "at": "Makefile:333"}]}` | not measured |  |  |  |  |  |  | `[{"service": "app", "port": 8000, "port_in": "tools/deploy/docker/docker-compose.override.yml:17"}, {"service": "vite", "port": 3006, "port_in": "tools/deploy/docker/docker-compose.override.yml:18"}, {"service": "db", "port": 15432, "port_in": "tools/deploy/docker/docker-compose.yml:5"}, {"service": "mailpit", "port": 18025, "port_in": "tools/deploy/docker/docker-compose.yml:30"}, {"service": "mailpit-smtp", "port": 11025, "port_in": "tools/deploy/docker/docker-compose.yml:31"}]` | 8000 | tools/deploy/docker/docker-compose.override.yml:17 | web | yes |
| starts |  | Web app | Makefile | . | docker, compose, -f, tools/deploy/docker/docker-compose.yml, -f, tools/deploy/docker/docker-compose.override.yml, up, -d, --build, --force-recreate | project | dichiarato | Makefile:333 | docker compose -f $(COMPOSE_APP) -f $(COMPOSE_DIR)/docker-compose.override.yml up -d --build --force-recreate | Inner Docker Compose command of make start-all-docker-dev. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | 8000 | tools/deploy/docker/docker-compose.override.yml:17 | web | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | surface | before | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | app | Web app | . | uv, run, python, -m, debugpy, --listen, 5678, -m, app, run, --host, 0.0.0.0, --port, 8000 | proposal | proposto | Starts the Litestar ASGI backend server under debugpy on port 5678. | No debug configuration is declared in the repository; debugpy is the standard Python debugger attaching to the app CLI entrypoint without reloader. | 8000 | src/py/app/lib/settings.py:475 | web | `[{"root": ".", "argv": ["make", "start-infra"], "declared_in": "Makefile:266"}, {"root": ".", "argv": ["uv", "run", "app", "database", "upgrade"], "declared_in": "README.md:61"}]` | src/py/app/__main__.py:54, pyproject.toml:48, src/py/app/lib/settings.py:475 | debugpy is not listed in pyproject.toml and must be installed in the environment. | not measured |
| debug | app |  | . | uv, run, python, -m, debugpy, --listen, 5679, -m, app, queues, run | proposal | proposto | Starts the headless queue worker under debugpy on port 5679. | No debug configuration is declared; debugpy attaches to the standalone litestar-queues worker process via python -m app queues run. |  |  |  | `[{"root": ".", "argv": ["make", "start-infra"], "declared_in": "Makefile:266"}, {"root": ".", "argv": ["uv", "run", "app", "database", "upgrade"], "declared_in": "README.md:61"}]` | src/py/app/__main__.py:54, tools/deploy/docker/Dockerfile.worker:149 | debugpy is not listed in pyproject.toml and must be installed in the environment. | not measured |
| debug | litestar-fullstack-spa | Web app | src/js/web | bun, --inspect, run, dev | proposal | proposto | Starts the Vite SPA dev server under Bun's inspector. | No debug launch config is declared for the frontend; bun --inspect is Bun's documented inspector flag over the dev script. | 3006 | .env.local.example:30 | web | `[{"root": "src/js/web", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Makefile:59"}]` | src/js/web/package.json:7, .github/workflows/ci.yaml:48 |  | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SECRET_KEY | Master secret used to derive HKDF subkeys for sessions, CSRF, MFA, OAuth, passkeys, and API keys; defaults to random bytes per process. | yes | app | starts, tests, debug, release | src/py/app/lib/settings.py:572, tools/deploy/k8s/deploy.py:336 | no | src/py/app/lib/settings.py:572 | `[{"where": "template", "at": ".env.local.example:2", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:5", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/secrets.yaml.j2:15", "how": "secret"}, {"where": "script", "at": "tools/deploy/railway/deploy.sh:144", "how": "reference"}]` |  |
| DATABASE_URL | Async PostgreSQL SQLAlchemy connection URI (defaults to local asyncpg on port 15432). | yes | app | starts, prepares, tests, debug, release | src/py/app/lib/settings.py:96, src/py/tests/conftest.py:137 | no | src/py/app/lib/settings.py:96 | `[{"where": "template", "at": ".env.local.example:21", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:19", "how": "reference"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/secrets.yaml.j2:19", "how": "secret"}, {"where": "script", "at": "tools/deploy/railway/deploy.sh:136", "how": "reference"}]` |  |
| DATABASE_ECHO | Enables SQLAlchemy SQL statement logging. | no | app | starts, tests | src/py/app/lib/settings.py:88 | no | src/py/app/lib/settings.py:88 | `[{"where": "template", "at": ".env.local.example:10", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:27", "how": "literal"}]` |  |
| DATABASE_ECHO_POOL | Enables SQLAlchemy connection pool debug logging. | no | app | starts, tests | src/py/app/lib/settings.py:89 | no | src/py/app/lib/settings.py:89 | `[{"where": "template", "at": ".env.local.example:11", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}]` |  |
| DATABASE_POOL_DISABLED | Switches SQLAlchemy engine to NullPool when true. | no | app | starts, builds | src/py/app/lib/settings.py:90 | no | src/py/app/lib/settings.py:90 | `[{"where": "template", "at": ".env.local.example:12", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "dockerfile", "at": "tools/deploy/docker/Dockerfile:40", "how": "literal"}]` |  |
| DATABASE_MAX_POOL_OVERFLOW | Maximum overflow connections for SQLAlchemy pool. | no | app | starts | src/py/app/lib/settings.py:91 | no | src/py/app/lib/settings.py:91 | `[{"where": "template", "at": ".env.local.example:13", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:21", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:26", "how": "literal"}]` |  |
| DATABASE_POOL_SIZE | Base SQLAlchemy connection pool size. | no | app | starts | src/py/app/lib/settings.py:92 | no | src/py/app/lib/settings.py:92 | `[{"where": "template", "at": ".env.local.example:14", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:20", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:25", "how": "literal"}]` |  |
| DATABASE_POOL_TIMEOUT | Seconds to wait for a pooled database connection. | no | app | starts | src/py/app/lib/settings.py:93 | no | src/py/app/lib/settings.py:93 | `[{"where": "template", "at": ".env.local.example:15", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:22", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}]` |  |
| DATABASE_POOL_RECYCLE | Seconds after which pooled database connections are recycled. | no | app | starts | src/py/app/lib/settings.py:94 | no | src/py/app/lib/settings.py:94 |  |  |
| DATABASE_PRE_POOL_PING | Enables SQLAlchemy pool pre-ping checks. | no | app | starts | src/py/app/lib/settings.py:95 | no | src/py/app/lib/settings.py:95 |  |  |
| DATABASE_MIGRATION_CONFIG | Path to alembic.ini configuration file. | no | app | prepares, starts | src/py/app/lib/settings.py:98 | no | src/py/app/lib/settings.py:98 |  |  |
| DATABASE_MIGRATION_PATH | Directory holding Alembic migration scripts. | no | app | prepares, starts | src/py/app/lib/settings.py:100 | no | src/py/app/lib/settings.py:100 |  |  |
| DATABASE_MIGRATION_DDL_VERSION_TABLE | Name of the Alembic version table in PostgreSQL. | no | app | prepares, starts | src/py/app/lib/settings.py:102 | no | src/py/app/lib/settings.py:102 |  |  |
| DATABASE_FIXTURE_PATH | Directory holding JSON database fixtures such as role.json. | no | app | prepares | src/py/app/lib/settings.py:104 | no | src/py/app/lib/settings.py:104 |  |  |
| DATABASE_USER | Database username used in template interpolation and Kubernetes ConfigMap. | no |  | starts, release | tools/deploy/k8s/templates/configmap.yaml.j2:24 | no | tools/deploy/k8s/templates/configmap.yaml.j2:24 | `[{"where": "template", "at": ".env.local.example:16", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:24", "how": "literal"}]` |  |
| DATABASE_PASSWORD | Database password used in .env URL interpolation and Kubernetes Secret generation. | yes |  | starts, release | tools/deploy/k8s/deploy.py:337 | no |  | `[{"where": "template", "at": ".env.local.example:17", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/secrets.yaml.j2:12", "how": "secret"}]` |  |
| DATABASE_HOST | Database host used in .env URL interpolation and Kubernetes ConfigMap. | no |  | starts, release | .env.local.example:21 | no | tools/deploy/k8s/templates/configmap.yaml.j2:21 | `[{"where": "template", "at": ".env.local.example:18", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:21", "how": "literal"}]` |  |
| DATABASE_PORT | Database port used in .env URL interpolation and Kubernetes ConfigMap. | no |  | starts, release | .env.local.example:21 | no | tools/deploy/k8s/templates/configmap.yaml.j2:22 | `[{"where": "template", "at": ".env.local.example:19", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:22", "how": "literal"}]` |  |
| DATABASE_DB | Database name used in .env DATABASE_URL interpolation. | no |  | starts | .env.local.example:21 | no |  | `[{"where": "template", "at": ".env.local.example:20", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}]` |  |
| POSTGRES_USER | PostgreSQL container superuser name. | no |  | starts, prepares | tools/deploy/docker/docker-compose.yml:9 | no | tools/deploy/docker/docker-compose.yml:9 | `[{"where": "compose", "at": "tools/deploy/docker/docker-compose.yml:9", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.infra.yml:9", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | PostgreSQL container password. | yes |  | starts, prepares | tools/deploy/docker/docker-compose.yml:8 | no | tools/deploy/docker/docker-compose.yml:8 | `[{"where": "compose", "at": "tools/deploy/docker/docker-compose.yml:8", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.infra.yml:8", "how": "literal"}]` |  |
| POSTGRES_DB | PostgreSQL container initial database name. | no |  | starts, prepares | tools/deploy/docker/docker-compose.yml:10 | no | tools/deploy/docker/docker-compose.yml:10 | `[{"where": "compose", "at": "tools/deploy/docker/docker-compose.yml:10", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.infra.yml:10", "how": "literal"}]` |  |
| QUEUES_PLACEMENT | Selects embedded ASGI worker (asgi) or standalone worker container (external). | no | app | starts, tests | src/py/app/lib/settings.py:168 | no | src/py/app/lib/settings.py:168 | `[{"where": "template", "at": ".env.local.example:26", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:27", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "dockerfile", "at": "tools/deploy/docker/Dockerfile.worker:133", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:32", "how": "literal"}]` |  |
| QUEUES_EXECUTION_BACKEND | litestar-queues task execution backend (default local). | no | app | starts | src/py/app/lib/settings.py:169 | no | src/py/app/lib/settings.py:169 |  |  |
| QUEUES_MAX_CONCURRENCY | Maximum concurrent background jobs executed by the worker. | no | app | starts, tests | src/py/app/lib/settings.py:170 | no | src/py/app/lib/settings.py:170 | `[{"where": "template", "at": ".env.local.example:24", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:28", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:30", "how": "literal"}]` |  |
| QUEUES_BATCH_SIZE | Number of queued tasks claimed per worker poll batch. | no | app | starts | src/py/app/lib/settings.py:171 | no | src/py/app/lib/settings.py:171 |  |  |
| QUEUES_POLL_INTERVAL | Polling interval in seconds for the PostgreSQL queue worker. | no | app | starts, tests | src/py/app/lib/settings.py:172 | no | src/py/app/lib/settings.py:172 | `[{"where": "template", "at": ".env.local.example:25", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:31", "how": "literal"}]` |  |
| QUEUES_NAMES | Tuple of queue names consumed by the worker (default, emails, reports, maintenance). | no | app | starts | src/py/app/lib/settings.py:174 | no | src/py/app/lib/settings.py:174 |  |  |
| QUEUES_STREAM_ENABLED | Toggles live SSE and WebSocket queue event stream endpoints. | no | app | starts | src/py/app/lib/settings.py:176 | no | src/py/app/lib/settings.py:176 |  |  |
| QUEUES_STREAM_PATH | Base URL path for live queue task event streams (default /api/queues/events). | no | app | starts | src/py/app/lib/settings.py:177 | no | src/py/app/lib/settings.py:177 |  |  |
| QUEUES_TERMINAL_RETENTION_SECONDS | Retention window in seconds before maintenance prunes completed or failed queue tasks. | no | app | starts, release | src/py/app/lib/settings.py:179 | no |  | `[{"where": "template", "at": "tools/deploy/railway/.env.railway.example:29", "how": "literal"}, {"where": "script", "at": "tools/deploy/railway/deploy.sh:133", "how": "literal"}]` |  |
| QUEUES_ENABLE_PROMETHEUS | Enables Prometheus metrics on litestar-queues. | no | app | starts | src/py/app/lib/settings.py:181 | no | src/py/app/lib/settings.py:181 |  |  |
| QUEUES_WORKER_WAKEUPS | Overrides automatic PostgreSQL LISTEN/NOTIFY worker wakeups. | no | app | starts | src/py/app/lib/settings.py:182 | no |  |  |  |
| COOKIE_SECURE | Marks session, binding, and CSRF cookies Secure and switches cookie names to __Host- prefix. | no | app | starts, tests, release | src/py/app/lib/settings.py:356, src/py/app/lib/settings.py:575 | no | src/py/app/lib/settings.py:356 | `[{"where": "template", "at": "tools/deploy/railway/.env.railway.example:15", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:35", "how": "literal"}]` |  |
| SESSION_MAX_AGE | Session lifetime in seconds (default 14 days). | no | app | starts | src/py/app/lib/settings.py:357 | no | src/py/app/lib/settings.py:357 |  |  |
| MFA_ISSUER | TOTP authenticator issuer label. | no | app | starts | src/py/app/lib/settings.py:358 | no | src/py/app/lib/settings.py:358 |  |  |
| PASSKEY_RP_ID | WebAuthn Relying Party domain identifier. | no | app | starts | src/py/app/lib/settings.py:359 | no | src/py/app/lib/settings.py:359 |  |  |
| PASSKEY_RP_NAME | WebAuthn Relying Party human-readable name. | no | app | starts | src/py/app/lib/settings.py:360 | no | src/py/app/lib/settings.py:360 |  |  |
| PASSKEY_ORIGINS | Allowed WebAuthn passkey ceremony origins. | no | app | starts | src/py/app/lib/settings.py:362 | no | src/py/app/lib/settings.py:362 |  |  |
| REGISTRATION_REQUIRE_VERIFICATION | Requires email verification before newly registered accounts can sign in. | no | app | starts, release | src/py/app/lib/settings.py:364 | no | src/py/app/lib/settings.py:364 | `[{"where": "template", "at": "tools/deploy/railway/.env.railway.example:16", "how": "literal"}]` |  |
| MCP_ENABLED | Enables mounting the LitestarMCP plugin. | no | app | starts, tests | src/py/app/lib/settings.py:371 | no | src/py/app/lib/settings.py:371 | `[{"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}]` |  |
| MCP_BASE_PATH | Mount path for the MCP JSON-RPC endpoint (default /mcp). | no | app | starts | src/py/app/lib/settings.py:372 | no | src/py/app/lib/settings.py:372 |  |  |
| MCP_NAME | Display name announced by the MCP server. | no | app | starts | src/py/app/lib/settings.py:373 | no | src/py/app/lib/settings.py:373 |  |  |
| MCP_INSTRUCTIONS | System instructions exposed to MCP clients. | no | app | starts | src/py/app/lib/settings.py:376 | no | src/py/app/lib/settings.py:376 |  |  |
| MCP_ALLOWED_ORIGINS | Optional list of allowed Origin headers for MCP requests. | no | app | starts | src/py/app/lib/settings.py:383 | no |  |  |  |
| VITE_DEV_MODE | Toggles Vite HMR dev server proxy vs compiled static SPA bundle. | no | app | starts, tests, release | src/py/app/lib/settings.py:426, src/py/app/lib/settings.py:579 | no | src/py/app/lib/settings.py:426 | `[{"where": "template", "at": ".env.local.example:29", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:14", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.yml:58", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.override.yml:21", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:40", "how": "literal"}]` |  |
| VITE_PORT | Port bound by the Vite development server (3006 in local dev). | no | app, litestar-fullstack-spa | starts, tests | .env.local.example:30, tools/deploy/docker/docker-compose.override.yml:22 | no | .env.local.example:30 | `[{"where": "template", "at": ".env.local.example:30", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.override.yml:22", "how": "literal"}]` |  |
| VITE_BUNDLE_DIR | Output directory for the compiled Vite SPA bundle. | no | app | starts, builds | src/py/app/lib/settings.py:427 | no | src/py/app/lib/settings.py:427 |  |  |
| ASSET_URL | URL prefix used by VitePlugin for static assets. | no | app | starts, builds | src/py/app/lib/settings.py:428 | no | src/py/app/lib/settings.py:428 |  |  |
| VITE_API_URL | Optional base API URL for the SPA OpenAPI client (defaults to same-origin empty string). | no | litestar-fullstack-spa | starts, builds | src/js/web/src/main.tsx:20 | no | src/js/web/src/main.tsx:20 |  |  |
| LITESTAR_APP | ASGI application factory path loaded by Litestar CLI (app.server.asgi:create_app). | no | app | starts, prepares | src/py/app/__main__.py:25 | no | src/py/app/__main__.py:25 | `[{"where": "dockerfile", "at": "tools/deploy/docker/Dockerfile:96", "how": "reference"}, {"where": "dockerfile", "at": "tools/deploy/docker/Dockerfile.dev:22", "how": "reference"}, {"where": "dockerfile", "at": "tools/deploy/docker/Dockerfile.distroless:128", "how": "reference"}, {"where": "dockerfile", "at": "tools/deploy/docker/Dockerfile.worker:132", "how": "reference"}]` |  |
| LITESTAR_HOST | Network host address bound by the Granian ASGI server. | no | app | starts, release | src/py/app/lib/settings.py:474 | no | src/py/app/lib/settings.py:474 | `[{"where": "template", "at": ".env.local.example:4", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:16", "how": "literal"}]` |  |
| LITESTAR_PORT | TCP port bound by the Granian ASGI server (default 8000). | no | app | starts, release | src/py/app/lib/settings.py:475 | no | src/py/app/lib/settings.py:475 | `[{"where": "template", "at": ".env.local.example:5", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:10", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:17", "how": "literal"}, {"where": "script", "at": "tools/deploy/railway/deploy.sh:135", "how": "literal"}]` |  |
| LITESTAR_KEEPALIVE | HTTP keep-alive timeout in seconds. | no | app | starts | src/py/app/lib/settings.py:476 | no | src/py/app/lib/settings.py:476 |  |  |
| LITESTAR_RELOAD | Enables automatic ASGI server reload on file changes. | no | app | starts | src/py/app/lib/settings.py:477 | no | src/py/app/lib/settings.py:477 |  |  |
| LITESTAR_RELOAD_DIRS | Directories watched when LITESTAR_RELOAD is enabled. | no | app | starts | src/py/app/lib/settings.py:478 | no | src/py/app/lib/settings.py:478 |  |  |
| LITESTAR_TRUSTED_PROXIES | Trusted reverse-proxy CIDRs or '*' for private networks when parsing X-Forwarded-* headers. | no | app | starts, release | src/py/app/lib/settings.py:479 | no | src/py/app/lib/settings.py:479 | `[{"where": "template", "at": "tools/deploy/railway/.env.railway.example:12", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:18", "how": "literal"}]` |  |
| APP_URL | Public base URL used for email links, passkey RP ID inference, and OAuth callbacks. | no | app | starts, release | src/py/app/lib/settings.py:569 | no | src/py/app/lib/settings.py:569 | `[{"where": "template", "at": ".env.local.example:6", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:7", "how": "reference"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}]` |  |
| LITESTAR_DEBUG | Enables Litestar debug mode. | no | app | starts, tests, release | src/py/app/lib/settings.py:570 | no | src/py/app/lib/settings.py:570 | `[{"where": "template", "at": ".env.local.example:3", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:8", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:12", "how": "literal"}]` |  |
| ALLOWED_CORS_ORIGINS | Allowed CORS and WebSocket origin list. | no | app | starts, release | src/py/app/lib/settings.py:574 | no | src/py/app/lib/settings.py:574 | `[{"where": "template", "at": ".env.local.example:31", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:13", "how": "reference"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:36", "how": "literal"}]` |  |
| STATIC_DIR | Filesystem path to static web assets. | no | app | starts | src/py/app/lib/settings.py:576 | no | src/py/app/lib/settings.py:576 |  |  |
| STATIC_URL | URL path serving static web assets. | no | app | starts | src/py/app/lib/settings.py:577 | no | src/py/app/lib/settings.py:577 |  |  |
| GITHUB_OAUTH2_CLIENT_ID | GitHub OAuth2 application client ID. | no | app | starts, release | src/py/app/lib/settings.py:581 | no | src/py/app/lib/settings.py:581 | `[{"where": "template", "at": ".env.local.example:52", "how": "empty"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:40", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/secrets.yaml.j2:28", "how": "secret"}]` | GitHub OAuth sign-in |
| GITHUB_OAUTH2_CLIENT_SECRET | GitHub OAuth2 application client secret. | yes | app | starts, release | src/py/app/lib/settings.py:582 | no | src/py/app/lib/settings.py:582 | `[{"where": "template", "at": ".env.local.example:53", "how": "empty"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:41", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/secrets.yaml.j2:29", "how": "secret"}]` | GitHub OAuth sign-in |
| ENV_SECRETS | Optional secrets configuration identifier. | no | app | starts | src/py/app/lib/settings.py:583 | no | src/py/app/lib/settings.py:583 |  |  |
| EMAIL_BACKEND | Selects email delivery backend (console, memory, smtp, or resend). | no | app | starts, tests, release | src/py/app/lib/settings.py:501 | no | src/py/app/lib/settings.py:501 | `[{"where": "template", "at": ".env.local.example:39", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:32", "how": "literal"}, {"where": "env file", "at": "src/py/tests/.env.testing", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:43", "how": "literal"}]` |  |
| EMAIL_FROM_ADDRESS | Sender email address for outgoing transactional messages. | no | app | starts, release | src/py/app/lib/settings.py:502 | no | src/py/app/lib/settings.py:502 | `[{"where": "template", "at": ".env.local.example:46", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:44", "how": "literal"}]` |  |
| EMAIL_FROM_NAME | Sender display name for outgoing emails. | no | app | starts, release | src/py/app/lib/settings.py:503 | no | src/py/app/lib/settings.py:503 | `[{"where": "template", "at": ".env.local.example:47", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/configmap.yaml.j2:45", "how": "literal"}]` |  |
| EMAIL_SMTP_HOST | Hostname of the SMTP relay or Mailpit server. | no | app | starts | src/py/app/lib/settings.py:504 | no | src/py/app/lib/settings.py:504 | `[{"where": "template", "at": ".env.local.example:40", "how": "literal"}]` | SMTP outgoing email |
| EMAIL_SMTP_PORT | Port of the SMTP relay or Mailpit server (default 587; 11025 for local Mailpit). | no | app | starts | src/py/app/lib/settings.py:505 | no | src/py/app/lib/settings.py:505 | `[{"where": "template", "at": ".env.local.example:41", "how": "literal"}]` | SMTP outgoing email |
| EMAIL_SMTP_USER | SMTP login username. | no | app | starts | src/py/app/lib/settings.py:506 | no | src/py/app/lib/settings.py:506 | `[{"where": "template", "at": ".env.local.example:42", "how": "empty"}]` | SMTP authentication |
| EMAIL_SMTP_PASSWORD | SMTP login password. | yes | app | starts | src/py/app/lib/settings.py:507 | no | src/py/app/lib/settings.py:507 | `[{"where": "template", "at": ".env.local.example:43", "how": "empty"}]` | SMTP authentication |
| EMAIL_USE_TLS | Enables STARTTLS for SMTP connections. | no | app | starts | src/py/app/lib/settings.py:508 | no | src/py/app/lib/settings.py:508 | `[{"where": "template", "at": ".env.local.example:44", "how": "literal"}]` |  |
| EMAIL_USE_SSL | Enables implicit SSL/TLS for SMTP connections. | no | app | starts | src/py/app/lib/settings.py:509 | no | src/py/app/lib/settings.py:509 | `[{"where": "template", "at": ".env.local.example:45", "how": "literal"}]` |  |
| EMAIL_TIMEOUT | Timeout in seconds for SMTP operations. | no | app | starts | src/py/app/lib/settings.py:510 | no | src/py/app/lib/settings.py:510 | `[{"where": "template", "at": ".env.local.example:48", "how": "literal"}]` |  |
| RESEND_API_KEY | API key for Resend transactional email delivery. | yes | app | starts, release | src/py/app/lib/settings.py:511 | no | src/py/app/lib/settings.py:511 | `[{"where": "template", "at": "tools/deploy/railway/.env.railway.example:36", "how": "literal"}, {"where": "deployment", "at": "tools/deploy/k8s/templates/secrets.yaml.j2:23", "how": "secret"}]` | Resend email delivery |
| STORAGE_S3_ENDPOINT | Endpoint URL of the S3-compatible object storage service (RustFS locally). | no | app | starts | src/py/app/lib/settings.py:547 | no | src/py/app/lib/settings.py:547 | `[{"where": "template", "at": ".env.local.example:60", "how": "literal"}]` | profile avatar uploads |
| STORAGE_S3_ACCESS_KEY | S3 access key ID for avatar uploads. | yes | app | starts, prepares | src/py/app/lib/settings.py:548 | no | src/py/app/lib/settings.py:548 | `[{"where": "template", "at": ".env.local.example:61", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.infra.yml:81", "how": "literal"}]` | profile avatar uploads |
| STORAGE_S3_SECRET_KEY | S3 secret access key for avatar uploads. | yes | app | starts, prepares | src/py/app/lib/settings.py:549 | no | src/py/app/lib/settings.py:549 | `[{"where": "template", "at": ".env.local.example:62", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.infra.yml:82", "how": "literal"}]` | profile avatar uploads |
| STORAGE_S3_BUCKET | S3 bucket name storing uploaded avatars. | no | app | starts, prepares | src/py/app/lib/settings.py:550 | no | src/py/app/lib/settings.py:550 | `[{"where": "template", "at": ".env.local.example:63", "how": "literal"}, {"where": "compose", "at": "tools/deploy/docker/docker-compose.infra.yml:83", "how": "literal"}]` | profile avatar uploads |
| STORAGE_S3_REGION | S3 signing region (default auto; us-east-1 locally). | no | app | starts | src/py/app/lib/settings.py:551 | no | src/py/app/lib/settings.py:551 | `[{"where": "template", "at": ".env.local.example:64", "how": "literal"}]` | profile avatar uploads |
| STORAGE_S3_ALLOW_HTTP | Allows plaintext HTTP connections to S3 endpoints such as local RustFS. | no | app | starts | src/py/app/lib/settings.py:552 | no | src/py/app/lib/settings.py:552 | `[{"where": "template", "at": ".env.local.example:65", "how": "literal"}]` | profile avatar uploads |
| STORAGE_S3_VIRTUAL_HOSTED_STYLE | Switches S3 requests to virtual-hosted-style bucket subdomains. | no | app | starts | src/py/app/lib/settings.py:553 | no | src/py/app/lib/settings.py:553 | `[{"where": "template", "at": ".env.local.example:66", "how": "literal"}]` | profile avatar uploads |
| RUSTFS_ACCESS_KEY | Root access key configured on the local RustFS container. | yes |  | prepares | tools/deploy/docker/docker-compose.infra.yml:54 | no | tools/deploy/docker/docker-compose.infra.yml:54 | `[{"where": "compose", "at": "tools/deploy/docker/docker-compose.infra.yml:54", "how": "literal"}]` |  |
| RUSTFS_SECRET_KEY | Root secret key configured on the local RustFS container. | yes |  | prepares | tools/deploy/docker/docker-compose.infra.yml:55 | no | tools/deploy/docker/docker-compose.infra.yml:55 | `[{"where": "compose", "at": "tools/deploy/docker/docker-compose.infra.yml:55", "how": "literal"}]` |  |
| LOG_LEVEL | Root Python logging level (numeric, default 30 WARNING). | no | app | starts, release | src/py/app/lib/settings.py:617 | no | src/py/app/lib/settings.py:617 | `[{"where": "template", "at": ".env.local.example:7", "how": "literal"}, {"where": "template", "at": "tools/deploy/railway/.env.railway.example:44", "how": "literal"}, {"where": "env file", "at": "tools/deploy/docker/.env.docker", "how": "literal"}]` |  |
| LOG_REQUEST_FIELDS | Request fields captured by Litestar logging middleware. | no | app | starts | src/py/app/lib/settings.py:631 | no | src/py/app/lib/settings.py:632 |  |  |
| LOG_RESPONSE_FIELDS | Response fields captured by Litestar logging middleware. | no | app | starts | src/py/app/lib/settings.py:638 | no | src/py/app/lib/settings.py:639 |  |  |
| QUEUES_LOG_LEVEL | Log level for litestar_queues logger. | no | app | starts | src/py/app/lib/settings.py:643 | no | src/py/app/lib/settings.py:643 |  |  |
| SQLALCHEMY_LOG_LEVEL | Log level for SQLAlchemy engine and pool loggers. | no | app | starts, release | src/py/app/lib/settings.py:644 | no | src/py/app/lib/settings.py:644 | `[{"where": "template", "at": "tools/deploy/railway/.env.railway.example:45", "how": "literal"}]` |  |
| ASGI_ACCESS_LOG_LEVEL | Log level for Granian access logs. | no | app | starts | src/py/app/lib/settings.py:645 | no | src/py/app/lib/settings.py:645 |  |  |
| ASGI_ERROR_LOG_LEVEL | Log level for Granian error logs. | no | app | starts | src/py/app/lib/settings.py:646 | no | src/py/app/lib/settings.py:646 |  |  |
| UV_LOCKED | Enforces uv locked resolution in CI workflows. | no | app | prepares, tests, builds | .github/workflows/ci.yaml:19 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:19", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docs.yaml:14", "how": "literal"}]` |  |
| PORT | Port variable configured on Railway services (8000). | no |  | release | tools/deploy/railway/.env.railway.example:9 | no | tools/deploy/railway/.env.railway.example:9 | `[{"where": "template", "at": "tools/deploy/railway/.env.railway.example:9", "how": "literal"}, {"where": "script", "at": "tools/deploy/railway/deploy.sh:134", "how": "literal"}]` |  |
| GITHUB_TOKEN | GitHub Actions token used by action-semantic-pull-request. | yes |  | release | .github/workflows/pr-title.yaml:22 | no |  | `[{"where": "ci", "at": ".github/workflows/pr-title.yaml:22", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| app | Web app | form | handleLogin | Email and password login form (with optional TOTP MFA challenge); new users can self-register at /signup and verify via Mailpit or console email logs. | src/js/web/src/components/auth/user-login-form.tsx:56 | src/py/app/domain/accounts/security/_account.py:86 | `{"from": "registration", "env": [], "at": "src/js/web/src/components/auth/user-signup-form.tsx:62"}` | Password and MFA sign-in, MFA and passkey enrollment with step-up, Personal API key lifecycle, Team creation and member invitation, Team invitation response, Team summary report and live queue stream, Profile avatar upload and serving, Account profile update and self-deletion |  |
| app | Web app | form | handleLogin | Verified user or superuser account provisioned locally via `uv run app users create-user` (optionally with `--superuser`). | src/js/web/src/components/auth/user-login-form.tsx:56 | src/py/app/domain/accounts/security/_account.py:86 | `{"from": "seed", "env": [], "at": "src/py/app/cli/commands.py:44", "documented_in": "README.md:68"}` | Admin console and audit inspection, Admin queue monitoring and cancellation |  |
| app | Web app | form | /api/access/login | Integration test suite seeds superuser@example.com and standard users in data_fixtures.py and logs in via POST /api/access/login. | src/py/tests/integration/conftest.py:62 | src/py/app/domain/accounts/security/_account.py:86 | `{"from": "fixture", "env": [], "at": "src/py/tests/data_fixtures.py:21", "user": "superuser@example.com"}` | tests of app |  |
| app | Web app | certificate | loginWithPasskey() | Passwordless WebAuthn passkey sign-in available once a user enrolls a passkey on /settings/security. | src/js/web/src/components/auth/passkey-signin-button.tsx:25 | src/py/app/domain/accounts/security/_passkey.py:34 | `{"from": "registration", "env": [], "at": "src/js/web/src/components/settings/passkeys-section.tsx:26"}` | Passkey sign-in |  |
| app | Web app | external provider | /api/auth/oauth/github/login | Optional GitHub OAuth2 sign-in enabled when both GitHub client credentials are configured. | src/js/web/src/components/auth/github-signin-button.tsx:18 | src/py/app/domain/accounts/security/_config.py:405 | `{"from": "external", "env": ["GITHUB_OAUTH2_CLIENT_ID", "GITHUB_OAUTH2_CLIENT_SECRET"], "at": "src/py/app/domain/accounts/security/_config.py:405"}` | GitHub OAuth sign-in, Scheduled OAuth token refresh | GitHub OAuth |
| app |  | api key | required("api-key") | Bearer personal API key minted via POST /api/me/api-keys and accepted by /mcp and API-key-enabled endpoints. | src/py/app/config.py:79 | src/py/app/domain/accounts/security/_api_key.py:165 | `{"from": "registration", "env": [], "at": "src/py/app/domain/accounts/controllers/_api_key.py:43"}` | MCP resource and tool invocation |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Exact HTTP route signatures of litestar-security, litestar-queues stream, and litestar-mcp are registered inside first-party libraries rather than application controller files. | Routes under /api/access/*, /api/auth/*, /api/queues/events, and /mcp are wired by SecurityPlugin, QueuePlugin, and LitestarMCP; their paths are corroborated by config, frontend SDK hooks, and integration tests. |
| Generated SPA client files (src/js/web/src/lib/generated/), TanStack route tree (src/js/web/src/routeTree.gen.ts), compiled email HTML (src/py/app/server/static/email/), and built SPA bundle (src/py/app/server/static/web/) are absent from the git tree. | They are gitignored build artifacts produced by make types, make build-emails, and make build-assets. |
| Values in committed environment files src/py/tests/.env.testing and tools/deploy/docker/.env.docker were not read. | Non-template .env files may contain credentials and are excluded from content inspection; only variable names were extracted. |
| Standalone PyApp binary packaging in tools/post_builds.py is not wired into Makefile or CI workflows. | tools/post_builds.py defines a manual CLI script referencing PyApp v0.14.0 and cargo build, with no caller in the repository. |
| Root configuration files (.gitignore, .dockerignore, .pre-commit-config.yaml, .sonarcloud.properties, .vscode/, CONTRIBUTING.rst, LICENSE, README.md, uv.lock) are repository tooling and documentation rather than runtime nodes. | They govern development environment, linting, locking, and documentation outside application execution paths. |

### Of the graph

| what | class |
| --- | --- |
| litestar-autowire discovers all domain controllers and @task queue jobs dynamically from app.domain instead of explicit route_handlers registration. | dynamic_dispatch |
| 27 routes under /api/access/*, /api/auth/*, /api/queues/events*, /asyncapi/asyncapi.json, and /mcp are registered inside first-party Litestar plugins rather than repository controller modules. | address_in_library |
| Frontend-to-backend calls go through gitignored generated OpenAPI SDK hooks in src/js/web/src/lib/generated/api/ and AsyncAPI channel metadata in src/js/web/src/lib/generated/channels.ts produced by make types. | generated_client |
| TanStack Router's routeTree.gen.ts is generated by @tanstack/router-plugin at Vite/Vitest time and gitignored. | generated_code |
| Several backend API routes have no caller in src/js/web (CRUD under /api/users/*, /api/roles/*, PATCH/DELETE /api/me, PATCH /api/me/password, PATCH/DELETE /api/teams/{team_id}, POST/PATCH /api/teams/{team_id}/members, GET/POST/PATCH/DELETE /api/tags/* except GET /api/tags, DELETE /api/admin/users/{user_id}, DELETE /api/admin/teams/{team_id}, GET /api/admin/audit/{log_id\|user\|target}, GET /api/queues/tasks, POST /api/queues/reports/team-summary/{team_id}, GET /health, POST /mcp, POST /api/access/verification, POST /api/auth/oauth/github/link): they are called by API/MCP clients, Kubernetes probes, or integration tests. | no_caller_in_repository |
| Email template HTML files under src/py/app/server/static/email/ and built SPA assets under src/py/app/server/static/web/ are gitignored build outputs. | generated_code |
| Values in committed non-template environment files src/py/tests/.env.testing and tools/deploy/docker/.env.docker were not read; only variable names were extracted. | environment_file |
| All 79 unique environment variables read in src/py/app/lib/settings.py (95 total including compose, deployment, CI, and frontend variables) are catalogued in commands.json; graph.json config highlights the primary architectural keys. | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @litestar-spa/email-templates | The email templates package has no test runner or test files. | src/js/templates/package.json declares only build and dev scripts; email rendering is tested indirectly in Python tests. | no_tests |
| litestar-fullstack-spa | No browser end-to-end tests drive the running Web app. | Vitest runs component and route tests in jsdom (src/js/web/vitest.config.ts:10); neither Playwright nor Cypress is present. | no_ui_tests |
| @litestar-spa/email-templates | The email templates package is a build-time template compiler and is never started as a runtime service. | src/js/templates/build-emails.ts renders static HTML files to src/py/app/server/static/email/ and exits. | not_started |
| @litestar-spa/email-templates | No debug command is declared or proposed for @litestar-spa/email-templates. | It is a one-shot build script rather than a long-running process. | no_debug |
| litestar-fullstack-spa | No port is declared for `vite preview` (src/js/web/package.json:12). | Neither package.json nor vite.config.ts sets a preview port; Vite's default applies. | port_not_declared |
| app | Committed non-template environment file src/py/tests/.env.testing holds 13 test variables. | Only variable names were extracted; values were not read. | environment_file |
| app | Committed non-template environment file tools/deploy/docker/.env.docker holds 25 Docker runtime variables. | Only variable names were extracted; values were not read. | environment_file |
| app | Development and test credentials are embedded in src/py/app/lib/settings.py:96, tools/deploy/docker/docker-compose.yml:8, tools/deploy/docker/docker-compose.infra.yml:8,54,55,81,82, src/py/tests/conftest.py:12, and src/py/tests/data_fixtures.py:23,32,41,50,59. | Default local/test passwords and keys appear in source/compose files; their literal values were masked and not copied. | secret_in_source |
| app | GitHub OAuth sign-in, Resend email backend, Railway deployment, and Kubernetes deployment require external service accounts or API keys. | GITHUB_OAUTH2_CLIENT_ID/SECRET, RESEND_API_KEY, Railway CLI login, and cluster kubeconfig are not present in the repository. | external_account_required |
| app | Lint, format, security audit, cleanup, upgrade, release, container stop/wipe/logs/shell, docs-linkcheck, queue status/maintenance (`app queues status`, `app queues run-maintenance --json`), migration authoring (`app database make-migrations`), and deployment scripts (`tools/deploy/k8s/deploy.py`, `tools/deploy/railway/deploy.sh`, `tools/deploy/railway/env-setup.sh`) are outside the five command kinds. | Declared in Makefile, .github/workflows/ci.yaml, .github/workflows/pr-title.yaml, docs/usage/, and tools/deploy/ for linting, upkeep, or deployment. | other_kind |
| litestar-fullstack-spa | lint, lint:check, and format scripts in src/js/web/package.json:9-11 run Biome. | Code formatting and linting are outside the five command kinds. | other_kind |
| @litestar-spa/email-templates | dev script in src/js/templates/package.json:8 runs `bun run build-emails.ts --watch`. | build-emails.ts does not parse --watch and runs a single compile pass rather than a watch daemon. | other_kind |
