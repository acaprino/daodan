# Polar (`polar`)

Written by `python tests/references/case_pages.py` from the references in `examples/polar/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/polarsource/polar |
| commit | ee8e1c01492eeeb6bd773d35a51a01ed53e613dc |
| licence | Apache-2.0 |
| why | FastAPI back end and a pnpm monorepo of Next.js, Expo, Nuxt and SDK packages, plus separate pnpm and uv projects for the docs, the SDKs, the e-mails, the backoffice assets, a Lambda and the dev CLI; services spread over compose files, settings, Terraform and client SDKs |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 252 |
| flows | 83 |
| flow steps | 276 |
| modules | 41 |
| entry points | 1028 |
| routes joined to callers | 191 |
| external calls | 73 |
| stores | 61 |
| declared commands | 195 |
| proposed commands | 1 |
| environment variables | 317 |
| of which secret | 74 |
| logins | 14 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Polar | altro |  |  |  | Billing platform and merchant of record: merchants sell products and usage, customers buy and manage them, Polar collects, pays taxes and pays out. | . | `[{"at": "server/pyproject.toml:2", "has": "name = \"polar\""}]` |  |  |  |  |  |  |
| Merchant | attore | external |  |  | A member of an organization that sells through Polar. |  | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:177", "has": "Products"}]` | clients/apps/web/src/components/Dashboard/navigation.tsx:177 |  |  |  |  |  |
| Customer | attore | external |  |  | A person who buys from a merchant and manages the purchases in the portal. |  | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/overview/page.tsx:56", "has": "Page("}]` | clients/apps/web/src/app/(main)/[organization]/portal/overview/page.tsx:56 |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who reads the public website. |  | `[{"at": "clients/apps/web/src/app/(main)/(website)/(landing)/page.tsx:33", "has": "Page("}]` | clients/apps/web/src/app/(main)/(website)/(landing)/page.tsx:33 |  |  |  |  |  |
| Polar staff | attore | external |  |  | An employee who operates the backoffice, signed in with a Google account. |  | `[{"at": "server/polar/backoffice/auth/endpoints.py:39", "has": "backoffice:auth"}]` | server/polar/backoffice/auth/endpoints.py:39 |  |  |  |  |  |
| Developer | attore | external |  |  | A person who integrates Polar with the CLI, the SDKs or an assistant. |  | `[{"at": "clients/packages/cli/package.json:6", "has": "bin/cli.js"}]` | clients/packages/cli/src/cli.ts |  |  |  |  |  |
| Maintainer | attore | external |  |  | A person who merges code and starts releases of the project. |  | `[{"at": ".github/workflows/deploy.yml:4", "has": "push:"}]` | .github/workflows/deploy.yml:3 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the web app, the backoffice and the sites. |  | `[{"at": "clients/apps/web/package.json:75", "has": "\"next\""}]` | clients/apps/web/package.json:75 |  |  |  |  |  |
| iPhone | dispositivo | external |  |  | The iOS device that runs the mobile app and its widget. |  | `[{"at": "clients/apps/app/package.json:9", "has": "expo run:ios"}]` | clients/apps/app/package.json:9 |  |  |  |  |  |
| Android phone | dispositivo | external |  |  | The Android device that runs the mobile app. |  | `[{"at": "clients/apps/app/package.json:8", "has": "expo run:android"}]` | clients/apps/app/package.json:8 |  |  |  |  |  |
| Developer computer | dispositivo | external |  |  | The macOS, Linux or Windows computer that runs the CLI binary. |  | `[{"at": ".github/workflows/release_cli.yml:231", "has": "polar-darwin-arm64.zip"}]` | .github/workflows/release_cli.yml:231 |  |  |  |  |  |
| Stripe | gateway | external |  |  | Cards, payment intents, refunds, disputes, transfers, payouts, connected accounts, identity checks and tax calculations. |  | `[{"at": "server/polar/integrations/stripe/service.py:355", "has": "PaymentIntent.create_async"}]` | server/polar/integrations/stripe/service.py:62, server/polar/integrations/stripe/endpoints.py:122 | stripe | provider | payment processor, payout rail and identity verification | API calls, client-side elements and webhooks |  |
| Numeral | servizio o API | external |  |  | Calculates and records sales taxes. |  | `[{"at": "server/polar/tax/calculation/numeral.py:178", "has": "api.numeralhq.com"}]` | server/polar/tax/calculation/numeral.py:178 |  | provider | sales tax calculation and records | API calls |  |
| Chargeback Stop | servizio o API | external |  |  | Warns of disputes before the card network opens them. |  | `[{"at": "server/polar/integrations/chargeback_stop/endpoints.py:51", "has": "/webhook"}]` | server/polar/integrations/chargeback_stop/endpoints.py:51 |  | provider | early dispute alerts | signed webhooks |  |
| Resend | servizio o API | external |  |  | Sends the e-mails, reports their delivery and keeps the list of active users. |  | `[{"at": "server/polar/email/sender.py:145", "has": "\"/emails\""}]` | server/polar/email/sender.py:101, server/polar/integrations/resend/client.py:47 | resend | provider | outgoing e-mail and contact list | API calls and webhooks |  |
| Discord | servizio o API | external |  |  | Servers whose membership and roles are granted as a benefit. |  | `[{"at": "server/polar/integrations/discord/client.py:10", "has": "discord.com/api"}]` | server/polar/integrations/discord/client.py:10 | discord | piattaforma di integrazione | community access given as a benefit | OAuth and bot API calls |  |
| GitHub | servizio o API | external |  |  | Repositories granted as a benefit, and the secret scanning that reports leaked tokens. |  | `[{"at": "server/polar/benefit/strategies/github_repository/service.py:144", "has": "async_add_collaborator"}]` | server/polar/integrations/github/client.py:65, server/polar/integrations/github/endpoints.py:15 | github | piattaforma di integrazione | repository access given as a benefit and leaked token alerts | GitHub App API calls and a signed alert |  |
| GitHub OAuth | autenticazione | external |  |  | Signs a merchant in with a GitHub account. |  | `[{"at": "server/polar/auth/endpoints.py:89", "has": "get_github_factor, \"github\""}]` | server/polar/auth/oauth2/github.py:18, server/polar/auth/endpoints.py:89 | github.oauth | provider | sign-in of merchants | OAuth redirect |  |
| Google OAuth | autenticazione | external |  |  | Signs a merchant in with a Google account, and the staff in the backoffice. |  | `[{"at": "server/polar/backoffice/auth/factor.py:15", "has": "accounts.google.com"}]` | server/polar/auth/oauth2/google.py:14, server/polar/backoffice/auth/factor.py:15 | google.oauth | provider | sign-in of merchants and staff | OAuth and OIDC redirects |  |
| Sign in with Apple | autenticazione | external |  |  | Signs a merchant in with an Apple account. |  | `[{"at": "server/polar/auth/endpoints.py:87", "has": "get_apple_factor"}]` | server/polar/auth/oauth2/apple.py:19, server/polar/auth/endpoints.py:87 | apple.signin | provider | sign-in of merchants | OAuth redirect with a POST callback |  |
| Organization identity provider | servizio o API | external |  |  | The OIDC provider that an organization connects for its own members. |  | `[{"at": "server/polar/auth/sso/factor.py:20", "has": "_discovery_endpoint"}]` | server/polar/auth/sso/factor.py:20 |  | piattaforma di integrazione | single sign-on of an organization | OIDC discovery and redirects |  |
| Cloudflare Turnstile | servizio o API | external |  |  | Checks that a sign-in code is asked by a person. |  | `[{"at": "server/polar/auth/turnstile.py:7", "has": "challenges.cloudflare.com"}]` | server/polar/auth/turnstile.py:7 | cloudflare.turnstile | provider | protection of the sign-in forms from bots | page widget and server check |  |
| Slack | servizio o API | external |  |  | Workspaces where a shared channel is a benefit, and the channel that receives the reports of the team. |  | `[{"at": "server/polar/integrations/slack/client.py:13", "has": "slack.com/api"}]` | server/polar/integrations/slack/client.py:13 | slack | piattaforma di integrazione | shared channels given as a benefit and team notifications | OAuth, API calls and events |  |
| Plain | servizio o API | external |  |  | Support desk: threads are created there and it asks Polar for customer cards. |  | `[{"at": "server/polar/integrations/plain/service.py:1829", "has": "core-api.uk.plain.com"}]` | server/polar/integrations/plain/service.py:1829, server/polar/integrations/plain/endpoints.py:17 | plain | provider | customer support desk | API calls and card requests |  |
| Linear | servizio o API | external |  |  | Receives an issue when the amount of a payout does not match. |  | `[{"at": "server/polar/integrations/linear/client.py:10", "has": "api.linear.app"}]` | server/polar/integrations/linear/client.py:10 | linear | provider | issues for payout anomalies | API calls |  |
| PostHog | servizio o API | external |  |  | Product analytics and feature flags. |  | `[{"at": "server/polar/posthog.py:59", "has": "Posthog("}]` | server/polar/posthog.py:59, clients/apps/web/src/app/providers.tsx:23, clients/packages/cli/src/services/telemetry.ts:23, clients/apps/mcp/src/analytics.ts:6 | posthog | provider | product analytics and feature flags | client libraries and capture calls |  |
| Sentry | servizio o API | external |  |  | Collects the errors of the API, the worker, the web app and the mobile app. |  | `[{"at": "server/polar/sentry.py:155", "has": "sentry_sdk.init"}]` | server/polar/sentry.py:155, clients/apps/web/src/instrumentation.ts:15, clients/apps/app/app/_layout.tsx:19 | sentry | provider | error tracking | client libraries |  |
| Logfire | servizio o API | external |  |  | Receives traces and logs of the API and the worker. |  | `[{"at": "server/polar/logfire.py:208", "has": "logfire.configure"}]` | server/polar/logfire.py:208 |  | provider | traces and logs | client library |  |
| Grafana | servizio o API | external |  |  | Grafana Cloud Prometheus: metrics are pushed there and the weekly report reads them. |  | `[{"at": "server/polar/observability/remote_write.py:148", "has": "client.post"}]` | server/polar/observability/remote_write.py:148, server/polar/observability/slo_report/client.py:44 | grafana | provider | metrics store and source of the weekly service report | Prometheus remote write and queries |  |
| Tinybird | database | external |  |  | Hosts the analytics store: events are appended and metrics are queried. |  | `[{"at": "server/polar/integrations/tinybird/client.py:275", "has": "/v0/events"}]` | server/polar/integrations/tinybird/client.py:120, server/docker-compose.yml:111 | tinybird | provider | hosted analytics database | events API, endpoints and ClickHouse protocol |  |
| Pydantic AI Gateway | servizio o API | external |  |  | Gives the language models used by the organization review and by the assistants of the web app. |  | `[{"at": "clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts:18", "has": "gateway-us.pydantic.dev"}]` | clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts:18, server/polar/config.py:324 |  | provider | access to language models | API calls |  |
| Gram | servizio o API | external |  |  | MCP endpoint whose tools the product assistant calls. |  | `[{"at": "clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:284", "has": "GRAM_API_URL"}]` | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:284 |  | provider | tools of the product assistant | MCP over HTTP |  |
| Firecrawl | servizio o API | external |  |  | Reads the website of an organization under review. |  | `[{"at": "server/polar/organization_review/collectors/firecrawl_client.py:52", "has": "AsyncFirecrawl"}]` | server/polar/organization_review/collectors/firecrawl_client.py:52 | firecrawl | provider | scraping of merchant websites | API calls |  |
| Google Drive | servizio o API | external |  |  | Holds the acceptable use policy that the review reads. |  | `[{"at": "server/polar/organization_review/policy.py:16", "has": "drive/v3/files"}]` | server/polar/organization_review/policy.py:16 | google.drive | provider | source of the review policy | export call with a service account |  |
| IPinfo | servizio o API | external |  |  | Gives the file that maps an address to a country. |  | `[{"at": "server/docker/download_ipinfo.sh:7", "has": "ipinfo.io/data/free"}]` | server/docker/download_ipinfo.sh:7 | ipinfo | provider | source of the IP geolocation database | file downloaded at image build |  |
| Expo | servizio o API | external |  |  | Push service of the mobile app and builder of its previews. |  | `[{"at": "server/polar/notifications/tasks/push.py:34", "has": "_push_client.publish"}]` | server/polar/notifications/tasks/push.py:26, clients/apps/app/providers/NotificationsProvider.tsx:58 |  | provider | push notifications and mobile builds | push API and EAS |  |
| Attio | servizio o API | external |  |  | CRM that receives the applications to the startup and design partner programs. |  | `[{"at": "clients/apps/web/src/utils/attio.ts:1", "has": "api.attio.com"}]` | clients/apps/web/src/utils/attio.ts:1 |  | provider | CRM for program applications | API calls |  |
| Mintlify | servizio o API | external |  |  | Hosts the documentation and answers searches on it. |  | `[{"at": "clients/apps/web/src/app/(main)/feedback/question/mintlify.ts:32", "has": "api.mintlify.com"}]` | docs/docs.json, clients/apps/web/src/app/(main)/feedback/question/mintlify.ts:32, vercel.toml:61 | mintlify | provider | documentation hosting and search | site rewrites and search API |  |
| Logo.dev | servizio o API | external |  |  | Gives the logo of a company from its domain. |  | `[{"at": "server/polar/models/customer.py:118", "has": "img.logo.dev"}]` | server/polar/models/customer.py:118 |  | provider | company logos | image addresses |  |
| Gravatar | servizio o API | external |  |  | Gives the avatar of a customer from the e-mail. |  | `[{"at": "server/polar/models/customer.py:116", "has": "gravatar.com/avatar"}]` | server/polar/models/customer.py:116 | gravatar | provider | customer avatars | image addresses |  |
| Merchant server | servizio o API | external |  |  | The merchant's own server: it receives webhooks and calls the API. |  | `[{"at": "server/polar/webhook/tasks.py:169", "has": "webhook_endpoint.url"}]` | server/polar/webhook/tasks.py:169 |  | piattaforma di integrazione | system of the merchant that uses Polar | API calls and signed webhooks |  |
| MCP client | servizio o API | external |  |  | The assistant that connects to the MCP server. |  | `[{"at": "clients/apps/mcp/src/index.ts:29", "has": "MCP_PATH"}]` | clients/apps/mcp/src/index.ts:29 |  | piattaforma di integrazione | assistant that uses Polar's tools | MCP over HTTP |  |
| Source billing platform | servizio o API | external |  |  | The merchant's own Stripe account, from which products, customers and subscriptions are imported. |  | `[{"at": "server/polar/merchant_migration/adapters/stripe.py:185", "has": "StripeClient"}]` | server/polar/merchant_migration/adapters/stripe.py:185 |  | piattaforma di integrazione | source of a merchant migration | one-off import with the merchant's key |  |
| AWS S3 | database | external |  |  | Keeps the files, invoices, receipts and public images; MinIO takes its place in development. |  | `[{"at": "server/polar/integrations/aws/s3/client.py:19", "has": "boto3.client"}]` | server/polar/integrations/aws/s3/client.py:19, terraform/production/aws.tf:85 | aws.s3 | provider | object storage | API calls and presigned addresses |  |
| AWS SQS | coda | external |  |  | Queue of the jobs that run on AWS Lambda. |  | `[{"at": "terraform/modules/aws_task_worker/main.tf:17", "has": "aws_sqs_queue"}]` | server/polar/worker/_sqs.py:82, terraform/modules/aws_task_worker/main.tf:17 | aws.sqs | provider | queue of the allow-listed jobs | API calls and event source |  |
| AWS Lambda | servizio o API | external |  |  | Runs the SQS worker and the image resizer. |  | `[{"at": "terraform/modules/aws_task_worker/main.tf:196", "has": "aws_lambda_function"}]` | terraform/modules/aws_task_worker/main.tf:196, terraform/modules/lambda_edge_resizer/main.tf:61 | aws.lambda | provider | runtime of the queue worker and of the image resizer | function deployments |  |
| AWS CloudFront | servizio o API | external |  |  | Serves the public images and runs the resizer at the edge. |  | `[{"at": ".github/workflows/deploy_image_resizer.yml:64", "has": "aws cloudfront get-distribution-config"}]` | .github/workflows/deploy_image_resizer.yml:64, terraform/modules/cloudfront_distribution | aws.cloudfront | provider | delivery of public images | distribution with a function at the edge |  |
| AWS Kms | servizio o API | external |  |  | Encrypts stored secrets and signs tokens. |  | `[{"at": "server/polar/kit/encryption.py:109", "has": "boto3.client"}]` | server/polar/kit/encryption.py:109, server/polar/kit/signer.py:60 | aws.kms | provider | encryption and signing keys | API calls |  |
| AWS Secrets Manager | servizio o API | external |  |  | Keeps the hash secrets and the settings of the Lambda worker. |  | `[{"at": "server/polar/kit/hash_secrets.py:52", "has": "boto3.client"}]` | server/polar/kit/hash_secrets.py:52, terraform/production/aws.tf:126 | aws.secretsmanager | provider | secret store | API calls |  |
| Amazon GuardDuty | servizio o API | external |  |  | Scans uploaded files for malware and sends the result. |  | `[{"at": "terraform/modules/malware_protection/main.tf:41", "has": "guardduty"}]` | terraform/modules/malware_protection/main.tf:41, server/polar/file/tasks.py:35 |  | provider | malware scan of uploads | event that becomes a job |  |
| Render | servizio o API | external |  |  | Runs the API, the worker services and the scheduler. |  | `[{"at": "terraform/modules/render_service/main.tf:163", "has": "render_web_service"}]` | terraform/modules/render_service/main.tf:163, infra/tailscale/render.yaml:1 | render | provider | hosting of the API and the worker | Terraform and deploy API |  |
| Vercel | servizio o API | external |  |  | Builds and hosts the web app. |  | `[{"at": "terraform/modules/vercel/main.tf:8", "has": "vercel_project"}]` | terraform/modules/vercel/main.tf:8, clients/apps/web/vercel.json:3 | vercel | provider | hosting of the web app | deployments from CI |  |
| PlanetScale | database | external |  |  | Hosts the Postgres database. |  | `[{"at": "terraform/production/planetscale.tf:11", "has": "planetscale"}]` | terraform/production/planetscale.tf:11 | planetscale | provider | hosting of the database | managed Postgres |  |
| Amazon ElastiCache | servizio o API | external |  |  | Hosts Redis. |  | `[{"at": "terraform/modules/aws_redis/main.tf:31", "has": "aws_elasticache_replication_group"}]` | terraform/modules/aws_redis/main.tf:31 |  | provider | hosting of Redis | managed Redis |  |
| Cloudflare | servizio o API | external |  |  | DNS of the domains. |  | `[{"at": "terraform/production/render.tf:177", "has": "cloudflare_dns_record"}]` | terraform/production/render.tf:177, terraform/production/mcp.tf:8 | cloudflare | provider | DNS | Terraform records |  |
| Cloudflare Workers | servizio o API | external |  |  | Runs the MCP server. |  | `[{"at": "terraform/production/mcp.tf:17", "has": "cloudflare_workers_route"}]` | terraform/production/mcp.tf:17, clients/apps/mcp/cloudflare.config.ts | cloudflare.workers | provider | hosting of the MCP server | worker deployment |  |
| Tailscale | servizio o API | external |  |  | Private network through which staff reach the backoffice and the data stores. |  | `[{"at": "infra/tailscale/render.yaml:3", "has": "polar-subnet-router"}]` | infra/tailscale/render.yaml:3, terraform/production/render.tf:160 | tailscale | provider | private network | subnet router |  |
| Github Actions | servizio o API | external |  |  | Runs tests, builds, deployments and releases. |  | `[{"at": ".github/workflows/deploy.yml:1", "has": "Build and Deploy"}]` | .github/workflows/deploy.yml:1 | github.actions | provider | continuous integration and delivery | workflows |  |
| GitHub Container Registry | servizio o API | external |  |  | Keeps the images of the API. |  | `[{"at": ".github/workflows/deploy.yml:227", "has": "Container registry"}]` | .github/workflows/deploy.yml:227, terraform/production/render.tf:6 |  | provider | registry of the API images | image push and pull |  |
| AWS Container Registry | database | external |  |  | Keeps the images of the Lambda worker. |  | `[{"at": ".github/workflows/deploy.yml:316", "has": "amazon-ecr-login"}]` | .github/workflows/deploy.yml:316, terraform/production/aws.tf:30 | aws.ecr | provider | registry of the Lambda images | image push |  |
| npm | servizio o API | external |  |  | Registry of the JavaScript packages. |  | `[{"at": ".github/workflows/sdk-release.yml:129", "has": "npm publish"}]` | .github/workflows/release_packages.yml:42, .github/workflows/sdk-release.yml:129 | npm | provider | registry of the JavaScript packages | publish from CI |  |
| PyPI | servizio o API | external |  |  | Registry of the Python SDK. |  | `[{"at": ".github/workflows/sdk-release.yml:80", "has": "uv publish"}]` | .github/workflows/sdk-release.yml:80 |  | provider | registry of the Python SDK | publish from CI |  |
| IP geolocation database | filesystem | external |  |  | File that maps addresses to countries, read when a checkout opens. |  | `[{"at": "server/polar/config.py:217", "has": "IP_GEOLOCATION_DATABASE_DIRECTORY_PATH"}]` | server/polar/config.py:217, server/Dockerfile:104 |  |  |  |  |  |
| Prometheus metrics folder | filesystem | external |  |  | Temporary folder where the worker processes share their metrics. |  | `[{"at": "server/polar/config.py:97", "has": "WORKER_PROMETHEUS_DIR"}]` | server/polar/config.py:97 |  |  |  |  |  |
| Operating system keyring | filesystem | external |  |  | Keyring of the developer's computer, where the CLI keeps its session. |  | `[{"at": "clients/packages/cli/src/services/credentials.ts:78", "has": "OS keyring"}]` | clients/packages/cli/src/services/credentials.ts:78 |  |  |  |  |  |
| Device secure storage | filesystem | external |  |  | Secure storage of the phone, where the mobile app keeps its session. |  | `[{"at": "clients/apps/app/hooks/storage.ts:48", "has": "SecureStore.setItemAsync"}]` | clients/apps/app/hooks/storage.ts:48 |  |  |  |  |  |
| Web app | applicazione |  | Polar | Browser, Vercel | Next.js application: public website, sign-in, onboarding, merchant dashboard, checkout and customer portal. | clients/apps/web | `[{"at": "clients/apps/web/package.json:2", "has": "\"web\""}]` |  |  |  |  |  |  |
| Website | schermata |  | Web app | Browser | Landing, features, resources, blog, legal pages and the program forms. | clients/apps/web/src/app/(main)/(website) | `[{"at": "clients/apps/web/src/app/(main)/(website)/(landing)/page.tsx:33", "has": "Page("}]` |  |  |  |  |  |  |
| Sign in | schermata |  | Web app | Browser | Sign-in with an e-mail code, an external provider, a second factor or the SSO of an organization. | clients/apps/web/src/app/(main)/auth, clients/apps/web/src/components/Auth, clients/apps/web/src/hooks/auth.ts | `[{"at": "clients/apps/web/src/app/(main)/auth/page.tsx:17", "has": "Page("}]` |  |  |  |  |  |  |
| OAuth authorization | schermata |  | Web app | Browser | Consent screen for an OAuth client such as the mobile app, the CLI or the MCP server. | clients/apps/web/src/app/(main)/oauth2/authorize | `[{"at": "clients/apps/web/src/app/(main)/oauth2/authorize/page.tsx:29", "has": "Page("}]` |  |  |  |  |  |  |
| Agent claim | schermata |  | Web app | Browser | Screen where a merchant claims the identity an agent created. | clients/apps/web/src/app/(main)/agent/claim, clients/apps/web/src/hooks/queries/agents.ts | `[{"at": "clients/apps/web/src/app/(main)/agent/claim/page.tsx:17", "has": "Page("}]` |  |  |  |  |  |  |
| Onboarding | schermata |  | Web app | Browser | Steps that create the first organization: personal, business, product, sandbox. | clients/apps/web/src/app/(main)/onboarding, clients/apps/web/src/components/Onboarding | `[{"at": "clients/apps/web/src/app/(main)/onboarding/start/page.tsx:13", "has": "Page("}]` |  |  |  |  |  |  |
| Description check | servizio o API |  | Web app |  | Route that asks a model whether the business description is acceptable. | clients/apps/web/src/app/(main)/onboarding/validate-description | `[{"at": "clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts:52", "has": "POST"}]` |  |  |  |  |  | POST /onboarding/validate-description |
| Program applications | servizio o API |  | Web app |  | Routes that send the startup and design partner applications to the CRM. | clients/apps/web/src/app/api/startup-program, clients/apps/web/src/app/api/design-partner, clients/apps/web/src/utils/attio.ts | `[{"at": "clients/apps/web/src/app/api/startup-program/route.ts:79", "has": "POST"}]` |  |  |  |  |  | POST /api/startup-program, POST /api/design-partner |
| Feedback assistant | servizio o API |  | Web app |  | Routes that answer a question from the documentation with a model. | clients/apps/web/src/app/(main)/feedback | `[{"at": "clients/apps/web/src/app/(main)/feedback/question/route.ts:106", "has": "POST"}]` |  |  |  |  |  | POST /feedback/question, POST /feedback/question/validate |
| Open graph images | servizio o API |  | Web app |  | Route that draws the preview image of a page. | clients/apps/web/src/app/api/og | `[{"at": "clients/apps/web/src/app/api/og/route.tsx:19", "has": "GET"}]` |  |  |  |  |  | GET /api/og |
| Page guard | autenticazione |  | Web app |  | Proxy that reads the signed-in user, sends guests to sign in and sets the embedding policy. | clients/apps/web/src/proxy.ts | `[{"at": "clients/apps/web/src/proxy.ts:374", "has": "/v1/users/me"}]` |  |  |  |  |  |  |
| Dashboard | schermata |  | Web app | Browser | The merchant's dashboard of one organization. | clients/apps/web/src/app/(main)/dashboard, clients/apps/web/src/components/Dashboard | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:170", "has": "/dashboard/"}]` |  |  |  |  |  |  |
| Overview | schermata |  | Dashboard | Browser | Home of the organization. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/(home) | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:168", "has": "Overview"}]` |  |  |  |  |  |  |
| Catalogue | schermata |  | Dashboard | Browser | Products, their creation, editing and the versions of the catalogue. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/page.tsx, clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/[id], clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/page.tsx, clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/versions, clients/apps/web/src/components/Products, clients/apps/web/src/hooks/queries/products.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:189", "has": "Catalogue"}]` |  |  |  |  |  |  |
| Product assistant | schermata |  | Dashboard | Browser | Chat that creates products. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/page.tsx | `[{"at": "clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/page.tsx:19", "has": "Page("}]` |  |  |  |  |  |  |
| Product assistant route | servizio o API |  | Dashboard |  | Route that runs the models and their tools for the product assistant. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts | `[{"at": "clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:298", "has": "POST"}]` |  |  |  |  |  | POST /dashboard/{organization}/products/new/ai/chat |
| Checkout links | schermata |  | Dashboard | Browser | Links that open a checkout. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/checkout-links, clients/apps/web/src/hooks/queries/checkout_links.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:194", "has": "Checkout Links"}]` |  |  |  |  |  |  |
| Discounts | schermata |  | Dashboard | Browser | Discount codes. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/discounts, clients/apps/web/src/hooks/queries/discounts.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:199", "has": "Discounts"}]` |  |  |  |  |  |  |
| Benefits | schermata |  | Dashboard | Browser | What a purchase gives: license keys, files, Discord, GitHub, Slack, credits, flags. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/benefits, clients/apps/web/src/components/Benefit, clients/apps/web/src/hooks/queries/benefits.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:204", "has": "Benefits"}]` |  |  |  |  |  |  |
| Meters | schermata |  | Dashboard | Browser | Meters that turn events into billable usage. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/meters, clients/apps/web/src/hooks/queries/meters.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:209", "has": "Meters"}]` |  |  |  |  |  |  |
| Customers | schermata |  | Dashboard | Browser | Customers, their members, usage and events; top, at risk and cost rankings. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers, clients/apps/web/src/components/Customer, clients/apps/web/src/hooks/queries/customers.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:217", "has": "Customers"}]` |  |  |  |  |  |  |
| Analytics | schermata |  | Dashboard | Browser | Metrics, events and costs. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/analytics, clients/apps/web/src/hooks/queries/metrics.ts, clients/apps/web/src/hooks/queries/events.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:227", "has": "Analytics"}]` |  |  |  |  |  |  |
| Orders | schermata |  | Dashboard | Browser | Orders, their invoices and refunds. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/page.tsx, clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/[id], clients/apps/web/src/hooks/queries/orders.ts, clients/apps/web/src/hooks/queries/refunds.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:257", "has": "Orders"}]` |  |  |  |  |  |  |
| Subscriptions | schermata |  | Dashboard | Browser | Subscriptions and their changes. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/subscriptions, clients/apps/web/src/hooks/queries/subscriptions.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:262", "has": "Subscriptions"}]` |  |  |  |  |  |  |
| Checkouts | schermata |  | Dashboard | Browser | Checkout sessions. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/checkouts, clients/apps/web/src/hooks/queries/checkouts.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:267", "has": "Checkouts"}]` |  |  |  |  |  |  |
| Disputes | schermata |  | Dashboard | Browser | Disputes and the answer to them. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/disputes, clients/apps/web/src/hooks/queries/disputes.ts, clients/apps/web/src/hooks/queries/supportCases.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:272", "has": "Disputes"}]` |  |  |  |  |  |  |
| Finance | schermata |  | Dashboard | Browser | Income, payouts, taxes and the payout account. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/finance, clients/apps/web/src/components/Finance, clients/apps/web/src/components/Payouts, clients/apps/web/src/components/Accounts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:332", "has": "Finance"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Dashboard | Browser | Organization, members, custom fields, webhooks, SSO, billing plan and migrations. | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings, clients/apps/web/src/components/Settings, clients/apps/web/src/hooks/queries/org.ts, clients/apps/web/src/hooks/queries/webhooks.ts | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:341", "has": "Settings"}]` |  |  |  |  |  |  |
| Account preferences | schermata |  | Dashboard | Browser | Preferences of the signed-in person, OAuth apps and tokens. | clients/apps/web/src/app/(main)/dashboard/account | `[{"at": "clients/apps/web/src/components/Dashboard/navigation.tsx:292", "has": "Preferences"}]` |  |  |  |  |  |  |
| CLI token | schermata |  | Dashboard | Browser | Screen that hands a token over to the CLI. | clients/apps/web/src/app/(main)/dashboard/[organization]/cli/token | `[{"at": "clients/apps/web/src/app/(main)/dashboard/[organization]/cli/token/page.tsx:8", "has": "Page("}]` |  |  |  |  |  |  |
| Checkout page | schermata |  | Web app | Browser | Page where a customer pays, and its confirmation. | clients/apps/web/src/app/(checkout), clients/apps/web/src/components/Checkout | `[{"at": "clients/apps/web/src/app/(checkout)/checkout/[clientSecret]/page.tsx:39", "has": "Page("}]` |  |  |  |  |  |  |
| Embedded payment method | schermata |  | Web app | Browser | Form, embedded in another page, where a customer adds a card. | clients/apps/web/src/app/(embed) | `[{"at": "clients/apps/web/src/app/(embed)/embed/payment-method/page.tsx:49", "has": "Page("}]` |  |  |  |  |  |  |
| Customer portal | schermata |  | Web app | Browser | Where a customer sees orders, subscriptions, benefits, usage, wallet and settings. | clients/apps/web/src/app/(main)/[organization]/portal, clients/apps/web/src/components/CustomerPortal, clients/apps/web/src/hooks/queries/customerPortal.ts | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/overview/page.tsx:56", "has": "Page("}]` |  |  |  |  |  |  |
| Portal sign in | schermata |  | Customer portal | Browser | E-mail and code that open the portal. | clients/apps/web/src/app/(main)/[organization]/portal/request, clients/apps/web/src/app/(main)/[organization]/portal/authenticate | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/request/page.tsx:47", "has": "Page("}]` |  |  |  |  |  |  |
| Portal overview | schermata |  | Customer portal | Browser | Active subscriptions, orders and benefits. | clients/apps/web/src/app/(main)/[organization]/portal/overview, clients/apps/web/src/app/(main)/[organization]/portal/CustomerPortalPage.tsx | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/overview/page.tsx:89", "has": "/v1/customer-portal/subscriptions/"}]` |  |  |  |  |  |  |
| Portal orders | schermata |  | Customer portal | Browser | Orders with invoices, receipts and payment retry. | clients/apps/web/src/app/(main)/[organization]/portal/orders | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/orders/page.tsx:73", "has": "/v1/customer-portal/orders/"}]` |  |  |  |  |  |  |
| Portal subscription | schermata |  | Customer portal | Browser | One subscription: change, cancel, seats. | clients/apps/web/src/app/(main)/[organization]/portal/subscriptions | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/subscriptions/[id]/page.tsx:73", "has": "/v1/customer-portal/subscriptions/{id}"}]` |  |  |  |  |  |  |
| Portal usage and wallet | schermata |  | Customer portal | Browser | Metered usage and prepaid balance. | clients/apps/web/src/app/(main)/[organization]/portal/usage, clients/apps/web/src/app/(main)/[organization]/portal/wallet | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/wallet/page.tsx:73", "has": "/v1/customer-portal/wallets/"}]` |  |  |  |  |  |  |
| Portal settings | schermata |  | Customer portal | Browser | Billing details, payment methods, team, e-mail change. | clients/apps/web/src/app/(main)/[organization]/portal/settings, clients/apps/web/src/app/(main)/[organization]/portal/verify-email | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/settings/page.tsx:71", "has": "/v1/customer-portal/customers/me"}]` |  |  |  |  |  |  |
| Seat claim | schermata |  | Customer portal | Browser | Screen where an invited person claims a seat. | clients/apps/web/src/app/(main)/[organization]/portal/claim | `[{"at": "clients/apps/web/src/app/(main)/[organization]/portal/claim/page.tsx:21", "has": "Page("}]` |  |  |  |  |  |  |
| Mobile app | applicazione |  | Polar | iPhone, Android phone | Expo application for merchants. | clients/apps/app | `[{"at": "clients/apps/app/package.json:2", "has": "@polar-sh/app"}]` |  |  |  |  |  |  |
| Mobile sign in | schermata |  | Mobile app | iPhone, Android phone | Sign-in through the OAuth screen of the web app. | clients/apps/app/app/index.tsx, clients/apps/app/app/oauth, clients/apps/app/auth, clients/apps/app/hooks/oauth.ts | `[{"at": "clients/apps/app/app/index.tsx:16", "has": "App()"}]` |  |  |  |  |  |  |
| Mobile home | schermata |  | Mobile app | iPhone, Android phone | Home and metrics. | clients/apps/app/app/(authenticated)/home, clients/apps/app/app/(authenticated)/metrics | `[{"at": "clients/apps/app/app/(authenticated)/home/index.tsx:39", "has": "Index()"}]` |  |  |  |  |  |  |
| Mobile sales | schermata |  | Mobile app | iPhone, Android phone | Orders, subscriptions and customers. | clients/apps/app/app/(authenticated)/orders, clients/apps/app/app/(authenticated)/subscriptions, clients/apps/app/app/(authenticated)/customers | `[{"at": "clients/apps/app/app/(authenticated)/orders/index.tsx:39", "has": "Index()"}]` |  |  |  |  |  |  |
| Mobile catalogue | schermata |  | Mobile app | iPhone, Android phone | Products and checkout links. | clients/apps/app/app/(authenticated)/products, clients/apps/app/app/(authenticated)/checkout-links | `[{"at": "clients/apps/app/app/(authenticated)/checkout-links/index.tsx:59", "has": "Index()"}]` |  |  |  |  |  |  |
| Mobile finance | schermata |  | Mobile app | iPhone, Android phone | Balance, payouts and withdrawal. | clients/apps/app/app/(authenticated)/finance | `[{"at": "clients/apps/app/app/(authenticated)/finance/index.tsx:21", "has": "Finance()"}]` |  |  |  |  |  |  |
| Mobile notifications and settings | schermata |  | Mobile app | iPhone, Android phone | Notifications, their preferences, settings and the creation of an organization. | clients/apps/app/app/(authenticated)/notifications, clients/apps/app/app/(authenticated)/settings, clients/apps/app/app/(authenticated)/onboarding, clients/apps/app/providers/NotificationsProvider.tsx | `[{"at": "clients/apps/app/app/(authenticated)/notifications/index.tsx:62", "has": "Notifications()"}]` |  |  |  |  |  |  |
| Home screen widget | schermata |  | Mobile app | iPhone | Widget of the iPhone home screen. | clients/apps/app/targets/widget | `[{"at": "clients/apps/app/package.json:23", "has": "EXPO_WIDGET_BUILD"}]` |  |  |  |  |  |  |
| API | servizio o API |  | Polar | Render | FastAPI application with the versioned /v1 routes. | server/polar/app.py, server/polar/api.py, server/polar | `[{"at": "server/polar/app.py:209", "has": "create_app"}]` |  |  |  |  |  |  |
| Authentication API | autenticazione |  | API |  | Sign-in sessions, factors, external providers, SSO and the user session. | server/polar/auth, server/polar/email_update, server/polar/user_organization | `[{"at": "server/polar/auth/endpoints.py:85", "has": "prefix=\"/auth\""}]` |  |  |  |  |  | POST /v1/auth/start, GET /v1/auth/status, GET /v1/auth/complete, POST /v1/auth/email-otp/request, POST /v1/auth/email-otp/verify, POST /v1/auth/totp/verify, POST /v1/auth/backup-codes/verify, GET /v1/auth/logout, GET /v1/auth/github/authorize, GET /v1/auth/google/authorize, GET /v1/auth/apple/authorize, POST /v1/auth/{slug}/start |
| OAuth server | autenticazione |  | API |  | OAuth 2 and OIDC provider for Polar's own and third-party clients. | server/polar/oauth2, server/polar/personal_access_token | `[{"at": "server/polar/oauth2/endpoints/oauth2.py:43", "has": "/oauth2"}]` |  |  |  |  |  | GET /v1/oauth2/authorize, POST /v1/oauth2/consent, POST /v1/oauth2/token, POST /v1/oauth2/revoke, POST /v1/oauth2/introspect, GET /v1/oauth2/userinfo, POST /v1/oauth2/register |
| Agent identity API | autenticazione |  | API |  | Identity that an agent creates and a person claims. | server/polar/agent | `[{"at": "server/polar/agent/endpoints.py:37", "has": "/agent"}]` |  |  |  |  |  | POST /v1/agent/identity, POST /v1/agent/identity/claim, POST /v1/agent/claim, GET /auth.md |
| Organizations API | servizio o API |  | API |  | Organizations, members, tokens, domains, SSO connections, plan and users. | server/polar/organization, server/polar/organization_access_token, server/polar/organization_domain, server/polar/organization_email, server/polar/sso, server/polar/startup_program, server/polar/account, server/polar/account_credit, server/polar/user | `[{"at": "server/polar/organization/endpoints.py:150", "has": "/organizations"}]` |  |  |  |  |  | POST /v1/organizations/, PATCH /v1/organizations/{id}, POST /v1/organizations/{id}/submit-review, POST /v1/organizations/{id}/members/invite, POST /v1/organization-access-tokens/, GET /v1/users/me |
| Organization review | funzionalità |  | API |  | Collects data on an organization and asks a model for a verdict. | server/polar/organization_review | `[{"at": "server/polar/organization_review/analyzer.py:718", "has": "Agent("}]` |  |  |  |  |  |  |
| Catalog API | servizio o API |  | API |  | Products, prices, catalogs, discounts, custom fields and configuration as code. | server/polar/product, server/polar/catalog, server/polar/discount, server/polar/custom_field, server/polar/declarative_config, server/polar/billing_interval | `[{"at": "server/polar/product/endpoints.py:40", "has": "/products"}]` |  |  |  |  |  | POST /v1/products/, PATCH /v1/products/{id}, POST /v1/products/{id}/benefits, POST /v1/discounts/, POST /v1/config/plan, POST /v1/config/apply, POST /v1/catalogs/{id}/publish |
| Benefits API | servizio o API |  | API |  | Benefits, their grants and license keys. | server/polar/benefit, server/polar/license_key | `[{"at": "server/polar/benefit/endpoints.py:41", "has": "/benefits"}]` |  |  |  |  |  | POST /v1/benefits/, GET /v1/benefit-grants/, POST /v1/license-keys/validate, POST /v1/license-keys/activate |
| Checkout API | servizio o API |  | API |  | Checkout sessions, created by a merchant and confirmed by a customer. | server/polar/checkout, server/polar/trial_redemption | `[{"at": "server/polar/checkout/endpoints.py:537", "has": "/checkouts"}]` |  |  |  |  |  | POST /v1/checkouts/, GET /v1/checkouts/client/{client_secret}, PATCH /v1/checkouts/client/{client_secret}, POST /v1/checkouts/client/{client_secret}/confirm, POST /v1/checkouts/client/{client_secret}/cancel-payment |
| Checkout links API | servizio o API |  | API |  | Checkout links and the address that opens them. | server/polar/checkout_link | `[{"at": "server/polar/checkout_link/endpoints.py:33", "has": "/checkout-links"}]` |  |  |  |  |  | POST /v1/checkout-links/, GET /v1/checkout-links/{client_secret}/redirect |
| Sales API | servizio o API |  | API |  | Orders, subscriptions, payments, refunds, disputes and documents. | server/polar/order, server/polar/subscription, server/polar/payment, server/polar/payment_method, server/polar/refund, server/polar/dispute, server/polar/invoice, server/polar/receipt, server/polar/credit_note, server/polar/billing_entry | `[{"at": "server/polar/order/endpoints.py:55", "has": "/orders"}]` |  |  |  |  |  | GET /v1/orders/, POST /v1/orders/{id}/invoice, PATCH /v1/subscriptions/{id}, DELETE /v1/subscriptions/{id}, POST /v1/refunds/, POST /v1/disputes/{id}/accept |
| Customers API | servizio o API |  | API |  | Customers, members, seats, wallets and sessions for the portal. | server/polar/customer, server/polar/member, server/polar/customer_session, server/polar/customer_seat, server/polar/wallet, server/polar/member_session | `[{"at": "server/polar/customer/endpoints.py:61", "has": "/customers"}]` |  |  |  |  |  | POST /v1/customers/, GET /v1/customers/{id}/state, POST /v1/customer-sessions/, POST /v1/customer-seats |
| Customer portal API | servizio o API |  | API |  | Routes a customer uses from the portal. | server/polar/customer_portal, server/polar/customer_email_update | `[{"at": "server/polar/customer_portal/endpoints/__init__.py:19", "has": "/customer-portal"}]` |  |  |  |  |  | POST /v1/customer-portal/customer-session/start, POST /v1/customer-portal/customer-session/email-otp/request, PATCH /v1/customer-portal/subscriptions/{id}, GET /v1/customer-portal/orders/, GET /v1/customer-portal/oauth-accounts/authorize |
| Usage API | servizio o API |  | API |  | Event ingestion, meters and balances. | server/polar/event, server/polar/event_type, server/polar/meter, server/polar/customer_meter, server/polar/reducer | `[{"at": "server/polar/event/endpoints.py:60", "has": "/events"}]` |  |  |  |  |  | POST /v1/events/ingest, GET /v1/events/, POST /v1/meters/, GET /v1/customer-meters/ |
| Outpost API | servizio o API |  | API |  | Configuration, changes and metered usage for the local entitlement cache of the SDKs. | server/polar/outpost | `[{"at": "server/polar/outpost/endpoints.py:25", "has": "/outpost"}]` |  |  |  |  |  | GET /v1/outpost/changes, GET /v1/outpost/configuration, POST /v1/outpost/confirm, POST /v1/outpost/telemetry |
| Metrics API | servizio o API |  | API |  | Business metrics and dashboards. | server/polar/metrics | `[{"at": "server/polar/metrics/endpoints.py:43", "has": "/metrics"}]` |  |  |  |  |  | GET /v1/metrics/, GET /v1/metrics/export, POST /v1/metrics/dashboards |
| Finance API | servizio o API |  | API |  | Ledger, payouts, payout accounts and taxes. | server/polar/payout, server/polar/payout_account, server/polar/transaction, server/polar/tax, server/polar/processor_transaction | `[{"at": "server/polar/payout/endpoints.py:33", "has": "/payouts"}]` |  |  |  |  |  | GET /v1/payouts/estimate, POST /v1/payouts/, POST /v1/payout-accounts/{id}/onboarding-link, GET /v1/transactions/summary, GET /v1/taxes/summary |
| Webhooks API | servizio o API |  | API |  | Endpoints of merchants, deliveries and redelivery. | server/polar/webhook | `[{"at": "server/polar/webhook/endpoints.py:31", "has": "/webhooks"}]` |  |  |  |  |  | POST /v1/webhooks/endpoints, GET /v1/webhooks/deliveries, POST /v1/webhooks/events/{id}/redeliver |
| Files API | servizio o API |  | API |  | Uploads with presigned addresses and downloads. | server/polar/file | `[{"at": "server/polar/file/endpoints.py:38", "has": "/files"}]` |  |  |  |  |  | POST /v1/files/, POST /v1/files/{id}/uploaded, GET /v1/files/{id}/download |
| Support API | servizio o API |  | API |  | Support cases, feedback and the cards of the support desk. | server/polar/support_case, server/polar/feedback, server/polar/integrations/plain | `[{"at": "server/polar/support_case/endpoints.py:51", "has": "/support-cases"}]` |  |  |  |  |  | GET /v1/support-cases/{id}, POST /v1/support-cases/{id}/messages, POST /v1/feedbacks/, POST /v1/integrations/plain/cards |
| Notifications API | servizio o API |  | API |  | In-app notifications and the devices that receive pushes. | server/polar/notifications, server/polar/notification_recipient | `[{"at": "server/polar/notifications/endpoints.py:34", "has": "/notifications"}]` |  |  |  |  |  | GET /v1/notifications, POST /v1/notifications/recipients |
| Live updates | servizio o API |  | API |  | Server-sent events for the dashboard, the checkout, the portal and the CLI. | server/polar/eventstream | `[{"at": "server/polar/eventstream/endpoints.py:20", "has": "/stream"}]` |  |  |  |  |  | GET /v1/stream/user, GET /v1/stream/organizations/{id} |
| Search API | servizio o API |  | API |  | Search across an organization. | server/polar/search | `[{"at": "server/polar/search/endpoints.py:16", "has": "/search"}]` |  |  |  |  |  | GET /v1/search |
| CLI API | servizio o API |  | API |  | Webhook listening and triggering for the CLI. | server/polar/cli | `[{"at": "server/polar/cli/endpoints.py:28", "has": "/cli"}]` |  |  |  |  |  | GET /v1/cli/listen/{id}, GET /v1/cli/events, POST /v1/cli/trigger/{id} |
| Merchant migration API | servizio o API |  | API |  | Import of a merchant from its own Stripe account. | server/polar/merchant_migration | `[{"at": "server/polar/merchant_migration/endpoints.py:71", "has": "/merchant-migrations"}]` |  |  |  |  |  | POST /v1/merchant-migrations/, POST /v1/merchant-migrations/{id}/import, POST /v1/merchant-migrations/{id}/cutover |
| Integration callbacks | servizio o API |  | API |  | Webhooks and OAuth callbacks of Stripe, Discord, GitHub, Slack, Resend, Chargeback Stop and Polar itself. | server/polar/integrations, server/polar/external_event | `[{"at": "server/polar/integrations/stripe/endpoints.py:122", "has": "/webhook"}]` |  |  |  |  |  | POST /v1/integrations/stripe/webhook, POST /v1/integrations/stripe/webhook-connect, POST /v1/integrations/stripe/webhook-account-risk, POST /v1/integrations/resend/webhook, POST /v1/integrations/chargeback-stop/webhook, POST /v1/integrations/polar/webhook, POST /v1/integrations/github/secret-scanning, POST /v1/integrations/slack/events |
| Health check | servizio o API |  | API |  | Health route. | server/polar/health | `[{"at": "server/polar/health/endpoints.py:13", "has": "/healthz"}]` |  |  |  |  |  | GET /healthz |
| Rate limit | funzionalità |  | API |  | Limits on requests by address and subject. | server/polar/rate_limit.py, server/polar/middlewares.py | `[{"at": "server/polar/app.py:221", "has": "rate_limit.get_middleware"}]` |  |  |  |  |  |  |
| Observability | funzionalità |  | API |  | Metrics, traces, errors and product analytics of the back end. | server/polar/observability, server/polar/sentry.py, server/polar/logfire.py, server/polar/posthog.py | `[{"at": "server/polar/app.py:143", "has": "start_remote_write_pusher"}]` |  |  |  |  |  |  |
| Backoffice | applicazione |  | Polar | Browser, Render | Administration panel served by the back end as HTML. | server/polar/backoffice, server/polar/backoffice_user | `[{"at": "server/polar/backoffice/__init__.py:35", "has": "FastAPI("}]` |  |  |  |  |  |  |
| Backoffice sign in | schermata |  | Backoffice | Browser | Sign-in of the staff with Google. | server/polar/backoffice/auth | `[{"at": "server/polar/backoffice/auth/endpoints.py:39", "has": "backoffice:auth"}]` |  |  |  |  |  | GET /backoffice/auth/, GET /backoffice/auth/callback |
| Backoffice organizations | schermata |  | Backoffice | Browser | Organizations, their review and their settings. | server/polar/backoffice/organizations_v2 | `[{"at": "server/polar/backoffice/organizations_v2/endpoints.py:586", "has": "organizations:list"}]` |  |  |  |  |  | GET /backoffice/organizations/, GET /backoffice/organizations/{organization_id} |
| Backoffice users | schermata |  | Backoffice | Browser | Users and their impersonation. | server/polar/backoffice/users, server/polar/backoffice/impersonation | `[{"at": "server/polar/backoffice/users/endpoints.py:216", "has": "users:list"}]` |  |  |  |  |  | GET /backoffice/users/, POST /backoffice/impersonation/start |
| Backoffice sales | schermata |  | Backoffice | Browser | Orders, subscriptions, customers, products and benefits. | server/polar/backoffice/orders, server/polar/backoffice/subscriptions, server/polar/backoffice/customers, server/polar/backoffice/products, server/polar/backoffice/benefits | `[{"at": "server/polar/backoffice/orders/endpoints.py:133", "has": "orders:list"}]` |  |  |  |  |  | GET /backoffice/orders/, GET /backoffice/subscriptions/, GET /backoffice/customers/ |
| Backoffice payouts | schermata |  | Backoffice | Browser | Payouts and payout accounts. | server/polar/backoffice/payouts, server/polar/backoffice/payout_accounts | `[{"at": "server/polar/backoffice/payouts/endpoints.py:151", "has": "payouts:list"}]` |  |  |  |  |  | GET /backoffice/payouts/, GET /backoffice/payout-accounts/ |
| Backoffice support | schermata |  | Backoffice | Browser | Support cases, feedback and merchant migrations. | server/polar/backoffice/support_cases, server/polar/backoffice/feedbacks, server/polar/backoffice/merchant_migrations | `[{"at": "server/polar/backoffice/support_cases/endpoints.py:614", "has": "support_cases:list"}]` |  |  |  |  |  | GET /backoffice/support-cases/, GET /backoffice/feedbacks/, GET /backoffice/merchant-migrations/ |
| Backoffice operations | schermata |  | Backoffice | Browser | Jobs to enqueue, external events to resend, e-mail log and webhooks. | server/polar/backoffice/tasks, server/polar/backoffice/external_events, server/polar/backoffice/email_logs, server/polar/backoffice/webhooks | `[{"at": "server/polar/backoffice/tasks/endpoints.py:20", "has": "tasks:list"}]` |  |  |  |  |  | GET /backoffice/tasks/, GET /backoffice/external-events/, GET /backoffice/email-logs/ |
| Backoffice assets | funzionalità |  | Backoffice |  | Styles and scripts of the backoffice, built with Tailwind and esbuild. | server/polar/backoffice/package.json, server/polar/backoffice/styles.css, server/polar/backoffice/scripts.mjs | `[{"at": "server/polar/backoffice/package.json:2", "has": "backoffice"}]` |  |  |  |  |  |  |
| Worker | altro |  | Polar | Render | Dramatiq workers, the scheduler and the Lambda handler that run the jobs. | server/polar/worker, server/polar/tasks.py | `[{"at": "server/polar/worker/__init__.py:102", "has": "_actor("}]` |  |  |  |  |  |  |
| Scheduler | lavoro a orario |  | Worker | Render | Starts the jobs with a cron trigger and the subscriptions that are due. | server/polar/worker/scheduler.py, server/polar/subscription/scheduler.py | `[{"at": "server/polar/worker/scheduler.py:83", "has": "cron_triggers"}]` |  |  |  |  |  |  |
| Stripe jobs | coda |  | Worker | Redis | Consumers of the stored Stripe events. | server/polar/integrations/stripe/tasks.py, server/polar/integrations/stripe/payment.py | `[{"at": "server/polar/integrations/stripe/tasks.py:111", "has": "stripe.webhook.payment_intent.succeeded"}]` |  |  |  |  |  |  |
| Checkout jobs | coda |  | Worker | Redis | Success, expiry and anonymization of checkouts. | server/polar/checkout/tasks.py | `[{"at": "server/polar/checkout/tasks.py:56", "has": "checkout.success"}]` |  |  |  |  |  |  |
| Order jobs | coda |  | Worker | Redis | Order creation, payment, balance, e-mails and invoices. | server/polar/order/tasks.py | `[{"at": "server/polar/order/tasks.py:111", "has": "order.created"}]` |  |  |  |  |  |  |
| Subscription jobs | coda |  | Worker | Redis | Cycles, reminders, resumes and bulk updates. | server/polar/subscription/tasks.py | `[{"at": "server/polar/subscription/tasks.py:51", "has": "subscription.cycle"}]` |  |  |  |  |  |  |
| Benefit jobs | coda |  | Worker | Redis | Grants, revocations and cycles of benefits. | server/polar/benefit/tasks.py | `[{"at": "server/polar/benefit/tasks.py:127", "has": "benefit.grant"}]` |  |  |  |  |  |  |
| Webhook jobs | coda |  | Worker | Redis | Delivery of webhooks to merchants. | server/polar/webhook/tasks.py | `[{"at": "server/polar/webhook/tasks.py:67", "has": "webhook_event.send"}]` |  |  |  |  |  |  |
| Customer and event jobs | coda |  | Worker | Redis | Ingested events, meter balances and customer state. | server/polar/customer/tasks.py, server/polar/event/tasks.py, server/polar/customer_meter/tasks.py, server/polar/meter/tasks.py, server/polar/customer_seat/tasks.py | `[{"at": "server/polar/event/tasks.py:12", "has": "event.ingested"}]` |  |  |  |  |  |  |
| Analytics jobs | coda |  | Worker | Redis | Events sent to the analytics store. | server/polar/integrations/tinybird/tasks.py | `[{"at": "server/polar/integrations/tinybird/tasks.py:36", "has": "tinybird.ingest"}]` |  |  |  |  |  |  |
| E-mail jobs | coda |  | Worker | Redis | Rendering and sending of e-mails. | server/polar/email | `[{"at": "server/polar/email/tasks.py:30", "has": "email.send"}]` |  |  |  |  |  |  |
| Notification jobs | coda |  | Worker | Redis | Notification e-mails and pushes. | server/polar/notifications/tasks | `[{"at": "server/polar/notifications/tasks/push.py:26", "has": "PushClient()"}]` |  |  |  |  |  |  |
| Payout jobs | coda |  | Worker | Redis | Transfers, held payouts and payout invoices. | server/polar/payout/tasks.py, server/polar/payout_account/tasks.py | `[{"at": "server/polar/payout/tasks.py:49", "has": "payout.transfer"}]` |  |  |  |  |  |  |
| Document jobs | coda |  | Worker | Redis | Invoices and receipts as PDF. | server/polar/receipt/tasks.py, server/polar/invoice | `[{"at": "server/polar/receipt/tasks.py:60", "has": "receipt.render"}]` |  |  |  |  |  |  |
| Organization jobs | coda |  | Worker | Redis | Reviews, offboarding and follow-up of organizations. | server/polar/organization/tasks.py, server/polar/organization_review/tasks.py | `[{"at": "server/polar/organization_review/tasks.py:132", "has": "organization_review.run_agent"}]` |  |  |  |  |  |  |
| Migration jobs | coda |  | Worker | Redis | Precheck, import, card check and cutover of a merchant migration. | server/polar/merchant_migration/tasks.py | `[{"at": "server/polar/merchant_migration/tasks.py:27", "has": "merchant_migration.precheck"}]` |  |  |  |  |  |  |
| Dispute jobs | coda |  | Worker | Redis | Dispute alerts, automatic acceptance and the notice of a prevented chargeback. | server/polar/integrations/chargeback_stop/tasks.py, server/polar/dispute/tasks.py, server/polar/refund/tasks.py | `[{"at": "server/polar/integrations/chargeback_stop/tasks.py:12", "has": "chargeback_stop.webhook.alert.created"}]` |  |  |  |  |  |  |
| Own billing jobs | coda |  | Worker | Redis | Keeps Polar's own customers and plans in Polar. | server/polar/integrations/polar | `[{"at": "server/polar/integrations/polar/tasks.py:43", "has": "polar_self.create_customer"}]` |  |  |  |  |  |  |
| Live update jobs | coda |  | Worker | Redis | Publishes an event on its channels. | server/polar/eventstream/tasks.py | `[{"at": "server/polar/eventstream/tasks.py:6", "has": "eventstream.publish"}]` |  |  |  |  |  |  |
| Feedback and support jobs | coda |  | Worker | Redis | Feedback sent to the support desk and messages of support cases. | server/polar/feedback/tasks.py, server/polar/support_case/tasks.py | `[{"at": "server/polar/feedback/tasks.py:16", "has": "feedback.reply_in_plain"}]` |  |  |  |  |  |  |
| File scan job | coda |  | Worker | AWS SQS | Result of the malware scan of a file. | server/polar/file/tasks.py | `[{"at": "server/polar/file/tasks.py:35", "has": "file.guardduty_scan_result"}]` |  |  |  |  |  |  |
| Event mover | altro |  | Worker |  | Loop that moves staged events into the events. | server/polar/event/mover.py | `[{"at": "server/polar/event/mover.py:81", "has": "move_staged_events"}]` |  |  |  |  |  |  |
| Lambda worker | coda |  | Worker | AWS Lambda, AWS SQS | Runs the jobs that arrive from SQS. | server/polar/worker/aws_lambda.py, server/polar/worker/_sqs.py, server/polar/worker/sqs.py | `[{"at": "server/polar/worker/aws_lambda.py:48", "has": "def handler"}]` |  |  |  |  |  |  |
| Dunning | lavoro a orario |  | Worker |  | Every hour retries the failed payments that are due. | server/polar/order/tasks.py::process_dunning | `[{"at": "server/polar/order/tasks.py:484", "has": "order.process_dunning"}]` |  |  |  |  |  |  |
| Stale payment locks | lavoro a orario |  | Worker |  | Every hour releases the orders whose payment stopped. | server/polar/order/tasks.py::enqueue_stale_payment_locks | `[{"at": "server/polar/order/tasks.py:516", "has": "order.enqueue_stale_payment_locks"}]` |  |  |  |  |  |  |
| Meter billing | lavoro a orario |  | Worker |  | Every fifteen minutes turns events into billing entries. | server/polar/meter/tasks.py | `[{"at": "server/polar/meter/tasks.py:33", "has": "meter.enqueue_billing"}]` |  |  |  |  |  |  |
| Checkout expiry | lavoro a orario |  | Worker |  | Expires open checkouts and anonymizes old ones. | server/polar/checkout/tasks.py::expire_open_checkouts | `[{"at": "server/polar/checkout/tasks.py:114", "has": "checkout.expire_open_checkouts"}]` |  |  |  |  |  |  |
| Renewal and trial reminders | lavoro a orario |  | Worker |  | Every hour finds the renewals, trial ends and expiring cards to announce. | server/polar/subscription/tasks.py, server/polar/payment_method/tasks.py | `[{"at": "server/polar/subscription/tasks.py:243", "has": "subscription.scan_renewal_reminders"}]` |  |  |  |  |  |  |
| Stripe payouts | lavoro a orario |  | Worker |  | Every hour starts the Stripe payouts that are ready. | server/polar/payout/tasks.py::trigger_stripe_payouts | `[{"at": "server/polar/payout/tasks.py:67", "has": "payout.trigger_stripe_payouts"}]` |  |  |  |  |  |  |
| Processor ledger sync | lavoro a orario |  | Worker |  | Every hour reads the Stripe balance transactions, every day the fees. | server/polar/processor_transaction/tasks.py, server/polar/transaction/tasks.py | `[{"at": "server/polar/processor_transaction/tasks.py:7", "has": "processor_transaction.sync_stripe"}]` |  |  |  |  |  |  |
| Organization lifecycle | lavoro a orario |  | Worker |  | Ends snoozes, offboards organizations and cancels their subscriptions. | server/polar/organization/tasks.py | `[{"at": "server/polar/organization/tasks.py:84", "has": "organization.offboard_expired"}]` |  |  |  |  |  |  |
| Dispute auto accept | lavoro a orario |  | Worker |  | Every hour accepts the disputes nobody answered. | server/polar/dispute/tasks.py | `[{"at": "server/polar/dispute/tasks.py:58", "has": "dispute.enqueue_auto_accepts"}]` |  |  |  |  |  |  |
| Own usage report | lavoro a orario |  | Worker |  | Every five minutes reports the ingested events of each organization to Polar itself. | server/polar/integrations/polar/tasks.py | `[{"at": "server/polar/integrations/polar/tasks.py:190", "has": "polar_self.track_event_ingestion"}]` |  |  |  |  |  |  |
| Service level report | lavoro a orario |  | Worker |  | Every Monday posts the service levels. | server/polar/observability/slo_report | `[{"at": "server/polar/observability/slo_report/tasks.py:23", "has": "slo_report.send_weekly"}]` |  |  |  |  |  |  |
| Invariant checks | lavoro a orario |  | Worker |  | Every fifteen minutes checks that the data holds its invariants. | server/polar/observability/invariants | `[{"at": "server/polar/observability/invariants/tasks.py:29", "has": "observability.invariants.enqueue"}]` |  |  |  |  |  |  |
| Cleanup | lavoro a orario |  | Worker |  | Every night deletes expired sessions, codes, tokens, events and logs. | server/polar/auth/tasks.py, server/polar/backoffice/auth/tasks.py, server/polar/oauth2/tasks.py, server/polar/customer_session/tasks.py, server/polar/member_session/tasks.py, server/polar/customer_portal/tasks.py, server/polar/customer_email_update/tasks.py, server/polar/email_update/tasks.py, server/polar/external_event/tasks.py | `[{"at": "server/polar/auth/tasks.py:14", "has": "auth.delete_expired"}]` |  |  |  |  |  |  |
| E-mail templates | funzionalità |  | Polar |  | React templates compiled into a program that renders e-mails. | server/emails | `[{"at": "server/emails/package.json:2", "has": "react-email-pkg"}]` |  |  |  |  |  |  |
| Postgres | database |  | Polar | PlanetScale | Main database, with a read replica. | server/polar/models, server/migrations, server/polar/postgres.py, server/polar/kit/db, server/alembic.ini, server/init-readonly-user.sql | `[{"at": "server/polar/postgres.py:22", "has": "create_async_engine"}]` |  |  |  |  |  |  |
| User | entità |  | Postgres | Postgres | A person who signs in. | server/polar/models/user.py, store:postgres/users | `[{"at": "server/polar/models/user.py:181", "has": "users"}]` |  |  |  |  |  |  |
| User session | entità |  | Postgres | Postgres | A signed-in browser. | server/polar/models/user_session.py, server/polar/models/authentication_session.py, store:postgres/user_sessions | `[{"at": "server/polar/models/user_session.py:25", "has": "user_sessions"}]` |  |  |  |  |  |  |
| OAuth client | entità |  | Postgres | Postgres | An application that asks for access, with its tokens. | server/polar/models/oauth2_client.py, server/polar/models/oauth2_token.py, store:postgres/oauth2_clients | `[{"at": "server/polar/models/oauth2_client.py:27", "has": "oauth2_clients"}]` |  |  |  |  |  |  |
| Organization | entità |  | Postgres | Postgres | A merchant's business. | server/polar/models/organization.py, server/polar/models/user_organization.py, store:postgres/organizations | `[{"at": "server/polar/models/organization.py:543", "has": "organizations"}]` |  |  |  |  |  |  |
| Organization access token | entità |  | Postgres | Postgres | Token with which a merchant's server calls the API. | server/polar/models/organization_access_token.py, store:postgres/organization_access_tokens | `[{"at": "server/polar/models/organization_access_token.py:14", "has": "organization_access_tokens"}]` |  |  |  |  |  |  |
| Organization review record | entità |  | Postgres | Postgres | Verdict on an organization. | server/polar/models/organization_agent_review.py, server/polar/models/organization_review.py, store:postgres/organization_agent_reviews | `[{"at": "server/polar/models/organization_agent_review.py:20", "has": "organization_agent_reviews"}]` |  |  |  |  |  |  |
| Product | entità |  | Postgres | Postgres | What is sold, with its prices. | server/polar/models/product.py, server/polar/models/product_price.py, store:postgres/products | `[{"at": "server/polar/models/product.py:97", "has": "products"}]` |  |  |  |  |  |  |
| Catalog | entità |  | Postgres | Postgres | A version of the catalogue. | server/polar/models/catalog.py, store:postgres/catalogs | `[{"at": "server/polar/models/catalog.py:31", "has": "catalogs"}]` |  |  |  |  |  |  |
| Discount | entità |  | Postgres | Postgres | A price reduction. | server/polar/models/discount.py, store:postgres/discounts | `[{"at": "server/polar/models/discount.py:57", "has": "discounts"}]` |  |  |  |  |  |  |
| Benefit | entità |  | Postgres | Postgres | Something a product gives. | server/polar/models/benefit.py, store:postgres/benefits | `[{"at": "server/polar/models/benefit.py:102", "has": "benefits"}]` |  |  |  |  |  |  |
| Benefit grant | entità |  | Postgres | Postgres | A benefit given to a customer. | server/polar/models/benefit_grant.py, store:postgres/benefit_grants | `[{"at": "server/polar/models/benefit_grant.py:95", "has": "benefit_grants"}]` |  |  |  |  |  |  |
| License key | entità |  | Postgres | Postgres | A key given to a customer. | server/polar/models/license_key.py, store:postgres/license_keys | `[{"at": "server/polar/models/license_key.py:51", "has": "license_keys"}]` |  |  |  |  |  |  |
| Customer record | entità |  | Postgres | Postgres | A buyer of an organization, with the members of its team. | server/polar/models/customer.py, server/polar/models/member.py, store:postgres/customers | `[{"at": "server/polar/models/customer.py:122", "has": "customers"}]` |  |  |  |  |  |  |
| Customer session | entità |  | Postgres | Postgres | Access of a customer to the portal. | server/polar/models/customer_session.py, server/polar/models/member_session.py, store:postgres/member_sessions | `[{"at": "server/polar/models/member_session.py:26", "has": "member_sessions"}]` |  |  |  |  |  |  |
| Checkout | entità |  | Postgres | Postgres | A purchase being made. | server/polar/models/checkout.py, store:postgres/checkouts | `[{"at": "server/polar/models/checkout.py:113", "has": "checkouts"}]` |  |  |  |  |  |  |
| Checkout link | entità |  | Postgres | Postgres | A reusable link to a checkout. | server/polar/models/checkout_link.py, store:postgres/checkout_links | `[{"at": "server/polar/models/checkout_link.py:25", "has": "checkout_links"}]` |  |  |  |  |  |  |
| Subscription | entità |  | Postgres | Postgres | A recurring purchase. | server/polar/models/subscription.py, store:postgres/subscriptions | `[{"at": "server/polar/models/subscription.py:119", "has": "subscriptions"}]` |  |  |  |  |  |  |
| Order | entità |  | Postgres | Postgres | An amount due, with its items. | server/polar/models/order.py, server/polar/models/order_item.py, store:postgres/orders | `[{"at": "server/polar/models/order.py:109", "has": "orders"}]` |  |  |  |  |  |  |
| Payment | entità |  | Postgres | Postgres | An attempt to pay. | server/polar/models/payment.py, store:postgres/payments | `[{"at": "server/polar/models/payment.py:100", "has": "payments"}]` |  |  |  |  |  |  |
| Payment method | entità |  | Postgres | Postgres | A saved card. | server/polar/models/payment_method.py, store:postgres/payment_methods | `[{"at": "server/polar/models/payment_method.py:23", "has": "payment_methods"}]` |  |  |  |  |  |  |
| Refund | entità |  | Postgres | Postgres | Money given back. | server/polar/models/refund.py, store:postgres/refunds | `[{"at": "server/polar/models/refund.py:132", "has": "refunds"}]` |  |  |  |  |  |  |
| Dispute | entità |  | Postgres | Postgres | A payment contested by the customer. | server/polar/models/dispute.py, store:postgres/disputes | `[{"at": "server/polar/models/dispute.py:97", "has": "disputes"}]` |  |  |  |  |  |  |
| Transaction | entità |  | Postgres | Postgres | A line of the ledger. | server/polar/models/transaction.py, server/polar/models/account.py, store:postgres/transactions | `[{"at": "server/polar/models/transaction.py:207", "has": "transactions"}]` |  |  |  |  |  |  |
| Payout | entità |  | Postgres | Postgres | Money sent to a merchant. | server/polar/models/payout.py, server/polar/models/payout_attempt.py, store:postgres/payouts | `[{"at": "server/polar/models/payout.py:50", "has": "payouts"}]` |  |  |  |  |  |  |
| Payout account | entità |  | Postgres | Postgres | The connected account that receives payouts. | server/polar/models/payout_account.py, store:postgres/payout_accounts | `[{"at": "server/polar/models/payout_account.py:28", "has": "payout_accounts"}]` |  |  |  |  |  |  |
| Event | entità |  | Postgres | Postgres | Something a customer did, sent by the merchant or made by Polar. | server/polar/models/event.py, server/polar/models/staged_event.py, store:postgres/events, store:postgres/staged_events | `[{"at": "server/polar/models/event.py:114", "has": "events"}]` |  |  |  |  |  |  |
| Meter | entità |  | Postgres | Postgres | A rule that aggregates events. | server/polar/models/meter.py, store:postgres/meters | `[{"at": "server/polar/models/meter.py:32", "has": "meters"}]` |  |  |  |  |  |  |
| Customer meter | entità |  | Postgres | Postgres | Balance of a meter for a customer. | server/polar/models/customer_meter.py, store:postgres/customer_meters | `[{"at": "server/polar/models/customer_meter.py:27", "has": "customer_meters"}]` |  |  |  |  |  |  |
| Billing entry | entità |  | Postgres | Postgres | Usage or seat to bill at the next cycle. | server/polar/models/billing_entry.py, store:postgres/billing_entry | `[{"at": "server/polar/models/billing_entry.py:40", "has": "billing_entry"}]` |  |  |  |  |  |  |
| Webhook endpoint | entità |  | Postgres | Postgres | Address that a merchant registered. | server/polar/models/webhook_endpoint.py, store:postgres/webhook_endpoints | `[{"at": "server/polar/models/webhook_endpoint.py:79", "has": "webhook_endpoints"}]` |  |  |  |  |  |  |
| Webhook event | entità |  | Postgres | Postgres | A message to a merchant, with its deliveries. | server/polar/models/webhook_event.py, server/polar/models/webhook_delivery.py, store:postgres/webhook_events | `[{"at": "server/polar/models/webhook_event.py:29", "has": "webhook_events"}]` |  |  |  |  |  |  |
| External event | entità |  | Postgres | Postgres | A message received from a service, kept until handled. | server/polar/models/external_event.py, store:postgres/external_events | `[{"at": "server/polar/models/external_event.py:29", "has": "external_events"}]` |  |  |  |  |  |  |
| File | entità |  | Postgres | Postgres | An uploaded file; its content is on S3. | server/polar/models/file.py, store:postgres/files | `[{"at": "server/polar/models/file.py:38", "has": "files"}]` |  |  |  |  |  |  |
| E-mail log | entità |  | Postgres | Postgres | An e-mail sent, with its outcome. | server/polar/models/email_log.py, store:postgres/email_logs | `[{"at": "server/polar/models/email_log.py:19", "has": "email_logs"}]` |  |  |  |  |  |  |
| Notification | entità |  | Postgres | Postgres | A notice to a user. | server/polar/models/notification.py, store:postgres/notifications | `[{"at": "server/polar/models/notification.py:16", "has": "notifications"}]` |  |  |  |  |  |  |
| Feedback | entità |  | Postgres | Postgres | What a user wrote about Polar. | server/polar/models/feedback.py, store:postgres/feedbacks | `[{"at": "server/polar/models/feedback.py:28", "has": "feedbacks"}]` |  |  |  |  |  |  |
| Support case | entità |  | Postgres | Postgres | A conversation between an organization and the staff. | server/polar/models/support_case.py, store:postgres/support_cases | `[{"at": "server/polar/models/support_case.py:115", "has": "support_cases"}]` |  |  |  |  |  |  |
| Merchant migration | entità |  | Postgres | Postgres | An import, with its staged records. | server/polar/models/merchant_migration.py, server/polar/models/merchant_migration_record.py, store:postgres/merchant_migrations | `[{"at": "server/polar/models/merchant_migration.py:68", "has": "merchant_migrations"}]` |  |  |  |  |  |  |
| Processor transaction | entità |  | Postgres | Postgres | Copy of a Stripe balance transaction. | server/polar/models/processor_transaction.py, store:postgres/processor_transactions | `[{"at": "server/polar/models/processor_transaction.py:25", "has": "processor_transactions"}]` |  |  |  |  |  |  |
| Redis | database |  | Polar | Amazon ElastiCache | Queues of the jobs, channels of the live updates, rate limits, locks and caches. | server/polar/redis.py, server/polar/locker.py | `[{"at": "server/polar/redis.py:8", "has": "from redis import"}]` |  |  |  |  |  |  |
| Analytics store | database |  | Polar | Tinybird | Tables, materialized views and endpoints over the events. | server/tinybird | `[{"at": "server/polar/metrics/queries_tinybird.py:34", "has": "metrics_events"}]` |  |  |  |  |  |  |
| Object store | database |  | Polar | AWS S3 | Buckets of private files, public images, invoices and receipts. | server/polar/integrations/aws, server/.minio | `[{"at": "server/polar/integrations/aws/s3/service.py:49", "has": "def upload"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | Polar | Cloudflare Workers | MCP server with tools over the Polar API and the documentation. | clients/apps/mcp | `[{"at": "clients/apps/mcp/src/index.ts:155", "has": "createMcpHandler"}]` |  |  |  |  |  | POST /mcp/{server} |
| CLI | applicazione |  | Polar | Developer computer | Command line: sign-in, API commands, configuration as code, webhook listening. | clients/packages/cli | `[{"at": "clients/packages/cli/package.json:2", "has": "@polar-sh/cli"}]` |  |  |  |  |  |  |
| CLI sign in | schermata |  | CLI | Developer computer | Commands that sign in and out. | clients/packages/cli/src/commands/auth.ts, clients/packages/cli/src/services/oauth.ts | `[{"at": "clients/packages/cli/src/services/oauth.ts:28", "has": "/oauth2/authorize"}]` |  |  |  |  |  |  |
| CLI config commands | schermata |  | CLI | Developer computer | Plan, apply, prune and publish of the catalogue as code. | clients/packages/cli/src/commands/config, clients/packages/cli/src/services/billing-config | `[{"at": "clients/packages/cli/src/services/billing-config/plan.ts:33", "has": "/config/plan"}]` |  |  |  |  |  |  |
| CLI webhook commands | schermata |  | CLI | Developer computer | Listening to webhooks on the local server and triggering them. | clients/packages/cli/src/commands/webhook, clients/packages/cli/src/services/listen.ts, clients/packages/cli/src/services/trigger.ts | `[{"at": "clients/packages/cli/src/services/listen.ts:107", "has": "/cli/listen/"}]` |  |  |  |  |  |  |
| Image resizer | funzionalità |  | Polar | AWS Lambda, AWS CloudFront | Function at the edge that resizes public images. | lambda/image-resizer | `[{"at": "lambda/image-resizer/handler.py:115", "has": "def handler"}]` |  |  |  |  |  |  |
| Embedded checkout | funzionalità |  | Polar |  | Package with the checkout form and the script that embeds it in another site. | clients/packages/checkout | `[{"at": "clients/packages/checkout/package.json:2", "has": "@polar-sh/checkout"}]` |  |  |  |  |  |  |
| API client | funzionalità |  | Polar |  | Typed client generated from the OpenAPI document, used by the web and the mobile app. | clients/packages/client | `[{"at": "clients/packages/client/src/index.ts:14", "has": "createClient"}]` |  |  |  |  |  |  |
| Shared interface packages | altro |  | Polar |  | Components, design system, translations, currencies and shared tool configuration. | clients/packages/ui, clients/packages/orbit, clients/packages/i18n, clients/packages/currency, clients/packages/oxlint-config, clients/packages/typescript-config | `[{"at": "clients/packages/orbit/package.json:2", "has": "@polar-sh/orbit"}]` |  |  |  |  |  |  |
| Runtime library | funzionalità |  | Polar |  | Library for configuration as code and for access checks at run time. | clients/packages/polar | `[{"at": "clients/packages/polar/src/index.ts:15", "has": "RuntimeSDK"}]` |  |  |  |  |  |  |
| Framework adapters | altro |  | Polar |  | Adapters for Next.js, Nuxt, TanStack Start and Better Auth, with example sites. | clients/adapters | `[{"at": "clients/adapters/nextjs/src/index.ts:1", "has": "checkout"}]` |  |  |  |  |  |  |
| SDKs | altro |  | Polar |  | Python and TypeScript clients of the API and the generated CLI commands. | sdk/python, sdk/typescript, sdk/cli-commands | `[{"at": "sdk/typescript/package.json:2", "has": "@polar-sh/sdk"}]` |  |  |  |  |  |  |
| SDK generator | altro |  | Polar |  | Generator of the SDKs from the OpenAPI document, with its end-to-end tests. | sdk/generator, sdk/overlays, sdk/e2e | `[{"at": "sdk/generator/cli.py:19", "has": "openapi"}]` |  |  |  |  |  |  |
| Design system site | applicazione |  | Polar | Browser | Site that shows the Orbit components. | clients/apps/orbit | `[{"at": "clients/apps/orbit/package.json:2", "has": "orbit-playground"}]` |  |  |  |  |  |  |
| Demo app | applicazione |  | Polar | Browser | Example application billed through Polar. | clients/apps/demo-app | `[{"at": "clients/apps/demo-app/package.json:2", "has": "demo-app"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Polar | Browser, Mintlify | Public documentation. | docs | `[{"at": "docs/package.json:2", "has": "polar-docs"}]` |  |  |  |  |  |  |
| Handbook | applicazione |  | Polar | Browser, Mintlify | Handbook of the team. | handbook | `[{"at": "handbook/package.json:2", "has": "polar-handbook"}]` |  |  |  |  |  |  |
| Infrastructure | altro |  | Polar |  | Terraform of the environments and the subnet router. | terraform, infra | `[{"at": "terraform/production/render.tf:67", "has": "module \"production\""}]` |  |  |  |  |  |  |
| Development tooling | altro |  | Polar |  | Development CLI, compose files, seeds, migrations helpers, load tests and code tools. | dev, server/scripts, server/load_tests, server/benchmarks, server/monitoring, clients/scripts | `[{"at": "dev/cli/cli.py:12", "has": "# ///"}]` |  |  |  |  |  |  |
| Delivery workflows | altro |  | Polar | Github Actions | Workflows that test, build, deploy and release. | .github | `[{"at": ".github/workflows/deploy.yml:1", "has": "Build and Deploy"}]` |  |  |  |  |  |  |

## 4. Flows

### E-mail code sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Merchant, Sign in, Authentication API, Cloudflare Turnstile, E-mail jobs, E-mail templates, Resend, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | continue with an e-mail |

**Effects**

| node | what |
| --- | --- |
| User session | the session of the browser |
| Resend | the e-mail with the code |
| Cloudflare Turnstile | the check of the request |
| E-mail templates | the rendered message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Sign in | e-mail address and code | attiva | clients/apps/web/src/components/Auth/EmailOTPForm.tsx:80 | emailOTPRequest.mutateAsync |
| 2 | Sign in | Authentication API | e-mail address, then the code | chiama | clients/apps/web/src/hooks/auth.ts:98 | /v1/auth/email-otp/request |
| 3 | Authentication API | Cloudflare Turnstile | proof that a person asked | chiama | server/polar/auth/turnstile.py:13 | turnstile_client.post |
| 4 | Authentication API | E-mail jobs | the message with the code | attiva | server/polar/auth/factors.py:152 | enqueue_email_template |
| 5 | E-mail jobs | E-mail templates | template name and values | chiama | server/polar/email/tasks.py:47 | render_from_json |
| 6 | E-mail jobs | Resend | rendered e-mail | chiama | server/polar/email/sender.py:145 | "/emails" |
| 7 | Authentication API | User session | new session | scrive | server/polar/auth/service.py:146 | session.add(user_session) |

### External provider sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Merchant, Sign in, Authentication API, GitHub OAuth, Google OAuth, Sign in with Apple, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | continue with a provider |

**Effects**

| node | what |
| --- | --- |
| User session | the session of the browser |
| GitHub OAuth | the profile asked |
| Google OAuth | the profile asked |
| Sign in with Apple | the profile asked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Sign in | chosen provider | attiva | clients/apps/web/src/app/(main)/auth/page.tsx:17 | Page( |
| 2 | Sign in | Authentication API | redirect to the authorize route | chiama | clients/apps/web/src/utils/auth.ts:16 | /v1/auth/github/authorize |
| 3 | Authentication API | GitHub OAuth | authorization request and code | chiama | server/polar/auth/endpoints.py:89 | get_github_factor |
| 4 | Authentication API | Google OAuth | authorization request and code | chiama | server/polar/auth/endpoints.py:91 | get_google_factor |
| 5 | Authentication API | Sign in with Apple | authorization request and code | chiama | server/polar/auth/endpoints.py:87 | get_apple_factor |
| 6 | Authentication API | User session | new session | scrive | server/polar/auth/service.py:146 | session.add(user_session) |

### Organization single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Authentication API, Organization identity provider, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | sign in to an organization |

**Effects**

| node | what |
| --- | --- |
| User session | the session of the browser |
| Organization identity provider | the identity asked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Authentication API | organization to enter | chiama | clients/apps/web/src/components/Auth/OrgAuth.tsx:58 | /v1/auth/{slug}/start |
| 2 | Authentication API | Organization identity provider | authorization code | chiama | server/polar/auth/sso/endpoints.py:229 | factor.callback |
| 3 | Authentication API | User session | session scoped to the organization | scrive | server/polar/auth/service.py:146 | session.add(user_session) |

### Second factor check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Merchant, Sign in, Authentication API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | code typed |

**Effects**

| node | what |
| --- | --- |
| Authentication API | the factor is recorded on the authentication session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Sign in | code of the authenticator or backup code | attiva | clients/apps/web/src/app/(main)/auth/totp/page.tsx:12 | Page() |
| 2 | Sign in | Authentication API | the code | chiama | clients/apps/web/src/hooks/auth.ts:112 | /v1/auth/totp/verify |

### Mobile sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Merchant, Mobile sign in, OAuth authorization, OAuth server, OAuth client, Device secure storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | sign in on the phone |

**Effects**

| node | what |
| --- | --- |
| Device secure storage | the stored session |
| OAuth client | the token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Mobile sign in | sign-in request | attiva | clients/apps/app/hooks/oauth.ts:51 | promptAsync |
| 2 | Mobile sign in | OAuth authorization | authorization request | chiama | clients/apps/app/auth/oauthConfig.ts:4 | /oauth2/authorize |
| 3 | OAuth authorization | OAuth server | client and scopes to approve | chiama | clients/apps/web/src/app/(main)/oauth2/authorize/page.tsx:19 | fetch(url |
| 4 | Mobile sign in | OAuth server | authorization code | chiama | clients/apps/app/hooks/oauth.ts:61 | exchangeCodeAsync |
| 5 | OAuth server | OAuth client | access and refresh token | scrive | server/polar/oauth2/authorization_server.py:435 | session.add(oauth2_token) |
| 6 | Mobile sign in | Device secure storage | session | scrive | clients/apps/app/hooks/storage.ts:48 | setItemAsync |

### CLI sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Developer, CLI sign in, OAuth authorization, OAuth server, Operating system keyring |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | polar login |

**Effects**

| node | what |
| --- | --- |
| Operating system keyring | the stored session |
| OAuth server | the tokens issued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI sign in | login command | attiva | clients/packages/cli/package.json:6 | bin/cli.js |
| 2 | CLI sign in | OAuth authorization | authorization request in the browser | chiama | clients/packages/cli/src/services/oauth.ts:28 | /oauth2/authorize |
| 3 | OAuth authorization | OAuth server | approved scopes | chiama | clients/apps/web/src/app/(main)/oauth2/authorize/page.tsx:19 | fetch(url |
| 4 | CLI sign in | OAuth server | authorization code | chiama | clients/packages/cli/src/services/oauth.ts:132 | /oauth2/token |
| 5 | CLI sign in | Operating system keyring | session | scrive | clients/packages/cli/src/services/credentials.ts:49 | write: (environment, session) |

### Portal sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Customer, Portal sign in, Customer portal API, Cloudflare Turnstile, E-mail jobs, Resend, Customer session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Customer | e-mail typed in the portal |

**Effects**

| node | what |
| --- | --- |
| Customer session | access to the portal |
| Resend | the e-mail with the code |
| Cloudflare Turnstile | the check of the request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Portal sign in | e-mail address and code | attiva | clients/apps/web/src/app/(main)/[organization]/portal/request/page.tsx:47 | Page( |
| 2 | Portal sign in | Customer portal API | e-mail address, then the code | chiama | clients/apps/web/src/hooks/queries/customerPortal.ts:146 | customer-session/email-otp/request |
| 3 | Customer portal API | Cloudflare Turnstile | proof that a person asked | chiama | server/polar/customer_portal/auth/endpoints.py:93 | verify_turnstile |
| 4 | Customer portal API | E-mail jobs | the message with the code | attiva | server/polar/customer_portal/service/customer_session.py:129 | enqueue_email_template |
| 5 | E-mail jobs | Resend | rendered e-mail | chiama | server/polar/email/sender.py:145 | "/emails" |
| 6 | Customer portal API | Customer session | new session of the member | scrive | server/polar/customer_portal/auth/endpoints.py:180 | create_member_session |

### Agent identity claim

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Merchant, Agent claim, Agent identity API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | confirm the claim |

**Effects**

| node | what |
| --- | --- |
| Agent identity API | the identity belongs to the merchant |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Agent claim | confirmation | attiva | clients/apps/web/src/app/(main)/agent/claim/page.tsx:17 | Page( |
| 2 | Agent claim | Agent identity API | claim of the identity | chiama | clients/apps/web/src/hooks/queries/agents.ts:35 | /v1/agent/claim |

### Leaked token revocation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | GitHub, Integration callbacks, OAuth server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | GitHub | POST /v1/integrations/github/secret-scanning |

**Effects**

| node | what |
| --- | --- |
| OAuth server | the secret is revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Integration callbacks | signed alert with the leaked tokens | chiama | server/polar/integrations/github/endpoints.py:15 | /secret-scanning |
| 2 | Integration callbacks | OAuth server | token to revoke | chiama | server/polar/integrations/github/service/secret_scanning.py:78 | oauth2_client_service |

### Organization creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Merchant, Onboarding, Description check, Pydantic AI Gateway, Organizations API, Organization, Own billing jobs, Customers API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | finish the onboarding |

**Effects**

| node | what |
| --- | --- |
| Organization | the organization saved |
| Customers API | Polar's own customer |
| Pydantic AI Gateway | the verdict on the description |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Onboarding | business details | attiva | clients/apps/web/src/app/(main)/onboarding/business/page.tsx:5 | Page() |
| 2 | Onboarding | Description check | business description | chiama | clients/apps/web/src/hooks/useAupValidation.ts:47 | /onboarding/validate-description |
| 3 | Description check | Pydantic AI Gateway | description and policy | chiama | clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts:84 | openai( |
| 4 | Onboarding | Organizations API | new organization | chiama | clients/apps/web/src/hooks/queries/org.ts:101 | /v1/organizations/ |
| 5 | Organizations API | Organization | new organization | scrive | server/polar/organization/service.py:515 | repository.create |
| 6 | Organizations API | Own billing jobs | organization to bill | attiva | server/polar/organization/service.py:554 | enqueue_create_customer |
| 7 | Own billing jobs | Customers API | customer that stands for the organization | chiama | server/polar/integrations/polar/client.py:187 | customers.create |

### Organization review

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Merchant, Settings, Organizations API, Organization jobs, Organization review, Firecrawl, Google Drive, Pydantic AI Gateway, Organization review record, Organization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | submit for review |

**Effects**

| node | what |
| --- | --- |
| Organization | its status |
| Organization review record | the verdict saved |
| Firecrawl | the pages read |
| Pydantic AI Gateway | the report asked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Settings | request of review | attiva | clients/apps/web/src/hooks/queries/org.ts:384 | submit-review |
| 2 | Settings | Organizations API | request of review | chiama | clients/apps/web/src/hooks/queries/org.ts:384 | submit-review |
| 3 | Organizations API | Organization jobs | organization to review | attiva | server/polar/organization/service.py:753 | organization_review.run_agent |
| 4 | Organization jobs | Organization review | organization to review | chiama | server/polar/organization_review/tasks.py:205 | run_organization_review |
| 5 | Organization review | Firecrawl | website to read | chiama | server/polar/organization_review/collectors/firecrawl_client.py:61 | _get_client() |
| 6 | Google Drive | Organization review | policy document | legge | server/polar/organization_review/policy.py:72 | client.get |
| 7 | Organization review | Pydantic AI Gateway | collected data | chiama | server/polar/organization_review/analyzer.py:761 | self.agent.run |
| 8 | Organization jobs | Organization review record | verdict | scrive | server/polar/organization_review/tasks.py:123 | save_agent_review |
| 9 | Organization jobs | Organization | status | scrive | server/polar/organization_review/tasks.py:311 | set_status |

### Product creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Merchant, Catalogue, Catalog API, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | create product |

**Effects**

| node | what |
| --- | --- |
| Product | the product saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Catalogue | name, prices, benefits | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/page.tsx:12 | Page( |
| 2 | Catalogue | Catalog API | new product | chiama | clients/apps/web/src/hooks/queries/products.ts:115 | api.POST('/v1/products/' |
| 3 | Catalog API | Product | new product | scrive | server/polar/product/service.py:353 | repository.create |

### Product creation with the assistant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Merchant, Product assistant, Product assistant route, Pydantic AI Gateway, Gram |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | message to the assistant |

**Effects**

| node | what |
| --- | --- |
| Gram | the tools called |
| Pydantic AI Gateway | the answer asked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Product assistant | request in words | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/page.tsx:19 | Page( |
| 2 | Product assistant | Product assistant route | messages | chiama | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/AIProductChat.tsx:28 | /dashboard/ |
| 3 | Product assistant route | Pydantic AI Gateway | messages and tools | chiama | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:359 | generateObject |
| 4 | Product assistant route | Gram | tool calls with the merchant's token | chiama | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:291 | experimental_createMCPClient |

### Catalogue as code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, CLI config commands, Catalog API, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | polar config apply |

**Effects**

| node | what |
| --- | --- |
| Product | the catalogue as the file says |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI config commands | configuration file | attiva | clients/packages/cli/package.json:6 | bin/cli.js |
| 2 | CLI config commands | Catalog API | configuration to plan | chiama | clients/packages/cli/src/services/billing-config/plan.ts:33 | /config/plan |
| 3 | Catalog API | Product | products to create or change | scrive | server/polar/declarative_config/endpoints.py:253 | declarative_config_service.apply |

### Checkout link opening

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Customer, Checkout links API, Checkout API, IP geolocation database, Checkout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Customer | GET /v1/checkout-links/{client_secret}/redirect |

**Effects**

| node | what |
| --- | --- |
| Checkout | the checkout, to which the browser is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Checkout links API | opened link | chiama | server/polar/checkout_link/endpoints.py:205 | /redirect |
| 2 | Checkout links API | Checkout API | products of the link | chiama | server/polar/checkout_link/endpoints.py:260 | checkout_link_create |
| 3 | IP geolocation database | Checkout API | country of the address | legge | server/polar/checkout/ip_geolocation.py:48 | def get_client |
| 4 | Checkout API | Checkout | new checkout | scrive | server/polar/checkout/service.py:1057 | session.add(checkout) |

### Checkout creation by the merchant's server

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Merchant server, Checkout API, Checkout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Merchant server | POST /v1/checkouts/ |

**Effects**

| node | what |
| --- | --- |
| Checkout | the checkout saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant server | Checkout API | products and customer | chiama | server/polar/checkout/endpoints.py:168 | inner_router.post |
| 2 | Checkout API | Checkout | new checkout | scrive | server/polar/checkout/service.py:741 | session.add(checkout) |

### Purchase

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale, operativo |
| nodes | Customer, Checkout page, Embedded checkout, Checkout API, Numeral, Stripe, Checkout, Integration callbacks, External event, Stripe jobs, Payment, Checkout jobs, Subscription, Order, Order jobs, Benefit jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Customer | pay |
| rotta | Stripe | POST /v1/integrations/stripe/webhook |

**Effects**

| node | what |
| --- | --- |
| Order | the order of the purchase |
| Subscription | the subscription |
| Payment | the payment saved |
| Benefit jobs | benefits being given |
| Order jobs | follow-up of the order |
| Numeral | the tax computed |
| Checkout | confirmed |
| External event | the event kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Checkout page | billing details and card | attiva | clients/apps/web/src/app/(checkout)/checkout/[clientSecret]/page.tsx:39 | Page( |
| 2 | Checkout page | Embedded checkout | checkout to pay | usa | clients/apps/web/src/components/Checkout/Checkout.tsx:31 | @polar-sh/checkout/providers |
| 3 | Embedded checkout | Stripe | card | chiama | clients/packages/checkout/src/components/CheckoutForm.tsx:871 | loadStripe( |
| 4 | Embedded checkout | Checkout API | confirmation of the payment | chiama | clients/packages/checkout/src/providers/CheckoutProvider.tsx:104 | /confirm |
| 5 | Checkout API | Numeral | amount and address | chiama | server/polar/tax/calculation/numeral.py:251 | /tax/calculations |
| 6 | Checkout API | Stripe | payment intent | chiama | server/polar/checkout/service.py:1403 | stripe_service.create_payment_intent |
| 7 | Checkout API | Checkout | confirmed status | scrive | server/polar/checkout/service.py:1449 | CheckoutStatus.confirmed |
| 8 | Stripe | Integration callbacks | event of the charge | chiama | server/polar/integrations/stripe/endpoints.py:122 | /webhook |
| 9 | Integration callbacks | External event | received event | scrive | server/polar/external_event/repository.py:56 | pg_insert(ExternalEvent) |
| 10 | Integration callbacks | Stripe jobs | event to handle | attiva | server/polar/external_event/service.py:52 | enqueue_job(task_name |
| 11 | External event | Stripe jobs | event to handle | legge | server/polar/integrations/stripe/tasks.py:118 | handle_stripe |
| 12 | Stripe jobs | Payment | charge | scrive | server/polar/integrations/stripe/payment.py:215 | upsert_from_stripe_charge |
| 13 | Stripe jobs | Checkout jobs | paid checkout | attiva | server/polar/integrations/stripe/payment.py:246 | checkout.success |
| 14 | Checkout jobs | Subscription | new subscription | scrive | server/polar/checkout/service.py:1503 | create_or_update_from_checkout |
| 15 | Checkout jobs | Order | new order | scrive | server/polar/checkout/service.py:1516 | create_from_checkout_one_time |
| 16 | Checkout jobs | Benefit jobs | benefits to give | attiva | server/polar/order/service.py:643 | benefit.enqueue_benefits_grants |
| 17 | Checkout jobs | Order jobs | new order | attiva | server/polar/order/service.py:3057 | order.created |

### Order confirmation

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Order jobs, Notification, Notification jobs, E-mail jobs, Expo, Resend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Order jobs | order.confirmation_email and order.admin_notification |

**Effects**

| node | what |
| --- | --- |
| Resend | e-mails sent |
| Expo | pushes sent |
| Notification | the notice in the app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order jobs | Notification | notice of the sale | scrive | server/polar/notifications/service.py:67 | session.add(notification) |
| 2 | Order jobs | Notification jobs | notice to send | attiva | server/polar/notifications/service.py:69 | notifications.send |
| 3 | Order jobs | E-mail jobs | confirmation to the customer | attiva | server/polar/order/service.py:2739 | enqueue_email_template |
| 4 | Notification jobs | E-mail jobs | notice by e-mail | attiva | server/polar/notifications/tasks/email.py:27 | enqueue_email_template |
| 5 | Notification jobs | Expo | push | chiama | server/polar/notifications/tasks/push.py:34 | _push_client.publish |
| 6 | E-mail jobs | Resend | e-mails | chiama | server/polar/email/sender.py:145 | "/emails" |

### Subscription renewal

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Scheduler, Subscription jobs, Subscription, Order jobs, Billing entry, Order, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | a subscription reaches the end of its period |

**Effects**

| node | what |
| --- | --- |
| Order | the order of the cycle |
| Stripe | the payment asked |
| Subscription | the new period |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subscription | Scheduler | subscriptions that are due | legge | server/polar/subscription/scheduler.py:77 | def get_due_jobs |
| 2 | Scheduler | Subscription jobs | subscription to cycle | attiva | server/polar/subscription/scheduler.py:119 | actor.send |
| 3 | Subscription jobs | Subscription | new period | scrive | server/polar/subscription/tasks.py:103 | subscription_service |
| 4 | Subscription jobs | Order jobs | cycle to bill | attiva | server/polar/subscription/service.py:1396 | order.create_subscription_order |
| 5 | Billing entry | Order jobs | entries to bill | legge | server/polar/order/service.py:1450 | create_order_items_from_pending |
| 6 | Order jobs | Order | new order | scrive | server/polar/order/service.py:1574 | repository.create |
| 7 | Order jobs | Stripe | payment with the saved card | chiama | server/polar/order/service.py:1936 | stripe_service.create_payment_intent |

### Failed payment retry

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Dunning, Order jobs, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dunning | every hour |

**Effects**

| node | what |
| --- | --- |
| Stripe | the payment asked again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dunning | Order jobs | order due for a retry | attiva | server/polar/order/tasks.py:495 | order.process_dunning_order |
| 2 | Order jobs | Stripe | payment with the saved card | chiama | server/polar/order/service.py:1936 | stripe_service.create_payment_intent |

### Stale payment recovery

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Stale payment locks, Order jobs, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stale payment locks | every hour |

**Effects**

| node | what |
| --- | --- |
| Order | the order is no longer locked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stale payment locks | Order jobs | order whose payment stopped | attiva | server/polar/order/tasks.py:524 | order.process_stale_payment_lock |
| 2 | Order jobs | Order | failure of the payment | scrive | server/polar/order/tasks.py:568 | handle_payment_failure |

### Subscription change by the customer

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Customer, Portal subscription, Customer portal API, Subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Customer | change or cancel |

**Effects**

| node | what |
| --- | --- |
| Subscription | the change saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Portal subscription | new plan, seats or cancellation | attiva | clients/apps/web/src/app/(main)/[organization]/portal/subscriptions/[id]/page.tsx:49 | Page( |
| 2 | Portal subscription | Customer portal API | change | chiama | clients/apps/web/src/hooks/queries/customerPortal.ts:446 | /v1/customer-portal/subscriptions/{id} |
| 3 | Customer portal API | Subscription | change | scrive | server/polar/customer_portal/endpoints/subscription.py:305 | customer_subscription_service.update |

### Subscription change by the merchant

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Merchant, Subscriptions, Sales API, Subscription, Webhook event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | change the subscription |

**Effects**

| node | what |
| --- | --- |
| Subscription | the change saved |
| Webhook event | the notice to send |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Subscriptions | change or cancellation | attiva | clients/apps/web/src/components/Dashboard/navigation.tsx:262 | Subscriptions |
| 2 | Subscriptions | Sales API | change | chiama | clients/apps/web/src/hooks/queries/subscriptions.ts:97 | /v1/subscriptions/{id} |
| 3 | Sales API | Subscription | change | scrive | server/polar/subscription/service.py:3180 | session.add(subscription) |
| 4 | Sales API | Webhook event | notice of the change | scrive | server/polar/subscription/service.py:3928 | webhook_service.send |

### Renewal reminder

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Renewal and trial reminders, Subscription jobs, E-mail jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renewal and trial reminders | every hour |

**Effects**

| node | what |
| --- | --- |
| E-mail jobs | the reminder to send |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Renewal and trial reminders | Subscription jobs | subscription to announce | attiva | server/polar/subscription/tasks.py:259 | subscription.send_renewal_reminder |
| 2 | Subscription jobs | E-mail jobs | reminder | attiva | server/polar/subscription/service.py:4700 | enqueue_email_template |

### Benefit delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Benefit jobs, Benefit grant, License key, Discord, GitHub, Slack, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Benefit jobs | benefit.grant |

**Effects**

| node | what |
| --- | --- |
| Benefit grant | the benefit is given |
| License key | the key |
| Discord | the role |
| GitHub | the invitation |
| Slack | the channel |
| Event | the credits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Benefit jobs | Benefit grant | grant | scrive | server/polar/benefit/grant/service.py:215 | session.add(grant) |
| 2 | Benefit jobs | License key | new key | scrive | server/polar/benefit/strategies/license_keys/service.py:48 | customer_grant |
| 3 | Benefit jobs | Discord | member and role | chiama | server/polar/integrations/discord/service.py:42 | bot_client.add_member |
| 4 | Benefit jobs | GitHub | collaborator | chiama | server/polar/benefit/strategies/github_repository/service.py:144 | async_add_collaborator |
| 5 | Benefit jobs | Slack | shared channel | chiama | server/polar/benefit/strategies/slack_shared_channel/service.py:582 | conversations_create |
| 6 | Benefit jobs | Event | credits | scrive | server/polar/benefit/strategies/meter_credit/service.py:80 | event_service.create_event |

### Connection of a customer's account

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Customer, Portal overview, Customer portal API, Discord, GitHub, Benefit grant |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Customer | connect an account |

**Effects**

| node | what |
| --- | --- |
| Benefit grant | the account to grant |
| Discord | the profile read |
| GitHub | the profile read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Portal overview | account to connect | attiva | clients/apps/web/src/app/(main)/[organization]/portal/overview/page.tsx:56 | Page( |
| 2 | Portal overview | Customer portal API | redirect | chiama | clients/apps/web/src/components/Benefit/BenefitGrant.tsx:157 | oauth-accounts/authorize |
| 3 | Customer portal API | Discord | authorization code | chiama | server/polar/customer_portal/endpoints/oauth_accounts.py:44 | discord_user_client |
| 4 | Customer portal API | GitHub | authorization code | chiama | server/polar/customer_portal/endpoints/oauth_accounts.py:41 | GitHubOAuth2 |
| 5 | Customer portal API | Benefit grant | connected account | scrive | server/polar/customer_portal/endpoints/oauth_accounts.py:315 | session.add(grant) |

### Usage event ingestion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Merchant server, Usage API, Event, Customer and event jobs, Customer meter, Analytics jobs, Analytics store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Merchant server | POST /v1/events/ingest |

**Effects**

| node | what |
| --- | --- |
| Event | the events saved |
| Customer meter | the balance |
| Analytics store | the events copied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant server | Usage API | events | chiama | server/polar/event/endpoints.py:430 | /ingest |
| 2 | Usage API | Event | events | scrive | server/polar/event/service.py:1124 | repository.insert_batch |
| 3 | Usage API | Customer and event jobs | ingested events | attiva | server/polar/event/service.py:1143 | enqueue_events |
| 4 | Customer and event jobs | Customer meter | new balance | scrive | server/polar/customer_meter/service.py:233 | repository.update(customer_meter) |
| 5 | Customer and event jobs | Analytics jobs | events to copy | attiva | server/polar/event/service.py:1299 | tinybird.ingest |
| 6 | Analytics jobs | Analytics store | events | scrive | server/polar/integrations/tinybird/service.py:362 | client.ingest |

### Staged event move

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Event mover, Event, Customer and event jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Event mover | loop of the mover |

**Effects**

| node | what |
| --- | --- |
| Event | events in their table |
| Customer and event jobs | jobs queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event mover | Event | staged events | scrive | server/polar/event/mover.py:81 | move_staged_events |
| 2 | Event mover | Customer and event jobs | moved events | attiva | server/polar/event/service.py:1195 | enqueue_events |

### Usage billing

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Meter billing, Event, Billing entry, Subscription jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Meter billing | every fifteen minutes |

**Effects**

| node | what |
| --- | --- |
| Billing entry | usage to bill at the next cycle |
| Subscription jobs | amounts to update |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event | Meter billing | events since the last run | legge | server/polar/meter/tasks.py:65 | create_billing_entries |
| 2 | Meter billing | Billing entry | usage to bill | scrive | server/polar/meter/service.py:669 | billing_entry_repository.create |
| 3 | Meter billing | Subscription jobs | subscription whose meters change | attiva | server/polar/meter/service.py:743 | subscription.update_meters |

### Webhook delivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Sales API, Webhook event, Webhook jobs, Merchant server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Sales API | an order or a subscription changes |

**Effects**

| node | what |
| --- | --- |
| Merchant server | the message received |
| Webhook event | the delivery kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sales API | Webhook event | message to the endpoint | scrive | server/polar/order/service.py:2936 | webhook_service.send |
| 2 | Sales API | Webhook jobs | message to send | attiva | server/polar/webhook/service.py:968 | webhook_event.send |
| 3 | Webhook jobs | Merchant server | signed message | chiama | server/polar/webhook/tasks.py:168 | client.post |
| 4 | Webhook jobs | Webhook event | delivery and its result | scrive | server/polar/webhook/tasks.py:154 | WebhookDelivery( |

### Webhook redelivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Merchant, Settings, Webhooks API, Webhook jobs, Merchant server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | redeliver |

**Effects**

| node | what |
| --- | --- |
| Merchant server | the message received again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Settings | event to resend | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/webhooks/page.tsx:12 | Page( |
| 2 | Settings | Webhooks API | event to resend | chiama | clients/apps/web/src/hooks/queries/webhooks.ts:50 | /redeliver |
| 3 | Webhooks API | Webhook jobs | event to resend | attiva | server/polar/webhook/service.py:408 | webhook_event.send |
| 4 | Webhook jobs | Merchant server | signed message | chiama | server/polar/webhook/tasks.py:168 | client.post |

### Refund

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Merchant, Orders, Sales API, Stripe, Refund |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | refund the order |

**Effects**

| node | what |
| --- | --- |
| Refund | the refund saved |
| Stripe | the money given back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Orders | amount to give back | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/[id]/page.tsx:13 | Page( |
| 2 | Orders | Sales API | refund | chiama | clients/apps/web/src/hooks/queries/refunds.ts:20 | /v1/refunds/ |
| 3 | Sales API | Stripe | refund | chiama | server/polar/refund/service.py:301 | stripe_service.create_refund |
| 4 | Sales API | Refund | refund | scrive | server/polar/refund/service.py:323 | repository.create(refund |

### Dispute registration

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Stripe, Integration callbacks, Stripe jobs, Dispute |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Stripe | POST /v1/integrations/stripe/webhook |

**Effects**

| node | what |
| --- | --- |
| Dispute | the dispute saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Integration callbacks | event of the dispute | chiama | server/polar/integrations/stripe/endpoints.py:122 | /webhook |
| 2 | Integration callbacks | Stripe jobs | event to handle | attiva | server/polar/external_event/service.py:52 | enqueue_job(task_name |
| 3 | Stripe jobs | Dispute | dispute | scrive | server/polar/dispute/service.py:236 | upsert_from_stripe |

### Chargeback prevention

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Chargeback Stop, Integration callbacks, Dispute jobs, Dispute |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Chargeback Stop | POST /v1/integrations/chargeback-stop/webhook |

**Effects**

| node | what |
| --- | --- |
| Dispute | the dispute saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chargeback Stop | Integration callbacks | signed alert | chiama | server/polar/integrations/chargeback_stop/endpoints.py:51 | /webhook |
| 2 | Integration callbacks | Dispute jobs | alert to handle | attiva | server/polar/integrations/chargeback_stop/endpoints.py:64 | external_event_service.enqueue |
| 3 | Dispute jobs | Dispute | early dispute | scrive | server/polar/integrations/chargeback_stop/tasks.py:20 | upsert_from_chargeback_stop |

### Dispute acceptance

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Merchant, Disputes, Sales API, Stripe, Dispute |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | accept the dispute |

**Effects**

| node | what |
| --- | --- |
| Dispute | closed |
| Stripe | the dispute closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Disputes | acceptance | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/disputes/[id]/page.tsx:13 | Page( |
| 2 | Disputes | Sales API | acceptance | chiama | clients/apps/web/src/hooks/queries/disputes.ts:20 | /v1/disputes/{id}/accept |
| 3 | Sales API | Stripe | dispute to close | chiama | server/polar/dispute/service.py:153 | stripe_service.close_dispute |
| 4 | Sales API | Dispute | result | scrive | server/polar/dispute/service.py:156 | upsert_from_stripe |

### Automatic dispute acceptance

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Dispute auto accept, Dispute jobs, Dispute |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dispute auto accept | every hour |

**Effects**

| node | what |
| --- | --- |
| Dispute | accepted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dispute auto accept | Dispute jobs | unanswered dispute | attiva | server/polar/dispute/tasks.py:68 | dispute.auto_accept |
| 2 | Dispute jobs | Dispute | acceptance | scrive | server/polar/dispute/service.py:151 | dispute_case_service.accept |

### Payout

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale, operativo |
| nodes | Merchant, Finance, Finance API, Payout, Transaction, Payout jobs, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | withdraw |

**Effects**

| node | what |
| --- | --- |
| Stripe | the money transferred |
| Payout | the payout saved |
| Transaction | the ledger line |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Finance | withdrawal | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/finance/(wide)/payouts/page.tsx:12 | Page( |
| 2 | Finance | Finance API | payout | chiama | clients/apps/web/src/components/Payouts/WithdrawModal.tsx:130 | /v1/payouts/ |
| 3 | Finance API | Payout | new payout | scrive | server/polar/payout/service.py:449 | repository.create |
| 4 | Finance API | Transaction | ledger line | scrive | server/polar/payout/service.py:466 | payout_transaction_service.create |
| 5 | Finance API | Payout jobs | payout to transfer | attiva | server/polar/payout/service.py:480 | payout.transfer |
| 6 | Payout jobs | Stripe | transfer to the connected account | chiama | server/polar/payout/service.py:600 | stripe_service.transfer |

### Bank payout

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Stripe payouts, Payout jobs, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stripe payouts | every hour |

**Effects**

| node | what |
| --- | --- |
| Stripe | the payout to the bank |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe payouts | Payout jobs | payout that is ready | attiva | server/polar/payout/service.py:736 | payout.trigger_stripe_payout |
| 2 | Payout jobs | Stripe | payout to the bank | chiama | server/polar/payout/service.py:793 | stripe_service.create_payout |

### Payout account setup

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Merchant, Finance, Finance API, Stripe, Payout account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | set up payouts |

**Effects**

| node | what |
| --- | --- |
| Payout account | the account saved |
| Stripe | the connected account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Finance | country | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/finance/account/page.tsx:12 | Page( |
| 2 | Finance | Finance API | new payout account | chiama | clients/apps/web/src/components/Accounts/AccountCreateModal.tsx:85 | /v1/payout-accounts/ |
| 3 | Finance API | Stripe | connected account | chiama | server/polar/payout_account/service.py:392 | stripe.create_account |
| 4 | Finance API | Payout account | connected account | scrive | server/polar/payout_account/service.py:402 | repository.create |

### Ledger reconciliation

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Processor ledger sync, Stripe, Processor transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Processor ledger sync | every hour |

**Effects**

| node | what |
| --- | --- |
| Processor transaction | the copies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Processor ledger sync | balance transactions | legge | server/polar/processor_transaction/service.py:15 | list_balance_transactions |
| 2 | Processor ledger sync | Processor transaction | balance transactions | scrive | server/polar/processor_transaction/service.py:20 | repository.create |

### Invoice generation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | Customer, Portal orders, Customer portal API, Order jobs, Object store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Customer | download the invoice |

**Effects**

| node | what |
| --- | --- |
| Object store | the invoice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Portal orders | invoice wanted | attiva | clients/apps/web/src/app/(main)/[organization]/portal/orders/page.tsx:49 | Page( |
| 2 | Portal orders | Customer portal API | order | chiama | clients/apps/web/src/components/Orders/DownloadInvoice.tsx:109 | /v1/customer-portal/orders/{id}/invoice |
| 3 | Customer portal API | Order jobs | order to invoice | attiva | server/polar/order/service.py:568 | order.invoice |
| 4 | Order jobs | Object store | PDF of the invoice | scrive | server/polar/invoice/service.py:72 | s3.upload |

### Receipt rendering

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Order jobs, Document jobs, Object store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Order jobs | order.paid |

**Effects**

| node | what |
| --- | --- |
| Object store | the receipt |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order jobs | Document jobs | paid order | attiva | server/polar/receipt/service.py:123 | receipt.render |
| 2 | Document jobs | Object store | PDF of the receipt | scrive | server/polar/receipt/service.py:84 | s3.upload |

### E-mail delivery report

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Resend, Integration callbacks, E-mail log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Resend | POST /v1/integrations/resend/webhook |

**Effects**

| node | what |
| --- | --- |
| E-mail log | the failure kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Resend | Integration callbacks | failed delivery | chiama | server/polar/integrations/resend/endpoints.py:67 | /webhook |
| 2 | Integration callbacks | E-mail log | failure | scrive | server/polar/integrations/resend/endpoints.py:101 | mark_failed |

### Feedback

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Merchant, Dashboard, Support API, Feedback, Feedback and support jobs, Plain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | send feedback |

**Effects**

| node | what |
| --- | --- |
| Plain | the thread |
| Feedback | the feedback saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Dashboard | feedback text | attiva | clients/apps/web/src/components/Feedback/FeedbackModal.tsx:32 | useSubmitFeedback |
| 2 | Dashboard | Support API | feedback | chiama | clients/apps/web/src/components/Feedback/useSubmitFeedback.ts:8 | /v1/feedbacks/ |
| 3 | Support API | Feedback | feedback | scrive | server/polar/feedback/service.py:46 | repository.create |
| 4 | Support API | Feedback and support jobs | feedback to forward | attiva | server/polar/feedback/service.py:57 | feedback.reply_in_plain |
| 5 | Feedback and support jobs | Plain | support thread | chiama | server/polar/feedback/tasks.py:41 | create_feedback_thread |

### Documentation question

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Dashboard, Feedback assistant, Mintlify, Pydantic AI Gateway |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | ask a question |

**Effects**

| node | what |
| --- | --- |
| Pydantic AI Gateway | the answer asked |
| Mintlify | the pages read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dashboard | Feedback assistant | question | chiama | clients/apps/web/src/components/Feedback/FeedbackForm.tsx:62 | /feedback/question/validate |
| 2 | Feedback assistant | Mintlify | search terms | chiama | clients/apps/web/src/app/(main)/feedback/question/mintlify.ts:32 | api.mintlify.com |
| 3 | Feedback assistant | Pydantic AI Gateway | question and pages | chiama | clients/apps/web/src/app/(main)/feedback/question/route.ts:214 | streamText |

### Support card request

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Plain, Support API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Plain | POST /v1/integrations/plain/cards |

**Effects**

| node | what |
| --- | --- |
| Support API | the cards returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Plain | Support API | customer to describe | chiama | server/polar/integrations/plain/endpoints.py:17 | /cards |

### Case message

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Merchant, Disputes, Support API, Support case |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | answer |

**Effects**

| node | what |
| --- | --- |
| Support case | the message saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Disputes | answer and documents | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/disputes/[id]/respond/page.tsx:13 | Page( |
| 2 | Disputes | Support API | message | chiama | clients/apps/web/src/hooks/queries/org.ts:468 | /v1/support-cases/{id}/messages |
| 3 | Support API | Support case | message | scrive | server/polar/support_case/service.py:173 | repository.create |

### Business metrics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Merchant, Analytics, Metrics API, Analytics store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | open the metrics |

**Effects**

| node | what |
| --- | --- |
| Metrics API | the metrics returned to the charts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Analytics | period | attiva | clients/apps/web/src/components/Dashboard/navigation.tsx:227 | Analytics |
| 2 | Analytics | Metrics API | period and filters | chiama | clients/apps/web/src/hooks/queries/metrics.ts:102 | /v1/metrics/ |
| 3 | Analytics store | Metrics API | aggregates | legge | server/polar/metrics/queries_tinybird.py:34 | metrics_events |

### Merchant migration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Merchant, Settings, Merchant migration API, Source billing platform, Merchant migration, Migration jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | start a migration |

**Effects**

| node | what |
| --- | --- |
| Merchant migration | the staged records |
| Source billing platform | read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Settings | key of the old account | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/migrations/page.tsx:12 | Page( |
| 2 | Settings | Merchant migration API | new migration | chiama | clients/apps/web/src/hooks/queries/merchantMigrations.ts:48 | /v1/merchant-migrations/ |
| 3 | Merchant migration API | Source billing platform | account to check | chiama | server/polar/merchant_migration/service.py:519 | get_source_account |
| 4 | Merchant migration API | Merchant migration | new migration | scrive | server/polar/merchant_migration/service.py:550 | repository.create(migration |
| 5 | Merchant migration API | Migration jobs | migration to check | attiva | server/polar/merchant_migration/service.py:597 | merchant_migration.precheck |
| 6 | Migration jobs | Merchant migration | staged records | scrive | server/polar/merchant_migration/tasks.py:35 | execute_precheck |

### Local webhook listening

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, CLI webhook commands, CLI API, Redis, Merchant server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | polar webhook listen |

**Effects**

| node | what |
| --- | --- |
| Merchant server | the webhook received locally |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI webhook commands | listen command | attiva | clients/packages/cli/package.json:6 | bin/cli.js |
| 2 | CLI webhook commands | CLI API | organization to listen to | chiama | clients/packages/cli/src/services/listen.ts:107 | /cli/listen/ |
| 3 | Redis | CLI API | published webhooks | legge | server/polar/cli/endpoints.py:101 | subscribe( |
| 4 | CLI API | CLI webhook commands | webhooks as they come | trasferisce | server/polar/cli/endpoints.py:124 | EventSourceResponse |
| 5 | CLI webhook commands | Merchant server | webhook | chiama | clients/packages/cli/src/services/listen.ts:208 | forward(forwardUrl |

### Assistant tool call

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | MCP client, MCP server, API, Mintlify |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP client | POST /mcp/{server} |

**Effects**

| node | what |
| --- | --- |
| API | the operation done |
| Mintlify | the pages found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | MCP server | tool and arguments | chiama | clients/apps/mcp/src/index.ts:155 | createMcpHandler |
| 2 | MCP server | API | request with the person's token | chiama | clients/apps/mcp/src/outbound.ts:38 | fetch(new Request |
| 3 | MCP server | Mintlify | search in the documentation | chiama | clients/apps/mcp/src/docs.ts:40 | SEARCH_URL |

### Entitlement cache refresh

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Merchant server, Outpost API, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Merchant server | GET /v1/outpost/changes |

**Effects**

| node | what |
| --- | --- |
| Outpost API | the changes returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant server | Outpost API | cursor of the last change | chiama | server/polar/outpost/endpoints.py:28 | /changes |
| 2 | Redis | Outpost API | changes since the cursor | legge | server/polar/outpost/service.py:68 | redis, organization.id |

### Program application

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Visitor, Website, Program applications, Attio |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Visitor | apply |

**Effects**

| node | what |
| --- | --- |
| Attio | the application in the CRM |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Website | application | attiva | clients/apps/web/src/app/(main)/(website)/(landing)/startup-program/page.tsx:32 | Page() |
| 2 | Website | Program applications | application | chiama | clients/apps/web/src/components/Landing/startup-program/StartupProgramForm.tsx:142 | /api/startup-program |
| 3 | Program applications | Attio | company and person | chiama | clients/apps/web/src/utils/attio.ts:34 | ATTIO_API_BASE |

### File upload

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Merchant, Benefits, Files API, Object store, AWS S3, File |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | choose a file |

**Effects**

| node | what |
| --- | --- |
| AWS S3 | the content |
| File | the file saved |
| Object store | the upload opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Benefits | file | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/benefits/page.tsx:14 | Page( |
| 2 | Benefits | Files API | name, size and checksum | chiama | clients/apps/web/src/components/FileUpload/Upload.ts:100 | /v1/files/ |
| 3 | Files API | Object store | upload to open | chiama | server/polar/file/service.py:121 | create_multipart_upload |
| 4 | Files API | File | new file | scrive | server/polar/file/service.py:132 | session.add(instance) |
| 5 | Benefits | AWS S3 | content | trasferisce | clients/apps/web/src/components/FileUpload/Upload.ts:181 | XMLHttpRequest |

### Malware scan result

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Amazon GuardDuty, File scan job, File |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Amazon GuardDuty | file.guardduty_scan_result |

**Effects**

| node | what |
| --- | --- |
| File | the result kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Amazon GuardDuty | File scan job | result of the scan | attiva | terraform/modules/guardduty_scan_events/main.tf:105 | file.guardduty_scan_result |
| 2 | File scan job | File | result | scrive | server/polar/file/tasks.py:55 | FileRepository.from_session |

### Public image delivery

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Browser, AWS CloudFront, Image resizer, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET an image with a width |

**Effects**

| node | what |
| --- | --- |
| AWS S3 | the resized image kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | AWS CloudFront | image and size | chiama | terraform/modules/lambda_edge_resizer/main.tf:61 | aws_lambda_function |
| 2 | AWS CloudFront | Image resizer | origin request | attiva | lambda/image-resizer/handler.py:115 | def handler |
| 3 | AWS S3 | Image resizer | original image | legge | lambda/image-resizer/handler.py:167 | s3.get_object |
| 4 | Image resizer | AWS S3 | resized image | scrive | lambda/image-resizer/handler.py:185 | s3.put_object |

### Live update

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Live update jobs, Redis, Live updates, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Live update jobs | eventstream.publish |

**Effects**

| node | what |
| --- | --- |
| Dashboard | the page refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Live update jobs | Redis | event on its channels | scrive | server/polar/eventstream/service.py:51 | redis.publish |
| 2 | Redis | Live updates | event | trasferisce | server/polar/eventstream/endpoints.py:41 | pubsub.subscribe |
| 3 | Live updates | Dashboard | event | trasferisce | server/polar/eventstream/endpoints.py:108 | EventSourceResponse |

### Own plan subscription

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Merchant, Settings, Organizations API, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merchant | choose a plan |

**Effects**

| node | what |
| --- | --- |
| API | the subscription to Polar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Merchant | Settings | plan of Polar | attiva | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/billing/change-plan/page.tsx:12 | Page( |
| 2 | Settings | Organizations API | chosen plan | chiama | clients/apps/web/src/hooks/queries/billing.ts:76 | /v1/organizations/{id}/subscription |
| 3 | Organizations API | API | checkout or change in Polar's own organization | chiama | server/polar/integrations/polar/client.py:157 | PolarSDK( |

### Own plan notice

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | API, Integration callbacks, Own billing jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API | POST /v1/integrations/polar/webhook |

**Effects**

| node | what |
| --- | --- |
| Own billing jobs | the organization's plan handled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API | Integration callbacks | webhook of Polar's own organization | chiama | server/polar/integrations/polar/endpoints.py:37 | /webhook |
| 2 | Integration callbacks | Own billing jobs | event to handle | attiva | server/polar/integrations/polar/endpoints.py:68 | external_event_service.enqueue |

### Own usage report

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Own usage report, Usage API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Own usage report | every five minutes |

**Effects**

| node | what |
| --- | --- |
| Usage API | the usage of Polar itself |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Own usage report | Usage API | count of events per organization | chiama | server/polar/integrations/polar/tasks.py:211 | track_event_ingestion |

### Backoffice sign-in

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Polar staff, Backoffice sign in, Google OAuth |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Polar staff | GET /backoffice/auth/ |

**Effects**

| node | what |
| --- | --- |
| Google OAuth | the identity of the staff |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Polar staff | Backoffice sign in | sign-in request | attiva | server/polar/backoffice/auth/endpoints.py:39 | backoffice:auth |
| 2 | Backoffice sign in | Google OAuth | authorization request and code | chiama | server/polar/backoffice/auth/endpoints.py:56 | factor.start |

### Organization approval

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Polar staff, Backoffice organizations, Organization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Polar staff | approve |

**Effects**

| node | what |
| --- | --- |
| Organization | its status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Polar staff | Backoffice organizations | decision | attiva | server/polar/backoffice/organizations_v2/endpoints.py:1338 | approve-dialog |
| 2 | Backoffice organizations | Organization | status | scrive | server/polar/backoffice/organizations_v2/endpoints.py:1379 | confirm_organization_reviewed |

### Impersonation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Polar staff, Backoffice users, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Polar staff | impersonate |

**Effects**

| node | what |
| --- | --- |
| User session | the session to look with |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Polar staff | Backoffice users | user to impersonate | attiva | server/polar/backoffice/impersonation/endpoints.py:31 | router.post |
| 2 | Backoffice users | User session | read-only session | scrive | server/polar/backoffice/impersonation/endpoints.py:65 | _create_user_session |

### Refund by the staff

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Polar staff, Backoffice sales, Refund |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Polar staff | refund |

**Effects**

| node | what |
| --- | --- |
| Refund | the refund saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Polar staff | Backoffice sales | amount to give back | attiva | server/polar/backoffice/orders/endpoints.py:830 | orders:refund |
| 2 | Backoffice sales | Refund | refund | scrive | server/polar/backoffice/orders/endpoints.py:911 | refund_service.create |

### Weekly service report

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Service level report, Grafana, Slack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Service level report | Monday at nine |

**Effects**

| node | what |
| --- | --- |
| Slack | the report posted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Grafana | Service level report | metrics of the week | legge | server/polar/observability/slo_report/client.py:50 | async def query |
| 2 | Service level report | Slack | report | chiama | server/polar/observability/slo_report/tasks.py:67 | chat_post_message |

### Invariant check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Invariant checks, AWS SQS, Lambda worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Invariant checks | every fifteen minutes |

**Effects**

| node | what |
| --- | --- |
| Lambda worker | the check run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Invariant checks | AWS SQS | invariant to check | attiva | server/polar/worker/_broker.py:194 | _sqs.send_jobs_sync |
| 2 | AWS SQS | Lambda worker | job | attiva | terraform/modules/aws_task_worker/main.tf:249 | aws_lambda_event_source_mapping |

### Nightly cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Cleanup, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Cleanup | every midnight |

**Effects**

| node | what |
| --- | --- |
| User session | expired sessions deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cleanup | User session | expired sessions | scrive | server/polar/auth/tasks.py:21 | delete_expired |

### Checkout expiry

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Checkout expiry, Checkout jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Checkout expiry | four times an hour |

**Effects**

| node | what |
| --- | --- |
| Checkout jobs | the expiry announced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checkout expiry | Checkout jobs | expired checkout | attiva | server/polar/checkout/tasks.py:125 | checkout.expired |

### Error and trace collection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Observability, Sentry, Logfire, Grafana, PostHog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Observability | start of the API or the worker |

**Effects**

| node | what |
| --- | --- |
| Sentry | errors |
| Logfire | traces |
| Grafana | metrics |
| PostHog | events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Observability | Sentry | errors | trasferisce | server/polar/sentry.py:155 | sentry_sdk.init |
| 2 | Observability | Logfire | traces | trasferisce | server/polar/logfire.py:208 | logfire.configure |
| 3 | Observability | Grafana | metrics | trasferisce | server/polar/observability/remote_write.py:148 | client.post |
| 4 | Observability | PostHog | product events | trasferisce | server/polar/posthog.py:59 | Posthog( |

### Customer in Polar and in Stripe

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Customer record, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Customer record | a customer pays or changes the details |

**Effects**

| node | what |
| --- | --- |
| Stripe | the Stripe customer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer record | Stripe | e-mail, name and address of the customer | stessa informazione | server/polar/models/customer.py:196 | stripe_customer_id |

### Event in Postgres and in the analytics store

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Event, Analytics store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Event | an event is ingested |

**Effects**

| node | what |
| --- | --- |
| Analytics store | the copy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event | Analytics store | the event | stessa informazione | server/polar/event/service.py:1299 | tinybird.ingest |

### Back end deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Delivery workflows, GitHub Container Registry, Render |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | push to main |

**Effects**

| node | what |
| --- | --- |
| Render | the new version running |
| GitHub Container Registry | the image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Delivery workflows | push to main | attiva | .github/workflows/deploy.yml:4 | push: |
| 2 | Delivery workflows | GitHub Container Registry | image | trasferisce | .github/workflows/deploy.yml:251 | build-push-action |
| 3 | Delivery workflows | Render | image to run | chiama | .github/workflows/deploy_server.sh:129 | api.render.com |

### Lambda worker deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, AWS Container Registry, AWS Lambda |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | push to main |

**Effects**

| node | what |
| --- | --- |
| AWS Lambda | the new version |
| AWS Container Registry | the image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | AWS Container Registry | image | trasferisce | .github/workflows/deploy.yml:318 | build-push-action |
| 2 | Delivery workflows | AWS Lambda | image to run | chiama | .github/workflows/deploy.yml:412 | update-function-code |

### Web deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, Vercel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | push to main |

**Effects**

| node | what |
| --- | --- |
| Vercel | the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | Vercel | build to promote | chiama | .github/workflows/deploy-environment.yml:143 | /promote/ |

### MCP server deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, Cloudflare Workers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | push to main |

**Effects**

| node | what |
| --- | --- |
| Cloudflare Workers | the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | Cloudflare Workers | built worker | chiama | .github/workflows/deploy.yml:540 | Deploy to Cloudflare |

### Image resizer deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, AWS Lambda, AWS CloudFront |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | push to main |

**Effects**

| node | what |
| --- | --- |
| AWS CloudFront | the new version |
| AWS Lambda | the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | AWS Lambda | package | chiama | .github/workflows/deploy_image_resizer.yml:59 | update-function-code |
| 2 | Delivery workflows | AWS CloudFront | new version at the edge | chiama | .github/workflows/deploy_image_resizer.yml:68 | update-distribution |

### Package release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | push to main |

**Effects**

| node | what |
| --- | --- |
| npm | the published packages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | npm | packages and adapters | trasferisce | .github/workflows/release_packages.yml:50 | release-packages |

### SDK release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, npm, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | release commit on main |

**Effects**

| node | what |
| --- | --- |
| npm | the SDK |
| PyPI | the SDK |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | npm | TypeScript SDK | trasferisce | .github/workflows/sdk-release.yml:129 | npm publish |
| 2 | Delivery workflows | PyPI | Python SDK | trasferisce | .github/workflows/sdk-release.yml:80 | uv publish |

### CLI release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, GitHub, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | push to main |

**Effects**

| node | what |
| --- | --- |
| GitHub | the release |
| npm | the packages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | GitHub | binaries | trasferisce | .github/workflows/release_cli.yml:281 | gh release upload |
| 2 | Delivery workflows | npm | packages with the binaries | trasferisce | .github/workflows/release_cli.yml:348 | npm-publish |

### Mobile preview

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, Expo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | pull request |

**Effects**

| node | what |
| --- | --- |
| Expo | the preview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | Expo | update of the app | chiama | .github/workflows/expo.yml:56 | eas update |

### SDK generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | SDK generator, API, SDKs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | SDK generator | just generate-all |

**Effects**

| node | what |
| --- | --- |
| SDKs | the generated code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API | SDK generator | OpenAPI document | legge | sdk/generator/generator/release.py:23 | def regenerate_openapi |
| 2 | SDK generator | SDKs | generated code | scrive | sdk/generator/justfile:29 | --language python |

### Client generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | API client, Development tooling |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API client | pnpm generate |

**Effects**

| node | what |
| --- | --- |
| Development tooling | the document from which the types are written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Development tooling | OpenAPI document | chiama | clients/packages/client/package.json:16 | scripts.generate_openapi |

### Translation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Delivery workflows, Shared interface packages, Pydantic AI Gateway |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Delivery workflows | pull request |

**Effects**

| node | what |
| --- | --- |
| Pydantic AI Gateway | the translations asked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Delivery workflows | Shared interface packages | translate command | attiva | .github/workflows/i18n_translate.yml:48 | translate |
| 2 | Shared interface packages | Pydantic AI Gateway | texts to translate | chiama | clients/packages/i18n/scripts/translate.ts:49 | gateway-us.pydantic.dev |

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
| python-package | server | server/pyproject.toml |
| npm-package | server/emails | server/emails/package.json |
| npm-package | server/polar/backoffice | server/polar/backoffice/package.json |
| python-package | lambda/image-resizer | lambda/image-resizer/pyproject.toml |
| python-package | dev/cli | dev/cli/pyproject.toml |
| npm-package | clients | clients/package.json |
| npm-package | clients/apps/web | clients/apps/web/package.json |
| npm-package | clients/apps/app | clients/apps/app/package.json |
| npm-package | clients/apps/orbit | clients/apps/orbit/package.json |
| npm-package | clients/apps/demo-app | clients/apps/demo-app/package.json |
| npm-package | clients/apps/mcp | clients/apps/mcp/package.json |
| npm-package | clients/packages/checkout | clients/packages/checkout/package.json |
| npm-package | clients/packages/cli | clients/packages/cli/package.json |
| npm-package | clients/packages/client | clients/packages/client/package.json |
| npm-package | clients/packages/currency | clients/packages/currency/package.json |
| npm-package | clients/packages/i18n | clients/packages/i18n/package.json |
| npm-package | clients/packages/orbit | clients/packages/orbit/package.json |
| npm-package | clients/packages/oxlint-config | clients/packages/oxlint-config/package.json |
| npm-package | clients/packages/polar | clients/packages/polar/package.json |
| npm-package | clients/packages/typescript-config | clients/packages/typescript-config/package.json |
| npm-package | clients/packages/ui | clients/packages/ui/package.json |
| npm-package | clients/adapters/adapter-utils | clients/adapters/adapter-utils/package.json |
| npm-package | clients/adapters/better-auth | clients/adapters/better-auth/package.json |
| npm-package | clients/adapters/better-auth/example | clients/adapters/better-auth/example/package.json |
| npm-package | clients/adapters/nextjs | clients/adapters/nextjs/package.json |
| npm-package | clients/adapters/nuxt | clients/adapters/nuxt/package.json |
| npm-package | clients/adapters/nuxt/playground | clients/adapters/nuxt/playground/package.json |
| npm-package | clients/adapters/nuxt/test/fixtures/basic | clients/adapters/nuxt/test/fixtures/basic/package.json |
| npm-package | clients/adapters/tanstack-start | clients/adapters/tanstack-start/package.json |
| npm-package | clients/scripts/box-codemod | clients/scripts/box-codemod/package.json |
| npm-package | docs | docs/package.json |
| npm-package | handbook | handbook/package.json |
| python-package | sdk/python | sdk/python/pyproject.toml |
| npm-package | sdk/typescript | sdk/typescript/package.json |
| npm-package | sdk/cli-commands | sdk/cli-commands/package.json |
| npm-package | sdk/e2e | sdk/e2e/package.json |
| python-package | sdk/e2e | sdk/e2e/pyproject.toml |
| python-package | sdk/generator | sdk/generator/pyproject.toml |
| python-package | sdk/generator/python/template | sdk/generator/python/template/pyproject.toml |
| npm-package | sdk/generator/typescript/template | sdk/generator/typescript/template/package.json |
| npm-package | sdk/generator/cli_commands/template | sdk/generator/cli_commands/template/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description | workspace | generates | generated | roots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | support | workspace |  | no | . | pnpm | package.json | pnpm-lock.yaml |  | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}, {"tool": "pnpm", "version": "12.8.0", "declared_in": "package.json"}]` | pnpm |  |  | Repository root that only names the package manager for the projects below it. |  |  |  |  |
| polar | module | service |  | yes | server | uv | server/pyproject.toml | server/uv.lock | python, sql, shell | `[{"tool": "python", "version": ">=3.14", "declared_in": "server/pyproject.toml"}, {"tool": "python", "version": "3.14", "declared_in": "server/.python-version"}, {"tool": "python", "version": "3.14.6-slim", "declared_in": "server/Dockerfile"}, {"tool": "uv", "version": "0.13.4", "declared_in": "server/Dockerfile"}]` | fastapi, uvicorn, sqlalchemy, alembic, asyncpg, psycopg, redis, dramatiq, apscheduler, pydantic, pydantic-ai, stripe, boto3, authlib, httpx, structlog, logfire, sentry, posthog, prometheus, clickhouse-connect, tinybird, githubkit, tagflow, htmx, sse-starlette, fpdf2, taskipy, pytest, ruff, mypy, locust, codspeed, docker, uv | `{"command": "uvicorn polar.app:app --reload --workers 1 --host 127.0.0.1 --port 8000", "declared_in": "server/pyproject.toml", "port": 8000}` | `{"command": "POLAR_ENV=testing python -m pytest --cov polar/ --cov-report=term-missing", "declared_in": "server/pyproject.toml"}` | The Polar back end: a FastAPI API with its Dramatiq workers, scheduler and the server-rendered backoffice. |  |  |  |  |
| react-email-pkg | module | cli |  | yes | server/emails | pnpm | server/emails/package.json | server/emails/pnpm-lock.yaml | typescript | `[{"tool": "pnpm", "version": "12.8.0", "declared_in": "server/emails/package.json"}]` | react, react-email, commander, tsdown, pkg, typescript, oxlint, oxfmt, pnpm | `{"command": "email dev --dir src/emails", "declared_in": "server/emails/package.json"}` |  | React Email templates packaged as a command-line renderer that the server runs to turn a template and its props into HTML. |  |  |  |  |
| backoffice | module | library |  | no | server/polar/backoffice | pnpm | server/polar/backoffice/package.json | server/polar/backoffice/pnpm-lock.yaml | css, javascript | `[{"tool": "pnpm", "version": "12.8.0", "declared_in": "server/polar/backoffice/package.json"}]` | tailwind, daisyui, esbuild, htmx, hyperscript, lucide, pnpm |  |  | Tailwind styles and the htmx and hyperscript script bundle loaded by the backoffice pages the server renders. |  |  |  |  |
| image-resizer | module | service |  | yes | lambda/image-resizer | uv | lambda/image-resizer/pyproject.toml | lambda/image-resizer/uv.lock | python | `[{"tool": "python", "version": ">=3.13.0", "declared_in": "lambda/image-resizer/pyproject.toml"}]` | pillow, boto3, taskipy, pytest, moto, mypy, ruff, uv |  | `{"command": "python -m pytest tests/ -v", "declared_in": "lambda/image-resizer/pyproject.toml"}` | AWS Lambda handler that resizes images stored in S3 on request. |  |  |  |  |
|  | support | tooling |  | no | dev/cli | uv | dev/cli/pyproject.toml | dev/cli/uv.lock | python, shell | `[{"tool": "python", "version": ">=3.12", "declared_in": "dev/cli/cli.py"}]` | typer, rich, ruff, uv | `{"command": "uv run -s cli.py", "declared_in": "dev/cli/dev"}` |  | The repository's Typer development CLI that sets up, starts and manages the local Polar stack. |  |  |  |  |
| polar | support | workspace |  | no | clients | pnpm | clients/package.json | clients/pnpm-lock.yaml | javascript | `[{"tool": "pnpm", "version": "12.8.0", "declared_in": "clients/package.json"}, {"tool": "node", "version": "24", "declared_in": ".nvmrc"}]` | pnpm, turborepo, changesets, oxlint, oxfmt, knip, typescript | `{"command": "turbo watch dev", "declared_in": "clients/package.json"}` | `{"command": "turbo run test", "declared_in": "clients/package.json"}` | Root of the pnpm and Turborepo workspace of the front-end apps, packages and adapters. | clients/pnpm-workspace.yaml |  |  |  |
| web | module | app | web | yes | clients/apps/web | pnpm | clients/apps/web/package.json | clients/pnpm-lock.yaml | typescript, css, mdx | `[{"tool": "node", "version": "=24", "declared_in": "clients/apps/web/package.json"}]` | nextjs, react, tailwind, stylex, tanstack-query, tanstack-table, stripe, sentry, posthog, ai-sdk, mcp, motion, zod, vitest, playwright, turbopack, vercel | `{"command": "pnpm copy-aup && next dev --turbopack", "declared_in": "clients/apps/web/package.json", "port": 3000}` | `{"command": "vitest run --project uncompiled --coverage && vitest run --project compiled", "declared_in": "clients/apps/web/package.json"}` | The Next.js web app of Polar: dashboard, checkout and customer portal. |  |  |  |  |
| @polar-sh/app | module | app | android | yes | clients/apps/app | pnpm | clients/apps/app/package.json | clients/pnpm-lock.yaml | typescript, swift, javascript |  | expo, expo-router, react-native, react, tanstack-query, sentry, jest, oxlint, oxfmt | `{"command": "expo start", "declared_in": "clients/apps/app/package.json"}` | `{"command": "pnpm test:oxlint-plugins && jest", "declared_in": "clients/apps/app/package.json"}` | The Expo React Native mobile app of Polar for merchants. |  |  |  |  |
| mcp | module | service |  | yes | clients/apps/mcp | pnpm | clients/apps/mcp/package.json | clients/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": "=24", "declared_in": "clients/apps/mcp/package.json"}]` | mcp, effect, cloudflare-workers, vite, vitest | `{"command": "pnpm generate && cf dev", "declared_in": "clients/apps/mcp/package.json"}` | `{"command": "pnpm generate && vitest run", "declared_in": "clients/apps/mcp/package.json"}` | Polar's MCP server running as a Cloudflare Worker. |  |  |  |  |
| orbit-playground | support | example |  | no | clients/apps/orbit | pnpm | clients/apps/orbit/package.json | clients/pnpm-lock.yaml | typescript, css | `[{"tool": "node", "version": "=24", "declared_in": "clients/apps/orbit/package.json"}]` | nextjs, react, stylex, tailwind | `{"command": "next dev --turbopack -p 3333", "declared_in": "clients/apps/orbit/package.json", "port": 3333}` |  | Next.js site that showcases the Orbit design system components. |  |  |  |  |
| demo-app | support | example |  | no | clients/apps/demo-app | pnpm | clients/apps/demo-app/package.json | clients/pnpm-lock.yaml | typescript, css |  | nextjs, react, zod | `{"command": "next dev -p 3001", "declared_in": "clients/apps/demo-app/package.json", "port": 3001}` |  | Next.js demo store that sells through a Polar organization's checkout. |  |  |  |  |
| @polar-sh/checkout | module | library |  | no | clients/packages/checkout | pnpm | clients/packages/checkout/package.json | clients/pnpm-lock.yaml | typescript |  | react, stripe, tsdown, vitest |  | `{"command": "vitest run --project uncompiled --coverage && vitest run --project compiled", "declared_in": "clients/packages/checkout/package.json"}` | React components and helpers to embed the Polar checkout. |  |  |  |  |
| @polar-sh/cli | module | cli |  | yes | clients/packages/cli | pnpm | clients/packages/cli/package.json | clients/pnpm-lock.yaml | typescript | `[{"tool": "bun", "version": "1.4.2", "declared_in": "clients/packages/cli/package.json"}]` | effect, bun, tsdown, vitest, oxlint, oxfmt |  | `{"command": "bun --bun vitest run --coverage", "declared_in": "clients/packages/cli/package.json"}` | The Polar command-line interface built with Effect and Bun. |  |  |  |  |
| @polar-sh/client | module | library |  | no | clients/packages/client | pnpm | clients/packages/client/package.json | clients/pnpm-lock.yaml | typescript |  | openapi-fetch, openapi-typescript, tsdown |  |  | Typed OpenAPI fetch client for the Polar API, generated from the server's schema. |  | `{"command": "pnpm generate", "declared_in": "clients/packages/client/package.json", "from": "server/scripts/generate_openapi.py", "to": "clients/packages/client/src/v1.ts"}` |  |  |
| @polar-sh/currency | module | library |  | no | clients/packages/currency | pnpm | clients/packages/currency/package.json | clients/pnpm-lock.yaml | typescript |  | tsdown, vitest |  | `{"command": "vitest run", "declared_in": "clients/packages/currency/package.json"}` | Currency formatting and conversion helpers shared by the front ends. |  |  |  |  |
| @polar-sh/i18n | module | library |  | no | clients/packages/i18n | pnpm | clients/packages/i18n/package.json | clients/pnpm-lock.yaml | typescript |  | react, anthropic-sdk, tsx, tsdown, vitest |  | `{"command": "vitest run", "declared_in": "clients/packages/i18n/package.json"}` | Translations and internationalisation helpers for the front ends. |  |  |  |  |
| @polar-sh/orbit | module | library |  | no | clients/packages/orbit | pnpm | clients/packages/orbit/package.json | clients/pnpm-lock.yaml | typescript |  | react, stylex, tanstack-table, motion, tsdown, vitest |  | `{"command": "vitest run", "declared_in": "clients/packages/orbit/package.json"}` | Orbit, Polar's React design system built with StyleX. |  |  |  |  |
| @polar-sh/oxlint-config | support | config |  | no | clients/packages/oxlint-config | pnpm | clients/packages/oxlint-config/package.json | clients/pnpm-lock.yaml |  |  | oxlint |  |  | Shared oxlint configuration of the workspace. |  |  |  |  |
| @polar-sh/polar | module | library |  | no | clients/packages/polar | pnpm | clients/packages/polar/package.json | clients/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=22", "declared_in": "clients/packages/polar/package.json"}]` | effect, zod, tsdown, vitest |  | `{"command": "vitest run", "declared_in": "clients/packages/polar/package.json"}` | Shared Effect and Zod code of the Polar front ends. |  |  |  |  |
| @polar-sh/typescript-config | support | config |  | no | clients/packages/typescript-config | pnpm | clients/packages/typescript-config/package.json | clients/pnpm-lock.yaml |  |  | typescript |  |  | Shared TypeScript configuration of the workspace. |  |  |  |  |
| @polar-sh/ui | module | library |  | no | clients/packages/ui | pnpm | clients/packages/ui/package.json | clients/pnpm-lock.yaml | typescript |  | react, radix-ui, tsdown |  |  | Radix-based React UI components shared by the front ends. |  |  |  |  |
| @polar-sh/adapter-utils | module | library |  | no | clients/adapters/adapter-utils | pnpm | clients/adapters/adapter-utils/package.json | clients/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=24", "declared_in": "clients/adapters/adapter-utils/package.json"}]` | tsdown, vitest |  | `{"command": "vitest run", "declared_in": "clients/adapters/adapter-utils/package.json"}` | Shared helpers of the Polar framework adapters. |  |  |  |  |
| @polar-sh/better-auth | module | library |  | no | clients/adapters/better-auth | pnpm | clients/adapters/better-auth/package.json | clients/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=24", "declared_in": "clients/adapters/better-auth/package.json"}]` | better-auth, zod, tsdown, vitest |  | `{"command": "vitest run", "declared_in": "clients/adapters/better-auth/package.json"}` | Better Auth plugin that connects authentication to Polar customers, checkout and usage. |  |  |  |  |
| example | support | example |  | no | clients/adapters/better-auth/example | pnpm | clients/adapters/better-auth/example/package.json |  | typescript, css, sql |  | nextjs, react, better-auth, better-sqlite3, tailwind | `{"command": "next dev", "declared_in": "clients/adapters/better-auth/example/package.json"}` |  | Next.js example app of the Better Auth plugin. |  |  |  |  |
| @polar-sh/nextjs | module | library |  | no | clients/adapters/nextjs | pnpm | clients/adapters/nextjs/package.json | clients/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=24", "declared_in": "clients/adapters/nextjs/package.json"}]` | nextjs, tsdown, vitest |  | `{"command": "vitest run", "declared_in": "clients/adapters/nextjs/package.json"}` | Next.js adapter with route handlers for Polar checkout, portal and webhooks. |  |  |  |  |
| @polar-sh/nuxt | module | library |  | no | clients/adapters/nuxt | pnpm | clients/adapters/nuxt/package.json | clients/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=24", "declared_in": "clients/adapters/nuxt/package.json"}]` | nuxt, zod, vitest, vue-tsc |  | `{"command": "vitest run", "declared_in": "clients/adapters/nuxt/package.json"}` | Nuxt module with server handlers for Polar checkout, portal and webhooks. |  |  |  |  |
| polar-nuxt-playground | support | example |  | no | clients/adapters/nuxt/playground | pnpm | clients/adapters/nuxt/playground/package.json |  | typescript, vue |  | nuxt | `{"command": "nuxi dev", "declared_in": "clients/adapters/nuxt/playground/package.json"}` |  | Nuxt playground app of the Nuxt adapter. |  |  |  |  |
| basic | support | test |  | no | clients/adapters/nuxt/test/fixtures/basic | pnpm | clients/adapters/nuxt/test/fixtures/basic/package.json |  | vue, typescript |  | nuxt |  |  | Nuxt fixture app used by the Nuxt adapter's tests. |  |  |  |  |
| @polar-sh/tanstack-start | module | library |  | no | clients/adapters/tanstack-start | pnpm | clients/adapters/tanstack-start/package.json | clients/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=24", "declared_in": "clients/adapters/tanstack-start/package.json"}]` | tanstack-start, tsdown, vitest |  | `{"command": "vitest run", "declared_in": "clients/adapters/tanstack-start/package.json"}` | TanStack Start adapter with handlers for Polar checkout, portal and webhooks. |  |  |  |  |
| @polar-sh/box-codemod | support | tooling |  | no | clients/scripts/box-codemod | pnpm | clients/scripts/box-codemod/package.json | clients/pnpm-lock.yaml | typescript |  | tsx | `{"command": "tsx src/cli.ts", "declared_in": "clients/scripts/box-codemod/package.json"}` |  | jscodeshift codemod used to migrate the repository's components. |  |  |  |  |
| polar-docs | support | docs |  | no | docs | pnpm | docs/package.json | docs/pnpm-lock.yaml | mdx | `[{"tool": "pnpm", "version": "12.8.0", "declared_in": "docs/package.json"}]` | mintlify, react | `{"command": "mintlify dev", "declared_in": "docs/package.json"}` |  | The Mintlify documentation site of Polar. |  |  |  |  |
| polar-handbook | support | docs |  | no | handbook | pnpm | handbook/package.json | handbook/pnpm-lock.yaml | mdx | `[{"tool": "pnpm", "version": "12.8.0", "declared_in": "handbook/package.json"}]` | mintlify, react | `{"command": "mintlify dev", "declared_in": "handbook/package.json"}` |  | The Mintlify handbook of the Polar team. |  |  |  |  |
| polar-sdk | module | library |  | no | sdk/python | uv | sdk/python/pyproject.toml | sdk/python/uv.lock | python | `[{"tool": "python", "version": ">=3.11", "declared_in": "sdk/python/pyproject.toml"}, {"tool": "just", "version": null, "declared_in": "sdk/python/justfile"}]` | httpx, adaptix, hatch, pytest, ruff, ty, just, uv, codspeed |  | `{"command": "uv run pytest", "declared_in": "sdk/python/justfile"}` | The generated Python SDK of the Polar API. |  |  | yes |  |
| @polar-sh/sdk | module | library |  | no | sdk/typescript | pnpm | sdk/typescript/package.json | sdk/typescript/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=24", "declared_in": "sdk/typescript/package.json"}, {"tool": "pnpm", "version": "12.8.0", "declared_in": "sdk/typescript/package.json"}]` | tsdown, vitest, opentelemetry, ioredis, codspeed, oxlint, oxfmt, just |  | `{"command": "vitest run", "declared_in": "sdk/typescript/package.json"}` | The generated TypeScript SDK of the Polar API. |  |  | yes |  |
| @polar-sh/cli-commands | module | library |  | no | sdk/cli-commands | npm | sdk/cli-commands/package.json |  | typescript |  | effect |  |  | Generated command definitions of the Polar API used by the CLI. |  |  | yes |  |
| @polar-sh/sdk-e2e | support | test |  | no | sdk/e2e | pnpm | sdk/e2e/package.json | sdk/e2e/pnpm-lock.yaml | typescript | `[{"tool": "node", "version": ">=24", "declared_in": "sdk/e2e/package.json"}, {"tool": "pnpm", "version": "12.8.0", "declared_in": "sdk/e2e/package.json"}]` | ioredis, ws, oxlint, oxfmt, typescript |  |  | TypeScript client side of the end-to-end scenarios of the SDKs. |  |  |  |  |
| polar-sdk-e2e | support | test |  | no | sdk/e2e | uv | sdk/e2e/pyproject.toml | sdk/e2e/uv.lock | python | `[{"tool": "python", "version": ">=3.11", "declared_in": "sdk/e2e/pyproject.toml"}]` | pytest, pytest-xdist, starlette, uvicorn, httpx, redis, just, uv |  | `{"command": "uv run pytest -n auto {{args}}", "declared_in": "sdk/e2e/justfile"}` | Python harness that runs end-to-end scenarios against both SDKs on a snapshot server. |  |  |  |  |
| generator | support | tooling |  | no | sdk/generator | uv | sdk/generator/pyproject.toml | sdk/generator/uv.lock | python, jinja | `[{"tool": "python", "version": ">=3.14", "declared_in": "sdk/generator/pyproject.toml"}]` | jinja, openapi-pydantic, oas-patch, keepachangelog, pytest, ruff, ty, just, uv |  | `{"command": "uv run pytest tests/", "declared_in": "sdk/generator/justfile"}` | Jinja-based generator of the Python, TypeScript and CLI SDKs from the OpenAPI schemas. |  |  |  |  |
|  | support | config |  | no | terraform | terraform | terraform/production/terraform.tf |  | hcl, shell | `[{"tool": "terraform", "version": ">= 1.2", "declared_in": "terraform/production/terraform.tf"}, {"tool": "terraform", "version": ">= 1.5", "declared_in": "terraform/global/terraform.tf"}]` | terraform, tflint |  |  | Terraform configuration of the production, sandbox and test infrastructure. |  |  |  | global, identity, organization, production, sandbox, security, test |
|  | support | config |  | no | infra/tailscale | docker | infra/tailscale/Dockerfile |  | shell |  | docker, tailscale, dnsmasq | `{"command": "./run-tailscale.sh", "declared_in": "infra/tailscale/Dockerfile"}` |  | Docker image that runs a Tailscale node with dnsmasq on Render for private network access. |  |  |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | web | polar@server | dev/docker/docker-compose.dev.yml:144, dev/docker/docker-compose.dev.yml:151, vercel.toml:19 | clients/apps/web/src/utils/client/index.ts:43 | NEXT_PUBLIC_API_URL in the browser, POLAR_API_URL on the server |
| http | @polar-sh/app | polar@server | clients/apps/app/.env.template:1 | clients/apps/app/providers/PolarClientProvider.tsx:53 | EXPO_PUBLIC_POLAR_SERVER_URL |
| http | mcp | polar@server | clients/apps/mcp/cloudflare.config.ts | clients/apps/mcp/src/index.ts:43 | POLAR_SERVERS |
| http | @polar-sh/cli | polar@server |  | clients/packages/cli/src/services/api.ts:22 | addresses of production, sandbox and local written in the code |
| launches | polar@server | react-email-pkg | server/Dockerfile:112 | server/polar/email/react.py:21 | POLAR_EMAIL_RENDERER_BINARY_PATH |
| assets | polar@server | backoffice | server/Dockerfile:107 | server/polar/backoffice/__init__.py:52 | static folder built by the package |
| codegen | @polar-sh/client | polar@server |  | clients/packages/client/package.json:16 | scripts.generate_openapi of the server |
| codegen | react-email-pkg | polar@server |  | server/emails/package.json:11 | polar.email.schemas of the server |
| codegen | generator | polar@server |  | sdk/generator/generator/release.py:23 | OpenAPI document of the server |
| codegen | generator | polar-sdk |  | sdk/generator/justfile:29 | generates |
| codegen | generator | @polar-sh/sdk |  | sdk/generator/justfile:30 | generates |
| codegen | generator | @polar-sh/cli-commands |  | sdk/generator/justfile:26 | generates |
| dependency | @polar-sh/cli | @polar-sh/cli-commands |  | clients/packages/cli/package.json:42 | file dependency |
| workspace-member | @polar-sh/cli | @polar-sh/polar |  | clients/packages/cli/package.json:43 | workspace |
| dependency | @polar-sh/cli | @polar-sh/sdk |  | clients/packages/cli/package.json:44 | published package |
| dependency | @polar-sh/polar | @polar-sh/sdk |  | clients/packages/polar/package.json:43 | published package |
| dependency | polar@server | polar-sdk |  | server/pyproject.toml:66 | published package |
| dependency | @polar-sh/sdk-e2e | @polar-sh/sdk |  | sdk/e2e/package.json:14 | link |
| dependency | polar-sdk-e2e | polar-sdk |  | sdk/e2e/pyproject.toml:25 | path |
| workspace-member | web | @polar-sh/checkout |  | clients/apps/web/package.json:41 | workspace |
| workspace-member | web | @polar-sh/client |  | clients/apps/web/package.json:42 | workspace |
| workspace-member | web | @polar-sh/currency |  | clients/apps/web/package.json:43 | workspace |
| workspace-member | web | @polar-sh/i18n |  | clients/apps/web/package.json:44 | workspace |
| workspace-member | web | @polar-sh/orbit |  | clients/apps/web/package.json:45 | workspace |
| workspace-member | web | @polar-sh/ui |  | clients/apps/web/package.json:46 | workspace |
| workspace-member | @polar-sh/app | @polar-sh/client |  | clients/apps/app/package.json:36 | workspace |
| workspace-member | @polar-sh/app | @polar-sh/currency |  | clients/apps/app/package.json:37 | workspace |
| workspace-member | orbit-playground | @polar-sh/orbit |  | clients/apps/orbit/package.json:19 | workspace |
| workspace-member | orbit-playground | @polar-sh/ui |  | clients/apps/orbit/package.json:20 | workspace |
| workspace-member | demo-app | @polar-sh/polar |  | clients/apps/demo-app/package.json:10 | workspace |
| workspace-member | @polar-sh/checkout | @polar-sh/currency |  | clients/packages/checkout/package.json:103 | workspace |
| workspace-member | @polar-sh/checkout | @polar-sh/client |  | clients/packages/checkout/package.json:104 | workspace |
| workspace-member | @polar-sh/checkout | @polar-sh/i18n |  | clients/packages/checkout/package.json:105 | workspace |
| workspace-member | @polar-sh/checkout | @polar-sh/ui |  | clients/packages/checkout/package.json:106 | workspace |
| workspace-member | @polar-sh/ui | @polar-sh/currency |  | clients/packages/ui/package.json:30 | workspace |
| workspace-member | @polar-sh/ui | @polar-sh/orbit |  | clients/packages/ui/package.json:31 | workspace |
| workspace-member | @polar-sh/better-auth | @polar-sh/adapter-utils |  | clients/adapters/better-auth/package.json:78 | workspace |
| workspace-member | @polar-sh/better-auth | @polar-sh/checkout |  | clients/adapters/better-auth/package.json:79 | workspace |
| workspace-member | @polar-sh/nextjs | @polar-sh/adapter-utils |  | clients/adapters/nextjs/package.json:41 | workspace |
| workspace-member | @polar-sh/nuxt | @polar-sh/adapter-utils |  | clients/adapters/nuxt/package.json:50 | workspace |
| workspace-member | @polar-sh/tanstack-start | @polar-sh/adapter-utils |  | clients/adapters/tanstack-start/package.json:41 | workspace |
| workspace-member | example | @polar-sh/better-auth |  | clients/adapters/better-auth/example/package.json:11 | workspace |
| assets | web | web |  | clients/apps/web/package.json:6 | copy-aup copies the policy page next to the description check |
| assets | web | polar@clients |  | .github/workflows/deploy.yml:249 | the policy page is copied into server/polar/organization_review at deployment |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | server/docker-compose.yml:13, server/pyproject.toml:11 | postgresql | server/polar/postgres.py::create_async_engine |
|  | database | server/docker-compose.yml:3, server/pyproject.toml:17 | redis | server/polar/redis.py::create_redis |
|  | database | server/docker-compose.yml:43 | minio | server/polar/integrations/aws/s3/client.py::get_client |
|  | database | server/docker-compose.yml:111, server/tinybird | tinybird | server/polar/integrations/tinybird/client.py:120 |
|  | servizio o API | server/docker-compose.yml:78 | prometheus | server/polar/observability/remote_write.py:148 |
|  | servizio o API | server/docker-compose.yml:94 | grafana | server/polar/observability/slo_report/client.py:44 |
| LocalStack | servizio o API | server/docker-compose.yml:131 |  | server/polar/worker/_sqs.py::get_sqs_client |
|  | gateway | server/pyproject.toml:19, clients/apps/web/package.json:55, clients/packages/checkout/package.json:90 | stripe | server/polar/integrations/stripe/service.py:62, clients/packages/checkout/src/components/CheckoutForm.tsx:871 |
| Numeral | servizio o API | server/polar/config.py:355 |  | server/polar/tax/calculation/numeral.py:178 |
| Chargeback Stop | servizio o API | server/polar/config.py:482 |  | server/polar/integrations/chargeback_stop/endpoints.py:51 |
|  | servizio o API | server/polar/config.py:268 | resend | server/polar/email/sender.py:101, server/polar/integrations/resend/client.py:47 |
|  | servizio o API | server/polar/config.py:294 | discord | server/polar/integrations/discord/client.py:10 |
|  | servizio o API | server/pyproject.toml:16 | github | server/polar/integrations/github/client.py:65, server/polar/integrations/github_repository_benefit/service.py:85 |
|  | autenticazione | server/polar/config.py:283 | github.oauth | server/polar/auth/oauth2/github.py:18 |
|  | autenticazione | server/polar/config.py:303 | google.oauth | server/polar/auth/oauth2/google.py:14, server/polar/backoffice/auth/factor.py:15 |
|  | autenticazione | server/polar/config.py:317 | apple.signin | server/polar/auth/oauth2/apple.py:19 |
|  | servizio o API | server/polar/config.py:280 | cloudflare.turnstile | server/polar/auth/turnstile.py:7, clients/apps/web/src/components/Auth/EmailOTPForm.tsx:5 |
|  | servizio o API | server/polar/config.py:110 | slack | server/polar/integrations/slack/client.py:13 |
|  | servizio o API | server/pyproject.toml:49 | plain | server/polar/integrations/plain/service.py:1829 |
|  | servizio o API | server/polar/config.py:411 | linear | server/polar/integrations/linear/client.py:10 |
|  | servizio o API | server/pyproject.toml:23, clients/apps/web/package.json:78 | posthog | server/polar/posthog.py:59, clients/apps/web/src/app/providers.tsx:23, clients/packages/cli/src/services/telemetry.ts:23, clients/apps/mcp/src/analytics.ts:6 |
|  | servizio o API | server/pyproject.toml:22, clients/apps/web/package.json:52, clients/apps/app/package.json:42 | sentry | server/polar/sentry.py:155, clients/apps/web/src/instrumentation.ts:1, clients/apps/app/app/_layout.tsx:19 |
| Logfire | servizio o API | server/pyproject.toml:37 |  | server/polar/logfire.py:208 |
| Pydantic AI Gateway | servizio o API | server/polar/config.py:324 |  | server/polar/organization_review/analyzer.py:718, clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts:18, clients/packages/i18n/scripts/translate.ts:49 |
| Gram | servizio o API | clients/turbo.json:41 |  | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:291 |
|  | servizio o API | server/pyproject.toml:65 | firecrawl | server/polar/organization_review/collectors/firecrawl_client.py:52 |
|  | servizio o API | server/pyproject.toml:73 | google.drive | server/polar/organization_review/policy.py:16 |
|  | servizio o API | server/pyproject.toml:45, server/docker/download_ipinfo.sh:7 | ipinfo | server/polar/checkout/ip_geolocation.py:48 |
| Expo Push Service | servizio o API | server/pyproject.toml:51, clients/apps/app/package.json:48 |  | server/polar/notifications/tasks/push.py:26, clients/apps/app/providers/NotificationsProvider.tsx:58 |
| Attio | servizio o API | clients/turbo.json:45 |  | clients/apps/web/src/utils/attio.ts:1 |
|  | servizio o API | docs/package.json:17, handbook/package.json:17, vercel.toml:49 | mintlify | clients/apps/web/src/app/(main)/feedback/question/mintlify.ts:32, clients/apps/mcp/src/docs.ts:6 |
| Logo.dev | servizio o API | server/polar/config.py:377 |  | server/polar/models/customer.py:118 |
|  | servizio o API | server/polar/models/customer.py:116 | gravatar | server/polar/models/customer.py:116 |
|  | database | server/pyproject.toml:39, terraform/production/aws.tf:85 | aws.s3 | server/polar/integrations/aws/s3/client.py:19, lambda/image-resizer/handler.py:25 |
|  | coda | terraform/modules/aws_task_worker/main.tf:17 | aws.sqs | server/polar/worker/_sqs.py:82 |
|  | servizio o API | terraform/modules/aws_task_worker/main.tf:196, terraform/modules/lambda_edge_resizer/main.tf:61 | aws.lambda | server/polar/worker/aws_lambda.py::handler |
|  | servizio o API | terraform/modules/jwks_signing_key | aws.kms | server/polar/kit/encryption.py:109, server/polar/kit/signer.py:60 |
|  | servizio o API | terraform/production/aws.tf:126 | aws.secretsmanager | server/polar/kit/hash_secrets.py:52 |
|  | servizio o API | terraform/modules/cloudfront_distribution | aws.cloudfront |  |
|  | database | terraform/production/aws.tf:30, .github/workflows/deploy.yml:316 | aws.ecr |  |
| Amazon GuardDuty | servizio o API | terraform/modules/malware_protection/main.tf:41, terraform/organization/guardduty.tf |  | server/polar/file/tasks.py::guardduty_scan_result |
| Amazon EventBridge Scheduler | servizio o API | terraform/modules/aws_task_worker/main.tf:49 |  | server/polar/worker/_sqs.py:114 |
| Amazon ElastiCache | database | terraform/modules/aws_redis/main.tf:31 |  |  |
|  | servizio o API | terraform/modules/render_service/main.tf:163, infra/tailscale/render.yaml:1 | render |  |
|  | servizio o API | vercel.toml:10, clients/apps/web/vercel.json:3, terraform/modules/vercel/main.tf:8 | vercel |  |
|  | database | terraform/production/planetscale.tf:11 | planetscale |  |
|  | servizio o API | terraform/production/render.tf:177 | cloudflare |  |
|  | servizio o API | terraform/production/mcp.tf:17, clients/apps/mcp/cloudflare.config.ts | cloudflare.workers | clients/apps/mcp/src/index.ts:155 |
|  | servizio o API | infra/tailscale/render.yaml:3, server/Dockerfile:5 | tailscale |  |
|  | servizio o API | .github/workflows/deploy.yml, .github/workflows/test_server.yaml, .github/workflows/test_client.yaml | github.actions |  |
| GitHub Container Registry | database | .github/workflows/deploy.yml:227 |  |  |
|  | servizio o API | .github/workflows/release_packages.yml, .github/workflows/sdk-release.yml:129 | npm |  |
| PyPI | servizio o API | .github/workflows/sdk-release.yml:80 |  |  |
| CodSpeed | servizio o API | .github/workflows/benchmark.yaml:314 |  |  |
| Blacksmith | servizio o API | .github/workflows/test_server.yaml:21 |  |  |
| Terraform Cloud | servizio o API | terraform/global/terraform.tf, terraform/modules/terraform_cloud_run_role |  |  |

## 9. Entry points

### route

| module | method | path | declared_in | handler | at | literal | version |
| --- | --- | --- | --- | --- | --- | --- | --- |
| polar@server | GET | /healthz |  | server/polar/health/endpoints.py::healthz | server/polar/health/endpoints.py:13 |  |  |
| polar@server | GET | /auth.md |  | server/polar/agent/endpoints.py::auth_md | server/polar/agent/endpoints.py:150 |  |  |
| polar@server | GET | /.well-known/jwks.json |  | server/polar/oauth2/endpoints/well_known.py::well_known_jwks | server/polar/oauth2/endpoints/well_known.py:16 | /jwks.json |  |
| polar@server | GET | /.well-known/oauth-authorization-server |  | server/polar/oauth2/endpoints/well_known.py::well_known_openid_configuration | server/polar/oauth2/endpoints/well_known.py:23 | /oauth-authorization-server |  |
| polar@server | GET | /.well-known/openid-configuration |  | server/polar/oauth2/endpoints/well_known.py::well_known_openid_configuration | server/polar/oauth2/endpoints/well_known.py:24 | /openid-configuration |  |
| polar@server | GET | /.well-known/oauth-protected-resource |  | server/polar/oauth2/endpoints/well_known.py::well_known_oauth_protected_resource | server/polar/oauth2/endpoints/well_known.py:37 | /oauth-protected-resource |  |
| polar@server | GET | /v1/accounts/{id} |  | server/polar/account/endpoints.py::get | server/polar/account/endpoints.py:23 | /accounts/{id} |  |
| polar@server | PATCH | /v1/accounts/{id} |  | server/polar/account/endpoints.py::patch | server/polar/account/endpoints.py:30 | /accounts/{id} |  |
| polar@server | GET | /v1/accounts/{id}/credits |  | server/polar/account/endpoints.py::get_credits | server/polar/account/endpoints.py:39 | /accounts/{id}/credits |  |
| polar@server | POST | /v1/agent/identity |  | server/polar/agent/endpoints.py::create_identity | server/polar/agent/endpoints.py:41 | /identity |  |
| polar@server | POST | /v1/agent/identity/claim |  | server/polar/agent/endpoints.py::start_claim | server/polar/agent/endpoints.py:58 | /identity/claim |  |
| polar@server | GET | /v1/agent/claim/{link_token}/preview |  | server/polar/agent/endpoints.py::preview_claim | server/polar/agent/endpoints.py:85 | /claim/{link_token}/preview |  |
| polar@server | GET | /v1/agent/claim/{link_token} |  | server/polar/agent/endpoints.py::get_claim | server/polar/agent/endpoints.py:103 | /claim/{link_token} |  |
| polar@server | POST | /v1/agent/claim |  | server/polar/agent/endpoints.py::confirm_claim | server/polar/agent/endpoints.py:123 | /claim |  |
| polar@server | GET | /v1/auth/logout |  | server/polar/auth/endpoints.py::logout | server/polar/auth/endpoints.py:96 | /logout |  |
| polar@server | POST | /v1/auth/start |  | server/polar/auth/endpoints.py::start | server/polar/auth/endpoints.py:104 | /start |  |
| polar@server | GET | /v1/auth/status |  | server/polar/auth/endpoints.py::status | server/polar/auth/endpoints.py:124 | /status |  |
| polar@server | GET | /v1/auth/complete |  | server/polar/auth/endpoints.py::complete | server/polar/auth/endpoints.py:141 | /complete |  |
| polar@server | POST | /v1/auth/email-otp/request |  | server/polar/auth/endpoints.py::email_otp_request | server/polar/auth/endpoints.py:205 | /email-otp/request |  |
| polar@server | POST | /v1/auth/email-otp/verify |  | server/polar/auth/endpoints.py::email_otp_verify | server/polar/auth/endpoints.py:247 | /email-otp/verify |  |
| polar@server | GET | /v1/auth/totp |  | server/polar/auth/endpoints.py::totp_status | server/polar/auth/endpoints.py:290 | /totp |  |
| polar@server | POST | /v1/auth/totp |  | server/polar/auth/endpoints.py::totp_enroll | server/polar/auth/endpoints.py:303 | /totp |  |
| polar@server | POST | /v1/auth/totp/enable |  | server/polar/auth/endpoints.py::totp_enable | server/polar/auth/endpoints.py:328 | /totp/enable |  |
| polar@server | DELETE | /v1/auth/totp |  | server/polar/auth/endpoints.py::totp_delete | server/polar/auth/endpoints.py:356 | /totp |  |
| polar@server | POST | /v1/auth/totp/verify |  | server/polar/auth/endpoints.py::totp_verify | server/polar/auth/endpoints.py:377 | /totp/verify |  |
| polar@server | GET | /v1/auth/backup-codes |  | server/polar/auth/endpoints.py::backup_codes_status | server/polar/auth/endpoints.py:406 | /backup-codes |  |
| polar@server | POST | /v1/auth/backup-codes |  | server/polar/auth/endpoints.py::backup_codes_enroll | server/polar/auth/endpoints.py:423 | /backup-codes |  |
| polar@server | POST | /v1/auth/backup-codes/verify |  | server/polar/auth/endpoints.py::backup_codes_verify | server/polar/auth/endpoints.py:436 | /backup-codes/verify |  |
| polar@server | GET | /v1/auth/apple/authorize | server/polar/auth/endpoints.py:87 | server/polar/auth/oauth2/router.py | server/polar/auth/oauth2/router.py:58 | /authorize |  |
| polar@server | POST | /v1/auth/apple/callback | server/polar/auth/endpoints.py:87 | server/polar/auth/oauth2/router.py::_callback | server/polar/auth/oauth2/router.py:93 | /callback |  |
| polar@server | GET | /v1/auth/github/authorize | server/polar/auth/endpoints.py:89 | server/polar/auth/oauth2/router.py | server/polar/auth/oauth2/router.py:58 | /authorize |  |
| polar@server | GET | /v1/auth/github/callback | server/polar/auth/endpoints.py:89 | server/polar/auth/oauth2/router.py::_callback | server/polar/auth/oauth2/router.py:93 | /callback |  |
| polar@server | GET | /v1/auth/github/link/authorize | server/polar/auth/endpoints.py:90 | server/polar/auth/oauth2/router.py::_authorize | server/polar/auth/oauth2/router.py:219 | /authorize |  |
| polar@server | GET | /v1/auth/github/link/callback | server/polar/auth/endpoints.py:90 | server/polar/auth/oauth2/router.py | server/polar/auth/oauth2/router.py:249 | /callback |  |
| polar@server | GET | /v1/auth/google/authorize | server/polar/auth/endpoints.py:91 | server/polar/auth/oauth2/router.py | server/polar/auth/oauth2/router.py:58 | /authorize |  |
| polar@server | GET | /v1/auth/google/callback | server/polar/auth/endpoints.py:91 | server/polar/auth/oauth2/router.py::_callback | server/polar/auth/oauth2/router.py:93 | /callback |  |
| polar@server | GET | /v1/auth/google/link/authorize | server/polar/auth/endpoints.py:92 | server/polar/auth/oauth2/router.py::_authorize | server/polar/auth/oauth2/router.py:219 | /authorize |  |
| polar@server | GET | /v1/auth/google/link/callback | server/polar/auth/endpoints.py:92 | server/polar/auth/oauth2/router.py | server/polar/auth/oauth2/router.py:249 | /callback |  |
| polar@server | POST | /v1/auth/{slug}/start |  | server/polar/auth/sso/endpoints.py::start | server/polar/auth/sso/endpoints.py:115 | /start |  |
| polar@server | GET | /v1/auth/{slug}/sso/{connection_id}/authorize |  | server/polar/auth/sso/endpoints.py::authorize | server/polar/auth/sso/endpoints.py:151 | /sso/{connection_id}/authorize |  |
| polar@server | GET | /v1/auth/{slug}/sso/callback |  | server/polar/auth/sso/endpoints.py::callback | server/polar/auth/sso/endpoints.py:189 | /sso/callback |  |
| polar@server | GET | /v1/auth/{slug}/complete |  | server/polar/auth/sso/endpoints.py::complete | server/polar/auth/sso/endpoints.py:316 | /complete |  |
| polar@server | GET | /v1/benefits/ |  | server/polar/benefit/endpoints.py::list | server/polar/benefit/endpoints.py:51 | / |  |
| polar@server | GET | /v1/benefits/{id} |  | server/polar/benefit/endpoints.py::get | server/polar/benefit/endpoints.py:88 | /{id} |  |
| polar@server | GET | /v1/benefits/{id}/files |  | server/polar/benefit/endpoints.py::files | server/polar/benefit/endpoints.py:111 | /{id}/files |  |
| polar@server | GET | /v1/benefits/{id}/grants |  | server/polar/benefit/endpoints.py::grants | server/polar/benefit/endpoints.py:135 | /{id}/grants |  |
| polar@server | POST | /v1/benefits/ |  | server/polar/benefit/endpoints.py::create | server/polar/benefit/endpoints.py:175 | / |  |
| polar@server | POST | /v1/benefits/ |  | server/polar/benefit/endpoints.py::create_v2027_01 | server/polar/benefit/endpoints.py:198 | / | 2027-01 |
| polar@server | PATCH | /v1/benefits/{id} |  | server/polar/benefit/endpoints.py::update | server/polar/benefit/endpoints.py:229 | /{id} |  |
| polar@server | DELETE | /v1/benefits/{id} |  | server/polar/benefit/endpoints.py::delete | server/polar/benefit/endpoints.py:259 | /{id} |  |
| polar@server | GET | /v1/benefit-grants/ |  | server/polar/benefit/grant/endpoints.py::list | server/polar/benefit/grant/endpoints.py:23 | / |  |
| polar@server | POST | /v1/benefits/slack/preview-channel-name |  | server/polar/benefit/strategies/slack_shared_channel/endpoints.py::preview_channel_name | server/polar/benefit/strategies/slack_shared_channel/endpoints.py:47 | /preview-channel-name |  |
| polar@server | GET | /v1/catalogs/ |  | server/polar/catalog/endpoints.py::list | server/polar/catalog/endpoints.py:28 | / |  |
| polar@server | GET | /v1/catalogs/{id} |  | server/polar/catalog/endpoints.py::get | server/polar/catalog/endpoints.py:62 | /{id} |  |
| polar@server | POST | /v1/catalogs/{id}/publish |  | server/polar/catalog/endpoints.py::publish | server/polar/catalog/endpoints.py:80 | /{id}/publish |  |
| polar@server | GET | /v1/checkouts/ |  | server/polar/checkout/endpoints.py::list | server/polar/checkout/endpoints.py:113 | / |  |
| polar@server | GET | /v1/checkouts/{id} |  | server/polar/checkout/endpoints.py::get | server/polar/checkout/endpoints.py:148 | /{id} |  |
| polar@server | POST | /v1/checkouts/ |  | server/polar/checkout/endpoints.py::create | server/polar/checkout/endpoints.py:169 | / |  |
| polar@server | POST | /v1/checkouts/ |  | server/polar/checkout/endpoints.py::create_v2027_01 | server/polar/checkout/endpoints.py:188 | / | 2027-01 |
| polar@server | PATCH | /v1/checkouts/{id} |  | server/polar/checkout/endpoints.py::update | server/polar/checkout/endpoints.py:209 | /{id} |  |
| polar@server | PATCH | /v1/checkouts/{id} |  | server/polar/checkout/endpoints.py::update_v2027_01 | server/polar/checkout/endpoints.py:243 | /{id} | 2027-01 |
| polar@server | GET | /v1/checkouts/client/{client_secret} |  | server/polar/checkout/endpoints.py::client_get | server/polar/checkout/endpoints.py:279 | /client/{client_secret} |  |
| polar@server | PATCH | /v1/checkouts/client/{client_secret} |  | server/polar/checkout/endpoints.py::client_update | server/polar/checkout/endpoints.py:293 | /client/{client_secret} |  |
| polar@server | PATCH | /v1/checkouts/client/{client_secret} |  | server/polar/checkout/endpoints.py::client_update_v2027_01 | server/polar/checkout/endpoints.py:321 | /client/{client_secret} | 2027-01 |
| polar@server | POST | /v1/checkouts/client/{client_secret}/confirm |  | server/polar/checkout/endpoints.py::client_confirm | server/polar/checkout/endpoints.py:351 | /client/{client_secret}/confirm |  |
| polar@server | POST | /v1/checkouts/client/{client_secret}/confirm |  | server/polar/checkout/endpoints.py::client_confirm_v2027_01 | server/polar/checkout/endpoints.py:384 | /client/{client_secret}/confirm | 2027-01 |
| polar@server | POST | /v1/checkouts/client/{client_secret}/cancel-payment |  | server/polar/checkout/endpoints.py::client_cancel_payment | server/polar/checkout/endpoints.py:419 | /client/{client_secret}/cancel-payment |  |
| polar@server | POST | /v1/checkouts/client/{client_secret}/opened |  | server/polar/checkout/endpoints.py::client_opened | server/polar/checkout/endpoints.py:454 | /client/{client_secret}/opened |  |
| polar@server | GET | /v1/checkouts/client/{client_secret}/embed-policy |  | server/polar/checkout/endpoints.py::client_embed_policy | server/polar/checkout/endpoints.py:480 | /client/{client_secret}/embed-policy |  |
| polar@server | GET | /v1/checkouts/client/{client_secret}/stream |  | server/polar/checkout/endpoints.py::client_stream | server/polar/checkout/endpoints.py:522 | /client/{client_secret}/stream |  |
| polar@server | GET | /v1/checkout-links/ |  | server/polar/checkout_link/endpoints.py::list | server/polar/checkout_link/endpoints.py:61 | / |  |
| polar@server | GET | /v1/checkout-links/{id} |  | server/polar/checkout_link/endpoints.py::get | server/polar/checkout_link/endpoints.py:91 | /{id} |  |
| polar@server | POST | /v1/checkout-links/ |  | server/polar/checkout_link/endpoints.py::create | server/polar/checkout_link/endpoints.py:113 | / |  |
| polar@server | POST | /v1/checkout-links/ |  | server/polar/checkout_link/endpoints.py::create_v2027_01 | server/polar/checkout_link/endpoints.py:133 | / | 2027-01 |
| polar@server | PATCH | /v1/checkout-links/{id} |  | server/polar/checkout_link/endpoints.py::update | server/polar/checkout_link/endpoints.py:155 | /{id} |  |
| polar@server | DELETE | /v1/checkout-links/{id} |  | server/polar/checkout_link/endpoints.py::delete | server/polar/checkout_link/endpoints.py:182 | /{id} |  |
| polar@server | GET | /v1/checkout-links/{client_secret}/redirect |  | server/polar/checkout_link/endpoints.py::redirect | server/polar/checkout_link/endpoints.py:205 | /{client_secret}/redirect |  |
| polar@server | GET | /v1/cli/listen/{id} |  | server/polar/cli/endpoints.py::listen | server/polar/cli/endpoints.py:79 | /listen/{id} |  |
| polar@server | GET | /v1/cli/events |  | server/polar/cli/endpoints.py::events | server/polar/cli/endpoints.py:127 | /events |  |
| polar@server | POST | /v1/cli/trigger/{id} |  | server/polar/cli/endpoints.py::trigger | server/polar/cli/endpoints.py:143 | /trigger/{id} |  |
| polar@server | GET | /v1/custom-fields/ |  | server/polar/custom_field/endpoints.py::list | server/polar/custom_field/endpoints.py:42 | / |  |
| polar@server | GET | /v1/custom-fields/{id} |  | server/polar/custom_field/endpoints.py::get | server/polar/custom_field/endpoints.py:70 | /{id} |  |
| polar@server | POST | /v1/custom-fields/ |  | server/polar/custom_field/endpoints.py::create | server/polar/custom_field/endpoints.py:93 | / |  |
| polar@server | PATCH | /v1/custom-fields/{id} |  | server/polar/custom_field/endpoints.py::update | server/polar/custom_field/endpoints.py:109 | /{id} |  |
| polar@server | DELETE | /v1/custom-fields/{id} |  | server/polar/custom_field/endpoints.py::delete | server/polar/custom_field/endpoints.py:135 | /{id} |  |
| polar@server | GET | /v1/customers/ |  | server/polar/customer/endpoints.py::list | server/polar/customer/endpoints.py:80 | / |  |
| polar@server | GET | /v1/customers/export |  | server/polar/customer/endpoints.py::export | server/polar/customer/endpoints.py:117 | /export |  |
| polar@server | GET | /v1/customers/growth |  | server/polar/customer/endpoints.py::growth | server/polar/customer/endpoints.py:179 | /growth |  |
| polar@server | GET | /v1/customers/top |  | server/polar/customer/endpoints.py::top | server/polar/customer/endpoints.py:209 | /top |  |
| polar@server | GET | /v1/customers/{id} |  | server/polar/customer/endpoints.py::get | server/polar/customer/endpoints.py:242 | /{id} |  |
| polar@server | GET | /v1/customers/external/{external_id} |  | server/polar/customer/endpoints.py::get_external | server/polar/customer/endpoints.py:264 | /external/{external_id} |  |
| polar@server | GET | /v1/customers/{id}/state |  | server/polar/customer/endpoints.py::get_state | server/polar/customer/endpoints.py:286 | /{id}/state |  |
| polar@server | GET | /v1/customers/external/{external_id}/state |  | server/polar/customer/endpoints.py::get_state_external | server/polar/customer/endpoints.py:316 | /external/{external_id}/state |  |
| polar@server | GET | /v1/customers/{id}/payment-methods |  | server/polar/customer/endpoints.py::list_payment_methods | server/polar/customer/endpoints.py:360 | /{id}/payment-methods |  |
| polar@server | GET | /v1/customers/external/{external_id}/payment-methods |  | server/polar/customer/endpoints.py::list_payment_methods_external | server/polar/customer/endpoints.py:390 | /external/{external_id}/payment-methods |  |
| polar@server | POST | /v1/customers/ |  | server/polar/customer/endpoints.py::create | server/polar/customer/endpoints.py:420 | / |  |
| polar@server | PATCH | /v1/customers/{id} |  | server/polar/customer/endpoints.py::update | server/polar/customer/endpoints.py:441 | /{id} |  |
| polar@server | PATCH | /v1/customers/external/{external_id} |  | server/polar/customer/endpoints.py::update_external | server/polar/customer/endpoints.py:470 | /external/{external_id} |  |
| polar@server | DELETE | /v1/customers/{id} |  | server/polar/customer/endpoints.py::delete | server/polar/customer/endpoints.py:499 | /{id} |  |
| polar@server | DELETE | /v1/customers/external/{external_id} |  | server/polar/customer/endpoints.py::delete_external | server/polar/customer/endpoints.py:551 | /external/{external_id} |  |
| polar@server | GET | /v1/customer-meters/ |  | server/polar/customer_meter/endpoints.py::list | server/polar/customer_meter/endpoints.py:40 | / |  |
| polar@server | GET | /v1/customer-meters/{id} |  | server/polar/customer_meter/endpoints.py::get | server/polar/customer_meter/endpoints.py:71 | /{id} |  |
| polar@server | POST | /v1/customer-meters/credits |  | server/polar/customer_meter/endpoints.py::credits | server/polar/customer_meter/endpoints.py:91 | /credits |  |
| polar@server | POST | /v1/customer-meters/credits/{id}/reverse |  | server/polar/customer_meter/endpoints.py::reverse_credit | server/polar/customer_meter/endpoints.py:136 | /credits/{id}/reverse |  |
| polar@server | POST | /v1/customer-portal/customer-session/start |  | server/polar/customer_portal/auth/endpoints.py::start | server/polar/customer_portal/auth/endpoints.py:45 | /start |  |
| polar@server | POST | /v1/customer-portal/customer-session/email-otp/request |  | server/polar/customer_portal/auth/endpoints.py::email_otp_request | server/polar/customer_portal/auth/endpoints.py:68 | /email-otp/request |  |
| polar@server | POST | /v1/customer-portal/customer-session/email-otp/verify |  | server/polar/customer_portal/auth/endpoints.py::email_otp_verify | server/polar/customer_portal/auth/endpoints.py:123 | /email-otp/verify |  |
| polar@server | GET | /v1/customer-portal/customer-session/introspect |  | server/polar/customer_portal/endpoints/customer_session.py::introspect | server/polar/customer_portal/endpoints/customer_session.py:17 | /introspect |  |
| polar@server | GET | /v1/customer-portal/customer-session/user |  | server/polar/customer_portal/endpoints/customer_session.py::get_authenticated_user | server/polar/customer_portal/endpoints/customer_session.py:32 | /user |  |
| polar@server | GET | /v1/customer-portal/benefit-grants/ |  | server/polar/customer_portal/endpoints/benefit_grant.py::list | server/polar/customer_portal/endpoints/benefit_grant.py:49 | / |  |
| polar@server | GET | /v1/customer-portal/benefit-grants/{id} |  | server/polar/customer_portal/endpoints/benefit_grant.py::get | server/polar/customer_portal/endpoints/benefit_grant.py:83 | /{id} |  |
| polar@server | PATCH | /v1/customer-portal/benefit-grants/{id} |  | server/polar/customer_portal/endpoints/benefit_grant.py::update | server/polar/customer_portal/endpoints/benefit_grant.py:105 | /{id} |  |
| polar@server | GET | /v1/customer-portal/customers/stream |  | server/polar/customer_portal/endpoints/customer.py::stream | server/polar/customer_portal/endpoints/customer.py:57 | /stream |  |
| polar@server | GET | /v1/customer-portal/customers/me |  | server/polar/customer_portal/endpoints/customer.py::get | server/polar/customer_portal/endpoints/customer.py:70 | /me |  |
| polar@server | GET | /v1/customer-portal/customers/me/embed-policy |  | server/polar/customer_portal/endpoints/customer.py::get_embed_policy | server/polar/customer_portal/endpoints/customer.py:77 | /me/embed-policy |  |
| polar@server | GET | /v1/customer-portal/customers/me/export |  | server/polar/customer_portal/endpoints/customer.py::export | server/polar/customer_portal/endpoints/customer.py:98 | /me/export |  |
| polar@server | PATCH | /v1/customer-portal/customers/me |  | server/polar/customer_portal/endpoints/customer.py::update | server/polar/customer_portal/endpoints/customer.py:124 | /me |  |
| polar@server | GET | /v1/customer-portal/customers/me/payment-methods |  | server/polar/customer_portal/endpoints/customer.py::list_payment_methods | server/polar/customer_portal/endpoints/customer.py:143 | /me/payment-methods |  |
| polar@server | POST | /v1/customer-portal/customers/me/payment-methods |  | server/polar/customer_portal/endpoints/customer.py::add_payment_method | server/polar/customer_portal/endpoints/customer.py:168 | /me/payment-methods |  |
| polar@server | POST | /v1/customer-portal/customers/me/payment-methods/confirm |  | server/polar/customer_portal/endpoints/customer.py::confirm_payment_method | server/polar/customer_portal/endpoints/customer.py:196 | /me/payment-methods/confirm |  |
| polar@server | DELETE | /v1/customer-portal/customers/me/payment-methods/{id} |  | server/polar/customer_portal/endpoints/customer.py::delete_payment_method | server/polar/customer_portal/endpoints/customer.py:220 | /me/payment-methods/{id} |  |
| polar@server | POST | /v1/customer-portal/customers/me/email-update/request |  | server/polar/customer_portal/endpoints/customer_email_update.py::request_email_update | server/polar/customer_portal/endpoints/customer_email_update.py:37 | /request |  |
| polar@server | GET | /v1/customer-portal/customers/me/email-update/check |  | server/polar/customer_portal/endpoints/customer_email_update.py::check_email_update | server/polar/customer_portal/endpoints/customer_email_update.py:77 | /check |  |
| polar@server | POST | /v1/customer-portal/customers/me/email-update/verify |  | server/polar/customer_portal/endpoints/customer_email_update.py::verify_email_update | server/polar/customer_portal/endpoints/customer_email_update.py:96 | /verify |  |
| polar@server | GET | /v1/customer-portal/meters/ |  | server/polar/customer_portal/endpoints/customer_meter.py::list | server/polar/customer_portal/endpoints/customer_meter.py:34 | / |  |
| polar@server | GET | /v1/customer-portal/meters/{id} |  | server/polar/customer_portal/endpoints/customer_meter.py::get | server/polar/customer_portal/endpoints/customer_meter.py:63 | /{id} |  |
| polar@server | GET | /v1/customer-portal/seats |  | server/polar/customer_portal/endpoints/customer_seat.py::list_seats | server/polar/customer_portal/endpoints/customer_seat.py:33 | "" |  |
| polar@server | POST | /v1/customer-portal/seats |  | server/polar/customer_portal/endpoints/customer_seat.py::assign_seat | server/polar/customer_portal/endpoints/customer_seat.py:104 | "" |  |
| polar@server | DELETE | /v1/customer-portal/seats/{seat_id} |  | server/polar/customer_portal/endpoints/customer_seat.py::revoke_seat | server/polar/customer_portal/endpoints/customer_seat.py:137 | /{seat_id} |  |
| polar@server | POST | /v1/customer-portal/seats/{seat_id}/resend |  | server/polar/customer_portal/endpoints/customer_seat.py::resend_invitation | server/polar/customer_portal/endpoints/customer_seat.py:161 | /{seat_id}/resend |  |
| polar@server | GET | /v1/customer-portal/seats/subscriptions |  | server/polar/customer_portal/endpoints/customer_seat.py::list_claimed_subscriptions | server/polar/customer_portal/endpoints/customer_seat.py:186 | /subscriptions |  |
| polar@server | GET | /v1/customer-portal/downloadables/ |  | server/polar/customer_portal/endpoints/downloadables.py::list | server/polar/customer_portal/endpoints/downloadables.py:22 | / |  |
| polar@server | GET | /v1/customer-portal/downloadables/{token} |  | server/polar/customer_portal/endpoints/downloadables.py::get | server/polar/customer_portal/endpoints/downloadables.py:47 | /{token} |  |
| polar@server | GET | /v1/customer-portal/license-keys/ |  | server/polar/customer_portal/endpoints/license_keys.py::list | server/polar/customer_portal/endpoints/license_keys.py:63 | / |  |
| polar@server | GET | /v1/customer-portal/license-keys/{id} |  | server/polar/customer_portal/endpoints/license_keys.py::get | server/polar/customer_portal/endpoints/license_keys.py:92 | /{id} |  |
| polar@server | POST | /v1/customer-portal/license-keys/{id}/rotate |  | server/polar/customer_portal/endpoints/license_keys.py::rotate | server/polar/customer_portal/endpoints/license_keys.py:117 | /{id}/rotate |  |
| polar@server | POST | /v1/customer-portal/license-keys/validate |  | server/polar/customer_portal/endpoints/license_keys.py::validate | server/polar/customer_portal/endpoints/license_keys.py:145 | /validate |  |
| polar@server | POST | /v1/customer-portal/license-keys/activate |  | server/polar/customer_portal/endpoints/license_keys.py::activate | server/polar/customer_portal/endpoints/license_keys.py:176 | /activate |  |
| polar@server | POST | /v1/customer-portal/license-keys/deactivate |  | server/polar/customer_portal/endpoints/license_keys.py::deactivate | server/polar/customer_portal/endpoints/license_keys.py:208 | /deactivate |  |
| polar@server | GET | /v1/customer-portal/members |  | server/polar/customer_portal/endpoints/member.py::list_members | server/polar/customer_portal/endpoints/member.py:41 | "" |  |
| polar@server | POST | /v1/customer-portal/members |  | server/polar/customer_portal/endpoints/member.py::add_member | server/polar/customer_portal/endpoints/member.py:85 | "" |  |
| polar@server | PATCH | /v1/customer-portal/members/{id} |  | server/polar/customer_portal/endpoints/member.py::update_member | server/polar/customer_portal/endpoints/member.py:136 | /{id} |  |
| polar@server | DELETE | /v1/customer-portal/members/{id} |  | server/polar/customer_portal/endpoints/member.py::remove_member | server/polar/customer_portal/endpoints/member.py:199 | /{id} |  |
| polar@server | GET | /v1/customer-portal/oauth-accounts/authorize |  | server/polar/customer_portal/endpoints/oauth_accounts.py::authorize | server/polar/customer_portal/endpoints/oauth_accounts.py:81 | /authorize |  |
| polar@server | GET | /v1/customer-portal/oauth-accounts/callback |  | server/polar/customer_portal/endpoints/oauth_accounts.py::callback | server/polar/customer_portal/endpoints/oauth_accounts.py:115 | /callback |  |
| polar@server | GET | /v1/customer-portal/orders/ |  | server/polar/customer_portal/endpoints/order.py::list | server/polar/customer_portal/endpoints/order.py:76 | / |  |
| polar@server | GET | /v1/customer-portal/orders/{id} |  | server/polar/customer_portal/endpoints/order.py::get | server/polar/customer_portal/endpoints/order.py:104 | /{id} |  |
| polar@server | PATCH | /v1/customer-portal/orders/{id} |  | server/polar/customer_portal/endpoints/order.py::update | server/polar/customer_portal/endpoints/order.py:124 | /{id} |  |
| polar@server | POST | /v1/customer-portal/orders/{id}/invoice |  | server/polar/customer_portal/endpoints/order.py::generate_invoice | server/polar/customer_portal/endpoints/order.py:145 | /{id}/invoice |  |
| polar@server | GET | /v1/customer-portal/orders/{id}/invoice |  | server/polar/customer_portal/endpoints/order.py::invoice | server/polar/customer_portal/endpoints/order.py:176 | /{id}/invoice |  |
| polar@server | GET | /v1/customer-portal/orders/{id}/receipt |  | server/polar/customer_portal/endpoints/order.py::receipt | server/polar/customer_portal/endpoints/order.py:197 | /{id}/receipt |  |
| polar@server | GET | /v1/customer-portal/orders/{id}/payment-status |  | server/polar/customer_portal/endpoints/order.py::get_payment_status | server/polar/customer_portal/endpoints/order.py:224 | /{id}/payment-status |  |
| polar@server | POST | /v1/customer-portal/orders/{id}/confirm-payment |  | server/polar/customer_portal/endpoints/order.py::confirm_retry_payment | server/polar/customer_portal/endpoints/order.py:256 | /{id}/confirm-payment |  |
| polar@server | GET | /v1/customer-portal/organizations/{slug} |  | server/polar/customer_portal/endpoints/organization.py::get | server/polar/customer_portal/endpoints/organization.py:25 | /{slug} |  |
| polar@server | GET | /v1/customer-portal/subscriptions/ |  | server/polar/customer_portal/endpoints/subscription.py::list | server/polar/customer_portal/endpoints/subscription.py:65 | / |  |
| polar@server | GET | /v1/customer-portal/subscriptions/{id} |  | server/polar/customer_portal/endpoints/subscription.py::get | server/polar/customer_portal/endpoints/subscription.py:93 | /{id} |  |
| polar@server | GET | /v1/customer-portal/subscriptions/{id}/charge-preview |  | server/polar/customer_portal/endpoints/subscription.py::get_charge_preview | server/polar/customer_portal/endpoints/subscription.py:115 | /{id}/charge-preview |  |
| polar@server | GET | /v1/customer-portal/subscriptions/{id}/meter-charge-preview |  | server/polar/customer_portal/endpoints/subscription.py::get_meter_charge_preview | server/polar/customer_portal/endpoints/subscription.py:152 | /{id}/meter-charge-preview |  |
| polar@server | GET | /v1/customer-portal/subscriptions/{id}/cancel-preview |  | server/polar/customer_portal/endpoints/subscription.py::get_cancel_preview | server/polar/customer_portal/endpoints/subscription.py:184 | /{id}/cancel-preview |  |
| polar@server | POST | /v1/customer-portal/subscriptions/{id}/change-preview |  | server/polar/customer_portal/endpoints/subscription.py::preview_change | server/polar/customer_portal/endpoints/subscription.py:207 | /{id}/change-preview |  |
| polar@server | PATCH | /v1/customer-portal/subscriptions/{id} |  | server/polar/customer_portal/endpoints/subscription.py::update | server/polar/customer_portal/endpoints/subscription.py:242 | /{id} |  |
| polar@server | DELETE | /v1/customer-portal/subscriptions/{id} |  | server/polar/customer_portal/endpoints/subscription.py::cancel | server/polar/customer_portal/endpoints/subscription.py:311 | /{id} |  |
| polar@server | POST | /v1/customer-portal/subscriptions/{id}/revoke |  | server/polar/customer_portal/endpoints/subscription.py::revoke | server/polar/customer_portal/endpoints/subscription.py:352 | /{id}/revoke |  |
| polar@server | GET | /v1/customer-portal/wallets/ |  | server/polar/customer_portal/endpoints/wallet.py::list | server/polar/customer_portal/endpoints/wallet.py:28 | / |  |
| polar@server | GET | /v1/customer-portal/wallets/{id} |  | server/polar/customer_portal/endpoints/wallet.py::get | server/polar/customer_portal/endpoints/wallet.py:51 | /{id} |  |
| polar@server | POST | /v1/customer-seats |  | server/polar/customer_seat/endpoints.py::assign_seat | server/polar/customer_seat/endpoints.py:42 | "" |  |
| polar@server | GET | /v1/customer-seats |  | server/polar/customer_seat/endpoints.py::list_seats | server/polar/customer_seat/endpoints.py:115 | "" |  |
| polar@server | DELETE | /v1/customer-seats/{seat_id} |  | server/polar/customer_seat/endpoints.py::revoke_seat | server/polar/customer_seat/endpoints.py:182 | /{seat_id} |  |
| polar@server | POST | /v1/customer-seats/{seat_id}/resend |  | server/polar/customer_seat/endpoints.py::resend_invitation | server/polar/customer_seat/endpoints.py:216 | /{seat_id}/resend |  |
| polar@server | GET | /v1/customer-seats/claim/{invitation_token} |  | server/polar/customer_seat/endpoints.py::get_claim_info | server/polar/customer_seat/endpoints.py:252 | /claim/{invitation_token} |  |
| polar@server | GET | /v1/customer-seats/claim/{invitation_token}/stream |  | server/polar/customer_seat/endpoints.py::claim_stream | server/polar/customer_seat/endpoints.py:303 | /claim/{invitation_token}/stream |  |
| polar@server | POST | /v1/customer-seats/claim |  | server/polar/customer_seat/endpoints.py::claim_seat | server/polar/customer_seat/endpoints.py:323 | /claim |  |
| polar@server | POST | /v1/customer-sessions/ |  | server/polar/customer_session/endpoints.py::create | server/polar/customer_session/endpoints.py:27 | / |  |
| polar@server | GET | /v1/config/ |  | server/polar/declarative_config/endpoints.py::export | server/polar/declarative_config/endpoints.py:57 | / |  |
| polar@server | POST | /v1/config/init |  | server/polar/declarative_config/endpoints.py::init | server/polar/declarative_config/endpoints.py:110 | /init |  |
| polar@server | POST | /v1/config/disable |  | server/polar/declarative_config/endpoints.py::disable | server/polar/declarative_config/endpoints.py:154 | /disable |  |
| polar@server | POST | /v1/config/apply |  | server/polar/declarative_config/endpoints.py::apply | server/polar/declarative_config/endpoints.py:192 | /apply |  |
| polar@server | POST | /v1/config/plan |  | server/polar/declarative_config/endpoints.py::plan | server/polar/declarative_config/endpoints.py:259 | /plan |  |
| polar@server | POST | /v1/config/prune |  | server/polar/declarative_config/endpoints.py::prune | server/polar/declarative_config/endpoints.py:300 | /prune |  |
| polar@server | GET | /v1/discounts/ |  | server/polar/discount/endpoints.py::list | server/polar/discount/endpoints.py:38 | / |  |
| polar@server | GET | /v1/discounts/{id} |  | server/polar/discount/endpoints.py::get | server/polar/discount/endpoints.py:65 | /{id} |  |
| polar@server | POST | /v1/discounts/ |  | server/polar/discount/endpoints.py::create | server/polar/discount/endpoints.py:92 | / |  |
| polar@server | POST | /v1/discounts/ |  | server/polar/discount/endpoints.py::create_v2027_01 | server/polar/discount/endpoints.py:111 | / | 2027-01 |
| polar@server | PATCH | /v1/discounts/{id} |  | server/polar/discount/endpoints.py::update | server/polar/discount/endpoints.py:132 | /{id} |  |
| polar@server | PATCH | /v1/discounts/{id} |  | server/polar/discount/endpoints.py::update_v2027_01 | server/polar/discount/endpoints.py:158 | /{id} | 2027-01 |
| polar@server | DELETE | /v1/discounts/{id} |  | server/polar/discount/endpoints.py::delete | server/polar/discount/endpoints.py:186 | /{id} |  |
| polar@server | GET | /v1/disputes/ |  | server/polar/dispute/endpoints.py::list | server/polar/dispute/endpoints.py:26 | / |  |
| polar@server | GET | /v1/disputes/{id} |  | server/polar/dispute/endpoints.py::get | server/polar/dispute/endpoints.py:53 | /{id} |  |
| polar@server | POST | /v1/disputes/{id}/accept |  | server/polar/dispute/endpoints.py::accept | server/polar/dispute/endpoints.py:73 | /{id}/accept |  |
| polar@server | POST | /v1/email-update/request |  | server/polar/email_update/endpoints.py::request_email_update | server/polar/email_update/endpoints.py:22 | /request |  |
| polar@server | POST | /v1/email-update/verify |  | server/polar/email_update/endpoints.py::verify_email_update | server/polar/email_update/endpoints.py:48 | /verify |  |
| polar@server | GET | /v1/events/ |  | server/polar/event/endpoints.py::list | server/polar/event/endpoints.py:67 | / |  |
| polar@server | GET | /v1/events/statistics/by-type |  | server/polar/event/endpoints.py::get_statistics_by_type | server/polar/event/endpoints.py:139 | /statistics/by-type |  |
| polar@server | GET | /v1/events/statistics/histogram |  | server/polar/event/endpoints.py::get_histogram | server/polar/event/endpoints.py:175 | /statistics/histogram |  |
| polar@server | GET | /v1/events/statistics/by-property |  | server/polar/event/endpoints.py::get_statistics_by_property | server/polar/event/endpoints.py:222 | /statistics/by-property |  |
| polar@server | GET | /v1/events/statistics/by-customer |  | server/polar/event/endpoints.py::get_statistics_by_customer | server/polar/event/endpoints.py:253 | /statistics/by-customer |  |
| polar@server | GET | /v1/events/statistics/by-variance |  | server/polar/event/endpoints.py::get_statistics_by_variance | server/polar/event/endpoints.py:284 | /statistics/by-variance |  |
| polar@server | GET | /v1/events/statistics/timeseries |  | server/polar/event/endpoints.py::list_statistics_timeseries | server/polar/event/endpoints.py:316 | /statistics/timeseries |  |
| polar@server | GET | /v1/events/names |  | server/polar/event/endpoints.py::list_names | server/polar/event/endpoints.py:375 | /names |  |
| polar@server | GET | /v1/events/{id} |  | server/polar/event/endpoints.py::get | server/polar/event/endpoints.py:403 | /{id} |  |
| polar@server | POST | /v1/events/ingest |  | server/polar/event/endpoints.py::ingest | server/polar/event/endpoints.py:430 | /ingest |  |
| polar@server | POST | /v1/events/ingest |  | server/polar/event/endpoints.py::ingest_v2027_01 | server/polar/event/endpoints.py:442 | /ingest | 2027-01 |
| polar@server | GET | /v1/event-types/ |  | server/polar/event_type/endpoints.py::list | server/polar/event_type/endpoints.py:19 | / |  |
| polar@server | PATCH | /v1/event-types/{id} |  | server/polar/event_type/endpoints.py::update | server/polar/event_type/endpoints.py:49 | /{id} |  |
| polar@server | GET | /v1/stream/user |  | server/polar/eventstream/endpoints.py::user_stream | server/polar/eventstream/endpoints.py:85 | /user |  |
| polar@server | GET | /v1/stream/organizations/{id} |  | server/polar/eventstream/endpoints.py::org_stream | server/polar/eventstream/endpoints.py:97 | /organizations/{id} |  |
| polar@server | POST | /v1/feedbacks/ |  | server/polar/feedback/endpoints.py::submit | server/polar/feedback/endpoints.py:16 | / |  |
| polar@server | GET | /v1/files/ |  | server/polar/file/endpoints.py::list | server/polar/file/endpoints.py:55 | / |  |
| polar@server | GET | /v1/files/{id}/download |  | server/polar/file/endpoints.py::download | server/polar/file/endpoints.py:82 | /{id}/download |  |
| polar@server | POST | /v1/files/ |  | server/polar/file/endpoints.py::create | server/polar/file/endpoints.py:118 | / |  |
| polar@server | POST | /v1/files/{id}/uploaded |  | server/polar/file/endpoints.py::uploaded | server/polar/file/endpoints.py:147 | /{id}/uploaded |  |
| polar@server | PATCH | /v1/files/{id} |  | server/polar/file/endpoints.py::update | server/polar/file/endpoints.py:180 | /{id} |  |
| polar@server | DELETE | /v1/files/{id} |  | server/polar/file/endpoints.py::delete | server/polar/file/endpoints.py:211 | /{id} |  |
| polar@server | POST | /v1/integrations/chargeback-stop/webhook |  | server/polar/integrations/chargeback_stop/endpoints.py::webhook | server/polar/integrations/chargeback_stop/endpoints.py:51 | /webhook |  |
| polar@server | GET | /v1/integrations/discord/bot/authorize |  | server/polar/integrations/discord/endpoints.py::discord_bot_authorize | server/polar/integrations/discord/endpoints.py:54 | /bot/authorize |  |
| polar@server | GET | /v1/integrations/discord/bot/callback |  | server/polar/integrations/discord/endpoints.py::discord_bot_callback | server/polar/integrations/discord/endpoints.py:91 | /bot/callback |  |
| polar@server | GET | /v1/integrations/discord/guild/lookup |  | server/polar/integrations/discord/endpoints.py::discord_guild_lookup | server/polar/integrations/discord/endpoints.py:148 | /guild/lookup |  |
| polar@server | POST | /v1/integrations/github/secret-scanning |  | server/polar/integrations/github/endpoints.py::secret_scanning | server/polar/integrations/github/endpoints.py:15 | /secret-scanning |  |
| polar@server | GET | /v1/integrations/github_repository_benefit/user/authorize |  | server/polar/integrations/github_repository_benefit/endpoints.py::user_authorize | server/polar/integrations/github_repository_benefit/endpoints.py:67 | /user/authorize |  |
| polar@server | GET | /v1/integrations/github_repository_benefit/user/callback |  | server/polar/integrations/github_repository_benefit/endpoints.py::user_callback | server/polar/integrations/github_repository_benefit/endpoints.py:87 | /user/callback |  |
| polar@server | GET | /v1/integrations/github_repository_benefit/user/repositories |  | server/polar/integrations/github_repository_benefit/endpoints.py::user_repositories | server/polar/integrations/github_repository_benefit/endpoints.py:116 | /user/repositories |  |
| polar@server | GET | /v1/integrations/github_repository_benefit/installation/install |  | server/polar/integrations/github_repository_benefit/endpoints.py::installation_install | server/polar/integrations/github_repository_benefit/endpoints.py:154 | /installation/install |  |
| polar@server | GET | /v1/integrations/github_repository_benefit/installation/callback |  | server/polar/integrations/github_repository_benefit/endpoints.py::installation_callback | server/polar/integrations/github_repository_benefit/endpoints.py:167 | /installation/callback |  |
| polar@server | POST | /v1/integrations/plain/cards |  | server/polar/integrations/plain/endpoints.py::get_cards | server/polar/integrations/plain/endpoints.py:17 | /cards |  |
| polar@server | POST | /v1/integrations/polar/webhook |  | server/polar/integrations/polar/endpoints.py::webhook | server/polar/integrations/polar/endpoints.py:37 | /webhook |  |
| polar@server | POST | /v1/integrations/resend/webhook |  | server/polar/integrations/resend/endpoints.py::webhook | server/polar/integrations/resend/endpoints.py:67 | /webhook |  |
| polar@server | GET | /v1/integrations/slack |  | server/polar/integrations/slack/endpoints.py::list_integrations | server/polar/integrations/slack/endpoints.py:87 | "" |  |
| polar@server | GET | /v1/integrations/slack/users |  | server/polar/integrations/slack/endpoints.py::list_workspace_users | server/polar/integrations/slack/endpoints.py:112 | /users |  |
| polar@server | POST | /v1/integrations/slack/manifest |  | server/polar/integrations/slack/endpoints.py::post_manifest | server/polar/integrations/slack/endpoints.py:130 | /manifest |  |
| polar@server | POST | /v1/integrations/slack/credentials |  | server/polar/integrations/slack/endpoints.py::post_credentials | server/polar/integrations/slack/endpoints.py:139 | /credentials |  |
| polar@server | GET | /v1/integrations/slack/authorize |  | server/polar/integrations/slack/endpoints.py::authorize | server/polar/integrations/slack/endpoints.py:164 | /authorize |  |
| polar@server | GET | /v1/integrations/slack/callback |  | server/polar/integrations/slack/endpoints.py::callback | server/polar/integrations/slack/endpoints.py:188 | /callback |  |
| polar@server | GET | /v1/integrations/slack/{id} |  | server/polar/integrations/slack/endpoints.py::get_integration | server/polar/integrations/slack/endpoints.py:225 | /{id} |  |
| polar@server | DELETE | /v1/integrations/slack/{id} |  | server/polar/integrations/slack/endpoints.py::delete_integration | server/polar/integrations/slack/endpoints.py:239 | /{id} |  |
| polar@server | POST | /v1/integrations/slack/events |  | server/polar/integrations/slack/endpoints.py::events | server/polar/integrations/slack/endpoints.py:253 | /events |  |
| polar@server | GET | /v1/integrations/stripe/refresh |  | server/polar/integrations/stripe/endpoints.py::stripe_connect_refresh | server/polar/integrations/stripe/endpoints.py:68 | /refresh |  |
| polar@server | POST | /v1/integrations/stripe/webhook |  | server/polar/integrations/stripe/endpoints.py::webhook | server/polar/integrations/stripe/endpoints.py:122 | /webhook |  |
| polar@server | POST | /v1/integrations/stripe/webhook-connect |  | server/polar/integrations/stripe/endpoints.py::webhook_connect | server/polar/integrations/stripe/endpoints.py:132 | /webhook-connect |  |
| polar@server | POST | /v1/integrations/stripe/webhook-account-risk |  | server/polar/integrations/stripe/endpoints.py::webhook_account_risk | server/polar/integrations/stripe/endpoints.py:145 | /webhook-account-risk |  |
| polar@server | GET | /v1/license-keys/ |  | server/polar/license_key/endpoints.py::list | server/polar/license_key/endpoints.py:55 | / |  |
| polar@server | GET | /v1/license-keys/{id} |  | server/polar/license_key/endpoints.py::get | server/polar/license_key/endpoints.py:88 | /{id} |  |
| polar@server | PATCH | /v1/license-keys/{id} |  | server/polar/license_key/endpoints.py::update | server/polar/license_key/endpoints.py:114 | /{id} |  |
| polar@server | POST | /v1/license-keys/{id}/rotate |  | server/polar/license_key/endpoints.py::rotate | server/polar/license_key/endpoints.py:142 | /{id}/rotate |  |
| polar@server | GET | /v1/license-keys/{id}/activations/{activation_id} |  | server/polar/license_key/endpoints.py::get_activation | server/polar/license_key/endpoints.py:175 | /{id}/activations/{activation_id} |  |
| polar@server | POST | /v1/license-keys/validate |  | server/polar/license_key/endpoints.py::validate | server/polar/license_key/endpoints.py:204 | /validate |  |
| polar@server | POST | /v1/license-keys/activate |  | server/polar/license_key/endpoints.py::activate | server/polar/license_key/endpoints.py:236 | /activate |  |
| polar@server | POST | /v1/license-keys/deactivate |  | server/polar/license_key/endpoints.py::deactivate | server/polar/license_key/endpoints.py:268 | /deactivate |  |
| polar@server | GET | /v1/members/ |  | server/polar/member/endpoints.py::list_members | server/polar/member/endpoints.py:102 | / |  |
| polar@server | POST | /v1/members/ |  | server/polar/member/endpoints.py::create_member | server/polar/member/endpoints.py:483 | / |  |
| polar@server | GET | /v1/members/{id} |  | server/polar/member/endpoints.py::get_member | server/polar/member/endpoints.py:520 | /{id} |  |
| polar@server | GET | /v1/members/external/{external_id} |  | server/polar/member/endpoints.py::get_member_by_external_id | server/polar/member/endpoints.py:549 | /external/{external_id} |  |
| polar@server | PATCH | /v1/members/{id} |  | server/polar/member/endpoints.py::update_member | server/polar/member/endpoints.py:586 | /{id} |  |
| polar@server | PATCH | /v1/members/external/{external_id} |  | server/polar/member/endpoints.py::update_member_by_external_id | server/polar/member/endpoints.py:629 | /external/{external_id} |  |
| polar@server | DELETE | /v1/members/{id} |  | server/polar/member/endpoints.py::delete_member | server/polar/member/endpoints.py:679 | /{id} |  |
| polar@server | DELETE | /v1/members/external/{external_id} |  | server/polar/member/endpoints.py::delete_member_by_external_id | server/polar/member/endpoints.py:711 | /external/{external_id} |  |
| polar@server | GET | /v1/customers/{id}/members |  | server/polar/member/endpoints.py::list | server/polar/member/endpoints.py:144 | /{id}/members |  |
| polar@server | GET | /v1/customers/external/{external_id}/members |  | server/polar/member/endpoints.py::list_external | server/polar/member/endpoints.py:179 | /external/{external_id}/members |  |
| polar@server | POST | /v1/customers/{id}/members |  | server/polar/member/endpoints.py::create | server/polar/member/endpoints.py:214 | /{id}/members |  |
| polar@server | POST | /v1/customers/external/{external_id}/members |  | server/polar/member/endpoints.py::create_external | server/polar/member/endpoints.py:250 | /external/{external_id}/members |  |
| polar@server | GET | /v1/customers/{id}/members/{member_id} |  | server/polar/member/endpoints.py::get | server/polar/member/endpoints.py:282 | /{id}/members/{member_id} |  |
| polar@server | GET | /v1/customers/external/{external_id}/members/{member_external_id} |  | server/polar/member/endpoints.py::get_external | server/polar/member/endpoints.py:306 | /external/{external_id}/members/{member_external_id} |  |
| polar@server | PATCH | /v1/customers/{id}/members/{member_id} |  | server/polar/member/endpoints.py::update | server/polar/member/endpoints.py:336 | /{id}/members/{member_id} |  |
| polar@server | PATCH | /v1/customers/external/{external_id}/members/{member_external_id} |  | server/polar/member/endpoints.py::update_external | server/polar/member/endpoints.py:377 | /external/{external_id}/members/{member_external_id} |  |
| polar@server | DELETE | /v1/customers/{id}/members/{member_id} |  | server/polar/member/endpoints.py::delete | server/polar/member/endpoints.py:420 | /{id}/members/{member_id} |  |
| polar@server | DELETE | /v1/customers/external/{external_id}/members/{member_external_id} |  | server/polar/member/endpoints.py::delete_external | server/polar/member/endpoints.py:446 | /external/{external_id}/members/{member_external_id} |  |
| polar@server | GET | /v1/merchant-migrations/ |  | server/polar/merchant_migration/endpoints.py::list | server/polar/merchant_migration/endpoints.py:77 | / |  |
| polar@server | POST | /v1/merchant-migrations/ |  | server/polar/merchant_migration/endpoints.py::create | server/polar/merchant_migration/endpoints.py:101 | / |  |
| polar@server | GET | /v1/merchant-migrations/{id} |  | server/polar/merchant_migration/endpoints.py::get | server/polar/merchant_migration/endpoints.py:143 | /{id} |  |
| polar@server | POST | /v1/merchant-migrations/{id}/precheck |  | server/polar/merchant_migration/endpoints.py::precheck | server/polar/merchant_migration/endpoints.py:160 | /{id}/precheck |  |
| polar@server | POST | /v1/merchant-migrations/{id}/import |  | server/polar/merchant_migration/endpoints.py::import_catalog | server/polar/merchant_migration/endpoints.py:191 | /{id}/import |  |
| polar@server | GET | /v1/merchant-migrations/{id}/customer-ids.csv |  | server/polar/merchant_migration/endpoints.py::export_customer_ids | server/polar/merchant_migration/endpoints.py:232 | /{id}/customer-ids.csv |  |
| polar@server | GET | /v1/merchant-migrations/{id}/pan-transfer |  | server/polar/merchant_migration/endpoints.py::pan_transfer | server/polar/merchant_migration/endpoints.py:271 | /{id}/pan-transfer |  |
| polar@server | POST | /v1/merchant-migrations/{id}/pan-transfer |  | server/polar/merchant_migration/endpoints.py::start_pan_transfer | server/polar/merchant_migration/endpoints.py:294 | /{id}/pan-transfer |  |
| polar@server | POST | /v1/merchant-migrations/{id}/pan-transfer/steps/{key}/complete |  | server/polar/merchant_migration/endpoints.py::complete_pan_transfer_step | server/polar/merchant_migration/endpoints.py:328 | /{id}/pan-transfer/steps/{key}/complete |  |
| polar@server | GET | /v1/merchant-migrations/{id}/cutover |  | server/polar/merchant_migration/endpoints.py::get_cutover | server/polar/merchant_migration/endpoints.py:365 | /{id}/cutover |  |
| polar@server | POST | /v1/merchant-migrations/{id}/cutover |  | server/polar/merchant_migration/endpoints.py::start_cutover | server/polar/merchant_migration/endpoints.py:392 | /{id}/cutover |  |
| polar@server | GET | /v1/merchant-migrations/{id}/records/summary |  | server/polar/merchant_migration/endpoints.py::records_summary | server/polar/merchant_migration/endpoints.py:426 | /{id}/records/summary |  |
| polar@server | GET | /v1/merchant-migrations/{id}/records |  | server/polar/merchant_migration/endpoints.py::records | server/polar/merchant_migration/endpoints.py:456 | /{id}/records |  |
| polar@server | POST | /v1/merchant-migrations/{id}/records/tax-behavior |  | server/polar/merchant_migration/endpoints.py::set_tax_behavior | server/polar/merchant_migration/endpoints.py:509 | /{id}/records/tax-behavior |  |
| polar@server | PATCH | /v1/merchant-migrations/{id}/records/{record_id} |  | server/polar/merchant_migration/endpoints.py::update_record | server/polar/merchant_migration/endpoints.py:540 | /{id}/records/{record_id} |  |
| polar@server | GET | /v1/meters/ |  | server/polar/meter/endpoints.py::list | server/polar/meter/endpoints.py:53 | / |  |
| polar@server | GET | /v1/meters/external/{external_id} |  | server/polar/meter/endpoints.py::get_external | server/polar/meter/endpoints.py:84 | /external/{external_id} | 2027-01 |
| polar@server | GET | /v1/meters/{id} |  | server/polar/meter/endpoints.py::get | server/polar/meter/endpoints.py:106 | /{id} |  |
| polar@server | GET | /v1/meters/{id}/quantities |  | server/polar/meter/endpoints.py::quantities | server/polar/meter/endpoints.py:127 | /{id}/quantities |  |
| polar@server | POST | /v1/meters/ |  | server/polar/meter/endpoints.py::create | server/polar/meter/endpoints.py:182 | / |  |
| polar@server | PATCH | /v1/meters/{id} |  | server/polar/meter/endpoints.py::update | server/polar/meter/endpoints.py:198 | /{id} |  |
| polar@server | GET | /v1/metrics/ |  | server/polar/metrics/endpoints.py::get | server/polar/metrics/endpoints.py:49 | / |  |
| polar@server | GET | /v1/metrics/export |  | server/polar/metrics/endpoints.py::export | server/polar/metrics/endpoints.py:113 | /export |  |
| polar@server | GET | /v1/metrics/limits |  | server/polar/metrics/endpoints.py::limits | server/polar/metrics/endpoints.py:189 | /limits |  |
| polar@server | GET | /v1/metrics/dashboards |  | server/polar/metrics/endpoints.py::list_dashboards | server/polar/metrics/endpoints.py:211 | /dashboards |  |
| polar@server | POST | /v1/metrics/dashboards |  | server/polar/metrics/endpoints.py::create_dashboard | server/polar/metrics/endpoints.py:230 | /dashboards |  |
| polar@server | GET | /v1/metrics/dashboards/{id} |  | server/polar/metrics/endpoints.py::get_dashboard | server/polar/metrics/endpoints.py:246 | /dashboards/{id} |  |
| polar@server | PATCH | /v1/metrics/dashboards/{id} |  | server/polar/metrics/endpoints.py::update_dashboard | server/polar/metrics/endpoints.py:263 | /dashboards/{id} |  |
| polar@server | DELETE | /v1/metrics/dashboards/{id} |  | server/polar/metrics/endpoints.py::delete_dashboard | server/polar/metrics/endpoints.py:284 | /dashboards/{id} |  |
| polar@server | GET | /v1/notifications |  | server/polar/notifications/endpoints.py::get | server/polar/notifications/endpoints.py:34 | /notifications |  |
| polar@server | POST | /v1/notifications/read |  | server/polar/notifications/endpoints.py::mark_read | server/polar/notifications/endpoints.py:50 | /notifications/read |  |
| polar@server | POST | /v1/notifications/recipients |  | server/polar/notifications/endpoints.py::create | server/polar/notifications/endpoints.py:62 | /notifications/recipients |  |
| polar@server | GET | /v1/notifications/recipients |  | server/polar/notifications/endpoints.py::list | server/polar/notifications/endpoints.py:81 | /notifications/recipients |  |
| polar@server | DELETE | /v1/notifications/recipients/{id} |  | server/polar/notifications/endpoints.py::delete | server/polar/notifications/endpoints.py:108 | /notifications/recipients/{id} |  |
| polar@server | GET | /v1/oauth2/ |  | server/polar/oauth2/endpoints/oauth2.py::list | server/polar/oauth2/endpoints/oauth2.py:47 | / |  |
| polar@server | POST | /v1/oauth2/register |  | server/polar/oauth2/endpoints/oauth2.py::create | server/polar/oauth2/endpoints/oauth2.py:67 | /register |  |
| polar@server | GET | /v1/oauth2/register/{client_id} |  | server/polar/oauth2/endpoints/oauth2.py::get | server/polar/oauth2/endpoints/oauth2.py:89 | /register/{client_id} |  |
| polar@server | PUT | /v1/oauth2/register/{client_id} |  | server/polar/oauth2/endpoints/oauth2.py::update | server/polar/oauth2/endpoints/oauth2.py:108 | /register/{client_id} |  |
| polar@server | DELETE | /v1/oauth2/register/{client_id} |  | server/polar/oauth2/endpoints/oauth2.py::delete | server/polar/oauth2/endpoints/oauth2.py:131 | /register/{client_id} |  |
| polar@server | GET | /v1/oauth2/authorize |  | server/polar/oauth2/endpoints/oauth2.py::authorize | server/polar/oauth2/endpoints/oauth2.py:151 | /authorize |  |
| polar@server | POST | /v1/oauth2/consent |  | server/polar/oauth2/endpoints/oauth2.py::consent | server/polar/oauth2/endpoints/oauth2.py:204 | /consent |  |
| polar@server | POST | /v1/oauth2/token |  | server/polar/oauth2/endpoints/oauth2.py::token | server/polar/oauth2/endpoints/oauth2.py:222 | /token |  |
| polar@server | POST | /v1/oauth2/revoke |  | server/polar/oauth2/endpoints/oauth2.py::revoke | server/polar/oauth2/endpoints/oauth2.py:259 | /revoke |  |
| polar@server | POST | /v1/oauth2/introspect |  | server/polar/oauth2/endpoints/oauth2.py::introspect | server/polar/oauth2/endpoints/oauth2.py:288 | /introspect |  |
| polar@server | GET | /v1/oauth2/userinfo |  | server/polar/oauth2/endpoints/oauth2.py::userinfo_get | server/polar/oauth2/endpoints/oauth2.py:319 | /userinfo |  |
| polar@server | POST | /v1/oauth2/userinfo |  | server/polar/oauth2/endpoints/oauth2.py::userinfo_post | server/polar/oauth2/endpoints/oauth2.py:336 | /userinfo |  |
| polar@server | GET | /v1/orders/ |  | server/polar/order/endpoints.py::list | server/polar/order/endpoints.py:85 | / |  |
| polar@server | GET | /v1/orders/export |  | server/polar/order/endpoints.py::export | server/polar/order/endpoints.py:127 | /export |  |
| polar@server | GET | /v1/orders/{id} |  | server/polar/order/endpoints.py::get | server/polar/order/endpoints.py:153 | /{id} |  |
| polar@server | POST | /v1/orders/ |  | server/polar/order/endpoints.py::create | server/polar/order/endpoints.py:174 | / |  |
| polar@server | PATCH | /v1/orders/{id} |  | server/polar/order/endpoints.py::update | server/polar/order/endpoints.py:201 | /{id} |  |
| polar@server | POST | /v1/orders/{id}/finalize |  | server/polar/order/endpoints.py::finalize | server/polar/order/endpoints.py:217 | /{id}/finalize |  |
| polar@server | POST | /v1/orders/{id}/invoice |  | server/polar/order/endpoints.py::generate_invoice | server/polar/order/endpoints.py:265 | /{id}/invoice |  |
| polar@server | GET | /v1/orders/{id}/invoice |  | server/polar/order/endpoints.py::invoice | server/polar/order/endpoints.py:301 | /{id}/invoice |  |
| polar@server | GET | /v1/orders/{id}/receipt |  | server/polar/order/endpoints.py::receipt | server/polar/order/endpoints.py:323 | /{id}/receipt |  |
| polar@server | GET | /v1/organizations/ |  | server/polar/organization/endpoints.py::list_organizations | server/polar/organization/endpoints.py:159 | / |  |
| polar@server | GET | /v1/organizations/{id} |  | server/polar/organization/endpoints.py::get | server/polar/organization/endpoints.py:189 | /{id} |  |
| polar@server | GET | /v1/organizations/{id}/account |  | server/polar/organization/endpoints.py::get_account | server/polar/organization/endpoints.py:203 | /{id}/account |  |
| polar@server | PATCH | /v1/organizations/{id}/payout-account |  | server/polar/organization/endpoints.py::set_payout_account | server/polar/organization/endpoints.py:231 | /{id}/payout-account |  |
| polar@server | GET | /v1/organizations/{id}/kyc |  | server/polar/organization/endpoints.py::get_kyc | server/polar/organization/endpoints.py:274 | /{id}/kyc |  |
| polar@server | GET | /v1/organizations/{id}/embed-status |  | server/polar/organization/endpoints.py::get_embed_status | server/polar/organization/endpoints.py:288 | /{id}/embed-status |  |
| polar@server | POST | /v1/organizations/ |  | server/polar/organization/endpoints.py::create | server/polar/organization/endpoints.py:308 | / |  |
| polar@server | POST | /v1/organizations/ |  | server/polar/organization/endpoints.py::create_v2027_01 | server/polar/organization/endpoints.py:328 | / | 2027-01 |
| polar@server | POST | /v1/organizations/check-slug |  | server/polar/organization/endpoints.py::check_slug | server/polar/organization/endpoints.py:350 | /check-slug |  |
| polar@server | PATCH | /v1/organizations/{id} |  | server/polar/organization/endpoints.py::update | server/polar/organization/endpoints.py:365 | /{id} |  |
| polar@server | PATCH | /v1/organizations/{id} |  | server/polar/organization/endpoints.py::update_v2027_01 | server/polar/organization/endpoints.py:395 | /{id} | 2027-01 |
| polar@server | POST | /v1/organizations/{id}/enable-preview-access |  | server/polar/organization/endpoints.py::enable_preview_access | server/polar/organization/endpoints.py:465 | /{id}/enable-preview-access |  |
| polar@server | POST | /v1/organizations/{id}/submit-review |  | server/polar/organization/endpoints.py::submit_review | server/polar/organization/endpoints.py:497 | /{id}/submit-review |  |
| polar@server | DELETE | /v1/organizations/{id} |  | server/polar/organization/endpoints.py::delete | server/polar/organization/endpoints.py:515 | /{id} |  |
| polar@server | GET | /v1/organizations/{id}/payment-status |  | server/polar/organization/endpoints.py::get_payment_status | server/polar/organization/endpoints.py:553 | /{id}/payment-status |  |
| polar@server | GET | /v1/organizations/{id}/members |  | server/polar/organization/endpoints.py::members | server/polar/organization/endpoints.py:583 | /{id}/members |  |
| polar@server | GET | /v1/organizations/{id}/roles |  | server/polar/organization/endpoints.py::roles | server/polar/organization/endpoints.py:602 | /{id}/roles |  |
| polar@server | POST | /v1/organizations/{id}/members/invite |  | server/polar/organization/endpoints.py::invite_member | server/polar/organization/endpoints.py:622 | /{id}/members/invite |  |
| polar@server | DELETE | /v1/organizations/{id}/members/leave |  | server/polar/organization/endpoints.py::leave_organization | server/polar/organization/endpoints.py:682 | /{id}/members/leave |  |
| polar@server | DELETE | /v1/organizations/{id}/members/{user_id} |  | server/polar/organization/endpoints.py::remove_member | server/polar/organization/endpoints.py:731 | /{id}/members/{user_id} |  |
| polar@server | PATCH | /v1/organizations/{id}/members/{user_id} |  | server/polar/organization/endpoints.py::set_member_role | server/polar/organization/endpoints.py:770 | /{id}/members/{user_id} |  |
| polar@server | POST | /v1/organizations/{id}/ai-validation |  | server/polar/organization/endpoints.py::validate_with_ai | server/polar/organization/endpoints.py:818 | /{id}/ai-validation |  |
| polar@server | POST | /v1/organizations/{id}/appeal |  | server/polar/organization/endpoints.py::submit_appeal | server/polar/organization/endpoints.py:843 | /{id}/appeal |  |
| polar@server | POST | /v1/organizations/{id}/appeal/human-review |  | server/polar/organization/endpoints.py::request_human_review | server/polar/organization/endpoints.py:883 | /{id}/appeal/human-review |  |
| polar@server | POST | /v1/organizations/{id}/ai-onboarding-complete |  | server/polar/organization/endpoints.py::mark_ai_onboarding_complete | server/polar/organization/endpoints.py:920 | /{id}/ai-onboarding-complete |  |
| polar@server | GET | /v1/organizations/{id}/review-status |  | server/polar/organization/endpoints.py::get_review_status | server/polar/organization/endpoints.py:940 | /{id}/review-status |  |
| polar@server | GET | /v1/organizations/{id}/review |  | server/polar/organization/endpoints.py::get_review | server/polar/organization/endpoints.py:965 | /{id}/review |  |
| polar@server | POST | /v1/organizations/{id}/validate-website |  | server/polar/organization/endpoints.py::validate_website | server/polar/organization/endpoints.py:989 | /{id}/validate-website |  |
| polar@server | GET | /v1/organizations/{id}/plans |  | server/polar/organization/endpoints.py::list_plans | server/polar/organization/endpoints.py:1012 | /{id}/plans |  |
| polar@server | GET | /v1/organizations/{id}/subscription |  | server/polar/organization/endpoints.py::get_subscription | server/polar/organization/endpoints.py:1064 | /{id}/subscription |  |
| polar@server | POST | /v1/organizations/{id}/subscription |  | server/polar/organization/endpoints.py::start_subscription_checkout | server/polar/organization/endpoints.py:1099 | /{id}/subscription |  |
| polar@server | PATCH | /v1/organizations/{id}/subscription |  | server/polar/organization/endpoints.py::change_subscription_plan | server/polar/organization/endpoints.py:1131 | /{id}/subscription |  |
| polar@server | DELETE | /v1/organizations/{id}/subscription |  | server/polar/organization/endpoints.py::cancel_subscription_endpoint | server/polar/organization/endpoints.py:1161 | /{id}/subscription |  |
| polar@server | POST | /v1/organizations/{id}/startup-program/claim |  | server/polar/organization/endpoints.py::claim_startup_program | server/polar/organization/endpoints.py:1191 | /{id}/startup-program/claim |  |
| polar@server | GET | /v1/organizations/{id}/orders |  | server/polar/organization/endpoints.py::list_orders | server/polar/organization/endpoints.py:1249 | /{id}/orders |  |
| polar@server | GET | /v1/organizations/{id}/billing-details |  | server/polar/organization/endpoints.py::get_billing_details | server/polar/organization/endpoints.py:1273 | /{id}/billing-details |  |
| polar@server | PATCH | /v1/organizations/{id}/billing-details |  | server/polar/organization/endpoints.py::update_billing_details | server/polar/organization/endpoints.py:1291 | /{id}/billing-details |  |
| polar@server | GET | /v1/organizations/{id}/payment-methods |  | server/polar/organization/endpoints.py::list_payment_methods | server/polar/organization/endpoints.py:1311 | /{id}/payment-methods |  |
| polar@server | POST | /v1/organizations/{id}/customer-session |  | server/polar/organization/endpoints.py::create_customer_session | server/polar/organization/endpoints.py:1338 | /{id}/customer-session |  |
| polar@server | DELETE | /v1/organizations/{id}/payment-methods/{payment_method_id} |  | server/polar/organization/endpoints.py::delete_payment_method | server/polar/organization/endpoints.py:1359 | /{id}/payment-methods/{payment_method_id} |  |
| polar@server | POST | /v1/organizations/{id}/payment-methods/{payment_method_id}/default |  | server/polar/organization/endpoints.py::set_default_payment_method | server/polar/organization/endpoints.py:1389 | /{id}/payment-methods/{payment_method_id}/default |  |
| polar@server | GET | /v1/organizations/{id}/orders/{order_id}/invoice |  | server/polar/organization/endpoints.py::get_order_invoice | server/polar/organization/endpoints.py:1414 | /{id}/orders/{order_id}/invoice |  |
| polar@server | GET | /v1/organizations/{id}/benefit-grants |  | server/polar/organization/endpoints.py::list_benefit_grants | server/polar/organization/endpoints.py:1438 | /{id}/benefit-grants |  |
| polar@server | PATCH | /v1/organizations/{id}/benefit-grants/{benefit_grant_id} |  | server/polar/organization/endpoints.py::update_benefit_grant | server/polar/organization/endpoints.py:1461 | /{id}/benefit-grants/{benefit_grant_id} |  |
| polar@server | GET | /v1/organization-access-tokens/ |  | server/polar/organization_access_token/endpoints.py::list | server/polar/organization_access_token/endpoints.py:37 | / |  |
| polar@server | POST | /v1/organization-access-tokens/ |  | server/polar/organization_access_token/endpoints.py::create | server/polar/organization_access_token/endpoints.py:62 | / |  |
| polar@server | PATCH | /v1/organization-access-tokens/{id} |  | server/polar/organization_access_token/endpoints.py::update | server/polar/organization_access_token/endpoints.py:84 | /{id} |  |
| polar@server | DELETE | /v1/organization-access-tokens/{id} |  | server/polar/organization_access_token/endpoints.py::delete | server/polar/organization_access_token/endpoints.py:108 | /{id} |  |
| polar@server | GET | /v1/organizations/{id}/domains/ |  | server/polar/organization_domain/endpoints.py::list_organization_domains | server/polar/organization_domain/endpoints.py:49 | / |  |
| polar@server | POST | /v1/organizations/{id}/domains/ |  | server/polar/organization_domain/endpoints.py::create_organization_domain | server/polar/organization_domain/endpoints.py:70 | / |  |
| polar@server | DELETE | /v1/organizations/{id}/domains/{domain_id} |  | server/polar/organization_domain/endpoints.py::delete_organization_domain | server/polar/organization_domain/endpoints.py:92 | /{domain_id} |  |
| polar@server | POST | /v1/organizations/{id}/domains/{domain_id}/verify |  | server/polar/organization_domain/endpoints.py::verify_organization_domain | server/polar/organization_domain/endpoints.py:111 | /{domain_id}/verify |  |
| polar@server | GET | /v1/organizations/{id}/email/ |  | server/polar/organization_email/endpoints.py::get_organization_email | server/polar/organization_email/endpoints.py:30 | / |  |
| polar@server | POST | /v1/organizations/{id}/email/send-code |  | server/polar/organization_email/endpoints.py::send_organization_email_code | server/polar/organization_email/endpoints.py:44 | /send-code |  |
| polar@server | POST | /v1/organizations/{id}/email/verify |  | server/polar/organization_email/endpoints.py::verify_organization_email | server/polar/organization_email/endpoints.py:60 | /verify |  |
| polar@server | GET | /v1/organizations/{id}/sso-connections/ |  | server/polar/sso/endpoints.py::list_sso_connections | server/polar/sso/endpoints.py:62 | / |  |
| polar@server | GET | /v1/organizations/{id}/sso-connections/{connection_id} |  | server/polar/sso/endpoints.py::get_sso_connection | server/polar/sso/endpoints.py:83 | /{connection_id} |  |
| polar@server | POST | /v1/organizations/{id}/sso-connections/ |  | server/polar/sso/endpoints.py::create_sso_connection | server/polar/sso/endpoints.py:102 | / |  |
| polar@server | PATCH | /v1/organizations/{id}/sso-connections/{connection_id} |  | server/polar/sso/endpoints.py::update_sso_connection | server/polar/sso/endpoints.py:123 | /{connection_id} |  |
| polar@server | DELETE | /v1/organizations/{id}/sso-connections/{connection_id} |  | server/polar/sso/endpoints.py::delete_sso_connection | server/polar/sso/endpoints.py:149 | /{connection_id} |  |
| polar@server | GET | /v1/outpost/changes |  | server/polar/outpost/endpoints.py::changes | server/polar/outpost/endpoints.py:28 | /changes |  |
| polar@server | GET | /v1/outpost/configuration |  | server/polar/outpost/endpoints.py::configuration | server/polar/outpost/endpoints.py:51 | /configuration |  |
| polar@server | POST | /v1/outpost/meter-usage |  | server/polar/outpost/endpoints.py::meter_usage | server/polar/outpost/endpoints.py:61 | /meter-usage |  |
| polar@server | POST | /v1/outpost/confirm |  | server/polar/outpost/endpoints.py::confirm | server/polar/outpost/endpoints.py:77 | /confirm |  |
| polar@server | POST | /v1/outpost/telemetry |  | server/polar/outpost/endpoints.py::telemetry | server/polar/outpost/endpoints.py:93 | /telemetry |  |
| polar@server | POST | /v1/outpost/telemetry/metrics |  | server/polar/outpost/endpoints.py::telemetry_metrics | server/polar/outpost/endpoints.py:108 | /telemetry/metrics |  |
| polar@server | GET | /v1/payments/ |  | server/polar/payment/endpoints.py::list | server/polar/payment/endpoints.py:28 | / |  |
| polar@server | GET | /v1/payments/{id} |  | server/polar/payment/endpoints.py::get | server/polar/payment/endpoints.py:59 | /{id} |  |
| polar@server | GET | /v1/payouts/ |  | server/polar/payout/endpoints.py::list | server/polar/payout/endpoints.py:36 | / |  |
| polar@server | GET | /v1/payouts/estimate |  | server/polar/payout/endpoints.py::get_estimate | server/polar/payout/endpoints.py:60 | /estimate |  |
| polar@server | POST | /v1/payouts/ |  | server/polar/payout/endpoints.py::create | server/polar/payout/endpoints.py:99 | / |  |
| polar@server | GET | /v1/payouts/{id}/csv |  | server/polar/payout/endpoints.py::get_csv | server/polar/payout/endpoints.py:129 | /{id}/csv |  |
| polar@server | POST | /v1/payouts/{id}/invoice |  | server/polar/payout/endpoints.py::generate_invoice | server/polar/payout/endpoints.py:154 | /{id}/invoice |  |
| polar@server | GET | /v1/payouts/{id}/invoice |  | server/polar/payout/endpoints.py::invoice | server/polar/payout/endpoints.py:174 | /{id}/invoice |  |
| polar@server | GET | /v1/payout-accounts/ |  | server/polar/payout_account/endpoints.py::list | server/polar/payout_account/endpoints.py:38 | / |  |
| polar@server | POST | /v1/payout-accounts/ |  | server/polar/payout_account/endpoints.py::create | server/polar/payout_account/endpoints.py:54 | / |  |
| polar@server | GET | /v1/payout-accounts/{id} |  | server/polar/payout_account/endpoints.py::get | server/polar/payout_account/endpoints.py:65 | /{id} |  |
| polar@server | DELETE | /v1/payout-accounts/{id} |  | server/polar/payout_account/endpoints.py::delete | server/polar/payout_account/endpoints.py:72 | /{id} |  |
| polar@server | POST | /v1/payout-accounts/{id}/sync |  | server/polar/payout_account/endpoints.py::sync | server/polar/payout_account/endpoints.py:81 | /{id}/sync |  |
| polar@server | POST | /v1/payout-accounts/{id}/onboarding-link |  | server/polar/payout_account/endpoints.py::onboarding_link | server/polar/payout_account/endpoints.py:96 | /{id}/onboarding-link |  |
| polar@server | POST | /v1/payout-accounts/{id}/dashboard-link |  | server/polar/payout_account/endpoints.py::dashboard_link | server/polar/payout_account/endpoints.py:106 | /{id}/dashboard-link |  |
| polar@server | GET | /v1/personal_access_tokens/ |  | server/polar/personal_access_token/endpoints.py::list_personal_access_tokens | server/polar/personal_access_token/endpoints.py:19 | / |  |
| polar@server | DELETE | /v1/personal_access_tokens/{id} |  | server/polar/personal_access_token/endpoints.py::delete_personal_access_token | server/polar/personal_access_token/endpoints.py:37 | /{id} |  |
| polar@server | GET | /v1/products/ |  | server/polar/product/endpoints.py::list | server/polar/product/endpoints.py:57 | / |  |
| polar@server | GET | /v1/products/{id} |  | server/polar/product/endpoints.py::get | server/polar/product/endpoints.py:94 | /{id} |  |
| polar@server | POST | /v1/products/name-check |  | server/polar/product/endpoints.py::name_check | server/polar/product/endpoints.py:117 | /name-check |  |
| polar@server | POST | /v1/products/{id}/flagged-name |  | server/polar/product/endpoints.py::report_flagged_name | server/polar/product/endpoints.py:131 | /{id}/flagged-name |  |
| polar@server | POST | /v1/products/ |  | server/polar/product/endpoints.py::create | server/polar/product/endpoints.py:160 | / |  |
| polar@server | POST | /v1/products/ |  | server/polar/product/endpoints.py::create_v2027_01 | server/polar/product/endpoints.py:177 | / | 2027-01 |
| polar@server | PATCH | /v1/products/{id} |  | server/polar/product/endpoints.py::update | server/polar/product/endpoints.py:202 | /{id} |  |
| polar@server | PATCH | /v1/products/{id} |  | server/polar/product/endpoints.py::update_v2027_01 | server/polar/product/endpoints.py:231 | /{id} | 2027-01 |
| polar@server | POST | /v1/products/{id}/benefits |  | server/polar/product/endpoints.py::update_benefits | server/polar/product/endpoints.py:262 | /{id}/benefits |  |
| polar@server | DELETE | /v1/products/{id} |  | server/polar/product/endpoints.py::delete | server/polar/product/endpoints.py:294 | /{id} |  |
| polar@server | GET | /v1/refunds/ |  | server/polar/refund/endpoints.py::list | server/polar/refund/endpoints.py:23 | / |  |
| polar@server | POST | /v1/refunds/ |  | server/polar/refund/endpoints.py::create | server/polar/refund/endpoints.py:54 | / |  |
| polar@server | GET | /v1/search |  | server/polar/search/endpoints.py::search | server/polar/search/endpoints.py:16 | /search |  |
| polar@server | GET | /v1/subscriptions/ |  | server/polar/subscription/endpoints.py::list | server/polar/subscription/endpoints.py:74 | / |  |
| polar@server | GET | /v1/subscriptions/export |  | server/polar/subscription/endpoints.py::export | server/polar/subscription/endpoints.py:118 | /export |  |
| polar@server | GET | /v1/subscriptions/{id} |  | server/polar/subscription/endpoints.py::get | server/polar/subscription/endpoints.py:146 | /{id} |  |
| polar@server | GET | /v1/subscriptions/{id}/charge-preview |  | server/polar/subscription/endpoints.py::get_charge_preview | server/polar/subscription/endpoints.py:173 | /{id}/charge-preview |  |
| polar@server | GET | /v1/subscriptions/{id}/meter-charge-preview |  | server/polar/subscription/endpoints.py::get_meter_charge_preview | server/polar/subscription/endpoints.py:222 | /{id}/meter-charge-preview |  |
| polar@server | GET | /v1/subscriptions/{id}/cancel-preview |  | server/polar/subscription/endpoints.py::get_cancel_preview | server/polar/subscription/endpoints.py:252 | /{id}/cancel-preview |  |
| polar@server | POST | /v1/subscriptions/{id}/change-preview |  | server/polar/subscription/endpoints.py::preview_change | server/polar/subscription/endpoints.py:277 | /{id}/change-preview |  |
| polar@server | POST | /v1/subscriptions/ |  | server/polar/subscription/endpoints.py::create | server/polar/subscription/endpoints.py:334 | / |  |
| polar@server | POST | /v1/subscriptions/bulk-update |  | server/polar/subscription/endpoints.py::bulk_update | server/polar/subscription/endpoints.py:357 | /bulk-update | 2027-01 |
| polar@server | GET | /v1/subscriptions/bulk-update/{id} |  | server/polar/subscription/endpoints.py::get_bulk_update | server/polar/subscription/endpoints.py:391 | /bulk-update/{id} | 2027-01 |
| polar@server | PATCH | /v1/subscriptions/{id} |  | server/polar/subscription/endpoints.py::update | server/polar/subscription/endpoints.py:413 | /{id} |  |
| polar@server | DELETE | /v1/subscriptions/{id} |  | server/polar/subscription/endpoints.py::revoke | server/polar/subscription/endpoints.py:494 | /{id} |  |
| polar@server | GET | /v1/support-cases/ |  | server/polar/support_case/endpoints.py::list_support_cases | server/polar/support_case/endpoints.py:75 | / |  |
| polar@server | GET | /v1/support-cases/{id} |  | server/polar/support_case/endpoints.py::get_support_case | server/polar/support_case/endpoints.py:104 | /{id} |  |
| polar@server | POST | /v1/support-cases/{id}/messages |  | server/polar/support_case/endpoints.py::reply_to_support_case | server/polar/support_case/endpoints.py:139 | /{id}/messages |  |
| polar@server | GET | /v1/support-cases/{id}/attachments/{attachment_id}/download |  | server/polar/support_case/endpoints.py::download_support_case_attachment | server/polar/support_case/endpoints.py:205 | /{id}/attachments/{attachment_id}/download |  |
| polar@server | GET | /v1/taxes/jurisdictions |  | server/polar/tax/endpoints.py::list_jurisdictions | server/polar/tax/endpoints.py:22 | /jurisdictions |  |
| polar@server | GET | /v1/taxes/summary |  | server/polar/tax/endpoints.py::get_summary | server/polar/tax/endpoints.py:47 | /summary |  |
| polar@server | GET | /v1/transactions/search |  | server/polar/transaction/endpoints.py::search_transactions | server/polar/transaction/endpoints.py:38 | /search |  |
| polar@server | GET | /v1/transactions/export |  | server/polar/transaction/endpoints.py::export | server/polar/transaction/endpoints.py:65 | /export |  |
| polar@server | GET | /v1/transactions/summary |  | server/polar/transaction/endpoints.py::get_summary | server/polar/transaction/endpoints.py:102 | /summary |  |
| polar@server | GET | /v1/users/me |  | server/polar/user/endpoints.py::get_authenticated | server/polar/user/endpoints.py:65 | /me |  |
| polar@server | PATCH | /v1/users/me |  | server/polar/user/endpoints.py::update_authenticated | server/polar/user/endpoints.py:106 | /me |  |
| polar@server | PATCH | /v1/users/me/organizations/{organization_id}/notification-settings |  | server/polar/user/endpoints.py::update_authenticated_notification_settings | server/polar/user/endpoints.py:120 | /me/organizations/{organization_id}/notification-settings |  |
| polar@server | GET | /v1/users/me/organizations/{organization_id}/notification-settings |  | server/polar/user/endpoints.py::get_authenticated_notification_settings | server/polar/user/endpoints.py:155 | /me/organizations/{organization_id}/notification-settings |  |
| polar@server | GET | /v1/users/me/scopes |  | server/polar/user/endpoints.py::scopes | server/polar/user/endpoints.py:185 | /me/scopes |  |
| polar@server | POST | /v1/users/me/identity-verification |  | server/polar/user/endpoints.py::create_identity_verification | server/polar/user/endpoints.py:192 | /me/identity-verification |  |
| polar@server | DELETE | /v1/users/me |  | server/polar/user/endpoints.py::delete_authenticated_user | server/polar/user/endpoints.py:203 | /me |  |
| polar@server | DELETE | /v1/users/me/oauth-accounts/{platform} |  | server/polar/user/endpoints.py::disconnect_oauth_account | server/polar/user/endpoints.py:231 | /me/oauth-accounts/{platform} |  |
| polar@server | GET | /v1/wallets/ |  | server/polar/wallet/endpoints.py::list | server/polar/wallet/endpoints.py:20 | / |  |
| polar@server | GET | /v1/wallets/{id} |  | server/polar/wallet/endpoints.py::get | server/polar/wallet/endpoints.py:48 | /{id} |  |
| polar@server | GET | /v1/webhooks/endpoints |  | server/polar/webhook/endpoints.py::list_webhook_endpoints | server/polar/webhook/endpoints.py:46 | /endpoints |  |
| polar@server | GET | /v1/webhooks/endpoints/external/{external_id} |  | server/polar/webhook/endpoints.py::get_external_webhook_endpoint | server/polar/webhook/endpoints.py:68 | /endpoints/external/{external_id} | 2027-01 |
| polar@server | GET | /v1/webhooks/endpoints/{id} |  | server/polar/webhook/endpoints.py::get_webhook_endpoint | server/polar/webhook/endpoints.py:93 | /endpoints/{id} |  |
| polar@server | POST | /v1/webhooks/endpoints |  | server/polar/webhook/endpoints.py::create_webhook_endpoint | server/polar/webhook/endpoints.py:114 | /endpoints |  |
| polar@server | POST | /v1/webhooks/endpoints |  | server/polar/webhook/endpoints.py::create_webhook_endpoint_v2026_10 | server/polar/webhook/endpoints.py:135 | /endpoints | 2026-10 |
| polar@server | PATCH | /v1/webhooks/endpoints/{id} |  | server/polar/webhook/endpoints.py::update_webhook_endpoint | server/polar/webhook/endpoints.py:155 | /endpoints/{id} |  |
| polar@server | PATCH | /v1/webhooks/endpoints/{id} |  | server/polar/webhook/endpoints.py::update_webhook_endpoint_v2026_10 | server/polar/webhook/endpoints.py:185 | /endpoints/{id} | 2026-10 |
| polar@server | PATCH | /v1/webhooks/endpoints/{id}/secret |  | server/polar/webhook/endpoints.py::reset_webhook_endpoint_secret | server/polar/webhook/endpoints.py:214 | /endpoints/{id}/secret |  |
| polar@server | DELETE | /v1/webhooks/endpoints/{id} |  | server/polar/webhook/endpoints.py::delete_webhook_endpoint | server/polar/webhook/endpoints.py:240 | /endpoints/{id} |  |
| polar@server | GET | /v1/webhooks/deliveries |  | server/polar/webhook/endpoints.py::list_webhook_deliveries | server/polar/webhook/endpoints.py:263 | /deliveries |  |
| polar@server | POST | /v1/webhooks/events/{id}/redeliver |  | server/polar/webhook/endpoints.py::redeliver_webhook_event | server/polar/webhook/endpoints.py:298 | /events/{id}/redeliver |  |
| polar@server | GET | /backoffice/ |  | server/polar/backoffice/__init__.py::index | server/polar/backoffice/__init__.py:80 | / |  |
| polar@server | GET | /backoffice/auth/ |  | server/polar/backoffice/auth/endpoints.py | server/polar/backoffice/auth/endpoints.py:39 | / |  |
| polar@server | GET | /backoffice/auth/callback |  | server/polar/backoffice/auth/endpoints.py | server/polar/backoffice/auth/endpoints.py:77 | /callback |  |
| polar@server | GET | /backoffice/auth/logout |  | server/polar/backoffice/auth/endpoints.py | server/polar/backoffice/auth/endpoints.py:156 | /logout |  |
| polar@server | GET | /backoffice/benefits/ |  |  | server/polar/backoffice/benefits/endpoints.py:52 | / |  |
| polar@server | GET | /backoffice/benefits/{id} |  |  | server/polar/backoffice/benefits/endpoints.py:194 | /{id} |  |
| polar@server | GET | /backoffice/customers/ |  |  | server/polar/backoffice/customers/endpoints.py:155 | / |  |
| polar@server | GET | /backoffice/customers/{id} |  |  | server/polar/backoffice/customers/endpoints.py:223 | /{id} |  |
| polar@server | GET, POST | /backoffice/customers/{id}/balance-transactions/create |  |  | server/polar/backoffice/customers/endpoints.py:665 | /{id}/balance-transactions/create |  |
| polar@server | GET | /backoffice/customers/{id}/wallets/{wallet_id}/transactions |  |  | server/polar/backoffice/customers/endpoints.py:731 | /{id}/wallets/{wallet_id}/transactions |  |
| polar@server | GET | /backoffice/customers/{id}/generate_portal_link_modal |  |  | server/polar/backoffice/customers/endpoints.py:822 | /{id}/generate_portal_link_modal |  |
| polar@server | GET | /backoffice/customers/{id}/members/{member_id}/generate_portal_link_modal |  |  | server/polar/backoffice/customers/endpoints.py:858 | /{id}/members/{member_id}/generate_portal_link_modal |  |
| polar@server | GET, POST | /backoffice/customers/{id}/restore |  |  | server/polar/backoffice/customers/endpoints.py:902 | /{id}/restore |  |
| polar@server | GET, POST | /backoffice/customers/{id}/revoke_benefits |  |  | server/polar/backoffice/customers/endpoints.py:956 | /{id}/revoke_benefits |  |
| polar@server | GET, POST | /backoffice/customers/{id}/edit_email |  |  | server/polar/backoffice/customers/endpoints.py:1008 | /{id}/edit_email |  |
| polar@server | GET, POST | /backoffice/customers/{id}/subscriptions/{subscription_id}/grant_benefits |  |  | server/polar/backoffice/customers/endpoints.py:1074 | /{id}/subscriptions/{subscription_id}/grant_benefits |  |
| polar@server | GET, POST | /backoffice/customers/{id}/orders/{order_id}/grant_benefits |  |  | server/polar/backoffice/customers/endpoints.py:1144 | /{id}/orders/{order_id}/grant_benefits |  |
| polar@server | GET | /backoffice/email-logs/ |  |  | server/polar/backoffice/email_logs/endpoints.py:51 | / |  |
| polar@server | GET | /backoffice/email-logs/{id} |  |  | server/polar/backoffice/email_logs/endpoints.py:151 | /{id} |  |
| polar@server | GET | /backoffice/external-events/ |  |  | server/polar/backoffice/external_events/endpoints.py:39 | / |  |
| polar@server | GET, POST | /backoffice/external-events/{id}/resend |  |  | server/polar/backoffice/external_events/endpoints.py:148 | /{id}/resend |  |
| polar@server | GET, POST | /backoffice/external-events/{id}/ignore |  |  | server/polar/backoffice/external_events/endpoints.py:188 | /{id}/ignore |  |
| polar@server | GET | /backoffice/feedbacks/ |  |  | server/polar/backoffice/feedbacks/endpoints.py:247 | / |  |
| polar@server | GET | /backoffice/feedbacks/triaged |  |  | server/polar/backoffice/feedbacks/endpoints.py:267 | /triaged |  |
| polar@server | GET | /backoffice/feedbacks/{id} |  |  | server/polar/backoffice/feedbacks/endpoints.py:298 | /{id} |  |
| polar@server | POST | /backoffice/feedbacks/{id}/triage |  |  | server/polar/backoffice/feedbacks/endpoints.py:522 | /{id}/triage |  |
| polar@server | POST | /backoffice/feedbacks/{id}/note |  |  | server/polar/backoffice/feedbacks/endpoints.py:542 | /{id}/note |  |
| polar@server | POST | /backoffice/feedbacks/{id}/support-thread-url |  |  | server/polar/backoffice/feedbacks/endpoints.py:583 | /{id}/support-thread-url |  |
| polar@server | POST | /backoffice/feedbacks/{id}/reply-in-plain |  |  | server/polar/backoffice/feedbacks/endpoints.py:615 | /{id}/reply-in-plain |  |
| polar@server | GET, POST | /backoffice/feedbacks/{id}/delete |  |  | server/polar/backoffice/feedbacks/endpoints.py:658 | /{id}/delete |  |
| polar@server | POST | /backoffice/impersonation/start |  |  | server/polar/backoffice/impersonation/endpoints.py:32 | /start |  |
| polar@server | GET | /backoffice/impersonation/end |  |  | server/polar/backoffice/impersonation/endpoints.py:116 | /end |  |
| polar@server | GET | /backoffice/merchant-migrations/ |  |  | server/polar/backoffice/merchant_migrations/endpoints.py:229 | / |  |
| polar@server | GET | /backoffice/merchant-migrations/{id} |  |  | server/polar/backoffice/merchant_migrations/endpoints.py:335 | /{id} |  |
| polar@server | GET, POST | /backoffice/merchant-migrations/{id}/steps/{key}/complete |  |  | server/polar/backoffice/merchant_migrations/endpoints.py:465 | /{id}/steps/{key}/complete |  |
| polar@server | GET, POST | /backoffice/merchant-migrations/{id}/steps/{key}/annotate |  |  | server/polar/backoffice/merchant_migrations/endpoints.py:590 | /{id}/steps/{key}/annotate |  |
| polar@server | GET | /backoffice/orders/ |  |  | server/polar/backoffice/orders/endpoints.py:133 | / |  |
| polar@server | GET | /backoffice/orders/{id} |  |  | server/polar/backoffice/orders/endpoints.py:278 | /{id} |  |
| polar@server | GET, POST | /backoffice/orders/{id}/refund |  |  | server/polar/backoffice/orders/endpoints.py:830 | /{id}/refund |  |
| polar@server | GET, POST | /backoffice/orders/{id}/refunds/{refund_id}/credit-note |  |  | server/polar/backoffice/orders/endpoints.py:961 | /{id}/refunds/{refund_id}/credit-note |  |
| polar@server | GET | /backoffice/orders/{id}/refunds/{refund_id}/credit-note/download |  |  | server/polar/backoffice/orders/endpoints.py:1005 | /{id}/refunds/{refund_id}/credit-note/download |  |
| polar@server | POST | /backoffice/orders/{id}/block-refunds |  |  | server/polar/backoffice/orders/endpoints.py:1024 | /{id}/block-refunds |  |
| polar@server | POST | /backoffice/orders/{id}/unblock-refunds |  |  | server/polar/backoffice/orders/endpoints.py:1047 | /{id}/unblock-refunds |  |
| polar@server | GET, POST | /backoffice/orders/{id}/retry-payment |  |  | server/polar/backoffice/orders/endpoints.py:1071 | /{id}/retry-payment |  |
| polar@server | GET, POST | /backoffice/orders/{id}/void |  |  | server/polar/backoffice/orders/endpoints.py:1138 | /{id}/void |  |
| polar@server | GET, POST | /backoffice/orders/{id}/unvoid |  |  | server/polar/backoffice/orders/endpoints.py:1190 | /{id}/unvoid |  |
| polar@server | GET, POST | /backoffice/orders/{id}/regenerate-invoice |  |  | server/polar/backoffice/orders/endpoints.py:1253 | /{id}/regenerate-invoice |  |
| polar@server | GET | /backoffice/organizations/ |  |  | server/polar/backoffice/organizations_v2/endpoints.py:586 | / |  |
| polar@server | GET | /backoffice/organizations/status-counts |  |  | server/polar/backoffice/organizations_v2/endpoints.py:869 | /status-counts |  |
| polar@server | GET | /backoffice/organizations/{organization_id} |  |  | server/polar/backoffice/organizations_v2/endpoints.py:898 | /{organization_id} |  |
| polar@server | GET | /backoffice/organizations/{organization_id}/overview/payment-metrics |  |  | server/polar/backoffice/organizations_v2/endpoints.py:1245 | /overview/payment-metrics |  |
| polar@server | GET | /backoffice/organizations/{organization_id}/overview/setup-checklist |  |  | server/polar/backoffice/organizations_v2/endpoints.py:1260 | /overview/setup-checklist |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/approve-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:1338 | /approve-dialog |  |
| polar@server | POST | /backoffice/organizations/{organization_id}/run-review-agent |  |  | server/polar/backoffice/organizations_v2/endpoints.py:1483 | /run-review-agent |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/deny-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:1511 | /deny-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/approve-denied-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:1665 | /approve-denied-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/deny-appeal-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:1824 | /deny-appeal-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/appeal-case/approve-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:1988 | /appeal-case/approve-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/appeal-case/deny-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2116 | /appeal-case/deny-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/unblock-approve-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2221 | /unblock-approve-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/block-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2366 | /block-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/reset-onboarding-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2444 | /reset-onboarding-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/under-review-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2538 | /under-review-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/activate-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2612 | /activate-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/snooze-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2751 | /snooze-dialog |  |
| polar@server | POST | /backoffice/organizations/{organization_id}/unsnooze |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2914 | /unsnooze |  |
| polar@server | POST | /backoffice/organizations/{organization_id}/startup-program/mark-invited |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2948 | /startup-program/mark-invited |  |
| polar@server | POST | /backoffice/organizations/{organization_id}/startup-program/uninvite |  |  | server/polar/backoffice/organizations_v2/endpoints.py:2996 | /startup-program/uninvite |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/review-ticket |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3039 | /review-ticket |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/offboard-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3156 | /offboard-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/offboarded-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3266 | /offboarded-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3397 | /edit |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-details |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3505 | /edit-details |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-order-settings |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3586 | /edit-order-settings |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-rate-limit-group |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3674 | /edit-rate-limit-group |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-catalog-limits |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3741 | /edit-catalog-limits |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-socials |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3813 | /edit-socials |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-features |  |  | server/polar/backoffice/organizations_v2/endpoints.py:3974 | /edit-features |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-checkout-settings |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4092 | /edit-checkout-settings |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-account-settings |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4184 | /edit-account-settings |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/add-note |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4259 | /add-note |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/edit-note |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4329 | /edit-note |  |
| polar@server | POST | /backoffice/organizations/{organization_id}/make-owner/{user_id} |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4399 | /make-owner/{user_id} |  |
| polar@server | DELETE | /backoffice/organizations/{organization_id}/remove-member/{user_id} |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4431 | /remove-member/{user_id} |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/delete-dialog |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4470 | /delete-dialog |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/setup-account |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4537 | /setup-account |  |
| polar@server | POST | /backoffice/organizations/{organization_id}/resync-stripe-account |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4626 | /resync-stripe-account |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/delete-payout-account |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4676 | /delete-payout-account |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/grant-credit |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4768 | /grant-credit |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/credits/{credit_id}/revoke |  |  | server/polar/backoffice/organizations_v2/endpoints.py:4928 | /credits/{credit_id}/revoke |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/import-orders |  |  | server/polar/backoffice/organizations_v2/endpoints.py:5022 | /import-orders |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/add-payment-method-domain |  |  | server/polar/backoffice/organizations_v2/endpoints.py:5077 | /add-payment-method-domain |  |
| polar@server | GET, POST | /backoffice/organizations/{organization_id}/capabilities/{capability} |  |  | server/polar/backoffice/organizations_v2/endpoints.py:5150 | /capabilities/{capability} |  |
| polar@server | GET | /backoffice/payout-accounts/ |  |  | server/polar/backoffice/payout_accounts/endpoints.py:54 | / |  |
| polar@server | GET | /backoffice/payout-accounts/{id} |  |  | server/polar/backoffice/payout_accounts/endpoints.py:151 | /{id} |  |
| polar@server | GET, POST | /backoffice/payout-accounts/{id}/delete |  |  | server/polar/backoffice/payout_accounts/endpoints.py:306 | /{id}/delete |  |
| polar@server | GET | /backoffice/payouts/ |  |  | server/polar/backoffice/payouts/endpoints.py:151 | / |  |
| polar@server | GET | /backoffice/payouts/{id} |  |  | server/polar/backoffice/payouts/endpoints.py:274 | /{id} |  |
| polar@server | GET, POST | /backoffice/payouts/{id}/retry |  |  | server/polar/backoffice/payouts/endpoints.py:444 | /{id}/retry |  |
| polar@server | GET, POST | /backoffice/payouts/{id}/mark-paid |  |  | server/polar/backoffice/payouts/endpoints.py:580 | /{id}/mark-paid |  |
| polar@server | GET, POST | /backoffice/payouts/{id}/release-held-payout |  |  | server/polar/backoffice/payouts/endpoints.py:632 | /{id}/release-held-payout |  |
| polar@server | GET, POST | /backoffice/payouts/{id}/cancel |  |  | server/polar/backoffice/payouts/endpoints.py:704 | /{id}/cancel |  |
| polar@server | POST | /backoffice/payouts/{id}/refresh |  |  | server/polar/backoffice/payouts/endpoints.py:765 | /{id}/refresh |  |
| polar@server | GET | /backoffice/products/ |  |  | server/polar/backoffice/products/endpoints.py:87 | / |  |
| polar@server | GET | /backoffice/products/{id} |  |  | server/polar/backoffice/products/endpoints.py:170 | /{id} |  |
| polar@server | GET | /backoffice/subscriptions/ |  |  | server/polar/backoffice/subscriptions/endpoints.py:116 | / |  |
| polar@server | GET | /backoffice/subscriptions/{id} |  |  | server/polar/backoffice/subscriptions/endpoints.py:232 | /{id} |  |
| polar@server | GET, POST | /backoffice/subscriptions/{id}/cancel |  |  | server/polar/backoffice/subscriptions/endpoints.py:456 | /{id}/cancel |  |
| polar@server | GET, POST | /backoffice/subscriptions/{id}/uncancel |  |  | server/polar/backoffice/subscriptions/endpoints.py:513 | /{id}/uncancel |  |
| polar@server | GET, POST | /backoffice/subscriptions/{id}/reinstate |  |  | server/polar/backoffice/subscriptions/endpoints.py:562 | /{id}/reinstate |  |
| polar@server | GET, POST | /backoffice/subscriptions/{id}/update_billing_period_end |  |  | server/polar/backoffice/subscriptions/endpoints.py:618 | /{id}/update_billing_period_end |  |
| polar@server | GET, POST | /backoffice/subscriptions/{id}/update_status |  |  | server/polar/backoffice/subscriptions/endpoints.py:685 | /{id}/update_status |  |
| polar@server | GET | /backoffice/support-cases/ |  |  | server/polar/backoffice/support_cases/endpoints.py:614 | / |  |
| polar@server | GET | /backoffice/support-cases/{case_id} |  |  | server/polar/backoffice/support_cases/endpoints.py:519 | /{case_id} |  |
| polar@server | POST | /backoffice/support-cases/{case_id}/take |  |  | server/polar/backoffice/support_cases/endpoints.py:331 | /{case_id}/take |  |
| polar@server | POST | /backoffice/support-cases/{case_id}/release |  |  | server/polar/backoffice/support_cases/endpoints.py:347 | /{case_id}/release |  |
| polar@server | POST | /backoffice/support-cases/{case_id}/reply |  |  | server/polar/backoffice/support_cases/endpoints.py:363 | /{case_id}/reply |  |
| polar@server | GET | /backoffice/support-cases/attachments/{attachment_id}/download |  |  | server/polar/backoffice/support_cases/endpoints.py:407 | /attachments/{attachment_id}/download |  |
| polar@server | POST | /backoffice/support-cases/{case_id}/attachments/merge |  |  | server/polar/backoffice/support_cases/endpoints.py:428 | /{case_id}/attachments/merge |  |
| polar@server | GET | /backoffice/support-cases/{case_id}/attachments/merged |  |  | server/polar/backoffice/support_cases/endpoints.py:490 | /{case_id}/attachments/merged |  |
| polar@server | GET | /backoffice/tasks/ |  |  | server/polar/backoffice/tasks/endpoints.py:20 | / |  |
| polar@server | GET, POST | /backoffice/tasks/enqueue |  |  | server/polar/backoffice/tasks/endpoints.py:61 | /enqueue |  |
| polar@server | GET | /backoffice/users/ |  |  | server/polar/backoffice/users/endpoints.py:216 | / |  |
| polar@server | GET, POST | /backoffice/users/{id} |  |  | server/polar/backoffice/users/endpoints.py:306 | /{id} |  |
| polar@server | GET, POST | /backoffice/users/{id}/delete |  |  | server/polar/backoffice/users/endpoints.py:635 | /{id}/delete |  |
| polar@server | GET, POST | /backoffice/users/{id}/delete-identity-verification |  |  | server/polar/backoffice/users/endpoints.py:725 | /{id}/delete-identity-verification |  |
| polar@server | GET | /backoffice/webhooks/ |  |  | server/polar/backoffice/webhooks/endpoints.py:25 | / |  |
| polar@server | GET | /backoffice/webhooks/{id} |  |  | server/polar/backoffice/webhooks/endpoints.py:108 | /{id} |  |
| polar@server | GET | /backoffice/webhooks/{id}/confirm-toggle-enabled |  |  | server/polar/backoffice/webhooks/endpoints.py:227 | /{id}/confirm-toggle-enabled |  |
| polar@server | POST | /backoffice/webhooks/{id}/toggle-enabled |  |  | server/polar/backoffice/webhooks/endpoints.py:259 | /{id}/toggle-enabled |  |
| web | POST | /dashboard/[organization]/products/new/ai/chat |  | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts::POST | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:298 | POST |  |
| web | POST | /feedback/question |  | clients/apps/web/src/app/(main)/feedback/question/route.ts::POST | clients/apps/web/src/app/(main)/feedback/question/route.ts:106 | POST |  |
| web | POST | /feedback/question/validate |  | clients/apps/web/src/app/(main)/feedback/question/validate/route.ts::POST | clients/apps/web/src/app/(main)/feedback/question/validate/route.ts:16 | POST |  |
| web | POST | /onboarding/validate-description |  | clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts::POST | clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts:52 | POST |  |
| web | POST | /api/design-partner |  | clients/apps/web/src/app/api/design-partner/route.ts::POST | clients/apps/web/src/app/api/design-partner/route.ts:79 | POST |  |
| web | POST | /api/startup-program |  | clients/apps/web/src/app/api/startup-program/route.ts::POST | clients/apps/web/src/app/api/startup-program/route.ts:79 | POST |  |
| web | GET | /api/og |  | clients/apps/web/src/app/api/og/route.tsx::GET | clients/apps/web/src/app/api/og/route.tsx:19 | GET |  |
| web | GET | /humans.txt |  | clients/apps/web/src/app/humans.txt/route.tsx::GET | clients/apps/web/src/app/humans.txt/route.tsx:1 | GET |  |
| web | GET | /.well-known/apple-developer-merchantid-domain-association |  | clients/apps/web/src/app/.well-known/apple-developer-merchantid-domain-association/route.tsx::GET | clients/apps/web/src/app/.well-known/apple-developer-merchantid-domain-association/route.tsx:3 | GET |  |
| mcp | POST | /mcp/{server} |  | clients/apps/mcp/src/index.ts::createMcpHandler | clients/apps/mcp/src/index.ts:29 | MCP_PATH |  |
| mcp | GET | /.well-known/openai-apps-challenge |  | clients/apps/mcp/src/index.ts | clients/apps/mcp/src/index.ts:25 |  |  |
| mcp | GET | /.well-known/oauth-protected-resource/mcp/{server} |  | clients/apps/mcp/src/index.ts | clients/apps/mcp/src/index.ts:76 | PROTECTED_RESOURCE_PATH |  |
| example | GET, POST | /api/auth/[...all] |  | clients/adapters/better-auth/example/src/app/api/auth/[...all]/route.ts::toNextJsHandler | clients/adapters/better-auth/example/src/app/api/auth/[...all]/route.ts:4 | POST, GET |  |
| polar-nuxt-playground | GET | /api/checkout |  | clients/adapters/nuxt/playground/server/routes/api/checkout.get.ts::defineEventHandler | clients/adapters/nuxt/playground/server/routes/api/checkout.get.ts:1 | defineEventHandler |  |
| polar-nuxt-playground | GET | /api/portal |  | clients/adapters/nuxt/playground/server/routes/api/portal.get.ts::defineEventHandler | clients/adapters/nuxt/playground/server/routes/api/portal.get.ts:1 | defineEventHandler |  |
| polar-nuxt-playground | POST | /api/webhook/polar |  | clients/adapters/nuxt/playground/server/routes/api/webhook/polar.post.ts::defineEventHandler | clients/adapters/nuxt/playground/server/routes/api/webhook/polar.post.ts:1 | defineEventHandler |  |

### page

| module | route | template | at |
| --- | --- | --- | --- |
| web | /checkout/[clientSecret] | clients/apps/web/src/app/(checkout)/checkout/[clientSecret]/page.tsx | clients/apps/web/src/app/(checkout)/checkout/[clientSecret]/page.tsx:39 |
| web | /checkout/[clientSecret]/confirmation | clients/apps/web/src/app/(checkout)/checkout/[clientSecret]/confirmation/page.tsx | clients/apps/web/src/app/(checkout)/checkout/[clientSecret]/confirmation/page.tsx:15 |
| web | /embed/payment-method | clients/apps/web/src/app/(embed)/embed/payment-method/page.tsx | clients/apps/web/src/app/(embed)/embed/payment-method/page.tsx:49 |
| web | / | clients/apps/web/src/app/(main)/(website)/(landing)/page.tsx | clients/apps/web/src/app/(main)/(website)/(landing)/page.tsx:33 |
| web | /blog | clients/apps/web/src/app/(main)/(website)/(landing)/blog/page.tsx | clients/apps/web/src/app/(main)/(website)/(landing)/blog/page.tsx:96 |
| web | /blog/[slug] | clients/apps/web/src/app/(main)/(website)/(landing)/(mdx)/blog/(header)/[slug]/page.tsx | clients/apps/web/src/app/(main)/(website)/(landing)/(mdx)/blog/(header)/[slug]/page.tsx:45 |
| web | /brand | clients/apps/web/src/app/(main)/(website)/(landing)/brand/page.tsx |  |
| web | /company | clients/apps/web/src/app/(main)/(website)/(landing)/company/page.tsx |  |
| web | /downloads | clients/apps/web/src/app/(main)/(website)/(landing)/downloads/page.tsx |  |
| web | /features/cost-insights | clients/apps/web/src/app/(main)/(website)/(landing)/features/cost-insights/page.tsx |  |
| web | /features/credits | clients/apps/web/src/app/(main)/(website)/(landing)/features/credits/page.tsx |  |
| web | /features/discounts | clients/apps/web/src/app/(main)/(website)/(landing)/features/discounts/page.tsx |  |
| web | /features/event-ingestion | clients/apps/web/src/app/(main)/(website)/(landing)/features/event-ingestion/page.tsx |  |
| web | /features/finance | clients/apps/web/src/app/(main)/(website)/(landing)/features/finance/page.tsx |  |
| web | /features/merchant-of-record | clients/apps/web/src/app/(main)/(website)/(landing)/features/merchant-of-record/page.tsx |  |
| web | /features/meters | clients/apps/web/src/app/(main)/(website)/(landing)/features/meters/page.tsx |  |
| web | /features/seats | clients/apps/web/src/app/(main)/(website)/(landing)/features/seats/page.tsx |  |
| web | /features/subscriptions | clients/apps/web/src/app/(main)/(website)/(landing)/features/subscriptions/page.tsx |  |
| web | /features/trials | clients/apps/web/src/app/(main)/(website)/(landing)/features/trials/page.tsx |  |
| web | /features/usage-billing | clients/apps/web/src/app/(main)/(website)/(landing)/features/usage-billing/page.tsx |  |
| web | /integrate | clients/apps/web/src/app/(main)/(website)/(landing)/integrate/page.tsx |  |
| web | /legal | clients/apps/web/src/app/(main)/(website)/(landing)/legal/page.tsx |  |
| web | /resources | clients/apps/web/src/app/(main)/(website)/(landing)/resources/page.tsx |  |
| web | /resources/comparison/lemon-squeezy | clients/apps/web/src/app/(main)/(website)/(landing)/resources/comparison/lemon-squeezy/page.tsx |  |
| web | /resources/comparison/paddle | clients/apps/web/src/app/(main)/(website)/(landing)/resources/comparison/paddle/page.tsx |  |
| web | /resources/comparison/stripe | clients/apps/web/src/app/(main)/(website)/(landing)/resources/comparison/stripe/page.tsx |  |
| web | /resources/merchant-of-record | clients/apps/web/src/app/(main)/(website)/(landing)/resources/merchant-of-record/page.tsx |  |
| web | /resources/pricing | clients/apps/web/src/app/(main)/(website)/(landing)/resources/pricing/page.tsx |  |
| web | /resources/why | clients/apps/web/src/app/(main)/(website)/(landing)/resources/why/page.tsx |  |
| web | /startup-program | clients/apps/web/src/app/(main)/(website)/(landing)/startup-program/page.tsx |  |
| web | /field-guide | clients/apps/web/src/app/(main)/(website)/field-guide/page.tsx |  |
| web | /[organization]/portal | clients/apps/web/src/app/(main)/[organization]/portal/page.tsx |  |
| web | /[organization]/portal/authenticate | clients/apps/web/src/app/(main)/[organization]/portal/authenticate/page.tsx |  |
| web | /[organization]/portal/claim | clients/apps/web/src/app/(main)/[organization]/portal/claim/page.tsx |  |
| web | /[organization]/portal/orders | clients/apps/web/src/app/(main)/[organization]/portal/orders/page.tsx |  |
| web | /[organization]/portal/orders/[id] | clients/apps/web/src/app/(main)/[organization]/portal/orders/[id]/page.tsx |  |
| web | /[organization]/portal/overview | clients/apps/web/src/app/(main)/[organization]/portal/overview/page.tsx |  |
| web | /[organization]/portal/request | clients/apps/web/src/app/(main)/[organization]/portal/request/page.tsx |  |
| web | /[organization]/portal/settings | clients/apps/web/src/app/(main)/[organization]/portal/settings/page.tsx |  |
| web | /[organization]/portal/subscriptions/[id] | clients/apps/web/src/app/(main)/[organization]/portal/subscriptions/[id]/page.tsx |  |
| web | /[organization]/portal/usage | clients/apps/web/src/app/(main)/[organization]/portal/usage/page.tsx |  |
| web | /[organization]/portal/verify-email | clients/apps/web/src/app/(main)/[organization]/portal/verify-email/page.tsx |  |
| web | /[organization]/portal/wallet | clients/apps/web/src/app/(main)/[organization]/portal/wallet/page.tsx |  |
| web | /agent/claim | clients/apps/web/src/app/(main)/agent/claim/page.tsx |  |
| web | /auth | clients/apps/web/src/app/(main)/auth/page.tsx |  |
| web | /auth/backup-codes | clients/apps/web/src/app/(main)/auth/backup-codes/page.tsx |  |
| web | /auth/email-otp | clients/apps/web/src/app/(main)/auth/email-otp/page.tsx |  |
| web | /auth/sso/[slug] | clients/apps/web/src/app/(main)/auth/sso/[slug]/page.tsx |  |
| web | /auth/totp | clients/apps/web/src/app/(main)/auth/totp/page.tsx |  |
| web | /dashboard | clients/apps/web/src/app/(main)/dashboard/page.tsx |  |
| web | /dashboard/[organization] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/(home)/page.tsx |  |
| web | /dashboard/[organization]/analytics | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/analytics/page.tsx |  |
| web | /dashboard/[organization]/analytics/costs | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/analytics/costs/page.tsx |  |
| web | /dashboard/[organization]/analytics/costs/[spanId] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/analytics/costs/[spanId]/page.tsx |  |
| web | /dashboard/[organization]/analytics/events | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/analytics/events/page.tsx |  |
| web | /dashboard/[organization]/analytics/metrics | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/analytics/metrics/page.tsx |  |
| web | /dashboard/[organization]/customers | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/page.tsx |  |
| web | /dashboard/[organization]/customers/[customerId] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/[customerId]/page.tsx |  |
| web | /dashboard/[organization]/customers/[customerId]/events | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/[customerId]/events/page.tsx |  |
| web | /dashboard/[organization]/customers/[customerId]/members | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/[customerId]/members/page.tsx |  |
| web | /dashboard/[organization]/customers/[customerId]/meter/[meterId] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/[customerId]/meter/[meterId]/page.tsx |  |
| web | /dashboard/[organization]/customers/[customerId]/usage | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/[customerId]/usage/page.tsx |  |
| web | /dashboard/[organization]/customers/at-risk | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/at-risk/page.tsx |  |
| web | /dashboard/[organization]/customers/cost-drivers | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/cost-drivers/page.tsx |  |
| web | /dashboard/[organization]/customers/top | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/customers/top/page.tsx |  |
| web | /dashboard/[organization]/finance/income | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/finance/(wide)/income/page.tsx |  |
| web | /dashboard/[organization]/finance/payouts | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/finance/(wide)/payouts/page.tsx |  |
| web | /dashboard/[organization]/finance/account | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/finance/account/page.tsx |  |
| web | /dashboard/[organization]/finance/taxes | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/finance/taxes/page.tsx |  |
| web | /dashboard/[organization]/products | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/page.tsx |  |
| web | /dashboard/[organization]/products/[id] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/[id]/page.tsx |  |
| web | /dashboard/[organization]/products/[id]/edit | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/[id]/edit/page.tsx |  |
| web | /dashboard/[organization]/products/benefits | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/benefits/page.tsx |  |
| web | /dashboard/[organization]/products/benefits/[benefitId] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/benefits/[benefitId]/page.tsx |  |
| web | /dashboard/[organization]/products/checkout-links | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/checkout-links/page.tsx |  |
| web | /dashboard/[organization]/products/checkout-links/[checkoutLinkId] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/checkout-links/[checkoutLinkId]/page.tsx |  |
| web | /dashboard/[organization]/products/discounts | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/discounts/page.tsx |  |
| web | /dashboard/[organization]/products/meters | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/meters/(list)/page.tsx |  |
| web | /dashboard/[organization]/products/meters/[meterId] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/meters/(list)/[meterId]/page.tsx |  |
| web | /dashboard/[organization]/products/meters/create | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/meters/create/page.tsx |  |
| web | /dashboard/[organization]/products/new | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/page.tsx |  |
| web | /dashboard/[organization]/products/new/ai | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/page.tsx |  |
| web | /dashboard/[organization]/products/versions | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/versions/page.tsx |  |
| web | /dashboard/[organization]/products/versions/[id] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/versions/[id]/page.tsx |  |
| web | /dashboard/[organization]/sales | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/page.tsx |  |
| web | /dashboard/[organization]/sales/[id] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/[id]/page.tsx |  |
| web | /dashboard/[organization]/sales/checkouts | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/checkouts/page.tsx |  |
| web | /dashboard/[organization]/sales/checkouts/[id] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/checkouts/[id]/page.tsx |  |
| web | /dashboard/[organization]/sales/disputes | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/disputes/page.tsx |  |
| web | /dashboard/[organization]/sales/disputes/[id] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/disputes/[id]/page.tsx |  |
| web | /dashboard/[organization]/sales/disputes/[id]/respond | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/disputes/[id]/respond/page.tsx |  |
| web | /dashboard/[organization]/sales/subscriptions | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/subscriptions/page.tsx |  |
| web | /dashboard/[organization]/sales/subscriptions/[id] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/sales/subscriptions/[id]/page.tsx |  |
| web | /dashboard/[organization]/settings | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/page.tsx |  |
| web | /dashboard/[organization]/settings/[section] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/[section]/page.tsx |  |
| web | /dashboard/[organization]/settings/billing | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/billing/page.tsx |  |
| web | /dashboard/[organization]/settings/billing/change-plan | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/billing/change-plan/page.tsx |  |
| web | /dashboard/[organization]/settings/custom-fields | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/custom-fields/page.tsx |  |
| web | /dashboard/[organization]/settings/members | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/members/page.tsx |  |
| web | /dashboard/[organization]/settings/migrations | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/migrations/page.tsx |  |
| web | /dashboard/[organization]/settings/migrations/[id] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/migrations/[id]/page.tsx |  |
| web | /dashboard/[organization]/settings/sso | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/sso/page.tsx |  |
| web | /dashboard/[organization]/settings/webhooks | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/webhooks/page.tsx |  |
| web | /dashboard/[organization]/settings/webhooks/endpoints/[id] | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/settings/webhooks/endpoints/[id]/page.tsx |  |
| web | /dashboard/[organization]/cli/token | clients/apps/web/src/app/(main)/dashboard/[organization]/cli/token/page.tsx |  |
| web | /dashboard/[organization]/onboarding/integrate | clients/apps/web/src/app/(main)/dashboard/[organization]/onboarding/integrate/page.tsx |  |
| web | /dashboard/account | clients/apps/web/src/app/(main)/dashboard/account/page.tsx |  |
| web | /dashboard/account/developer | clients/apps/web/src/app/(main)/dashboard/account/developer/page.tsx |  |
| web | /dashboard/account/preferences | clients/apps/web/src/app/(main)/dashboard/account/preferences/page.tsx |  |
| web | /oauth2/authorize | clients/apps/web/src/app/(main)/oauth2/authorize/page.tsx |  |
| web | /onboarding/business | clients/apps/web/src/app/(main)/onboarding/business/page.tsx |  |
| web | /onboarding/complete | clients/apps/web/src/app/(main)/onboarding/complete/page.tsx |  |
| web | /onboarding/personal | clients/apps/web/src/app/(main)/onboarding/personal/page.tsx |  |
| web | /onboarding/product | clients/apps/web/src/app/(main)/onboarding/product/page.tsx |  |
| web | /onboarding/sandbox | clients/apps/web/src/app/(main)/onboarding/sandbox/page.tsx |  |
| web | /onboarding/start | clients/apps/web/src/app/(main)/onboarding/start/page.tsx |  |
| web | /start | clients/apps/web/src/app/(main)/start/page.tsx |  |
| web | /to/[...path] | clients/apps/web/src/app/(main)/to/[...path]/page.tsx |  |
| web | /too-many-requests | clients/apps/web/src/app/(main)/too-many-requests/page.tsx |  |
| web | /verify-email | clients/apps/web/src/app/(main)/verify-email/page.tsx |  |
| web | /404 | clients/apps/web/src/app/404/page.tsx |  |
| @polar-sh/app | / | clients/apps/app/app/index.tsx |  |
| @polar-sh/app | /oauth/callback | clients/apps/app/app/oauth/callback.tsx |  |
| @polar-sh/app | /home | clients/apps/app/app/(authenticated)/home/index.tsx |  |
| @polar-sh/app | /metrics | clients/apps/app/app/(authenticated)/metrics/index.tsx |  |
| @polar-sh/app | /notifications | clients/apps/app/app/(authenticated)/notifications/index.tsx |  |
| @polar-sh/app | /onboarding | clients/apps/app/app/(authenticated)/onboarding/index.tsx |  |
| @polar-sh/app | /orders | clients/apps/app/app/(authenticated)/orders/index.tsx |  |
| @polar-sh/app | /orders/[id] | clients/apps/app/app/(authenticated)/orders/[id]/index.tsx |  |
| @polar-sh/app | /subscriptions | clients/apps/app/app/(authenticated)/subscriptions/index.tsx |  |
| @polar-sh/app | /subscriptions/[id] | clients/apps/app/app/(authenticated)/subscriptions/[id]/index.tsx |  |
| @polar-sh/app | /subscriptions/[id]/update | clients/apps/app/app/(authenticated)/subscriptions/[id]/update/index.tsx |  |
| @polar-sh/app | /subscriptions/[id]/cancel | clients/apps/app/app/(authenticated)/subscriptions/[id]/cancel/index.tsx |  |
| @polar-sh/app | /customers | clients/apps/app/app/(authenticated)/customers/index.tsx |  |
| @polar-sh/app | /customers/[id] | clients/apps/app/app/(authenticated)/customers/[id]/index.tsx |  |
| @polar-sh/app | /products | clients/apps/app/app/(authenticated)/products/index.tsx |  |
| @polar-sh/app | /products/[id] | clients/apps/app/app/(authenticated)/products/[id]/index.tsx |  |
| @polar-sh/app | /checkout-links | clients/apps/app/app/(authenticated)/checkout-links/index.tsx |  |
| @polar-sh/app | /checkout-links/new | clients/apps/app/app/(authenticated)/checkout-links/new/index.tsx |  |
| @polar-sh/app | /checkout-links/[id] | clients/apps/app/app/(authenticated)/checkout-links/[id]/index.tsx |  |
| @polar-sh/app | /finance | clients/apps/app/app/(authenticated)/finance/index.tsx |  |
| @polar-sh/app | /finance/withdraw | clients/apps/app/app/(authenticated)/finance/withdraw/index.tsx |  |
| @polar-sh/app | /finance/[payoutId] | clients/apps/app/app/(authenticated)/finance/[payoutId]/index.tsx |  |
| @polar-sh/app | /settings | clients/apps/app/app/(authenticated)/settings/index.tsx |  |
| @polar-sh/app | /settings/notifications | clients/apps/app/app/(authenticated)/settings/notifications/index.tsx |  |
| @polar-sh/app | +not-found | clients/apps/app/app/+not-found.tsx |  |
| orbit-playground | / | clients/apps/orbit/src/app/page.tsx |  |
| demo-app | / | clients/apps/demo-app/app/page.tsx |  |
| example | / | clients/adapters/better-auth/example/src/app/page.tsx |  |
| polar-nuxt-playground | / | clients/adapters/nuxt/playground/app.vue |  |

### action

None.

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| web | clients/apps/web/src/proxy.ts | clients/apps/web/src/proxy.ts:374 | before the pages: reads the signed-in user, redirects guests, sets the embedding policy |
| web | clients/apps/web/src/instrumentation.ts | clients/apps/web/src/instrumentation.ts:15 | at the start of the server, for the error tracking |
| polar@server | server/polar/app.py::lifespan |  | start and stop of the API: engines, Redis, geolocation client |
| polar@server | server/polar/auth/middlewares.py::AuthSubjectMiddleware | server/polar/app.py:222 | on each request: resolves who calls |
| polar@server | server/polar/rate_limit.py::get_middleware | server/polar/app.py:221 | on each request: rate limit |

### main

| module | symbol | how | at |
| --- | --- | --- | --- |
| polar@server | server/polar/app.py::create_app | uvicorn polar.app:app | server/polar/app.py:209 |
| polar@server | server/polar/worker/run.py | dramatiq polar.worker.run |  |
| polar@server | server/polar/worker/run_without_db.py | dramatiq polar.worker.run_without_db (queue tinybird) |  |
| polar@server | server/polar/worker/scheduler.py::start | python -m polar.worker.scheduler |  |
| polar@server | server/polar/event/mover.py::start | python -m polar.event.mover |  |
| polar@server | server/polar/worker/aws_lambda.py::handler | AWS Lambda, image target lambda of server/Dockerfile |  |
| react-email-pkg | server/emails/src/index.tsx | program compiled with pkg, called by the worker |  |
| image-resizer | lambda/image-resizer/handler.py::handler | Lambda@Edge origin request |  |
| dev/cli | dev/cli/cli.py | dev/cli/dev |  |
| mcp | clients/apps/mcp/src/index.ts | Cloudflare Worker fetch handler | clients/apps/mcp/src/index.ts:164 |
| @polar-sh/cli | clients/packages/cli/src/cli.ts | polar binary |  |
| @polar-sh/app | clients/apps/app/app/_layout.tsx::RootLayout | expo-router entry |  |
| @polar-sh/app | clients/apps/app/targets/widget/index.swift | iOS widget |  |
| @polar-sh/box-codemod | clients/scripts/box-codemod/src/cli.ts | tsx src/cli.ts |  |
| generator | sdk/generator/cli.py | uv run -m cli |  |

### tool

| module | what | at |
| --- | --- | --- |
| mcp | search the documentation | clients/apps/mcp/src/tools/docs.ts:12 |
| mcp | read a documentation page | clients/apps/mcp/src/tools/docs.ts:33 |
| mcp | run code against the Polar API | clients/apps/mcp/src/tools/execute.ts:88 |
| mcp | search the Polar API | clients/apps/mcp/src/tools/search.ts:56 |
| mcp | send feedback | clients/apps/mcp/src/tools/feedback.ts:59 |
| mcp | one tool per API operation, when code mode is off | clients/apps/mcp/src/tools/operations.ts:141 |

### command

| module | what | at |
| --- | --- | --- |
| @polar-sh/cli | auth commands | clients/packages/cli/src/commands/auth.ts:1 |
| @polar-sh/cli | token | clients/packages/cli/src/commands/token.ts:1 |
| @polar-sh/cli | config init, plan, apply, prune, publish, disable | clients/packages/cli/src/commands/config/index.ts:1 |
| @polar-sh/cli | webhook listen, trigger | clients/packages/cli/src/commands/webhook/index.ts:1 |
| @polar-sh/cli | agent setup | clients/packages/cli/src/commands/agent/index.ts:1 |
| @polar-sh/cli | update | clients/packages/cli/src/commands/update.ts:1 |
| dev/cli | api | dev/cli/commands/api.py:18 |
| dev/cli | web | dev/cli/commands/web.py:18 |
| dev/cli | worker | dev/cli/commands/worker.py:11 |
| dev/cli | start | dev/cli/commands/start.py:58 |
| dev/cli | seed | dev/cli/commands/seed.py:92 |
| dev/cli | docker | dev/cli/commands/docker.py:641 |

### scheduled

| module | what | at | every | symbol | started_at | runs_in |
| --- | --- | --- | --- | --- | --- | --- |
| polar@server | auth.delete_expired | server/polar/auth/tasks.py:14 | 00:00 |  |  |  |
| polar@server | email_otp.delete_expired | server/polar/auth/tasks.py:25 | 00:00 |  |  |  |
| polar@server | authentication_session.delete_expired | server/polar/auth/tasks.py:36 | 00:00 |  |  |  |
| polar@server | oauth2_state.delete_expired | server/polar/auth/tasks.py:47 | 00:00 |  |  |  |
| polar@server | backoffice.delete_expired_sessions | server/polar/backoffice/auth/tasks.py:10 | 00:00 |  |  |  |
| polar@server | checkout.expire_open_checkouts | server/polar/checkout/tasks.py:114 | 0,15,30,45 * * * * |  |  |  |
| polar@server | checkout.anonymize_expired | server/polar/checkout/tasks.py:149 | 0 1 * * * |  |  |  |
| polar@server | customer_email_update.delete_expired | server/polar/customer_email_update/tasks.py:7 | 00:00 |  |  |  |
| polar@server | customer_session_authentication_session.delete_expired | server/polar/customer_portal/tasks.py:10 | 00:00 |  |  |  |
| polar@server | customer_session_email_otp.delete_expired | server/polar/customer_portal/tasks.py:23 | 00:00 |  |  |  |
| polar@server | customer_session.delete_expired | server/polar/customer_session/tasks.py:7 | 00:00 |  |  |  |
| polar@server | dispute.enqueue_auto_accepts | server/polar/dispute/tasks.py:58 | 30 * * * * |  |  |  |
| polar@server | email_log.prune | server/polar/email/tasks.py:96 | 00:00 |  |  |  |
| polar@server | email_update.delete_expired_record | server/polar/email_update/tasks.py:13 | 00:00 |  |  |  |
| polar@server | external_event.prune | server/polar/external_event/tasks.py:11 | 00:00 |  |  |  |
| polar@server | polar_self.track_event_ingestion_v2 | server/polar/integrations/polar/tasks.py:190 | */5 * * * * |  |  |  |
| polar@server | member_session.delete_expired | server/polar/member_session/tasks.py:7 | 00:00 |  |  |  |
| polar@server | merchant_migration.close_idle | server/polar/merchant_migration/tasks.py:129 | 0 3 * * * |  |  |  |
| polar@server | meter.enqueue_billing | server/polar/meter/tasks.py:33 | */15 * * * * |  |  |  |
| polar@server | oauth2_token.delete_expired | server/polar/oauth2/tasks.py:9 | 00:00 |  |  |  |
| polar@server | oauth2_client.delete_stale | server/polar/oauth2/tasks.py:20 | 00:30 |  |  |  |
| polar@server | observability.invariants.enqueue | server/polar/observability/invariants/tasks.py:29 | */15 * * * * |  |  |  |
| polar@server | slo_report.send_weekly | server/polar/observability/slo_report/tasks.py:23 | Monday 09:00 |  |  |  |
| polar@server | order.process_dunning | server/polar/order/tasks.py:484 | 0 * * * * |  |  |  |
| polar@server | order.enqueue_stale_payment_locks | server/polar/order/tasks.py:516 | 15 * * * * |  |  |  |
| polar@server | organization.unsnooze_expired | server/polar/organization/tasks.py:72 | 0 * * * * |  |  |  |
| polar@server | organization.offboard_expired | server/polar/organization/tasks.py:84 | 0 4 * * * |  |  |  |
| polar@server | organization.cancel_expired_subscriptions | server/polar/organization/tasks.py:110 | 0 5 * * * |  |  |  |
| polar@server | payment_method.scan_expiration_reminders | server/polar/payment_method/tasks.py:25 | 45 * * * * |  |  |  |
| polar@server | payout.trigger_stripe_payouts | server/polar/payout/tasks.py:67 | minute 15 of every hour |  |  |  |
| polar@server | processor_transaction.sync_stripe | server/polar/processor_transaction/tasks.py:7 | minute 5 of every hour |  |  |  |
| polar@server | subscription.scan_renewal_reminders | server/polar/subscription/tasks.py:243 | 30 * * * * |  |  |  |
| polar@server | subscription.scan_grace_expired_revocations | server/polar/subscription/tasks.py:288 | 0 * * * * |  |  |  |
| polar@server | subscription.scan_trial_conversion_reminders | server/polar/subscription/tasks.py:305 | 30 * * * * |  |  |  |
| polar@server | processor_fee.sync_stripe_fees | server/polar/transaction/tasks.py:32 | 00:00 |  |  |  |
| polar@server | webhook_event.archive | server/polar/webhook/tasks.py:282 | 00:00 |  |  |  |
| polar@server | webhook_delivery.prune | server/polar/webhook/tasks.py:294 | 00:30 |  |  |  |
| polar@server | due subscriptions: subscription.cycle and subscription.resume are sent by job stores that read the subscriptions table | server/polar/subscription/scheduler.py:119 | when the stored date of a subscription passes | server/polar/subscription/scheduler.py::_SubscriptionScheduleJobStore | server/polar/worker/scheduler.py:80 |  |
|  | Agentic Experience Review | .github/workflows/agentic-review.yml:5 | 0 8 * * 1 |  |  | Github Actions |
|  | Backoffice not publicly reachable | .github/workflows/backoffice_reachability.yml:5 | 0 7 * * * |  |  | Github Actions |
|  | Benchmarks | .github/workflows/benchmark.yaml:51 | 0 6 * * 1 |  |  | Github Actions |
|  | CI Timings | .github/workflows/ci-timings.yml:5 | 7 */6 * * * |  |  | Github Actions |
|  | Close stale issues and PR | .github/workflows/stale.yml:4 | 30 1 * * * |  |  | Github Actions |
|  | Terraform drift | .github/workflows/terraform_drift.yaml:5 | 0 6 * * * |  |  | Github Actions |
|  | Unapproved merges report | .github/workflows/unapproved_merges_report.yml:5 | 0 8 * * 1 |  |  | Github Actions |

### job

| module | what | at | queue |
| --- | --- | --- | --- |
| polar@server | benefit.enqueue_benefits_grants | server/polar/benefit/tasks.py:72 |  |
| polar@server | benefit.enqueue_grants | server/polar/benefit/tasks.py:107 |  |
| polar@server | benefit.grant | server/polar/benefit/tasks.py:127 |  |
| polar@server | benefit.revoke | server/polar/benefit/tasks.py:188 |  |
| polar@server | benefit.update | server/polar/benefit/tasks.py:266 |  |
| polar@server | benefit.enqueue_benefit_grant_cycles | server/polar/benefit/tasks.py:295 |  |
| polar@server | benefit.cycle | server/polar/benefit/tasks.py:307 |  |
| polar@server | benefit.delete | server/polar/benefit/tasks.py:336 |  |
| polar@server | benefit.revoke_customer | server/polar/benefit/tasks.py:354 |  |
| polar@server | benefit.delete_grant | server/polar/benefit/tasks.py:372 |  |
| polar@server | checkout.success | server/polar/checkout/tasks.py:56 |  |
| polar@server | checkout.handle_free_success | server/polar/checkout/tasks.py:99 |  |
| polar@server | checkout.expired | server/polar/checkout/tasks.py:129 |  |
| polar@server | customer.state_changed | server/polar/customer/tasks.py:31 |  |
| polar@server | customer.resolve_first_user_event_at | server/polar/customer/tasks.py:56 |  |
| polar@server | customer.webhook | server/polar/customer/tasks.py:100 |  |
| polar@server | customer.event | server/polar/customer/tasks.py:127 |  |
| polar@server | customer_meter.update_customer | server/polar/customer_meter/tasks.py:36 |  |
| polar@server | customer_seat.revoke_seats_for_member | server/polar/customer_seat/tasks.py:31 |  |
| polar@server | customer_seat.update_product_benefits_grants | server/polar/customer_seat/tasks.py:67 |  |
| polar@server | dispute.post_dispute_greeting | server/polar/dispute/tasks.py:30 |  |
| polar@server | dispute.auto_accept | server/polar/dispute/tasks.py:72 |  |
| polar@server | dummy | server/polar/dummy/tasks.py:9 |  |
| polar@server | email.send | server/polar/email/tasks.py:30 |  |
| polar@server | event.ingested | server/polar/event/tasks.py:12 |  |
| polar@server | eventstream.publish | server/polar/eventstream/tasks.py:6 |  |
| polar@server | feedback.reply_in_plain | server/polar/feedback/tasks.py:16 |  |
| polar@server | file.guardduty_scan_result | server/polar/file/tasks.py:35 |  |
| polar@server | chargeback_stop.webhook.alert.created | server/polar/integrations/chargeback_stop/tasks.py:12 |  |
| polar@server | chargeback_stop.webhook.alert.updated | server/polar/integrations/chargeback_stop/tasks.py:26 |  |
| polar@server | polar_self.create_customer | server/polar/integrations/polar/tasks.py:43 |  |
| polar@server | polar_self.add_member | server/polar/integrations/polar/tasks.py:79 |  |
| polar@server | polar_self.update_member | server/polar/integrations/polar/tasks.py:115 |  |
| polar@server | polar_self.update_customer_slug | server/polar/integrations/polar/tasks.py:146 |  |
| polar@server | polar_self.remove_member | server/polar/integrations/polar/tasks.py:162 |  |
| polar@server | polar_self.delete_customer | server/polar/integrations/polar/tasks.py:182 |  |
| polar@server | polar_self.track_organization_review_usage | server/polar/integrations/polar/tasks.py:215 |  |
| polar@server | polar_self.webhook.benefit_grant.created | server/polar/integrations/polar/tasks.py:241 |  |
| polar@server | polar_self.webhook.benefit_grant.updated | server/polar/integrations/polar/tasks.py:256 |  |
| polar@server | polar_self.webhook.benefit_grant.revoked | server/polar/integrations/polar/tasks.py:271 |  |
| polar@server | polar_self.webhook.order.created | server/polar/integrations/polar/tasks.py:286 |  |
| polar@server | polar_self.webhook.subscription.canceled | server/polar/integrations/polar/tasks.py:308 |  |
| polar@server | polar_self.webhook.subscription.past_due | server/polar/integrations/polar/tasks.py:323 |  |
| polar@server | polar_self.webhook.subscription.revoked | server/polar/integrations/polar/tasks.py:338 |  |
| polar@server | resend.sync_user | server/polar/integrations/resend/tasks.py:10 |  |
| polar@server | resend.sync_organization_members | server/polar/integrations/resend/tasks.py:18 |  |
| polar@server | stripe.webhook.account.updated | server/polar/integrations/stripe/tasks.py:60 |  |
| polar@server | stripe.account_risk_signal | server/polar/integrations/stripe/tasks.py:75 |  |
| polar@server | stripe.webhook.payment_intent.succeeded | server/polar/integrations/stripe/tasks.py:111 |  |
| polar@server | stripe.webhook.payment_intent.payment_failed | server/polar/integrations/stripe/tasks.py:148 |  |
| polar@server | stripe.webhook.setup_intent.succeeded | server/polar/integrations/stripe/tasks.py:175 |  |
| polar@server | stripe.webhook.setup_intent.setup_failed | server/polar/integrations/stripe/tasks.py:195 |  |
| polar@server | stripe.webhook.charge.pending | server/polar/integrations/stripe/tasks.py:217 |  |
| polar@server | stripe.webhook.charge.failed | server/polar/integrations/stripe/tasks.py:241 |  |
| polar@server | stripe.webhook.charge.succeeded | server/polar/integrations/stripe/tasks.py:260 |  |
| polar@server | stripe.webhook.charge.updated | server/polar/integrations/stripe/tasks.py:287 |  |
| polar@server | stripe.webhook.refund.created | server/polar/integrations/stripe/tasks.py:304 |  |
| polar@server | stripe.webhook.refund.updated | server/polar/integrations/stripe/tasks.py:331 |  |
| polar@server | stripe.webhook.refund.failed | server/polar/integrations/stripe/tasks.py:358 |  |
| polar@server | stripe.webhook.charge.dispute.created | server/polar/integrations/stripe/tasks.py:385 |  |
| polar@server | stripe.webhook.charge.dispute.updated | server/polar/integrations/stripe/tasks.py:403 |  |
| polar@server | stripe.webhook.charge.dispute.closed | server/polar/integrations/stripe/tasks.py:421 |  |
| polar@server | stripe.webhook.payout.updated | server/polar/integrations/stripe/tasks.py:433 |  |
| polar@server | stripe.webhook.payout.paid | server/polar/integrations/stripe/tasks.py:445 |  |
| polar@server | stripe.webhook.payout.failed | server/polar/integrations/stripe/tasks.py:457 |  |
| polar@server | stripe.webhook.payment_method.detached | server/polar/integrations/stripe/tasks.py:469 |  |
| polar@server | stripe.webhook.payment_method.automatically_updated | server/polar/integrations/stripe/tasks.py:492 |  |
| polar@server | stripe.webhook.identity.verification_session.verified | server/polar/integrations/stripe/tasks.py:517 |  |
| polar@server | stripe.webhook.identity.verification_session.processing | server/polar/integrations/stripe/tasks.py:534 |  |
| polar@server | stripe.webhook.identity.verification_session.requires_input | server/polar/integrations/stripe/tasks.py:551 |  |
| polar@server | stripe.webhook.identity.verification_session.canceled | server/polar/integrations/stripe/tasks.py:568 |  |
| polar@server | tinybird.ingest | server/polar/integrations/tinybird/tasks.py:36 | tinybird |
| polar@server | license_key.sync_benefit_grant | server/polar/license_key/tasks.py:34 |  |
| polar@server | merchant_migration.precheck | server/polar/merchant_migration/tasks.py:27 |  |
| polar@server | merchant_migration.import_catalog | server/polar/merchant_migration/tasks.py:41 |  |
| polar@server | merchant_migration.verify_cards | server/polar/merchant_migration/tasks.py:55 |  |
| polar@server | merchant_migration.cutover | server/polar/merchant_migration/tasks.py:70 |  |
| polar@server | merchant_migration.notify_created | server/polar/merchant_migration/tasks.py:87 |  |
| polar@server | merchant_migration.notify_waiting_for_ops | server/polar/merchant_migration/tasks.py:106 |  |
| polar@server | meter.billing_entries | server/polar/meter/tasks.py:44 |  |
| polar@server | meter.backfill_events | server/polar/meter/tasks.py:73 |  |
| polar@server | notifications.send | server/polar/notifications/tasks/email.py:15 |  |
| polar@server | notifications.push | server/polar/notifications/tasks/push.py:73 |  |
| polar@server | observability.invariants.check | server/polar/observability/invariants/tasks.py:43 |  |
| polar@server | order.created | server/polar/order/tasks.py:111 |  |
| polar@server | order.paid | server/polar/order/tasks.py:122 |  |
| polar@server | order.wallet_order | server/polar/order/tasks.py:146 |  |
| polar@server | order.create_subscription_order | server/polar/order/tasks.py:175 |  |
| polar@server | order.create_meter_cycle_order | server/polar/order/tasks.py:236 |  |
| polar@server | order.trigger_payment | server/polar/order/tasks.py:285 |  |
| polar@server | order.balance | server/polar/order/tasks.py:356 |  |
| polar@server | order.update_product_benefits_grants | server/polar/order/tasks.py:385 |  |
| polar@server | order.confirmation_email | server/polar/order/tasks.py:401 |  |
| polar@server | order.subscription_renewal_notification | server/polar/order/tasks.py:419 |  |
| polar@server | order.admin_notification | server/polar/order/tasks.py:437 |  |
| polar@server | order.invoice | server/polar/order/tasks.py:472 | invoices_and_receipts |
| polar@server | order.process_dunning_order | server/polar/order/tasks.py:499 |  |
| polar@server | order.process_stale_payment_lock | server/polar/order/tasks.py:528 |  |
| polar@server | order.void_pending_orders_for_subscription | server/polar/order/tasks.py:572 |  |
| polar@server | organization.created | server/polar/organization/tasks.py:58 |  |
| polar@server | organization.offboard_expired_one | server/polar/organization/tasks.py:96 |  |
| polar@server | organization.offboarded | server/polar/organization/tasks.py:123 |  |
| polar@server | organization.check_threshold | server/polar/organization/tasks.py:161 |  |
| polar@server | organization.under_review | server/polar/organization/tasks.py:192 |  |
| polar@server | organization.deletion_requested | server/polar/organization/tasks.py:218 |  |
| polar@server | organization.evaluate_website_risk | server/polar/organization/tasks.py:245 |  |
| polar@server | organization.sync_payout_account_website | server/polar/organization/tasks.py:261 |  |
| polar@server | organization_access_token.record_usage | server/polar/organization_access_token/tasks.py:18 |  |
| polar@server | organization_review.run_agent | server/polar/organization_review/tasks.py:132 |  |
| polar@server | organization_review.appeal_submitted | server/polar/organization_review/tasks.py:360 |  |
| polar@server | organization_review.post_appeal_greeting | server/polar/organization_review/tasks.py:431 |  |
| polar@server | payment_method.send_expiration_reminder | server/polar/payment_method/tasks.py:45 |  |
| polar@server | payout.created | server/polar/payout/tasks.py:38 |  |
| polar@server | payout.transfer | server/polar/payout/tasks.py:49 |  |
| polar@server | payout.trigger_stripe_payout | server/polar/payout/tasks.py:77 |  |
| polar@server | payout.invoice | server/polar/payout/tasks.py:105 |  |
| polar@server | payout.release_held_payouts | server/polar/payout/tasks.py:122 |  |
| polar@server | payout.cancel_account_payouts | server/polar/payout/tasks.py:137 |  |
| polar@server | payout.cancel_held_payouts | server/polar/payout/tasks.py:154 |  |
| polar@server | payout_account.reject_stripe_account | server/polar/payout_account/tasks.py:12 |  |
| polar@server | personal_access_token.record_usage | server/polar/personal_access_token/tasks.py:18 |  |
| polar@server | receipt.render | server/polar/receipt/tasks.py:60 |  |
| polar@server | reducer.invalidate_cache | server/polar/reducer/tasks.py:27 |  |
| polar@server | reducer.seal | server/polar/reducer/tasks.py:34 |  |
| polar@server | reducer_bucket.sync | server/polar/reducer/tasks.py:70 |  |
| polar@server | refund.send_chargeback_prevention_notice | server/polar/refund/tasks.py:25 |  |
| polar@server | subscription.cycle | server/polar/subscription/tasks.py:51 |  |
| polar@server | subscription.cancel_for_organization | server/polar/subscription/tasks.py:111 |  |
| polar@server | subscription.subscription.update_product_benefits_grants | server/polar/subscription/tasks.py:136 |  |
| polar@server | subscription.enqueue_benefits_grants | server/polar/subscription/tasks.py:152 |  |
| polar@server | subscription.update_meters | server/polar/subscription/tasks.py:172 |  |
| polar@server | subscription.cancel_customer | server/polar/subscription/tasks.py:193 |  |
| polar@server | subscription.resume | server/polar/subscription/tasks.py:204 |  |
| polar@server | subscription.send_renewal_reminder | server/polar/subscription/tasks.py:263 |  |
| polar@server | subscription.send_trial_conversion_reminder | server/polar/subscription/tasks.py:326 |  |
| polar@server | subscription.bulk_update | server/polar/subscription/tasks.py:352 |  |
| polar@server | support_case.notify_organization_of_new_message | server/polar/support_case/tasks.py:70 |  |
| polar@server | support_case.merge_attachments | server/polar/support_case/tasks.py:137 |  |
| polar@server | processor_fee.create_payment_fees | server/polar/transaction/tasks.py:42 |  |
| polar@server | user.on_after_signup | server/polar/user/tasks.py:23 |  |
| polar@server | webhook_event.send | server/polar/webhook/tasks.py:67 | webhooks |
| polar@server | webhook_event.success | server/polar/webhook/tasks.py:250 |  |
| polar@server | webhook_event.failed | server/polar/webhook/tasks.py:269 |  |
| polar@server | webhook_event.publish | server/polar/webhook/tasks.py:306 |  |

### event

| what | at | runs_in |
| --- | --- | --- |
| Build and Deploy, push to main | .github/workflows/deploy.yml:4 | Github Actions |
| Server tests, push and pull request | .github/workflows/test_server.yaml:4 | Github Actions |
| Client tests, push and pull request | .github/workflows/test_client.yaml:4 | Github Actions |
| E2E tests, after Build and Deploy | .github/workflows/test_e2e.yaml:4 | Github Actions |
| SDK tests, push and pull request | .github/workflows/test_sdk.yaml:4 | Github Actions |
| Lambda tests | .github/workflows/test_lambda.yaml:4 | Github Actions |
| Dev CLI lint | .github/workflows/test_dev_cli.yaml:4 | Github Actions |
| Deployment notification tests | .github/workflows/test_deploy_notify.yml:4 | Github Actions |
| Release packages, push to main | .github/workflows/release_packages.yml:4 | Github Actions |
| Release CLI, push | .github/workflows/release_cli.yml:4 | Github Actions |
| SDK Release, push | .github/workflows/sdk-release.yml:5 | Github Actions |
| Deploy Image Resizer, push | .github/workflows/deploy_image_resizer.yml:4 | Github Actions |
| Build Infrastructure Images, push | .github/workflows/build_infra_images.yml:4 | Github Actions |
| Expo preview, pull request | .github/workflows/expo.yml:3 | Github Actions |
| Generate Translations, pull request | .github/workflows/i18n_translate.yml:4 | Github Actions |
| OpenAPI Client Regeneration Check, pull request | .github/workflows/openapi-generate-check.yml:4 | Github Actions |
| Demo config plan, pull request | .github/workflows/demo_config_plan.yaml:4 | Github Actions |
| Compress images, pull request | .github/workflows/compress_images.yaml:4 | Github Actions |
| Docs links, pull request | .github/workflows/docs_links.yaml:4 | Github Actions |
| Terraform checks, push and pull request | .github/workflows/terraform.yaml:4 | Github Actions |
| Emergency merge, issue comment | .github/workflows/emergency_merge.yml:4 | Github Actions |

### test

| module | at | runner | files | note |
| --- | --- | --- | --- | --- |
| polar@server | server/tests | pytest | 486 | count of test_*.py under server, benchmarks included |
| polar@server | server/tests/e2e | pytest |  |  |
| polar@server | server/benchmarks/test_credit.py | pytest with codspeed |  |  |
| polar@server | server/load_tests/locustfile.py | locust |  |  |
|  | server/tinybird/tests | tb test |  |  |
| image-resizer | lambda/image-resizer/tests/test_handler.py | pytest | 1 |  |
| web | clients/apps/web/src | vitest | 79 |  |
| web | clients/apps/web/e2e | vitest with playwright | 13 |  |
| @polar-sh/app | clients/apps/app/auth/refreshMiddleware.test.ts | jest | 14 | oxlint plugin rule tests included |
| mcp | clients/apps/mcp/test/boundaries.test.ts | vitest | 3 |  |
| @polar-sh/checkout | clients/packages/checkout/src/checkout.test.ts | vitest | 36 |  |
| @polar-sh/cli | clients/packages/cli/scripts/npm-manifest.test.ts | vitest on bun | 75 |  |
| @polar-sh/currency | clients/packages/currency/src/index.test.ts | vitest | 1 |  |
| @polar-sh/i18n | clients/packages/i18n/scripts/utils.test.ts | vitest | 3 |  |
| @polar-sh/orbit | clients/packages/orbit/src/utils/resolvers.test.ts | vitest | 1 |  |
| @polar-sh/polar | clients/packages/polar/lint/rules/client-boundaries.test.ts | vitest | 19 |  |
| @polar-sh/adapter-utils | clients/adapters/adapter-utils/src/entitlement/entitlement.test.ts | vitest | 3 |  |
| @polar-sh/better-auth | clients/adapters/better-auth/src/__tests__/client.test.ts | vitest | 15 |  |
| @polar-sh/nextjs | clients/adapters/nextjs/src/checkout/checkout.test.ts | vitest | 5 |  |
| @polar-sh/nuxt | clients/adapters/nuxt/test/basic.test.ts | vitest | 2 |  |
| @polar-sh/tanstack-start | clients/adapters/tanstack-start/src/checkout/checkout.test.ts | vitest | 2 |  |
| polar-sdk | sdk/python/tests | pytest | 17 |  |
| @polar-sh/sdk | sdk/typescript/src/base.test.ts | vitest | 7 |  |
| generator | sdk/generator/tests | pytest |  |  |
| polar-sdk-e2e | sdk/e2e/test_scenarios.py | pytest | 1 |  |
|  | .github/scripts/deploy-notify | node --test |  |  |

## 10. Routes and their callers

| module | method | path | from | caller | handler |
| --- | --- | --- | --- | --- | --- |
| polar | GET | /v1/users/me | web | clients/apps/web/src/hooks/auth.ts:31 | server/polar/user/endpoints.py::get_authenticated |
| polar | GET | /v1/users/me | web | clients/apps/web/src/proxy.ts:374 | server/polar/user/endpoints.py::get_authenticated |
| polar | POST | /v1/auth/start | web | clients/apps/web/src/hooks/auth.ts:76 | server/polar/auth/endpoints.py::start |
| polar | POST | /v1/auth/{slug}/start | web | clients/apps/web/src/hooks/auth.ts:83 | server/polar/auth/sso/endpoints.py::start |
| polar | POST | /v1/auth/{slug}/start | web | clients/apps/web/src/components/Auth/OrgAuth.tsx:58 | server/polar/auth/sso/endpoints.py::start |
| polar | GET | /v1/auth/status | web | clients/apps/web/src/utils/auth.ts:100 | server/polar/auth/endpoints.py::status |
| polar | POST | /v1/auth/email-otp/request | web | clients/apps/web/src/hooks/auth.ts:98 | server/polar/auth/endpoints.py::email_otp_request |
| polar | POST | /v1/auth/email-otp/verify | web | clients/apps/web/src/hooks/auth.ts:106 | server/polar/auth/endpoints.py::email_otp_verify |
| polar | POST | /v1/auth/totp/verify | web | clients/apps/web/src/hooks/auth.ts:112 | server/polar/auth/endpoints.py::totp_verify |
| polar | POST | /v1/auth/backup-codes/verify | web | clients/apps/web/src/hooks/auth.ts:118 | server/polar/auth/endpoints.py::backup_codes_verify |
| polar | GET | /v1/auth/totp | web | clients/apps/web/src/hooks/auth.ts:125 | server/polar/auth/endpoints.py::totp_status |
| polar | POST | /v1/auth/totp | web | clients/apps/web/src/hooks/auth.ts:135 | server/polar/auth/endpoints.py::totp_enroll |
| polar | POST | /v1/auth/totp/enable | web | clients/apps/web/src/hooks/auth.ts:141 | server/polar/auth/endpoints.py::totp_enable |
| polar | DELETE | /v1/auth/totp | web | clients/apps/web/src/hooks/auth.ts:150 | server/polar/auth/endpoints.py::totp_delete |
| polar | GET | /v1/auth/backup-codes | web | clients/apps/web/src/hooks/auth.ts:166 | server/polar/auth/endpoints.py::backup_codes_status |
| polar | POST | /v1/auth/backup-codes | web | clients/apps/web/src/hooks/auth.ts:176 | server/polar/auth/endpoints.py::backup_codes_enroll |
| polar | GET | /v1/auth/github/authorize | web | clients/apps/web/src/utils/auth.ts:16 | server/polar/auth/oauth2/router.py:58 |
| polar | GET | /v1/auth/google/authorize | web | clients/apps/web/src/utils/auth.ts:28 | server/polar/auth/oauth2/router.py:58 |
| polar | GET | /v1/auth/apple/authorize | web | clients/apps/web/src/utils/auth.ts:40 | server/polar/auth/oauth2/router.py:58 |
| polar | GET | /v1/agent/claim/{link_token}/preview | web | clients/apps/web/src/hooks/queries/agents.ts:10 | server/polar/agent/endpoints.py::preview_claim |
| polar | GET | /v1/agent/claim/{link_token} | web | clients/apps/web/src/hooks/queries/agents.ts:23 | server/polar/agent/endpoints.py::get_claim |
| polar | POST | /v1/agent/claim | web | clients/apps/web/src/hooks/queries/agents.ts:35 | server/polar/agent/endpoints.py::confirm_claim |
| polar | GET | /v1/checkouts/client/{client_secret}/embed-policy | web | clients/apps/web/src/proxy.ts:157 | server/polar/checkout/endpoints.py::client_embed_policy |
| polar | GET | /v1/customer-portal/customers/me/embed-policy | web | clients/apps/web/src/proxy.ts:183 | server/polar/customer_portal/endpoints/customer.py::get_embed_policy |
| polar | GET | /v1/checkouts/client/{client_secret} | web | clients/apps/web/src/app/(checkout)/checkout/[clientSecret]/page.tsx:61 | server/polar/checkout/endpoints.py::client_get |
| polar | POST | /v1/checkouts/client/{client_secret}/opened | web | clients/apps/web/src/hooks/queries/checkouts.ts:31 | server/polar/checkout/endpoints.py::client_opened |
| polar | GET | /v1/checkouts/ | web | clients/apps/web/src/hooks/queries/checkouts.ts:18 | server/polar/checkout/endpoints.py::list |
| polar | GET | /v1/checkouts/{id} | web | clients/apps/web/src/utils/checkout.ts:12 | server/polar/checkout/endpoints.py::get |
| polar | GET | /v1/checkouts/client/{client_secret} | @polar-sh/checkout | clients/packages/checkout/src/providers/CheckoutProvider.tsx:79 | server/polar/checkout/endpoints.py::client_get |
| polar | POST | /v1/checkouts/client/{client_secret}/confirm | @polar-sh/checkout | clients/packages/checkout/src/providers/CheckoutProvider.tsx:104 | server/polar/checkout/endpoints.py::client_confirm |
| polar | PATCH | /v1/checkouts/client/{client_secret} | @polar-sh/checkout | clients/packages/checkout/src/providers/CheckoutProvider.tsx:136 | server/polar/checkout/endpoints.py::client_update |
| polar | POST | /v1/checkouts/client/{client_secret}/cancel-payment | @polar-sh/checkout | clients/packages/checkout/src/providers/CheckoutProvider.tsx:163 | server/polar/checkout/endpoints.py::client_cancel_payment |
| polar | GET | /v1/checkouts/client/{client_secret}/stream | web | clients/apps/web/src/hooks/sse/index.ts:68 | server/polar/checkout/endpoints.py::client_stream |
| polar | GET | /v1/stream/user | web | clients/apps/web/src/hooks/sse/index.ts:64 | server/polar/eventstream/endpoints.py::user_stream |
| polar | GET | /v1/stream/organizations/{id} | web | clients/apps/web/src/hooks/sse/index.ts:66 | server/polar/eventstream/endpoints.py::org_stream |
| polar | GET | /v1/customer-portal/customers/stream | web | clients/apps/web/src/hooks/sse/index.ts:71 | server/polar/customer_portal/endpoints/customer.py::stream |
| polar | GET | /v1/checkout-links/ | web | clients/apps/web/src/hooks/queries/checkout_links.ts:18 | server/polar/checkout_link/endpoints.py::list |
| polar | POST | /v1/checkout-links/ | web | clients/apps/web/src/hooks/queries/checkout_links.ts:45 | server/polar/checkout_link/endpoints.py::create |
| polar | PATCH | /v1/checkout-links/{id} | web | clients/apps/web/src/hooks/queries/checkout_links.ts:66 | server/polar/checkout_link/endpoints.py::update |
| polar | DELETE | /v1/checkout-links/{id} | web | clients/apps/web/src/hooks/queries/checkout_links.ts:121 | server/polar/checkout_link/endpoints.py::delete |
| polar | GET | /v1/products/ | web | clients/apps/web/src/hooks/queries/products.ts:19 | server/polar/product/endpoints.py::list |
| polar | GET | /v1/products/{id} | web | clients/apps/web/src/hooks/queries/products.ts:106 | server/polar/product/endpoints.py::get |
| polar | POST | /v1/products/ | web | clients/apps/web/src/hooks/queries/products.ts:115 | server/polar/product/endpoints.py::create |
| polar | PATCH | /v1/products/{id} | web | clients/apps/web/src/hooks/queries/products.ts:137 | server/polar/product/endpoints.py::update |
| polar | DELETE | /v1/products/{id} | web | clients/apps/web/src/hooks/queries/products.ts:159 | server/polar/product/endpoints.py::delete |
| polar | POST | /v1/products/{id}/benefits | web | clients/apps/web/src/hooks/queries/products.ts:214 | server/polar/product/endpoints.py::update_benefits |
| polar | POST | /v1/products/name-check | web | clients/apps/web/src/hooks/useFlaggedProductName.ts:40 | server/polar/product/endpoints.py::name_check |
| polar | POST | /v1/products/{id}/flagged-name | web | clients/apps/web/src/components/Products/CreateProductPage.tsx:203 | server/polar/product/endpoints.py::report_flagged_name |
| polar | GET | /v1/benefits/ | web | clients/apps/web/src/hooks/queries/benefits.ts:58 | server/polar/benefit/endpoints.py::list |
| polar | GET | /v1/benefits/{id}/files | web | clients/apps/web/src/hooks/queries/benefits.ts:115 | server/polar/benefit/endpoints.py::files |
| polar | GET | /v1/benefits/{id} | web | clients/apps/web/src/hooks/queries/benefits.ts:131 | server/polar/benefit/endpoints.py::get |
| polar | PATCH | /v1/benefits/{id} | web | clients/apps/web/src/hooks/queries/benefits.ts:153 | server/polar/benefit/endpoints.py::update |
| polar | POST | /v1/benefits/ | web | clients/apps/web/src/hooks/queries/benefits.ts:174 | server/polar/benefit/endpoints.py::create |
| polar | DELETE | /v1/benefits/{id} | web | clients/apps/web/src/hooks/queries/benefits.ts:188 | server/polar/benefit/endpoints.py::delete |
| polar | GET | /v1/benefits/{id}/grants | web | clients/apps/web/src/hooks/queries/benefits.ts:227 | server/polar/benefit/endpoints.py::grants |
| polar | GET | /v1/benefit-grants/ | web | clients/apps/web/src/hooks/queries/benefits.ts:254 | server/polar/benefit/grant/endpoints.py::list |
| polar | GET | /v1/orders/{id} | web | clients/apps/web/src/hooks/queries/orders.ts:13 | server/polar/order/endpoints.py::get |
| polar | GET | /v1/orders/ | web | clients/apps/web/src/hooks/queries/orders.ts:30 | server/polar/order/endpoints.py::list |
| polar | GET | /v1/orders/export | web | clients/apps/web/src/components/Orders/ExportOrdersModal.tsx:81 | server/polar/order/endpoints.py::export |
| polar | GET | /v1/refunds/ | web | clients/apps/web/src/hooks/queries/refunds.ts:12 | server/polar/refund/endpoints.py::list |
| polar | POST | /v1/refunds/ | web | clients/apps/web/src/hooks/queries/refunds.ts:20 | server/polar/refund/endpoints.py::create |
| polar | GET | /v1/payments/ | web | clients/apps/web/src/hooks/queries/payments.ts:17 | server/polar/payment/endpoints.py::list |
| polar | GET | /v1/disputes/{id} | web | clients/apps/web/src/hooks/queries/disputes.ts:10 | server/polar/dispute/endpoints.py::get |
| polar | POST | /v1/disputes/{id}/accept | web | clients/apps/web/src/hooks/queries/disputes.ts:20 | server/polar/dispute/endpoints.py::accept |
| polar | GET | /v1/disputes/ | web | clients/apps/web/src/hooks/queries/disputes.ts:41 | server/polar/dispute/endpoints.py::list |
| polar | GET | /v1/subscriptions/ | web | clients/apps/web/src/hooks/queries/subscriptions.ts:19 | server/polar/subscription/endpoints.py::list |
| polar | GET | /v1/subscriptions/{id} | web | clients/apps/web/src/hooks/queries/subscriptions.ts:40 | server/polar/subscription/endpoints.py::get |
| polar | GET | /v1/subscriptions/{id}/charge-preview | web | clients/apps/web/src/hooks/queries/subscriptions.ts:54 | server/polar/subscription/endpoints.py::get_charge_preview |
| polar | GET | /v1/subscriptions/{id}/cancel-preview | web | clients/apps/web/src/hooks/queries/subscriptions.ts:86 | server/polar/subscription/endpoints.py::get_cancel_preview |
| polar | PATCH | /v1/subscriptions/{id} | web | clients/apps/web/src/hooks/queries/subscriptions.ts:97 | server/polar/subscription/endpoints.py::update |
| polar | GET | /v1/subscriptions/export | web | clients/apps/web/src/components/Subscriptions/ExportSubscriptionsModal.tsx:94 | server/polar/subscription/endpoints.py::export |
| polar | GET | /v1/customers/ | web | clients/apps/web/src/hooks/queries/customers.ts:23 | server/polar/customer/endpoints.py::list |
| polar | GET | /v1/customers/top | web | clients/apps/web/src/hooks/queries/customers.ts:62 | server/polar/customer/endpoints.py::top |
| polar | GET | /v1/customers/growth | web | clients/apps/web/src/hooks/queries/customers.ts:91 | server/polar/customer/endpoints.py::growth |
| polar | GET | /v1/customers/{id} | web | clients/apps/web/src/hooks/queries/customers.ts:110 | server/polar/customer/endpoints.py::get |
| polar | POST | /v1/customers/ | web | clients/apps/web/src/hooks/queries/customers.ts:142 | server/polar/customer/endpoints.py::create |
| polar | PATCH | /v1/customers/{id} | web | clients/apps/web/src/hooks/queries/customers.ts:153 | server/polar/customer/endpoints.py::update |
| polar | DELETE | /v1/customers/{id} | web | clients/apps/web/src/hooks/queries/customers.ts:167 | server/polar/customer/endpoints.py::delete |
| polar | POST | /v1/customer-sessions/ | web | clients/apps/web/src/components/Customer/CustomerPage/CustomerHeader.tsx:91 | server/polar/customer_session/endpoints.py::create |
| polar | POST | /v1/customer-seats | web | clients/apps/web/src/hooks/queries/seats.ts:88 | server/polar/customer_seat/endpoints.py::assign_seat |
| polar | GET | /v1/customer-seats/claim/{invitation_token} | web | clients/apps/web/src/app/(main)/[organization]/portal/claim/ClaimPage.tsx:41 | server/polar/customer_seat/endpoints.py::get_claim_info |
| polar | POST | /v1/customer-seats/claim | web | clients/apps/web/src/app/(main)/[organization]/portal/claim/ClaimPage.tsx:68 | server/polar/customer_seat/endpoints.py::claim_seat |
| polar | POST | /v1/customer-portal/customer-session/start | web | clients/apps/web/src/hooks/queries/customerPortal.ts:137 | server/polar/customer_portal/auth/endpoints.py::start |
| polar | POST | /v1/customer-portal/customer-session/email-otp/request | web | clients/apps/web/src/hooks/queries/customerPortal.ts:146 | server/polar/customer_portal/auth/endpoints.py::email_otp_request |
| polar | POST | /v1/customer-portal/customer-session/email-otp/verify | web | clients/apps/web/src/hooks/queries/customerPortal.ts:162 | server/polar/customer_portal/auth/endpoints.py::email_otp_verify |
| polar | GET | /v1/customer-portal/customer-session/introspect | web | clients/apps/web/src/hooks/queries/customerPortal.ts:199 | server/polar/customer_portal/endpoints/customer_session.py::introspect |
| polar | GET | /v1/customer-portal/customers/me | web | clients/apps/web/src/hooks/queries/customerPortal.ts:16 | server/polar/customer_portal/endpoints/customer.py::get |
| polar | PATCH | /v1/customer-portal/customers/me | web | clients/apps/web/src/hooks/queries/customerPortal.ts:23 | server/polar/customer_portal/endpoints/customer.py::update |
| polar | GET | /v1/customer-portal/customers/me/payment-methods | web | clients/apps/web/src/hooks/queries/customerPortal.ts:214 | server/polar/customer_portal/endpoints/customer.py::list_payment_methods |
| polar | POST | /v1/customer-portal/customers/me/payment-methods | web | clients/apps/web/src/app/(embed)/embed/payment-method/PaymentMethodForm.tsx:207 | server/polar/customer_portal/endpoints/customer.py::add_payment_method |
| polar | POST | /v1/customer-portal/customers/me/payment-methods/confirm | web | clients/apps/web/src/app/(embed)/embed/payment-method/PaymentMethodForm.tsx:116 | server/polar/customer_portal/endpoints/customer.py::confirm_payment_method |
| polar | DELETE | /v1/customer-portal/customers/me/payment-methods/{id} | web | clients/apps/web/src/hooks/queries/customerPortal.ts:222 | server/polar/customer_portal/endpoints/customer.py::delete_payment_method |
| polar | GET | /v1/customer-portal/customers/me/export | web | clients/apps/web/src/components/CustomerPortal/CustomerPortalSettings.tsx:70 | server/polar/customer_portal/endpoints/customer.py::export |
| polar | POST | /v1/customer-portal/customers/me/email-update/request | web | clients/apps/web/src/hooks/queries/customerPortal.ts:61 | server/polar/customer_portal/endpoints/customer_email_update.py::request_email_update |
| polar | GET | /v1/customer-portal/benefit-grants/ | web | clients/apps/web/src/hooks/queries/customerPortal.ts:251 | server/polar/customer_portal/endpoints/benefit_grant.py::list |
| polar | PATCH | /v1/customer-portal/benefit-grants/{id} | web | clients/apps/web/src/hooks/queries/customerPortal.ts:264 | server/polar/customer_portal/endpoints/benefit_grant.py::update |
| polar | GET | /v1/customer-portal/oauth-accounts/authorize | web | clients/apps/web/src/components/Benefit/BenefitGrant.tsx:157 | server/polar/customer_portal/endpoints/oauth_accounts.py::authorize |
| polar | GET | /v1/customer-portal/license-keys/{id} | web | clients/apps/web/src/hooks/queries/customerPortal.ts:283 | server/polar/customer_portal/endpoints/license_keys.py::get |
| polar | POST | /v1/customer-portal/license-keys/deactivate | web | clients/apps/web/src/hooks/queries/customerPortal.ts:323 | server/polar/customer_portal/endpoints/license_keys.py::deactivate |
| polar | GET | /v1/customer-portal/downloadables/ | web | clients/apps/web/src/hooks/queries/customerPortal.ts:348 | server/polar/customer_portal/endpoints/downloadables.py::list |
| polar | GET | /v1/customer-portal/orders/ | web | clients/apps/web/src/app/(main)/[organization]/portal/orders/page.tsx:73 | server/polar/customer_portal/endpoints/order.py::list |
| polar | GET | /v1/customer-portal/orders/{id} | web | clients/apps/web/src/app/(main)/[organization]/portal/orders/[id]/page.tsx:73 | server/polar/customer_portal/endpoints/order.py::get |
| polar | POST | /v1/customer-portal/orders/{id}/confirm-payment | web | clients/apps/web/src/hooks/queries/customerPortal.ts:659 | server/polar/customer_portal/endpoints/order.py::confirm_retry_payment |
| polar | GET | /v1/customer-portal/orders/{id}/payment-status | web | clients/apps/web/src/hooks/queries/customerPortal.ts:689 | server/polar/customer_portal/endpoints/order.py::get_payment_status |
| polar | GET | /v1/customer-portal/subscriptions/ | web | clients/apps/web/src/app/(main)/[organization]/portal/overview/page.tsx:89 | server/polar/customer_portal/endpoints/subscription.py::list |
| polar | GET | /v1/customer-portal/subscriptions/{id} | web | clients/apps/web/src/app/(main)/[organization]/portal/subscriptions/[id]/page.tsx:73 | server/polar/customer_portal/endpoints/subscription.py::get |
| polar | PATCH | /v1/customer-portal/subscriptions/{id} | web | clients/apps/web/src/hooks/queries/customerPortal.ts:446 | server/polar/customer_portal/endpoints/subscription.py::update |
| polar | POST | /v1/customer-portal/subscriptions/{id}/revoke | web | clients/apps/web/src/hooks/queries/customerPortal.ts:509 | server/polar/customer_portal/endpoints/subscription.py::revoke |
| polar | POST | /v1/customer-portal/subscriptions/{id}/change-preview | web | clients/apps/web/src/hooks/queries/customerPortal.ts:414 | server/polar/customer_portal/endpoints/subscription.py::preview_change |
| polar | GET | /v1/customer-portal/meters/ | web | clients/apps/web/src/hooks/queries/customerPortal.ts:642 | server/polar/customer_portal/endpoints/customer_meter.py::list |
| polar | POST | /v1/customer-portal/seats | web | clients/apps/web/src/hooks/queries/customerPortal.ts:724 | server/polar/customer_portal/endpoints/customer_seat.py::assign_seat |
| polar | POST | /v1/customer-portal/members | web | clients/apps/web/src/hooks/queries/customerPortal.ts:825 | server/polar/customer_portal/endpoints/member.py::add_member |
| polar | GET | /v1/customer-portal/organizations/{slug} | web | clients/apps/web/src/utils/customerPortal.ts:40 | server/polar/customer_portal/endpoints/organization.py::get |
| polar | GET | /v1/customer-portal/wallets/ | web | clients/apps/web/src/app/(main)/[organization]/portal/wallet/page.tsx:73 | server/polar/customer_portal/endpoints/wallet.py::list |
| polar | GET | /v1/organizations/ | web | clients/apps/web/src/hooks/queries/org.ts:93 | server/polar/organization/endpoints.py::list_organizations |
| polar | POST | /v1/organizations/ | web | clients/apps/web/src/hooks/queries/org.ts:101 | server/polar/organization/endpoints.py::create |
| polar | PATCH | /v1/organizations/{id} | web | clients/apps/web/src/hooks/queries/org.ts:123 | server/polar/organization/endpoints.py::update |
| polar | GET | /v1/organizations/{id} | web | clients/apps/web/src/hooks/queries/org.ts:181 | server/polar/organization/endpoints.py::get |
| polar | DELETE | /v1/organizations/{id} | web | clients/apps/web/src/hooks/queries/org.ts:481 | server/polar/organization/endpoints.py::delete |
| polar | POST | /v1/organizations/{id}/members/invite | web | clients/apps/web/src/hooks/queries/org.ts:26 | server/polar/organization/endpoints.py::invite_member |
| polar | POST | /v1/organizations/{id}/submit-review | web | clients/apps/web/src/hooks/queries/org.ts:384 | server/polar/organization/endpoints.py::submit_review |
| polar | POST | /v1/organizations/{id}/appeal | web | clients/apps/web/src/hooks/queries/org.ts:350 | server/polar/organization/endpoints.py::submit_appeal |
| polar | POST | /v1/organization-access-tokens/ | web | clients/apps/web/src/hooks/queries/org.ts:256 | server/polar/organization_access_token/endpoints.py::create |
| polar | POST | /v1/support-cases/{id}/messages | web | clients/apps/web/src/hooks/queries/org.ts:468 | server/polar/support_case/endpoints.py::reply_to_support_case |
| polar | POST | /v1/organizations/{id}/subscription | web | clients/apps/web/src/hooks/queries/billing.ts:76 | server/polar/organization/endpoints.py::start_subscription_checkout |
| polar | PATCH | /v1/organizations/{id}/subscription | web | clients/apps/web/src/hooks/queries/billing.ts:100 | server/polar/organization/endpoints.py::change_subscription_plan |
| polar | DELETE | /v1/organizations/{id}/subscription | web | clients/apps/web/src/hooks/queries/billing.ts:115 | server/polar/organization/endpoints.py::cancel_subscription_endpoint |
| polar | POST | /v1/organizations/{id}/sso-connections/ | web | clients/apps/web/src/hooks/queries/sso.ts:28 | server/polar/sso/endpoints.py::create_sso_connection |
| polar | POST | /v1/organizations/{id}/domains/{domain_id}/verify | web | clients/apps/web/src/hooks/queries/organizationDomains.ts:44 | server/polar/organization_domain/endpoints.py::verify_organization_domain |
| polar | GET | /v1/payouts/estimate | web | clients/apps/web/src/components/Payouts/WithdrawModal.tsx:93 | server/polar/payout/endpoints.py::get_estimate |
| polar | POST | /v1/payouts/ | web | clients/apps/web/src/components/Payouts/WithdrawModal.tsx:130 | server/polar/payout/endpoints.py::create |
| polar | GET | /v1/payouts/ | web | clients/apps/web/src/hooks/queries/payouts.ts:17 | server/polar/payout/endpoints.py::list |
| polar | GET | /v1/payouts/{id}/invoice | web | clients/apps/web/src/components/Payouts/useInvoiceDownload.ts:57 | server/polar/payout/endpoints.py::invoice |
| polar | POST | /v1/payouts/{id}/invoice | web | clients/apps/web/src/components/Payouts/useInvoiceDownload.ts:108 | server/polar/payout/endpoints.py::generate_invoice |
| polar | POST | /v1/payout-accounts/ | web | clients/apps/web/src/components/Accounts/AccountCreateModal.tsx:85 | server/polar/payout_account/endpoints.py::create |
| polar | POST | /v1/payout-accounts/{id}/onboarding-link | web | clients/apps/web/src/components/Finance/Steps/PayoutAccountStep.tsx:57 | server/polar/payout_account/endpoints.py::onboarding_link |
| polar | POST | /v1/payout-accounts/{id}/sync | web | clients/apps/web/src/hooks/queries/payout_accounts.ts:31 | server/polar/payout_account/endpoints.py::sync |
| polar | GET | /v1/transactions/search | web | clients/apps/web/src/hooks/queries/transactions.ts:20 | server/polar/transaction/endpoints.py::search_transactions |
| polar | GET | /v1/taxes/summary | web | clients/apps/web/src/hooks/queries/taxes.ts:35 | server/polar/tax/endpoints.py::get_summary |
| polar | GET | /v1/webhooks/endpoints | web | clients/apps/web/src/hooks/queries/webhooks.ts:34 | server/polar/webhook/endpoints.py::list_webhook_endpoints |
| polar | POST | /v1/webhooks/endpoints | web | clients/apps/web/src/hooks/queries/webhooks.ts:83 | server/polar/webhook/endpoints.py::create_webhook_endpoint |
| polar | PATCH | /v1/webhooks/endpoints/{id} | web | clients/apps/web/src/hooks/queries/webhooks.ts:102 | server/polar/webhook/endpoints.py::update_webhook_endpoint |
| polar | PATCH | /v1/webhooks/endpoints/{id}/secret | web | clients/apps/web/src/hooks/queries/webhooks.ts:128 | server/polar/webhook/endpoints.py::reset_webhook_endpoint_secret |
| polar | DELETE | /v1/webhooks/endpoints/{id} | web | clients/apps/web/src/hooks/queries/webhooks.ts:154 | server/polar/webhook/endpoints.py::delete_webhook_endpoint |
| polar | GET | /v1/webhooks/deliveries | web | clients/apps/web/src/hooks/queries/webhooks.ts:16 | server/polar/webhook/endpoints.py::list_webhook_deliveries |
| polar | POST | /v1/webhooks/events/{id}/redeliver | web | clients/apps/web/src/hooks/queries/webhooks.ts:50 | server/polar/webhook/endpoints.py::redeliver_webhook_event |
| polar | POST | /v1/meters/ | web | clients/apps/web/src/hooks/queries/meters.ts:186 | server/polar/meter/endpoints.py::create |
| polar | GET | /v1/meters/{id}/quantities | web | clients/apps/web/src/hooks/queries/meters.ts:111 | server/polar/meter/endpoints.py::quantities |
| polar | POST | /v1/customer-meters/credits | web | clients/apps/web/src/hooks/queries/customerMeters.ts:30 | server/polar/customer_meter/endpoints.py::credits |
| polar | GET | /v1/events/ | web | clients/apps/web/src/hooks/queries/events.ts:22 | server/polar/event/endpoints.py::list |
| polar | GET | /v1/events/statistics/timeseries | web | clients/apps/web/src/hooks/queries/events.ts:158 | server/polar/event/endpoints.py::list_statistics_timeseries |
| polar | GET | /v1/metrics/ | web | clients/apps/web/src/hooks/queries/metrics.ts:102 | server/polar/metrics/endpoints.py::get |
| polar | POST | /v1/metrics/dashboards | web | clients/apps/web/src/hooks/queries/metrics.ts:49 | server/polar/metrics/endpoints.py::create_dashboard |
| polar | POST | /v1/files/ | web | clients/apps/web/src/components/FileUpload/Upload.ts:100 | server/polar/file/endpoints.py::create |
| polar | POST | /v1/files/{id}/uploaded | web | clients/apps/web/src/components/FileUpload/Upload.ts:233 | server/polar/file/endpoints.py::uploaded |
| polar | GET | /v1/files/{id}/download | web | clients/apps/web/src/hooks/queries/files.ts:56 | server/polar/file/endpoints.py::download |
| polar | POST | /v1/merchant-migrations/ | web | clients/apps/web/src/hooks/queries/merchantMigrations.ts:48 | server/polar/merchant_migration/endpoints.py::create |
| polar | POST | /v1/merchant-migrations/{id}/import | web | clients/apps/web/src/hooks/queries/merchantMigrations.ts:112 | server/polar/merchant_migration/endpoints.py::import_catalog |
| polar | POST | /v1/merchant-migrations/{id}/cutover | web | clients/apps/web/src/hooks/queries/merchantMigrations.ts:282 | server/polar/merchant_migration/endpoints.py::start_cutover |
| polar | GET | /v1/notifications | web | clients/apps/web/src/hooks/queries/index.ts:38 | server/polar/notifications/endpoints.py::get |
| polar | POST | /v1/feedbacks/ | web | clients/apps/web/src/components/Feedback/useSubmitFeedback.ts:8 | server/polar/feedback/endpoints.py::submit |
| polar | GET | /v1/search | web | clients/apps/web/src/components/Search/OmniSearch.tsx:122 | server/polar/search/endpoints.py::search |
| polar | POST | /v1/integrations/slack/credentials | web | clients/apps/web/src/hooks/queries/slack.ts:57 | server/polar/integrations/slack/endpoints.py::post_credentials |
| polar | GET | /v1/integrations/discord/guild/lookup | web | clients/apps/web/src/hooks/queries/discord.ts:17 | server/polar/integrations/discord/endpoints.py::discord_guild_lookup |
| polar | DELETE | /v1/users/me | web | clients/apps/web/src/hooks/queries/user.ts:61 | server/polar/user/endpoints.py::delete_authenticated_user |
| polar | POST | /v1/users/me/identity-verification | web | clients/apps/web/src/hooks/queries/user.ts:41 | server/polar/user/endpoints.py::create_identity_verification |
| web | POST | /onboarding/validate-description | web | clients/apps/web/src/hooks/useAupValidation.ts:47 | clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts::POST |
| web | POST | /feedback/question/validate | web | clients/apps/web/src/components/Feedback/FeedbackForm.tsx:62 | clients/apps/web/src/app/(main)/feedback/question/validate/route.ts::POST |
| web | POST | /api/design-partner | web | clients/apps/web/src/components/Landing/design-partner/DesignPartnerForm.tsx:157 | clients/apps/web/src/app/api/design-partner/route.ts::POST |
| web | POST | /api/startup-program | web | clients/apps/web/src/components/Landing/startup-program/StartupProgramForm.tsx:142 | clients/apps/web/src/app/api/startup-program/route.ts::POST |
| web | POST | /dashboard/[organization]/products/new/ai/chat | web | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/AIProductChat.tsx:28 | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts::POST |
| polar | GET | /v1/oauth2/authorize | web | clients/apps/web/src/app/(main)/oauth2/authorize/page.tsx:19 | server/polar/oauth2/endpoints/oauth2.py::authorize |
| polar | POST | /v1/oauth2/consent | web | clients/apps/web/src/app/(main)/oauth2/authorize/AuthorizePage.tsx:43 | server/polar/oauth2/endpoints/oauth2.py::consent |
| polar | GET | /v1/oauth2/userinfo | @polar-sh/app | clients/apps/app/providers/UserProvider.tsx:28 | server/polar/oauth2/endpoints/oauth2.py::userinfo_get |
| polar | POST | /v1/oauth2/token | @polar-sh/app | clients/apps/app/hooks/oauth.ts:61 | server/polar/oauth2/endpoints/oauth2.py::token |
| polar | DELETE | /v1/users/me | @polar-sh/app | clients/apps/app/hooks/polar/users.ts:15 | server/polar/user/endpoints.py::delete_authenticated_user |
| polar | POST | /v1/checkout-links/ | @polar-sh/app | clients/apps/app/hooks/polar/checkout_links.ts:62 | server/polar/checkout_link/endpoints.py::create |
| polar | GET | /v1/customers/ | @polar-sh/app | clients/apps/app/hooks/polar/customers.ts:35 | server/polar/customer/endpoints.py::list |
| polar | GET | /v1/payouts/estimate | @polar-sh/app | clients/apps/app/hooks/polar/finance.ts:81 | server/polar/payout/endpoints.py::get_estimate |
| polar | POST | /v1/payouts/ | @polar-sh/app | clients/apps/app/hooks/polar/finance.ts:160 | server/polar/payout/endpoints.py::create |
| polar | GET | /v1/metrics/ | @polar-sh/app | clients/apps/app/hooks/polar/metrics.ts:38 | server/polar/metrics/endpoints.py::get |
| polar | POST | /v1/notifications/recipients | @polar-sh/app | clients/apps/app/hooks/polar/notifications.ts:14 | server/polar/notifications/endpoints.py::create |
| polar | GET | /v1/notifications | @polar-sh/app | clients/apps/app/hooks/polar/notifications.ts:106 | server/polar/notifications/endpoints.py::get |
| polar | GET | /v1/orders/ | @polar-sh/app | clients/apps/app/hooks/polar/orders.ts:34 | server/polar/order/endpoints.py::list |
| polar | POST | /v1/organizations/ | @polar-sh/app | clients/apps/app/hooks/polar/organizations.ts:46 | server/polar/organization/endpoints.py::create |
| polar | GET | /v1/products/ | @polar-sh/app | clients/apps/app/hooks/polar/products.ts:34 | server/polar/product/endpoints.py::list |
| polar | PATCH | /v1/subscriptions/{id} | @polar-sh/app | clients/apps/app/hooks/polar/subscriptions.ts:53 | server/polar/subscription/endpoints.py::update |
| polar | POST | /v1/oauth2/token | @polar-sh/cli | clients/packages/cli/src/services/oauth.ts:132 | server/polar/oauth2/endpoints/oauth2.py::token |
| polar | GET | /v1/cli/listen/{id} | @polar-sh/cli | clients/packages/cli/src/services/listen.ts:107 | server/polar/cli/endpoints.py::listen |
| polar | POST | /v1/cli/trigger/{id} | @polar-sh/cli | clients/packages/cli/src/services/trigger.ts:165 | server/polar/cli/endpoints.py::trigger |
| polar | POST | /v1/config/plan | @polar-sh/cli | clients/packages/cli/src/services/billing-config/plan.ts:33 | server/polar/declarative_config/endpoints.py::plan |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | stripe | connected accounts: create, change, read, delete, reject, links | server/polar/integrations/stripe/service.py:91 |
|  |  | stripe | transfer to a connected account, and its reversal at line 202 | server/polar/integrations/stripe/service.py:186 |
|  |  | stripe | list of balance transactions | server/polar/integrations/stripe/service.py:226 |
|  |  | stripe | refund | server/polar/integrations/stripe/service.py:247 |
|  |  | stripe | dispute, read and closed | server/polar/integrations/stripe/service.py:283 |
|  |  | stripe | payout from a connected account | server/polar/integrations/stripe/service.py:330 |
|  |  | stripe | payment intent | server/polar/integrations/stripe/service.py:355 |
|  |  | stripe | setup intent | server/polar/integrations/stripe/service.py:397 |
|  |  | stripe | customer, created and changed | server/polar/integrations/stripe/service.py:423 |
|  |  | stripe | tax calculation | server/polar/integrations/stripe/service.py:478 |
|  |  | stripe | identity verification session | server/polar/integrations/stripe/service.py:566 |
|  |  | stripe | client of the account and website risk signals | server/polar/integrations/stripe/service.py:62 |
|  |  | stripe | the merchant's own account, read during a migration | server/polar/merchant_migration/adapters/stripe.py:185 |
|  |  | stripe | Stripe.js in the checkout form | clients/packages/checkout/src/components/CheckoutForm.tsx:871 |
|  |  | stripe | Stripe.js in the payment method form | clients/apps/web/src/app/(embed)/embed/payment-method/PaymentMethodForm.tsx:96 |
| POST | /tax/calculations | Numeral | tax of a checkout or an order | server/polar/tax/calculation/numeral.py:251 |
| POST |  | Numeral | record of a tax transaction | server/polar/tax/calculation/numeral.py:339 |
| POST |  | Numeral | reversal of a tax transaction | server/polar/tax/calculation/numeral.py:418 |
| POST | /emails | resend | e-mail | server/polar/email/sender.py:145 |
| POST |  | resend | contacts and segment of the active users | server/polar/integrations/resend/client.py:65 |
| POST | /siteverify | cloudflare.turnstile | check of the widget's token | server/polar/auth/turnstile.py:13 |
| PUT |  | discord | member added to a server | server/polar/integrations/discord/client.py:58 |
| GET |  | discord | server of a benefit | server/polar/integrations/discord/client.py:37 |
|  |  | github | collaborator added to a repository | server/polar/benefit/strategies/github_repository/service.py:144 |
|  |  | github | installations and repositories of the user | server/polar/integrations/github_repository_benefit/service.py:200 |
|  |  | github | public keys of the secret scanning alerts | server/polar/integrations/github/service/secret_scanning.py:166 |
| POST | oauth.v2.access | slack | token of a workspace | server/polar/integrations/slack/client.py:39 |
|  |  | slack | shared channel created, members invited | server/polar/benefit/strategies/slack_shared_channel/service.py:582 |
|  |  | slack | weekly report | server/polar/observability/slo_report/tasks.py:67 |
|  |  | plain | customers, tenants and threads | server/polar/integrations/plain/service.py:1829 |
| POST |  | linear | issue from a template | server/polar/integrations/linear/client.py:46 |
| POST | /v0/events | tinybird | events appended | server/polar/integrations/tinybird/client.py:275 |
|  |  | tinybird | endpoint metrics_events | server/polar/metrics/queries_tinybird.py:34 |
|  |  | tinybird | endpoint metrics_costs | server/polar/metrics/queries_tinybird.py:40 |
|  |  | tinybird | endpoint metrics_cancellations | server/polar/metrics/queries_tinybird.py:46 |
|  |  | tinybird | endpoint metrics_revenue | server/polar/metrics/queries_tinybird.py:52 |
|  |  | tinybird | queries over the ClickHouse protocol | server/polar/integrations/tinybird/client.py:148 |
|  |  | Pydantic AI Gateway | review report | server/polar/organization_review/analyzer.py:761 |
|  |  | firecrawl | pages of a website | server/polar/organization_review/collectors/firecrawl_client.py:61 |
| GET |  | website of the organization | pages read directly | server/polar/organization_review/collectors/website.py:403 |
| GET |  | google.drive | policy document | server/polar/organization_review/policy.py:72 |
| POST |  | Merchant server | signed webhook | server/polar/webhook/tasks.py:168 |
|  |  | Expo Push Service | push | server/polar/notifications/tasks/push.py:34 |
|  |  | aws.s3 | upload, download, presigned addresses | server/polar/integrations/aws/s3/client.py:19 |
|  |  | aws.sqs | jobs of the allow-listed actors | server/polar/worker/_sqs.py:330 |
|  |  | Amazon EventBridge Scheduler | delayed retry | server/polar/worker/_sqs.py:254 |
|  |  | aws.kms | signature of a token | server/polar/kit/signer.py:71 |
|  |  | aws.kms | encryption of stored secrets | server/polar/kit/encryption.py:109 |
|  |  | aws.secretsmanager | hash secrets | server/polar/kit/hash_secrets.py:100 |
| POST |  | grafana | metrics | server/polar/observability/remote_write.py:148 |
|  |  | grafana | queries of the weekly report | server/polar/observability/slo_report/client.py:50 |
|  |  | sentry | errors | server/polar/sentry.py:155 |
|  |  | Logfire | traces and logs | server/polar/logfire.py:208 |
|  |  | posthog | events and feature flags | server/polar/posthog.py:59 |
|  |  | DNS | TXT record of a domain to verify | server/polar/organization_domain/service.py:62 |
|  |  | Polar API | Polar's own customers, subscriptions, orders and events | server/polar/integrations/polar/client.py:157 |
|  |  | aws.s3 | original image, and the resized one written at line 185 | lambda/image-resizer/handler.py:167 |
|  |  | Pydantic AI Gateway | verdict on a description | clients/apps/web/src/app/(main)/onboarding/validate-description/route.ts:84 |
|  |  | Pydantic AI Gateway | product assistant | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:359 |
|  |  | Gram | MCP tools of the product assistant | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:291 |
| POST |  | mintlify | search and pages of the documentation | clients/apps/web/src/app/(main)/feedback/question/mintlify.ts:32 |
|  |  | Pydantic AI Gateway | answer to a question | clients/apps/web/src/app/(main)/feedback/question/route.ts:214 |
|  |  | Attio | company, person, list entry | clients/apps/web/src/utils/attio.ts:34 |
|  |  | posthog | browser analytics, sent through /ingest | clients/apps/web/src/app/providers.tsx:23 |
| PUT |  | aws.s3 | file parts, to presigned addresses | clients/apps/web/src/components/FileUpload/Upload.ts:181 |
| GET |  | aws.s3 | public image copied to another product | clients/apps/web/src/components/Products/duplicateMedia.ts:30 |
|  |  | sentry | errors of the mobile app | clients/apps/app/app/_layout.tsx:19 |
|  |  | Expo Push Service | push token of the device | clients/apps/app/providers/NotificationsProvider.tsx:58 |
| POST |  | mintlify | search of the documentation | clients/apps/mcp/src/docs.ts:40 |
|  |  | posthog | tool calls | clients/apps/mcp/src/analytics.ts:6 |
| POST |  | posthog | CLI telemetry | clients/packages/cli/src/services/telemetry.ts:311 |
| GET |  | github | releases of the CLI, for updates | clients/packages/cli/src/services/github-releases.ts:37 |
|  |  | Pydantic AI Gateway | translations | clients/packages/i18n/scripts/translate.ts:49 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | queues |
| --- | --- | --- | --- | --- | --- | --- |
| postgres/users | postgres table | server/polar/models/user.py:181 | entità | server/polar/user/service.py | server/polar/user/repository.py |  |
| postgres/user_sessions | postgres table | server/polar/models/user_session.py:25 | entità | server/polar/auth/service.py:146 | server/polar/auth/service.py:117 |  |
| postgres/oauth2_tokens | postgres table | server/polar/models/oauth2_token.py:18 | entità | server/polar/oauth2/authorization_server.py:435 | server/polar/oauth2/tasks.py |  |
| postgres/organizations | postgres table | server/polar/models/organization.py:543 | entità | server/polar/organization/service.py:515, server/polar/organization_review/tasks.py:312 | server/polar/organization/repository.py |  |
| postgres/organization_access_tokens | postgres table | server/polar/models/organization_access_token.py:14 | entità | server/polar/organization_access_token/service.py | server/polar/organization_access_token/repository.py |  |
| postgres/organization_agent_reviews | postgres table | server/polar/models/organization_agent_review.py:20 | entità | server/polar/organization_review/repository.py:71 | server/polar/organization_review/repository.py |  |
| postgres/products | postgres table | server/polar/models/product.py:97 | entità | server/polar/product/service.py:353 | server/polar/product/repository.py |  |
| postgres/benefits | postgres table | server/polar/models/benefit.py:102 | entità | server/polar/benefit/service.py | server/polar/benefit/repository.py |  |
| postgres/benefit_grants | postgres table | server/polar/models/benefit_grant.py:95 | entità | server/polar/benefit/grant/service.py:215, server/polar/customer_portal/endpoints/oauth_accounts.py:315 | server/polar/benefit/grant/service.py:57 |  |
| postgres/license_keys | postgres table | server/polar/models/license_key.py:51 | entità | server/polar/license_key/service.py:187 | server/polar/license_key/repository.py |  |
| postgres/customers | postgres table | server/polar/models/customer.py:122 | entità | server/polar/customer/service.py:402 | server/polar/customer/repository.py |  |
| postgres/member_sessions | postgres table | server/polar/models/member_session.py:26 | entità | server/polar/member_session/service.py:25 | server/polar/member_session/service.py |  |
| postgres/checkouts | postgres table | server/polar/models/checkout.py:113 | entità | server/polar/checkout/service.py:741, server/polar/checkout/service.py:1057 | server/polar/checkout/repository.py |  |
| postgres/checkout_links | postgres table | server/polar/models/checkout_link.py:25 | entità | server/polar/checkout_link/service.py | server/polar/checkout_link/repository.py |  |
| postgres/subscriptions | postgres table | server/polar/models/subscription.py:119 | entità | server/polar/subscription/service.py:889, server/polar/subscription/service.py:1180 | server/polar/subscription/repository.py, server/polar/subscription/scheduler.py:77 |  |
| postgres/orders | postgres table | server/polar/models/order.py:109 | entità | server/polar/order/service.py:881, server/polar/order/service.py:1574 | server/polar/order/repository.py |  |
| postgres/payments | postgres table | server/polar/models/payment.py:100 | entità | server/polar/payment/service.py:111 | server/polar/payment/repository.py |  |
| postgres/refunds | postgres table | server/polar/models/refund.py:132 | entità | server/polar/refund/service.py:323 | server/polar/refund/repository.py |  |
| postgres/disputes | postgres table | server/polar/models/dispute.py:97 | entità | server/polar/dispute/service.py:432 | server/polar/dispute/repository.py |  |
| postgres/transactions | postgres table | server/polar/models/transaction.py:207 | entità | server/polar/payout/service.py:466, server/polar/transaction/service | server/polar/transaction/repository.py |  |
| postgres/payouts | postgres table | server/polar/models/payout.py:50 | entità | server/polar/payout/service.py:449 | server/polar/payout/repository.py |  |
| postgres/payout_accounts | postgres table | server/polar/models/payout_account.py:28 | entità | server/polar/payout_account/service.py:402 | server/polar/payout_account/repository.py |  |
| postgres/events | postgres table | server/polar/models/event.py:114 | entità | server/polar/event/repository.py:119, server/polar/event/repository.py:219 | server/polar/event/repository.py |  |
| postgres/staged_events | postgres table | server/polar/models/staged_event.py:20 | entità | server/polar/event/repository.py:149 | server/polar/event/repository.py:202 |  |
| postgres/customer_meters | postgres table | server/polar/models/customer_meter.py:27 | entità | server/polar/customer_meter/service.py:233 | server/polar/customer_meter/repository.py |  |
| postgres/billing_entry | postgres table | server/polar/models/billing_entry.py:40 | entità | server/polar/meter/service.py:669, server/polar/subscription/service.py:1461 | server/polar/billing_entry/service.py |  |
| postgres/webhook_events | postgres table | server/polar/models/webhook_event.py:29 | entità | server/polar/webhook/service.py | server/polar/webhook/tasks.py:84 |  |
| postgres/external_events | postgres table | server/polar/models/external_event.py:29 | entità | server/polar/external_event/repository.py:56 | server/polar/external_event/service.py:65 |  |
| postgres/files | postgres table | server/polar/models/file.py:38 | entità | server/polar/file/service.py:132 | server/polar/file/repository.py |  |
| postgres/email_logs | postgres table | server/polar/models/email_log.py:19 | entità | server/polar/email/tasks.py, server/polar/integrations/resend/endpoints.py:101 | server/polar/email/repository.py |  |
| postgres/notifications | postgres table | server/polar/models/notification.py:16 | entità | server/polar/notifications/service.py:67 | server/polar/notifications/service.py:42 |  |
| postgres/feedbacks | postgres table | server/polar/models/feedback.py:28 | entità | server/polar/feedback/service.py:46 | server/polar/feedback/repository.py |  |
| postgres/support_cases | postgres table | server/polar/models/support_case.py:115 | entità | server/polar/support_case/service.py:48 | server/polar/support_case/service.py |  |
| postgres/merchant_migrations | postgres table | server/polar/models/merchant_migration.py:68 | entità | server/polar/merchant_migration/service.py:550 | server/polar/merchant_migration/repository.py |  |
| postgres/processor_transactions | postgres table | server/polar/models/processor_transaction.py:25 | entità | server/polar/processor_transaction/service.py:20 | server/polar/processor_transaction/repository.py |  |
| redis/job queues | dramatiq queues | server/polar/worker/_queues.py | coda | server/polar/worker/_enqueue.py:228 | server/polar/worker/run.py | high_priority, medium_priority, low_priority, webhooks, tinybird, invoices_and_receipts |
| redis/live update channels | redis publish and subscribe | server/polar/eventstream/service.py:21 | coda | server/polar/eventstream/service.py:51 | server/polar/eventstream/endpoints.py:41 |  |
| redis/customer state cache | redis key | server/polar/customer/service.py:1031 | database | server/polar/customer/service.py:1054 | server/polar/customer/service.py:1031 |  |
| redis/metrics cache | redis key | server/polar/metrics/cache.py:76 | database | server/polar/metrics/cache.py:91 | server/polar/metrics/cache.py:76 |  |
| redis/reducers cache | redis key | server/polar/reducer/cache.py:41 | database | server/polar/reducer/cache.py:41 | server/polar/reducer/cache.py:51 |  |
| redis/cli listener | redis key with a time limit | server/polar/cli/listener.py:14 | database | server/polar/cli/listener.py:14 | server/polar/cli/listener.py |  |
| redis/rate limits | redis counters | server/polar/rate_limit.py | database | server/polar/rate_limit.py | server/polar/rate_limit.py |  |
| sqs/polar-tasks | SQS queue with a dead letter queue | terraform/modules/aws_task_worker/main.tf:17 | coda | server/polar/worker/_sqs.py:330 | server/polar/worker/aws_lambda.py::handler |  |
| tinybird/events | Tinybird data source with materialized views | server/tinybird/datasources | database | server/polar/integrations/tinybird/service.py:362 | server/polar/metrics/queries_tinybird.py:34, server/polar/event/tinybird_repository.py |  |
| s3/files | S3 bucket | server/polar/config.py:461 | database | server/polar/file/service.py:121 | server/polar/file/service.py |  |
| s3/public files | S3 bucket | server/polar/config.py:462 | database | server/polar/file/service.py:121, lambda/image-resizer/handler.py:185 | lambda/image-resizer/handler.py:167 |  |
| s3/customer invoices | S3 bucket | server/polar/config.py:524 | database | server/polar/invoice/service.py:72 | server/polar/invoice/service.py:79 |  |
| s3/customer receipts | S3 bucket | server/polar/config.py:525 | database | server/polar/receipt/service.py:84 | server/polar/receipt/service.py |  |
| s3/payout invoices | S3 bucket | server/polar/config.py:526 | database | server/polar/invoice/service.py:201 | server/polar/invoice/service.py |  |
| browser/onboarding | sessionStorage | clients/apps/web/src/components/Onboarding/OnboardingContext.tsx:51 | database | clients/apps/web/src/components/Onboarding/OnboardingContext.tsx:61 | clients/apps/web/src/components/Onboarding/OnboardingContext.tsx:51 |  |
| browser/cookie_consent | localStorage | clients/apps/web/src/components/Privacy/CookieConsent.tsx:18 | database | clients/apps/web/src/components/Privacy/CookieConsent.tsx:52 | clients/apps/web/src/components/Privacy/CookieConsent.tsx:22 |  |
| phone/organizationId | AsyncStorage | clients/apps/app/providers/OrganizationProvider.tsx:45 | database | clients/apps/app/providers/OrganizationProvider.tsx:104 | clients/apps/app/providers/OrganizationProvider.tsx:45 |  |
| phone/secure storage | SecureStore | clients/apps/app/hooks/storage.ts:6 | filesystem | clients/apps/app/hooks/storage.ts:48 | clients/apps/app/hooks/storage.ts:26 |  |
| keyring/cli session | operating system keyring | clients/packages/cli/src/services/credentials.ts:10 | filesystem | clients/packages/cli/src/services/credentials.ts:60 | clients/packages/cli/src/services/credentials.ts |  |
| disk/ip geolocation database | file | server/polar/config.py:217 | filesystem | server/docker/download_ipinfo.sh:7 | server/polar/checkout/ip_geolocation.py:48 |  |
| postgres/oauth2_clients | postgres table | server/polar/models/oauth2_client.py:27 | entità |  |  |  |
| postgres/catalogs | postgres table | server/polar/models/catalog.py:31 | entità |  |  |  |
| postgres/discounts | postgres table | server/polar/models/discount.py:57 | entità |  |  |  |
| postgres/payment_methods | postgres table | server/polar/models/payment_method.py:23 | entità |  |  |  |
| postgres/meters | postgres table | server/polar/models/meter.py:32 | entità |  |  |  |
| postgres/webhook_endpoints | postgres table | server/polar/models/webhook_endpoint.py:79 | entità |  |  |  |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| settings class with the prefix polar_, read from the environment or from .env, .env.test or .env.testing | server/polar/config.py:84, server/polar/config.py:673 | POLAR_* | server/polar/config.py:84 |
|  | server/.env.template:1, dev/docker/docker-compose.dev.yml:16 | POLAR_ENV | server/polar/config.py:85 |
|  | server/.env.template:16, dev/docker/docker-compose.dev.yml:25 | POLAR_POSTGRES_HOST | server/polar/config.py:223 |
|  | server/.env.template:26, dev/docker/docker-compose.dev.yml:34 | POLAR_REDIS_HOST | server/polar/config.py:250 |
|  | dev/docker/docker-compose.dev.yml:52 | POLAR_BASE_URL | server/polar/config.py:152 |
|  | server/.env.template:9, dev/docker/docker-compose.dev.yml:53 | POLAR_FRONTEND_BASE_URL | server/polar/config.py:167 |
|  | server/.env.template:7, terraform/production/render.tf:84 | POLAR_CORS_ORIGINS | server/polar/config.py:141, server/polar/app.py |
|  | server/Dockerfile:112 | POLAR_EMAIL_RENDERER_BINARY_PATH | server/polar/config.py:258 |
|  | terraform/production/render.tf:72 | POLAR_BACKOFFICE_HOST | server/polar/config.py:154, server/polar/app.py |
|  | server/polar/config.py:162 | POLAR_CHECKOUT_LINK_HOST | server/polar/app.py |
|  | server/polar/config.py:449 | POLAR_WORKER_SQS_ENABLED | server/polar/worker/_enqueue.py |
|  | dev/docker/docker-compose.dev.yml:61 | POLAR_TINYBIRD_API_URL | server/polar/config.py:368 |
|  | clients/apps/web/.env.template:1, dev/docker/docker-compose.dev.yml:144, vercel.toml:110, clients/turbo.json:13 | NEXT_PUBLIC_API_URL | clients/apps/web/src/utils/client/index.ts:43 |
|  | dev/docker/docker-compose.dev.yml:151, vercel.toml:19, clients/turbo.json:7 | POLAR_API_URL | clients/apps/web/src/utils/client/index.ts:80, clients/apps/web/src/utils/api/index.ts:7 |
|  | clients/apps/app/.env.template:1, clients/turbo.json:8 | EXPO_PUBLIC_POLAR_SERVER_URL | clients/apps/app/auth/oauthConfig.ts:24 |
|  | clients/apps/mcp/cloudflare.config.ts | POLAR_SERVERS | clients/apps/mcp/src/index.ts:43 |
| shared versions of the workspace | clients/pnpm-workspace.yaml:46 | pnpm catalog | clients/pnpm-workspace.yaml:46 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | env | runner | scope | needs | before | note | in_daodan | interactive | targets | surface | whole_system | ports | port | port_in | also_in | from_docs | configured_in | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | polar@server |  |  | server | uv, run, pytest, --splits, 2, --group, ${{ matrix.shard }}, --splitting-algorithm, least_duration, -n, auto, --dist=loadgroup, --no-cov, --durations=0, --store-durations | ci | dichiarato | .github/workflows/test_server.yaml:521 | uv run pytest --splits 2 | Runs one of two shards of the server tests. | yes | `{"POLAR_ENV": "testing"}` | pytest | integration | `{"services": [{"name": "postgres:15.1-bullseye", "at": ".github/workflows/test_server.yaml:401"}, {"name": "redis:7.4-alpine", "at": ".github/workflows/test_server.yaml:416"}, {"name": "tinybirdco/tinybird-local", "at": ".github/workflows/test_server.yaml:426"}], "env": [{"name": "POLAR_ENV", "at": ".github/workflows/test_server.yaml:395"}, {"name": "POLAR_EMAIL_RENDERER_BINARY_PATH", "at": ".github/workflows/test_server.yaml:396"}, {"name": "POLAR_TEST_DATABASE_TEMPLATE", "at": ".github/workflows/test_server.yaml:397"}], "commands": [{"name": "uv run task db_migrate", "at": ".github/workflows/test_server.yaml:506"}], "files": [{"name": "server/emails/bin/react-email-pkg", "at": ".github/workflows/test_server.yaml:466"}], "tools": [{"name": "uv", "at": ".github/workflows/test_server.yaml:469"}, {"name": "fonts-noto-cjk", "at": ".github/workflows/test_server.yaml:487"}, {"name": "Tinybird CLI", "at": ".github/workflows/test_server.yaml:495"}]}` | `[{"root": "server/emails", "argv": ["pnpm", "install", "--frozen-lockfile", "&&", "pnpm", "build"], "declared_in": ".github/workflows/test_server.yaml:466"}, {"root": "server", "argv": ["uv", "sync", "--dev", "--frozen"], "declared_in": ".github/workflows/test_server.yaml:492"}, {"root": "server", "argv": ["uv", "run", "task", "db_migrate"], "declared_in": ".github/workflows/test_server.yaml:506"}, {"root": "server", "argv": ["uv", "run", "alembic", "check"], "declared_in": ".github/workflows/test_server.yaml:510"}]` | The step that prepares the Tinybird workspace (line 499) is also before it; its lines are not copied because some handle a token. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | polar@server |  |  | server | python, -m, pytest, --cov, polar/, --cov-report=term-missing | project | dichiarato | server/pyproject.toml:114 | python -m pytest --cov polar/ | Runs all the server tests with coverage (uv run task test). |  | `{"POLAR_ENV": "testing"}` | pytest | integration | `{"services": [{"name": "db", "at": "server/docker-compose.yml:12"}, {"name": "redis", "at": "server/docker-compose.yml:2"}, {"name": "tinybird", "at": "server/docker-compose.yml:110"}], "files": [{"name": "server/.env.testing", "at": "server/polar/config.py:76"}, {"name": "server/emails/bin/react-email-pkg", "at": "server/polar/config.py:258"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | polar@server |  |  | server | python, -m, pytest, -n, auto, -p, no:sugar, --no-cov | project | dichiarato | server/pyproject.toml:115 | -n auto -p no:sugar | Runs all the server tests in parallel (uv run task test_fast). |  | `{"POLAR_ENV": "testing"}` | pytest | integration |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | polar@server |  |  | server | locust, -f, load_tests/locustfile.py, --host=http://127.0.0.1:8000 | project | dichiarato | server/pyproject.toml:116 | locust -f load_tests/locustfile.py | Starts the load tests with their page. |  |  | locust | integration | `{"commands": [{"name": "uv run task api", "at": "server/pyproject.toml:111"}, {"name": "uv run task loadtest_setup", "at": "server/pyproject.toml:132"}]}` |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | polar@server |  |  | server | uv, run, --no-sync, pytest, benchmarks, -m, benchmark, --codspeed, -p, no:randomly | ci | dichiarato | .github/workflows/benchmark.yaml:318 | uv run --no-sync pytest benchmarks | Runs the server benchmarks. |  |  | pytest | integration | `{"services": [{"name": "redis:7.4-alpine", "at": ".github/workflows/benchmark.yaml:287"}]}` | `[{"root": "server", "argv": ["uv", "sync", "--frozen"], "declared_in": ".github/workflows/benchmark.yaml:307"}, {"root": "server", "argv": ["touch", "/tmp/email-renderer"], "declared_in": ".github/workflows/benchmark.yaml:311"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | image-resizer |  |  | lambda/image-resizer | uv, run, task, test | ci | dichiarato | .github/workflows/test_lambda.yaml:102 | uv run task test | Runs the tests of the image resizer. |  |  | pytest | unit |  | `[{"root": "lambda/image-resizer", "argv": ["uv", "sync", "--frozen"], "declared_in": ".github/workflows/test_lambda.yaml:98"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | image-resizer |  |  | lambda/image-resizer | python, -m, pytest, tests/, -v | project | dichiarato | lambda/image-resizer/pyproject.toml:24 | python -m pytest tests/ -v | Runs the tests of the image resizer. |  |  | pytest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | polar@clients |  |  | clients | turbo, run, test | project | dichiarato | clients/package.json:11 | turbo run test | Runs the tests of every package of the workspace. |  |  | vitest | unit |  |  | unit polar is here the root of the pnpm workspace | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | polar@clients |  |  | clients | pnpm, turbo, run, test, --filter=./adapters/* | ci | dichiarato | .github/workflows/test_client.yaml:128 | pnpm turbo run test | Runs the tests of the adapters. |  |  | vitest | unit |  | `[{"root": "clients", "argv": ["pnpm", "install"], "declared_in": ".github/actions/setup-clients/action.yml:21"}]` |  | not measured |  | @polar-sh/adapter-utils, @polar-sh/better-auth, @polar-sh/nextjs, @polar-sh/nuxt, @polar-sh/tanstack-start |  |  |  |  |  |  |  |  |  |
| tests | web |  |  | clients | pnpm, --filter, web, test | ci | dichiarato | .github/workflows/test_client.yaml:92 | pnpm --filter web test | Runs the tests of the web app. |  |  | vitest | unit |  | `[{"root": "clients", "argv": ["pnpm", "install"], "declared_in": ".github/actions/setup-clients/action.yml:21"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | web |  |  | clients/apps/web | vitest, run, --project, uncompiled, --coverage, &&, vitest, run, --project, compiled | project | dichiarato | clients/apps/web/package.json:14 | vitest run --project uncompiled | Runs the tests of the web app, without and with the React compiler. | yes |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | web | Checkout page |  | clients | pnpm, --filter, web, test:e2e | ci | dichiarato | .github/workflows/test_e2e.yaml:56 | pnpm --filter web test:e2e | Drives the checkout of the sandbox in a browser. |  |  | vitest | ui | `{"env": [{"name": "E2E_API_URL", "at": ".github/workflows/test_e2e.yaml:24"}, {"name": "E2E_ORG_TOKEN", "at": ".github/workflows/test_e2e.yaml:27"}]}` | `[{"root": "clients", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/test_e2e.yaml:48"}, {"root": "clients", "argv": ["pnpm", "--filter", "web", "exec", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/test_e2e.yaml:52"}]` | vitest starts the tests, playwright drives the browser | not measured |  |  | web |  |  |  |  |  |  |  |  |
| tests | web | Checkout page |  | clients/apps/web | vitest, run, --config, vitest.e2e.config.ts | project | dichiarato | clients/apps/web/package.json:15 | vitest run --config vitest.e2e.config.ts | Drives the checkout of a running Polar in a browser. |  |  | vitest | ui | `{"env": [{"name": "E2E_API_URL", "at": "clients/apps/web/e2e/utils/constants.ts:2"}, {"name": "E2E_ORG_TOKEN", "at": "clients/apps/web/e2e/utils/constants.ts:5"}]}` |  |  | not measured |  |  | web |  |  |  |  |  |  |  |  |
| tests | web | Checkout page |  | clients/apps/web | vitest, run, --config, vitest.e2e.config.ts | project | dichiarato | clients/apps/web/package.json:16 | E2E_HEADED=1 | Drives the checkout in a visible browser. |  | `{"E2E_HEADED": "1"}` | vitest | ui |  |  |  | not measured |  |  | web |  |  |  |  |  |  |  |  |
| tests | @polar-sh/app |  |  | clients | pnpm, --filter, @polar-sh/app, test | ci | dichiarato | .github/workflows/test_client.yaml:113 | pnpm --filter @polar-sh/app test | Runs the tests of the mobile app. |  |  | jest | unit |  | `[{"root": "clients", "argv": ["pnpm", "install"], "declared_in": ".github/actions/setup-clients/action.yml:21"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/app |  |  | clients/apps/app | pnpm, test:oxlint-plugins, &&, jest | project | dichiarato | clients/apps/app/package.json:11 | pnpm test:oxlint-plugins && jest | Runs the lint rule tests and jest. | yes |  | jest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/app |  |  | clients/apps/app | for, file, in, oxlint-plugins/*.rule-test.cjs;, do, node, "$file";, done | project | dichiarato | clients/apps/app/package.json:12 | oxlint-plugins/*.rule-test.cjs | Runs the tests of the lint rules. | yes |  | node | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | mcp |  |  | clients | pnpm, --filter, mcp, test | ci | dichiarato | .github/workflows/test_client.yaml:125 | pnpm --filter mcp test | Runs the tests of the MCP server. |  |  | vitest | unit |  | `[{"root": "clients", "argv": ["pnpm", "install"], "declared_in": ".github/actions/setup-clients/action.yml:21"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | mcp |  |  | clients/apps/mcp | pnpm, generate, &&, vitest, run | project | dichiarato | clients/apps/mcp/package.json:12 | pnpm generate && vitest run | Runs the tests of the MCP server. | yes |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/checkout |  |  | clients | pnpm, --filter, @polar-sh/checkout, test | ci | dichiarato | .github/workflows/test_client.yaml:119 | pnpm --filter @polar-sh/checkout test | Runs the tests of the checkout package. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/checkout |  |  | clients/packages/checkout | vitest, run, --project, uncompiled, --coverage, &&, vitest, run, --project, compiled | project | dichiarato | clients/packages/checkout/package.json:15 | vitest run --project uncompiled | Runs the tests of the checkout package. | yes |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/cli |  |  | clients | pnpm, --filter, @polar-sh/cli, test | ci | dichiarato | .github/workflows/test_client.yaml:135 | pnpm --filter @polar-sh/cli test | Runs the tests of the CLI. |  |  | vitest | unit | `{"tools": [{"name": "bun", "at": ".github/workflows/test_client.yaml:130"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/cli |  |  | . | pnpm, --dir, clients, --filter, @polar-sh/cli, test | ci | dichiarato | .github/workflows/release_cli.yml:71 | pnpm --dir clients --filter @polar-sh/cli test | Runs the tests of the CLI before a release. |  |  | vitest | unit |  | `[{"root": ".", "argv": ["pnpm", "--dir", "clients", "install", "--filter", "@polar-sh/cli...", "--frozen-lockfile", "--ignore-scripts"], "declared_in": ".github/workflows/release_cli.yml:65"}, {"root": ".", "argv": ["pnpm", "--dir", "clients", "--filter", "@polar-sh/polar", "build"], "declared_in": ".github/workflows/release_cli.yml:66"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/cli |  |  | clients/packages/cli | bun, --bun, vitest, run, --coverage | project | dichiarato | clients/packages/cli/package.json:18 | bun --bun vitest run --coverage | Runs the tests of the CLI on bun. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/currency |  |  | clients | pnpm, --filter, @polar-sh/currency, test | ci | dichiarato | .github/workflows/test_client.yaml:116 | pnpm --filter @polar-sh/currency test | Runs the tests of the currency package. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/currency |  |  | clients/packages/currency | vitest, run | project | dichiarato | clients/packages/currency/package.json:21 | vitest run | Runs the tests of the currency package. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/i18n |  |  | clients/packages/i18n | vitest, run | project | dichiarato | clients/packages/i18n/package.json:19 | vitest run | Runs the tests of the translations package. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/orbit |  |  | clients | pnpm, --filter, @polar-sh/orbit, test | ci | dichiarato | .github/workflows/test_client.yaml:122 | pnpm --filter @polar-sh/orbit test | Runs the tests of the design system. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/orbit |  |  | clients/packages/orbit | vitest, run | project | dichiarato | clients/packages/orbit/package.json:42 | vitest run | Runs the tests of the design system. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/polar |  |  | clients/packages/polar | vitest, run | project | dichiarato | clients/packages/polar/package.json:39 | vitest run | Runs the tests of the runtime library. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/adapter-utils |  |  | clients/adapters/adapter-utils | vitest, run | project | dichiarato | clients/adapters/adapter-utils/package.json:31 | vitest run | Runs the tests of the adapter utilities. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/better-auth |  |  | clients/adapters/better-auth | vitest, run | project | dichiarato | clients/adapters/better-auth/package.json:40 | vitest run | Runs the tests of the Better Auth adapter. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/nextjs |  |  | clients/adapters/nextjs | vitest, run | project | dichiarato | clients/adapters/nextjs/package.json:31 | vitest run | Runs the tests of the Next.js adapter. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/nuxt |  |  | clients/adapters/nuxt | vitest, run | project | dichiarato | clients/adapters/nuxt/package.json:43 | vitest run | Runs the tests of the Nuxt adapter. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/tanstack-start |  |  | clients/adapters/tanstack-start | vitest, run | project | dichiarato | clients/adapters/tanstack-start/package.json:31 | vitest run | Runs the tests of the TanStack Start adapter. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | polar-sdk |  |  | sdk/python | uv, run, pytest | project | dichiarato | sdk/python/justfile:17 | uv run pytest | Runs the tests of the Python SDK. |  |  | pytest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/sdk |  |  | sdk/typescript | vitest, run | project | dichiarato | sdk/typescript/package.json:218 | vitest run | Runs the tests of the TypeScript SDK. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/sdk |  |  | sdk/typescript | pnpm, run, test | project | dichiarato | sdk/typescript/justfile:18 | pnpm run test | Runs the tests of the TypeScript SDK (just test). |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | @polar-sh/sdk |  |  | sdk/typescript | vitest, bench, --run | project | dichiarato | sdk/typescript/package.json:219 | vitest bench --run | Runs the benchmarks of the TypeScript SDK. |  |  | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | generator |  |  | sdk/generator | just, test | ci | dichiarato | .github/workflows/test_sdk.yaml:97 | just test | Runs the tests of the generator. |  |  | pytest | unit | `{"tools": [{"name": "just", "at": ".github/workflows/test_sdk.yaml:79"}, {"name": "uv", "at": ".github/workflows/test_sdk.yaml:60"}]}` | `[{"root": "sdk/generator", "argv": ["uv", "sync", "--frozen"], "declared_in": ".github/workflows/test_sdk.yaml:89"}, {"root": "sdk/generator", "argv": ["just", "lint-check"], "declared_in": ".github/workflows/test_sdk.yaml:93"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | generator |  |  | sdk/generator | uv, run, pytest, tests/ | project | dichiarato | sdk/generator/justfile:17 | uv run pytest tests/ | Runs the tests of the generator. |  |  | pytest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | polar-sdk-e2e |  |  | sdk/e2e | just, test | ci | dichiarato | .github/workflows/test_sdk.yaml:119 | just test | Runs the scenarios against both SDKs. |  |  | pytest | integration | `{"services": [{"name": "redis:7.4-alpine", "at": ".github/workflows/test_sdk.yaml:48"}], "env": [{"name": "E2E_REDIS_URL", "at": ".github/workflows/test_sdk.yaml:45"}], "tools": [{"name": "redis-server", "at": ".github/workflows/test_sdk.yaml:102"}, {"name": "just", "at": ".github/workflows/test_sdk.yaml:79"}]}` | `[{"root": "sdk/generator", "argv": ["just", "generate-all"], "declared_in": ".github/workflows/test_sdk.yaml:104"}, {"root": "sdk/e2e", "argv": ["just", "ci"], "declared_in": ".github/workflows/test_sdk.yaml:109"}]` |  | not measured |  | polar-sdk, @polar-sh/sdk |  |  |  |  |  |  |  |  |  |
| tests | polar-sdk-e2e |  |  | sdk/e2e | uv, run, pytest, -n, auto, {{args}} | project | dichiarato | sdk/e2e/justfile:13 | uv run pytest -n auto | Runs the scenarios against both SDKs, after building the TypeScript one. |  |  | pytest | integration | `{"commands": [{"name": "pnpm run build:sdk", "at": "sdk/e2e/justfile:10"}]}` |  |  | not measured |  | polar-sdk, @polar-sh/sdk |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | node, --test, .github/scripts/deploy-notify/*.test.mjs | ci | dichiarato | .github/workflows/test_deploy_notify.yml:28 | node --test | Runs the tests of the deployment notifications. | yes |  | node --test | unit |  |  | the scripts are in no module; whole_system only because unit is null | not measured |  |  |  | yes |  |  |  |  |  |  |  |
| starts |  |  |  | . | dev, docker, up | project | dichiarato | dev/docker/docker-compose.dev.yml:7 | dev docker up | Starts the shared services and one stack of api, worker and web in containers. |  |  |  |  | `{"files": [{"name": "server/.env", "at": "dev/docker/docker-compose.dev.yml:13"}], "tools": [{"name": "Docker", "at": "dev/cli/up_steps/01_check_prerequisites.py:188"}, {"name": "dev alias", "at": "dev/cli/install"}]}` |  | the words are a comment of the compose file; the command is written in dev/cli/commands/docker.py | not measured |  |  |  | yes | `[{"service": "api", "port": 8000, "port_in": "dev/docker/docker-compose.dev.yml:98"}, {"service": "web", "port": 3000, "port_in": "dev/docker/docker-compose.dev.yml:168"}]` |  |  |  |  |  |  |
| starts |  |  |  | . | dev, start | project | dichiarato | dev/cli/commands/start.py:59 | def start | Starts api, worker, web and the Stripe listener in a tmux session. |  |  |  |  | `{"commands": [{"name": "dev up", "at": "dev/cli/cli.py:163"}], "tools": [{"name": "tmux", "at": "dev/cli/commands/start.py:67"}]}` |  |  | not measured | yes |  |  | yes |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uvicorn, polar.app:app, --reload, --workers, 1, --host, 127.0.0.1, --port, 8000 | project | dichiarato | server/pyproject.toml:111 | uvicorn polar.app:app --reload | Starts the API with reload (uv run task api). |  | `{"AUTHLIB_INSECURE_TRANSPORT": "true"}` |  |  | `{"services": [{"name": "db", "at": "server/docker-compose.yml:12"}, {"name": "redis", "at": "server/docker-compose.yml:2"}, {"name": "minio", "at": "server/docker-compose.yml:42"}, {"name": "tinybird", "at": "server/docker-compose.yml:110"}], "commands": [{"name": "uv run task db_migrate", "at": "server/pyproject.toml:123"}, {"name": "uv run task emails", "at": "server/pyproject.toml:109"}], "files": [{"name": "server/emails/bin/react-email-pkg", "at": "server/polar/config.py:258"}]}` |  |  | not measured |  |  |  |  |  | 8000 | server/pyproject.toml:111 |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, task, api | project | dichiarato | solo.yml:15 | uv run task api | Starts the API from the Solo process list. |  |  |  |  |  |  |  | not measured |  |  |  |  |  | 8000 | server/pyproject.toml:111 |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, uvicorn, polar.app:app, --reload, --workers, 1, --host, 127.0.0.1, --port, str(target_port) | project | dichiarato | dev/cli/commands/api.py:42 | "uv", "run", "uvicorn" | Starts the API from the dev CLI (dev api), on the first free port. |  |  |  |  |  |  |  | not measured |  |  |  |  |  | 8000 | server/pyproject.toml:111 |  |  |  |  |
| starts | polar@server |  | dev/docker/scripts/startup.sh | server | uv, run, uvicorn, polar.app:app, --reload, --reload-dir, polar, --host, 0.0.0.0, --port, 8000, --workers, 1 | project | dichiarato | dev/docker/scripts/startup.sh:235 | exec uv run uvicorn polar.app:app | Starts the API in the development container. |  |  |  |  |  |  |  | not measured |  |  |  |  |  | 8000 | dev/docker/scripts/startup.sh:239 |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, uvicorn, polar.app:app, --host, 0.0.0.0, --port, 10000, --limit-max-requests, 50000, --limit-max-requests-jitter, 10000, --timeout-graceful-shutdown, 30 | project | dichiarato | server/Dockerfile:116 | "uvicorn", "polar.app:app" | Starts the API in the production image. |  |  |  |  |  |  |  | not measured |  |  |  |  |  | 10000 | server/Dockerfile:117 |  |  |  |  |
| starts | polar@server |  |  | server | dramatiq, -p, 1, -t, 1, --watch, polar, -f, polar.worker.scheduler:start, polar.worker.run | project | dichiarato | server/pyproject.toml:112 | dramatiq -p 1 -t 1 --watch polar | Starts the worker and the scheduler with reload (uv run task worker). |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, task, worker | project | dichiarato | solo.yml:23 | uv run task worker | Starts the worker from the Solo process list. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, dramatiq, -p, 1, -t, 1, --queues, high_priority, medium_priority, low_priority, tinybird, invoices_and_receipts, --watch, polar, -f, polar.worker.scheduler:start, polar.worker.run | project | dichiarato | dev/cli/commands/worker.py:21 | "uv", "run", "dramatiq" | Starts the worker from the dev CLI (dev worker). |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  | dev/docker/scripts/startup.sh | server | uv, run, dramatiq, -p, 1, -t, 1, --queues, high_priority, medium_priority, low_priority, --watch, polar, -f, polar.worker.scheduler:start, polar.worker.run | project | dichiarato | dev/docker/scripts/startup.sh:244 | exec uv run dramatiq | Starts the worker in the development container. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | python, -m, polar.event.mover | project | dichiarato | server/pyproject.toml:113 | python -m polar.event.mover | Starts the mover of the staged events (uv run task mover). |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, python, -m, polar.worker.scheduler | project | dichiarato | terraform/production/render.tf:107 | uv run python -m polar.worker.scheduler | Starts the scheduler as a Render service. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, dramatiq, polar.worker.run, -p, 2, -t, 8, --queues, low_priority | project | dichiarato | terraform/production/render.tf:113 | --queues low_priority | Starts the low priority worker as a Render service. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, dramatiq, polar.worker.run, -p, 2, -t, 4, --queues, medium_priority | project | dichiarato | terraform/production/render.tf:118 | --queues medium_priority | Starts the medium priority worker as a Render service. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, dramatiq, polar.worker.run, -p, 2, -t, 4, --queues, high_priority | project | dichiarato | terraform/production/render.tf:123 | --queues high_priority | Starts the high priority worker as a Render service. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, dramatiq, polar.worker.run, -p, 1, -t, 16, --queues, webhooks | project | dichiarato | terraform/production/render.tf:128 | --queues webhooks | Starts the webhook worker as a Render service. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, dramatiq, polar.worker.run_without_db, -p, 4, -t, 32, --queues, tinybird | project | dichiarato | terraform/production/render.tf:134 | --queues tinybird | Starts the analytics worker as a Render service. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | uv, run, dramatiq, polar.worker.run, -p, 1, -t, 3, --queues, invoices_and_receipts | project | dichiarato | terraform/production/render.tf:139 | --queues invoices_and_receipts | Starts the documents worker as a Render service. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server |  |  | server | /var/runtime/polar-bootstrap, polar.worker.aws_lambda.handler | project | dichiarato | server/Dockerfile:188 | polar.worker.aws_lambda.handler | Starts the Lambda worker in its image; the entry point is on the line before. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar@server | Backoffice |  | server | uv, run, task, api | project | dichiarato | solo.yml:15 | uv run task api | The API serves the backoffice under /backoffice. |  |  |  |  | `{"commands": [{"name": "uv run task backoffice", "at": "server/pyproject.toml:110"}]}` |  |  | not measured |  |  | web |  |  | 8000 | server/pyproject.toml:111 |  |  |  |  |
| starts |  |  |  | clients | turbo, watch, dev | project | dichiarato | clients/package.json:6 | turbo watch dev | Starts the dev command of every package of the workspace. |  |  |  |  |  |  | unit polar is here the root of the pnpm workspace | not measured |  |  |  | yes |  |  |  |  |  |  |  |
| starts |  |  |  | clients | turbo, run, dev, --filter=web | project | dichiarato | clients/package.json:7 | turbo run dev --filter=web | Starts the web app from the root of the workspace. |  |  |  |  |  |  |  | not measured |  | web |  | yes |  | 3000 | dev/docker/docker-compose.dev.yml:168 |  |  |  |  |
| starts |  |  |  | clients | pnpm, dev | project | dichiarato | solo.yml:31 | pnpm dev | Starts the clients from the Solo process list. |  |  |  |  |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |
| starts | web | Web app |  | clients/apps/web | pnpm, copy-aup, &&, next, dev, --turbopack | project | dichiarato | clients/apps/web/package.json:8 | next dev --turbopack | Starts the web app with reload. | yes |  |  |  | `{"env": [{"name": "NEXT_PUBLIC_API_URL", "at": "clients/apps/web/.env.template:1"}], "commands": [{"name": "turbo run build --filter='./packages/*'", "at": "clients/package.json:18"}, {"name": "uv run task api", "at": "server/pyproject.toml:111"}]}` |  |  | not measured |  |  | web |  |  | 3000 | dev/docker/docker-compose.dev.yml:168 |  |  |  |  |
| starts | web | Web app |  | clients/apps/web | pnpm, dev, --port, str(target_port) | project | dichiarato | dev/cli/commands/web.py:43 | "pnpm", "dev", "--port" | Starts the web app from the dev CLI (dev web), on the first free port. |  |  |  |  |  |  |  | not measured |  |  | web |  |  | 3000 | dev/docker/docker-compose.dev.yml:168 |  |  |  |  |
| starts | web | Web app | dev/docker/scripts/startup-web.sh | clients/apps/web | pnpm, next, dev, --port, 3000, --hostname, 0.0.0.0 | project | dichiarato | dev/docker/scripts/startup-web.sh:57 | pnpm next dev --port 3000 | Starts the web app in the development container. |  |  |  |  |  |  |  | not measured |  |  | web |  |  | 3000 | dev/docker/scripts/startup-web.sh:57 |  |  |  |  |
| starts | web | Web app |  | clients/apps/web | next, start | project | dichiarato | clients/apps/web/package.json:10 | next start | Starts the built web app. |  |  |  |  | `{"commands": [{"name": "next build --turbopack", "at": "clients/apps/web/package.json:9"}]}` |  |  | not measured |  |  | web |  |  | 3000 | dev/docker/docker-compose.dev.yml:168 |  |  |  |  |
| starts | @polar-sh/app | Mobile app |  | clients/apps/app | expo, start | project | dichiarato | clients/apps/app/package.json:6 | expo start | Starts the bundler of the mobile app. |  |  |  |  |  |  |  | not measured | yes |  | android |  |  |  |  |  |  |  |  |
| starts | @polar-sh/app | Mobile app |  | clients/apps/app | expo, run:android | project | dichiarato | clients/apps/app/package.json:8 | expo run:android | Builds and starts the app on Android. |  |  |  |  |  |  |  | not measured |  |  | android |  |  |  |  |  |  |  |  |
| starts | @polar-sh/app |  |  | clients/apps/app | expo, run:ios | project | dichiarato | clients/apps/app/package.json:9 | expo run:ios | Builds and starts the app on iOS. |  |  |  |  |  |  |  | not measured |  |  | ios |  |  |  |  |  |  |  |  |
| starts | @polar-sh/app | Mobile app |  | clients/apps/app | expo, start, --web | project | dichiarato | clients/apps/app/package.json:10 | expo start --web | Starts the app in a browser. |  |  |  |  |  |  |  | not measured |  |  | web |  |  |  |  |  |  |  |  |
| starts | mcp |  |  | clients/apps/mcp | pnpm, generate, &&, cf, dev | project | dichiarato | clients/apps/mcp/package.json:9 | pnpm generate && cf dev | Starts the MCP server locally. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  | 8788 | clients/apps/mcp/vite.config.ts:6 |  |  |  |  |
| starts | orbit-playground | Design system site |  | clients/apps/orbit | next, dev, --turbopack, -p, 3333 | project | dichiarato | clients/apps/orbit/package.json:6 | next dev --turbopack -p 3333 | Starts the design system site with reload. |  |  |  |  |  |  |  | not measured |  |  | web |  |  | 3333 | clients/apps/orbit/package.json:6 |  |  |  |  |
| starts | orbit-playground | Design system site |  | clients/apps/orbit | next, start, -p, 3333 | project | dichiarato | clients/apps/orbit/package.json:8 | next start -p 3333 | Starts the built design system site. |  |  |  |  |  |  |  | not measured |  |  | web |  |  | 3333 | clients/apps/orbit/package.json:8 |  |  |  |  |
| starts | demo-app | Demo app |  | clients/apps/demo-app | next, dev, -p, 3001 | project | dichiarato | clients/apps/demo-app/package.json:5 | next dev -p 3001 | Starts the demo app with reload. |  |  |  |  | `{"env": [{"name": "POLAR_ACCESS_TOKEN", "at": "clients/apps/demo-app/polar.ts:5"}]}` |  |  | not measured |  |  | web |  |  | 3001 | clients/apps/demo-app/package.json:5 |  |  |  |  |
| starts | react-email-pkg |  |  | server/emails | email, dev, --dir, src/emails | project | dichiarato | server/emails/package.json:9 | email dev --dir src/emails | Starts the preview of the e-mail templates. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | polar-docs | Documentation site |  | docs | mintlify, dev | project | dichiarato | docs/package.json:9 | mintlify dev | Starts the preview of the documentation. |  |  |  |  |  |  |  | not measured |  |  | web |  |  |  |  |  |  |  |  |
| starts | polar-handbook | Handbook |  | handbook | mintlify, dev | project | dichiarato | handbook/package.json:9 | mintlify dev | Starts the preview of the handbook. |  |  |  |  |  |  |  | not measured |  |  | web |  |  |  |  |  |  |  |  |
| starts | example |  |  | clients/adapters/better-auth/example | next, dev | project | dichiarato | clients/adapters/better-auth/example/package.json:6 | next dev | Starts the Better Auth example. |  |  |  |  | `{"env": [{"name": "BETTER_AUTH_SECRET", "at": "clients/adapters/better-auth/example/.env.template:1"}, {"name": "POLAR_ACCESS_TOKEN", "at": "clients/adapters/better-auth/example/.env.template:3"}]}` |  |  | not measured |  |  | web |  |  |  |  |  |  |  |  |
| starts | example |  |  | clients/adapters/better-auth/example | next, start | project | dichiarato | clients/adapters/better-auth/example/package.json:8 | next start | Starts the built Better Auth example. |  |  |  |  |  |  |  | not measured |  |  | web |  |  |  |  |  |  |  |  |
| starts | polar-nuxt-playground |  |  | clients/adapters/nuxt/playground | nuxi, dev | project | dichiarato | clients/adapters/nuxt/playground/package.json:6 | nuxi dev | Starts the Nuxt playground. |  |  |  |  |  |  |  | not measured |  |  | web |  |  |  |  |  |  |  |  |
| starts | @polar-sh/nuxt |  |  | clients/adapters/nuxt | nuxi, dev, playground | project | dichiarato | clients/adapters/nuxt/package.json:38 | nuxi dev playground | Starts the Nuxt playground from the adapter. |  |  |  |  | `{"commands": [{"name": "pnpm dev:prepare", "at": "clients/adapters/nuxt/package.json:40"}]}` |  |  | not measured |  | polar-nuxt-playground | web |  |  |  |  |  |  |  |  |
| starts | @polar-sh/box-codemod |  |  | clients/scripts/box-codemod | tsx, src/cli.ts | project | dichiarato | clients/scripts/box-codemod/package.json:10 | tsx src/cli.ts | Runs the codemod. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | clients | pnpm, --filter, @polar-sh/box-codemod, box-codemod | project | dichiarato | clients/package.json:16 | pnpm --filter @polar-sh/box-codemod box-codemod | Runs the codemod from the root of the workspace. |  |  |  |  |  |  |  | not measured |  | @polar-sh/box-codemod |  | yes |  |  |  |  |  |  |  |
| starts | dev/cli |  |  | . | uv, run, -s, "$CLI_SCRIPT", "$@" | project | dichiarato | dev/cli/dev:25 | uv run -s "$CLI_SCRIPT" | Runs the development CLI. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | @polar-sh/cli | CLI |  | clients/apps/demo-app | bun, ../../packages/cli/src/cli.ts, config, plan, --pr-comment | ci | dichiarato | .github/workflows/demo_config_plan.yaml:58 | bun ../../packages/cli/src/cli.ts | Runs the CLI from its source, here to plan the configuration of the demo app. |  |  |  |  | `{"env": [{"name": "POLAR_ACCESS_TOKEN", "at": ".github/workflows/demo_config_plan.yaml:56"}], "tools": [{"name": "bun", "at": ".github/workflows/demo_config_plan.yaml:44"}]}` | `[{"root": "clients", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/demo_config_plan.yaml:49"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | infra/tailscale |  |  | infra/tailscale | ./run-tailscale.sh | project | dichiarato | infra/tailscale/Dockerfile:41 | ./run-tailscale.sh | Starts the subnet router in its image. |  |  |  |  | `{"env": [{"name": "TAILSCALE_AUTHKEY", "at": "infra/tailscale/render.yaml:7"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | polar@server |  |  | . | cd, emails, &&, pnpm, i, --frozen-lockfile, &&, pnpm, run, build | project | dichiarato | server/pyproject.toml:109 | cd emails && pnpm i | Builds the e-mail renderer (uv run task emails). | yes |  |  |  |  |  | it runs from server | not measured |  | react-email-pkg |  |  |  |  |  |  |  |  |  |
| builds | polar@server |  |  | server | pnpm, -C, polar/backoffice, install, --frozen-lockfile, &&, pnpm, -C, polar/backoffice, build | project | dichiarato | server/pyproject.toml:110 | pnpm -C polar/backoffice install | Builds the styles and scripts of the backoffice (uv run task backoffice). | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | polar@server |  |  | server | uv, run, task, emails, &&, uv, run, task, backoffice, &&, uv, run, task, db_migrate | project | dichiarato | vercel.toml:26 | uv run task emails && uv run task backoffice | Builds the API as a Vercel service. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | react-email-pkg |  |  | server/emails | pnpm, run, clean, &&, tsdown, &&, pkg, package.json | project | dichiarato | server/emails/package.json:12 | tsdown && pkg package.json | Compiles the e-mail renderer to one program. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | react-email-pkg |  |  | server/emails | pnpm, install, --frozen-lockfile, &&, pnpm, build | ci | dichiarato | .github/workflows/test_server.yaml:466 | pnpm install --frozen-lockfile && pnpm build | Installs and builds the e-mail renderer. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | react-email-pkg |  |  | server/emails | pnpm, run, build | project | dichiarato | server/Dockerfile:34 | pnpm run build | Builds the e-mail renderer in the image. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | backoffice |  |  | server/polar/backoffice | npm, run, build:css, &&, npm, run, build:js | project | dichiarato | server/polar/backoffice/package.json:9 | npm run build:css && npm run build:js | Builds the styles and scripts. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | backoffice |  |  | server/polar/backoffice | pnpm, run, build | project | dichiarato | server/Dockerfile:43 | pnpm run build | Builds the styles and scripts in the image. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | image-resizer |  |  | lambda/image-resizer | uv, pip, install | ci | dichiarato | .github/workflows/deploy_image_resizer.yml:39 | uv pip install | Installs the dependencies into the package that is deployed; the options are on the following lines. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | polar@clients |  |  | clients | turbo, run, build | project | dichiarato | clients/package.json:5 | turbo run build | Builds every package of the workspace. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | polar@clients |  |  | clients | pnpm, build | ci | dichiarato | .github/workflows/test_client.yaml:159 | pnpm build | Builds every package of the workspace. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/expo.yml:50 |  |  |  |
| builds | web |  |  | clients/apps/web | next, build, --turbopack | project | dichiarato | clients/apps/web/package.json:9 | next build --turbopack | Builds the web app. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | web |  |  | clients/apps/web | cd, ../.., &&, turbo, run, build, --filter=web | project | dichiarato | clients/apps/web/vercel.json:3 | turbo run build --filter=web | Builds the web app on Vercel. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | vercel.toml:12 |  |  |  |
| builds | @polar-sh/app |  |  | clients/apps/app | pnpm, dlx, eas-cli, build, --platform, all, --profile, production | project | dichiarato | clients/apps/app/package.json:15 | --profile production | Builds the mobile app for the stores on EAS. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/app |  |  | clients/apps/app | pnpm, dlx, eas-cli, build, --platform, all, --profile, development | project | dichiarato | clients/apps/app/package.json:16 | --profile development | Builds the development client on EAS. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/app |  |  | clients/apps/app | pnpm, dlx, eas-cli, build, --platform, all, --profile, simulator | project | dichiarato | clients/apps/app/package.json:17 | --profile simulator | Builds the app for the simulator on EAS. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | mcp |  |  | clients | pnpm, --filter, mcp, build | ci | dichiarato | .github/workflows/deploy.yml:538 | pnpm --filter mcp build | Builds the MCP server before its deployment. |  |  |  |  |  | `[{"root": "clients", "argv": ["pnpm", "install", "--filter", "mcp...", "--frozen-lockfile", "--ignore-scripts"], "declared_in": ".github/workflows/deploy.yml:537"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | mcp |  |  | clients/apps/mcp | pnpm, generate, &&, cf, build | project | dichiarato | clients/apps/mcp/package.json:10 | pnpm generate && cf build | Builds the MCP server. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | orbit-playground |  |  | clients/apps/orbit | next, build, --turbopack | project | dichiarato | clients/apps/orbit/package.json:7 | next build --turbopack | Builds the design system site. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/checkout |  |  | clients/packages/checkout | rm, -rf, dist/, &&, tsdown | project | dichiarato | clients/packages/checkout/package.json:14 | rm -rf dist/ && tsdown | Builds the checkout package. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/cli |  |  | clients/packages/cli | tsdown | project | dichiarato | clients/packages/cli/package.json:13 | tsdown | Builds the CLI package. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/cli |  |  | clients/packages/cli | bun, build, ./src/cli.ts, --compile, --no-compile-autoload-dotenv, --no-compile-autoload-bunfig, --outfile, polar | project | dichiarato | clients/packages/cli/package.json:23 | bun build ./src/cli.ts --compile | Compiles the CLI to one program. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/cli |  |  | clients/packages/cli | bun, build, ./src/cli.ts, --compile, --no-compile-autoload-dotenv, --no-compile-autoload-bunfig, --define, POLAR_CLI_BUILD='"release"', --target=bun-linux-x64, --outfile, polar | ci | dichiarato | .github/workflows/test_client.yaml:196 | --target=bun-linux-x64 | Compiles the CLI for Linux. | yes |  |  |  |  | `[{"root": "clients/packages/cli", "argv": ["pnpm", "--dir", "../..", "install", "--filter", "@polar-sh/cli...", "--frozen-lockfile", "--ignore-scripts"], "declared_in": ".github/workflows/test_client.yaml:190"}, {"root": "clients/packages/cli", "argv": ["pnpm", "--dir", "../..", "--filter", "@polar-sh/polar", "build"], "declared_in": ".github/workflows/test_client.yaml:193"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/client |  |  | clients/packages/client | rm, -rf, dist/, &&, tsdown | project | dichiarato | clients/packages/client/package.json:17 | rm -rf dist/ && tsdown | Builds the API client. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/currency |  |  | clients/packages/currency | rm, -rf, dist/, &&, tsdown | project | dichiarato | clients/packages/currency/package.json:23 | rm -rf dist/ && tsdown | Builds the currency package. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/i18n |  |  | clients/packages/i18n | rm, -rf, dist, &&, tsdown | project | dichiarato | clients/packages/i18n/package.json:18 | rm -rf dist && tsdown | Builds the translations package. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/orbit |  |  | clients/packages/orbit | rm, -rf, dist, &&, tsdown | project | dichiarato | clients/packages/orbit/package.json:39 | rm -rf dist && tsdown | Builds the design system. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/polar |  |  | clients/packages/polar | tsdown | project | dichiarato | clients/packages/polar/package.json:36 | tsdown | Builds the runtime library. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/ui |  |  | clients/packages/ui | rm, -rf, dist, &&, tsdown | project | dichiarato | clients/packages/ui/package.json:24 | rm -rf dist && tsdown | Builds the components. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/adapter-utils |  |  | clients/adapters/adapter-utils | tsdown | project | dichiarato | clients/adapters/adapter-utils/package.json:28 | tsdown | Builds the adapter utilities. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/better-auth |  |  | clients/adapters/better-auth | tsdown | project | dichiarato | clients/adapters/better-auth/package.json:43 | tsdown | Builds the Better Auth adapter. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | example |  |  | clients/adapters/better-auth/example | next, build | project | dichiarato | clients/adapters/better-auth/example/package.json:7 | next build | Builds the Better Auth example. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/nextjs |  |  | clients/adapters/nextjs | tsdown | project | dichiarato | clients/adapters/nextjs/package.json:27 | tsdown | Builds the Next.js adapter. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/nuxt |  |  | clients/adapters/nuxt | nuxt-module-build, build | project | dichiarato | clients/adapters/nuxt/package.json:36 | nuxt-module-build build | Builds the Nuxt adapter. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/nuxt |  |  | clients/adapters/nuxt | nuxi, build, playground | project | dichiarato | clients/adapters/nuxt/package.json:39 | nuxi build playground | Builds the playground from the adapter. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | polar-nuxt-playground |  |  | clients/adapters/nuxt/playground | nuxi, build | project | dichiarato | clients/adapters/nuxt/playground/package.json:7 | nuxi build | Builds the Nuxt playground. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/tanstack-start |  |  | clients/adapters/tanstack-start | tsdown | project | dichiarato | clients/adapters/tanstack-start/package.json:27 | tsdown | Builds the TanStack Start adapter. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | polar-sdk |  |  | sdk/python | uv, build, --no-sources | ci | dichiarato | .github/workflows/test_sdk.yaml:124 | uv build --no-sources | Builds the Python SDK. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/sdk-release.yml:75 |  |  |  |
| builds | @polar-sh/sdk |  |  | sdk/typescript | pnpm, run, build | ci | dichiarato | .github/workflows/sdk-release.yml:111 | pnpm run build | Builds the TypeScript SDK. |  |  |  |  |  | `[{"root": "sdk/typescript", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/sdk-release.yml:107"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/sdk |  |  | sdk/typescript | tsdown | project | dichiarato | sdk/typescript/package.json:211 | tsdown | Builds the TypeScript SDK. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @polar-sh/sdk-e2e |  |  | sdk/e2e | pnpm, --dir, ../typescript, run, build | project | dichiarato | sdk/e2e/package.json:7 | pnpm --dir ../typescript run build | Builds the TypeScript SDK for the scenarios. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | dev, up | project | dichiarato | dev/cli/cli.py:163 | def up | Installs the prerequisites, the dependencies, the environment files and the services, then builds and migrates. |  |  |  |  |  |  | its twelve steps are the files of dev/cli/up_steps | not measured |  |  |  | yes |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | docker, compose, up | project | dichiarato | solo.yml:6 | docker compose up | Starts Postgres, Redis, MinIO and Tinybird for local work. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | docker, compose, up, -d | project | dichiarato | DEVELOPMENT.md:223 | docker compose up -d | Starts the local services in the background. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes | server/docker-compose.yml:1 |  |
| prepares | polar@server |  |  | server | uv, sync, --dev, --frozen | ci | dichiarato | .github/workflows/test_server.yaml:492 | uv sync --dev --frozen | Installs the dependencies of the server. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/test_server.yaml:90 |  |  |  |
| prepares | polar@server |  |  | server | uv, sync | project | dichiarato | dev/cli/up_steps/06_install_python_deps.py:20 | "uv", "sync" | Installs the dependencies of the server. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | uv, sync, --no-group, dev, --frozen | project | dichiarato | server/Dockerfile:98 | uv sync --no-group dev --frozen | Installs the dependencies in the images. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | server/Dockerfile:151 |  |  |  |
| prepares | polar@server |  |  | server | uv, run, task, db_migrate | ci | dichiarato | .github/workflows/test_server.yaml:506 | uv run task db_migrate | Migrates the test database. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | python, -m, scripts.db, upgrade | project | dichiarato | server/pyproject.toml:123 | python -m scripts.db upgrade | Migrates the database (uv run task db_migrate). |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | python, -m, scripts.db, recreate | project | dichiarato | server/pyproject.toml:124 | python -m scripts.db recreate | Drops and creates the database. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | task, db_migrate | project | dichiarato | server/pyproject.toml:133 | task db_migrate | Migrates before a deployment (uv run task pre_deploy). |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  | dev/docker/scripts/startup.sh | server | uv, run, alembic, upgrade, head | project | dichiarato | dev/docker/scripts/startup.sh:165 | uv run alembic upgrade head | Migrates the database in the development container. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | python, -m, scripts.seeds_load | project | dichiarato | server/pyproject.toml:130 | python -m scripts.seeds_load | Loads sample organizations, products and customers. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  | dev/docker/scripts/startup.sh | server | uv, run, task, seeds_load | project | dichiarato | dev/docker/scripts/startup.sh:223 | uv run task seeds_load | Loads the sample data at the first start of the container. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | python, -m, scripts.tinybird | project | dichiarato | server/pyproject.toml:127 | python -m scripts.tinybird | Deploys the Tinybird data sources. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | python, -m, scripts.enable_payments | project | dichiarato | server/pyproject.toml:131 | python -m scripts.enable_payments | Enables payments of an organization. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@server |  |  | server | python, -m, scripts.loadtest_setup | project | dichiarato | server/pyproject.toml:132 | python -m scripts.loadtest_setup | Prepares the data of the load tests. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | react-email-pkg |  |  | server/emails | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/test_server.yaml:122 | pnpm install --frozen-lockfile | Installs the dependencies of the e-mails. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | react-email-pkg |  |  | server/emails | uv, --directory, .., run, python, -m, polar.email.schemas, \|, openapi-typescript, --output, src/types/openapi.ts, &&, oxfmt, src/types/openapi.ts | project | dichiarato | server/emails/package.json:11 | polar.email.schemas \| openapi-typescript | Generates the types of the templates from the server. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | react-email-pkg |  |  | server/emails | pnpm, run, types | ci | dichiarato | .github/workflows/openapi-generate-check.yml:114 | pnpm run types | Generates the types of the templates from the server. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | backoffice |  |  | server/polar/backoffice | pnpm, install, --frozen-lockfile, --store-dir=/pnpm/store | project | dichiarato | server/Dockerfile:40 | pnpm install --frozen-lockfile | Installs the dependencies of the backoffice assets. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | image-resizer |  |  | lambda/image-resizer | uv, sync, --frozen | ci | dichiarato | .github/workflows/test_lambda.yaml:98 | uv sync --frozen | Installs the dependencies of the image resizer. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/test_lambda.yaml:64 |  |  |  |
| prepares | polar@clients |  |  | clients | pnpm, install | ci | dichiarato | .github/actions/setup-clients/action.yml:21 | pnpm install | Installs the dependencies of the workspace. |  |  |  |  |  |  | unit polar is here the root of the pnpm workspace | not measured |  |  |  |  |  |  |  | .github/workflows/expo.yml:47, .github/workflows/release_packages.yml:40, .github/workflows/demo_config_plan.yaml:49 |  |  |  |
| prepares | polar@clients |  |  | clients | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/test_e2e.yaml:48 | pnpm install --frozen-lockfile | Installs the dependencies of the workspace. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@clients |  |  | clients | pnpm, --filter, @polar-sh/cli, exec, effect-tsgo, patch, &&, ([, -n, "$VERCEL", ], \|\|, turbo, run, build, --filter='./packages/*') | project | dichiarato | clients/package.json:18 | effect-tsgo patch | Runs after the installation: patches the compiler and builds the packages. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@clients |  |  | clients | pnpm, turbo, run, build, --filter=./packages/* | project | dichiarato | dev/cli/up_steps/08_build_packages.py:19 | "pnpm", "turbo", "run", "build" | Builds the packages the apps import. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar@clients |  |  | clients | pnpm, -C, packages/client, generate | project | dichiarato | clients/package.json:12 | pnpm -C packages/client generate | Generates the API client. |  |  |  |  |  |  |  | not measured |  | @polar-sh/client |  |  |  |  |  |  |  |  |  |
| prepares | polar@clients |  |  | clients | pnpm, generate | ci | dichiarato | .github/workflows/openapi-generate-check.yml:106 | pnpm generate | Generates the API client to see whether it is up to date. |  |  |  |  |  | `[{"root": "server", "argv": ["uv", "sync", "--frozen"], "declared_in": ".github/workflows/openapi-generate-check.yml:98"}, {"root": "clients", "argv": ["pnpm", "install", "--ignore-scripts"], "declared_in": ".github/workflows/openapi-generate-check.yml:102"}]` |  | not measured |  | @polar-sh/client |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/client |  |  | clients/packages/client | uv, run, --directory, ../../../server/, -m, scripts.generate_openapi, generate, --private, 2027-01, \|, openapi-typescript, --enum-values, -o, ./src/v1.ts | project | dichiarato | clients/packages/client/package.json:16 | scripts.generate_openapi generate --private 2027-01 | Generates the API client from the OpenAPI document of the server. | yes |  |  |  | `{"files": [{"name": "server dependencies", "at": ".github/workflows/openapi-generate-check.yml:98"}]}` |  | the line goes on with oxfmt on the generated file | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | web |  |  | clients/apps/web | pnpm, copy-aup | project | dichiarato | clients/apps/web/package.json:7 | pnpm copy-aup | Copies the acceptable use policy next to the description check. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | web |  |  | clients | pnpm, --filter, web, exec, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/test_e2e.yaml:52 | playwright install --with-deps chromium | Installs the browser of the checkout tests. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | dev/cli |  |  | . | dev, e2e, setup | project | dichiarato | dev/cli/commands/e2e.py:89 | e2e_app.command("setup") | Prepares an organization, its token and the browser for the checkout tests. |  |  |  |  |  |  |  | not measured |  | web |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/app |  |  | clients/apps/app | pnpm, --filter, @polar-sh/client, build | project | dichiarato | clients/apps/app/package.json:22 | pnpm --filter @polar-sh/client build | Runs after the installation: builds the API client. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/app |  |  | clients/apps/app | pnpm, exec, expo, prebuild, --template, ./node_modules/@bacons/apple-targets/prebuild-blank.tgz, --clean | project | dichiarato | clients/apps/app/package.json:23 | pnpm exec expo prebuild | Generates the native project of the widget. |  | `{"EXPO_NO_GIT_STATUS": "1", "EXPO_WIDGET_BUILD": "1"}` |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mcp |  |  | clients/apps/mcp | node, scripts/generate-spec.ts | project | dichiarato | clients/apps/mcp/package.json:7 | node scripts/generate-spec.ts | Generates the API description the tools use. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mcp |  |  | clients/apps/mcp | cf, workers, types | project | dichiarato | clients/apps/mcp/package.json:8 | cf workers types | Runs after the installation: generates the types of the worker. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | orbit-playground |  |  | clients/apps/orbit | node, scripts/extract-props.mjs | project | dichiarato | clients/apps/orbit/package.json:9 | node scripts/extract-props.mjs | Extracts the properties of the components for the pages. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/cli |  |  | clients/packages/cli | pnpm, --dir, ../../../sdk/cli-commands, generate, &&, pnpm, --dir, ../.., install, --filter, @polar-sh/cli, --ignore-scripts, --frozen-lockfile | project | dichiarato | clients/packages/cli/package.json:12 | pnpm --dir ../../../sdk/cli-commands generate | Generates the API commands of the CLI and installs them. | yes |  |  |  |  |  |  | not measured |  | @polar-sh/cli-commands, @polar-sh/cli |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/i18n |  |  | clients/packages/i18n | tsx, scripts/translate.ts | project | dichiarato | clients/packages/i18n/package.json:15 | tsx scripts/translate.ts | Writes the missing translations with a model. |  |  |  |  | `{"env": [{"name": "PYDANTIC_AI_GATEWAY_API_KEY", "at": "clients/packages/i18n/scripts/translate.ts:48"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/nuxt |  |  | clients/adapters/nuxt | nuxt-module-build, prepare | project | dichiarato | clients/adapters/nuxt/package.json:37 | nuxt-module-build prepare | Runs after the installation: prepares the module. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/nuxt |  |  | clients/adapters/nuxt | nuxt-module-build, build, --stub, &&, nuxt-module-build, prepare, &&, nuxi, prepare, playground | project | dichiarato | clients/adapters/nuxt/package.json:40 | nuxi prepare playground | Prepares the playground. | yes |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar-sdk |  |  | sdk/python | uv, sync, --all-extras | project | dichiarato | sdk/python/justfile:4 | uv sync --all-extras | Installs the dependencies of the Python SDK. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/sdk |  |  | sdk/typescript | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/sdk-release.yml:107 | pnpm install --frozen-lockfile | Installs the dependencies of the TypeScript SDK. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | .github/workflows/benchmark.yaml:161 |  |  |  |
| prepares | @polar-sh/sdk |  |  | sdk/typescript | pnpm, install | project | dichiarato | sdk/typescript/justfile:4 | pnpm install | Installs the dependencies of the TypeScript SDK. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | uv, sync, --frozen | ci | dichiarato | .github/workflows/test_sdk.yaml:89 | uv sync --frozen | Installs the dependencies of the generator. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | uv, sync, --all-extras | project | dichiarato | sdk/generator/justfile:4 | uv sync --all-extras | Installs the dependencies of the generator. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | uv, run, -m, cli, openapi | project | dichiarato | sdk/generator/justfile:20 | uv run -m cli openapi | Writes the OpenAPI documents from the server. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | just, openapi | ci | dichiarato | .github/workflows/test_sdk.yaml:103 | just openapi | Writes the OpenAPI documents from the server. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | just, generate-all | ci | dichiarato | .github/workflows/test_sdk.yaml:104 | just generate-all | Generates both SDKs. |  |  |  |  |  |  |  | not measured |  | polar-sdk, @polar-sh/sdk |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | uv, run, -m, cli, generate, openapi/*, ../python, --language, python, --clear | project | dichiarato | sdk/generator/justfile:29 | --language python --clear | Generates the Python SDK. | yes |  |  |  |  |  |  | not measured |  | polar-sdk |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | uv, run, -m, cli, generate, openapi/*, ../typescript, --language, typescript, --clear | project | dichiarato | sdk/generator/justfile:30 | --language typescript --clear | Generates the TypeScript SDK. | yes |  |  |  |  |  |  | not measured |  | @polar-sh/sdk |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | uv, run, -m, cli, generate, openapi/2026-10.openapi.json, openapi/2027-01.openapi.json, ../cli-commands, --language, cli | project | dichiarato | sdk/generator/justfile:26 | --language cli | Generates the API commands of the CLI. |  |  |  |  |  |  |  | not measured |  | @polar-sh/cli-commands |  |  |  |  |  |  |  |  |  |
| prepares | generator |  |  | sdk/generator | uv, run, -m, cli, docs-openapi, openapi/* | project | dichiarato | sdk/generator/justfile:33 | uv run -m cli docs-openapi | Writes the OpenAPI document of the documentation. | yes |  |  |  |  |  |  | not measured |  | polar-docs |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/cli-commands |  |  | sdk/cli-commands | uv, run, --directory, ../generator, -m, cli, generate, openapi/2026-10.openapi.json, openapi/2027-01.openapi.json, ../cli-commands, --language, cli | project | dichiarato | sdk/cli-commands/package.json:13 | uv run --directory ../generator -m cli generate | Generates the API commands of the CLI. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar-sdk-e2e |  |  | sdk/e2e | just, ci | ci | dichiarato | .github/workflows/test_sdk.yaml:109 | just ci | Installs the dependencies of the scenarios. |  |  |  |  |  |  |  | not measured |  | @polar-sh/sdk-e2e, polar-sdk-e2e |  |  |  |  |  |  |  |  |  |
| prepares | polar-sdk-e2e |  | sdk/e2e/justfile | sdk/e2e | uv, sync, --frozen | project | dichiarato | sdk/e2e/justfile:6 | uv sync --frozen | Installs the Python dependencies of the scenarios. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @polar-sh/sdk-e2e |  | sdk/e2e/justfile | sdk/e2e | pnpm, install, --frozen-lockfile | project | dichiarato | sdk/e2e/justfile:7 | pnpm install --frozen-lockfile | Installs the JavaScript dependencies of the scenarios. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | polar-docs |  |  | docs | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/docs_links.yaml:46 | pnpm install --frozen-lockfile | Installs the documentation tool. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| debug | polar@server |  |  | server |  | project | dichiarato | server/.vscode/launch.json:15 | "name": "API" | Starts the API under the debugger of VS Code. |  |  |  |  |  |  | the compound Polar (Server) also names a configuration Worker that the file does not have | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "python", "request": "launch", "module": "uvicorn", "args": ["polar.app:app", "--reload", "--workers", "1", "--host", "127.0.0.1", "--port", "8000"]}` |
| debug | polar@clients |  |  | clients |  | project | dichiarato | clients/.vscode/launch.json:6 | Polar (clients) | Starts the clients in a debug terminal of VS Code. |  |  |  |  |  |  | unit polar is here the root of the pnpm workspace | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "node-terminal", "request": "launch", "command": "pnpm dev"}` |
| debug | polar@server |  |  | server |  | project | dichiarato | .zed/debug.json:3 | pytest: Current Test File | Debugs the tests of the open file in Zed. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "zed", "type": "Debugpy", "request": "launch", "module": "pytest", "args": ["$ZED_FILE", "-v"]}` |
| debug | polar@server |  |  | server |  | project | dichiarato | .zed/debug.json:11 | pytest: Current Test (with target) | Debugs one test in Zed. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "zed", "type": "Debugpy", "request": "launch", "module": "pytest", "args": ["$ZED_CUSTOM_PYTHON_TEST_TARGET", "-v"]}` |
| debug | polar@server |  |  | server |  | project | dichiarato | .zed/debug.json:20 | pytest: All Tests | Debugs all the tests in Zed. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "zed", "type": "Debugpy", "request": "launch", "module": "pytest", "args": ["-v"]}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | web | Web app | clients/apps/web | node, --inspect, node_modules/next/dist/bin/next, dev, --turbopack | proposal | proposto | Starts the web app with the Node debugger. | The start runs Next.js on Node, and node --inspect opens the debug port of that process. | web | `[{"root": "clients/apps/web", "argv": ["pnpm", "copy-aup"], "declared_in": "clients/apps/web/package.json:8"}]` | clients/apps/web/package.json:8, clients/apps/web/package.json:75 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| POLAR_ENV | Environment, which also chooses the file of values. | no | polar@server | tests, starts, release | server/polar/config.py:74 | no | server/polar/config.py:85 | `[{"where": "template", "at": "server/.env.template:1", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test_server.yaml:395", "how": "literal"}, {"where": "ci", "at": ".github/workflows/benchmark.yaml:273", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:16", "how": "literal"}, {"where": "script", "at": "server/pyproject.toml:114", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:29", "how": "reference"}]` |  |
| POLAR_SQLALCHEMY_DEBUG | Logs the queries. | no | polar@server | starts | server/polar/config.py:86 | no | server/polar/config.py:86 | `[{"where": "template", "at": "server/.env.template:4", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:19", "how": "literal"}]` |  |
| POLAR_POSTHOG_DEBUG | Debug mode of the analytics. | no | polar@server | starts | server/polar/config.py:87 | no | server/polar/config.py:87 | `[{"where": "template", "at": "server/.env.template:5", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:20", "how": "literal"}]` |  |
| POLAR_LOG_LEVEL | Log level. | no | polar@server | starts | server/polar/config.py:88 | no | server/polar/config.py:88 | `[{"where": "template", "at": "server/.env.template:2", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:17", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:32", "how": "reference"}]` |  |
| POLAR_TESTING | Testing flag. | no | polar@server | starts | server/polar/config.py:89 | no | server/polar/config.py:89 | `[{"where": "template", "at": "server/.env.template:3", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:18", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:33", "how": "reference"}]` |  |
| POLAR_GRAFANA_CLOUD_PROMETHEUS_WRITE_URL | Address the metrics are pushed to. | no | polar@server | starts, release | server/polar/config.py:100 | no | server/polar/config.py:100 | `[{"where": "template", "at": "server/.env.template:90", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:171", "how": "reference"}]` | metrics push |
| POLAR_GRAFANA_CLOUD_PROMETHEUS_WRITE_USERNAME | User of the metrics push. | no | polar@server | starts, release | server/polar/config.py:101 | no | server/polar/config.py:101 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:172", "how": "reference"}]` | metrics push |
| POLAR_GRAFANA_CLOUD_PROMETHEUS_WRITE_PASSWORD | Password of the metrics push. | yes | polar@server | starts, release | server/polar/config.py:102 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:183", "how": "secret"}]` | metrics push |
| POLAR_GRAFANA_CLOUD_PROMETHEUS_WRITE_INTERVAL | Seconds between two pushes. | no | polar@server | starts, release | server/polar/config.py:103 | no | server/polar/config.py:103 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:173", "how": "reference"}]` |  |
| POLAR_GRAFANA_CLOUD_PROMETHEUS_QUERY_URL | Address the report queries. | no | polar@server | starts, release | server/polar/config.py:104 | no | server/polar/config.py:104 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:176", "how": "reference"}]` | weekly service report |
| POLAR_GRAFANA_CLOUD_PROMETHEUS_QUERY_USER | User of the report queries. | no | polar@server | starts, release | server/polar/config.py:105 | no | server/polar/config.py:105 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:177", "how": "reference"}]` | weekly service report |
| POLAR_GRAFANA_CLOUD_PROMETHEUS_QUERY_KEY | Key of the report queries. | yes | polar@server | starts, release | server/polar/config.py:106 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:186", "how": "secret"}]` | weekly service report |
| POLAR_SLACK_BOT_TOKEN | Token of the team's bot. | yes | polar@server | starts, release | server/polar/config.py:109 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:195", "how": "secret"}]` | team notifications on Slack |
| POLAR_SLACK_CHANNEL | Channel of the weekly report. | no | polar@server | starts, release | server/polar/config.py:110 | no | server/polar/config.py:110 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:191", "how": "reference"}]` | team notifications on Slack |
| POLAR_MERCHANT_MIGRATION_SLACK_CHANNEL | Channel of the migration notices. | no | polar@server | starts | server/polar/config.py:111 | no | server/polar/config.py:111 |  |  |
| POLAR_SLO_REPORT_ENABLED | Turns the weekly report on. | no | polar@server | starts | server/polar/config.py:115 | no | server/polar/config.py:115 |  | weekly service report |
| POLAR_OUTPOST_PULL_INTERVAL | Interval the SDK caches are told to pull at. | no | polar@server | starts | server/polar/config.py:130 | no | server/polar/config.py:130 |  |  |
| POLAR_WORKER_PROMETHEUS_DIR | Folder of the worker metrics. | no | polar@server | starts | server/polar/config.py:97 | no | server/polar/config.py:97 |  |  |
| POLAR_WORKER_MAX_RETRIES | Retries of a job. | no | polar@server | starts | server/polar/config.py:92 | no | server/polar/config.py:92 |  |  |
| POLAR_SECRET | Secret that signs states and tokens. | yes | polar@server | starts, tests, release | server/polar/config.py:132 | no | server/polar/config.py:132 |  |  |
| POLAR_HASH_SECRETS | Secrets that hash stored tokens. | yes | polar@server | starts, release | server/polar/config.py:133 | no | server/polar/config.py:133 |  |  |
| POLAR_CURRENT_HASH_SECRET_ID | Hash secret in use. | no | polar@server | starts, release | server/polar/config.py:134 | no | server/polar/config.py:134 |  |  |
| POLAR_LOCAL_JWKS | Local key set that signs identity tokens. | yes | polar@server | starts, tests | server/polar/config.py:136 | no | server/polar/config.py:25 |  |  |
| POLAR_LOCAL_JWK_KID | Identifier of the local key. | no | polar@server | starts | server/polar/config.py:137 | no | server/polar/config.py:137 |  |  |
| POLAR_WWW_AUTHENTICATE_REALM | Realm of the authentication header. | no | polar@server | starts | server/polar/config.py:138 | no | server/polar/config.py:138 |  |  |
| POLAR_CORS_ORIGINS | Origins that may call with cookies. | no | polar@server | starts, release | server/polar/config.py:141 | no | server/polar/config.py:141 | `[{"where": "template", "at": "server/.env.template:7", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:50", "how": "literal"}, {"where": "deployment", "at": "terraform/production/render.tf:84", "how": "literal"}]` |  |
| POLAR_ALLOWED_HOSTS | Hosts a redirect may go to. | no | polar@server | starts, release | server/polar/config.py:143 | no | server/polar/config.py:143 | `[{"where": "template", "at": "server/.env.template:8", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:51", "how": "literal"}, {"where": "deployment", "at": "terraform/production/render.tf:83", "how": "literal"}]` |  |
| POLAR_POLAR_USER_AGENT | User agent of outgoing requests. | no | polar@server | starts | server/polar/config.py:148 | no | server/polar/config.py:148 |  |  |
| POLAR_BASE_URL | Address of the API. | no | polar@server | starts, release | server/polar/config.py:152 | no | server/polar/config.py:152 | `[{"where": "compose", "at": "dev/docker/docker-compose.dev.yml:52", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:25", "how": "reference"}]` |  |
| POLAR_BACKOFFICE_ENABLED | Serves the backoffice. | no | polar@server | starts, release | server/polar/config.py:153 | no | server/polar/config.py:153 | `[{"where": "deployment", "at": "terraform/modules/render_service/backoffice.tf:93", "how": "reference"}]` | backoffice |
| POLAR_BACKOFFICE_HOST | Host of the backoffice. | no | polar@server | starts, release | server/polar/config.py:154 | no | server/polar/config.py:154 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:47", "how": "reference"}]` |  |
| POLAR_BACKOFFICE_GOOGLE_CLIENT_ID | Google client of the backoffice. | no | polar@server | starts, release | server/polar/config.py:155 | no | server/polar/config.py:155 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:11", "how": "reference"}]` | sign-in to the backoffice |
| POLAR_BACKOFFICE_GOOGLE_CLIENT_SECRET | Secret of the Google client of the backoffice. | yes | polar@server | starts, release | server/polar/config.py:156 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:12", "how": "secret"}]` | sign-in to the backoffice |
| POLAR_BACKOFFICE_GOOGLE_HOSTED_DOMAIN | Google domain of the staff. | no | polar@server | starts, release | server/polar/config.py:157 | no | server/polar/config.py:157 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:13", "how": "reference"}]` | sign-in to the backoffice |
| POLAR_BACKOFFICE_AUTHENTICATION_SESSION_COOKIE_KEY | Name of a cookie. | no | polar@server | starts | server/polar/config.py:158 | no | server/polar/config.py:158 |  |  |
| POLAR_BACKOFFICE_USER_SESSION_COOKIE_KEY | Name of a cookie. | no | polar@server | starts | server/polar/config.py:160 | no | server/polar/config.py:160 |  |  |
| POLAR_CHECKOUT_LINK_HOST | Host of the checkout links. | no | polar@server | starts, release | server/polar/config.py:162 | no | server/polar/config.py:162 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:90", "how": "reference"}]` |  |
| POLAR_FRONTEND_BASE_URL | Address of the web app. | no | polar@server | starts, release | server/polar/config.py:167 | no | server/polar/config.py:167 | `[{"where": "template", "at": "server/.env.template:9", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:53", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:30", "how": "reference"}]` |  |
| POLAR_FRONTEND_DEFAULT_RETURN_PATH | Page after a sign-in. | no | polar@server | starts | server/polar/config.py:168 | no | server/polar/config.py:168 |  |  |
| POLAR_CHECKOUT_BASE_URL | Address pattern of a checkout link. | no | polar@server | starts, release | server/polar/config.py:169 | no | server/polar/config.py:169 | `[{"where": "template", "at": "server/.env.template:10", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:54", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:31", "how": "reference"}]` |  |
| POLAR_AUTHENTICATION_SESSION_COOKIE_KEY | Name of a cookie. | no | polar@server | starts | server/polar/config.py:175 | no | server/polar/config.py:175 |  |  |
| POLAR_AUTHENTICATION_SESSION_COOKIE_DOMAIN | Domain of a cookie. | no | polar@server | starts, release | server/polar/config.py:176 | no | server/polar/config.py:176 | `[{"where": "compose", "at": "dev/docker/docker-compose.dev.yml:56", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:23", "how": "reference"}]` |  |
| POLAR_APP_REVIEW_EMAIL | E-mail of the account of the store reviewers. | no | polar@server | starts, release | server/polar/config.py:183 | no | server/polar/config.py:183 | `[{"where": "template", "at": "server/.env.template:92", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:98", "how": "reference"}]` | account of the store reviewers |
| POLAR_APP_REVIEW_OTP_CODE | Fixed code of the store reviewers. | yes | polar@server | starts, release | server/polar/config.py:184 | no |  | `[{"where": "template", "at": "server/.env.template:93", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:99", "how": "secret"}]` | account of the store reviewers |
| POLAR_MCP_OAUTH2_CLIENT_ID | OAuth client of the product assistant. | no | polar@server | starts, release | server/polar/config.py:186 | no | server/polar/config.py:186 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:65", "how": "reference"}]` |  |
| POLAR_OAUTH2_SESSION_STATE_COOKIE_KEY | Name of a cookie. | no | polar@server | starts | server/polar/config.py:190 | no | server/polar/config.py:190 |  |  |
| POLAR_OAUTH2_SESSION_STATE_COOKIE_DOMAIN | Domain of a cookie. | no | polar@server | starts, release | server/polar/config.py:191 | no | server/polar/config.py:191 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:24", "how": "reference"}]` |  |
| POLAR_USER_SESSION_COOKIE_KEY | Name of the session cookie. | no | polar@server | starts, release | server/polar/config.py:196 | no | server/polar/config.py:196 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:82", "how": "reference"}]` |  |
| POLAR_USER_SESSION_COOKIE_DOMAIN | Domain of the session cookie. | no | polar@server | starts, release | server/polar/config.py:197 | no | server/polar/config.py:197 | `[{"where": "template", "at": "server/.env.template:12", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:55", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:22", "how": "reference"}]` |  |
| POLAR_CUSTOMER_SESSION_AUTHENTICATION_SESSION_COOKIE_KEY | Name of a cookie of the portal. | no | polar@server | starts | server/polar/config.py:203 | no | server/polar/config.py:203 |  |  |
| POLAR_IMPERSONATION_COOKIE_KEY | Name of a cookie. | no | polar@server | starts | server/polar/config.py:208 | no | server/polar/config.py:208 |  |  |
| POLAR_IMPERSONATION_INDICATOR_COOKIE_KEY | Name of a cookie. | no | polar@server | starts | server/polar/config.py:209 | no | server/polar/config.py:209 |  |  |
| POLAR_IP_GEOLOCATION_DATABASE_DIRECTORY_PATH | Folder of the geolocation file. | no | polar@server | starts | server/polar/config.py:217 | no | server/polar/config.py:217 | `[{"where": "dockerfile", "at": "server/Dockerfile:113", "how": "literal"}]` | country of a checkout from its address |
| POLAR_IP_GEOLOCATION_DATABASE_NAME | Name of the geolocation file. | no | polar@server | starts | server/polar/config.py:218 | no | server/polar/config.py:218 | `[{"where": "dockerfile", "at": "server/Dockerfile:114", "how": "literal"}]` | country of a checkout from its address |
| POLAR_POSTGRES_USER | User of the database. | no | polar@server | starts, tests, prepares, release | server/polar/config.py:221 | no | server/polar/config.py:221 | `[{"where": "template", "at": "server/.env.template:14", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:23", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:125", "how": "reference"}]` |  |
| POLAR_POSTGRES_PWD | Password of the database. | yes | polar@server | starts, tests, prepares, release | server/polar/config.py:222 | no | server/polar/config.py:222 | `[{"where": "template", "at": "server/.env.template:15", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:24", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:126", "how": "secret"}]` |  |
| POLAR_POSTGRES_HOST | Host of the database. | no | polar@server | starts, tests, prepares, release | server/polar/config.py:223 | no | server/polar/config.py:223 | `[{"where": "template", "at": "server/.env.template:16", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:25", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:123", "how": "reference"}]` |  |
| POLAR_POSTGRES_PORT | Port of the database. | no | polar@server | starts, tests, prepares, release | server/polar/config.py:224 | no | server/polar/config.py:224 | `[{"where": "template", "at": "server/.env.template:17", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:26", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:124", "how": "reference"}]` |  |
| POLAR_POSTGRES_HOST_FALLBACK | Second host of the database. | no | polar@server | starts, release | server/polar/config.py:225 | no | server/polar/config.py:225 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:134", "how": "reference"}]` |  |
| POLAR_POSTGRES_PORT_FALLBACK | Second port of the database. | no | polar@server | starts, release | server/polar/config.py:226 | no | server/polar/config.py:226 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:135", "how": "reference"}]` |  |
| POLAR_POSTGRES_DATABASE | Name of the database. | no | polar@server | starts, tests, prepares, release | server/polar/config.py:227 | no | server/polar/config.py:227 | `[{"where": "template", "at": "server/.env.template:18", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:27", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:122", "how": "reference"}]` |  |
| POLAR_POSTGRES_SSL | Encrypted connection to the database. | no | polar@server | starts, release | server/polar/config.py:228 | no | server/polar/config.py:228 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:141", "how": "reference"}]` |  |
| POLAR_POSTGRES_URL_NON_POOLING | Whole address of the database, on Vercel. | yes | polar@server | starts | server/polar/config.py:231 | no | server/polar/config.py:231 |  |  |
| POLAR_DATABASE_POOL_SIZE | Connections of a process. | no | polar@server | starts, release | server/polar/config.py:232 | no | server/polar/config.py:232 | `[{"where": "deployment", "at": "terraform/modules/render_service/backoffice.tf:97", "how": "literal"}]` |  |
| POLAR_DATABASE_STATEMENT_CACHE_SIZE | Cache of statements. | no | polar@server | starts, release | server/polar/config.py:237 | no | server/polar/config.py:237 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:43", "how": "reference"}]` |  |
| POLAR_DATABASE_PREPARED_STATEMENT_CACHE_SIZE | Cache of prepared statements. | no | polar@server | starts, release | server/polar/config.py:238 | no | server/polar/config.py:238 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:44", "how": "reference"}]` |  |
| POLAR_POSTGRES_READ_USER | User of the replica. | no | polar@server | starts, release | server/polar/config.py:241 | no | server/polar/config.py:241 | `[{"where": "template", "at": "server/.env.template:20", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:28", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:130", "how": "reference"}]` | read replica |
| POLAR_POSTGRES_READ_PWD | Password of the replica. | yes | polar@server | starts, release | server/polar/config.py:242 | no |  | `[{"where": "template", "at": "server/.env.template:21", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:29", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:131", "how": "secret"}]` | read replica |
| POLAR_POSTGRES_READ_HOST | Host of the replica. | no | polar@server | starts, release | server/polar/config.py:243 | no | server/polar/config.py:243 | `[{"where": "template", "at": "server/.env.template:22", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:30", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:128", "how": "reference"}]` | read replica |
| POLAR_POSTGRES_READ_PORT | Port of the replica. | no | polar@server | starts, release | server/polar/config.py:244 | no | server/polar/config.py:244 | `[{"where": "template", "at": "server/.env.template:23", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:31", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:129", "how": "reference"}]` | read replica |
| POLAR_POSTGRES_READ_HOST_FALLBACK | Second host of the replica. | no | polar@server | starts, release | server/polar/config.py:245 | no | server/polar/config.py:245 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:138", "how": "reference"}]` |  |
| POLAR_POSTGRES_READ_PORT_FALLBACK | Second port of the replica. | no | polar@server | starts, release | server/polar/config.py:246 | no | server/polar/config.py:246 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:139", "how": "reference"}]` |  |
| POLAR_POSTGRES_READ_DATABASE | Database of the replica. | no | polar@server | starts, release | server/polar/config.py:247 | no | server/polar/config.py:247 | `[{"where": "template", "at": "server/.env.template:24", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:32", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/render_service/main.tf:127", "how": "reference"}]` | read replica |
| POLAR_REDIS_HOST | Host of Redis. | no | polar@server | starts, tests | server/polar/config.py:250 | no | server/polar/config.py:250 | `[{"where": "template", "at": "server/.env.template:26", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:34", "how": "literal"}]` |  |
| POLAR_REDIS_PORT | Port of Redis. | no | polar@server | starts, tests | server/polar/config.py:251 | no | server/polar/config.py:251 | `[{"where": "template", "at": "server/.env.template:27", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:35", "how": "literal"}]` |  |
| POLAR_REDIS_DB | Index of the Redis database. | no | polar@server | starts | server/polar/config.py:252 | no | server/polar/config.py:252 | `[{"where": "template", "at": "server/.env.template:28", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:36", "how": "reference"}]` |  |
| POLAR_REDIS_URL | Whole address of Redis. | yes | polar@server | starts, release | server/polar/config.py:255 | no | server/polar/config.py:255 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:156", "how": "reference"}]` |  |
| POLAR_EMAIL_RENDERER_BINARY_PATH | Path of the e-mail renderer; the file must exist. | no | polar@server | starts, tests, prepares | server/polar/config.py:258 | no | server/polar/config.py:260 | `[{"where": "ci", "at": ".github/workflows/test_server.yaml:396", "how": "reference"}, {"where": "ci", "at": ".github/workflows/test_sdk.yaml:43", "how": "literal"}, {"where": "ci", "at": ".github/workflows/openapi-generate-check.yml:46", "how": "literal"}, {"where": "ci", "at": ".github/workflows/benchmark.yaml:274", "how": "literal"}, {"where": "dockerfile", "at": "server/Dockerfile:112", "how": "literal"}]` |  |
| POLAR_EMAIL_SENDER | Sender: the log or Resend. | no | polar@server | starts, release | server/polar/config.py:266 | no | server/polar/config.py:266 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:26", "how": "reference"}]` | outgoing e-mail |
| POLAR_RESEND_API_KEY | Key of Resend. | yes | polar@server | starts, release | server/polar/config.py:267 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:70", "how": "secret"}]` | outgoing e-mail |
| POLAR_RESEND_API_BASE_URL | Address of Resend. | no | polar@server | starts | server/polar/config.py:268 | no | server/polar/config.py:268 |  |  |
| POLAR_RESEND_WEBHOOK_SECRET | Secret of the Resend webhook. | yes | polar@server | starts, release | server/polar/config.py:269 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:71", "how": "secret"}]` | delivery reports |
| POLAR_RESEND_ACTIVE_USERS_SEGMENT_ID | Segment of the active users. | no | polar@server | starts, release | server/polar/config.py:270 | no | server/polar/config.py:270 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:79", "how": "reference"}]` | contact list |
| POLAR_EMAIL_FROM_NAME | Name of the sender. | no | polar@server | starts, release | server/polar/config.py:271 | no | server/polar/config.py:271 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:27", "how": "reference"}]` |  |
| POLAR_EMAIL_FROM_DOMAIN | Domain of the sender. | no | polar@server | starts, release | server/polar/config.py:272 | no | server/polar/config.py:272 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:28", "how": "reference"}]` |  |
| POLAR_EMAIL_FROM_LOCAL | Local part of the sender. | no | polar@server | starts | server/polar/config.py:273 | no | server/polar/config.py:273 |  |  |
| POLAR_EMAIL_DEFAULT_REPLY_TO_NAME | Name of the reply address. | no | polar@server | starts | server/polar/config.py:274 | no | server/polar/config.py:274 |  |  |
| POLAR_EMAIL_DEFAULT_REPLY_TO_EMAIL_ADDRESS | Reply address. | no | polar@server | starts | server/polar/config.py:275 | no | server/polar/config.py:275 |  |  |
| POLAR_TURNSTILE_SECRET | Secret of Turnstile. | yes | polar@server | starts, release | server/polar/config.py:280 | no | server/polar/config.py:280 | `[{"where": "template", "at": "server/.env.template:48", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:67", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:76", "how": "secret"}]` | bot check at sign-in |
| POLAR_GITHUB_CLIENT_ID | GitHub client. | no | polar@server | starts, release | server/polar/config.py:283 | no | server/polar/config.py:283 | `[{"where": "template", "at": "server/.env.template:30", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:9", "how": "empty"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:142", "how": "reference"}]` | sign-in with GitHub |
| POLAR_GITHUB_CLIENT_SECRET | Secret of the GitHub client. | yes | polar@server | starts, release | server/polar/config.py:284 | no |  | `[{"where": "template", "at": "server/.env.template:31", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:10", "how": "empty"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:143", "how": "secret"}]` | sign-in with GitHub |
| POLAR_GITHUB_REPOSITORY_BENEFITS_APP_NAMESPACE | Name of the GitHub App. | no | polar@server | starts, release | server/polar/config.py:287 | no | server/polar/config.py:287 | `[{"where": "template", "at": "server/.env.template:33", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:17", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:145", "how": "reference"}]` | GitHub repository benefit |
| POLAR_GITHUB_REPOSITORY_BENEFITS_APP_IDENTIFIER | Identifier of the GitHub App. | no | polar@server | starts, release | server/polar/config.py:288 | no | server/polar/config.py:288 | `[{"where": "template", "at": "server/.env.template:34", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:18", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:144", "how": "reference"}]` | GitHub repository benefit |
| POLAR_GITHUB_REPOSITORY_BENEFITS_APP_PRIVATE_KEY | Private key of the GitHub App. | yes | polar@server | starts, release | server/polar/config.py:289 | no |  | `[{"where": "template", "at": "server/.env.template:35", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:19", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:146", "how": "secret"}]` | GitHub repository benefit |
| POLAR_GITHUB_REPOSITORY_BENEFITS_CLIENT_ID | Client of the GitHub App. | no | polar@server | starts, release | server/polar/config.py:290 | no | server/polar/config.py:290 | `[{"where": "template", "at": "server/.env.template:36", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:20", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:147", "how": "reference"}]` | GitHub repository benefit |
| POLAR_GITHUB_REPOSITORY_BENEFITS_CLIENT_SECRET | Secret of the GitHub App's client. | yes | polar@server | starts, release | server/polar/config.py:291 | no |  | `[{"where": "template", "at": "server/.env.template:37", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:21", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:148", "how": "secret"}]` | GitHub repository benefit |
| POLAR_DISCORD_CLIENT_ID | Discord client. | no | polar@server | starts, release | server/polar/config.py:294 | no | server/polar/config.py:294 | `[{"where": "template", "at": "server/.env.template:57", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:67", "how": "reference"}]` | Discord benefit |
| POLAR_DISCORD_CLIENT_SECRET | Secret of the Discord client. | yes | polar@server | starts, release | server/polar/config.py:295 | no |  | `[{"where": "template", "at": "server/.env.template:58", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:68", "how": "secret"}]` | Discord benefit |
| POLAR_DISCORD_BOT_TOKEN | Token of the Discord bot. | yes | polar@server | starts, release | server/polar/config.py:296 | no |  | `[{"where": "template", "at": "server/.env.template:59", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:66", "how": "secret"}]` | Discord benefit |
| POLAR_DISCORD_BOT_PERMISSIONS | Permissions the bot asks for. | no | polar@server | starts | server/polar/config.py:297 | no | server/polar/config.py:297 |  |  |
| POLAR_DISCORD_PROXY_URL | Proxy towards Discord. | yes | polar@server | starts, release | server/polar/config.py:300 | no | server/polar/config.py:300 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:69", "how": "reference"}]` |  |
| POLAR_GOOGLE_CLIENT_ID | Google client. | no | polar@server | starts, release | server/polar/config.py:303 | no | server/polar/config.py:303 | `[{"where": "template", "at": "server/.env.template:61", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:5", "how": "reference"}]` | sign-in with Google |
| POLAR_GOOGLE_CLIENT_SECRET | Secret of the Google client. | yes | polar@server | starts, release | server/polar/config.py:304 | no |  | `[{"where": "template", "at": "server/.env.template:62", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:6", "how": "secret"}]` | sign-in with Google |
| POLAR_GOOGLE_SERVICE_ACCOUNT_JSON | Service account that reads the policy. | yes | polar@server | starts, release | server/polar/config.py:307 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:7", "how": "secret"}]` | review policy from Google Drive |
| POLAR_ORGANIZATION_REVIEW_AUP_DOCUMENT_ID | Document of the policy. | no | polar@server | starts | server/polar/config.py:311 | no | server/polar/config.py:311 |  |  |
| POLAR_APPLE_CLIENT_ID | Apple client. | no | polar@server | starts, release | server/polar/config.py:317 | no | server/polar/config.py:317 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:163", "how": "reference"}]` | sign-in with Apple |
| POLAR_APPLE_TEAM_ID | Apple team. | no | polar@server | starts, release | server/polar/config.py:318 | no | server/polar/config.py:318 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:164", "how": "reference"}]` | sign-in with Apple |
| POLAR_APPLE_KEY_ID | Identifier of the Apple key. | no | polar@server | starts, release | server/polar/config.py:319 | no | server/polar/config.py:319 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:165", "how": "reference"}]` | sign-in with Apple |
| POLAR_APPLE_KEY_VALUE | Apple key. | yes | polar@server | starts, release | server/polar/config.py:320 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:166", "how": "secret"}]` | sign-in with Apple |
| POLAR_PYDANTIC_AI_GATEWAY_API_KEY | Key of the model gateway. | yes | polar@server | starts, tests, prepares, release | server/polar/config.py:323 | no | server/polar/config.py:323 | `[{"where": "template", "at": "server/.env.template:95", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:33", "how": "empty"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test_sdk.yaml:44", "how": "literal"}, {"where": "ci", "at": ".github/workflows/openapi-generate-check.yml:47", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:17", "how": "secret"}]` | organization review |
| POLAR_PYDANTIC_AI_GATEWAY_MODEL | Default model. | no | polar@server | starts | server/polar/config.py:324 | no | server/polar/config.py:324 |  |  |
| POLAR_PYDANTIC_AI_GATEWAY_ORGANIZATION_REVIEW_MODEL | Model of the review. | no | polar@server | starts | server/polar/config.py:325 | no | server/polar/config.py:325 |  |  |
| POLAR_FIRECRAWL_API_KEY | Key of Firecrawl. | yes | polar@server | starts, release | server/polar/config.py:330 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:72", "how": "secret"}]` | scraping of websites under review |
| POLAR_STRIPE_SECRET_KEY | Secret key of Stripe. | yes | polar@server | starts, release | server/polar/config.py:342 | no |  | `[{"where": "template", "at": "server/.env.template:39", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:26", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:153", "how": "secret"}]` | payments |
| POLAR_STRIPE_PUBLISHABLE_KEY | Publishable key of Stripe. | no | polar@server | starts, release | server/polar/config.py:343 | no | server/polar/config.py:343 | `[{"where": "template", "at": "server/.env.template:40", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:27", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:36", "how": "reference"}]` | payments |
| POLAR_STRIPE_WEBHOOK_SECRET | Secret of the Stripe webhook. | yes | polar@server | starts, release | server/polar/config.py:345 | no |  | `[{"where": "template", "at": "server/.env.template:41", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:28", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:154", "how": "secret"}]` | payments |
| POLAR_STRIPE_CONNECT_WEBHOOK_SECRET | Secret of the Stripe Connect webhook. | yes | polar@server | starts, release | server/polar/config.py:346 | no |  | `[{"where": "template", "at": "server/.env.template:42", "how": "literal"}, {"where": "template", "at": "dev/secrets.env.template:29", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:152", "how": "secret"}]` | payouts |
| POLAR_STRIPE_ACCOUNT_RISK_WEBHOOK_SECRET | Secret of the risk webhook. | yes | polar@server | starts, release | server/polar/config.py:348 | no |  | `[{"where": "template", "at": "server/.env.template:44", "how": "empty"}, {"where": "template", "at": "dev/secrets.env.template:30", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:155", "how": "secret"}]` | account risk signals |
| POLAR_STRIPE_STATEMENT_DESCRIPTOR | Text on the bank statement. | no | polar@server | starts | server/polar/config.py:349 | no | server/polar/config.py:349 |  |  |
| POLAR_MERCHANT_MIGRATION_DESTINATION_STRIPE_ACCOUNT_ID | Account that receives migrated cards. | no | polar@server | starts, release | server/polar/config.py:352 | no | server/polar/config.py:352 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:59", "how": "reference"}]` | card transfer of a migration |
| POLAR_NUMERAL_API_KEY | Key of Numeral. | yes | polar@server | starts, release | server/polar/config.py:355 | no |  | `[{"where": "template", "at": "server/.env.template:55", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:75", "how": "secret"}]` | taxes with Numeral |
| POLAR_SENTRY_DSN | Address of the error tracker. | yes | polar@server | starts, release | server/polar/config.py:358 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:74", "how": "secret"}]` | error tracking |
| POLAR_FAVICON_URL | Address of an icon. | no | polar@server | starts | server/polar/config.py:361 | no | server/polar/config.py:361 |  |  |
| POLAR_THUMBNAIL_URL | Address of an image. | no | polar@server | starts | server/polar/config.py:362 | no | server/polar/config.py:362 |  |  |
| POLAR_POSTHOG_PROJECT_API_KEY | Key of PostHog. | yes | polar@server | starts, release | server/polar/config.py:365 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:94", "how": "secret"}]` | product analytics |
| POLAR_TINYBIRD_API_URL | Address of Tinybird. | no | polar@server | starts, tests, release | server/polar/config.py:368 | no | server/polar/config.py:368 | `[{"where": "compose", "at": "dev/docker/docker-compose.dev.yml:61", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:199", "how": "reference"}]` |  |
| POLAR_TINYBIRD_API_TOKEN | Token that appends events. | yes | polar@server | starts, tests, release | server/polar/config.py:369 | no |  | `[{"where": "template", "at": "server/.env.template:78", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:206", "how": "secret"}]` | analytics |
| POLAR_TINYBIRD_READ_TOKEN | Token that reads. | yes | polar@server | starts, tests, release | server/polar/config.py:370 | no |  | `[{"where": "template", "at": "server/.env.template:79", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:207", "how": "secret"}]` | analytics |
| POLAR_TINYBIRD_CLICKHOUSE_URL | Address of the ClickHouse interface. | no | polar@server | starts, tests, release | server/polar/config.py:371 | no | server/polar/config.py:371 | `[{"where": "compose", "at": "dev/docker/docker-compose.dev.yml:62", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:200", "how": "reference"}]` |  |
| POLAR_TINYBIRD_CLICKHOUSE_USERNAME | User of the ClickHouse interface. | no | polar@server | starts, release | server/polar/config.py:372 | no | server/polar/config.py:372 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:201", "how": "reference"}]` |  |
| POLAR_TINYBIRD_CLICKHOUSE_TOKEN | Token of the ClickHouse interface. | yes | polar@server | starts, tests, release | server/polar/config.py:373 | no |  | `[{"where": "template", "at": "server/.env.template:80", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:208", "how": "secret"}]` | analytics |
| POLAR_TINYBIRD_WORKSPACE | Workspace of Tinybird. | no | polar@server | starts, release | server/polar/config.py:374 | no | server/polar/config.py:374 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:202", "how": "reference"}]` |  |
| POLAR_TINYBIRD_BRANCH | Branch of Tinybird. | no | polar@server | starts | server/polar/config.py:375 | no | server/polar/config.py:375 |  |  |
| POLAR_LOGO_DEV_PUBLISHABLE_KEY | Publishable key of Logo.dev. | no | polar@server | starts, release | server/polar/config.py:377 | no | server/polar/config.py:377 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:37", "how": "reference"}]` | company logos |
| POLAR_MEMORY_PROFILE_ENABLED | Turns the memory profiles on. | no | polar@server | starts, release | server/polar/config.py:397 | no | server/polar/config.py:397 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:111", "how": "literal"}]` | memory profiles |
| POLAR_MEMORY_PROFILE_INTERVAL | Seconds between two profiles. | no | polar@server | starts, release | server/polar/config.py:398 | no | server/polar/config.py:398 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:113", "how": "reference"}]` |  |
| POLAR_MEMORY_PROFILE_S3_BUCKET_NAME | Bucket of the profiles. | no | polar@server | starts, release | server/polar/config.py:399 | no | server/polar/config.py:399 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:112", "how": "reference"}]` | memory profiles |
| POLAR_LOGFIRE_TOKEN | Token of Logfire. | yes | polar@server | starts, release | server/polar/config.py:402 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:159", "how": "secret"}]` | traces |
| POLAR_S3_LOGS_BUCKET_NAME | Bucket of the traces. | no | polar@server | starts, release | server/polar/config.py:408 | no | server/polar/config.py:408 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:112", "how": "reference"}]` | traces kept on S3 |
| POLAR_LINEAR_API_KEY | Key of Linear. | yes | polar@server | starts, release | server/polar/config.py:410 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:73", "how": "secret"}]` | issues for payout anomalies |
| POLAR_LINEAR_TEAM_ID | Team of Linear. | no | polar@server | starts, release | server/polar/config.py:411 | no | server/polar/config.py:411 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:53", "how": "reference"}]` | issues for payout anomalies |
| POLAR_LINEAR_PAYOUT_AMOUNT_MISMATCH_TEMPLATE_ID | Template of the issue. | no | polar@server | starts, release | server/polar/config.py:412 | no | server/polar/config.py:412 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:56", "how": "reference"}]` | issues for payout anomalies |
| POLAR_PLAIN_REQUEST_SIGNING_SECRET | Secret of the card requests. | yes | polar@server | starts, release | server/polar/config.py:415 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:95", "how": "secret"}]` | cards of the support desk |
| POLAR_PLAIN_TOKEN | Token of Plain. | yes | polar@server | starts, release | server/polar/config.py:416 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:96", "how": "secret"}]` | support desk |
| POLAR_PLAIN_CHAT_SECRET | Secret of the support chat. | yes | polar@server | starts, release | server/polar/config.py:417 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:97", "how": "secret"}]` | support chat |
| POLAR_PLAIN_DEFAULT_TIER_EXTERNAL_ID | Default support tier. | no | polar@server | starts, release | server/polar/config.py:418 | no | server/polar/config.py:418 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:50", "how": "reference"}]` |  |
| POLAR_AWS_ACCESS_KEY_ID | Access key of S3. | yes | polar@server | starts, tests, release | server/polar/config.py:421 | no | server/polar/config.py:421 | `[{"where": "template", "at": "server/.env.template:64", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:42", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:117", "how": "secret"}]` |  |
| POLAR_AWS_SECRET_ACCESS_KEY | Secret key of S3. | yes | polar@server | starts, tests, release | server/polar/config.py:422 | no | server/polar/config.py:422 | `[{"where": "template", "at": "server/.env.template:65", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:43", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:118", "how": "secret"}]` |  |
| POLAR_AWS_REGION | Region of AWS. | no | polar@server | starts, release | server/polar/config.py:423 | no | server/polar/config.py:423 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:104", "how": "reference"}]` |  |
| POLAR_AWS_SIGNATURE_VERSION | Signature of the presigned addresses. | no | polar@server | starts, release | server/polar/config.py:424 | no | server/polar/config.py:424 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:105", "how": "reference"}]` |  |
| POLAR_AWS_KMS_KEY_ID | Key that encrypts. | no | polar@server | starts, release | server/polar/config.py:434 | no | server/polar/config.py:434 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:125", "how": "reference"}]` | encryption with KMS |
| POLAR_ENCRYPTION_LOCAL_KEY | Local key that encrypts in development. | yes | polar@server | starts, tests | server/polar/config.py:435 | no | server/polar/config.py:435 |  |  |
| POLAR_AWS_JWKS_KMS_KEY_ID | Key that signs. | no | polar@server | starts, release | server/polar/config.py:439 | no | server/polar/config.py:439 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:126", "how": "reference"}]` | signing with KMS |
| POLAR_AWS_JWKS_KMS_PUBLISHED_KEY_IDS | Keys published for verification. | no | polar@server | starts, release | server/polar/config.py:440 | no | server/polar/config.py:440 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:127", "how": "reference"}]` |  |
| POLAR_AWS_HASH_SECRET_ARN | Name of the hash secrets. | no | polar@server | starts, release | server/polar/config.py:444 | no | server/polar/config.py:444 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:128", "how": "reference"}]` | hash secrets from Secrets Manager |
| POLAR_WORKER_SQS_ENABLED | Sends some jobs to SQS. | no | polar@server | starts, release | server/polar/config.py:449 | no | server/polar/config.py:449 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:136", "how": "reference"}]` | jobs on SQS and Lambda |
| POLAR_WORKER_SQS_ACTORS | Jobs sent to SQS. | no | polar@server | starts, release | server/polar/config.py:450 | no | server/polar/config.py:450 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:137", "how": "reference"}]` |  |
| POLAR_WORKER_SQS_QUEUE_PREFIX | Prefix of the queues. | no | polar@server | starts, release | server/polar/config.py:455 | no | server/polar/config.py:455 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:138", "how": "reference"}]` |  |
| POLAR_SQS_ENDPOINT_URL | Address of a local SQS. | no | polar@server | starts | server/polar/config.py:457 | no | server/polar/config.py:457 |  |  |
| POLAR_WORKER_SQS_SCHEDULER_ROLE_ARN | Role of the delayed retries. | no | polar@server | starts, release | server/polar/config.py:458 | no | server/polar/config.py:458 | `[{"where": "deployment", "at": "terraform/modules/aws_task_worker/main.tf:218", "how": "reference"}]` |  |
| POLAR_S3_FILES_BUCKET_NAME | Bucket of private files. | no | polar@server | starts, tests, release | server/polar/config.py:461 | no | server/polar/config.py:461 | `[{"where": "template", "at": "server/.env.template:66", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:44", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:106", "how": "reference"}]` |  |
| POLAR_S3_FILES_PUBLIC_BUCKET_NAME | Bucket of public files. | no | polar@server | starts, tests, release | server/polar/config.py:462 | no | server/polar/config.py:462 | `[{"where": "template", "at": "server/.env.template:67", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:45", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:108", "how": "reference"}]` |  |
| POLAR_S3_FILES_PRESIGN_TTL | Life of a presigned address. | no | polar@server | starts, release | server/polar/config.py:463 | no | server/polar/config.py:463 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:107", "how": "reference"}]` |  |
| POLAR_S3_FILES_DOWNLOAD_SECRET | Secret of the download tokens. | yes | polar@server | starts, release | server/polar/config.py:464 | no | server/polar/config.py:464 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:120", "how": "secret"}]` |  |
| POLAR_S3_FILES_DOWNLOAD_SALT | Salt of the download tokens. | yes | polar@server | starts, release | server/polar/config.py:465 | no | server/polar/config.py:465 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:119", "how": "secret"}]` |  |
| POLAR_S3_ENDPOINT_URL | Address of MinIO. | no | polar@server | starts, tests | server/polar/config.py:467 | no | server/polar/config.py:467 | `[{"where": "template", "at": "server/.env.template:70", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:40", "how": "literal"}]` |  |
| POLAR_S3_PUBLIC_ENDPOINT_URL | Address of MinIO for the browser. | no | polar@server | starts | server/polar/config.py:472 | no | server/polar/config.py:472 | `[{"where": "compose", "at": "dev/docker/docker-compose.dev.yml:41", "how": "literal"}]` |  |
| POLAR_MINIO_USER | User of MinIO, also read by server/docker-compose.yml. | no | polar@server | prepares | server/polar/config.py:478 | no | server/polar/config.py:478 | `[{"where": "template", "at": "server/.env.template:71", "how": "literal"}]` |  |
| POLAR_MINIO_PWD | Password of MinIO, also read by server/docker-compose.yml. | yes | polar@server | prepares | server/polar/config.py:479 | no | server/polar/config.py:479 | `[{"where": "template", "at": "server/.env.template:73", "how": "literal"}]` |  |
| POLAR_CHARGEBACK_STOP_WEBHOOK_SECRET | Secret of the Chargeback Stop webhook. | yes | polar@server | starts, release | server/polar/config.py:482 | no |  | `[{"where": "template", "at": "server/.env.template:75", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:100", "how": "secret"}]` | chargeback prevention |
| POLAR_POLAR_ACCESS_TOKEN | Token with which Polar calls its own API. | yes | polar@server | starts, release | server/polar/config.py:485 | no |  | `[{"where": "template", "at": "server/.env.template:83", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:218", "how": "secret"}]` | billing of Polar itself |
| POLAR_POLAR_WEBHOOK_SECRET | Secret of Polar's own webhook. | yes | polar@server | starts, release | server/polar/config.py:486 | no |  | `[{"where": "template", "at": "server/.env.template:84", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:219", "how": "secret"}]` | billing of Polar itself |
| POLAR_POLAR_ORGANIZATION_ID | Polar's own organization. | no | polar@server | starts, release | server/polar/config.py:487 | no | server/polar/config.py:487 | `[{"where": "template", "at": "server/.env.template:85", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:212", "how": "reference"}]` | billing of Polar itself |
| POLAR_POLAR_SCALE_PRODUCT_ID | Product of the startup program. | no | polar@server | starts, release | server/polar/config.py:489 | no | server/polar/config.py:489 | `[{"where": "template", "at": "server/.env.template:86", "how": "empty"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:214", "how": "reference"}]` | startup program |
| POLAR_POLAR_API_URL | Address of the API that bills Polar. | no | polar@server | starts, release | server/polar/config.py:490 | no | server/polar/config.py:490 | `[{"where": "template", "at": "server/.env.template:87", "how": "literal"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:213", "how": "reference"}]` |  |
| POLAR_CUSTOMER_PORTAL_URL_OVERRIDES | Portals of some organizations at other addresses. | no | polar@server | starts, release | server/polar/config.py:513 | no | server/polar/config.py:513 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:40", "how": "reference"}]` |  |
| POLAR_S3_CUSTOMER_INVOICES_BUCKET_NAME | Bucket of the invoices. | no | polar@server | starts, tests, release | server/polar/config.py:524 | no | server/polar/config.py:524 | `[{"where": "template", "at": "server/.env.template:68", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:46", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:109", "how": "reference"}]` |  |
| POLAR_S3_CUSTOMER_RECEIPTS_BUCKET_NAME | Bucket of the receipts. | no | polar@server | starts, release | server/polar/config.py:525 | no | server/polar/config.py:525 | `[{"where": "compose", "at": "dev/docker/docker-compose.dev.yml:47", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:110", "how": "reference"}]` |  |
| POLAR_S3_PAYOUT_INVOICES_BUCKET_NAME | Bucket of the payout invoices. | no | polar@server | starts, tests, release | server/polar/config.py:526 | no | server/polar/config.py:526 | `[{"where": "template", "at": "server/.env.template:69", "how": "literal"}, {"where": "env file", "at": "server/.env.testing", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:48", "how": "reference"}, {"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:111", "how": "reference"}]` |  |
| POLAR_INVOICES_NAME | Name on the invoices. | no | polar@server | starts | server/polar/config.py:527 | no | server/polar/config.py:527 |  |  |
| POLAR_INVOICES_ADDRESS | Address on the invoices. | no | polar@server | starts | server/polar/config.py:528 | no | server/polar/config.py:528 |  |  |
| POLAR_INVOICES_ADDITIONAL_INFO | Text on the invoices. | no | polar@server | starts, release | server/polar/config.py:536 | no | server/polar/config.py:536 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:34", "how": "reference"}]` |  |
| POLAR_INVOICES_VAT_NUMBERS | VAT numbers on the invoices. | no | polar@server | starts, release | server/polar/config.py:537 | no | server/polar/config.py:537 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:35", "how": "reference"}]` |  |
| POLAR_PAYOUT_INVOICES_PREFIX | Prefix of the payout invoices. | no | polar@server | starts | server/polar/config.py:538 | no | server/polar/config.py:538 |  |  |
| POLAR_TAX_PROCESSORS | Tax services, in order. | no | polar@server | starts, release | server/polar/config.py:669 | no | server/polar/config.py:669 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:38", "how": "reference"}]` |  |
| POLAR_TAX_RECORD_PROCESSOR | Tax service that keeps the records. | no | polar@server | starts, release | server/polar/config.py:670 | no | server/polar/config.py:670 | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:39", "how": "reference"}]` |  |
| POLAR_TEST_DATABASE_TEMPLATE | Database the tests are copied from. | no | polar@server | tests | server/tests/fixtures/database.py:33 | no |  | `[{"where": "ci", "at": ".github/workflows/test_server.yaml:397", "how": "literal"}]` |  |
| POLAR_WORKER_SECRETS_ARN | Secret that holds the settings of the Lambda worker. | no | polar@server | release | server/docker/export_lambda_secrets.py:8 | yes |  | `[{"where": "deployment", "at": "terraform/modules/aws_task_worker/main.tf:214", "how": "reference"}]` |  |
| POLAR_WORKER_SECRETS_VERSION | Version of that secret. | no | polar@server | release | server/docker/export_lambda_secrets.py:9 | yes |  | `[{"where": "deployment", "at": "terraform/modules/aws_task_worker/main.tf:215", "how": "reference"}]` |  |
| AUTHLIB_INSECURE_TRANSPORT | Lets the OAuth library work without HTTPS; the library reads it. | no | polar@server | starts | server/pyproject.toml:111 | no |  | `[{"where": "script", "at": "server/pyproject.toml:111", "how": "literal"}, {"where": "script", "at": "dev/cli/commands/api.py:47", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:64", "how": "literal"}]` |  |
| RELEASE_VERSION | Version shown in the traces. | no | polar@server | builds, starts, release | server/polar/logfire.py:213 | no |  | `[{"where": "dockerfile", "at": "server/Dockerfile:111", "how": "reference"}]` |  |
| TAILSCALE_VERSION | Build argument with the Tailscale release. | no | polar@server, infra/tailscale | builds | server/Dockerfile:7 | yes |  |  |  |
| PROMETHEUS_MULTIPROC_DIR | Folder of the metrics shared by the processes. | no | polar@server | starts | server/polar/observability/checkout_metrics.py:20 | no |  |  |  |
| RENDER_INSTANCE_ID | Set by Render: the instance. | no | polar@server | starts | server/polar/logfire.py:171 | no |  |  |  |
| RENDER_GIT_COMMIT | Set by Render: the commit. | no | polar@server | starts | server/polar/observability/memory_profile.py:23 | no |  |  |  |
| RENDER_CPU_COUNT | Set by Render: the processors. | no | polar@server | starts | server/polar/worker/_memory.py:25 | no |  |  |  |
| HOSTNAME | Host name in the memory profiles. | no | polar@server | starts | server/polar/observability/memory_profile.py:20 | no |  |  |  |
| VERCEL | Set by Vercel: the code runs there. | no | polar@server, web | starts, prepares, release | server/polar/config.py:57 | no |  |  |  |
| VERCEL_URL | Set by Vercel: the address of the deployment. | no | polar@server, web | starts, builds, release | server/polar/config.py:695 | no |  |  |  |
| VERCEL_PROJECT_PRODUCTION_URL | Set by Vercel: the production address. | no | polar@server | starts, release | server/polar/config.py:701 | no |  |  |  |
| VERCEL_BRANCH_URL | Set by Vercel: the address of the branch. | no | polar@server | starts, release | server/polar/config.py:713 | no |  |  |  |
| VERCEL_ENV | Set by Vercel: the kind of deployment. | no | polar@server, web | starts, builds, tests, release | server/polar/config.py:704 | no |  | `[{"where": "ci", "at": ".github/workflows/test_client.yaml:53", "how": "literal"}]` |  |
| OPENAI_API_KEY | Key used by the evaluation script. | yes | polar@server | tests | server/polar/organization_review/eval/optimize.py:287 | no |  |  | optimization of the review prompt |
| LOAD_TEST_API_TOKEN | Token of the load tests. | yes | polar@server | tests | server/scripts/loadtest_setup.py:152 | no |  |  |  |
| LOAD_TEST_EVENT_EXTERNAL_CUSTOMER_IDS | Customers of the load tests. | no | polar@server | tests | server/load_tests/config.py:29 | no |  |  |  |
| LOAD_TEST_EVENT_BATCH_SIZE | Events of a batch. | no | polar@server | tests | server/load_tests/config.py:41 | no | server/load_tests/config.py:41 |  |  |
| LOAD_TEST_CHECKOUT_CREATE_THRESHOLD | Threshold of a load test. | no | polar@server | tests | server/load_tests/config.py:45 | no | server/load_tests/config.py:45 |  |  |
| LOAD_TEST_CHECKOUT_CONFIRM_THRESHOLD | Threshold of a load test. | no | polar@server | tests | server/load_tests/config.py:48 | no | server/load_tests/config.py:48 |  |  |
| LOAD_TEST_LIST_THRESHOLD | Threshold of a load test. | no | polar@server | tests | server/load_tests/config.py:50 | no | server/load_tests/config.py:50 |  |  |
| LOAD_TEST_EVENT_INGEST_THRESHOLD | Threshold of a load test. | no | polar@server | tests | server/load_tests/config.py:52 | no | server/load_tests/config.py:52 |  |  |
| MINIO_API_PORT | Published port of MinIO. | no |  | prepares | server/docker-compose.yml:45 | no | server/docker-compose.yml:45 |  |  |
| MINIO_CONSOLE_PORT | Published port of the MinIO console. | no |  | prepares | server/docker-compose.yml:46 | no | server/docker-compose.yml:46 |  |  |
| PROMETHEUS_PORT | Published port of Prometheus. | no |  | prepares | server/docker-compose.yml:80 | no | server/docker-compose.yml:80 |  |  |
| GRAFANA_PORT | Published port of Grafana. | no |  | prepares | server/docker-compose.yml:96 | no | server/docker-compose.yml:96 |  |  |
| TINYBIRD_PORT | Published port of Tinybird. | no |  | prepares | server/docker-compose.yml:113 | no | server/docker-compose.yml:113 |  |  |
| TINYBIRD_ADMIN_PORT | Published port of the ClickHouse interface. | no |  | prepares | server/docker-compose.yml:114 | no | server/docker-compose.yml:114 |  |  |
| LOCALSTACK_PORT | Published port of LocalStack. | no |  | prepares | server/docker-compose.yml:133 | no | server/docker-compose.yml:133 |  |  |
| LOCALSTACK_DEBUG | Debug of LocalStack. | no |  | prepares | server/docker-compose.yml:136 | no | server/docker-compose.yml:136 |  |  |
| LAMBDA_DOCKER_NETWORK | Network of the local Lambda containers. | no |  | prepares | server/docker-compose.yml:141 | no | server/docker-compose.yml:141 |  |  |
| LAMBDA_KEEPALIVE_MS | Life of the local Lambda containers. | no |  | prepares | server/docker-compose.yml:142 | no | server/docker-compose.yml:142 |  |  |
| POLAR_DOCKER_INSTANCE | Number of the development stack. | no |  | starts | dev/docker/docker-compose.dev.yml:27 | no | dev/docker/docker-compose.dev.yml:27 | `[{"where": "template", "at": "dev/docker/.env.docker.template:9", "how": "literal"}]` |  |
| API_PORT | Published port of the API. | no |  | starts | dev/docker/docker-compose.dev.yml:98 | no | dev/docker/docker-compose.dev.yml:98 |  |  |
| WEB_PORT | Published port of the web app. | no |  | starts | dev/docker/docker-compose.dev.yml:168 | no | dev/docker/docker-compose.dev.yml:168 |  |  |
| POLAR_PROMETHEUS_REMOTE_WRITE_URL | Passed to the containers; no setting of the server has this name. | no |  | starts | dev/docker/docker-compose.dev.yml:72 | no | dev/docker/docker-compose.dev.yml:72 | `[{"where": "template", "at": "dev/docker/.env.docker.template:39", "how": "literal"}]` |  |
| DEV_CLI_NO_ANALYTICS | Turns the analytics of the dev CLI off. | no | dev/cli | starts | dev/cli/analytics.py:39 | no |  |  |  |
| DEV_CLI_ANALYTICS_URL | Address of the analytics of the dev CLI. | no | dev/cli | starts | dev/cli/analytics.py:44 | no | dev/cli/analytics.py:44 |  |  |
| NEXT_PUBLIC_API_URL | Address of the API for the browser. | no | web | starts, builds, tests, release | clients/apps/web/src/utils/config.ts:9 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:1", "how": "literal"}, {"where": "env file", "at": "clients/apps/web/.env.test", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:144", "how": "reference"}, {"where": "deployment", "at": "vercel.toml:110", "how": "literal"}]` |  |
| POLAR_API_URL | Address of the API for the server side of the web app, and for the CLI. | no | web, @polar-sh/cli | starts, release | clients/apps/web/src/utils/client/index.ts:83 | no |  | `[{"where": "compose", "at": "dev/docker/docker-compose.dev.yml:151", "how": "literal"}, {"where": "deployment", "at": "vercel.toml:19", "how": "reference"}]` |  |
| NEXT_PUBLIC_FRONTEND_BASE_URL | Address of the web app. | no | web | starts, builds, tests | clients/apps/web/src/utils/config.ts:8 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:2", "how": "literal"}, {"where": "env file", "at": "clients/apps/web/.env.test", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:145", "how": "reference"}]` |  |
| NEXT_PUBLIC_SANDBOX_FRONTEND_BASE_URL | Address of the sandbox. | no | web | starts, builds | clients/apps/web/src/utils/config.ts:20 | no |  |  |  |
| NEXT_PUBLIC_BACKOFFICE_URL | Address of the backoffice. | no | web | starts, builds | clients/apps/web/src/components/Impersonation/ImpersonationBanner.tsx:35 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:3", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:146", "how": "reference"}]` |  |
| NEXT_PUBLIC_ENVIRONMENT | Name of the environment. | no | web | starts, builds | clients/apps/web/src/utils/config.ts:3 | no |  |  |  |
| NEXT_PUBLIC_VERCEL_ENV | Kind of deployment, for the browser. | no | web | starts, builds | clients/apps/web/src/utils/config.ts:5 | no |  |  |  |
| NEXT_PUBLIC_VERCEL_GIT_COMMIT_SHA | Commit, for the browser. | no | web | builds | clients/apps/web/src/utils/client/index.ts:37 | no |  |  |  |
| NEXT_PUBLIC_POLAR_VERCEL_SERVICES_ENABLED | Deployment as Vercel services. | no | web | builds, release | clients/apps/web/next.config.mjs:12 | no |  | `[{"where": "deployment", "at": "vercel.toml:105", "how": "literal"}]` |  |
| NEXT_IMAGE_UNOPTIMIZED | Serves images as they are. | no | web | builds, release | clients/apps/web/next.config.mjs:66 | no |  | `[{"where": "deployment", "at": "vercel.toml:108", "how": "literal"}]` |  |
| NEXT_PUBLIC_STRIPE_KEY | Publishable key of Stripe. | no | web | starts, builds | clients/apps/web/src/app/(embed)/embed/payment-method/PaymentMethodForm.tsx:96 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:4", "how": "literal"}, {"where": "template", "at": "server/.env.template:51", "how": "literal"}]` | card forms |
| NEXT_PUBLIC_GITHUB_APP_NAMESPACE | Name of the GitHub App; no source file of the web app reads it. | no | web | builds | clients/turbo.json:21 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:5", "how": "literal"}, {"where": "template", "at": "server/.env.template:52", "how": "literal"}]` |  |
| NEXT_PUBLIC_TURNSTILE_SITE_KEY | Site key of Turnstile. | no | web | starts, builds | clients/apps/web/src/hooks/useTurnstile.ts:35 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:6", "how": "literal"}, {"where": "template", "at": "server/.env.template:53", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:147", "how": "literal"}]` | bot check at sign-in |
| NEXT_PUBLIC_APPLE_DOMAIN_ASSOCIATION | Text of the domain association file. | no | web | starts, builds | clients/apps/web/src/utils/config.ts:17 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:7", "how": "literal"}]` | Apple Pay |
| NEXT_PUBLIC_GOOGLE_ANALYTICS_ID | Property of Google Analytics. | no | web | starts, builds | clients/apps/web/src/utils/config.ts:13 | no |  |  | Google Analytics |
| NEXT_PUBLIC_SENTRY_DSN | Address of the error tracker, public. | no | web | starts, builds | clients/apps/web/src/utils/config.ts:14 | no |  |  | error tracking |
| NEXT_PUBLIC_POSTHOG_TOKEN | Public token of PostHog. | no | web | starts, builds | clients/apps/web/src/utils/config.ts:15 | no |  |  | product analytics |
| NEXT_PUBLIC_CHECKOUT_EMBED_SCRIPT_SRC | Address of the embedding script. | no | web | starts, builds | clients/apps/web/src/utils/config.ts:23 | no |  |  |  |
| POLAR_AUTH_COOKIE_KEY | Name of the session cookie. | no | web | starts, builds, release | clients/apps/web/src/utils/config.ts:10 | no |  | `[{"where": "deployment", "at": "terraform/modules/backend_environment/main.tf:85", "how": "reference"}]` |  |
| POLAR_AUTH_MCP_COOKIE_KEY | Name of the cookie of the product assistant. | no | web | starts | clients/apps/web/src/utils/config.ts:12 | no |  |  |  |
| S3_PUBLIC_IMAGES_BUCKET_PROTOCOL | Protocol of the public images. | no | web | starts, builds | clients/apps/web/next.config.mjs:70 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:8", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:156", "how": "literal"}]` |  |
| S3_PUBLIC_IMAGES_BUCKET_HOSTNAME | Host of the public images. | no | web | starts, builds, release | clients/apps/web/next.config.mjs:69 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:9", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:157", "how": "literal"}, {"where": "deployment", "at": "terraform/production/vercel.tf:72", "how": "literal"}]` |  |
| S3_PUBLIC_IMAGES_BUCKET_PORT | Port of the public images. | no | web | starts, builds | clients/apps/web/next.config.mjs:72 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:10", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:158", "how": "literal"}]` |  |
| S3_PUBLIC_IMAGES_BUCKET_PATHNAME | Path of the public images. | no | web | starts, builds, release | clients/apps/web/next.config.mjs:204 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:11", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:159", "how": "literal"}, {"where": "deployment", "at": "terraform/production/vercel.tf:74", "how": "literal"}]` |  |
| S3_UPLOAD_ORIGINS | Addresses the browser may upload to. | no | web | starts, builds | clients/apps/web/src/csp.mjs:27 | no |  | `[{"where": "template", "at": "clients/apps/web/.env.template:12", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.dev.yml:160", "how": "literal"}]` |  |
| PYDANTIC_AI_GATEWAY_API_KEY | Key of the model gateway; the translation script needs it. | yes | web, @polar-sh/i18n | starts, prepares | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/page.tsx:16 | no |  | `[{"where": "template", "at": "clients/packages/i18n/.env.template:4", "how": "literal"}, {"where": "ci", "at": ".github/workflows/i18n_translate.yml:47", "how": "secret"}]` | assistants of the web app |
| GRAM_API_KEY | Key of Gram. | yes | web | starts | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/page.tsx:15 | no |  |  | product assistant |
| GRAM_API_URL | API address given to Gram; the address of the API stands in for it. | no | web | starts | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:284 | no | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/chat/route.ts:284 |  |  |
| MCP_OAUTH2_CLIENT_ID | OAuth client of the assistant. | no | web | starts | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/page.tsx:13 | no |  |  | product assistant |
| MCP_OAUTH2_CLIENT_SECRET | Secret of that client. | yes | web | starts | clients/apps/web/src/app/(main)/dashboard/[organization]/(header)/products/new/ai/page.tsx:14 | no |  |  | product assistant |
| MINTLIFY_ASSISTANT_API_KEY | Key of Mintlify. | yes | web | starts | clients/apps/web/src/app/(main)/feedback/question/route.ts:112 | no |  |  | answers from the documentation |
| ATTIO_API_KEY | Key of Attio. | yes | web | starts | clients/apps/web/src/app/api/design-partner/route.ts:96 | no |  |  | program applications |
| ATTIO_DESIGN_PARTNER_LIST_ID | List of the design partners. | no | web | starts | clients/apps/web/src/app/api/design-partner/route.ts:105 | no |  |  | program applications |
| ATTIO_STARTUP_LIST_ID | List of the startups. | no | web | starts | clients/apps/web/src/app/api/startup-program/route.ts:105 | no |  |  | program applications |
| SENTRY_AUTH_TOKEN | Token of the error tracker. | yes | web, @polar-sh/app | builds, release | clients/turbo.json:61 | no |  | `[{"where": "template", "at": "clients/apps/app/.env.template:2", "how": "empty"}, {"where": "ci", "at": ".github/workflows/deploy-environment.yml:112", "how": "secret"}]` | upload of source maps |
| SENTRY_ORG | Organization of the error tracker. | no | web | builds, release | clients/turbo.json:29 | no |  | `[{"where": "ci", "at": ".github/workflows/deploy-environment.yml:113", "how": "secret"}]` |  |
| E2E_API_URL | API of the checkout tests. | no | web | tests | clients/apps/web/e2e/utils/constants.ts:2 | no | clients/apps/web/e2e/utils/constants.ts:2 | `[{"where": "ci", "at": ".github/workflows/test_e2e.yaml:24", "how": "literal"}]` |  |
| E2E_ORG_TOKEN | Token of the organization of the checkout tests. | yes | web | tests | clients/apps/web/e2e/utils/constants.ts:5 | yes |  | `[{"where": "template", "at": "clients/apps/web/.env.template:13", "how": "empty"}, {"where": "template", "at": "dev/secrets.env.template:36", "how": "empty"}, {"where": "ci", "at": ".github/workflows/test_e2e.yaml:27", "how": "secret"}]` |  |
| E2E_HEADED | Shows the browser of the checkout tests. | no | web | tests | clients/apps/web/e2e/utils/constants.ts:19 | no |  | `[{"where": "script", "at": "clients/apps/web/package.json:16", "how": "literal"}]` |  |
| CI | Set by CI: one worker and two retries. | no | web | tests | clients/apps/web/vitest.e2e.config.ts:17 | no |  |  |  |
| TURBO_TEAM | Team of the Turborepo cache. | no | polar@server | tests, builds | .github/workflows/test_client.yaml:52 | no |  | `[{"where": "ci", "at": ".github/workflows/test_client.yaml:52", "how": "variable"}]` |  |
| TURBO_TOKEN | Token of the Turborepo cache. | yes | polar@server | tests, builds | .github/workflows/test_client.yaml:51 | no |  | `[{"where": "ci", "at": ".github/workflows/test_client.yaml:51", "how": "secret"}]` |  |
| EXPO_PUBLIC_POLAR_SERVER_URL | Address of the API for the mobile app. | no | @polar-sh/app | starts, builds | clients/apps/app/auth/oauthConfig.ts:24 | no |  | `[{"where": "template", "at": "clients/apps/app/.env.template:1", "how": "literal"}]` |  |
| EXPO_WIDGET_BUILD | Builds the widget. | no | @polar-sh/app | prepares | clients/apps/app/app.config.js:1 | no |  | `[{"where": "script", "at": "clients/apps/app/package.json:23", "how": "literal"}]` |  |
| EXPO_NO_GIT_STATUS | Read by Expo: no check of the repository. | no | @polar-sh/app | prepares | clients/apps/app/package.json:23 | no |  | `[{"where": "script", "at": "clients/apps/app/package.json:23", "how": "literal"}]` |  |
| POLAR_LOCAL_API_URL | Address of the local API. | no | mcp | starts | clients/apps/mcp/cloudflare.config.ts:10 | no | clients/apps/mcp/cloudflare.config.ts:10 |  |  |
| POSTHOG_PROJECT_KEY | Public key of PostHog. | no | mcp | starts, release | clients/apps/mcp/cloudflare.config.ts:25 | no | clients/apps/mcp/cloudflare.config.ts:25 |  |  |
| POLAR_CHECKOUT_EMBED_SCRIPT_ALLOWED_ORIGINS | Origins the embedding script trusts. | no | @polar-sh/checkout | builds, release | clients/packages/checkout/tsdown.config.ts:4 | no |  | `[{"where": "ci", "at": ".github/workflows/release_packages.yml:54", "how": "literal"}]` |  |
| POLAR_SKIP_DTS | Builds without type declarations. | no | @polar-sh/client, @polar-sh/currency, @polar-sh/i18n, @polar-sh/orbit, @polar-sh/ui, @polar-sh/checkout | builds | clients/packages/client/tsdown.config.ts:8 | no |  |  |  |
| POLAR_ACCESS_TOKEN | Access token of an organization; the demo app and the example need it. | yes | @polar-sh/cli, demo-app, example | starts | clients/packages/cli/src/services/auth.ts:44 | no |  | `[{"where": "template", "at": "clients/adapters/better-auth/example/.env.template:3", "how": "empty"}, {"where": "ci", "at": ".github/workflows/demo_config_plan.yaml:56", "how": "secret"}]` |  |
| POLAR_ENVIRONMENT | Environment the CLI talks to. | no | @polar-sh/cli | starts | clients/packages/cli/src/services/auth.ts:68 | no |  | `[{"where": "ci", "at": ".github/workflows/demo_config_plan.yaml:55", "how": "literal"}]` |  |
| POLAR_PREVIEW | Turns preview commands on. | no | @polar-sh/cli | starts | clients/packages/cli/src/cli.ts:29 | no |  | `[{"where": "ci", "at": ".github/workflows/demo_config_plan.yaml:54", "how": "literal"}]` |  |
| POLAR_DASHBOARD_URL | Address of the dashboard for the CLI. | no | @polar-sh/cli | starts | clients/packages/cli/src/services/api.ts:69 | no |  |  |  |
| POLAR_CLI_TELEMETRY_OPTOUT | Turns the telemetry of the CLI off. | no | @polar-sh/cli | tests, starts, release | .github/workflows/test_client.yaml:200 | no |  | `[{"where": "ci", "at": ".github/workflows/test_client.yaml:200", "how": "literal"}]` |  |
| POLAR_CLI_BUILD | Constant of the compiled CLI, given with --define. | no | @polar-sh/cli | builds | clients/packages/cli/src/services/telemetry.ts:41 | no |  | `[{"where": "ci", "at": ".github/workflows/test_client.yaml:196", "how": "literal"}]` |  |
| BETTER_AUTH_SECRET | Secret of Better Auth; the library reads it. | yes | example | starts | clients/adapters/better-auth/example/.env.template:1 | yes |  | `[{"where": "template", "at": "clients/adapters/better-auth/example/.env.template:1", "how": "empty"}]` |  |
| BETTER_AUTH_URL | Address of the example; the library reads it. | no | example | starts | clients/adapters/better-auth/example/.env.template:2 | no |  | `[{"where": "template", "at": "clients/adapters/better-auth/example/.env.template:2", "how": "empty"}]` |  |
| POLAR_WEBHOOK_SECRET | Secret of the webhooks of the example. | yes | example | starts | clients/adapters/better-auth/example/src/lib/auth.ts:51 | no |  | `[{"where": "template", "at": "clients/adapters/better-auth/example/.env.template:4", "how": "empty"}]` | webhooks of the example |
| E2E_REDIS_URL | Redis of the scenarios; without it the harness starts its own. | no | polar-sdk-e2e | tests | sdk/e2e/harness.py:238 | no |  | `[{"where": "ci", "at": ".github/workflows/test_sdk.yaml:45", "how": "literal"}]` |  |
| REDIS_URL | Redis of the metering helpers of the SDK. | no | polar-sdk | starts | sdk/generator/python/template/polar/metering/__init__.py:454 | no |  |  |  |
| TAILSCALE_AUTHKEY | Key that joins the private network. | yes | infra/tailscale | starts | infra/tailscale/render.yaml:7 | yes |  |  |  |
| ADVERTISE_ROUTES | Networks the router announces. | no | infra/tailscale | starts | infra/tailscale/render.yaml:9 | no |  | `[{"where": "deployment", "at": "infra/tailscale/render.yaml:10", "how": "literal"}]` |  |
| POSTGRES_USER | User the Postgres image creates. | no |  | tests, prepares | server/docker-compose.yml:16 | yes |  | `[{"where": "compose", "at": "server/docker-compose.yml:16", "how": "reference"}, {"where": "compose", "at": "dev/docker/docker-compose.shared.yml:16", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test_server.yaml:403", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password the Postgres image sets. | yes |  | tests, prepares | server/docker-compose.yml:17 | yes |  | `[{"where": "compose", "at": "server/docker-compose.yml:17", "how": "reference"}, {"where": "compose", "at": "dev/docker/docker-compose.shared.yml:17", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test_server.yaml:404", "how": "literal"}]` |  |
| POSTGRES_DB | Database the Postgres image creates. | no |  | tests, prepares | server/docker-compose.yml:18 | no |  | `[{"where": "compose", "at": "server/docker-compose.yml:18", "how": "reference"}, {"where": "compose", "at": "dev/docker/docker-compose.shared.yml:18", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test_server.yaml:405", "how": "literal"}]` |  |
| MINIO_ROOT_USER | User the MinIO image creates. | no |  | prepares | server/docker-compose.yml:50 | yes |  | `[{"where": "compose", "at": "server/docker-compose.yml:50", "how": "reference"}, {"where": "compose", "at": "dev/docker/docker-compose.shared.yml:60", "how": "literal"}]` |  |
| MINIO_ROOT_PASSWORD | Password the MinIO image sets. | yes |  | prepares | server/docker-compose.yml:51 | yes |  | `[{"where": "compose", "at": "server/docker-compose.yml:51", "how": "reference"}, {"where": "compose", "at": "dev/docker/docker-compose.shared.yml:61", "how": "literal"}]` |  |
| GF_SECURITY_ADMIN_PASSWORD | Password of the local Grafana. | yes |  | prepares | server/docker-compose.yml:103 | no |  | `[{"where": "compose", "at": "server/docker-compose.yml:103", "how": "literal"}, {"where": "compose", "at": "dev/docker/docker-compose.shared.yml:140", "how": "literal"}]` |  |
| WEB_CONCURRENCY | Processes of the API; uvicorn reads it. | no | polar@server | starts, release | terraform/modules/render_service/main.tf:220 | no |  | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:220", "how": "reference"}]` |  |
| FORWARDED_ALLOW_IPS | Proxies whose headers are trusted; uvicorn reads it. | no | polar@server | starts, release | terraform/modules/render_service/main.tf:221 | no |  | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:221", "how": "reference"}, {"where": "dockerfile", "at": "dev/docker/Dockerfile.api.dev:35", "how": "literal"}]` |  |
| dramatiq_prom_host | Host of the health and metrics server of the worker. | no | polar@server | starts | server/polar/worker/_health.py:37 | no | server/polar/worker/_health.py:37 |  |  |
| dramatiq_prom_port | Port of the health and metrics server of the worker. | no | polar@server | starts, release | server/polar/worker/_health.py:38 | no | server/polar/worker/_health.py:38 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:260", "how": "reference"}]` |  |
| SERVICE_NAME | Name of the service in the traces. | no | polar@server | starts, release | server/polar/logfire.py:164 | no | server/polar/logfire.py:164 | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:259", "how": "reference"}]` |  |
| RENDER | Set by Render: the code runs there. | no | polar@server | starts | server/polar/logfire.py:155 | no |  |  |  |
| RENDER_SERVICE_NAME | Set by Render: the service. | no | polar@server | starts | server/polar/logfire.py:155 | no |  |  |  |
| TS_AUTHKEY | Key with which the private backoffice joins the network. | yes | polar@server | release | server/docker/run_private_backoffice.sh:6 | yes |  | `[{"where": "deployment", "at": "terraform/modules/render_service/backoffice.tf:98", "how": "secret"}]` |  |
| CLOUDFLARE_API_TOKEN | Token of the certificates of the private backoffice. | yes | polar@server | release | server/docker/run_private_backoffice.sh:7 | yes |  | `[{"where": "deployment", "at": "terraform/modules/render_service/backoffice.tf:107", "how": "secret"}]` |  |
| PGSSLMODE | Encryption of the database connection, read by the driver. | no | polar@server | release | terraform/modules/render_service/main.tf:144 | no |  | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:144", "how": "reference"}]` |  |
| PGSSLROOTCERT | Certificate of the database, read by the driver. | no | polar@server | release | terraform/modules/render_service/main.tf:147 | no |  | `[{"where": "deployment", "at": "terraform/modules/render_service/main.tf:147", "how": "reference"}]` |  |
| AWS_ROLE_ARN | Role the AWS library takes on Render. | no | polar@server | release | terraform/modules/render_service/variables.tf:180 | no |  | `[{"where": "deployment", "at": "terraform/modules/render_service/variables.tf:180", "how": "reference"}]` |  |
| SENTRY_PROJECT | Project of the error tracker. | no | web | builds, release | clients/turbo.json:28 | no |  | `[{"where": "deployment", "at": "terraform/modules/vercel/main.tf:42", "how": "reference"}]` |  |
| RENDER_API_TOKEN | Token that deploys on Render. | yes |  | release | .github/workflows/deploy-environment.yml:104 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy-environment.yml:104", "how": "secret"}]` |  |
| VERCEL_TOKEN | Token that deploys on Vercel. | yes |  | release | .github/workflows/deploy-environment.yml:135 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy-environment.yml:135", "how": "secret"}]` |  |
| VERCEL_ORG_ID | Team on Vercel. | no |  | release | .github/workflows/deploy-environment.yml:136 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy-environment.yml:136", "how": "secret"}]` |  |
| VERCEL_PROJECT_ID | Project on Vercel. | no |  | release | .github/workflows/deploy-environment.yml:137 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy-environment.yml:137", "how": "secret"}]` |  |
| MACOS_CERTIFICATE_P12_BASE64 | Signing certificate of the macOS binary. | yes | @polar-sh/cli | release | .github/workflows/release_cli.yml:125 | yes |  | `[{"where": "ci", "at": ".github/workflows/release_cli.yml:125", "how": "secret"}]` |  |
| MACOS_CERTIFICATE_PASSWORD | Password of that certificate. | yes | @polar-sh/cli | release | .github/workflows/release_cli.yml:126 | yes |  | `[{"where": "ci", "at": ".github/workflows/release_cli.yml:126", "how": "secret"}]` |  |
| MACOS_SIGNING_IDENTITY | Identity that signs. | no | @polar-sh/cli | release | .github/workflows/release_cli.yml:127 | yes |  | `[{"where": "ci", "at": ".github/workflows/release_cli.yml:127", "how": "secret"}]` |  |
| APP_STORE_CONNECT_API_KEY_P8 | Key that notarizes the macOS binary. | yes | @polar-sh/cli | release | .github/workflows/release_cli.yml:128 | yes |  | `[{"where": "ci", "at": ".github/workflows/release_cli.yml:128", "how": "secret"}]` |  |
| APP_STORE_CONNECT_API_KEY_ID | Identifier of that key. | no | @polar-sh/cli | release | .github/workflows/release_cli.yml:129 | yes |  | `[{"where": "ci", "at": ".github/workflows/release_cli.yml:129", "how": "secret"}]` |  |
| APP_STORE_CONNECT_ISSUER_ID | Issuer of that key. | no | @polar-sh/cli | release | .github/workflows/release_cli.yml:130 | yes |  | `[{"where": "ci", "at": ".github/workflows/release_cli.yml:130", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| polar@clients | Sign in | form | Page( | A merchant signs in with a code sent by e-mail; locally the code is written in the log. | clients/apps/web/src/app/(main)/auth/email-otp/page.tsx:12 | server/polar/auth/endpoints.py:255 | `{"from": "seed", "env": [], "at": "server/scripts/seeds_load.py:1688", "user": "admin@polar.sh", "documented_in": "dev/cli/commands/seed.py:67"}` | Product creation, Refund, Payout, Organization review |  |
| polar@clients | Sign in | form | Page( | A new person gets an account at the first sign-in with a code. | clients/apps/web/src/app/(main)/auth/email-otp/page.tsx:12 | server/polar/auth/endpoints.py:255 | `{"from": "registration", "env": [], "at": "server/polar/user/service.py:77"}` | Organization creation |  |
| polar@clients | Sign in | external provider | /v1/auth/github/authorize | A merchant signs in with GitHub. | clients/apps/web/src/utils/auth.ts:16 | server/polar/auth/oauth2/router.py:92 | `{"from": "external", "env": ["POLAR_GITHUB_CLIENT_ID", "POLAR_GITHUB_CLIENT_SECRET"], "at": "server/polar/config.py:283"}` | External provider sign-in | GitHub OAuth |
| polar@clients | Sign in | external provider | /v1/auth/google/authorize | A merchant signs in with Google. | clients/apps/web/src/utils/auth.ts:28 | server/polar/auth/oauth2/router.py:92 | `{"from": "external", "env": ["POLAR_GOOGLE_CLIENT_ID", "POLAR_GOOGLE_CLIENT_SECRET"], "at": "server/polar/config.py:303"}` | External provider sign-in | Google OAuth |
| polar@clients | Sign in | external provider | /v1/auth/apple/authorize | A merchant signs in with Apple. | clients/apps/web/src/utils/auth.ts:40 | server/polar/auth/oauth2/router.py:92 | `{"from": "external", "env": ["POLAR_APPLE_CLIENT_ID", "POLAR_APPLE_KEY_VALUE"], "at": "server/polar/config.py:317"}` | External provider sign-in | Sign in with Apple |
| polar@clients | Sign in | external provider | Page( | A member signs in with the provider of the organization; DEVELOPMENT.md shows a mock provider in a container. | clients/apps/web/src/app/(main)/auth/sso/[slug]/page.tsx:17 | server/polar/auth/sso/endpoints.py:190 | `{"from": "external", "env": [], "at": "server/polar/sso/endpoints.py:112"}` | Organization single sign-on | Organization identity provider |
| polar@clients | Portal sign in | form | Page( | A customer opens the portal with a code sent by e-mail. | clients/apps/web/src/app/(main)/[organization]/portal/request/page.tsx:47 | server/polar/customer_portal/auth/endpoints.py:137 | `{"from": "seed", "env": [], "at": "server/scripts/seeds_load.py:2139"}` | Subscription change by the customer, Invoice generation |  |
| polar@clients | Mobile sign in | external provider | useAuthRequest | The mobile app signs in through Polar's own OAuth screen, with a merchant's account. | clients/apps/app/hooks/oauth.ts:32 | server/polar/oauth2/endpoints/oauth2.py:249 | `{"from": "seed", "env": [], "at": "server/scripts/seeds_load.py:1688", "user": "admin@polar.sh"}` | Mobile sign-in |  |
| polar@clients | CLI sign in | external provider | /oauth2/authorize | The CLI signs in through Polar's own OAuth screen in the browser. | clients/packages/cli/src/services/oauth.ts:28 | server/polar/oauth2/endpoints/oauth2.py:249 | `{"from": "seed", "env": [], "at": "server/scripts/seeds_load.py:1688", "user": "admin@polar.sh"}` | CLI sign-in, Catalogue as code, Local webhook listening |  |
| polar@clients | CLI sign in | token | POLAR_ACCESS_TOKEN | The CLI uses an organization access token from the environment. | clients/packages/cli/src/services/auth.ts:44 | server/polar/auth/middlewares.py:165 | `{"from": "registration", "env": ["POLAR_ACCESS_TOKEN"], "at": "server/polar/organization_access_token/endpoints.py:67"}` | starts of @polar-sh/cli |  |
| polar@server |  | token | get_auth_subject | A server calls the API with an organization access token made in the dashboard. | server/polar/auth/middlewares.py:133 | server/polar/auth/middlewares.py:165 | `{"from": "registration", "env": [], "at": "server/polar/organization_access_token/endpoints.py:67"}` | Usage event ingestion, Checkout creation by the merchant's server |  |
| polar@server | Backoffice sign in | external provider | backoffice:auth | The staff signs in to the backoffice with a Google account of the company's domain. | server/polar/backoffice/auth/endpoints.py:39 | server/polar/backoffice/auth/endpoints.py:122 | `{"from": "external", "env": ["POLAR_BACKOFFICE_GOOGLE_CLIENT_ID", "POLAR_BACKOFFICE_GOOGLE_CLIENT_SECRET", "POLAR_BACKOFFICE_GOOGLE_HOSTED_DOMAIN"], "at": "server/polar/config.py:155"}` | Backoffice sign-in, Organization approval, Impersonation | Google OAuth |
| mcp |  | external provider | getOAuthProtectedResourceMetadataUrl | An MCP client gets a token from Polar's OAuth server; the API checks it. | clients/apps/mcp/src/index.ts:125 | server/polar/auth/middlewares.py:133 | `{"from": "seed", "env": [], "at": "server/scripts/seeds_load.py:1688", "user": "admin@polar.sh"}` | Assistant tool call |  |
| web |  | token | E2E_ORG_TOKEN | The checkout tests create products and checkouts with an organization token that dev e2e setup prepares. | clients/apps/web/e2e/utils/constants.ts:5 | server/polar/auth/middlewares.py:165 | `{"from": "seed", "env": ["E2E_ORG_TOKEN"], "at": "dev/cli/commands/e2e.py:33"}` | tests of web |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the generated code of the SDKs (168 files in sdk/python/polar, 173 in sdk/typescript/src, 131 in sdk/cli-commands/src) is one node, not mapped by service | generated from the OpenAPI document |
| the files of three manifests under sdk/generator (template) are templates of the generated packages | they become sdk/python, sdk/typescript and sdk/cli-commands; they are not packages of their own that run |
| server/migrations/versions (190 files) is inside the Postgres node, one migration per file not listed | history of the schema |
| .agents, .claude, .zed and .vscode are not nodes | instructions and settings of editors and assistants |
| 39 of the 117 model files have an entity node; the others are join tables, sessions, codes, small records (wallets, seats, agents, campaigns, SSO connections) or part of a listed entity | the map stops at the data a person names |
| pledges and issue_rewards have models read only by the ledger and refund code; no route or job of their own was found | the files that name them are models, the transaction package and the payout service |
| which service of Render consumes which queue is declared in terraform/production/render.tf; the queue nodes here follow the product areas instead | one queue holds jobs of many areas |
| the event mover is a service in terraform/sandbox/render.tf and terraform/test/render.tf and not in terraform/production/render.tf | no start command names polar.event.mover among the production workers; why is not written |
| the GitHub Actions secrets, the Render environment groups and the Terraform Cloud variables hold the real values | outside the checkout |
| flows not drawn: seat invitation and claim, wallet top-up, slack workspace connection, domain verification, account deletion, identity verification, notification preferences, custom dashboards, startup program claim, search | the routes are listed in graph.json; they follow the same screen, route, entity path as the drawn ones |
| the arrow from the API to its own callback (Own plan notice) is Polar calling itself: in production the caller and the receiver are the same deployment | POLAR_API_URL and the webhook endpoint are configuration |

### Of the graph

| what | class |
| --- | --- |
| two modules have the same name, polar: the server (server/pyproject.toml) and the root of the pnpm workspace (clients/package.json); an entry point with module polar is always of the server | duplicate_name |
| 365 calls of the typed client are written in the web app, the mobile app and the checkout package; the routes list joins 191 calls (those and the plain fetches of the main flows), mostly one per method and path, and leaves the others out | not_enumerated |
| the 707 lines with a handler (onClick, onPress, form, handleSubmit) of the web app and the 58 of the mobile app are not listed as actions; the buttons of the backoffice, made by server code with tagflow and htmx, are not listed either | not_enumerated |
| 15 MDX pages (blog posts and legal pages) of the web app and 29 of the 30 pages of the design system site are not listed | not_enumerated |
| generated code: sdk/python/polar (168 files), sdk/typescript/src (173), sdk/cli-commands/src (131) and clients/packages/client/src/v1.ts are not mapped call by call | generated_code |
| the webhook messages that the API documents for merchants (get_webhook_routes in polar.webhook.webhooks) are documentation of outgoing calls, not routes of the server, and are not listed | not_a_route |
| every /v1 route is served in three API versions chosen by a header (2026-04, 2026-10, 2027-01); a route that has a second handler for a version is listed twice, with the field version | api_version |
| checkout routes answer also under /v1/checkouts/custom (server/polar/checkout/endpoints.py:538); those duplicates are not listed | duplicate_mount |
| the same API answers under /api on the origin of the web app in the Vercel services deployment (vercel.toml:51) | duplicate_mount |
| the route that a checkout link has on its own host (buy.polar.sh) is the same handler mounted on a second application (server/polar/checkout_link/app.py:25) | duplicate_mount |
| backoffice routes are listed under /backoffice; with POLAR_BACKOFFICE_HOST they answer at the root of that host (server/polar/app.py) | address_from_environment |
| the tables that have no entry in stores (about 80 of the 117 model files) are join tables, codes, sessions and small records | not_enumerated |
| the address of the API in every client is an environment variable, so a join holds by method and path | address_from_environment |
| server/tinybird and terraform have no package manifest; the folder of the data sources and the Terraform file stand for it | no_manifest |
| three manifests under sdk/generator (templates of the generated packages) are not modules: they hold placeholders and are copied | template |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| polar@clients | two modules are named polar: the server and the root of the pnpm workspace; root tells them apart | server/pyproject.toml:2 and clients/package.json:3 have the same name | not_established |
|  | the screens, the pages and the sub-screens of system.json have no entry of their own: they are reached through the start of their application | Web app, Mobile app, Backoffice and CLI each have one start | not_established |
| react-email-pkg | no test file | no test script and no test file under server/emails | no_tests |
| backoffice | the assets have no tests | no test script; the backoffice pages are tested by server/tests/backoffice | no_tests |
| @polar-sh/client | no test file | generated code | no_tests |
| @polar-sh/ui | no test file | no test script | no_tests |
| @polar-sh/cli-commands | no test file | generated code | no_tests |
| image-resizer | not started locally | a Lambda@Edge handler with no local runner declared | not_started |
| @polar-sh/app | no debug command | the debugger of Expo is opened from its terminal | no_debug |
| mcp | no debug command | the worker runs in the Cloudflare runtime | no_debug |
| react-email-pkg | no debug command | none declared | no_debug |
| @polar-sh/cli | no debug command | none declared | no_debug |
| @polar-sh/app | the Mobile app has no tests that drive a device | only jest | no_ui_tests |
| polar@server | the Backoffice has no tests that drive a browser | server/tests/backoffice calls the routes in the process | no_ui_tests |
| web | the screens of the Web app outside the Checkout page have no tests that drive a browser | the thirteen files of clients/apps/web/e2e are all about the checkout | no_ui_tests |
| @polar-sh/cli | the CLI has none | its tests run in the process | no_ui_tests |
| @polar-sh/app | the port of the Expo bundler | no file names it | port_not_declared |
| react-email-pkg | the port of the e-mail preview | no file names it | port_not_declared |
| polar@server | server/.env.testing is a committed file of values | its 20 names were read, its values were not | environment_file |
| web | clients/apps/web/.env.test is a committed file of values | its 2 names were read, its values were not | environment_file |
| polar@server | server/polar/config.py:132 holds a default of the signing secret | development default, refused outside development by the deployment's own value | secret_in_source |
| polar@server | server/polar/config.py:25 holds a development key set | default of POLAR_LOCAL_JWKS at line 136 | secret_in_source |
| polar@server | server/polar/config.py:222, 422, 435, 464 and 479 hold development defaults of the database, S3, encryption, download and MinIO secrets | development defaults | secret_in_source |
|  | dev/docker/docker-compose.shared.yml:17, 20, 61, 80, 84, 85 and 140 and server/docker-compose.yml:103 write passwords and keys of the local services | development values | secret_in_source |
|  | dev/docker/docker-compose.dev.yml:67 writes a Turnstile secret; its lines 24, 29, 42 and 43 take a variable for a credential of a local service | development values; the lines were not read, only that they hold a variable or not | secret_in_source |
| polar@server | about 60 settings of server/polar/config.py that are durations, limits, fees, retries, lists of words and pool timings (for example lines 93, 96, 112, 117 to 128, 159, 174, 179, 189, 194, 200, 215, 234, 235, 239, 276, 335, 427, 541 to 606, 660) are read as POLAR_ variables too and have no entry | each has a default in the code and no file of the project sets it | not_established |
| polar@server | TS_ACCEPT_DNS, TS_ENABLE_HEALTH_CHECK, TS_EXTRA_ARGS, TS_HOSTNAME, TS_LOCAL_ADDR_PORT, TS_SERVE_CONFIG, TS_STATE_DIR, TS_USERSPACE and PORT of terraform/modules/render_service/backoffice.tf have no entry | read by the Tailscale container helper and by Render, not by the project | not_established |
| web | which of the web app's variables terraform/modules/vercel/main.tf sets (lines 41 to 68) is not repeated in each set_in | the module names them; their values are Terraform variables | not_established |
|  | .github/workflows/test_server.yaml:404 and .github/workflows/test_sdk.yaml:44 write a value for the test database password and for a model key | values of the CI services; the lines were not read | secret_in_source |
| mcp | clients/apps/mcp/cloudflare.config.ts writes the public capture key of PostHog, and clients/apps/mcp/src/index.ts a domain challenge value | both are published values; their lines were not copied | secret_in_source |
| polar@server | the Backoffice asks for a Google account of one domain | server/polar/backoffice/auth/factor.py:57 refuses to work without the client and the domain | no_test_account |
| polar@server | paid checkouts, payouts, refunds and identity checks need a Stripe account in test mode | POLAR_STRIPE_SECRET_KEY is empty by default (server/polar/config.py:342) | external_account_required |
| web | the checkout tests need a running Polar connected to Stripe and an organization token | clients/apps/web/e2e/utils/constants.ts:5 | external_account_required |
| demo-app | the demo app needs an organization access token of Polar | clients/apps/demo-app/polar.ts:5 | external_account_required |
| @polar-sh/app | the store builds need an Expo account | clients/apps/app/package.json:15 | external_account_required |
| polar@server | server tasks lint, lint_check, lint_ast, lint_subquery, lint_org_scope, lint_types, db_reparent, check_migrations, clean, verify_github_app; workspace scripts lint, lint:fix, typecheck, format, format:check, knip, preinstall, release-packages | lint, format, checks and release | other_kind |
| react-email-pkg | clean, typecheck, format, lint | lint and format | other_kind |
| image-resizer | lint, lint_check, lint_types; the deployment with aws lambda update-function-code | lint and release | other_kind |
| web | copy-aup, format, format:check, lint:changed, typecheck | lint and format; copy-aup is in prepares through prebuild | other_kind |
| @polar-sh/app | test:watch, format, format:check, eas-build-pre-install, eas update --auto | watch mode, format and release | other_kind |
| @polar-sh/cli | docs:generate, docs:check, dev, typecheck, check, format, format:check, lint, npm:package, npm:publish | documentation, watch, lint and release | other_kind |
| @polar-sh/i18n | validate, typecheck, test:watch | checks and watch mode | other_kind |
| @polar-sh/sdk | fmt, fmt:check, lint, lint:fix, typecheck, prepare (which builds), npm publish | lint and release | other_kind |
| generator | lint, lint-check, release, release-pre and their dry runs | lint and release | other_kind |
| polar-docs | broken-links | link check | other_kind |
| polar-handbook | broken-links | link check | other_kind |
| terraform | terraform fmt -check -recursive -diff, tflint --init, tflint --recursive --format=compact, terraform init and plan of the drift check | format, lint and release | other_kind |
| dev/cli | uv run --with ruff ruff check . in CI; the other commands of the CLI (status, stop, reset, logs, killports, snap, switch, stripe) | lint and helpers | other_kind |
| mcp | typecheck and the deployment to Cloudflare | check and release | other_kind |
| polar@server | the other benchmark commands of the SDKs (.github/workflows/benchmark.yaml:168, 200, 253, 260) are variants of the bench and pytest commands listed | they differ only in the files they exclude | not_established |
| polar@server | the Tinybird preparation of CI (.github/workflows/test_server.yaml:499) is not written as a command | its lines handle a token and were not read | not_established |
|  | the values of the production, sandbox and test environments | they are in Terraform Cloud variable sets, AWS Secrets Manager, GitHub secrets and the Vercel project | outside_repository |
