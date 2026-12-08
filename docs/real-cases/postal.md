# Postal (`postal`)

Written by `python tests/references/case_pages.py` from the references in `examples/postal/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/postalserver/postal |
| commit | 7cd8bf8f2def2bca6cb857b41cb5ec39cd855dfc |
| licence | MIT |
| why | Open-source Ruby on Rails 8.1 mail delivery platform running three processes from one Bundler unit (Puma web UI + legacy HTTP API + click/open tracking middleware, NIO4R SMTP server, and multi-threaded worker with DB-locked scheduled tasks), backed by MariaDB/MySQL main and per-server MessageDB databases plus optional Rspamd, SpamAssassin, ClamAV, OIDC, Sentry, Graylog, and Prometheus. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 73 |
| flows | 25 |
| flow steps | 176 |
| modules | 1 |
| entry points | 365 |
| routes joined to callers | 51 |
| external calls | 20 |
| stores | 42 |
| declared commands | 35 |
| proposed commands | 2 |
| environment variables | 135 |
| of which secret | 7 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Postal | altro |  |  |  | Open-source mail delivery platform combining a Rails web UI and legacy HTTP API, an NIO4R SMTP server, and a multi-threaded background worker with scheduled tasks. | app, bin, config, db, docker/wait-for.sh, .github, lib, public, resource, script, spec, Gemfile, Gemfile.lock, Dockerfile, docker-compose.yml, Procfile.dev, Rakefile, config.ru | `[{"at": "README.md:3", "has": "complete and fully featured mail server"}, {"at": "Procfile.dev:1", "has": "bundle exec puma -C config/puma.rb"}]` |  |  |  |  |  |  |
| Web application | applicazione |  | Postal | Browser | Puma-hosted Rails 8.1 application serving the administration web UI, the legacy v1 JSON API, the click/open tracking Rack middleware, and the JWKS endpoint. | app/controllers, app/views, app/helpers, app/assets, app/mailers, config/routes.rb, config/puma.rb, config/application.rb, config/initializers, config.ru, lib/tracking_middleware.rb, public | `[{"at": "config/puma.rb:8", "has": "Postal::Config.web_server.default_port"}, {"at": "config/application.rb:20", "has": "class Application < Rails::Application"}]` |  |  |  |  |  |  |
| SMTP server | servizio o API |  | Postal |  | Event-driven NIO4R SMTP daemon accepting authenticated outgoing mail, routed incoming mail, and bounce messages, alongside an embedded health and Prometheus metrics server. | script/smtp_server.rb, app/lib/smtp_server, app/lib/received_header.rb, app/util/health_server.rb, app/util/has_prometheus_metrics.rb | `[{"at": "script/smtp_server.rb:13", "has": "SMTPServer::Server.new"}, {"at": "bin/postal:19", "has": "script/smtp_server.rb"}]` |  |  |  |  |  |  |
| Background worker | coda |  | Postal |  | Multi-threaded worker polling queued messages and webhook requests from MariaDB and electing a single tasks thread to run nine scheduled maintenance tasks. | script/worker.rb, app/lib/worker, app/lib/message_dequeuer.rb, app/lib/message_dequeuer, app/lib/dkim_header.rb, app/lib/dns_resolver.rb, app/lib/reply_separator.rb, app/lib/smtp_client, app/senders, app/services, app/scheduled_tasks, lib/postal/http.rb, lib/postal/http, lib/postal/message_inspection.rb, lib/postal/message_inspector.rb, lib/postal/message_inspectors, lib/postal/message_parser.rb, lib/postal/spam_check.rb, app/util/health_server.rb, app/util/has_prometheus_metrics.rb | `[{"at": "script/worker.rb:15", "has": "Worker::Process.new.run"}, {"at": "app/lib/worker/process.rb:27", "has": "JOBS = ["}]` |  |  |  |  |  |  |
| Main database | database |  | Postal | MariaDB | ActiveRecord MariaDB/MySQL schema storing organizations, mail servers, users, sessions, domains, credentials, routes, endpoints, queues, webhooks, IP pools, and worker locks. | config/database.yml, db/schema.rb, db/migrate, db/seeds.rb, app/models, lib/migration_waiter.rb | `[{"at": "config/database.yml:2", "has": "adapter: mysql2"}, {"at": "db/schema.rb:13", "has": "ActiveRecord::Schema[8.1].define"}]` |  |  |  |  |  |  |
| Message database | database |  | Postal | MariaDB | Per-mail-server MariaDB/MySQL databases dynamically provisioned by Postal to store messages, daily raw message tables, deliveries, clicks, loads, links, spam checks, suppressions, webhook history, and statistics. | lib/postal/message_db | `[{"at": "lib/postal/message_db/database.rb:275", "has": "database_name_prefix}-server-"}, {"at": "lib/postal/message_db/provisioner.rb:38", "has": "CREATE DATABASE"}]` |  |  |  |  |  |  |
| CLI and operational scripts | altro |  | Postal |  | Command-line wrappers and scripts for starting processes, initializing and upgrading main and per-server databases, creating global admin users, testing SMTP, and exporting configuration docs. | bin, script, lib/tasks, lib/postal/yaml_config_exporter.rb, lib/postal/helm_config_exporter.rb, app/util/user_creator.rb, resource, Rakefile | `[{"at": "bin/postal:13", "has": "case \"$1\" in"}, {"at": "lib/tasks/postal.rake:30", "has": "task update: :environment"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Postal |  | RSpec test suite covering models, senders, SMTP server client states, worker jobs, message dequeuer, tracking middleware, views, controllers, and legacy HTTP API endpoints. | spec | `[{"at": "spec/rails_helper.rb:32", "has": "RSpec.configure do"}, {"at": "bin/rspec:27", "has": "Gem.bin_path(\"rspec-core\", \"rspec\")"}]` |  |  |  |  |  |  |
| Container and deployment configuration | altro |  | Postal |  | Multi-stage Dockerfile (ci and full targets), Docker Compose test stack with MariaDB, Foreman Procfile.dev, wait-for container entrypoint, and example YAML configs. | Dockerfile, docker-compose.yml, Procfile.dev, docker/wait-for.sh, config/examples | `[{"at": "Dockerfile:1", "has": "FROM ruby:3.4.13-slim-bookworm AS base"}, {"at": "docker-compose.yml:2", "has": "postal:"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Postal |  | GitHub Actions workflows for CI image builds, test execution, release-please versioning, container image publishing, and stale issue closing. | .github, release-please-config.json, .release-please-manifest.json | `[{"at": ".github/workflows/ci.yml:2", "has": "name: CI"}, {"at": ".github/workflows/close.yml:1", "has": "Close stale issues and PRs"}]` |  |  |  |  |  |  |
| Sign-in and password reset | schermata |  | Web application | Browser | Login screen supporting local email/password credentials and optional OpenID Connect sign-in, password reset flow, session persistence banner, and logout. | app/views/sessions, app/controllers/sessions_controller.rb, app/assets/javascripts/application/elements/remembering.coffee | `[{"at": "app/views/sessions/new.html.haml:7", "has": "form_tag login_path"}, {"at": "config/routes.rb:92", "has": "get \"login\" => \"sessions#new\""}]` | GET /login, POST /login, DELETE /logout, GET /login/reset, POST /login/reset, GET /login/reset/:token, POST /login/reset/:token, GET /auth/oidc/callback, POST /persist, GET /ip |  |  |  |  |  |
| Organizations and servers overview | schermata |  | Web application | Browser | Organization switcher, mail server dashboard with Chartist throughput charts, queue viewer, and server settings, retention, spam, send-limit, and suspension screens. | app/views/organizations, app/views/servers, app/views/layouts, app/controllers/organizations_controller.rb, app/controllers/servers_controller.rb, app/controllers/concerns/within_organization.rb, app/assets/javascripts/application/elements/mail_graph.coffee, app/assets/javascripts/application/elements/searchable.coffee | `[{"at": "app/views/organizations/index.html.haml:4", "has": "Welcome to Postal"}, {"at": "app/controllers/servers_controller.rb:14", "has": "def show"}]` | GET /, GET /org/:org_permalink, GET /org/:org_permalink/settings, PATCH /org/:org_permalink/settings, GET /org/:org_permalink/delete, DELETE /org/:org_permalink/delete, GET /org/:org_permalink/servers/:id, POST /org/:org_permalink/servers, PATCH /org/:org_permalink/servers/:id, DELETE /org/:org_permalink/servers/:id, GET /org/:org_permalink/servers/:id/queue, GET /org/:org_permalink/servers/:id/limits, GET /org/:org_permalink/servers/:id/retention, GET /org/:org_permalink/servers/:id/spam, GET /org/:org_permalink/servers/:id/advanced, POST /org/:org_permalink/servers/:id/suspend, POST /org/:org_permalink/servers/:id/unsuspend |  |  |  |  |  |
| Messages and queue views | schermata |  | Web application | Browser | Searchable outgoing, incoming, held, and suppression lists, test message composer, message inspection tabs, raw .eml and attachment downloads, and retry or hold release actions. | app/views/messages, app/views/shared, app/controllers/messages_controller.rb, app/lib/query_string.rb | `[{"at": "app/controllers/messages_controller.rb:26", "has": "def create"}, {"at": "app/views/messages/new.html.haml:19", "has": "form_tag [organization, @server, :messages]"}]` | GET /org/:org_permalink/servers/:server_id/messages/outgoing, GET /org/:org_permalink/servers/:server_id/messages/incoming, GET /org/:org_permalink/servers/:server_id/messages/held, GET /org/:org_permalink/servers/:server_id/messages/suppressions, GET /org/:org_permalink/servers/:server_id/messages/new, POST /org/:org_permalink/servers/:server_id/messages, GET /org/:org_permalink/servers/:server_id/messages/:id, GET /org/:org_permalink/servers/:server_id/messages/:id/activity, GET /org/:org_permalink/servers/:server_id/messages/:id/headers, GET /org/:org_permalink/servers/:server_id/messages/:id/spam_checks, GET /org/:org_permalink/servers/:server_id/messages/:id/plain, GET /org/:org_permalink/servers/:server_id/messages/:id/html, GET /org/:org_permalink/servers/:server_id/messages/:id/html_raw, GET /org/:org_permalink/servers/:server_id/messages/:id/attachments, GET /org/:org_permalink/servers/:server_id/messages/:id/attachment, GET /org/:org_permalink/servers/:server_id/messages/:id/download, GET /org/:org_permalink/servers/:server_id/messages/:id/deliveries, POST /org/:org_permalink/servers/:server_id/messages/:id/retry, POST /org/:org_permalink/servers/:server_id/messages/:id/cancel_hold, DELETE /org/:org_permalink/servers/:server_id/messages/:id/remove_from_queue |  |  |  |  |  |
| Domains and tracking domains views | schermata |  | Web application | Browser | Screens for adding organization or server domains, verifying ownership by DNS TXT or email code, checking SPF/DKIM/MX/return-path DNS records, rotating DKIM keys, and configuring tracking domains. | app/views/domains, app/views/track_domains, app/controllers/domains_controller.rb, app/controllers/track_domains_controller.rb | `[{"at": "app/controllers/domains_controller.rb:53", "has": "def verify"}, {"at": "app/controllers/track_domains_controller.rb:39", "has": "def check"}]` | GET /org/:org_permalink/domains, POST /org/:org_permalink/domains, GET /org/:org_permalink/servers/:server_id/domains, POST /org/:org_permalink/servers/:server_id/domains, GET /org/:org_permalink/servers/:server_id/domains/:id/verify, POST /org/:org_permalink/servers/:server_id/domains/:id/verify, GET /org/:org_permalink/servers/:server_id/domains/:id/setup, POST /org/:org_permalink/servers/:server_id/domains/:id/check, POST /org/:org_permalink/servers/:server_id/domains/:id/regenerate_dkim, POST /org/:org_permalink/servers/:server_id/domains/:id/cancel_dkim_regeneration, GET /org/:org_permalink/servers/:server_id/track_domains, POST /org/:org_permalink/servers/:server_id/track_domains, POST /org/:org_permalink/servers/:server_id/track_domains/:id/check, POST /org/:org_permalink/servers/:server_id/track_domains/:id/toggle_ssl |  |  |  |  |  |
| Routing and endpoints views | schermata |  | Web application | Browser | Screens for configuring incoming email routes and their HTTP, SMTP, and forwarding address endpoints. | app/views/routes, app/views/http_endpoints, app/views/smtp_endpoints, app/views/address_endpoints, app/controllers/routes_controller.rb, app/controllers/http_endpoints_controller.rb, app/controllers/smtp_endpoints_controller.rb, app/controllers/address_endpoints_controller.rb | `[{"at": "app/views/routes/_header.html.haml:3", "has": "link_to \"Routes\""}, {"at": "app/controllers/routes_controller.rb:18", "has": "def create"}]` | GET /org/:org_permalink/servers/:server_id/routes, POST /org/:org_permalink/servers/:server_id/routes, GET /org/:org_permalink/servers/:server_id/http_endpoints, POST /org/:org_permalink/servers/:server_id/http_endpoints, GET /org/:org_permalink/servers/:server_id/smtp_endpoints, POST /org/:org_permalink/servers/:server_id/smtp_endpoints, GET /org/:org_permalink/servers/:server_id/address_endpoints, POST /org/:org_permalink/servers/:server_id/address_endpoints |  |  |  |  |  |
| Credentials views | schermata |  | Web application | Browser | Screens for creating, editing, and revoking SMTP, API, and SMTP-IP server credentials. | app/views/credentials, app/controllers/credentials_controller.rb | `[{"at": "app/controllers/credentials_controller.rb:18", "has": "def create"}, {"at": "app/views/credentials/index.html.haml:2", "has": "Credentials"}]` | GET /org/:org_permalink/servers/:server_id/credentials, POST /org/:org_permalink/servers/:server_id/credentials, PATCH /org/:org_permalink/servers/:server_id/credentials/:id, DELETE /org/:org_permalink/servers/:server_id/credentials/:id |  |  |  |  |  |
| Webhooks views | schermata |  | Web application | Browser | Screens for configuring event webhook URLs and inspecting historical webhook delivery attempts. | app/views/webhooks, app/controllers/webhooks_controller.rb | `[{"at": "app/controllers/webhooks_controller.rb:39", "has": "def history"}, {"at": "app/views/webhooks/_header.html.haml:4", "has": "View History"}]` | GET /org/:org_permalink/servers/:server_id/webhooks, POST /org/:org_permalink/servers/:server_id/webhooks, GET /org/:org_permalink/servers/:server_id/webhooks/history, GET /org/:org_permalink/servers/:server_id/webhooks/history/:uuid |  |  |  |  |  |
| Administration and account settings views | schermata |  | Web application | Browser | Global user administration, personal account settings, IP pool and address administration, IP pool routing rules, and sending/receiving help screens. | app/views/users, app/views/user, app/views/ip_pools, app/views/ip_addresses, app/views/ip_pool_rules, app/views/organization_ip_pools, app/views/help, app/controllers/users_controller.rb, app/controllers/user_controller.rb, app/controllers/ip_pools_controller.rb, app/controllers/ip_addresses_controller.rb, app/controllers/ip_pool_rules_controller.rb, app/controllers/organization_ip_pools_controller.rb, app/controllers/help_controller.rb | `[{"at": "app/controllers/users_controller.rb:5", "has": "before_action :admin_required"}, {"at": "app/views/user/edit.html.haml:4", "has": "My Settings"}]` | GET /users, POST /users, PATCH /users/:id, DELETE /users/:id, GET /settings, PATCH /settings, GET /ip_pools, POST /ip_pools, POST /ip_pools/:ip_pool_id/ip_addresses, GET /org/:org_permalink/ip_pools, PUT /org/:org_permalink/ip_pools/assignments, GET /org/:org_permalink/ip_pool_rules, GET /org/:org_permalink/servers/:server_id/ip_pool_rules, GET /org/:org_permalink/servers/:server_id/help/outgoing, GET /org/:org_permalink/servers/:server_id/help/incoming |  |  |  |  |  |
| Legacy HTTP API | servizio o API |  | Web application |  | JSON and form-encoded HTTP API authenticated via X-Server-API-Key for submitting structured or raw emails and querying message details and delivery attempts. | app/controllers/legacy_api | `[{"at": "config/routes.rb:5", "has": "/api/v1/send/message"}, {"at": "app/controllers/legacy_api/base_controller.rb:74", "has": "X-Server-API-Key"}]` | POST /api/v1/send/message, POST /api/v1/send/raw, POST /api/v1/messages/message, POST /api/v1/messages/deliveries |  |  |  |  |  |
| Click and open tracking middleware | servizio o API |  | Web application |  | Rack middleware inserted ahead of HostAuthorization that handles requests carrying X-Postal-Track-Host: 1 to record opens, serve a 1x1 PNG pixel, record link clicks, trigger webhooks, and redirect with HTTP 307. | lib/tracking_middleware.rb, app/assets/images/tracking_pixel.png | `[{"at": "config/application.rb:41", "has": "TrackingMiddleware"}, {"at": "lib/tracking_middleware.rb:12", "has": "HTTP_X_POSTAL_TRACK_HOST"}]` | GET /img/:server_token/:message_token, GET /:server_token/:link_token |  |  |  |  |  |
| JWKS signing key endpoint | servizio o API |  | Web application |  | Unauthenticated endpoint publishing the public RS256 JWK derived from Postal's signing key so webhook and HTTP endpoint receivers can verify signatures. | app/controllers/well_known_controller.rb, lib/postal/signer.rb | `[{"at": "config/routes.rb:102", "has": ".well-known/jwks.json"}, {"at": "app/controllers/well_known_controller.rb:12", "has": "JWT::JWK::Set.new"}]` | GET /.well-known/jwks.json |  |  |  |  |  |
| Web authentication and OIDC middleware | autenticazione |  | Web application |  | Before-action session and admin guards backed by Authie, bcrypt password authentication, optional OmniAuth OpenID Connect middleware, and security headers. | app/controllers/application_controller.rb, app/models/concerns/has_authentication.rb, config/initializers/omniauth.rb, config/initializers/secret_key.rb, config/initializers/session_store.rb, config/initializers/secure_headers.rb | `[{"at": "app/controllers/application_controller.rb:9", "has": "before_action :login_required"}, {"at": "config/initializers/omniauth.rb:17", "has": "provider :openid_connect"}]` |  |  |  |  |  |  |
| Application mailer | funzionalità |  | Web application |  | ActionMailer component delivering password resets, domain verification codes, send-limit warnings, server suspension alerts, and CLI SMTP test emails. | app/mailers/app_mailer.rb, app/mailers/application_mailer.rb, app/views/app_mailer, config/initializers/smtp.rb | `[{"at": "app/mailers/app_mailer.rb:3", "has": "class AppMailer < ApplicationMailer"}, {"at": "config/initializers/smtp.rb:7", "has": "ActionMailer::Base.delivery_method = :smtp"}]` |  |  |  |  |  |  |
| Web server runtime and assets | servizio o API |  | Web application |  | Puma HTTP server configuration, Rails boot pipeline, Sprockets asset pipeline (CoffeeScript, SCSS, jQuery, Turbolinks, Chartist), and static error pages. | config.ru, config/puma.rb, config/application.rb, config/boot.rb, config/environment.rb, config/environments, config/locales, config/routes.rb, app/assets, app/helpers, public | `[{"at": "config/puma.rb:9", "has": "bind            \"tcp://"}, {"at": "config.ru:6", "has": "run Rails.application"}]` |  |  |  |  |  |  |
| Browser session cookie | entità |  | Web application | Browser | Signed Rails cookie _postal_session and Authie browser/session tokens storing authenticated session state, CSRF tokens, flash notices, and message search queries. | store:cookies/_postal_session, config/initializers/session_store.rb | `[{"at": "config/initializers/session_store.rb:5", "has": "_postal_session"}]` |  |  |  |  |  |  |
| Configuration and signing key files | filesystem |  | Web application |  | Konfig configuration loader reading .env, YAML config at POSTAL_CONFIG_FILE_PATH, RSA signing key at POSTAL_SIGNING_KEY_PATH, and VERSION/BRANCH files on disk. | lib/postal/config.rb, lib/postal/config_schema.rb, lib/postal/legacy_config_source.rb, lib/postal.rb, lib/postal/error.rb, lib/postal/helpers.rb, config/examples/development.yml, config/examples/test.yml | `[{"at": "lib/postal/config.rb:40", "has": "Dotenv.load(\".env\")"}, {"at": "lib/postal/config.rb:117", "has": "OpenSSL::PKey::RSA.new(File.read(Config.postal.signing_key_path))"}]` |  |  |  |  |  |  |
| SMTP listener and protocol handler | servizio o API |  | SMTP server |  | TCP listener using nio4r handling PROXY v1, EHLO/HELO, STARTTLS, AUTH PLAIN/LOGIN/CRAM-MD5, SMTP-IP lookup, MAIL FROM, RCPT TO routing, and DATA ingestion. | script/smtp_server.rb, app/lib/smtp_server/server.rb, app/lib/smtp_server/client.rb, app/lib/received_header.rb | `[{"at": "app/lib/smtp_server/server.rb:76", "has": "TCPServer.open(bind_address, port)"}, {"at": "app/lib/smtp_server/client.rb:90", "has": "def handle_command(data)"}]` |  |  |  |  |  |  |
| SMTP TLS certificate files | filesystem |  | SMTP server |  | Certificate chain and private key files read from disk when SMTP STARTTLS is enabled, with an optional generator script for self-signed development certificates. | app/lib/smtp_server/server.rb::tls_certificates, app/lib/smtp_server/server.rb::tls_private_key, script/generate_tls_certificate.rb | `[{"at": "app/lib/smtp_server/server.rb:14", "has": "tls_private_key_path"}, {"at": "app/lib/smtp_server/server.rb:19", "has": "tls_certificate_path"}]` |  |  |  |  |  |  |
| SMTP health and metrics server | servizio o API |  | SMTP server |  | Embedded WEBrick HTTP server launched by script/smtp_server.rb on default port 9091 exposing process health and Prometheus SMTP metrics. | app/util/health_server.rb, app/util/has_prometheus_metrics.rb, script/smtp_server.rb | `[{"at": "script/smtp_server.rb:8", "has": "HealthServer.start("}, {"at": "app/util/health_server.rb:17", "has": "when \"/metrics\""}]` | GET /, GET /health, GET /metrics |  |  |  |  |  |
| Message delivery processor | coda |  | Background worker |  | Worker job locking queued messages by priority and batch key, parsing tracking links/pixels, signing DKIM headers, resolving MX records, and delivering via SMTPSender or HTTPSender. | app/lib/worker/jobs/process_queued_messages_job.rb, app/lib/worker/jobs/base_job.rb, app/lib/message_dequeuer.rb, app/lib/message_dequeuer, lib/postal/message_parser.rb, app/lib/dkim_header.rb, app/lib/dns_resolver.rb, app/lib/reply_separator.rb, app/senders, app/lib/smtp_client | `[{"at": "app/lib/worker/jobs/process_queued_messages_job.rb:74", "has": "MessageDequeuer.process"}, {"at": "app/senders/smtp_sender.rb:89", "has": "@current_endpoint.send_message"}]` |  |  |  |  |  |  |
| Message inspection pipeline | funzionalità |  | Background worker |  | Optional spam and antivirus inspection coordinator dispatching messages to enabled Rspamd or SpamAssassin and ClamAV inspectors and persisting scores. | lib/postal/message_inspection.rb, lib/postal/message_inspector.rb, lib/postal/message_inspectors, lib/postal/spam_check.rb | `[{"at": "lib/postal/message_inspection.rb:26", "has": "MessageInspector.inspectors.each"}, {"at": "lib/postal/message_inspector.rb:27", "has": "Postal::Config.rspamd.enabled?"}]` |  |  |  |  |  |  |
| Webhook delivery processor | coda |  | Background worker |  | Worker job locking ready webhook requests, posting RSA-signed JSON payloads through the SSRF-guarded HTTP client with exponential retries, and logging attempts to MessageDB. | app/lib/worker/jobs/process_webhook_requests_job.rb, app/services/webhook_delivery_service.rb, lib/postal/http.rb, lib/postal/http/address_guard.rb, lib/postal/http/blocked_destination_error.rb | `[{"at": "app/lib/worker/jobs/process_webhook_requests_job.rb:43", "has": "WebhookDeliveryService.new"}, {"at": "app/services/webhook_delivery_service.rb:37", "has": "Postal::HTTP.post"}]` |  |  |  |  |  |  |
| Scheduled maintenance tasks | lavoro a orario |  | Background worker |  | Nine periodic tasks run by the worker holding the tasks WorkerRole lock: hard deletions, hourly DNS checks, Authie session cleanup, held message expiry, daily retention, suppression pruning, webhook history pruning, send-limit notifications, and stale queue lock cleanup. | app/scheduled_tasks, app/lib/worker/process.rb::run_tasks, app/lib/worker/process.rb::run_task | `[{"at": "app/lib/worker/process.rb:35", "has": "TASKS = ["}, {"at": "app/lib/worker/process.rb:218", "has": "WorkerRole.acquire(:tasks)"}]` |  |  |  |  |  |  |
| Worker health and metrics server | servizio o API |  | Background worker |  | Embedded WEBrick HTTP server launched by script/worker.rb on default port 9090 exposing process health and Prometheus worker job/task/latency metrics. | app/util/health_server.rb, app/util/has_prometheus_metrics.rb, script/worker.rb | `[{"at": "script/worker.rb:9", "has": "HealthServer.start("}, {"at": "app/lib/worker/process.rb:296", "has": "postal_worker_job_executions"}]` | GET /, GET /health, GET /metrics |  |  |  |  |  |
| Organizations and servers | entità |  | Main database | Main database | Organizations, mail servers with mode/limits/retention/suspension settings, and global message counters. | app/models/organization.rb, app/models/server.rb, app/models/statistic.rb, store:main_db/organizations, store:main_db/servers, store:main_db/statistics | `[{"at": "db/schema.rb:171", "has": "create_table \"organizations\""}, {"at": "db/schema.rb:229", "has": "create_table \"servers\""}]` |  |  |  |  |  |  |
| Users and sessions | entità |  | Main database | Main database | User accounts (bcrypt password or OIDC identity), organization memberships, legacy user invites, and Authie database-backed web sessions. | app/models/user.rb, app/models/organization_user.rb, app/models/user_invite.rb, store:main_db/users, store:main_db/authie_sessions, store:main_db/organization_users, store:main_db/user_invites | `[{"at": "db/schema.rb:324", "has": "create_table \"users\""}, {"at": "db/schema.rb:31", "has": "create_table \"authie_sessions\""}]` |  |  |  |  |  |  |
| Domains and tracking domains | entità |  | Main database | Main database | Verified sending/receiving domains with active and pending RSA DKIM private keys and DNS check statuses, plus CNAME-verified tracking domains. | app/models/domain.rb, app/models/track_domain.rb, app/models/concerns/has_dns_checks.rb, store:main_db/domains, store:main_db/track_domains | `[{"at": "db/schema.rb:77", "has": "create_table \"domains\""}, {"at": "db/schema.rb:299", "has": "create_table \"track_domains\""}]` |  |  |  |  |  |  |
| Credentials | entità |  | Main database | Main database | Server credentials of type SMTP, API, or SMTP-IP used to authenticate outbound mail submission and legacy API calls. | app/models/credential.rb, store:main_db/credentials | `[{"at": "db/schema.rb:64", "has": "create_table \"credentials\""}, {"at": "app/models/credential.rb:26", "has": "TYPES = %w[SMTP API SMTP-IP]"}]` |  |  |  |  |  |  |
| Routes and endpoints | entità |  | Main database | Main database | Incoming email routing rules mapping recipient addresses or return paths to HTTP, SMTP, or forwarding address endpoints. | app/models/route.rb, app/models/additional_route_endpoint.rb, app/models/http_endpoint.rb, app/models/smtp_endpoint.rb, app/models/address_endpoint.rb, store:main_db/routes, store:main_db/additional_route_endpoints, store:main_db/http_endpoints, store:main_db/smtp_endpoints, store:main_db/address_endpoints | `[{"at": "db/schema.rb:208", "has": "create_table \"routes\""}, {"at": "db/schema.rb:108", "has": "create_table \"http_endpoints\""}]` |  |  |  |  |  |  |
| Queued messages | entità |  | Main database | Main database | Priority-ordered delivery queue table referencing MessageDB message IDs, batch keys, retry timestamps, allocated IP addresses, and worker locks. | app/models/queued_message.rb, app/models/bounce_message.rb, app/models/outgoing_message_prototype.rb, app/models/incoming_message_prototype.rb, store:main_db/queued_messages | `[{"at": "db/schema.rb:187", "has": "create_table \"queued_messages\""}, {"at": "app/models/queued_message.rb:31", "has": "class QueuedMessage < ApplicationRecord"}]` |  |  |  |  |  |  |
| Webhooks and webhook queue | entità |  | Main database | Main database | Webhook subscriptions, event filters, and pending locked/retriable webhook delivery requests. | app/models/webhook.rb, app/models/webhook_event.rb, app/models/webhook_request.rb, store:main_db/webhooks, store:main_db/webhook_events, store:main_db/webhook_requests | `[{"at": "db/schema.rb:367", "has": "create_table \"webhooks\""}, {"at": "db/schema.rb:351", "has": "create_table \"webhook_requests\""}]` |  |  |  |  |  |  |
| IP pools and rules | entità |  | Main database | Main database | Optional outbound IP pools, IPv4/IPv6 sending addresses with priorities, organization assignments, and sender/recipient IP selection rules. | app/models/ip_pool.rb, app/models/ip_address.rb, app/models/ip_pool_rule.rb, app/models/organization_ip_pool.rb, store:main_db/ip_pools, store:main_db/ip_addresses, store:main_db/ip_pool_rules, store:main_db/organization_ip_pools | `[{"at": "db/schema.rb:146", "has": "create_table \"ip_pools\""}, {"at": "db/schema.rb:125", "has": "create_table \"ip_addresses\""}]` |  |  |  |  |  |  |
| Worker locks and schedule state | entità |  | Main database | Main database | Distributed lock records electing which worker executes scheduled tasks and next_run_after timestamps per scheduled task. | app/models/worker_role.rb, app/models/scheduled_task.rb, store:main_db/worker_roles, store:main_db/scheduled_tasks | `[{"at": "db/schema.rb:381", "has": "create_table \"worker_roles\""}, {"at": "db/schema.rb:223", "has": "create_table \"scheduled_tasks\""}]` |  |  |  |  |  |  |
| Stored messages and raw bodies | entità |  | Message database | Message database | Per-server message metadata rows, daily raw header/body blob tables (raw-YYYY-MM-DD), and table size accounting rows. | lib/postal/message_db/message.rb, lib/postal/message_db/database.rb, lib/postal/message_db/provisioner.rb, store:message_db/messages, store:message_db/raw-YYYY-MM-DD, store:message_db/raw_message_sizes | `[{"at": "lib/postal/message_db/migrations/02_create_messages.rb:7", "has": "create_table(:messages"}, {"at": "lib/postal/message_db/database.rb:115", "has": "raw-%Y-%m-%d"}]` |  |  |  |  |  |  |
| Deliveries and spam checks | entità |  | Message database | Message database | Delivery attempt logs (Sent, SoftFail, HardFail, Held, Bounced, Processed) and per-rule spam inspection scores for each message. | lib/postal/message_db/delivery.rb, lib/postal/spam_check.rb, store:message_db/deliveries, store:message_db/spam_checks | `[{"at": "lib/postal/message_db/migrations/03_create_deliveries.rb:7", "has": "create_table(:deliveries"}, {"at": "lib/postal/message_db/migrations/10_create_spam_checks.rb:7", "has": "create_table(:spam_checks"}]` |  |  |  |  |  |  |
| Tracking links, clicks, and loads | entità |  | Message database | Message database | Rewritten link tokens and recorded recipient click and tracking-pixel load events. | lib/postal/message_db/click.rb, lib/postal/message_db/load.rb, store:message_db/links, store:message_db/clicks, store:message_db/loads | `[{"at": "lib/postal/message_db/migrations/09_create_links.rb:7", "has": "create_table(:links"}, {"at": "lib/postal/message_db/migrations/06_create_clicks.rb:7", "has": "create_table(:clicks"}]` |  |  |  |  |  |  |
| Suppressions, stats, and webhook logs | entità |  | Message database | Message database | Recipient suppression lists, 60-minute live counters, hourly/daily/monthly/yearly rollups, and historical webhook attempt logs in MessageDB. | lib/postal/message_db/suppression_list.rb, lib/postal/message_db/live_stats.rb, lib/postal/message_db/statistics.rb, lib/postal/message_db/webhooks.rb, store:message_db/suppressions, store:message_db/live_stats, store:message_db/stats_hourly, store:message_db/stats_daily, store:message_db/stats_monthly, store:message_db/stats_yearly, store:message_db/webhook_requests | `[{"at": "lib/postal/message_db/migrations/14_create_suppressions.rb:7", "has": "create_table(:suppressions"}, {"at": "lib/postal/message_db/migrations/15_create_webhook_requests.rb:7", "has": "create_table(:webhook_requests"}]` |  |  |  |  |  |  |
| CI and image release workflow | altro |  | Repository automation | Github Actions | GitHub Actions pipeline building the CI container image, running RSpec via Docker Compose against MariaDB, cutting releases with release-please, and publishing full images to GHCR. | .github/workflows/ci.yml, release-please-config.json, .release-please-manifest.json | `[{"at": ".github/workflows/ci.yml:58", "has": "docker compose run postal sh -c 'bundle exec rspec'"}, {"at": "release-please-config.json:5", "has": "\"release-type\": \"ruby\""}]` |  |  |  |  |  |  |
| Stale issue closer | lavoro a orario |  | Repository automation | Github Actions | Daily GitHub Actions schedule marking and closing inactive issues and pull requests. | .github/workflows/close.yml | `[{"at": ".github/workflows/close.yml:4", "has": "cron: '30 1 * * *'"}]` |  |  |  |  |  |  |
| Administrator | attore | external |  |  | Global Postal administrator managing organizations, users, IP pools, server suspensions, and CLI database/user setup. |  | `[{"at": "app/controllers/application_controller.rb:26", "has": "unless current_user.admin?"}, {"at": "script/make_user.rb:12", "has": "u.admin = true"}]` |  | app/controllers/users_controller.rb:5, bin/postal:47 |  |  |  |  |
| Organization user | attore | external |  |  | Authenticated web UI user managing mail servers, domains, credentials, routes, webhooks, and messages within assigned organizations. |  | `[{"at": "app/controllers/organizations_controller.rb:11", "has": "current_user.organizations.present"}]` |  | app/views/sessions/new.html.haml:7, app/views/servers/_header.html.haml:54 |  |  |  |  |
| Mail client application | attore | external |  |  | External application submitting outbound email via Postal's SMTP server or Legacy HTTP API and consuming webhooks or JWKS keys. |  | `[{"at": "app/controllers/legacy_api/base_controller.rb:74", "has": "X-Server-API-Key"}]` |  | app/controllers/legacy_api/send_controller.rb:39, app/lib/smtp_server/client.rb:234 |  |  |  |  |
| Email recipient | attore | external |  |  | External recipient whose mail client loads embedded tracking pixels and opens rewritten tracked links. |  | `[{"at": "lib/tracking_middleware.rb:22", "has": "dispatch_image_request"}]` |  | lib/tracking_middleware.rb:19, lib/tracking_middleware.rb:23 |  |  |  |  |
| Developer | attore | external |  |  | Contributor running local Foreman processes, RSpec tests, and pushing commits that trigger CI. |  | `[{"at": "CONTRIBUTING.md:43", "has": "bin/dev"}]` |  | CONTRIBUTING.md:22, bin/dev:9 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering Postal's Haml/Turbolinks UI, storing session cookies, and following tracking redirects. |  | `[{"at": "app/views/layouts/application.html.haml:6", "has": "data-turbolinks-track"}]` |  | app/views/layouts/application.html.haml:2, app/assets/javascripts/application/application.coffee:10 |  |  |  |  |
| MariaDB | database | external |  |  | MariaDB (or MySQL-compatible) database server hosting both the main ActiveRecord schema and dynamically provisioned per-server MessageDB schemas. |  | `[{"at": "docker-compose.yml:23", "has": "image: mariadb"}, {"at": "lib/postal/message_db/connection_pool.rb:65", "has": "Mysql2::Client.new"}]` |  | docker-compose.yml:23, config/database.yml:2, lib/postal/message_db/connection_pool.rb:65 | mariadb | provider | relational database server for main and per-server message schemas | MySQL wire protocol via mysql2 and ActiveRecord |
| External SMTP servers | servizio o API | external |  |  | Third-party mail servers receiving outgoing email from Postal, relaying bounces or incoming mail to Postal's SMTP server, or acting as configured SMTP endpoints. |  | `[{"at": "app/lib/smtp_client/endpoint.rb:55", "has": "Net::SMTP.new"}, {"at": "app/senders/smtp_sender.rb:244", "has": "Postal::Config.postal.smtp_relays"}]` |  | app/lib/smtp_client/endpoint.rb:55, app/senders/smtp_sender.rb:28, app/lib/smtp_server/server.rb:76 |  | piattaforma di integrazione | remote recipient MX servers, configured SMTP relays, incoming mail senders, and SMTP routing endpoints | SMTP and STARTTLS over TCP via Net::SMTP and NIO4R |
| Application SMTP server | servizio o API | external |  |  | Configured SMTP relay used by ActionMailer to deliver password resets, domain verification codes, send-limit alerts, server suspension notices, and CLI test emails. |  | `[{"at": "config/initializers/smtp.rb:8", "has": "ActionMailer::Base.smtp_settings"}]` |  | config/initializers/smtp.rb:7, app/mailers/app_mailer.rb:3 |  | provider | outgoing e-mail for Postal system notifications and password resets | SMTP via ActionMailer |
| Customer webhook and HTTP endpoints | servizio o API | external |  |  | Customer-configured HTTP URLs receiving signed JSON webhook events and routed incoming email payloads. |  | `[{"at": "lib/postal/http.rb:58", "has": "Net::HTTP.new(uri.host, uri.port)"}, {"at": "lib/postal/http.rb:46", "has": "X-Postal-Signature-256"}]` |  | app/services/webhook_delivery_service.rb:37, app/senders/http_sender.rb:28, lib/postal/http.rb:58 |  | piattaforma di integrazione | destination HTTP servers for signed webhook events and routed incoming messages | outbound HTTP POST with RSA signatures and SSRF address guard |
| DNS nameservers | servizio o API | external |  |  | Local resolvers from /etc/resolv.conf and authoritative domain nameservers queried for MX, A/AAAA, TXT, CNAME, NS, and PTR records. |  | `[{"at": "app/lib/dns_resolver.rb:112", "has": "Resolv::DNS.open"}]` |  | app/lib/dns_resolver.rb:112, app/lib/smtp_client/server.rb:24 |  | provider | MX lookups for SMTP delivery plus TXT, MX, SPF, DKIM, and CNAME domain checks | DNS queries via Resolv::DNS |
| Rspamd | servizio o API | external |  |  | Optional Rspamd service queried over HTTP/HTTPS on /checkv2 when RSPAMD_ENABLED is true. |  | `[{"at": "lib/postal/message_inspectors/rspamd.rb:36", "has": "Net::HTTP::Post.new(\"/checkv2\")"}]` |  | lib/postal/message_inspectors/rspamd.rb:29, lib/postal/config_schema.rb:469 |  | provider | optional spam scoring engine for incoming and outgoing messages | HTTP POST to /checkv2 |
| SpamAssassin | servizio o API | external |  |  | Optional SpamAssassin spamd daemon queried on TCP port 783 when SPAMD_ENABLED is true and Rspamd is disabled. |  | `[{"at": "lib/postal/message_inspectors/spam_assassin.rb:17", "has": "REPORT SPAMC/1.2"}]` |  | lib/postal/message_inspectors/spam_assassin.rb:16, lib/postal/config_schema.rb:499 |  | provider | optional spam scoring daemon (spamd) | SPAMC/1.2 protocol over TCP |
| ClamAV | servizio o API | external |  |  | Optional ClamAV daemon scanning raw messages over TCP when CLAMAV_ENABLED is true. |  | `[{"at": "lib/postal/message_inspectors/clamav.rb:13", "has": "zINSTREAM"}]` |  | lib/postal/message_inspectors/clamav.rb:12, lib/postal/config_schema.rb:516 |  | provider | optional antivirus scanner for message payloads | zINSTREAM protocol over TCP |
| OpenID Connect provider | autenticazione | external |  |  | Configurable external OIDC issuer authenticating existing Postal users when OIDC_ENABLED is true. |  | `[{"at": "config/initializers/omniauth.rb:20", "has": "issuer: config.issuer"}]` |  | config/initializers/omniauth.rb:17, app/controllers/sessions_controller.rb:75 |  | provider | optional external identity provider for web UI sign-in | OpenID Connect browser redirects and token exchange via OmniAuth |
| Sentry | servizio o API | external |  |  | Optional Sentry error tracking service initialized when LOGGING_SENTRY_DSN is configured. |  | `[{"at": "config/initializers/sentry.rb:7", "has": "config.dsn = Postal::Config.logging.sentry_dsn"}]` |  | config/initializers/sentry.rb:6, app/lib/worker/process.rb:289, app/lib/smtp_server/server.rb:140 | sentry | provider | optional exception tracking | HTTPS error reporting via sentry-rails |
| Graylog | servizio o API | external |  |  | Optional GELF-compatible Graylog collector receiving structured logs when GELF_HOST is configured. |  | `[{"at": "lib/postal/config.rb:133", "has": "GELF::Notifier.new"}]` |  | lib/postal/config.rb:87, lib/postal/config.rb:133 | graylog | provider | optional centralized log aggregation | GELF messages via gelf gem |
| Prometheus | servizio o API | external |  |  | External Prometheus scraper collecting counters and histograms from worker port 9090 and SMTP server port 9091. |  | `[{"at": "app/util/health_server.rb:42", "has": "Prometheus::Client::Formats::Text.marshal"}]` |  | app/util/health_server.rb:41, app/util/has_prometheus_metrics.rb:1 | prometheus | provider | metrics scraping of worker and SMTP server health endpoints | HTTP GET scrapes of /metrics |
| Gravatar | servizio o API | external |  |  | Gravatar avatar endpoint referenced by UserInvite#avatar_url (not currently rendered by active views). |  | `[{"at": "app/models/user_invite.rb:37", "has": "https://secure.gravatar.com/avatar/"}]` |  | app/models/user_invite.rb:37 | gravatar | provider | avatar image URLs for legacy user invite records | MD5-hashed HTTPS avatar URL generation |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners executing CI image builds, Docker Compose RSpec runs, release-please, image publishing, and stale issue cleanup. |  | `[{"at": ".github/workflows/ci.yml:22", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml:7, .github/workflows/close.yml:11 | github.actions | provider | CI workflow runner, release automation, and stale issue closer | workflow files triggered on push and daily cron schedule |
| GitHub Container Registry | altro | external |  |  | ghcr.io registry hosting temporary CI images and published latest, branch, and stable Postal images. |  | `[{"at": ".github/workflows/ci.yml:36", "has": "ghcr.io/postalserver/postal:ci-"}]` |  | .github/workflows/ci.yml:30, .github/workflows/ci.yml:36, .github/workflows/ci.yml:129 |  | provider | container registry storing CI and release Postal images | docker login, build-push, and compose pull to ghcr.io |
| Docker Hub | altro | external |  |  | Default container registry supplying ruby:3.4.13-slim-bookworm and mariadb images. |  | `[{"at": "Dockerfile:1", "has": "ruby:3.4.13-slim-bookworm"}]` |  | Dockerfile:1, docker-compose.yml:23 | docker-hub | provider | source of base Ruby and MariaDB container images | image pull during Docker build and Docker Compose |
| RubyGems | servizio o API | external |  |  | rubygems.org package source declared in Gemfile and resolved in Gemfile.lock. |  | `[{"at": "Gemfile:3", "has": "https://rubygems.org"}]` |  | Gemfile:3, Dockerfile:42 |  | provider | source of Ruby gem packages during install and Docker build | HTTPS gem downloads via Bundler |
| NodeSource | altro | external |  |  | deb.nodesource.com setup script fetched during Dockerfile base build to install Node.js for ExecJS. |  | `[{"at": "Dockerfile:9", "has": "deb.nodesource.com/setup_20.x"}]` |  | Dockerfile:9 | nodesource | provider | APT repository supplying Node.js 20.x for Docker asset precompilation | HTTPS setup script executed during Docker image build |

## 4. Flows

### Local web sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Organization user, Sign-in and password reset, Web authentication and OIDC middleware, Users and sessions, Browser session cookie, Organizations and servers overview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign-in and password reset | POST /login with email_address and password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users and sessions | active Authie session row created |
| shown value | Organizations and servers overview | redirected to organizations or mail servers overview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization user | Sign-in and password reset | email address and password submission | attiva | app/views/sessions/new.html.haml:7 | form_tag login_path |
| 2 | Sign-in and password reset | Web authentication and OIDC middleware | credentials for bcrypt verification | chiama | app/controllers/sessions_controller.rb:11 | User.authenticate(params[:email_address], params[:password]) |
| 3 | Users and sessions | Web authentication and OIDC middleware | user record and bcrypt password digest | legge | app/models/concerns/has_authentication.rb:21 | find_by(email_address: email_address) |
| 4 | Web authentication and OIDC middleware | Users and sessions | new Authie session record | scrive | app/controllers/application_controller.rb:116 | create_auth_session(user) |
| 5 | Sign-in and password reset | Browser session cookie | session token cookie and remember-login flash | scrive | app/controllers/sessions_controller.rb:12 | flash[:remember_login] = true |
| 6 | Sign-in and password reset | Organizations and servers overview | redirect to root or safe return_to path | chiama | app/controllers/sessions_controller.rb:13 | redirect_to_with_return_to root_path |

### OpenID Connect web sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Organization user, Sign-in and password reset, Web authentication and OIDC middleware, OpenID Connect provider, Users and sessions, Browser session cookie, Organizations and servers overview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and password reset | OIDC login button posting to /auth/oidc |
| rotta | Sign-in and password reset | GET /auth/oidc/callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users and sessions | user OIDC fields synced and local password cleared |
| shown value | Organizations and servers overview | redirected to signed-in workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization user | Sign-in and password reset | click on OIDC login button | attiva | app/views/sessions/new.html.haml:12 | "/auth/oidc" |
| 2 | Sign-in and password reset | Web authentication and OIDC middleware | POST /auth/oidc request | chiama | config/initializers/omniauth.rb:17 | provider :openid_connect |
| 3 | Web authentication and OIDC middleware | OpenID Connect provider | OIDC authorization redirect and code exchange | chiama | config/initializers/omniauth.rb:20 | issuer: config.issuer |
| 4 | OpenID Connect provider | Sign-in and password reset | callback with verified OIDC identity claims | chiama | config/routes.rb:99 | auth/oidc/callback |
| 5 | Users and sessions | Sign-in and password reset | existing user matched by oidc_uid or email | legge | app/models/user.rb:100 | where(oidc_uid: uid, oidc_issuer: config.issuer) |
| 6 | Sign-in and password reset | Users and sessions | updated OIDC identity fields and new Authie session | scrive | app/models/user.rb:129 | user.save! |
| 7 | Sign-in and password reset | Browser session cookie | authenticated session cookie | scrive | app/controllers/sessions_controller.rb:82 | login(user) |
| 8 | Sign-in and password reset | Organizations and servers overview | redirect after successful OIDC login | chiama | app/controllers/sessions_controller.rb:84 | redirect_to_with_return_to root_path |

### Password reset by e-mail

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Organization user, Sign-in and password reset, Users and sessions, Application mailer, Application SMTP server, Browser session cookie, Organizations and servers overview |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign-in and password reset | POST /login/reset |
| rotta | Sign-in and password reset | POST /login/reset/:token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application SMTP server | password reset email sent |
| state change | Users and sessions | new bcrypt password saved and session created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization user | Sign-in and password reset | email address on reset request form | attiva | app/views/sessions/begin_password_reset.html.haml:9 | form_tag login_reset_path |
| 2 | Users and sessions | Sign-in and password reset | local user record for email address | legge | app/controllers/sessions_controller.rb:34 | find_by(email_address: params[:email_address]) |
| 3 | Sign-in and password reset | Users and sessions | 24-char password_reset_token and 1-day expiry | scrive | app/models/concerns/has_authentication.rb:44 | save! |
| 4 | Sign-in and password reset | Application mailer | user and return_to for reset email | chiama | app/models/concerns/has_authentication.rb:45 | AppMailer.password_reset(self, return_to).deliver |
| 5 | Application mailer | Application SMTP server | password reset link email | chiama | app/mailers/app_mailer.rb:15 | Reset your Postal password |
| 6 | Organization user | Sign-in and password reset | new password submitted to /login/reset/:token | attiva | app/controllers/sessions_controller.rb:58 | @user.password = params[:password] |
| 7 | Sign-in and password reset | Users and sessions | updated password_digest with reset token cleared | scrive | app/controllers/sessions_controller.rb:60 | @user.save |
| 8 | Sign-in and password reset | Browser session cookie | new authenticated session cookie | scrive | app/controllers/sessions_controller.rb:62 | login(@user) |
| 9 | Sign-in and password reset | Organizations and servers overview | redirect after password change | chiama | app/controllers/sessions_controller.rb:63 | redirect_to_with_return_to root_path |

### Web session persistence and sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Organization user, Sign-in and password reset, Users and sessions, Browser session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign-in and password reset | POST /persist |
| rotta | Sign-in and password reset | DELETE /logout |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users and sessions | session persisted or invalidated |
| state change | Browser session cookie | cookie cleared on sign-out |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization user | Sign-in and password reset | click on Remember me banner posting to /persist | attiva | app/assets/javascripts/application/elements/remembering.coffee:7 | $.post('/persist') |
| 2 | Sign-in and password reset | Users and sessions | mark Authie session persistent | scrive | app/controllers/sessions_controller.rb:26 | auth_session.persist! |
| 3 | Organization user | Sign-in and password reset | click on Logout sending DELETE /logout | attiva | app/views/layouts/application.html.haml:46 | link_to "Logout", logout_path |
| 4 | Sign-in and password reset | Users and sessions | invalidate Authie session | scrive | app/controllers/sessions_controller.rb:20 | auth_session.invalidate! |
| 5 | Sign-in and password reset | Browser session cookie | reset session cookie | scrive | app/controllers/sessions_controller.rb:21 | reset_session |

### Outgoing message submission via Legacy HTTP API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mail client application, Legacy HTTP API, Credentials, Domains and tracking domains, Stored messages and raw bodies, Queued messages, Organizations and servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Legacy HTTP API | POST /api/v1/send/message and POST /api/v1/send/raw |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Stored messages and raw bodies | outgoing message stored in server MessageDB |
| state change | Queued messages | message queued for worker delivery |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mail client application | Legacy HTTP API | structured or raw email payload with X-Server-API-Key | chiama | config/routes.rb:5 | /api/v1/send/message |
| 2 | Credentials | Legacy HTTP API | matching API credential and owning server | legge | app/controllers/legacy_api/base_controller.rb:81 | Credential.where(type: "API", key: key) |
| 3 | Legacy HTTP API | Credentials | updated last_used_at timestamp | scrive | app/controllers/legacy_api/base_controller.rb:94 | credential.use |
| 4 | Domains and tracking domains | Legacy HTTP API | verified sending domain authorization | legge | app/models/outgoing_message_prototype.rb:52 | authenticated_domain_for_address |
| 5 | Legacy HTTP API | Stored messages and raw bodies | outgoing message metadata and raw RFC 5322 email | scrive | app/models/outgoing_message_prototype.rb:197 | message.save |
| 6 | Legacy HTTP API | Organizations and servers | incremented global message statistics | scrive | lib/postal/message_db/message.rb:602 | Statistic.global.increment! |
| 7 | Legacy HTTP API | Queued messages | new queued_messages job entry | scrive | lib/postal/message_db/message.rb:363 | QueuedMessage.create! |
| 8 | Legacy HTTP API | Mail client application | JSON response with message_id and per-recipient IDs/tokens | trasferisce | app/controllers/legacy_api/send_controller.rb:65 | render_success message_id: |

### Outgoing message submission via SMTP

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mail client application, SMTP listener and protocol handler, SMTP TLS certificate files, Credentials, Domains and tracking domains, Stored messages and raw bodies, Queued messages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | SMTP listener and protocol handler | Authenticated SMTP transaction on TCP port 25 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Stored messages and raw bodies | outgoing message saved in MessageDB |
| state change | Queued messages | message queued for background worker |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mail client application | SMTP listener and protocol handler | SMTP session with STARTTLS, AUTH, MAIL FROM, RCPT TO, DATA | chiama | app/lib/smtp_server/client.rb:98 | when /^AUTH PLAIN/i |
| 2 | SMTP TLS certificate files | SMTP listener and protocol handler | TLS certificate chain and private key | legge | app/lib/smtp_server/server.rb:63 | self.class.tls_certificates |
| 3 | Credentials | SMTP listener and protocol handler | SMTP or SMTP-IP credential verification | legge | app/lib/smtp_server/client.rb:234 | Credential.where(type: "SMTP" |
| 4 | Domains and tracking domains | SMTP listener and protocol handler | verified From/Sender domain lookup | legge | app/lib/smtp_server/client.rb:481 | find_authenticated_domain_from_headers |
| 5 | SMTP listener and protocol handler | Stored messages and raw bodies | outgoing message row and raw email payload | scrive | app/lib/smtp_server/client.rb:506 | message.save |
| 6 | SMTP listener and protocol handler | Queued messages | queued outgoing message for delivery | scrive | lib/postal/message_db/message.rb:604 | add_to_message_queue if queue |

### Outgoing message delivery and bounce suppression

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Queued messages, Message delivery processor, Stored messages and raw bodies, Domains and tracking domains, Tracking links, clicks, and loads, Suppressions, stats, and webhook logs, IP pools and rules, DNS nameservers, External SMTP servers, Deliveries and spam checks, Webhooks and webhook queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Message delivery processor | Worker thread polling queued_messages every 5 seconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | External SMTP servers | email transmitted to remote MX or relay |
| state change | Deliveries and spam checks | delivery outcome recorded |
| state change | Webhooks and webhook queue | delivery event queued for webhooks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Queued messages | Message delivery processor | locked batch of ready outgoing messages | legge | app/lib/worker/jobs/process_queued_messages_job.rb:47 | QueuedMessage.where(ip_address_id: |
| 2 | IP pools and rules | Message delivery processor | host IP address matching for outbound binding | legge | app/lib/worker/jobs/process_queued_messages_job.rb:31 | IPAddress.where(ipv4: |
| 3 | Stored messages and raw bodies | Message delivery processor | raw headers and body to parse and send | legge | app/lib/message_dequeuer/outgoing_message_processor.rb:83 | queued_message.message.parse_content |
| 4 | Domains and tracking domains | Message delivery processor | active DKIM private key and tracking domain config | legge | lib/postal/message_db/message.rb:426 | DKIMHeader.new(domain, raw_message) |
| 5 | Message delivery processor | Tracking links, clicks, and loads | rewritten tracking link tokens | scrive | lib/postal/message_parser.rb:122 | @message.create_link(url) |
| 6 | Suppressions, stats, and webhook logs | Message delivery processor | recipient suppression check | legge | app/lib/message_dequeuer/outgoing_message_processor.rb:71 | suppression_list.get(:recipient |
| 7 | Message delivery processor | DNS nameservers | MX and A/AAAA queries for recipient domain | chiama | app/senders/smtp_sender.rb:165 | DNSResolver.local.mx(@domain |
| 8 | Message delivery processor | External SMTP servers | DKIM-signed email via SMTP/STARTTLS | chiama | app/senders/smtp_sender.rb:89 | @current_endpoint.send_message |
| 9 | Message delivery processor | Deliveries and spam checks | Sent, SoftFail, HardFail, or Held delivery record | scrive | lib/postal/message_db/delivery.rb:16 | message.database.insert("deliveries" |
| 10 | Message delivery processor | Suppressions, stats, and webhook logs | live throughput stats and suppression updates | scrive | app/lib/message_dequeuer/outgoing_message_processor.rb:160 | suppression_list.add(:recipient |
| 11 | Message delivery processor | Webhooks and webhook queue | MessageSent, MessageDelayed, MessageDeliveryFailed, or MessageHeld event | scrive | lib/postal/message_db/delivery.rb:56 | WebhookRequest.trigger |
| 12 | Message delivery processor | Queued messages | queue deletion or retry_after update | scrive | app/lib/message_dequeuer/outgoing_message_processor.rb:180 | queued_message.retry_later |

### Incoming message reception and routing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | External SMTP servers, SMTP listener and protocol handler, Routes and endpoints, Stored messages and raw bodies, Queued messages, Message delivery processor, Customer webhook and HTTP endpoints, Deliveries and spam checks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | SMTP listener and protocol handler | Inbound SMTP delivery matching a server route |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Customer webhook and HTTP endpoints | incoming email delivered via HTTP POST |
| state change | External SMTP servers | incoming email forwarded via SMTP |
| state change | Deliveries and spam checks | incoming routing outcome recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External SMTP servers | SMTP listener and protocol handler | incoming SMTP email for a routed domain | chiama | app/lib/smtp_server/client.rb:376 | Route.find_by_name_and_domain |
| 2 | Routes and endpoints | SMTP listener and protocol handler | matching route and endpoint definitions | legge | app/lib/smtp_server/client.rb:376 | Route.find_by_name_and_domain(uname, domain) |
| 3 | SMTP listener and protocol handler | Stored messages and raw bodies | incoming message per primary and additional route endpoints | scrive | app/models/route.rb:144 | message.save |
| 4 | SMTP listener and protocol handler | Queued messages | queued incoming message for routing | scrive | lib/postal/message_db/message.rb:604 | add_to_message_queue if queue |
| 5 | Queued messages | Message delivery processor | locked incoming queued message | legge | app/lib/message_dequeuer/single_message_processor.rb:16 | IncomingMessageProcessor |
| 6 | Routes and endpoints | Message delivery processor | route mode, spam mode, and HTTP/SMTP/Address endpoint config | legge | app/lib/message_dequeuer/incoming_message_processor.rb:164 | case queued_message.message.endpoint |
| 7 | Message delivery processor | Customer webhook and HTTP endpoints | signed JSON or form-encoded incoming email POST | chiama | app/senders/http_sender.rb:28 | Postal::HTTP.post(@endpoint.url, request_options) |
| 8 | Message delivery processor | External SMTP servers | forwarded email to SMTP endpoint or AddressEndpoint | chiama | app/lib/message_dequeuer/incoming_message_processor.rb:166 | sender_for(SMTPSender |
| 9 | Message delivery processor | Deliveries and spam checks | delivery status for incoming route | scrive | app/lib/message_dequeuer/incoming_message_processor.rb:126 | create_delivery "Processed" |

### Bounce correlation for returned mail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | External SMTP servers, SMTP listener and protocol handler, Organizations and servers, Stored messages and raw bodies, Queued messages, Message delivery processor, Deliveries and spam checks, Webhooks and webhook queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | SMTP listener and protocol handler | Inbound bounce email addressed to <server_token>@<return_path_domain> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Deliveries and spam checks | original outgoing message marked Bounced |
| state change | Webhooks and webhook queue | MessageBounced webhook queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External SMTP servers | SMTP listener and protocol handler | DSN bounce sent to server return-path address | chiama | app/lib/smtp_server/client.rb:327 | return_path_domain |
| 2 | Organizations and servers | SMTP listener and protocol handler | server matched by return-path token | legge | app/lib/smtp_server/client.rb:330 | ::Server.where(token: uname) |
| 3 | SMTP listener and protocol handler | Stored messages and raw bodies | incoming bounce message marked bounce=1 | scrive | app/lib/smtp_server/client.rb:528 | message.bounce = 1 |
| 4 | SMTP listener and protocol handler | Queued messages | queued bounce for correlation | scrive | app/lib/smtp_server/client.rb:529 | message.save |
| 5 | Queued messages | Message delivery processor | bounce message dequeued | legge | app/lib/message_dequeuer/incoming_message_processor.rb:34 | queued_message.message.bounce |
| 6 | Stored messages and raw bodies | Message delivery processor | original outgoing message matched via X-Postal-MsgID | legge | lib/postal/message_db/message.rb:512 | X-Postal-MsgID: |
| 7 | Message delivery processor | Deliveries and spam checks | Bounced delivery entry on original message | scrive | lib/postal/message_db/message.rb:467 | create_delivery("Bounced" |
| 8 | Message delivery processor | Webhooks and webhook queue | MessageBounced webhook event | scrive | lib/postal/message_db/message.rb:469 | WebhookRequest.trigger(server, "MessageBounced" |

### Click and open tracking via tracking middleware

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Email recipient, Browser, Click and open tracking middleware, Organizations and servers, Tracking links, clicks, and loads, Stored messages and raw bodies, Webhooks and webhook queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Click and open tracking middleware | GET /img/:server_token/:message_token and GET /:server_token/:link_token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Tracking links, clicks, and loads | open or click persisted |
| state change | Webhooks and webhook queue | tracking event queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Email recipient | Browser | opens email image or clicks rewritten link | attiva | lib/postal/message_parser.rb:140 | /img/#{@message.server.token}/ |
| 2 | Browser | Click and open tracking middleware | HTTP GET on tracking domain with X-Postal-Track-Host header | chiama | lib/tracking_middleware.rb:12 | HTTP_X_POSTAL_TRACK_HOST |
| 3 | Organizations and servers | Click and open tracking middleware | mail server resolved by server_token | legge | lib/tracking_middleware.rb:102 | ::Server.find_by_token(token) |
| 4 | Tracking links, clicks, and loads | Click and open tracking middleware | target URL for link_token | legge | lib/tracking_middleware.rb:67 | message_db.select(:links, where: { token: link_token } |
| 5 | Click and open tracking middleware | Tracking links, clicks, and loads | new load or click event row with IP and user agent | scrive | lib/tracking_middleware.rb:75 | message_db.insert(:clicks |
| 6 | Click and open tracking middleware | Stored messages and raw bodies | updated loaded or clicked timestamp on message | scrive | lib/tracking_middleware.rb:74 | message_db.update(:messages, { clicked: time } |
| 7 | Click and open tracking middleware | Webhooks and webhook queue | MessageLoaded or MessageLinkClicked webhook event | scrive | lib/tracking_middleware.rb:85 | WebhookRequest.trigger(message_db.server, "MessageLinkClicked" |
| 8 | Click and open tracking middleware | Browser | 1x1 PNG tracking pixel or 307 redirect to destination URL | trasferisce | lib/tracking_middleware.rb:98 | [307, { "Location" => link["url"] } |

### Web UI test message dispatch and queue inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Organization user, Messages and queue views, Stored messages and raw bodies, Deliveries and spam checks, Queued messages, Legacy HTTP API, Mail client application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Messages and queue views | POST /org/:org_permalink/servers/:server_id/messages and retry/inspect routes |
| rotta | Legacy HTTP API | POST /api/v1/messages/message and POST /api/v1/messages/deliveries |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Queued messages | test or retried message queued |
| shown value | Messages and queue views | message inspection pages and search results rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization user | Messages and queue views | test outgoing/incoming email submission or retry/cancel-hold action | attiva | app/views/messages/new.html.haml:19 | form_tag [organization, @server, :messages] |
| 2 | Messages and queue views | Stored messages and raw bodies | new test message or hold cancellation | scrive | app/controllers/messages_controller.rb:35 | @message.create_messages |
| 3 | Messages and queue views | Queued messages | manual requeue, immediate retry, or queue removal | scrive | app/controllers/messages_controller.rb:131 | @message.queued_message.retry_now |
| 4 | Stored messages and raw bodies | Messages and queue views | filtered message list and message details | legge | app/controllers/messages_controller.rb:222 | messages_with_pagination |
| 5 | Deliveries and spam checks | Messages and queue views | delivery logs and spam check scores | legge | app/controllers/messages_controller.rb:108 | @message.spam_checks |
| 6 | Mail client application | Legacy HTTP API | API query for message details or deliveries | chiama | config/routes.rb:7 | /api/v1/messages/message |
| 7 | Stored messages and raw bodies | Legacy HTTP API | message metadata, bodies, and attachments | legge | app/controllers/legacy_api/messages_controller.rb:162 | @current_credential.server.message(id.to_i) |
| 8 | Deliveries and spam checks | Legacy HTTP API | delivery attempt history | legge | app/controllers/legacy_api/messages_controller.rb:114 | message.deliveries.map |

### Domain ownership verification and DNS checks

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Organization user, Domains and tracking domains views, Domains and tracking domains, DNS nameservers, Application mailer, Application SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Domains and tracking domains views | POST verify, check, regenerate_dkim, and track_domains check routes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Domains and tracking domains | domain marked verified, DNS statuses updated, or pending DKIM promoted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization user | Domains and tracking domains views | domain add, verify, DNS check, or DKIM key rotation request | attiva | app/views/domains/_verify_with_dns.html.haml:12 | Verify TXT record |
| 2 | Domains and tracking domains views | Domains and tracking domains | new domain, pending DKIM RSA key, or verification timestamp | scrive | app/controllers/domains_controller.rb:37 | if @domain.save |
| 3 | Domains and tracking domains views | DNS nameservers | TXT, MX, CNAME, and SPF/DKIM record lookups | chiama | app/models/domain.rb:208 | resolver.txt(name) |
| 4 | Domains and tracking domains views | Application mailer | domain verification code email when verifying by email | chiama | app/controllers/domains_controller.rb:85 | AppMailer.verify_domain |
| 5 | Application mailer | Application SMTP server | 6-digit domain verification email | chiama | app/mailers/app_mailer.rb:9 | Verify your ownership of |
| 6 | Domains and tracking domains | Domains and tracking domains views | SPF, DKIM, MX, return-path, and CNAME status | legge | app/views/domains/setup.html.haml:34 | @domain.spf_status |

### Signed webhook delivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Webhooks and webhook queue, Webhook delivery processor, Configuration and signing key files, Customer webhook and HTTP endpoints, Suppressions, stats, and webhook logs, Webhooks views, Organization user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Webhook delivery processor | Worker thread polling webhook_requests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Customer webhook and HTTP endpoints | signed event webhook POSTed |
| state change | Suppressions, stats, and webhook logs | webhook attempt history logged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhooks and webhook queue | Webhook delivery processor | locked ready webhook_requests row | legge | app/lib/worker/jobs/process_webhook_requests_job.rb:22 | WebhookRequest.unlocked |
| 2 | Configuration and signing key files | Webhook delivery processor | RSA private signing key for X-Postal-Signature-256 | legge | lib/postal/http.rb:46 | Postal.signer.sign64 |
| 3 | Webhook delivery processor | Customer webhook and HTTP endpoints | SSRF-checked signed JSON POST payload | chiama | app/services/webhook_delivery_service.rb:37 | Postal::HTTP.post(@webhook_request.url |
| 4 | Webhook delivery processor | Suppressions, stats, and webhook logs | recorded webhook attempt status code and body | scrive | app/services/webhook_delivery_service.rb:54 | message_db.webhooks.record |
| 5 | Webhook delivery processor | Webhooks and webhook queue | request deletion on 2xx or retry backoff schedule | scrive | app/services/webhook_delivery_service.rb:71 | @webhook_request.destroy! |
| 6 | Suppressions, stats, and webhook logs | Webhooks views | paginated webhook delivery history | legge | app/controllers/webhooks_controller.rb:41 | message_db.webhooks.list |
| 7 | Webhooks views | Organization user | webhook delivery attempt status and response body | trasferisce | app/views/webhooks/_header.html.haml:4 | View History |

### Spam and virus inspection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, tecnico |
| nodes | Message delivery processor, Message inspection pipeline, Rspamd, SpamAssassin, ClamAV, Stored messages and raw bodies, Deliveries and spam checks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Message delivery processor | Uninspected incoming or outbound-threshold message dequeued |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Stored messages and raw bodies | spam_score and threat status updated |
| state change | Deliveries and spam checks | spam_checks rows inserted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message delivery processor | Message inspection pipeline | message and scope (incoming or outgoing) | chiama | lib/postal/message_db/message.rb:531 | MessageInspection.scan(self, scope&.to_sym) |
| 2 | Message inspection pipeline | Rspamd | raw message POSTed to /checkv2 | chiama | lib/postal/message_inspectors/rspamd.rb:36 | Net::HTTP::Post.new("/checkv2") |
| 3 | Message inspection pipeline | SpamAssassin | raw message sent over SPAMC/1.2 TCP socket | chiama | lib/postal/message_inspectors/spam_assassin.rb:17 | REPORT SPAMC/1.2 |
| 4 | Message inspection pipeline | ClamAV | raw message streamed via zINSTREAM TCP socket | chiama | lib/postal/message_inspectors/clamav.rb:13 | zINSTREAM |
| 5 | Message inspection pipeline | Stored messages and raw bodies | inspected flag, total spam_score, and threat details | scrive | lib/postal/message_db/message.rb:534 | update(inspected: true, spam_score: |
| 6 | Message inspection pipeline | Deliveries and spam checks | individual spam rule scores and descriptions | scrive | lib/postal/message_db/message.rb:537 | database.insert_multi(:spam_checks |

### JWKS public signing key publication

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Mail client application, JWKS signing key endpoint, Configuration and signing key files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | JWKS signing key endpoint | GET /.well-known/jwks.json |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Mail client application | public RS256 JWK set JSON returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mail client application | JWKS signing key endpoint | GET /.well-known/jwks.json | chiama | config/routes.rb:102 | .well-known/jwks.json |
| 2 | Configuration and signing key files | JWKS signing key endpoint | RSA signing key exported as RS256 JWK | legge | lib/postal/signer.rb:47 | JWT::JWK.new(private_key |
| 3 | JWKS signing key endpoint | Mail client application | JSON Web Key Set document | trasferisce | app/controllers/well_known_controller.rb:12 | JWT::JWK::Set.new(Postal.signer.jwk).export.to_json |

### Send-limit and server suspension notifications

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Scheduled maintenance tasks, Organizations and servers, Application mailer, Application SMTP server, Webhooks and webhook queue, Administrator, Organizations and servers overview, CLI and operational scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduled maintenance tasks | SendNotificationsScheduledTask running every minute |
| rotta | Organizations and servers overview | POST /org/:org_permalink/servers/:id/suspend |
| comando | CLI and operational scripts | bin/postal test-app-smtp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application SMTP server | notification email dispatched |
| state change | Webhooks and webhook queue | send-limit webhook queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organizations and servers | Scheduled maintenance tasks | servers approaching or exceeding send limits | legge | app/scheduled_tasks/send_notifications_scheduled_task.rb:6 | Server.send_send_limit_notifications |
| 2 | Scheduled maintenance tasks | Application mailer | send-limit warning email for organization users | chiama | app/models/server.rb:215 | AppMailer.send("server_send_limit_#{type}" |
| 3 | Scheduled maintenance tasks | Webhooks and webhook queue | SendLimitApproaching or SendLimitExceeded webhook | scrive | app/models/server.rb:219 | WebhookRequest.trigger(self, "SendLimit |
| 4 | Administrator | Organizations and servers overview | POST suspend server with reason | attiva | app/controllers/servers_controller.rb:87 | @server.suspend(params[:reason]) |
| 5 | Organizations and servers overview | Organizations and servers | suspended_at and suspension_reason | scrive | app/models/server.rb:279 | save! |
| 6 | Organizations and servers overview | Application mailer | server suspension notification | chiama | app/models/server.rb:281 | AppMailer.server_suspended(self).deliver |
| 7 | Administrator | CLI and operational scripts | bin/postal test-app-smtp <address> | attiva | bin/postal:52 | script/test_app_smtp.rb |
| 8 | CLI and operational scripts | Application mailer | SMTP diagnostic test email | chiama | script/test_app_smtp.rb:18 | AppMailer.test_message(ARGV[0]).deliver |
| 9 | Application mailer | Application SMTP server | notification and test emails over SMTP | chiama | config/initializers/smtp.rb:7 | ActionMailer::Base.delivery_method = :smtp |

### User profile update and raw message download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Organization user, Administration and account settings views, Users and sessions, Messages and queue views, Stored messages and raw bodies |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administration and account settings views | PATCH /settings |
| rotta | Messages and queue views | GET download and GET attachment routes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users and sessions | user settings updated |
| returned value | Organization user | raw .eml or attachment file downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization user | Administration and account settings views | updated name, email, time zone, or password | attiva | app/views/user/edit.html.haml:6 | form_for @user, :url => settings_path |
| 2 | Users and sessions | Administration and account settings views | current user profile and password verification | legge | app/controllers/user_controller.rb:37 | authenticate_with_previous_password_first |
| 3 | Administration and account settings views | Users and sessions | saved account profile changes | scrive | app/controllers/user_controller.rb:55 | if @user.save |
| 4 | Organization user | Messages and queue views | request to download raw .eml or attachment | attiva | app/views/messages/_message_header.html.haml:38 | download_organization_server_message_path |
| 5 | Stored messages and raw bodies | Messages and queue views | raw RFC 5322 email or decoded attachment bytes | legge | app/controllers/messages_controller.rb:122 | send_data @message.raw_message |
| 6 | Messages and queue views | Organization user | .eml file or attachment download | trasferisce | app/controllers/messages_controller.rb:114 | send_data attachment.body |

### Scheduled message retention and suppression cleanup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Scheduled maintenance tasks, Organizations and servers, Stored messages and raw bodies, Deliveries and spam checks, Tracking links, clicks, and loads, Suppressions, stats, and webhook logs, Users and sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduled maintenance tasks | Daily 03:00 retention/suppression tasks and hourly webhook/session/held-expiry tasks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Stored messages and raw bodies | expired raw tables and messages deleted |
| state change | Suppressions, stats, and webhook logs | expired suppressions and webhook logs removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organizations and servers | Scheduled maintenance tasks | server retention days and raw storage limits | legge | app/scheduled_tasks/process_message_retention_scheduled_task.rb:6 | Server.all.each |
| 2 | Scheduled maintenance tasks | Stored messages and raw bodies | drop expired raw-YYYY-MM-DD tables and old messages | scrive | lib/postal/message_db/provisioner.rb:126 | drop_table(table) |
| 3 | Scheduled maintenance tasks | Deliveries and spam checks | delete deliveries and spam_checks for expired messages | scrive | lib/postal/message_db/provisioner.rb:139 | DELETE FROM |
| 4 | Scheduled maintenance tasks | Tracking links, clicks, and loads | delete clicks and loads for expired messages | scrive | lib/postal/message_db/provisioner.rb:137 | clicks |
| 5 | Scheduled maintenance tasks | Suppressions, stats, and webhook logs | prune expired suppression rows and old webhook request logs | scrive | app/scheduled_tasks/prune_suppression_lists_scheduled_task.rb:8 | suppression_list.prune |
| 6 | Scheduled maintenance tasks | Users and sessions | cleanup expired Authie sessions | scrive | app/scheduled_tasks/cleanup_authie_sessions_scheduled_task.rb:8 | Authie::Session.cleanup |

### Mail server creation and MessageDB provisioning

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Organization user, Organizations and servers overview, Organizations and servers, Message database, MariaDB |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Organizations and servers overview | POST /org/:org_permalink/servers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Organizations and servers | new mail server created |
| state change | MariaDB | per-server MessageDB database provisioned and migrated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization user | Organizations and servers overview | new mail server name, permalink, mode, priority, and IP pool | attiva | app/views/servers/new.html.haml:7 | Build a new mail server |
| 2 | Organizations and servers overview | Organizations and servers | new Server record | scrive | app/controllers/servers_controller.rb:37 | if @server.save |
| 3 | Organizations and servers | Message database | after_create provision callback | chiama | app/models/server.rb:95 | message_db.provisioner.provision |
| 4 | Message database | MariaDB | CREATE DATABASE and 20 MessageDB schema migrations | scrive | lib/postal/message_db/provisioner.rb:38 | CREATE DATABASE |

### Global user creation via CLI and admin UI

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, CLI and operational scripts, Administration and account settings views, Users and sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI and operational scripts | bin/postal make-user |
| rotta | Administration and account settings views | POST /users |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users and sessions | admin or organization user created in users table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | CLI and operational scripts | bin/postal make-user interactive email, name, and password | attiva | bin/postal:48 | script/make_user.rb |
| 2 | CLI and operational scripts | Users and sessions | new verified global admin user record | scrive | app/util/user_creator.rb:23 | if user.save |
| 3 | Administrator | Administration and account settings views | new user form on /users | attiva | app/controllers/users_controller.rb:19 | def create |
| 4 | Administration and account settings views | Users and sessions | new user and organization memberships | scrive | app/controllers/users_controller.rb:21 | if @user.save |

### IP pool and routing administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Organization user, Administration and account settings views, Routing and endpoints views, Credentials views, IP pools and rules, Routes and endpoints, Credentials |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administration and account settings views | IP pools, IP addresses, and IP pool rules routes |
| rotta | Routing and endpoints views | Routes and endpoints CRUD routes |
| rotta | Credentials views | Credentials CRUD routes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | IP pools and rules | outbound IP pools and rules updated |
| state change | Routes and endpoints | inbound routes and endpoints updated |
| state change | Credentials | API/SMTP credentials created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Administration and account settings views | IP pool, IPv4/IPv6 address, and organization pool assignments | attiva | app/controllers/ip_pools_controller.rb:16 | def create |
| 2 | Administration and account settings views | IP pools and rules | saved IP pools, addresses, and routing rules | scrive | app/controllers/ip_pools_controller.rb:18 | if @ip_pool.save |
| 3 | Organization user | Routing and endpoints views | incoming route and HTTP/SMTP/Address endpoint settings | attiva | app/controllers/routes_controller.rb:18 | def create |
| 4 | Routing and endpoints views | Routes and endpoints | saved route and endpoint records | scrive | app/controllers/routes_controller.rb:20 | if @route.save |
| 5 | Organization user | Credentials views | SMTP, API, or SMTP-IP credential creation | attiva | app/controllers/credentials_controller.rb:18 | def create |
| 6 | Credentials views | Credentials | generated credential key or IP rule | scrive | app/controllers/credentials_controller.rb:20 | if @credential.save |

### Scheduled DNS checks, deletion actions, and queue tidying

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduled maintenance tasks, Worker locks and schedule state, Domains and tracking domains, DNS nameservers, Webhooks and webhook queue, Organizations and servers, Message database, Queued messages, Stored messages and raw bodies |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduled maintenance tasks | Worker tasks loop waking every 60 seconds and running due tasks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Worker locks and schedule state | next_run_after updated |
| state change | Queued messages | stale locks purged |
| state change | Message database | deleted server databases dropped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Worker locks and schedule state | Scheduled maintenance tasks | tasks role lock and due scheduled_tasks timestamps | legge | app/lib/worker/process.rb:244 | ScheduledTask.find_by(name: task.to_s) |
| 2 | Scheduled maintenance tasks | Worker locks and schedule state | renewed tasks role lock and next_run_after timestamp | scrive | app/lib/worker/process.rb:269 | scheduled_task.update!(next_run_after: next_run_after) |
| 3 | Domains and tracking domains | Scheduled maintenance tasks | domains and track domains due for hourly DNS check | legge | app/scheduled_tasks/check_all_dns_scheduled_task.rb:6 | Domain.where.not(dns_checked_at: nil) |
| 4 | Scheduled maintenance tasks | DNS nameservers | periodic SPF, DKIM, MX, return-path, and CNAME queries | chiama | app/scheduled_tasks/check_all_dns_scheduled_task.rb:8 | domain.check_dns(:auto) |
| 5 | Scheduled maintenance tasks | Webhooks and webhook queue | DomainDNSError webhook on failed auto check | scrive | app/models/concerns/has_dns_checks.rb:23 | WebhookRequest.trigger(owner, "DomainDNSError" |
| 6 | Organizations and servers | Scheduled maintenance tasks | soft-deleted organizations and servers | legge | app/scheduled_tasks/action_deletions_scheduled_task.rb:6 | Organization.deleted.each |
| 7 | Scheduled maintenance tasks | Message database | DROP DATABASE on permanently destroyed server | scrive | app/models/server.rb:101 | message_db.provisioner.drop |
| 8 | Scheduled maintenance tasks | Queued messages | removal of stale-locked queued messages | scrive | app/scheduled_tasks/tidy_queued_messages_task.rb:9 | message.destroy |
| 9 | Scheduled maintenance tasks | Stored messages and raw bodies | cancellation of expired held messages | scrive | app/scheduled_tasks/expire_held_messages_scheduled_task.rb:12 | messages.each(&:cancel_hold) |

### Process health checks, metrics, error reporting, and logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Prometheus, Worker health and metrics server, SMTP health and metrics server, Background worker, SMTP server, Web application, Sentry, Graylog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Worker health and metrics server | GET /health and GET /metrics on port 9090 |
| rotta | SMTP health and metrics server | GET /health and GET /metrics on port 9091 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Prometheus | metrics scraped |
| state change | Sentry | exceptions recorded |
| state change | Graylog | GELF logs delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Worker health and metrics server | GET /metrics on port 9090 | chiama | script/worker.rb:9 | HealthServer.start( |
| 2 | Worker health and metrics server | Prometheus | Prometheus text exposition of worker job/task/latency metrics | trasferisce | app/util/health_server.rb:42 | Prometheus::Client::Formats::Text.marshal |
| 3 | Prometheus | SMTP health and metrics server | GET /metrics on port 9091 | chiama | script/smtp_server.rb:8 | HealthServer.start( |
| 4 | SMTP health and metrics server | Prometheus | Prometheus text exposition of SMTP connection/command/message metrics | trasferisce | app/lib/smtp_server/server.rb:312 | postal_smtp_server_connections_total |
| 5 | Background worker | Sentry | captured job and task exceptions | chiama | app/lib/worker/process.rb:289 | Sentry.capture_exception(e) |
| 6 | SMTP server | Sentry | captured SMTP socket/client exceptions | chiama | app/lib/smtp_server/server.rb:140 | Sentry.capture_exception(e |
| 7 | Web application | Sentry | captured Rails and TrackingMiddleware exceptions | chiama | config/initializers/sentry.rb:6 | Sentry.init |
| 8 | Web application | Graylog | structured request and mailer GELF log events | chiama | lib/postal/config.rb:133 | GELF::Notifier.new |
| 9 | Background worker | Graylog | structured worker job and task GELF log events | chiama | app/lib/worker/process.rb:277 | Postal.logger |
| 10 | SMTP server | Graylog | structured SMTP connection and protocol GELF log events | chiama | app/lib/smtp_server/server.rb:308 | Postal.logger |

### Database initialization and schema migrations

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Administrator, CLI and operational scripts, Main database, Message database, MariaDB |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI and operational scripts | bin/postal initialize, bin/postal upgrade, and bin/postal update |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | MariaDB | main database and all server MessageDB schemas migrated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | CLI and operational scripts | bin/postal initialize or bin/postal upgrade | attiva | bin/postal:28 | bundle exec rake db:create postal:update |
| 2 | CLI and operational scripts | Main database | db:create and db:schema:load or db:migrate | chiama | lib/tasks/postal.rake:35 | Rake::Task["db:migrate"].invoke |
| 3 | Main database | MariaDB | DDL statements updating main Postal schema | scrive | config/database.yml:10 | Postal::Config.main_db.database |
| 4 | CLI and operational scripts | Message database | enhanced db:migrate invoking postal:migrate_message_databases | chiama | lib/tasks/postal.rake:44 | postal:migrate_message_databases |
| 5 | Message database | MariaDB | DDL migrations applied across every server's MessageDB | scrive | lib/tasks/postal.rake:8 | server.message_db.provisioner.migrate |

### CI build, test suite, and container release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI and image release workflow, Container and deployment configuration, Docker Hub, NodeSource, RubyGems, GitHub Container Registry, Test suite, MariaDB |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and image release workflow | git push to any branch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub Container Registry | CI and release container images published |
| returned value | Test suite | RSpec suite pass/fail status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI and image release workflow | git push triggering CI workflow | attiva | .github/workflows/ci.yml:3 | on: [push] |
| 2 | CI and image release workflow | Container and deployment configuration | Docker build of ci and full targets | chiama | .github/workflows/ci.yml:39 | target: ci |
| 3 | Docker Hub | Container and deployment configuration | ruby:3.4.13-slim-bookworm and mariadb base images | legge | Dockerfile:1 | FROM ruby:3.4.13-slim-bookworm AS base |
| 4 | NodeSource | Container and deployment configuration | Node.js 20.x APT setup script | legge | Dockerfile:9 | deb.nodesource.com/setup_20.x |
| 5 | RubyGems | Container and deployment configuration | Bundler gem installation | legge | Dockerfile:42 | RUN bundle install |
| 6 | Container and deployment configuration | GitHub Container Registry | pushed ci, branch, latest, and stable images | scrive | .github/workflows/ci.yml:36 | ghcr.io/postalserver/postal:ci- |
| 7 | CI and image release workflow | Test suite | docker compose run postal sh -c 'bundle exec rspec' | chiama | .github/workflows/ci.yml:58 | bundle exec rspec |
| 8 | Test suite | MariaDB | test schema setup and RSpec database queries | scrive | docker-compose.yml:22 | mariadb: |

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
| bundler-project | . | Gemfile |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | web | . | bundler | Gemfile | Gemfile.lock | ruby, haml, erb, coffeescript, scss, javascript, html, shell, dockerfile, yaml, json | `[{"tool": "ruby", "version": "3.4.13", "declared_in": ".ruby-version"}, {"tool": "ruby", "version": "3.4.13", "declared_in": "Dockerfile"}, {"tool": "ruby", "version": "3.0", "declared_in": ".rubocop.yml"}, {"tool": "bundler", "version": "2.7.2", "declared_in": "Gemfile.lock"}, {"tool": "bundler", "version": "2.7.2", "declared_in": "Dockerfile"}, {"tool": "node", "version": "20.x", "declared_in": "Dockerfile"}]` | ruby, bundler, rails, activerecord, actionmailer, actionpack, actionview, sprockets, puma, rack, rackup, webrick, haml, erb, coffeescript, sass, scss, jquery, turbolinks, chartist, autoprefixer, uglifier, execjs, nodejs, mysql2, mariadb, mysql, nio4r, mail, net-smtp, resolv, authie, bcrypt, omniauth, openid-connect, jwt, secure-headers, konfig, dotenv, kaminari, klogger, gelf, graylog, sentry, prometheus, highline, chronic, rspec, factory-bot, webmock, timecop, shoulda-matchers, database-cleaner, rubocop, annotaterb, foreman, docker, docker-compose, github-actions, rspamd, spamassassin, clamav, gravatar | `{"command": "foreman start -f Procfile.dev", "declared_in": "bin/dev:9", "port": 5000}` | `{"command": "bundle exec rspec", "declared_in": ".github/workflows/ci.yml:58", "runner": "rspec", "source": "ci"}` | yes | Postal, a Rails mail delivery platform with a web UI and HTTP API, an SMTP server and a background worker. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | docker-compose.yml:23, config/database.yml:2, lib/postal/message_db/connection_pool.rb:65 | mariadb | config/database.yml, lib/postal/message_db/database.rb::Database, lib/postal/message_db/provisioner.rb::Provisioner, script/queue_size.rb |  |
|  | database | Gemfile:26, config/database.yml:2 | mysql | config/database.yml, lib/postal/message_db/connection_pool.rb::ConnectionPool.establish_connection |  |
| External SMTP servers | servizio o API | app/lib/smtp_client/endpoint.rb:55, app/senders/smtp_sender.rb:28, lib/postal/config_schema.rb:75 |  | app/senders/smtp_sender.rb::SMTPSender.send_message, app/lib/smtp_client/endpoint.rb::Endpoint.start_smtp_session, app/lib/smtp_client/endpoint.rb::Endpoint.send_message, script/send_html_email.rb |  |
| Application SMTP server | servizio o API | config/initializers/smtp.rb:7, lib/postal/config_schema.rb:408 |  | app/mailers/app_mailer.rb::AppMailer, app/controllers/domains_controller.rb::DomainsController.verify, app/models/concerns/has_authentication.rb::HasAuthentication.begin_password_reset, app/models/server.rb::Server.send_limit_warning, app/models/server.rb::Server.suspend, script/test_app_smtp.rb |  |
| Customer webhook and HTTP endpoints | servizio o API | lib/postal/http.rb:58, app/services/webhook_delivery_service.rb:37, app/senders/http_sender.rb:28 |  | app/services/webhook_delivery_service.rb::WebhookDeliveryService.send_request, app/senders/http_sender.rb::HTTPSender.send_message, lib/postal/http.rb::HTTP.request |  |
| DNS nameservers | servizio o API | app/lib/dns_resolver.rb:112, lib/postal/config_schema.rb:337 |  | app/lib/dns_resolver.rb::DNSResolver.dns, app/senders/smtp_sender.rb::SMTPSender.resolve_mx_records_for_domain, app/models/domain.rb::Domain.verify_with_dns, app/models/concerns/has_dns_checks.rb::HasDNSChecks.check_dns, app/models/track_domain.rb::TrackDomain.check_dns, lib/postal/http/address_guard.rb::AddressGuard.resolve |  |
| Rspamd | servizio o API | lib/postal/message_inspectors/rspamd.rb:29, lib/postal/config_schema.rb:469 |  | lib/postal/message_inspectors/rspamd.rb::Rspamd.request, lib/postal/message_inspector.rb::MessageInspector.inspectors |  |
| SpamAssassin | servizio o API | lib/postal/message_inspectors/spam_assassin.rb:16, lib/postal/config_schema.rb:499 |  | lib/postal/message_inspectors/spam_assassin.rb::SpamAssassin.inspect_message, lib/postal/message_inspector.rb::MessageInspector.inspectors |  |
| ClamAV | servizio o API | lib/postal/message_inspectors/clamav.rb:12, lib/postal/config_schema.rb:516 |  | lib/postal/message_inspectors/clamav.rb::Clamav.inspect_message, lib/postal/message_inspector.rb::MessageInspector.inspectors |  |
| OpenID Connect provider | autenticazione | config/initializers/omniauth.rb:17, Gemfile:44, lib/postal/config_schema.rb:562 |  | config/initializers/omniauth.rb, app/controllers/sessions_controller.rb::SessionsController.create_from_oidc, app/models/user.rb::User.find_from_oidc |  |
|  | servizio o API | config/initializers/sentry.rb:6, Gemfile:37 | sentry | config/initializers/sentry.rb, app/lib/worker/process.rb::Process.capture_errors, app/lib/smtp_server/server.rb::Server.run_event_loop, lib/tracking_middleware.rb::TrackingMiddleware.dispatch_image_request, lib/postal/message_parser.rb::MessageParser.generate |  |
|  | servizio o API | lib/postal/config.rb:133, Gemfile:15 | graylog | lib/postal/config.rb::Postal.graylog_logging_destination, lib/postal/config.rb::Postal.logger |  |
|  | servizio o API | app/util/health_server.rb:41, Gemfile:31 | prometheus | app/util/health_server.rb::HealthServer.metrics, app/lib/worker/process.rb::Process.setup_prometheus, app/lib/smtp_server/server.rb::Server.register_prometheus_metrics, app/lib/smtp_server/client.rb::Client.register_prometheus_metrics |  |
|  | servizio o API | app/models/user_invite.rb:37 | gravatar | app/models/user_invite.rb::UserInvite.avatar_url | https://secure.gravatar.com/avatar/ |
|  | servizio o API | .github/workflows/ci.yml:2, .github/workflows/close.yml:1 | github.actions | .github/workflows/ci.yml, .github/workflows/close.yml |  |
| GitHub Container Registry | altro | .github/workflows/ci.yml:30, .github/workflows/ci.yml:36, .github/workflows/ci.yml:129 |  | .github/workflows/ci.yml | https://ghcr.io |
|  | altro | Dockerfile:1, docker-compose.yml:23 | docker-hub | Dockerfile, docker-compose.yml |  |
| RubyGems | servizio o API | Gemfile:3, Dockerfile:42 |  | Gemfile, Dockerfile | https://rubygems.org |
|  | altro | Dockerfile:9 | nodesource | Dockerfile | https://deb.nodesource.com/setup_20.x |

## 9. Entry points

### route

| module | method | path | handler | at | auth | literal | middleware | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | GET | /api/v1/send/message | app/controllers/legacy_api/send_controller.rb::SendController.message | config/routes.rb:5 | X-Server-API-Key |  |  |  |
| . | POST | /api/v1/send/message | app/controllers/legacy_api/send_controller.rb::SendController.message | config/routes.rb:5 | X-Server-API-Key |  |  |  |
| . | PATCH | /api/v1/send/message | app/controllers/legacy_api/send_controller.rb::SendController.message | config/routes.rb:5 | X-Server-API-Key |  |  |  |
| . | PUT | /api/v1/send/message | app/controllers/legacy_api/send_controller.rb::SendController.message | config/routes.rb:5 | X-Server-API-Key |  |  |  |
| . | GET | /api/v1/send/raw | app/controllers/legacy_api/send_controller.rb::SendController.raw | config/routes.rb:6 | X-Server-API-Key |  |  |  |
| . | POST | /api/v1/send/raw | app/controllers/legacy_api/send_controller.rb::SendController.raw | config/routes.rb:6 | X-Server-API-Key |  |  |  |
| . | PATCH | /api/v1/send/raw | app/controllers/legacy_api/send_controller.rb::SendController.raw | config/routes.rb:6 | X-Server-API-Key |  |  |  |
| . | PUT | /api/v1/send/raw | app/controllers/legacy_api/send_controller.rb::SendController.raw | config/routes.rb:6 | X-Server-API-Key |  |  |  |
| . | GET | /api/v1/messages/message | app/controllers/legacy_api/messages_controller.rb::MessagesController.message | config/routes.rb:7 | X-Server-API-Key |  |  |  |
| . | POST | /api/v1/messages/message | app/controllers/legacy_api/messages_controller.rb::MessagesController.message | config/routes.rb:7 | X-Server-API-Key |  |  |  |
| . | PATCH | /api/v1/messages/message | app/controllers/legacy_api/messages_controller.rb::MessagesController.message | config/routes.rb:7 | X-Server-API-Key |  |  |  |
| . | PUT | /api/v1/messages/message | app/controllers/legacy_api/messages_controller.rb::MessagesController.message | config/routes.rb:7 | X-Server-API-Key |  |  |  |
| . | GET | /api/v1/messages/deliveries | app/controllers/legacy_api/messages_controller.rb::MessagesController.deliveries | config/routes.rb:8 | X-Server-API-Key |  |  |  |
| . | POST | /api/v1/messages/deliveries | app/controllers/legacy_api/messages_controller.rb::MessagesController.deliveries | config/routes.rb:8 | X-Server-API-Key |  |  |  |
| . | PATCH | /api/v1/messages/deliveries | app/controllers/legacy_api/messages_controller.rb::MessagesController.deliveries | config/routes.rb:8 | X-Server-API-Key |  |  |  |
| . | PUT | /api/v1/messages/deliveries | app/controllers/legacy_api/messages_controller.rb::MessagesController.deliveries | config/routes.rb:8 | X-Server-API-Key |  |  |  |
| . | GET | / | app/controllers/organizations_controller.rb::OrganizationsController.index | config/routes.rb:106 | login_required | root "organizations#index" |  |  |
| . | GET | /login | app/controllers/sessions_controller.rb::SessionsController | config/routes.rb:92 |  | "login" |  |  |
| . | POST | /login | app/controllers/sessions_controller.rb::SessionsController.create | config/routes.rb:93 |  | "login" |  |  |
| . | DELETE | /logout | app/controllers/sessions_controller.rb::SessionsController.destroy | config/routes.rb:94 | login_required | "logout" |  |  |
| . | POST | /persist | app/controllers/sessions_controller.rb::SessionsController.persist | config/routes.rb:90 | login_required | "persist" |  |  |
| . | GET | /login/reset | app/controllers/sessions_controller.rb::SessionsController.begin_password_reset | config/routes.rb:95 |  | "login/reset" |  |  |
| . | POST | /login/reset | app/controllers/sessions_controller.rb::SessionsController.begin_password_reset | config/routes.rb:95 |  | "login/reset" |  |  |
| . | GET | /login/reset/:token | app/controllers/sessions_controller.rb::SessionsController.finish_password_reset | config/routes.rb:96 |  | "login/reset/:token" |  |  |
| . | POST | /login/reset/:token | app/controllers/sessions_controller.rb::SessionsController.finish_password_reset | config/routes.rb:96 |  | "login/reset/:token" |  |  |
| . | POST | /auth/oidc |  | config/initializers/omniauth.rb:17 |  | provider :openid_connect | config/initializers/omniauth.rb | OmniAuth middleware request phase route when OIDC is enabled |
| . | GET | /auth/oidc/callback | app/controllers/sessions_controller.rb::SessionsController.create_from_oidc | config/routes.rb:99 |  | "auth/oidc/callback" |  |  |
| . | GET | /.well-known/jwks.json | app/controllers/well_known_controller.rb::WellKnownController.jwks | config/routes.rb:102 |  | ".well-known/jwks.json" |  |  |
| . | GET | /ip | app/controllers/sessions_controller.rb::SessionsController.ip | config/routes.rb:104 |  | "ip" |  |  |
| . | GET | /settings | app/controllers/user_controller.rb::UserController.edit | config/routes.rb:88 | login_required | "settings" |  |  |
| . | PATCH | /settings | app/controllers/user_controller.rb::UserController.update | config/routes.rb:89 | login_required | "settings" |  |  |
| . | GET | /organizations/new | app/controllers/organizations_controller.rb::OrganizationsController.new | config/routes.rb:82 | admin_required | resources :organizations |  |  |
| . | POST | /organizations | app/controllers/organizations_controller.rb::OrganizationsController.create | config/routes.rb:82 | admin_required | resources :organizations |  |  |
| . | GET | /organizations/:id/edit | app/controllers/organizations_controller.rb::OrganizationsController.edit | config/routes.rb:82 | login_required | resources :organizations |  |  |
| . | PATCH | /organizations/:id | app/controllers/organizations_controller.rb::OrganizationsController.update | config/routes.rb:82 | login_required | resources :organizations |  |  |
| . | DELETE | /organizations/:id | app/controllers/organizations_controller.rb::OrganizationsController.destroy | config/routes.rb:82 | admin_required | resources :organizations |  |  |
| . | GET | /users | app/controllers/users_controller.rb::UsersController.index | config/routes.rb:83 | admin_required | resources :users |  |  |
| . | GET | /users/new | app/controllers/users_controller.rb::UsersController.new | config/routes.rb:83 | admin_required | resources :users |  |  |
| . | POST | /users | app/controllers/users_controller.rb::UsersController.create | config/routes.rb:83 | admin_required | resources :users |  |  |
| . | GET | /users/:id/edit | app/controllers/users_controller.rb::UsersController.edit | config/routes.rb:83 | admin_required | resources :users |  |  |
| . | PATCH | /users/:id | app/controllers/users_controller.rb::UsersController.update | config/routes.rb:83 | admin_required | resources :users |  |  |
| . | DELETE | /users/:id | app/controllers/users_controller.rb::UsersController.destroy | config/routes.rb:83 | admin_required | resources :users |  |  |
| . | GET | /ip_pools | app/controllers/ip_pools_controller.rb::IPPoolsController.index | config/routes.rb:84 | admin_required | resources :ip_pools |  |  |
| . | GET | /ip_pools/new | app/controllers/ip_pools_controller.rb::IPPoolsController.new | config/routes.rb:84 | admin_required | resources :ip_pools |  |  |
| . | POST | /ip_pools | app/controllers/ip_pools_controller.rb::IPPoolsController.create | config/routes.rb:84 | admin_required | resources :ip_pools |  |  |
| . | GET | /ip_pools/:id/edit | app/controllers/ip_pools_controller.rb::IPPoolsController | config/routes.rb:84 | admin_required | resources :ip_pools |  |  |
| . | PATCH | /ip_pools/:id | app/controllers/ip_pools_controller.rb::IPPoolsController.update | config/routes.rb:84 | admin_required | resources :ip_pools |  |  |
| . | DELETE | /ip_pools/:id | app/controllers/ip_pools_controller.rb::IPPoolsController.destroy | config/routes.rb:84 | admin_required | resources :ip_pools |  |  |
| . | GET | /ip_pools/:ip_pool_id/ip_addresses/new | app/controllers/ip_addresses_controller.rb::IPAddressesController.new | config/routes.rb:85 | admin_required | resources :ip_addresses |  |  |
| . | POST | /ip_pools/:ip_pool_id/ip_addresses | app/controllers/ip_addresses_controller.rb::IPAddressesController.create | config/routes.rb:85 | admin_required | resources :ip_addresses |  |  |
| . | GET | /ip_pools/:ip_pool_id/ip_addresses/:id/edit | app/controllers/ip_addresses_controller.rb::IPAddressesController | config/routes.rb:85 | admin_required | resources :ip_addresses |  |  |
| . | PATCH | /ip_pools/:ip_pool_id/ip_addresses/:id | app/controllers/ip_addresses_controller.rb::IPAddressesController.update | config/routes.rb:85 | admin_required | resources :ip_addresses |  |  |
| . | DELETE | /ip_pools/:ip_pool_id/ip_addresses/:id | app/controllers/ip_addresses_controller.rb::IPAddressesController.destroy | config/routes.rb:85 | admin_required | resources :ip_addresses |  |  |
| . | GET | /org/:org_permalink | app/controllers/servers_controller.rb::ServersController.index | config/routes.rb:75 | login_required | root "servers#index" |  |  |
| . | GET | /org/:org_permalink/settings | app/controllers/organizations_controller.rb::OrganizationsController.edit | config/routes.rb:76 | login_required | "settings" |  |  |
| . | PATCH | /org/:org_permalink/settings | app/controllers/organizations_controller.rb::OrganizationsController.update | config/routes.rb:77 | login_required | "settings" |  |  |
| . | GET | /org/:org_permalink/delete | app/controllers/organizations_controller.rb::OrganizationsController | config/routes.rb:78 | admin_required | "delete" |  |  |
| . | DELETE | /org/:org_permalink/delete | app/controllers/organizations_controller.rb::OrganizationsController.destroy | config/routes.rb:79 | admin_required | "delete" |  |  |
| . | GET | /org/:org_permalink/ip_pools | app/controllers/organization_ip_pools_controller.rb::OrganizationIPPoolsController.index | config/routes.rb:72 | login_required | resources :ip_pools |  |  |
| . | PUT | /org/:org_permalink/ip_pools/assignments | app/controllers/organization_ip_pools_controller.rb::OrganizationIPPoolsController.assignments | config/routes.rb:73 | admin_required | put :assignments |  |  |
| . | GET | /org/:org_permalink/ip_pool_rules | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.index | config/routes.rb:71 | login_required | resources :ip_pool_rules |  |  |
| . | GET | /org/:org_permalink/ip_pool_rules/new | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.new | config/routes.rb:71 | login_required | resources :ip_pool_rules |  |  |
| . | POST | /org/:org_permalink/ip_pool_rules | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.create | config/routes.rb:71 | login_required | resources :ip_pool_rules |  |  |
| . | GET | /org/:org_permalink/ip_pool_rules/:id/edit | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController | config/routes.rb:71 | login_required | resources :ip_pool_rules |  |  |
| . | PATCH | /org/:org_permalink/ip_pool_rules/:id | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.update | config/routes.rb:71 | login_required | resources :ip_pool_rules |  |  |
| . | DELETE | /org/:org_permalink/ip_pool_rules/:id | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.destroy | config/routes.rb:71 | login_required | resources :ip_pool_rules |  |  |
| . | GET | /org/:org_permalink/domains | app/controllers/domains_controller.rb::DomainsController.index | config/routes.rb:11 | login_required | resources :domains |  |  |
| . | GET | /org/:org_permalink/domains/new | app/controllers/domains_controller.rb::DomainsController.new | config/routes.rb:11 | login_required | resources :domains |  |  |
| . | POST | /org/:org_permalink/domains | app/controllers/domains_controller.rb::DomainsController.create | config/routes.rb:11 | login_required | resources :domains |  |  |
| . | DELETE | /org/:org_permalink/domains/:id | app/controllers/domains_controller.rb::DomainsController.destroy | config/routes.rb:11 | login_required | resources :domains |  |  |
| . | GET | /org/:org_permalink/domains/:id/verify | app/controllers/domains_controller.rb::DomainsController.verify | config/routes.rb:12 | login_required | match :verify |  |  |
| . | POST | /org/:org_permalink/domains/:id/verify | app/controllers/domains_controller.rb::DomainsController.verify | config/routes.rb:12 | login_required | match :verify |  |  |
| . | GET | /org/:org_permalink/domains/:id/setup | app/controllers/domains_controller.rb::DomainsController.setup | config/routes.rb:13 | login_required | get :setup |  |  |
| . | POST | /org/:org_permalink/domains/:id/check | app/controllers/domains_controller.rb::DomainsController.check | config/routes.rb:14 | login_required | post :check |  |  |
| . | POST | /org/:org_permalink/domains/:id/regenerate_dkim | app/controllers/domains_controller.rb::DomainsController.regenerate_dkim | config/routes.rb:15 | login_required | post :regenerate_dkim |  |  |
| . | POST | /org/:org_permalink/domains/:id/cancel_dkim_regeneration | app/controllers/domains_controller.rb::DomainsController.cancel_dkim_regeneration | config/routes.rb:16 | login_required | post :cancel_dkim_regeneration |  |  |
| . | GET | /org/:org_permalink/servers/new | app/controllers/servers_controller.rb::ServersController.new | config/routes.rb:18 | login_required | resources :servers |  |  |
| . | POST | /org/:org_permalink/servers | app/controllers/servers_controller.rb::ServersController.create | config/routes.rb:18 | login_required | resources :servers |  |  |
| . | GET | /org/:org_permalink/servers/:id | app/controllers/servers_controller.rb::ServersController.show | config/routes.rb:18 | login_required | resources :servers |  |  |
| . | GET | /org/:org_permalink/servers/:id/edit | app/controllers/servers_controller.rb::ServersController | config/routes.rb:18 | login_required | resources :servers |  |  |
| . | PATCH | /org/:org_permalink/servers/:id | app/controllers/servers_controller.rb::ServersController.update | config/routes.rb:18 | login_required | resources :servers |  |  |
| . | DELETE | /org/:org_permalink/servers/:id | app/controllers/servers_controller.rb::ServersController.destroy | config/routes.rb:18 | login_required | resources :servers |  |  |
| . | GET | /org/:org_permalink/servers/:id/limits | app/controllers/servers_controller.rb::ServersController | config/routes.rb:59 | login_required | get :limits |  |  |
| . | GET | /org/:org_permalink/servers/:id/retention | app/controllers/servers_controller.rb::ServersController | config/routes.rb:60 | login_required | get :retention |  |  |
| . | GET | /org/:org_permalink/servers/:id/queue | app/controllers/servers_controller.rb::ServersController.queue | config/routes.rb:61 | login_required | get :queue |  |  |
| . | GET | /org/:org_permalink/servers/:id/spam | app/controllers/servers_controller.rb::ServersController | config/routes.rb:62 | login_required | get :spam |  |  |
| . | GET | /org/:org_permalink/servers/:id/delete | app/controllers/servers_controller.rb::ServersController | config/routes.rb:63 | login_required | get :delete |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/help/outgoing | app/controllers/help_controller.rb::HelpController.outgoing | config/routes.rb:64 | login_required | "help/outgoing" |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/help/incoming | app/controllers/help_controller.rb::HelpController | config/routes.rb:65 | login_required | "help/incoming" |  |  |
| . | GET | /org/:org_permalink/servers/:id/advanced | app/controllers/servers_controller.rb::ServersController | config/routes.rb:66 | admin_required | get :advanced |  |  |
| . | POST | /org/:org_permalink/servers/:id/suspend | app/controllers/servers_controller.rb::ServersController.suspend | config/routes.rb:67 | admin_required | post :suspend |  |  |
| . | POST | /org/:org_permalink/servers/:id/unsuspend | app/controllers/servers_controller.rb::ServersController.unsuspend | config/routes.rb:68 | admin_required | post :unsuspend |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/domains | app/controllers/domains_controller.rb::DomainsController.index | config/routes.rb:19 | login_required | resources :domains |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/domains/new | app/controllers/domains_controller.rb::DomainsController.new | config/routes.rb:19 | login_required | resources :domains |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/domains | app/controllers/domains_controller.rb::DomainsController.create | config/routes.rb:19 | login_required | resources :domains |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/domains/:id | app/controllers/domains_controller.rb::DomainsController.destroy | config/routes.rb:19 | login_required | resources :domains |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/domains/:id/verify | app/controllers/domains_controller.rb::DomainsController.verify | config/routes.rb:20 | login_required | match :verify |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/domains/:id/verify | app/controllers/domains_controller.rb::DomainsController.verify | config/routes.rb:20 | login_required | match :verify |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/domains/:id/setup | app/controllers/domains_controller.rb::DomainsController.setup | config/routes.rb:21 | login_required | get :setup |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/domains/:id/check | app/controllers/domains_controller.rb::DomainsController.check | config/routes.rb:22 | login_required | post :check |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/domains/:id/regenerate_dkim | app/controllers/domains_controller.rb::DomainsController.regenerate_dkim | config/routes.rb:23 | login_required | post :regenerate_dkim |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/domains/:id/cancel_dkim_regeneration | app/controllers/domains_controller.rb::DomainsController.cancel_dkim_regeneration | config/routes.rb:24 | login_required | post :cancel_dkim_regeneration |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/track_domains | app/controllers/track_domains_controller.rb::TrackDomainsController.index | config/routes.rb:26 | login_required | resources :track_domains |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/track_domains/new | app/controllers/track_domains_controller.rb::TrackDomainsController.new | config/routes.rb:26 | login_required | resources :track_domains |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/track_domains | app/controllers/track_domains_controller.rb::TrackDomainsController.create | config/routes.rb:26 | login_required | resources :track_domains |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/track_domains/:id/edit | app/controllers/track_domains_controller.rb::TrackDomainsController | config/routes.rb:26 | login_required | resources :track_domains |  |  |
| . | PATCH | /org/:org_permalink/servers/:server_id/track_domains/:id | app/controllers/track_domains_controller.rb::TrackDomainsController.update | config/routes.rb:26 | login_required | resources :track_domains |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/track_domains/:id | app/controllers/track_domains_controller.rb::TrackDomainsController.destroy | config/routes.rb:26 | login_required | resources :track_domains |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/track_domains/:id/toggle_ssl | app/controllers/track_domains_controller.rb::TrackDomainsController.toggle_ssl | config/routes.rb:27 | login_required | post :toggle_ssl |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/track_domains/:id/check | app/controllers/track_domains_controller.rb::TrackDomainsController.check | config/routes.rb:28 | login_required | post :check |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/credentials | app/controllers/credentials_controller.rb::CredentialsController.index | config/routes.rb:30 | login_required | resources :credentials |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/credentials/new | app/controllers/credentials_controller.rb::CredentialsController.new | config/routes.rb:30 | login_required | resources :credentials |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/credentials | app/controllers/credentials_controller.rb::CredentialsController.create | config/routes.rb:30 | login_required | resources :credentials |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/credentials/:id/edit | app/controllers/credentials_controller.rb::CredentialsController | config/routes.rb:30 | login_required | resources :credentials |  |  |
| . | PATCH | /org/:org_permalink/servers/:server_id/credentials/:id | app/controllers/credentials_controller.rb::CredentialsController.update | config/routes.rb:30 | login_required | resources :credentials |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/credentials/:id | app/controllers/credentials_controller.rb::CredentialsController.destroy | config/routes.rb:30 | login_required | resources :credentials |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/routes | app/controllers/routes_controller.rb::RoutesController.index | config/routes.rb:31 | login_required | resources :routes |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/routes/new | app/controllers/routes_controller.rb::RoutesController.new | config/routes.rb:31 | login_required | resources :routes |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/routes | app/controllers/routes_controller.rb::RoutesController.create | config/routes.rb:31 | login_required | resources :routes |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/routes/:id/edit | app/controllers/routes_controller.rb::RoutesController | config/routes.rb:31 | login_required | resources :routes |  |  |
| . | PATCH | /org/:org_permalink/servers/:server_id/routes/:id | app/controllers/routes_controller.rb::RoutesController.update | config/routes.rb:31 | login_required | resources :routes |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/routes/:id | app/controllers/routes_controller.rb::RoutesController.destroy | config/routes.rb:31 | login_required | resources :routes |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/http_endpoints | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.index | config/routes.rb:32 | login_required | resources :http_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/http_endpoints/new | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.new | config/routes.rb:32 | login_required | resources :http_endpoints |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/http_endpoints | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.create | config/routes.rb:32 | login_required | resources :http_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/http_endpoints/:id/edit | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController | config/routes.rb:32 | login_required | resources :http_endpoints |  |  |
| . | PATCH | /org/:org_permalink/servers/:server_id/http_endpoints/:id | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.update | config/routes.rb:32 | login_required | resources :http_endpoints |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/http_endpoints/:id | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.destroy | config/routes.rb:32 | login_required | resources :http_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/smtp_endpoints | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.index | config/routes.rb:33 | login_required | resources :smtp_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/smtp_endpoints/new | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.new | config/routes.rb:33 | login_required | resources :smtp_endpoints |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/smtp_endpoints | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.create | config/routes.rb:33 | login_required | resources :smtp_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/smtp_endpoints/:id/edit | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController | config/routes.rb:33 | login_required | resources :smtp_endpoints |  |  |
| . | PATCH | /org/:org_permalink/servers/:server_id/smtp_endpoints/:id | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.update | config/routes.rb:33 | login_required | resources :smtp_endpoints |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/smtp_endpoints/:id | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.destroy | config/routes.rb:33 | login_required | resources :smtp_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/address_endpoints | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.index | config/routes.rb:34 | login_required | resources :address_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/address_endpoints/new | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.new | config/routes.rb:34 | login_required | resources :address_endpoints |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/address_endpoints | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.create | config/routes.rb:34 | login_required | resources :address_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/address_endpoints/:id/edit | app/controllers/address_endpoints_controller.rb::AddressEndpointsController | config/routes.rb:34 | login_required | resources :address_endpoints |  |  |
| . | PATCH | /org/:org_permalink/servers/:server_id/address_endpoints/:id | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.update | config/routes.rb:34 | login_required | resources :address_endpoints |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/address_endpoints/:id | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.destroy | config/routes.rb:34 | login_required | resources :address_endpoints |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/ip_pool_rules | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.index | config/routes.rb:35 | login_required | resources :ip_pool_rules |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/ip_pool_rules/new | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.new | config/routes.rb:35 | login_required | resources :ip_pool_rules |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/ip_pool_rules | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.create | config/routes.rb:35 | login_required | resources :ip_pool_rules |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/ip_pool_rules/:id/edit | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController | config/routes.rb:35 | login_required | resources :ip_pool_rules |  |  |
| . | PATCH | /org/:org_permalink/servers/:server_id/ip_pool_rules/:id | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.update | config/routes.rb:35 | login_required | resources :ip_pool_rules |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/ip_pool_rules/:id | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.destroy | config/routes.rb:35 | login_required | resources :ip_pool_rules |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/new | app/controllers/messages_controller.rb::MessagesController.new | config/routes.rb:36 | login_required | resources :messages |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/messages | app/controllers/messages_controller.rb::MessagesController.create | config/routes.rb:36 | login_required | resources :messages |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id | app/controllers/messages_controller.rb::MessagesController | config/routes.rb:36 | login_required | resources :messages |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/incoming | app/controllers/messages_controller.rb::MessagesController.incoming | config/routes.rb:37 | login_required | get :incoming |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/outgoing | app/controllers/messages_controller.rb::MessagesController.outgoing | config/routes.rb:38 | login_required | get :outgoing |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/held | app/controllers/messages_controller.rb::MessagesController.held | config/routes.rb:39 | login_required | get :held |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/activity | app/controllers/messages_controller.rb::MessagesController.activity | config/routes.rb:40 | login_required | get :activity |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/plain | app/controllers/messages_controller.rb::MessagesController | config/routes.rb:41 | login_required | get :plain |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/html | app/controllers/messages_controller.rb::MessagesController | config/routes.rb:42 | login_required | get :html |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/html_raw | app/controllers/messages_controller.rb::MessagesController.html_raw | config/routes.rb:43 | login_required | get :html_raw |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/attachments | app/controllers/messages_controller.rb::MessagesController | config/routes.rb:44 | login_required | get :attachments |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/headers | app/controllers/messages_controller.rb::MessagesController | config/routes.rb:45 | login_required | get :headers |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/attachment | app/controllers/messages_controller.rb::MessagesController.attachment | config/routes.rb:46 | login_required | get :attachment |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/download | app/controllers/messages_controller.rb::MessagesController.download | config/routes.rb:47 | login_required | get :download |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/spam_checks | app/controllers/messages_controller.rb::MessagesController.spam_checks | config/routes.rb:48 | login_required | get :spam_checks |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/messages/:id/retry | app/controllers/messages_controller.rb::MessagesController.retry | config/routes.rb:49 | login_required | post :retry |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/messages/:id/cancel_hold | app/controllers/messages_controller.rb::MessagesController.cancel_hold | config/routes.rb:50 | login_required | post :cancel_hold |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/suppressions | app/controllers/messages_controller.rb::MessagesController.suppressions | config/routes.rb:51 | login_required | get :suppressions |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/messages/:id/remove_from_queue | app/controllers/messages_controller.rb::MessagesController.remove_from_queue | config/routes.rb:52 | login_required | delete :remove_from_queue |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/messages/:id/deliveries | app/controllers/messages_controller.rb::MessagesController.deliveries | config/routes.rb:53 | login_required | get :deliveries |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/webhooks | app/controllers/webhooks_controller.rb::WebhooksController.index | config/routes.rb:55 | login_required | resources :webhooks |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/webhooks/new | app/controllers/webhooks_controller.rb::WebhooksController.new | config/routes.rb:55 | login_required | resources :webhooks |  |  |
| . | POST | /org/:org_permalink/servers/:server_id/webhooks | app/controllers/webhooks_controller.rb::WebhooksController.create | config/routes.rb:55 | login_required | resources :webhooks |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/webhooks/:id/edit | app/controllers/webhooks_controller.rb::WebhooksController | config/routes.rb:55 | login_required | resources :webhooks |  |  |
| . | PATCH | /org/:org_permalink/servers/:server_id/webhooks/:id | app/controllers/webhooks_controller.rb::WebhooksController.update | config/routes.rb:55 | login_required | resources :webhooks |  |  |
| . | DELETE | /org/:org_permalink/servers/:server_id/webhooks/:id | app/controllers/webhooks_controller.rb::WebhooksController.destroy | config/routes.rb:55 | login_required | resources :webhooks |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/webhooks/history | app/controllers/webhooks_controller.rb::WebhooksController.history | config/routes.rb:56 | login_required | get :history |  |  |
| . | GET | /org/:org_permalink/servers/:server_id/webhooks/history/:uuid | app/controllers/webhooks_controller.rb::WebhooksController.history_request | config/routes.rb:57 | login_required | "history/:uuid" |  |  |
| . | GET | /img/:server_token/:message_token | lib/tracking_middleware.rb::TrackingMiddleware.dispatch_image_request | lib/tracking_middleware.rb:19 |  | \/img\/ |  | Rack middleware active only when HTTP_X_POSTAL_TRACK_HOST=1 |
| . | GET | /:server_token/:link_token | lib/tracking_middleware.rb::TrackingMiddleware.dispatch_redirect_request | lib/tracking_middleware.rb:23 |  | ([a-z0-9-]+) |  | Rack middleware active only when HTTP_X_POSTAL_TRACK_HOST=1 |
| . | GET | / | app/util/health_server.rb::HealthServer.root | app/util/health_server.rb:19 |  | when "/" |  | WEBrick health server on worker port 9090 and SMTP server port 9091 |
| . | GET | /health | app/util/health_server.rb::HealthServer.ok | app/util/health_server.rb:15 |  | when "/health" |  | WEBrick health server on worker port 9090 and SMTP server port 9091 |
| . | GET | /metrics | app/util/health_server.rb::HealthServer.metrics | app/util/health_server.rb:17 |  | when "/metrics" |  | Prometheus metrics exposition on worker port 9090 and SMTP server port 9091 |

### page

| module | template | title | rendered_by | at | route |
| --- | --- | --- | --- | --- | --- |
| . | app/views/sessions/new.html.haml | Login | app/controllers/sessions_controller.rb::SessionsController | app/views/sessions/new.html.haml:1 | /login |
| . | app/views/sessions/begin_password_reset.html.haml | Reset your password | app/controllers/sessions_controller.rb::SessionsController.begin_password_reset | app/views/sessions/begin_password_reset.html.haml:1 | /login/reset |
| . | app/views/sessions/finish_password_reset.html.haml | Reset your password | app/controllers/sessions_controller.rb::SessionsController.finish_password_reset | app/views/sessions/finish_password_reset.html.haml:1 | /login/reset/:token |
| . | app/views/organizations/index.html.haml | Welcome | app/controllers/organizations_controller.rb::OrganizationsController.index | app/views/organizations/index.html.haml:1 | / |
| . | app/views/organizations/new.html.haml | Create a new organization | app/controllers/organizations_controller.rb::OrganizationsController.new | app/views/organizations/new.html.haml:1 | /organizations/new |
| . | app/views/organizations/edit.html.haml | Organization Settings | app/controllers/organizations_controller.rb::OrganizationsController.edit | app/views/organizations/edit.html.haml:1 | /org/:org_permalink/settings |
| . | app/views/organizations/delete.html.haml | Delete | app/controllers/organizations_controller.rb::OrganizationsController | app/views/organizations/delete.html.haml:1 | /org/:org_permalink/delete |
| . | app/views/servers/index.html.haml | Choose mail server | app/controllers/servers_controller.rb::ServersController.index | app/views/servers/index.html.haml:1 | /org/:org_permalink |
| . | app/views/servers/new.html.haml | Build new mail server | app/controllers/servers_controller.rb::ServersController.new | app/views/servers/new.html.haml:1 | /org/:org_permalink/servers/new |
| . | app/views/servers/show.html.haml | Server Overview | app/controllers/servers_controller.rb::ServersController.show | app/views/servers/show.html.haml:1 | /org/:org_permalink/servers/:id |
| . | app/views/servers/edit.html.haml | Settings | app/controllers/servers_controller.rb::ServersController | app/views/servers/edit.html.haml:1 | /org/:org_permalink/servers/:id/edit |
| . | app/views/servers/queue.html.haml | Messages Queue | app/controllers/servers_controller.rb::ServersController.queue | app/views/servers/queue.html.haml:1 | /org/:org_permalink/servers/:id/queue |
| . | app/views/servers/limits.html.haml | Limits | app/controllers/servers_controller.rb::ServersController | app/views/servers/limits.html.haml:1 | /org/:org_permalink/servers/:id/limits |
| . | app/views/servers/retention.html.haml | Message Retention | app/controllers/servers_controller.rb::ServersController | app/views/servers/retention.html.haml:1 | /org/:org_permalink/servers/:id/retention |
| . | app/views/servers/spam.html.haml | Spam Handling | app/controllers/servers_controller.rb::ServersController | app/views/servers/spam.html.haml:1 | /org/:org_permalink/servers/:id/spam |
| . | app/views/servers/advanced.html.haml | Advanced Settings | app/controllers/servers_controller.rb::ServersController | app/views/servers/advanced.html.haml:1 | /org/:org_permalink/servers/:id/advanced |
| . | app/views/servers/delete.html.haml | Delete Server | app/controllers/servers_controller.rb::ServersController | app/views/servers/delete.html.haml:1 | /org/:org_permalink/servers/:id/delete |
| . | app/views/messages/outgoing.html.haml | Outgoing Messages | app/controllers/messages_controller.rb::MessagesController.outgoing | app/views/messages/outgoing.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/outgoing |
| . | app/views/messages/incoming.html.haml | Incoming Messages | app/controllers/messages_controller.rb::MessagesController.incoming | app/views/messages/incoming.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/incoming |
| . | app/views/messages/held.html.haml | Held Messages | app/controllers/messages_controller.rb::MessagesController.held | app/views/messages/held.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/held |
| . | app/views/messages/suppressions.html.haml | Suppressions | app/controllers/messages_controller.rb::MessagesController.suppressions | app/views/messages/suppressions.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/suppressions |
| . | app/views/messages/new.html.haml | Send Message | app/controllers/messages_controller.rb::MessagesController.new | app/views/messages/new.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/new |
| . | app/views/messages/show.html.haml | Message Properties | app/controllers/messages_controller.rb::MessagesController | app/views/messages/show.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/:id |
| . | app/views/messages/activity.html.haml | Message Activity | app/controllers/messages_controller.rb::MessagesController.activity | app/views/messages/activity.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/:id/activity |
| . | app/views/messages/headers.html.haml | Message Headers | app/controllers/messages_controller.rb::MessagesController | app/views/messages/headers.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/:id/headers |
| . | app/views/messages/spam_checks.html.haml | Message Spam Checks | app/controllers/messages_controller.rb::MessagesController.spam_checks | app/views/messages/spam_checks.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/:id/spam_checks |
| . | app/views/messages/plain.html.haml | Message Plain Text | app/controllers/messages_controller.rb::MessagesController | app/views/messages/plain.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/:id/plain |
| . | app/views/messages/html.html.haml | Message HTML | app/controllers/messages_controller.rb::MessagesController | app/views/messages/html.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/:id/html |
| . | app/views/messages/attachments.html.haml | Message Attachments | app/controllers/messages_controller.rb::MessagesController | app/views/messages/attachments.html.haml:1 | /org/:org_permalink/servers/:server_id/messages/:id/attachments |
| . | app/views/domains/index.html.haml | Domains | app/controllers/domains_controller.rb::DomainsController.index | app/views/domains/index.html.haml:2 | /org/:org_permalink/servers/:server_id/domains |
| . | app/views/domains/new.html.haml | Add Domain | app/controllers/domains_controller.rb::DomainsController.new | app/views/domains/new.html.haml:2 | /org/:org_permalink/servers/:server_id/domains/new |
| . | app/views/domains/verify.html.haml | Verify Domain | app/controllers/domains_controller.rb::DomainsController.verify | app/views/domains/verify.html.haml:3 | /org/:org_permalink/servers/:server_id/domains/:id/verify |
| . | app/views/domains/setup.html.haml | Domain DNS Setup | app/controllers/domains_controller.rb::DomainsController.setup | app/views/domains/setup.html.haml:21 | /org/:org_permalink/servers/:server_id/domains/:id/setup |
| . | app/views/track_domains/index.html.haml | Tracking Domains | app/controllers/track_domains_controller.rb::TrackDomainsController.index | app/views/track_domains/index.html.haml:1 | /org/:org_permalink/servers/:server_id/track_domains |
| . | app/views/routes/index.html.haml | Routes | app/controllers/routes_controller.rb::RoutesController.index | app/views/routes/index.html.haml:1 | /org/:org_permalink/servers/:server_id/routes |
| . | app/views/http_endpoints/index.html.haml | HTTP Endpoints | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.index | app/views/http_endpoints/index.html.haml:1 | /org/:org_permalink/servers/:server_id/http_endpoints |
| . | app/views/smtp_endpoints/index.html.haml | SMTP Endpoints | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.index | app/views/smtp_endpoints/index.html.haml:1 | /org/:org_permalink/servers/:server_id/smtp_endpoints |
| . | app/views/address_endpoints/index.html.haml | Address Endpoints | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.index | app/views/address_endpoints/index.html.haml:1 | /org/:org_permalink/servers/:server_id/address_endpoints |
| . | app/views/credentials/index.html.haml | Credentials | app/controllers/credentials_controller.rb::CredentialsController.index | app/views/credentials/index.html.haml:1 | /org/:org_permalink/servers/:server_id/credentials |
| . | app/views/webhooks/index.html.haml | Webhooks | app/controllers/webhooks_controller.rb::WebhooksController.index | app/views/webhooks/index.html.haml:1 | /org/:org_permalink/servers/:server_id/webhooks |
| . | app/views/webhooks/history.html.haml | Webhook History | app/controllers/webhooks_controller.rb::WebhooksController.history | app/views/webhooks/history.html.haml:1 | /org/:org_permalink/servers/:server_id/webhooks/history |
| . | app/views/webhooks/history_request.html.haml | Webhook Request Detail | app/controllers/webhooks_controller.rb::WebhooksController.history_request | app/views/webhooks/history_request.html.haml:1 | /org/:org_permalink/servers/:server_id/webhooks/history/:uuid |
| . | app/views/users/index.html.haml | Users | app/controllers/users_controller.rb::UsersController.index | app/views/users/index.html.haml:1 | /users |
| . | app/views/user/edit.html.haml | My Settings | app/controllers/user_controller.rb::UserController.edit | app/views/user/edit.html.haml:1 | /settings |
| . | app/views/ip_pools/index.html.haml | IP Pools | app/controllers/ip_pools_controller.rb::IPPoolsController.index | app/views/ip_pools/index.html.haml:4 | /ip_pools |
| . | app/views/organization_ip_pools/index.html.haml | Organization IP Pools | app/controllers/organization_ip_pools_controller.rb::OrganizationIPPoolsController.index | app/views/organization_ip_pools/index.html.haml:1 | /org/:org_permalink/ip_pools |
| . | app/views/ip_pool_rules/index.html.haml | IP Pool Rules | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.index | app/views/ip_pool_rules/index.html.haml:2 | /org/:org_permalink/servers/:server_id/ip_pool_rules |
| . | app/views/help/outgoing.html.haml | Sending E-Mail Help | app/controllers/help_controller.rb::HelpController.outgoing | app/views/help/outgoing.html.haml:1 | /org/:org_permalink/servers/:server_id/help/outgoing |
| . | app/views/help/incoming.html.haml | Receiving E-Mail Help | app/controllers/help_controller.rb::HelpController | app/views/help/incoming.html.haml:1 | /org/:org_permalink/servers/:server_id/help/incoming |

### email

| module | template | subject | rendered_by | at |
| --- | --- | --- | --- | --- |
| . | app/views/app_mailer/verify_domain.text.erb | Verify your ownership of <domain> | app/mailers/app_mailer.rb::AppMailer.verify_domain | app/mailers/app_mailer.rb:9 |
| . | app/views/app_mailer/password_reset.text.erb | Reset your Postal password | app/mailers/app_mailer.rb::AppMailer.password_reset | app/mailers/app_mailer.rb:15 |
| . | app/views/app_mailer/server_send_limit_approaching.text.erb | [<server>] Mail server is approaching its send limit | app/mailers/app_mailer.rb::AppMailer.server_send_limit_approaching | app/mailers/app_mailer.rb:20 |
| . | app/views/app_mailer/server_send_limit_exceeded.text.erb | [<server>] Mail server has exceeded its send limit | app/mailers/app_mailer.rb::AppMailer.server_send_limit_exceeded | app/mailers/app_mailer.rb:25 |
| . | app/views/app_mailer/server_suspended.text.erb | [<server>] Your mail server has been suspended | app/mailers/app_mailer.rb::AppMailer.server_suspended | app/mailers/app_mailer.rb:30 |
| . | app/views/app_mailer/test_message.text.erb | Postal SMTP Test Message | app/mailers/app_mailer.rb::AppMailer.test_message | app/mailers/app_mailer.rb:34 |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| Login | app/views/sessions/new.html.haml | app/views/sessions/new.html.haml:7 | POST /login |
| Login with OIDC | app/views/sessions/new.html.haml | app/views/sessions/new.html.haml:12 | POST /auth/oidc |
| Forgotten your password? | app/views/sessions/new.html.haml | app/views/sessions/new.html.haml:23 | GET /login/reset |
| Continue (request password reset) | app/views/sessions/begin_password_reset.html.haml | app/views/sessions/begin_password_reset.html.haml:9 | POST /login/reset |
| Login (finish password reset) | app/views/sessions/finish_password_reset.html.haml | app/views/sessions/finish_password_reset.html.haml:10 | POST /login/reset/:token |
| Remember me | app/views/layouts/application.html.haml | app/views/layouts/application.html.haml:20 | POST /persist via remembering.coffee |
| Logout | app/views/layouts/application.html.haml | app/views/layouts/application.html.haml:46 | DELETE /logout |
| My Settings | app/views/layouts/application.html.haml | app/views/layouts/application.html.haml:41 | GET /settings |
| Update My Settings | app/views/user/edit.html.haml | app/views/user/edit.html.haml:6 | PATCH /settings |
| IP Pools | app/views/layouts/application.html.haml | app/views/layouts/application.html.haml:44 | GET /ip_pools |
| Users | app/views/layouts/application.html.haml | app/views/layouts/application.html.haml:45 | GET /users |
| Build a new mail server | app/views/servers/_sidebar.html.haml | app/views/servers/_sidebar.html.haml:16 | GET /org/:org_permalink/servers/new |
| Send Test Message | app/views/messages/new.html.haml | app/views/messages/new.html.haml:19 | POST /org/:org_permalink/servers/:server_id/messages |
| Download raw message | app/views/messages/_message_header.html.haml | app/views/messages/_message_header.html.haml:38 | GET /org/:org_permalink/servers/:server_id/messages/:id/download |
| Verify TXT record | app/views/domains/_verify_with_dns.html.haml | app/views/domains/_verify_with_dns.html.haml:12 | POST /org/:org_permalink/servers/:server_id/domains/:id/verify |
| Check my records are correct | app/views/domains/setup.html.haml | app/views/domains/setup.html.haml:28 | POST /org/:org_permalink/servers/:server_id/domains/:id/check |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| . | config.ru | config.ru:6 | Rack entry point loaded by Puma (config/puma.rb) |
| . | config/puma.rb | config/puma.rb:9 | bundle exec puma -C config/puma.rb (bin/postal:15, Procfile.dev:1) |
| . | script/smtp_server.rb | script/smtp_server.rb:13 | bundle exec ruby script/smtp_server.rb (bin/postal:19, Procfile.dev:3) |
| . | script/worker.rb | script/worker.rb:15 | bundle exec ruby script/worker.rb (bin/postal:23, Procfile.dev:2) |
| . | bin/postal | bin/postal:13 | Primary CLI dispatcher and Dockerfile CMD |
| . | bin/dev | bin/dev:9 | Starts all three local processes via Foreman and Procfile.dev |
| . | docker/wait-for.sh | docker/wait-for.sh:60 | Container ENTRYPOINT waiting for WAIT_FOR_TARGETS before exec |
| . | Rakefile | Rakefile:8 | Loads Rails and custom postal rake tasks |

### command

| module | what | at |
| --- | --- | --- |
| . | bin/postal web-server | bin/postal:14 |
| . | bin/postal smtp-server | bin/postal:18 |
| . | bin/postal worker | bin/postal:22 |
| . | bin/postal initialize | bin/postal:26 |
| . | bin/postal upgrade | bin/postal:31 |
| . | bin/postal update | bin/postal:35 |
| . | bin/postal console | bin/postal:39 |
| . | bin/postal default-dkim-record | bin/postal:43 |
| . | bin/postal make-user | bin/postal:47 |
| . | bin/postal test-app-smtp | bin/postal:51 |
| . | bin/postal version | bin/postal:55 |
| . | rake postal:migrate_message_databases | lib/tasks/postal.rake:5 |
| . | rake postal:generate_config_docs | lib/tasks/postal.rake:13 |
| . | rake postal:generate_helm_env_vars | lib/tasks/postal.rake:25 |
| . | rake postal:update | lib/tasks/postal.rake:30 |
| . | ruby script/generate_tls_certificate.rb | script/generate_tls_certificate.rb:6 |
| . | ruby script/insert-bounce.rb | script/insert-bounce.rb:16 |
| . | ruby script/queue_size.rb | script/queue_size.rb:7 |
| . | ruby script/send_html_email.rb | script/send_html_email.rb:46 |

### job

| module | what | symbol | at | consumer |
| --- | --- | --- | --- | --- |
| . | ProcessQueuedMessagesJob polling queued_messages every 5s | app/lib/worker/jobs/process_queued_messages_job.rb::ProcessQueuedMessagesJob.call | app/lib/worker/jobs/process_queued_messages_job.rb:7 | app/lib/worker/process.rb:28 |
| . | ProcessWebhookRequestsJob polling webhook_requests every 5s | app/lib/worker/jobs/process_webhook_requests_job.rb::ProcessWebhookRequestsJob.call | app/lib/worker/jobs/process_webhook_requests_job.rb:7 | app/lib/worker/process.rb:29 |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | ActionDeletionsScheduledTask (quarter past each hour) | app/scheduled_tasks/action_deletions_scheduled_task.rb::ActionDeletionsScheduledTask.call | app/scheduled_tasks/action_deletions_scheduled_task.rb:5 |
| . | CheckAllDNSScheduledTask (quarter past each hour) | app/scheduled_tasks/check_all_dns_scheduled_task.rb::CheckAllDNSScheduledTask.call | app/scheduled_tasks/check_all_dns_scheduled_task.rb:5 |
| . | CleanupAuthieSessionsScheduledTask (quarter past each hour) | app/scheduled_tasks/cleanup_authie_sessions_scheduled_task.rb::CleanupAuthieSessionsScheduledTask.call | app/scheduled_tasks/cleanup_authie_sessions_scheduled_task.rb:7 |
| . | ExpireHeldMessagesScheduledTask (quarter past each hour) | app/scheduled_tasks/expire_held_messages_scheduled_task.rb::ExpireHeldMessagesScheduledTask.call | app/scheduled_tasks/expire_held_messages_scheduled_task.rb:5 |
| . | ProcessMessageRetentionScheduledTask (daily 03:00) | app/scheduled_tasks/process_message_retention_scheduled_task.rb::ProcessMessageRetentionScheduledTask.call | app/scheduled_tasks/process_message_retention_scheduled_task.rb:5 |
| . | PruneSuppressionListsScheduledTask (daily 03:00) | app/scheduled_tasks/prune_suppression_lists_scheduled_task.rb::PruneSuppressionListsScheduledTask.call | app/scheduled_tasks/prune_suppression_lists_scheduled_task.rb:5 |
| . | PruneWebhookRequestsScheduledTask (quarter to each hour) | app/scheduled_tasks/prune_webhook_requests_scheduled_task.rb::PruneWebhookRequestsScheduledTask.call | app/scheduled_tasks/prune_webhook_requests_scheduled_task.rb:5 |
| . | SendNotificationsScheduledTask (every 1 minute) | app/scheduled_tasks/send_notifications_scheduled_task.rb::SendNotificationsScheduledTask.call | app/scheduled_tasks/send_notifications_scheduled_task.rb:5 |
| . | TidyQueuedMessagesTask (quarter to each hour) | app/scheduled_tasks/tidy_queued_messages_task.rb::TidyQueuedMessagesTask.call | app/scheduled_tasks/tidy_queued_messages_task.rb:5 |
| . | GitHub Actions stale issue/PR closer (daily 01:30 UTC) |  | .github/workflows/close.yml:4 |

### protocol

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | SMTP PROXY v1 handshake | app/lib/smtp_server/client.rb::Client.proxy | app/lib/smtp_server/client.rb:118 |
| . | SMTP EHLO/HELO commands | app/lib/smtp_server/client.rb::Client.ehlo | app/lib/smtp_server/client.rb:151 |
| . | SMTP STARTTLS command | app/lib/smtp_server/client.rb::Client.starttls | app/lib/smtp_server/client.rb:139 |
| . | SMTP AUTH PLAIN/LOGIN/CRAM-MD5 commands | app/lib/smtp_server/client.rb::Client.auth_plain | app/lib/smtp_server/client.rb:182 |
| . | SMTP MAIL FROM command | app/lib/smtp_server/client.rb::Client.mail_from | app/lib/smtp_server/client.rb:286 |
| . | SMTP RCPT TO command | app/lib/smtp_server/client.rb::Client.rcpt_to | app/lib/smtp_server/client.rb:305 |
| . | SMTP DATA and message commit | app/lib/smtp_server/client.rb::Client.data | app/lib/smtp_server/client.rb:409 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| . | lib/tracking_middleware.rb::TrackingMiddleware.call | config/application.rb:41 | Rack middleware ahead of HostAuthorization for tracking domains |
| . | lib/migration_waiter.rb::MigrationWaiter.wait_if_appropriate | config/initializers/_wait_for_migrations.rb:5 | at Rails boot when MIGRATION_WAITER_ENABLED is true |
| . | app/controllers/application_controller.rb::ApplicationController.login_required | app/controllers/application_controller.rb:9 | before every web controller action unless skipped |
| . | app/controllers/application_controller.rb::ApplicationController.set_timezone | app/controllers/application_controller.rb:10 | before every web controller action |
| . | app/controllers/legacy_api/base_controller.rb::BaseController.authenticate_as_server | app/controllers/legacy_api/base_controller.rb:34 | before every legacy API request |
| . | app/models/server.rb::Server | app/models/server.rb:93 | after_create provisions MessageDB; after_commit on destroy drops MessageDB |
| . | app/models/domain.rb::Domain.generate_dkim_key | app/models/domain.rb:62 | before_create generates RSA DKIM keypair |
| . | app/models/queued_message.rb::QueuedMessage.allocate_ip_address | app/models/queued_message.rb:39 | before_create allocates sending IP and sets server priority |
| . | app/models/track_domain.rb::TrackDomain.check_dns | app/models/track_domain.rb:38 | after_create verifies CNAME record |
| . | config/initializers/logging.rb | config/initializers/logging.rb:12 | ActiveSupport::Notifications subscriber for controller requests and ActionMailer deliveries |
| . | lib/tasks/postal.rake | lib/tasks/postal.rake:43 | enhances db:migrate to also run postal:migrate_message_databases |

### test

| module | at | runner |
| --- | --- | --- |
| . | spec/apis/legacy_api/messages/deliveries_spec.rb:5 | rspec |
| . | spec/apis/legacy_api/messages/message_spec.rb:5 | rspec |
| . | spec/apis/legacy_api/send/message_spec.rb:5 | rspec |
| . | spec/apis/legacy_api/send/raw_spec.rb:5 | rspec |
| . | spec/helpers/application_helper_spec.rb:5 | rspec |
| . | spec/lib/dkim_header_spec.rb:5 | rspec |
| . | spec/lib/dns_resolver_spec.rb:5 | rspec |
| . | spec/lib/message_dequeuer/base_spec.rb:7 | rspec |
| . | spec/lib/message_dequeuer/incoming_message_processor_spec.rb:7 | rspec |
| . | spec/lib/message_dequeuer/initial_message_processor_spec.rb:7 | rspec |
| . | spec/lib/message_dequeuer/outgoing_message_processor_spec.rb:7 | rspec |
| . | spec/lib/message_dequeuer/single_message_processor_spec.rb:7 | rspec |
| . | spec/lib/message_dequeuer/state_spec.rb:7 | rspec |
| . | spec/lib/message_dequeuer_spec.rb:5 | rspec |
| . | spec/lib/migration_waiter_spec.rb:5 | rspec |
| . | spec/lib/postal/http/address_guard_spec.rb:5 | rspec |
| . | spec/lib/postal/http_spec.rb:5 | rspec |
| . | spec/lib/postal/legacy_config_source_spec.rb:14 | rspec |
| . | spec/lib/postal/message_db/connection_pool_spec.rb:5 | rspec |
| . | spec/lib/postal/message_db/database_spec.rb:5 | rspec |
| . | spec/lib/postal/message_db/message_spec.rb:5 | rspec |
| . | spec/lib/postal/message_parser_spec.rb:5 | rspec |
| . | spec/lib/postal/signer_spec.rb:6 | rspec |
| . | spec/lib/postal_spec.rb:5 | rspec |
| . | spec/lib/query_string_spec.rb:5 | rspec |
| . | spec/lib/received_header_spec.rb:5 | rspec |
| . | spec/lib/smtp_client/endpoint_spec.rb:7 | rspec |
| . | spec/lib/smtp_client/server_spec.rb:7 | rspec |
| . | spec/lib/smtp_server/client/auth_spec.rb:7 | rspec |
| . | spec/lib/smtp_server/client/data_spec.rb:7 | rspec |
| . | spec/lib/smtp_server/client/finished_spec.rb:7 | rspec |
| . | spec/lib/smtp_server/client/helo_spec.rb:7 | rspec |
| . | spec/lib/smtp_server/client/mail_from_spec.rb:7 | rspec |
| . | spec/lib/smtp_server/client/proxy_spec.rb:7 | rspec |
| . | spec/lib/smtp_server/client/rcpt_to_spec.rb:7 | rspec |
| . | spec/lib/smtp_server/client_spec.rb:7 | rspec |
| . | spec/lib/tracking_middleware_spec.rb:6 | rspec |
| . | spec/lib/worker/jobs/process_queued_messages_job_spec.rb:8 | rspec |
| . | spec/lib/worker/jobs/process_webhook_requests_job_spec.rb:8 | rspec |
| . | spec/lib/worker/process_spec.rb:7 | rspec |
| . | spec/models/domain_spec.rb:42 | rspec |
| . | spec/models/http_endpoint_spec.rb:25 | rspec |
| . | spec/models/organization_spec.rb:27 | rspec |
| . | spec/models/outgoing_message_prototype_spec.rb:5 | rspec |
| . | spec/models/queued_message_spec.rb:32 | rspec |
| . | spec/models/server_spec.rb:47 | rspec |
| . | spec/models/user/authentication_spec.rb:5 | rspec |
| . | spec/models/user/oidc_spec.rb:5 | rspec |
| . | spec/models/user_spec.rb:31 | rspec |
| . | spec/models/worker_role_spec.rb:18 | rspec |
| . | spec/requests/domains_controller_spec.rb:5 | rspec |
| . | spec/requests/messages_controller_spec.rb:5 | rspec |
| . | spec/requests/sessions_controller_spec.rb:5 | rspec |
| . | spec/scheduled_tasks/tidy_queued_messages_task_spec.rb:5 | rspec |
| . | spec/senders/smtp_sender_spec.rb:5 | rspec |
| . | spec/services/webhook_delivery_service_spec.rb:5 | rspec |
| . | spec/views/domains/index.html.haml_spec.rb:5 | rspec |
| . | spec/views/domains/setup.html.haml_spec.rb:5 | rspec |

## 10. Routes and their callers

| kind | module | method | path | caller | handler | middleware |
| --- | --- | --- | --- | --- | --- | --- |
|  | . | POST | /login | app/views/sessions/new.html.haml:7 | app/controllers/sessions_controller.rb::SessionsController.create |  |
|  | . | POST | /auth/oidc | app/views/sessions/new.html.haml:12 |  | config/initializers/omniauth.rb |
|  | . | GET | /login/reset | app/views/sessions/new.html.haml:23 | app/controllers/sessions_controller.rb::SessionsController.begin_password_reset |  |
|  | . | POST | /login/reset | app/views/sessions/begin_password_reset.html.haml:9 | app/controllers/sessions_controller.rb::SessionsController.begin_password_reset |  |
|  | . | GET | /login | app/views/sessions/begin_password_reset.html.haml:14 | app/controllers/sessions_controller.rb::SessionsController |  |
|  | . | POST | /login/reset/:token | app/views/sessions/finish_password_reset.html.haml:10 | app/controllers/sessions_controller.rb::SessionsController.finish_password_reset |  |
| jQuery AJAX POST | . | POST | /persist | app/assets/javascripts/application/elements/remembering.coffee:7 | app/controllers/sessions_controller.rb::SessionsController.persist |  |
|  | . | GET | / | app/views/layouts/application.html.haml:24 | app/controllers/organizations_controller.rb::OrganizationsController.index |  |
|  | . | GET | /org/:org_permalink | app/views/layouts/application.html.haml:33 | app/controllers/servers_controller.rb::ServersController.index |  |
|  | . | GET | /org/:org_permalink/domains | app/views/layouts/application.html.haml:34 | app/controllers/domains_controller.rb::DomainsController.index |  |
|  | . | GET | /org/:org_permalink/settings | app/views/layouts/application.html.haml:35 | app/controllers/organizations_controller.rb::OrganizationsController.edit |  |
|  | . | GET | /organizations/new | app/views/layouts/application.html.haml:37 | app/controllers/organizations_controller.rb::OrganizationsController.new |  |
|  | . | GET | /settings | app/views/layouts/application.html.haml:41 | app/controllers/user_controller.rb::UserController.edit |  |
|  | . | GET | /ip_pools | app/views/layouts/application.html.haml:44 | app/controllers/ip_pools_controller.rb::IPPoolsController.index |  |
|  | . | GET | /users | app/views/layouts/application.html.haml:45 | app/controllers/users_controller.rb::UsersController.index |  |
|  | . | DELETE | /logout | app/views/layouts/application.html.haml:46 | app/controllers/sessions_controller.rb::SessionsController.destroy |  |
|  | . | PATCH | /settings | app/views/user/edit.html.haml:6 | app/controllers/user_controller.rb::UserController.update |  |
|  | . | GET | /org/:org_permalink/servers/:id | app/views/servers/_sidebar.html.haml:12 | app/controllers/servers_controller.rb::ServersController.show |  |
|  | . | GET | /org/:org_permalink/servers/new | app/views/servers/_sidebar.html.haml:16 | app/controllers/servers_controller.rb::ServersController.new |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/messages/outgoing | app/views/servers/_header.html.haml:55 | app/controllers/messages_controller.rb::MessagesController.outgoing |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/domains | app/views/servers/_header.html.haml:56 | app/controllers/domains_controller.rb::DomainsController.index |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/routes | app/views/servers/_header.html.haml:57 | app/controllers/routes_controller.rb::RoutesController.index |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/credentials | app/views/servers/_header.html.haml:58 | app/controllers/credentials_controller.rb::CredentialsController.index |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/webhooks | app/views/servers/_header.html.haml:59 | app/controllers/webhooks_controller.rb::WebhooksController.index |  |
|  | . | GET | /org/:org_permalink/servers/:id/edit | app/views/servers/_header.html.haml:60 | app/controllers/servers_controller.rb::ServersController |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/help/outgoing | app/views/servers/_header.html.haml:61 | app/controllers/help_controller.rb::HelpController.outgoing |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/messages/incoming | app/views/messages/_header.html.haml:4 | app/controllers/messages_controller.rb::MessagesController.incoming |  |
|  | . | GET | /org/:org_permalink/servers/:id/queue | app/views/messages/_header.html.haml:5 | app/controllers/servers_controller.rb::ServersController.queue |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/messages/held | app/views/messages/_header.html.haml:6 | app/controllers/messages_controller.rb::MessagesController.held |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/messages/new | app/views/messages/_header.html.haml:7 | app/controllers/messages_controller.rb::MessagesController.new |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/messages/suppressions | app/views/messages/_header.html.haml:8 | app/controllers/messages_controller.rb::MessagesController.suppressions |  |
|  | . | POST | /org/:org_permalink/servers/:server_id/messages | app/views/messages/new.html.haml:19 | app/controllers/messages_controller.rb::MessagesController.create |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/messages/:id/download | app/views/messages/_message_header.html.haml:38 | app/controllers/messages_controller.rb::MessagesController.download |  |
|  | . | POST | /org/:org_permalink/servers/:server_id/domains/:id/verify | app/views/domains/_verify_with_dns.html.haml:12 | app/controllers/domains_controller.rb::DomainsController.verify |  |
|  | . | POST | /org/:org_permalink/servers/:server_id/domains/:id/check | app/views/domains/setup.html.haml:28 | app/controllers/domains_controller.rb::DomainsController.check |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/track_domains | app/views/domains/_nav.html.haml:4 | app/controllers/track_domains_controller.rb::TrackDomainsController.index |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/http_endpoints | app/views/routes/_header.html.haml:4 | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.index |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/smtp_endpoints | app/views/routes/_header.html.haml:5 | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.index |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/address_endpoints | app/views/routes/_header.html.haml:6 | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.index |  |
|  | . | GET | /org/:org_permalink/servers/:server_id/webhooks/history | app/views/webhooks/_header.html.haml:4 | app/controllers/webhooks_controller.rb::WebhooksController.history |  |
| redirect when unauthenticated | . | GET | /login | app/controllers/application_controller.rb:21 | app/controllers/sessions_controller.rb::SessionsController |  |
| redirect after login | . | GET | / | app/controllers/sessions_controller.rb:13 | app/controllers/organizations_controller.rb::OrganizationsController.index |  |
| redirect after logout | . | GET | /login | app/controllers/sessions_controller.rb:22 | app/controllers/sessions_controller.rb::SessionsController |  |
| request spec | . | POST | /api/v1/send/message | spec/apis/legacy_api/send/message_spec.rb:9 | app/controllers/legacy_api/send_controller.rb::SendController.message |  |
| request spec | . | POST | /api/v1/send/raw | spec/apis/legacy_api/send/raw_spec.rb:9 | app/controllers/legacy_api/send_controller.rb::SendController.raw |  |
| request spec | . | POST | /api/v1/messages/message | spec/apis/legacy_api/messages/message_spec.rb:9 | app/controllers/legacy_api/messages_controller.rb::MessagesController.message |  |
| request spec | . | POST | /api/v1/messages/deliveries | spec/apis/legacy_api/messages/deliveries_spec.rb:9 | app/controllers/legacy_api/messages_controller.rb::MessagesController.deliveries |  |
| request spec | . | POST | /login | spec/requests/sessions_controller_spec.rb:10 | app/controllers/sessions_controller.rb::SessionsController.create |  |
| request spec | . | POST | /org/:org_permalink/servers/:server_id/domains/:id/regenerate_dkim | spec/requests/domains_controller_spec.rb:20 | app/controllers/domains_controller.rb::DomainsController.regenerate_dkim |  |
| request spec | . | GET | /org/:org_permalink/servers/:server_id/messages/:id/html_raw | spec/requests/messages_controller_spec.rb:27 | app/controllers/messages_controller.rb::MessagesController.html_raw |  |
| Rack test | . | GET | /img/:server_token/:message_token | spec/lib/tracking_middleware_spec.rb:28 | lib/tracking_middleware.rb::TrackingMiddleware.dispatch_image_request |  |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
|  |  | mariadb | ActiveRecord connection to main Postal database | config/database.yml:2 |  |
|  |  | mariadb | Mysql2 connection pool to per-server MessageDB databases | lib/postal/message_db/connection_pool.rb:65 | lib/postal/message_db/database.rb:317, lib/postal/message_db/provisioner.rb:38 |
|  |  | mariadb | direct Mysql2 count query on queued_messages | script/queue_size.rb:7 |  |
|  |  | External SMTP servers | outbound SMTP/STARTTLS/TLS connection and send_message | app/lib/smtp_client/endpoint.rb:55 | app/senders/smtp_sender.rb:89, app/lib/message_dequeuer/outgoing_message_processor.rb:142, app/lib/message_dequeuer/incoming_message_processor.rb:178 |
|  |  | Application SMTP server | ActionMailer SMTP delivery of password resets, domain verification, send limits, suspension notices, and CLI tests | config/initializers/smtp.rb:7 | app/mailers/app_mailer.rb:9, app/mailers/app_mailer.rb:15, app/mailers/app_mailer.rb:20, app/mailers/app_mailer.rb:25, app/mailers/app_mailer.rb:30, app/mailers/app_mailer.rb:34 |
| POST |  | Customer webhook and HTTP endpoints | SSRF-guarded, RSA-signed HTTP POST for webhooks and HTTP routing endpoints | lib/postal/http.rb:58 | app/services/webhook_delivery_service.rb:37, app/senders/http_sender.rb:28 |
|  |  | DNS nameservers | MX, A, AAAA, TXT, CNAME, NS, and PTR lookups | app/lib/dns_resolver.rb:112 | app/senders/smtp_sender.rb:165, app/models/domain.rb:208, app/models/concerns/has_dns_checks.rb:46, app/models/track_domain.rb:57 |
|  |  | DNS nameservers | host resolution prior to SSRF IP-range validation and connection pinning | lib/postal/http/address_guard.rb:139 |  |
| POST | /checkv2 | Rspamd | spam inspection of raw message via HTTP | lib/postal/message_inspectors/rspamd.rb:36 | lib/postal/message_inspection.rb:27 |
|  |  | SpamAssassin | REPORT SPAMC/1.2 TCP spam scan | lib/postal/message_inspectors/spam_assassin.rb:16 | lib/postal/message_inspection.rb:27 |
|  |  | ClamAV | zINSTREAM TCP antivirus scan | lib/postal/message_inspectors/clamav.rb:12 | lib/postal/message_inspection.rb:27 |
|  |  | OpenID Connect provider | OIDC discovery, browser authorization redirect, and token exchange | config/initializers/omniauth.rb:17 | app/controllers/sessions_controller.rb:75 |
|  |  | sentry | exception reporting across web, worker, SMTP server, tracking middleware, and parser | config/initializers/sentry.rb:6 | app/lib/worker/process.rb:289, app/lib/smtp_server/server.rb:140, lib/tracking_middleware.rb:48, lib/postal/message_parser.rb:60 |
|  |  | graylog | GELF log notifications when GELF_HOST is configured | lib/postal/config.rb:133 | lib/postal/config.rb:87 |
|  |  | gravatar | Gravatar avatar URL on legacy UserInvite model | app/models/user_invite.rb:37 |  |
|  |  | docker-hub | ruby:3.4.13-slim-bookworm base image pull | Dockerfile:1 |  |
|  |  | docker-hub | mariadb container image pull | docker-compose.yml:23 |  |
|  |  | nodesource | Node.js 20.x APT repository setup script | Dockerfile:9 |  |
|  |  | RubyGems | bundle install of gems from rubygems.org | Dockerfile:42 |  |
|  |  | GitHub Container Registry | push and pull of CI and release Postal images to ghcr.io | .github/workflows/ci.yml:36 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| main_db/organizations | SQL table | db/schema.rb:171, app/models/organization.rb:26 | entità | app/controllers/organizations_controller.rb::OrganizationsController.create, app/controllers/organizations_controller.rb::OrganizationsController.update, app/controllers/organizations_controller.rb::OrganizationsController.destroy, app/scheduled_tasks/action_deletions_scheduled_task.rb::ActionDeletionsScheduledTask.call | app/controllers/organizations_controller.rb::OrganizationsController.index, app/controllers/concerns/within_organization.rb::WithinOrganization.organization, app/models/user.rb::User.organizations_scope |
| main_db/servers | SQL table | db/schema.rb:229, app/models/server.rb:46 | entità | app/controllers/servers_controller.rb::ServersController.create, app/controllers/servers_controller.rb::ServersController.update, app/controllers/servers_controller.rb::ServersController.destroy, app/controllers/servers_controller.rb::ServersController.suspend, app/controllers/servers_controller.rb::ServersController.unsuspend, app/lib/message_dequeuer/outgoing_message_processor.rb::OutgoingMessageProcessor.check_send_limits, app/models/server.rb::Server.send_limit_warning, app/scheduled_tasks/action_deletions_scheduled_task.rb::ActionDeletionsScheduledTask.call | app/controllers/servers_controller.rb::ServersController.index, app/controllers/servers_controller.rb::ServersController.show, app/lib/smtp_server/client.rb::Client.rcpt_to, lib/tracking_middleware.rb::TrackingMiddleware.get_message_db_from_server_token, app/scheduled_tasks/send_notifications_scheduled_task.rb::SendNotificationsScheduledTask.call |
| main_db/users | SQL table | db/schema.rb:324, app/models/user.rb:30 | entità | app/controllers/users_controller.rb::UsersController.create, app/controllers/users_controller.rb::UsersController.update, app/controllers/users_controller.rb::UsersController.destroy, app/controllers/user_controller.rb::UserController.update, app/controllers/sessions_controller.rb::SessionsController.finish_password_reset, app/models/concerns/has_authentication.rb::HasAuthentication.begin_password_reset, app/models/user.rb::User.find_from_oidc, app/util/user_creator.rb::UserCreator.start | app/models/concerns/has_authentication.rb::HasAuthentication.authenticate, app/controllers/sessions_controller.rb::SessionsController.begin_password_reset, app/controllers/sessions_controller.rb::SessionsController.finish_password_reset, app/models/user.rb::User.find_from_oidc, app/controllers/users_controller.rb::UsersController.index |
| main_db/authie_sessions | SQL table | db/schema.rb:31 | entità | app/controllers/application_controller.rb::ApplicationController.login, app/controllers/sessions_controller.rb::SessionsController.destroy, app/controllers/sessions_controller.rb::SessionsController.persist, app/scheduled_tasks/cleanup_authie_sessions_scheduled_task.rb::CleanupAuthieSessionsScheduledTask.call | app/controllers/application_controller.rb::ApplicationController.login_required |
| main_db/organization_users | SQL join table | db/schema.rb:162, app/models/organization_user.rb:16 | entità | app/controllers/users_controller.rb::UsersController.create, app/controllers/users_controller.rb::UsersController.update, app/models/organization.rb::Organization.make_owner | app/models/organization.rb::Organization.user_assignment, app/models/user.rb::User.organizations_scope |
| main_db/user_invites | SQL table (legacy unrouted model) | db/schema.rb:315, app/models/user_invite.rb:19 | entità | app/models/user_invite.rb::UserInvite.accept, app/models/user_invite.rb::UserInvite.reject | app/controllers/user_controller.rb::UserController.new, app/controllers/user_controller.rb::UserController.create |
| main_db/domains | SQL table | db/schema.rb:77, app/models/domain.rb:43 | entità | app/controllers/domains_controller.rb::DomainsController.create, app/controllers/domains_controller.rb::DomainsController.destroy, app/controllers/domains_controller.rb::DomainsController.verify, app/controllers/domains_controller.rb::DomainsController.regenerate_dkim, app/controllers/domains_controller.rb::DomainsController.cancel_dkim_regeneration, app/models/concerns/has_dns_checks.rb::HasDNSChecks.check_dns | app/controllers/domains_controller.rb::DomainsController.index, app/models/server.rb::Server.authenticated_domain_for_address, app/scheduled_tasks/check_all_dns_scheduled_task.rb::CheckAllDNSScheduledTask.call, app/lib/dkim_header.rb::DKIMHeader |
| main_db/track_domains | SQL table | db/schema.rb:299, app/models/track_domain.rb:25 | entità | app/controllers/track_domains_controller.rb::TrackDomainsController.create, app/controllers/track_domains_controller.rb::TrackDomainsController.update, app/controllers/track_domains_controller.rb::TrackDomainsController.destroy, app/controllers/track_domains_controller.rb::TrackDomainsController.toggle_ssl, app/models/track_domain.rb::TrackDomain.check_dns | app/controllers/track_domains_controller.rb::TrackDomainsController.index, lib/postal/message_parser.rb::MessageParser.initialize, app/scheduled_tasks/check_all_dns_scheduled_task.rb::CheckAllDNSScheduledTask.call |
| main_db/track_certificates | SQL table (unused legacy table) | db/schema.rb:285 | entità |  |  |
| main_db/credentials | SQL table | db/schema.rb:64, app/models/credential.rb:20 | entità | app/controllers/credentials_controller.rb::CredentialsController.create, app/controllers/credentials_controller.rb::CredentialsController.update, app/controllers/credentials_controller.rb::CredentialsController.destroy, app/models/credential.rb::Credential.use | app/controllers/credentials_controller.rb::CredentialsController.index, app/controllers/legacy_api/base_controller.rb::BaseController.authenticate_as_server, app/lib/smtp_server/client.rb::Client.authenticate, app/lib/smtp_server/client.rb::Client.auth_cram_md5, app/lib/smtp_server/client.rb::Client.rcpt_to |
| main_db/routes | SQL table | db/schema.rb:208, app/models/route.rb:25 | entità | app/controllers/routes_controller.rb::RoutesController.create, app/controllers/routes_controller.rb::RoutesController.update, app/controllers/routes_controller.rb::RoutesController.destroy | app/controllers/routes_controller.rb::RoutesController.index, app/lib/smtp_server/client.rb::Client.rcpt_to, app/lib/smtp_server/client.rb::Client.finished, app/lib/message_dequeuer/incoming_message_processor.rb::IncomingMessageProcessor.find_route |
| main_db/additional_route_endpoints | SQL table | db/schema.rb:14, app/models/additional_route_endpoint.rb:15 | entità | app/models/route.rb::Route.save_additional_route_endpoints | app/models/route.rb::Route.create_messages |
| main_db/http_endpoints | SQL table | db/schema.rb:108, app/models/http_endpoint.rb:26 | entità | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.create, app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.update, app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.destroy | app/controllers/http_endpoints_controller.rb::HTTPEndpointsController.index, app/lib/message_dequeuer/incoming_message_processor.rb::IncomingMessageProcessor.send_message_to_sender |
| main_db/smtp_endpoints | SQL table | db/schema.rb:265, app/models/smtp_endpoint.rb:21 | entità | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.create, app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.update, app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.destroy | app/controllers/smtp_endpoints_controller.rb::SMTPEndpointsController.index, app/lib/message_dequeuer/incoming_message_processor.rb::IncomingMessageProcessor.send_message_to_sender |
| main_db/address_endpoints | SQL table | db/schema.rb:22, app/models/address_endpoint.rb:16 | entità | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.create, app/controllers/address_endpoints_controller.rb::AddressEndpointsController.update, app/controllers/address_endpoints_controller.rb::AddressEndpointsController.destroy | app/controllers/address_endpoints_controller.rb::AddressEndpointsController.index, app/lib/message_dequeuer/incoming_message_processor.rb::IncomingMessageProcessor.send_message_to_sender |
| main_db/queued_messages | SQL queue table | db/schema.rb:187, app/models/queued_message.rb:31 | entità | lib/postal/message_db/message.rb::Message.add_to_message_queue, app/lib/worker/jobs/process_queued_messages_job.rb::ProcessQueuedMessagesJob.lock_message_for_processing, app/models/queued_message.rb::QueuedMessage.batchable_messages, app/models/queued_message.rb::QueuedMessage.retry_now, app/controllers/messages_controller.rb::MessagesController.remove_from_queue, app/scheduled_tasks/tidy_queued_messages_task.rb::TidyQueuedMessagesTask.call | app/lib/worker/jobs/process_queued_messages_job.rb::ProcessQueuedMessagesJob.obtain_locked_messages, app/controllers/servers_controller.rb::ServersController.queue, script/queue_size.rb |
| main_db/webhooks | SQL table | db/schema.rb:367, app/models/webhook.rb:24 | entità | app/controllers/webhooks_controller.rb::WebhooksController.create, app/controllers/webhooks_controller.rb::WebhooksController.update, app/controllers/webhooks_controller.rb::WebhooksController.destroy, app/services/webhook_delivery_service.rb::WebhookDeliveryService.appreciate_http_result | app/controllers/webhooks_controller.rb::WebhooksController.index, app/models/webhook_request.rb::WebhookRequest.trigger |
| main_db/webhook_events | SQL table | db/schema.rb:344, app/models/webhook_event.rb:17 | entità | app/models/webhook.rb::Webhook.save_events, app/models/webhook.rb::Webhook.destroy_events_when_all_events_enabled | app/models/webhook_request.rb::WebhookRequest.trigger |
| main_db/webhook_requests | SQL queue table | db/schema.rb:351, app/models/webhook_request.rb:26 | entità | app/models/webhook_request.rb::WebhookRequest.trigger, app/lib/worker/jobs/process_webhook_requests_job.rb::ProcessWebhookRequestsJob.lock_request_for_processing, app/services/webhook_delivery_service.rb::WebhookDeliveryService.appreciate_http_result, app/services/webhook_delivery_service.rb::WebhookDeliveryService.update_webhook_request | app/lib/worker/jobs/process_webhook_requests_job.rb::ProcessWebhookRequestsJob.obtain_locked_requests |
| main_db/ip_pools | SQL table | db/schema.rb:146, app/models/ip_pool.rb:19 | entità | app/controllers/ip_pools_controller.rb::IPPoolsController.create, app/controllers/ip_pools_controller.rb::IPPoolsController.update, app/controllers/ip_pools_controller.rb::IPPoolsController.destroy | app/controllers/ip_pools_controller.rb::IPPoolsController.index, app/models/server.rb::Server.ip_pool_for_message |
| main_db/ip_addresses | SQL table | db/schema.rb:125, app/models/ip_address.rb:17 | entità | app/controllers/ip_addresses_controller.rb::IPAddressesController.create, app/controllers/ip_addresses_controller.rb::IPAddressesController.update, app/controllers/ip_addresses_controller.rb::IPAddressesController.destroy | app/lib/worker/jobs/process_queued_messages_job.rb::ProcessQueuedMessagesJob.find_ip_addresses, app/models/queued_message.rb::QueuedMessage.allocate_ip_address |
| main_db/ip_pool_rules | SQL table | db/schema.rb:135, app/models/ip_pool_rule.rb:18 | entità | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.create, app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.update, app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.destroy | app/controllers/ip_pool_rules_controller.rb::IPPoolRulesController.index, app/models/server.rb::Server.ip_pool_for_message |
| main_db/organization_ip_pools | SQL join table | db/schema.rb:155, app/models/organization_ip_pool.rb:14 | entità | app/controllers/organization_ip_pools_controller.rb::OrganizationIPPoolsController.assignments, app/models/organization.rb::Organization | app/controllers/organization_ip_pools_controller.rb::OrganizationIPPoolsController.index |
| main_db/statistics | SQL table | db/schema.rb:279, app/models/statistic.rb:13 | entità | lib/postal/message_db/message.rb::Message._create | app/models/statistic.rb::Statistic.global |
| main_db/worker_roles | SQL distributed lock table | db/schema.rb:381, app/models/worker_role.rb:16 | entità | app/models/worker_role.rb::WorkerRole.acquire, app/models/worker_role.rb::WorkerRole.release | app/lib/worker/process.rb::Process.run_tasks |
| main_db/scheduled_tasks | SQL schedule table | db/schema.rb:223, app/models/scheduled_task.rb:15 | entità | app/lib/worker/process.rb::Process.run_task | app/lib/worker/process.rb::Process.run_task |
| message_db/messages | per-server SQL table | lib/postal/message_db/migrations/02_create_messages.rb:9, lib/postal/message_db/message.rb:5 | entità | lib/postal/message_db/message.rb::Message.save, lib/postal/message_db/message.rb::Message.update, lib/postal/message_db/message.rb::Message.delete, lib/tracking_middleware.rb::TrackingMiddleware.dispatch_redirect_request, lib/postal/message_db/provisioner.rb::Provisioner.remove_messages | lib/postal/message_db/message.rb::Message.find_one, lib/postal/message_db/message.rb::Message.find, app/controllers/messages_controller.rb::MessagesController.get_messages, app/controllers/legacy_api/messages_controller.rb::MessagesController.find_message |
| message_db/raw-YYYY-MM-DD | per-server daily raw message SQL tables | lib/postal/message_db/database.rb:115, lib/postal/message_db/provisioner.rb:83 | entità | lib/postal/message_db/database.rb::Database.insert_raw_message, lib/postal/message_db/message.rb::Message.append_headers, lib/postal/message_db/message.rb::Message.parse_content, lib/postal/message_db/provisioner.rb::Provisioner.remove_raw_table | lib/postal/message_db/message.rb::Message.raw_headers, lib/postal/message_db/message.rb::Message.raw_body |
| message_db/raw_message_sizes | per-server SQL table | lib/postal/message_db/migrations/05_create_raw_message_sizes.rb:9 | entità | lib/postal/message_db/provisioner.rb::Provisioner.create_raw_table, lib/postal/message_db/message.rb::Message.save_raw_message, lib/postal/message_db/provisioner.rb::Provisioner.remove_raw_table | lib/postal/message_db/database.rb::Database.total_size |
| message_db/deliveries | per-server SQL table | lib/postal/message_db/migrations/03_create_deliveries.rb:9, lib/postal/message_db/delivery.rb:5 | entità | lib/postal/message_db/delivery.rb::Delivery.create, lib/postal/message_db/provisioner.rb::Provisioner.remove_messages | lib/postal/message_db/message.rb::Message.deliveries, app/controllers/legacy_api/messages_controller.rb::MessagesController.deliveries |
| message_db/spam_checks | per-server SQL table | lib/postal/message_db/migrations/10_create_spam_checks.rb:9 | entità | lib/postal/message_db/message.rb::Message.inspect_message, lib/postal/message_db/provisioner.rb::Provisioner.remove_messages | lib/postal/message_db/message.rb::Message.spam_checks, app/controllers/messages_controller.rb::MessagesController.spam_checks |
| message_db/links | per-server SQL table | lib/postal/message_db/migrations/09_create_links.rb:9 | entità | lib/postal/message_db/message.rb::Message.create_link | lib/tracking_middleware.rb::TrackingMiddleware.dispatch_redirect_request, lib/postal/message_db/message.rb::Message.clicks |
| message_db/clicks | per-server SQL table | lib/postal/message_db/migrations/06_create_clicks.rb:9 | entità | lib/tracking_middleware.rb::TrackingMiddleware.dispatch_redirect_request, lib/postal/message_db/provisioner.rb::Provisioner.remove_messages | lib/postal/message_db/message.rb::Message.clicks |
| message_db/loads | per-server SQL table | lib/postal/message_db/migrations/07_create_loads.rb:9 | entità | lib/postal/message_db/message.rb::Message.create_load, lib/postal/message_db/provisioner.rb::Provisioner.remove_messages | lib/postal/message_db/message.rb::Message.loads |
| message_db/suppressions | per-server SQL table | lib/postal/message_db/migrations/14_create_suppressions.rb:9, lib/postal/message_db/suppression_list.rb:5 | entità | lib/postal/message_db/suppression_list.rb::SuppressionList.add, lib/postal/message_db/suppression_list.rb::SuppressionList.remove, lib/postal/message_db/suppression_list.rb::SuppressionList.prune | lib/postal/message_db/suppression_list.rb::SuppressionList.get, lib/postal/message_db/suppression_list.rb::SuppressionList.all_with_pagination |
| message_db/webhook_requests | per-server SQL history table | lib/postal/message_db/migrations/15_create_webhook_requests.rb:9, lib/postal/message_db/webhooks.rb:5 | entità | lib/postal/message_db/webhooks.rb::Webhooks.record, app/scheduled_tasks/prune_webhook_requests_scheduled_task.rb::PruneWebhookRequestsScheduledTask.call | lib/postal/message_db/webhooks.rb::Webhooks.list, app/controllers/webhooks_controller.rb::WebhooksController.history, app/controllers/webhooks_controller.rb::WebhooksController.history_request |
| message_db/live_stats | per-server SQL table | lib/postal/message_db/migrations/04_create_live_stats.rb:9, lib/postal/message_db/live_stats.rb:5 | entità | lib/postal/message_db/live_stats.rb::LiveStats.increment | lib/postal/message_db/live_stats.rb::LiveStats.total |
| message_db/stats | per-server SQL rollup tables (stats_hourly, stats_daily, stats_monthly, stats_yearly) | lib/postal/message_db/migrations/08_create_stats.rb:10, lib/postal/message_db/statistics.rb:5 | entità | lib/postal/message_db/statistics.rb::Statistics.increment_all | app/controllers/servers_controller.rb::ServersController.show, app/models/server.rb::Server.bounce_rate |
| message_db/migrations | per-server SQL schema version table | lib/postal/message_db/migrations/01_create_migrations.rb:9 | entità | lib/postal/message_db/migration.rb | lib/postal/message_db/database.rb::Database.schema_version |
| cookies/_postal_session | Rails session cookie plus Authie session/browser cookies | config/initializers/session_store.rb:5 | entità | app/controllers/sessions_controller.rb::SessionsController.create, app/controllers/sessions_controller.rb::SessionsController.destroy, app/controllers/messages_controller.rb::MessagesController.create, app/controllers/messages_controller.rb::MessagesController.get_messages | app/controllers/application_controller.rb::ApplicationController.login_required, app/controllers/messages_controller.rb::MessagesController.get_messages |
| files/config_and_signing_key | YAML config file (POSTAL_CONFIG_FILE_PATH), .env/.env.test, RSA signing key (POSTAL_SIGNING_KEY_PATH), and VERSION/BRANCH files | lib/postal/config.rb:31, lib/postal/config.rb:40, lib/postal/config.rb:117 | filesystem | Dockerfile:51 | lib/postal/config.rb::Postal.initialize_config, lib/postal/config.rb::Postal.signer, lib/postal/config.rb::Postal.version |
| files/smtp_tls | SMTP STARTTLS certificate chain and private key | app/lib/smtp_server/server.rb:14, app/lib/smtp_server/server.rb:19 | filesystem | script/generate_tls_certificate.rb | app/lib/smtp_server/server.rb::Server.tls_certificates, app/lib/smtp_server/server.rb::Server.tls_private_key |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| lib/postal/config.rb:31, Dockerfile:55, spec/rails_helper.rb:3 | POSTAL_CONFIG_FILE_PATH | lib/postal/config.rb:49 |  |
| lib/postal/config_schema.rb:69, docker-compose.yml:10 | POSTAL_SIGNING_KEY_PATH | lib/postal/config.rb:117 |  |
| config/puma.rb:8, app/lib/smtp_server/server.rb:74 | PORT | config/puma.rb:8, app/lib/smtp_server/server.rb:74 |  |
| config/puma.rb:7, app/lib/smtp_server/server.rb:73 | BIND_ADDRESS | config/puma.rb:7, app/lib/smtp_server/server.rb:73 |  |
| app/util/health_server.rb:55 | HEALTH_SERVER_PORT | app/util/health_server.rb:55 |  |
| app/util/health_server.rb:56 | HEALTH_SERVER_BIND_ADDRESS | app/util/health_server.rb:56 |  |
| config/boot.rb:9 | RAILS_ENV | config/boot.rb:9 | overwritten at boot from Postal::Config.rails.environment (RAILS_ENVIRONMENT) |
| lib/postal/config_schema.rb:459, docker-compose.yml:16 | RAILS_ENVIRONMENT | config/boot.rb:9, config/puma.rb:10 |  |
| lib/postal/config_schema.rb:464 | RAILS_SECRET_KEY | config/initializers/secret_key.rb:3 |  |
| lib/postal/config_schema.rb:153, docker-compose.yml:11 | MAIN_DB_* | config/database.yml:4, script/queue_size.rb:8 |  |
| lib/postal/config_schema.rb:189, docker-compose.yml:13 | MESSAGE_DB_* | lib/postal/message_db/connection_pool.rb:66, lib/postal/message_db/database.rb:275 |  |
| lib/postal/config_schema.rb:114 | WEB_SERVER_* | config/puma.rb:5 |  |
| lib/postal/config_schema.rb:131 | WORKER_* | script/worker.rb:11, app/lib/worker/process.rb:48, app/lib/worker/jobs/process_queued_messages_job.rb:49 |  |
| lib/postal/config_schema.rb:270 | SMTP_SERVER_* | script/smtp_server.rb:10, app/lib/smtp_server/server.rb:73 |  |
| lib/postal/config_schema.rb:408 | SMTP_* | config/initializers/smtp.rb:5 |  |
| lib/postal/config_schema.rb:562 | OIDC_* | config/initializers/omniauth.rb:3, config/application.rb:16, config/routes.rb:98 |  |
| lib/postal/config_schema.rb:469, lib/postal/config_schema.rb:499, lib/postal/config_schema.rb:516 | RSPAMD_* / SPAMD_* / CLAMAV_* | lib/postal/message_inspector.rb:27 |  |
| lib/postal/config_schema.rb:220, lib/postal/config_schema.rb:254 | LOGGING_* / GELF_* | lib/postal/config.rb:85, config/initializers/sentry.rb:5 |  |
| lib/postal/config_schema.rb:545 | MIGRATION_WAITER_* | lib/migration_waiter.rb:10 |  |
| docker/wait-for.sh:49, docker-compose.yml:19 | WAIT_FOR_TARGETS / WAIT_FOR_TIMEOUT | docker/wait-for.sh:49 |  |
| docker-compose.yml:3, .github/workflows/ci.yml:57 | POSTAL_IMAGE | docker-compose.yml:3 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | shell | runner | scope | before | needs | in_daodan | note | also_in | interactive | from_docs | configured_in | env | port | port_in | surface | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | docker, compose, run, postal, sh, -c, bundle exec rspec | ci | dichiarato | .github/workflows/ci.yml:58 | docker compose run postal sh -c 'bundle exec rspec' | Runs the full RSpec test suite inside the CI Docker Compose stack against MariaDB. | yes | yes | rspec | integration | `[{"root": ".", "argv": ["docker", "compose", "pull"], "declared_in": ".github/workflows/ci.yml:55"}]` | `{"services": [{"name": "mariadb", "at": "docker-compose.yml:22"}], "env": [{"name": "POSTAL_IMAGE", "at": ".github/workflows/ci.yml:60"}], "tools": [{"name": "docker", "at": ".github/workflows/ci.yml:58"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | . |  | .github/workflows/ci.yml | . | bundle, exec, rspec | ci | dichiarato | .github/workflows/ci.yml:58 | bundle exec rspec | Executes all 58 RSpec model, library, sender, worker, SMTP, view, request, and Legacy API specs against MariaDB. |  |  | rspec | integration | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "env": [{"name": "MAIN_DB_HOST", "at": "docker-compose.yml:11"}, {"name": "MESSAGE_DB_HOST", "at": "docker-compose.yml:13"}, {"name": "RAILS_ENVIRONMENT", "at": "docker-compose.yml:16"}, {"name": "POSTAL_SIGNING_KEY_PATH", "at": "docker-compose.yml:10"}], "tools": [{"name": "ruby", "at": ".ruby-version:1"}, {"name": "bundler", "at": "Gemfile.lock:498"}]}` | not measured | spec/rails_helper.rb:23 runs ActiveRecord::Migration.maintain_test_schema! and FactoryBot.lint against the configured test MariaDB server. |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | bin/rspec | project | dichiarato | bin/rspec:27 | Gem.bin_path("rspec-core", "rspec") | Runs the RSpec test suite locally through the Bundler binstub. |  |  | rspec | integration | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "env": [{"name": "POSTAL_CONFIG_FILE_PATH", "at": "spec/rails_helper.rb:3"}, {"name": "MAIN_DB_HOST", "at": "lib/postal/config_schema.rb:154"}, {"name": "MESSAGE_DB_HOST", "at": "lib/postal/config_schema.rb:190"}], "files": [{"name": "config/postal/postal.test.yml", "at": "spec/rails_helper.rb:3"}], "tools": [{"name": "ruby", "at": ".ruby-version:1"}, {"name": "bundler", "at": "Gemfile.lock:498"}]}` | not measured | Requires a running MariaDB/MySQL server configured via config/postal/postal.test.yml, .env.test, or environment variables. |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | gem, install, bundler, -v, 2.7.2, --no-doc | project | dichiarato | Dockerfile:37 | gem install bundler -v 2.7.2 --no-doc | Installs the pinned Bundler 2.7.2 version in the container image. |  |  |  |  |  | `{"tools": [{"name": "ruby", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | bin/setup | . | gem, install, bundler, --conservative | project | dichiarato | bin/setup:20 | gem install bundler --conservative | Ensures Bundler is installed during local setup or update. |  |  |  |  |  | `{"tools": [{"name": "ruby", "at": ".ruby-version:1"}]}` | not measured |  | bin/update:20 |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bundle, install | project | dichiarato | Dockerfile:42 | RUN bundle install | Installs all Ruby gem dependencies from Gemfile and Gemfile.lock. |  |  |  |  |  | `{"files": [{"name": "Gemfile", "at": "Dockerfile:41"}, {"name": "Gemfile.lock", "at": "Dockerfile:41"}], "tools": [{"name": "ruby", "at": ".ruby-version:1"}, {"name": "bundler", "at": "Gemfile.lock:498"}]}` | not measured |  | bin/setup:21, bin/update:21, CONTRIBUTING.md:22 |  |  |  |  |  |  |  |  |
| prepares | . |  | bin/dev | . | gem, install, foreman | project | dichiarato | bin/dev:6 | gem install foreman | Installs Foreman when missing before launching Procfile.dev processes. |  |  |  |  |  | `{"tools": [{"name": "ruby", "at": ".ruby-version:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | setcap, cap_net_bind_service=+ep, /usr/local/bin/ruby | project | dichiarato | Dockerfile:24 | setcap 'cap_net_bind_service=+ep' /usr/local/bin/ruby | Grants the Ruby binary capability to bind privileged SMTP port 25 as the non-root postal user. |  |  |  |  |  | `{"tools": [{"name": "libcap2-bin", "at": "Dockerfile:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bin/postal, initialize | project | dichiarato | bin/postal:26 | initialize) | Creates the main MariaDB database and loads or migrates the Postal schema. |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "env": [{"name": "MAIN_DB_HOST", "at": "lib/postal/config_schema.rb:154"}, {"name": "MAIN_DB_USERNAME", "at": "lib/postal/config_schema.rb:164"}, {"name": "MAIN_DB_DATABASE", "at": "lib/postal/config_schema.rb:173"}], "commands": [{"name": "bundle install", "at": "Dockerfile:42"}]}` | not measured |  | CONTRIBUTING.md:51 |  |  |  |  |  |  |  |  |
| prepares | . |  | bin/postal | . | bundle, exec, rake, db:create, postal:update | project | dichiarato | bin/postal:28 | bundle exec rake db:create postal:update | Underlying rake command run by bin/postal initialize to create the database and load or migrate its schema. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "commands": [{"name": "bundle install", "at": "Dockerfile:42"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bin/postal, upgrade | project | dichiarato | bin/postal:31 | upgrade) | Upgrades the main database schema and migrates all per-server MessageDB databases. |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "commands": [{"name": "bundle install", "at": "Dockerfile:42"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bin/postal, update | project | dichiarato | bin/postal:35 | update) | Upgrades the main database schema and migrates all per-server MessageDB databases via the documented bin/postal update subcommand. |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "commands": [{"name": "bundle install", "at": "Dockerfile:42"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | bin/postal | . | bundle, exec, rake, postal:update | project | dichiarato | bin/postal:32 | bundle exec rake postal:update | Runs db:schema:load when schema_migrations is empty or db:migrate (plus postal:migrate_message_databases) otherwise. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "commands": [{"name": "bundle install", "at": "Dockerfile:42"}]}` | not measured |  | bin/postal:36 |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bundle, exec, rake, postal:migrate_message_databases | project | dichiarato | lib/tasks/postal.rake:5 | task migrate_message_databases: :environment | Applies pending MessageDB migrations to every mail server database. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "lib/postal/message_db/connection_pool.rb:65"}], "env": [{"name": "MESSAGE_DB_HOST", "at": "lib/postal/config_schema.rb:190"}, {"name": "MESSAGE_DB_USERNAME", "at": "lib/postal/config_schema.rb:200"}]}` | not measured | Automatically invoked after db:migrate via Rake::Task["db:migrate"].enhance at lib/tasks/postal.rake:43. |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bin/setup | project | dichiarato | bin/setup:1 | #!/usr/bin/env ruby | Rails setup script installing Bundler/gems, running bin/rails db:setup, clearing logs/tmp, and restarting. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "tools": [{"name": "ruby", "at": ".ruby-version:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | bin/setup | . | bin/rails, db:setup | project | dichiarato | bin/setup:29 | bin/rails db:setup | Creates the database, loads db/schema.rb, and runs db/seeds.rb. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "commands": [{"name": "bundle install", "at": "bin/setup:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bin/update | project | dichiarato | bin/update:1 | #!/usr/bin/env ruby | Rails update script installing Bundler/gems, running bin/rails db:migrate, clearing logs/tmp, and restarting. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "tools": [{"name": "ruby", "at": ".ruby-version:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | bin/update | . | bin/rails, db:migrate | project | dichiarato | bin/update:24 | bin/rails db:migrate | Applies pending ActiveRecord migrations and enhanced MessageDB migrations. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "commands": [{"name": "bundle install", "at": "bin/update:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bin/postal, make-user | project | dichiarato | bin/postal:47 | make-user) | Interactively creates an initial verified global administrator account for the web UI. |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "commands": [{"name": "bin/postal initialize", "at": "bin/postal:26"}]}` | not measured |  | CONTRIBUTING.md:52 | yes |  |  |  |  |  |  |  |
| prepares | . |  | bin/postal | . | bundle, exec, ruby, script/make_user.rb | project | dichiarato | bin/postal:48 | bundle exec ruby script/make_user.rb | Underlying interactive HighLine script run by bin/postal make-user. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | . |  |  | . | openssl, genrsa, -out, config/postal/signing.key, 2048 | project | dichiarato | CONTRIBUTING.md:32 | openssl genrsa -out config/postal/signing.key 2048 | Generates the 2048-bit RSA private signing key required for webhook signatures, JWKS, and return-path DKIM. |  |  |  |  |  | `{"tools": [{"name": "openssl", "at": "CONTRIBUTING.md:32"}]}` | not measured |  |  |  | yes | lib/postal/config_schema.rb:71 |  |  |  |  |  |
| prepares |  |  |  | . | docker, compose, pull | ci | dichiarato | .github/workflows/ci.yml:55 | docker compose pull | Pulls the CI-built Postal image and MariaDB image defined in docker-compose.yml before running RSpec. | yes |  |  |  |  | `{"env": [{"name": "POSTAL_IMAGE", "at": ".github/workflows/ci.yml:57"}], "tools": [{"name": "docker", "at": ".github/workflows/ci.yml:55"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | bundle, exec, rake, assets:precompile | project | dichiarato | Dockerfile:67 | RAILS_GROUPS=assets bundle exec rake assets:precompile | Compiles CoffeeScript, SCSS, jQuery, Turbolinks, and static image/font assets with Sprockets and Uglifier. |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}]` | `{"env": [{"name": "RAILS_GROUPS", "at": "Dockerfile:67"}], "commands": [{"name": "bundle install", "at": "Dockerfile:42"}], "tools": [{"name": "nodejs", "at": "Dockerfile:20"}]}` | not measured |  |  |  |  |  | `{"RAILS_GROUPS": "assets"}` |  |  |  |  |
| builds | . |  |  | . | docker, build, . | convention | dichiarato | Dockerfile:65 | FROM base AS full | Builds the full production container image including precompiled Sprockets assets (built in CI via docker/build-push-action target: full). |  |  |  |  |  | `{"tools": [{"name": "docker", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | docker, build, --target, ci, . | convention | dichiarato | Dockerfile:62 | FROM base AS ci | Builds the lightweight CI container target skipping asset precompilation (built in CI via docker/build-push-action target: ci). |  |  |  |  |  | `{"tools": [{"name": "docker", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | . | Web application |  | . | bin/postal, web-server | project | dichiarato | bin/postal:14 | web-server) | Starts the Puma Rails web UI, Legacy HTTP API, tracking middleware, and JWKS endpoint via bin/postal. |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "env": [{"name": "MAIN_DB_HOST", "at": "lib/postal/config_schema.rb:154"}, {"name": "MESSAGE_DB_HOST", "at": "lib/postal/config_schema.rb:190"}, {"name": "POSTAL_WEB_HOSTNAME", "at": "lib/postal/config_schema.rb:14"}, {"name": "PORT", "at": "config/puma.rb:8"}, {"name": "BIND_ADDRESS", "at": "config/puma.rb:7"}], "commands": [{"name": "bundle install", "at": "Dockerfile:42"}, {"name": "bin/postal initialize", "at": "bin/postal:26"}]}` | not measured |  |  |  |  |  |  | 5000 | lib/postal/config_schema.rb:117 | web |  |
| starts | . | Web application | bin/postal | . | bundle, exec, puma, -C, config/puma.rb | project | dichiarato | bin/postal:15 | bundle exec puma -C config/puma.rb | Underlying Puma server command starting the web application on default 127.0.0.1:5000. |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "env": [{"name": "PORT", "at": "config/puma.rb:8"}, {"name": "BIND_ADDRESS", "at": "config/puma.rb:7"}], "files": [{"name": "config/puma.rb", "at": "bin/postal:15"}]}` | not measured |  |  |  |  |  |  | 5000 | lib/postal/config_schema.rb:117 | web |  |
| starts | . | Web application |  | . | unset, PORT;, bundle, exec, puma, -C, config/puma.rb | project | dichiarato | Procfile.dev:1 | web: unset PORT; bundle exec puma -C config/puma.rb | Procfile.dev web process clearing Foreman PORT so Puma listens on web_server.default_port (5000). |  | yes |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "files": [{"name": "config/puma.rb", "at": "Procfile.dev:1"}]}` | not measured |  |  |  |  |  |  | 5000 | lib/postal/config_schema.rb:117 | web |  |
| starts | . |  |  | . | bin/postal, smtp-server | project | dichiarato | bin/postal:18 | smtp-server) | Starts the NIO4R SMTP server daemon (default port 25) and its embedded WEBrick health/metrics server (default port 9091). |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "env": [{"name": "PORT", "at": "app/lib/smtp_server/server.rb:74"}, {"name": "BIND_ADDRESS", "at": "app/lib/smtp_server/server.rb:73"}, {"name": "HEALTH_SERVER_PORT", "at": "app/util/health_server.rb:55"}, {"name": "SMTP_SERVER_DEFAULT_PORT", "at": "lib/postal/config_schema.rb:271"}]}` | not measured | Binding port 25 on Linux requires cap_net_bind_service (Dockerfile:24) or overriding PORT/SMTP_SERVER_DEFAULT_PORT. |  |  |  |  |  | 25 | lib/postal/config_schema.rb:273 |  | `[{"service": "smtp-server", "port": 25, "port_in": "lib/postal/config_schema.rb:273"}, {"service": "smtp-health-server", "port": 9091, "port_in": "lib/postal/config_schema.rb:283"}]` |
| starts | . |  | bin/postal | . | bundle, exec, ruby, script/smtp_server.rb | project | dichiarato | bin/postal:19 | bundle exec ruby script/smtp_server.rb | Underlying Ruby command launched by bin/postal smtp-server. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}]}` | not measured |  |  |  |  |  |  | 25 | lib/postal/config_schema.rb:273 |  | `[{"service": "smtp-server", "port": 25, "port_in": "lib/postal/config_schema.rb:273"}, {"service": "smtp-health-server", "port": 9091, "port_in": "lib/postal/config_schema.rb:283"}]` |
| starts | . |  |  | . | unset, PORT;, bundle, exec, ruby, script/smtp_server.rb | project | dichiarato | Procfile.dev:3 | smtp: unset PORT; bundle exec ruby script/smtp_server.rb | Procfile.dev SMTP server process clearing Foreman PORT so it binds smtp_server.default_port (25). |  | yes |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}]}` | not measured |  |  |  |  |  |  | 25 | lib/postal/config_schema.rb:273 |  | `[{"service": "smtp-server", "port": 25, "port_in": "lib/postal/config_schema.rb:273"}, {"service": "smtp-health-server", "port": 9091, "port_in": "lib/postal/config_schema.rb:283"}]` |
| starts | . |  |  | . | bin/postal, worker | project | dichiarato | bin/postal:22 | worker) | Starts the multi-threaded background worker processing queued messages, webhooks, and all nine DB-locked scheduled tasks, plus its health/metrics server on port 9090. |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "env": [{"name": "WORKER_THREADS", "at": "lib/postal/config_schema.rb:142"}, {"name": "HEALTH_SERVER_PORT", "at": "app/util/health_server.rb:55"}, {"name": "POSTAL_SIGNING_KEY_PATH", "at": "lib/postal/config_schema.rb:69"}]}` | not measured | Postal runs all scheduled maintenance tasks inside Worker::Process (app/lib/worker/process.rb:35); there is no separate cron daemon. |  |  |  |  |  | 9090 | lib/postal/config_schema.rb:134 |  | `[{"service": "worker-health-server", "port": 9090, "port_in": "lib/postal/config_schema.rb:134"}]` |
| starts | . |  | bin/postal | . | bundle, exec, ruby, script/worker.rb | project | dichiarato | bin/postal:23 | bundle exec ruby script/worker.rb | Underlying Ruby command launched by bin/postal worker and Procfile.dev worker. |  |  |  |  |  | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}]}` | not measured |  | Procfile.dev:2 |  |  |  |  | 9090 | lib/postal/config_schema.rb:134 |  | `[{"service": "worker-health-server", "port": 9090, "port_in": "lib/postal/config_schema.rb:134"}]` |
| starts |  | Web application |  | . | bin/dev | project | dichiarato | bin/dev:1 | #!/usr/bin/env bash | Starts the web server, background worker (with scheduled tasks), and SMTP server together via Foreman. | yes |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["openssl", "genrsa", "-out", "config/postal/signing.key", "2048"], "declared_in": "CONTRIBUTING.md:32"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}, {"root": ".", "argv": ["bin/postal", "make-user"], "declared_in": "bin/postal:47"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "files": [{"name": "Procfile.dev", "at": "bin/dev:9"}], "tools": [{"name": "ruby", "at": ".ruby-version:1"}, {"name": "foreman", "at": "bin/dev:9"}]}` | not measured |  | CONTRIBUTING.md:43 |  |  |  |  | 5000 | lib/postal/config_schema.rb:117 | web | `[{"service": "web", "port": 5000, "port_in": "lib/postal/config_schema.rb:117"}, {"service": "smtp", "port": 25, "port_in": "lib/postal/config_schema.rb:273"}, {"service": "worker-health", "port": 9090, "port_in": "lib/postal/config_schema.rb:134"}, {"service": "smtp-health", "port": 9091, "port_in": "lib/postal/config_schema.rb:283"}]` |
| starts |  | Web application | bin/dev | . | foreman, start, -f, Procfile.dev | project | dichiarato | bin/dev:9 | foreman start -f Procfile.dev | Foreman command inside bin/dev launching web, worker, and smtp processes from Procfile.dev. | yes |  |  |  | `[{"root": ".", "argv": ["gem", "install", "foreman"], "declared_in": "bin/dev:6"}, {"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "files": [{"name": "Procfile.dev", "at": "bin/dev:9"}], "tools": [{"name": "foreman", "at": "bin/dev:9"}]}` | not measured |  |  |  |  |  |  | 5000 | lib/postal/config_schema.rb:117 | web | `[{"service": "web", "port": 5000, "port_in": "lib/postal/config_schema.rb:117"}, {"service": "smtp", "port": 25, "port_in": "lib/postal/config_schema.rb:273"}, {"service": "worker-health", "port": 9090, "port_in": "lib/postal/config_schema.rb:134"}, {"service": "smtp-health", "port": 9091, "port_in": "lib/postal/config_schema.rb:283"}]` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | needs | in_daodan | surface | before | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | . |  | . | bundle, exec, ruby, script/generate_tls_certificate.rb | proposal | proposto | Generates a self-signed TLS private key and certificate for local SMTP STARTTLS testing. | script/generate_tls_certificate.rb generates a local SMTP TLS key and self-signed certificate at smtp_server.tls_private_key_path and tls_certificate_path, but no wrapper script invokes it. | script/generate_tls_certificate.rb:6, lib/postal/config_schema.rb:296, lib/postal/config_schema.rb:302 | `{"env": [{"name": "SMTP_SERVER_TLS_CERTIFICATE_PATH", "at": "lib/postal/config_schema.rb:296"}, {"name": "SMTP_SERVER_TLS_PRIVATE_KEY_PATH", "at": "lib/postal/config_schema.rb:302"}], "commands": [{"name": "bundle install", "at": "Dockerfile:42"}]}` | not measured |  |  |  |
| debug | . | Web application | . | rdbg, --open, --port, 12345, -c, --, bundle, exec, puma, -C, config/puma.rb | proposal | proposto | Starts the Puma web server under Ruby's rdbg remote debugger on port 12345. | No debugger command is declared in the repository; rdbg (bundled with Ruby 3.4) is Ruby's standard attach convention wrapping the Puma web server start. | bin/postal:15, config/puma.rb:9, .ruby-version:1 | `{"services": [{"name": "mariadb", "at": "config/database.yml:2"}], "tools": [{"name": "ruby", "at": ".ruby-version:1"}]}` | not measured | web | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "Dockerfile:42"}, {"root": ".", "argv": ["bin/postal", "initialize"], "declared_in": "bin/postal:26"}]` | The debug gem is bundled with Ruby 3.4 but not declared in Gemfile; ensure it is available in the environment when attaching. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| POSTAL_CONFIG_FILE_PATH | Path to the Postal YAML configuration file (defaults to config/postal/postal.yml, or config/postal/postal.test.yml in specs). | no | . | starts, prepares, tests, debug | lib/postal/config.rb:31, spec/rails_helper.rb:3 | no | lib/postal/config.rb:31 | `[{"where": "dockerfile", "at": "Dockerfile:55", "how": "literal"}]` |  |
| SILENCE_POSTAL_CONFIG_MESSAGES | Suppresses startup warnings about configuration file location and legacy format when set to true. | no | . | starts, prepares, tests | lib/postal/config.rb:43 | no | lib/postal/config.rb:43 |  |  |
| PORT | Overrides the listening TCP port for Puma web server (default 5000) or SMTP server (default 25); explicitly unset by Procfile.dev. | no | . | starts, debug | config/puma.rb:8, app/lib/smtp_server/server.rb:74 | no | lib/postal/config_schema.rb:117 |  |  |
| BIND_ADDRESS | Overrides the bind IP address for Puma web server (default 127.0.0.1) or SMTP server (default ::). | no | . | starts, debug | config/puma.rb:7, app/lib/smtp_server/server.rb:73 | no | lib/postal/config_schema.rb:122 |  |  |
| HEALTH_SERVER_PORT | Overrides the WEBrick health/metrics HTTP server port (defaults to 9090 for worker and 9091 for SMTP server). | no | . | starts | app/util/health_server.rb:55 | no | lib/postal/config_schema.rb:134 |  |  |
| HEALTH_SERVER_BIND_ADDRESS | Overrides the bind IP address of the embedded WEBrick health/metrics server (default 127.0.0.1). | no | . | starts | app/util/health_server.rb:56 | no | lib/postal/config_schema.rb:139 |  |  |
| RAILS_ENV | Rails environment name, overwritten at boot by config/boot.rb from Postal::Config.rails.environment (RAILS_ENVIRONMENT). | no | . | starts, prepares, tests, builds, debug | config/boot.rb:9 | no | config/boot.rb:9 |  |  |
| RAILS_GROUPS | Bundler/Rails gem groups loaded during rake assets:precompile (set to assets in Dockerfile full target). | no | . | builds | Dockerfile:67 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:67", "how": "literal"}]` |  |
| ANNOTATERB_SKIP_ON_DB_TASKS | When set to any value in development, skips loading AnnotateRb rake tasks. | no | . | prepares | lib/tasks/annotate_rb.rake:6 | no |  |  | skip automatic AnnotateRb model annotations on db tasks in development |
| BUNDLE_GEMFILE | Path to the Bundler Gemfile (defaults to Gemfile at the repository root). | no | . | starts, prepares, tests, builds | config/boot.rb:3, bin/rspec:11, bin/bundle:41 | no | config/boot.rb:3 |  |  |
| BUNDLER_VERSION | Overrides the Bundler version selected by bin/bundle (defaults to BUNDLED WITH 2.7.2 in Gemfile.lock). | no | . | prepares, tests | bin/bundle:21 | no | Gemfile.lock:498 |  |  |
| DEBUG | Enables set -x tracing in docker/wait-for.sh when non-empty. | no |  | starts, tests | docker/wait-for.sh:2 | no |  |  | shell trace output in container entrypoint |
| WAIT_FOR_TARGETS | Newline- or whitespace-separated host:port or HTTP URLs that docker/wait-for.sh polls before exec. | no |  | starts, tests | docker/wait-for.sh:49 | no |  | `[{"where": "compose", "at": "docker-compose.yml:19", "how": "literal"}]` | container entrypoint TCP/HTTP readiness waiting |
| WAIT_FOR_TIMEOUT | Seconds to wait per target in docker/wait-for.sh before failing (default 30, compose sets 90). | no |  | starts, tests | docker/wait-for.sh:53 | no | docker/wait-for.sh:25 | `[{"where": "compose", "at": "docker-compose.yml:18", "how": "literal"}]` |  |
| POSTAL_IMAGE | Container image reference run by docker-compose.yml for the postal service in CI tests. | no |  | tests | docker-compose.yml:3 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:57", "how": "variable"}, {"where": "ci", "at": ".github/workflows/ci.yml:60", "how": "variable"}]` |  |
| RAILS_LOG_ENABLED | Environment variable set in docker-compose.yml (note: ConfigSchema reads LOGGING_RAILS_LOG_ENABLED). | no |  | tests | docker-compose.yml:17 | no |  | `[{"where": "compose", "at": "docker-compose.yml:17", "how": "literal"}]` |  |
| MARIADB_DATABASE | Initial database name created by the MariaDB container in docker-compose.yml. | no |  | tests | docker-compose.yml:26 | no |  | `[{"where": "compose", "at": "docker-compose.yml:26", "how": "literal"}]` |  |
| MARIADB_ALLOW_EMPTY_PASSWORD | Allows passwordless MariaDB startup for the CI test container. | no |  | tests | docker-compose.yml:27 | no |  | `[{"where": "compose", "at": "docker-compose.yml:27", "how": "literal"}]` |  |
| MARIADB_ALLOW_EMPTY_ROOT_PASSWORD | Allows passwordless MariaDB root login for the CI test container. | no |  | tests | docker-compose.yml:28 | no |  | `[{"where": "compose", "at": "docker-compose.yml:28", "how": "literal"}]` |  |
| VERSION | Docker build argument written into the VERSION file inside the container image. | no | . | builds, release | Dockerfile:49 | no | lib/postal/config.rb:176 | `[{"where": "ci", "at": ".github/workflows/ci.yml:108", "how": "variable"}, {"where": "ci", "at": ".github/workflows/ci.yml:135", "how": "variable"}]` |  |
| BRANCH | Docker build argument written into the BRANCH file inside branch release images. | no | . | builds, release | Dockerfile:50 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:109", "how": "variable"}]` |  |
| POSTAL_WEB_HOSTNAME | Hostname that the Postal web interface runs on (also added to Rails config.hosts). | no | . | starts, tests | lib/postal/config_schema.rb:14 | no | lib/postal/config_schema.rb:16 | `[{"where": "template", "at": "config/examples/development.yml:8", "how": "literal"}]` |  |
| POSTAL_WEB_PROTOCOL | HTTP protocol (http or https) used for Postal web interface URLs and OIDC redirect URI. | no | . | starts, tests | lib/postal/config_schema.rb:19 | no | lib/postal/config_schema.rb:21 | `[{"where": "template", "at": "config/examples/development.yml:9", "how": "literal"}]` |  |
| POSTAL_SMTP_HOSTNAME | Hostname advertised by the Postal SMTP server in 220/HELO greetings and Received headers. | no | . | starts, tests | lib/postal/config_schema.rb:24 | no | lib/postal/config_schema.rb:26 | `[{"where": "template", "at": "config/examples/development.yml:10", "how": "literal"}]` |  |
| POSTAL_USE_IP_POOLS | Enables IP pools UI and per-message outbound IP allocation. | no | . | starts, tests | lib/postal/config_schema.rb:29 | no | lib/postal/config_schema.rb:31 |  | outbound IP pool selection |
| POSTAL_DEFAULT_MAXIMUM_DELIVERY_ATTEMPTS | Maximum number of delivery attempts before hard-failing a queued message. | no | . | starts, tests | lib/postal/config_schema.rb:34 | no | lib/postal/config_schema.rb:36 |  |  |
| POSTAL_DEFAULT_MAXIMUM_HOLD_EXPIRY_DAYS | Days to hold a message before ExpireHeldMessagesScheduledTask cancels the hold. | no | . | starts, tests | lib/postal/config_schema.rb:39 | no | lib/postal/config_schema.rb:41 |  |  |
| POSTAL_DEFAULT_SUPPRESSION_LIST_AUTOMATIC_REMOVAL_DAYS | Days an address stays on a server suppression list before automatic pruning. | no | . | starts, tests | lib/postal/config_schema.rb:44 | no | lib/postal/config_schema.rb:46 |  |  |
| POSTAL_DEFAULT_SPAM_THRESHOLD | Default score threshold at which a message is marked as spam. | no | . | starts, tests | lib/postal/config_schema.rb:49 | no | lib/postal/config_schema.rb:51 |  |  |
| POSTAL_DEFAULT_SPAM_FAILURE_THRESHOLD | Default score threshold at which a message hard-fails as spam. | no | . | starts, tests | lib/postal/config_schema.rb:54 | no | lib/postal/config_schema.rb:56 |  |  |
| POSTAL_USE_LOCAL_NS_FOR_DOMAIN_VERIFICATION | Uses local nameservers instead of authoritative domain nameservers for domain DNS checks. | no | . | starts, tests | lib/postal/config_schema.rb:59 | no | lib/postal/config_schema.rb:61 |  |  |
| POSTAL_USE_RESENT_SENDER_HEADER | Prepends a Resent-Sender header to outgoing emails. | no | . | starts, tests | lib/postal/config_schema.rb:64 | no | lib/postal/config_schema.rb:66 |  |  |
| POSTAL_SIGNING_KEY_PATH | Filesystem path to the RSA private key used to sign webhooks, HTTP endpoint payloads, and JWKS. | no | . | starts, prepares, tests | lib/postal/config_schema.rb:69 | no | lib/postal/config_schema.rb:71 | `[{"where": "compose", "at": "docker-compose.yml:10", "how": "literal"}]` |  |
| POSTAL_SMTP_RELAYS | List of smtp://host:port relay URIs used instead of direct MX delivery. | no | . | starts | lib/postal/config_schema.rb:75 | no |  |  | outbound SMTP relay routing |
| POSTAL_TRUSTED_PROXIES | Additional proxy IP/CIDR addresses trusted by Rack::Request.ip_filter. | no | . | starts | lib/postal/config_schema.rb:89 | no |  |  | trusted reverse-proxy IP forwarding |
| POSTAL_ALLOWED_REQUEST_DESTINATIONS | Hostnames or IP/CIDR ranges allowlisted past AddressGuard private-IP SSRF blocking. | no | . | starts, tests | lib/postal/config_schema.rb:95 | no |  |  | SSRF allowlist for private webhook/HTTP endpoint destinations |
| POSTAL_QUEUED_MESSAGE_LOCK_STALE_DAYS | Days after which a locked queued_message is treated as stale and deleted by TidyQueuedMessagesTask. | no | . | starts, tests | lib/postal/config_schema.rb:103 | no | lib/postal/config_schema.rb:105 |  |  |
| POSTAL_BATCH_QUEUED_MESSAGES | Enables batch dequeuing of queued messages sharing the same batch_key. | no | . | starts, tests | lib/postal/config_schema.rb:108 | no | lib/postal/config_schema.rb:110 |  |  |
| WEB_SERVER_DEFAULT_PORT | Default Puma web server port (5000) when PORT is unset. | no | . | starts, debug | lib/postal/config_schema.rb:115 | no | lib/postal/config_schema.rb:117 |  |  |
| WEB_SERVER_DEFAULT_BIND_ADDRESS | Default Puma web server bind address (127.0.0.1) when BIND_ADDRESS is unset. | no | . | starts, debug | lib/postal/config_schema.rb:120 | no | lib/postal/config_schema.rb:122 |  |  |
| WEB_SERVER_MAX_THREADS | Maximum Puma thread count (default 5). | no | . | starts, debug | lib/postal/config_schema.rb:125 | no | lib/postal/config_schema.rb:127 |  |  |
| WORKER_DEFAULT_HEALTH_SERVER_PORT | Default port (9090) for the worker embedded WEBrick health and Prometheus metrics server. | no | . | starts | lib/postal/config_schema.rb:132 | no | lib/postal/config_schema.rb:134 |  |  |
| WORKER_DEFAULT_HEALTH_SERVER_BIND_ADDRESS | Default bind address (127.0.0.1) for the worker health server. | no | . | starts | lib/postal/config_schema.rb:137 | no | lib/postal/config_schema.rb:139 |  |  |
| WORKER_THREADS | Number of concurrent job threads per worker process (default 2). | no | . | starts | lib/postal/config_schema.rb:142 | no | lib/postal/config_schema.rb:144 |  |  |
| WORKER_MINIMUM_PRIORITY | Lowest server priority that this worker process will dequeue messages for (default 0). | no | . | starts | lib/postal/config_schema.rb:147 | no | lib/postal/config_schema.rb:149 |  |  |
| MAIN_DB_HOST | Hostname for the main MariaDB/MySQL database server. | no | . | starts, prepares, tests | lib/postal/config_schema.rb:154 | no | lib/postal/config_schema.rb:156 | `[{"where": "compose", "at": "docker-compose.yml:11", "how": "literal"}, {"where": "template", "at": "config/examples/development.yml:13", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:8", "how": "literal"}]` |  |
| MAIN_DB_PORT | TCP port for the main MariaDB/MySQL database server (default 3306). | no | . | starts, prepares, tests | lib/postal/config_schema.rb:159 | no | lib/postal/config_schema.rb:161 |  |  |
| MAIN_DB_USERNAME | Username for the main MariaDB/MySQL database server. | no | . | starts, prepares, tests | lib/postal/config_schema.rb:164 | no | lib/postal/config_schema.rb:166 | `[{"where": "compose", "at": "docker-compose.yml:12", "how": "literal"}, {"where": "template", "at": "config/examples/development.yml:14", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:9", "how": "literal"}]` |  |
| MAIN_DB_PASSWORD | Password for the main MariaDB/MySQL database server. | yes | . | starts, prepares, tests | lib/postal/config_schema.rb:169 | no |  | `[{"where": "template", "at": "config/examples/development.yml:15", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:10", "how": "literal"}]` | password-authenticated main MariaDB connection |
| MAIN_DB_DATABASE | Database name for the main Postal schema (default postal). | no | . | starts, prepares, tests | lib/postal/config_schema.rb:173 | no | lib/postal/config_schema.rb:175 | `[{"where": "template", "at": "config/examples/development.yml:16", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:11", "how": "literal"}]` |  |
| MAIN_DB_POOL_SIZE | ActiveRecord connection pool size for the main database (default 5). | no | . | starts, prepares, tests | lib/postal/config_schema.rb:178 | no | lib/postal/config_schema.rb:180 |  |  |
| MAIN_DB_ENCODING | Character encoding for the main MariaDB connection (default utf8mb4). | no | . | starts, prepares, tests | lib/postal/config_schema.rb:183 | no | lib/postal/config_schema.rb:185 |  |  |
| MESSAGE_DB_HOST | Hostname for the MariaDB/MySQL server storing per-server MessageDB schemas. | no | . | starts, prepares, tests | lib/postal/config_schema.rb:190 | no | lib/postal/config_schema.rb:192 | `[{"where": "compose", "at": "docker-compose.yml:13", "how": "literal"}, {"where": "template", "at": "config/examples/development.yml:19", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:14", "how": "literal"}]` |  |
| MESSAGE_DB_PORT | TCP port for the MessageDB MariaDB server (default 3306). | no | . | starts, prepares, tests | lib/postal/config_schema.rb:195 | no | lib/postal/config_schema.rb:197 |  |  |
| MESSAGE_DB_USERNAME | Username with CREATE/DROP DATABASE privileges for per-server MessageDB schemas. | no | . | starts, prepares, tests | lib/postal/config_schema.rb:200 | no | lib/postal/config_schema.rb:202 | `[{"where": "compose", "at": "docker-compose.yml:14", "how": "literal"}, {"where": "template", "at": "config/examples/development.yml:20", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:15", "how": "literal"}]` |  |
| MESSAGE_DB_PASSWORD | Password for the MessageDB MariaDB server. | yes | . | starts, prepares, tests | lib/postal/config_schema.rb:205 | no |  | `[{"where": "template", "at": "config/examples/development.yml:21", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:16", "how": "literal"}]` | password-authenticated MessageDB MariaDB connection |
| MESSAGE_DB_ENCODING | Character encoding for MessageDB connections (default utf8mb4). | no | . | starts, prepares, tests | lib/postal/config_schema.rb:209 | no | lib/postal/config_schema.rb:211 |  |  |
| MESSAGE_DB_DATABASE_NAME_PREFIX | Prefix prepended to per-server database names (<prefix>-server-<id>). | no | . | starts, prepares, tests | lib/postal/config_schema.rb:214 | no | lib/postal/config_schema.rb:216 |  |  |
| LOGGING_RAILS_LOG_ENABLED | Enables the default Rails logger instead of redirecting it to /dev/null. | no | . | starts, tests | lib/postal/config_schema.rb:221 | no | lib/postal/config_schema.rb:223 | `[{"where": "template", "at": "config/examples/development.yml:25", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:21", "how": "literal"}]` |  |
| LOGGING_SENTRY_DSN | Sentry DSN used by config/initializers/sentry.rb to report exceptions. | yes | . | starts | lib/postal/config_schema.rb:226 | no |  |  | Sentry exception reporting |
| LOGGING_ENABLED | Enables Postal Klogger output to stdout. | no | . | starts, tests | lib/postal/config_schema.rb:230 | no | lib/postal/config_schema.rb:232 | `[{"where": "compose", "at": "docker-compose.yml:15", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:20", "how": "literal"}]` |  |
| LOGGING_LEVEL | Minimum log level for Postal.logger (debug, info, warn, error, fatal). | no | . | starts, tests | lib/postal/config_schema.rb:235 | no | lib/postal/config_schema.rb:237 |  |  |
| LOGGING_HIGHLIGHTING_ENABLED | Enables ANSI syntax highlighting on Klogger stdout lines. | no | . | starts | lib/postal/config_schema.rb:248 | no | lib/postal/config_schema.rb:250 | `[{"where": "template", "at": "config/examples/development.yml:26", "how": "literal"}]` |  |
| GELF_HOST | Graylog/GELF host to send structured logs to. | no | . | starts | lib/postal/config_schema.rb:255 | no |  |  | Graylog GELF log forwarding |
| GELF_PORT | Graylog/GELF UDP port (default 12201). | no | . | starts | lib/postal/config_schema.rb:259 | no | lib/postal/config_schema.rb:261 |  | Graylog GELF log forwarding |
| GELF_FACILITY | Facility label attached to GELF log payloads (default postal). | no | . | starts | lib/postal/config_schema.rb:264 | no | lib/postal/config_schema.rb:266 |  | Graylog GELF log forwarding |
| SMTP_SERVER_DEFAULT_PORT | Default TCP port (25) for the SMTP server when PORT is unset. | no | . | starts | lib/postal/config_schema.rb:271 | no | lib/postal/config_schema.rb:273 |  |  |
| SMTP_SERVER_DEFAULT_BIND_ADDRESS | Default bind address (::) for the SMTP server when BIND_ADDRESS is unset. | no | . | starts | lib/postal/config_schema.rb:276 | no | lib/postal/config_schema.rb:278 |  |  |
| SMTP_SERVER_DEFAULT_HEALTH_SERVER_PORT | Default port (9091) for the SMTP server health and Prometheus metrics endpoint. | no | . | starts | lib/postal/config_schema.rb:281 | no | lib/postal/config_schema.rb:283 |  |  |
| SMTP_SERVER_DEFAULT_HEALTH_SERVER_BIND_ADDRESS | Default bind address (127.0.0.1) for the SMTP server health endpoint. | no | . | starts | lib/postal/config_schema.rb:286 | no | lib/postal/config_schema.rb:288 |  |  |
| SMTP_SERVER_TLS_ENABLED | Enables STARTTLS advertisement and TLS upgrades on the SMTP server. | no | . | starts | lib/postal/config_schema.rb:291 | no | lib/postal/config_schema.rb:293 |  | SMTP server STARTTLS |
| SMTP_SERVER_TLS_CERTIFICATE_PATH | Path to the PEM certificate chain used by the SMTP server for STARTTLS. | no | . | starts, prepares | lib/postal/config_schema.rb:296 | no | lib/postal/config_schema.rb:298 |  | SMTP server STARTTLS |
| SMTP_SERVER_TLS_PRIVATE_KEY_PATH | Path to the private key used by the SMTP server for STARTTLS. | no | . | starts, prepares | lib/postal/config_schema.rb:302 | no | lib/postal/config_schema.rb:304 |  | SMTP server STARTTLS |
| SMTP_SERVER_TLS_CIPHERS | Optional OpenSSL cipher suite override for the SMTP server. | no | . | starts | lib/postal/config_schema.rb:308 | no |  |  | SMTP server STARTTLS |
| SMTP_SERVER_SSL_VERSION | SSL/TLS version string passed to OpenSSL::SSL::SSLContext for SMTP server. | no | . | starts | lib/postal/config_schema.rb:312 | no | lib/postal/config_schema.rb:314 |  |  |
| SMTP_SERVER_PROXY_PROTOCOL | Expects PROXY protocol v1 client headers on incoming SMTP connections. | no | . | starts | lib/postal/config_schema.rb:317 | no | lib/postal/config_schema.rb:319 |  | HAProxy PROXY protocol v1 on SMTP listener |
| SMTP_SERVER_LOG_CONNECTIONS | Logs opened SMTP connections at debug level. | no | . | starts | lib/postal/config_schema.rb:322 | no | lib/postal/config_schema.rb:324 |  |  |
| SMTP_SERVER_MAX_MESSAGE_SIZE | Maximum SMTP message size accepted in megabytes (default 14). | no | . | starts | lib/postal/config_schema.rb:327 | no | lib/postal/config_schema.rb:329 |  |  |
| SMTP_SERVER_LOG_IP_ADDRESS_EXCLUSION_MATCHER | Regular expression matching client IPs excluded from SMTP server debug logging. | no | . | starts | lib/postal/config_schema.rb:332 | no |  |  |  |
| DNS_MX_RECORDS | Expected MX record hostnames checked during domain DNS verification. | no | . | starts, tests | lib/postal/config_schema.rb:338 | no | lib/postal/config_schema.rb:341 |  |  |
| DNS_SPF_INCLUDE | SPF include target required in domain SPF TXT records. | no | . | starts, tests | lib/postal/config_schema.rb:344 | no | lib/postal/config_schema.rb:346 |  |  |
| DNS_RETURN_PATH_DOMAIN | Return-path hostname used for outgoing MAIL FROM and incoming bounce routing. | no | . | starts, tests | lib/postal/config_schema.rb:349 | no | lib/postal/config_schema.rb:351 |  |  |
| DNS_ROUTE_DOMAIN | Domain hosting direct route token forwarding addresses. | no | . | starts, tests | lib/postal/config_schema.rb:354 | no | lib/postal/config_schema.rb:356 |  |  |
| DNS_TRACK_DOMAIN | CNAME target that customer click/open tracking domains must point to. | no | . | starts, tests | lib/postal/config_schema.rb:359 | no | lib/postal/config_schema.rb:361 |  |  |
| DNS_HELO_HOSTNAME | Optional HELO/EHLO hostname used when connecting to remote SMTP servers. | no | . | starts | lib/postal/config_schema.rb:364 | no |  |  |  |
| DNS_DKIM_IDENTIFIER | Selector prefix used for generated DKIM DNS records (default postal). | no | . | starts, tests | lib/postal/config_schema.rb:368 | no | lib/postal/config_schema.rb:370 |  |  |
| DNS_DKIM_KEY_SIZE | RSA key size in bits (1024, 2048, 3072, or 4096) for domain DKIM keys. | no | . | starts, tests | lib/postal/config_schema.rb:373 | no | lib/postal/config_schema.rb:377 |  |  |
| DNS_DOMAIN_VERIFY_PREFIX | Prefix expected in domain ownership verification TXT records. | no | . | starts, tests | lib/postal/config_schema.rb:387 | no | lib/postal/config_schema.rb:389 |  |  |
| DNS_CUSTOM_RETURN_PATH_PREFIX | Subdomain prefix (default psrp) for custom return-path CNAME records. | no | . | starts, tests | lib/postal/config_schema.rb:392 | no | lib/postal/config_schema.rb:394 |  |  |
| DNS_TIMEOUT | Timeout in seconds for DNS lookups via Resolv::DNS (default 5). | no | . | starts, tests | lib/postal/config_schema.rb:397 | no | lib/postal/config_schema.rb:399 |  |  |
| DNS_RESOLV_CONF_PATH | Path to resolv.conf read by DNSResolver.local (default /etc/resolv.conf). | no | . | starts, tests | lib/postal/config_schema.rb:402 | no | lib/postal/config_schema.rb:404 |  |  |
| SMTP_HOST | SMTP host used by ActionMailer for application-level emails. | no | . | starts | lib/postal/config_schema.rb:409 | no | lib/postal/config_schema.rb:411 |  |  |
| SMTP_PORT | SMTP port used by ActionMailer for application-level emails (default 25). | no | . | starts | lib/postal/config_schema.rb:414 | no | lib/postal/config_schema.rb:416 |  |  |
| SMTP_USERNAME | Username for authenticating to the application SMTP server. | no | . | starts | lib/postal/config_schema.rb:419 | no |  |  | authenticated application SMTP delivery |
| SMTP_PASSWORD | Password for authenticating to the application SMTP server. | yes | . | starts | lib/postal/config_schema.rb:423 | no |  |  | authenticated application SMTP delivery |
| SMTP_AUTHENTICATION_TYPE | SMTP authentication method for ActionMailer (default login). | no | . | starts | lib/postal/config_schema.rb:427 | no | lib/postal/config_schema.rb:429 |  |  |
| SMTP_ENABLE_STARTTLS | Requires STARTTLS when connecting to the application SMTP server. | no | . | starts | lib/postal/config_schema.rb:432 | no | lib/postal/config_schema.rb:434 |  |  |
| SMTP_ENABLE_STARTTLS_AUTO | Automatically enables STARTTLS for ActionMailer when supported. | no | . | starts | lib/postal/config_schema.rb:437 | no | lib/postal/config_schema.rb:439 |  |  |
| SMTP_OPENSSL_VERIFY_MODE | OpenSSL TLS certificate verification mode for ActionMailer SMTP (default peer). | no | . | starts | lib/postal/config_schema.rb:442 | no | lib/postal/config_schema.rb:444 |  |  |
| SMTP_FROM_NAME | Display name used in the From header of application emails (default Postal). | no | . | starts | lib/postal/config_schema.rb:447 | no | lib/postal/config_schema.rb:449 |  |  |
| SMTP_FROM_ADDRESS | Email address used in the From header of application emails. | no | . | starts | lib/postal/config_schema.rb:452 | no | lib/postal/config_schema.rb:454 |  |  |
| RAILS_ENVIRONMENT | Rails environment loaded by config/boot.rb and config/puma.rb (default production). | no | . | starts, prepares, tests, builds | lib/postal/config_schema.rb:459 | no | lib/postal/config_schema.rb:461 | `[{"where": "compose", "at": "docker-compose.yml:16", "how": "literal"}, {"where": "template", "at": "config/examples/development.yml:29", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:24", "how": "literal"}]` |  |
| RAILS_SECRET_KEY | Secret key base signing Rails cookies and sessions; falls back to a random per-process key at config/initializers/secret_key.rb:7. | yes | . | starts, tests | lib/postal/config_schema.rb:464 | no |  | `[{"where": "template", "at": "config/examples/development.yml:30", "how": "literal"}, {"where": "template", "at": "config/examples/test.yml:25", "how": "literal"}]` | persistent cookie/session signing across restarts |
| RSPAMD_ENABLED | Enables Rspamd spam scanning in MessageInspector. | no | . | starts | lib/postal/config_schema.rb:470 | no | lib/postal/config_schema.rb:472 |  | Rspamd message spam inspection |
| RSPAMD_HOST | Hostname of the Rspamd HTTP service. | no | . | starts | lib/postal/config_schema.rb:475 | no | lib/postal/config_schema.rb:477 |  | Rspamd message spam inspection |
| RSPAMD_PORT | TCP port of the Rspamd HTTP service (default 11334). | no | . | starts | lib/postal/config_schema.rb:480 | no | lib/postal/config_schema.rb:482 |  | Rspamd message spam inspection |
| RSPAMD_SSL | Enables HTTPS when connecting to Rspamd. | no | . | starts | lib/postal/config_schema.rb:485 | no | lib/postal/config_schema.rb:487 |  | Rspamd message spam inspection |
| RSPAMD_PASSWORD | Password header sent to Rspamd /checkv2. | yes | . | starts | lib/postal/config_schema.rb:490 | no |  |  | Rspamd message spam inspection |
| RSPAMD_FLAGS | Optional Flags header passed to Rspamd /checkv2. | no | . | starts | lib/postal/config_schema.rb:494 | no |  |  | Rspamd message spam inspection |
| SPAMD_ENABLED | Enables SpamAssassin spamd scanning when Rspamd is disabled. | no | . | starts | lib/postal/config_schema.rb:500 | no | lib/postal/config_schema.rb:502 |  | SpamAssassin message spam inspection |
| SPAMD_HOST | Hostname of the SpamAssassin spamd daemon. | no | . | starts | lib/postal/config_schema.rb:505 | no | lib/postal/config_schema.rb:507 |  | SpamAssassin message spam inspection |
| SPAMD_PORT | TCP port of the SpamAssassin spamd daemon (default 783). | no | . | starts | lib/postal/config_schema.rb:510 | no | lib/postal/config_schema.rb:512 |  | SpamAssassin message spam inspection |
| CLAMAV_ENABLED | Enables ClamAV antivirus scanning in MessageInspector. | no | . | starts | lib/postal/config_schema.rb:517 | no | lib/postal/config_schema.rb:519 |  | ClamAV antivirus message inspection |
| CLAMAV_HOST | Hostname of the ClamAV daemon. | no | . | starts | lib/postal/config_schema.rb:522 | no | lib/postal/config_schema.rb:524 |  | ClamAV antivirus message inspection |
| CLAMAV_PORT | TCP port of the ClamAV daemon (default 2000). | no | . | starts | lib/postal/config_schema.rb:527 | no | lib/postal/config_schema.rb:529 |  | ClamAV antivirus message inspection |
| SMTP_CLIENT_OPEN_TIMEOUT | TCP open timeout in seconds for outbound SMTP connections (default 30). | no | . | starts | lib/postal/config_schema.rb:534 | no | lib/postal/config_schema.rb:536 |  |  |
| SMTP_CLIENT_READ_TIMEOUT | Socket read timeout in seconds for outbound SMTP connections (default 30). | no | . | starts | lib/postal/config_schema.rb:539 | no | lib/postal/config_schema.rb:541 |  |  |
| MIGRATION_WAITER_ENABLED | Blocks process startup in config/initializers/_wait_for_migrations.rb until zero ActiveRecord migrations are pending. | no | . | starts | lib/postal/config_schema.rb:546 | no | lib/postal/config_schema.rb:548 |  | startup waiting for pending DB migrations |
| MIGRATION_WAITER_ATTEMPTS | Maximum MigrationWaiter polling attempts before exiting (default 120). | no | . | starts | lib/postal/config_schema.rb:551 | no | lib/postal/config_schema.rb:553 |  | startup waiting for pending DB migrations |
| MIGRATION_WAITER_SLEEP_TIME | Seconds between MigrationWaiter checks (default 2). | no | . | starts | lib/postal/config_schema.rb:556 | no | lib/postal/config_schema.rb:558 |  | startup waiting for pending DB migrations |
| OIDC_ENABLED | Enables OpenID Connect gem loading, OmniAuth middleware, and /auth/oidc/callback. | no | . | starts, tests | lib/postal/config_schema.rb:563 | no | lib/postal/config_schema.rb:565 |  | OpenID Connect web sign-in |
| OIDC_LOCAL_AUTHENTICATION_ENABLED | Allows local email/password sign-in alongside OIDC when true (default true). | no | . | starts, tests | lib/postal/config_schema.rb:568 | no | lib/postal/config_schema.rb:570 |  | OpenID Connect web sign-in |
| OIDC_NAME | Display label of the OIDC provider button on the login screen. | no | . | starts | lib/postal/config_schema.rb:573 | no | lib/postal/config_schema.rb:575 |  | OpenID Connect web sign-in |
| OIDC_ISSUER | OIDC issuer URL configured for OmniAuth and matched on User#oidc_issuer. | no | . | starts, tests | lib/postal/config_schema.rb:578 | no |  |  | OpenID Connect web sign-in |
| OIDC_IDENTIFIER | OIDC OAuth client ID. | no | . | starts | lib/postal/config_schema.rb:582 | no |  |  | OpenID Connect web sign-in |
| OIDC_SECRET | OIDC OAuth client secret. | yes | . | starts | lib/postal/config_schema.rb:586 | no |  |  | OpenID Connect web sign-in |
| OIDC_SCOPES | OIDC scopes requested during authorization (default openid, email). | no | . | starts | lib/postal/config_schema.rb:590 | no | lib/postal/config_schema.rb:593 |  | OpenID Connect web sign-in |
| OIDC_UID_FIELD | OIDC claim name used as the unique user identifier (default sub). | no | . | starts, tests | lib/postal/config_schema.rb:596 | no | lib/postal/config_schema.rb:598 |  | OpenID Connect web sign-in |
| OIDC_EMAIL_ADDRESS_FIELD | OIDC claim name holding the user's email address (default email). | no | . | starts, tests | lib/postal/config_schema.rb:601 | no | lib/postal/config_schema.rb:603 |  | OpenID Connect web sign-in |
| OIDC_NAME_FIELD | OIDC claim name holding the user's display name (default name). | no | . | starts, tests | lib/postal/config_schema.rb:606 | no | lib/postal/config_schema.rb:608 |  | OpenID Connect web sign-in |
| OIDC_DISCOVERY | Enables OIDC .well-known/openid-configuration endpoint discovery (default true). | no | . | starts | lib/postal/config_schema.rb:611 | no | lib/postal/config_schema.rb:613 |  | OpenID Connect web sign-in |
| OIDC_AUTHORIZATION_ENDPOINT | Manual OIDC authorization endpoint URL when OIDC_DISCOVERY is false. | no | . | starts | lib/postal/config_schema.rb:616 | no |  |  | OpenID Connect web sign-in |
| OIDC_TOKEN_ENDPOINT | Manual OIDC token endpoint URL when OIDC_DISCOVERY is false. | no | . | starts | lib/postal/config_schema.rb:620 | no |  |  | OpenID Connect web sign-in |
| OIDC_USERINFO_ENDPOINT | Manual OIDC userinfo endpoint URL when OIDC_DISCOVERY is false. | no | . | starts | lib/postal/config_schema.rb:624 | no |  |  | OpenID Connect web sign-in |
| OIDC_JWKS_URI | Manual OIDC JWKS URI when OIDC_DISCOVERY is false. | no | . | starts | lib/postal/config_schema.rb:628 | no |  |  | OpenID Connect web sign-in |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | Web application | form | form_tag login_path | Local web login with email address and bcrypt password using an administrator account created interactively via bin/postal make-user. | app/views/sessions/new.html.haml:7 | app/models/concerns/has_authentication.rb:20 | `{"from": "seed", "env": [], "at": "script/make_user.rb:11", "documented_in": "CONTRIBUTING.md:52"}` | Local web sign-in, Web session persistence and sign-out, Web UI test message dispatch and queue inspection, Domain ownership verification and DNS checks, Mail server creation and MessageDB provisioning, Global user creation via CLI and admin UI, IP pool and routing administration, User profile update and raw message download |  |
| . | Web application | form | form_tag login_path | Local web login used by RSpec request specs via the FactoryBot :user factory. | app/views/sessions/new.html.haml:7 | app/models/concerns/has_authentication.rb:20 | `{"from": "fixture", "env": [], "at": "spec/factories/user_factory.rb:31", "user": "user1@example.com"}` | tests of ., Local web sign-in |  |
| . | Web application | external provider | "/auth/oidc" | Optional OpenID Connect sign-in via OmniAuth matching an existing Postal user by oidc_uid or email address. | app/views/sessions/new.html.haml:12 | app/controllers/sessions_controller.rb:76 | `{"from": "external", "env": ["OIDC_ENABLED", "OIDC_ISSUER", "OIDC_IDENTIFIER", "OIDC_SECRET"], "at": "config/initializers/omniauth.rb:17"}` | OpenID Connect web sign-in | OpenID Connect provider |
| . |  | api key | X-Server-API-Key | Per-server API credential key passed in the X-Server-API-Key HTTP header (created via Web UI in local runs or FactoryBot in specs). | app/controllers/legacy_api/base_controller.rb:74 | app/controllers/legacy_api/base_controller.rb:81 | `{"from": "fixture", "env": [], "at": "spec/factories/credential_factory.rb:20"}` | Outgoing message submission via Legacy HTTP API, Web UI test message dispatch and queue inspection, tests of . |  |
| . |  | api key | AUTH PLAIN | Per-server SMTP credential key authenticating outgoing SMTP sessions via AUTH PLAIN, AUTH LOGIN, AUTH CRAM-MD5, or SMTP-IP allowlisting. | app/lib/smtp_server/client.rb:98 | app/lib/smtp_server/client.rb:234 | `{"from": "fixture", "env": [], "at": "spec/factories/credential_factory.rb:20"}` | Outgoing message submission via SMTP, tests of . |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| top-level doc/ folder is not a runtime node member | documentation files including generated configuration references (doc/config/configuration.md, environment-variables.md, yaml.yml) |
| top-level log/, tmp/, and vendor/ folders are not owned by runtime nodes | contain only empty .keep placeholder files in git (vendored frontend assets live under app/assets/javascripts/application/vendor/ and app/assets/stylesheets/application/vendor/) |
| docker/ci-config/ contains a tracked signing key file | secret key file excluded from inspection and citations per security rules; referenced only via docker-compose.yml volume mount |
| track_certificates table in db/schema.rb:285 has no ActiveRecord model or code references | legacy schema table from older Postal versions kept in schema.rb without runtime readers or writers |
| UserInvite model (app/models/user_invite.rb) and UserController#new/#create actions have no routes in config/routes.rb | legacy invitation flow left in codebase without active routes; its Gravatar avatar_url method is likewise unreferenced by active views |
| external reverse proxy terminating HTTPS and setting X-Postal-Track-Host: 1 is outside this repository | Postal expects a reverse proxy (e.g., Caddy or Nginx from postalserver/install) in front of Puma to route tracking hostnames |

### Of the graph

| what | class |
| --- | --- |
| Rails RESTful resources blocks (config/routes.rb) generate standard index/new/create/show/edit/update/destroy routes (and PUT aliases alongside PATCH); only actions implemented by each controller or rendered via views are enumerated in entry_points.route (179 routes), while 22 standard new.html.haml/edit.html.haml CRUD form views across 11 resources (address_endpoints, credentials, http_endpoints, ip_addresses, ip_pool_rules, ip_pools, routes, smtp_endpoints, track_domains, users, webhooks) are omitted from entry_points.page and individual form/edit links are sampled in routes/action | framework_routing |
| routes use Rails polymorphic array helpers such as form_tag [organization, @server, :messages] and link_to [:edit, organization, @server] plus UJS AJAX JSON redirect_to responses handled by app/assets/javascripts/application/elements/ajax.coffee | reverse_routing |
| POST /auth/oidc is mounted dynamically by OmniAuth middleware in config/initializers/omniauth.rb:17 only when OIDC_ENABLED=true, and GET /auth/oidc/callback is conditionally drawn in config/routes.rb:98 | conditional_route |
| TrackingMiddleware (lib/tracking_middleware.rb:12) intercepts GET /img/:server_token/:message_token and GET /:server_token/:link_token before Rails routing only when an external reverse proxy sets HTTP_X_POSTAL_TRACK_HOST=1 | middleware_routing |
| HealthServer (app/util/health_server.rb) runs on separate embedded WEBrick listeners on worker port 9090 and SMTP server port 9091 outside Puma and config/routes.rb | separate_http_server |
| MessageDB databases are named dynamically per mail server (<prefix>-server-<id>) and daily raw body tables (raw-YYYY-MM-DD) are created on demand by Provisioner#create_raw_table | dynamic_store_name |
| 114 configuration keys are generated dynamically as environment variables from lib/postal/config_schema.rb via Konfig::Sources::Environment (documented in doc/config/environment-variables.md) and grouped by schema prefix in config[] here; individual env vars are enumerated in commands.json | dynamic_config |
| UserController#new and #create (app/controllers/user_controller.rb:7-29) and UserInvite (app/models/user_invite.rb, including Gravatar avatar_url) have no routes in config/routes.rb | no_caller_in_repository |
| track_certificates table in db/schema.rb:285 has no model or code reader/writer | no_caller_in_repository |
| the 4 Legacy HTTP API routes (/api/v1/...) and /.well-known/jwks.json have no in-repo production client callers (only RSpec request specs under spec/apis/) | no_caller_in_repository |
| docker/ci-config/signing.key is a tracked key file excluded from inspection and citations | secret_in_source |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | the web UI has no browser-driven end-to-end tests | spec/ contains only RSpec unit, model, view, worker, SMTP, and request/API specs with no Capybara, Playwright, or Selenium suite | no_ui_tests |
| . | no debug configuration is declared for the SMTP server or background worker | no debugger or IDE launch file exists in the repository; rdbg is proposed only for the Puma web server, while the NIO4R SMTP daemon and multi-threaded worker have no declared attach configuration | no_debug |
| . | bin/postal console (bin/postal:39), bin/postal default-dkim-record (bin/postal:43), bin/postal test-app-smtp (bin/postal:51), bin/postal version (bin/postal:55), rake postal:generate_config_docs (lib/tasks/postal.rake:13), rake postal:generate_helm_env_vars (lib/tasks/postal.rake:25), rubocop (.rubocop.yml:1), annotaterb (lib/tasks/annotate_rb.rake:6), script/insert-bounce.rb, script/queue_size.rb, script/send_html_email.rb, bin/rails log:clear tmp:clear & bin/rails restart (bin/setup:32,35), CI release-please/release-branch/publish-image (.github/workflows/ci.yml:6,62,111), and .github/workflows/close.yml | interactive console, operational diagnostics, doc/Helm generators, linting, schema annotation, maintenance scripts, and CI release/issue workflows are outside the five command kinds | other_kind |
| . | tracked RSA key file docker/ci-config/signing.key mounted by docker-compose.yml:8 | secret key file excluded from inspection and citation per security policy | secret_in_source |
| . | example passwords and Rails secret keys in config/examples/development.yml (lines 15, 21, 30), config/examples/test.yml (lines 10, 16, 25), and spec/examples/full_legacy_config_file.yml (lines 33, 42, 90, 96, 103) | example and fixture config files contain literal credential strings that were masked and not read | secret_in_source |
| . | test user password literals in spec/factories/user_factory.rb:34 and request specs | hardcoded test credentials used for RSpec authentication tests; values were not copied | secret_in_source |
| . | no non-interactive default web UI account is seeded by db/seeds.rb | db/seeds.rb is empty; local exploration of the web UI requires running the interactive bin/postal make-user command first | no_test_account |
| . | optional external integrations (OIDC provider, Sentry, Graylog, application SMTP relay, Rspamd with password, GHCR CI login) require external service accounts or credentials | these integrations are disabled by default and need external credentials to test end-to-end | external_account_required |
| . | production multi-service Docker Compose deployment and HTTPS/tracking reverse proxy configuration | config/examples/development.yml:3 refers to https://github.com/postalserver/install for production deployment; docker-compose.yml in this repo is only the CI test stack | outside_repository |
| . | contents of gitignored .env, .env.test, config/postal/postal.yml, and config/postal/postal.test.yml | loaded at runtime by lib/postal/config.rb:40,49 and spec/rails_helper.rb:3,6 but absent from the repository checkout | not_established |
