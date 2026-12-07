# Dokploy (`dokploy`)

Written by `python tests/references/case_pages.py` from the references in `examples/dokploy/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Dokploy/dokploy |
| commit | 6e37e1a4d4fb99df7f5d87dc7158f7d4dc54b1b5 |
| licence | Apache-2.0 AND Dokploy Source Available License (DSAL) 1.0 (for /proprietary); apps/monitoring is MIT |
| why | Large multi-language pnpm monorepo (Next.js + custom HTTP/WS server + tRPC/OpenAPI + Drizzle ORM + Better Auth + Hono/Inngest/BullMQ cloud workers + Go Fiber/SQLite monitoring agent) with 5 Dockerfiles, shared root/app package name collision, nested non-workspace React Email package, and unit vs Docker-backed integration test suites. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 82 |
| flows | 18 |
| flow steps | 131 |
| modules | 7 |
| entry points | 212 |
| routes joined to callers | 21 |
| external calls | 51 |
| stores | 77 |
| declared commands | 77 |
| proposed commands | 5 |
| environment variables | 81 |
| of which secret | 20 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dokploy | altro |  |  |  | Self-hosted and cloud PaaS control plane for deploying applications, Docker Compose stacks, databases, backups, monitoring, and remote servers. | apps, packages, scripts, .github, .devcontainer, .vscode, .claude, Dockerfile, Dockerfile.cloud, Dockerfile.monitoring, Dockerfile.schedule, Dockerfile.server, package.json, pnpm-workspace.yaml, biome.json | `[{"at": "package.json:2", "has": "\"name\": \"dokploy\""}, {"at": "pnpm-workspace.yaml:1", "has": "packages:"}]` |  |  |  |  |  |  |
| Web application | applicazione |  | Dokploy | Browser | Main Next.js control plane, custom HTTP and WebSocket server, tRPC and OpenAPI endpoints, Better Auth routes, self-hosted deployment queue, and lifecycle cron jobs. | apps/dokploy | `[{"at": "apps/dokploy/package.json:2", "has": "\"name\": \"dokploy\""}, {"at": "apps/dokploy/server/server.ts:45", "has": "const app = next("}]` |  |  |  |  |  |  |
| Deployment API | servizio o API |  | Dokploy |  | Hono and Inngest service that queues, executes, cancels, and lists cloud deployment jobs on behalf of the web application. | apps/api | `[{"at": "apps/api/package.json:2", "has": "\"name\": \"@dokploy/api\""}, {"at": "apps/api/src/index.ts:235", "has": "Starting Deployments Server with Inngest"}]` |  |  |  |  |  |  |
| Schedules service | servizio o API |  | Dokploy |  | Hono and BullMQ service backed by Redis that schedules and executes recurring database backups, volume backups, custom jobs, and server cleanups in cloud mode. | apps/schedules | `[{"at": "apps/schedules/package.json:2", "has": "\"name\": \"@dokploy/schedules\""}, {"at": "apps/schedules/src/index.ts:145", "has": "Starting Schedules Server"}]` |  |  |  |  |  |  |
| Monitoring agent | servizio o API |  | Dokploy | Managed host | Go Fiber daemon running on managed hosts that collects host and Docker container metrics into SQLite, serves metrics over HTTP, and posts threshold alerts. | apps/monitoring | `[{"at": "apps/monitoring/go.mod:1", "has": "module github.com/mauriciogm/dokploy/apps/monitoring"}, {"at": "apps/monitoring/main.go:45", "has": "app := fiber.New()"}]` |  |  |  |  |  |  |
| Shared server library | altro |  | Dokploy |  | Workspace package @dokploy/server shared by the web application, deployment API, and schedules service for auth, builds, Docker, Traefik, backups, notifications, and integrations. | packages/server | `[{"at": "packages/server/package.json:2", "has": "\"name\": \"@dokploy/server\""}]` |  |  |  |  |  |  |
| Primary database | database |  | Dokploy | Postgres | PostgreSQL database managed via Drizzle ORM with 70 tables holding users, organizations, projects, services, deployments, servers, backups, and integration configs. | packages/server/src/db, apps/dokploy/server/db, apps/dokploy/drizzle, apps/dokploy/migration.ts, apps/dokploy/wait-for-postgres.ts | `[{"at": "packages/server/src/db/index.ts:20", "has": "drizzle(postgres(dbUrl)"}, {"at": "apps/dokploy/server/db/drizzle.config.ts:5", "has": "dialect: \"postgresql\""}]` |  |  |  |  |  |  |
| Monitoring database | database |  | Dokploy | SQLite | Local SQLite database file monitoring.db maintained by the monitoring agent for host and container metric time series. | apps/monitoring/database | `[{"at": "apps/monitoring/database/db.go:14", "has": "sql.Open(\"sqlite3\", \"./monitoring.db\")"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Dokploy |  | GitHub Actions workflows, five production Dockerfiles, devcontainer, editor settings, and worktree helper scripts. | .github, .devcontainer, .vscode, .claude, scripts, Dockerfile, Dockerfile.cloud, Dockerfile.monitoring, Dockerfile.schedule, Dockerfile.server | `[{"at": ".github/workflows/pull-request.yml:1", "has": "name: Pull Request"}, {"at": "Dockerfile:2", "has": "FROM node:24.22.1-bookworm-slim"}]` |  |  |  |  |  |  |
| Sign-in and registration screens | schermata |  | Web application | Browser | Authentication pages offering email/password login, 2FA, passkeys, GitHub and Google OAuth, enterprise SSO, initial owner registration, invitations, and password reset. | apps/dokploy/pages/index.tsx, apps/dokploy/pages/register.tsx, apps/dokploy/pages/send-reset-password.tsx, apps/dokploy/pages/reset-password.tsx, apps/dokploy/pages/invitation.tsx, apps/dokploy/pages/accept-invitation/[accept-invitation].tsx, apps/dokploy/pages/ownership-transfer.tsx, apps/dokploy/components/proprietary/auth, apps/dokploy/components/proprietary/sso/sign-in-with-sso.tsx | `[{"at": "apps/dokploy/pages/index.tsx:118", "has": "authClient.signIn.email"}, {"at": "apps/dokploy/pages/register.tsx:109", "has": "authClient.signUp.email"}]` | GET /, GET /register, GET /send-reset-password, GET /reset-password, GET /invitation, GET /accept-invitation/[accept-invitation], GET /ownership-transfer |  |  |  |  |  |
| Projects and services dashboard | schermata |  | Web application | Browser | Core workspace UI for managing projects, environments, applications, Docker Compose stacks, managed databases, sandboxes, deployments, backups, domains, and project export/import. | apps/dokploy/pages/dashboard/home.tsx, apps/dokploy/pages/dashboard/projects.tsx, apps/dokploy/pages/dashboard/overview.tsx, apps/dokploy/pages/dashboard/deployments.tsx, apps/dokploy/pages/dashboard/project, apps/dokploy/pages/dashboard/sandboxes, apps/dokploy/components/dashboard/projects, apps/dokploy/components/dashboard/project, apps/dokploy/components/dashboard/application, apps/dokploy/components/dashboard/compose, apps/dokploy/components/dashboard/database, apps/dokploy/components/dashboard/postgres, apps/dokploy/components/dashboard/mysql, apps/dokploy/components/dashboard/mariadb, apps/dokploy/components/dashboard/mongo, apps/dokploy/components/dashboard/redis, apps/dokploy/components/dashboard/libsql, apps/dokploy/components/dashboard/onboarding | `[{"at": "apps/dokploy/pages/dashboard/projects.tsx:11", "has": "<ShowProjects />"}, {"at": "apps/dokploy/components/dashboard/application/general/show.tsx:48", "has": "api.application.deploy.useMutation()"}]` | GET /dashboard/home, GET /dashboard/projects, GET /dashboard/overview, GET /dashboard/deployments, GET /dashboard/project/[projectId]/environment/[environmentId], GET /dashboard/sandboxes |  |  |  |  |  |
| Infrastructure and monitoring screens | schermata |  | Web application | Browser | Operational views showing host and container telemetry, Docker resources, Swarm cluster nodes, Traefik configuration, access logs, and scheduled jobs. | apps/dokploy/pages/dashboard/monitoring.tsx, apps/dokploy/pages/dashboard/docker.tsx, apps/dokploy/pages/dashboard/swarm.tsx, apps/dokploy/pages/dashboard/traefik.tsx, apps/dokploy/pages/dashboard/networks.tsx, apps/dokploy/pages/dashboard/requests.tsx, apps/dokploy/pages/dashboard/schedules.tsx, apps/dokploy/components/dashboard/monitoring, apps/dokploy/components/dashboard/docker, apps/dokploy/components/dashboard/swarm, apps/dokploy/components/dashboard/file-system, apps/dokploy/components/dashboard/requests | `[{"at": "apps/dokploy/pages/dashboard/monitoring.tsx:8", "has": "ShowPaidMonitoring"}, {"at": "apps/dokploy/components/dashboard/monitoring/paid/servers/show-paid-monitoring.tsx:75", "has": "api.server.getServerMetrics.useQuery"}]` | GET /dashboard/monitoring, GET /dashboard/docker, GET /dashboard/swarm, GET /dashboard/traefik, GET /dashboard/networks, GET /dashboard/requests, GET /dashboard/schedules |  |  |  |  |  |
| Settings and administration screens | schermata |  | Web application | Browser | Administrative screens for web server settings, remote and cloud servers, Stripe billing, Git/DNS/Vault/AI/telemetry providers, notifications, users, SSO, licenses, whitelabeling, and Swagger API docs. | apps/dokploy/pages/dashboard/settings, apps/dokploy/pages/swagger.tsx, apps/dokploy/components/dashboard/settings, apps/dokploy/components/proprietary/audit-logs, apps/dokploy/components/proprietary/license-keys, apps/dokploy/components/proprietary/roles, apps/dokploy/components/proprietary/sso, apps/dokploy/components/proprietary/whitelabeling, apps/dokploy/components/shared | `[{"at": "apps/dokploy/pages/dashboard/settings/billing.tsx:12", "has": "<ShowBilling />"}, {"at": "apps/dokploy/pages/dashboard/settings/sso.tsx:39", "has": "<SSOSettings />"}]` | GET /dashboard/settings/server, GET /dashboard/settings/servers, GET /dashboard/settings/cloud-servers, GET /dashboard/settings/billing, GET /dashboard/settings/users, GET /dashboard/settings/git-providers, GET /dashboard/settings/destinations, GET /dashboard/settings/notifications, GET /dashboard/settings/ai, GET /dashboard/settings/dns, GET /dashboard/settings/secrets, GET /dashboard/settings/logs-and-metrics, GET /dashboard/settings/sso, GET /dashboard/settings/license, GET /dashboard/settings/audit-logs, GET /swagger |  |  |  |  |  |
| Custom HTTP and Next.js server | servizio o API |  | Web application |  | Custom Node HTTP server booting Next.js, attaching seven WebSocket upgrade handlers, initializing Traefik and cron jobs, and starting the self-hosted deployment worker. | apps/dokploy/server/server.ts, apps/dokploy/next.config.mjs, apps/dokploy/server/utils/http-audit.ts, apps/dokploy/pages/_app.tsx, apps/dokploy/pages/_document.tsx, apps/dokploy/pages/_error.tsx | `[{"at": "apps/dokploy/server/server.ts:50", "has": "http.createServer"}, {"at": "apps/dokploy/server/server.ts:70", "has": "server.listen(PORT, HOST)"}]` |  |  |  |  |  |  |
| tRPC and OpenAPI endpoints | servizio o API |  | Web application |  | 65 tRPC routers exposed both over tRPC RPC and REST OpenAPI, plus health check and one-shot remote server connect endpoints. | apps/dokploy/pages/api/trpc/[trpc].ts, apps/dokploy/pages/api/[...trpc].ts, apps/dokploy/pages/api/health.ts, apps/dokploy/pages/api/connect/[token].ts, apps/dokploy/server/api, apps/dokploy/utils/api.ts, apps/dokploy/server/utils/deploy.ts, apps/dokploy/server/utils/backup.ts, apps/dokploy/server/utils/stripe.ts, apps/dokploy/server/utils/billing.ts, apps/dokploy/server/utils/connect-server.ts | `[{"at": "apps/dokploy/server/api/root.ts:73", "has": "export const appRouter = createTRPCRouter("}, {"at": "apps/dokploy/pages/api/[...trpc].ts:76", "has": "createOpenApiNextHandler"}]` | GET /api/trpc/[trpc], POST /api/trpc/[trpc], * /api/[...trpc], GET /api/health, GET /api/connect/[token], POST /api/connect/[token] |  |  |  |  |  |
| Authentication endpoints | autenticazione |  | Web application |  | Next.js catch-all handler delegating Better Auth endpoints (session, sign-in, sign-up, OAuth, SSO, SCIM, passkeys, 2FA, organizations) and the browser auth client. | apps/dokploy/pages/api/auth/[...all].ts, apps/dokploy/lib/auth-client.ts, apps/dokploy/lib/secure-cookies.ts | `[{"at": "apps/dokploy/pages/api/auth/[...all].ts:9", "has": "toNodeHandler(auth.handler)"}, {"at": "apps/dokploy/lib/auth-client.ts:13", "has": "createAuthClient"}]` | * /api/auth/[...all] |  |  |  |  |  |
| Deployment and provider webhooks | servizio o API |  | Web application |  | Webhook and OAuth callback endpoints for GitHub Apps, GitLab, Bitbucket, Gitea, and generic refresh-token deployment triggers. | apps/dokploy/pages/api/deploy, apps/dokploy/pages/api/providers | `[{"at": "apps/dokploy/pages/api/deploy/github.ts:51", "has": "export default async function handler"}, {"at": "apps/dokploy/pages/api/providers/github/setup.ts:57", "has": "POST /app-manifests/{code}/conversions"}]` | POST /api/deploy/[refreshToken], POST /api/deploy/compose/[refreshToken], POST /api/deploy/github, GET /api/providers/github/setup, POST /api/providers/github/webhook, GET /api/providers/gitlab/authorize, GET /api/providers/gitlab/callback, GET /api/providers/gitea/authorize, GET /api/providers/gitea/callback |  |  |  |  |  |
| Stripe webhook endpoint | gateway |  | Web application |  | Signed Stripe webhook receiver updating subscription quantities, cloud server provisioning/suspension, invoices, and payment notifications. | apps/dokploy/pages/api/stripe/webhook.ts, apps/dokploy/server/utils/stripe-notifications.ts | `[{"at": "apps/dokploy/pages/api/stripe/webhook.ts:65", "has": "stripe.webhooks.constructEvent"}]` | POST /api/stripe/webhook |  |  |  |  |  |
| Real-time WebSocket endpoints | servizio o API |  | Web application |  | Seven authenticated WebSocket upgrade endpoints streaming deployment logs, container logs, SSH/PTY terminals, sandbox shells, and live Docker stats. | apps/dokploy/server/wss | `[{"at": "apps/dokploy/server/wss/listen-deployment.ts:31", "has": "pathname === \"/listen-deployment\""}, {"at": "apps/dokploy/server/wss/terminal.ts:87", "has": "pathname === \"/terminal\""}]` | GET /drawer-logs, GET /listen-deployment, GET /docker-container-logs, GET /docker-container-terminal, GET /terminal, GET /sandbox-exec, GET /listen-docker-stats-monitoring |  |  |  |  |  |
| In-memory deployment queue | coda |  | Web application |  | Per-server FIFO in-memory deployment queue and worker used in self-hosted mode to serialize and execute application, compose, and preview deployments. | apps/dokploy/server/queues | `[{"at": "apps/dokploy/server/queues/queueSetup.ts:44", "has": "new InMemoryQueue("}, {"at": "apps/dokploy/server/queues/deployments-queue.ts:18", "has": "export const processDeploymentJob"}]` |  |  |  |  |  |  |
| Cloud billing and lifecycle jobs | lavoro a orario |  | Web application |  | Cloud-mode node-schedule jobs handling cloud server payment reminders, bandwidth monitoring, suspension cleanup, interrupted provisioning recovery, onboarding nudges, and inactive account deactivation. | apps/dokploy/server/utils/cloud-server-billing.ts, apps/dokploy/server/utils/cloud-server-notifications.ts, apps/dokploy/server/utils/inactive-accounts.ts, apps/dokploy/server/utils/onboarding-emails.ts, apps/dokploy/server/utils/trial-notifications.ts, apps/dokploy/server/utils/account-deletion.ts | `[{"at": "apps/dokploy/server/utils/cloud-server-billing.ts:906", "has": "export const initCloudServerCrons"}, {"at": "apps/dokploy/server/utils/inactive-accounts.ts:48", "has": "export const initInactiveAccountsJob"}]` |  |  |  |  |  |  |
| Bootstrap and CLI maintenance scripts | altro |  | Web application |  | Standalone TypeScript entry points for local/server bootstrap, password and 2FA resets, ownership transfer, auth secret rotation, OpenAPI generation, and esbuild server bundling. | apps/dokploy/setup.ts, apps/dokploy/reset-password.ts, apps/dokploy/reset-2fa.ts, apps/dokploy/transfer-ownership.ts, apps/dokploy/scripts, apps/dokploy/esbuild.config.ts | `[{"at": "apps/dokploy/setup.ts:17", "has": "setupDirectories();"}, {"at": "apps/dokploy/esbuild.config.ts:24", "has": "server: \"server/server.ts\""}]` |  |  |  |  |  |  |
| Unit and integration test suite | altro |  | Web application |  | Vitest test suite containing 221 unit/mock *.test.ts files matched by vitest.config.ts (plus 1 *.test.tsx component test file) and 6 real Docker-backed integration test files covering compose, Traefik, backups, deployments, and Vector validation. | apps/dokploy/__test__ | `[{"at": "apps/dokploy/__test__/vitest.config.ts:9", "has": "export default defineConfig("}]` |  |  |  |  |  |  |
| Deployment API routes | servizio o API |  | Deployment API |  | Hono API protected by X-API-Key that emits Inngest deployment/cancellation events, serves the Inngest deployment function, and queries Inngest job runs. | apps/api/src | `[{"at": "apps/api/src/index.ts:121", "has": "app.post(\"/deploy\""}, {"at": "apps/api/src/index.ts:227", "has": "\"/api/inngest\""}]` | POST /deploy, POST /cancel-deployment, GET /jobs, GET /health, GET /api/inngest, POST /api/inngest, PUT /api/inngest |  |  |  |  |  |
| Schedules API routes | servizio o API |  | Schedules service |  | Hono API protected by X-API-Key that registers, updates, and removes repeatable BullMQ cron jobs. | apps/schedules/src/index.ts, apps/schedules/src/schema.ts, apps/schedules/src/logger.ts | `[{"at": "apps/schedules/src/index.ts:53", "has": "app.post(\"/create-backup\""}, {"at": "apps/schedules/src/index.ts:99", "has": "app.post(\"/remove-job\""}]` | POST /create-backup, POST /update-backup, POST /remove-job, GET /health |  |  |  |  |  |
| Backup and schedule workers | coda |  | Schedules service | Redis | BullMQ backupQueue and three concurrent Redis workers restoring scheduled jobs at startup and running database backups, volume backups, custom schedules, and Docker cleanups. | apps/schedules/src/queue.ts, apps/schedules/src/workers.ts, apps/schedules/src/utils.ts | `[{"at": "apps/schedules/src/queue.ts:5", "has": "new Queue(\"backupQueue\""}, {"at": "apps/schedules/src/workers.ts:6", "has": "export const firstWorker = new Worker("}]` |  |  |  |  |  |  |
| Metrics API | servizio o API |  | Monitoring agent |  | Fiber HTTP server authenticated with a Bearer token from METRICS_CONFIG exposing stored server and container metrics. | apps/monitoring/main.go, apps/monitoring/middleware/auth.go, apps/monitoring/config/metrics.go | `[{"at": "apps/monitoring/main.go:65", "has": "app.Get(\"/metrics\""}, {"at": "apps/monitoring/main.go:107", "has": "app.Get(\"/metrics/containers\""}]` | GET /health, GET /metrics, GET /metrics/containers |  |  |  |  |  |
| Host and container collectors | lavoro a orario |  | Monitoring agent |  | Periodic Go tickers sampling host CPU/memory/disk/network via gopsutil and container stats via docker stats, persisting metrics and firing threshold callbacks. | apps/monitoring/monitoring/monitor.go, apps/monitoring/containers | `[{"at": "apps/monitoring/main.go:146", "has": "monitoring.GetServerMetrics()"}, {"at": "apps/monitoring/monitoring/monitor.go:187", "has": "func CheckThresholds("}]` |  |  |  |  |  |  |
| Metrics retention cleanup job | lavoro a orario |  | Monitoring agent |  | Cron job powered by robfig/cron that prunes server_metrics and container_metrics rows older than RetentionDays. | apps/monitoring/database/cleanup.go | `[{"at": "apps/monitoring/database/cleanup.go:34", "has": "func StartMetricsCleanup("}]` |  |  |  |  |  |  |
| Better Auth engine | autenticazione |  | Shared server library |  | Better Auth configuration, request validator (session cookie and x-api-key), OAuth/SSO/SCIM/passkey/2FA plugins, RBAC statements, and secret encryption. | packages/server/src/lib/auth.ts, packages/server/src/lib/auth-secret.ts, packages/server/src/lib/access-control.ts, packages/server/src/lib/encryption.ts, packages/server/src/lib/encryption-secret.ts, packages/server/src/auth | `[{"at": "packages/server/src/lib/auth.ts:227", "has": "betterAuth({"}, {"at": "packages/server/src/lib/auth.ts:838", "has": "export const validateRequest"}]` |  |  |  |  |  |  |
| Build and deployment engine | funzionalità |  | Shared server library |  | Git checkout, Dockerfile/Nixpacks/Railpack/Buildpacks/Static builds, Docker Swarm and Compose orchestration, managed database provisioning, and Traefik route generation. | packages/server/src/utils/builders, packages/server/src/utils/docker, packages/server/src/utils/databases, packages/server/src/utils/providers, packages/server/src/utils/traefik, packages/server/src/utils/sandbox, packages/server/src/utils/process, packages/server/src/utils/servers, packages/server/src/utils/cluster, packages/server/src/utils/watch-paths, packages/server/src/services/application.ts, packages/server/src/services/compose.ts, packages/server/src/services/domain.ts, packages/server/src/services/postgres.ts, packages/server/src/services/mysql.ts, packages/server/src/services/mariadb.ts, packages/server/src/services/mongo.ts, packages/server/src/services/redis.ts, packages/server/src/services/libsql.ts, packages/server/src/services/deployment.ts, packages/server/src/services/preview-deployment.ts, packages/server/src/services/sandbox.ts | `[{"at": "packages/server/src/services/application.ts:178", "has": "export const deployApplication"}, {"at": "packages/server/src/utils/builders/index.ts:278", "has": "await docker.createService(settings);"}]` |  |  |  |  |  |  |
| Backup and restore engine | funzionalità |  | Shared server library |  | Database dump and Docker volume backup/restore pipelines uploading to S3-compatible destinations via rclone, plus encrypted project export and import. | packages/server/src/utils/backups, packages/server/src/utils/restore, packages/server/src/utils/volume-backups, packages/server/src/services/backup.ts, packages/server/src/services/destination.ts, packages/server/src/services/volume-backups.ts, packages/server/src/services/project-export-import | `[{"at": "packages/server/src/utils/backups/postgres.ts:19", "has": "export const runPostgresBackup"}, {"at": "packages/server/src/services/project-export-import/export.ts:87", "has": "export const exportProject"}]` |  |  |  |  |  |  |
| Notification and email dispatcher | funzionalità |  | Shared server library |  | React Email templates and multi-channel notifier dispatching operational and auth messages across SMTP, Resend, Slack, Discord, Telegram, Gotify, ntfy, Mattermost, Lark, Teams, Pushover, and custom webhooks. | packages/server/src/utils/notifications, packages/server/src/verification, packages/server/src/emails, packages/server/src/services/notification.ts | `[{"at": "packages/server/src/utils/notifications/utils.ts:19", "has": "export const sendEmailNotification"}, {"at": "packages/server/src/verification/send-verification-email.tsx:7", "has": "export const sendEmail"}]` |  |  |  |  |  |  |
| Cloud, DNS, Vault, AI and telemetry adapters | funzionalità |  | Shared server library |  | External integration adapters for DigitalOcean cloud servers, DNS providers, secret vaults, AI model providers, Vector telemetry sinks, PostHog/HubSpot tracking, and Dokploy templates. | packages/server/src/utils/digitalocean.ts, packages/server/src/utils/digitalocean-api.ts, packages/server/src/services/cloud-server.ts, packages/server/src/utils/dns, packages/server/src/services/dns-provider.ts, packages/server/src/utils/vault, packages/server/src/services/vault-provider.ts, packages/server/src/utils/ai, packages/server/src/services/ai.ts, packages/server/src/services/logs-and-metrics, packages/server/src/utils/tracking, packages/server/src/templates | `[{"at": "packages/server/src/utils/digitalocean.ts:64", "has": "https://api.digitalocean.com"}, {"at": "packages/server/src/utils/ai/select-ai-provider.ts:31", "has": "case \"openai\":"}]` |  |  |  |  |  |  |
| Enterprise and scheduled tasks | lavoro a orario |  | Shared server library |  | Enterprise license validation cron, SSO/SCIM/Forward Auth/whitelabeling/audit-log services, self-hosted scheduled command runner, and startup deployment recovery. | packages/server/src/services/proprietary, packages/server/src/utils/crons, packages/server/src/utils/schedules, packages/server/src/utils/startup, packages/server/src/lib/audit-stream.ts, packages/server/src/services/settings.ts, packages/server/src/services/server.ts | `[{"at": "packages/server/src/utils/crons/enterprise.ts:12", "has": "export const initEnterpriseBackupCronJobs"}, {"at": "packages/server/src/services/proprietary/audit-log.ts:30", "has": "export const createAuditLog"}]` |  |  |  |  |  |  |
| Host runtime data directory | filesystem |  | Shared server library | Managed host | Runtime directory tree (/etc/dokploy in production, .docker in development) storing Traefik YAML configs, acme.json, SSH keys, deployment logs, cloned repositories, Vector configs, and backup locks. | packages/server/src/constants/index.ts, packages/server/src/setup, packages/server/src/utils/filesystem | `[{"at": "packages/server/src/constants/index.ts:127", "has": "export const paths ="}, {"at": "packages/server/src/setup/traefik-setup.ts:590", "has": "export const createDefaultTraefikConfig"}]` |  |  |  |  |  |  |
| User and organization records | entità |  | Primary database | Primary database | PostgreSQL tables storing user accounts, credentials, sessions, organizations, memberships, API keys, 2FA, SSO/SCIM providers, and audit logs. | packages/server/src/db/schema/user.ts, packages/server/src/db/schema/account.ts, packages/server/src/db/schema/session.ts, packages/server/src/db/schema/sso.ts, packages/server/src/db/schema/scim.ts, packages/server/src/db/schema/ownership-transfer.ts, packages/server/src/db/schema/audit-log.ts, store:postgresql/user, store:postgresql/organization, store:postgresql/member, store:postgresql/session, store:postgresql/apikey | `[{"at": "packages/server/src/db/schema/user.ts:32", "has": "pgTable(\"user\""}, {"at": "packages/server/src/db/schema/account.ts:60", "has": "pgTable(\"organization\""}]` |  |  |  |  |  |  |
| Project and service records | entità |  | Primary database | Primary database | PostgreSQL tables for projects, environments, applications, Compose services, managed databases, domains, deployments, preview deployments, rollbacks, and sandboxes. | packages/server/src/db/schema/project.ts, packages/server/src/db/schema/environment.ts, packages/server/src/db/schema/application.ts, packages/server/src/db/schema/compose.ts, packages/server/src/db/schema/deployment.ts, packages/server/src/db/schema/preview-deployments.ts, packages/server/src/db/schema/domain.ts, packages/server/src/db/schema/postgres.ts, packages/server/src/db/schema/mysql.ts, packages/server/src/db/schema/mariadb.ts, packages/server/src/db/schema/mongo.ts, packages/server/src/db/schema/redis.ts, packages/server/src/db/schema/libsql.ts, packages/server/src/db/schema/sandbox.ts, packages/server/src/db/schema/mount.ts, packages/server/src/db/schema/port.ts, packages/server/src/db/schema/redirects.ts, packages/server/src/db/schema/security.ts, packages/server/src/db/schema/rollbacks.ts, packages/server/src/db/schema/network.ts, packages/server/src/db/schema/patch.ts, packages/server/src/db/schema/tag.ts, packages/server/src/db/schema/transfer.ts, store:postgresql/project, store:postgresql/application, store:postgresql/compose, store:postgresql/deployment | `[{"at": "packages/server/src/db/schema/project.ts:11", "has": "pgTable(\"project\""}, {"at": "packages/server/src/db/schema/application.ts:89", "has": "pgTable(\"application\""}]` |  |  |  |  |  |  |
| Server, backup and integration records | entità |  | Primary database | Primary database | PostgreSQL tables holding servers, cloud servers, backup schedules, S3 destinations, notification channels, Git/DNS/Vault/AI/telemetry providers, certificates, SSH keys, and instance settings. | packages/server/src/db/schema/server.ts, packages/server/src/db/schema/cloud-server.ts, packages/server/src/db/schema/backups.ts, packages/server/src/db/schema/volume-backups.ts, packages/server/src/db/schema/schedule.ts, packages/server/src/db/schema/destination.ts, packages/server/src/db/schema/notification.ts, packages/server/src/db/schema/git-provider.ts, packages/server/src/db/schema/github.ts, packages/server/src/db/schema/gitlab.ts, packages/server/src/db/schema/bitbucket.ts, packages/server/src/db/schema/gitea.ts, packages/server/src/db/schema/registry.ts, packages/server/src/db/schema/ssh-key.ts, packages/server/src/db/schema/certificate.ts, packages/server/src/db/schema/ai.ts, packages/server/src/db/schema/dns-provider.ts, packages/server/src/db/schema/vault-provider.ts, packages/server/src/db/schema/telemetry-provider.ts, packages/server/src/db/schema/web-server-settings.ts, packages/server/src/db/schema/forward-auth.ts, store:postgresql/server, store:postgresql/backup, store:postgresql/notification, store:postgresql/webServerSettings | `[{"at": "packages/server/src/db/schema/server.ts:32", "has": "pgTable(\"server\""}, {"at": "packages/server/src/db/schema/backups.ts:35", "has": "pgTable(\"backup\""}]` |  |  |  |  |  |  |
| Server and container metric records | entità |  | Monitoring database | Monitoring database | SQLite tables server_metrics and container_metrics storing periodic CPU, memory, disk, network, and block I/O snapshots. | apps/monitoring/database/db.go, apps/monitoring/database/server.go, apps/monitoring/database/containers.go, store:sqlite/server_metrics, store:sqlite/container_metrics | `[{"at": "apps/monitoring/database/db.go:21", "has": "CREATE TABLE IF NOT EXISTS server_metrics"}]` |  |  |  |  |  |  |
| CI and release workflows | altro |  | Repository automation | Github Actions | GitHub Actions pipelines running PR builds, Vitest unit/real tests, typechecks, Biome formatting, multi-arch Docker image releases, OpenAPI repo sync, and upgrade integration tests. | .github/workflows | `[{"at": ".github/workflows/pull-request.yml:15", "has": "job: [build, test, test:real, typecheck]"}, {"at": ".github/workflows/dokploy.yml:1", "has": "name: Dokploy Docker Build"}]` |  |  |  |  |  |  |
| Container image definitions | altro |  | Repository automation |  | Five multi-stage Dockerfiles and build scripts packaging the self-hosted panel, cloud panel, deployment API, schedules service, and Go monitoring agent. | Dockerfile, Dockerfile.cloud, Dockerfile.monitoring, Dockerfile.schedule, Dockerfile.server, apps/dokploy/docker | `[{"at": "Dockerfile:76", "has": "dist/server.mjs"}, {"at": "Dockerfile.monitoring:21", "has": "go build -o main main.go"}]` |  |  |  |  |  |  |
| Operator | attore | external |  |  | Authenticated user deploying and operating projects, applications, databases, backups, and monitoring in Dokploy. |  | `[{"at": "apps/dokploy/pages/index.tsx:118", "has": "authClient.signIn.email"}]` |  | apps/dokploy/pages/dashboard/projects.tsx:11, apps/dokploy/components/dashboard/application/general/show.tsx:48 |  |  |  |  |
| Administrator | attore | external |  |  | Instance or organization owner managing users, billing, cloud servers, SSO, licenses, Traefik, and maintenance CLI commands. |  | `[{"at": "apps/dokploy/pages/register.tsx:109", "has": "authClient.signUp.email"}]` |  | apps/dokploy/pages/register.tsx:109, apps/dokploy/pages/dashboard/settings/billing.tsx:12 |  |  |  |  |
| Developer | attore | external |  |  | Contributor setting up the monorepo locally, running tests, and opening pull requests. |  | `[{"at": "CONTRIBUTING.md:74", "has": "pnpm run dokploy:setup"}]` |  | CONTRIBUTING.md:74, .github/workflows/pull-request.yml:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the Next.js dashboard, holding Better Auth session cookies, and opening WebSocket streams. |  | `[{"at": "apps/dokploy/utils/api.ts:22", "has": "typeof window !== \"undefined\""}]` |  | apps/dokploy/pages/_app.tsx:28, apps/dokploy/utils/api.ts:22 |  |  |  |  |
| Managed host | dispositivo | external |  |  | Local or remote SSH-managed Linux server running Docker Engine/Swarm, Traefik, Vector, and the Dokploy monitoring agent. |  | `[{"at": "apps/monitoring/monitoring/monitor.go:57", "has": "/etc/os-release"}]` |  | packages/server/src/setup/server-setup.ts:570, apps/monitoring/monitoring/monitor.go:57 |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL 16 server storing all control-plane state for the web application, deployment API, and schedules service. |  | `[{"at": "packages/server/src/setup/postgres-setup.ts:5", "has": "\"postgres:16\""}]` |  | packages/server/src/db/index.ts:20, packages/server/src/setup/postgres-setup.ts:5 | postgresql | provider | primary relational database server | PostgreSQL wire protocol via postgres.js and Drizzle ORM |
| Redis | database | external |  |  | Redis server backing repeatable backup and scheduled command queues in apps/schedules. |  | `[{"at": "apps/schedules/src/queue.ts:7", "has": "process.env.REDIS_URL"}]` |  | apps/schedules/src/queue.ts:5, apps/schedules/src/workers.ts:6 | redis | provider | BullMQ job queue broker for cloud schedules | Redis protocol via ioredis and BullMQ |
| SQLite | database | external |  |  | Embedded SQLite engine used by apps/monitoring to store server and container metrics. |  | `[{"at": "apps/monitoring/go.mod:8", "has": "github.com/mattn/go-sqlite3"}]` |  | apps/monitoring/database/db.go:14, apps/monitoring/go.mod:8 | sqlite | provider | embedded time-series database for host monitoring | CGO SQLite driver in Go monitoring agent |
| Docker | altro | external |  |  | Docker Engine and Docker Swarm running user applications, Compose stacks, databases, Traefik, monitoring, and Vector agents. |  | `[{"at": "packages/server/src/constants/index.ts:88", "has": "\"/var/run/docker.sock\""}]` |  | packages/server/src/constants/index.ts:88, packages/server/src/utils/builders/index.ts:278 | docker | provider | container and Swarm runtime | Docker Engine API via dockerode and CLI over local socket or SSH |
| Traefik | servizio o API | external |  |  | Edge reverse proxy deployed by Dokploy to route domain traffic and manage ACME TLS certificates. |  | `[{"at": "packages/server/src/setup/traefik-setup.ts:489", "has": "/etc/dokploy/traefik/dynamic"}]` |  | packages/server/src/setup/traefik-setup.ts:590, packages/server/src/services/domain.ts:41 | traefik | provider | HTTP/HTTPS reverse proxy and TLS router | file provider YAML configs and Docker/Swarm labels |
| Let's Encrypt | servizio o API | external |  |  | ACME certificate resolver configured in Traefik static configuration for automatic HTTPS. |  | `[{"at": "packages/server/src/setup/traefik-setup.ts:516", "has": "letsencrypt:"}]` |  | packages/server/src/setup/traefik-setup.ts:516 |  | provider | automated TLS certificate authority | ACME HTTP challenge configured in Traefik |
| Inngest | servizio o API | external |  |  | Event-driven queue orchestrating per-server serialized deployment runs in apps/api. |  | `[{"at": "apps/api/src/index.ts:20", "has": "new Inngest("}]` |  | apps/api/src/index.ts:20, apps/api/src/service.ts:71 | inngest | provider | durable workflow queue for cloud deployments | event SDK calls, REST runs API, and /api/inngest webhook callback |
| Stripe | gateway | external |  |  | Payment gateway managing Dokploy Cloud plans, server quantity metering, and cloud server subscriptions. |  | `[{"at": "apps/dokploy/server/api/routers/stripe.ts:211", "has": "stripe.checkout.sessions.create"}]` |  | apps/dokploy/server/api/routers/stripe.ts:211, apps/dokploy/pages/api/stripe/webhook.ts:65 | stripe | provider | subscription billing and payment processor | Stripe SDK API calls and signed webhooks |
| DigitalOcean | servizio o API | external |  |  | Cloud infrastructure provider used by Dokploy Cloud to provision, resize, monitor bandwidth of, and delete managed droplets. |  | `[{"at": "packages/server/src/utils/digitalocean.ts:64", "has": "https://api.digitalocean.com"}]` |  | packages/server/src/utils/digitalocean.ts:64, packages/server/src/services/cloud-server.ts:414 | digitalocean | provider | managed cloud server droplet infrastructure | REST API calls via openapi-fetch client |
| SMTP mail server | servizio o API | external |  |  | Configured SMTP relay delivering verification emails, invitations, password resets, billing notices, and operational alerts. |  | `[{"at": "packages/server/src/utils/notifications/utils.ts:34", "has": "nodemailer.createTransport"}]` |  | packages/server/src/verification/send-verification-email.tsx:22, packages/server/src/utils/notifications/utils.ts:34 |  | provider | outgoing transactional and alert email delivery | SMTP protocol via Nodemailer |
| Resend | servizio o API | external |  |  | Email API provider configured per organization for build, backup, restart, and server threshold alerts. |  | `[{"at": "packages/server/src/utils/notifications/utils.ts:62", "has": "new Resend(connection.apiKey)"}]` |  | packages/server/src/utils/notifications/utils.ts:62 | resend | provider | API-based notification email delivery | HTTPS API calls via Resend SDK |
| PostHog | servizio o API | external |  |  | Analytics service recording cloud sign-ups, billing conversions, and usage events. |  | `[{"at": "packages/server/src/utils/tracking/posthog.ts:7", "has": "https://us.i.posthog.com"}]` |  | packages/server/src/utils/tracking/posthog.ts:7, apps/dokploy/components/shared/analytics.tsx:3 | posthog | provider | cloud product analytics | browser SDK and server HTTPS event capture |
| HubSpot | servizio o API | external |  |  | CRM platform receiving cloud user sign-up submissions and lifecycle updates. |  | `[{"at": "packages/server/src/utils/tracking/hubspot.ts:102", "has": "api.hsforms.com"}]` |  | packages/server/src/utils/tracking/hubspot.ts:102, apps/dokploy/components/shared/analytics.tsx:59 | hubspot | provider | cloud CRM lead tracking | browser script and server REST API calls |
| Google Tag Manager | servizio o API | external |  |  | Browser tag container loaded in cloud mode to emit sign_up and new_subscription dataLayer events. |  | `[{"at": "apps/dokploy/components/shared/analytics.tsx:52", "has": "googletagmanager.com/gtm.js"}]` |  | apps/dokploy/components/shared/analytics.tsx:52 |  | provider | cloud marketing tag loader | script loaded by browser pages |
| Dokploy License API | servizio o API | external |  |  | External licensing server at licenses-api.dokploy.com verifying enterprise keys on activation and every three days. |  | `[{"at": "packages/server/src/utils/crons/enterprise.ts:10", "has": "https://licenses-api.dokploy.com"}]` |  | packages/server/src/utils/crons/enterprise.ts:10, packages/server/src/utils/crons/enterprise.ts:47 |  | provider | enterprise license validation service | HTTPS POST validation calls |
| Dokploy Templates Hub | servizio o API | external |  |  | Template catalog at templates.dokploy.com fetched by the dashboard when deploying prebuilt open-source blueprints. |  | `[{"at": "packages/server/src/templates/github.ts:58", "has": "https://templates.dokploy.com"}]` |  | packages/server/src/templates/github.ts:58 |  | provider | catalog of one-click compose templates | HTTPS JSON and file fetches |
| Vector | altro | external |  |  | Vector telemetry collector deployed by Dokploy alongside cAdvisor to ship container logs and metrics to external observability sinks. |  | `[{"at": "packages/server/src/setup/vector-setup.ts:34", "has": "timberio/vector"}]` |  | packages/server/src/setup/vector-setup.ts:34, packages/server/src/setup/vector-setup.ts:631 | vector | provider | host log and metrics forwarding agent | Docker Swarm service managed with generated YAML config |
| Docker Hub | altro | external |  |  | Registry hosting dokploy/dokploy, dokploy/monitoring, and base images, also queried by Dokploy for version update checks. |  | `[{"at": "packages/server/src/services/settings.ts:55", "has": "hub.docker.com/v2/repositories/dokploy/dokploy/tags"}]` |  | packages/server/src/services/settings.ts:55, .github/workflows/dokploy.yml:51 | docker-hub | provider | container image registry and update feed | image pulls, pushes from CI, and tags API checks |
| Github Actions | servizio o API | external |  |  | Automation platform executing PR builds, tests, Docker multi-arch releases, OpenAPI sync, and upgrade integration tests. |  | `[{"at": ".github/workflows/pull-request.yml:12", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/pull-request.yml:1, .github/workflows/dokploy.yml:1 | github.actions | provider | CI/CD workflow runner | workflow definitions triggered by repository events |
| GitHub | servizio o API | external |  |  | Git hosting and OAuth identity platform integrated for repository deployments, PR preview deployments, and user sign-in. |  | `[{"at": "packages/server/src/utils/providers/github.ts:14", "has": "https://api.github.com"}]` |  | apps/dokploy/pages/api/deploy/github.ts:15, apps/dokploy/pages/api/providers/github/setup.ts:57, packages/server/src/lib/auth.ts:298 | github | piattaforma di integrazione | source repository host, webhook source, and OAuth provider | GitHub App manifest/API calls, webhooks, git clone, and OAuth |
| Gitlab | servizio o API | external |  |  | GitLab SaaS or self-hosted instances connected for repository listing, cloning, and push-triggered deployments. |  | `[{"at": "apps/dokploy/pages/api/providers/gitlab/callback.ts:70", "has": "/oauth/token"}]` |  | apps/dokploy/pages/api/providers/gitlab/authorize.ts:45, apps/dokploy/pages/api/providers/gitlab/callback.ts:70 | gitlab | piattaforma di integrazione | source repository host and deployment webhook source | OAuth authorization, REST API calls, git clone, and webhooks |
| Atlassian Bitbucket | servizio o API | external |  |  | Bitbucket repositories integrated for source deployment and refresh-token webhooks. |  | `[{"at": "packages/server/src/utils/providers/bitbucket.ts:142", "has": "api.bitbucket.org"}]` |  | packages/server/src/utils/providers/bitbucket.ts:142 | atlassian.bitbucket | piattaforma di integrazione | source repository host and deployment webhook source | REST API calls, git clone, and push webhooks |
| Gitea | servizio o API | external |  |  | Gitea instances integrated for repository access and automated deployments. |  | `[{"at": "apps/dokploy/pages/api/providers/gitea/callback.ts:13", "has": "/login/oauth/access_token"}]` |  | apps/dokploy/pages/api/providers/gitea/callback.ts:13 | gitea | piattaforma di integrazione | self-hosted Git repository provider | OAuth authorization, REST API calls, and push webhooks |
| Google | servizio o API | external |  |  | Google OAuth social sign-in configured in Better Auth. |  | `[{"at": "packages/server/src/lib/auth.ts:303", "has": "GOOGLE_CLIENT_ID"}]` |  | packages/server/src/lib/auth.ts:302 | google | piattaforma di integrazione | social sign-in identity provider | OAuth 2.0 redirects via Better Auth |
| AWS S3 | database | external |  |  | AWS S3 and S3-compatible object storage buckets storing database and volume backups. |  | `[{"at": "packages/server/src/utils/backups/postgres.ts:44", "has": ":s3:${destination.bucket}"}]` |  | packages/server/src/utils/backups/postgres.ts:44 | aws.s3 | piattaforma di integrazione | object storage destination for backups | S3 protocol via rclone CLI |
| Cloudflare | servizio o API | external |  |  | External DNS provider (alongside Route 53, OVH, Porkbun, and Infomaniak) managed from Dokploy DNS settings. |  | `[{"at": "packages/server/src/utils/dns/cloudflare.ts:17", "has": "https://api.cloudflare.com/client/v4"}]` |  | packages/server/src/utils/dns/cloudflare.ts:17 | cloudflare | piattaforma di integrazione | DNS zone and record management | HTTPS REST API calls |
| Openai | servizio o API | external |  |  | AI provider (alongside Anthropic, Azure, Mistral, Cohere, Ollama, Gemini, Perplexity, OpenRouter, and DeepInfra) powering AI deployment suggestions. |  | `[{"at": "packages/server/src/utils/ai/select-ai-provider.ts:32", "has": "createOpenAI("}]` |  | packages/server/src/utils/ai/select-ai-provider.ts:31 | openai | piattaforma di integrazione | AI model provider for service and compose generation | HTTPS API calls via Vercel AI SDK |
| Anthropic | servizio o API | external |  |  | Anthropic Claude API option for Dokploy AI compose and template generation. |  | `[{"at": "packages/server/src/utils/ai/select-ai-provider.ts:57", "has": "createAnthropic("}]` |  | packages/server/src/utils/ai/select-ai-provider.ts:56 | anthropic | piattaforma di integrazione | AI model provider for service and compose generation | HTTPS API calls via Vercel AI SDK |
| Slack | servizio o API | external |  |  | Team chat webhook receiving build, backup, cleanup, restart, and server threshold alerts. |  | `[{"at": "packages/server/src/utils/notifications/utils.ts:167", "has": "export const sendSlackNotification"}]` |  | packages/server/src/utils/notifications/utils.ts:167 | slack | piattaforma di integrazione | alert notification channel | incoming HTTPS webhook calls |
| Discord | servizio o API | external |  |  | Discord webhook destination receiving Dokploy deployment and server alerts. |  | `[{"at": "packages/server/src/utils/notifications/utils.ts:82", "has": "export const sendDiscordNotification"}]` |  | packages/server/src/utils/notifications/utils.ts:82 | discord | piattaforma di integrazione | alert notification channel | incoming HTTPS webhook calls |
| Telegram | servizio o API | external |  |  | Telegram Bot API destination receiving Dokploy operational notifications. |  | `[{"at": "packages/server/src/utils/notifications/utils.ts:138", "has": "https://api.telegram.org/bot"}]` |  | packages/server/src/utils/notifications/utils.ts:129 | telegram | piattaforma di integrazione | alert notification channel | Bot HTTPS API calls |
| Datadog | servizio o API | external |  |  | Observability backend (alongside Better Stack, Elasticsearch, InfluxDB, Grafana Loki, New Relic, Prometheus, Splunk, and AWS CloudWatch) configured as a Vector sink. |  | `[{"at": "packages/server/src/services/logs-and-metrics/providers/datadog.ts:30", "has": "export const datadogAdapter"}]` |  | packages/server/src/services/logs-and-metrics/providers/datadog.ts:30 | datadog | piattaforma di integrazione | external logs and metrics observability sink | Vector sink HTTP push configured by Dokploy |
| Vault | servizio o API | external |  |  | HashiCorp Vault secret store integrated to inject runtime secrets into services. |  | `[{"at": "packages/server/src/utils/vault/hashicorp.ts:36", "has": "/v1/${encodeURIComponent(config.mount)}/data/"}]` |  | packages/server/src/utils/vault/hashicorp.ts:36 | hashicorp_vault | piattaforma di integrazione | external secret manager | HTTPS KV API calls at deploy time |
| AWS Secrets Manager | database | external |  |  | AWS Secrets Manager (alongside AWS SSM, Azure Key Vault, Doppler, Infisical, Phase, and Scaleway) integrated for service secret injection. |  | `[{"at": "packages/server/src/utils/vault/aws.ts:47", "has": "GetSecretValueCommand"}]` |  | packages/server/src/utils/vault/aws.ts:47 | aws.secretsmanager | piattaforma di integrazione | external secret manager | AWS SDK API calls |
| Azure Key Vault | servizio o API | external |  |  | Microsoft Azure Key Vault integrated to resolve runtime environment secrets. |  | `[{"at": "packages/server/src/utils/vault/azure.ts:16", "has": "https://vault.azure.net/.default"}]` |  | packages/server/src/utils/vault/azure.ts:16 | azure.keyvault | piattaforma di integrazione | external secret manager | OAuth token and HTTPS Key Vault API calls |

## 4. Flows

### User sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Sign-in and registration screens, Authentication endpoints, Better Auth engine, User and organization records, Projects and services dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Login form submit and passkey button on / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and organization records | Session persisted and user activity updated |
| shown value | Projects and services dashboard | Signed-in dashboard rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Sign-in and registration screens | email and password credentials or passkey assertion | attiva | apps/dokploy/pages/index.tsx:118 | authClient.signIn.email |
| 2 | Sign-in and registration screens | Authentication endpoints | sign-in request to /api/auth/* | chiama | apps/dokploy/lib/auth-client.ts:13 | createAuthClient |
| 3 | Authentication endpoints | Better Auth engine | forwarded HTTP auth request | chiama | apps/dokploy/pages/api/auth/[...all].ts:9 | toNodeHandler(auth.handler) |
| 4 | User and organization records | Better Auth engine | stored user and password hash | legge | packages/server/src/lib/auth.ts:228 | drizzleAdapter(db |
| 5 | Better Auth engine | User and organization records | new session record and lastSessionAt timestamp | scrive | packages/server/src/lib/auth.ts:122 | lastSessionAt: new Date() |
| 6 | Sign-in and registration screens | Projects and services dashboard | authenticated redirect to dashboard | chiama | apps/dokploy/pages/index.tsx:147 | router.push("/dashboard/home") |

### Account registration and verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Sign-in and registration screens, Authentication endpoints, Better Auth engine, User and organization records, Notification and email dispatcher, SMTP mail server, PostHog, HubSpot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Registration form on /register |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and organization records | Owner/user and organization created |
| external message | SMTP mail server | Verification email sent in cloud mode |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Sign-in and registration screens | name, email, and password | attiva | apps/dokploy/pages/register.tsx:109 | authClient.signUp.email |
| 2 | Sign-in and registration screens | Authentication endpoints | POST /api/auth/sign-up/email | chiama | apps/dokploy/pages/api/auth/[...all].ts:9 | toNodeHandler(auth.handler) |
| 3 | Authentication endpoints | Better Auth engine | registration payload | chiama | packages/server/src/lib/auth.ts:383 | /sign-up/email |
| 4 | Better Auth engine | User and organization records | new user, credential account, and initial organization | scrive | packages/server/src/lib/auth.ts:228 | drizzleAdapter(db |
| 5 | Better Auth engine | Notification and email dispatcher | verification email request in cloud mode | chiama | packages/server/src/lib/auth.ts:414 | await sendVerificationEmail({ |
| 6 | Notification and email dispatcher | SMTP mail server | verification email message | chiama | packages/server/src/verification/send-verification-email.tsx:22 | SMTP_SERVER |
| 7 | Better Auth engine | PostHog | user signed-up analytics event | chiama | packages/server/src/lib/auth.ts:585 | void captureEvent({ |
| 8 | Better Auth engine | HubSpot | lead contact submission | chiama | packages/server/src/lib/auth.ts:527 | await submitToHubSpot( |

### Social OAuth sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Sign-in and registration screens, Authentication endpoints, Better Auth engine, GitHub, Google, User and organization records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | GitHub or Google OAuth sign-in button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and organization records | User authenticated and social account linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Sign-in and registration screens | click on GitHub or Google sign-in | attiva | apps/dokploy/pages/index.tsx:17 | SignInWithGithub |
| 2 | Sign-in and registration screens | Authentication endpoints | social OAuth initiation request | chiama | apps/dokploy/pages/api/auth/[...all].ts:9 | toNodeHandler(auth.handler) |
| 3 | Authentication endpoints | Better Auth engine | OAuth redirect and callback handling | chiama | packages/server/src/lib/auth.ts:297 | socialProviders: |
| 4 | Better Auth engine | GitHub | OAuth authorization and token exchange | chiama | packages/server/src/lib/auth.ts:299 | GITHUB_CLIENT_ID |
| 5 | Better Auth engine | Google | OAuth authorization and token exchange | chiama | packages/server/src/lib/auth.ts:303 | GOOGLE_CLIENT_ID |
| 6 | Better Auth engine | User and organization records | linked social account and session | scrive | packages/server/src/lib/auth.ts:287 | accountLinking: |

### Self-hosted application deployment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Operator, Projects and services dashboard, tRPC and OpenAPI endpoints, In-memory deployment queue, Build and deployment engine, Project and service records, Host runtime data directory, Docker, Traefik, Let's Encrypt |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Projects and services dashboard | Deploy button on an application page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker | Application container built and deployed as a Swarm service |
| state change | Project and service records | Deployment record and application status saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Projects and services dashboard | click on Deploy | attiva | apps/dokploy/components/dashboard/application/general/show.tsx:48 | api.application.deploy.useMutation() |
| 2 | Projects and services dashboard | tRPC and OpenAPI endpoints | application.deploy mutation with applicationId | chiama | apps/dokploy/server/api/routers/application.ts:882 | deploy: protectedProcedure |
| 3 | tRPC and OpenAPI endpoints | In-memory deployment queue | enqueued DeploymentJob | scrive | apps/dokploy/server/api/routers/application.ts:254 | await myQueue.add( |
| 4 | In-memory deployment queue | Build and deployment engine | dequeued deployment job | chiama | apps/dokploy/server/queues/deployments-queue.ts:30 | await deployApplication( |
| 5 | Project and service records | Build and deployment engine | application configuration, domains, and environment | legge | packages/server/src/services/application.ts:178 | export const deployApplication |
| 6 | Build and deployment engine | Host runtime data directory | source checkout, deployment log file, and Traefik route YAML | scrive | packages/server/src/services/domain.ts:41 | await manageDomain(application, domain); |
| 7 | Build and deployment engine | Docker | image build and Docker Swarm service creation or update | chiama | packages/server/src/utils/builders/index.ts:278 | await docker.createService(settings); |
| 8 | Host runtime data directory | Traefik | dynamic routing YAML watched by Traefik | legge | packages/server/src/setup/traefik-setup.ts:489 | /etc/dokploy/traefik/dynamic |
| 9 | Traefik | Let's Encrypt | ACME TLS certificate request | chiama | packages/server/src/setup/traefik-setup.ts:516 | letsencrypt: |
| 10 | Build and deployment engine | Project and service records | applicationStatus updated to done or error | scrive | packages/server/src/services/application.ts:236 | updateApplicationStatus(applicationId, "done") |

### Cloud deployment dispatch via Inngest

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | tRPC and OpenAPI endpoints, Deployment API routes, Inngest, Build and deployment engine, Project and service records, Docker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Deployment API routes | POST /deploy called by web application in cloud mode |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker | Cloud target server runs updated service |
| state change | Project and service records | Deployment status updated in PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | tRPC and OpenAPI endpoints | Deployment API routes | POST /deploy with DeployJob and X-API-Key | chiama | apps/dokploy/server/utils/deploy.ts:11 | ${process.env.SERVER_URL}/deploy |
| 2 | Deployment API routes | Inngest | deployment/requested event | scrive | apps/api/src/index.ts:127 | await inngest.send( |
| 3 | Inngest | Deployment API routes | scheduled invocation to /api/inngest | attiva | apps/api/src/index.ts:227 | "/api/inngest" |
| 4 | Deployment API routes | Build and deployment engine | deployApplication or deployCompose execution | chiama | apps/api/src/utils.ts:26 | await deployApplication( |
| 5 | Build and deployment engine | Docker | remote build and service update | chiama | packages/server/src/utils/builders/index.ts:278 | await docker.createService(settings); |
| 6 | Deployment API routes | Project and service records | application or compose status updated | scrive | apps/api/src/utils.ts:17 | updateApplicationStatus(job.applicationId, "running") |

### GitHub webhook deployment

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | GitHub, Deployment and provider webhooks, Project and service records, In-memory deployment queue, Deployment API routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Deployment and provider webhooks | POST /api/deploy/github triggered by GitHub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | In-memory deployment queue | Deployment queued on self-hosted instance |
| state change | Deployment API routes | Deployment forwarded to Inngest on cloud |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Deployment and provider webhooks | signed push or pull_request webhook to /api/deploy/github | chiama | apps/dokploy/pages/api/deploy/github.ts:51 | export default async function handler |
| 2 | Project and service records | Deployment and provider webhooks | matching applications, compose stacks, and preview configs | legge | apps/dokploy/pages/api/deploy/github.ts:142 | await db.query.applications.findMany( |
| 3 | Deployment and provider webhooks | In-memory deployment queue | enqueued self-hosted deployment job | scrive | apps/dokploy/pages/api/deploy/github.ts:170 | await myQueue.add( |
| 4 | Deployment and provider webhooks | Deployment API routes | cloud deployment dispatch request | chiama | apps/dokploy/pages/api/deploy/github.ts:165 | deploy(jobData) |

### Git provider onboarding

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Operator, Settings and administration screens, Deployment and provider webhooks, GitHub, Gitlab, Gitea, tRPC and OpenAPI endpoints, Build and deployment engine, Atlassian Bitbucket, Server, backup and integration records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and administration screens | Add Git provider controls on /dashboard/settings/git-providers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server, backup and integration records | Git provider credentials saved in PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Settings and administration screens | provider setup action | attiva | apps/dokploy/pages/dashboard/settings/git-providers.tsx:13 | <ShowGitProviders /> |
| 2 | Settings and administration screens | Deployment and provider webhooks | OAuth authorize or GitHub App manifest callback | chiama | apps/dokploy/pages/api/providers/gitlab/authorize.ts:45 | /oauth/authorize |
| 3 | Deployment and provider webhooks | GitHub | app manifest conversion exchange | chiama | apps/dokploy/pages/api/providers/github/setup.ts:57 | POST /app-manifests/{code}/conversions |
| 4 | Deployment and provider webhooks | Gitlab | OAuth authorization code exchange | chiama | apps/dokploy/pages/api/providers/gitlab/callback.ts:70 | /oauth/token |
| 5 | Deployment and provider webhooks | Gitea | OAuth authorization code exchange | chiama | apps/dokploy/pages/api/providers/gitea/callback.ts:13 | /login/oauth/access_token |
| 6 | Settings and administration screens | tRPC and OpenAPI endpoints | Bitbucket provider creation and repository listing request | chiama | apps/dokploy/server/api/routers/bitbucket.ts:96 | getBitbucketRepositories: protectedProcedure |
| 7 | tRPC and OpenAPI endpoints | Build and deployment engine | Bitbucket API client call | chiama | apps/dokploy/server/api/routers/bitbucket.ts:101 | await getBitbucketRepositories(input.bitbucketId) |
| 8 | Build and deployment engine | Atlassian Bitbucket | Bitbucket API credential and repository request | chiama | packages/server/src/utils/providers/bitbucket.ts:142 | api.bitbucket.org |
| 9 | Deployment and provider webhooks | Server, backup and integration records | persisted Git provider tokens and credentials | scrive | apps/dokploy/pages/api/providers/github/setup.ts:63 | await createGithub( |

### Deployment log streaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Operator, Projects and services dashboard, Real-time WebSocket endpoints, Host runtime data directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Real-time WebSocket endpoints | WebSocket upgrade on /listen-deployment |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Projects and services dashboard | Live deployment logs rendered in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Projects and services dashboard | open deployment log viewer | attiva | apps/dokploy/components/dashboard/application/deployments/show-deployment.tsx:44 | /listen-deployment?logPath= |
| 2 | Projects and services dashboard | Real-time WebSocket endpoints | WebSocket upgrade to /listen-deployment | chiama | apps/dokploy/server/wss/listen-deployment.ts:31 | pathname === "/listen-deployment" |
| 3 | Host runtime data directory | Real-time WebSocket endpoints | tailed build and deployment log lines | legge | apps/dokploy/server/wss/listen-deployment.ts:187 | spawn("tail", ["-n", "+1", "-f", logPath]) |
| 4 | Real-time WebSocket endpoints | Projects and services dashboard | streamed log output frames | trasferisce | apps/dokploy/server/wss/listen-deployment.ts:195 | ws.send(data.toString()) |

### Scheduled database backup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | Operator, Projects and services dashboard, tRPC and OpenAPI endpoints, Server, backup and integration records, Schedules API routes, Backup and schedule workers, Redis, Backup and restore engine, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Projects and services dashboard | Create backup form submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server, backup and integration records | Backup schedule persisted |
| state change | AWS S3 | Database backup archive uploaded to bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Projects and services dashboard | backup schedule, database, and S3 destination | attiva | apps/dokploy/components/dashboard/database/backups/handle-backup.tsx:224 | api.backup.create.useMutation() |
| 2 | Projects and services dashboard | tRPC and OpenAPI endpoints | backup.create mutation | chiama | apps/dokploy/server/api/routers/backup.ts:100 | create: protectedProcedure |
| 3 | tRPC and OpenAPI endpoints | Server, backup and integration records | new backup schedule record | scrive | apps/dokploy/server/api/routers/backup.ts:139 | createBackup(input) |
| 4 | tRPC and OpenAPI endpoints | Schedules API routes | POST /create-backup in cloud mode | chiama | apps/dokploy/server/utils/backup.ts:47 | postJob("/create-backup", job) |
| 5 | Schedules API routes | Backup and schedule workers | repeatable backup job definition | chiama | apps/schedules/src/index.ts:55 | await scheduleJob(data); |
| 6 | Backup and schedule workers | Redis | BullMQ repeatable job stored in backupQueue | scrive | apps/schedules/src/queue.ts:26 | await jobQueue.add(job.backupId |
| 7 | Redis | Backup and schedule workers | due backup job popped by worker | legge | apps/schedules/src/workers.ts:10 | await runJobs(job.data); |
| 8 | Backup and schedule workers | Backup and restore engine | database backup execution call | chiama | apps/schedules/src/utils.ts:54 | await runPostgresBackup(postgres, backup); |
| 9 | Backup and restore engine | AWS S3 | compressed database dump uploaded via rclone | scrive | packages/server/src/utils/backups/postgres.ts:44 | :s3:${destination.bucket} |

### Encrypted project export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Operator, Projects and services dashboard, tRPC and OpenAPI endpoints, Backup and restore engine, Project and service records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Projects and services dashboard | Export project button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Operator | Encrypted JSON project bundle downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Projects and services dashboard | export project request and passphrase | attiva | apps/dokploy/components/dashboard/project/export-import/export-project.tsx:81 | api.projectExportImport.export.useMutation() |
| 2 | Projects and services dashboard | tRPC and OpenAPI endpoints | projectExportImport.export call | chiama | apps/dokploy/server/api/routers/project-export-import.ts:49 | await exportProject(db, input); |
| 3 | tRPC and OpenAPI endpoints | Backup and restore engine | project export parameters | chiama | apps/dokploy/server/api/routers/project-export-import.ts:49 | await exportProject(db, input); |
| 4 | Project and service records | Backup and restore engine | project environments, services, domains, and mounts | legge | packages/server/src/services/project-export-import/export.ts:91 | loadProjectTree(db, input.projectId) |
| 5 | Backup and restore engine | Operator | encrypted project export bundle | trasferisce | apps/dokploy/server/api/routers/project-export-import.ts:49 | await exportProject(db, input); |

### Stripe subscription checkout and webhook

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale, operativo |
| nodes | Administrator, Settings and administration screens, tRPC and OpenAPI endpoints, Stripe, Stripe webhook endpoint, User and organization records, Notification and email dispatcher, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and administration screens | Subscribe button on /dashboard/settings/billing |
| rotta | Stripe webhook endpoint | POST /api/stripe/webhook from Stripe |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and organization records | Subscription entitlements updated |
| external message | SMTP mail server | Invoice or failed-payment email sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings and administration screens | plan selection and server count | attiva | apps/dokploy/components/dashboard/settings/billing/show-billing.tsx:104 | createCheckoutSession |
| 2 | Settings and administration screens | tRPC and OpenAPI endpoints | stripe.createCheckoutSession mutation | chiama | apps/dokploy/server/api/routers/stripe.ts:149 | createCheckoutSession: adminProcedure |
| 3 | tRPC and OpenAPI endpoints | Stripe | Checkout Session creation request | chiama | apps/dokploy/server/api/routers/stripe.ts:211 | stripe.checkout.sessions.create |
| 4 | Stripe | Stripe webhook endpoint | signed checkout.session.completed and invoice events | chiama | apps/dokploy/pages/api/stripe/webhook.ts:65 | stripe.webhooks.constructEvent |
| 5 | Stripe webhook endpoint | User and organization records | updated Stripe customer, subscription, and server quota | scrive | apps/dokploy/pages/api/stripe/webhook.ts:100 | case "checkout.session.completed": |
| 6 | Stripe webhook endpoint | Notification and email dispatcher | invoice or payment failure notification | chiama | apps/dokploy/pages/api/stripe/webhook.ts:334 | sendInvoiceEmail |
| 7 | Notification and email dispatcher | SMTP mail server | billing email delivery | chiama | packages/server/src/verification/send-verification-email.tsx:7 | export const sendEmail |

### Managed cloud server provisioning

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale, operativo |
| nodes | Administrator, Settings and administration screens, tRPC and OpenAPI endpoints, Cloud billing and lifecycle jobs, Stripe, Stripe webhook endpoint, Cloud, DNS, Vault, AI and telemetry adapters, DigitalOcean, Server, backup and integration records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and administration screens | Order cloud server button on /dashboard/settings/cloud-servers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | DigitalOcean | Managed droplet created |
| state change | Server, backup and integration records | Provisioned cloud server linked to organization |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings and administration screens | cloud server plan and region selection | attiva | apps/dokploy/pages/dashboard/settings/cloud-servers.tsx:9 | <ShowCloudServers /> |
| 2 | Settings and administration screens | tRPC and OpenAPI endpoints | cloudServer checkout request | chiama | apps/dokploy/server/api/routers/proprietary/cloud-server.ts:41 | export const cloudServerRouter |
| 3 | tRPC and OpenAPI endpoints | Cloud billing and lifecycle jobs | cloud server Stripe checkout setup | chiama | apps/dokploy/server/utils/cloud-server-billing.ts:98 | export const createCloudServerCheckout |
| 4 | Cloud billing and lifecycle jobs | Stripe | cloud server subscription checkout session | chiama | apps/dokploy/server/utils/cloud-server-billing.ts:118 | stripe.checkout.sessions.create({ |
| 5 | Stripe | Stripe webhook endpoint | cloud_server checkout/subscription event | chiama | apps/dokploy/pages/api/stripe/webhook.ts:90 | handleCloudServerEvent |
| 6 | Stripe webhook endpoint | Cloud billing and lifecycle jobs | handleCloudServerEvent dispatch | chiama | apps/dokploy/pages/api/stripe/webhook.ts:90 | handleCloudServerEvent(stripe, event) |
| 7 | Cloud billing and lifecycle jobs | Cloud, DNS, Vault, AI and telemetry adapters | provisionCloudServer trigger | chiama | apps/dokploy/server/utils/cloud-server-billing.ts:333 | void provisionCloudServer({ |
| 8 | Cloud, DNS, Vault, AI and telemetry adapters | DigitalOcean | droplet creation and SSH key API calls | chiama | packages/server/src/utils/digitalocean.ts:64 | https://api.digitalocean.com |
| 9 | Cloud, DNS, Vault, AI and telemetry adapters | Server, backup and integration records | cloud_server and server rows updated with droplet IP | scrive | packages/server/src/services/cloud-server.ts:517 | .update(server) |

### Server metrics collection and alerting

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Managed host, Host and container collectors, Server and container metric records, Metrics retention cleanup job, tRPC and OpenAPI endpoints, Notification and email dispatcher, Slack, Discord, Telegram, Resend, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Host and container collectors | Periodic refresh ticker in monitoring agent |
| orario | Metrics retention cleanup job | Scheduled retention cleanup cron in monitoring agent |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server and container metric records | Recent metrics stored and old rows pruned |
| external message | Slack | Threshold alert delivered to configured channels |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Managed host | Host and container collectors | host CPU/memory/disk/network counters and docker stats | legge | apps/monitoring/main.go:146 | monitoring.GetServerMetrics() |
| 2 | Host and container collectors | Server and container metric records | timestamped server and container metrics | scrive | apps/monitoring/main.go:147 | db.SaveMetric(metrics) |
| 3 | Metrics retention cleanup job | Server and container metric records | deletion of expired metrics rows | scrive | apps/monitoring/database/cleanup.go:16 | DELETE FROM container_metrics |
| 4 | Host and container collectors | tRPC and OpenAPI endpoints | POST threshold alert callback with server token | chiama | apps/monitoring/monitoring/monitor.go:191 | callbackURL := cfg.Server.UrlCallback |
| 5 | tRPC and OpenAPI endpoints | Notification and email dispatcher | validated server threshold alert payload | chiama | apps/dokploy/server/api/routers/notification.ts:570 | sendServerThresholdNotifications |
| 6 | Notification and email dispatcher | Slack | formatted alert message | chiama | packages/server/src/utils/notifications/utils.ts:167 | sendSlackNotification |
| 7 | Notification and email dispatcher | Discord | formatted alert webhook | chiama | packages/server/src/utils/notifications/utils.ts:82 | sendDiscordNotification |
| 8 | Notification and email dispatcher | Telegram | formatted bot alert message | chiama | packages/server/src/utils/notifications/utils.ts:138 | https://api.telegram.org/bot |
| 9 | Notification and email dispatcher | Resend | alert email via Resend API | chiama | packages/server/src/utils/notifications/utils.ts:62 | new Resend(connection.apiKey) |
| 10 | Notification and email dispatcher | SMTP mail server | alert email via SMTP | chiama | packages/server/src/utils/notifications/server-threshold.ts:93 | await sendEmailNotification( |

### Server metrics inspection

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Operator, Infrastructure and monitoring screens, tRPC and OpenAPI endpoints, Metrics API, Server and container metric records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Infrastructure and monitoring screens | GET /dashboard/monitoring |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Infrastructure and monitoring screens | Live host and container resource charts displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Infrastructure and monitoring screens | open server or container monitoring view | attiva | apps/dokploy/components/dashboard/monitoring/paid/servers/show-paid-monitoring.tsx:75 | api.server.getServerMetrics.useQuery |
| 2 | Infrastructure and monitoring screens | tRPC and OpenAPI endpoints | server.getServerMetrics or user.getContainerMetrics query | chiama | apps/dokploy/server/api/routers/server.ts:739 | getServerMetrics: |
| 3 | tRPC and OpenAPI endpoints | Metrics API | authenticated GET /metrics or /metrics/containers request | chiama | apps/dokploy/server/api/routers/server.ts:750 | ${origin}/metrics |
| 4 | Server and container metric records | Metrics API | stored server and container metric rows | legge | apps/monitoring/main.go:84 | db.GetLastNMetrics(n) |
| 5 | Metrics API | Infrastructure and monitoring screens | JSON time-series charts returned via tRPC | trasferisce | apps/monitoring/main.go:95 | return c.JSON(metrics) |

### External DNS, vault, AI and telemetry integration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Operator, Settings and administration screens, tRPC and OpenAPI endpoints, Cloud, DNS, Vault, AI and telemetry adapters, Cloudflare, Vault, AWS Secrets Manager, Azure Key Vault, Openai, Anthropic, Dokploy Templates Hub, Vector, Datadog, Docker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and administration screens | Provider configuration forms under /dashboard/settings/* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cloudflare | External DNS records updated |
| external message | Datadog | Telemetry forwarded by Vector agent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Settings and administration screens | DNS, secret vault, AI, template, or telemetry provider configuration | attiva | apps/dokploy/pages/dashboard/settings/dns.tsx:11 | <ShowDnsProviders /> |
| 2 | Settings and administration screens | tRPC and OpenAPI endpoints | provider configuration and AI suggest mutations | chiama | apps/dokploy/server/api/routers/ai.ts:397 | suggest: withPermission("ai", "read") |
| 3 | tRPC and OpenAPI endpoints | Cloud, DNS, Vault, AI and telemetry adapters | adapter dispatch | chiama | apps/dokploy/server/api/routers/ai.ts:328 | selectAIProvider(aiSettings) |
| 4 | Cloud, DNS, Vault, AI and telemetry adapters | Cloudflare | DNS record management API call | chiama | packages/server/src/utils/dns/cloudflare.ts:17 | https://api.cloudflare.com/client/v4 |
| 5 | Vault | Cloud, DNS, Vault, AI and telemetry adapters | resolved HashiCorp Vault secrets | legge | packages/server/src/utils/vault/hashicorp.ts:36 | /v1/${encodeURIComponent(config.mount)}/data/ |
| 6 | AWS Secrets Manager | Cloud, DNS, Vault, AI and telemetry adapters | resolved AWS secret value | legge | packages/server/src/utils/vault/aws.ts:47 | GetSecretValueCommand |
| 7 | Azure Key Vault | Cloud, DNS, Vault, AI and telemetry adapters | resolved Azure secret value | legge | packages/server/src/utils/vault/azure.ts:16 | https://vault.azure.net/.default |
| 8 | Cloud, DNS, Vault, AI and telemetry adapters | Openai | AI service suggestion prompt | chiama | packages/server/src/utils/ai/select-ai-provider.ts:32 | createOpenAI( |
| 9 | Cloud, DNS, Vault, AI and telemetry adapters | Anthropic | AI service suggestion prompt | chiama | packages/server/src/utils/ai/select-ai-provider.ts:57 | createAnthropic( |
| 10 | Dokploy Templates Hub | Cloud, DNS, Vault, AI and telemetry adapters | blueprint catalog JSON and compose templates | legge | packages/server/src/templates/github.ts:58 | https://templates.dokploy.com |
| 11 | Cloud, DNS, Vault, AI and telemetry adapters | Docker | reconciled Vector Swarm service configuration | chiama | packages/server/src/setup/vector-setup.ts:412 | await docker.createService(settings); |
| 12 | Docker | Vector | container logs and cAdvisor metrics | legge | packages/server/src/setup/vector-setup.ts:195 | type: "docker_logs" |
| 13 | Vector | Datadog | forwarded logs and metrics batches | trasferisce | packages/server/src/services/logs-and-metrics/providers/datadog.ts:30 | export const datadogAdapter |

### Enterprise license validation and cloud analytics

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo, tecnico |
| nodes | Administrator, Settings and administration screens, tRPC and OpenAPI endpoints, Enterprise and scheduled tasks, Dokploy License API, User and organization records, Google Tag Manager, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings and administration screens | License activation form on /dashboard/settings/license |
| orario | Enterprise and scheduled tasks | enterprise-check cron job every 3 days |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and organization records | Enterprise feature flag synchronized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings and administration screens | enterprise license key submission | attiva | apps/dokploy/components/proprietary/license-keys/license-key.tsx:18 | api.licenseKey.activate.useMutation() |
| 2 | Settings and administration screens | tRPC and OpenAPI endpoints | licenseKey.activate mutation | chiama | apps/dokploy/server/api/routers/proprietary/license-key.ts:19 | activate: adminProcedure |
| 3 | tRPC and OpenAPI endpoints | Enterprise and scheduled tasks | license validation call | chiama | apps/dokploy/server/api/routers/proprietary/license-key.ts:104 | validateLicenseKey(currentUser.licenseKey) |
| 4 | Enterprise and scheduled tasks | Dokploy License API | POST /licenses/validate on activation and every 3 days | chiama | packages/server/src/utils/crons/enterprise.ts:47 | ${LICENSE_KEY_URL}/licenses/validate |
| 5 | Enterprise and scheduled tasks | User and organization records | updated enterprise license validity flag | scrive | packages/server/src/utils/crons/enterprise.ts:36 | isValidEnterpriseLicense: false |
| 6 | Enterprise and scheduled tasks | Docker Hub | GET dokploy/dokploy tags for available updates | chiama | packages/server/src/services/settings.ts:55 | hub.docker.com/v2/repositories/dokploy/dokploy/tags |
| 7 | Settings and administration screens | Google Tag Manager | cloud marketing script load and dataLayer events | usa | apps/dokploy/components/shared/analytics.tsx:52 | googletagmanager.com/gtm.js |

### Local bootstrap and server startup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Bootstrap and CLI maintenance scripts, Host runtime data directory, Docker, Traefik, Primary database, Postgres, Custom HTTP and Next.js server, In-memory deployment queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Bootstrap and CLI maintenance scripts | pnpm run dokploy:setup |
| avvio di un processo | Custom HTTP and Next.js server | apps/dokploy/server/server.ts startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | Database running and migrated |
| state change | Custom HTTP and Next.js server | HTTP and WebSocket server listening on port 3000 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Bootstrap and CLI maintenance scripts | pnpm run dokploy:setup command | attiva | package.json:9 | pnpm --filter=dokploy run setup |
| 2 | Bootstrap and CLI maintenance scripts | Host runtime data directory | created .docker or /etc/dokploy directories and Traefik YAML files | scrive | apps/dokploy/setup.ts:17 | setupDirectories(); |
| 3 | Bootstrap and CLI maintenance scripts | Docker | Swarm init, overlay network, Traefik container, and Postgres service | chiama | apps/dokploy/setup.ts:24 | await initializePostgres(); |
| 4 | Bootstrap and CLI maintenance scripts | Traefik | standalone Traefik startup | attiva | apps/dokploy/setup.ts:23 | initializeStandaloneTraefik(); |
| 5 | Bootstrap and CLI maintenance scripts | Primary database | Drizzle SQL migrations applied after setup | scrive | apps/dokploy/package.json:12 | pnpm run migration:run |
| 6 | Primary database | Postgres | DDL schema migration statements | scrive | apps/dokploy/migration.ts:9 | await migrate(db, { migrationsFolder: "drizzle" }) |
| 7 | Developer | Custom HTTP and Next.js server | pnpm run dokploy:dev or start command | attiva | apps/dokploy/server/server.ts:70 | server.listen(PORT, HOST) |
| 8 | Custom HTTP and Next.js server | In-memory deployment queue | deployment worker start in self-hosted mode | attiva | apps/dokploy/server/server.ts:98 | await startDeploymentWorker(); |

### CI verification and container release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI and release workflows, Unit and integration test suite, Container image definitions, Docker Hub, Github Actions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release workflows | Pull request or push to main/canary |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | Published dokploy/dokploy, dokploy/monitoring, and cloud images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI and release workflows | pull request or push to main and canary | attiva | .github/workflows/pull-request.yml:4 | pull_request: |
| 2 | CI and release workflows | Github Actions | matrix jobs for build, test, test:real, typecheck, and Docker releases | chiama | .github/workflows/pull-request.yml:15 | job: [build, test, test:real, typecheck] |
| 3 | CI and release workflows | Unit and integration test suite | pnpm test and pnpm test:real execution | attiva | .github/workflows/pull-request.yml:53 | pnpm ${{ matrix.job }} |
| 4 | CI and release workflows | Container image definitions | multi-arch docker buildx builds for Dokploy, cloud, server, schedule, and monitoring | usa | .github/workflows/dokploy.yml:51 | docker/build-push-action |
| 5 | CI and release workflows | Docker Hub | pushed multi-arch container images and combined manifests | scrive | .github/workflows/dokploy.yml:125 | docker buildx imagetools create |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | apps/dokploy | apps/dokploy/package.json |
| npm-package | apps/api | apps/api/package.json |
| npm-package | apps/schedules | apps/schedules/package.json |
| npm-package | packages/server | packages/server/package.json |
| npm-package | packages/server/src/emails | packages/server/src/emails/package.json |
| go-module | apps/monitoring | apps/monitoring/go.mod |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dokploy |  | . | pnpm | package.json | pnpm-lock.yaml | javascript, shell, json, yaml, dockerfile, markdown | `[{"tool": "node", "version": "24.22.1", "declared_in": ".nvmrc"}, {"tool": "node", "version": "^24.22.1", "declared_in": "package.json"}, {"tool": "pnpm", "version": "10.34.9", "declared_in": "package.json"}]` | pnpm, nodejs, biome, esbuild, tsx, dotenv, lint-staged, docker, github-actions, bash | no | pnpm workspace root: the scripts that filter to the apps and the server package, Biome and the Dockerfiles. |
| dokploy | web | apps/dokploy | pnpm | apps/dokploy/package.json | pnpm-lock.yaml | typescript, javascript, css, sql, shell, json | `[{"tool": "node", "version": "^24.22.1", "declared_in": "apps/dokploy/package.json"}, {"tool": "pnpm", "version": "10.34.9", "declared_in": "apps/dokploy/package.json"}]` | typescript, nextjs, react, trpc, trpc-openapi, tailwindcss, radix-ui, shadcn, drizzle-orm, drizzle-kit, postgresql, better-auth, vitest, esbuild, ws, node-pty, xtermjs, ssh2, dockerode, stripe, nodemailer, resend, octokit, vercel-ai-sdk, posthog, zod, react-hook-form, tanstack-query, tanstack-table, codemirror, recharts, swagger-ui, node-schedule, pino, react-email, aws-sdk, nixpacks, railpack, buildpacks, rclone | yes | The Dokploy web application: a Next.js interface on a custom HTTP and WebSocket server with the tRPC and OpenAPI API. |
| @dokploy/api | service | apps/api | pnpm | apps/api/package.json | pnpm-lock.yaml | typescript, json | `[{"tool": "node", "version": "^24.22.1", "declared_in": "apps/api/package.json"}, {"tool": "pnpm", "version": "10.34.9", "declared_in": "apps/api/package.json"}]` | typescript, hono, inngest, zod, pino, dotenv, redis, tsx, docker | yes | Hono API of the cloud deployment queue, which runs the deployments as Inngest functions. |
| @dokploy/schedules | service | apps/schedules | pnpm | apps/schedules/package.json | pnpm-lock.yaml | typescript, json | `[{"tool": "node", "version": "^24.22.1", "declared_in": "apps/schedules/package.json"}, {"tool": "pnpm", "version": "10.34.9", "declared_in": "apps/schedules/package.json"}]` | typescript, hono, bullmq, ioredis, redis, drizzle-orm, postgresql, zod, pino, dotenv, tsx, docker | yes | Hono API and BullMQ worker that schedule and run backups and other recurring jobs. |
| @dokploy/server | library | packages/server | pnpm | packages/server/package.json | pnpm-lock.yaml | typescript, javascript, json | `[{"tool": "node", "version": "^24.22.1", "declared_in": "packages/server/package.json"}, {"tool": "pnpm", "version": "10.34.9", "declared_in": "packages/server/package.json"}]` | typescript, drizzle-orm, postgresql, better-auth, dockerode, traefik, ssh2, ws, nodemailer, resend, react-email, octokit, vercel-ai-sdk, aws-sdk, openapi-fetch, digitalocean, node-schedule, pino, zod, esbuild, bcrypt, yaml, toml, rclone, vector | no | Shared server library of Dokploy: database schema, services, Docker, Traefik and provider utilities used by the apps. |
| emails | web | packages/server/src/emails | pnpm | packages/server/src/emails/package.json | packages/server/src/emails/pnpm-lock.yaml | typescript, json |  | typescript, react, react-email, tailwindcss | yes | React Email templates of Dokploy's notifications, with the React Email preview server. |
| github.com/mauriciogm/dokploy/apps/monitoring | service | apps/monitoring | go | apps/monitoring/go.mod | apps/monitoring/go.sum | go | `[{"tool": "go", "version": "1.24", "declared_in": "apps/monitoring/go.mod"}, {"tool": "go", "version": "1.24", "declared_in": "Dockerfile.monitoring"}]` | go, fiber, sqlite, cgo, robfig-cron, gopsutil, godotenv, docker-cli | yes | Go Fiber monitoring agent that collects server and container metrics into SQLite and serves them over HTTP. |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| workspace-dependency | apps/dokploy | @dokploy/server | apps/dokploy/package.json:70 |
| workspace-dependency | @dokploy/api | @dokploy/server | apps/api/package.json:14 |
| workspace-dependency | @dokploy/schedules | @dokploy/server | apps/schedules/package.json:11 |
| source-import | @dokploy/server | emails | packages/server/src/verification/send-verification-email.tsx:1 |
| http-call | apps/dokploy | @dokploy/api | apps/dokploy/server/utils/deploy.ts:11 |
| http-call | apps/dokploy | @dokploy/schedules | apps/dokploy/server/utils/backup.ts:30 |
| http-call | apps/dokploy | github.com/mauriciogm/dokploy/apps/monitoring | apps/dokploy/server/api/routers/server.ts:750 |
| http-call | github.com/mauriciogm/dokploy/apps/monitoring | apps/dokploy | apps/monitoring/monitoring/monitor.go:191 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | packages/server/src/setup/postgres-setup.ts:5, packages/server/src/db/index.ts:20 | postgresql | packages/server/src/db/index.ts::db, apps/dokploy/migration.ts |  |
|  | database | apps/schedules/src/queue.ts:5 | redis | apps/schedules/src/queue.ts::jobQueue, apps/schedules/src/workers.ts::firstWorker |  |
|  | database | apps/monitoring/go.mod:8, apps/monitoring/database/db.go:14 | sqlite | apps/monitoring/database/db.go::InitDB |  |
|  | altro | packages/server/src/constants/index.ts:88 | docker | packages/server/src/constants/index.ts::docker, packages/server/src/utils/builders/index.ts::mechanizeDockerContainer |  |
|  | servizio o API | packages/server/src/setup/traefik-setup.ts:30 | traefik | packages/server/src/setup/traefik-setup.ts::createDefaultTraefikConfig, packages/server/src/services/domain.ts |  |
| Let's Encrypt | servizio o API | packages/server/src/setup/traefik-setup.ts:516 |  | packages/server/src/setup/traefik-setup.ts::getDefaultTraefikConfig |  |
|  | servizio o API | apps/api/package.json:13, apps/api/src/index.ts:20 | inngest | apps/api/src/index.ts::inngest, apps/api/src/service.ts::fetchInngestEvents |  |
|  | gateway | apps/dokploy/package.json:148, apps/dokploy/pages/api/stripe/webhook.ts:12 | stripe | apps/dokploy/server/api/routers/stripe.ts, apps/dokploy/pages/api/stripe/webhook.ts |  |
|  | servizio o API | packages/server/src/utils/digitalocean.ts:64 | digitalocean | packages/server/src/utils/digitalocean.ts, packages/server/src/services/cloud-server.ts |  |
|  | servizio o API | packages/server/src/utils/providers/github.ts:14, packages/server/src/lib/auth.ts:299 | github | apps/dokploy/pages/api/deploy/github.ts, apps/dokploy/pages/api/providers/github/setup.ts |  |
|  | servizio o API | apps/dokploy/pages/api/providers/gitlab/authorize.ts:45 | gitlab | apps/dokploy/pages/api/providers/gitlab/callback.ts, packages/server/src/utils/providers/gitlab.ts |  |
|  | servizio o API | packages/server/src/utils/providers/bitbucket.ts:142 | atlassian.bitbucket | packages/server/src/utils/providers/bitbucket.ts |  |
|  | servizio o API | apps/dokploy/pages/api/providers/gitea/callback.ts:13 | gitea | apps/dokploy/pages/api/providers/gitea/callback.ts, packages/server/src/utils/providers/gitea.ts |  |
|  | servizio o API | packages/server/src/lib/auth.ts:303 | google | packages/server/src/lib/auth.ts::createBetterAuth |  |
|  | database | packages/server/src/utils/backups/postgres.ts:44 | aws.s3 | packages/server/src/utils/backups/postgres.ts::runPostgresBackup |  |
|  | servizio o API | packages/server/src/utils/dns/cloudflare.ts:17 | cloudflare | packages/server/src/utils/dns/cloudflare.ts |  |
|  | servizio o API | packages/server/src/utils/dns/route53.ts:2, packages/server/src/utils/vault/aws-parameter-store.ts:5 | aws | packages/server/src/utils/dns/route53.ts, packages/server/src/utils/vault/aws-parameter-store.ts |  |
|  | servizio o API | packages/server/src/utils/dns/ovh.ts:18 | ovh | packages/server/src/utils/dns/ovh.ts |  |
| Porkbun | servizio o API | packages/server/src/utils/dns/porkbun.ts:12 |  | packages/server/src/utils/dns/porkbun.ts | https://api.porkbun.com/api/json/v3 |
| Infomaniak | servizio o API | packages/server/src/utils/dns/infomaniak.ts:29 |  | packages/server/src/utils/dns/infomaniak.ts | https://api.infomaniak.com |
|  | database | packages/server/src/utils/vault/aws.ts:47 | aws.secretsmanager | packages/server/src/utils/vault/aws.ts |  |
|  | servizio o API | packages/server/src/utils/vault/hashicorp.ts:36 | hashicorp_vault | packages/server/src/utils/vault/hashicorp.ts |  |
|  | servizio o API | packages/server/src/utils/vault/azure.ts:16 | azure.keyvault | packages/server/src/utils/vault/azure.ts |  |
| Doppler | servizio o API | packages/server/src/utils/vault/doppler.ts:15 |  | packages/server/src/utils/vault/doppler.ts | https://api.doppler.com |
|  | servizio o API | packages/server/src/utils/vault/infisical.ts:7 | infisical | packages/server/src/utils/vault/infisical.ts |  |
| Phase | servizio o API | packages/server/src/utils/vault/phase.ts:13 |  | packages/server/src/utils/vault/phase.ts |  |
|  | database | packages/server/src/utils/vault/scaleway.ts:12 | scaleway.secretmanager | packages/server/src/utils/vault/scaleway.ts |  |
|  | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:32 | openai | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:57 | anthropic | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:51 | azure.openai | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:79 | mistralai | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:63 | cohereai | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:85 | ollama | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:98 | geminiai | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:68 | perplexity | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | gateway | packages/server/src/utils/ai/select-ai-provider.ts:107 | openrouter | packages/server/src/utils/ai/select-ai-provider.ts |  |
| DeepInfra | servizio o API | packages/server/src/utils/ai/select-ai-provider.ts:93 |  | packages/server/src/utils/ai/select-ai-provider.ts |  |
|  | altro | packages/server/src/setup/vector-setup.ts:34 | vector | packages/server/src/setup/vector-setup.ts::reconcileVectorAgent |  |
|  | servizio o API | packages/server/src/services/logs-and-metrics/providers/datadog.ts:30 | datadog | packages/server/src/services/logs-and-metrics/providers/datadog.ts |  |
|  | servizio o API | packages/server/src/services/logs-and-metrics/providers/betterstack.ts:14 | betterstack | packages/server/src/services/logs-and-metrics/providers/betterstack.ts |  |
|  | database | packages/server/src/services/logs-and-metrics/providers/elasticsearch.ts:60 | elasticsearch | packages/server/src/services/logs-and-metrics/providers/elasticsearch.ts |  |
|  | database | packages/server/src/services/logs-and-metrics/providers/influxdb.ts:13 | influxdb | packages/server/src/services/logs-and-metrics/providers/influxdb.ts |  |
|  | altro | packages/server/src/services/logs-and-metrics/providers/loki.ts:9 | grafana-loki | packages/server/src/services/logs-and-metrics/providers/loki.ts |  |
|  | servizio o API | packages/server/src/services/logs-and-metrics/providers/new-relic.ts:17 | newrelic | packages/server/src/services/logs-and-metrics/providers/new-relic.ts |  |
|  | servizio o API | packages/server/src/services/logs-and-metrics/providers/prometheus-remote-write.ts:42 | prometheus | packages/server/src/services/logs-and-metrics/providers/prometheus-remote-write.ts |  |
|  | servizio o API | packages/server/src/services/logs-and-metrics/providers/splunk.ts:17 | splunk | packages/server/src/services/logs-and-metrics/providers/splunk.ts |  |
|  | servizio o API | packages/server/src/services/logs-and-metrics/providers/aws-cloudwatch.ts:21 | aws.cloudwatch | packages/server/src/services/logs-and-metrics/providers/aws-cloudwatch.ts |  |
| SMTP mail server | servizio o API | packages/server/src/verification/send-verification-email.tsx:22, packages/server/src/utils/notifications/utils.ts:34 |  | packages/server/src/verification/send-verification-email.tsx::sendEmail, packages/server/src/utils/notifications/utils.ts::sendEmailNotification |  |
|  | servizio o API | packages/server/src/utils/notifications/utils.ts:62 | resend | packages/server/src/utils/notifications/utils.ts::sendResendNotification |  |
|  | servizio o API | packages/server/src/utils/notifications/utils.ts:167 | slack | packages/server/src/utils/notifications/utils.ts::sendSlackNotification |  |
|  | servizio o API | packages/server/src/utils/notifications/utils.ts:82 | discord | packages/server/src/utils/notifications/utils.ts::sendDiscordNotification |  |
|  | servizio o API | packages/server/src/utils/notifications/utils.ts:138 | telegram | packages/server/src/utils/notifications/utils.ts::sendTelegramNotification |  |
|  | servizio o API | packages/server/src/utils/notifications/utils.ts:249 | mattermost | packages/server/src/utils/notifications/utils.ts::sendMattermostNotification |  |
|  | servizio o API | packages/server/src/utils/notifications/utils.ts:420 | pushover | packages/server/src/utils/notifications/utils.ts::sendPushoverNotification |  |
| Gotify | servizio o API | packages/server/src/utils/notifications/utils.ts:190 |  | packages/server/src/utils/notifications/utils.ts::sendGotifyNotification |  |
| ntfy | servizio o API | packages/server/src/utils/notifications/utils.ts:220 |  | packages/server/src/utils/notifications/utils.ts::sendNtfyNotification |  |
| Lark | servizio o API | packages/server/src/utils/notifications/utils.ts:309 |  | packages/server/src/utils/notifications/utils.ts::sendLarkNotification |  |
| Microsoft Teams | servizio o API | packages/server/src/utils/notifications/utils.ts:331 |  | packages/server/src/utils/notifications/utils.ts::sendTeamsNotification |  |
|  | servizio o API | packages/server/src/utils/tracking/posthog.ts:7, apps/dokploy/components/shared/analytics.tsx:3 | posthog | packages/server/src/utils/tracking/posthog.ts::captureEvent, apps/dokploy/components/shared/analytics.tsx |  |
|  | servizio o API | packages/server/src/utils/tracking/hubspot.ts:102, apps/dokploy/components/shared/analytics.tsx:59 | hubspot | packages/server/src/utils/tracking/hubspot.ts::submitToHubSpot |  |
| Google Tag Manager | servizio o API | apps/dokploy/components/shared/analytics.tsx:52 |  | apps/dokploy/components/shared/analytics.tsx | https://www.googletagmanager.com |
| Chatwoot | servizio o API | apps/dokploy/components/shared/ChatwootWidget.tsx:30 |  | apps/dokploy/components/shared/ChatwootWidget.tsx | https://app.chatwoot.com |
|  | servizio o API | apps/dokploy/components/dashboard/settings/profile/profile-form.tsx:92 | gravatar | apps/dokploy/components/dashboard/settings/profile/profile-form.tsx |  |
| Dokploy License API | servizio o API | packages/server/src/utils/crons/enterprise.ts:10 |  | packages/server/src/utils/crons/enterprise.ts::validateLicenseKey | https://licenses-api.dokploy.com |
| Dokploy Templates Hub | servizio o API | packages/server/src/templates/github.ts:58 |  | packages/server/src/templates/github.ts::fetchTemplatesList | https://templates.dokploy.com |
|  | altro | packages/server/src/services/settings.ts:55, Dockerfile:2 | docker-hub | packages/server/src/services/settings.ts::getUpdateData, .github/workflows/dokploy.yml |  |
|  | servizio o API | .github/workflows/pull-request.yml:1 | github.actions | .github/workflows/pull-request.yml, .github/workflows/dokploy.yml |  |

## 9. Entry points

### route

| module | method | path | literal | handler | at | auth |
| --- | --- | --- | --- | --- | --- | --- |
| dokploy | * | /api/trpc/[trpc] | createNextApiHandler | apps/dokploy/pages/api/trpc/[trpc].ts | apps/dokploy/pages/api/trpc/[trpc].ts:6 |  |
| dokploy | * | /api/[...trpc] | createOpenApiNextHandler | apps/dokploy/pages/api/[...trpc].ts::handler | apps/dokploy/pages/api/[...trpc].ts:76 |  |
| dokploy | * | /api/auth/[...all] | toNodeHandler | apps/dokploy/pages/api/auth/[...all].ts::authHandler | apps/dokploy/pages/api/auth/[...all].ts:9 |  |
| dokploy | GET | /api/health | export default async function handler | apps/dokploy/pages/api/health.ts::handler | apps/dokploy/pages/api/health.ts:3 |  |
| dokploy | GET | /api/connect/[token] | req.method === "GET" | apps/dokploy/pages/api/connect/[token].ts::handler | apps/dokploy/pages/api/connect/[token].ts:25 |  |
| dokploy | POST | /api/connect/[token] | req.method === "POST" | apps/dokploy/pages/api/connect/[token].ts::handler | apps/dokploy/pages/api/connect/[token].ts:74 |  |
| dokploy | POST | /api/deploy/[refreshToken] | export default async function handler | apps/dokploy/pages/api/deploy/[refreshToken].ts::handler | apps/dokploy/pages/api/deploy/[refreshToken].ts:43 |  |
| dokploy | POST | /api/deploy/compose/[refreshToken] | export default async function handler | apps/dokploy/pages/api/deploy/compose/[refreshToken].ts::handler | apps/dokploy/pages/api/deploy/compose/[refreshToken].ts:26 |  |
| dokploy | POST | /api/deploy/github | export default async function handler | apps/dokploy/pages/api/deploy/github.ts::handler | apps/dokploy/pages/api/deploy/github.ts:51 |  |
| dokploy | GET | /api/providers/github/setup | export default async function handler | apps/dokploy/pages/api/providers/github/setup.ts::handler | apps/dokploy/pages/api/providers/github/setup.ts:22 |  |
| dokploy | POST | /api/providers/github/webhook | export default async function handler | apps/dokploy/pages/api/providers/github/webhook.ts::handler | apps/dokploy/pages/api/providers/github/webhook.ts:3 |  |
| dokploy | GET | /api/providers/gitlab/authorize | export default async function handler | apps/dokploy/pages/api/providers/gitlab/authorize.ts::handler | apps/dokploy/pages/api/providers/gitlab/authorize.ts:9 |  |
| dokploy | GET | /api/providers/gitlab/callback | export default async function handler | apps/dokploy/pages/api/providers/gitlab/callback.ts::handler | apps/dokploy/pages/api/providers/gitlab/callback.ts:9 |  |
| dokploy | GET | /api/providers/gitea/authorize | export default async function handler | apps/dokploy/pages/api/providers/gitea/authorize.ts::handler | apps/dokploy/pages/api/providers/gitea/authorize.ts:6 |  |
| dokploy | GET | /api/providers/gitea/callback | export default async function handler | apps/dokploy/pages/api/providers/gitea/callback.ts::handler | apps/dokploy/pages/api/providers/gitea/callback.ts:34 |  |
| dokploy | POST | /api/stripe/webhook | export default async function handler | apps/dokploy/pages/api/stripe/webhook.ts::handler | apps/dokploy/pages/api/stripe/webhook.ts:47 |  |
| dokploy | WS | /drawer-logs |  | apps/dokploy/server/wss/drawer-logs.ts::setupDrawerLogsWebSocketServer | apps/dokploy/server/wss/drawer-logs.ts:29 |  |
| dokploy | WS | /listen-deployment |  | apps/dokploy/server/wss/listen-deployment.ts::setupDeploymentLogsWebSocketServer | apps/dokploy/server/wss/listen-deployment.ts:31 |  |
| dokploy | WS | /docker-container-logs |  | apps/dokploy/server/wss/docker-container-logs.ts::setupDockerContainerLogsWebSocketServer | apps/dokploy/server/wss/docker-container-logs.ts:32 |  |
| dokploy | WS | /docker-container-terminal |  | apps/dokploy/server/wss/docker-container-terminal.ts::setupDockerContainerTerminalWebSocketServer | apps/dokploy/server/wss/docker-container-terminal.ts:31 |  |
| dokploy | WS | /terminal |  | apps/dokploy/server/wss/terminal.ts::setupTerminalWebSocketServer | apps/dokploy/server/wss/terminal.ts:87 |  |
| dokploy | WS | /sandbox-exec |  | apps/dokploy/server/wss/sandbox-exec.ts::setupSandboxExecWebSocketServer | apps/dokploy/server/wss/sandbox-exec.ts:40 |  |
| dokploy | WS | /listen-docker-stats-monitoring |  | apps/dokploy/server/wss/docker-stats.ts::setupDockerStatsMonitoringSocketServer | apps/dokploy/server/wss/docker-stats.ts:77 |  |
| @dokploy/api | POST | /deploy |  | apps/api/src/index.ts | apps/api/src/index.ts:121 | X-API-Key |
| @dokploy/api | POST | /cancel-deployment |  | apps/api/src/index.ts | apps/api/src/index.ts:156 | X-API-Key |
| @dokploy/api | GET | /health |  | apps/api/src/index.ts | apps/api/src/index.ts:197 |  |
| @dokploy/api | GET | /jobs |  | apps/api/src/index.ts | apps/api/src/index.ts:202 | X-API-Key |
| @dokploy/api | GET | /api/inngest |  | apps/api/src/index.ts::deploymentFunction | apps/api/src/index.ts:227 |  |
| @dokploy/api | POST | /api/inngest |  | apps/api/src/index.ts::deploymentFunction | apps/api/src/index.ts:227 |  |
| @dokploy/api | PUT | /api/inngest |  | apps/api/src/index.ts::deploymentFunction | apps/api/src/index.ts:227 |  |
| @dokploy/schedules | POST | /create-backup |  | apps/schedules/src/index.ts | apps/schedules/src/index.ts:53 | X-API-Key |
| @dokploy/schedules | POST | /update-backup |  | apps/schedules/src/index.ts | apps/schedules/src/index.ts:60 | X-API-Key |
| @dokploy/schedules | POST | /remove-job |  | apps/schedules/src/index.ts | apps/schedules/src/index.ts:99 | X-API-Key |
| @dokploy/schedules | GET | /health |  | apps/schedules/src/index.ts | apps/schedules/src/index.ts:106 |  |
| github.com/mauriciogm/dokploy/apps/monitoring | GET | /health |  | apps/monitoring/main.go::main | apps/monitoring/main.go:52 |  |
| github.com/mauriciogm/dokploy/apps/monitoring | GET | /metrics |  | apps/monitoring/main.go::main | apps/monitoring/main.go:65 | Bearer token |
| github.com/mauriciogm/dokploy/apps/monitoring | GET | /metrics/containers |  | apps/monitoring/main.go::main | apps/monitoring/main.go:107 | Bearer token |

### page

| module | template | route | at |
| --- | --- | --- | --- |
| dokploy | apps/dokploy/pages/accept-invitation/[accept-invitation].tsx | /accept-invitation/[accept-invitation] | apps/dokploy/pages/accept-invitation/[accept-invitation].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/deployments.tsx | /dashboard/deployments | apps/dokploy/pages/dashboard/deployments.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/docker.tsx | /dashboard/docker | apps/dokploy/pages/dashboard/docker.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/home.tsx | /dashboard/home | apps/dokploy/pages/dashboard/home.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/monitoring.tsx | /dashboard/monitoring | apps/dokploy/pages/dashboard/monitoring.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/networks.tsx | /dashboard/networks | apps/dokploy/pages/dashboard/networks.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/overview.tsx | /dashboard/overview | apps/dokploy/pages/dashboard/overview.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/application/[applicationId].tsx | /dashboard/project/[projectId]/environment/[environmentId]/services/application/[applicationId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/application/[applicationId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/compose/[composeId].tsx | /dashboard/project/[projectId]/environment/[environmentId]/services/compose/[composeId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/compose/[composeId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/libsql/[libsqlId].tsx | /dashboard/project/[projectId]/environment/[environmentId]/services/libsql/[libsqlId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/libsql/[libsqlId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/mariadb/[mariadbId].tsx | /dashboard/project/[projectId]/environment/[environmentId]/services/mariadb/[mariadbId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/mariadb/[mariadbId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/mongo/[mongoId].tsx | /dashboard/project/[projectId]/environment/[environmentId]/services/mongo/[mongoId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/mongo/[mongoId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/mysql/[mysqlId].tsx | /dashboard/project/[projectId]/environment/[environmentId]/services/mysql/[mysqlId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/mysql/[mysqlId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/postgres/[postgresId].tsx | /dashboard/project/[projectId]/environment/[environmentId]/services/postgres/[postgresId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/postgres/[postgresId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/redis/[redisId].tsx | /dashboard/project/[projectId]/environment/[environmentId]/services/redis/[redisId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId]/services/redis/[redisId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId].tsx | /dashboard/project/[projectId]/environment/[environmentId] | apps/dokploy/pages/dashboard/project/[projectId]/environment/[environmentId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/projects.tsx | /dashboard/projects | apps/dokploy/pages/dashboard/projects.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/requests.tsx | /dashboard/requests | apps/dokploy/pages/dashboard/requests.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/sandboxes/[sandboxId].tsx | /dashboard/sandboxes/[sandboxId] | apps/dokploy/pages/dashboard/sandboxes/[sandboxId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/sandboxes/index.tsx | /dashboard/sandboxes | apps/dokploy/pages/dashboard/sandboxes/index.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/schedules.tsx | /dashboard/schedules | apps/dokploy/pages/dashboard/schedules.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/ai.tsx | /dashboard/settings/ai | apps/dokploy/pages/dashboard/settings/ai.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/audit-logs.tsx | /dashboard/settings/audit-logs | apps/dokploy/pages/dashboard/settings/audit-logs.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/billing.tsx | /dashboard/settings/billing | apps/dokploy/pages/dashboard/settings/billing.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/certificates.tsx | /dashboard/settings/certificates | apps/dokploy/pages/dashboard/settings/certificates.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/cloud-servers.tsx | /dashboard/settings/cloud-servers | apps/dokploy/pages/dashboard/settings/cloud-servers.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/deployments.tsx | /dashboard/settings/deployments | apps/dokploy/pages/dashboard/settings/deployments.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/destinations.tsx | /dashboard/settings/destinations | apps/dokploy/pages/dashboard/settings/destinations.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/dns/[dnsProviderId]/[zoneId].tsx | /dashboard/settings/dns/[dnsProviderId]/[zoneId] | apps/dokploy/pages/dashboard/settings/dns/[dnsProviderId]/[zoneId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/dns/[dnsProviderId].tsx | /dashboard/settings/dns/[dnsProviderId] | apps/dokploy/pages/dashboard/settings/dns/[dnsProviderId].tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/dns.tsx | /dashboard/settings/dns | apps/dokploy/pages/dashboard/settings/dns.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/git-providers.tsx | /dashboard/settings/git-providers | apps/dokploy/pages/dashboard/settings/git-providers.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/invoices.tsx | /dashboard/settings/invoices | apps/dokploy/pages/dashboard/settings/invoices.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/license.tsx | /dashboard/settings/license | apps/dokploy/pages/dashboard/settings/license.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/logs-and-metrics.tsx | /dashboard/settings/logs-and-metrics | apps/dokploy/pages/dashboard/settings/logs-and-metrics.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/notifications.tsx | /dashboard/settings/notifications | apps/dokploy/pages/dashboard/settings/notifications.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/profile.tsx | /dashboard/settings/profile | apps/dokploy/pages/dashboard/settings/profile.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/registry.tsx | /dashboard/settings/registry | apps/dokploy/pages/dashboard/settings/registry.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/secrets.tsx | /dashboard/settings/secrets | apps/dokploy/pages/dashboard/settings/secrets.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/server.tsx | /dashboard/settings/server | apps/dokploy/pages/dashboard/settings/server.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/servers.tsx | /dashboard/settings/servers | apps/dokploy/pages/dashboard/settings/servers.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/sessions.tsx | /dashboard/settings/sessions | apps/dokploy/pages/dashboard/settings/sessions.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/ssh-keys.tsx | /dashboard/settings/ssh-keys | apps/dokploy/pages/dashboard/settings/ssh-keys.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/sso.tsx | /dashboard/settings/sso | apps/dokploy/pages/dashboard/settings/sso.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/tags.tsx | /dashboard/settings/tags | apps/dokploy/pages/dashboard/settings/tags.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/users.tsx | /dashboard/settings/users | apps/dokploy/pages/dashboard/settings/users.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/settings/whitelabeling.tsx | /dashboard/settings/whitelabeling | apps/dokploy/pages/dashboard/settings/whitelabeling.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/swarm.tsx | /dashboard/swarm | apps/dokploy/pages/dashboard/swarm.tsx:1 |
| dokploy | apps/dokploy/pages/dashboard/traefik.tsx | /dashboard/traefik | apps/dokploy/pages/dashboard/traefik.tsx:1 |
| dokploy | apps/dokploy/pages/index.tsx | / | apps/dokploy/pages/index.tsx:1 |
| dokploy | apps/dokploy/pages/invitation.tsx | /invitation | apps/dokploy/pages/invitation.tsx:1 |
| dokploy | apps/dokploy/pages/ownership-transfer.tsx | /ownership-transfer | apps/dokploy/pages/ownership-transfer.tsx:1 |
| dokploy | apps/dokploy/pages/register.tsx | /register | apps/dokploy/pages/register.tsx:1 |
| dokploy | apps/dokploy/pages/reset-password.tsx | /reset-password | apps/dokploy/pages/reset-password.tsx:1 |
| dokploy | apps/dokploy/pages/send-reset-password.tsx | /send-reset-password | apps/dokploy/pages/send-reset-password.tsx:1 |
| dokploy | apps/dokploy/pages/swagger.tsx | /swagger | apps/dokploy/pages/swagger.tsx:1 |

### trpc_router

| module | namespace | symbol | at |
| --- | --- | --- | --- |
| dokploy | admin | apps/dokploy/server/api/routers/admin.ts::adminRouter | apps/dokploy/server/api/root.ts:74 |
| dokploy | application | apps/dokploy/server/api/routers/application.ts::applicationRouter | apps/dokploy/server/api/root.ts:75 |
| dokploy | backup | apps/dokploy/server/api/routers/backup.ts::backupRouter | apps/dokploy/server/api/root.ts:76 |
| dokploy | bitbucket | apps/dokploy/server/api/routers/bitbucket.ts::bitbucketRouter | apps/dokploy/server/api/root.ts:77 |
| dokploy | network | apps/dokploy/server/api/routers/network.ts::networkRouter | apps/dokploy/server/api/root.ts:78 |
| dokploy | certificates | apps/dokploy/server/api/routers/certificate.ts::certificateRouter | apps/dokploy/server/api/root.ts:79 |
| dokploy | cluster | apps/dokploy/server/api/routers/cluster.ts::clusterRouter | apps/dokploy/server/api/root.ts:80 |
| dokploy | compose | apps/dokploy/server/api/routers/compose.ts::composeRouter | apps/dokploy/server/api/root.ts:81 |
| dokploy | deployment | apps/dokploy/server/api/routers/deployment.ts::deploymentRouter | apps/dokploy/server/api/root.ts:82 |
| dokploy | destination | apps/dokploy/server/api/routers/destination.ts::destinationRouter | apps/dokploy/server/api/root.ts:83 |
| dokploy | dnsProvider | apps/dokploy/server/api/routers/dns-provider.ts::dnsProviderRouter | apps/dokploy/server/api/root.ts:84 |
| dokploy | docker | apps/dokploy/server/api/routers/docker.ts::dockerRouter | apps/dokploy/server/api/root.ts:85 |
| dokploy | dockerDiskUsage | apps/dokploy/server/api/routers/docker-disk-usage.ts::dockerDiskUsageRouter | apps/dokploy/server/api/root.ts:86 |
| dokploy | dockerImage | apps/dokploy/server/api/routers/docker-image.ts::dockerImageRouter | apps/dokploy/server/api/root.ts:87 |
| dokploy | dockerVolume | apps/dokploy/server/api/routers/docker-volume.ts::dockerVolumeRouter | apps/dokploy/server/api/root.ts:88 |
| dokploy | domain | apps/dokploy/server/api/routers/domain.ts::domainRouter | apps/dokploy/server/api/root.ts:89 |
| dokploy | gitea | apps/dokploy/server/api/routers/gitea.ts::giteaRouter | apps/dokploy/server/api/root.ts:90 |
| dokploy | gitProvider | apps/dokploy/server/api/routers/git-provider.ts::gitProviderRouter | apps/dokploy/server/api/root.ts:91 |
| dokploy | github | apps/dokploy/server/api/routers/github.ts::githubRouter | apps/dokploy/server/api/root.ts:92 |
| dokploy | gitlab | apps/dokploy/server/api/routers/gitlab.ts::gitlabRouter | apps/dokploy/server/api/root.ts:93 |
| dokploy | libsql | apps/dokploy/server/api/routers/libsql.ts::libsqlRouter | apps/dokploy/server/api/root.ts:94 |
| dokploy | telemetryProvider | apps/dokploy/server/api/routers/telemetry-provider.ts::telemetryProviderRouter | apps/dokploy/server/api/root.ts:95 |
| dokploy | mariadb | apps/dokploy/server/api/routers/mariadb.ts::mariadbRouter | apps/dokploy/server/api/root.ts:96 |
| dokploy | mongo | apps/dokploy/server/api/routers/mongo.ts::mongoRouter | apps/dokploy/server/api/root.ts:97 |
| dokploy | mounts | apps/dokploy/server/api/routers/mount.ts::mountRouter | apps/dokploy/server/api/root.ts:98 |
| dokploy | mysql | apps/dokploy/server/api/routers/mysql.ts::mysqlRouter | apps/dokploy/server/api/root.ts:99 |
| dokploy | notification | apps/dokploy/server/api/routers/notification.ts::notificationRouter | apps/dokploy/server/api/root.ts:100 |
| dokploy | port | apps/dokploy/server/api/routers/port.ts::portRouter | apps/dokploy/server/api/root.ts:101 |
| dokploy | postgres | apps/dokploy/server/api/routers/postgres.ts::postgresRouter | apps/dokploy/server/api/root.ts:102 |
| dokploy | previewDeployment | apps/dokploy/server/api/routers/preview-deployment.ts::previewDeploymentRouter | apps/dokploy/server/api/root.ts:103 |
| dokploy | project | apps/dokploy/server/api/routers/project.ts::projectRouter | apps/dokploy/server/api/root.ts:104 |
| dokploy | redirects | apps/dokploy/server/api/routers/redirects.ts::redirectsRouter | apps/dokploy/server/api/root.ts:105 |
| dokploy | redis | apps/dokploy/server/api/routers/redis.ts::redisRouter | apps/dokploy/server/api/root.ts:106 |
| dokploy | registry | apps/dokploy/server/api/routers/registry.ts::registryRouter | apps/dokploy/server/api/root.ts:107 |
| dokploy | security | apps/dokploy/server/api/routers/security.ts::securityRouter | apps/dokploy/server/api/root.ts:108 |
| dokploy | server | apps/dokploy/server/api/routers/server.ts::serverRouter | apps/dokploy/server/api/root.ts:109 |
| dokploy | serverSecurity | apps/dokploy/server/api/routers/server-security.ts::serverSecurityRouter | apps/dokploy/server/api/root.ts:110 |
| dokploy | settings | apps/dokploy/server/api/routers/settings.ts::settingsRouter | apps/dokploy/server/api/root.ts:111 |
| dokploy | sshKey | apps/dokploy/server/api/routers/ssh-key.ts::sshRouter | apps/dokploy/server/api/root.ts:112 |
| dokploy | stripe | apps/dokploy/server/api/routers/stripe.ts::stripeRouter | apps/dokploy/server/api/root.ts:113 |
| dokploy | swarm | apps/dokploy/server/api/routers/swarm.ts::swarmRouter | apps/dokploy/server/api/root.ts:114 |
| dokploy | user | apps/dokploy/server/api/routers/user.ts::userRouter | apps/dokploy/server/api/root.ts:115 |
| dokploy | vaultProvider | apps/dokploy/server/api/routers/vault-provider.ts::vaultProviderRouter | apps/dokploy/server/api/root.ts:116 |
| dokploy | ai | apps/dokploy/server/api/routers/ai.ts::aiRouter | apps/dokploy/server/api/root.ts:117 |
| dokploy | organization | apps/dokploy/server/api/routers/organization.ts::organizationRouter | apps/dokploy/server/api/root.ts:118 |
| dokploy | ownershipTransfer | apps/dokploy/server/api/routers/ownership-transfer.ts::ownershipTransferRouter | apps/dokploy/server/api/root.ts:119 |
| dokploy | sensitiveAction | apps/dokploy/server/api/routers/sensitive-action.ts::sensitiveActionRouter | apps/dokploy/server/api/root.ts:120 |
| dokploy | licenseKey | apps/dokploy/server/api/routers/proprietary/license-key.ts::licenseKeyRouter | apps/dokploy/server/api/root.ts:121 |
| dokploy | sso | apps/dokploy/server/api/routers/proprietary/sso.ts::ssoRouter | apps/dokploy/server/api/root.ts:122 |
| dokploy | scim | apps/dokploy/server/api/routers/proprietary/scim.ts::scimRouter | apps/dokploy/server/api/root.ts:123 |
| dokploy | forwardAuth | apps/dokploy/server/api/routers/proprietary/forward-auth.ts::forwardAuthRouter | apps/dokploy/server/api/root.ts:124 |
| dokploy | whitelabeling | apps/dokploy/server/api/routers/proprietary/whitelabeling.ts::whitelabelingRouter | apps/dokploy/server/api/root.ts:125 |
| dokploy | customRole | apps/dokploy/server/api/routers/proprietary/custom-role.ts::customRoleRouter | apps/dokploy/server/api/root.ts:126 |
| dokploy | auditLog | apps/dokploy/server/api/routers/proprietary/audit-log.ts::auditLogRouter | apps/dokploy/server/api/root.ts:127 |
| dokploy | schedule | apps/dokploy/server/api/routers/schedule.ts::scheduleRouter | apps/dokploy/server/api/root.ts:128 |
| dokploy | rollback | apps/dokploy/server/api/routers/rollbacks.ts::rollbackRouter | apps/dokploy/server/api/root.ts:129 |
| dokploy | volumeBackups | apps/dokploy/server/api/routers/volume-backups.ts::volumeBackupsRouter | apps/dokploy/server/api/root.ts:130 |
| dokploy | environment | apps/dokploy/server/api/routers/environment.ts::environmentRouter | apps/dokploy/server/api/root.ts:131 |
| dokploy | tag | apps/dokploy/server/api/routers/tag.ts::tagRouter | apps/dokploy/server/api/root.ts:132 |
| dokploy | patch | apps/dokploy/server/api/routers/patch.ts::patchRouter | apps/dokploy/server/api/root.ts:133 |
| dokploy | overview | apps/dokploy/server/api/routers/overview.ts::overviewRouter | apps/dokploy/server/api/root.ts:134 |
| dokploy | transfer | apps/dokploy/server/api/routers/transfer.ts::transferRouter | apps/dokploy/server/api/root.ts:135 |
| dokploy | sandbox | apps/dokploy/server/api/routers/sandbox.ts::sandboxRouter | apps/dokploy/server/api/root.ts:136 |
| dokploy | projectExportImport | apps/dokploy/server/api/routers/project-export-import.ts::projectExportImportRouter | apps/dokploy/server/api/root.ts:137 |
| dokploy | cloudServer | apps/dokploy/server/api/routers/proprietary/cloud-server.ts::cloudServerRouter | apps/dokploy/server/api/root.ts:138 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| dokploy | apps/dokploy/server/server.ts | apps/dokploy/server/server.ts:70 | Custom Next.js HTTP and WebSocket server listening on PORT (default 3000) |
| dokploy | apps/dokploy/setup.ts | apps/dokploy/setup.ts:15 | Local/server bootstrap initializing directories, Swarm, network, Traefik, and Postgres |
| dokploy | apps/dokploy/migration.ts | apps/dokploy/migration.ts:9 | Drizzle migration runner |
| dokploy | apps/dokploy/wait-for-postgres.ts | apps/dokploy/wait-for-postgres.ts:57 | TCP readiness probe waiting for PostgreSQL before migrations |
| dokploy | apps/dokploy/reset-password.ts | apps/dokploy/reset-password.ts:6 | CLI script to reset owner or user password |
| dokploy | apps/dokploy/reset-2fa.ts | apps/dokploy/reset-2fa.ts:6 | CLI script to disable owner 2FA |
| dokploy | apps/dokploy/transfer-ownership.ts | apps/dokploy/transfer-ownership.ts:9 | CLI script to transfer instance ownership |
| dokploy | apps/dokploy/scripts/generate-openapi.ts | apps/dokploy/scripts/generate-openapi.ts:1 | Generates root openapi.json from tRPC appRouter |
| dokploy | apps/dokploy/scripts/migrate-auth-secret.ts | apps/dokploy/scripts/migrate-auth-secret.ts:43 | Re-encrypts 2FA records on BETTER_AUTH_SECRET rotation |
| dokploy | apps/dokploy/scripts/reset-onboarding.ts | apps/dokploy/scripts/reset-onboarding.ts:52 | Dev utility to reset test account onboarding state |
| @dokploy/api | apps/api/src/index.ts | apps/api/src/index.ts:236 | Hono + Inngest cloud deployment API |
| @dokploy/schedules | apps/schedules/src/index.ts | apps/schedules/src/index.ts:146 | Hono + BullMQ cloud schedules server |
| github.com/mauriciogm/dokploy/apps/monitoring | apps/monitoring/main.go::main | apps/monitoring/main.go:19 | Go Fiber host/container monitoring daemon |

### job

| module | what | symbol | at |
| --- | --- | --- | --- |
| dokploy | Self-hosted in-memory deployment worker | apps/dokploy/server/queues/deployments-queue.ts::processDeploymentJob | apps/dokploy/server/queues/deployments-queue.ts:18 |
| @dokploy/api | Inngest deploy-application durable function | apps/api/src/index.ts::deploymentFunction | apps/api/src/index.ts:25 |
| @dokploy/schedules | BullMQ backupQueue workers (3 workers, concurrency 100 each) | apps/schedules/src/workers.ts::firstWorker | apps/schedules/src/workers.ts:6 |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| dokploy | Cloud server payment reminders (0 2 * * *) | apps/dokploy/server/utils/cloud-server-billing.ts::initCloudServerCrons | apps/dokploy/server/utils/cloud-server-billing.ts:907 |
| dokploy | Cloud server bandwidth check (0 1 * * *) | apps/dokploy/server/utils/cloud-server-billing.ts::initCloudServerCrons | apps/dokploy/server/utils/cloud-server-billing.ts:913 |
| dokploy | Cloud server suspension cleanup (0 * * * *) | apps/dokploy/server/utils/cloud-server-billing.ts::initCloudServerCrons | apps/dokploy/server/utils/cloud-server-billing.ts:919 |
| dokploy | Cloud server interrupted provisioning recovery (*/10 * * * *) | apps/dokploy/server/utils/cloud-server-billing.ts::initCloudServerCrons | apps/dokploy/server/utils/cloud-server-billing.ts:928 |
| dokploy | Inactive account deactivation (30 3 * * *) | apps/dokploy/server/utils/inactive-accounts.ts::initInactiveAccountsJob | apps/dokploy/server/utils/inactive-accounts.ts:49 |
| dokploy | Onboarding return emails (*/10 * * * *) and trial prompts (5 * * * *) | apps/dokploy/server/utils/onboarding-emails.ts::initOnboardingEmailJobs | apps/dokploy/server/utils/onboarding-emails.ts:135 |
| @dokploy/server | Enterprise license validation cron (0 0 */3 * *) | packages/server/src/utils/crons/enterprise.ts::initEnterpriseBackupCronJobs | packages/server/src/utils/crons/enterprise.ts:13 |
| @dokploy/server | Self-hosted database backup, volume backup, and user schedule crons | packages/server/src/utils/backups/utils.ts::scheduleBackup | packages/server/src/utils/backups/utils.ts:28 |
| github.com/mauriciogm/dokploy/apps/monitoring | Host metrics sampling ticker and threshold alert check | apps/monitoring/main.go::main | apps/monitoring/main.go:142 |
| github.com/mauriciogm/dokploy/apps/monitoring | Metrics retention cleanup cron | apps/monitoring/database/cleanup.go::StartMetricsCleanup | apps/monitoring/database/cleanup.go:34 |

### email

| module | template | at |
| --- | --- | --- |
| emails | packages/server/src/emails/emails/account-deletion-code.tsx | packages/server/src/emails/emails/account-deletion-code.tsx:1 |
| emails | packages/server/src/emails/emails/build-failed.tsx | packages/server/src/emails/emails/build-failed.tsx:1 |
| emails | packages/server/src/emails/emails/build-success.tsx | packages/server/src/emails/emails/build-success.tsx:1 |
| emails | packages/server/src/emails/emails/cloud-server-notice.tsx | packages/server/src/emails/emails/cloud-server-notice.tsx:1 |
| emails | packages/server/src/emails/emails/database-backup.tsx | packages/server/src/emails/emails/database-backup.tsx:1 |
| emails | packages/server/src/emails/emails/docker-cleanup.tsx | packages/server/src/emails/emails/docker-cleanup.tsx:1 |
| emails | packages/server/src/emails/emails/dokploy-backup.tsx | packages/server/src/emails/emails/dokploy-backup.tsx:1 |
| emails | packages/server/src/emails/emails/dokploy-restart.tsx | packages/server/src/emails/emails/dokploy-restart.tsx:1 |
| emails | packages/server/src/emails/emails/invitation.tsx | packages/server/src/emails/emails/invitation.tsx:1 |
| emails | packages/server/src/emails/emails/invoice-notification.tsx | packages/server/src/emails/emails/invoice-notification.tsx:1 |
| emails | packages/server/src/emails/emails/notion-magic-link.tsx | packages/server/src/emails/emails/notion-magic-link.tsx:1 |
| emails | packages/server/src/emails/emails/onboarding-return.tsx | packages/server/src/emails/emails/onboarding-return.tsx:1 |
| emails | packages/server/src/emails/emails/payment-failed.tsx | packages/server/src/emails/emails/payment-failed.tsx:1 |
| emails | packages/server/src/emails/emails/plaid-verify-identity.tsx | packages/server/src/emails/emails/plaid-verify-identity.tsx:1 |
| emails | packages/server/src/emails/emails/server-setup-failed.tsx | packages/server/src/emails/emails/server-setup-failed.tsx:1 |
| emails | packages/server/src/emails/emails/server-threshold.tsx | packages/server/src/emails/emails/server-threshold.tsx:1 |
| emails | packages/server/src/emails/emails/stripe-welcome.tsx | packages/server/src/emails/emails/stripe-welcome.tsx:1 |
| emails | packages/server/src/emails/emails/trial-expiring.tsx | packages/server/src/emails/emails/trial-expiring.tsx:1 |
| emails | packages/server/src/emails/emails/vercel-invite-user.tsx | packages/server/src/emails/emails/vercel-invite-user.tsx:1 |
| emails | packages/server/src/emails/emails/verify-email.tsx | packages/server/src/emails/emails/verify-email.tsx:1 |
| emails | packages/server/src/emails/emails/volume-backup.tsx | packages/server/src/emails/emails/volume-backup.tsx:1 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| dokploy | Vitest configuration running 221 unit/mock *.test.ts files under apps/dokploy/__test__ (excluding *.real.test.ts; 1 *.test.tsx file is not matched by the .test.ts glob) | apps/dokploy/__test__/vitest.config.ts:9 | vitest | unit |
| dokploy | Docker-backed real integration test (backup-retention.real.test.ts) | apps/dokploy/__test__/backups/backup-retention.real.test.ts:1 | vitest | integration |
| dokploy | Docker-backed real integration test (env-file-literals.real.test.ts) | apps/dokploy/__test__/compose/env-file-literals.real.test.ts:1 | vitest | integration |
| dokploy | Docker-backed real integration test (application.real.test.ts) | apps/dokploy/__test__/deploy/application.real.test.ts:1 | vitest | integration |
| dokploy | Docker-backed real integration test (vector-validate.real.test.ts) | apps/dokploy/__test__/logs-and-metrics/vector-validate.real.test.ts:1 | vitest | integration |
| dokploy | Docker-backed real integration test (monitoring-setup.real.test.ts) | apps/dokploy/__test__/setup/monitoring-setup.real.test.ts:1 | vitest | integration |
| dokploy | Docker-backed real integration test (certificate-reload.real.test.ts) | apps/dokploy/__test__/traefik/certificate-reload.real.test.ts:1 | vitest | integration |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| dokploy | WS | /drawer-logs | apps/dokploy/utils/api.ts:32 | apps/dokploy/server/wss/drawer-logs.ts::setupDrawerLogsWebSocketServer |
| dokploy | WS | /listen-deployment | apps/dokploy/components/dashboard/application/deployments/show-deployment.tsx:44 | apps/dokploy/server/wss/listen-deployment.ts::setupDeploymentLogsWebSocketServer |
| dokploy | WS | /docker-container-logs | apps/dokploy/components/dashboard/docker/logs/docker-logs-id.tsx:160 | apps/dokploy/server/wss/docker-container-logs.ts::setupDockerContainerLogsWebSocketServer |
| dokploy | WS | /docker-container-terminal | apps/dokploy/components/dashboard/docker/terminal/docker-terminal.tsx:73 | apps/dokploy/server/wss/docker-container-terminal.ts::setupDockerContainerTerminalWebSocketServer |
| dokploy | WS | /terminal | apps/dokploy/components/dashboard/settings/web-server/terminal.tsx:67 | apps/dokploy/server/wss/terminal.ts::setupTerminalWebSocketServer |
| dokploy | WS | /sandbox-exec | apps/dokploy/components/dashboard/sandbox/sandbox-console.tsx:62 | apps/dokploy/server/wss/sandbox-exec.ts::setupSandboxExecWebSocketServer |
| dokploy | WS | /listen-docker-stats-monitoring | apps/dokploy/components/dashboard/monitoring/free/container/show-free-container-monitoring.tsx:180 | apps/dokploy/server/wss/docker-stats.ts::setupDockerStatsMonitoringSocketServer |
| dokploy | * | /api/auth/[...all] | apps/dokploy/lib/auth-client.ts:13 | apps/dokploy/pages/api/auth/[...all].ts::authHandler |
| dokploy | GET | /api/health | apps/dokploy/components/dashboard/settings/web-server/update-webserver.tsx:95 | apps/dokploy/pages/api/health.ts::handler |
| dokploy | GET | /api/providers/gitlab/authorize | apps/dokploy/components/dashboard/settings/git/show-git-providers.tsx:270 | apps/dokploy/pages/api/providers/gitlab/authorize.ts::handler |
| dokploy | GET | /api/providers/gitea/authorize | apps/dokploy/utils/gitea-utils.ts:5 | apps/dokploy/pages/api/providers/gitea/authorize.ts::handler |
| dokploy | GET | /api/trpc/settings.health | Dockerfile:70 | apps/dokploy/server/api/routers/settings.ts |
| @dokploy/api | POST | /deploy | apps/dokploy/server/utils/deploy.ts:11 | apps/api/src/index.ts |
| @dokploy/api | POST | /cancel-deployment | apps/dokploy/server/utils/deploy.ts:33 | apps/api/src/index.ts |
| @dokploy/api | GET | /jobs | apps/dokploy/server/utils/deploy.ts:70 | apps/api/src/index.ts |
| @dokploy/schedules | POST | /create-backup | apps/dokploy/server/utils/backup.ts:47 | apps/schedules/src/index.ts |
| @dokploy/schedules | POST | /update-backup | apps/dokploy/server/utils/backup.ts:51 | apps/schedules/src/index.ts |
| @dokploy/schedules | POST | /remove-job | apps/dokploy/server/utils/backup.ts:49 | apps/schedules/src/index.ts |
| github.com/mauriciogm/dokploy/apps/monitoring | GET | /metrics | apps/dokploy/server/api/routers/server.ts:750 | apps/monitoring/main.go::main |
| github.com/mauriciogm/dokploy/apps/monitoring | GET | /metrics/containers | apps/dokploy/server/api/routers/user.ts:744 | apps/monitoring/main.go::main |
| dokploy | POST | /api/trpc/notification.receiveNotification | apps/monitoring/monitoring/monitor.go:191 | apps/dokploy/server/api/routers/notification.ts |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | postgresql | Drizzle ORM connection pool to PostgreSQL | packages/server/src/db/index.ts:20 |
|  |  | redis | BullMQ Queue connection to Redis | apps/schedules/src/queue.ts:5 |
|  |  | redis | BullMQ Worker connections consuming backupQueue | apps/schedules/src/workers.ts:6 |
|  |  | sqlite | SQLite driver opening ./monitoring.db | apps/monitoring/database/db.go:14 |
|  |  | docker | Creates or updates Docker Swarm service via dockerode | packages/server/src/utils/builders/index.ts:278 |
|  |  | traefik | Writes static and dynamic Traefik YAML configurations | packages/server/src/setup/traefik-setup.ts:590 |
|  |  | inngest | Sends deployment/requested event to Inngest | apps/api/src/index.ts:127 |
| GET | /v1/events | inngest | Lists deployment events and runs from Inngest REST API | apps/api/src/service.ts:71 |
|  |  | stripe | Creates Stripe Checkout session for subscription | apps/dokploy/server/api/routers/stripe.ts:211 |
|  |  | stripe | Verifies incoming Stripe webhook signature | apps/dokploy/pages/api/stripe/webhook.ts:65 |
|  |  | digitalocean | DigitalOcean v2 REST API client for cloud droplets | packages/server/src/utils/digitalocean.ts:64 |
| POST | /app-manifests/{code}/conversions | github | Converts GitHub App manifest code into credentials | apps/dokploy/pages/api/providers/github/setup.ts:57 |
| POST | /oauth/token | gitlab | Exchanges GitLab OAuth code for tokens | apps/dokploy/pages/api/providers/gitlab/callback.ts:70 |
| POST | /login/oauth/access_token | gitea | Exchanges Gitea OAuth code for tokens | apps/dokploy/pages/api/providers/gitea/callback.ts:13 |
|  |  | atlassian.bitbucket | Calls Bitbucket API for repositories and branches | packages/server/src/utils/providers/bitbucket.ts:142 |
|  |  | aws.s3 | Uploads compressed PostgreSQL backup archive via rclone to S3 bucket | packages/server/src/utils/backups/postgres.ts:44 |
|  |  | cloudflare | Manages DNS records via Cloudflare v4 API | packages/server/src/utils/dns/cloudflare.ts:17 |
|  |  | aws | Updates DNS records in AWS Route 53 | packages/server/src/utils/dns/route53.ts:176 |
|  |  | ovh | Manages DNS records via OVH API | packages/server/src/utils/dns/ovh.ts:18 |
|  |  | Porkbun | Manages DNS records via Porkbun v3 API | packages/server/src/utils/dns/porkbun.ts:12 |
|  |  | Infomaniak | Manages DNS records via Infomaniak API | packages/server/src/utils/dns/infomaniak.ts:29 |
|  |  | aws.secretsmanager | Fetches runtime secrets from AWS Secrets Manager | packages/server/src/utils/vault/aws.ts:47 |
|  |  | aws | Fetches runtime parameters from AWS SSM Parameter Store | packages/server/src/utils/vault/aws-parameter-store.ts:5 |
|  |  | hashicorp_vault | Reads KV secrets from HashiCorp Vault | packages/server/src/utils/vault/hashicorp.ts:36 |
|  |  | azure.keyvault | Reads secrets from Azure Key Vault | packages/server/src/utils/vault/azure.ts:16 |
|  |  | Doppler | Downloads secrets from Doppler API | packages/server/src/utils/vault/doppler.ts:15 |
|  |  | infisical | Fetches secrets from Infisical API | packages/server/src/utils/vault/infisical.ts:7 |
|  |  | Phase | Fetches secrets from Phase API | packages/server/src/utils/vault/phase.ts:13 |
|  |  | scaleway.secretmanager | Fetches secrets from Scaleway Secret Manager API | packages/server/src/utils/vault/scaleway.ts:40 |
|  |  | openai | Invokes OpenAI models via Vercel AI SDK | packages/server/src/utils/ai/select-ai-provider.ts:32 |
|  |  | anthropic | Invokes Anthropic models via Vercel AI SDK | packages/server/src/utils/ai/select-ai-provider.ts:57 |
|  |  | azure.openai | Invokes Azure OpenAI models | packages/server/src/utils/ai/select-ai-provider.ts:51 |
|  |  | mistralai | Invokes Mistral AI models | packages/server/src/utils/ai/select-ai-provider.ts:79 |
|  |  | cohereai | Invokes Cohere models | packages/server/src/utils/ai/select-ai-provider.ts:63 |
|  |  | ollama | Invokes local or remote Ollama models | packages/server/src/utils/ai/select-ai-provider.ts:85 |
|  |  | vector | Deploys Vector telemetry agent Swarm service | packages/server/src/setup/vector-setup.ts:412 |
|  |  | datadog | Configures Datadog Vector sink for logs and metrics | packages/server/src/services/logs-and-metrics/providers/datadog.ts:30 |
|  |  | SMTP mail server | Sends auth, invitation, and billing emails over SMTP | packages/server/src/verification/send-verification-email.tsx:22 |
|  |  | resend | Sends alert emails through Resend API | packages/server/src/utils/notifications/utils.ts:62 |
|  |  | slack | Posts operational alert to Slack webhook | packages/server/src/utils/notifications/utils.ts:167 |
|  |  | discord | Posts operational alert to Discord webhook | packages/server/src/utils/notifications/utils.ts:82 |
|  |  | telegram | Posts operational alert to Telegram Bot API | packages/server/src/utils/notifications/utils.ts:138 |
|  |  | pushover | Posts operational alert to Pushover API | packages/server/src/utils/notifications/utils.ts:420 |
|  |  | posthog | Captures server-side analytics events to PostHog | packages/server/src/utils/tracking/posthog.ts:53 |
|  |  | hubspot | Submits cloud sign-up lead forms to HubSpot | packages/server/src/utils/tracking/hubspot.ts:102 |
|  |  | Google Tag Manager | Loads GTM script in cloud browser sessions | apps/dokploy/components/shared/analytics.tsx:52 |
|  |  | Chatwoot | Loads Chatwoot live support widget | apps/dokploy/components/shared/ChatwootWidget.tsx:30 |
|  |  | gravatar | Loads user Gravatar avatar in browser | apps/dokploy/components/dashboard/settings/profile/profile-form.tsx:92 |
| POST | /licenses/validate | Dokploy License API | Validates enterprise license key | packages/server/src/utils/crons/enterprise.ts:47 |
|  |  | Dokploy Templates Hub | Fetches one-click compose template catalog | packages/server/src/templates/github.ts:58 |
|  |  | docker-hub | Checks dokploy/dokploy tags on Docker Hub for updates | packages/server/src/services/settings.ts:55 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgresql/account | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:17 | entità | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/reset-password.ts | packages/server/src/lib/auth.ts::createBetterAuth |
| postgresql/verification | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:51 | entità | packages/server/src/lib/auth.ts::createBetterAuth, packages/server/src/services/account-deletion.ts | packages/server/src/lib/auth.ts::createBetterAuth, packages/server/src/services/account-deletion.ts |
| postgresql/organization | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:60 | entità | packages/server/src/services/organization.ts, apps/dokploy/pages/api/stripe/webhook.ts | packages/server/src/services/organization.ts |
| postgresql/member | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:128 | entità | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/server/api/routers/organization.ts, apps/dokploy/server/api/routers/user.ts | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/server/api/routers/organization.ts, apps/dokploy/server/api/routers/proprietary/custom-role.ts |
| postgresql/invitation | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:197 | entità | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/server/api/routers/organization.ts, packages/server/src/services/account-deletion.ts | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/server/api/routers/organization.ts, packages/server/src/services/admin.ts |
| postgresql/two_factor | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:220 | entità | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/scripts/migrate-auth-secret.ts | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/scripts/migrate-auth-secret.ts |
| postgresql/apikey | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:264 | entità | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/server/api/routers/user.ts, packages/server/src/services/user.ts | packages/server/src/lib/auth.ts::validateRequest, apps/dokploy/server/api/routers/user.ts |
| postgresql/ai | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/ai.ts:7 | entità | packages/server/src/services/ai.ts | packages/server/src/services/ai.ts |
| postgresql/application | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/application.ts:89 | entità | packages/server/src/services/application.ts | packages/server/src/services/application.ts, apps/dokploy/pages/api/deploy/github.ts |
| postgresql/backup | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/backups.ts:35 | entità | packages/server/src/services/backup.ts | packages/server/src/services/backup.ts, apps/schedules/src/utils.ts::initializeJobs |
| postgresql/bitbucket | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/bitbucket.ts:8 | entità | packages/server/src/services/bitbucket.ts | packages/server/src/services/bitbucket.ts, apps/dokploy/server/api/routers/bitbucket.ts |
| postgresql/certificate | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/certificate.ts:10 | entità | packages/server/src/services/certificate.ts | packages/server/src/services/certificate.ts, apps/dokploy/server/api/routers/certificate.ts |
| postgresql/cloud_server | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/cloud-server.ts:19 | entità | packages/server/src/services/cloud-server.ts, apps/dokploy/server/utils/cloud-server-billing.ts | packages/server/src/services/cloud-server.ts |
| postgresql/compose | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/compose.ts:45 | entità | packages/server/src/services/compose.ts | packages/server/src/services/compose.ts, apps/dokploy/pages/api/deploy/compose/[refreshToken].ts |
| postgresql/deployment | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/deployment.ts:27 | entità | packages/server/src/services/deployment.ts | packages/server/src/services/deployment.ts |
| postgresql/destination | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/destination.ts:13 | entità | packages/server/src/services/destination.ts | packages/server/src/services/destination.ts, apps/dokploy/server/api/routers/destination.ts |
| postgresql/domain | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/domain.ts:26 | entità | packages/server/src/services/domain.ts, packages/server/src/services/project-export-import/import.ts | packages/server/src/services/domain.ts, packages/server/src/services/overview.ts |
| postgresql/environment | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/environment.ts:16 | entità | packages/server/src/services/environment.ts, packages/server/src/services/project-export-import/import.ts | packages/server/src/services/environment.ts, apps/dokploy/server/api/routers/environment.ts |
| postgresql/forward_auth_settings | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/forward-auth.ts:9 | entità | packages/server/src/services/proprietary/forward-auth.ts | packages/server/src/services/proprietary/forward-auth.ts, packages/server/src/utils/traefik/forward-auth.ts |
| postgresql/git_provider | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/git-provider.ts:19 | entità | packages/server/src/services/git-provider.ts, packages/server/src/services/bitbucket.ts, packages/server/src/services/gitea.ts | packages/server/src/services/git-provider.ts, apps/dokploy/server/api/routers/git-provider.ts |
| postgresql/gitea | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/gitea.ts:8 | entità | packages/server/src/services/gitea.ts | packages/server/src/services/gitea.ts, apps/dokploy/server/api/routers/gitea.ts |
| postgresql/github | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/github.ts:7 | entità | packages/server/src/services/github.ts, apps/dokploy/pages/api/providers/github/setup.ts | packages/server/src/services/github.ts, apps/dokploy/pages/api/deploy/github.ts, apps/dokploy/server/api/routers/github.ts |
| postgresql/gitlab | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/gitlab.ts:7 | entità | packages/server/src/services/gitlab.ts | packages/server/src/services/gitlab.ts, apps/dokploy/server/api/routers/gitlab.ts |
| postgresql/libsql | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/libsql.ts:48 | entità | packages/server/src/services/libsql.ts | packages/server/src/services/libsql.ts, packages/server/src/utils/databases/rebuild.ts |
| postgresql/mariadb | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/mariadb.ts:50 | entità | packages/server/src/services/mariadb.ts | packages/server/src/services/mariadb.ts, packages/server/src/utils/databases/rebuild.ts |
| postgresql/mongo | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/mongo.ts:50 | entità | packages/server/src/services/mongo.ts | packages/server/src/services/mongo.ts, packages/server/src/utils/databases/rebuild.ts |
| postgresql/mount | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/mount.ts:30 | entità | packages/server/src/services/mount.ts, packages/server/src/services/project-export-import/import.ts | packages/server/src/services/mount.ts, packages/server/src/services/volume-backups.ts |
| postgresql/mysql | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/mysql.ts:50 | entità | packages/server/src/services/mysql.ts | packages/server/src/services/mysql.ts, packages/server/src/utils/databases/rebuild.ts |
| postgresql/network | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/network.ts:18 | entità | packages/server/src/services/network.ts | packages/server/src/services/network.ts, apps/dokploy/server/api/routers/network.ts |
| postgresql/notification | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:30 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, apps/dokploy/server/api/routers/notification.ts |
| postgresql/slack | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:89 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/telegram | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:98 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/discord | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:108 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/email | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:117 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/resend | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:130 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/gotify | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:140 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/ntfy | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:151 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/mattermost | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:162 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/custom | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:172 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/lark | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:181 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/pushover | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:189 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/teams | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/notification.ts:201 | entità | packages/server/src/services/notification.ts | packages/server/src/services/notification.ts, packages/server/src/utils/notifications/server-threshold.ts |
| postgresql/port | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/port.ts:11 | entità | packages/server/src/services/port.ts, packages/server/src/services/project-export-import/import.ts | packages/server/src/services/port.ts |
| postgresql/postgres | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/postgres.ts:50 | entità | packages/server/src/services/postgres.ts | packages/server/src/services/postgres.ts, packages/server/src/utils/databases/rebuild.ts |
| postgresql/preview_deployments | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/preview-deployments.ts:12 | entità | packages/server/src/services/preview-deployment.ts | packages/server/src/services/preview-deployment.ts, packages/server/src/services/overview.ts |
| postgresql/project | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/project.ts:11 | entità | packages/server/src/services/project.ts | packages/server/src/services/project.ts, packages/server/src/services/project-export-import/export.ts |
| postgresql/redirect | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/redirects.ts:8 | entità | packages/server/src/services/redirect.ts, packages/server/src/services/project-export-import/import.ts | packages/server/src/services/redirect.ts |
| postgresql/redis | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/redis.ts:47 | entità | packages/server/src/services/redis.ts | packages/server/src/services/redis.ts, packages/server/src/utils/databases/rebuild.ts |
| postgresql/registry | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/registry.ts:16 | entità | packages/server/src/services/registry.ts | packages/server/src/services/registry.ts, apps/dokploy/server/api/routers/registry.ts |
| postgresql/rollback | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/rollbacks.ts:14 | entità | packages/server/src/services/rollbacks.ts | packages/server/src/services/rollbacks.ts |
| postgresql/sandbox | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/sandbox.ts:53 | entità | packages/server/src/services/sandbox.ts | packages/server/src/services/sandbox.ts |
| postgresql/schedule | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/schedule.ts:21 | entità | packages/server/src/services/schedule.ts | packages/server/src/services/schedule.ts, apps/schedules/src/utils.ts::initializeJobs |
| postgresql/scim_provider | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/scim.ts:6 | entità | apps/dokploy/server/api/routers/proprietary/scim.ts | apps/dokploy/server/api/routers/proprietary/scim.ts |
| postgresql/server | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/server.ts:32 | entità | packages/server/src/services/server.ts, packages/server/src/services/cloud-server.ts | packages/server/src/services/server.ts, apps/schedules/src/utils.ts::initializeJobs |
| postgresql/session | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/session.ts:5 | entità | packages/server/src/lib/auth.ts::createBetterAuth | packages/server/src/lib/auth.ts::validateRequest |
| postgresql/ssh-key | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/ssh-key.ts:13 | entità | packages/server/src/services/ssh-key.ts, apps/dokploy/server/utils/connect-server.ts | packages/server/src/services/ssh-key.ts, apps/dokploy/server/api/routers/ssh-key.ts, apps/dokploy/server/utils/connect-server.ts |
| postgresql/sso_provider | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/sso.ts:7 | entità | apps/dokploy/server/api/routers/proprietary/sso.ts | apps/dokploy/server/api/routers/proprietary/sso.ts, packages/server/src/lib/auth.ts |
| postgresql/telemetryProvider | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/telemetry-provider.ts:20 | entità | packages/server/src/services/logs-and-metrics/service.ts | packages/server/src/services/logs-and-metrics/service.ts |
| postgresql/user | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/user.ts:32 | entità | packages/server/src/lib/auth.ts::createBetterAuth, apps/dokploy/reset-2fa.ts | packages/server/src/services/user.ts, packages/server/src/lib/auth.ts::validateRequest |
| postgresql/volume_backup | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/volume-backups.ts:23 | entità | packages/server/src/services/volume-backups.ts | packages/server/src/services/volume-backups.ts, apps/schedules/src/utils.ts::initializeJobs |
| postgresql/webServerSettings | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/web-server-settings.ts:17 | entità | packages/server/src/services/web-server-settings.ts | packages/server/src/services/web-server-settings.ts, packages/server/src/lib/auth.ts |
| postgresql/organization_role | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:80 | entità | apps/dokploy/server/api/routers/proprietary/custom-role.ts | apps/dokploy/server/api/routers/proprietary/custom-role.ts, packages/server/src/services/permission.ts |
| postgresql/passkey | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/account.ts:234 | entità | packages/server/src/lib/auth.ts::createBetterAuth | packages/server/src/lib/auth.ts::createBetterAuth, packages/server/src/services/user.ts, apps/dokploy/server/api/routers/sensitive-action.ts |
| postgresql/audit_log | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/audit-log.ts:7 | entità | packages/server/src/services/proprietary/audit-log.ts, packages/server/src/services/account-deletion.ts | packages/server/src/services/proprietary/audit-log.ts |
| postgresql/dns_provider | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/dns-provider.ts:66 | entità | packages/server/src/services/dns-provider.ts | packages/server/src/services/dns-provider.ts |
| postgresql/patch | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/patch.ts:11 | entità | packages/server/src/services/patch.ts | packages/server/src/services/patch.ts, packages/server/src/utils/docker/domain.ts |
| postgresql/security | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/security.ts:8 | entità | packages/server/src/services/security.ts, packages/server/src/services/project-export-import/import.ts | packages/server/src/services/security.ts |
| postgresql/tag | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/tag.ts:9 | entità | apps/dokploy/server/api/routers/tag.ts, packages/server/src/services/project-export-import/import.ts | apps/dokploy/server/api/routers/tag.ts |
| postgresql/project_tag | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/tag.ts:35 | entità | apps/dokploy/server/api/routers/tag.ts, packages/server/src/services/project-export-import/import.ts | packages/server/src/services/project-export-import/queries.ts |
| postgresql/vault_provider | PostgreSQL table (Drizzle ORM) | packages/server/src/db/schema/vault-provider.ts:113 | entità | packages/server/src/services/vault-provider.ts | packages/server/src/services/vault-provider.ts, packages/server/src/utils/vault/index.ts |
| sqlite/server_metrics | SQLite table in monitoring.db | apps/monitoring/database/db.go:21 | entità | apps/monitoring/database/server.go:36, apps/monitoring/database/cleanup.go:22 | apps/monitoring/main.go:70, apps/monitoring/main.go:84 |
| sqlite/container_metrics | SQLite table in monitoring.db | apps/monitoring/database/containers.go:11 | entità | apps/monitoring/containers/monitor.go:144, apps/monitoring/database/cleanup.go:16 | apps/monitoring/main.go:119, apps/monitoring/main.go:125 |
| redis/backupQueue | BullMQ repeatable job queue in Redis | apps/schedules/src/queue.ts:5 | coda | apps/schedules/src/queue.ts::scheduleJob, apps/schedules/src/queue.ts::removeJob, apps/schedules/src/queue.ts::cleanQueue | apps/schedules/src/workers.ts::firstWorker, apps/schedules/src/workers.ts::secondWorker, apps/schedules/src/workers.ts::thirdWorker |
| memory/dokploy-deployment-queue | In-memory per-server FIFO deployment queue (self-hosted) | apps/dokploy/server/queues/queueSetup.ts:44 | coda | apps/dokploy/server/api/routers/application.ts:254, apps/dokploy/pages/api/deploy/github.ts:170 | apps/dokploy/server/queues/deployments-queue.ts::processDeploymentJob |
| cookies/better-auth.session | Better Auth HTTP-only session cookie | packages/server/src/lib/auth.ts:268 | entità | apps/dokploy/pages/api/auth/[...all].ts::authHandler | packages/server/src/lib/auth.ts::validateRequest |
| files/dokploy-runtime-dir | Runtime state tree (/etc/dokploy in production, .docker in dev): Traefik YAML, acme.json, SSH keys, deployment logs, repos, Vector configs | packages/server/src/constants/index.ts:127 | filesystem | packages/server/src/setup/traefik-setup.ts::createDefaultTraefikConfig, packages/server/src/setup/vector-setup.ts::reconcileVectorAgent, packages/server/src/services/domain.ts | apps/dokploy/server/wss/listen-deployment.ts::setupDeploymentLogsWebSocketServer |
| files/monitoring.db | SQLite database file ./monitoring.db on managed host | apps/monitoring/database/db.go:14 | filesystem | apps/monitoring/database/db.go::InitDB | apps/monitoring/database/db.go::InitDB |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| packages/server/src/db/constants.ts:4, apps/dokploy/.env.example:1 | DATABASE_URL | packages/server/src/db/constants.ts:20 |
| packages/server/src/db/constants.ts:5 | POSTGRES_PASSWORD_FILE | packages/server/src/db/constants.ts:23 |
| packages/server/src/lib/auth-secret.ts:5 | BETTER_AUTH_SECRET | packages/server/src/lib/auth-secret.ts:8 |
| packages/server/src/lib/auth.ts:93 | BETTER_AUTH_URL | packages/server/src/lib/auth.ts:93 |
| packages/server/src/lib/encryption-secret.ts:3 | ENCRYPTION_KEY | packages/server/src/lib/encryption-secret.ts:6 |
| packages/server/src/constants/index.ts:5 | IS_CLOUD | apps/dokploy/server/server.ts:38, packages/server/src/lib/auth.ts:164 |
| apps/dokploy/.env.example:2, Dockerfile.monitoring:38 | PORT | apps/dokploy/server/server.ts:32, apps/api/src/index.ts:234, apps/schedules/src/index.ts:133 |
| apps/dokploy/server/server.ts:33 | HOST | apps/dokploy/server/server.ts:33 |
| apps/schedules/src/queue.ts:7 | REDIS_URL | apps/schedules/src/queue.ts:7, apps/schedules/src/workers.ts:15 |
| apps/api/src/index.ts:86, apps/schedules/src/index.ts:19 | API_KEY | apps/api/src/index.ts:93, apps/schedules/src/index.ts:26, apps/dokploy/server/utils/deploy.ts:15, apps/dokploy/server/utils/backup.ts:34 |
| apps/dokploy/server/utils/deploy.ts:11 | SERVER_URL | apps/dokploy/server/utils/deploy.ts:11, apps/dokploy/server/utils/deploy.ts:33, apps/dokploy/server/utils/deploy.ts:70 |
| apps/dokploy/server/utils/backup.ts:30 | JOBS_URL | apps/dokploy/server/utils/backup.ts:30 |
| apps/api/.env.example:5 | INNGEST_BASE_URL | apps/api/src/service.ts:3 |
| apps/api/.env.example:7 | INNGEST_SIGNING_KEY | apps/api/src/service.ts:4 |
| apps/monitoring/config/metrics.go:40 | METRICS_CONFIG | apps/monitoring/config/metrics.go:40, apps/monitoring/main.go:27 |
| apps/dokploy/pages/api/stripe/webhook.ts:54 | STRIPE_SECRET_KEY | apps/dokploy/pages/api/stripe/webhook.ts:54, apps/dokploy/server/api/routers/stripe.ts:48 |
| apps/dokploy/pages/api/stripe/webhook.ts:20 | STRIPE_WEBHOOK_SECRET | apps/dokploy/pages/api/stripe/webhook.ts:20 |
| apps/dokploy/.env.example:6 | DIGITALOCEAN_TOKEN | packages/server/src/utils/digitalocean.ts:70 |
| packages/server/src/verification/send-verification-email.tsx:22 | SMTP_SERVER | packages/server/src/verification/send-verification-email.tsx:22 |
| packages/server/src/setup/traefik-setup.ts:27 | TRAEFIK_PORT | packages/server/src/setup/traefik-setup.ts:27 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | configured_in | needs | before | note | in_daodan | interactive | env | targets | also_in | shell | port | port_in | surface | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | dokploy |  |  | . | pnpm, test | ci | dichiarato | .github/workflows/pull-request.yml:53 | pnpm ${{ matrix.job }} | Runs the Vitest unit and mock test suite (221 *.test.ts files; 1 *.test.tsx file is outside the .test.ts include glob) in GitHub Actions PR CI. | vitest | unit | apps/dokploy/__test__/vitest.config.ts:9 | `{"tools": [{"name": "pnpm", "at": ".github/workflows/pull-request.yml:20"}, {"name": "node", "at": ".github/workflows/pull-request.yml:23"}]}` | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pull-request.yml:51"}, {"root": ".", "argv": ["pnpm", "server:build"], "declared_in": ".github/workflows/pull-request.yml:52"}]` | Workspace root package.json shares name "dokploy" with apps/dokploy/package.json; CI runs pnpm test with matrix.job=test. | not measured |  |  |  |  |  |  |  |  |  |
| tests | dokploy |  |  | . | pnpm, test:real | ci | dichiarato | .github/workflows/pull-request.yml:53 | pnpm ${{ matrix.job }} | Runs the 6 Docker-backed real integration tests (*.real.test.ts) in GitHub Actions PR CI. | vitest | integration | apps/dokploy/__test__/vitest.config.ts:7 | `{"services": [{"name": "Docker Swarm", "at": ".github/workflows/pull-request.yml:47"}], "tools": [{"name": "pnpm", "at": ".github/workflows/pull-request.yml:20"}, {"name": "node", "at": ".github/workflows/pull-request.yml:23"}, {"name": "nixpacks", "at": ".github/workflows/pull-request.yml:29"}, {"name": "railpack", "at": ".github/workflows/pull-request.yml:36"}, {"name": "docker", "at": ".github/workflows/pull-request.yml:47"}]}` | `[{"root": ".", "argv": ["docker", "swarm", "init"], "declared_in": ".github/workflows/pull-request.yml:47"}, {"root": ".", "argv": ["docker", "network", "create", "--driver", "overlay", "dokploy-network"], "declared_in": ".github/workflows/pull-request.yml:48"}, {"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pull-request.yml:51"}, {"root": ".", "argv": ["pnpm", "server:build"], "declared_in": ".github/workflows/pull-request.yml:52"}]` |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | dokploy |  |  | . | pnpm, --filter=dokploy, run, test | project | dichiarato | package.json:13 | "test": "pnpm --filter=dokploy run test" | Root wrapper delegating unit tests to apps/dokploy. | vitest | unit | apps/dokploy/__test__/vitest.config.ts:9 | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/workflows/pull-request.yml:51"}]}` |  | Enters Vitest watch mode locally outside CI because apps/dokploy's test script omits `run`. | not measured | yes |  |  |  |  |  |  |  |  |
| tests | dokploy |  |  | . | pnpm, --filter=dokploy, run, test:real | project | dichiarato | package.json:14 | "test:real": "pnpm --filter=dokploy run test:real" | Root wrapper delegating Docker-backed real integration tests to apps/dokploy. | vitest | integration | apps/dokploy/__test__/vitest.config.ts:7 | `{"services": [{"name": "Docker Swarm", "at": ".github/workflows/pull-request.yml:47"}], "commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/workflows/pull-request.yml:51"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | dokploy |  |  | apps/dokploy | vitest, --config, __test__/vitest.config.ts | project | dichiarato | apps/dokploy/package.json:40 | vitest --config __test__/vitest.config.ts | Runs the 221 Vitest unit and mock *.test.ts files in apps/dokploy (also covering @dokploy/server via Vite alias; 1 *.test.tsx file is outside the .test.ts glob). | vitest | unit | apps/dokploy/__test__/vitest.config.ts:9 |  |  | Without CI=true or `vitest run`, Vitest starts in watch mode. | not measured | yes |  |  |  |  |  |  |  |  |
| tests | dokploy |  |  | apps/dokploy | vitest, run, --config, __test__/vitest.config.ts | project | dichiarato | apps/dokploy/package.json:41 | VITEST_REAL=true vitest run --config __test__/vitest.config.ts | Runs the 6 real Docker/git/builder integration tests (*.real.test.ts) once and exits. | vitest | integration | apps/dokploy/__test__/vitest.config.ts:7 | `{"services": [{"name": "Docker Swarm", "at": ".github/workflows/pull-request.yml:47"}], "env": [{"name": "VITEST_REAL", "at": "apps/dokploy/__test__/vitest.config.ts:7"}], "tools": [{"name": "docker", "at": ".github/workflows/pull-request.yml:47"}, {"name": "nixpacks", "at": ".github/workflows/pull-request.yml:29"}, {"name": "railpack", "at": ".github/workflows/pull-request.yml:36"}]}` |  |  | not measured |  | `{"VITEST_REAL": "true"}` |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/pull-request.yml:51 | pnpm install --frozen-lockfile | Installs all pnpm workspace dependencies cleanly in CI. |  |  |  | `{"files": [{"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml"}], "tools": [{"name": "pnpm", "at": ".github/workflows/pull-request.yml:20"}, {"name": "node", "at": ".github/workflows/pull-request.yml:23"}]}` |  |  | not measured |  |  | dokploy, @dokploy/api, @dokploy/schedules, @dokploy/server | .github/workflows/dokploy.yml:215, .github/workflows/sync-openapi-docs.yml:34 |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, install, --frozen-lockfile | project | dichiarato | Dockerfile:15 | pnpm install --frozen-lockfile | Installs all workspace dependencies during the self-hosted Docker build. |  |  |  | `{"files": [{"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml"}], "tools": [{"name": "pnpm", "at": "Dockerfile:6"}, {"name": "node", "at": "Dockerfile:2"}, {"name": "python3", "at": "Dockerfile:12"}, {"name": "make", "at": "Dockerfile:12"}, {"name": "g++", "at": "Dockerfile:12"}]}` |  |  | not measured |  |  | dokploy, @dokploy/api, @dokploy/schedules, @dokploy/server |  |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, --filter=@dokploy/server, --filter=./apps/dokploy, install, --frozen-lockfile | project | dichiarato | Dockerfile.cloud:15 | pnpm --filter=@dokploy/server --filter=./apps/dokploy install --frozen-lockfile | Installs dependencies scoped to @dokploy/server and apps/dokploy for the cloud Docker image. |  |  |  | `{"files": [{"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml"}], "tools": [{"name": "pnpm", "at": "Dockerfile.cloud:6"}]}` |  |  | not measured |  |  | @dokploy/server, dokploy |  |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, --filter=@dokploy/server, --filter=./apps/schedules, install, --frozen-lockfile | project | dichiarato | Dockerfile.schedule:15 | pnpm --filter=@dokploy/server --filter=./apps/schedules install --frozen-lockfile | Installs dependencies scoped to @dokploy/server and apps/schedules for the schedules Docker image. |  |  |  | `{"files": [{"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml"}], "tools": [{"name": "pnpm", "at": "Dockerfile.schedule:6"}]}` |  |  | not measured |  |  | @dokploy/server, @dokploy/schedules |  |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, --filter=@dokploy/server, --filter=./apps/api, install, --frozen-lockfile | project | dichiarato | Dockerfile.server:15 | pnpm --filter=@dokploy/server --filter=./apps/api install --frozen-lockfile | Installs dependencies scoped to @dokploy/server and apps/api for the deployment API Docker image. |  |  |  | `{"files": [{"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml"}], "tools": [{"name": "pnpm", "at": "Dockerfile.server:6"}]}` |  |  | not measured |  |  | @dokploy/server, @dokploy/api |  |  |  |  |  |  |
| prepares | dokploy |  | scripts/install-worktree-deps.sh | . | pnpm, install, --prefer-offline | project | dichiarato | scripts/install-worktree-deps.sh:17 | pnpm install --prefer-offline | Links workspace node_modules offline when creating a git worktree. |  |  |  |  |  |  | not measured |  |  | dokploy, @dokploy/api, @dokploy/schedules, @dokploy/server | scripts/spawn-agent-worktree.sh:34 |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, --filter=dokploy, run, setup | project | dichiarato | package.json:9 | "dokploy:setup": "pnpm --filter=dokploy run setup" | Root wrapper that bootstraps local Docker Swarm, Traefik, PostgreSQL, and runs Drizzle migrations. |  |  |  | `{"services": [{"name": "Docker", "at": "apps/dokploy/setup.ts:19"}], "commands": [{"name": "pnpm install --frozen-lockfile", "at": "Dockerfile:15"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, --filter=server, run, switch:dev | project | dichiarato | package.json:15 | "server:script": "pnpm --filter=server run switch:dev" | Root wrapper intended to switch @dokploy/server exports back to TypeScript source paths for local development. |  |  |  |  |  | Uses --filter=server whereas packages/server/package.json declares name "@dokploy/server". | not measured |  |  | @dokploy/server |  |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, --filter=dokploy, run, generate:openapi | project | dichiarato | package.json:24 | "generate:openapi": "pnpm --filter=dokploy run generate:openapi" | Root wrapper generating openapi.json from the tRPC router. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | . | pnpm, generate:openapi | ci | dichiarato | .github/workflows/sync-openapi-docs.yml:38 | pnpm generate:openapi | Generates root openapi.json in CI before syncing to website, MCP, CLI, and SDK repositories. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/sync-openapi-docs.yml:34"}]` |  | not measured |  |  |  | .github/workflows/dokploy.yml:216 |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | tsx, -r, dotenv/config, setup.ts, &&, sleep, 5, &&, pnpm, run, migration:run | project | dichiarato | apps/dokploy/package.json:12 | "setup": "tsx -r dotenv/config setup.ts && sleep 5 && pnpm run migration:run" | Initializes local runtime folders, Docker Swarm, dokploy-network, Traefik, and Postgres 16, then runs Drizzle migrations. |  |  |  | `{"services": [{"name": "Docker", "at": "apps/dokploy/setup.ts:19"}], "env": [{"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` |  |  | not measured |  |  |  |  | yes |  |  |  |  |
| prepares | dokploy |  | apps/dokploy/package.json | apps/dokploy | tsx, -r, dotenv/config, setup.ts | project | dichiarato | apps/dokploy/package.json:12 | tsx -r dotenv/config setup.ts | Creates Traefik configs, initializes Docker Swarm and dokploy-network, and starts standalone Traefik and Postgres containers. |  |  |  | `{"services": [{"name": "Docker", "at": "apps/dokploy/setup.ts:19"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | tsx, -r, dotenv/config, migration.ts | project | dichiarato | apps/dokploy/package.json:22 | "migration:run": "tsx -r dotenv/config migration.ts" | Applies Drizzle SQL migrations from apps/dokploy/drizzle against PostgreSQL in development. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/migration.ts:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  | apps/dokploy/package.json | apps/dokploy | node, -r, dotenv/config, dist/migration.mjs | project | dichiarato | apps/dokploy/package.json:9 | node -r dotenv/config dist/migration.mjs | Applies compiled Drizzle SQL migrations before starting the production server. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/migration.ts:6"}], "commands": [{"name": "tsx esbuild.config.ts", "at": "apps/dokploy/package.json:10"}]}` |  |  | not measured |  |  |  | Dockerfile:76 |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | node, -r, dotenv/config, dist/wait-for-postgres.mjs | project | dichiarato | apps/dokploy/package.json:13 | "wait-for-postgres": "node -r dotenv/config dist/wait-for-postgres.mjs" | Polls the PostgreSQL TCP port until reachable before running migrations in production. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/wait-for-postgres.ts:20"}], "commands": [{"name": "tsx esbuild.config.ts", "at": "apps/dokploy/package.json:10"}]}` |  |  | not measured |  |  |  | Dockerfile:76 |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | tsx, -r, dotenv/config, wait-for-postgres.ts | project | dichiarato | apps/dokploy/package.json:14 | "wait-for-postgres-dev": "tsx -r dotenv/config wait-for-postgres.ts" | Polls the PostgreSQL TCP port until reachable during development. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/wait-for-postgres.ts:20"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | drizzle-kit, generate, --config, ./server/db/drizzle.config.ts | project | dichiarato | apps/dokploy/package.json:21 | "migration:generate": "drizzle-kit generate --config ./server/db/drizzle.config.ts" | Generates new Drizzle SQL migration files from the PostgreSQL schema. |  |  | apps/dokploy/server/db/drizzle.config.ts:4 |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | drizzle-kit, up, --config, ./server/db/drizzle.config.ts | project | dichiarato | apps/dokploy/package.json:24 | "migration:up": "drizzle-kit up --config ./server/db/drizzle.config.ts" | Upgrades Drizzle snapshot metadata format. |  |  | apps/dokploy/server/db/drizzle.config.ts:4 |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | drizzle-kit, drop, --config, ./server/db/drizzle.config.ts | project | dichiarato | apps/dokploy/package.json:25 | "migration:drop": "drizzle-kit drop --config ./server/db/drizzle.config.ts" | Drops the latest generated Drizzle migration entry. |  |  | apps/dokploy/server/db/drizzle.config.ts:4 |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | drizzle-kit, push, --config, ./server/db/drizzle.config.ts | project | dichiarato | apps/dokploy/package.json:26 | "db:push": "drizzle-kit push --config ./server/db/drizzle.config.ts" | Pushes Drizzle schema changes directly to PostgreSQL without generating migration files. |  |  | apps/dokploy/server/db/drizzle.config.ts:4 | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/server/db/drizzle.config.ts:5"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | tsx, -r, dotenv/config, ./server/db/reset.ts | project | dichiarato | apps/dokploy/package.json:27 | "db:truncate": "tsx -r dotenv/config ./server/db/reset.ts" | Drops and recreates the public and drizzle PostgreSQL schemas to reset local state. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/server/db/reset.ts:7"}]}` |  |  | not measured |  |  |  | apps/dokploy/package.json:34 |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | tsx, -r, dotenv/config, scripts/generate-openapi.ts | project | dichiarato | apps/dokploy/package.json:42 | "generate:openapi": "tsx -r dotenv/config scripts/generate-openapi.ts" | Generates openapi.json from the tRPC OpenAPI router metadata. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | tsx, -r, dotenv/config, ./server/db/seed.ts | project | dichiarato | apps/dokploy/package.json:33 | "db:seed": "tsx -r dotenv/config ./server/db/seed.ts" | Declared database seed script (broken: ./server/db/seed.ts does not exist in this commit). |  |  |  |  |  | See not_established gap. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | dokploy |  |  | apps/dokploy | tsx, -r, dotenv/config, migrate.ts | project | dichiarato | apps/dokploy/package.json:23 | "manual-migration:run": "tsx -r dotenv/config migrate.ts" | Declared manual migration script (broken: migrate.ts does not exist in this commit). |  |  |  |  |  | See not_established gap. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | @dokploy/server |  |  | packages/server | node, scripts/switchToSrc.js | project | dichiarato | packages/server/package.json:24 | "switch:dev": "node scripts/switchToSrc.js" | Rewrites packages/server/package.json exports to point at ./src/*.ts for local development. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | @dokploy/server |  |  | packages/server | node, scripts/switchToDist.js | project | dichiarato | packages/server/package.json:25 | "switch:prod": "node scripts/switchToDist.js" | Rewrites packages/server/package.json exports to point at compiled ./dist/*.js before production builds. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | @dokploy/server |  |  | packages/server | npx, tsx, src/db/schema/dbml.ts | project | dichiarato | packages/server/package.json:29 | "dbml:generate": "npx tsx src/db/schema/dbml.ts" | Regenerates packages/server/src/db/schema/schema.dbml from the Drizzle schema. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | @dokploy/server |  |  | packages/server | pnpm, dlx, @better-auth/cli, generate, --output, auth-schema2.ts, --config, src/lib/auth-cli.ts | project | dichiarato | packages/server/package.json:30 | "generate:drizzle": | Regenerates the Better Auth Drizzle schema file (auth-schema2.ts). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | @dokploy/server |  |  | packages/server | pnpm, dlx, openapi-typescript@7.13.0, https://api-engineering.nyc3.cdn.digitaloceanspaces.com/spec-ci/DigitalOcean-public.v2.yaml, -o, src/utils/digitalocean-api.ts, --default-non-nullable=false | project | dichiarato | packages/server/package.json:31 | "generate:digitalocean": | Regenerates typed DigitalOcean v2 API definitions from DigitalOcean's OpenAPI spec. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | github.com/mauriciogm/dokploy/apps/monitoring |  |  | apps/monitoring | go, mod, download | project | dichiarato | Dockerfile.monitoring:18 | RUN go mod download | Downloads Go module dependencies for the monitoring agent. |  |  |  | `{"files": [{"name": "apps/monitoring/go.mod", "at": "apps/monitoring/go.mod"}], "tools": [{"name": "go", "at": "Dockerfile.monitoring:3"}]}` |  |  | not measured |  |  |  | apps/monitoring/README.md:43 |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, -r, run, build | project | dichiarato | package.json:20 | "build": "pnpm -r run build" | Builds all pnpm workspace packages recursively. |  |  |  | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/workflows/pull-request.yml:51"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, build | ci | dichiarato | .github/workflows/pull-request.yml:53 | pnpm ${{ matrix.job }} | Runs the full workspace build job in GitHub Actions PR CI. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pull-request.yml:51"}, {"root": ".", "argv": ["pnpm", "server:build"], "declared_in": ".github/workflows/pull-request.yml:52"}]` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, server:build | ci | dichiarato | .github/workflows/pull-request.yml:52 | pnpm server:build | Builds @dokploy/server ahead of matrix jobs in PR CI. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pull-request.yml:51"}]` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, --filter=dokploy, run, build | project | dichiarato | package.json:11 | "dokploy:build": "pnpm --filter=dokploy run build" | Root wrapper building the web application and its custom server. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, --filter=server, run, dev | project | dichiarato | package.json:16 | "server:dev": "pnpm --filter=server run dev" | Root wrapper running @dokploy/server esbuild + declaration build script (named dev in packages/server/package.json). |  |  |  |  |  | Uses --filter=server whereas packages/server/package.json declares name "@dokploy/server". | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, --filter=server, run, build | project | dichiarato | package.json:17 | "server:build": "pnpm --filter=server run build" | Root wrapper building packages/server. |  |  |  |  |  | Uses --filter=server whereas packages/server/package.json declares name "@dokploy/server". | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, --filter=@dokploy/server, build | project | dichiarato | Dockerfile:20 | RUN pnpm --filter=@dokploy/server build | Builds @dokploy/server inside the multi-stage Dockerfiles. |  |  |  |  |  |  | not measured |  |  |  | Dockerfile.cloud:29, Dockerfile.schedule:20, Dockerfile.server:20 |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, --filter=./apps/dokploy, run, build | project | dichiarato | Dockerfile:21 | RUN pnpm --filter=./apps/dokploy run build | Builds apps/dokploy inside Dockerfile and Dockerfile.cloud. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "--filter=@dokploy/server", "build"], "declared_in": "Dockerfile:20"}]` |  | not measured |  |  |  | Dockerfile.cloud:30 |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, --filter=./apps/api, run, build | project | dichiarato | Dockerfile.server:21 | RUN pnpm --filter=./apps/api run build | Builds apps/api inside Dockerfile.server. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "--filter=@dokploy/server", "build"], "declared_in": "Dockerfile.server:20"}]` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | . | pnpm, --filter=./apps/schedules, run, build | project | dichiarato | Dockerfile.schedule:21 | RUN pnpm --filter=./apps/schedules run build | Builds apps/schedules inside Dockerfile.schedule. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "--filter=@dokploy/server", "build"], "declared_in": "Dockerfile.schedule:20"}]` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | . | ./apps/dokploy/docker/build.sh, canary | project | dichiarato | package.json:18 | "docker:build:canary": "./apps/dokploy/docker/build.sh canary" | Builds the multi-arch canary Docker image for Dokploy. |  |  |  | `{"tools": [{"name": "docker", "at": "apps/dokploy/docker/build.sh:15"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | apps/dokploy | npm, run, build-server, &&, npm, run, build-next | project | dichiarato | apps/dokploy/package.json:8 | "build": "npm run build-server && npm run build-next" | Bundles the custom Node server and CLI scripts with esbuild, then builds the Next.js application. |  |  |  |  | `[{"root": "packages/server", "argv": ["npm", "run", "switch:prod", "&&", "rimraf", "dist", "&&", "tsc", "--project", "tsconfig.server.json", "&&", "tsc-alias", "-p", "tsconfig.server.json"], "declared_in": "packages/server/package.json:22"}]` |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | dokploy |  |  | apps/dokploy | tsx, esbuild.config.ts | project | dichiarato | apps/dokploy/package.json:10 | "build-server": "tsx esbuild.config.ts" | Bundles server.ts, migration.ts, wait-for-postgres.ts, and admin CLI scripts into dist/*.mjs. |  |  | apps/dokploy/esbuild.config.ts:22 |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | apps/dokploy | next, build, --webpack | project | dichiarato | apps/dokploy/package.json:11 | "build-next": "next build --webpack" | Compiles the Next.js pages, API routes, and client assets into .next using webpack. |  |  | apps/dokploy/next.config.mjs:7 |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | apps/dokploy | ./docker/build.sh | project | dichiarato | apps/dokploy/package.json:35 | "docker:build": "./docker/build.sh" | Builds multi-arch dokploy/dokploy Docker images via docker buildx. |  |  |  | `{"tools": [{"name": "docker", "at": "apps/dokploy/docker/build.sh:15"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | dokploy |  |  | apps/dokploy | ./docker/build.sh, canary | project | dichiarato | apps/dokploy/package.json:37 | "docker:build:canary": "./docker/build.sh canary" | Builds multi-arch dokploy/dokploy canary Docker images via docker buildx. |  |  |  | `{"tools": [{"name": "docker", "at": "apps/dokploy/docker/build.sh:15"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | @dokploy/api |  |  | apps/api | rimraf, dist, &&, tsc, --project, tsconfig.json | project | dichiarato | apps/api/package.json:8 | "build": "rimraf dist && tsc --project tsconfig.json" | Compiles the Hono + Inngest deployment API into apps/api/dist. |  |  | apps/api/tsconfig.json:1 |  | `[{"root": "packages/server", "argv": ["npm", "run", "switch:prod", "&&", "rimraf", "dist", "&&", "tsc", "--project", "tsconfig.server.json", "&&", "tsc-alias", "-p", "tsconfig.server.json"], "declared_in": "packages/server/package.json:22"}]` |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | @dokploy/schedules |  |  | apps/schedules | rimraf, dist, &&, tsc, --project, tsconfig.build.json | project | dichiarato | apps/schedules/package.json:6 | "build": "rimraf dist && tsc --project tsconfig.build.json" | Compiles the Hono + BullMQ schedules service into apps/schedules/dist. |  |  | apps/schedules/tsconfig.build.json:1 |  | `[{"root": "packages/server", "argv": ["npm", "run", "switch:prod", "&&", "rimraf", "dist", "&&", "tsc", "--project", "tsconfig.server.json", "&&", "tsc-alias", "-p", "tsconfig.server.json"], "declared_in": "packages/server/package.json:22"}]` |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | @dokploy/server |  |  | packages/server | npm, run, switch:prod, &&, rimraf, dist, &&, tsc, --project, tsconfig.server.json, &&, tsc-alias, -p, tsconfig.server.json | project | dichiarato | packages/server/package.json:22 | "build": "npm run switch:prod && rimraf dist && tsc --project tsconfig.server.json && tsc-alias -p tsconfig.server.json" | Switches exports to dist, compiles @dokploy/server with tsc, and resolves path aliases. |  |  | packages/server/tsconfig.server.json:1 |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | @dokploy/server |  |  | packages/server | rimraf, dist, &&, pnpm, esbuild, &&, tsc, --emitDeclarationOnly, --outDir, dist, -p, tsconfig.server.json | project | dichiarato | packages/server/package.json:26 | "dev": "rimraf dist && pnpm esbuild && tsc --emitDeclarationOnly --outDir dist -p tsconfig.server.json" | Compiles @dokploy/server into dist using esbuild plus TypeScript declarations (named dev in package.json). |  |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | @dokploy/server |  |  | packages/server | tsx, ./esbuild.config.ts, &&, tsc, --project, tsconfig.server.json, --emitDeclarationOnly | project | dichiarato | packages/server/package.json:27 | "esbuild": "tsx ./esbuild.config.ts && tsc --project tsconfig.server.json --emitDeclarationOnly " | Bundles @dokploy/server modules with esbuild and emits .d.ts files. |  |  | packages/server/esbuild.config.ts:9 |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | emails |  |  | packages/server/src/emails | email, build | project | dichiarato | packages/server/src/emails/package.json:7 | "build": "email build" | Builds the standalone React Email template preview app. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | emails |  |  | packages/server/src/emails | email, export | project | dichiarato | packages/server/src/emails/package.json:9 | "export": "email export" | Exports React Email templates to static HTML files. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | github.com/mauriciogm/dokploy/apps/monitoring |  |  | apps/monitoring | go, build, -o, main, main.go | project | dichiarato | Dockerfile.monitoring:21 | RUN CGO_ENABLED=1 GOOS=linux go build -o main main.go | Compiles the Go monitoring agent binary with CGO enabled for SQLite. |  |  |  | `{"tools": [{"name": "go", "at": "Dockerfile.monitoring:3"}, {"name": "gcc", "at": "Dockerfile.monitoring:6"}, {"name": "sqlite-dev", "at": "Dockerfile.monitoring:6"}]}` | `[{"root": "apps/monitoring", "argv": ["go", "mod", "download"], "declared_in": "Dockerfile.monitoring:18"}]` |  | not measured |  | `{"CGO_ENABLED": "1", "GOOS": "linux"}` |  |  |  |  |  |  |  |
| starts | dokploy | Web application |  | . | pnpm, --filter=dokploy, run, dev | project | dichiarato | package.json:10 | "dokploy:dev": "pnpm --filter=dokploy run dev" | Root wrapper starting the Dokploy Next.js and custom HTTP/WebSocket development server. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/server/src/db/index.ts:20"}, {"name": "Docker", "at": "packages/server/src/constants/index.ts:88"}], "env": [{"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:15"}, {"root": ".", "argv": ["pnpm", "--filter=dokploy", "run", "setup"], "declared_in": "package.json:9"}, {"root": "packages/server", "argv": ["node", "scripts/switchToSrc.js"], "declared_in": "packages/server/package.json:24"}]` |  | not measured |  |  |  | scripts/spawn-agent-worktree.sh:41 |  | 3000 | apps/dokploy/server/server.ts:32 | web |  |
| starts | dokploy | Web application |  | . | pnpm, --filter=dokploy, run, start | project | dichiarato | package.json:12 | "dokploy:start": "pnpm --filter=dokploy run start" | Root wrapper running migrations and starting the built Dokploy production server. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/server/src/db/index.ts:20"}], "env": [{"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` | `[{"root": ".", "argv": ["pnpm", "--filter=dokploy", "run", "build"], "declared_in": "package.json:11"}]` |  | not measured |  |  |  |  |  | 3000 | apps/dokploy/server/server.ts:32 | web |  |
| starts | dokploy | Web application |  | apps/dokploy | tsx, -r, dotenv/config, ./server/server.ts, --project, tsconfig.server.json | project | dichiarato | apps/dokploy/package.json:19 | "dev": "tsx -r dotenv/config ./server/server.ts  --project tsconfig.server.json " | Starts the Dokploy custom HTTP/WebSocket + Next.js development server on port 3000. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/server/src/db/index.ts:20"}, {"name": "Docker", "at": "packages/server/src/constants/index.ts:88"}], "env": [{"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}, {"name": "PORT", "at": "apps/dokploy/server/server.ts:32"}]}` |  |  | not measured |  |  |  |  |  | 3000 | apps/dokploy/server/server.ts:32 | web |  |
| starts | dokploy | Web application |  | apps/dokploy | node, -r, dotenv/config, dist/migration.mjs, &&, node, -r, dotenv/config, dist/server.mjs | project | dichiarato | apps/dokploy/package.json:9 | "start": "node -r dotenv/config dist/migration.mjs && node -r dotenv/config dist/server.mjs" | Runs compiled Drizzle migrations and starts the bundled Dokploy production server on port 3000. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/migration.ts:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` | `[{"root": "apps/dokploy", "argv": ["npm", "run", "build-server", "&&", "npm", "run", "build-next"], "declared_in": "apps/dokploy/package.json:8"}]` |  | not measured |  |  |  |  | yes | 3000 | Dockerfile.cloud:62 | web |  |
| starts | dokploy | Web application |  | apps/dokploy | pnpm, start | project | dichiarato | Dockerfile.cloud:63 | CMD [ "pnpm", "start" ] | Cloud container entrypoint invoking pnpm start (migrations + bundled Dokploy server) on port 3000. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/migration.ts:6"}], "env": [{"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` |  |  | not measured |  |  |  |  |  | 3000 | Dockerfile.cloud:62 | web |  |
| starts | dokploy | Web application |  | apps/dokploy | sh, -c, node -r dotenv/config dist/wait-for-postgres.mjs && node -r dotenv/config dist/migration.mjs && exec node -r dotenv/config dist/server.mjs | project | dichiarato | Dockerfile:76 | dist/wait-for-postgres.mjs && node -r dotenv/config dist/migration.mjs && exec node -r dotenv/config dist/server.mjs | Self-hosted container entrypoint: waits for PostgreSQL, runs migrations, and execs the Dokploy server under tini. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/wait-for-postgres.ts:20"}, {"name": "Docker", "at": "packages/server/src/constants/index.ts:88"}], "env": [{"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` |  |  | not measured |  |  |  |  | yes | 3000 | Dockerfile:67 | web |  |
| starts | dokploy |  |  | apps/dokploy | drizzle-kit, studio, --config, ./server/db/drizzle.config.ts | project | dichiarato | apps/dokploy/package.json:20 | "studio": "drizzle-kit studio --config ./server/db/drizzle.config.ts" | Starts Drizzle Studio browser UI to inspect the PostgreSQL database. |  |  | apps/dokploy/server/db/drizzle.config.ts:4 | `{"services": [{"name": "PostgreSQL", "at": "apps/dokploy/server/db/drizzle.config.ts:5"}]}` |  |  | not measured |  |  |  | apps/dokploy/package.json:28 |  |  |  | web |  |
| starts | @dokploy/api |  |  | apps/api | tsx, watch, src/index.ts | project | dichiarato | apps/api/package.json:6 | "dev": "PORT=4000 tsx watch src/index.ts" | Starts the Hono + Inngest cloud deployment API in watch mode on port 4000. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/server/src/db/index.ts:20"}, {"name": "Inngest", "at": "apps/api/src/index.ts:20"}], "env": [{"name": "API_KEY", "at": "apps/api/src/index.ts:86"}, {"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` |  |  | not measured |  | `{"PORT": "4000"}` |  |  |  | 4000 | apps/api/package.json:6 |  |  |
| starts | @dokploy/api |  |  | apps/api | npx, --yes, inngest-cli@1.9.0, dev, -u, http://localhost:4000/api/inngest, --no-discovery | project | dichiarato | apps/api/package.json:7 | "dev:inngest": "npx --yes inngest-cli@1.9.0 dev -u http://localhost:4000/api/inngest --no-discovery" | Starts the local Inngest dev server syncing with apps/api at http://localhost:4000/api/inngest. |  |  |  |  |  |  | not measured |  |  |  |  |  | 8288 | apps/api/README.md:18 |  |  |
| starts | @dokploy/api |  |  | apps/api | node, dist/index.js | project | dichiarato | apps/api/package.json:9 | "start": "node dist/index.js" | Starts the compiled Hono + Inngest deployment API (default port 3000). |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/server/src/db/index.ts:20"}, {"name": "Inngest", "at": "apps/api/src/index.ts:20"}], "env": [{"name": "API_KEY", "at": "apps/api/src/index.ts:86"}, {"name": "INNGEST_BASE_URL", "at": "apps/api/src/service.ts:3"}, {"name": "INNGEST_SIGNING_KEY", "at": "apps/api/src/service.ts:4"}]}` | `[{"root": "apps/api", "argv": ["rimraf", "dist", "&&", "tsc", "--project", "tsconfig.json"], "declared_in": "apps/api/package.json:8"}]` |  | not measured |  |  |  |  |  | 3000 | apps/api/src/index.ts:234 |  |  |
| starts | @dokploy/api |  |  | apps/api | pnpm, start | project | dichiarato | Dockerfile.server:39 | CMD ["pnpm", "start"] | Deployment API container entrypoint invoking pnpm start on port 3000. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "packages/server/src/db/index.ts:20"}, {"name": "Inngest", "at": "apps/api/src/index.ts:20"}], "env": [{"name": "API_KEY", "at": "apps/api/src/index.ts:86"}]}` |  |  | not measured |  |  |  |  |  | 3000 | apps/api/src/index.ts:234 |  |  |
| starts | @dokploy/schedules |  |  | apps/schedules | tsx, watch, src/index.ts | project | dichiarato | apps/schedules/package.json:5 | "dev": "PORT=4001 tsx watch src/index.ts" | Starts the Hono + BullMQ cloud schedules server and workers in watch mode on port 4001. |  |  |  | `{"services": [{"name": "Redis", "at": "apps/schedules/src/queue.ts:5"}, {"name": "PostgreSQL", "at": "apps/schedules/src/utils.ts:21"}], "env": [{"name": "REDIS_URL", "at": "apps/schedules/src/queue.ts:7"}, {"name": "API_KEY", "at": "apps/schedules/src/index.ts:19"}, {"name": "DATABASE_URL", "at": "packages/server/src/db/constants.ts:4"}]}` |  |  | not measured |  | `{"PORT": "4001"}` |  |  |  | 4001 | apps/schedules/package.json:5 |  |  |
| starts | @dokploy/schedules |  |  | apps/schedules | node, dist/index.js | project | dichiarato | apps/schedules/package.json:7 | "start": "node dist/index.js" | Starts the compiled Hono + BullMQ schedules server and workers (default port 3000). |  |  |  | `{"services": [{"name": "Redis", "at": "apps/schedules/src/queue.ts:5"}, {"name": "PostgreSQL", "at": "apps/schedules/src/utils.ts:21"}], "env": [{"name": "REDIS_URL", "at": "apps/schedules/src/queue.ts:7"}, {"name": "API_KEY", "at": "apps/schedules/src/index.ts:19"}]}` | `[{"root": "apps/schedules", "argv": ["rimraf", "dist", "&&", "tsc", "--project", "tsconfig.build.json"], "declared_in": "apps/schedules/package.json:6"}]` |  | not measured |  |  |  |  |  | 3000 | apps/schedules/src/index.ts:133 |  |  |
| starts | @dokploy/schedules |  |  | apps/schedules | pnpm, start | project | dichiarato | Dockerfile.schedule:39 | CMD ["pnpm", "start"] | Schedules service container entrypoint invoking pnpm start on port 3000. |  |  |  | `{"services": [{"name": "Redis", "at": "apps/schedules/src/queue.ts:5"}, {"name": "PostgreSQL", "at": "apps/schedules/src/utils.ts:21"}], "env": [{"name": "REDIS_URL", "at": "apps/schedules/src/queue.ts:7"}, {"name": "API_KEY", "at": "apps/schedules/src/index.ts:19"}]}` |  |  | not measured |  |  |  |  |  | 3000 | apps/schedules/src/index.ts:133 |  |  |
| starts | emails |  |  | packages/server/src/emails | email, dev | project | dichiarato | packages/server/src/emails/package.json:8 | "dev": "email dev" | Starts the React Email live template preview server. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | web |  |
| starts | github.com/mauriciogm/dokploy/apps/monitoring |  |  | apps/monitoring | ./main | project | dichiarato | Dockerfile.monitoring:42 | CMD ["./main"] | Starts the compiled Go Fiber monitoring daemon on port 3001 inside its container. |  |  |  | `{"services": [{"name": "Docker", "at": "Dockerfile.monitoring:27"}], "env": [{"name": "METRICS_CONFIG", "at": "apps/monitoring/config/metrics.go:40"}]}` | `[{"root": "apps/monitoring", "argv": ["go", "build", "-o", "main", "main.go"], "declared_in": "Dockerfile.monitoring:21"}]` |  | not measured |  |  |  |  |  | 3001 | Dockerfile.monitoring:39 |  |  |
| starts | github.com/mauriciogm/dokploy/apps/monitoring |  |  | apps/monitoring | go, run, main.go | project | dichiarato | apps/monitoring/README.md:49 | go run main.go | Starts the Go Fiber monitoring agent directly from source for local development. |  |  |  | `{"env": [{"name": "METRICS_CONFIG", "at": "apps/monitoring/config/metrics.go:40"}], "tools": [{"name": "go", "at": "apps/monitoring/go.mod:3"}]}` |  |  | not measured |  |  |  |  |  | 3001 | apps/monitoring/main.go:159 |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | port_in | surface | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web application | . | pnpm, run, dokploy:dev | proposal | proposto | Starts the complete self-hosted Dokploy local development stack on port 3000. | No single compose file boots the monorepo; self-hosted Dokploy runs end-to-end once pnpm install, @dokploy/server switch:dev, and dokploy:setup (Docker Swarm, Traefik, Postgres 16, Drizzle migrations) complete before dokploy:dev. In cloud mode (IS_CLOUD=true), apps/api (+ dev:inngest), apps/schedules (with Redis), and apps/monitoring run alongside it in separate terminals. | yes | 3000 | apps/dokploy/server/server.ts:32 | web | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:15"}, {"root": "packages/server", "argv": ["node", "scripts/switchToSrc.js"], "declared_in": "packages/server/package.json:24"}, {"root": ".", "argv": ["pnpm", "run", "dokploy:setup"], "declared_in": "package.json:9"}]` | `{"services": [{"name": "Docker", "at": "apps/dokploy/setup.ts:19"}, {"name": "PostgreSQL", "at": "packages/server/src/setup/postgres-setup.ts:5"}, {"name": "Traefik", "at": "apps/dokploy/setup.ts:23"}], "env": [{"name": "DATABASE_URL", "at": "apps/dokploy/.env.example:1"}]}` | CONTRIBUTING.md:74, CONTRIBUTING.md:86, package.json:9, package.json:10, packages/server/package.json:24, apps/dokploy/server/server.ts:32 | not measured |
| debug | dokploy | Web application | apps/dokploy | node, --inspect=9229, -r, dotenv/config, dist/server.mjs | proposal | proposto | Starts the built Dokploy web and API server with the Node.js inspector listening on port 9229. | No debug configuration is committed; Node.js --inspect on the compiled server entry point is the standard runtime debugging convention. |  | 3000 | apps/dokploy/server/server.ts:32 | web | `[{"root": "apps/dokploy", "argv": ["npm", "run", "build-server", "&&", "npm", "run", "build-next"], "declared_in": "apps/dokploy/package.json:8"}, {"root": "apps/dokploy", "argv": ["node", "-r", "dotenv/config", "dist/migration.mjs"], "declared_in": "apps/dokploy/package.json:9"}]` |  | apps/dokploy/package.json:9, apps/dokploy/server/server.ts:32 | not measured |
| debug | @dokploy/api |  | apps/api | node, --inspect=9230, dist/index.js | proposal | proposto | Starts @dokploy/api under the Node.js inspector on port 9230. | No debug configuration is committed; Node.js --inspect on dist/index.js is the standard runtime convention. |  | 3000 | apps/api/src/index.ts:234 |  | `[{"root": "apps/api", "argv": ["rimraf", "dist", "&&", "tsc", "--project", "tsconfig.json"], "declared_in": "apps/api/package.json:8"}]` |  | apps/api/package.json:9, apps/api/src/index.ts:234 | not measured |
| debug | @dokploy/schedules |  | apps/schedules | node, --inspect=9231, dist/index.js | proposal | proposto | Starts @dokploy/schedules under the Node.js inspector on port 9231. | No debug configuration is committed; Node.js --inspect on dist/index.js is the standard runtime convention. |  | 3000 | apps/schedules/src/index.ts:133 |  | `[{"root": "apps/schedules", "argv": ["rimraf", "dist", "&&", "tsc", "--project", "tsconfig.build.json"], "declared_in": "apps/schedules/package.json:6"}]` |  | apps/schedules/package.json:7, apps/schedules/src/index.ts:133 | not measured |
| debug | github.com/mauriciogm/dokploy/apps/monitoring |  | apps/monitoring | dlv, debug, main.go | proposal | proposto | Starts the Go monitoring agent under Delve. | No debug configuration is committed; Delve (dlv debug) is the standard debugger for Go programs. |  | 3001 | apps/monitoring/main.go:159 |  |  | `{"env": [{"name": "METRICS_CONFIG", "at": "apps/monitoring/config/metrics.go:40"}], "tools": [{"name": "dlv", "at": "apps/monitoring/go.mod:3"}]}` | apps/monitoring/go.mod:1, apps/monitoring/main.go:19 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DATABASE_URL | PostgreSQL connection URI (falls back to POSTGRES_PASSWORD_FILE or deprecated legacy local/Swarm URL). | yes | dokploy, @dokploy/server, @dokploy/api, @dokploy/schedules | starts, prepares | packages/server/src/db/constants.ts:4, packages/server/src/db/constants.ts:20 | no | packages/server/src/db/constants.ts:41 | `[{"where": "template", "at": "apps/dokploy/.env.example:1", "how": "literal"}]` |  |
| POSTGRES_PASSWORD_FILE | Path to a Docker secret file holding the PostgreSQL password. | no | @dokploy/server, dokploy | starts, prepares | packages/server/src/db/constants.ts:5 | no |  |  | Docker secret file for PostgreSQL password |
| POSTGRES_USER | PostgreSQL username used with POSTGRES_PASSWORD_FILE (default dokploy). | no | @dokploy/server | starts, prepares | packages/server/src/db/constants.ts:6 | no | packages/server/src/db/constants.ts:6 |  |  |
| POSTGRES_DB | PostgreSQL database name used with POSTGRES_PASSWORD_FILE (default dokploy). | no | @dokploy/server | starts, prepares | packages/server/src/db/constants.ts:7 | no | packages/server/src/db/constants.ts:7 |  |  |
| POSTGRES_HOST | PostgreSQL hostname used with POSTGRES_PASSWORD_FILE (default dokploy-postgres). | no | @dokploy/server | starts, prepares | packages/server/src/db/constants.ts:8 | no | packages/server/src/db/constants.ts:8 |  |  |
| POSTGRES_PORT | PostgreSQL port used with POSTGRES_PASSWORD_FILE (default 5432). | no | @dokploy/server | starts, prepares | packages/server/src/db/constants.ts:9 | no | packages/server/src/db/constants.ts:9 |  |  |
| POSTGRES_WAIT_TIMEOUT | Timeout in milliseconds for wait-for-postgres readiness check (default 120000). | no | dokploy | prepares | apps/dokploy/wait-for-postgres.ts:5 | no | apps/dokploy/wait-for-postgres.ts:5 |  |  |
| POSTGRES_WAIT_RETRY | Retry delay in milliseconds for wait-for-postgres readiness check (default 2000). | no | dokploy | prepares | apps/dokploy/wait-for-postgres.ts:6 | no | apps/dokploy/wait-for-postgres.ts:6 |  |  |
| PORT | HTTP listening port for web app (default 3000), deployment API (dev 4000 / prod 3000), and schedules (dev 4001 / prod 3000). | no | dokploy, @dokploy/api, @dokploy/schedules | starts, debug | apps/dokploy/server/server.ts:32, apps/api/src/index.ts:234, apps/schedules/src/index.ts:133 | no | apps/dokploy/server/server.ts:32 | `[{"where": "template", "at": "apps/dokploy/.env.example:2", "how": "literal"}, {"where": "template", "at": "apps/dokploy/.env.production.example:1", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile.monitoring:38", "how": "literal"}]` |  |
| HOST | Bind interface for apps/dokploy custom HTTP server (default 0.0.0.0). | no | dokploy | starts | apps/dokploy/server/server.ts:33 | no | apps/dokploy/server/server.ts:33 |  |  |
| NODE_ENV | Node runtime mode controlling Next.js dev mode, Traefik auto-init, and /etc/dokploy vs .docker base path. | no | dokploy, @dokploy/server, @dokploy/api, @dokploy/schedules | starts, builds, tests | apps/dokploy/server/server.ts:34, packages/server/src/constants/index.ts:129 | no |  | `[{"where": "template", "at": "apps/dokploy/.env.example:3", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:19", "how": "literal"}]` |  |
| TURBOPACK | Enables Next.js Turbopack in development when set to 1. | no | dokploy | starts | apps/dokploy/server/server.ts:45 | no |  |  | Next.js Turbopack dev bundler |
| IS_CLOUD | Switches between self-hosted mode (false) and Dokploy Cloud mode (true: Stripe, Inngest, Redis schedules, cloud crons). | no | dokploy, @dokploy/server | starts, builds | packages/server/src/constants/index.ts:5 | no | packages/server/src/constants/index.ts:5 |  | Dokploy Cloud multi-tenant mode |
| BETTER_AUTH_SECRET | Signing and encryption key for Better Auth sessions and 2FA secrets (falls back to deprecated hardcoded legacy secret). | yes | @dokploy/server, dokploy | starts | packages/server/src/lib/auth-secret.ts:5 | no | packages/server/src/lib/auth-secret.ts:3 |  |  |
| BETTER_AUTH_SECRET_FILE | Path to a Docker secret file providing BETTER_AUTH_SECRET. | no | @dokploy/server, dokploy | starts | packages/server/src/lib/auth-secret.ts:5 | no |  |  | Docker secret file for Better Auth secret |
| BETTER_AUTH_URL | Canonical external base URL used to rewrite Better Auth links and callbacks. | no | @dokploy/server, dokploy | starts | packages/server/src/lib/auth.ts:93 | no |  |  | canonical public origin for auth callbacks |
| ENCRYPTION_KEY | Encryption key for sensitive provider credentials stored in PostgreSQL. | yes | @dokploy/server, dokploy | starts | packages/server/src/lib/encryption-secret.ts:3 | no |  |  | at-rest encryption for stored provider secrets |
| ENCRYPTION_KEY_FILE | Path to a Docker secret file providing ENCRYPTION_KEY. | no | @dokploy/server, dokploy | starts | packages/server/src/lib/encryption-secret.ts:3 | no |  |  | Docker secret file for encryption key |
| OLD_SECRET | Previous BETTER_AUTH_SECRET required when running migrate-auth-secret. | yes | dokploy | prepares | apps/dokploy/scripts/migrate-auth-secret.ts:16 | yes |  |  | 2FA secret rotation script |
| NEW_SECRET | New BETTER_AUTH_SECRET required when running migrate-auth-secret. | yes | dokploy | prepares | apps/dokploy/scripts/migrate-auth-secret.ts:17 | yes |  |  | 2FA secret rotation script |
| API_KEY | Shared X-API-Key authenticating HTTP calls from apps/dokploy to apps/api and apps/schedules. | yes | dokploy, @dokploy/api, @dokploy/schedules | starts | apps/api/src/index.ts:86, apps/schedules/src/index.ts:19, apps/dokploy/server/utils/deploy.ts:15, apps/dokploy/server/utils/backup.ts:34 | yes |  |  |  |
| SERVER_URL | Base URL of the @dokploy/api deployment service in cloud mode. | no | dokploy | starts | apps/dokploy/server/utils/deploy.ts:11 | no |  |  | cloud deployment dispatch to apps/api |
| JOBS_URL | Base URL of the @dokploy/schedules service in cloud mode. | no | dokploy | starts | apps/dokploy/server/utils/backup.ts:30 | no |  |  | cloud backup/schedule dispatch to apps/schedules |
| REDIS_URL | Redis connection URL required by BullMQ queues and workers in apps/schedules. | yes | @dokploy/schedules | starts | apps/schedules/src/queue.ts:7, apps/schedules/src/workers.ts:15 | yes |  |  |  |
| INNGEST_BASE_URL | Inngest API base URL used by apps/api GET /jobs. | no | @dokploy/api | starts | apps/api/src/service.ts:3 | no | apps/api/src/service.ts:3 | `[{"where": "template", "at": "apps/api/.env.example:5", "how": "literal"}]` | listing Inngest deployment jobs on GET /jobs |
| INNGEST_SIGNING_KEY | Inngest signing key used as bearer token when querying Inngest events and runs. | yes | @dokploy/api | starts | apps/api/src/service.ts:4 | no | apps/api/src/service.ts:4 | `[{"where": "template", "at": "apps/api/.env.example:7", "how": "literal"}]` | authenticating Inngest REST API and webhook calls |
| METRICS_CONFIG | JSON configuration required by apps/monitoring containing bearer auth token, callback URL, port, refresh rates, and thresholds. | yes | github.com/mauriciogm/dokploy/apps/monitoring | starts, debug | apps/monitoring/config/metrics.go:40, apps/monitoring/main.go:27 | yes |  | `[{"where": "docs", "at": "apps/monitoring/README.md:16", "how": "literal"}]` |  |
| VITEST_REAL | When set to true, Vitest runs only *.real.test.ts integration tests instead of unit tests. | no | dokploy | tests | apps/dokploy/__test__/vitest.config.ts:7 | no |  | `[{"where": "script", "at": "apps/dokploy/package.json:41", "how": "literal"}]` | selecting Docker-backed *.real.test.ts integration tests |
| DOCKER_HOST | Unix socket path for local Docker Engine auto-detection. | no | @dokploy/server | starts | packages/server/src/constants/index.ts:72 | no | packages/server/src/constants/index.ts:88 |  | custom local Docker socket path |
| DOKPLOY_DOCKER_HOST | Remote Docker Engine host overriding local socket detection. | no | @dokploy/server | starts | packages/server/src/constants/index.ts:18 | no |  |  | explicit remote Docker host |
| DOKPLOY_DOCKER_PORT | Port paired with DOKPLOY_DOCKER_HOST. | no | @dokploy/server | starts | packages/server/src/constants/index.ts:19 | no |  |  | explicit remote Docker port |
| DOKPLOY_DOCKER_API_VERSION | Explicit Docker Engine API version passed to dockerode. | no | @dokploy/server | starts | packages/server/src/constants/index.ts:17 | no |  |  | pinned Docker Engine API version |
| TRAEFIK_PORT | HTTP port for Traefik web entrypoint (default 80). | no | @dokploy/server | starts, prepares | packages/server/src/setup/traefik-setup.ts:27 | no | packages/server/src/setup/traefik-setup.ts:27 |  |  |
| TRAEFIK_SSL_PORT | HTTPS port for Traefik websecure entrypoint (default 443). | no | @dokploy/server | starts, prepares | packages/server/src/setup/traefik-setup.ts:25 | no | packages/server/src/setup/traefik-setup.ts:25 |  |  |
| TRAEFIK_HTTP3_PORT | UDP HTTP/3 advertised port for Traefik (default 443). | no | @dokploy/server | starts, prepares | packages/server/src/setup/traefik-setup.ts:29 | no | packages/server/src/setup/traefik-setup.ts:29 |  |  |
| TRAEFIK_VERSION | Traefik container image tag deployed by Dokploy (default 3.8.0). | no | @dokploy/server | starts, prepares | packages/server/src/setup/traefik-setup.ts:30 | no | packages/server/src/setup/traefik-setup.ts:30 |  |  |
| GITHUB_CLIENT_ID | GitHub OAuth App client ID for Better Auth. | no | @dokploy/server, dokploy | starts, tests | packages/server/src/lib/auth.ts:299 | no |  |  | GitHub social OAuth sign-in |
| GITHUB_CLIENT_SECRET | GitHub OAuth App client secret for Better Auth. | yes | @dokploy/server, dokploy | starts, tests | packages/server/src/lib/auth.ts:300 | no |  |  | GitHub social OAuth sign-in |
| GOOGLE_CLIENT_ID | Google OAuth client ID for Better Auth. | no | @dokploy/server, dokploy | starts, tests | packages/server/src/lib/auth.ts:303 | no |  |  | Google social OAuth sign-in |
| GOOGLE_CLIENT_SECRET | Google OAuth client secret for Better Auth. | yes | @dokploy/server, dokploy | starts, tests | packages/server/src/lib/auth.ts:304 | no |  |  | Google social OAuth sign-in |
| STRIPE_SECRET_KEY | Stripe secret API key for checkout sessions, subscriptions, and webhooks. | yes | dokploy | starts | apps/dokploy/pages/api/stripe/webhook.ts:54, apps/dokploy/server/api/routers/stripe.ts:48 | no |  |  | Dokploy Cloud Stripe billing |
| STRIPE_WEBHOOK_SECRET | Signing secret verifying incoming POST /api/stripe/webhook requests. | yes | dokploy | starts | apps/dokploy/pages/api/stripe/webhook.ts:20 | no |  |  | Stripe webhook verification |
| NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY | Publishable Stripe key baked into the cloud Next.js client bundle. | no | dokploy | builds, starts | apps/dokploy/components/dashboard/settings/billing/show-billing.tsx:45 | no |  | `[{"where": "dockerfile", "at": "Dockerfile.cloud:26", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy.yml:49", "how": "secret"}]` | browser Stripe.js checkout |
| SITE_URL | Public base URL for Stripe return redirects (defaults to http://localhost:3000 in development). | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:4 | no | apps/dokploy/server/utils/stripe.ts:3 |  | Stripe checkout success/cancel return URLs in production |
| DIGITALOCEAN_TOKEN | DigitalOcean API bearer token for provisioning managed cloud servers. | yes | @dokploy/server, dokploy | starts | packages/server/src/utils/digitalocean.ts:70 | no |  | `[{"where": "template", "at": "apps/dokploy/.env.example:6", "how": "empty"}]` | Dokploy Cloud managed DigitalOcean droplets |
| DIGITALOCEAN_DROPLET_LIMIT | Optional maximum count of DigitalOcean droplets allowed. | no | @dokploy/server | starts | packages/server/src/services/cloud-server.ts:76 | no |  | `[{"where": "template", "at": "apps/dokploy/.env.example:7", "how": "empty"}]` | cloud server capacity cap |
| DIGITALOCEAN_PROJECT_ID | DigitalOcean project ID receiving newly provisioned cloud server droplets. | no | @dokploy/server | starts | packages/server/src/utils/digitalocean.ts:243 | no |  | `[{"where": "template", "at": "apps/dokploy/.env.example:8", "how": "empty"}]` | DigitalOcean project assignment |
| CLOUD_SERVER_HOBBY_PRODUCT_ID | Stripe product ID for the Hobby cloud server plan. | no | dokploy | starts | apps/dokploy/server/utils/cloud-server-billing.ts:85 | no |  | `[{"where": "template", "at": "apps/dokploy/.env.example:9", "how": "empty"}]` | cloud server Hobby Stripe billing |
| CLOUD_SERVER_STARTER_PRODUCT_ID | Stripe product ID for the Starter cloud server plan. | no | dokploy | starts | apps/dokploy/server/utils/cloud-server-billing.ts:86 | no |  | `[{"where": "template", "at": "apps/dokploy/.env.example:10", "how": "empty"}]` | cloud server Starter Stripe billing |
| CLOUD_SERVER_PRO_PRODUCT_ID | Stripe product ID for the Pro cloud server plan. | no | dokploy | starts | apps/dokploy/server/utils/cloud-server-billing.ts:87 | no |  | `[{"where": "template", "at": "apps/dokploy/.env.example:11", "how": "empty"}]` | cloud server Pro Stripe billing |
| CLOUD_SERVER_BUSINESS_PRODUCT_ID | Stripe product ID for the Business cloud server plan. | no | dokploy | starts | apps/dokploy/server/utils/cloud-server-billing.ts:88 | no |  | `[{"where": "template", "at": "apps/dokploy/.env.example:12", "how": "empty"}]` | cloud server Business Stripe billing |
| SMTP_SERVER | SMTP server hostname for system emails. | no | @dokploy/server | starts | packages/server/src/verification/send-verification-email.tsx:22 | no |  |  | outgoing verification, invitation, and billing emails |
| SMTP_PORT | SMTP server port for system emails. | no | @dokploy/server | starts | packages/server/src/verification/send-verification-email.tsx:23 | no |  |  | outgoing system emails |
| SMTP_USERNAME | SMTP username for system emails. | no | @dokploy/server | starts | packages/server/src/verification/send-verification-email.tsx:24 | no |  |  | SMTP authentication |
| SMTP_PASSWORD | SMTP password for system emails. | yes | @dokploy/server | starts | packages/server/src/verification/send-verification-email.tsx:25 | no |  |  | SMTP authentication |
| SMTP_FROM_ADDRESS | Sender email address for system emails. | no | @dokploy/server | starts | packages/server/src/verification/send-verification-email.tsx:20 | no |  |  | outgoing system emails |
| HUBSPOT_PORTAL_ID | HubSpot portal identifier for cloud sign-up tracking. | no | @dokploy/server | starts | packages/server/src/utils/tracking/hubspot.ts:90 | no |  |  | HubSpot lead submission |
| HUBSPOT_FORM_GUID | HubSpot form GUID for cloud sign-up tracking. | no | @dokploy/server | starts | packages/server/src/utils/tracking/hubspot.ts:91 | no |  |  | HubSpot lead submission |
| HUBSPOT_ACCESS_TOKEN | HubSpot private app access token used on account deletion. | yes | @dokploy/server | starts | packages/server/src/utils/tracking/hubspot.ts:135 | no |  |  | HubSpot GDPR contact deletion |
| USER_ADMIN_ID | Comma-separated user IDs granted root admin privileges in cloud mode. | no | @dokploy/server | starts | packages/server/src/constants/index.ts:8 | no | packages/server/src/constants/index.ts:8 |  | cloud root administrator IDs |
| DOKPLOY_CLOUD_IPS | Comma-separated panel IP addresses/CIDRs used in cloud server firewall rules. | no | @dokploy/server, dokploy | starts | packages/server/src/services/server-security.ts:65, apps/dokploy/server/api/routers/settings.ts:1368 | no |  |  | cloud panel IP allowlist for firewall/fail2ban |
| DISABLE_AUDIT_STREAM | Disables structured audit event output to stdout when set to true. | no | @dokploy/server | starts | packages/server/src/lib/audit-stream.ts:35 | no |  |  | disabling stdout JSON audit streaming in cloud mode |
| RELEASE_TAG | Dokploy release image tag channel (default latest, or canary). | no | @dokploy/server | starts | packages/server/src/services/settings.ts:31 | no | packages/server/src/services/settings.ts:31 |  |  |
| NEXT_PUBLIC_METRICS_URL | Default monitoring metrics URL fallback in browser UI (default http://localhost:3001/metrics). | no | dokploy | builds, starts | apps/dokploy/components/dashboard/monitoring/paid/servers/show-paid-monitoring.tsx:61 | no | apps/dokploy/components/dashboard/monitoring/paid/servers/show-paid-monitoring.tsx:62 |  |  |
| NEXT_PUBLIC_METRICS_TOKEN | Default fallback bearer token for local monitoring UI testing. | yes | dokploy | builds, starts | apps/dokploy/components/dashboard/monitoring/paid/servers/show-paid-monitoring.tsx:63 | no | apps/dokploy/components/dashboard/monitoring/paid/servers/show-paid-monitoring.tsx:63 |  |  |
| DOCKERHUB_USERNAME | Docker Hub username used by release workflows to push container images. | no |  | release | .github/workflows/dokploy.yml:29, .github/workflows/deploy.yml:35, .github/workflows/monitoring.yml:28 | yes |  | `[{"where": "ci", "at": ".github/workflows/dokploy.yml:29", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub access token used by release workflows. | yes |  | release | .github/workflows/dokploy.yml:30, .github/workflows/deploy.yml:36, .github/workflows/monitoring.yml:29 | yes |  | `[{"where": "ci", "at": ".github/workflows/dokploy.yml:30", "how": "secret"}]` |  |
| DOCS_SYNC_TOKEN | GitHub PAT pushing OpenAPI and version bumps to website, MCP, CLI, and SDK repos. | yes |  | release | .github/workflows/dokploy.yml:220, .github/workflows/sync-openapi-docs.yml:50 | yes |  | `[{"where": "ci", "at": ".github/workflows/sync-openapi-docs.yml:50", "how": "secret"}]` |  |
| HOTFIX_PUSH_TOKEN | GitHub token pushing hotfix commits and patch releases to main. | yes |  | release | .github/workflows/hotfix-cherry-pick.yml:23, .github/workflows/hotfix-release.yml:22 | yes |  | `[{"where": "ci", "at": ".github/workflows/hotfix-cherry-pick.yml:23", "how": "secret"}]` |  |
| BASE_PRICE_MONTHLY_ID | Stripe monthly base price ID for legacy cloud subscriptions. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:6 | no |  |  | Dokploy Cloud legacy monthly Stripe billing |
| BASE_ANNUAL_MONTHLY_ID | Stripe annual base price ID for legacy cloud subscriptions. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:7 | no |  |  | Dokploy Cloud legacy annual Stripe billing |
| PRODUCT_MONTHLY_ID | Stripe monthly product ID for Dokploy Cloud plans. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:8 | no |  |  | Dokploy Cloud monthly Stripe product |
| PRODUCT_ANNUAL_ID | Stripe annual product ID for Dokploy Cloud plans. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:9 | no |  |  | Dokploy Cloud annual Stripe product |
| HOBBY_PRODUCT_ID | Stripe product ID for the Hobby tier. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:16 | no | apps/dokploy/server/utils/stripe.ts:16 |  | Dokploy Cloud Hobby Stripe tier |
| HOBBY_PRICE_MONTHLY_ID | Stripe monthly price ID for the Hobby tier. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:17 | no | apps/dokploy/server/utils/stripe.ts:17 |  | Dokploy Cloud Hobby monthly Stripe tier |
| HOBBY_PRICE_ANNUAL_ID | Stripe annual price ID for the Hobby tier. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:18 | no | apps/dokploy/server/utils/stripe.ts:18 |  | Dokploy Cloud Hobby annual Stripe tier |
| STARTUP_PRODUCT_ID | Stripe product ID for the Startup tier. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:20 | no | apps/dokploy/server/utils/stripe.ts:20 |  | Dokploy Cloud Startup Stripe tier |
| STARTUP_BASE_PRICE_MONTHLY_ID | Stripe monthly base price ID for the Startup tier. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:22, apps/dokploy/pages/api/stripe/webhook.ts:23 | no | apps/dokploy/server/utils/stripe.ts:22 |  | Dokploy Cloud Startup monthly Stripe tier |
| STARTUP_BASE_PRICE_ANNUAL_ID | Stripe annual base price ID for the Startup tier. | no | dokploy | starts | apps/dokploy/server/utils/stripe.ts:24, apps/dokploy/pages/api/stripe/webhook.ts:24 | no | apps/dokploy/server/utils/stripe.ts:24 |  | Dokploy Cloud Startup annual Stripe tier |
| OPENAPI_MAX_JSON_BODY_SIZE | Maximum JSON body size in bytes accepted by /api/[...trpc] (default 10 MB). | no | @dokploy/server, dokploy | starts | packages/server/src/constants/index.ts:38 | no | packages/server/src/constants/index.ts:39 |  | OpenAPI JSON request body size limit |
| OPENAPI_MAX_UPLOAD_SIZE | Maximum multipart upload size in bytes accepted by /api/[...trpc] (default 1 GB). | no | @dokploy/server, dokploy | starts | packages/server/src/constants/index.ts:43 | no | packages/server/src/constants/index.ts:44 |  | OpenAPI multipart upload size limit |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dokploy | Web application | form | authClient.signIn.email | Email and password login (with optional TOTP 2FA or passkey); the first registered user becomes the self-hosted instance owner via /register or POST /api/auth/sign-up/email. | apps/dokploy/pages/index.tsx:118 | packages/server/src/lib/auth.ts:227 | `{"from": "registration", "env": [], "at": "apps/dokploy/pages/register.tsx:109"}` | User sign-in, Self-hosted application deployment, Scheduled database backup, Server metrics inspection, Encrypted project export, Stripe subscription checkout and webhook |  |
| dokploy | Web application | external provider | SignInWithGithub | GitHub OAuth social login via Better Auth (cloud or configured instance). | apps/dokploy/pages/index.tsx:17 | packages/server/src/lib/auth.ts:298 | `{"from": "external", "env": ["GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET"], "at": "packages/server/src/lib/auth.ts:299"}` | Social OAuth sign-in | GitHub |
| dokploy | Web application | external provider | SignInWithGoogle | Google OAuth social login via Better Auth. | apps/dokploy/pages/index.tsx:18 | packages/server/src/lib/auth.ts:302 | `{"from": "external", "env": ["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"], "at": "packages/server/src/lib/auth.ts:303"}` | Social OAuth sign-in | Google |
| dokploy |  | api key | validateRequest | Programmatic REST/OpenAPI and tRPC calls authenticated via x-api-key header generated by a signed-in user. | apps/dokploy/pages/api/[...trpc].ts:6 | packages/server/src/lib/auth.ts:848 | `{"from": "registration", "env": [], "at": "packages/server/src/lib/auth.ts:762"}` | Self-hosted application deployment, Scheduled database backup |  |
| @dokploy/api |  | api key | c.req.header("X-API-Key") | Service-to-service X-API-Key header guarding /deploy, /cancel-deployment, and /jobs. | apps/api/src/index.ts:112 | apps/api/src/index.ts:92 | `{"from": "none", "env": ["API_KEY"], "at": "apps/api/src/index.ts:93"}` | Cloud deployment dispatch via Inngest |  |
| @dokploy/schedules |  | api key | c.req.header("X-API-Key") | Service-to-service X-API-Key header guarding /create-backup, /update-backup, and /remove-job. | apps/schedules/src/index.ts:44 | apps/schedules/src/index.ts:25 | `{"from": "none", "env": ["API_KEY"], "at": "apps/schedules/src/index.ts:26"}` | Scheduled database backup |  |
| github.com/mauriciogm/dokploy/apps/monitoring |  | token | c.Get("Authorization") | Static Bearer token parsed from METRICS_CONFIG.server.token protecting /metrics and /metrics/containers. | apps/monitoring/middleware/auth.go:14 | apps/monitoring/middleware/auth.go:31 | `{"from": "none", "env": ["METRICS_CONFIG"], "at": "apps/monitoring/config/metrics.go:40"}` | Server metrics inspection |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation, license, vendored spec, and generated specification files (README.md, CONTRIBUTING.md, GUIDES.md, SECURITY.md, TERMS_AND_CONDITIONS.md, CLAUDE.md, LICENSE.MD, LICENSE_PROPRIETARY.md, openapi.json, api-1.json, .nvmrc, .gitignore, .dockerignore, .worktreeinclude, pnpm-lock.yaml) | Documentation, legal notices, lockfile, ignore rules, vendored Hostinger API spec (api-1.json), and generated OpenAPI output (openapi.json) rather than runtime source modules. |
| Secondary pluggable external providers not promoted to separate map nodes (AWS Route 53, OVH, Porkbun, Infomaniak DNS; AWS SSM, Doppler, Infisical, Phase, Scaleway Secret Manager; Azure OpenAI, Mistral AI, Cohere, Ollama, Gemini, Perplexity, OpenRouter, DeepInfra; Better Stack, Elasticsearch, InfluxDB, Grafana Loki, New Relic, Prometheus, Splunk, AWS CloudWatch; Gotify, ntfy, Mattermost, Lark, Microsoft Teams, Pushover; Chatwoot widget; Gravatar) | Grouped under Cloud, DNS, Vault, AI and telemetry adapters and Notification and email dispatcher in the system map to keep the diagram readable; enumerated individually in graph.json. |
| External installer script (https://dokploy.com/install.sh) and downstream repositories synced by CI (Dokploy/website, Dokploy/mcp, Dokploy/cli, Dokploy/sdk) | Referenced by .github/workflows/dokploy.yml, sync-openapi-docs.yml, and upgrade-integration-test.yml, but their source lives in external repositories outside this checkout. |

### Of the graph

| what | class |
| --- | --- |
| 65 tRPC routers under apps/dokploy/server/api/routers/ expose hundreds of typed RPC and OpenAPI procedures called via api.* proxy hooks in apps/dokploy/utils/api.ts; individual procedures and their UI call sites were not enumerated one by one (the 65 routers are listed under entry_points.trpc_router). | large_surface_not_enumerated |
| 221 unit/mock *.test.ts files (plus 1 *.test.tsx file) under apps/dokploy/__test__/ were not individually enumerated in entry_points.test (only vitest.config.ts and all 6 *.real.test.ts integration test files are listed). | large_surface_not_enumerated |
| Root package.json and apps/dokploy/package.json both declare the package name "dokploy"; root is a private workspace root while apps/dokploy is the workspace member. | shared_package_name |
| packages/server/package.json exports TypeScript source files during development and mutates its own exports in place via switchToDist.js during production builds. | dynamic_manifest |
| External webhooks (/api/deploy/[refreshToken], /api/deploy/compose/[refreshToken], /api/deploy/github, /api/stripe/webhook, /api/providers/github/webhook, /api/connect/[token]) and /api/inngest have no in-repository callers because external services invoke them. | no_caller_in_repository |
| Remote server operations (Docker Swarm, Compose, rclone backups, Traefik reload, Nixpacks/Railpack/Buildpacks builds) execute shell commands locally or over SSH (packages/server/src/utils/process/execAsync.ts) rather than typed library calls. | shell_exec_boundary |
| Legacy hardcoded PostgreSQL password fallback (packages/server/src/db/constants.ts:41-45, packages/server/src/setup/postgres-setup.ts:15) and Better Auth legacy secret fallback (packages/server/src/lib/auth-secret.ts:3) exist in source; values were never copied. | secret_in_source |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @dokploy/api | apps/api has no test files or test script | Only apps/dokploy declares Vitest tests. | no_tests |
| @dokploy/schedules | apps/schedules has no test files or test script | Only apps/dokploy declares Vitest tests. | no_tests |
| @dokploy/server | packages/server has no test script or test folder of its own | Tests covering @dokploy/server live under apps/dokploy/__test__ via Vite alias. | no_tests |
| emails | packages/server/src/emails has no tests | Contains only React Email templates and preview/export scripts. | no_tests |
| github.com/mauriciogm/dokploy/apps/monitoring | apps/monitoring has no *_test.go files | No Go tests exist in the checkout. | no_tests |
| dokploy | Web application has no browser E2E test suite | No Playwright or Cypress tests exist; .github/workflows/upgrade-integration-test.yml exercises endpoints with curl only. | no_ui_tests |
| @dokploy/server | @dokploy/server is a shared library package and is never started as a standalone process | Imported by apps/dokploy, apps/api, and apps/schedules. | not_started |
| emails | No debug command for packages/server/src/emails | email dev is a React Email CLI preview wrapper with no declared debugger entry. | no_debug |
| dokploy | Port of drizzle-kit studio (apps/dokploy/package.json:20) | No file in the repository specifies the Drizzle Studio listening port. | port_not_declared |
| emails | Port of email dev (packages/server/src/emails/package.json:8) | No file in the repository specifies the React Email dev server port. | port_not_declared |
| @dokploy/server | Hardcoded PostgreSQL password at packages/server/src/setup/postgres-setup.ts:15 and legacy fallback DB URLs at packages/server/src/db/constants.ts:41-45 | Legacy self-hosted defaults written in source code instead of coming from variables; values were never copied. | secret_in_source |
| @dokploy/server | Hardcoded Better Auth fallback secret at packages/server/src/lib/auth-secret.ts:3 | Deprecated legacy fallback written in source when BETTER_AUTH_SECRET is unset; value was never copied. | secret_in_source |
| dokploy | Hardcoded test passwords in .github/workflows/upgrade-integration-test.yml:182, 239, 252 | Workflow script sends literal credentials to ephemeral CI instances; values were never copied. | secret_in_source |
| dokploy | Cloud and third-party integration flows require real external accounts and keys | Stripe, DigitalOcean, GitHub/Google OAuth, Inngest Cloud, SMTP/Resend, S3, AI, DNS, Vault, and Telemetry integrations need external credentials. | external_account_required |
| dokploy | Lint, format, typecheck, release, and admin CLI scripts: biome check (package.json:21-23), tsc --noEmit (package.json:19, apps/dokploy/package.json:32), reset-password, reset-2fa, transfer-ownership, migrate-auth-secret, reset-onboarding, docker:push, docker:push:canary, version (apps/dokploy/package.json:15-18, 29-31, 36-39, 43), and CI release/hotfix/sync workflows | Maintenance, linting, typechecking, and release scripts are outside the five command kinds. | other_kind |
| @dokploy/api | typecheck (tsc --noEmit at apps/api/package.json:10) | Static type checking is outside the five command kinds. | other_kind |
| @dokploy/schedules | typecheck (tsc --noEmit at apps/schedules/package.json:8) | Static type checking is outside the five command kinds. | other_kind |
| @dokploy/server | typecheck (tsc --noEmit at packages/server/package.json:28) and build:types (packages/server/package.json:23) | Static type checking is outside the five command kinds. | other_kind |
| dokploy | Production installer script (https://dokploy.com/install.sh) and downstream sync repositories (Dokploy/website, Dokploy/mcp, Dokploy/cli, Dokploy/sdk) | Referenced by .github/workflows/dokploy.yml, sync-openapi-docs.yml, and upgrade-integration-test.yml but hosted outside this checkout. | outside_repository |
| dokploy | Declared scripts db:seed (apps/dokploy/package.json:33 -> ./server/db/seed.ts) and manual-migration:run (apps/dokploy/package.json:23 -> migrate.ts) point to missing files; root package.json scripts server:script, server:dev, and server:build pass --filter=server while the package is named @dokploy/server | Referenced files do not exist in this commit and the --filter=server selector does not match the scoped name @dokploy/server without pnpm resolving it. | not_established |
