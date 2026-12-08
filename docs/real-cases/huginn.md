# Huginn (`huginn`)

Written by `python tests/references/case_pages.py` from the references in `examples/huginn/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/huginn/huginn |
| commit | c769b539642887c6d7b4ac13e474a402d0a925f5 |
| licence | MIT |
| why | one Ruby on Rails automation platform with a root npm asset and polyfill unit, multi-process Puma, Foreman, Rufus-Scheduler and Delayed::Job workers, MySQL and PostgreSQL adapters, Devise and OmniAuth OAuth services, SMTP mail, and 74 event-driven agents |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 94 |
| flows | 21 |
| flow steps | 145 |
| modules | 2 |
| entry points | 204 |
| routes joined to callers | 65 |
| external calls | 45 |
| stores | 15 |
| declared commands | 64 |
| proposed commands | 4 |
| environment variables | 155 |
| of which secret | 31 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Huginn | altro |  |  |  | Self-hosted Ruby on Rails automation platform whose Agents monitor external sources, emit and propagate events along directed graphs, and perform automated actions. | app, bin, build, config, data, db, deployment, docker, lib, public, script, spec, .github, .profile.d, .s2i, Gemfile, Gemfile.lock, package.json, package-lock.json, Procfile, Rakefile, Capfile, config.ru, mise.toml, app.json, Aptfile, .env.example, .octocov.yml, .npmrc, .irbrc, .gitignore, .dockerignore, VERSION | `[{"at": "config/application.rb:23", "has": "module Huginn"}, {"at": "README.md:9", "has": "Huginn is a system for building agents"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Huginn | Browser | The Rails 8 server-rendered web application and Puma HTTP server providing agent, event, scenario, credential, service, job, and admin screens plus webhook endpoints. | app/controllers, app/views, app/helpers, app/assets, app/presenters, app/validators, config/routes.rb, config/application.rb, config/boot.rb, config/environment.rb, config/environments, config/initializers, config/locales, config/icons.yml, config/puma.rb, config/spring.rb, config.ru, public | `[{"at": "config/routes.rb:1", "has": "Rails.application.routes.draw"}, {"at": "config/puma.rb:30", "has": "ENV.fetch(\"PORT\", 3000)"}]` |  |  |  |  |  |  |
| Agent runtime and workers | servizio o API |  | Huginn |  | The background execution layer comprising AgentRunner, HuginnScheduler, Delayed::Job workers, 74 Agent classes, scenario import/export, and SystemMailer. | app/models/agents, app/concerns, app/jobs, app/importers, app/mailers, data, lib, bin, script, config/delayed_job_master.rb, Procfile, Rakefile | `[{"at": "Procfile:7", "has": "bundle exec rails runner bin/threaded.rb"}, {"at": "lib/agent_runner.rb:7", "has": "class AgentRunner"}]` |  |  |  |  |  |  |
| URL polyfill bundle | funzionalità |  | Huginn |  | The Node/npm asset unit that provides Font Awesome, Leaflet, and vanilla-jsoneditor to Sprockets and compiles the WHATWG URL polyfill with esbuild for JavaScriptAgent. | build, package.json, package-lock.json, lib/tasks/javascript_agent.rake, .npmrc | `[{"at": "package.json:11", "has": "esbuild --bundle"}, {"at": "lib/tasks/javascript_agent.rake:4", "has": "sh \"npm run build\""}]` |  |  |  |  |  |  |
| Relational database | database |  | Huginn | Mysql, Postgres | The ActiveRecord SQL database storing users, agents, events, links, control links, logs, scenarios, OAuth services, credentials, and the delayed_jobs queue. | app/models, db, config/database.yml | `[{"at": "config/database.yml:2", "has": "DATABASE_ADAPTER"}, {"at": "config/application.rb:76", "has": "config.active_job.queue_adapter = :delayed_job"}]` |  |  |  |  |  |  |
| Deployment and containers | altro |  | Huginn |  | Container builds, Docker Compose stacks, Supervisor/Foreman boot scripts, Smokescreen egress proxy integration, Heroku, OpenShift S2I, Nginx, and Capistrano deployment configurations. | docker, deployment, .s2i, .profile.d, Capfile, config/deploy.rb, config/deploy, app.json, Aptfile, mise.toml, .dockerignore | `[{"at": "docker/multi-process/Dockerfile:11", "has": "FROM rubylang/ruby:4.0.10-noble"}, {"at": "docker/single-process/Dockerfile:59", "has": "CMD [\"/scripts/init\"]"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Huginn |  | The RSpec unit, controller, model, job, migration, and Capybara/Selenium headless Chrome feature test suites. | spec, lib/tasks/rspec.rake, bin/rspec | `[{"at": "spec/rails_helper.rb:21", "has": "require 'rspec/rails'"}, {"at": "spec/capybara_helper.rb:40", "has": "Capybara.javascript_driver"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Huginn |  | GitHub Actions workflows for CI tests, Docker image builds and tagging, daily container download stats, lockfile maintenance, and Renovate/Mergify automation. | .github, .octocov.yml | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/docker-tag.yml:1", "has": "name:"}]` |  |  |  |  |  |  |
| Home | schermata |  | Web app | Browser | The landing page for visitors and signed-in welcome dashboard with agent summary counts and upgrade warnings. | app/controllers/home_controller.rb, app/views/home | `[{"at": "config/routes.rb:115", "has": "root :to => \"home#index\""}, {"at": "app/views/home/_signed_in_index.html.erb:6", "has": "Welcome to Huginn!"}]` | GET /, GET /about |  |  |  |  |  |
| Sign-in and account screens | schermata |  | Web app | Browser | Devise screens for signing in, registering with an optional invitation code, editing accounts, resetting passwords, confirming email, and unlocking accounts. | app/controllers/users/registrations_controller.rb, app/views/devise, config/initializers/devise.rb | `[{"at": "config/routes.rb:103", "has": "devise_for :users"}, {"at": "app/views/devise/sessions/new.html.erb:7", "has": "<h2>Log in</h2>"}]` | GET /users/sign_in, POST /users/sign_in, DELETE /users/sign_out, POST /users/sign_out, GET /users/sign_up, POST /users, GET /users/edit, PUT /users, PATCH /users, DELETE /users, GET /users/password/new, POST /users/password, GET /users/password/edit, PUT /users/password, PATCH /users/password, GET /users/confirmation/new, POST /users/confirmation, GET /users/confirmation, GET /users/unlock/new, POST /users/unlock, GET /users/unlock |  |  |  |  |  |
| Agents | schermata |  | Web app | Browser | Screens and AJAX endpoints for listing, creating, configuring, validating, dry-running, manually running, inspecting logs, and deleting Agents. | app/controllers/agents_controller.rb, app/controllers/agents/dry_runs_controller.rb, app/controllers/logs_controller.rb, app/views/agents, app/views/logs, app/views/application/undefined_agents.html.erb, app/presenters/form_configurable_agent_presenter.rb, app/helpers/agent_helper.rb, app/helpers/logs_helper.rb, app/assets/javascripts/pages/agent-index-page.js, app/assets/javascripts/pages/agent-edit-page.js, app/assets/javascripts/pages/agent-show-page.js, app/assets/javascripts/components/form_configurable.js, app/assets/javascripts/components/json-editor.js | `[{"at": "config/routes.rb:2", "has": "resources :agents"}, {"at": "app/views/agents/index.html.erb:1", "has": "content_for :title, \"Agents\""}]` | GET /agents, GET /agents/new, POST /agents, GET /agents/:id, GET /agents/:id/edit, PATCH /agents/:id, PUT /agents/:id, DELETE /agents/:id, POST /agents/:id/run, POST /agents/:id/handle_details_post, PUT /agents/:id/leave_scenario, POST /agents/:id/reemit_events, DELETE /agents/:id/remove_events, DELETE /agents/:id/memory, PUT /agents/toggle_visibility, POST /agents/propagate, GET /agents/type_details, GET /agents/event_descriptions, POST /agents/validate, POST /agents/complete, DELETE /agents/undefined, GET /agents/:agent_id/logs, DELETE /agents/:agent_id/logs/clear, GET /agents/:agent_id/dry_runs, POST /agents/:agent_id/dry_runs, GET /dry_runs, POST /dry_runs |  |  |  |  |  |
| Agent event flow diagram | schermata |  | Web app | Browser | Visual directed graph of Agents, event links, and control links rendered via local Graphviz dot or Google Chart Tools. | app/controllers/diagrams_controller.rb, app/views/diagrams, app/helpers/dot_helper.rb, app/assets/javascripts/diagram.js | `[{"at": "config/routes.rb:39", "has": "resource :diagram"}, {"at": "app/views/diagrams/show.html.erb:25", "has": "render_agents_diagram"}]` | GET /diagram, GET /scenarios/:scenario_id/diagram |  |  |  |  |  |
| Events | schermata |  | Web app | Browser | Screens to browse, inspect, map locations for, re-emit, and delete Events emitted by Agents. | app/controllers/events_controller.rb, app/views/events, app/helpers/location_map_helper.rb, app/assets/javascripts/location_map.js | `[{"at": "config/routes.rb:41", "has": "resources :events"}, {"at": "app/views/events/index.html.erb:1", "has": "Events"}]` | GET /events, GET /agents/:agent_id/events, GET /events/:id, DELETE /events/:id, POST /events/:id/reemit |  |  |  |  |  |
| Scenarios | schermata |  | Web app | Browser | Screens for grouping Agents into Scenarios, toggling all Scenario Agents, exporting/sharing Scenarios as JSON, and importing Scenarios from URLs or JSON files. | app/controllers/scenarios_controller.rb, app/controllers/scenario_imports_controller.rb, app/views/scenarios, app/views/scenario_imports, app/helpers/scenario_helper.rb, app/assets/javascripts/pages/scenario-form-page.js, app/assets/javascripts/pages/scenario-show-page.js | `[{"at": "config/routes.rb:47", "has": "resources :scenarios"}, {"at": "app/views/scenarios/index.html.erb:1", "has": "content_for :title, \"Scenarios\""}]` | GET /scenarios, GET /scenarios/new, POST /scenarios, GET /scenarios/:id, GET /scenarios/:id/edit, PATCH /scenarios/:id, PUT /scenarios/:id, DELETE /scenarios/:id, GET /scenarios/:id/share, GET /scenarios/:id/export, PUT /scenarios/:id/enable_or_disable_all_agents, GET /scenarios/scenario_imports/new, POST /scenarios/scenario_imports |  |  |  |  |  |
| Credentials | schermata |  | Web app | Browser | Screens for creating, editing, exporting, and importing reusable key-value credentials consumed by Agents. | app/controllers/user_credentials_controller.rb, app/views/user_credentials, app/assets/javascripts/pages/user-credential-page.js | `[{"at": "config/routes.rb:61", "has": "resources :user_credentials"}, {"at": "app/views/user_credentials/index.html.erb:1", "has": "content_for :title, \"Credentials\""}]` | GET /user_credentials, GET /user_credentials/new, POST /user_credentials, GET /user_credentials/:id/edit, PATCH /user_credentials/:id, PUT /user_credentials/:id, DELETE /user_credentials/:id, POST /user_credentials/import |  |  |  |  |  |
| Services | schermata |  | Web app | Browser | Screen for connecting, reauthorizing, toggling global availability, and removing OmniAuth OAuth services. | app/controllers/services_controller.rb, app/views/services | `[{"at": "config/routes.rb:67", "has": "resources :services"}, {"at": "app/views/services/index.html.erb:1", "has": "content_for :title, \"Services\""}]` | GET /services, DELETE /services/:id, POST /services/:id/toggle_availability |  |  |  |  |  |
| Background jobs | schermata |  | Web app | Browser | Administrator screen to inspect Delayed::Job queue entries, trigger immediate runs, retry failed jobs, and delete jobs. | app/controllers/jobs_controller.rb, app/views/jobs, app/helpers/jobs_helper.rb | `[{"at": "config/routes.rb:73", "has": "resources :jobs"}, {"at": "app/controllers/jobs_controller.rb:2", "has": "before_action :authenticate_admin!"}]` | GET /jobs, PUT /jobs/:id/run, DELETE /jobs/:id, DELETE /jobs/destroy_failed, DELETE /jobs/destroy_all, POST /jobs/retry_queued |  |  |  |  |  |
| Users administration | schermata |  | Web app | Browser | Administrator screens to create, edit, activate, deactivate, delete, and impersonate user accounts. | app/controllers/admin/users_controller.rb, app/views/admin/users, app/helpers/users_helper.rb | `[{"at": "config/routes.rb:85", "has": "resources :users, except: :show"}, {"at": "app/controllers/admin/users_controller.rb:2", "has": "before_action :authenticate_admin!"}]` | GET /admin/users, GET /admin/users/new, POST /admin/users, GET /admin/users/:id/edit, PATCH /admin/users/:id, PUT /admin/users/:id, DELETE /admin/users/:id, PUT /admin/users/:id/deactivate, PUT /admin/users/:id/activate, POST /admin/users/:id/switch_to_user, POST /admin/users/switch_back |  |  |  |  |  |
| Agent web requests endpoint | servizio o API |  | Web app |  | Unauthenticated secret-tokenized webhook and data output endpoint dispatching external HTTP requests directly to an Agent's receive_web_request handler with CSP sandboxing. | app/controllers/web_requests_controller.rb | `[{"at": "config/routes.rb:99", "has": "web_requests#handle_request"}, {"at": "app/controllers/web_requests_controller.rb:41", "has": "agent.trigger_web_request(request)"}]` | GET /users/:user_id/web_requests/:agent_id/:secret, POST /users/:user_id/web_requests/:agent_id/:secret, PUT /users/:user_id/web_requests/:agent_id/:secret, DELETE /users/:user_id/web_requests/:agent_id/:secret, POST /users/:user_id/webhooks/:agent_id/:secret, POST /users/:user_id/update_location/:secret |  |  |  |  |  |
| Worker status endpoint | servizio o API |  | Web app |  | JSON polling endpoint reporting pending, retrying, and failed Delayed::Job counts plus newly created event counts to the navigation bar every two seconds. | app/controllers/worker_status_controller.rb, app/assets/javascripts/components/worker-checker.js, config/initializers/silence_worker_status_logger.rb | `[{"at": "config/routes.rb:97", "has": "get \"/worker_status\" => \"worker_status#show\""}, {"at": "app/assets/javascripts/components/worker-checker.js:8", "has": "$.getJSON(\"/worker_status\""}]` | GET /worker_status |  |  |  |  |  |
| OAuth callback endpoint | autenticazione |  | Web app |  | OmniAuth authorization and callback handler (mounted at /auth via config.omniauth_path_prefix) that stores or reauthorizes OAuth tokens for X, Tumblr, Dropbox, Evernote, Google, Threads, and Raindrop.io in the services table. | app/controllers/omniauth_callbacks_controller.rb, lib/omniauth | `[{"at": "config/routes.rb:105", "has": "omniauth_callbacks: 'omniauth_callbacks'"}, {"at": "config/initializers/devise.rb:336", "has": "config.omniauth_path_prefix = \"/auth\""}, {"at": "app/controllers/omniauth_callbacks_controller.rb:6", "has": "initialize_or_update_via_omniauth"}]` | POST /auth/:provider, GET /auth/:provider/callback, POST /auth/:provider/callback |  |  |  |  |  |
| Authentication guard | autenticazione |  | Web app |  | Devise session authentication and admin role checks enforced on every web controller except Home, public Scenario export, and secret-tokenized Agent web requests. | app/controllers/application_controller.rb, config/initializers/devise.rb | `[{"at": "app/controllers/application_controller.rb:2", "has": "before_action :authenticate_user!"}, {"at": "app/controllers/application_controller.rb:25", "has": "def authenticate_admin!"}]` |  |  |  |  |  |  |
| Session cookie | entità |  | Web app | Browser | Signed/encrypted Rails cookie storing the Devise user session, CSRF token, flash messages, and optional admin impersonation state. | config/initializers/session_store.rb, store:cookies/_huginn_session | `[{"at": "config/initializers/session_store.rb:3", "has": "session_store :cookie_store"}, {"at": "app/controllers/admin/users_controller.rb:88", "has": "session[:original_admin_user_id]"}]` |  |  |  |  |  |  |
| Local secret file | filesystem |  | Web app |  | Auto-generated tmp/local_secret.txt persisted on disk in development and test when APP_SECRET_TOKEN and SECRET_KEY_BASE are not set. | config/application.rb | `[{"at": "config/application.rb:39", "has": "tmp/local_secret.txt"}]` |  |  |  |  |  |  |
| Environment file | filesystem |  | Web app |  | Local .env, .env.<RAILS_ENV>, and .env.local configuration files loaded at boot by the vendored dotenv gem; only the .env.example template is tracked. | .env.example, lib/gemfile_helper.rb | `[{"at": "lib/gemfile_helper.rb:25", "has": "Dotenv.load("}, {"at": "Gemfile:12", "has": "GemfileHelper.load_dotenv"}]` |  |  |  |  |  |  |
| Agent runner | servizio o API |  | Agent runtime and workers |  | Process supervisor running registered LongRunnable threads (HuginnScheduler, optional DelayedJobWorker, JabberAgent, and LocalFileAgent watchers) with health-check restarts. | lib/agent_runner.rb, bin/threaded.rb, bin/agent_runner.rb, bin/pre_runner_boot.rb, app/concerns/long_runnable.rb | `[{"at": "bin/threaded.rb:5", "has": "agent_runner = AgentRunner.new"}, {"at": "lib/agent_runner.rb:68", "has": "def run_workers"}]` |  |  |  |  |  |  |
| Huginn scheduler | lavoro a orario |  | Agent runtime and workers |  | Rufus::Scheduler worker that periodically enqueues scheduled Agent checks, event propagation every minute, expired event cleanup, failed job pruning, and custom SchedulerAgent cron jobs. | lib/huginn_scheduler.rb, bin/schedule.rb | `[{"at": "lib/huginn_scheduler.rb:95", "has": "class HuginnScheduler"}, {"at": "lib/huginn_scheduler.rb:119", "has": "every '1m' do"}]` |  |  |  |  |  |  |
| Delayed job worker | coda |  | Agent runtime and workers |  | ActiveJob/Delayed::Job consumer executing AgentCheckJob, AgentReceiveJob, AgentPropagateJob, AgentRunScheduleJob, AgentCleanupExpiredJob, and AgentReemitJob either in-thread or via delayed_job_master. | lib/delayed_job_worker.rb, bin/delayed_job_master, script/delayed_job, config/delayed_job_master.rb, lib/delayed_job_watchdog, lib/delayed_job_watchdog.rb, config/initializers/delayed_job.rb, config/initializers/delayed_job_uniqueness_key.rb, app/jobs | `[{"at": "lib/delayed_job_worker.rb:6", "has": "@dj = Delayed::Worker.new"}, {"at": "bin/delayed_job_master:8", "has": "Delayed::Master.new(ARGV).run"}]` |  |  |  |  |  |  |
| Built-in agents | funzionalità |  | Agent runtime and workers |  | The 74 built-in Agent subclasses and shared HTTP, OAuth, Liquid, JSONPath, file-handling, and proxy concerns that check sources, process received events, and call external APIs. | app/models/agents, app/concerns, lib/dropbox_api_client.rb, lib/google_calendar.rb, lib/raindrop_api_client.rb, lib/threads_api_client.rb, lib/tumblr_api_client.rb, lib/weibo_api_client.rb, lib/outbound_proxy.rb, lib/network_timeout.rb, lib/faraday/response/size_limit.rb, lib/feedjira_extension.rb, lib/location.rb, lib/utils.rb, lib/utils/html_transformer.rb | `[{"at": "app/models/agents/website_agent.rb:402", "has": "def check"}, {"at": "app/models/agents/post_agent.rb:220", "has": "faraday.run_request"}]` |  |  |  |  |  |  |
| Scenario importer and exporter | funzionalità |  | Agent runtime and workers |  | Imports Scenarios from uploaded JSON, pasted data, remote URLs, or the bundled default_scenario.json and exports Scenarios as portable JSON documents. | app/importers, lib/agents_exporter.rb, data/default_scenario.json | `[{"at": "app/importers/scenario_import.rb:139", "has": "Faraday.new("}, {"at": "lib/agents_exporter.rb:1", "has": "class AgentsExporter"}]` |  |  |  |  |  |  |
| System mailer | servizio o API |  | Agent runtime and workers |  | ActionMailer service sending outgoing emails for EmailAgent, EmailDigestAgent, and Devise account notifications via SMTP or LetterOpenerWeb in development. | app/mailers/system_mailer.rb, app/views/system_mailer, config/initializers/action_mailer.rb | `[{"at": "app/mailers/system_mailer.rb:4", "has": "def send_message(options)"}, {"at": "config/initializers/action_mailer.rb:1", "has": "ActionMailer::Base.smtp_settings"}]` |  |  |  |  |  |  |
| Local watched files | filesystem |  | Agent runtime and workers |  | Local disk files watched or written by LocalFileAgent (when ENABLE_INSECURE_AGENTS=true) and read by ReadFileAgent. | app/models/agents/local_file_agent.rb, app/models/agents/read_file_agent.rb | `[{"at": "app/models/agents/local_file_agent.rb:162", "has": "Listen.to(path"}, {"at": "app/models/agents/read_file_agent.rb:1", "has": "module Agents"}]` |  |  |  |  |  |  |
| Compiled URL polyfill | filesystem |  | Agent runtime and workers |  | The tmp/build/url-polyfill.js bundle written by esbuild and evaluated inside MiniRacer V8 contexts by JavaScriptAgent. | app/models/agents/java_script_agent.rb, lib/tasks/javascript_agent.rake | `[{"at": "app/models/agents/java_script_agent.rb:17", "has": "tmp/build/url-polyfill.js"}, {"at": "package.json:11", "has": "--outfile=tmp/build/url-polyfill.js"}]` |  |  |  |  |  |  |
| User | entità |  | Relational database | Relational database | A Huginn user account with Devise credentials, admin flag, activation state, and ownership of Agents, Scenarios, Events, Services, and Credentials. | app/models/user.rb, store:database/users | `[{"at": "app/models/user.rb:2", "has": "class User < ActiveRecord::Base"}, {"at": "db/migrate/20120728210244_devise_create_users.rb:3", "has": "create_table(:users)"}]` |  |  |  |  |  |  |
| Agent | entità |  | Relational database | Relational database | A configured Single-Table-Inheritance Agent record with type, schedule, JSON options, persistent memory, and disabled/deactivated state. | app/models/agent.rb, store:database/agents | `[{"at": "app/models/agent.rb:6", "has": "class Agent < ActiveRecord::Base"}, {"at": "db/migrate/20121220053905_create_agents.rb:3", "has": "create_table :agents"}]` |  |  |  |  |  |  |
| Event | entità |  | Relational database | Relational database | A JSON payload emitted by an Agent, optionally geolocated and carrying an expiration timestamp, propagated to downstream Agents. | app/models/event.rb, store:database/events | `[{"at": "app/models/event.rb:6", "has": "class Event < ActiveRecord::Base"}, {"at": "db/migrate/20121216025930_create_events.rb:3", "has": "create_table :events"}]` |  |  |  |  |  |  |
| Link | entità |  | Relational database | Relational database | Directed data-flow edges (links) and control edges (control_links) connecting source/controller Agents to receiver/target Agents. | app/models/link.rb, app/models/control_link.rb, store:database/links, store:database/control_links | `[{"at": "app/models/link.rb:2", "has": "class Link < ActiveRecord::Base"}, {"at": "app/models/control_link.rb:2", "has": "class ControlLink < ActiveRecord::Base"}]` |  |  |  |  |  |  |
| Agent log | entità |  | Relational database | Relational database | Per-agent info and error log records linked to inbound and outbound Events, pruned to AGENT_LOG_LENGTH. | app/models/agent_log.rb, store:database/agent_logs | `[{"at": "app/models/agent_log.rb:4", "has": "class AgentLog < ActiveRecord::Base"}, {"at": "db/migrate/20130819160603_create_agent_logs.rb:3", "has": "create_table :agent_logs"}]` |  |  |  |  |  |  |
| Scenario | entità |  | Relational database | Relational database | A named, optionally public collection of Agents and their membership records, supporting JSON export and re-import. | app/models/scenario.rb, app/models/scenario_membership.rb, store:database/scenarios, store:database/scenario_memberships | `[{"at": "app/models/scenario.rb:1", "has": "class Scenario < ActiveRecord::Base"}, {"at": "db/migrate/20140509170420_create_scenarios.rb:3", "has": "create_table :scenarios"}]` |  |  |  |  |  |  |
| Connected service | entità |  | Relational database | Relational database | Stored OAuth credentials, refresh tokens, and provider metadata obtained via OmniAuth and shared with Oauthable Agents. | app/models/service.rb, store:database/services | `[{"at": "app/models/service.rb:1", "has": "class Service < ActiveRecord::Base"}, {"at": "db/migrate/20140515211100_create_services.rb:3", "has": "create_table :services"}]` |  |  |  |  |  |  |
| User credential | entità |  | Relational database | Relational database | Named user-defined secret or configuration values interpolated into Agent options via Liquid credential tags. | app/models/user_credential.rb, store:database/user_credentials | `[{"at": "app/models/user_credential.rb:1", "has": "class UserCredential < ActiveRecord::Base"}, {"at": "db/migrate/20140121075418_create_user_credentials.rb:3", "has": "create_table :user_credentials"}]` |  |  |  |  |  |  |
| Delayed job | entità |  | Relational database | Relational database | SQL-backed ActiveJob queue rows holding pending, running, retrying, and failed background jobs. | config/initializers/delayed_job.rb, db/migrate/20121223203701_create_delayed_jobs.rb, store:database/delayed_jobs | `[{"at": "db/migrate/20121223203701_create_delayed_jobs.rb:3", "has": "create_table :delayed_jobs"}, {"at": "config/initializers/delayed_job.rb:16", "has": "class Delayed::Job"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | Runs the RSpec and Capybara test matrix against MySQL 8.4 and PostgreSQL, publishes octocov coverage, and builds multi-arch Docker images to GHCR. | .github/workflows/ci.yml, .octocov.yml | `[{"at": ".github/workflows/ci.yml:18", "has": "run-tests:"}, {"at": ".github/workflows/ci.yml:176", "has": "build-docker-images:"}]` |  |  |  |  |  |  |
| Container downloads job | lavoro a orario |  | Repository automation | Github Actions | Daily scheduled workflow collecting container download counts from GHCR and Docker Hub and committing updated statistics to the container-stats branch. | .github/workflows/container-downloads.yml, lib/container_downloads.rb, lib/tasks/stats.rake | `[{"at": ".github/workflows/container-downloads.yml:5", "has": "cron: \"50 17 * * *\""}, {"at": "lib/container_downloads.rb:10", "has": "module ContainerDownloads"}]` |  |  |  |  |  |  |
| Docker release workflow | altro |  | Repository automation | Github Actions | Runs external huginn_docker_specs against the release commit's Docker images and applies version and latest tags to the multi-arch GHCR and Docker Hub manifests. | .github/workflows/docker-tag.yml | `[{"at": ".github/workflows/docker-tag.yml:148", "has": "$IMAGE:$SHA"}]` |  |  |  |  |  |  |
| Lockfile maintenance job | lavoro a orario |  | Repository automation | Github Actions | Weekly scheduled lockfile maintenance and automated dependency-update verification workflows. | .github/workflows/lockfile-maintenance.yml, .github/workflows/actions-lock.yml, .github/workflows/actions.lock, .github/workflows/renovate_bundle_install_ruby.yml, .github/renovate.json5, .github/mergify.yml | `[{"at": ".github/workflows/lockfile-maintenance.yml:5", "has": "cron: \"0 0 * * 5\""}, {"at": ".github/workflows/actions-lock.yml:29", "has": "gh actions-lock --verify"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | An unauthenticated person visiting the landing page, signing in, registering, or downloading a public Scenario export. |  | `[{"at": "app/views/home/_signed_out_index.html.erb:6", "has": "Your agents are standing by"}]` |  | app/views/home/_signed_out_index.html.erb:6, app/views/devise/sessions/new.html.erb:7 |  |  |  |  |
| Signed-in user | attore | external |  |  | An authenticated Huginn user creating and running Agents, inspecting Events, organizing Scenarios, and managing Credentials and OAuth Services. |  | `[{"at": "app/views/layouts/_navigation.html.erb:13", "has": "if user_signed_in?"}]` |  | app/views/layouts/_navigation.html.erb:13, app/views/agents/index.html.erb:7 |  |  |  |  |
| Administrator | attore | external |  |  | A user with admin privileges who manages user accounts, impersonates users, and administers the Delayed::Job queue. |  | `[{"at": "app/controllers/application_controller.rb:26", "has": "current_user.admin?"}]` |  | app/controllers/application_controller.rb:25, app/controllers/admin/users_controller.rb:2, app/controllers/jobs_controller.rb:2 |  |  |  |  |
| Developer | attore | external |  |  | A developer or operator installing dependencies, migrating and seeding the database, running specs, or starting Huginn locally or in containers. |  | `[{"at": "README.md:74", "has": "bundle exec foreman start"}]` |  | README.md:72, Procfile:6 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser rendering Huginn's HTML/JavaScript screens, polling worker status, and holding the session cookie. |  | `[{"at": "app/views/layouts/application.html.erb:5", "has": "width=device-width"}, {"at": "spec/capybara_helper.rb:36", "has": "huginn_selenium_chrome_headless"}]` |  | app/views/layouts/application.html.erb:5, spec/capybara_helper.rb:36 |  |  |  |  |
| Mysql | database | external |  |  | Default relational database backend storing all Huginn tables and the delayed_jobs queue. |  | `[{"at": "config/database.yml:2", "has": "\"mysql2\""}, {"at": "Gemfile:210", "has": "gem 'mysql2'"}]` |  | config/database.yml:2, Gemfile:210, docker/single-process/docker-compose.yml:9 | mysql | provider | primary relational database | ActiveRecord mysql2 TCP or Unix socket connection |
| Postgres | database | external |  |  | Alternative PostgreSQL relational database backend, selected via DATABASE_ADAPTER=postgresql or on Heroku. |  | `[{"at": "Gemfile:206", "has": "gem 'pg'"}, {"at": "docker/single-process/postgresql.yml:9", "has": "image: postgres:18"}]` |  | Gemfile:206, docker/single-process/postgresql.yml:9, app.json:28 | postgresql | provider | alternative relational database | ActiveRecord pg TCP connection |
| SMTP mail server | servizio o API | external |  |  | Configured SMTP server (default smtp.gmail.com:587) delivering Agent emails, digest emails, and Devise account emails. |  | `[{"at": "config/initializers/action_mailer.rb:2", "has": "ENV['SMTP_SERVER']"}]` |  | config/initializers/action_mailer.rb:1, app/mailers/system_mailer.rb:4 |  | provider | outgoing e-mail delivery | SMTP protocol via ActionMailer |
| Nginx | gateway | external |  |  | Optional production reverse proxy forwarding HTTP/HTTPS requests to Puma over tmp/sockets/puma.sock. |  | `[{"at": "deployment/nginx/huginn:13", "has": "puma.sock"}]` |  | deployment/nginx/huginn:12, deployment/nginx/huginn-ssl:12 | nginx | provider | HTTP reverse proxy and static asset server | Unix domain socket proxy to Puma |
| Smokescreen egress proxy | gateway | external |  |  | Optional Stripe Smokescreen proxy bundled in Docker images to block outbound Agent requests to private and link-local networks. |  | `[{"at": "docker/scripts/smokescreen:7", "has": "exec smokescreen --listen-ip 127.0.0.1 --listen-port 4750"}, {"at": "lib/outbound_proxy.rb:49", "has": "Faraday.default_connection_options.proxy = proxy"}]` |  | docker/scripts/smokescreen:7, lib/outbound_proxy.rb:21 |  | provider | outbound HTTP egress filtering proxy | local HTTP proxy on 127.0.0.1:4750 via OUTBOUND_PROXY or AGENT_PROXY |
| Graphviz | servizio o API | external |  |  | External Graphviz dot executable invoked by DotHelper to render Agent event-flow diagrams as SVG. |  | `[{"at": "app/helpers/dot_helper.rb:30", "has": "IO.popen(%W[#{command} -Tsvg"}]` |  | app/helpers/dot_helper.rb:30, Aptfile:1 |  | provider | local SVG graph rendering binary | subprocess pipe to dot -Tsvg |
| Google Chart Tools | servizio o API | external |  |  | Fallback external chart rendering API used when Graphviz dot is not configured or unavailable. |  | `[{"at": "app/helpers/dot_helper.rb:11", "has": "https://chart.googleapis.com/chart"}]` |  | app/helpers/dot_helper.rb:11 |  | provider | fallback diagram image renderer | HTTP POST to chart.googleapis.com |
| OpenStreetMap | servizio o API | external |  |  | Default map tile provider loaded by Leaflet when rendering geolocated Events without a Google Maps key. |  | `[{"at": "app/assets/javascripts/location_map.js:68", "has": "https://tile.openstreetmap.org/{z}/{x}/{y}.png"}]` |  | app/assets/javascripts/location_map.js:68 |  | provider | map tile server for location events | tile images loaded in the browser by Leaflet |
| Google Maps | servizio o API | external |  |  | Optional Google Maps JavaScript API used instead of OpenStreetMap when a UserLocationAgent has an api_key. |  | `[{"at": "app/helpers/location_map_helper.rb:7", "has": "https://maps.googleapis.com/maps/api/js"}]` |  | app/helpers/location_map_helper.rb:7, app/assets/javascripts/location_map.js:22 | gcp.maps | provider | optional interactive map provider for location events | JavaScript SDK loaded by the browser when api_key is configured |
| Google reCAPTCHA | servizio o API | external |  |  | Optional reCAPTCHA verification service called by WebhookAgent before accepting incoming webhook payloads. |  | `[{"at": "app/models/agents/webhook_agent.rb:101", "has": "https://www.google.com/recaptcha/api/siteverify"}]` |  | app/models/agents/webhook_agent.rb:101 | google.recaptcha | provider | webhook bot verification | HTTP POST verification call |
| External webhook callers | servizio o API | external |  |  | Third-party services, clients, or feed readers calling Huginn's webhook, location, Twilio callback, DataOutputAgent, and LiquidOutputAgent endpoints. |  | `[{"at": "config/routes.rb:99", "has": "/users/:user_id/web_requests/:agent_id/:secret"}]` |  | config/routes.rb:99, app/controllers/web_requests_controller.rb:34 |  | piattaforma di integrazione | senders of inbound webhooks and consumers of Agent data outputs | inbound HTTP requests to secret-tokenized URLs |
| External websites and HTTP APIs | servizio o API | external |  |  | Arbitrary HTTP/HTTPS targets scraped by WebsiteAgent, polled by RssAgent/HttpStatusAgent, posted to by PostAgent/JavaScriptAgent, or fetched by ScenarioImport. |  | `[{"at": "app/models/agents/website_agent.rb:421", "has": "faraday.get(uri)"}, {"at": "app/models/agents/rss_agent.rb:166", "has": "faraday.get(url)"}]` |  | app/models/agents/website_agent.rb:421, app/models/agents/post_agent.rb:220, app/models/agents/rss_agent.rb:166, app/importers/scenario_import.rb:139 |  | piattaforma di integrazione | user-configured web pages, feeds, webhooks, and Scenario URLs | outbound HTTP/HTTPS requests via Faraday |
| Openai-compatible API | servizio o API | external |  |  | OpenAI (default https://api.openai.com/v1) or compatible endpoint used by OpenAI LLM, Image, Speech, and Video Generation Agents. |  | `[{"at": "app/concerns/openai_concern.rb:8", "has": "https://api.openai.com/v1/"}]` |  | app/concerns/openai_concern.rb:8, app/models/agents/openai_llm_agent.rb:109 | openai | piattaforma di integrazione | LLM, image, speech, and video generation API | REST API calls over Faraday |
| AWS S3 | database | external |  |  | Amazon S3 buckets monitored for changes or written to by S3Agent. |  | `[{"at": "app/models/agents/s3_agent.rb:200", "has": "Aws::S3::Client.new"}]` |  | app/models/agents/s3_agent.rb:200, Gemfile:70 | aws.s3 | piattaforma di integrazione | cloud object storage watched and written by S3Agent | AWS SDK API calls |
| Slack | servizio o API | external |  |  | Slack workspace incoming webhooks posted to by SlackAgent. |  | `[{"at": "app/models/agents/slack_agent.rb:68", "has": "Slack::Notifier.new"}]` |  | app/models/agents/slack_agent.rb:68, Gemfile:73 | slack | piattaforma di integrazione | team chat notifications | incoming webhook POST via slack-notifier |
| Telegram | servizio o API | external |  |  | Telegram Bot API receiving messages and media from TelegramAgent. |  | `[{"at": "app/models/agents/telegram_agent.rb:178", "has": "https://api.telegram.org/bot"}]` |  | app/models/agents/telegram_agent.rb:178, app/models/agents/telegram_agent.rb:147 | telegram | piattaforma di integrazione | bot messaging notifications | Telegram Bot HTTPS API via HTTMultiParty |
| Twilio | servizio o API | external |  |  | Twilio API used by TwilioAgent to send SMS/calls and TwilioReceiveTextAgent to receive SMS webhooks. |  | `[{"at": "app/models/agents/twilio_agent.rb:104", "has": "Twilio::REST::Client.new"}]` |  | app/models/agents/twilio_agent.rb:104, app/models/agents/twilio_receive_text_agent.rb:63 | twilio | piattaforma di integrazione | SMS and voice call delivery and inbound SMS webhooks | Twilio REST SDK and inbound webhooks |
| X (Twitter) | servizio o API | external |  |  | X/Twitter API connected via OmniAuth and queried or posted to by Twitter Agents. |  | `[{"at": "config/initializers/devise.rb:247", "has": "config.omniauth :twitter"}, {"at": "app/concerns/twitter_concern.rb:47", "has": "Twitter::REST::Client.new"}]` |  | config/initializers/devise.rb:247, app/concerns/twitter_concern.rb:47 | twitter | piattaforma di integrazione | social feed reading, publishing, and OAuth connection | OAuth 1.0a and REST API via twitter gem |
| Dropbox | servizio o API | external |  |  | Dropbox API connected via OmniAuth and queried by DropboxWatchAgent and DropboxFileUrlAgent. |  | `[{"at": "config/initializers/devise.rb:273", "has": "config.omniauth :dropbox"}, {"at": "lib/dropbox_api_client.rb:4", "has": "https://api.dropboxapi.com/2"}]` |  | config/initializers/devise.rb:273, lib/dropbox_api_client.rb:4 | dropbox | piattaforma di integrazione | cloud file watching and share link resolution | OAuth 2.0 and Dropbox REST API |
| Evernote | servizio o API | external |  |  | Evernote API connected via OmniAuth and accessed by EvernoteAgent. |  | `[{"at": "config/initializers/devise.rb:283", "has": "config.omniauth :evernote"}, {"at": "app/concerns/evernote_concern.rb:15", "has": "EvernoteOAuth::Client.new"}]` |  | config/initializers/devise.rb:283, app/concerns/evernote_concern.rb:15 | evernote | piattaforma di integrazione | note search and creation | OAuth and Evernote Thrift/OAuth client |
| Google OAuth | autenticazione | external |  |  | Google OAuth 2.0 provider issuing offline tokens used by ImapFolderAgent for Gmail XOAUTH2. |  | `[{"at": "config/initializers/devise.rb:290", "has": "config.omniauth :google_oauth2"}]` |  | config/initializers/devise.rb:290, app/concerns/google_oauth2_concern.rb:1 | google.oauth | piattaforma di integrazione | OAuth 2.0 authorization for Gmail IMAP access | OmniAuth OAuth 2.0 browser redirect and token refresh |
| Google Calendar | servizio o API | external |  |  | Google Calendar v3 API receiving calendar events created by GoogleCalendarPublishAgent. |  | `[{"at": "app/models/agents/google_calendar_publish_agent.rb:9", "has": "Google::Apis::CalendarV3"}]` |  | app/models/agents/google_calendar_publish_agent.rb:9, lib/google_calendar.rb:1 | google.calendar | piattaforma di integrazione | calendar event publishing | Google Calendar v3 API with service account credentials |
| Google Translate | servizio o API | external |  |  | Google Cloud Translate v2 API called by GoogleTranslationAgent. |  | `[{"at": "app/models/agents/google_translation_agent.rb:90", "has": "Google::Cloud::Translate::V2.new"}]` |  | app/models/agents/google_translation_agent.rb:90 | gcp.translate | piattaforma di integrazione | event text translation | Google Cloud Translate v2 API |
| Tumblr | servizio o API | external |  |  | Tumblr API connected via custom OmniAuth strategy and accessed by TumblrLikesAgent and TumblrPublishAgent. |  | `[{"at": "config/initializers/devise.rb:253", "has": "config.omniauth :'tumblr'"}]` |  | config/initializers/devise.rb:253, lib/tumblr_api_client.rb:1 |  | piattaforma di integrazione | blog likes reading and post publishing | OAuth 1.0a and Tumblr REST API |
| Threads | servizio o API | external |  |  | Meta Threads API connected via custom OmniAuth strategy and accessed by ThreadsUserAgent and ThreadsPublishAgent. |  | `[{"at": "config/initializers/devise.rb:305", "has": "config.omniauth :threads"}]` |  | config/initializers/devise.rb:305, lib/threads_api_client.rb:1 |  | piattaforma di integrazione | social posts reading and publishing | OAuth 2.0 and Threads Graph API |
| Raindrop.io | servizio o API | external |  |  | Raindrop.io API connected via custom OmniAuth strategy and accessed by RaindropBookmarksAgent and RaindropPublishAgent. |  | `[{"at": "config/initializers/devise.rb:311", "has": "config.omniauth :raindrop"}]` |  | config/initializers/devise.rb:311, lib/raindrop_api_client.rb:1 |  | piattaforma di integrazione | bookmark reading and publishing | OAuth 2.0 and Raindrop REST API |
| Jira | servizio o API | external |  |  | Jira REST API queried by JiraAgent for matching issues. |  | `[{"at": "app/models/agents/jira_agent.rb:125", "has": "HTTParty.get(url, options)"}]` |  | app/models/agents/jira_agent.rb:125 | atlassian.jira | piattaforma di integrazione | issue polling via JQL | HTTP GET calls via HTTParty |
| Pushover | servizio o API | external |  |  | Pushover Messages API receiving notifications from PushoverAgent. |  | `[{"at": "app/models/agents/pushover_agent.rb:8", "has": "https://api.pushover.net/1/messages.json"}]` |  | app/models/agents/pushover_agent.rb:8, app/models/agents/pushover_agent.rb:132 | pushover | piattaforma di integrazione | mobile push notifications | HTTP POST via HTTParty |
| Pushbullet | servizio o API | external |  |  | Pushbullet v2 API receiving push notifications from PushbulletAgent. |  | `[{"at": "app/models/agents/pushbullet_agent.rb:11", "has": "https://api.pushbullet.com/v2/"}]` |  | app/models/agents/pushbullet_agent.rb:11, app/models/agents/pushbullet_agent.rb:105 | pushbullet | piattaforma di integrazione | cross-device push notifications | REST API calls via HTTParty |
| AfterShip | servizio o API | external |  |  | AfterShip v4 tracking API polled by AftershipAgent. |  | `[{"at": "app/models/agents/aftership_agent.rb:113", "has": "https://api.aftership.com/v4/"}]` |  | app/models/agents/aftership_agent.rb:105, app/models/agents/aftership_agent.rb:113 | aftership | piattaforma di integrazione | shipment tracking status polling | REST API GET calls via HTTParty |
| Pirate Weather | servizio o API | external |  |  | Pirate Weather forecast API queried by WeatherAgent (included in the default seeded Scenario). |  | `[{"at": "app/models/agents/weather_agent.rb:136", "has": "ForecastIO.forecast("}]` |  | app/models/agents/weather_agent.rb:136, Gemfile:90 |  | piattaforma di integrazione | daily weather forecasts | HTTPS API via pirate_weather_forecast_ruby |
| IMAP mail server | servizio o API | external |  |  | External IMAP server monitored for incoming messages by ImapFolderAgent. |  | `[{"at": "app/models/agents/imap_folder_agent.rb:473", "has": "class Client < ::Net::IMAP"}]` |  | app/models/agents/imap_folder_agent.rb:376, app/models/agents/imap_folder_agent.rb:473 |  | piattaforma di integrazione | inbound mailbox polling | IMAP protocol via Net::IMAP with password or Gmail XOAUTH2 |
| MQTT broker | coda | external |  |  | External MQTT broker subscribed to and published to by MqttAgent. |  | `[{"at": "app/models/agents/mqtt_agent.rb:96", "has": "MQTT::Client.new"}]` |  | app/models/agents/mqtt_agent.rb:96, Gemfile:64 |  | piattaforma di integrazione | IoT pub/sub messaging | MQTT TCP/TLS protocol via mqtt gem |
| XMPP server | servizio o API | external |  |  | External Jabber/XMPP server monitored as a LongRunnable worker and messaged by JabberAgent. |  | `[{"at": "app/models/agents/jabber_agent.rb:87", "has": "Jabber::Client.new"}]` |  | app/models/agents/jabber_agent.rb:75, app/models/agents/jabber_agent.rb:87 |  | piattaforma di integrazione | chat room monitoring and messaging | persistent XMPP connection via xmpp4r |
| FTP server | servizio o API | external |  |  | External FTP server listed and uploaded to by FtpsiteAgent. |  | `[{"at": "app/models/agents/ftpsite_agent.rb:191", "has": "Net::FTP.new("}]` |  | app/models/agents/ftpsite_agent.rb:153, app/models/agents/ftpsite_agent.rb:191 |  | piattaforma di integrazione | remote file listing and upload | FTP protocol via Net::FTP |
| Github Actions | servizio o API | external |  |  | Runs the test matrix, Docker image builds, container download collection, and lockfile maintenance. |  | `[{"at": ".github/workflows/ci.yml:20", "has": "runs-on: ${{ matrix.os }}"}]` |  | .github/workflows/ci.yml:20, .github/workflows/container-downloads.yml:33 | github.actions | provider | CI, container release, and scheduled automation runner | GitHub Actions workflow YAML files |
| GitHub | servizio o API | external |  |  | Hosts the repository, GHCR container images (ghcr.io/huginn/huginn*), and GHCR package download pages. |  | `[{"at": ".github/workflows/ci.yml:198", "has": "DOCKER_IMAGE: ghcr.io/"}, {"at": "lib/container_downloads.rb:12", "has": "https://github.com/huginn/huginn/pkgs/container/huginn"}]` |  | .github/workflows/ci.yml:198, lib/container_downloads.rb:12 | github | provider | source host, GHCR container registry, and download stats source | git, Docker Buildx push to ghcr.io, and HTTPS scraping |
| Docker Hub | altro | external |  |  | Supplies golang, rubylang/ruby, mysql, and postgres base images and serves historical huginn pull counters. |  | `[{"at": "docker/multi-process/Dockerfile:7", "has": "FROM golang:1.27-alpine"}, {"at": "lib/container_downloads.rb:15", "has": "https://hub.docker.com/v2/namespaces/huginn/repositories/huginn"}]` |  | docker/multi-process/Dockerfile:7, docker/multi-process/Dockerfile:11, lib/container_downloads.rb:15 | docker-hub | provider | base container images and pull count stats source | Docker image pulls and Hub v2 API GET requests |
| Heroku | servizio o API | external |  |  | Optional PaaS deployment platform with Heroku-24 stack, buildpacks, and single-dyno Puma+worker launcher. |  | `[{"at": "app.json:30", "has": "\"stack\": \"heroku-24\""}]` |  | app.json:2, deployment/heroku/Procfile.heroku:4, bin/setup_heroku:14 | heroku | provider | optional PaaS hosting target | app.json manifest, Procfile.heroku, and bin/setup_heroku CLI |
| Renovate | servizio o API | external |  |  | Bot proposing dependency, Docker base image, and mise Ruby version updates. |  | `[{"at": ".github/workflows/renovate_bundle_install_ruby.yml:13", "has": "renovate[bot]"}]` |  | .github/renovate.json5:1, .github/workflows/renovate_bundle_install_ruby.yml:13 | renovate | provider | automated dependency and Ruby version updates | repository configuration file and automated pull requests |
| Mergify | servizio o API | external |  |  | Bot automatically merging dependency pull requests once CI passes. |  | `[{"at": ".github/mergify.yml:3", "has": "queue_rules:"}]` |  | .github/mergify.yml:1 | mergify | provider | automated pull request merging | repository rule file |
| RubyGems | servizio o API | external |  |  | Package registry supplying Ruby gems declared in Gemfile and vendored dotenv updates. |  | `[{"at": "Gemfile:1", "has": "https://rubygems.org"}]` |  | Gemfile:1, lib/tasks/vendor.rake:23 |  | provider | Ruby package registry | Bundler package resolution at install/build time |
| npm | servizio o API | external |  |  | Package registry supplying Font Awesome, esbuild, Leaflet, vanilla-jsoneditor, and whatwg-url-without-unicode. |  | `[{"at": "package-lock.json:17", "has": "https://registry.npmjs.org/"}]` |  | package-lock.json:17, .github/workflows/ci.yml:80 | npm | provider | JavaScript package registry | npm ci package installation at build/CI time |

## 4. Flows

### User sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and account screens, Authentication guard, User, Session cookie, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and account screens | Log in form submission on GET/POST /users/sign_in |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | authenticated session stored in browser cookie |
| shown value | Home | signed-in dashboard rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and account screens | login identifier and password submission | attiva | app/views/devise/sessions/new.html.erb:38 | submit "Log in" |
| 2 | Sign-in and account screens | Authentication guard | POST /users/sign_in credentials | chiama | config/routes.rb:103 | devise_for :users |
| 3 | User | Authentication guard | user account matched by username or email and password hash | legge | app/models/user.rb:43 | find_first_by_auth_conditions |
| 4 | Authentication guard | Session cookie | authenticated Warden session | scrive | config/initializers/session_store.rb:3 | session_store :cookie_store |
| 5 | Authentication guard | Home | redirect to signed-in home page | chiama | app/controllers/home_controller.rb:6 | def index |

### User registration and default scenario import

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and account screens, User, Scenario importer and exporter, Scenario, Agent, System mailer, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and account screens | Sign up form submission on POST /users |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | new user persisted |
| state change | Scenario | default Scenario created when IMPORT_DEFAULT_SCENARIO_FOR_ALL_USERS is true |
| state change | Agent | starter Agents created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and account screens | registration form with username, email, password, and invitation code | attiva | app/views/devise/registrations/new.html.erb:52 | submit "Sign up" |
| 2 | Sign-in and account screens | User | new user account validated against INVITATION_CODES | scrive | app/models/user.rb:8 | INVITATION_CODES |
| 3 | Sign-in and account screens | Scenario importer and exporter | after_action default scenario import for persisted user | chiama | app/controllers/users/registrations_controller.rb:8 | DefaultScenarioImporter.import(@user) |
| 4 | Scenario importer and exporter | Scenario | default scenario record created from data/default_scenario.json | scrive | app/importers/default_scenario_importer.rb:11 | default_scenario.json |
| 5 | Scenario importer and exporter | Agent | starter agents created for the new user | scrive | app/importers/default_scenario_importer.rb:19 | scenario_import.import |
| 6 | Sign-in and account screens | System mailer | optional confirmation email when REQUIRE_CONFIRMED_EMAIL is true | chiama | app/models/user.rb:6 | REQUIRE_CONFIRMED_EMAIL |
| 7 | System mailer | SMTP mail server | Devise confirmation email | chiama | config/initializers/action_mailer.rb:1 | ActionMailer::Base.smtp_settings |

### OAuth service connection

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Services, OAuth callback endpoint, X (Twitter), Dropbox, Evernote, Google OAuth, Tumblr, Threads, Raindrop.io, Connected service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Services | OAuth provider connect or Reauthorize button |
| rotta | OAuth callback endpoint | GET/POST /auth/:provider/callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Connected service | OAuth tokens created or updated for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Services | click to connect or reauthorize an OAuth service | attiva | app/views/services/index.html.erb:77 | user_omniauth_authorize_path |
| 2 | Services | OAuth callback endpoint | POST /auth/:provider authorization start | chiama | config/initializers/devise.rb:336 | config.omniauth_path_prefix = "/auth" |
| 3 | OAuth callback endpoint | X (Twitter) | OAuth 1.0a authorization redirect | chiama | config/initializers/devise.rb:247 | config.omniauth :twitter |
| 4 | OAuth callback endpoint | Dropbox | OAuth 2.0 authorization redirect | chiama | config/initializers/devise.rb:273 | config.omniauth :dropbox |
| 5 | OAuth callback endpoint | Evernote | OAuth authorization redirect | chiama | config/initializers/devise.rb:283 | config.omniauth :evernote |
| 6 | OAuth callback endpoint | Google OAuth | OAuth 2.0 authorization redirect | chiama | config/initializers/devise.rb:290 | config.omniauth :google_oauth2 |
| 7 | OAuth callback endpoint | Tumblr | OAuth 1.0a authorization redirect | chiama | config/initializers/devise.rb:253 | config.omniauth :'tumblr' |
| 8 | OAuth callback endpoint | Threads | OAuth 2.0 authorization redirect | chiama | config/initializers/devise.rb:305 | config.omniauth :threads |
| 9 | OAuth callback endpoint | Raindrop.io | OAuth 2.0 authorization redirect | chiama | config/initializers/devise.rb:311 | config.omniauth :raindrop |
| 10 | OAuth callback endpoint | Connected service | access token, secret, refresh token, and user identity | scrive | app/controllers/omniauth_callbacks_controller.rb:9 | service.save |

### Agent creation and configuration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Agents, Agent, Link, Scenario, Built-in agents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agents | New Agent and Edit Agent forms (POST /agents, PATCH/PUT /agents/:id) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Agent | Agent saved with validated options |
| state change | Link | event and control links updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Agents | agent type selection, options JSON, schedule, sources, and receivers | attiva | app/views/agents/_form.html.erb:13 | form_for(@agent |
| 2 | Agents | Built-in agents | AJAX type details, option validation, autocomplete, and dry-run requests | chiama | app/assets/javascripts/pages/agent-edit-page.js:133 | /agents/type_details |
| 3 | Agents | Agent | new or updated Agent record | scrive | app/controllers/agents_controller.rb:186 | if @agent.save |
| 4 | Agents | Link | source, receiver, controller, and control_target links | scrive | app/controllers/application_controller.rb:75 | source_ids: [] |
| 5 | Agents | Scenario | scenario membership associations | scrive | app/controllers/application_controller.rb:75 | scenario_ids: [] |

### Agent dry run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Agents, Agent, Event, Built-in agents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agents | Dry Run modal submission (POST /agents/:agent_id/dry_runs or POST /dry_runs) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Agents | simulated events, memory diff, and log output displayed without persisting |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Agents | click Dry Run with optional sample event payload | attiva | app/views/agents/_action_menu.html.erb:12 | agent_dry_runs_path(agent) |
| 2 | Agent | Agents | existing agent definition when dry-running a saved agent | legge | app/controllers/agents/dry_runs_controller.rb:20 | current_user.agents.find_by(id: params[:agent_id]) |
| 3 | Event | Agents | recent source events offered as sample inputs | legge | app/controllers/agents/dry_runs_controller.rb:5 | def index |
| 4 | Agents | Built-in agents | rolled-back dry_run! invocation capturing emitted events, memory, and logs | chiama | app/controllers/agents/dry_runs_controller.rb:41 | agent.dry_run!(event) |

### Manual agent check and event re-emission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Agents, Events, Event, Delayed job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agents | Run / Re-emit all events actions |
| controllo dell'interfaccia | Events | Re-emit single event action (POST /events/:id/reemit) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Delayed job | background check or bulk reemit job queued |
| state change | Event | new Event inserted for downstream propagation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Agents | click Run, Run event propagation, or Re-emit all events | attiva | app/views/agents/_action_menu.html.erb:6 | run_agent_path(agent |
| 2 | Agents | Delayed job | enqueued AgentCheckJob or AgentReemitJob | scrive | app/controllers/agents_controller.rb:69 | Agent.async_check(@agent.id) |
| 3 | Signed-in user | Events | click Re-emit on a single Event | attiva | app/views/events/index.html.erb:40 | reemit_event_path(event) |
| 4 | Events | Event | duplicate Event created from existing payload | scrive | app/controllers/events_controller.rb:31 | @event.reemit! |

### Scheduled agent execution and event propagation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Huginn scheduler, Delayed job, Delayed job worker, Agent, Link, Built-in agents, Event, Agent log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Huginn scheduler | Rufus::Scheduler repeating intervals (1m..7d), hourly crons, and 1-minute propagation tick |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Event | new Events persisted and queued for downstream receiver Agents |
| state change | Agent | Agent memory and check/receive timestamps updated |
| state change | Agent log | Agent execution logs recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Huginn scheduler | Delayed job | scheduled AgentRunScheduleJob and 1-minute AgentPropagateJob entries | scrive | lib/huginn_scheduler.rb:166 | AgentRunScheduleJob.perform_later(time) |
| 2 | Delayed job | Delayed job worker | reserved queued jobs | legge | lib/delayed_job_worker.rb:6 | Delayed::Worker.new |
| 3 | Agent | Delayed job worker | active agents matching schedule or linked receivers | legge | app/jobs/agent_check_job.rb:4 | Agent.with_execution_lock(agent_id) |
| 4 | Link | Delayed job worker | source-to-receiver event edges for propagation | legge | app/models/agent.rb:455 | JOIN links ON (links.receiver_id = agents.id) |
| 5 | Delayed job worker | Built-in agents | agent.check or agent.receive(events) invocation under advisory lock | chiama | app/jobs/agent_receive_job.rb:8 | agent.receive( |
| 6 | Built-in agents | Event | newly emitted Events with optional immediate propagation | scrive | app/models/agent.rb:159 | def create_event |
| 7 | Built-in agents | Agent | updated memory, last_check_at, and last_receive_at timestamps | scrive | app/jobs/agent_check_job.rb:9 | agent.save! |
| 8 | Built-in agents | Agent log | execution log and error messages | scrive | app/models/agent_log.rb:15 | def self.log_for_agent |

### Agent diagram rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Agent event flow diagram, Agent, Link, Graphviz, Google Chart Tools |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Agent event flow diagram | GET /diagram or GET /scenarios/:scenario_id/diagram |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Agent event flow diagram | interactive SVG or fallback image of Agent event flow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Agent event flow diagram | request to view global or scenario agent graph | attiva | app/views/diagrams/show.html.erb:25 | render_agents_diagram |
| 2 | Agent | Agent event flow diagram | user or scenario agents | legge | app/controllers/diagrams_controller.rb:7 | current_user.agents |
| 3 | Link | Agent event flow diagram | receiver and control_target edges | legge | app/controllers/diagrams_controller.rb:11 | includes(:receivers, :control_targets) |
| 4 | Agent event flow diagram | Graphviz | DOT graph source piped to local dot binary | chiama | app/helpers/dot_helper.rb:30 | IO.popen(%W[#{command} -Tsvg |
| 5 | Agent event flow diagram | Google Chart Tools | fallback DOT graph POST when dot is unavailable | chiama | app/helpers/dot_helper.rb:11 | https://chart.googleapis.com/chart |

### Location event map display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Events, Event, OpenStreetMap, Google Maps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Events | GET /events/:id for a geolocated Event |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Events | interactive location map rendered in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Events | open a geolocated Event detail page | attiva | app/views/events/show.html.erb:25 | location_map_head_tags |
| 2 | Event | Events | latitude, longitude, radius, course, and speed | legge | app/controllers/events_controller.rb:18 | def show |
| 3 | Events | OpenStreetMap | Leaflet map tile requests when no Google Maps key is set | usa | app/assets/javascripts/location_map.js:68 | https://tile.openstreetmap.org/{z}/{x}/{y}.png |
| 4 | Events | Google Maps | Google Maps JS SDK loaded when UserLocationAgent has api_key | usa | app/helpers/location_map_helper.rb:7 | https://maps.googleapis.com/maps/api/js |

### Scenario export and import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Visitor, Scenarios, Scenario importer and exporter, Scenario, Agent, Link, External websites and HTTP APIs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Scenarios | GET /scenarios/:id/export |
| controllo dell'interfaccia | Scenarios | Import Scenario wizard (POST /scenarios/scenario_imports) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Scenarios | downloadable Scenario JSON attachment |
| state change | Scenario | Scenario, Agents, and Links created or updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Scenarios | request to export a public Scenario JSON | attiva | app/controllers/scenarios_controller.rb:48 | def export |
| 2 | Signed-in user | Scenarios | submit Scenario JSON file, pasted data, or remote URL to import | attiva | app/views/scenario_imports/_step_one.html.erb:28 | Start Import |
| 3 | Scenario | Scenario importer and exporter | Scenario metadata and member Agents for export | legge | app/controllers/scenarios_controller.rb:52 | AgentsExporter.new |
| 4 | Scenarios | Scenario importer and exporter | import confirmation and merge choices | chiama | app/controllers/scenario_imports_controller.rb:10 | @scenario_import.import |
| 5 | Scenario importer and exporter | External websites and HTTP APIs | HTTP GET for a remote Scenario JSON URL | chiama | app/importers/scenario_import.rb:139 | Faraday.new( |
| 6 | Scenario importer and exporter | Scenario | created or updated Scenario and memberships | scrive | app/importers/scenario_import.rb:59 | def import |
| 7 | Scenario importer and exporter | Agent | imported or merged Agents | scrive | app/importers/scenario_import.rb:59 | def import |
| 8 | Scenario importer and exporter | Link | reconstructed source and control links between imported Agents | scrive | app/importers/scenario_import.rb:59 | def import |

### User credentials export and import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Credentials, User credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Credentials | Credentials CRUD and JSON upload forms on /user_credentials |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User credential | credentials created, updated, imported, or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Credentials | create, edit, export JSON, or upload credentials JSON file | attiva | app/views/user_credentials/index.html.erb:50 | import_user_credentials_path |
| 2 | User credential | Credentials | user credentials listed or downloaded as JSON | legge | app/controllers/user_credentials_controller.rb:4 | def index |
| 3 | Credentials | User credential | persisted or bulk-imported credential records | scrive | app/controllers/user_credentials_controller.rb:26 | new_credentials.map(&:save) |

### Inbound agent web request and webhook

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | External webhook callers, Agent web requests endpoint, Agent, Built-in agents, Google reCAPTCHA, Event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Agent web requests endpoint | GET/POST/PUT/DELETE /users/:user_id/web_requests/:agent_id/:secret and legacy webhook/location routes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Event | inbound webhook or location Event persisted |
| returned value | Agent web requests endpoint | CSP-sandboxed HTTP response returned to caller |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External webhook callers | Agent web requests endpoint | HTTP request with user_id, agent_id, and secret token | chiama | config/routes.rb:99 | web_requests#handle_request |
| 2 | Agent | Agent web requests endpoint | target Agent resolved for user_id and agent_id | legge | app/controllers/web_requests_controller.rb:38 | user.agents.find_by_id |
| 3 | Agent web requests endpoint | Built-in agents | trigger_web_request dispatched to WebhookAgent, DataOutputAgent, LiquidOutputAgent, Twilio, or UserLocationAgent | chiama | app/controllers/web_requests_controller.rb:41 | agent.trigger_web_request(request) |
| 4 | Built-in agents | Google reCAPTCHA | optional recaptcha response token verification | chiama | app/models/agents/webhook_agent.rb:101 | recaptcha/api/siteverify |
| 5 | Built-in agents | Event | event created from incoming webhook or location payload | scrive | app/models/agents/webhook_agent.rb:60 | def receive_web_request |
| 6 | Agent web requests endpoint | External webhook callers | sandboxed JSON, RSS/Atom, Liquid, or text HTTP response | trasferisce | app/controllers/web_requests_controller.rb:77 | render plain: content |

### Outbound HTTP scraping, feeds, and AI API calls

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Built-in agents, Smokescreen egress proxy, External websites and HTTP APIs, Openai-compatible API, Pirate Weather, Google Calendar, Google Translate, Jira, AfterShip, AWS S3, Compiled URL polyfill, User credential, Connected service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Built-in agents | Agent check or receive execution targeting external HTTP/SaaS services |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | External websites and HTTP APIs | external resources fetched or updated by Agents |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User credential | Built-in agents | API keys and secrets interpolated via Liquid credential tags | legge | app/concerns/liquid_interpolatable.rb:423 | context.registers[:agent].credential(@credential_name) |
| 2 | Connected service | Built-in agents | OAuth access tokens for connected services | legge | app/concerns/oauthable.rb:1 | module Oauthable |
| 3 | Compiled URL polyfill | Built-in agents | WHATWG URL polyfill loaded into JavaScriptAgent V8 runtime | legge | app/models/agents/java_script_agent.rb:17 | URL_POLYFILL_PATH |
| 4 | Built-in agents | Smokescreen egress proxy | outbound HTTP(S) traffic routed through OUTBOUND_PROXY or AGENT_PROXY when enabled | chiama | lib/outbound_proxy.rb:49 | Faraday.default_connection_options.proxy = proxy |
| 5 | Built-in agents | External websites and HTTP APIs | HTTP scraping, RSS/Atom fetches, webhook POSTs, and JS fetch calls | chiama | app/models/agents/website_agent.rb:421 | faraday.get(uri) |
| 6 | Built-in agents | Openai-compatible API | chat completions, image, speech, and video API calls | chiama | app/models/agents/openai_llm_agent.rb:109 | openai_request(:post, 'chat/completions' |
| 7 | Built-in agents | Pirate Weather | daily forecast requests by latitude and longitude | chiama | app/models/agents/weather_agent.rb:136 | ForecastIO.forecast( |
| 8 | Built-in agents | Google Calendar | calendar event creation via Google Calendar v3 API | chiama | app/models/agents/google_calendar_publish_agent.rb:123 | calendar.publish_as( |
| 9 | Built-in agents | Google Translate | text translation API requests | chiama | app/models/agents/google_translation_agent.rb:90 | Google::Cloud::Translate::V2.new |
| 10 | Built-in agents | Jira | JQL issue search requests | chiama | app/models/agents/jira_agent.rb:125 | HTTParty.get(url, options) |
| 11 | Built-in agents | AfterShip | shipment tracking status requests | chiama | app/models/agents/aftership_agent.rb:105 | HTTParty.get(event_url, request_options) |
| 12 | Built-in agents | AWS S3 | bucket listing, reading, and object uploads | chiama | app/models/agents/s3_agent.rb:200 | Aws::S3::Client.new |

### Social, cloud file, and protocol integrations

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Agent runner, Built-in agents, Connected service, X (Twitter), Dropbox, Evernote, Tumblr, Threads, Raindrop.io, IMAP mail server, MQTT broker, XMPP server, FTP server, Local watched files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Agent runner | LongRunnable startup for JabberAgent and LocalFileAgent |
| messaggio | Built-in agents | Scheduled check or event receive on social, storage, and protocol Agents |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Built-in agents | events emitted from external feeds/brokers or actions published to external platforms |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Agent runner | Built-in agents | long-running JabberAgent and LocalFileAgent worker threads | attiva | lib/agent_runner.rb:120 | Agents::JabberAgent |
| 2 | Connected service | Built-in agents | OAuth credentials for X, Dropbox, Evernote, Google, Tumblr, Threads, and Raindrop | legge | app/models/service.rb:47 | def refresh_token! |
| 3 | Built-in agents | X (Twitter) | timeline/search polling and tweet publishing | chiama | app/concerns/twitter_concern.rb:47 | Twitter::REST::Client.new |
| 4 | Built-in agents | Dropbox | directory listing and share URL requests | chiama | app/models/agents/dropbox_watch_agent.rb:60 | dropbox.ls( |
| 5 | Built-in agents | Evernote | note search and note creation | chiama | app/concerns/evernote_concern.rb:15 | EvernoteOAuth::Client.new |
| 6 | Built-in agents | Tumblr | likes polling and post publishing | chiama | app/concerns/tumblr_concern.rb:30 | TumblrApiClient.new |
| 7 | Built-in agents | Threads | user post reading and publishing | chiama | app/concerns/threads_concern.rb:73 | ThreadsApiClient.new |
| 8 | Built-in agents | Raindrop.io | bookmark polling and creation | chiama | app/concerns/raindrop_concern.rb:50 | RaindropApiClient.new |
| 9 | Built-in agents | IMAP mail server | IMAP folder polling and search | chiama | app/models/agents/imap_folder_agent.rb:376 | imap.select( |
| 10 | Built-in agents | MQTT broker | MQTT topic subscribe and publish | chiama | app/models/agents/mqtt_agent.rb:96 | MQTT::Client.new |
| 11 | Built-in agents | XMPP server | XMPP chat receive and send | chiama | app/models/agents/jabber_agent.rb:75 | Jabber::Message.new |
| 12 | Built-in agents | FTP server | FTP directory listing and file upload | chiama | app/models/agents/ftpsite_agent.rb:153 | ftp.storbinary( |
| 13 | Local watched files | Built-in agents | filesystem change events and file reads when enabled | legge | app/models/agents/local_file_agent.rb:162 | Listen.to(path |

### Outbound notifications and email delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Built-in agents, System mailer, SMTP mail server, Slack, Telegram, Twilio, Pushover, Pushbullet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Built-in agents | Notification Agent check or receive processing incoming Events |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SMTP mail server | email delivered |
| state change | Slack | Slack notification posted |
| state change | Telegram | Telegram message sent |
| state change | Twilio | SMS or voice call initiated |
| state change | Pushover | Pushover alert delivered |
| state change | Pushbullet | Pushbullet push delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Built-in agents | System mailer | single or digest email message from EmailAgent or EmailDigestAgent | chiama | app/models/agents/email_agent.rb:51 | SystemMailer.send_message( |
| 2 | System mailer | SMTP mail server | rendered HTML/text email via SMTP | chiama | app/mailers/system_mailer.rb:12 | mail(mail_options) |
| 3 | Built-in agents | Slack | formatted channel message via webhook | chiama | app/models/agents/slack_agent.rb:68 | Slack::Notifier.new |
| 4 | Built-in agents | Telegram | bot message or media POST | chiama | app/models/agents/telegram_agent.rb:147 | HTTMultiParty.post telegram_bot_uri |
| 5 | Built-in agents | Twilio | SMS message or voice call request | chiama | app/models/agents/twilio_agent.rb:104 | Twilio::REST::Client.new |
| 6 | Built-in agents | Pushover | push notification POST | chiama | app/models/agents/pushover_agent.rb:132 | HTTParty.post(API_URL |
| 7 | Built-in agents | Pushbullet | push notification POST | chiama | app/models/agents/pushbullet_agent.rb:91 | request(:post, 'pushes' |

### User account administration and impersonation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Authentication guard, Users administration, User, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users administration | Admin user table actions (create, edit, activate, deactivate, delete, Become User, Switch Back) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | target user created, modified, activated/deactivated, or deleted |
| state change | Session cookie | active session switched to target user or back to admin |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Authentication guard | request to /admin/users routes | attiva | app/controllers/admin/users_controller.rb:2 | before_action :authenticate_admin! |
| 2 | Authentication guard | Users administration | authorized admin request | chiama | app/controllers/application_controller.rb:25 | def authenticate_admin! |
| 3 | User | Users administration | paginated list of all users | legge | app/controllers/admin/users_controller.rb:9 | User.reorder( |
| 4 | Users administration | User | user creation, edits, activation, deactivation, or deletion | scrive | app/controllers/admin/users_controller.rb:65 | @user.deactivate! |
| 5 | Users administration | Session cookie | original_admin_user_id saved on switch_to_user and restored on switch_back | scrive | app/controllers/admin/users_controller.rb:88 | session[:original_admin_user_id] = old_user.id |

### Background job queue administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Authentication guard, Background jobs, Delayed job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Background jobs | Jobs queue actions on /jobs (Run now, Retry Queued, Delete, Remove Failed, Remove All) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Delayed job | queued or failed job rows updated or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Authentication guard | request to /jobs routes | attiva | app/controllers/jobs_controller.rb:2 | before_action :authenticate_admin! |
| 2 | Authentication guard | Background jobs | authorized admin request | chiama | app/controllers/jobs_controller.rb:4 | def index |
| 3 | Delayed job | Background jobs | ordered list of queued and failed jobs | legge | app/controllers/jobs_controller.rb:5 | Delayed::Job.order( |
| 4 | Background jobs | Delayed job | run-now update, retry_queued, delete, destroy_failed, or destroy_all | scrive | app/controllers/jobs_controller.rb:39 | @job.update!(attributes) |

### Expired event and failed job cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Huginn scheduler, Delayed job, Delayed job worker, Event, Agent |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Huginn scheduler | EVENT_EXPIRATION_CHECK (default 6h) and 1h cleanup schedules |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Event | expired Events removed |
| state change | Delayed job | old failed jobs pruned |
| state change | Agent | events_count synchronized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Huginn scheduler | Delayed job | periodic AgentCleanupExpiredJob enqueue and hourly pruning of failed jobs beyond FAILED_JOBS_TO_KEEP | scrive | lib/huginn_scheduler.rb:185 | AgentCleanupExpiredJob.perform_later |
| 2 | Delayed job | Delayed job worker | AgentCleanupExpiredJob execution | legge | app/jobs/agent_cleanup_expired_job.rb:4 | def perform |
| 3 | Delayed job worker | Event | deletion of expired events | scrive | app/models/event.rb:87 | Event.to_expire.delete_all |
| 4 | Delayed job worker | Agent | recalculation of events_count cache column | scrive | app/models/event.rb:88 | events_count = (select count(*) from events |

### Navigation bar worker status polling

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Signed-in user, Worker status endpoint, Delayed job, Event, Background jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Worker status endpoint | 2000ms browser polling timer in worker-checker.js |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Worker status endpoint | JSON job and event counters updating navigation badges |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Worker status endpoint | periodic GET /worker_status every 2 seconds while signed in | attiva | app/assets/javascripts/components/worker-checker.js:8 | $.getJSON("/worker_status" |
| 2 | Delayed job | Worker status endpoint | pending, awaiting_retry, and recent_failures counts | legge | app/controllers/worker_status_controller.rb:23 | Delayed::Job.pending |
| 3 | Event | Worker status endpoint | new event count and id range since previous poll | legge | app/controllers/worker_status_controller.rb:11 | MIN(id) AS min_id |
| 4 | Worker status endpoint | Background jobs | AJAX reload of /jobs table when job counts change on /jobs | chiama | app/assets/javascripts/components/worker-checker.js:77 | $.get("/jobs" |

### Application boot, database seeding, and asset build

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, devops |
| nodes | Developer, Web app, Agent runner, Environment file, Local secret file, URL polyfill bundle, Compiled URL polyfill, Relational database, Mysql, Postgres, Nginx, Heroku, RubyGems, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | Foreman, Puma, Docker init, or Heroku boot |
| comando | URL polyfill bundle | npm run build or rake assets:precompile |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Compiled URL polyfill | tmp/build/url-polyfill.js built |
| state change | Relational database | schema migrated and default admin seeded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Web app | bundle install, db:create/migrate/seed, and foreman start or Puma start | attiva | Procfile:6 | bundle exec puma -C config/puma.rb |
| 2 | Developer | Agent runner | worker process launch via bin/threaded.rb or bin/agent_runner.rb | attiva | Procfile:7 | bundle exec rails runner bin/threaded.rb |
| 3 | Web app | RubyGems | Bundler gem installation | usa | Gemfile:1 | https://rubygems.org |
| 4 | URL polyfill bundle | npm | npm ci package installation | usa | .github/workflows/ci.yml:80 | npm ci |
| 5 | URL polyfill bundle | Compiled URL polyfill | esbuild bundle written to tmp/build/url-polyfill.js | scrive | package.json:11 | --outfile=tmp/build/url-polyfill.js |
| 6 | Environment file | Web app | configuration variables loaded via vendored dotenv | legge | lib/gemfile_helper.rb:25 | Dotenv.load( |
| 7 | Web app | Local secret file | fallback secret_key_base persisted in dev/test when unset | scrive | config/application.rb:44 | local_secret_path.binwrite |
| 8 | Web app | Relational database | ActiveRecord schema migrations and initial admin/scenario seeding | scrive | db/seeds/seeder.rb:18 | user.save! |
| 9 | Relational database | Mysql | SQL connection when DATABASE_ADAPTER is mysql2 | usa | config/database.yml:2 | "mysql2" |
| 10 | Relational database | Postgres | SQL connection when DATABASE_ADAPTER is postgresql | usa | Gemfile:206 | gem 'pg' |
| 11 | Nginx | Web app | reverse-proxied HTTP traffic over Unix socket in manual production deployments | chiama | deployment/nginx/huginn:54 | proxy_pass http://huginn |
| 12 | Heroku | Web app | single-dyno Puma plus threaded worker boot on Heroku | attiva | deployment/heroku/Procfile.heroku:4 | deployment/heroku/puma.rb |

### CI testing, Docker image builds, and repository automation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI workflow, Test suite, Deployment and containers, Docker release workflow, Container downloads job, Lockfile maintenance job, Github Actions, GitHub, Docker Hub, Renovate, Mergify |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | push to master, pull_request, or workflow_dispatch |
| evento del repository | Docker release workflow | push of v* release tag or workflow_dispatch |
| orario | Container downloads job | daily 17:50 UTC cron |
| orario | Lockfile maintenance job | weekly Friday 00:00 UTC cron |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | multi-arch GHCR images tagged, coverage badge and container-stats branch updated |
| state change | Docker Hub | multi-arch Docker Hub images pushed and tagged for releases |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI workflow | push to master or pull request | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | CI workflow | Test suite | bundle exec rake RSpec and Capybara suite against MySQL and Postgres | chiama | .github/workflows/ci.yml:86 | bundle exec rake |
| 3 | CI workflow | Deployment and containers | multi-arch Docker Buildx builds for multi-process and single-process images | chiama | .github/workflows/ci.yml:224 | docker/build-push-action |
| 4 | Deployment and containers | Docker Hub | golang and rubylang/ruby base image pulls | usa | docker/multi-process/Dockerfile:11 | FROM rubylang/ruby:4.0.10-noble |
| 5 | CI workflow | GitHub | pushed image digests to ghcr.io and updated coverage badge | scrive | .github/workflows/ci.yml:198 | DOCKER_IMAGE: ghcr.io/ |
| 6 | CI workflow | Docker Hub | pushed master and commit-SHA images to Docker Hub with OUTDATED_DOCKER_REGISTRY flag | scrive | .github/workflows/ci.yml:372 | docker buildx build |
| 7 | Developer | Docker release workflow | release tag push (v*) or manual workflow_dispatch | attiva | .github/workflows/docker-tag.yml:14 | - "v*" |
| 8 | Docker release workflow | GitHub | tagged multi-arch container manifests in GHCR | scrive | .github/workflows/docker-tag.yml:148 | $IMAGE:$SHA |
| 9 | Docker release workflow | Docker Hub | tagged multi-arch container manifests in Docker Hub | scrive | .github/workflows/docker-tag.yml:93 | - docker-hub |
| 10 | Github Actions | Container downloads job | daily cron schedule | attiva | .github/workflows/container-downloads.yml:5 | cron: "50 17 * * *" |
| 11 | Container downloads job | GitHub | GHCR download page scrapes and pushed container-stats branch commits | chiama | lib/container_downloads.rb:12 | https://github.com/huginn/huginn/pkgs/container/huginn |
| 12 | Container downloads job | Docker Hub | Docker Hub pull_count API queries | chiama | lib/container_downloads.rb:15 | https://hub.docker.com/v2/namespaces/huginn/repositories/huginn |
| 13 | Github Actions | Lockfile maintenance job | weekly Friday cron schedule | attiva | .github/workflows/lockfile-maintenance.yml:5 | cron: "0 0 * * 5" |
| 14 | Renovate | Lockfile maintenance job | automated Ruby version and dependency PRs | attiva | .github/workflows/renovate_bundle_install_ruby.yml:13 | renovate[bot] |
| 15 | Mergify | GitHub | automated PR merges after CI gate passes | chiama | .github/mergify.yml:3 | queue_rules: |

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
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | bundler | Gemfile | Gemfile.lock | ruby, erb, javascript, scss, html, yaml, shell, dockerfile, makefile | `[{"tool": "ruby", "version": ">=3.4.0", "declared_in": "Gemfile:3"}, {"tool": "ruby", "version": "4.0.10", "declared_in": "mise.toml:2"}, {"tool": "ruby", "version": "4.0.10", "declared_in": "Gemfile.lock:911"}, {"tool": "ruby", "version": "4.0.10", "declared_in": "docker/multi-process/Dockerfile:11"}, {"tool": "ruby", "version": "4.0.10", "declared_in": "docker/single-process/Dockerfile:11"}, {"tool": "ruby", "version": "4.0.10", "declared_in": ".github/workflows/container-downloads.yml:45"}, {"tool": "ruby", "version": "4.0.10", "declared_in": ".github/workflows/docker-tag.yml:59"}, {"tool": "ruby", "version": "4.0.9", "declared_in": ".github/workflows/lockfile-maintenance.yml:21"}, {"tool": "bundler", "version": "4.0.21", "declared_in": "Gemfile.lock:914"}, {"tool": "go", "version": "1.27", "declared_in": "docker/multi-process/Dockerfile:7"}, {"tool": "go", "version": "1.27", "declared_in": "docker/single-process/Dockerfile:7"}]` | ruby, rails, activerecord, activejob, actionmailer, puma, foreman, delayed_job, delayed_job_active_record, delayed_job_master, rufus-scheduler, devise, omniauth, dotenv, sprockets, sassc, terser, bootsnap, liquid, nokogiri, faraday, typhoeus, httparty, feedjira, mini_racer, kaminari, kramdown, mysql2, postgresql, rspec, capybara, selenium-webdriver, vcr, webmock, simplecov, rubocop, capistrano, letter_opener_web, bootstrap, jquery, ace, select2, d3, rickshaw, docker, docker-compose, supervisord, runit, smokescreen, nginx, graphviz, jq, mise, github.actions, heroku, openshift-s2i | `{"command": "bundle exec puma -C config/puma.rb", "declared_in": "Procfile:6", "port": 3000}` | `{"command": "bundle exec rake", "declared_in": ".github/workflows/ci.yml:86", "runner": "rspec"}` | Rails automation platform where users build agents that watch the web, create and consume events and act on them, with a web UI, a scheduler and background job workers. |
| huginn | module | library |  | no | . | npm | package.json | package-lock.json | javascript, json | `[{"tool": "npm", "version": "11.19.1", "declared_in": ".github/workflows/ci.yml:80"}, {"tool": "npm", "version": "11.19.1", "declared_in": "docker/multi-process/Dockerfile:54"}, {"tool": "npm", "version": "11.19.1", "declared_in": "docker/single-process/Dockerfile:51"}]` | javascript, esbuild, fontawesome, leaflet, vanilla-jsoneditor, whatwg-url |  |  | npm manifest of the front-end libraries served by the Rails assets and of the URL polyfill that esbuild bundles for the JavaScript agent. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| build-dependency | .@bundler | huginn | lib/tasks/javascript_agent.rake:4 | rake javascript_agent:build_url_polyfill (enhanced onto assets:precompile and spec) invokes npm run build |
| assets | .@bundler | huginn | app/models/agents/java_script_agent.rb:17 | JavaScriptAgent loads tmp/build/url-polyfill.js produced by esbuild from build/url-polyfill-entry.js |
| assets | .@bundler | huginn | config/initializers/assets.rb:13 | Sprockets appends node_modules/@fortawesome/fontawesome-free, vanilla-jsoneditor, and leaflet/dist |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | config/database.yml:2, Gemfile:210, docker/single-process/docker-compose.yml:9 | mysql | app/models/agent.rb::Agent, app/models/event.rb::Event, app/models/user.rb::User |  |
|  | database | Gemfile:206, docker/single-process/postgresql.yml:9, app.json:28 | postgresql | app/models/agent.rb::Agent, app/models/event.rb::Event, app/models/user.rb::User |  |
| SMTP mail server | servizio o API | config/initializers/action_mailer.rb:1, config/environments/production.rb:92 |  | app/mailers/system_mailer.rb::SystemMailer.send_message |  |
|  | gateway | deployment/nginx/huginn:12, deployment/nginx/huginn-ssl:12 | nginx |  |  |
| Smokescreen egress proxy | gateway | docker/scripts/smokescreen:7, lib/outbound_proxy.rb:21 |  | lib/outbound_proxy.rb::OutboundProxy.configure! |  |
| Graphviz | servizio o API | app/helpers/dot_helper.rb:28, Aptfile:1 |  | app/helpers/dot_helper.rb::DotHelper.dot_to_svg |  |
| Google Chart Tools | servizio o API | app/helpers/dot_helper.rb:11 |  | app/helpers/dot_helper.rb::DotHelper.render_agents_diagram | https://chart.googleapis.com/chart |
| OpenStreetMap | servizio o API | app/assets/javascripts/location_map.js:68 |  | app/assets/javascripts/location_map.js | https://tile.openstreetmap.org/{z}/{x}/{y}.png |
|  | servizio o API | app/helpers/location_map_helper.rb:7 | gcp.maps | app/helpers/location_map_helper.rb::LocationMapHelper.location_map_head_tags, app/assets/javascripts/location_map.js | https://maps.googleapis.com/maps/api/js |
|  | servizio o API | app/models/agents/webhook_agent.rb:101 | google.recaptcha | app/models/agents/webhook_agent.rb::WebhookAgent.receive_web_request | https://www.google.com/recaptcha/api/siteverify |
|  | servizio o API | app/concerns/openai_concern.rb:8 | openai | app/models/agents/openai_llm_agent.rb::OpenaiLlmAgent, app/models/agents/openai_image_generation_agent.rb::OpenaiImageGenerationAgent, app/models/agents/openai_speech_agent.rb::OpenaiSpeechAgent, app/models/agents/openai_video_generation_agent.rb::OpenaiVideoGenerationAgent | https://api.openai.com/v1/ |
|  | database | Gemfile:70, app/models/agents/s3_agent.rb:200 | aws.s3 | app/models/agents/s3_agent.rb::S3Agent |  |
|  | servizio o API | Gemfile:73, app/models/agents/slack_agent.rb:68 | slack | app/models/agents/slack_agent.rb::SlackAgent |  |
|  | servizio o API | app/models/agents/telegram_agent.rb:178 | telegram | app/models/agents/telegram_agent.rb::TelegramAgent | https://api.telegram.org |
|  | servizio o API | Gemfile:80, app/models/agents/twilio_agent.rb:104 | twilio | app/models/agents/twilio_agent.rb::TwilioAgent, app/models/agents/twilio_receive_text_agent.rb::TwilioReceiveTextAgent |  |
|  | servizio o API | Gemfile:83, config/initializers/devise.rb:247 | twitter | app/concerns/twitter_concern.rb::TwitterConcern, app/models/agents/twitter_user_agent.rb::TwitterUserAgent, app/models/agents/twitter_publish_agent.rb::TwitterPublishAgent |  |
|  | servizio o API | Gemfile:33, config/initializers/devise.rb:273, lib/dropbox_api_client.rb:4 | dropbox | app/models/agents/dropbox_watch_agent.rb::DropboxWatchAgent, app/models/agents/dropbox_file_url_agent.rb::DropboxFileUrlAgent | https://api.dropboxapi.com/2 |
|  | servizio o API | Gemfile:36, config/initializers/devise.rb:283 | evernote | app/models/agents/evernote_agent.rb::EvernoteAgent |  |
|  | autenticazione | Gemfile:52, config/initializers/devise.rb:290 | google.oauth | app/controllers/omniauth_callbacks_controller.rb::OmniauthCallbacksController, app/models/agents/imap_folder_agent.rb::ImapFolderAgent |  |
|  | servizio o API | Gemfile:44, app/models/agents/google_calendar_publish_agent.rb:9 | google.calendar | lib/google_calendar.rb::GoogleCalendar, app/models/agents/google_calendar_publish_agent.rb::GoogleCalendarPublishAgent |  |
|  | servizio o API | Gemfile:45, app/models/agents/google_translation_agent.rb:90 | gcp.translate | app/models/agents/google_translation_agent.rb::GoogleTranslationAgent |  |
| Tumblr | servizio o API | config/initializers/devise.rb:253, lib/tumblr_api_client.rb:9 |  | app/models/agents/tumblr_likes_agent.rb::TumblrLikesAgent, app/models/agents/tumblr_publish_agent.rb::TumblrPublishAgent | https://api.tumblr.com/ |
| Threads | servizio o API | config/initializers/devise.rb:305, lib/threads_api_client.rb:4 |  | app/models/agents/threads_user_agent.rb::ThreadsUserAgent, app/models/agents/threads_publish_agent.rb::ThreadsPublishAgent | https://graph.threads.net/ |
| Raindrop.io | servizio o API | config/initializers/devise.rb:311, lib/raindrop_api_client.rb:4 |  | app/models/agents/raindrop_bookmarks_agent.rb::RaindropBookmarksAgent, app/models/agents/raindrop_publish_agent.rb::RaindropPublishAgent | https://api.raindrop.io/rest/v1/ |
|  | servizio o API | app/models/agents/jira_agent.rb:47 | atlassian.jira | app/models/agents/jira_agent.rb::JiraAgent |  |
|  | servizio o API | app/models/agents/pushover_agent.rb:8 | pushover | app/models/agents/pushover_agent.rb::PushoverAgent | https://api.pushover.net/1/messages.json |
|  | servizio o API | app/models/agents/pushbullet_agent.rb:11 | pushbullet | app/models/agents/pushbullet_agent.rb::PushbulletAgent | https://api.pushbullet.com/v2/ |
|  | servizio o API | app/models/agents/aftership_agent.rb:113 | aftership | app/models/agents/aftership_agent.rb::AftershipAgent | https://api.aftership.com/v4/ |
| Pirate Weather | servizio o API | Gemfile:90, app/models/agents/weather_agent.rb:136 |  | app/models/agents/weather_agent.rb::WeatherAgent |  |
| HipChat | servizio o API | Gemfile:48, app/models/agents/hipchat_agent.rb:89 |  | app/models/agents/hipchat_agent.rb::HipchatAgent |  |
| Weibo | servizio o API | lib/weibo_api_client.rb:6 |  | app/models/agents/weibo_publish_agent.rb::WeiboPublishAgent, app/models/agents/weibo_user_agent.rb::WeiboUserAgent | https://api.weibo.com/2 |
| Wit.ai | servizio o API | app/models/agents/witai_agent.rb:68 |  | app/models/agents/witai_agent.rb::WitaiAgent | https://api.wit.ai/message?v=20141022 |
| PhantomJsCloud | servizio o API | app/models/agents/phantom_js_cloud_agent.rb:127 |  | app/models/agents/phantom_js_cloud_agent.rb::PhantomJsCloudAgent | https://phantomjscloud.com/api/browser/v2/ |
| NextBus | servizio o API | app/models/agents/public_transport_agent.rb:68 |  | app/models/agents/public_transport_agent.rb::PublicTransportAgent | http://webservices.nextbus.com/service/publicXMLFeed |
| StubHub | servizio o API | app/models/agents/stubhub_agent.rb:66 |  | app/models/agents/stubhub_agent.rb::StubhubAgent | https://www.stubhub.com/listingCatalog/select/ |
| IMAP mail server | servizio o API | app/models/agents/imap_folder_agent.rb:473 |  | app/models/agents/imap_folder_agent.rb::ImapFolderAgent |  |
| MQTT broker | coda | Gemfile:64, app/models/agents/mqtt_agent.rb:96 |  | app/models/agents/mqtt_agent.rb::MqttAgent |  |
| XMPP server | servizio o API | Gemfile:55, app/models/agents/jabber_agent.rb:87 |  | app/models/agents/jabber_agent.rb::JabberAgent |  |
| FTP server | servizio o API | Gemfile:40, app/models/agents/ftpsite_agent.rb:191 |  | app/models/agents/ftpsite_agent.rb::FtpsiteAgent |  |
| External websites and HTTP APIs | servizio o API | app/concerns/web_request_concern.rb:119 |  | app/models/agents/website_agent.rb::WebsiteAgent, app/models/agents/post_agent.rb::PostAgent, app/models/agents/rss_agent.rb::RssAgent, app/models/agents/http_status_agent.rb::HttpStatusAgent, app/models/agents/java_script_agent.rb::JavaScriptAgent, app/importers/scenario_import.rb::ScenarioImport.fetch_scenario |  |
|  | servizio o API | .github/workflows/ci.yml:20, .github/workflows/container-downloads.yml:33 | github.actions |  |  |
|  | servizio o API | .github/workflows/ci.yml:198, lib/container_downloads.rb:12 | github | lib/container_downloads.rb::ContainerDownloads |  |
|  | altro | docker/multi-process/Dockerfile:11, lib/container_downloads.rb:15 | docker-hub | lib/container_downloads.rb::ContainerDownloads |  |
|  | servizio o API | app.json:30, deployment/heroku/Procfile.heroku:4 | heroku | bin/setup_heroku |  |
|  | servizio o API | .github/renovate.json5:1 | renovate |  |  |
|  | servizio o API | .github/mergify.yml:3 | mergify |  |  |
| RubyGems | servizio o API | Gemfile:1 |  | lib/tasks/vendor.rake |  |
|  | servizio o API | package-lock.json:17, .github/workflows/ci.yml:80 | npm |  |  |

## 9. Entry points

### route

| module | method | path | literal | handler | at | auth | served_by | only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| .@bundler | GET | / | root :to => "home#index" | app/controllers/home_controller.rb::HomeController.index | config/routes.rb:115 |  |  |  |
| .@bundler | GET | /about |  | app/controllers/home_controller.rb::HomeController.about | config/routes.rb:114 |  |  |  |
| .@bundler | GET | /agents | resources :agents | app/controllers/agents_controller.rb::AgentsController.index | config/routes.rb:2 | authenticate_user! |  |  |
| .@bundler | GET | /agents/new | resources :agents | app/controllers/agents_controller.rb::AgentsController.new | config/routes.rb:2 | authenticate_user! |  |  |
| .@bundler | POST | /agents | resources :agents | app/controllers/agents_controller.rb::AgentsController.create | config/routes.rb:2 | authenticate_user! |  |  |
| .@bundler | GET | /agents/:id | resources :agents | app/controllers/agents_controller.rb::AgentsController.show | config/routes.rb:2 | authenticate_user! |  |  |
| .@bundler | GET | /agents/:id/edit | resources :agents | app/controllers/agents_controller.rb::AgentsController.edit | config/routes.rb:2 | authenticate_user! |  |  |
| .@bundler | PATCH | /agents/:id | resources :agents | app/controllers/agents_controller.rb::AgentsController.update | config/routes.rb:2 | authenticate_user! |  |  |
| .@bundler | PUT | /agents/:id | resources :agents | app/controllers/agents_controller.rb::AgentsController.update | config/routes.rb:2 | authenticate_user! |  |  |
| .@bundler | DELETE | /agents/:id | resources :agents | app/controllers/agents_controller.rb::AgentsController.destroy | config/routes.rb:2 | authenticate_user! |  |  |
| .@bundler | POST | /agents/:id/run | post :run | app/controllers/agents_controller.rb::AgentsController.run | config/routes.rb:4 | authenticate_user! |  |  |
| .@bundler | POST | /agents/:id/handle_details_post | post :handle_details_post | app/controllers/agents_controller.rb::AgentsController.handle_details_post | config/routes.rb:5 | authenticate_user! |  |  |
| .@bundler | PUT | /agents/:id/leave_scenario | put :leave_scenario | app/controllers/agents_controller.rb::AgentsController.leave_scenario | config/routes.rb:6 | authenticate_user! |  |  |
| .@bundler | POST | /agents/:id/reemit_events | post :reemit_events | app/controllers/agents_controller.rb::AgentsController.reemit_events | config/routes.rb:7 | authenticate_user! |  |  |
| .@bundler | DELETE | /agents/:id/remove_events | delete :remove_events | app/controllers/agents_controller.rb::AgentsController.remove_events | config/routes.rb:8 | authenticate_user! |  |  |
| .@bundler | DELETE | /agents/:id/memory | delete :memory | app/controllers/agents_controller.rb::AgentsController.destroy_memory | config/routes.rb:9 | authenticate_user! |  |  |
| .@bundler | PUT | /agents/toggle_visibility | put :toggle_visibility | app/controllers/agents_controller.rb::AgentsController.toggle_visibility | config/routes.rb:13 | authenticate_user! |  |  |
| .@bundler | POST | /agents/propagate | post :propagate | app/controllers/agents_controller.rb::AgentsController.propagate | config/routes.rb:14 | authenticate_user! |  |  |
| .@bundler | GET | /agents/type_details | get :type_details | app/controllers/agents_controller.rb::AgentsController.type_details | config/routes.rb:15 | authenticate_user! |  |  |
| .@bundler | GET | /agents/event_descriptions | get :event_descriptions | app/controllers/agents_controller.rb::AgentsController.event_descriptions | config/routes.rb:16 | authenticate_user! |  |  |
| .@bundler | POST | /agents/validate | post :validate | app/controllers/agents_controller.rb::AgentsController.validate | config/routes.rb:17 | authenticate_user! |  |  |
| .@bundler | POST | /agents/complete | post :complete | app/controllers/agents_controller.rb::AgentsController.complete | config/routes.rb:18 | authenticate_user! |  |  |
| .@bundler | DELETE | /agents/undefined | delete :undefined | app/controllers/agents_controller.rb::AgentsController.destroy_undefined | config/routes.rb:19 | authenticate_user! |  |  |
| .@bundler | GET | /agents/:agent_id/logs | resources :logs | app/controllers/logs_controller.rb::LogsController.index | config/routes.rb:22 | authenticate_user! |  |  |
| .@bundler | DELETE | /agents/:agent_id/logs/clear | delete :clear | app/controllers/logs_controller.rb::LogsController.clear | config/routes.rb:24 | authenticate_user! |  |  |
| .@bundler | GET | /agents/:agent_id/events | resources :events | app/controllers/events_controller.rb::EventsController.index | config/routes.rb:28 | authenticate_user! |  |  |
| .@bundler | GET | /agents/:agent_id/dry_runs | resources :dry_runs | app/controllers/agents/dry_runs_controller.rb::Agents::DryRunsController.index | config/routes.rb:31 | authenticate_user! |  |  |
| .@bundler | POST | /agents/:agent_id/dry_runs | resources :dry_runs | app/controllers/agents/dry_runs_controller.rb::Agents::DryRunsController.create | config/routes.rb:31 | authenticate_user! |  |  |
| .@bundler | GET | /dry_runs | resources :dry_runs | app/controllers/agents/dry_runs_controller.rb::Agents::DryRunsController.index | config/routes.rb:36 | authenticate_user! |  |  |
| .@bundler | POST | /dry_runs | resources :dry_runs | app/controllers/agents/dry_runs_controller.rb::Agents::DryRunsController.create | config/routes.rb:36 | authenticate_user! |  |  |
| .@bundler | GET | /diagram | resource :diagram | app/controllers/diagrams_controller.rb::DiagramsController.show | config/routes.rb:39 | authenticate_user! |  |  |
| .@bundler | GET | /events | resources :events | app/controllers/events_controller.rb::EventsController.index | config/routes.rb:41 | authenticate_user! |  |  |
| .@bundler | GET | /events/:id | resources :events | app/controllers/events_controller.rb::EventsController.show | config/routes.rb:41 | authenticate_user! |  |  |
| .@bundler | DELETE | /events/:id | resources :events | app/controllers/events_controller.rb::EventsController.destroy | config/routes.rb:41 | authenticate_user! |  |  |
| .@bundler | POST | /events/:id/reemit | post :reemit | app/controllers/events_controller.rb::EventsController.reemit | config/routes.rb:43 | authenticate_user! |  |  |
| .@bundler | GET | /scenarios | resources :scenarios | app/controllers/scenarios_controller.rb::ScenariosController.index | config/routes.rb:47 | authenticate_user! |  |  |
| .@bundler | GET | /scenarios/new | resources :scenarios | app/controllers/scenarios_controller.rb::ScenariosController.new | config/routes.rb:47 | authenticate_user! |  |  |
| .@bundler | POST | /scenarios | resources :scenarios | app/controllers/scenarios_controller.rb::ScenariosController.create | config/routes.rb:47 | authenticate_user! |  |  |
| .@bundler | GET | /scenarios/:id | resources :scenarios | app/controllers/scenarios_controller.rb::ScenariosController.show | config/routes.rb:47 | authenticate_user! |  |  |
| .@bundler | GET | /scenarios/:id/edit | resources :scenarios | app/controllers/scenarios_controller.rb::ScenariosController.edit | config/routes.rb:47 | authenticate_user! |  |  |
| .@bundler | PATCH | /scenarios/:id | resources :scenarios | app/controllers/scenarios_controller.rb::ScenariosController.update | config/routes.rb:47 | authenticate_user! |  |  |
| .@bundler | PUT | /scenarios/:id | resources :scenarios | app/controllers/scenarios_controller.rb::ScenariosController.update | config/routes.rb:47 | authenticate_user! |  |  |
| .@bundler | DELETE | /scenarios/:id | resources :scenarios | app/controllers/scenarios_controller.rb::ScenariosController.destroy | config/routes.rb:47 | authenticate_user! |  |  |
| .@bundler | GET | /scenarios/scenario_imports/new | resource :scenario_imports | app/controllers/scenario_imports_controller.rb::ScenarioImportsController.new | config/routes.rb:49 | authenticate_user! |  |  |
| .@bundler | POST | /scenarios/scenario_imports | resource :scenario_imports | app/controllers/scenario_imports_controller.rb::ScenarioImportsController.create | config/routes.rb:49 | authenticate_user! |  |  |
| .@bundler | GET | /scenarios/:id/share | get :share | app/controllers/scenarios_controller.rb::ScenariosController.share | config/routes.rb:53 | authenticate_user! |  |  |
| .@bundler | GET | /scenarios/:id/export | get :export | app/controllers/scenarios_controller.rb::ScenariosController.export | config/routes.rb:54 | public or owner |  |  |
| .@bundler | PUT | /scenarios/:id/enable_or_disable_all_agents | put :enable_or_disable_all_agents | app/controllers/scenarios_controller.rb::ScenariosController.enable_or_disable_all_agents | config/routes.rb:55 | authenticate_user! |  |  |
| .@bundler | GET | /scenarios/:scenario_id/diagram | resource :diagram | app/controllers/diagrams_controller.rb::DiagramsController.show | config/routes.rb:58 | authenticate_user! |  |  |
| .@bundler | GET | /user_credentials | resources :user_credentials | app/controllers/user_credentials_controller.rb::UserCredentialsController.index | config/routes.rb:61 | authenticate_user! |  |  |
| .@bundler | GET | /user_credentials/new | resources :user_credentials | app/controllers/user_credentials_controller.rb::UserCredentialsController.new | config/routes.rb:61 | authenticate_user! |  |  |
| .@bundler | POST | /user_credentials | resources :user_credentials | app/controllers/user_credentials_controller.rb::UserCredentialsController.create | config/routes.rb:61 | authenticate_user! |  |  |
| .@bundler | GET | /user_credentials/:id/edit | resources :user_credentials | app/controllers/user_credentials_controller.rb::UserCredentialsController.edit | config/routes.rb:61 | authenticate_user! |  |  |
| .@bundler | PATCH | /user_credentials/:id | resources :user_credentials | app/controllers/user_credentials_controller.rb::UserCredentialsController.update | config/routes.rb:61 | authenticate_user! |  |  |
| .@bundler | PUT | /user_credentials/:id | resources :user_credentials | app/controllers/user_credentials_controller.rb::UserCredentialsController.update | config/routes.rb:61 | authenticate_user! |  |  |
| .@bundler | DELETE | /user_credentials/:id | resources :user_credentials | app/controllers/user_credentials_controller.rb::UserCredentialsController.destroy | config/routes.rb:61 | authenticate_user! |  |  |
| .@bundler | POST | /user_credentials/import | post :import | app/controllers/user_credentials_controller.rb::UserCredentialsController.import | config/routes.rb:63 | authenticate_user! |  |  |
| .@bundler | GET | /services | resources :services | app/controllers/services_controller.rb::ServicesController.index | config/routes.rb:67 | authenticate_user! |  |  |
| .@bundler | DELETE | /services/:id | resources :services | app/controllers/services_controller.rb::ServicesController.destroy | config/routes.rb:67 | authenticate_user! |  |  |
| .@bundler | POST | /services/:id/toggle_availability | post :toggle_availability | app/controllers/services_controller.rb::ServicesController.toggle_availability | config/routes.rb:69 | authenticate_user! |  |  |
| .@bundler | GET | /jobs | resources :jobs | app/controllers/jobs_controller.rb::JobsController.index | config/routes.rb:73 | authenticate_admin! |  |  |
| .@bundler | DELETE | /jobs/:id | resources :jobs | app/controllers/jobs_controller.rb::JobsController.destroy | config/routes.rb:73 | authenticate_admin! |  |  |
| .@bundler | PUT | /jobs/:id/run | put :run | app/controllers/jobs_controller.rb::JobsController.run | config/routes.rb:75 | authenticate_admin! |  |  |
| .@bundler | DELETE | /jobs/destroy_failed | delete :destroy_failed | app/controllers/jobs_controller.rb::JobsController.destroy_failed | config/routes.rb:78 | authenticate_admin! |  |  |
| .@bundler | DELETE | /jobs/destroy_all | delete :destroy_all | app/controllers/jobs_controller.rb::JobsController.destroy_all | config/routes.rb:79 | authenticate_admin! |  |  |
| .@bundler | POST | /jobs/retry_queued | post :retry_queued | app/controllers/jobs_controller.rb::JobsController.retry_queued | config/routes.rb:80 | authenticate_admin! |  |  |
| .@bundler | GET | /admin/users | resources :users | app/controllers/admin/users_controller.rb::Admin::UsersController.index | config/routes.rb:85 | authenticate_admin! |  |  |
| .@bundler | GET | /admin/users/new | resources :users | app/controllers/admin/users_controller.rb::Admin::UsersController.new | config/routes.rb:85 | authenticate_admin! |  |  |
| .@bundler | POST | /admin/users | resources :users | app/controllers/admin/users_controller.rb::Admin::UsersController.create | config/routes.rb:85 | authenticate_admin! |  |  |
| .@bundler | GET | /admin/users/:id/edit | resources :users | app/controllers/admin/users_controller.rb::Admin::UsersController.edit | config/routes.rb:85 | authenticate_admin! |  |  |
| .@bundler | PATCH | /admin/users/:id | resources :users | app/controllers/admin/users_controller.rb::Admin::UsersController.update | config/routes.rb:85 | authenticate_admin! |  |  |
| .@bundler | PUT | /admin/users/:id | resources :users | app/controllers/admin/users_controller.rb::Admin::UsersController.update | config/routes.rb:85 | authenticate_admin! |  |  |
| .@bundler | DELETE | /admin/users/:id | resources :users | app/controllers/admin/users_controller.rb::Admin::UsersController.destroy | config/routes.rb:85 | authenticate_admin! |  |  |
| .@bundler | PUT | /admin/users/:id/deactivate | put :deactivate | app/controllers/admin/users_controller.rb::Admin::UsersController.deactivate | config/routes.rb:87 | authenticate_admin! |  |  |
| .@bundler | PUT | /admin/users/:id/activate | put :activate | app/controllers/admin/users_controller.rb::Admin::UsersController.activate | config/routes.rb:88 | authenticate_admin! |  |  |
| .@bundler | POST | /admin/users/:id/switch_to_user | post :switch_to_user | app/controllers/admin/users_controller.rb::Admin::UsersController.switch_to_user | config/routes.rb:89 | authenticate_admin! |  |  |
| .@bundler | POST | /admin/users/switch_back | post :switch_back | app/controllers/admin/users_controller.rb::Admin::UsersController.switch_back | config/routes.rb:92 | authenticate_user! (requires session[:original_admin_user_id]) |  |  |
| .@bundler | GET | /worker_status |  | app/controllers/worker_status_controller.rb::WorkerStatusController.show | config/routes.rb:97 | authenticate_user! |  |  |
| .@bundler | GET | /users/:user_id/web_requests/:agent_id/:secret |  | app/controllers/web_requests_controller.rb::WebRequestsController.handle_request | config/routes.rb:99 | agent secret token |  |  |
| .@bundler | POST | /users/:user_id/web_requests/:agent_id/:secret |  | app/controllers/web_requests_controller.rb::WebRequestsController.handle_request | config/routes.rb:99 | agent secret token |  |  |
| .@bundler | PUT | /users/:user_id/web_requests/:agent_id/:secret |  | app/controllers/web_requests_controller.rb::WebRequestsController.handle_request | config/routes.rb:99 | agent secret token |  |  |
| .@bundler | DELETE | /users/:user_id/web_requests/:agent_id/:secret |  | app/controllers/web_requests_controller.rb::WebRequestsController.handle_request | config/routes.rb:99 | agent secret token |  |  |
| .@bundler | POST | /users/:user_id/webhooks/:agent_id/:secret |  | app/controllers/web_requests_controller.rb::WebRequestsController.handle_request | config/routes.rb:100 | agent secret token (legacy) |  |  |
| .@bundler | POST | /users/:user_id/update_location/:secret |  | app/controllers/web_requests_controller.rb::WebRequestsController.update_location | config/routes.rb:101 | agent secret token (legacy) |  |  |
| .@bundler | GET | /users/sign_in | devise_for :users |  | config/routes.rb:103 |  | Devise::SessionsController#new |  |
| .@bundler | POST | /users/sign_in | devise_for :users |  | config/routes.rb:103 |  | Devise::SessionsController#create |  |
| .@bundler | DELETE | /users/sign_out | devise_for :users |  | config/routes.rb:103 |  | Devise::SessionsController#destroy |  |
| .@bundler | POST | /users/sign_out | devise_for :users |  | config/routes.rb:103 |  | Devise::SessionsController#destroy |  |
| .@bundler | GET | /users/sign_up | devise_for :users | app/controllers/users/registrations_controller.rb::RegistrationsController | config/routes.rb:103 |  |  |  |
| .@bundler | POST | /users | devise_for :users | app/controllers/users/registrations_controller.rb::RegistrationsController | config/routes.rb:103 |  |  |  |
| .@bundler | GET | /users/edit | devise_for :users | app/controllers/users/registrations_controller.rb::RegistrationsController | config/routes.rb:103 | authenticate_user! |  |  |
| .@bundler | PATCH | /users | devise_for :users | app/controllers/users/registrations_controller.rb::RegistrationsController | config/routes.rb:103 | authenticate_user! |  |  |
| .@bundler | PUT | /users | devise_for :users | app/controllers/users/registrations_controller.rb::RegistrationsController | config/routes.rb:103 | authenticate_user! |  |  |
| .@bundler | DELETE | /users | devise_for :users | app/controllers/users/registrations_controller.rb::RegistrationsController | config/routes.rb:103 | authenticate_user! |  |  |
| .@bundler | GET | /users/password/new | devise_for :users |  | config/routes.rb:103 |  | Devise::PasswordsController#new |  |
| .@bundler | POST | /users/password | devise_for :users |  | config/routes.rb:103 |  | Devise::PasswordsController#create |  |
| .@bundler | GET | /users/password/edit | devise_for :users |  | config/routes.rb:103 |  | Devise::PasswordsController#edit |  |
| .@bundler | PATCH | /users/password | devise_for :users |  | config/routes.rb:103 |  | Devise::PasswordsController#update |  |
| .@bundler | PUT | /users/password | devise_for :users |  | config/routes.rb:103 |  | Devise::PasswordsController#update |  |
| .@bundler | GET | /users/confirmation/new | devise_for :users |  | config/routes.rb:103 |  | Devise::ConfirmationsController#new (when REQUIRE_CONFIRMED_EMAIL=true) |  |
| .@bundler | POST | /users/confirmation | devise_for :users |  | config/routes.rb:103 |  | Devise::ConfirmationsController#create (when REQUIRE_CONFIRMED_EMAIL=true) |  |
| .@bundler | GET | /users/confirmation | devise_for :users |  | config/routes.rb:103 |  | Devise::ConfirmationsController#show (when REQUIRE_CONFIRMED_EMAIL=true) |  |
| .@bundler | GET | /users/unlock/new | devise_for :users |  | config/routes.rb:103 |  | Devise::UnlocksController#new |  |
| .@bundler | POST | /users/unlock | devise_for :users |  | config/routes.rb:103 |  | Devise::UnlocksController#create |  |
| .@bundler | GET | /users/unlock | devise_for :users |  | config/routes.rb:103 |  | Devise::UnlocksController#show |  |
| .@bundler | POST | /auth/:provider | omniauth_callbacks: 'omniauth_callbacks' | app/controllers/omniauth_callbacks_controller.rb::OmniauthCallbacksController | config/routes.rb:105 |  |  |  |
| .@bundler | GET | /auth/:provider/callback | omniauth_callbacks: 'omniauth_callbacks' | app/controllers/omniauth_callbacks_controller.rb::OmniauthCallbacksController.action_missing | config/routes.rb:105 |  |  |  |
| .@bundler | POST | /auth/:provider/callback | omniauth_callbacks: 'omniauth_callbacks' | app/controllers/omniauth_callbacks_controller.rb::OmniauthCallbacksController.action_missing | config/routes.rb:105 |  |  |  |
| .@bundler | ANY | /letter_opener |  |  | config/routes.rb:111 |  | LetterOpenerWeb::Engine (gem) | development |

### page

| kind | module | template | title | rendered_by | route | at |
| --- | --- | --- | --- | --- | --- | --- |
|  | .@bundler | app/views/home/index.html.erb | Huginn | app/controllers/home_controller.rb::HomeController.index | / |  |
|  | .@bundler | app/views/home/about.html.erb | Example page header | app/controllers/home_controller.rb::HomeController.about | /about |  |
|  | .@bundler | app/views/agents/index.html.erb | Agents | app/controllers/agents_controller.rb::AgentsController.index | /agents |  |
|  | .@bundler | app/views/agents/new.html.erb | Create Agent | app/controllers/agents_controller.rb::AgentsController.new | /agents/new |  |
|  | .@bundler | app/views/agents/show.html.erb | {agent.name} | app/controllers/agents_controller.rb::AgentsController.show | /agents/:id |  |
|  | .@bundler | app/views/agents/edit.html.erb | Edit {agent.name} | app/controllers/agents_controller.rb::AgentsController.edit | /agents/:id/edit |  |
| modal fragment | .@bundler | app/views/agents/dry_runs/index.html.erb |  | app/controllers/agents/dry_runs_controller.rb::Agents::DryRunsController.index | /agents/:agent_id/dry_runs |  |
| modal fragment | .@bundler | app/views/agents/dry_runs/create.html.erb |  | app/controllers/agents/dry_runs_controller.rb::Agents::DryRunsController.create | /agents/:agent_id/dry_runs |  |
| tab fragment | .@bundler | app/views/logs/index.html.erb |  | app/controllers/logs_controller.rb::LogsController.index | /agents/:agent_id/logs |  |
|  | .@bundler | app/views/diagrams/show.html.erb | Agent event flow | app/controllers/diagrams_controller.rb::DiagramsController.show | /diagram |  |
|  | .@bundler | app/views/events/index.html.erb | Events | app/controllers/events_controller.rb::EventsController.index | /events |  |
|  | .@bundler | app/views/events/show.html.erb | Event {id} | app/controllers/events_controller.rb::EventsController.show | /events/:id |  |
|  | .@bundler | app/views/scenarios/index.html.erb | Scenarios | app/controllers/scenarios_controller.rb::ScenariosController.index | /scenarios |  |
|  | .@bundler | app/views/scenarios/new.html.erb | Create a new Scenario | app/controllers/scenarios_controller.rb::ScenariosController.new | /scenarios/new |  |
|  | .@bundler | app/views/scenarios/show.html.erb | {scenario.name} | app/controllers/scenarios_controller.rb::ScenariosController.show | /scenarios/:id |  |
|  | .@bundler | app/views/scenarios/edit.html.erb | Edit {scenario.name} | app/controllers/scenarios_controller.rb::ScenariosController.edit | /scenarios/:id/edit |  |
|  | .@bundler | app/views/scenarios/share.html.erb | Share {scenario.name} | app/controllers/scenarios_controller.rb::ScenariosController.share | /scenarios/:id/share |  |
|  | .@bundler | app/views/scenario_imports/new.html.erb | Import Scenario | app/controllers/scenario_imports_controller.rb::ScenarioImportsController.new | /scenarios/scenario_imports/new |  |
|  | .@bundler | app/views/user_credentials/index.html.erb | Credentials | app/controllers/user_credentials_controller.rb::UserCredentialsController.index | /user_credentials |  |
|  | .@bundler | app/views/user_credentials/new.html.erb | Create Credential | app/controllers/user_credentials_controller.rb::UserCredentialsController.new | /user_credentials/new |  |
|  | .@bundler | app/views/user_credentials/edit.html.erb | {credential_name} | app/controllers/user_credentials_controller.rb::UserCredentialsController.edit | /user_credentials/:id/edit |  |
|  | .@bundler | app/views/services/index.html.erb | Services | app/controllers/services_controller.rb::ServicesController.index | /services |  |
|  | .@bundler | app/views/jobs/index.html.erb | Jobs | app/controllers/jobs_controller.rb::JobsController.index | /jobs |  |
|  | .@bundler | app/views/admin/users/index.html.erb | Users | app/controllers/admin/users_controller.rb::Admin::UsersController.index | /admin/users |  |
|  | .@bundler | app/views/admin/users/new.html.erb | Create User | app/controllers/admin/users_controller.rb::Admin::UsersController.new | /admin/users/new |  |
|  | .@bundler | app/views/admin/users/edit.html.erb | Edit {username} | app/controllers/admin/users_controller.rb::Admin::UsersController.edit | /admin/users/:id/edit |  |
|  | .@bundler | app/views/devise/sessions/new.html.erb | Log in |  | /users/sign_in |  |
|  | .@bundler | app/views/devise/registrations/new.html.erb | Sign up |  | /users/sign_up |  |
|  | .@bundler | app/views/devise/registrations/edit.html.erb | Account |  | /users/edit |  |
|  | .@bundler | app/views/devise/passwords/new.html.erb | Reset password |  | /users/password/new |  |
|  | .@bundler | app/views/devise/passwords/edit.html.erb | Change password |  | /users/password/edit |  |
|  | .@bundler | app/views/devise/confirmations/new.html.erb | Resend confirmation |  | /users/confirmation/new |  |
|  | .@bundler | app/views/devise/unlocks/new.html.erb | Resend unlock code |  | /users/unlock/new |  |
|  | .@bundler | app/views/application/undefined_agents.html.erb | Undefined Agents | app/controllers/application_controller.rb::ApplicationController |  | app/controllers/application_controller.rb:10 |

### email

| module | template | also | rendered_by | at |
| --- | --- | --- | --- | --- |
| .@bundler | app/views/system_mailer/send_message.html.erb | app/views/system_mailer/send_message.text.erb | app/mailers/system_mailer.rb::SystemMailer.send_message | app/mailers/system_mailer.rb:4 |
| .@bundler | app/views/devise/mailer/confirmation_instructions.html.erb |  |  | app/models/user.rb:6 |
| .@bundler | app/views/devise/mailer/reset_password_instructions.html.erb |  |  | app/models/user.rb:3 |
| .@bundler | app/views/devise/mailer/unlock_instructions.html.erb |  |  | app/models/user.rb:3 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| .@bundler | config.ru | config.ru:5 | Rack entrypoint run by bundle exec puma -C config/puma.rb (Procfile:6) and deployment/heroku/puma.rb |
| .@bundler | bin/threaded.rb | bin/threaded.rb:5 | Threaded AgentRunner (HuginnScheduler + DelayedJobWorker + LongRunnable agents) via bundle exec rails runner bin/threaded.rb (Procfile:7) |
| .@bundler | bin/agent_runner.rb | bin/agent_runner.rb:9 | Separate AgentRunner without DelayedJobWorker (Procfile:11) |
| .@bundler | bin/schedule.rb | bin/schedule.rb:8 | HuginnScheduler-only process |
| .@bundler | bin/delayed_job_master | bin/delayed_job_master:8 | Multi-process Delayed::Master worker supervisor (Procfile:12, config/delayed_job_master.rb) |
| .@bundler | script/delayed_job | script/delayed_job:5 | Legacy single Delayed::Job daemon script |
| .@bundler | docker/multi-process/scripts/init | docker/multi-process/scripts/init:19 | Multi-process Docker container CMD launching supervisord -> bootstrap -> optional mysqld/smokescreen + foreman start |
| .@bundler | docker/single-process/scripts/init | docker/single-process/scripts/init:39 | Single-process Docker container CMD launching puma or rails runner worker |
| .@bundler | .s2i/bin/run | .s2i/bin/run:39 | OpenShift S2I entrypoint running db:create/migrate/seed and Puma |

### command

| module | what | at |
| --- | --- | --- |
| .@bundler | rake database_test:ping | lib/tasks/database_test.rake:3 |
| .@bundler | rake icons / icon:all | lib/tasks/icon.rake:5 |
| .@bundler | rake javascript_agent:build_url_polyfill | lib/tasks/javascript_agent.rake:3 |
| .@bundler | rake agents:migrate_jsonpaths | lib/tasks/jsonpath.rake:3 |
| .@bundler | rake production:start\|stop\|restart\|status\|export | lib/tasks/production.rake:46 |
| .@bundler | rake spec:nofeatures | lib/tasks/rspec.rake:4 |
| .@bundler | rake stats:containers:collect / record | lib/tasks/stats.rake:6 |
| .@bundler | rake vendor:update_dotenv | lib/tasks/vendor.rake:7 |
| .@bundler | bin/setup | bin/setup:1 |
| .@bundler | bin/setup_heroku | bin/setup_heroku:1 |
| .@bundler | bin/screenshots | bin/screenshots:389 |
| .@bundler | bin/decrypt_backup.rb | bin/decrypt_backup.rb:11 |
| huginn | npm run build | package.json:11 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| .@bundler | app/controllers/application_controller.rb::ApplicationController.authenticate_user! | app/controllers/application_controller.rb:2 | before every controller action except Home, Scenarios#export, and WebRequests |
| .@bundler | app/controllers/application_controller.rb::ApplicationController.authenticate_admin! | app/controllers/application_controller.rb:25 | before Admin::UsersController and JobsController actions |
| .@bundler | app/controllers/application_controller.rb::ApplicationController.configure_permitted_parameters | app/controllers/application_controller.rb:3 | before Devise controller actions |
| .@bundler | app/controllers/users/registrations_controller.rb::RegistrationsController.create_default_scenario | app/controllers/users/registrations_controller.rb:3 | after user registration |
| .@bundler | app/models/event.rb::Event.possibly_propagate | app/models/event.rb:27 | after_create_commit on Event to immediately propagate to receivers with propagate_immediately=true |
| .@bundler | app/models/service.rb::Service.disable_agents | app/models/service.rb:13 | before_destroy on Service to disable dependent agents |
| .@bundler | lib/outbound_proxy.rb::OutboundProxy.configure! | config/initializers/outbound_proxy.rb:2 | on Rails to_prepare |
| .@bundler | lib/network_timeout.rb::NetworkTimeout.configure! | config/initializers/network_timeout.rb:2 | on Rails to_prepare |

### job

| module | what | symbol | at | enqueued_at |
| --- | --- | --- | --- | --- |
| .@bundler | AgentCheckJob | app/jobs/agent_check_job.rb::AgentCheckJob.perform | app/jobs/agent_check_job.rb:3 | app/models/agent.rb:522 |
| .@bundler | AgentReceiveJob | app/jobs/agent_receive_job.rb::AgentReceiveJob.perform | app/jobs/agent_receive_job.rb:4 | app/models/agent.rb:493 |
| .@bundler | AgentPropagateJob (queue: propagation) | app/jobs/agent_propagate_job.rb::AgentPropagateJob.perform | app/jobs/agent_propagate_job.rb:4 | lib/huginn_scheduler.rb:178 |
| .@bundler | AgentRunScheduleJob | app/jobs/agent_run_schedule_job.rb::AgentRunScheduleJob.perform | app/jobs/agent_run_schedule_job.rb:4 | lib/huginn_scheduler.rb:166 |
| .@bundler | AgentCleanupExpiredJob | app/jobs/agent_cleanup_expired_job.rb::AgentCleanupExpiredJob.perform | app/jobs/agent_cleanup_expired_job.rb:4 | lib/huginn_scheduler.rb:185 |
| .@bundler | AgentReemitJob | app/jobs/agent_reemit_job.rb::AgentReemitJob.perform | app/jobs/agent_reemit_job.rb:3 | app/controllers/agents_controller.rb:107 |
| .@bundler | DelayedJobWorker (LongRunnable) | lib/delayed_job_worker.rb::DelayedJobWorker.run | lib/delayed_job_worker.rb:5 |  |
| .@bundler | JabberAgent::Worker (LongRunnable) | app/models/agents/jabber_agent.rb::Worker | app/models/agents/jabber_agent.rb:102 |  |
| .@bundler | LocalFileAgent::Worker (LongRunnable) | app/models/agents/local_file_agent.rb::Worker | app/models/agents/local_file_agent.rb:158 |  |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| .@bundler | event propagation (AgentPropagateJob) | lib/huginn_scheduler.rb::HuginnScheduler.propagate! | lib/huginn_scheduler.rb:119 | 1m |
| .@bundler | expired event cleanup (AgentCleanupExpiredJob) | lib/huginn_scheduler.rb::HuginnScheduler.cleanup_expired_events! | lib/huginn_scheduler.rb:124 | EVENT_EXPIRATION_CHECK (default 6h) |
| .@bundler | failed delayed_jobs pruning | lib/huginn_scheduler.rb::HuginnScheduler.cleanup_failed_jobs! | lib/huginn_scheduler.rb:129 | 1h |
| .@bundler | repeating and hourly Agent schedules (AgentRunScheduleJob) | lib/huginn_scheduler.rb::HuginnScheduler.run_schedule | lib/huginn_scheduler.rb:135 | 1m..7d and hourly crons |
| .@bundler | SchedulerAgent dynamic cron registration | lib/huginn_scheduler.rb::HuginnScheduler.setup | lib/huginn_scheduler.rb:149 | 1m |
| .@bundler | AgentRunner dead-worker watchdog and reload | lib/agent_runner.rb::AgentRunner.restart_dead_workers | lib/agent_runner.rb:19 | 5s restart / 60s reload |
| .@bundler | browser navigation bar worker status poll | app/assets/javascripts/components/worker-checker.js | app/assets/javascripts/components/worker-checker.js:84 | 2000ms |
| .@bundler | GitHub Actions container downloads collection |  | .github/workflows/container-downloads.yml:5 | 50 17 * * * |
| .@bundler | GitHub Actions lockfile maintenance |  | .github/workflows/lockfile-maintenance.yml:5 | 0 0 * * 5 |

### test

| module | at | runner | scope |
| --- | --- | --- | --- |
| .@bundler | spec/features/create_an_agent_spec.rb:3 | rspec | ui |
| .@bundler | spec/features/admin_users_spec.rb:3 | rspec | ui |
| .@bundler | spec/features/dry_running_spec.rb:1 | rspec | ui |
| .@bundler | spec/features/scenario_import_spec.rb:1 | rspec | ui |
| .@bundler | spec/features/java_script_agent_spec.rb:1 | rspec | ui |
| .@bundler | spec/controllers/agents_controller_spec.rb:1 | rspec | integration |
| .@bundler | spec/controllers/web_requests_controller_spec.rb:1 | rspec | integration |
| .@bundler | spec/models/agent_spec.rb:1 | rspec | unit |
| .@bundler | spec/lib/container_downloads_spec.rb:1 | rspec | unit |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| .@bundler | GET | / | app/views/layouts/_navigation.html.erb:8 | app/controllers/home_controller.rb::HomeController.index |
| .@bundler | GET | /agents | app/views/layouts/_navigation.html.erb:15 | app/controllers/agents_controller.rb::AgentsController.index |
| .@bundler | GET | /agents/new | app/views/layouts/_navigation.html.erb:17 | app/controllers/agents_controller.rb::AgentsController.new |
| .@bundler | POST | /agents/propagate | app/views/layouts/_navigation.html.erb:18 | app/controllers/agents_controller.rb::AgentsController.propagate |
| .@bundler | GET | /diagram | app/views/layouts/_navigation.html.erb:19 | app/controllers/diagrams_controller.rb::DiagramsController.show |
| .@bundler | GET | /scenarios | app/views/layouts/_navigation.html.erb:22 | app/controllers/scenarios_controller.rb::ScenariosController.index |
| .@bundler | GET | /events | app/views/layouts/_navigation.html.erb:23 | app/controllers/events_controller.rb::EventsController.index |
| .@bundler | GET | /user_credentials | app/views/layouts/_navigation.html.erb:24 | app/controllers/user_credentials_controller.rb::UserCredentialsController.index |
| .@bundler | GET | /services | app/views/layouts/_navigation.html.erb:25 | app/controllers/services_controller.rb::ServicesController.index |
| .@bundler | POST | /admin/users/switch_back | app/views/layouts/_navigation.html.erb:71 | app/controllers/admin/users_controller.rb::Admin::UsersController.switch_back |
| .@bundler | GET | /users/edit | app/views/layouts/_navigation.html.erb:76 | app/controllers/users/registrations_controller.rb::RegistrationsController |
| .@bundler | GET | /users/sign_up | app/views/layouts/_navigation.html.erb:78 | app/controllers/users/registrations_controller.rb::RegistrationsController |
| .@bundler | GET | /jobs | app/views/layouts/_navigation.html.erb:83 | app/controllers/jobs_controller.rb::JobsController.index |
| .@bundler | GET | /admin/users | app/views/layouts/_navigation.html.erb:86 | app/controllers/admin/users_controller.rb::Admin::UsersController.index |
| .@bundler | DELETE | /users/sign_out | app/views/layouts/_navigation.html.erb:95 |  |
| .@bundler | GET | /users/sign_in | app/views/layouts/_navigation.html.erb:97 |  |
| .@bundler | POST | /users/sign_in | app/views/devise/sessions/new.html.erb:9 |  |
| .@bundler | POST | /users | app/views/devise/registrations/new.html.erb:52 | app/controllers/users/registrations_controller.rb::RegistrationsController |
| .@bundler | PUT | /agents/toggle_visibility | app/views/agents/index.html.erb:34 | app/controllers/agents_controller.rb::AgentsController.toggle_visibility |
| .@bundler | POST | /agents/:id/run | app/views/agents/_action_menu.html.erb:6 | app/controllers/agents_controller.rb::AgentsController.run |
| .@bundler | GET | /agents/:agent_id/dry_runs | app/views/agents/_action_menu.html.erb:12 | app/controllers/agents/dry_runs_controller.rb::Agents::DryRunsController.index |
| .@bundler | GET | /agents/:id | app/views/agents/_action_menu.html.erb:17 | app/controllers/agents_controller.rb::AgentsController.show |
| .@bundler | GET | /agents/:id/edit | app/views/agents/_action_menu.html.erb:23 | app/controllers/agents_controller.rb::AgentsController.edit |
| .@bundler | PUT | /agents/:id/leave_scenario | app/views/agents/_action_menu.html.erb:45 | app/controllers/agents_controller.rb::AgentsController.leave_scenario |
| .@bundler | DELETE | /agents/:id/remove_events | app/views/agents/_action_menu.html.erb:64 | app/controllers/agents_controller.rb::AgentsController.remove_events |
| .@bundler | DELETE | /agents/:id | app/views/agents/_action_menu.html.erb:69 | app/controllers/agents_controller.rb::AgentsController.destroy |
| .@bundler | POST | /agents/:id/reemit_events | app/views/agents/_action_menu.html.erb:112 | app/controllers/agents_controller.rb::AgentsController.reemit_events |
| .@bundler | POST | /agents | app/views/agents/_form.html.erb:13 | app/controllers/agents_controller.rb::AgentsController.create |
| .@bundler | PATCH | /agents/:id | app/views/agents/_form.html.erb:13 | app/controllers/agents_controller.rb::AgentsController.update |
| .@bundler | GET | /agents/:agent_id/events | app/views/agents/show.html.erb:20 | app/controllers/events_controller.rb::EventsController.index |
| .@bundler | POST | /agents/validate | app/assets/javascripts/components/form_configurable.js:16 | app/controllers/agents_controller.rb::AgentsController.validate |
| .@bundler | POST | /agents/complete | app/assets/javascripts/components/form_configurable.js:60 | app/controllers/agents_controller.rb::AgentsController.complete |
| .@bundler | GET | /worker_status | app/assets/javascripts/components/worker-checker.js:8 | app/controllers/worker_status_controller.rb::WorkerStatusController.show |
| .@bundler | GET | /jobs | app/assets/javascripts/components/worker-checker.js:77 | app/controllers/jobs_controller.rb::JobsController.index |
| .@bundler | GET | /agents/type_details | app/assets/javascripts/pages/agent-edit-page.js:133 | app/controllers/agents_controller.rb::AgentsController.type_details |
| .@bundler | GET | /agents/:agent_id/logs | app/assets/javascripts/pages/agent-show-page.js:46 | app/controllers/logs_controller.rb::LogsController.index |
| .@bundler | DELETE | /agents/:id/memory | app/assets/javascripts/pages/agent-show-page.js:108 | app/controllers/agents_controller.rb::AgentsController.destroy_memory |
| .@bundler | GET | /events/:id | app/views/events/index.html.erb:39 | app/controllers/events_controller.rb::EventsController.show |
| .@bundler | POST | /events/:id/reemit | app/views/events/index.html.erb:40 | app/controllers/events_controller.rb::EventsController.reemit |
| .@bundler | DELETE | /events/:id | app/views/events/index.html.erb:41 | app/controllers/events_controller.rb::EventsController.destroy |
| .@bundler | GET | /scenarios/:id | app/views/scenarios/index.html.erb:33 | app/controllers/scenarios_controller.rb::ScenariosController.show |
| .@bundler | GET | /scenarios/:id/edit | app/views/scenarios/index.html.erb:34 | app/controllers/scenarios_controller.rb::ScenariosController.edit |
| .@bundler | GET | /scenarios/:id/share | app/views/scenarios/index.html.erb:35 | app/controllers/scenarios_controller.rb::ScenariosController.share |
| .@bundler | GET | /scenarios/new | app/views/scenarios/index.html.erb:49 | app/controllers/scenarios_controller.rb::ScenariosController.new |
| .@bundler | GET | /scenarios/scenario_imports/new | app/views/scenarios/index.html.erb:50 | app/controllers/scenario_imports_controller.rb::ScenarioImportsController.new |
| .@bundler | GET | /scenarios/:scenario_id/diagram | app/views/scenarios/show.html.erb:22 | app/controllers/diagrams_controller.rb::DiagramsController.show |
| .@bundler | POST | /scenarios/scenario_imports | app/views/scenario_imports/_step_one.html.erb:28 | app/controllers/scenario_imports_controller.rb::ScenarioImportsController.create |
| .@bundler | GET | /user_credentials/:id/edit | app/views/user_credentials/index.html.erb:29 | app/controllers/user_credentials_controller.rb::UserCredentialsController.edit |
| .@bundler | DELETE | /user_credentials/:id | app/views/user_credentials/index.html.erb:30 | app/controllers/user_credentials_controller.rb::UserCredentialsController.destroy |
| .@bundler | GET | /user_credentials/new | app/views/user_credentials/index.html.erb:42 | app/controllers/user_credentials_controller.rb::UserCredentialsController.new |
| .@bundler | POST | /user_credentials/import | app/views/user_credentials/index.html.erb:50 | app/controllers/user_credentials_controller.rb::UserCredentialsController.import |
| .@bundler | POST | /services/:id/toggle_availability | app/views/services/index.html.erb:48 | app/controllers/services_controller.rb::ServicesController.toggle_availability |
| .@bundler | POST | /auth/:provider | app/views/services/index.html.erb:77 | app/controllers/omniauth_callbacks_controller.rb::OmniauthCallbacksController |
| .@bundler | DELETE | /services/:id | app/views/services/index.html.erb:88 | app/controllers/services_controller.rb::ServicesController.destroy |
| .@bundler | PUT | /jobs/:id/run | app/views/jobs/index.html.erb:68 | app/controllers/jobs_controller.rb::JobsController.run |
| .@bundler | DELETE | /jobs/:id | app/views/jobs/index.html.erb:70 | app/controllers/jobs_controller.rb::JobsController.destroy |
| .@bundler | DELETE | /jobs/destroy_failed | app/views/jobs/index.html.erb:83 | app/controllers/jobs_controller.rb::JobsController.destroy_failed |
| .@bundler | POST | /jobs/retry_queued | app/views/jobs/index.html.erb:87 | app/controllers/jobs_controller.rb::JobsController.retry_queued |
| .@bundler | DELETE | /jobs/destroy_all | app/views/jobs/index.html.erb:91 | app/controllers/jobs_controller.rb::JobsController.destroy_all |
| .@bundler | GET | /admin/users/:id/edit | app/views/admin/users/index.html.erb:26 | app/controllers/admin/users_controller.rb::Admin::UsersController.edit |
| .@bundler | POST | /admin/users/:id/switch_to_user | app/views/admin/users/index.html.erb:36 | app/controllers/admin/users_controller.rb::Admin::UsersController.switch_to_user |
| .@bundler | PUT | /admin/users/:id/deactivate | app/views/admin/users/index.html.erb:37 | app/controllers/admin/users_controller.rb::Admin::UsersController.deactivate |
| .@bundler | PUT | /admin/users/:id/activate | app/views/admin/users/index.html.erb:39 | app/controllers/admin/users_controller.rb::Admin::UsersController.activate |
| .@bundler | DELETE | /admin/users/:id | app/views/admin/users/index.html.erb:41 | app/controllers/admin/users_controller.rb::Admin::UsersController.destroy |
| .@bundler | GET | /admin/users/new | app/views/admin/users/index.html.erb:53 | app/controllers/admin/users_controller.rb::Admin::UsersController.new |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
|  |  | SMTP mail server | sends email for EmailAgent and EmailDigestAgent | app/mailers/system_mailer.rb:12 | app/models/agents/email_agent.rb:51, app/models/agents/email_digest_agent.rb:55 |
|  |  | Graphviz | pipes DOT source to local dot binary for SVG diagram | app/helpers/dot_helper.rb:30 |  |
| POST | /chart | Google Chart Tools | fallback DOT rendering when Graphviz is absent | app/helpers/dot_helper.rb:11 |  |
| GET |  | OpenStreetMap | map tiles loaded by Leaflet in browser | app/assets/javascripts/location_map.js:68 |  |
| GET |  | gcp.maps | Google Maps JavaScript SDK loaded in browser when api_key is configured | app/helpers/location_map_helper.rb:7 |  |
| POST | /recaptcha/api/siteverify | google.recaptcha | verifies reCAPTCHA token on incoming webhooks | app/models/agents/webhook_agent.rb:101 |  |
| GET |  | External websites and HTTP APIs | fetches user-configured URLs for scraping | app/models/agents/website_agent.rb:421 |  |
|  |  | External websites and HTTP APIs | sends configurable HTTP method requests to post_url | app/models/agents/post_agent.rb:220 |  |
| GET |  | External websites and HTTP APIs | fetches RSS/Atom feeds | app/models/agents/rss_agent.rb:166 |  |
|  |  | External websites and HTTP APIs | checks HTTP status and latency of configured URLs | app/models/agents/http_status_agent.rb:75 |  |
|  |  | External websites and HTTP APIs | executes sandboxed JS fetch() HTTP requests | app/models/agents/java_script_agent.rb:358 |  |
| GET |  | External websites and HTTP APIs | downloads remote Scenario JSON from URL | app/importers/scenario_import.rb:139 |  |
| POST | /v1/chat/completions | openai | LLM chat completions | app/models/agents/openai_llm_agent.rb:109 |  |
| POST | /v1/images/generations | openai | image generation | app/models/agents/openai_image_generation_agent.rb:122 |  |
| POST | /v1/audio/transcriptions | openai | speech transcription and translation | app/models/agents/openai_speech_agent.rb:161 |  |
| POST |  | openai | video generation request and polling | app/models/agents/openai_video_generation_agent.rb:166 |  |
|  |  | aws.s3 | lists, reads, and writes objects in Amazon S3 buckets | app/models/agents/s3_agent.rb:200 |  |
| POST |  | slack | posts messages to Slack incoming webhooks | app/models/agents/slack_agent.rb:68 |  |
| POST |  | telegram | sends messages and media via Telegram Bot API | app/models/agents/telegram_agent.rb:147 |  |
| POST |  | twilio | sends SMS messages and places calls via Twilio REST API | app/models/agents/twilio_agent.rb:104 |  |
|  |  | twitter | reads timelines/search/favorites and posts tweets via Twitter REST API | app/concerns/twitter_concern.rb:47 |  |
| POST |  | dropbox | lists directories and creates shared/temporary links via Dropbox API v2 | lib/dropbox_api_client.rb:10 |  |
|  |  | evernote | searches and creates Evernote notes | app/concerns/evernote_concern.rb:15 |  |
|  |  | google.calendar | creates calendar events via Google Calendar v3 API | lib/google_calendar.rb:20 |  |
|  |  | gcp.translate | translates text via Google Cloud Translate v2 | app/models/agents/google_translation_agent.rb:90 |  |
|  |  | Tumblr | reads blog likes and publishes posts via Tumblr v2 API | lib/tumblr_api_client.rb:29 |  |
|  |  | Threads | reads posts and publishes threads via Meta Threads Graph API | lib/threads_api_client.rb:14 |  |
|  |  | Raindrop.io | reads and creates bookmarks via Raindrop REST v1 API | lib/raindrop_api_client.rb:10 |  |
| GET |  | atlassian.jira | queries Jira issues by JQL | app/models/agents/jira_agent.rb:125 |  |
| POST | /1/messages.json | pushover | sends mobile push notifications | app/models/agents/pushover_agent.rb:132 |  |
|  |  | pushbullet | sends pushes and registers stream devices | app/models/agents/pushbullet_agent.rb:105 |  |
| GET |  | aftership | polls shipment tracking status | app/models/agents/aftership_agent.rb:105 |  |
| GET |  | Pirate Weather | fetches daily weather forecasts | app/models/agents/weather_agent.rb:136 |  |
|  |  | HipChat | posts messages to HipChat rooms | app/models/agents/hipchat_agent.rb:89 |  |
|  |  | Weibo | reads and publishes Sina Weibo statuses | lib/weibo_api_client.rb:12 |  |
| GET | /message | Wit.ai | extracts NLP intents and entities | app/models/agents/witai_agent.rb:58 |  |
| GET |  | PhantomJsCloud | renders JavaScript-heavy web pages via PhantomJsCloud | app/models/agents/phantom_js_cloud_agent.rb:127 |  |
| GET |  | NextBus | fetches public transit XML arrival predictions | app/models/agents/public_transport_agent.rb:68 |  |
| GET |  | StubHub | fetches ticket listing catalog entries | app/models/agents/stubhub_agent.rb:78 |  |
|  |  | IMAP mail server | selects and searches IMAP folders | app/models/agents/imap_folder_agent.rb:376 |  |
|  |  | MQTT broker | subscribes to and publishes MQTT topics | app/models/agents/mqtt_agent.rb:96 |  |
|  |  | XMPP server | receives and sends XMPP chat messages | app/models/agents/jabber_agent.rb:75 |  |
|  |  | FTP server | lists FTP directories and uploads files | app/models/agents/ftpsite_agent.rb:153 |  |
| GET |  | github | scrapes GHCR package download counters | lib/container_downloads.rb:28 |  |
| GET |  | docker-hub | fetches Docker Hub pull_count JSON | lib/container_downloads.rb:28 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/users | SQL table | app/models/user.rb:2, db/migrate/20120728210244_devise_create_users.rb:3 | entità | app/controllers/users/registrations_controller.rb::RegistrationsController, app/controllers/admin/users_controller.rb::Admin::UsersController.create, app/controllers/admin/users_controller.rb::Admin::UsersController.update, app/controllers/admin/users_controller.rb::Admin::UsersController.destroy, app/controllers/admin/users_controller.rb::Admin::UsersController.deactivate, app/controllers/admin/users_controller.rb::Admin::UsersController.activate, db/seeds/seeder.rb::Seeder.seed | app/models/user.rb::User.find_first_by_auth_conditions, app/controllers/admin/users_controller.rb::Admin::UsersController.index, app/controllers/web_requests_controller.rb::WebRequestsController.handle_request |
| database/agents | SQL table (STI across 74 Agent subclasses) | app/models/agent.rb:6, db/migrate/20121220053905_create_agents.rb:3 | entità | app/controllers/agents_controller.rb::AgentsController.create, app/controllers/agents_controller.rb::AgentsController.update, app/controllers/agents_controller.rb::AgentsController.destroy, app/controllers/agents_controller.rb::AgentsController.destroy_memory, app/controllers/scenarios_controller.rb::ScenariosController.enable_or_disable_all_agents, app/importers/scenario_import.rb::ScenarioImport.import, app/jobs/agent_check_job.rb::AgentCheckJob.perform, app/jobs/agent_receive_job.rb::AgentReceiveJob.perform, app/models/service.rb::Service.disable_agents | app/controllers/agents_controller.rb::AgentsController.index, app/controllers/agents_controller.rb::AgentsController.show, app/controllers/diagrams_controller.rb::DiagramsController.show, app/controllers/web_requests_controller.rb::WebRequestsController.handle_request, app/models/agent.rb::Agent.receive!, app/jobs/agent_check_job.rb::AgentCheckJob.perform |
| database/events | SQL table | app/models/event.rb:6, db/migrate/20121216025930_create_events.rb:3 | entità | app/models/agent.rb::Agent.create_event, app/controllers/events_controller.rb::EventsController.reemit, app/controllers/events_controller.rb::EventsController.destroy, app/controllers/agents_controller.rb::AgentsController.remove_events, app/jobs/agent_reemit_job.rb::AgentReemitJob.perform, app/models/event.rb::Event.cleanup_expired! | app/controllers/events_controller.rb::EventsController.index, app/controllers/events_controller.rb::EventsController.show, app/controllers/worker_status_controller.rb::WorkerStatusController.show, app/models/agent.rb::Agent.receive!, app/jobs/agent_receive_job.rb::AgentReceiveJob.perform |
| database/links | SQL join table (source_id -> receiver_id) | app/models/link.rb:2, db/migrate/20121222074732_create_links.rb:3 | entità | app/controllers/agents_controller.rb::AgentsController.create, app/controllers/agents_controller.rb::AgentsController.update, app/importers/scenario_import.rb::ScenarioImport.import | app/models/agent.rb::Agent.receive!, app/controllers/diagrams_controller.rb::DiagramsController.show |
| database/control_links | SQL join table (controller_id -> control_target_id) | app/models/control_link.rb:2, db/migrate/20140901143732_add_control_links.rb:3 | entità | app/controllers/agents_controller.rb::AgentsController.create, app/controllers/agents_controller.rb::AgentsController.update, app/importers/scenario_import.rb::ScenarioImport.import | app/controllers/diagrams_controller.rb::DiagramsController.show, app/models/agents/commander_agent.rb::CommanderAgent, app/models/agents/scheduler_agent.rb::SchedulerAgent |
| database/agent_logs | SQL table | app/models/agent_log.rb:4, db/migrate/20130819160603_create_agent_logs.rb:3 | entità | app/models/agent_log.rb::AgentLog.log_for_agent, app/controllers/logs_controller.rb::LogsController.clear | app/controllers/logs_controller.rb::LogsController.index |
| database/scenarios | SQL table | app/models/scenario.rb:1, db/migrate/20140509170420_create_scenarios.rb:3 | entità | app/controllers/scenarios_controller.rb::ScenariosController.create, app/controllers/scenarios_controller.rb::ScenariosController.update, app/controllers/scenarios_controller.rb::ScenariosController.destroy, app/importers/scenario_import.rb::ScenarioImport.import | app/controllers/scenarios_controller.rb::ScenariosController.index, app/controllers/scenarios_controller.rb::ScenariosController.show, app/controllers/scenarios_controller.rb::ScenariosController.export |
| database/scenario_memberships | SQL join table | app/models/scenario_membership.rb:1, db/migrate/20140509170443_create_scenario_memberships.rb:3 | entità | app/controllers/agents_controller.rb::AgentsController.leave_scenario, app/controllers/scenarios_controller.rb::ScenariosController.update, app/importers/scenario_import.rb::ScenarioImport.import | app/controllers/scenarios_controller.rb::ScenariosController.show |
| database/services | SQL table (OAuth tokens) | app/models/service.rb:1, db/migrate/20140515211100_create_services.rb:3 | entità | app/controllers/omniauth_callbacks_controller.rb::OmniauthCallbacksController.action_missing, app/controllers/services_controller.rb::ServicesController.destroy, app/controllers/services_controller.rb::ServicesController.toggle_availability, app/models/service.rb::Service.refresh_token! | app/controllers/services_controller.rb::ServicesController.index, app/concerns/oauthable.rb::Oauthable |
| database/user_credentials | SQL table | app/models/user_credential.rb:1, db/migrate/20140121075418_create_user_credentials.rb:3 | entità | app/controllers/user_credentials_controller.rb::UserCredentialsController.create, app/controllers/user_credentials_controller.rb::UserCredentialsController.update, app/controllers/user_credentials_controller.rb::UserCredentialsController.destroy, app/controllers/user_credentials_controller.rb::UserCredentialsController.import | app/controllers/user_credentials_controller.rb::UserCredentialsController.index, app/models/agent.rb::Agent.credential |
| database/delayed_jobs | SQL table backing ActiveJob :delayed_job adapter | config/application.rb:76, db/migrate/20121223203701_create_delayed_jobs.rb:3, config/initializers/delayed_job.rb:16 | coda | app/models/agent.rb::Agent.async_check, app/models/agent.rb::Agent.async_receive, lib/huginn_scheduler.rb::HuginnScheduler.run_schedule, lib/huginn_scheduler.rb::HuginnScheduler.propagate!, lib/huginn_scheduler.rb::HuginnScheduler.cleanup_expired_events!, lib/huginn_scheduler.rb::HuginnScheduler.cleanup_failed_jobs!, app/controllers/agents_controller.rb::AgentsController.reemit_events, app/controllers/jobs_controller.rb::JobsController.run, app/controllers/jobs_controller.rb::JobsController.destroy, app/controllers/jobs_controller.rb::JobsController.destroy_failed, app/controllers/jobs_controller.rb::JobsController.destroy_all, app/controllers/jobs_controller.rb::JobsController.retry_queued | lib/delayed_job_worker.rb::DelayedJobWorker.run, bin/delayed_job_master, app/controllers/jobs_controller.rb::JobsController.index, app/controllers/worker_status_controller.rb::WorkerStatusController.show, app/jobs/agent_propagate_job.rb::AgentPropagateJob.can_enqueue? |
| cookies/_huginn_session | Rails cookie session store | config/initializers/session_store.rb:3 | entità | app/controllers/admin/users_controller.rb::Admin::UsersController.switch_to_user, app/controllers/admin/users_controller.rb::Admin::UsersController.switch_back | app/controllers/application_controller.rb::ApplicationController, app/views/layouts/_navigation.html.erb:63 |
| files/local_secret | tmp/local_secret.txt fallback secret_key_base in dev/test | config/application.rb:39 | filesystem | config/application.rb:44 | config/application.rb:41 |
| files/url_polyfill | tmp/build/url-polyfill.js built by esbuild | package.json:11, app/models/agents/java_script_agent.rb:17 | filesystem | lib/tasks/javascript_agent.rake:4 | app/models/agents/java_script_agent.rb:17 |
| files/local_watched | local disk files watched/written by LocalFileAgent and read by ReadFileAgent | app/models/agents/local_file_agent.rb:162, app/models/agents/read_file_agent.rb:1 | filesystem | app/models/agents/local_file_agent.rb::LocalFileAgent.receive | app/models/agents/local_file_agent.rb::LocalFileAgent.check, app/models/agents/read_file_agent.rb::ReadFileAgent |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| .env.example:4 | APP_SECRET_TOKEN | config/application.rb:36, lib/gemfile_helper.rb:77, bin/pre_runner_boot.rb:11 |
| config/application.rb:37 | SECRET_KEY_BASE | config/application.rb:37 |
| .env.example:9 | DOMAIN | config/environments/development.rb:7, config/environments/production.rb:85, config/initializers/devise.rb:269 |
| .env.example:10 | PORT | config/puma.rb:30, deployment/heroku/puma.rb:27 |
| config/puma.rb:30 | IP | config/puma.rb:27, config/puma.rb:30 |
| .env.example:19 | DATABASE_ADAPTER | Gemfile:198, config/database.yml:2, config/initializers/delayed_job.rb:24 |
| .env.example:21 | DATABASE_NAME | config/database.yml:4, config/database.yml:31 |
| .env.example:25 | DATABASE_HOST | config/database.yml:8, config/database.yml:24, config/database.yml:35 |
| .env.example:26 | DATABASE_PORT | config/database.yml:9, config/database.yml:25, config/database.yml:36 |
| .env.example:23 | DATABASE_USERNAME | config/database.yml:6, config/database.yml:21, config/database.yml:33 |
| .env.example:24 | DATABASE_PASSWORD | config/database.yml:7, config/database.yml:22, config/database.yml:34 |
| .env.example:36 | NATIVE_JSON_COLUMNS | config/application.rb:51 |
| .env.example:57 | INVITATION_CODE | app/models/user.rb:8 |
| .env.example:60 | SKIP_INVITATION_CODE | app/models/user.rb:79 |
| .env.example:63 | REQUIRE_CONFIRMED_EMAIL | app/models/user.rb:6 |
| .env.example:120 | SMTP_SERVER | config/initializers/action_mailer.rb:2 |
| .env.example:121 | SMTP_PORT | config/initializers/action_mailer.rb:3 |
| .env.example:126 | SMTP_USER_NAME | config/initializers/action_mailer.rb:7 |
| .env.example:127 | SMTP_PASSWORD | config/initializers/action_mailer.rb:12 |
| .env.example:137 | EMAIL_FROM_ADDRESS | app/mailers/system_mailer.rb:2, config/initializers/devise.rb:16 |
| .env.example:186 | OPENAI_API_KEY | app/concerns/openai_concern.rb:97 |
| .env.example:190 | OPENAI_BASE_URL | app/concerns/openai_concern.rb:85 |
| .env.example:253 | OUTBOUND_PROXY | lib/outbound_proxy.rb:21 |
| .env.example:261 | AGENT_PROXY | lib/outbound_proxy.rb:25 |
| .env.example:204 | ADDITIONAL_GEMS | Gemfile:213, lib/gemfile_helper.rb:49 |
| .env.example:237 | ENABLE_INSECURE_AGENTS | app/models/agents/local_file_agent.rb:12, app/models/agents/shell_command_agent.rb:9 |
| .env.example:288 | USE_GRAPHVIZ_DOT | app/helpers/dot_helper.rb:28 |
| .env.example:283 | USE_JQ | app/models/agents/jq_agent.rb:13 |
| docker/scripts/setup_env:99 | SEED_USERNAME | db/seeds/seeder.rb:13 |
| docker/scripts/setup_env:98 | SEED_PASSWORD | db/seeds/seeder.rb:8 |
| docker/scripts/setup_env:97 | SEED_EMAIL | db/seeds/seeder.rb:12 |
| .env.example:327 | DELAYED_JOB_WORKERS | config/delayed_job_master.rb:10 |
| .env.example:311 | DELAYED_JOB_MAX_RUNTIME | config/initializers/delayed_job.rb:3 |
| .env.example:330 | DELAYED_JOB_MAX_MEMORY | config/delayed_job_master.rb:14 |
| config/puma.rb:33 | WEB_CONCURRENCY | config/puma.rb:33 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | also_in | from_docs | configured_in | note | shell | before | env | whole_system | runner | scope | surface | port | port_in | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | .@bundler |  |  | . | mise, install | convention | dichiarato | mise.toml:2 | ruby = "4.0.10" | Installs the pinned Ruby 4.0.10 runtime declared in mise.toml. | `{"files": [{"name": "mise.toml", "at": "mise.toml:1"}], "tools": [{"name": "mise", "at": "mise.toml:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | huginn |  |  | . | npm, exec, --yes, --package=npm@11.19.1, --, npm, ci | ci | dichiarato | .github/workflows/ci.yml:80 | npm exec --yes --package=npm@11.19.1 -- npm ci | Installs exact Node.js packages (Font Awesome, Leaflet, vanilla-jsoneditor, esbuild, whatwg-url-without-unicode) in CI. | `{"files": [{"name": "package.json", "at": "package.json:1"}, {"name": "package-lock.json", "at": "package-lock.json:1"}], "tools": [{"name": "npm", "at": ".github/workflows/ci.yml:80"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | huginn |  |  | . | npm, exec, --yes, --package=npm@11.19.1, --, npm, ci, --omit=dev | project | dichiarato | docker/multi-process/Dockerfile:54 | npm exec --yes --package=npm@11.19.1 -- npm ci --omit=dev | Installs production npm dependencies inside the multi-process and single-process Docker images. | `{"files": [{"name": "package.json", "at": "package.json:1"}, {"name": "package-lock.json", "at": "package-lock.json:1"}], "tools": [{"name": "npm", "at": "docker/multi-process/Dockerfile:54"}]}` | not measured | docker/single-process/Dockerfile:51 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | huginn |  |  | . | npm, install | project | dichiarato | README.md:72 | npm install | Installs Node.js frontend and URL polyfill packages for local development or manual server installs. | `{"files": [{"name": "package.json", "at": "package.json:1"}], "tools": [{"name": "npm", "at": "README.md:72"}]}` | not measured | doc/manual/installation.md:291 | yes | package.json:3 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | cp, .env.example, .env | project | dichiarato | app/views/devise/registrations/new.html.erb:27 | cp .env.example .env | Creates the local .env file from .env.example required by GemfileHelper.load_dotenv unless CI=true or APP_SECRET_TOKEN is set. | `{"files": [{"name": ".env.example", "at": ".env.example:4"}]}` | not measured | README.md:70 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | bin/setup | project | dichiarato | bin/setup:1 | #!/usr/bin/env ruby | Runs the Rails development setup script (installs Bundler and gems, prepares the database, clears logs/tmp, restarts server). | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "files": [{"name": "Gemfile", "at": "Gemfile:1"}, {"name": ".env", "at": "lib/gemfile_helper.rb:28"}], "tools": [{"name": "ruby", "at": "mise.toml:2"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | bin/setup | . | gem, install, bundler, --conservative | project | dichiarato | bin/setup:17 | gem install bundler --conservative | Installs Bundler if not already available. | `{"tools": [{"name": "ruby", "at": "mise.toml:2"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | bin/setup | . | bundle, install | project | dichiarato | bin/setup:18 | bundle install | Installs Ruby gems declared in Gemfile and Gemfile.lock. | `{"env": [{"name": "APP_SECRET_TOKEN", "at": "lib/gemfile_helper.rb:77"}, {"name": "DATABASE_ADAPTER", "at": "Gemfile:198"}], "files": [{"name": "Gemfile", "at": "Gemfile:1"}, {"name": "Gemfile.lock", "at": "Gemfile.lock:1"}], "tools": [{"name": "ruby", "at": "Gemfile:3"}, {"name": "bundler", "at": "Gemfile.lock:914"}]}` | not measured | docker/scripts/setup_env:160, docker/test/scripts/test_env:17 |  |  | Gemfile loads vendored dotenv and raises unless .env exists, CI=true, ON_HEROKU=true, or APP_SECRET_TOKEN is set (lib/gemfile_helper.rb:77). |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | bundle, install | ci | dichiarato | .github/workflows/renovate_bundle_install_ruby.yml:33 | bundle install | Installs gems in the Renovate Ruby version update CI workflow. | `{"files": [{"name": "Gemfile", "at": "Gemfile:1"}, {"name": "Gemfile.lock", "at": "Gemfile.lock:1"}], "tools": [{"name": "ruby", "at": ".github/workflows/renovate_bundle_install_ruby.yml:29"}, {"name": "bundler", "at": "Gemfile.lock:914"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | APP_SECRET_TOKEN=$APP_SECRET_TOKEN, DATABASE_ADAPTER=mysql2, ON_HEROKU=true, bundle, install | project | dichiarato | docker/multi-process/Dockerfile:50 | DATABASE_ADAPTER=mysql2 ON_HEROKU=true bundle install | Installs production gems (without development/test) with both mysql2 and pg adapters during Docker image builds. | `{"env": [{"name": "APP_SECRET_TOKEN", "at": "docker/multi-process/Dockerfile:50"}, {"name": "DATABASE_ADAPTER", "at": "docker/multi-process/Dockerfile:50"}, {"name": "ON_HEROKU", "at": "docker/multi-process/Dockerfile:50"}, {"name": "ADDITIONAL_GEMS", "at": "docker/multi-process/Dockerfile:43"}], "files": [{"name": "Gemfile", "at": "docker/multi-process/Dockerfile:37"}, {"name": "Gemfile.lock", "at": "docker/multi-process/Dockerfile:37"}], "tools": [{"name": "ruby", "at": "docker/multi-process/Dockerfile:11"}, {"name": "bundler", "at": "docker/multi-process/Dockerfile:47"}]}` | not measured | docker/single-process/Dockerfile:47 |  |  | The Dockerfile supplies a literal placeholder for APP_SECRET_TOKEN on this line; replaced here with $APP_SECRET_TOKEN. | yes |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | bin/setup | . | bin/rails, db:prepare | project | dichiarato | bin/setup:26 | bin/rails db:prepare | Creates, migrates, and seeds the development database if it does not yet exist. | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "commands": [{"name": "bundle install", "at": "bin/setup:18"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | bundle, exec, rake, db:create, db:migrate | ci | dichiarato | .github/workflows/ci.yml:83 | bundle exec rake db:create db:migrate | Creates and migrates the test database in GitHub Actions CI before running RSpec. | `{"services": [{"name": "mysql", "at": ".github/workflows/ci.yml:39"}, {"name": "postgres", "at": ".github/workflows/ci.yml:50"}], "env": [{"name": "DATABASE_ADAPTER", "at": ".github/workflows/ci.yml:33"}, {"name": "DATABASE_HOST", "at": ".github/workflows/ci.yml:34"}, {"name": "DATABASE_USERNAME", "at": ".github/workflows/ci.yml:35"}, {"name": "DATABASE_PASSWORD", "at": ".github/workflows/ci.yml:36"}, {"name": "NATIVE_JSON_COLUMNS", "at": ".github/workflows/ci.yml:37"}], "tools": [{"name": "ruby", "at": ".github/workflows/ci.yml:73"}, {"name": "bundler", "at": ".github/workflows/ci.yml:76"}]}` | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["npm", "exec", "--yes", "--package=npm@11.19.1", "--", "npm", "ci"], "declared_in": ".github/workflows/ci.yml:80"}]` |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/test/scripts/test_env | . | bundle, exec, rake, db:create, db:migrate | project | dichiarato | docker/test/scripts/test_env:18 | bundle exec rake db:create db:migrate | Creates and migrates the test database inside the Docker test container before executing specs. | `{"services": [{"name": "mysql", "at": "docker/test/develop.yml:2"}, {"name": "postgres", "at": "docker/test/develop.yml:13"}], "env": [{"name": "RAILS_ENV", "at": "docker/test/scripts/test_env:9"}, {"name": "DATABASE_ADAPTER", "at": "docker/test/develop.yml:34"}, {"name": "DATABASE_HOST", "at": "docker/test/develop.yml:35"}, {"name": "DATABASE_USERNAME", "at": "docker/test/develop.yml:36"}, {"name": "DATABASE_PASSWORD", "at": "docker/test/develop.yml:37"}, {"name": "TEST_DATABASE_NAME", "at": "docker/test/develop.yml:38"}]}` | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "docker/test/scripts/test_env:17"}]` |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/multi-process/scripts/foreman.sh | . | bundle, exec, rake, db:create | project | dichiarato | docker/multi-process/scripts/foreman.sh:22 | bundle exec rake db:create | Creates the configured MySQL or PostgreSQL database. | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "DATABASE_ADAPTER", "at": "config/database.yml:2"}, {"name": "DATABASE_NAME", "at": "config/database.yml:4"}, {"name": "DATABASE_USERNAME", "at": "config/database.yml:6"}, {"name": "DATABASE_PASSWORD", "at": "config/database.yml:7"}, {"name": "DATABASE_HOST", "at": "config/database.yml:8"}, {"name": "DATABASE_PORT", "at": "config/database.yml:9"}], "commands": [{"name": "bundle install", "at": "docker/scripts/setup_env:160"}]}` | not measured | .s2i/bin/run:19, README.md:73 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/multi-process/scripts/foreman.sh | . | bundle, exec, rake, db:migrate | project | dichiarato | docker/multi-process/scripts/foreman.sh:27 | bundle exec rake db:migrate | Runs ActiveRecord database migrations (including native JSON migrations when NATIVE_JSON_COLUMNS is set). | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "DATABASE_ADAPTER", "at": "config/database.yml:2"}, {"name": "NATIVE_JSON_COLUMNS", "at": "config/application.rb:51"}], "commands": [{"name": "bundle exec rake db:create", "at": "docker/multi-process/scripts/foreman.sh:22"}]}` | not measured | .s2i/bin/run:24, app.json:26, README.md:73 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/multi-process/scripts/foreman.sh | . | bundle, exec, rake, db:seed | project | dichiarato | docker/multi-process/scripts/foreman.sh:31 | bundle exec rake db:seed | Seeds the initial administrator account and default starter Scenario idempotently if no users exist. | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "SEED_USERNAME", "at": "db/seeds/seeder.rb:13"}, {"name": "SEED_EMAIL", "at": "db/seeds/seeder.rb:12"}, {"name": "SEED_PASSWORD", "at": "db/seeds/seeder.rb:8"}, {"name": "DEFAULT_SCENARIO_FILE", "at": "app/importers/default_scenario_importer.rb:11"}], "commands": [{"name": "bundle exec rake db:migrate", "at": "docker/multi-process/scripts/foreman.sh:27"}]}` | not measured | .s2i/bin/run:30, README.md:73 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/single-process/scripts/init | . | bundle, exec, rake, db:create, RAILS_ENV=${RAILS_ENV} | project | dichiarato | docker/single-process/scripts/init:18 | bundle exec rake db:create RAILS_ENV=${RAILS_ENV} | Creates the database in the single-process web container when DO_NOT_CREATE_DATABASE is unset. | `{"services": [{"name": "mysql", "at": "docker/single-process/docker-compose.yml:8"}], "env": [{"name": "RAILS_ENV", "at": "docker/single-process/scripts/init:18"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/single-process/scripts/init | . | bundle, exec, rake, db:migrate, RAILS_ENV=${RAILS_ENV} | project | dichiarato | docker/single-process/scripts/init:22 | bundle exec rake db:migrate RAILS_ENV=${RAILS_ENV} | Runs schema migrations in the single-process web container. | `{"services": [{"name": "mysql", "at": "docker/single-process/docker-compose.yml:8"}], "env": [{"name": "RAILS_ENV", "at": "docker/single-process/scripts/init:22"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/single-process/scripts/init | . | bundle, exec, rake, db:abort_if_pending_migrations, RAILS_ENV=${RAILS_ENV} | project | dichiarato | docker/single-process/scripts/init:26 | bundle exec rake db:abort_if_pending_migrations RAILS_ENV=${RAILS_ENV} | Polls until the web container finishes database migrations before booting a single-process worker container. | `{"services": [{"name": "mysql", "at": "docker/single-process/docker-compose.yml:8"}], "env": [{"name": "RAILS_ENV", "at": "docker/single-process/scripts/init:26"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/single-process/scripts/init | . | bundle, exec, rake, db:seed, RAILS_ENV=${RAILS_ENV} | project | dichiarato | docker/single-process/scripts/init:34 | bundle exec rake db:seed RAILS_ENV=${RAILS_ENV} | Seeds the initial admin user and default Scenario in the single-process web container when DO_NOT_SEED is unset. | `{"services": [{"name": "mysql", "at": "docker/single-process/docker-compose.yml:8"}], "env": [{"name": "RAILS_ENV", "at": "docker/single-process/scripts/init:34"}, {"name": "SEED_USERNAME", "at": "db/seeds/seeder.rb:13"}, {"name": "SEED_EMAIL", "at": "db/seeds/seeder.rb:12"}, {"name": "SEED_PASSWORD", "at": "db/seeds/seeder.rb:8"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | docker/multi-process/scripts/foreman.sh | . | rake, database_test:ping | project | dichiarato | docker/multi-process/scripts/foreman.sh:13 | rake database_test:ping | Verifies database connectivity in a retry loop before creating, migrating, and starting Huginn. | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "DATABASE_INITIAL_CONNECT_MAX_RETRIES", "at": "docker/multi-process/scripts/foreman.sh:10"}, {"name": "DATABASE_INITIAL_CONNECT_SLEEP", "at": "docker/multi-process/scripts/foreman.sh:15"}]}` | not measured |  |  | lib/tasks/database_test.rake:3 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | APP_SECRET_TOKEN=$APP_SECRET_TOKEN, DATABASE_ADAPTER=mysql2, ON_HEROKU=true, bundle, exec, bootsnap, precompile, --gemfile, app/, lib/, config/ | project | dichiarato | docker/multi-process/Dockerfile:56 | bundle exec bootsnap precompile --gemfile app/ lib/ config/ | Precompiles Bootsnap Ruby bytecode caches for faster container startup. | `{"env": [{"name": "APP_SECRET_TOKEN", "at": "docker/multi-process/Dockerfile:56"}, {"name": "DATABASE_ADAPTER", "at": "docker/multi-process/Dockerfile:56"}, {"name": "ON_HEROKU", "at": "docker/multi-process/Dockerfile:56"}], "commands": [{"name": "bundle install", "at": "docker/multi-process/Dockerfile:50"}]}` | not measured | docker/single-process/Dockerfile:53 |  |  | The Dockerfile supplies a literal placeholder for APP_SECRET_TOKEN on this line; replaced here with $APP_SECRET_TOKEN. | yes |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | go, install, github.com/stripe/smokescreen@${SMOKESCREEN_COMMIT} | project | dichiarato | docker/multi-process/Dockerfile:9 | go install "github.com/stripe/smokescreen@${SMOKESCREEN_COMMIT}" | Compiles the static Stripe Smokescreen egress proxy binary bundled into the Docker images. | `{"env": [{"name": "SMOKESCREEN_COMMIT", "at": "docker/multi-process/Dockerfile:5"}], "tools": [{"name": "go", "at": "docker/multi-process/Dockerfile:7"}]}` | not measured | docker/single-process/Dockerfile:9 |  |  |  | yes |  | `{"CGO_ENABLED": "0"}` |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | /scripts/prepare | project | dichiarato | docker/multi-process/Dockerfile:18 | /scripts/prepare | Installs OS build libraries, Graphviz, libmysqlclient, libpq, Node.js LTS, and jq in the Docker image. |  | not measured | docker/single-process/Dockerfile:18 |  | docker/scripts/prepare:1 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | /scripts/standalone-packages | project | dichiarato | docker/multi-process/Dockerfile:23 | /scripts/standalone-packages | Installs embedded MySQL 8.4 server and supervisord inside the multi-process standalone Docker image. |  | not measured |  |  | docker/multi-process/scripts/standalone-packages:1 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | .profile.d/graphviz.sh | . | dot, -c | project | dichiarato | .profile.d/graphviz.sh:7 | dot -c | Registers Graphviz plugins on Heroku dyno startup after APT buildpack extraction. | `{"tools": [{"name": "graphviz", "at": "Aptfile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | lib/tasks/production.rake | . | foreman, export, runit, -a, huginn, -l, /home/huginn/huginn/log, /etc/service | project | dichiarato | lib/tasks/production.rake:60 | foreman export runit -a huginn -l /home/huginn/huginn/log /etc/service | Exports the Procfile processes as runit services under /etc/service via sudo bundle exec rake production:export. | `{"files": [{"name": "Procfile", "at": "Procfile:6"}], "tools": [{"name": "foreman", "at": "Gemfile:110"}, {"name": "runit", "at": "lib/tasks/production.rake:11"}]}` | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |  |
| builds | huginn |  |  | . | esbuild, --bundle, --minify, --format=iife, --target=es2020, --outfile=tmp/build/url-polyfill.js, build/url-polyfill-entry.js | project | dichiarato | package.json:11 | esbuild --bundle --minify --format=iife --target=es2020 --outfile=tmp/build/url-polyfill.js build/url-polyfill-entry.js | Bundles the minified WHATWG URL polyfill into tmp/build/url-polyfill.js for JavaScriptAgent's MiniRacer V8 runtime. | `{"files": [{"name": "build/url-polyfill-entry.js", "at": "build/url-polyfill-entry.js:1"}], "commands": [{"name": "npm ci", "at": ".github/workflows/ci.yml:80"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | huginn |  | lib/tasks/javascript_agent.rake | . | npm, run, build | project | dichiarato | lib/tasks/javascript_agent.rake:4 | sh "npm run build" | Runs the package.json esbuild script to produce tmp/build/url-polyfill.js. | `{"files": [{"name": "package.json", "at": "package.json:11"}], "commands": [{"name": "npm ci", "at": ".github/workflows/ci.yml:80"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@bundler |  |  | . | bundle, exec, rake, javascript_agent:build_url_polyfill | project | dichiarato | lib/tasks/javascript_agent.rake:3 | task :build_url_polyfill | Rake bridge task that invokes npm run build and is automatically hooked ahead of assets:precompile and spec. | `{"commands": [{"name": "npm ci", "at": ".github/workflows/ci.yml:80"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@bundler |  |  | . | APP_SECRET_TOKEN=$APP_SECRET_TOKEN, DATABASE_ADAPTER=mysql2, ON_HEROKU=true, bundle, exec, rake, assets:clean, assets:precompile | project | dichiarato | docker/multi-process/Dockerfile:57 | bundle exec rake assets:clean assets:precompile | Precompiles Sprockets CSS/JS/font assets and triggers javascript_agent:build_url_polyfill during Docker builds. | `{"env": [{"name": "APP_SECRET_TOKEN", "at": "docker/multi-process/Dockerfile:57"}, {"name": "DATABASE_ADAPTER", "at": "docker/multi-process/Dockerfile:57"}, {"name": "ON_HEROKU", "at": "docker/multi-process/Dockerfile:57"}], "commands": [{"name": "bundle install", "at": "docker/multi-process/Dockerfile:50"}, {"name": "npm ci --omit=dev", "at": "docker/multi-process/Dockerfile:54"}]}` | not measured | docker/single-process/Dockerfile:54 |  |  | The Dockerfile supplies a literal placeholder for APP_SECRET_TOKEN on this line; replaced here with $APP_SECRET_TOKEN. | yes | `[{"root": ".", "argv": ["npm", "exec", "--yes", "--package=npm@11.19.1", "--", "npm", "ci", "--omit=dev"], "declared_in": "docker/multi-process/Dockerfile:54"}]` |  |  |  |  |  |  |  |  |
| builds | .@bundler |  |  | . | bundle, exec, rake, assets:precompile, RAILS_ENV=production | project | dichiarato | doc/manual/installation.md:292 | bundle exec rake assets:precompile RAILS_ENV=production | Precompiles production Sprockets assets and the URL polyfill bundle on a manual server installation. | `{"env": [{"name": "RAILS_ENV", "at": "doc/manual/installation.md:292"}], "commands": [{"name": "bundle install", "at": "doc/manual/installation.md:272"}, {"name": "npm install", "at": "doc/manual/installation.md:291"}]}` | not measured |  | yes | config/initializers/assets.rb:3 |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "doc/manual/installation.md:291"}]` |  |  |  |  |  |  |  |  |
| builds |  |  |  | docker/multi-process | docker, build, -t, ghcr.io/huginn/huginn, . | project | dichiarato | docker/multi-process/Makefile:2 | docker build -t ghcr.io/huginn/huginn . | Builds the all-in-one multi-process Huginn Docker image. | `{"files": [{"name": "docker/multi-process/Dockerfile", "at": "docker/multi-process/Dockerfile:11"}], "tools": [{"name": "docker", "at": "docker/multi-process/Makefile:2"}]}` | not measured |  |  |  | docker/multi-process/Dockerfile copies paths relative to the repository root (docker/scripts/prepare), so docker build needs context '.' from repo root with -f docker/multi-process/Dockerfile (as used in .github/workflows/ci.yml:226 and docker/multi-process/develop.yml:18). |  |  |  | yes |  |  |  |  |  |  |
| builds |  |  |  | . | docker, build, --rm=true, --tag={yourname}/huginn, -f, docker/single-process/Dockerfile, . | project | dichiarato | docker/single-process/README.md:141 | docker build --rm=true --tag={yourname}/huginn -f docker/single-process/Dockerfile . | Builds the single-process Huginn Docker image from the repository root. | `{"files": [{"name": "docker/single-process/Dockerfile", "at": "docker/single-process/Dockerfile:11"}], "tools": [{"name": "docker", "at": "docker/single-process/README.md:141"}]}` | not measured |  | yes | docker/single-process/Dockerfile:11 |  |  |  |  | yes |  |  |  |  |  |  |
| builds | .@bundler |  |  | docker/test | docker, compose, -f, develop.yml, build | project | dichiarato | docker/test/README.md:15 | docker compose -f develop.yml build | Builds the Chrome-enabled Huginn test container images defined in docker/test/develop.yml. | `{"files": [{"name": "docker/test/develop.yml", "at": "docker/test/develop.yml:1"}, {"name": "docker/test/Dockerfile", "at": "docker/test/Dockerfile:1"}], "tools": [{"name": "docker", "at": "docker/test/README.md:15"}]}` | not measured |  | yes | docker/test/develop.yml:27 |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@bundler |  |  | . | docker, build, -f, docker/test/Dockerfile, . | convention | dichiarato | docker/test/Dockerfile:2 | FROM ${HUGINN_IMAGE} | Builds the Huginn test Docker image with Google Chrome and ChromeDriver on top of HUGINN_IMAGE. | `{"env": [{"name": "HUGINN_IMAGE", "at": "docker/test/Dockerfile:1"}], "tools": [{"name": "docker", "at": "docker/test/Dockerfile:2"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | .@bundler | Web app |  | . | bundle, exec, rake | ci | dichiarato | .github/workflows/ci.yml:86 | bundle exec rake | Runs the full RSpec unit, controller/integration, and Capybara/Selenium headless Chrome feature test suite in CI across MySQL 8.4 and PostgreSQL. | `{"services": [{"name": "mysql", "at": ".github/workflows/ci.yml:39"}, {"name": "postgres", "at": ".github/workflows/ci.yml:50"}], "env": [{"name": "DATABASE_ADAPTER", "at": ".github/workflows/ci.yml:33"}, {"name": "DATABASE_HOST", "at": ".github/workflows/ci.yml:34"}, {"name": "DATABASE_USERNAME", "at": ".github/workflows/ci.yml:35"}, {"name": "DATABASE_PASSWORD", "at": ".github/workflows/ci.yml:36"}, {"name": "NATIVE_JSON_COLUMNS", "at": ".github/workflows/ci.yml:37"}, {"name": "CI", "at": "spec/rails_helper.rb:6"}], "tools": [{"name": "ruby", "at": ".github/workflows/ci.yml:73"}, {"name": "bundler", "at": ".github/workflows/ci.yml:76"}, {"name": "npm", "at": ".github/workflows/ci.yml:80"}, {"name": "google-chrome", "at": "spec/capybara_helper.rb:37"}]}` | not measured |  |  |  | Default Rake task invokes spec (enhanced with javascript_agent:build_url_polyfill at lib/tasks/javascript_agent.rake:9). Capybara binds an ephemeral localhost port. |  | `[{"root": ".", "argv": ["npm", "exec", "--yes", "--package=npm@11.19.1", "--", "npm", "ci"], "declared_in": ".github/workflows/ci.yml:80"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:create", "db:migrate"], "declared_in": ".github/workflows/ci.yml:83"}]` |  |  | rspec | ui | web |  |  |  |
| tests | .@bundler | Web app |  | . | bundle, exec, rake | project | dichiarato | docker/test/Dockerfile:43 | CMD ["bundle", "exec", "rake"] | Runs the full RSpec and Capybara/Selenium test suite inside the test Docker container. | `{"services": [{"name": "mysql", "at": "docker/test/develop.yml:2"}, {"name": "postgres", "at": "docker/test/develop.yml:13"}], "env": [{"name": "RAILS_ENV", "at": "docker/test/Dockerfile:38"}, {"name": "CHROME_BIN", "at": "docker/test/Dockerfile:37"}, {"name": "DATABASE_ADAPTER", "at": "docker/test/develop.yml:34"}, {"name": "DATABASE_HOST", "at": "docker/test/develop.yml:35"}, {"name": "DATABASE_USERNAME", "at": "docker/test/develop.yml:36"}, {"name": "DATABASE_PASSWORD", "at": "docker/test/develop.yml:37"}, {"name": "TEST_DATABASE_NAME", "at": "docker/test/develop.yml:38"}, {"name": "CI", "at": "docker/test/develop.yml:32"}], "tools": [{"name": "google-chrome", "at": "docker/test/Dockerfile:18"}, {"name": "chromedriver", "at": "docker/test/Dockerfile:32"}]}` | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "docker/test/scripts/test_env:17"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:create", "db:migrate"], "declared_in": "docker/test/scripts/test_env:18"}]` |  |  | rspec | ui | web |  |  |  |
| tests |  | Web app |  | docker/test | docker, compose, -f, develop.yml, run, --rm, test_mysql | project | dichiarato | docker/test/README.md:20 | docker compose -f develop.yml run --rm test_mysql | Starts the MySQL 8.4 container and runs the full RSpec and Capybara test suite against it. | `{"services": [{"name": "mysql", "at": "docker/test/develop.yml:2"}], "tools": [{"name": "docker", "at": "docker/test/README.md:20"}]}` | not measured |  | yes | docker/test/develop.yml:25 |  |  | `[{"root": "docker/test", "argv": ["docker", "compose", "-f", "develop.yml", "build"], "declared_in": "docker/test/README.md:15"}]` |  | yes | rspec | ui | web |  |  |  |
| tests |  | Web app |  | docker/test | docker, compose, -f, develop.yml, run, --rm, test_postgres | project | dichiarato | docker/test/README.md:26 | docker compose -f develop.yml run --rm test_postgres | Starts the PostgreSQL container and runs the full RSpec and Capybara test suite against it. | `{"services": [{"name": "postgres", "at": "docker/test/develop.yml:13"}], "tools": [{"name": "docker", "at": "docker/test/README.md:26"}]}` | not measured |  | yes | docker/test/develop.yml:45 |  |  | `[{"root": "docker/test", "argv": ["docker", "compose", "-f", "develop.yml", "build"], "declared_in": "docker/test/README.md:15"}]` |  | yes | rspec | ui | web |  |  |  |
| tests | .@bundler |  |  | . | bundle, exec, rake, spec:nofeatures | project | dichiarato | lib/tasks/rspec.rake:4 | RSpec::Core::RakeTask.new(:nofeatures) | Runs all non-browser RSpec suites (models, controllers, jobs, concerns, lib, migrations, helpers, requests) without loading Capybara or Chrome. | `{"services": [{"name": "mysql", "at": "config/database.yml:17"}], "env": [{"name": "RAILS_ENV", "at": "spec/rails_helper.rb:1"}, {"name": "RSPEC_TASK", "at": "lib/tasks/rspec.rake:5"}, {"name": "DATABASE_ADAPTER", "at": "config/database.yml:17"}, {"name": "TEST_DATABASE_NAME", "at": "config/database.yml:19"}]}` | not measured |  |  |  | Requires tmp/build/url-polyfill.js built beforehand via npm run build because lib/tasks/javascript_agent.rake:8 enhances only assets:precompile and spec, not spec:nofeatures, while spec/models/agents/java_script_agent_spec.rb exercises URL polyfill fetch. |  | `[{"root": ".", "argv": ["npm", "run", "build"], "declared_in": "lib/tasks/javascript_agent.rake:4"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:create", "db:migrate"], "declared_in": ".github/workflows/ci.yml:83"}]` |  |  | rspec | integration |  |  |  |  |
| tests | .@bundler | Web app |  | . | bundle, exec, rspec | project | dichiarato | README.md:88 | bundle exec rspec | Runs all RSpec tests directly including Capybara feature specs. | `{"services": [{"name": "mysql", "at": "config/database.yml:17"}], "env": [{"name": "RAILS_ENV", "at": "spec/rails_helper.rb:1"}, {"name": "DATABASE_ADAPTER", "at": "config/database.yml:17"}, {"name": "USE_HEADED_CHROME", "at": "spec/capybara_helper.rb:40"}, {"name": "CHROME_BIN", "at": "spec/capybara_helper.rb:23"}], "tools": [{"name": "google-chrome", "at": "spec/capybara_helper.rb:37"}]}` | not measured | CONTRIBUTING.md:19 | yes | bin/rspec:8 | Requires tmp/build/url-polyfill.js to be built beforehand via npm run build because javascript_agent:build_url_polyfill only hooks rake spec. |  | `[{"root": ".", "argv": ["npm", "run", "build"], "declared_in": "lib/tasks/javascript_agent.rake:4"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:create", "db:migrate"], "declared_in": ".github/workflows/ci.yml:83"}]` |  |  | rspec | ui | web |  |  |  |
| tests | .@bundler |  |  | . | bundle, exec, rspec, spec/lib/container_downloads_spec.rb | ci | dichiarato | .github/workflows/container-downloads.yml:48 | bundle exec rspec spec/lib/container_downloads_spec.rb | Runs the standalone unit spec for GHCR and Docker Hub download counter collection in CI. | `{"tools": [{"name": "ruby", "at": ".github/workflows/container-downloads.yml:45"}, {"name": "bundler", "at": ".github/workflows/container-downloads.yml:46"}]}` | not measured |  |  |  |  |  |  |  |  | rspec | unit |  |  |  |  |
| starts | .@bundler | Web app |  | . | bundle, exec, puma, -C, config/puma.rb | project | dichiarato | Procfile:6 | bundle exec puma -C config/puma.rb | Starts the Rails web application under Puma (binds 0.0.0.0:3000 by default, or tmp/sockets/puma.sock in production when IP and PORT are blank). | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "APP_SECRET_TOKEN", "at": "config/application.rb:36"}, {"name": "PORT", "at": "config/puma.rb:30"}, {"name": "IP", "at": "config/puma.rb:30"}, {"name": "RAILS_ENV", "at": "config/puma.rb:5"}, {"name": "WEB_CONCURRENCY", "at": "config/puma.rb:33"}, {"name": "RAILS_MAX_THREADS", "at": "config/puma.rb:24"}, {"name": "DATABASE_ADAPTER", "at": "config/database.yml:2"}, {"name": "DATABASE_NAME", "at": "config/database.yml:4"}, {"name": "DATABASE_USERNAME", "at": "config/database.yml:6"}, {"name": "DATABASE_PASSWORD", "at": "config/database.yml:7"}, {"name": "DOMAIN", "at": "config/environments/development.rb:7"}], "files": [{"name": "config/puma.rb", "at": "config/puma.rb:1"}]}` | not measured | docker/single-process/scripts/init:39 |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "README.md:72"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:create"], "declared_in": "docker/multi-process/scripts/foreman.sh:22"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:seed"], "declared_in": "docker/multi-process/scripts/foreman.sh:31"}]` |  |  |  |  | web | 3000 | config/puma.rb:30 |  |
| starts | .@bundler |  |  | . | bundle, exec, rails, runner, bin/threaded.rb | project | dichiarato | Procfile:7 | bundle exec rails runner bin/threaded.rb | Starts the headless all-in-one threaded AgentRunner worker (HuginnScheduler, DelayedJobWorker, JabberAgent, and LocalFileAgent). | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "APP_SECRET_TOKEN", "at": "bin/pre_runner_boot.rb:11"}, {"name": "DATABASE_ADAPTER", "at": "config/database.yml:2"}, {"name": "SCHEDULER_FREQUENCY", "at": "lib/agent_runner.rb:17"}, {"name": "DELAYED_JOB_MAX_RUNTIME", "at": "config/initializers/delayed_job.rb:3"}, {"name": "DELAYED_JOB_SLEEP_DELAY", "at": "config/initializers/delayed_job.rb:7"}], "files": [{"name": "bin/threaded.rb", "at": "bin/threaded.rb:5"}]}` | not measured | deployment/heroku/puma.rb:3 |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}]` |  |  |  |  |  |  |  |  |
| starts | .@bundler |  |  | . | bundle, exec, rails, runner, bin/agent_runner.rb | project | dichiarato | Procfile:11 | bundle exec rails runner bin/agent_runner.rb | Starts the headless AgentRunner process without DelayedJobWorker (runs HuginnScheduler and LongRunnable agents alongside delayed_job_master). | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "APP_SECRET_TOKEN", "at": "bin/pre_runner_boot.rb:11"}, {"name": "DATABASE_ADAPTER", "at": "config/database.yml:2"}, {"name": "SCHEDULER_FREQUENCY", "at": "lib/agent_runner.rb:17"}], "files": [{"name": "bin/agent_runner.rb", "at": "bin/agent_runner.rb:9"}]}` | not measured | Procfile:26, UPGRADING.md:130 |  |  | Commented out in Procfile as the opt-in multi-process worker topology paired with delayed_job_master. |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}]` |  |  |  |  |  |  |  |  |
| starts | .@bundler |  |  | . | env, DELAYED_JOB_WORKERS=2, bundle, exec, bin/delayed_job_master, -c, config/delayed_job_master.rb | project | dichiarato | Procfile:12 | env DELAYED_JOB_WORKERS=2 bundle exec bin/delayed_job_master -c config/delayed_job_master.rb | Starts the headless multi-process Delayed::Master worker supervisor consuming the SQL delayed_jobs queue with memory limits and watchdog supervision. | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "DELAYED_JOB_WORKERS", "at": "config/delayed_job_master.rb:10"}, {"name": "DELAYED_JOB_MAX_MEMORY", "at": "config/delayed_job_master.rb:14"}, {"name": "DELAYED_JOB_MAX_RUNTIME", "at": "config/initializers/delayed_job.rb:3"}, {"name": "DELAYED_JOB_SLEEP_DELAY", "at": "config/initializers/delayed_job.rb:7"}, {"name": "DELAYED_JOB_SHUTDOWN_GRACE", "at": "lib/delayed_job_watchdog/master.rb:46"}, {"name": "APP_SECRET_TOKEN", "at": "config/application.rb:36"}, {"name": "DATABASE_ADAPTER", "at": "config/database.yml:2"}], "files": [{"name": "config/delayed_job_master.rb", "at": "config/delayed_job_master.rb:1"}]}` | not measured | Procfile:27, UPGRADING.md:131 |  |  | Commented out in Procfile as the opt-in multi-process replacement for the in-thread DelayedJobWorker inside bin/threaded.rb. |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}]` |  |  |  |  |  |  |  |  |
| starts |  | Web app | docker/multi-process/scripts/foreman.sh | . | bundle, exec, foreman, start | project | dichiarato | docker/multi-process/scripts/foreman.sh:35 | bundle exec foreman start | Starts the whole Huginn system (Puma web server and Procfile background workers) together via Foreman. | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "APP_SECRET_TOKEN", "at": "config/application.rb:36"}, {"name": "PORT", "at": "config/puma.rb:30"}, {"name": "DATABASE_ADAPTER", "at": "config/database.yml:2"}, {"name": "DATABASE_NAME", "at": "config/database.yml:4"}, {"name": "DATABASE_USERNAME", "at": "config/database.yml:6"}, {"name": "DATABASE_PASSWORD", "at": "config/database.yml:7"}], "files": [{"name": "Procfile", "at": "Procfile:6"}], "tools": [{"name": "foreman", "at": "Gemfile:110"}]}` | not measured | README.md:74 |  |  |  |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "README.md:72"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:create"], "declared_in": "docker/multi-process/scripts/foreman.sh:22"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:seed"], "declared_in": "docker/multi-process/scripts/foreman.sh:31"}]` |  | yes |  |  | web | 3000 | config/puma.rb:30 |  |
| starts |  | Web app |  | . | bundle, exec, puma, -C, ./deployment/heroku/puma.rb | project | dichiarato | deployment/heroku/Procfile.heroku:4 | bundle exec puma -C ./deployment/heroku/puma.rb | Starts the whole Huginn system in one Heroku dyno: Puma web server spawning and supervising bin/threaded.rb as a child process. | `{"services": [{"name": "postgres", "at": "app.json:28"}], "env": [{"name": "PORT", "at": "deployment/heroku/puma.rb:27"}, {"name": "RAILS_ENV", "at": "deployment/heroku/puma.rb:2"}, {"name": "ON_HEROKU", "at": "app.json:18"}, {"name": "APP_SECRET_TOKEN", "at": "app.json:14"}, {"name": "DATABASE_URL", "at": "bin/setup_heroku:93"}], "files": [{"name": "deployment/heroku/puma.rb", "at": "deployment/heroku/puma.rb:1"}]}` | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "app.json:26"}]` |  | yes |  |  | web | 3000 | deployment/heroku/puma.rb:27 |  |
| starts |  | Web app |  | . | .s2i/bin/run | project | dichiarato | .s2i/bin/run:39 | exec bundle exec ${WORKER_CMD} | OpenShift S2I container entrypoint that creates, migrates, and seeds the database then execs WORKER_CMD (defaulting to Heroku single-dyno Puma + threaded worker). | `{"services": [{"name": "mysql", "at": "config/database.yml:29"}], "env": [{"name": "WORKER_CMD", "at": ".s2i/bin/run:36"}, {"name": "RACK_ENV", "at": ".s2i/bin/run:34"}, {"name": "DATABASE_HOST", "at": ".s2i/bin/run:5"}, {"name": "DATABASE_PORT", "at": ".s2i/bin/run:11"}, {"name": "DO_NOT_CREATE_DATABASE", "at": ".s2i/bin/run:17"}, {"name": "DO_NOT_MIGRATE", "at": ".s2i/bin/run:22"}, {"name": "DO_NOT_SEED", "at": ".s2i/bin/run:27"}]}` | not measured |  |  |  |  |  |  |  | yes |  |  | web | 3000 | deployment/heroku/puma.rb:27 |  |
| starts |  | Web app |  | . | bundle, exec, rake, production:start | project | dichiarato | doc/manual/installation.md:378 | bundle exec rake production:start | Starts all Foreman-exported runit Huginn services (web and workers) on a manual Linux server behind Nginx. | `{"tools": [{"name": "runit", "at": "lib/tasks/production.rake:11"}, {"name": "nginx", "at": "deployment/nginx/huginn:12"}]}` | not measured |  | yes | lib/tasks/production.rake:36 | In production with IP and PORT blank, Puma binds unix://tmp/sockets/puma.sock (config/puma.rb:28) proxied by Nginx on ports 80/443 (deployment/nginx/huginn:18, deployment/nginx/huginn-ssl:35). |  | `[{"root": ".", "argv": ["foreman", "export", "runit", "-a", "huginn", "-l", "/home/huginn/huginn/log", "/etc/service"], "declared_in": "lib/tasks/production.rake:60"}]` |  | yes |  |  | web |  |  |  |
| starts |  | Web app |  | . | /scripts/init | project | dichiarato | docker/multi-process/Dockerfile:71 | CMD ["/scripts/init"] | Multi-process Docker container CMD that prepares /tmp/.env, optionally disables jobs in Procfile, and launches supervisord for embedded MySQL, Smokescreen, and Foreman. | `{"env": [{"name": "DO_NOT_RUN_JOBS", "at": "docker/multi-process/scripts/init:14"}, {"name": "START_MYSQL", "at": "docker/multi-process/scripts/bootstrap.sh:12"}, {"name": "ENABLE_SMOKESCREEN", "at": "docker/multi-process/scripts/bootstrap.sh:6"}, {"name": "PORT", "at": "docker/scripts/setup_env:63"}]}` | not measured |  |  |  |  |  |  |  | yes |  |  | web | 3000 | docker/multi-process/Dockerfile:59 |  |
| starts |  | Web app | docker/multi-process/scripts/init | . | /usr/bin/supervisord, -c, /etc/supervisor/supervisord.conf | project | dichiarato | docker/multi-process/scripts/init:19 | exec /usr/bin/supervisord -c /etc/supervisor/supervisord.conf | Runs supervisord inside the multi-process container to bootstrap optional MySQL and Smokescreen and then start Foreman. | `{"files": [{"name": "docker/multi-process/scripts/supervisord.conf", "at": "docker/multi-process/scripts/supervisord.conf:1"}], "tools": [{"name": "supervisord", "at": "docker/multi-process/scripts/init:19"}]}` | not measured |  |  |  |  |  |  |  | yes |  |  | web | 3000 | docker/multi-process/Dockerfile:59 |  |
| starts |  | Web app | docker/multi-process/scripts/foreman.conf | . | /scripts/foreman.sh | project | dichiarato | docker/multi-process/scripts/foreman.conf:2 | command=/scripts/foreman.sh | Supervisor program that waits for the database, runs db:create/migrate/seed, and execs bundle exec foreman start. | `{"env": [{"name": "INTENTIONALLY_SLEEP", "at": "docker/multi-process/scripts/foreman.sh:5"}, {"name": "DO_NOT_CREATE_DATABASE", "at": "docker/multi-process/scripts/foreman.sh:21"}, {"name": "DO_NOT_MIGRATE", "at": "docker/multi-process/scripts/foreman.sh:26"}, {"name": "DO_NOT_SEED", "at": "docker/multi-process/scripts/foreman.sh:30"}]}` | not measured |  |  |  |  |  |  |  | yes |  |  | web | 3000 | docker/multi-process/Dockerfile:59 |  |
| starts | .@bundler |  | docker/scripts/smokescreen | . | smokescreen, --listen-ip, 127.0.0.1, --listen-port, 4750, ${SMOKESCREEN_OPTS} | project | dichiarato | docker/scripts/smokescreen:7 | exec smokescreen --listen-ip 127.0.0.1 --listen-port 4750 ${SMOKESCREEN_OPTS} | Starts the headless Stripe Smokescreen egress proxy on loopback port 4750 inside Docker containers when enabled. | `{"env": [{"name": "ENABLE_SMOKESCREEN", "at": "docker/multi-process/scripts/bootstrap.sh:6"}, {"name": "START_SMOKESCREEN", "at": "docker/multi-process/scripts/bootstrap.sh:6"}, {"name": "SMOKESCREEN_OPTS", "at": "docker/scripts/smokescreen:7"}], "tools": [{"name": "smokescreen", "at": "docker/multi-process/Dockerfile:20"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  | 4750 | docker/scripts/smokescreen:7 |  |
| starts | .@bundler |  | docker/multi-process/scripts/mysqld.conf | . | /usr/local/bin/mysqld_safe, --init-file=/app/tmp/mysql_init.sql | project | dichiarato | docker/multi-process/scripts/mysqld.conf:4 | command=/usr/local/bin/mysqld_safe --init-file=/app/tmp/mysql_init.sql | Starts the embedded MySQL 8.4 server under supervisord inside the multi-process container when no external database is configured. | `{"env": [{"name": "START_MYSQL", "at": "docker/multi-process/scripts/bootstrap.sh:12"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | .@bundler | Web app |  | . | /scripts/init | project | dichiarato | docker/single-process/Dockerfile:59 | CMD ["/scripts/init"] | Single-process Docker web container CMD that creates/migrates/seeds the database and execs Puma. | `{"services": [{"name": "mysql", "at": "docker/single-process/docker-compose.yml:8"}], "env": [{"name": "WORKER_CMD", "at": "docker/single-process/scripts/init:6"}, {"name": "ENABLE_SMOKESCREEN", "at": "docker/single-process/scripts/init:12"}, {"name": "DO_NOT_CREATE_DATABASE", "at": "docker/single-process/scripts/init:17"}, {"name": "DO_NOT_SEED", "at": "docker/single-process/scripts/init:32"}, {"name": "RAILS_ENV", "at": "docker/single-process/scripts/init:18"}, {"name": "PORT", "at": "docker/scripts/setup_env:63"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | web | 3000 | docker/single-process/Dockerfile:56 |  |
| starts | .@bundler |  |  | . | /scripts/init, bin/threaded.rb | project | dichiarato | docker/single-process/docker-compose.yml:33 | command: /scripts/init bin/threaded.rb | Starts the headless threaded AgentRunner worker container in the single-process Docker Compose stacks. | `{"services": [{"name": "mysql", "at": "docker/single-process/docker-compose.yml:8"}]}` | not measured | docker/single-process/postgresql.yml:33, docker/single-process/develop.yml:37 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | .@bundler |  | docker/single-process/scripts/init | . | bundle, exec, rails, runner, "$@", RAILS_ENV=${RAILS_ENV} | project | dichiarato | docker/single-process/scripts/init:41 | exec bundle exec rails runner "$@" RAILS_ENV=${RAILS_ENV} | Executes the requested headless worker script (such as bin/threaded.rb) inside a single-process worker container after migrations finish. | `{"env": [{"name": "RAILS_ENV", "at": "docker/single-process/scripts/init:41"}, {"name": "WORKER_CMD", "at": "docker/single-process/scripts/init:6"}], "commands": [{"name": "bundle exec rake db:abort_if_pending_migrations RAILS_ENV=${RAILS_ENV}", "at": "docker/single-process/scripts/init:26"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | docker/single-process | docker-compose, up | project | dichiarato | docker/single-process/README.md:52 | docker-compose up | Starts the single-process Huginn web, threaded worker, and MySQL 8.4 containers together. | `{"files": [{"name": "docker/single-process/docker-compose.yml", "at": "docker/single-process/docker-compose.yml:1"}, {"name": "docker/mysql.env", "at": "docker/single-process/docker-compose.yml:12"}], "tools": [{"name": "docker", "at": "docker/single-process/README.md:52"}]}` | not measured |  | yes | docker/single-process/docker-compose.yml:16 |  |  |  |  | yes |  |  | web | 3000 | docker/single-process/docker-compose.yml:20 |  |
| starts |  | Web app |  | docker/single-process | docker-compose, -f, postgresql.yml, up | project | dichiarato | docker/single-process/README.md:69 | docker-compose -f postgresql.yml up | Starts the single-process Huginn web, threaded worker, and PostgreSQL 18 containers together. | `{"files": [{"name": "docker/single-process/postgresql.yml", "at": "docker/single-process/postgresql.yml:1"}, {"name": "docker/postgres.env", "at": "docker/single-process/postgresql.yml:12"}], "tools": [{"name": "docker", "at": "docker/single-process/README.md:69"}]}` | not measured |  | yes | docker/single-process/postgresql.yml:16 |  |  |  |  | yes |  |  | web | 3000 | docker/single-process/postgresql.yml:20 |  |
| starts |  | Web app |  | docker/single-process | docker, compose, -f, develop.yml, up | convention | dichiarato | docker/single-process/develop.yml:19 | dockerfile: docker/single-process/Dockerfile | Builds from local source and starts the single-process web, threaded worker, and MySQL 8.4 containers. | `{"files": [{"name": "docker/single-process/develop.yml", "at": "docker/single-process/develop.yml:1"}, {"name": "docker/mysql.env", "at": "docker/single-process/develop.yml:12"}], "tools": [{"name": "docker", "at": "docker/single-process/develop.yml:17"}]}` | not measured |  |  |  |  |  |  |  | yes |  |  | web | 3000 | docker/single-process/develop.yml:22 |  |
| starts |  | Web app |  | docker/multi-process | docker-compose, -f, develop.yml, up | project | dichiarato | docker/multi-process/README.md:108 | docker-compose -f develop.yml up | Builds from local source and starts the multi-process Huginn container with an external MySQL 8.4 container. | `{"files": [{"name": "docker/multi-process/develop.yml", "at": "docker/multi-process/develop.yml:1"}, {"name": "docker/mysql.env", "at": "docker/multi-process/develop.yml:12"}], "tools": [{"name": "docker", "at": "docker/multi-process/README.md:108"}]}` | not measured |  | yes | docker/multi-process/develop.yml:16 |  |  |  |  | yes |  |  | web | 3000 | docker/multi-process/develop.yml:22 |  |
| starts |  | Web app |  | . | docker, run, -it, -p, 3000:3000, ghcr.io/huginn/huginn | project | dichiarato | README.md:60 | docker run -it -p 3000:3000 ghcr.io/huginn/huginn | Runs the published all-in-one multi-process Huginn image with embedded MySQL and Foreman exposed on port 3000. | `{"tools": [{"name": "docker", "at": "README.md:60"}]}` | not measured | doc/docker/install.md:12 | yes | docker/multi-process/Dockerfile:71 |  |  |  |  | yes |  |  | web | 3000 | README.md:60 | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | before | needs | rests_on | in_daodan | env | port_in | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | .@bundler |  | . | bundle, exec, rails, runner, bin/schedule.rb | proposal | proposto | Starts a standalone headless HuginnScheduler worker process without DelayedJobWorker or LongRunnable agents. | bin/schedule.rb runs AgentRunner.new(only: HuginnScheduler).run and requires rails runner per bin/pre_runner_boot.rb:4, though no Procfile line currently invokes it directly. |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}]` | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "APP_SECRET_TOKEN", "at": "bin/pre_runner_boot.rb:11"}, {"name": "EVENT_EXPIRATION_CHECK", "at": "lib/huginn_scheduler.rb:124"}, {"name": "FAILED_JOBS_TO_KEEP", "at": "lib/huginn_scheduler.rb:190"}, {"name": "TIMEZONE", "at": "lib/huginn_scheduler.rb:115"}]}` | bin/schedule.rb:8, bin/pre_runner_boot.rb:4, lib/huginn_scheduler.rb:95 | not measured |  |  |  |
| starts | .@bundler |  | . | bundle, exec, script/delayed_job, run | proposal | proposto | Starts the legacy headless single-process Delayed::Job worker script in the foreground. | script/delayed_job invokes Delayed::Command.new(ARGV).daemonize, whose foreground subcommand in the delayed_job gem is 'run'. |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}]` | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "APP_SECRET_TOKEN", "at": "config/application.rb:36"}, {"name": "DATABASE_ADAPTER", "at": "config/database.yml:2"}]}` | script/delayed_job:5, Gemfile:97 | not measured |  |  |  |
| debug | .@bundler | Web app | . | bundle, exec, rdbg, -n, --open, -c, --, bundle, exec, puma, -C, config/puma.rb | proposal | proposto | Starts the Rails web server under Ruby's rdbg remote debugger in single-process mode. | Gemfile:147 declares Ruby's official debug gem (rdbg); running Puma single-process (WEB_CONCURRENCY=0) under rdbg -n --open -c allows remote debugger attachment without forked worker contention. | 3000 | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "README.md:72"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:create"], "declared_in": "docker/multi-process/scripts/foreman.sh:22"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}]` | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "APP_SECRET_TOKEN", "at": "config/application.rb:36"}, {"name": "WEB_CONCURRENCY", "at": "config/puma.rb:33"}, {"name": "PORT", "at": "config/puma.rb:30"}], "tools": [{"name": "debug", "at": "Gemfile:147"}]}` | Gemfile:147, Procfile:6, config/puma.rb:30, config/puma.rb:33 | not measured | `{"WEB_CONCURRENCY": "0"}` | config/puma.rb:30 | web |
| debug | .@bundler |  | . | bundle, exec, rdbg, -n, --open, -c, --, bundle, exec, rails, runner, bin/threaded.rb | proposal | proposto | Starts the headless threaded AgentRunner worker under Ruby's rdbg remote debugger. | Gemfile:147 declares Ruby's official debug gem (rdbg); wrapping bin/threaded.rb with rdbg -n --open -c attaches a debugger to the threaded AgentRunner process. |  | `[{"root": ".", "argv": ["bundle", "install"], "declared_in": "bin/setup:18"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": "docker/multi-process/scripts/foreman.sh:27"}]` | `{"services": [{"name": "mysql", "at": "config/database.yml:2"}], "env": [{"name": "APP_SECRET_TOKEN", "at": "bin/pre_runner_boot.rb:11"}], "tools": [{"name": "debug", "at": "Gemfile:147"}]}` | Gemfile:147, Procfile:7, bin/threaded.rb:5 | not measured |  |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| APP_SECRET_TOKEN | Rails secret_key_base signing sessions and cookies; also required by GemfileHelper.sanity_check unless .env exists or CI=true. | yes | .@bundler | starts, prepares, builds, tests, debug | config/application.rb:36, lib/gemfile_helper.rb:77, bin/pre_runner_boot.rb:11 | yes |  | `[{"where": "template", "at": ".env.example:4", "how": "literal"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}, {"where": "dockerfile", "at": "docker/multi-process/Dockerfile:50", "how": "literal"}, {"where": "dockerfile", "at": "docker/single-process/Dockerfile:47", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:78", "how": "reference"}, {"where": "deployment", "at": "app.json:14", "how": "secret"}]` |  |
| SECRET_KEY_BASE | Alternative Rails secret_key_base env var checked after APP_SECRET_TOKEN (dev/test fall back to tmp/local_secret.txt). | yes | .@bundler | starts | config/application.rb:37 | no | config/application.rb:39 |  | fallback secret_key_base when APP_SECRET_TOKEN is unset |
| RAILS_ENV | Active Rails environment (development, test, or production). | no | .@bundler | starts, prepares, builds, tests, debug | config/puma.rb:5, deployment/heroku/puma.rb:2, lib/gemfile_helper.rb:4, spec/rails_helper.rb:1, docker/single-process/scripts/init:18 | no | config/puma.rb:5 | `[{"where": "template", "at": ".env.example:46", "how": "literal"}, {"where": "dockerfile", "at": "docker/multi-process/Dockerfile:35", "how": "literal"}, {"where": "dockerfile", "at": "docker/single-process/Dockerfile:32", "how": "literal"}, {"where": "dockerfile", "at": "docker/test/Dockerfile:38", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:59", "how": "reference"}, {"where": "script", "at": "docker/test/scripts/test_env:9", "how": "literal"}]` |  |
| RACK_ENV | Rack environment exported by the OpenShift S2I run script (defaults to production). | no |  | starts | .s2i/bin/run:34 | no | .s2i/bin/run:34 | `[{"where": "script", "at": ".s2i/bin/run:34", "how": "literal"}]` |  |
| CI | Enables CI test mode, LCOV SimpleCov reporting, eager loading, and relaxed .env check. | no | .@bundler | tests, prepares | lib/gemfile_helper.rb:77, config/environments/test.rb:67, spec/rails_helper.rb:6, spec/rails_helper.rb:58, spec/capybara_helper.rb:6 | no |  | `[{"where": "compose", "at": "docker/test/develop.yml:32", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:52", "how": "literal"}]` | CI test behavior (skips .env requirement, enables eager load, LCOV coverage, 60s Capybara timeout) |
| DOMAIN | Hostname (and optional port) at which Huginn is reachable. | no | .@bundler | starts, tests | config/environments/development.rb:7, config/environments/production.rb:85, config/environments/test.rb:64, config/initializers/devise.rb:269, app/models/agents/data_output_agent.rb:14 | no | config/environments/test.rb:64 | `[{"where": "template", "at": ".env.example:9", "how": "literal"}]` | allowed host, OAuth callback domain, and absolute URLs in emails and Agent descriptions |
| PORT | TCP port Puma listens on (defaults to 3000; blank IP and PORT in production switch to Unix socket). | no | .@bundler | starts, debug | config/puma.rb:27, config/puma.rb:30, deployment/heroku/puma.rb:27, docker/scripts/setup_env:63 | no | config/puma.rb:30 | `[{"where": "template", "at": ".env.example:10", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:63", "how": "reference"}]` |  |
| IP | Bind address for Puma TCP listener (defaults to 0.0.0.0). | no | .@bundler | starts, debug | config/puma.rb:27, config/puma.rb:30, docker/scripts/setup_env:62 | no | config/puma.rb:30 | `[{"where": "script", "at": "docker/scripts/setup_env:62", "how": "literal"}]` |  |
| WEB_CONCURRENCY | Number of Puma clustered worker processes (defaults to 2; 0 or 1 runs single-process). | no | .@bundler | starts, debug | config/puma.rb:33 | no | config/puma.rb:33 |  |  |
| RAILS_MAX_THREADS | Number of Puma threads per worker (defaults to 1). | no | .@bundler | starts | config/puma.rb:24 | no | config/puma.rb:24 |  |  |
| PUMA_FORK_WORKER_AFTER_REQUESTS | Optional request count after which Puma reforks clustered workers. | no | .@bundler | starts | config/puma.rb:38 | no |  |  | Puma experimental fork_worker periodic reforking |
| RAILS_LOG_TO_STDOUT | Sends Puma and Rails production logs to standard output. | no | .@bundler | starts | config/puma.rb:18, config/environments/production.rb:28, config/environments/production.rb:116 | no | docker/scripts/setup_env:60 | `[{"where": "script", "at": "docker/scripts/setup_env:60", "how": "literal"}]` | logging to stdout instead of log files |
| RAILS_SERVE_STATIC_FILES | Enables Rails public file server in production when not behind Nginx. | no | .@bundler | starts | config/environments/production.rb:26, docker/scripts/setup_env:61 | no | docker/scripts/setup_env:61 | `[{"where": "script", "at": "docker/scripts/setup_env:61", "how": "literal"}]` | serving precompiled static assets directly from Rails |
| ASSET_HOST | Optional CDN host URL for precompiled production assets and mailers. | no | .@bundler | starts | config/environments/production.rb:78, config/environments/production.rb:87 | no |  | `[{"where": "template", "at": ".env.example:13", "how": "literal"}]` | external CDN asset host |
| FORCE_SSL | Enforces SSL redirects and HTTPS callback URLs in production when set to true. | no | .@bundler | starts | config/environments/production.rb:61, config/initializers/devise.rb:270, app/views/application/_upgrade_warning.html.erb:15 | no |  | `[{"where": "template", "at": ".env.example:49", "how": "literal"}, {"where": "deployment", "at": "app.json:19", "how": "literal"}]` | HTTPS enforcement and secure OAuth callback scheme |
| DATABASE_ADAPTER | ActiveRecord database adapter (mysql2 by default, or postgresql). | no | .@bundler | starts, prepares, builds, tests | Gemfile:198, config/database.yml:2, config/database.yml:17, config/database.yml:29, config/initializers/delayed_job.rb:24 | no | config/database.yml:2 | `[{"where": "template", "at": ".env.example:19", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:33", "how": "variable"}, {"where": "dockerfile", "at": "docker/multi-process/Dockerfile:50", "how": "literal"}, {"where": "dockerfile", "at": "docker/single-process/Dockerfile:47", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:34", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:54", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:44", "how": "literal"}]` |  |
| DATABASE_ENCODING | Character encoding for database connections (utf8 by default in database.yml, utf8mb4 in Docker MySQL). | no | .@bundler | starts, prepares, tests | config/database.yml:3, config/database.yml:18, config/database.yml:30 | no | config/database.yml:3 | `[{"where": "template", "at": ".env.example:20", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:52", "how": "literal"}]` |  |
| DATABASE_NAME | Database name for development and production environments. | no | .@bundler | starts, prepares | config/database.yml:4, config/database.yml:31 | no | config/database.yml:4 | `[{"where": "template", "at": ".env.example:21", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:58", "how": "reference"}]` |  |
| TEST_DATABASE_NAME | Database name used in the test environment (defaults to huginn_test). | no | .@bundler | tests, prepares | config/database.yml:19 | no | config/database.yml:19 | `[{"where": "compose", "at": "docker/test/develop.yml:38", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:58", "how": "literal"}]` |  |
| DATABASE_POOL | ActiveRecord connection pool size (defaults to 20 in dev/prod, 5 in test). | no | .@bundler | starts, tests | config/database.yml:5, config/database.yml:20, config/database.yml:32 | no | config/database.yml:5 | `[{"where": "template", "at": ".env.example:22", "how": "literal"}]` |  |
| DATABASE_USERNAME | Database user account (defaults to root). | no | .@bundler | starts, prepares, tests | config/database.yml:6, config/database.yml:21, config/database.yml:33 | no | config/database.yml:6 | `[{"where": "template", "at": ".env.example:23", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:35", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:36", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:56", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:56", "how": "reference"}]` |  |
| DATABASE_PASSWORD | Database password for ActiveRecord connections. | yes | .@bundler | starts, prepares, tests | config/database.yml:7, config/database.yml:22, config/database.yml:34 | no | config/database.yml:34 | `[{"where": "template", "at": ".env.example:24", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:36", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:37", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:57", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:57", "how": "reference"}]` |  |
| DATABASE_HOST | Database server hostname or IP address. | no | .@bundler | starts, prepares, tests | config/database.yml:8, config/database.yml:24, config/database.yml:35, .s2i/bin/run:5 | no | config/database.yml:8 | `[{"where": "template", "at": ".env.example:25", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:34", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:35", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:55", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:48", "how": "reference"}]` |  |
| DATABASE_PORT | Database server TCP port. | no | .@bundler | starts, prepares, tests | config/database.yml:9, config/database.yml:25, config/database.yml:36, .s2i/bin/run:11 | no | config/database.yml:9 | `[{"where": "template", "at": ".env.example:26", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:153", "how": "literal"}]` |  |
| DATABASE_SOCKET | Unix domain socket path for local MySQL connections. | no | .@bundler | starts, prepares, tests | config/database.yml:10, config/database.yml:23, config/database.yml:37 | no | config/database.yml:10 | `[{"where": "template", "at": ".env.example:27", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:136", "how": "literal"}]` |  |
| DATABASE_URL | Full database connection URI parsed by docker/scripts/setup_env and Heroku (may include credentials). | yes |  | starts, prepares | docker/scripts/setup_env:14, bin/setup_heroku:93 | no |  |  | single-URL database configuration in Docker and Heroku |
| NATIVE_JSON_COLUMNS | Appends db/native_json_migrate migrations to store Agent options and Event payloads as native JSON columns. | no | .@bundler | prepares, tests, starts | config/application.rb:51, db/native_json_migrate/20260403000000_change_agents_options_and_events_payload_to_native_json.rb:4 | no |  | `[{"where": "template", "at": ".env.example:36", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:37", "how": "variable"}]` | native SQL JSON/JSONB columns for agents.options and events.payload |
| ON_HEROKU | Flags Heroku execution so Gemfile skips .env loading and enables PostgreSQL and stdout logging. | no | .@bundler | starts, prepares, builds | Gemfile:193, config/environments/production.rb:29, config/initializers/mysqlpls.rb:4, lib/gemfile_helper.rb:19, app/views/devise/registrations/new.html.erb:12 | no |  | `[{"where": "deployment", "at": "app.json:18", "how": "literal"}, {"where": "dockerfile", "at": "docker/multi-process/Dockerfile:50", "how": "literal"}, {"where": "dockerfile", "at": "docker/single-process/Dockerfile:47", "how": "literal"}]` | Heroku runtime mode (skips dotenv file load, logs to stdout, defaults to pg) |
| PROCFILE_PATH | Path to the Procfile selected by heroku-selectable-procfile buildpack. | no |  | starts | app.json:17 | no |  | `[{"where": "deployment", "at": "app.json:17", "how": "literal"}]` | selectable Procfile on Heroku |
| HEROKU_POSTGRESQL_ROSE_URL | Legacy Heroku Postgres URL checked for Heroku environment detection. | yes | .@bundler | starts | Gemfile:194, config/environments/production.rb:30 | no |  |  | legacy Heroku PostgreSQL detection |
| HEROKU_POSTGRESQL_GOLD_URL | Legacy Heroku Postgres URL checked for Heroku environment detection. | yes | .@bundler | starts | Gemfile:195, config/environments/production.rb:31 | no |  |  | legacy Heroku PostgreSQL detection |
| SEED_USERNAME | Username for the initial seeded administrator account (defaults to admin). | no | .@bundler | prepares | db/seeds/seeder.rb:13 | no | db/seeds/seeder.rb:13 | `[{"where": "script", "at": "docker/scripts/setup_env:99", "how": "empty"}]` |  |
| SEED_EMAIL | Email address for the initial seeded administrator account (defaults to admin@example.com). | no | .@bundler | prepares | db/seeds/seeder.rb:12 | no | db/seeds/seeder.rb:12 | `[{"where": "script", "at": "docker/scripts/setup_env:97", "how": "empty"}]` |  |
| SEED_PASSWORD | Password for the initial seeded administrator account (randomly generated and printed when unset). | yes | .@bundler | prepares | db/seeds/seeder.rb:8 | no | db/seeds/seeder.rb:10 | `[{"where": "script", "at": "docker/scripts/setup_env:98", "how": "empty"}, {"where": "script", "at": "bin/screenshots:69", "how": "literal"}]` |  |
| INVITATION_CODE | Invitation code required to register new accounts on /users/sign_up. | yes | .@bundler | starts | app/models/user.rb:8 | no | app/models/user.rb:8 | `[{"where": "template", "at": ".env.example:57", "how": "literal"}, {"where": "deployment", "at": "app.json:20", "how": "secret"}]` |  |
| SKIP_INVITATION_CODE | Allows self-registration without an invitation code when set to true. | no | .@bundler | starts | app/models/user.rb:79 | no |  | `[{"where": "template", "at": ".env.example:60", "how": "literal"}]` | open user registration without an invitation code |
| REQUIRE_CONFIRMED_EMAIL | Enables Devise :confirmable email verification for user accounts when set to true. | no | .@bundler | starts, tests | app/models/user.rb:6, app/helpers/users_helper.rb:7 | no |  | `[{"where": "template", "at": ".env.example:63", "how": "literal"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Devise email confirmation requirement |
| ALLOW_UNCONFIRMED_ACCESS_FOR | Duration users may sign in before confirming their email (defaults to 2 days). | no | .@bundler | starts | config/initializers/devise.rb:114 | no | config/initializers/devise.rb:114 | `[{"where": "template", "at": ".env.example:66", "how": "literal"}]` |  |
| CONFIRM_WITHIN | Validity window for Devise email confirmation tokens (defaults to 3 days). | no | .@bundler | starts | config/initializers/devise.rb:122 | no | config/initializers/devise.rb:122 | `[{"where": "template", "at": ".env.example:69", "how": "literal"}]` |  |
| MIN_PASSWORD_LENGTH | Minimum password length accepted by Devise. | no | .@bundler | starts | config/initializers/devise.rb:153 | no | config/initializers/devise.rb:153 | `[{"where": "template", "at": ".env.example:72", "how": "literal"}]` |  |
| RESET_PASSWORD_WITHIN | Validity window for Devise password reset tokens. | no | .@bundler | starts | config/initializers/devise.rb:199 | no | config/initializers/devise.rb:199 | `[{"where": "template", "at": ".env.example:75", "how": "literal"}]` |  |
| LOCK_STRATEGY | Devise account locking strategy (defaults to failed_attempts). | no | .@bundler | starts | config/initializers/devise.rb:169 | no | config/initializers/devise.rb:169 | `[{"where": "template", "at": ".env.example:78", "how": "literal"}]` |  |
| MAX_FAILED_LOGIN_ATTEMPTS | Failed login attempts before Devise locks an account (defaults to 10). | no | .@bundler | starts | config/initializers/devise.rb:183 | no | config/initializers/devise.rb:183 | `[{"where": "template", "at": ".env.example:81", "how": "literal"}]` |  |
| UNLOCK_STRATEGY | Devise account unlock strategy (defaults to both email and time). | no | .@bundler | starts | config/initializers/devise.rb:179 | no | config/initializers/devise.rb:179 | `[{"where": "template", "at": ".env.example:84", "how": "literal"}]` |  |
| UNLOCK_AFTER | Duration after which a locked account unlocks automatically (defaults to 1 hour). | no | .@bundler | starts | config/initializers/devise.rb:186 | no | config/initializers/devise.rb:186 | `[{"where": "template", "at": ".env.example:87", "how": "literal"}]` |  |
| REMEMBER_FOR | Duration for Devise remember-me cookies (defaults to 4 weeks). | no | .@bundler | starts | config/initializers/devise.rb:135 | no | config/initializers/devise.rb:135 | `[{"where": "template", "at": ".env.example:90", "how": "literal"}]` |  |
| IMPORT_DEFAULT_SCENARIO_FOR_ALL_USERS | Imports data/default_scenario.json automatically when new users sign up when set to true. | no | .@bundler | starts | app/importers/default_scenario_importer.rb:4 | no |  | `[{"where": "template", "at": ".env.example:93", "how": "literal"}]` | automatic default Scenario import for newly registered users |
| DEFAULT_SCENARIO_FILE | Custom Scenario JSON path imported by db:seed and new user registration (defaults to data/default_scenario.json). | no | .@bundler | starts, prepares | app/importers/default_scenario_importer.rb:11 | no | app/importers/default_scenario_importer.rb:11 | `[{"where": "template", "at": ".env.example:97", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:91", "how": "empty"}]` |  |
| SMTP_DELIVERY_METHOD | ActionMailer delivery method in production (defaults to smtp). | no | .@bundler | starts | config/environments/production.rb:92 | no | config/environments/production.rb:92 | `[{"where": "template", "at": ".env.example:117", "how": "literal"}]` |  |
| SMTP_DOMAIN | SMTP HELO domain passed to ActionMailer. | no | .@bundler | starts | config/initializers/action_mailer.rb:4 | no |  | `[{"where": "template", "at": ".env.example:119", "how": "literal"}]` | outgoing e-mail HELO domain |
| SMTP_SERVER | Hostname of the outgoing SMTP server (defaults to smtp.gmail.com). | no | .@bundler | starts | config/initializers/action_mailer.rb:2 | no | config/initializers/action_mailer.rb:2 | `[{"where": "template", "at": ".env.example:120", "how": "literal"}]` | outgoing e-mail |
| SMTP_PORT | TCP port of the outgoing SMTP server (defaults to 587). | no | .@bundler | starts | config/initializers/action_mailer.rb:3 | no | config/initializers/action_mailer.rb:3 | `[{"where": "template", "at": ".env.example:121", "how": "literal"}]` | outgoing e-mail |
| SMTP_ENABLE_STARTTLS_AUTO | Enables STARTTLS on SMTP connections when set to true (unless SMTP_SSL is true). | no | .@bundler | starts | config/initializers/action_mailer.rb:18 | no |  | `[{"where": "template", "at": ".env.example:122", "how": "literal"}]` | SMTP STARTTLS encryption |
| SMTP_SSL | Enables implicit TLS for SMTP connections when set to true. | no | .@bundler | starts | config/initializers/action_mailer.rb:16 | no |  | `[{"where": "template", "at": ".env.example:123", "how": "literal"}]` | implicit TLS for SMTP |
| SMTP_AUTHENTICATION | SMTP authentication method (plain, login, cram_md5, or none). | no | .@bundler | starts | config/initializers/action_mailer.rb:6 | no | config/initializers/action_mailer.rb:6 | `[{"where": "template", "at": ".env.example:125", "how": "literal"}]` | SMTP authentication mode |
| SMTP_USER_NAME | Username for authenticating to the outgoing SMTP server. | no | .@bundler | starts | config/initializers/action_mailer.rb:7 | no | config/initializers/action_mailer.rb:7 | `[{"where": "template", "at": ".env.example:126", "how": "literal"}]` | SMTP authentication |
| SMTP_PASSWORD | Password for authenticating to the outgoing SMTP server. | yes | .@bundler | starts | config/initializers/action_mailer.rb:12 | no |  | `[{"where": "template", "at": ".env.example:127", "how": "literal"}]` | SMTP authentication |
| SMTP_OPENSSL_VERIFY_MODE | Optional OpenSSL certificate verification mode for SMTP. | no | .@bundler | starts | config/initializers/action_mailer.rb:21 | no |  | `[{"where": "script", "at": "docker/scripts/setup_env:102", "how": "empty"}]` | custom SMTP TLS verification mode |
| SMTP_OPENSSL_CA_PATH | Optional CA certificate directory for SMTP TLS verification. | no | .@bundler | starts | config/initializers/action_mailer.rb:22 | no |  | `[{"where": "script", "at": "docker/scripts/setup_env:101", "how": "empty"}]` | custom SMTP CA directory |
| SMTP_OPENSSL_CA_FILE | Optional CA certificate file for SMTP TLS verification. | no | .@bundler | starts | config/initializers/action_mailer.rb:23 | no |  | `[{"where": "script", "at": "docker/scripts/setup_env:100", "how": "empty"}]` | custom SMTP CA bundle file |
| SMTP_OPEN_TIMEOUT | Optional SMTP connection open timeout in seconds. | no | .@bundler | starts | config/initializers/action_mailer.rb:25, lib/network_timeout.rb:58 | no | lib/network_timeout.rb:18 |  |  |
| SMTP_READ_TIMEOUT | Optional SMTP socket read timeout in seconds. | no | .@bundler | starts | config/initializers/action_mailer.rb:24, lib/network_timeout.rb:59 | no | lib/network_timeout.rb:93 |  |  |
| SEND_EMAIL_IN_DEVELOPMENT | Switches development ActionMailer from letter_opener_web to SMTP when set to true. | no | .@bundler | starts | config/environments/development.rb:77 | no |  | `[{"where": "template", "at": ".env.example:134", "how": "literal"}]` | real SMTP delivery in development instead of letter_opener_web |
| EMAIL_FROM_ADDRESS | Default sender address for Devise and SystemMailer emails. | no | .@bundler | starts | app/mailers/system_mailer.rb:2, config/initializers/devise.rb:16, app/models/agents/email_agent.rb:28 | no | app/mailers/system_mailer.rb:2 | `[{"where": "template", "at": ".env.example:137", "how": "literal"}]` |  |
| AGENT_LOG_LENGTH | Maximum number of AgentLog entries retained per Agent (defaults to 200). | no | .@bundler | starts | app/models/agent_log.rb:30 | no | app/models/agent_log.rb:30 | `[{"where": "template", "at": ".env.example:144", "how": "literal"}]` |  |
| TWITTER_OAUTH_KEY | X/Twitter OAuth consumer key for OmniAuth and Twitter Agents. | yes | .@bundler | starts, tests | config/initializers/devise.rb:245, app/concerns/twitter_concern.rb:13 | no |  | `[{"where": "template", "at": ".env.example:151", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | X (Twitter) OAuth service and Twitter Agents |
| TWITTER_OAUTH_SECRET | X/Twitter OAuth consumer secret for OmniAuth and Twitter Agents. | yes | .@bundler | starts, tests | config/initializers/devise.rb:246, app/concerns/twitter_concern.rb:14 | no |  | `[{"where": "template", "at": ".env.example:152", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | X (Twitter) OAuth service and Twitter Agents |
| TUMBLR_OAUTH_KEY | Tumblr OAuth consumer key for OmniAuth and Tumblr Agents. | yes | .@bundler | starts, tests | config/initializers/devise.rb:251, app/concerns/tumblr_concern.rb:14 | no |  | `[{"where": "template", "at": ".env.example:160", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Tumblr OAuth service and Tumblr Agents |
| TUMBLR_OAUTH_SECRET | Tumblr OAuth consumer secret for OmniAuth and Tumblr Agents. | yes | .@bundler | starts, tests | config/initializers/devise.rb:252, app/concerns/tumblr_concern.rb:18 | no |  | `[{"where": "template", "at": ".env.example:161", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Tumblr OAuth service and Tumblr Agents |
| DROPBOX_OAUTH_KEY | Dropbox OAuth 2.0 application key for OmniAuth. | yes | .@bundler | starts, tests | config/initializers/devise.rb:257 | no |  | `[{"where": "template", "at": ".env.example:163", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Dropbox OAuth service and Dropbox Agents |
| DROPBOX_OAUTH_SECRET | Dropbox OAuth 2.0 application secret for OmniAuth. | yes | .@bundler | starts, tests | config/initializers/devise.rb:258 | no |  | `[{"where": "template", "at": ".env.example:164", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Dropbox OAuth service and Dropbox Agents |
| EVERNOTE_OAUTH_KEY | Evernote OAuth consumer key for OmniAuth. | yes | .@bundler | starts, tests | config/initializers/devise.rb:277 | no |  | `[{"where": "template", "at": ".env.example:166", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Evernote OAuth service and EvernoteAgent |
| EVERNOTE_OAUTH_SECRET | Evernote OAuth consumer secret for OmniAuth. | yes | .@bundler | starts, tests | config/initializers/devise.rb:278 | no |  | `[{"where": "template", "at": ".env.example:167", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Evernote OAuth service and EvernoteAgent |
| USE_EVERNOTE_SANDBOX | Targets Evernote sandbox instead of production when set to true. | no | .@bundler | starts | config/initializers/devise.rb:280, app/concerns/evernote_concern.rb:26 | no |  | `[{"where": "template", "at": ".env.example:169", "how": "literal"}]` | Evernote sandbox environment |
| GOOGLE_CLIENT_ID | Google OAuth 2.0 client ID for OmniAuth. | yes | .@bundler | starts, tests | config/initializers/devise.rb:288 | no |  | `[{"where": "template", "at": ".env.example:171", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Google OAuth 2.0 service for Gmail IMAP |
| GOOGLE_CLIENT_SECRET | Google OAuth 2.0 client secret for OmniAuth. | yes | .@bundler | starts, tests | config/initializers/devise.rb:289 | no |  | `[{"where": "template", "at": ".env.example:172", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Google OAuth 2.0 service for Gmail IMAP |
| THREADS_APP_ID | Meta Threads OAuth application ID. | yes | .@bundler | starts, tests | config/initializers/devise.rb:303, app/concerns/threads_concern.rb:32 | no |  | `[{"where": "template", "at": ".env.example:174", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Threads OAuth service and Threads Agents |
| THREADS_APP_SECRET | Meta Threads OAuth application secret. | yes | .@bundler | starts, tests | config/initializers/devise.rb:304, app/concerns/threads_concern.rb:33 | no |  | `[{"where": "template", "at": ".env.example:175", "how": "empty"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Threads OAuth service and Threads Agents |
| RAINDROP_CLIENT_ID | Raindrop.io OAuth 2.0 client ID. | yes | .@bundler | starts, tests | config/initializers/devise.rb:309, app/concerns/raindrop_concern.rb:30 | no |  | `[{"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Raindrop.io OAuth service and Raindrop Agents |
| RAINDROP_CLIENT_SECRET | Raindrop.io OAuth 2.0 client secret. | yes | .@bundler | starts, tests | config/initializers/devise.rb:310, app/concerns/raindrop_concern.rb:34 | no |  | `[{"where": "env file", "at": "spec/env.test", "how": "literal"}]` | Raindrop.io OAuth service and Raindrop Agents |
| OPENAI_API_KEY | Fallback OpenAI-compatible API key used when an OpenAI Agent does not supply its own api_key. | yes | .@bundler | starts | app/concerns/openai_concern.rb:97, app/concerns/openai_concern.rb:177 | no |  | `[{"where": "template", "at": ".env.example:186", "how": "literal"}]` | default API key for OpenAI LLM, Image, Speech, and Video Agents |
| OPENAI_BASE_URL | Optional base URL overriding https://api.openai.com/v1/ for OpenAI Agents. | no | .@bundler | starts | app/concerns/openai_concern.rb:85 | no | app/concerns/openai_concern.rb:8 | `[{"where": "template", "at": ".env.example:190", "how": "literal"}]` | custom OpenAI-compatible endpoint base URL |
| ADDITIONAL_GEMS | Comma-separated list of external Agent or translation gems added dynamically to Gemfile. | no | .@bundler | prepares, starts, builds | Gemfile:213, lib/gemfile_helper.rb:49 | no |  | `[{"where": "template", "at": ".env.example:204", "how": "literal"}, {"where": "dockerfile", "at": "docker/multi-process/Dockerfile:43", "how": "reference"}, {"where": "dockerfile", "at": "docker/single-process/Dockerfile:40", "how": "reference"}]` | external Huginn Agent and locale gems |
| FARADAY_HTTP_BACKEND | HTTP adapter backend used by Faraday (defaults to typhoeus). | no | .@bundler | starts | app/concerns/web_request_concern.rb:187 | no | app/concerns/web_request_concern.rb:187 | `[{"where": "template", "at": ".env.example:219", "how": "literal"}]` |  |
| GRPC_USE_SYSTEM_ROOTS_OVER_LANGUAGE_CALLBACK | Tells gRPC (used by Google Cloud gems) to trust OS root certificates rather than bundled roots.pem. | no | .@bundler | starts, tests | config/application.rb:20 | no | config/application.rb:20 |  |  |
| OUTBOUND_NETWORK_OPEN_TIMEOUT | Connection open timeout in seconds for outbound Agent HTTP and network calls. | no | .@bundler | starts | lib/network_timeout.rb:18 | no | lib/network_timeout.rb:18 | `[{"where": "template", "at": ".env.example:228", "how": "literal"}]` |  |
| OUTBOUND_NETWORK_TIMEOUT | Overall read/write timeout in seconds for outbound Agent HTTP and network calls. | no | .@bundler | starts | lib/network_timeout.rb:93 | no | lib/network_timeout.rb:93 | `[{"where": "template", "at": ".env.example:229", "how": "literal"}]` |  |
| DEFAULT_HTTP_USER_AGENT | Default User-Agent header sent by HTTP Agents. | no | .@bundler | starts | app/concerns/web_request_concern.rb:203 | no | app/concerns/web_request_concern.rb:203 | `[{"where": "template", "at": ".env.example:233", "how": "literal"}]` |  |
| ENABLE_INSECURE_AGENTS | Enables Agents that read/write local files or run host shell commands when set to true. | no | .@bundler | starts, tests | app/models/agents/local_file_agent.rb:12, app/models/agents/shell_command_agent.rb:9, lib/google_calendar.rb:74 | no |  | `[{"where": "template", "at": ".env.example:237", "how": "literal"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | LocalFileAgent, ShellCommandAgent, and local key-file paths in GoogleCalendarPublishAgent |
| ALLOW_UNRESTRICTED_AGENT_WEB_RESPONSES | Relaxes sandbox CSP and MIME restrictions on non-admin Agent web_requests endpoints when set to true. | no | .@bundler | starts | app/controllers/web_requests_controller.rb:45 | no |  | `[{"where": "template", "at": ".env.example:242", "how": "literal"}]` | relaxed CSP and redirects on non-admin Agent web_requests responses |
| OUTBOUND_PROXY | HTTP(S) proxy URL (which may contain credentials) applied to outbound requests. | yes | .@bundler | starts | lib/outbound_proxy.rb:21, docker/scripts/setup_env:142 | no |  | `[{"where": "template", "at": ".env.example:253", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:143", "how": "literal"}]` | global outbound HTTP(S) egress proxy for all HTTP clients |
| AGENT_PROXY | HTTP(S) proxy URL (which may contain credentials) used by Agent outbound requests. | yes | .@bundler | starts | lib/outbound_proxy.rb:25, docker/scripts/setup_env:130 | no |  | `[{"where": "template", "at": ".env.example:261", "how": "empty"}, {"where": "script", "at": "docker/scripts/setup_env:131", "how": "literal"}]` | outbound HTTP(S) egress proxy scoped to Agents |
| ENABLE_SMOKESCREEN | Starts the bundled Smokescreen egress proxy on 127.0.0.1:4750 and routes OUTBOUND_PROXY and AGENT_PROXY through it. | no |  | starts | docker/scripts/setup_env:130, docker/scripts/setup_env:142, docker/multi-process/scripts/bootstrap.sh:6, docker/single-process/scripts/init:12 | no |  | `[{"where": "script", "at": "docker/scripts/setup_env:92", "how": "empty"}]` | bundled Smokescreen egress proxy for all outbound requests in Docker |
| START_SMOKESCREEN | Starts Smokescreen on 127.0.0.1:4750 and points AGENT_PROXY to it inside Docker containers. | no |  | starts | docker/scripts/setup_env:130, docker/multi-process/scripts/bootstrap.sh:6, docker/single-process/scripts/init:12 | no |  | `[{"where": "template", "at": ".env.example:260", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:105", "how": "empty"}]` | bundled Smokescreen egress proxy for AGENT_PROXY in Docker |
| SMOKESCREEN_OPTS | Additional command-line flags (such as --allow-range) passed to the Smokescreen proxy. | no |  | starts | docker/scripts/smokescreen:7 | no |  | `[{"where": "script", "at": "docker/scripts/setup_env:103", "how": "empty"}]` | extra CLI flags for Smokescreen egress proxy |
| SMOKESCREEN_COMMIT | Git commit of github.com/stripe/smokescreen installed in the Docker Go build stage. | no |  | builds, prepares | docker/multi-process/Dockerfile:9, docker/single-process/Dockerfile:9 | no | docker/multi-process/Dockerfile:5 | `[{"where": "dockerfile", "at": "docker/multi-process/Dockerfile:5", "how": "literal"}, {"where": "dockerfile", "at": "docker/single-process/Dockerfile:5", "how": "literal"}]` |  |
| ENABLE_SECOND_PRECISION_SCHEDULE | Enables second-precision cron expressions in SchedulerAgent when set to true. | no | .@bundler | starts | app/models/agents/scheduler_agent.rb:11 | no |  | `[{"where": "template", "at": ".env.example:267", "how": "literal"}]` | 6-field second-precision cron schedules in SchedulerAgent |
| SCHEDULER_FREQUENCY | Polling interval in seconds for Rufus::Scheduler inside AgentRunner (defaults to 0.3). | no | .@bundler | starts | lib/agent_runner.rb:17 | no | lib/agent_runner.rb:17 | `[{"where": "template", "at": ".env.example:272", "how": "literal"}]` |  |
| EVENT_EXPIRATION_CHECK | Interval between AgentCleanupExpiredJob runs (defaults to 6h). | no | .@bundler | starts | lib/huginn_scheduler.rb:124 | no | lib/huginn_scheduler.rb:124 | `[{"where": "template", "at": ".env.example:276", "how": "literal"}]` |  |
| USE_JQ | Path or binary name of jq enabling JqAgent. | no | .@bundler | starts, tests | app/models/agents/jq_agent.rb:13 | no |  | `[{"where": "template", "at": ".env.example:283", "how": "literal"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` | JqAgent subprocess execution |
| USE_GRAPHVIZ_DOT | Path or command name of the Graphviz dot binary used by DotHelper. | no | .@bundler | starts | app/helpers/dot_helper.rb:28, bin/screenshots:16 | no | docker/scripts/setup_env:47 | `[{"where": "template", "at": ".env.example:288", "how": "literal"}, {"where": "deployment", "at": "app.json:23", "how": "literal"}, {"where": "script", "at": "docker/scripts/setup_env:47", "how": "literal"}]` | local Graphviz SVG diagram rendering instead of Google Chart Tools |
| DIAGRAM_DEFAULT_LAYOUT | Optional default layout direction (e.g. horizontal) for the Agent event flow diagram. | no | .@bundler | starts | app/helpers/dot_helper.rb:176 | no |  | `[{"where": "template", "at": ".env.example:294", "how": "literal"}]` | default Graphviz layout direction for Agent diagrams |
| TIMEZONE | Application and HuginnScheduler timezone (defaults to Pacific Time (US & Canada)). | no | .@bundler | starts | config/application.rb:58, lib/huginn_scheduler.rb:115 | no | config/application.rb:58 | `[{"where": "template", "at": ".env.example:297", "how": "literal"}]` |  |
| LOCALE | Default I18n UI locale (defaults to en). | no | .@bundler | starts | config/application.rb:63 | no | config/application.rb:63 | `[{"where": "template", "at": ".env.example:301", "how": "literal"}]` |  |
| FAILED_JOBS_TO_KEEP | Maximum number of failed delayed_jobs rows retained by hourly cleanup (defaults to 100). | no | .@bundler | starts, tests | lib/huginn_scheduler.rb:190 | no | lib/huginn_scheduler.rb:190 | `[{"where": "template", "at": ".env.example:304", "how": "literal"}, {"where": "env file", "at": "spec/env.test", "how": "literal"}]` |  |
| DELAYED_JOB_MAX_RUNTIME | Maximum runtime in minutes for a Delayed::Job before timeout (defaults to 2). | no | .@bundler | starts | config/initializers/delayed_job.rb:3 | no | config/initializers/delayed_job.rb:3 | `[{"where": "template", "at": ".env.example:311", "how": "literal"}]` |  |
| DELAYED_JOB_SHUTDOWN_GRACE | Grace period in seconds before delayed_job_master forcibly terminates a timed-out worker (defaults to 10). | no | .@bundler | starts | lib/delayed_job_watchdog/master.rb:46, lib/delayed_job_watchdog/master.rb:95 | no | lib/delayed_job_watchdog/master.rb:46 | `[{"where": "template", "at": ".env.example:315", "how": "literal"}]` |  |
| AGENT_EXECUTION_LOCK_TIMEOUT | Database advisory lock wait timeout in seconds for concurrent Agent execution (defaults to 30). | no | .@bundler | starts | app/models/agent.rb:10 | no | app/models/agent.rb:10 | `[{"where": "template", "at": ".env.example:320", "how": "literal"}]` |  |
| DELAYED_JOB_SLEEP_DELAY | Polling interval in seconds for Delayed::Worker and delayed_job_master (defaults to 10). | no | .@bundler | starts | config/initializers/delayed_job.rb:7 | no | config/initializers/delayed_job.rb:7 | `[{"where": "template", "at": ".env.example:323", "how": "literal"}]` |  |
| DELAYED_JOB_WORKERS | Number of single-threaded worker processes supervised by delayed_job_master (defaults to 1, set to 2 in Procfile). | no | .@bundler | starts | config/delayed_job_master.rb:10 | no | config/delayed_job_master.rb:10 | `[{"where": "template", "at": ".env.example:327", "how": "literal"}, {"where": "script", "at": "Procfile:12", "how": "literal"}]` |  |
| DELAYED_JOB_MAX_MEMORY | RSS memory threshold in MiB above which delayed_job_master recycles a worker process (defaults to 512). | no | .@bundler | starts | config/delayed_job_master.rb:14 | no | config/delayed_job_master.rb:14 | `[{"where": "template", "at": ".env.example:330", "how": "literal"}]` |  |
| SPRING | Enables the Spring application preloader gems when set. | no | .@bundler | prepares, tests, starts | Gemfile:162, bin/spring:13 | no |  |  | Spring Rails preloader in development |
| BUNDLE_GEMFILE | Path to Gemfile used by Bundler (defaults to ./Gemfile). | no | .@bundler | starts, tests, prepares | config/boot.rb:1 | no | config/boot.rb:1 |  |  |
| BACKTRACE | Disables Rails backtrace silencers when set. | no | .@bundler | starts, tests, debug | config/initializers/backtrace_silencers.rb:8 | no |  |  | unsilenced full Ruby exception backtraces |
| COVERAGE | Enables SimpleCov coverage tracking during local RSpec runs. | no | .@bundler | tests | spec/rails_helper.rb:3 | no |  |  | local SimpleCov HTML coverage report |
| RSPEC_TASK | Set to spec:nofeatures by lib/tasks/rspec.rake to avoid loading capybara_helper. | no | .@bundler | tests | spec/rails_helper.rb:77 | no |  | `[{"where": "script", "at": "lib/tasks/rspec.rake:5", "how": "literal"}]` | skipping Capybara initialization in spec:nofeatures |
| CHROME_BIN | Path to the Chrome executable used by Capybara/Selenium. | no | .@bundler | tests | spec/capybara_helper.rb:23, bin/screenshots:28 | no |  | `[{"where": "dockerfile", "at": "docker/test/Dockerfile:37", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:33", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:53", "how": "literal"}]` | custom Google Chrome binary path for Selenium feature specs |
| USE_HEADED_CHROME | Switches Capybara Selenium driver from headless to headed Chrome when set. | no | .@bundler | tests | spec/capybara_helper.rb:40 | no |  |  | visible non-headless Chrome window during feature specs |
| OUTDATED_DOCKER_REGISTRY | Displays a UI banner prompting users to migrate from Docker Hub to ghcr.io when set to true. | no | .@bundler | starts | app/controllers/application_controller.rb:62 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:371", "how": "literal"}]` | in-app warning banner for Docker Hub images |
| START_MYSQL | Starts embedded mysqld inside the multi-process Docker container when no external DB is linked. | no |  | starts | docker/scripts/setup_env:43, docker/scripts/setup_env:135, docker/multi-process/scripts/bootstrap.sh:12 | no | docker/scripts/setup_env:43 | `[{"where": "script", "at": "docker/scripts/setup_env:104", "how": "empty"}]` |  |
| DO_NOT_RUN_JOBS | Comments out the jobs process in Procfile before starting Foreman in the multi-process container. | no |  | starts | docker/multi-process/scripts/init:14 | no |  |  | disabling background jobs in the multi-process container |
| DO_NOT_CREATE_DATABASE | Skips bundle exec rake db:create during container boot when non-empty. | no |  | starts, prepares | docker/multi-process/scripts/foreman.sh:21, docker/single-process/scripts/init:17, .s2i/bin/run:17 | no |  |  | skipping rake db:create on container startup |
| DO_NOT_MIGRATE | Skips bundle exec rake db:migrate during multi-process or S2I container boot when non-empty. | no |  | starts, prepares | docker/multi-process/scripts/foreman.sh:26, .s2i/bin/run:22 | no |  |  | skipping rake db:migrate on container startup |
| DO_NOT_SEED | Skips bundle exec rake db:seed during container boot when non-empty. | no |  | starts, prepares | docker/multi-process/scripts/foreman.sh:30, docker/single-process/scripts/init:32, .s2i/bin/run:27 | no |  |  | skipping rake db:seed on container startup |
| INTENTIONALLY_SLEEP | Number of seconds to sleep before connecting to the database in docker/multi-process/scripts/foreman.sh. | no |  | starts | docker/multi-process/scripts/foreman.sh:5 | no |  | `[{"where": "compose", "at": "docker/multi-process/develop.yml:25", "how": "literal"}]` | startup delay before database connection in multi-process container |
| DATABASE_INITIAL_CONNECT_MAX_RETRIES | Maximum number of rake database_test:ping retries in foreman.sh. | no |  | starts, prepares | docker/multi-process/scripts/foreman.sh:10 | no |  |  | database ping retry loop before Foreman startup |
| DATABASE_INITIAL_CONNECT_SLEEP | Seconds between database_test:ping retries (defaults to 5). | no |  | starts, prepares | docker/multi-process/scripts/foreman.sh:15 | no | docker/multi-process/scripts/foreman.sh:15 |  |  |
| WORKER_CMD | Worker command passed to single-process init or OpenShift S2I run script. | no |  | starts | docker/single-process/scripts/init:6, .s2i/bin/run:36 | no | .s2i/bin/run:36 |  |  |
| HUGINN_DATABASE_NAME | Docker HUGINN_-prefixed override for DATABASE_NAME. | no |  | starts, prepares | docker/scripts/setup_env:58 | no |  | `[{"where": "env file", "at": "docker/mysql.env", "how": "literal"}, {"where": "env file", "at": "docker/postgres.env", "how": "literal"}]` | Docker container override for DATABASE_NAME |
| HUGINN_DATABASE_USERNAME | Docker HUGINN_-prefixed override for DATABASE_USERNAME. | no |  | starts, prepares | docker/scripts/setup_env:56 | no |  | `[{"where": "env file", "at": "docker/mysql.env", "how": "literal"}, {"where": "env file", "at": "docker/postgres.env", "how": "literal"}]` | Docker container override for DATABASE_USERNAME |
| HUGINN_DATABASE_PASSWORD | Docker HUGINN_-prefixed override for DATABASE_PASSWORD. | yes |  | starts, prepares | docker/scripts/setup_env:57 | no |  | `[{"where": "env file", "at": "docker/mysql.env", "how": "literal"}, {"where": "env file", "at": "docker/postgres.env", "how": "literal"}]` | Docker container override for DATABASE_PASSWORD |
| HUGINN_DATABASE_HOST | Docker HUGINN_-prefixed override for DATABASE_HOST. | no |  | starts, prepares | docker/scripts/setup_env:48 | no |  |  | Docker container override for DATABASE_HOST |
| HUGINN_DATABASE_PORT | Docker HUGINN_-prefixed override for DATABASE_PORT. | no |  | starts, prepares | docker/scripts/setup_env:49 | no |  |  | Docker container override for DATABASE_PORT |
| HUGINN_DATABASE_ENCODING | Docker HUGINN_-prefixed override for DATABASE_ENCODING. | no |  | starts, prepares | docker/scripts/setup_env:52, docker/scripts/setup_env:54 | no |  |  | Docker container override for DATABASE_ENCODING |
| HUGINN_RAILS_ENV | Docker HUGINN_-prefixed override for RAILS_ENV. | no |  | starts, prepares | docker/scripts/setup_env:59 | no |  |  | Docker container override for RAILS_ENV |
| HUGINN_PORT | Docker HUGINN_-prefixed override for PORT. | no |  | starts | docker/scripts/setup_env:63 | no |  |  | Docker container override for PORT |
| HUGINN_USE_GRAPHVIZ_DOT | Docker HUGINN_-prefixed override for USE_GRAPHVIZ_DOT. | no |  | starts | docker/scripts/setup_env:47 | no |  |  | Docker container override for USE_GRAPHVIZ_DOT |
| MYSQL_PORT_3306_TCP_ADDR | MySQL container host address read by docker/scripts/setup_env. | no |  | starts, prepares | docker/scripts/setup_env:34 | no |  | `[{"where": "env file", "at": "docker/mysql.env", "how": "literal"}]` | linked MySQL container host detection |
| MYSQL_PORT_3306_TCP_PORT | MySQL container TCP port read by docker/scripts/setup_env (defaults to 3306). | no |  | starts, prepares | docker/scripts/setup_env:37 | no | docker/scripts/setup_env:37 |  | linked MySQL container port detection |
| MYSQL_ROOT_PASSWORD | Root password configured on MySQL Docker service containers. | yes |  | starts, tests | docker/test/develop.yml:6, .github/workflows/ci.yml:42 | no |  | `[{"where": "env file", "at": "docker/mysql.env", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:6", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:42", "how": "literal"}]` | MySQL container root password |
| POSTGRES_PORT_5432_TCP_ADDR | PostgreSQL container host address read by docker/scripts/setup_env. | no |  | starts, prepares | docker/scripts/setup_env:38 | no |  | `[{"where": "env file", "at": "docker/postgres.env", "how": "literal"}]` | linked PostgreSQL container host detection |
| POSTGRES_PORT_5432_TCP_PORT | PostgreSQL container TCP port read by docker/scripts/setup_env (defaults to 5432). | no |  | starts, prepares | docker/scripts/setup_env:41 | no | docker/scripts/setup_env:41 |  | linked PostgreSQL container port detection |
| POSTGRES_USER | User configured on PostgreSQL Docker service containers. | no |  | starts, tests | docker/test/develop.yml:17, .github/workflows/ci.yml:53 | no |  | `[{"where": "env file", "at": "docker/postgres.env", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:17", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:53", "how": "literal"}]` | PostgreSQL container superuser name |
| POSTGRES_PASSWORD | Password configured on PostgreSQL Docker service containers. | yes |  | starts, tests | docker/test/develop.yml:18, .github/workflows/ci.yml:54 | no |  | `[{"where": "env file", "at": "docker/postgres.env", "how": "literal"}, {"where": "compose", "at": "docker/test/develop.yml:18", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:54", "how": "literal"}]` | PostgreSQL container password |
| HUGINN_IMAGE | Base Huginn single-process Docker image built upon by docker/test/Dockerfile. | no |  | builds | docker/test/Dockerfile:2 | no | docker/test/Dockerfile:1 | `[{"where": "dockerfile", "at": "docker/test/Dockerfile:1", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:416", "how": "variable"}]` |  |
| CAPISTRANO_DEPLOY_SERVER | Target SSH server hostname for Capistrano deployments. | no | .@bundler | release | config/deploy/production.rb:1 | no |  | `[{"where": "template", "at": ".env.example:337", "how": "empty"}]` | Capistrano production deployment target host |
| CAPISTRANO_DEPLOY_USER | Target SSH user for Capistrano deployments (defaults to huginn). | no | .@bundler | release | config/deploy/production.rb:2 | no | config/deploy/production.rb:2 | `[{"where": "template", "at": ".env.example:338", "how": "empty"}]` |  |
| CAPISTRANO_DEPLOY_PORT | Target SSH port for Capistrano deployments (defaults to 22). | no | .@bundler | release | config/deploy/production.rb:3 | no | config/deploy/production.rb:3 |  |  |
| CAPISTRANO_DEPLOY_REPO_URL | Git repository URL deployed by Capistrano. | no | .@bundler | release | config/deploy.rb:8 | no | config/deploy.rb:8 | `[{"where": "template", "at": ".env.example:339", "how": "empty"}]` |  |
| CAPISTRANO_DEPLOY_BRANCH | Git branch deployed by Capistrano (falls back to BRANCH or master). | no | .@bundler | release | config/deploy.rb:11 | no | config/deploy.rb:11 |  |  |
| BRANCH | Fallback Git branch variable for Capistrano deployment. | no | .@bundler | release | config/deploy.rb:11 | no | config/deploy.rb:11 |  |  |
| VERSION | Optional version override for updating the vendored dotenv gem. | no | .@bundler | release | lib/tasks/vendor.rake:15 | no | lib/tasks/vendor.rake:15 |  | explicit dotenv gem version for rake vendor:update_dotenv |
| DOCKERHUB_USERNAME | Docker Hub account username stored as a GitHub Actions secret for image release workflows. | no |  | release | .github/workflows/ci.yml:363, .github/workflows/docker-tag.yml:140 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:363", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-tag.yml:140", "how": "secret"}]` | Docker Hub image publishing in GitHub Actions |
| DOCKERHUB_TOKEN | Docker Hub access token stored as a GitHub Actions secret for image release workflows. | yes |  | release | .github/workflows/ci.yml:364, .github/workflows/docker-tag.yml:141 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:364", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-tag.yml:141", "how": "secret"}]` | Docker Hub image publishing in GitHub Actions |
| GH_TOKEN | GitHub token provided by GitHub Actions for publishing stats, badges, deployments, and verifying action lockfiles. | yes |  | release | .github/workflows/ci.yml:158, .github/workflows/container-downloads.yml:79, .github/workflows/docker-tag.yml:95, .github/workflows/actions-lock.yml:26, .github/workflows/renovate_bundle_install_ruby.yml:38 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:158", "how": "secret"}, {"where": "ci", "at": ".github/workflows/container-downloads.yml:79", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-tag.yml:95", "how": "secret"}]` | GitHub API and git push automation in CI workflows |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| .@bundler | Web app | form | url: session_path(resource_name) | Signs in at /users/sign_in with the seeded administrator account (username defaults to admin; password comes from SEED_PASSWORD or is randomly generated and printed by rake db:seed). | app/views/devise/sessions/new.html.erb:9 | app/models/user.rb:43 | `{"from": "seed", "env": ["SEED_USERNAME", "SEED_EMAIL", "SEED_PASSWORD"], "at": "db/seeds/seeder.rb:12", "user": "admin", "documented_in": "doc/manual/installation.md:372"}` | OAuth service connection, Agent creation and configuration, Agent dry run, Manual agent check and event re-emission, Agent diagram rendering, Location event map display, Scenario export and import, User credentials export and import, User account administration and impersonation, Background job queue administration, Navigation bar worker status polling |
| .@bundler | Web app | form | url: session_path(resource_name) | Registers a new standard user at /users/sign_up using INVITATION_CODE (unless SKIP_INVITATION_CODE=true) and signs in via /users/sign_in. | app/views/devise/sessions/new.html.erb:9 | app/models/user.rb:43 | `{"from": "registration", "env": ["INVITATION_CODE", "SKIP_INVITATION_CODE", "REQUIRE_CONFIRMED_EMAIL"], "at": "app/views/devise/registrations/new.html.erb:10"}` | OAuth service connection, Agent creation and configuration, Agent dry run, Manual agent check and event re-emission, Agent diagram rendering, Location event map display, Scenario export and import, User credentials export and import, Navigation bar worker status polling |
| .@bundler | Web app | form | bob: | Fixture standard user 'bob' loaded from spec/fixtures/users.yml and authenticated via Warden login_as(users(:bob)) in RSpec and Capybara feature tests. | spec/fixtures/users.yml:3 | spec/capybara_helper.rb:56 | `{"from": "fixture", "env": [], "at": "spec/fixtures/users.yml:3", "user": "bob"}` | tests of ., Agent creation and configuration, Agent dry run, Scenario export and import |
| .@bundler | Web app | form | jane: | Fixture administrator 'jane' (admin: true) loaded from spec/fixtures/users.yml and authenticated via Warden login_as(users(:jane)) in admin feature specs. | spec/fixtures/users.yml:9 | spec/capybara_helper.rb:56 | `{"from": "fixture", "env": [], "at": "spec/fixtures/users.yml:9", "user": "jane"}` | tests of ., User account administration and impersonation |
| .@bundler |  | token | /users/:user_id/web_requests/:agent_id/:secret | Unauthenticated external HTTP callers authenticate to Agent web_requests, legacy webhooks, and update_location endpoints using a per-Agent secret token configured in the Agent's options JSON. | config/routes.rb:99 | app/controllers/web_requests_controller.rb:41 | `{"from": "none", "env": [], "at": "app/models/agents/webhook_agent.rb:60"}` | Inbound agent web request and webhook |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level folders doc/, media/, tmp/, and vendor/ are not members of any runtime node | doc/ holds project documentation and screenshots, media/ holds brand logos and icon sources, tmp/ holds only .gitkeep, and vendor/ holds vendored third-party frontend assets (Bootstrap 3, D3, Rickshaw, Typeahead) and the vendored dotenv-3.2.0 gem |
| Additional lower-volume Agent integrations (HipChat, Weibo, Wit.ai, PhantomJsCloud, NextBus, StubHub, and 37signals/Basecamp OAuth) are folded under Built-in agents rather than separate external nodes | Huginn ships 74 built-in Agents in app/models/agents/; the 25 primary external services and protocols are modeled as explicit nodes while remaining niche single-Agent APIs are documented in graph.json external_calls |
| External Agent gems loaded dynamically via ENV['ADDITIONAL_GEMS'] cannot be mapped statically | Gemfile:213 and config/initializers/requires.rb:3 load arbitrary user-specified Agent and locale gems at runtime from outside the repository |
| Tracked files docker/mysql.env, docker/postgres.env, spec/env.test, and spec/data_fixtures/private.key were not opened for values | Hard security rule forbids opening or citing non-template env values or private keys |

### Of the graph

| what | class |
| --- | --- |
| package.json omits the name field and shares root '.' with Gemfile; the npm module uses 'huginn' from package-lock.json:2 so both root modules have distinct identities | shared_root |
| Rails view helpers use named path helpers (e.g. agents_path, run_agent_path) rather than literal paths, and RESTful resources generate multi-verb routes from single DSL lines in config/routes.rb | reverse_routing |
| 74 Agent subclasses under app/models/agents/ use ActiveRecord Single Table Inheritance and dynamic class dispatch (Object.const_get, Agent.with_execution_lock, trigger_web_request); individual per-Agent sub-flows are summarized at the Agent/Built-in agents boundary | dynamic_dispatch |
| External Agent and locale gems can be loaded dynamically via ENV['ADDITIONAL_GEMS'] (Gemfile:213, config/initializers/requires.rb:3) from outside the repository | dynamic_dispatch |
| Outbound HTTP targets for WebsiteAgent, PostAgent, RssAgent, HttpStatusAgent, JavaScriptAgent, and ScenarioImport URLs are user-supplied at runtime rather than fixed hosts | dynamic_url |
| The 6 inbound web_requests/webhooks/update_location routes have no caller inside the repository because external services and clients invoke them | no_caller_in_repository |
| spec/ holds 163 *_spec.rb files (plus 1 helper spec file spec/features/toggle_visibility_of_disabled_agents.rb) across models (81), lib (28), controllers (14), features (12), concerns (7), helpers (6), migrations (4), jobs (2), importers (2), routing (2), db (1), docker (1), initializers (1), presenters (1), requests (1), and tasks (1); only representative specs are listed in entry_points.test | not_enumerated |
| Tracked environment files docker/mysql.env, docker/postgres.env, and spec/env.test, plus test fixture spec/data_fixtures/private.key, were not opened for values | environment_file |
| Full list of all 155 environment variables is recorded in commands.json environment; graph.json config highlights the primary 35 runtime/boot keys | not_enumerated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| huginn | no standalone JavaScript test runner or test files for the root npm unit huginn | package.json declares only the esbuild build script; tmp/build/url-polyfill.js is tested indirectly via RSpec in spec/models/agents/java_script_agent_spec.rb and spec/features/java_script_agent_spec.rb | no_tests |
| huginn | no debug command for the root npm unit huginn | the npm unit is a static build-time asset and esbuild polyfill bundle with no runtime server | no_debug |
| .@bundler | no debug command proposed for bin/delayed_job_master | bin/delayed_job_master forks managed child worker processes with a watchdog supervisor, so attaching a single-process rdbg session directly to the master is not a plain convention | no_debug |
| .@bundler | port of the Capybara test web server during RSpec feature specs | spec/capybara_helper.rb leaves Capybara.server_port unset so Capybara binds an ephemeral localhost port | port_not_declared |
| .@bundler | port of bundle exec rake production:start and embedded mysqld_safe | production Puma binds unix://tmp/sockets/puma.sock behind Nginx (config/puma.rb:28, deployment/nginx/huginn:13) and embedded mysqld binds /app/tmp/sockets/mysqld.sock (docker/scripts/setup_env:136) | port_not_declared |
| .@bundler | tracked environment files docker/mysql.env (5 vars), docker/postgres.env (6 vars), and spec/env.test (21 vars) | tracked files of values: only variable names were extracted, their values were never read | environment_file |
| .@bundler | literal default or test credentials in config/database.yml:34, docker/multi-process/Dockerfile:50,56,57, docker/single-process/Dockerfile:47,53,54, .github/workflows/ci.yml:36,42,54, docker/test/develop.yml:6,18,37,57, bin/screenshots:69, and default invitation code at app/models/user.rb:8 | placeholders or test credentials written directly in source/CI/compose files; their values were not copied | secret_in_source |
| .@bundler | third-party OAuth app credentials and SaaS API keys for OAuth service connections and external-API Agents | connecting X, Tumblr, Dropbox, Evernote, Google OAuth, Threads, or Raindrop.io services and running cloud Agents (OpenAI, AWS S3, Slack, Telegram, Twilio, Pirate Weather, Google Calendar/Translate, Jira, AfterShip, etc.) requires external accounts and credentials | external_account_required |
| .@bundler | Docker release integration specs in huginn/huginn_docker_specs and reusable lockfile-maintenance workflow | .github/workflows/docker-tag.yml:51 checks out external repo huginn/huginn_docker_specs to run bundle exec rake at line 71, and .github/workflows/lockfile-maintenance.yml:14 calls external workflow knu/lockfile-maintenance-action | outside_repository |
| .@bundler | maintenance, lint, release, and utility commands: rubocop (Gemfile:158), cap production deploy (doc/manual/capistrano.md:30), bin/setup_heroku (bin/setup_heroku:1), bin/screenshots (bin/screenshots:1), bin/decrypt_backup.rb (bin/decrypt_backup.rb:11), rake icons (lib/tasks/icon.rake:5), rake agents:migrate_jsonpaths (lib/tasks/jsonpath.rake:3), rake stats:containers:collect and stats:containers:record (lib/tasks/stats.rake:6,15), rake vendor:update_dotenv (lib/tasks/vendor.rake:7), rake production:check/stop/force_stop/status/restart (lib/tasks/production.rake:25-50), bundle update --ruby (.github/workflows/renovate_bundle_install_ruby.yml:34), gh actions-lock --verify (.github/workflows/actions-lock.yml:28), and docker buildx imagetools create / build --push (.github/workflows/ci.yml:322,372, .github/workflows/docker-tag.yml:145) | linting, deployment, release tagging, icon/screenshot generation, data migration, and maintenance tasks outside the five command kinds | other_kind |
