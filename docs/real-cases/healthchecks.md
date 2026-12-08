# Healthchecks (`healthchecks`)

Written by `python tests/references/case_pages.py` from the references in `examples/healthchecks/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/healthchecks/healthchecks |
| commit | 6c05a7adf266efb70f9517727bef9ea8b2bbf52f |
| licence | BSD-3-Clause |
| why | Django monitoring service with one notification integration per SaaS under hc/integrations, a database chosen by an environment variable and vendored Bootstrap |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 149 |
| flows | 115 |
| flow steps | 475 |
| modules | 1 |
| entry points | 379 |
| routes joined to callers | 250 |
| external calls | 48 |
| stores | 19 |
| declared commands | 36 |
| proposed commands | 1 |
| environment variables | 118 |
| of which secret | 21 |
| logins | 15 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Healthchecks | altro |  |  |  | The whole system: a monitoring service for cron jobs and scheduled tasks that listens for pings and alerts when one does not arrive on time. | manage.py, hc/urls.py, hc/settings.py, hc/wsgi.py, hc/lib, requirements.txt, requirements-dev.txt, mypy.ini | `[{"at": "hc/settings.py:92", "has": "INSTALLED_APPS"}, {"at": "hc/urls.py:15", "has": "urlpatterns"}]` |  |  |  |  |  |  |
| Team member | attore | external |  |  | A signed-in person who owns a project or belongs to its team (read-only, regular or manager) and watches its checks. |  | `[{"at": "hc/accounts/models.py:607", "has": "class Member"}]` | hc/accounts/models.py:607, hc/front/views.py:223 |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who is not signed in: signs up, signs in, reads the documentation, follows links in e-mails. |  | `[{"at": "hc/accounts/views.py:218", "has": "def signup"}]` | hc/accounts/views.py:217, hc/front/views.py:476 |  |  |  |  |  |
| Administrator | attore | external |  |  | The superuser who runs the instance: uses the administration panel and the management commands. |  | `[{"at": "templates/base.html:166", "has": "is_superuser"}]` | templates/base.html:166, hc/accounts/management/commands/createsuperuser.py:17 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the pages and runs their scripts. |  | `[{"at": "templates/base.html:5", "has": "block title"}]` | templates/base.html:5, hc/settings.py:280 |  |  |  |  |  |
| Security key | dispositivo | external |  |  | A WebAuthn security key or platform authenticator, used as a second factor. |  | `[{"at": "hc/lib/webauthn.py:20", "has": "Fido2Server"}]` | hc/lib/webauthn.py:19, static/js/webauthn-json.browser-global.js |  |  |  |  |  |
| Monitored job | altro | external |  |  | The cron job or scheduled task of the user that pings a check when it starts, succeeds or fails. |  | `[{"at": "hc/api/urls.py:75", "has": "ping/<uuid:code>"}]` | hc/api/urls.py:75, hc/api/management/commands/smtpd.py:138 | piattaforma di integrazione | source of the pings | HTTP requests and e-mail messages |  |  |
| API client | altro | external |  |  | A script or tool of the user that calls the Management API with the API key of a project. |  | `[{"at": "hc/api/decorators.py:49", "has": "X-Api-Key"}]` | hc/api/decorators.py:49, hc/api/urls.py:79 | piattaforma di integrazione | program that manages checks for the user | HTTP requests with an API key |  |  |
| Identity-aware reverse proxy | autenticazione | external |  |  | The reverse proxy that authenticates people and passes their e-mail address in the header named by REMOTE_USER_HEADER. |  | `[{"at": "hc/settings.py:161", "has": "REMOTE_USER_HEADER"}]` | hc/settings.py:161, hc/accounts/middleware.py:49 | provider | external sign-in | trusted HTTP request header |  |  |
| Postgres | database | external |  |  | The database server the compose file starts; one of the three engines DB chooses among. |  | `[{"at": "hc/settings.py:224", "has": "django.db.backends.postgresql"}]` | hc/settings.py:224, docker/docker-compose.yml:6 | provider | relational database of the instance when DB is postgres | SQL through the Django ORM | postgresql |  |
| MySQL | database | external |  |  | The MySQL or MariaDB server, the alternative engine chosen by DB. |  | `[{"at": "hc/settings.py:245", "has": "django.db.backends.mysql"}]` | hc/settings.py:245 | provider | relational database of the instance when DB is mysql or mariadb | SQL through the Django ORM | mysql |  |
| SQLite | database | external |  |  | The embedded engine used when DB names neither PostgreSQL nor MySQL. |  | `[{"at": "hc/settings.py:210", "has": "django.db.backends.sqlite3"}]` | hc/settings.py:210 | provider | default database, one file on disk | SQL through the Django ORM on the file hc.sqlite | sqlite |  |
| SMTP server | servizio o API | external |  |  | The mail server named by EMAIL_HOST that delivers sign-in links, alerts, reports and notices. |  | `[{"at": "hc/settings.py:324", "has": "smtp.EmailBackend"}]` | hc/settings.py:324, hc/lib/emails.py:25 | provider | outgoing e-mail | mail protocol |  |  |
| Bounce reporter | servizio o API | external |  |  | The program that receives bounces for the signed sender addresses and posts them to the instance. |  | `[{"at": "hc/api/views.py:900", "has": "message_from_bytes(request.body"}]` | hc/api/urls.py:71, hc/api/views.py:899 | provider | reports bounced e-mails | HTTP requests with the raw bounce message |  |  |
| AWS S3 compatible object storage | database | external |  |  | The optional bucket that keeps ping bodies over 100 bytes. |  | `[{"at": "hc/lib/s3.py:36", "has": "Minio("}]` | hc/lib/s3.py:36, hc/settings.py:345 | provider | storage of large ping bodies | S3 API calls with the MinIO client | aws.s3 |  |
| StatsD server | servizio o API | external |  |  | The optional metrics collector named by STATSD_HOST. |  | `[{"at": "hc/lib/statsd.py:39", "has": "StatsClient("}]` | hc/lib/statsd.py:39, hc/settings.py:353 | provider | collection of operational metrics | UDP packets |  |  |
| Prometheus | servizio o API | external |  |  | The user's Prometheus server that reads the status of a project's checks. |  | `[{"at": "hc/integrations/prometheus/views.py:82", "has": "hc_check_up"}]` | hc/integrations/prometheus/urls.py:22, hc/integrations/prometheus/views.py:38 | piattaforma di integrazione | scraper of check status | HTTP scraping with a read-only API key | prometheus |  |
| Monitoring system | altro | external |  |  | What polls the health, status and metrics addresses of the instance, the health check of the container among them. |  | `[{"at": "hc/api/views.py:876", "has": "X-Metrics-Key"}, {"at": "docker/Dockerfile:55", "has": "HEALTHCHECK"}]` | hc/api/views.py:876, docker/Dockerfile:55 | piattaforma di integrazione | watches the instance itself | HTTP requests |  |  |
| Apprise target | servizio o API | external |  |  | Whatever notification service the address a user typed points the Apprise library to. |  | `[{"at": "hc/integrations/apprise/transport.py:28", "has": "a.add(self.channel.value)"}]` | hc/integrations/apprise/transport.py:28 | piattaforma di integrazione | alert destination chosen by an Apprise address | calls made by the Apprise library |  |  |
| Discord | servizio o API | external |  |  | The chat service alerts are posted to. |  | `[{"at": "hc/integrations/discord/views.py:69", "has": "discordapp.com/api/oauth2/token"}]` | hc/integrations/discord/transport.py:20, hc/integrations/discord/views.py:69 | piattaforma di integrazione | chat that receives alerts | OAuth set-up and incoming webhook | discord |  |
| GitHub | servizio o API | external |  |  | The service where an issue is opened when a check goes down. |  | `[{"at": "hc/integrations/github/transport.py:43", "has": "api.github.com/repos"}]` | hc/integrations/github/transport.py:43, hc/integrations/github/client.py:27 | piattaforma di integrazione | issue tracker that receives alerts | GitHub App, OAuth and REST API calls | github |  |
| Google Chat | servizio o API | external |  |  | The chat service alerts are posted to. |  | `[{"at": "hc/integrations/googlechat/transport.py:18", "has": "class GoogleChat(HttpTransport)"}]` | hc/integrations/googlechat/transport.py:77 | piattaforma di integrazione | chat that receives alerts | incoming webhook | google.chat |  |
| Gotify | servizio o API | external |  |  | The self-hosted push server alerts are sent to. |  | `[{"at": "hc/integrations/gotify/transport.py:10", "has": "class Gotify"}]` | hc/integrations/gotify/transport.py:44 | piattaforma di integrazione | push notification server | API calls with an application token |  |  |
| Matrix | servizio o API | external |  |  | The Matrix homeserver whose rooms receive alerts. |  | `[{"at": "hc/integrations/matrix/transport.py:18", "has": "/_matrix/client/v3/rooms"}]` | hc/integrations/matrix/transport.py:18, hc/settings.py:371 | piattaforma di integrazione | chat that receives alerts | client API calls to a homeserver | matrix |  |
| Mattermost | servizio o API | external |  |  | The chat service alerts are posted to. |  | `[{"at": "hc/integrations/mattermost/transport.py:10", "has": "class Mattermost"}]` | hc/integrations/mattermost/transport.py:16 | piattaforma di integrazione | chat that receives alerts | incoming webhook | mattermost |  |
| Microsoft Teams | servizio o API | external |  |  | The chat service alerts are posted to as adaptive cards. |  | `[{"at": "hc/integrations/msteamsw/transport.py:13", "has": "class MsTeamsWorkflow"}]` | hc/integrations/msteamsw/transport.py:114 | piattaforma di integrazione | chat that receives alerts | workflow webhook |  |  |
| ntfy | servizio o API | external |  |  | The push service, ntfy.sh or a self-hosted server, alerts are published to. |  | `[{"at": "hc/integrations/ntfy/transport.py:52", "has": "https://ntfy.sh"}]` | hc/integrations/ntfy/transport.py:55 | piattaforma di integrazione | push notification server | API calls |  |  |
| Opsgenie | servizio o API | external |  |  | The service where alerts are opened and closed. |  | `[{"at": "hc/integrations/opsgenie/transport.py:68", "has": "api.opsgenie.com/v2/alerts"}]` | hc/integrations/opsgenie/transport.py:68 | piattaforma di integrazione | incident management | API calls | opsgenie |  |
| PagerTree | servizio o API | external |  |  | The service alerts are posted to. |  | `[{"at": "hc/integrations/pagertree/transport.py:9", "has": "class PagerTree"}]` | hc/integrations/pagertree/transport.py:32 | piattaforma di integrazione | incident management | incoming webhook | pagertree |  |
| PagerDuty | servizio o API | external |  |  | The service where incidents are triggered and resolved. |  | `[{"at": "hc/integrations/pd/transport.py:12", "has": "events.pagerduty.com"}]` | hc/integrations/pd/transport.py:12, hc/integrations/pd/views.py:36 | piattaforma di integrazione | incident management | install redirect and events API calls | pagerduty |  |
| Pushover | servizio o API | external |  |  | The push service alerts are sent through. |  | `[{"at": "hc/integrations/po/transport.py:17", "has": "api.pushover.net"}]` | hc/integrations/po/transport.py:17, hc/integrations/po/views.py:53 | piattaforma di integrazione | push notifications to phones | subscription redirect and API calls | pushover |  |
| Pushbullet | servizio o API | external |  |  | The push service alerts are sent through. |  | `[{"at": "hc/integrations/pushbullet/transport.py:11", "has": "api.pushbullet.com"}]` | hc/integrations/pushbullet/transport.py:11, hc/integrations/pushbullet/views.py:77 | piattaforma di integrazione | push notifications to devices | OAuth set-up and API calls | pushbullet |  |
| Rocket.Chat | servizio o API | external |  |  | The chat service alerts are posted to. |  | `[{"at": "hc/integrations/rocketchat/transport.py:13", "has": "class RocketChat"}]` | hc/integrations/rocketchat/transport.py:65 | piattaforma di integrazione | chat that receives alerts | incoming webhook | rocket-chat |  |
| Operating system shell | altro | external |  |  | The shell of the machine the alert sender runs on. |  | `[{"at": "hc/integrations/shell/transport.py:44", "has": "shell=True"}]` | hc/integrations/shell/transport.py:44 | provider | runs the command a user configured for an alert | subprocess of the alert sender |  |  |
| Signal | servizio o API | external |  |  | The messenger reached through the signal-cli daemon named by SIGNAL_CLI_SOCKET. |  | `[{"at": "hc/integrations/signal/transport.py:136", "has": "s.connect(address)"}]` | hc/integrations/signal/transport.py:133, hc/settings.py:414 | piattaforma di integrazione | messages to phones | JSON-RPC over the socket of a signal-cli daemon |  |  |
| Slack | servizio o API | external |  |  | The chat service alerts are posted to. |  | `[{"at": "hc/integrations/slack/views.py:103", "has": "slack.com/api/oauth.v2.access"}]` | hc/integrations/slack/transport.py:126, hc/integrations/slack/views.py:103 | piattaforma di integrazione | chat that receives alerts | OAuth set-up and incoming webhook | slack |  |
| Spike | servizio o API | external |  |  | The service alerts are posted to. |  | `[{"at": "hc/integrations/spike/transport.py:9", "has": "class Spike"}]` | hc/integrations/spike/transport.py:29 | piattaforma di integrazione | incident management | incoming webhook |  |  |
| Telegram | servizio o API | external |  |  | The messenger whose bot sends alerts and receives the /start command. |  | `[{"at": "hc/integrations/telegram/transport.py:20", "has": "api.telegram.org"}]` | hc/integrations/telegram/transport.py:20, hc/api/management/commands/settelegramwebhook.py:11 | piattaforma di integrazione | chat that receives alerts | bot API calls and webhook | telegram |  |
| Atlassian Trello | servizio o API | external |  |  | The board service that receives a card when a check goes down. |  | `[{"at": "hc/integrations/trello/transport.py:10", "has": "api.trello.com"}]` | hc/integrations/trello/transport.py:10, hc/integrations/trello/views.py:82 | piattaforma di integrazione | board where a card is created per alert | token authorization and API calls | atlassian.trello |  |
| Twilio | servizio o API | external |  |  | The telephony service behind the Phone Call, SMS and WhatsApp integrations. |  | `[{"at": "hc/integrations/sms/transport.py:17", "has": "api.twilio.com"}]` | hc/integrations/call/transport.py:18, hc/integrations/sms/transport.py:17, hc/integrations/whatsapp/transport.py:18 | provider | phone calls, SMS and WhatsApp messages | API calls and delivery status callbacks | twilio |  |
| VictorOps (Splunk On-Call) | servizio o API | external |  |  | The incident service alerts are posted to. |  | `[{"at": "hc/integrations/victorops/transport.py:12", "has": "class VictorOps"}]` | hc/integrations/victorops/transport.py:38 | piattaforma di integrazione | incident management | REST endpoint webhook |  |  |
| Webhook receiver | servizio o API | external |  |  | The HTTP address a user configured to be called when a check goes down or up. |  | `[{"at": "hc/integrations/webhook/transport.py:96", "has": "self.request(method, url"}]` | hc/integrations/webhook/transport.py:96 | piattaforma di integrazione | alert destination chosen by the user | HTTP requests the user defines |  |  |
| Zulip | servizio o API | external |  |  | The chat service alerts are posted to. |  | `[{"at": "hc/integrations/zulip/transport.py:13", "has": "class Zulip"}]` | hc/integrations/zulip/transport.py:38 | piattaforma di integrazione | chat that receives alerts | API calls with a bot key |  |  |
| Github Actions | servizio o API | external |  |  | The service that runs the tests, the type check, the coverage and the image build. |  | `[{"at": ".github/workflows/tests.yml:13", "has": "runs-on"}]` | .github/workflows/tests.yml:1 | provider | continuous integration | workflows started by repository events | github.actions |  |
| Docker Hub | altro | external |  |  | Where the image healthchecks/healthchecks is published. |  | `[{"at": ".github/workflows/publish_docker_image.yml:28", "has": "healthchecks/healthchecks"}]` | .github/workflows/publish_docker_image.yml:19 | provider | registry of the released images | image push from the CI | docker-hub |  |
| Coveralls | servizio o API | external |  |  | Where the coverage of the tests is sent. |  | `[{"at": ".github/workflows/coverage.yml:32", "has": "coveralls --service=github"}]` | .github/workflows/coverage.yml:32 | provider | test coverage reports | upload from the CI | coveralls |  |
| Documentation search index | filesystem | external |  |  | The tracked SQLite file search.db with the full text of the documentation. |  | `[{"at": "hc/front/views.py:517", "has": "search.db"}]` | hc/front/views.py:517, hc/front/management/commands/populate_searchdb.py:17 |  |  |  |  |  |
| Documentation pages on disk | filesystem | external |  |  | The rendered fragments under templates/docs that the documentation screen reads at each request. |  | `[{"at": "hc/front/views.py:482", "has": "templates/docs/{doc}.html-fragment"}]` | hc/front/views.py:482, hc/front/management/commands/render_docs.py:44 |  |  |  |  |  |
| Collected static files | filesystem | external |  |  | The folder static-collected with the scripts and styles the server serves. |  | `[{"at": "hc/settings.py:290", "has": "static-collected"}]` | hc/settings.py:290, docker/Dockerfile:47 |  |  |  |  |  |
| Web application | applicazione |  | Healthchecks | Browser | The site people open: projects, checks, integrations, account and documentation. | hc/front, hc/accounts/views.py, hc/accounts/forms.py, templates, static | `[{"at": "hc/urls.py:20", "has": "hc.front.urls"}]` |  |  |  |  |  |  |
| Log In | schermata |  | Web application | Browser | The sign-in page, by e-mail link or by password, with the page the link opens. | templates/accounts/login.html, templates/accounts/login_link_sent.html, templates/accounts/check_token_submit.html, hc/accounts/views.py::login, hc/accounts/views.py::check_token, hc/accounts/views.py::logout | `[{"at": "templates/accounts/login.html:24", "has": "Log In to"}]` |  |  |  |  |  | GET /accounts/login/, POST /accounts/login/, GET /accounts/login_link_sent/, GET /accounts/check_token/<str:username>/<str:token>/, POST /accounts/check_token/<str:username>/<str:token>/, POST /accounts/logout/, GET /admin/login/, POST /admin/login/ |
| Sign Up | schermata |  | Web application | Browser | The dialog where a visitor opens an account with an e-mail address. | templates/front/signup_modal.html, templates/accounts/signup_result.html, static/js/signup.js, hc/accounts/views.py::signup, hc/accounts/views.py::signup_csrf | `[{"at": "templates/base.html:194", "has": "Sign Up"}]` |  |  |  |  |  | GET /accounts/signup/csrf/, POST /accounts/signup/ |
| Two-factor Authentication | schermata |  | Web application | Browser | The second step of the sign-in, with a security key or an authenticator app code. | templates/accounts/login_webauthn.html, templates/accounts/login_totp.html, static/js/login_tfa.js, hc/accounts/views.py::login_webauthn, hc/accounts/views.py::login_totp | `[{"at": "templates/accounts/login_totp.html:8", "has": "Two-factor Authentication"}]` |  |  |  |  |  | GET /accounts/login/two_factor/, POST /accounts/login/two_factor/, GET /accounts/login/two_factor/totp/, POST /accounts/login/two_factor/totp/ |
| Enter a Confirmation Code | schermata |  | Web application | Browser | The page that asks for the code sent by e-mail before a sensitive account change. | templates/accounts/sudo.html, hc/accounts/decorators.py::require_sudo_mode | `[{"at": "templates/accounts/sudo.html:7", "has": "Enter a Confirmation Code"}]` |  |  |  |  |  |  |
| All Projects | schermata |  | Web application | Browser | The list of the person's projects with the overall status of each, and the menu that switches among them. | templates/front/projects.html, templates/front/projects_menu.html, templates/accounts/add_project_modal.html, static/js/projects.js, static/js/projects_menu.js, static/js/add_project_modal.js, hc/front/views.py::index, hc/front/views.py::projects_menu, hc/accounts/views.py::add_project | `[{"at": "hc/front/views.py:420", "has": "front/projects.html"}]` |  |  |  |  |  | GET /, GET /projects/menu/, POST /projects/add/ |
| Checks | schermata |  | Web application | Browser | The checks of one project with their live status, and the dialogs that create and edit them. | templates/front/checks.html, templates/front/checks_table.html, templates/front/add_check_modal.html, templates/front/update_name_modal.html, templates/front/update_timeout_modal.html, static/js/checks.js, static/js/add-check-modal.js, static/js/update-timeout-modal.js, hc/front/views.py::checks, hc/front/views.py::status, hc/front/views.py::add_check, hc/front/views.py::update_name, hc/front/views.py::update_timeout, hc/front/views.py::cron_preview, hc/front/views.py::oncalendar_preview, hc/front/views.py::validate_schedule, hc/front/views.py::switch_channel | `[{"at": "hc/front/views.py:314", "has": "front/checks.html"}]` |  |  |  |  |  | GET /projects/<uuid:code>/checks/, GET /projects/<uuid:code>/checks/status/, POST /projects/<uuid:code>/checks/add/, POST /checks/<uuid:code>/name/, POST /checks/<uuid:code>/timeout/, POST /checks/cron_preview/, POST /checks/oncalendar_preview/, GET /checks/validate_schedule/, POST /checks/<uuid:code>/channels/<uuid:channel_code>/enabled |
| Check details | schermata |  | Web application | Browser | One check: how to ping it, status, schedule, notification methods, recent events and the dangerous actions. | templates/front/details.html, templates/front/details_events.html, templates/front/details_downtimes.html, templates/front/filtering_rules_modal.html, templates/front/copy_modal.html, templates/front/transfer_modal.html, templates/front/clear_events_modal.html, templates/front/remove_check_modal.html, templates/front/show_usage_modal.html, static/js/details.js, hc/front/views.py::details, hc/front/views.py::status_single, hc/front/views.py::filtering_rules, hc/front/views.py::pause, hc/front/views.py::resume, hc/front/views.py::remove_check, hc/front/views.py::clear_events, hc/front/views.py::transfer, hc/front/views.py::copy, hc/front/views.py::uncloak | `[{"at": "hc/front/views.py:1049", "has": "front/details.html"}]` |  |  |  |  |  | GET /checks/<uuid:code>/details/, GET /checks/<uuid:code>/status/, POST /checks/<uuid:code>/filtering_rules/, POST /checks/<uuid:code>/pause/, POST /checks/<uuid:code>/resume/, POST /checks/<uuid:code>/remove/, POST /checks/<uuid:code>/clear_events/, GET /checks/<uuid:code>/transfer/, POST /checks/<uuid:code>/transfer/, POST /checks/<uuid:code>/copy/, GET /cloaked/<sha1:unique_key>/ |
| Event Log | schermata |  | Web application | Browser | The pings, alerts and status changes of one check, filtered and refreshed live. | templates/front/log.html, templates/front/log_rows.html, static/js/log.js, hc/front/views.py::log, hc/front/views.py::log_events | `[{"at": "templates/front/log.html:4", "has": "Event Log"}]` |  |  |  |  |  | GET /checks/<uuid:code>/log/, GET /checks/<uuid:code>/log_events/ |
| Ping details | schermata |  | Web application | Browser | The dialog with one ping and its body, and the download of the body. | templates/front/ping_details.html, templates/front/ping_details_not_found.html, static/js/ping_details.js, hc/front/views.py::ping_details, hc/front/views.py::ping_body | `[{"at": "hc/front/views.py:810", "has": "front/ping_details.html"}]` |  |  |  |  |  | GET /checks/<uuid:code>/last_ping/, GET /checks/<uuid:code>/pings/<int:n>/, GET /checks/<uuid:code>/pings/<int:n>/body/ |
| Status Badges | schermata |  | Web application | Browser | Where the address of a status badge is chosen and previewed. | templates/front/badges.html, templates/front/badges_preview.html, static/js/badges.js, hc/front/views.py::badges | `[{"at": "templates/front/badges.html:4", "has": "Status Badges"}]` |  |  |  |  |  | GET /projects/<uuid:code>/badges/, POST /projects/<uuid:code>/badges/ |
| Integrations list | schermata |  | Web application | Browser | The integrations of one project, with their last delivery, and the list of those that can be added. | templates/front/channels.html, templates/front/channel_checks.html, static/js/channels.js, hc/front/views.py::channels, hc/front/views.py::channel_checks, hc/front/views.py::update_channel_name, hc/front/views.py::send_test_notification, hc/front/views.py::remove_channel, hc/front/views.py::edit_channel | `[{"at": "templates/front/channels.html:4", "has": "Integrations"}]` |  |  |  |  |  | GET /projects/<uuid:code>/integrations/, POST /projects/<uuid:code>/integrations/, GET /integrations/<uuid:code>/checks/, POST /integrations/<uuid:code>/name/, GET /integrations/<uuid:code>/edit/, POST /integrations/<uuid:code>/edit/, POST /integrations/<uuid:code>/test/, POST /integrations/<uuid:code>/remove/ |
| Project Settings | schermata |  | Web application | Browser | Name, API keys, team, ownership and removal of one project. | templates/accounts/project.html, static/js/project.js, hc/accounts/views.py::project, hc/accounts/views.py::remove_project | `[{"at": "templates/accounts/project.html:4", "has": "Project Settings"}]` |  |  |  |  |  | GET /projects/<uuid:code>/settings/, POST /projects/<uuid:code>/settings/, POST /projects/<uuid:code>/remove/ |
| Account Settings | schermata |  | Web application | Browser | The person's account: e-mail, password, second factors, projects, time zone and theme. | templates/accounts/profile.html, templates/accounts/appearance.html, static/js/profile.js, static/js/appearance.js, hc/accounts/views.py::profile, hc/accounts/views.py::appearance | `[{"at": "templates/accounts/profile.html:4", "has": "Account Settings"}]` |  |  |  |  |  | GET /accounts/profile/, POST /accounts/profile/, GET /accounts/profile/appearance/, POST /accounts/profile/appearance/ |
| Email Reports | schermata |  | Web application | Browser | The choice of the periodic reports and of the reminders, and the page that turns them off from an e-mail. | templates/accounts/notifications.html, templates/accounts/unsubscribed.html, templates/accounts/unsubscribe_submit.html, hc/accounts/views.py::notifications, hc/accounts/views.py::unsubscribe_reports | `[{"at": "templates/accounts/notifications.html:33", "has": "Email Reports"}]` |  |  |  |  |  | GET /accounts/profile/notifications/, POST /accounts/profile/notifications/, GET /accounts/unsubscribe_reports/<str:signed_username>/, POST /accounts/unsubscribe_reports/<str:signed_username>/ |
| Account security | schermata |  | Web application | Browser | The pages behind a confirmation code: password, e-mail address, security keys, authenticator app and closing of the account. | templates/accounts/set_password.html, templates/accounts/change_email.html, templates/accounts/change_email_instructions.html, templates/accounts/add_totp.html, templates/accounts/remove_totp.html, templates/accounts/add_credential.html, templates/accounts/remove_credential.html, templates/accounts/close_account.html, static/js/add_credential.js, static/js/set-password.js, static/js/close_account.js, hc/accounts/views.py::set_password, hc/accounts/views.py::change_email, hc/accounts/views.py::change_email_verify, hc/accounts/views.py::add_webauthn, hc/accounts/views.py::add_totp, hc/accounts/views.py::remove_totp, hc/accounts/views.py::remove_credential, hc/accounts/views.py::close | `[{"at": "templates/accounts/set_password.html:8", "has": "Set a Password"}, {"at": "templates/accounts/add_totp.html:8", "has": "Set Up Authenticator App"}]` |  |  |  |  |  | GET /accounts/set_password/, POST /accounts/set_password/, GET /accounts/change_email/, POST /accounts/change_email/, GET /accounts/change_email/<str:signed_payload>/, GET /accounts/two_factor/webauthn/, POST /accounts/two_factor/webauthn/, GET /accounts/two_factor/totp/, POST /accounts/two_factor/totp/, GET /accounts/two_factor/totp/remove/, POST /accounts/two_factor/totp/remove/, GET /accounts/two_factor/<uuid:code>/remove/, POST /accounts/two_factor/<uuid:code>/remove/, GET /accounts/close/, POST /accounts/close/ |
| Status dashboard | schermata |  | Web application | Browser | The read-only wall display of the checks, for the projects whose read-only keys are in the address. | templates/front/dashboard.html, hc/front/views.py::dashboard | `[{"at": "templates/front/dashboard.html:206", "has": "/api/v3/checks/"}]` |  |  |  |  |  | GET /tv/ |
| Documentation | schermata |  | Web application | Browser | The documentation, its search and the cron expression cheatsheet. | templates/docs, templates/front/docs_single.html, templates/front/docs_search.html, templates/front/docs_cron.html, static/js/search.js, static/js/docs_cron.js, hc/front/views.py::serve_doc, hc/front/views.py::docs_search, hc/front/views.py::docs_cron | `[{"at": "hc/front/views.py:497", "has": "front/docs_single.html"}]` |  |  |  |  |  | GET /docs/, GET /docs/<slug:doc>/, GET /docs/cron/, GET /docs/search/ |
| Pricing and billing placeholders | schermata |  | Web application | Browser | Three addresses that answer 'not implemented': the open source edition has no payments. | hc/payments | `[{"at": "hc/payments/views.py:11", "has": "not implemented"}]` |  |  |  |  |  | GET /pricing/, GET /projects/<uuid:code>/pricing/, GET /accounts/profile/billing/ |
| Authentication | autenticazione |  | Healthchecks |  | How a person is recognised: password, one-time link token, trusted header and second factor, and the profile attached to each request. | hc/accounts/backends.py, hc/accounts/middleware.py, hc/accounts/decorators.py, hc/lib/webauthn.py, hc/lib/signing.py | `[{"at": "hc/settings.py:156", "has": "AUTHENTICATION_BACKENDS"}]` |  |  |  |  |  |  |
| Ping API | servizio o API |  | Healthchecks |  | The addresses the monitored jobs call, by unique id or by project ping key and slug. | hc/api/views.py::ping, hc/api/views.py::ping_by_slug | `[{"at": "hc/api/urls.py:75", "has": "views.ping"}]` |  |  |  |  |  | ANY /ping/<uuid:code>, ANY /ping/<uuid:code>/fail, ANY /ping/<uuid:code>/start, ANY /ping/<uuid:code>/log, ANY /ping/<uuid:code>/<int:exitstatus>, ANY /ping/<slug:ping_key>/<slug:slug>, ANY /ping/<slug:ping_key>/<slug:slug>/fail, ANY /ping/<slug:ping_key>/<slug:slug>/start, ANY /ping/<slug:ping_key>/<slug:slug>/log, ANY /ping/<slug:ping_key>/<slug:slug>/<int:exitstatus> |
| Management API | servizio o API |  | Healthchecks |  | The JSON API (v1, v2 and v3) to read and manage the checks of a project with its API keys. | hc/api/views.py, hc/api/urls.py, hc/api/decorators.py, hc/api/forms.py | `[{"at": "hc/api/urls.py:81", "has": "api/v3/"}]` |  |  |  |  |  |  |
| Check endpoints | servizio o API |  | Management API |  | List, read, create, update, delete, pause and resume checks. | hc/api/views.py::checks, hc/api/views.py::single, hc/api/views.py::get_check_by_unique_key, hc/api/views.py::pause, hc/api/views.py::resume | `[{"at": "hc/api/views.py:481", "has": "def checks"}]` |  |  |  |  |  | GET /api/v3/checks/, POST /api/v3/checks/, GET /api/v3/checks/<uuid:code>, POST /api/v3/checks/<uuid:code>, DELETE /api/v3/checks/<uuid:code>, GET /api/v3/checks/<sha1:unique_key>, POST /api/v3/checks/<uuid:code>/pause, POST /api/v3/checks/<uuid:code>/resume |
| Event history endpoints | servizio o API |  | Management API |  | The pings, the ping bodies and the status changes of a check. | hc/api/views.py::pings, hc/api/views.py::ping_body, hc/api/views.py::flips_by_uuid, hc/api/views.py::flips_by_unique_key | `[{"at": "hc/api/views.py:613", "has": "def pings"}]` |  |  |  |  |  | GET /api/v3/checks/<uuid:code>/pings/, GET /api/v3/checks/<uuid:code>/pings/<int:n>/body, GET /api/v3/checks/<uuid:code>/flips/, GET /api/v3/checks/<sha1:unique_key>/flips/ |
| Project listing endpoints | servizio o API |  | Management API |  | The integrations and the badge addresses of a project. | hc/api/views.py::channels, hc/api/views.py::badges | `[{"at": "hc/api/views.py:491", "has": "def channels"}]` |  |  |  |  |  | GET /api/v3/channels/, GET /api/v3/badges/ |
| Delivery callbacks | servizio o API |  | Management API |  | Where outside services report that a notification failed or an e-mail bounced. | hc/api/views.py::notification_status, hc/api/views.py::bounces | `[{"at": "hc/api/views.py:833", "has": "def notification_status"}, {"at": "hc/api/views.py:899", "has": "def bounces"}]` |  |  |  |  |  | POST /api/v3/notifications/<uuid:code>/status, ANY /api/v3/bounces/ |
| Instance status endpoints | servizio o API |  | Management API |  | Whether the instance and its database answer, and its queue counters. | hc/api/views.py::metrics, hc/api/views.py::status, hc/api/middleware.py | `[{"at": "hc/api/middleware.py:12", "has": "/health"}, {"at": "hc/api/views.py:872", "has": "def metrics"}]` |  |  |  |  |  | ANY /api/v3/metrics/, ANY /api/v3/status/, ANY /health |
| Badge images | servizio o API |  | Healthchecks |  | The public status badges, as SVG, JSON or Shields.io data. | hc/api/views.py::badge, hc/api/views.py::check_badge, hc/lib/badges.py, templates/badge.svg | `[{"at": "hc/api/urls.py:83", "has": "badge/<slug:badge_key>"}]` |  |  |  |  |  | GET /badge/<slug:badge_key>/<slug:signature>/<quoted:tag>.<slug:fmt>, GET /badge/<slug:badge_key>/<slug:signature>.<slug:fmt>, GET /b/<int:states>/<uuid:badge_key>.<slug:fmt> |
| SMTP listener | servizio o API |  | Healthchecks |  | The long-lived process that receives ping e-mails. | hc/api/management/commands/smtpd.py | `[{"at": "hc/api/management/commands/smtpd.py:128", "has": "Listen for ping emails"}]` |  |  |  |  |  |  |
| Alert sender | coda |  | Healthchecks |  | The long-lived process that marks overdue checks as down and works through the queue of unprocessed status changes, sending their notifications. | hc/api/management/commands/sendalerts.py | `[{"at": "hc/api/management/commands/sendalerts.py:105", "has": "processed=None"}]` |  |  |  |  |  |  |
| Report sender | lavoro a orario |  | Healthchecks |  | The process that looks for due reports and reminders, in a loop, and sends them. | hc/api/management/commands/sendreports.py | `[{"at": "hc/api/management/commands/sendreports.py:19", "has": "Send due monthly reports and nags"}]` |  |  |  |  |  |  |
| Maintenance commands | funzionalità |  | Healthchecks |  | The one-shot management commands an administrator runs or schedules. | hc/accounts/management/commands, hc/api/management/commands/pruneobjects.py, hc/api/management/commands/prunepingsslow.py, hc/api/management/commands/prunetokenbucket.py, hc/logs/management/commands | `[{"at": "README.md:267", "has": "pruneusers"}]` |  |  |  |  |  |  |
| Superuser creation | funzionalità |  | Maintenance commands |  | The createsuperuser command. | hc/accounts/management/commands/createsuperuser.py | `[{"at": "hc/accounts/management/commands/createsuperuser.py:17", "has": "Create a super-user account"}]` |  |  |  |  |  |  |
| Account pruning | funzionalità |  | Maintenance commands |  | Removes accounts never used and accounts whose deletion notice expired. | hc/accounts/management/commands/pruneusers.py | `[{"at": "hc/accounts/management/commands/pruneusers.py:15", "has": "Prune old, inactive user accounts"}]` |  |  |  |  |  |  |
| Inactivity notices | funzionalità |  | Maintenance commands |  | Warns inactive accounts that they will be deleted. | hc/accounts/management/commands/sendinactivitynotices.py | `[{"at": "hc/accounts/management/commands/sendinactivitynotices.py:29", "has": "Send deletion notices"}]` |  |  |  |  |  |  |
| Scheduled deletion notices | funzionalità |  | Maintenance commands |  | Warns accounts marked for deletion, and in the last 14 days also through their integrations. | hc/accounts/management/commands/senddeletionscheduled.py | `[{"at": "hc/accounts/management/commands/senddeletionscheduled.py:19", "has": "Send warnings to accounts marked for deletion"}]` |  |  |  |  |  |  |
| Flapping notices | funzionalità |  | Maintenance commands |  | Warns the teams of checks with over 200 status changes in a day. | hc/accounts/management/commands/sendflappingnotices.py | `[{"at": "hc/accounts/management/commands/sendflappingnotices.py:19", "has": "flapping checks"}]` |  |  |  |  |  |  |
| Log digest | funzionalità |  | Maintenance commands |  | Tells the administrators by e-mail that there are new log records. | hc/logs/management/commands/sendlogs.py | `[{"at": "hc/logs/management/commands/sendlogs.py:28", "has": "mail_admins"}]` |  |  |  |  |  |  |
| Rate limit pruning | funzionalità |  | Maintenance commands |  | Removes token bucket records older than a day. | hc/api/management/commands/prunetokenbucket.py | `[{"at": "hc/api/management/commands/prunetokenbucket.py:17", "has": "TokenBucket.objects.filter"}]` |  |  |  |  |  |  |
| Ping history pruning | funzionalità |  | Maintenance commands |  | Prunes the old pings of every check, one after the other. | hc/api/management/commands/prunepingsslow.py | `[{"at": "hc/api/management/commands/prunepingsslow.py:31", "has": "check.prune(wait=True)"}]` |  |  |  |  |  |  |
| Object storage pruning | funzionalità |  | Maintenance commands |  | Removes from object storage the ping bodies of checks that no longer exist. | hc/api/management/commands/pruneobjects.py | `[{"at": "hc/api/management/commands/pruneobjects.py:41", "has": "remove_objects"}]` |  |  |  |  |  |  |
| Documentation build commands | funzionalità |  | Healthchecks |  | The commands a contributor runs to render the documentation, its snippets and its search index. | hc/front/management/commands | `[{"at": "hc/front/management/commands/render_docs.py:40", "has": "markdown.markdown"}]` |  |  |  |  |  |  |
| Notification integrations | funzionalità |  | Healthchecks |  | The ways a check tells that it went down or up: one Django app per integration, with its set-up screen and its transport. | hc/integrations, hc/api/transports.py | `[{"at": "hc/api/models.py:48", "has": "TRANSPORTS"}]` |  |  |  |  |  |  |
| Notification dispatcher | funzionalità |  | Notification integrations |  | Picks the transport of an integration, records the notification and its outcome, and makes the HTTP call. | hc/api/models.py::Channel.notify, hc/api/transports.py, hc/lib/curl.py | `[{"at": "hc/api/models.py:1152", "has": "def notify"}]` |  |  |  |  |  |  |
| Apprise integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Apprise addresses. | hc/integrations/apprise | `[{"at": "hc/integrations/apprise/transport.py:16", "has": "class Apprise"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_apprise/, POST /projects/<uuid:code>/add_apprise/ |
| Phone Call integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for phone calls. | hc/integrations/call | `[{"at": "hc/integrations/call/transport.py:17", "has": "class Call"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_call/, POST /projects/<uuid:code>/add_call/ |
| Discord integration | funzionalità |  | Notification integrations |  | OAuth set-up and transport for Discord. | hc/integrations/discord | `[{"at": "hc/integrations/discord/transport.py:11", "has": "class Discord"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_discord/, GET /integrations/add_discord/ |
| Email integration | funzionalità |  | Notification integrations |  | Set-up screen, address verification, unsubscription and transport for e-mail alerts. | hc/integrations/email | `[{"at": "hc/integrations/email/transport.py:63", "has": "class Email"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_email/, POST /projects/<uuid:code>/add_email/, GET /integrations/<uuid:code>/verify/<slug:token>/, GET /integrations/<uuid:code>/unsub/<str:signed_token>/, POST /integrations/<uuid:code>/unsub/<str:signed_token>/ |
| GitHub integration | funzionalità |  | Notification integrations |  | GitHub App set-up and transport that opens issues. | hc/integrations/github | `[{"at": "hc/integrations/github/transport.py:13", "has": "class GitHub"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_github/, GET /integrations/add_github/, POST /projects/<uuid:code>/add_github/save/ |
| Google Chat integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Google Chat. | hc/integrations/googlechat | `[{"at": "hc/integrations/googlechat/transport.py:18", "has": "class GoogleChat(HttpTransport)"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_googlechat/, POST /projects/<uuid:code>/add_googlechat/, GET /integrations/googlechat/ |
| Gotify integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Gotify. | hc/integrations/gotify | `[{"at": "hc/integrations/gotify/transport.py:10", "has": "class Gotify"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_gotify/, POST /projects/<uuid:code>/add_gotify/ |
| Group integration | funzionalità |  | Notification integrations |  | A named set of other integrations notified together. | hc/integrations/group | `[{"at": "hc/integrations/group/transport.py:7", "has": "class Group"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_group/, POST /projects/<uuid:code>/add_group/ |
| Matrix integration | funzionalità |  | Notification integrations |  | Set-up screen, room join and transport for Matrix. | hc/integrations/matrix | `[{"at": "hc/integrations/matrix/transport.py:12", "has": "class Matrix"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_matrix/, POST /projects/<uuid:code>/add_matrix/ |
| Mattermost integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Mattermost. | hc/integrations/mattermost | `[{"at": "hc/integrations/mattermost/transport.py:10", "has": "class Mattermost"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_mattermost/, POST /projects/<uuid:code>/add_mattermost/, GET /integrations/mattermost/ |
| Microsoft Teams integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Microsoft Teams workflows. | hc/integrations/msteamsw | `[{"at": "hc/integrations/msteamsw/transport.py:13", "has": "class MsTeamsWorkflow"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_msteams/, POST /projects/<uuid:code>/add_msteams/ |
| ntfy integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for ntfy. | hc/integrations/ntfy | `[{"at": "hc/integrations/ntfy/transport.py:9", "has": "class Ntfy"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_ntfy/, POST /projects/<uuid:code>/add_ntfy/ |
| Opsgenie integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Opsgenie. | hc/integrations/opsgenie | `[{"at": "hc/integrations/opsgenie/transport.py:15", "has": "class Opsgenie"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_opsgenie/, POST /projects/<uuid:code>/add_opsgenie/ |
| PagerTree integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for PagerTree. | hc/integrations/pagertree | `[{"at": "hc/integrations/pagertree/transport.py:9", "has": "class PagerTree"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_pagertree/, POST /projects/<uuid:code>/add_pagertree/ |
| PagerDuty integration | funzionalità |  | Notification integrations |  | Set-up by key or by install redirect, and transport for PagerDuty. | hc/integrations/pd | `[{"at": "hc/integrations/pd/transport.py:11", "has": "class PagerDuty"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_pd/, POST /projects/<uuid:code>/add_pd/, GET /integrations/add_pagerduty/, GET /integrations/pagerduty/ |
| Pushover integration | funzionalità |  | Notification integrations |  | Set-up by subscription redirect and transport for Pushover. | hc/integrations/po | `[{"at": "hc/integrations/po/transport.py:16", "has": "class Pushover"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_pushover/, POST /projects/<uuid:code>/add_pushover/, GET /integrations/add_pushover/ |
| Prometheus integration | funzionalità |  | Notification integrations |  | Instructions and the metrics address a Prometheus server scrapes. | hc/integrations/prometheus | `[{"at": "hc/integrations/prometheus/views.py:38", "has": "def metrics"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_prometheus/, GET /projects/<uuid:code>/checks/metrics/<slug:key>, GET /projects/<uuid:code>/metrics/<slug:key>, GET /projects/<uuid:code>/metrics/ |
| Pushbullet integration | funzionalità |  | Notification integrations |  | OAuth set-up and transport for Pushbullet. | hc/integrations/pushbullet | `[{"at": "hc/integrations/pushbullet/transport.py:9", "has": "class Pushbullet"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_pushbullet/, GET /integrations/add_pushbullet/ |
| Rocket.Chat integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Rocket.Chat. | hc/integrations/rocketchat | `[{"at": "hc/integrations/rocketchat/transport.py:13", "has": "class RocketChat"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_rocketchat/, POST /projects/<uuid:code>/add_rocketchat/, GET /integrations/rocketchat/ |
| Shell Command integration | funzionalità |  | Notification integrations |  | Set-up screen and transport that runs a local command. | hc/integrations/shell | `[{"at": "hc/integrations/shell/transport.py:13", "has": "class Shell"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_shell/, POST /projects/<uuid:code>/add_shell/ |
| Signal integration | funzionalità |  | Notification integrations |  | Set-up screen, number verification, rate limit challenge and transport for Signal. | hc/integrations/signal, hc/api/management/commands/submitchallenge.py, templates/front/signal_captcha.html | `[{"at": "hc/integrations/signal/transport.py:27", "has": "class Signal(Transport)"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_signal/, POST /projects/<uuid:code>/add_signal/, GET /signal_captcha/, POST /signal_captcha/, POST /signal_verify/ |
| Slack integration | funzionalità |  | Notification integrations |  | Set-up by webhook address or by OAuth, and transport for Slack. | hc/integrations/slack | `[{"at": "hc/integrations/slack/transport.py:100", "has": "class Slack"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_slack/, POST /projects/<uuid:code>/add_slack/, GET /projects/<uuid:code>/add_slack_btn/, GET /integrations/add_slack_btn/, GET /integrations/add_slack/ |
| SMS integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for text messages. | hc/integrations/sms | `[{"at": "hc/integrations/sms/transport.py:16", "has": "class Sms"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_sms/, POST /projects/<uuid:code>/add_sms/ |
| Spike integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Spike.sh. | hc/integrations/spike | `[{"at": "hc/integrations/spike/transport.py:9", "has": "class Spike"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_spike/, POST /projects/<uuid:code>/add_spike/ |
| Telegram integration | funzionalità |  | Notification integrations |  | Bot webhook, set-up screen and transport for Telegram. | hc/integrations/telegram, hc/api/management/commands/settelegramwebhook.py | `[{"at": "hc/integrations/telegram/transport.py:19", "has": "class Telegram"}]` |  |  |  |  |  | GET /integrations/telegram/, POST /integrations/telegram/bot/, GET /integrations/add_telegram/, POST /integrations/add_telegram/ |
| Trello integration | funzionalità |  | Notification integrations |  | Token authorization, choice of the list and transport for Trello. | hc/integrations/trello | `[{"at": "hc/integrations/trello/transport.py:9", "has": "class Trello"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_trello/, POST /projects/<uuid:code>/add_trello/, POST /integrations/add_trello/settings/ |
| Splunk On-Call integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for VictorOps, now Splunk On-Call. | hc/integrations/victorops | `[{"at": "hc/integrations/victorops/transport.py:12", "has": "class VictorOps"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_victorops/, POST /projects/<uuid:code>/add_victorops/ |
| Webhook integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for HTTP requests the user defines. | hc/integrations/webhook | `[{"at": "hc/integrations/webhook/transport.py:13", "has": "class Webhook"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_webhook/, POST /projects/<uuid:code>/add_webhook/ |
| WhatsApp integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for WhatsApp messages sent through Twilio. | hc/integrations/whatsapp | `[{"at": "hc/integrations/whatsapp/transport.py:17", "has": "class WhatsApp"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_whatsapp/, POST /projects/<uuid:code>/add_whatsapp/ |
| Zulip integration | funzionalità |  | Notification integrations |  | Set-up screen and transport for Zulip. | hc/integrations/zulip | `[{"at": "hc/integrations/zulip/transport.py:13", "has": "class Zulip"}]` |  |  |  |  |  | GET /projects/<uuid:code>/add_zulip/, POST /projects/<uuid:code>/add_zulip/ |
| Outgoing e-mail | funzionalità |  | Healthchecks |  | Composes the e-mails from their templates and sends them, on a thread and with retries. | hc/lib/emails.py, templates/emails | `[{"at": "hc/lib/emails.py:71", "has": "def send"}]` |  |  |  |  |  |  |
| Object storage client | funzionalità |  | Healthchecks |  | Writes, reads and removes ping bodies in object storage. | hc/lib/s3.py | `[{"at": "hc/lib/s3.py:103", "has": "def put_object"}]` |  |  |  |  |  |  |
| Metrics client | funzionalità |  | Healthchecks |  | Sends counters and timings to StatsD, or does nothing when it is not configured. | hc/lib/statsd.py | `[{"at": "hc/lib/statsd.py:23", "has": "def get_client"}]` |  |  |  |  |  |  |
| Log handler | funzionalità |  | Healthchecks |  | Writes the log records of the program and the unhandled request errors in the database. | hc/logs/__init__.py | `[{"at": "hc/settings.py:192", "has": "hc.logs.Handler"}]` |  |  |  |  |  |  |
| Administration panel | applicazione |  | Healthchecks | Browser | The Django administration site, for superusers. | hc/accounts/admin.py, hc/api/admin.py, hc/logs/admin.py, templates/admin | `[{"at": "hc/urls.py:17", "has": "admin.site.urls"}]` |  |  |  |  |  | GET /admin/ |
| Accounts administration | schermata |  | Administration panel | Browser | Users, profiles, projects and credentials, with the actions on a profile. | hc/accounts/admin.py | `[{"at": "hc/accounts/admin.py:76", "has": "admin.register(Profile)"}]` |  |  |  |  |  |  |
| Monitoring administration | schermata |  | Administration panel | Browser | Checks, pings, integrations, notifications and status changes. | hc/api/admin.py | `[{"at": "hc/api/admin.py:29", "has": "admin.register(Check)"}]` |  |  |  |  |  |  |
| Log records administration | schermata |  | Administration panel | Browser | The log records, read only. | hc/logs/admin.py | `[{"at": "hc/logs/admin.py:13", "has": "admin.register(Record)"}]` |  |  |  |  |  |  |
| Database | database |  | Healthchecks | Postgres, MySQL, SQLite | The relational data of the instance, on the engine DB chooses. | hc/accounts/models.py, hc/api/models.py, hc/logs/models.py, hc/payments/models.py, hc/accounts/migrations, hc/api/migrations, hc/logs/migrations, hc/payments/migrations | `[{"at": "hc/settings.py:208", "has": "DATABASES"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | A person's login: e-mail, password hash, staff and superuser flags (Django's own model). | hc/accounts/views.py::_make_user, store:database/auth_user | `[{"at": "hc/accounts/views.py:78", "has": "User(username=username, email=email)"}]` |  |  |  |  |  |  |
| Profile | entità |  | Database | Database | What belongs to a person beyond the login: report choices, limits, second factor, sign-in token, dates. | hc/accounts/models.py::Profile, store:database/accounts_profile | `[{"at": "hc/accounts/models.py:83", "has": "class Profile"}]` |  |  |  |  |  |  |
| Project | entità |  | Database | Database | A group of checks with an owner, a team and its keys. | hc/accounts/models.py::Project, store:database/accounts_project | `[{"at": "hc/accounts/models.py:449", "has": "class Project"}]` |  |  |  |  |  |  |
| Team membership | entità |  | Database | Database | That a user belongs to a project, with a role and possibly a pending ownership transfer. | hc/accounts/models.py::Member, store:database/accounts_member | `[{"at": "hc/accounts/models.py:607", "has": "class Member"}]` |  |  |  |  |  |  |
| Security key credential | entità |  | Database | Database | The public part of a registered WebAuthn key. | hc/accounts/models.py::Credential, store:database/accounts_credential | `[{"at": "hc/accounts/models.py:633", "has": "class Credential"}]` |  |  |  |  |  |  |
| Check | entità |  | Database | Database | One monitored job: schedule, grace time, filters and current status. | hc/api/models.py::Check, store:database/api_check | `[{"at": "hc/api/models.py:192", "has": "class Check"}]` |  |  |  |  |  |  |
| Ping | entità |  | Database | Database | One signal received from a monitored job. | hc/api/models.py::Ping, store:database/api_ping | `[{"at": "hc/api/models.py:688", "has": "class Ping"}]` |  |  |  |  |  |  |
| Flip | entità |  | Database | Database | One status change of a check; with no processing date it waits in the queue of the alert sender. | hc/api/models.py::Flip, store:database/api_flip | `[{"at": "hc/api/models.py:1361", "has": "class Flip"}]` |  |  |  |  |  |  |
| Integration | entità |  | Database | Database | One configured notification method of a project, with its settings and last outcome. | hc/api/models.py::Channel, store:database/api_channel | `[{"at": "hc/api/models.py:1018", "has": "class Channel"}]` |  |  |  |  |  |  |
| Notification | entità |  | Database | Database | One delivery attempt through an integration and its error. | hc/api/models.py::Notification, store:database/api_notification | `[{"at": "hc/api/models.py:1339", "has": "class Notification"}]` |  |  |  |  |  |  |
| Rate limit bucket | entità |  | Database | Database | How many attempts of an action are left to an address, account or recipient. | hc/api/models.py::TokenBucket, store:database/api_tokenbucket | `[{"at": "hc/api/models.py:1437", "has": "class TokenBucket"}]` |  |  |  |  |  |  |
| Log record | entità |  | Database | Database | One record of the program's own log. | hc/logs/models.py::Record, store:database/logs_record | `[{"at": "hc/logs/models.py:18", "has": "class Record"}]` |  |  |  |  |  |  |
| Subscription | entità |  | Database | Database | The paid plan of a user; nothing in this repository writes it. | hc/payments/models.py::Subscription, store:database/payments_subscription | `[{"at": "hc/payments/models.py:7", "has": "class Subscription"}]` |  |  |  |  |  |  |
| Session | entità |  | Database | Database | The signed-in session of a browser, and the state of pending sign-ins and set-ups. | hc/settings.py, store:database/django_session | `[{"at": "hc/settings.py:98", "has": "django.contrib.sessions"}]` |  |  |  |  |  |  |
| Container image | altro |  | Healthchecks |  | The image that runs the web server, the alert sender, the report sender and the SMTP listener together, and its compose file. | docker | `[{"at": "docker/run.sh:27", "has": "gunicorn hc.wsgi:application"}]` |  |  |  |  |  |  |
| Continuous integration | altro |  | Healthchecks | Github Actions | The workflows that test, type-check, measure coverage and publish the image. | .github/workflows | `[{"at": ".github/workflows/tests.yml:59", "has": "manage.py test"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Healthchecks |  | The tests of the Django apps; those of an integration live in its own folder. | hc/test.py, hc/accounts/tests, hc/api/tests, hc/front/tests, hc/lib/tests, hc/logs/tests | `[{"at": "hc/test.py:24", "has": "class BaseTestCase"}]` |  |  |  |  |  |  |

## 4. Flows

### Account sign-up

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign Up, Rate limit bucket, User, Profile, Project, Check, Integration, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign Up | Sign Up button of the dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | a new account with a project, a check and an e-mail integration |
| evento emesso | SMTP server | the sign-in link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign Up | e-mail address and time zone | attiva | static/js/signup.js:31 | /accounts/signup/ |
| 2 | Sign Up | Rate limit bucket | attempt by address and e-mail | scrive | hc/accounts/forms.py:37 | authorize_auth_ip |
| 3 | Sign Up | User | new login | scrive | hc/accounts/views.py:80 | user.save() |
| 4 | Sign Up | Project | first project | scrive | hc/accounts/views.py:86 | project.save() |
| 5 | Sign Up | Check | first check | scrive | hc/accounts/views.py:91 | check.save() |
| 6 | Sign Up | Integration | e-mail integration to the same address | scrive | hc/accounts/views.py:97 | channel.save() |
| 7 | Sign Up | Profile | profile with the time zone | scrive | hc/accounts/views.py:105 | profile.save() |
| 8 | Sign Up | Outgoing e-mail | one-time sign-in link | chiama | hc/accounts/views.py:239 | send_instant_login_link |
| 9 | Outgoing e-mail | SMTP server | sign-in e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Sign-in link request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log In, Rate limit bucket, User, Profile, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log In | Email Me a Link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the sign-in link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log In | e-mail address | attiva | templates/accounts/login.html:59 | Email Me a Link |
| 2 | Log In | Rate limit bucket | attempt by e-mail and address | scrive | hc/accounts/forms.py:79 | authorize_login_email |
| 3 | User | Log In | account with that e-mail | legge | hc/accounts/forms.py:88 | User.objects.get(email=v) |
| 4 | Log In | Profile | hash of the one-time token | scrive | hc/accounts/models.py:132 | self.save() |
| 5 | Log In | Outgoing e-mail | one-time sign-in link | chiama | hc/accounts/views.py:181 | send_instant_login_link |
| 6 | Outgoing e-mail | SMTP server | sign-in e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Sign-in with an e-mailed link

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log In, Authentication, Profile, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Log In | GET or POST /accounts/check_token/<username>/<token>/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | the person is signed in, or goes on to the second factor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log In | link with the token | attiva | hc/accounts/urls.py:21 | accounts/check_token/ |
| 2 | Log In | Authentication | user name and token | chiama | hc/accounts/views.py:269 | authenticate(username=username, token=token) |
| 3 | Profile | Authentication | hash of the token | legge | hc/accounts/backends.py:38 | profile.check_token(token) |
| 4 | Log In | Profile | token cleared | scrive | hc/accounts/views.py:280 | user.profile.save() |
| 5 | Log In | Session | signed-in user, or a pending second factor | scrive | hc/accounts/views.py:144 | auth_login(request, user) |

### Sign-in with a password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log In, Rate limit bucket, Authentication, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log In | Log In button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | the person is signed in, or goes on to the second factor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log In | e-mail and password | attiva | templates/accounts/login.html:73 | login-form |
| 2 | Log In | Rate limit bucket | password attempt | scrive | hc/accounts/forms.py:104 | authorize_login_password |
| 3 | Log In | Authentication | e-mail and password | chiama | hc/accounts/forms.py:107 | authenticate( |
| 4 | User | Authentication | password hash | legge | hc/accounts/backends.py:55 | User.objects.get(email=username) |
| 5 | Log In | Session | signed-in user, or a pending second factor | scrive | hc/accounts/views.py:170 | _check_2fa(request, form.user) |

### Second factor verification with a security key

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, hardware |
| nodes | Visitor, Security key, Two-factor Authentication, Authentication, Security key credential, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Security key | the key answers the challenge |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Security key credential | Two-factor Authentication | registered keys of the user | legge | hc/accounts/views.py:849 | user.credentials.values_list |
| 2 | Visitor | Security key | touch on the key | attiva | templates/accounts/login_webauthn.html:31 | Waiting for security key |
| 3 | Security key | Two-factor Authentication | signed challenge | trasferisce | hc/accounts/views.py:855 | WebAuthnForm(request.POST) |
| 4 | Two-factor Authentication | Authentication | signed challenge | chiama | hc/accounts/views.py:859 | helper.verify |
| 5 | Two-factor Authentication | Session | signed-in user | scrive | hc/accounts/views.py:864 | auth_login(request, user |

### Second factor verification with an authenticator code

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Two-factor Authentication, Profile, Rate limit bucket, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Two-factor Authentication | the code form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Two-factor Authentication | six-digit code | attiva | templates/accounts/login_totp.html:7 | method="post" |
| 2 | Profile | Two-factor Authentication | secret of the authenticator app | legge | hc/accounts/views.py:903 | user.profile.totp |
| 3 | Two-factor Authentication | Rate limit bucket | attempt, and the code used | scrive | hc/accounts/views.py:907 | authorize_totp_attempt |
| 4 | Two-factor Authentication | Session | signed-in user | scrive | hc/accounts/views.py:918 | auth_login(request, user |

### Sign-in through a trusted header

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Identity-aware reverse proxy, Authentication, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication | any request that carries the header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Identity-aware reverse proxy | Authentication | e-mail address in a request header | trasferisce | hc/accounts/middleware.py:49 | request.META.get(settings.REMOTE_USER_HEADER) |
| 2 | User | Authentication | account with that e-mail | legge | hc/accounts/backends.py:88 | User.objects.get(email=remote_user_email) |
| 3 | Authentication | User | new account when there is none | scrive | hc/accounts/backends.py:90 | _make_user(remote_user_email) |
| 4 | Authentication | Session | signed-in user | scrive | hc/accounts/middleware.py:80 | auth.login(request, user) |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Log In, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log In | Log Out |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | the session is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Log In | request to leave | attiva | templates/base.html:179 | Log Out |
| 2 | Log In | Session | session cleared | scrive | hc/accounts/views.py:206 | auth_logout(request) |

### Confirmation of a sensitive account change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Enter a Confirmation Code, Rate limit bucket, Session, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Enter a Confirmation Code | any account page behind the confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | sensitive pages open for half an hour |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Enter a Confirmation Code | Rate limit bucket | attempt | scrive | hc/accounts/decorators.py:35 | authorize_sudo_code |
| 2 | Enter a Confirmation Code | Session | signed code | scrive | hc/accounts/decorators.py:48 | sudo_code |
| 3 | Enter a Confirmation Code | Outgoing e-mail | confirmation code | chiama | hc/accounts/decorators.py:49 | emails.sudo_code |
| 4 | Outgoing e-mail | SMTP server | e-mail with the code | trasferisce | hc/lib/emails.py:25 | self.message.send() |
| 5 | Team member | Enter a Confirmation Code | code received by e-mail | attiva | templates/accounts/sudo.html:14 | method="POST" |
| 6 | Enter a Confirmation Code | Session | confirmed state for half an hour | scrive | hc/accounts/decorators.py:43 | sign("active") |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Account security, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | Set a Password form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account security | new password | attiva | templates/accounts/set_password.html:36 | type="submit" |
| 2 | Account security | User | password hash | scrive | hc/accounts/views.py:586 | request.user.save() |

### E-mail address change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Account security, Log In, User, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | Change Account's Email Address form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the account has the new address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account security | new e-mail address | attiva | templates/accounts/change_email.html:60 | type="submit" |
| 2 | Account security | Outgoing e-mail | signed link with the new address | chiama | hc/accounts/views.py:617 | send_change_email_link |
| 3 | Outgoing e-mail | SMTP server | e-mail to the new address | trasferisce | hc/lib/emails.py:25 | self.message.send() |
| 4 | Team member | Account security | link from the e-mail | attiva | hc/accounts/urls.py:39 | signed_payload |
| 5 | Account security | Log In | user name, token and new address | chiama | hc/accounts/views.py:637 | check_token(request |
| 6 | Log In | User | new e-mail address | scrive | hc/accounts/views.py:277 | user.save() |

### Security key registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, hardware |
| nodes | Team member, Security key, Account security, Authentication, Security key credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | Save Security Key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Security key credential | the key is a second factor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account security | name of the key | attiva | templates/accounts/add_credential.html:34 | Confirm Name and Continue |
| 2 | Security key | Account security | attestation of the key | trasferisce | hc/accounts/views.py:730 | AddWebAuthnForm(request.POST) |
| 3 | Account security | Authentication | attestation of the key | chiama | hc/accounts/views.py:736 | helper.verify |
| 4 | Account security | Security key credential | public part of the key | scrive | hc/accounts/views.py:744 | c.save() |

### Security key removal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Account security, Security key credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | removal form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Security key credential | the key is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account security | confirmation | attiva | templates/accounts/remove_credential.html:10 | Remove Security Key |
| 2 | Account security | Security key credential | key deleted | scrive | hc/accounts/views.py:816 | credential.delete() |

### Authenticator app set-up

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Account security, Session, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | Set Up Authenticator App form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Profile | the app is a second factor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account security | Session | new secret, shown as a QR code | scrive | hc/accounts/views.py:762 | pyotp.random_base32() |
| 2 | Team member | Account security | code of the app | attiva | templates/accounts/add_totp.html:7 | method="post" |
| 3 | Account security | Profile | secret of the app | scrive | hc/accounts/views.py:771 | request.profile.save() |

### Authenticator app removal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Account security, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | Disable form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Profile | the app is no longer asked for |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account security | confirmation | attiva | templates/accounts/remove_totp.html:10 | Disable Authenticator App |
| 2 | Account security | Profile | secret cleared | scrive | hc/accounts/views.py:795 | request.profile.save() |

### Account closing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Account security, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | Close Account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the account, its projects and checks are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account security | own e-mail as a confirmation | attiva | templates/accounts/close_account.html:45 | Close Account |
| 2 | Account security | User | account deleted with everything it owns | scrive | hc/accounts/views.py:695 | user.delete() |
| 3 | Account security | Session | session cleared | scrive | hc/accounts/views.py:697 | request.session.flush() |

### Account preferences change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Account Settings, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account Settings | time zone or theme form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Profile | the preference is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account Settings | time zone | attiva | templates/accounts/profile.html:308 | Save Changes |
| 2 | Account Settings | Profile | time zone | scrive | hc/accounts/views.py:337 | profile.save() |
| 3 | Team member | Account Settings | theme | attiva | templates/accounts/appearance.html:31 | <form method="post"> |
| 4 | Account Settings | Profile | theme | scrive | hc/accounts/views.py:940 | profile.save() |

### Departure from a project

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Team member, Account Settings, Team membership |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account Settings | Leave Project |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Team membership | the person is out of the team |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Account Settings | project to leave | attiva | templates/accounts/profile.html:354 | leave_project |
| 2 | Account Settings | Team membership | membership deleted | scrive | hc/accounts/views.py:328 | Member.objects.filter(project=project, user=request.user).delete() |

### Project creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, All Projects, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | All Projects | New Project dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Project | the project exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | All Projects | project name | attiva | templates/accounts/add_project_modal.html:3 | hc-add-project |
| 2 | All Projects | Project | new project | scrive | hc/accounts/views.py:356 | project.save() |

### Project overview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, All Projects, Project, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | All Projects | GET / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | All Projects | the projects with their overall status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | All Projects | opening of the page and its refresh | attiva | static/js/projects.js:11 | ?refresh=1 |
| 2 | Project | All Projects | projects the person can see | legge | hc/front/views.py:397 | request.profile.projects() |
| 3 | Check | All Projects | status of their checks | legge | hc/front/views.py:393 | _get_project_summary |

### Project rename

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Project Settings, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Change Project Name |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Project | the project has the new name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | new name | attiva | templates/accounts/project.html:500 | set_project_name |
| 2 | Project Settings | Project | new name | scrive | hc/accounts/views.py:467 | project.save() |

### API and ping key creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Project Settings, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Create |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Project Settings | the new key, shown once |
| cambio di stato | Project | the key is valid |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | kind of key | attiva | templates/accounts/project.html:318 | create_key |
| 2 | Project Settings | Project | hash of the API key, or the ping key | scrive | hc/accounts/views.py:395 | project.save() |

### API and ping key revocation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Project Settings, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Revoke |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Project | the key no longer works |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | kind of key | attiva | templates/accounts/project.html:327 | revoke_key |
| 2 | Project Settings | Project | key cleared | scrive | hc/accounts/views.py:409 | project.save() |

### Team member invitation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Project Settings, Rate limit bucket, User, Team membership, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Invite a Team Member |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Team membership | the person is in the team |
| evento emesso | SMTP server | the invitation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | e-mail and role of the invited person | attiva | templates/accounts/project.html:463 | invite_team_member |
| 2 | Project Settings | Rate limit bucket | invitation attempt | scrive | hc/accounts/views.py:424 | authorize_invite |
| 3 | Project Settings | User | account for a new address | scrive | hc/accounts/views.py:430 | _make_user(email, with_project=False) |
| 4 | Project Settings | Team membership | membership with a role | scrive | hc/accounts/models.py:486 | Member.objects.create |
| 5 | Project Settings | Outgoing e-mail | sign-in link to the project | chiama | hc/accounts/models.py:491 | send_instant_login_link |
| 6 | Outgoing e-mail | SMTP server | invitation e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Team member removal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Team member, Project Settings, Team membership |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Remove Team Member |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Team membership | the person is out of the team |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | e-mail of the member | attiva | templates/accounts/project.html:378 | remove_team_member |
| 2 | Project Settings | Team membership | membership deleted | scrive | hc/accounts/views.py:456 | user=farewell_user).delete() |

### Project ownership transfer request

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Project Settings, Team membership, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Transfer Project |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Team membership | the transfer waits for an answer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | proposed new owner | attiva | templates/accounts/project.html:544 | transfer_project |
| 2 | Project Settings | Team membership | date of the request | scrive | hc/accounts/views.py:490 | membership.save() |
| 3 | Project Settings | Outgoing e-mail | link to the request | chiama | hc/accounts/views.py:494 | send_transfer_request |
| 4 | Outgoing e-mail | SMTP server | e-mail to the proposed owner | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Project ownership transfer acceptance

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Project Settings, Team membership, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Accept |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Project | the project has a new owner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | acceptance | attiva | templates/accounts/project.html:47 | accept_transfer |
| 2 | Project Settings | Team membership | previous owner as a regular member | scrive | hc/accounts/views.py:522 | tr.save() |
| 3 | Project Settings | Project | new owner | scrive | hc/accounts/views.py:526 | project.save() |

### Project ownership transfer withdrawal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Project Settings, Team membership |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Cancel Transfer or Reject |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Team membership | no transfer is pending |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | cancellation by the owner | attiva | templates/accounts/project.html:268 | cancel_transfer |
| 2 | Project Settings | Team membership | request cleared | scrive | hc/accounts/views.py:503 | transfer_request_date=None |
| 3 | Team member | Project Settings | refusal by the proposed owner | attiva | templates/accounts/project.html:43 | reject_transfer |
| 4 | Project Settings | Team membership | request cleared | scrive | hc/accounts/views.py:538 | tr.save() |

### Project removal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Project Settings, Check, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project Settings | Remove Project |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Project | the project is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Project Settings | confirmation | attiva | templates/accounts/project.html:512 | hc-remove-project |
| 2 | Project Settings | Check | checks deleted one by one | scrive | hc/accounts/views.py:713 | check.rename_and_delete() |
| 3 | Project Settings | Project | project deleted | scrive | hc/accounts/views.py:714 | project.delete() |

### Check creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Checks, Check, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Checks | Add Check dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check waits for its first ping |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Checks | name, slug, tags and schedule | attiva | templates/front/add_check_modal.html:3 | hc-add-check |
| 2 | Checks | Check | new check | scrive | hc/front/views.py:549 | check.save() |
| 3 | Checks | Integration | all the integrations of the project assigned to it | scrive | hc/front/views.py:551 | check.assign_all_channels() |

### Live status of the checks of a project

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Checks, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Checks | GET /projects/<code>/checks/, then GET /projects/<code>/checks/status/ on a timer of the page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Checks | the status of every check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Checks | opening of the page | attiva | templates/base.html:122 | hc-checks |
| 2 | Check | Checks | checks of the project | legge | hc/front/views.py:239 | Check.objects.filter(project=project) |
| 3 | Check | Checks | status at each refresh | legge | hc/front/views.py:322 | Check.objects.filter(project=project) |

### Check name and tags edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Checks, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Checks | Save of the name dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check has the new details |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Checks | name, slug, tags and description | attiva | templates/front/update_name_modal.html:103 | Save |
| 2 | Checks | Check | name, slug, tags and description | scrive | hc/front/views.py:571 | check.save(update_fields=("name" |

### Check schedule change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Checks, Check, Flip, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Checks | Save of the schedule dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check has the new schedule |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Checks | period, cron or OnCalendar expression | attiva | static/js/update-timeout-modal.js:19 | /timeout/ |
| 2 | Checks | Flip | status change already processed, when the new schedule makes the check late | scrive | hc/front/views.py:654 | create_flip("down", mark_as_processed=True) |
| 3 | Checks | Check | schedule and next alert date | scrive | hc/front/views.py:667 | check.save(update_fields=fields) |
| 4 | Checks | Profile | date of the next reminder | scrive | hc/front/views.py:664 | update_next_nag_dates() |

### Schedule expression preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Checks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Checks | text typed in the schedule field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Checks | the next dates of the schedule, or that it is not valid |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Checks | cron expression | attiva | static/js/update-timeout-modal.js:216 | /checks/cron_preview/ |
| 2 | Team member | Checks | OnCalendar expression | attiva | static/js/update-timeout-modal.js:248 | /checks/oncalendar_preview/ |
| 3 | Team member | Checks | expression of a new check | attiva | static/js/add-check-modal.js:86 | /checks/validate_schedule/ |

### Ping filtering rules change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | Filtering Rules dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check classifies pings by the new rules |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | keywords, allowed methods, manual resume | attiva | templates/front/filtering_rules_modal.html:6 | hc-filtering-rules |
| 2 | Check details | Check | filtering rules | scrive | hc/front/views.py:601 | check.save(update_fields=update_fields) |

### Integration switch on a check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Checks, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | ON/OFF of a notification method |
| controllo dell'interfaccia | Checks | icon of an integration in the list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration is or is not notified for the check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | on or off | attiva | templates/front/details.html:252 | hc-switch-channel |
| 2 | Check details | Checks | state of the integration | chiama | static/js/details.js:76 | this.dataset.url |
| 3 | Checks | Integration | link with the check added or removed | scrive | hc/front/views.py:355 | channel.checks.add(check) |

### Check details view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Check, Integration, Ping, Notification, Flip |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Check details | GET /checks/<code>/details/, then GET /checks/<code>/status/ on a timer of the page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Check details | status, schedule and events of the check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | opening of the page | attiva | templates/front/checks_table.html:127 | hc-details |
| 2 | Check | Check details | the check and the downtimes of three months | legge | hc/front/views.py:1013 | _get_check_for_user |
| 3 | Integration | Check details | integrations of the project | legge | hc/front/views.py:1019 | channel_set.order_by |
| 4 | Ping | Check details | latest pings at each refresh | legge | hc/front/views.py:1139 | _get_events(check, 30 |
| 5 | Notification | Check details | latest alerts | legge | hc/front/views.py:952 | notification_set |
| 6 | Flip | Check details | latest status changes | legge | hc/front/views.py:959 | flip_set |

### Event log view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Event Log, Ping, Notification, Flip |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Event Log | GET /checks/<code>/log/ and GET /checks/<code>/log_events/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Event Log | the events of the check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Event Log | period and kinds of events | attiva | templates/front/log.html:48 | id="filters" |
| 2 | Ping | Event Log | pings | legge | hc/front/views.py:932 | visible_pings |
| 3 | Notification | Event Log | alerts sent | legge | hc/front/views.py:952 | notification_set |
| 4 | Flip | Event Log | status changes | legge | hc/front/views.py:959 | flip_set |

### Ping body view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Ping details, Ping, Object storage client, AWS S3 compatible object storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Ping details | click on an event, or Download Original |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Ping details | the ping and its body |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Ping details | ping to open | attiva | static/js/ping_details.js:6 | $.get(url |
| 2 | Ping | Ping details | ping and the body kept in the database | legge | hc/front/views.py:755 | Ping.objects.filter(owner=check) |
| 3 | Ping details | Object storage client | check and ping number | chiama | hc/api/models.py:761 | get_object( |
| 4 | AWS S3 compatible object storage | Object storage client | body of the ping | legge | hc/lib/s3.py:87 | get_object(settings.S3_BUCKET |

### Check pause from the site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Flip, Check, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | Pause |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check is paused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | request to pause | attiva | templates/front/details.html:142 | hc-pause |
| 2 | Check details | Flip | status change already processed | scrive | hc/front/views.py:842 | create_flip("paused" |
| 3 | Check details | Check | paused status | scrive | hc/front/views.py:847 | check.save(update_fields |
| 4 | Check details | Profile | date of the next reminder | scrive | hc/front/views.py:851 | update_next_nag_dates() |

### Check resume from the site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Flip, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | Resume |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check waits for a ping again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | request to resume | attiva | templates/front/details.html:340 | hc-resume |
| 2 | Check details | Flip | status change already processed | scrive | hc/front/views.py:867 | create_flip("new" |
| 3 | Check details | Check | new status | scrive | hc/front/views.py:873 | check.save(update_fields |

### Check copy

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Check, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | Create a Copy |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | a copy of the check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | confirmation | attiva | templates/front/copy_modal.html:3 | hc-copy |
| 2 | Check details | Check | new check with the same settings | scrive | hc/front/views.py:1122 | copied.save() |
| 3 | Check details | Integration | same integrations | scrive | hc/front/views.py:1124 | copied.channel_set.add |

### Check transfer to another project

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Check, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | Transfer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check belongs to the other project |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | target project | attiva | templates/front/transfer_modal.html:5 | hc-transfer |
| 2 | Check details | Check | new project | scrive | hc/front/views.py:1076 | check.save(update_fields=("project",)) |
| 3 | Check details | Integration | integrations of the target project | scrive | hc/front/views.py:1077 | assign_all_channels() |

### Check events clearing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Check, Ping, Notification, Flip |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | Clear Events |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check has no history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | confirmation | attiva | templates/front/clear_events_modal.html:3 | hc-clear-events |
| 2 | Check details | Check | initial status | scrive | hc/front/views.py:899 | check.save( |
| 3 | Check details | Ping | pings deleted | scrive | hc/front/views.py:910 | ping_set.all().delete() |
| 4 | Check details | Notification | notifications deleted | scrive | hc/front/views.py:911 | notification_set.all().delete() |
| 5 | Check details | Flip | status changes deleted | scrive | hc/front/views.py:912 | flip_set.all().delete() |

### Check removal from the site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | Remove |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | confirmation | attiva | templates/front/remove_check_modal.html:3 | hc-remove-check |
| 2 | Check details | Check | check renamed, then deleted | scrive | hc/front/views.py:884 | rename_and_delete() |

### Manual ping of a check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Check details, Ping API, Check, Ping |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Check details | Ping Now! |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check is up |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Check details | click | attiva | templates/front/details.html:162 | ping-now |
| 2 | Check details | Ping API | success signal | chiama | static/js/details.js:59 | $.post(this.dataset.url |
| 3 | Ping API | Check | new status and dates | scrive | hc/api/models.py:545 | self.save() |
| 4 | Ping API | Ping | ping | scrive | hc/api/models.py:564 | ping.save() |

### Wall dashboard refresh

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Status dashboard, Check endpoints, Project, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Status dashboard | GET /tv/, then a five-second timer of the page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Status dashboard | the status of the checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Status dashboard | read-only keys in the address | attiva | templates/front/dashboard.html:284 | readonlyKey |
| 2 | Status dashboard | Check endpoints | read-only key, every five seconds | chiama | templates/front/dashboard.html:206 | /api/v3/checks/ |
| 3 | Project | Check endpoints | project of the key | legge | hc/api/decorators.py:82 | for_api_key |
| 4 | Check | Check endpoints | checks of the project | legge | hc/api/views.py:432 | Check.objects.filter(project=request.project) |

### Ping over HTTP

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Monitored job, Ping API, Check, Flip, Ping, Object storage client, AWS S3 compatible object storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Ping API | any method on /ping/<uuid> and its /fail, /start, /log and /<exit status> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check is up, down or started |
| evento emesso | Flip | a status change for the alert sender |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitored job | Ping API | success, start, failure, log or exit status signal, with a body | chiama | hc/api/urls.py:75 | ping/<uuid:code> |
| 2 | Check | Ping API | check by unique id | legge | hc/api/views.py:207 | Check.objects.get(code=code) |
| 3 | Ping API | Flip | status change, when the status changes | scrive | hc/api/models.py:538 | self.create_flip(new_status |
| 4 | Ping API | Check | status, dates and next alert date | scrive | hc/api/models.py:545 | self.save() |
| 5 | Ping API | Ping | ping | scrive | hc/api/models.py:564 | ping.save() |
| 6 | Ping API | Object storage client | body over 100 bytes | chiama | hc/api/models.py:569 | put_object( |
| 7 | Object storage client | AWS S3 compatible object storage | body of the ping | scrive | hc/lib/s3.py:109 | put_object(settings.S3_BUCKET |

### Ping by slug with automatic check creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Monitored job, Ping API, Project, Check, Integration, Ping |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Ping API | any method on /ping/<ping key>/<slug> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check, possibly new, has a ping |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitored job | Ping API | signal with the ping key of the project and the slug | chiama | hc/api/urls.py:77 | ping/<slug:ping_key>/<slug:slug> |
| 2 | Check | Ping API | check by slug | legge | hc/api/views.py:277 | project__ping_key=ping_key |
| 3 | Project | Ping API | project of the ping key, when create=1 | legge | hc/api/views.py:283 | Project.objects.get(ping_key=ping_key) |
| 4 | Ping API | Check | new check | scrive | hc/api/views.py:294 | check.save() |
| 5 | Ping API | Integration | all the integrations of the project assigned to it | scrive | hc/api/views.py:295 | assign_all_channels() |
| 6 | Ping API | Ping | ping | scrive | hc/api/models.py:564 | ping.save() |

### Ping by e-mail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Monitored job, SMTP listener, Check, Flip, Ping |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | SMTP listener | a message received on the SMTP port |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check is up, down or started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitored job | SMTP listener | e-mail to the address of a check | trasferisce | hc/api/management/commands/smtpd.py:121 | _process_message |
| 2 | Check | SMTP listener | check by unique id, or by ping key and slug | legge | hc/api/management/commands/smtpd.py:70 | Check.objects.get(code=code) |
| 3 | SMTP listener | Check | status and dates | scrive | hc/api/management/commands/smtpd.py:91 | check.ping( |
| 4 | SMTP listener | Flip | status change, when the status changes | scrive | hc/api/models.py:538 | self.create_flip(new_status |
| 5 | SMTP listener | Ping | ping with the message as its body | scrive | hc/api/models.py:564 | ping.save() |

### Pruning of old pings on arrival

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Ping API, Ping, Notification, Flip, Object storage client, AWS S3 compatible object storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Ping API | every hundredth ping of a check |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ping | only the latest pings stay |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ping API | Object storage client | check and oldest number to keep | chiama | hc/api/models.py:582 | remove_objects( |
| 2 | Object storage client | AWS S3 compatible object storage | old bodies deleted | scrive | hc/lib/s3.py:133 | remove_objects(settings.S3_BUCKET |
| 3 | Ping API | Ping | old pings deleted | scrive | hc/api/models.py:585 | ping_set.filter(n__lte=threshold).delete() |
| 4 | Ping API | Notification | old notifications deleted | scrive | hc/api/models.py:594 | notification_set.filter |
| 5 | Ping API | Flip | old status changes deleted | scrive | hc/api/models.py:603 | flip_set.filter |

### Detection of an overdue check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Alert sender, Check, Flip |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Alert sender | its loop, every two seconds when idle |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Flip | a status change to notify |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Check | Alert sender | checks past their alert date | legge | hc/api/management/commands/sendalerts.py:135 | alert_after__lt=now() |
| 2 | Alert sender | Check | down status | scrive | hc/api/management/commands/sendalerts.py:165 | q.update(alert_after=None, status="down") |
| 3 | Alert sender | Flip | status change for a timeout | scrive | hc/api/management/commands/sendalerts.py:175 | flip.save() |

### Alert delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Alert sender, Flip, Integration, Notification, Profile, Ping, Notification dispatcher, Apprise integration, Phone Call integration, Discord integration, Email integration, GitHub integration, Google Chat integration, Gotify integration, Group integration, Matrix integration, Mattermost integration, Microsoft Teams integration, ntfy integration, Opsgenie integration, PagerTree integration, PagerDuty integration, Pushover integration, Pushbullet integration, Rocket.Chat integration, Shell Command integration, Signal integration, Slack integration, SMS integration, Spike integration, Telegram integration, Trello integration, Splunk On-Call integration, Webhook integration, WhatsApp integration, Zulip integration, Outgoing e-mail, SMTP server, Apprise target, Twilio, Discord, GitHub, Google Chat, Gotify, Matrix, Mattermost, Microsoft Teams, ntfy, Opsgenie, PagerTree, PagerDuty, Pushover, Pushbullet, Rocket.Chat, Operating system shell, Signal, Slack, Spike, Telegram, Atlassian Trello, VictorOps (Splunk On-Call), Webhook receiver, Zulip |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Alert sender | a status change with no processing date |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Notification | one record per delivery attempt |
| evento emesso | SMTP server | the alert, and likewise on each integration assigned to the check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flip | Alert sender | oldest unprocessed status change | legge | hc/api/management/commands/sendalerts.py:105 | processed=None |
| 2 | Alert sender | Flip | processing date | scrive | hc/api/management/commands/sendalerts.py:112 | q.update(processed=now()) |
| 3 | Alert sender | Profile | date of the next reminder | scrive | hc/api/management/commands/sendalerts.py:34 | update_next_nag_dates() |
| 4 | Integration | Alert sender | integrations to notify | legge | hc/api/management/commands/sendalerts.py:35 | flip.select_channels() |
| 5 | Alert sender | Notification dispatcher | status change and integration | chiama | hc/api/management/commands/sendalerts.py:43 | ch.notify(flip) |
| 6 | Notification dispatcher | Notification | delivery attempt | scrive | hc/api/models.py:1167 | n.save() |
| 7 | Ping | Notification dispatcher | last ping and its body | legge | hc/api/transports.py:113 | ping_set.order_by |
| 8 | Notification dispatcher | Apprise integration | status change | chiama | hc/api/models.py:49 | apprise.transport.Apprise |
| 9 | Apprise integration | Apprise target | alert | chiama | hc/integrations/apprise/transport.py:34 | a.notify( |
| 10 | Notification dispatcher | Phone Call integration | status change | chiama | hc/api/models.py:50 | call.transport.Call |
| 11 | Phone Call integration | Twilio | phone call | chiama | hc/integrations/call/transport.py:65 | self.post(url |
| 12 | Notification dispatcher | Discord integration | status change | chiama | hc/api/models.py:51 | discord.transport.Discord |
| 13 | Discord integration | Discord | alert message | chiama | hc/integrations/discord/transport.py:23 | self.post(url |
| 14 | Notification dispatcher | Email integration | status change | chiama | hc/api/models.py:52 | email.transport.Email |
| 15 | Email integration | Outgoing e-mail | alert with the last ping | chiama | hc/integrations/email/transport.py:110 | emails.alert( |
| 16 | Outgoing e-mail | SMTP server | alert e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |
| 17 | Notification dispatcher | GitHub integration | status change | chiama | hc/api/models.py:53 | github.transport.GitHub |
| 18 | GitHub integration | GitHub | new issue | chiama | hc/integrations/github/transport.py:56 | self.post(url |
| 19 | Notification dispatcher | Google Chat integration | status change | chiama | hc/api/models.py:54 | googlechat.transport.GoogleChat |
| 20 | Google Chat integration | Google Chat | alert card | chiama | hc/integrations/googlechat/transport.py:77 | self.post(self.channel.value |
| 21 | Notification dispatcher | Gotify integration | status change | chiama | hc/api/models.py:55 | gotify.transport.Gotify |
| 22 | Gotify integration | Gotify | push message | chiama | hc/integrations/gotify/transport.py:44 | self.post(url |
| 23 | Notification dispatcher | Group integration | status change | chiama | hc/api/models.py:56 | group.transport.Group |
| 24 | Group integration | Notification dispatcher | status change, for each integration of the group | chiama | hc/integrations/group/transport.py:15 | channel.notify(flip |
| 25 | Notification dispatcher | Matrix integration | status change | chiama | hc/api/models.py:57 | matrix.transport.Matrix |
| 26 | Matrix integration | Matrix | room message | chiama | hc/integrations/matrix/transport.py:40 | self.put(self.get_url() |
| 27 | Notification dispatcher | Mattermost integration | status change | chiama | hc/api/models.py:58 | mattermost.transport.Mattermost |
| 28 | Mattermost integration | Mattermost | alert message | chiama | hc/integrations/mattermost/transport.py:16 | self.post( |
| 29 | Notification dispatcher | Microsoft Teams integration | status change | chiama | hc/api/models.py:61 | msteamsw.transport.MsTeamsWorkflow |
| 30 | Microsoft Teams integration | Microsoft Teams | adaptive card | chiama | hc/integrations/msteamsw/transport.py:114 | self.post( |
| 31 | Notification dispatcher | ntfy integration | status change | chiama | hc/api/models.py:63 | ntfy.transport.Ntfy |
| 32 | ntfy integration | ntfy | push message | chiama | hc/integrations/ntfy/transport.py:55 | self.post(url |
| 33 | Notification dispatcher | Opsgenie integration | status change | chiama | hc/api/models.py:64 | opsgenie.transport.Opsgenie |
| 34 | Opsgenie integration | Opsgenie | alert opened or closed | chiama | hc/integrations/opsgenie/transport.py:75 | self.post(url |
| 35 | Notification dispatcher | PagerTree integration | status change | chiama | hc/api/models.py:65 | pagertree.transport.PagerTree |
| 36 | PagerTree integration | PagerTree | alert | chiama | hc/integrations/pagertree/transport.py:32 | self.post(url |
| 37 | Notification dispatcher | PagerDuty integration | status change | chiama | hc/api/models.py:66 | pd.transport.PagerDuty |
| 38 | PagerDuty integration | PagerDuty | incident triggered or resolved | chiama | hc/integrations/pd/transport.py:51 | self.post(self.URL |
| 39 | Notification dispatcher | Pushover integration | status change | chiama | hc/api/models.py:67 | po.transport.Pushover |
| 40 | Pushover integration | Pushover | push message | chiama | hc/integrations/po/transport.py:101 | self.post(self.URL |
| 41 | Notification dispatcher | Pushbullet integration | status change | chiama | hc/api/models.py:68 | pushbullet.transport.Pushbullet |
| 42 | Pushbullet integration | Pushbullet | push message | chiama | hc/integrations/pushbullet/transport.py:23 | self.post(url |
| 43 | Notification dispatcher | Rocket.Chat integration | status change | chiama | hc/api/models.py:69 | rocketchat.transport.RocketChat |
| 44 | Rocket.Chat integration | Rocket.Chat | alert message | chiama | hc/integrations/rocketchat/transport.py:65 | self.post( |
| 45 | Notification dispatcher | Shell Command integration | status change | chiama | hc/api/models.py:70 | shell.transport.Shell |
| 46 | Shell Command integration | Operating system shell | command with the check in its environment | chiama | hc/integrations/shell/transport.py:44 | call(cmd |
| 47 | Notification dispatcher | Signal integration | status change | chiama | hc/api/models.py:71 | signal.transport.Signal |
| 48 | Signal integration | Signal | message | chiama | hc/integrations/signal/transport.py:137 | s.sendall(payload_bytes) |
| 49 | Notification dispatcher | Slack integration | status change | chiama | hc/api/models.py:72 | slack.transport.Slack |
| 50 | Slack integration | Slack | alert message | chiama | hc/integrations/slack/transport.py:126 | self.post( |
| 51 | Notification dispatcher | SMS integration | status change | chiama | hc/api/models.py:73 | sms.transport.Sms |
| 52 | SMS integration | Twilio | text message | chiama | hc/integrations/sms/transport.py:75 | self.post(url |
| 53 | Notification dispatcher | Spike integration | status change | chiama | hc/api/models.py:74 | spike.transport.Spike |
| 54 | Spike integration | Spike | alert | chiama | hc/integrations/spike/transport.py:29 | self.post(url |
| 55 | Notification dispatcher | Telegram integration | status change | chiama | hc/api/models.py:75 | telegram.transport.Telegram |
| 56 | Telegram integration | Telegram | chat message | chiama | hc/integrations/telegram/transport.py:65 | cls.post(cls.SM |
| 57 | Notification dispatcher | Trello integration | status change | chiama | hc/api/models.py:76 | trello.transport.Trello |
| 58 | Trello integration | Atlassian Trello | new card | chiama | hc/integrations/trello/transport.py:32 | self.post(self.URL |
| 59 | Notification dispatcher | Splunk On-Call integration | status change | chiama | hc/api/models.py:77 | victorops.transport.VictorOps |
| 60 | Splunk On-Call integration | VictorOps (Splunk On-Call) | alert | chiama | hc/integrations/victorops/transport.py:38 | self.post( |
| 61 | Notification dispatcher | Webhook integration | status change | chiama | hc/api/models.py:78 | webhook.transport.Webhook |
| 62 | Webhook integration | Webhook receiver | request the user defined | chiama | hc/integrations/webhook/transport.py:96 | self.request(method, url |
| 63 | Notification dispatcher | WhatsApp integration | status change | chiama | hc/api/models.py:79 | whatsapp.transport.WhatsApp |
| 64 | WhatsApp integration | Twilio | WhatsApp message | chiama | hc/integrations/whatsapp/transport.py:91 | self.post(url |
| 65 | Notification dispatcher | Zulip integration | status change | chiama | hc/api/models.py:80 | zulip.transport.Zulip |
| 66 | Zulip integration | Zulip | stream or private message | chiama | hc/integrations/zulip/transport.py:53 | self.post(url |
| 67 | Notification dispatcher | Notification | outcome | scrive | hc/api/models.py:1179 | Notification.objects.filter(id=n.id).update |
| 68 | Notification dispatcher | Integration | last delivery and error | scrive | hc/api/models.py:1180 | Channel.objects.filter(id=self.id).update |

### SMS and call limit notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | SMS integration, Phone Call integration, WhatsApp integration, Profile, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | SMS integration | a delivery over the monthly limit of the project's owner |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the notice to the team |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile | SMS integration | messages sent this month and the limit | legge | hc/integrations/sms/transport.py:55 | authorize_sms() |
| 2 | Profile | WhatsApp integration | messages sent this month and the limit | legge | hc/integrations/whatsapp/transport.py:59 | authorize_sms() |
| 3 | Profile | Phone Call integration | calls made this month and the limit | legge | hc/integrations/call/transport.py:51 | authorize_call() |
| 4 | SMS integration | Outgoing e-mail | notice with the text of the message | chiama | hc/integrations/sms/transport.py:56 | send_sms_limit_notice |
| 5 | WhatsApp integration | Outgoing e-mail | notice with the text of the message | chiama | hc/integrations/whatsapp/transport.py:71 | send_sms_limit_notice |
| 6 | Phone Call integration | Outgoing e-mail | notice with the text of the call | chiama | hc/integrations/call/transport.py:52 | send_call_limit_notice |
| 7 | Outgoing e-mail | SMTP server | e-mail to the team | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Test notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Team member, Integrations list, Notification, Notification dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Integrations list | Test! |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Integrations list | whether the test was delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Integrations list | integration to test | attiva | templates/front/channels.html:87 | hc-channel-test |
| 2 | Integrations list | Notification | older test notifications deleted | scrive | hc/front/views.py:1330 | owner=None).delete() |
| 3 | Integrations list | Notification dispatcher | made-up status change of a check called TEST | chiama | hc/front/views.py:1333 | channel.notify(dummy_flip, is_test=True) |
| 4 | Notification dispatcher | Notification | delivery attempt without a check | scrive | hc/api/models.py:1167 | n.save() |

### Delivery status callback

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Twilio, Delivery callbacks, Notification, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Delivery callbacks | POST /api/v3/notifications/<code>/status |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration shows the failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Twilio | Delivery callbacks | status of a call or message | chiama | hc/integrations/sms/transport.py:65 | StatusCallback |
| 2 | Notification | Delivery callbacks | notification of the last hour | legge | hc/api/views.py:838 | Notification.objects.get(code=code |
| 3 | Delivery callbacks | Notification | delivery error | scrive | hc/api/views.py:862 | notification.save(update_fields=["error"]) |
| 4 | Delivery callbacks | Integration | last error | scrive | hc/api/views.py:865 | channel_q.update(last_error=error) |

### E-mail bounce

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Bounce reporter, Delivery callbacks, Notification, Integration, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Delivery callbacks | POST /api/v3/bounces/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the dead address is no longer used |
| cambio di stato | Profile | no more reports to a dead address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bounce reporter | Delivery callbacks | bounce message with a signed address | trasferisce | hc/api/views.py:900 | message_from_bytes(request.body |
| 2 | Delivery callbacks | Notification | delivery error of an alert | scrive | hc/api/views.py:951 | n.save(update_fields=["error"]) |
| 3 | Delivery callbacks | Integration | last error, and disabled when permanent | scrive | hc/api/views.py:957 | channel_q.update(disabled=True) |
| 4 | Delivery callbacks | Profile | reports and reminders off, for a report that bounced | scrive | hc/api/views.py:971 | profile.save() |

### Alert unsubscription

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Visitor, Email integration, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Email integration | POST /integrations/<code>/unsub/<token>/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | no more alerts to that address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Email integration | signed link from an alert | attiva | hc/integrations/email/urls.py:14 | unsub/<str:signed_token> |
| 2 | Email integration | Integration | disabled | scrive | hc/integrations/email/views.py:114 | update(disabled=True) |

### Alert address verification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Team member, Visitor, Email integration, Integration, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Email integration | Save Integration with the address of somebody else |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the address receives alerts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Email integration | e-mail address and kinds of alert | attiva | hc/integrations/email/templates/email_form.html:29 | <form method="post" |
| 2 | Email integration | Integration | unverified address | scrive | hc/integrations/email/views.py:38 | channel.save() |
| 3 | Email integration | Outgoing e-mail | verification link | chiama | hc/integrations/email/views.py:44 | channel.send_verify_link() |
| 4 | Outgoing e-mail | SMTP server | verification e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |
| 5 | Visitor | Email integration | link from the e-mail | attiva | hc/integrations/email/urls.py:9 | verify/<slug:token> |
| 6 | Email integration | Integration | verified address | scrive | hc/integrations/email/views.py:79 | channel.save() |

### Periodic report

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Report sender, Profile, Check, Flip, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Report sender | its loop, when a report date is past |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile | Report sender | profiles whose report is due | legge | hc/api/management/commands/sendreports.py:38 | Profile.objects.filter(report_due \| report_not_scheduled) |
| 2 | Report sender | Profile | date of the next report | scrive | hc/api/management/commands/sendreports.py:57 | qq.update(next_report_date= |
| 3 | Check | Report sender | checks of the projects of the person | legge | hc/accounts/models.py:215 | checks_from_all_projects() |
| 4 | Flip | Report sender | downtimes of the past periods | legge | hc/accounts/models.py:261 | downtimes_by_boundary |
| 5 | Report sender | Outgoing e-mail | daily, weekly or monthly report | chiama | hc/accounts/models.py:285 | emails.report( |
| 6 | Outgoing e-mail | SMTP server | report e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Reminder of checks that are down

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Report sender, Profile, Check, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Report sender | its loop, when a reminder date is past |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the reminder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile | Report sender | profiles whose reminder is due | legge | hc/api/management/commands/sendreports.py:71 | next_nag_date__lt=now_value |
| 2 | Report sender | Profile | date of the next reminder | scrive | hc/api/management/commands/sendreports.py:80 | qq.update(next_nag_date= |
| 3 | Check | Report sender | checks that are down | legge | hc/accounts/models.py:289 | c.get_status() == "down" |
| 4 | Report sender | Outgoing e-mail | hourly or daily reminder | chiama | hc/accounts/models.py:295 | emails.nag( |
| 5 | Outgoing e-mail | SMTP server | reminder e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Report preferences change

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Team member, Email Reports, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Email Reports | Save Changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Profile | reports and reminders follow the choice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Email Reports | frequency of reports and reminders | attiva | templates/accounts/notifications.html:119 | Save Changes |
| 2 | Email Reports | Profile | choices and next dates | scrive | hc/accounts/views.py:571 | profile.save() |

### Report unsubscription

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Visitor, Email Reports, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Email Reports | POST /accounts/unsubscribe_reports/<signed user name>/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Profile | no more reports |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Email Reports | signed link from a report | attiva | hc/accounts/urls.py:32 | unsubscribe_reports |
| 2 | Email Reports | Profile | reports and reminders off | scrive | hc/accounts/views.py:678 | profile.save() |

### Integration set-up with a form

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Integrations list, Webhook integration, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Webhook integration | Save Integration; the same for the Apprise, Phone Call, Email, Google Chat, Gotify, Group, Mattermost, Microsoft Teams, ntfy, Opsgenie, PagerTree, PagerDuty by key, Rocket.Chat, Shell Command, Signal, Slack by address, SMS, Spike, Splunk On-Call, WhatsApp and Zulip forms |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration is ready and assigned to every check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Integrations list | choice of the integration | attiva | templates/front/channels.html:142 | hc-add-webhook |
| 2 | Team member | Webhook integration | addresses, headers and bodies | attiva | hc/integrations/webhook/templates/webhook_form.html:35 | add-webhook-form |
| 3 | Webhook integration | Integration | new integration | scrive | hc/integrations/webhook/views.py:25 | channel.save() |
| 4 | Webhook integration | Integration | link with all the checks of the project | scrive | hc/integrations/webhook/views.py:28 | channel.assign_all_checks() |

### Integration set-up with an authorization at the service

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Discord integration, Slack integration, Pushbullet integration, Session, Discord, Slack, Pushbullet, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Discord integration | Connect button |
| controllo dell'interfaccia | Slack integration | Add to Slack button |
| controllo dell'interfaccia | Pushbullet integration | Connect button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration is ready and assigned to every check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Discord integration | Session | state and project of the set-up | scrive | hc/integrations/discord/views.py:41 | request.session["add_discord"] |
| 2 | Team member | Discord | consent | attiva | hc/integrations/discord/templates/add_discord.html:21 | authorize_url |
| 3 | Discord | Discord integration | authorization code | trasferisce | hc/integrations/discord/urls.py:8 | integrations/add_discord/ |
| 4 | Discord integration | Discord | code, against a token and a webhook | chiama | hc/integrations/discord/views.py:69 | oauth2/token |
| 5 | Discord integration | Integration | new integration | scrive | hc/integrations/discord/views.py:87 | channel.save() |
| 6 | Slack integration | Session | state and project of the set-up | scrive | hc/integrations/slack/views.py:77 | request.session["add_slack"] |
| 7 | Team member | Slack | consent | attiva | hc/integrations/slack/templates/add_slack_btn.html:22 | authorize_url |
| 8 | Slack | Slack integration | authorization code | trasferisce | hc/integrations/slack/urls.py:9 | integrations/add_slack_btn/ |
| 9 | Slack integration | Slack | code, against a token and a webhook | chiama | hc/integrations/slack/views.py:103 | oauth.v2.access |
| 10 | Slack integration | Integration | new integration | scrive | hc/integrations/slack/views.py:118 | channel.save() |
| 11 | Pushbullet integration | Session | state and project of the set-up | scrive | hc/integrations/pushbullet/views.py:46 | request.session["add_pushbullet"] |
| 12 | Team member | Pushbullet | consent | attiva | hc/integrations/pushbullet/templates/add_pushbullet.html:22 | authorize_url |
| 13 | Pushbullet | Pushbullet integration | authorization code | trasferisce | hc/integrations/pushbullet/urls.py:8 | integrations/add_pushbullet/ |
| 14 | Pushbullet integration | Pushbullet | code, against a token | chiama | hc/integrations/pushbullet/views.py:77 | oauth2/token |
| 15 | Pushbullet integration | Integration | new integration | scrive | hc/integrations/pushbullet/views.py:90 | channel.save() |

### GitHub repository connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, GitHub integration, Session, GitHub, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | GitHub integration | Connect GitHub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | issues are opened in the chosen repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub integration | Session | state and project of the set-up | scrive | hc/integrations/github/views.py:39 | add_github_state |
| 2 | Team member | GitHub | consent | attiva | hc/integrations/github/templates/add_github.html:15 | authorize_url |
| 3 | GitHub | GitHub integration | authorization code | trasferisce | hc/integrations/github/urls.py:8 | integrations/add_github/ |
| 4 | GitHub integration | GitHub | code, against a user token | chiama | hc/integrations/github/client.py:34 | curl.post(url, data |
| 5 | GitHub | GitHub integration | repositories the person can reach | legge | hc/integrations/github/client.py:100 | curl.get(url |
| 6 | Team member | GitHub integration | repository and labels | attiva | hc/integrations/github/templates/add_github_form.html:12 | hc-add-github-save |
| 7 | GitHub integration | Integration | new integration | scrive | hc/integrations/github/views.py:128 | channel.save() |

### PagerDuty service connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, PagerDuty integration, Session, PagerDuty, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | PagerDuty integration | Connect PagerDuty |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integrations are ready |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PagerDuty integration | Session | state and project of the set-up | scrive | hc/integrations/pd/views.py:41 | request.session["pagerduty"] |
| 2 | Team member | PagerDuty | consent | attiva | hc/integrations/pd/templates/add_pd_simple.html:24 | install_url |
| 3 | PagerDuty | PagerDuty integration | keys of the services | trasferisce | hc/integrations/pd/views.py:74 | request.GET["config"] |
| 4 | PagerDuty integration | Integration | one integration per service | scrive | hc/integrations/pd/views.py:81 | channel.save() |

### Pushover subscription

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Pushover integration, Session, Pushover, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Pushover integration | Subscribe form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration is ready, or all of the project's Pushover integrations are removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Pushover integration | priorities | attiva | hc/integrations/po/templates/add_pushover.html:22 | add-pushover |
| 2 | Pushover integration | Session | state of the set-up | scrive | hc/integrations/po/views.py:58 | request.session["pushover"] |
| 3 | Pushover integration | Pushover | redirect of the browser | attiva | hc/integrations/po/views.py:59 | redirect(subscription_url) |
| 4 | Pushover | Pushover integration | user key, or that the person unsubscribed | trasferisce | hc/integrations/po/views.py:62 | pushover_user_key |
| 5 | Pushover integration | Integration | new integration | scrive | hc/integrations/po/views.py:81 | channel.save() |

### Trello list connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Trello integration, Atlassian Trello, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Trello integration | Connect Trello, then the choice of the list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | a card is created per alert in that list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Atlassian Trello | consent | attiva | hc/integrations/trello/templates/add_trello.html:20 | authorize_url |
| 2 | Atlassian Trello | Trello integration | boards and lists of the person | legge | hc/integrations/trello/views.py:93 | curl.get(url, params) |
| 3 | Team member | Trello integration | chosen list | attiva | hc/integrations/trello/templates/trello_settings.html:5 | <form method="post" |
| 4 | Trello integration | Integration | new integration | scrive | hc/integrations/trello/views.py:36 | channel.save() |

### Matrix room connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Matrix integration, Matrix, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Matrix integration | Save Integration |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the room receives alerts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Matrix integration | room alias | attiva | hc/integrations/matrix/templates/add_matrix.html:99 | <form method="post" |
| 2 | Matrix integration | Matrix | request to join the room | chiama | hc/integrations/matrix/client.py:33 | curl.post(url, headers=headers, json={}) |
| 3 | Matrix integration | Integration | new integration | scrive | hc/integrations/matrix/views.py:33 | channel.save() |

### Telegram chat connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Team member, Telegram, Telegram integration, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Telegram integration | POST /integrations/telegram/bot/, called by Telegram |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the chat receives alerts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Telegram | /start to the bot | attiva | hc/integrations/telegram/templates/add_telegram.html:66 | t.me/ |
| 2 | Telegram | Telegram integration | message with /start | chiama | hc/integrations/telegram/urls.py:9 | integrations/telegram/bot/ |
| 3 | Telegram integration | Telegram | invitation link with the signed chat | chiama | hc/integrations/telegram/views.py:82 | Telegram.send( |
| 4 | Team member | Telegram integration | project to connect | attiva | hc/integrations/telegram/templates/add_telegram.html:32 | add-telegram |
| 5 | Telegram integration | Integration | new integration | scrive | hc/integrations/telegram/views.py:123 | channel.save() |

### Telegram webhook registration

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Administrator, Telegram integration, Telegram |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Telegram integration | manage.py settelegramwebhook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Telegram | the bot sends its messages to the instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Telegram integration | command | attiva | README.md:480 | settelegramwebhook |
| 2 | Telegram integration | Telegram | address of the bot webhook | chiama | hc/api/management/commands/settelegramwebhook.py:27 | curl.post(url, json=form) |

### Signal number verification

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Signal integration, Rate limit bucket, Signal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signal integration | Send Test Message |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Signal integration | whether the message was sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Signal integration | phone number or user name | attiva | hc/integrations/signal/templates/signal_form.html:65 | hc-signal-verify |
| 2 | Signal integration | Rate limit bucket | attempt by account and recipient | scrive | hc/integrations/signal/views.py:106 | authorize_signal_verification |
| 3 | Signal integration | Signal | test message | chiama | hc/integrations/signal/views.py:119 | Signal.send( |

### Signal rate limit challenge

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Signal integration, SMTP server, Administrator, Signal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Signal integration | a rate limit failure in the reply of signal-cli |
| comando | Signal integration | manage.py submitchallenge |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Signal | the sender is no longer limited |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signal | Signal integration | rate limit failure with a challenge | trasferisce | hc/integrations/signal/transport.py:96 | SignalRateLimitFailure |
| 2 | Signal integration | SMTP server | challenge, to the administrators | trasferisce | hc/api/models.py:1104 | mail_admins( |
| 3 | Administrator | Signal integration | solved CAPTCHA, in the page or on the command line | attiva | templates/front/signal_captcha.html:41 | Submit |
| 4 | Signal integration | Signal | challenge and solution | chiama | hc/integrations/signal/views.py:84 | Signal._read_replies |

### Integration edit

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Integrations list, Webhook integration, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Integrations list | Edit; the same for the Email, SMS, Signal, WhatsApp, ntfy, Group, Gotify and Shell Command forms |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration has the new settings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Integrations list | integration to edit | attiva | templates/front/channels.html:83 | hc-edit-channel |
| 2 | Integrations list | Webhook integration | the stored integration, to its own form | chiama | hc/front/views.py:1369 | webhook_form(request, channel) |
| 3 | Webhook integration | Integration | new settings | scrive | hc/integrations/webhook/views.py:25 | channel.save() |

### Integration rename

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Integrations list, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Integrations list | name dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration has the new name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Integrations list | new name | attiva | templates/front/channels.html:499 | hc-channel-name |
| 2 | Integrations list | Integration | new name | scrive | hc/front/views.py:1307 | channel.save() |

### Assignment of checks to an integration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Integrations list, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Integrations list | Save Changes of the checks dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration is notified for those checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Integrations list | selected checks | attiva | templates/front/channel_checks.html:48 | Save Changes |
| 2 | Integrations list | Integration | links with the checks | scrive | hc/front/views.py:1241 | channel.checks.set(new_checks) |

### Integration removal

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Team member, Integrations list, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Integrations list | remove button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | the integration is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Integrations list | confirmation | attiva | templates/front/channels.html:100 | hc-remove-channel |
| 2 | Integrations list | Integration | integration deleted | scrive | hc/front/views.py:1354 | channel.delete() |

### Prometheus scrape

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Prometheus, Prometheus integration, Project, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Prometheus integration | GET /projects/<code>/metrics/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Prometheus | the metrics of the checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Prometheus integration | read-only key | chiama | hc/integrations/prometheus/urls.py:22 | metrics/ |
| 2 | Project | Prometheus integration | project of the key | legge | hc/integrations/prometheus/views.py:50 | for_api_key |
| 3 | Check | Prometheus integration | status of the checks | legge | hc/integrations/prometheus/views.py:54 | Check.objects.filter |

### Check listing over the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Check endpoints, Project, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Check endpoints | GET /api/v3/checks/, GET /api/v3/checks/<uuid or unique key> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | API client | the checks as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Check endpoints | API key and filters | chiama | hc/api/urls.py:49 | checks/ |
| 2 | Project | Check endpoints | project of the key | legge | hc/api/decorators.py:82 | for_api_key |
| 3 | Check | Check endpoints | checks of the project | legge | hc/api/views.py:432 | Check.objects.filter(project=request.project) |

### Check creation and update over the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Check endpoints, Integration, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Check endpoints | POST /api/v3/checks/ and POST /api/v3/checks/<uuid> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check matches the request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Check endpoints | specification of the check | chiama | hc/api/views.py:483 | create_check(request) |
| 2 | Integration | Check endpoints | integrations named in the request | legge | hc/api/views.py:347 | Channel.objects.filter(project=check.project) |
| 3 | Check endpoints | Check | new or updated check | scrive | hc/api/views.py:418 | check.save() |
| 4 | Check endpoints | Integration | links with the check | scrive | hc/api/views.py:427 | check.channel_set.set(new_channels) |

### Check removal over the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Check endpoints, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Check endpoints | DELETE /api/v3/checks/<uuid> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Check endpoints | unique id | chiama | hc/api/views.py:556 | delete_check(request, code) |
| 2 | Check endpoints | Check | check deleted | scrive | hc/api/views.py:545 | rename_and_delete() |

### Check pause over the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Check endpoints, Flip, Check, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Check endpoints | POST /api/v3/checks/<uuid>/pause |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check is paused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Check endpoints | unique id | chiama | hc/api/urls.py:52 | pause |
| 2 | Check endpoints | Flip | status change already processed | scrive | hc/api/views.py:574 | create_flip("paused" |
| 3 | Check endpoints | Check | paused status | scrive | hc/api/views.py:579 | check.save(update_fields |
| 4 | Check endpoints | Profile | date of the next reminder | scrive | hc/api/views.py:583 | update_next_nag_dates() |

### Check resume over the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Check endpoints, Flip, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Check endpoints | POST /api/v3/checks/<uuid>/resume |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Check | the check waits for a ping again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Check endpoints | unique id | chiama | hc/api/urls.py:53 | resume |
| 2 | Check endpoints | Flip | status change already processed | scrive | hc/api/views.py:599 | create_flip("new" |
| 3 | Check endpoints | Check | new status | scrive | hc/api/views.py:605 | check.save(update_fields |

### Event history over the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Event history endpoints, Ping, Flip, Object storage client, AWS S3 compatible object storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Event history endpoints | GET /api/v3/checks/<uuid>/pings/, its bodies and GET /api/v3/checks/<uuid>/flips/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | API client | pings, bodies or status changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Event history endpoints | check | chiama | hc/api/urls.py:59 | pings/ |
| 2 | Ping | Event history endpoints | pings within the limit of the account | legge | hc/api/views.py:627 | Ping.objects.filter(owner=check) |
| 3 | Event history endpoints | Object storage client | check and ping number | chiama | hc/api/models.py:761 | get_object( |
| 4 | AWS S3 compatible object storage | Object storage client | body of a ping | legge | hc/lib/s3.py:87 | get_object(settings.S3_BUCKET |
| 5 | Flip | Event history endpoints | status changes | legge | hc/api/views.py:674 | Flip.objects.filter(owner=check) |

### Integration and badge listing over the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Project listing endpoints, Integration, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project listing endpoints | GET /api/v3/channels/ and GET /api/v3/badges/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | API client | the integrations, or the addresses of the badges |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Project listing endpoints | API key | chiama | hc/api/urls.py:67 | channels/ |
| 2 | Integration | Project listing endpoints | integrations of the project | legge | hc/api/views.py:492 | Channel.objects.filter(project=request.project) |
| 3 | Check | Project listing endpoints | tags of the checks | legge | hc/api/views.py:712 | check_set.all() |

### Status badge display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Badge images, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Badge images | GET /badge/... and GET /b/... |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Browser | the badge |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Badge images | address of the badge | chiama | hc/api/urls.py:83 | badge/<slug:badge_key> |
| 2 | Check | Badge images | status of the checks with a tag | legge | hc/api/views.py:759 | project__badge_key=badge_key |
| 3 | Check | Badge images | status of one check | legge | hc/api/views.py:806 | badge_key=badge_key |

### Status badge choice

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team member, Status Badges, Badge images, Check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Status Badges | a change of the badge form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Status Badges | the address and the preview of the badge |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team member | Status Badges | tag or check, format and states | attiva | templates/front/badges.html:31 | badge-settings-form |
| 2 | Check | Status Badges | tags and names of the checks | legge | hc/front/views.py:1196 | tags.update(check.tags_list()) |
| 3 | Status Badges | Badge images | request of the preview | chiama | static/js/badges.js:13 | $.getJSON(el.dataset.url |

### Documentation page

| field | value |
| --- | --- |
| area | documentation |
| types | funzionale |
| nodes | Visitor, Documentation, Documentation pages on disk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Documentation | GET /docs/<page>/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Documentation | the page, with the addresses of the instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Documentation | page to read | attiva | templates/front/docs_nav_item.html:2 | hc-serve-doc |
| 2 | Documentation pages on disk | Documentation | fragment of the page | legge | hc/front/views.py:487 | f.read() |

### Documentation search

| field | value |
| --- | --- |
| area | documentation |
| types | funzionale |
| nodes | Visitor, Documentation, Documentation search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documentation | text typed in the search field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Documentation | the pages found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Documentation | words | attiva | static/js/search.js:14 | /docs/search/ |
| 2 | Documentation search index | Documentation | pages that match | legge | hc/front/views.py:519 | cur.execute(query |

### Cron expression explanation

| field | value |
| --- | --- |
| area | documentation |
| types | funzionale |
| nodes | Visitor, Documentation, Checks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documentation | text typed in the cheatsheet |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Documentation | the next dates of the expression |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Documentation | cron expression | attiva | hc/front/urls.py:63 | docs/cron/ |
| 2 | Documentation | Checks | cron expression | chiama | static/js/docs_cron.js:19 | /checks/cron_preview/ |

### Documentation rendering

| field | value |
| --- | --- |
| area | documentation |
| types | devops |
| nodes | Documentation build commands, Documentation pages on disk, Documentation search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Documentation build commands | manage.py render_docs, manage.py populate_searchdb |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Documentation pages on disk | the pages follow their Markdown |
| cambio di stato | Documentation search index | the search follows the pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation build commands | Documentation pages on disk | Markdown rendered to fragments | scrive | hc/front/management/commands/render_docs.py:46 | f.write(html) |
| 2 | Documentation pages on disk | Documentation build commands | fragments to index | legge | hc/front/management/commands/populate_searchdb.py:33 | doc_path.open("r").read() |
| 3 | Documentation build commands | Documentation search index | text of the pages | scrive | hc/front/management/commands/populate_searchdb.py:40 | INSERT INTO docs |

### Superuser account creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Administrator, Superuser creation, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Superuser creation | manage.py createsuperuser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | an account that opens the administration panel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Superuser creation | e-mail and password | attiva | README.md:117 | createsuperuser |
| 2 | Superuser creation | User | superuser account | scrive | hc/accounts/management/commands/createsuperuser.py:89 | user.save() |

### Sign-in as another user

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Accounts administration, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts administration | login action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | the administrator browses as that user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Accounts administration | selected profile | attiva | hc/accounts/admin.py:106 | login |
| 2 | Accounts administration | Session | signed-in user | scrive | hc/accounts/admin.py:212 | auth_login(r, profile.user |

### Report sent by hand

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Accounts administration, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts administration | send_report and send_nag actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Accounts administration | selected profiles | attiva | hc/accounts/admin.py:107 | send_report |
| 2 | Accounts administration | Outgoing e-mail | report or reminder | chiama | hc/accounts/admin.py:217 | profile.send_report() |
| 3 | Outgoing e-mail | SMTP server | e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Account deletion scheduling

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Accounts administration, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts administration | schedule_for_deletion and unschedule_for_deletion actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Profile | the account is or is not due for deletion |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Accounts administration | selected profiles | attiva | hc/accounts/admin.py:110 | schedule_for_deletion |
| 2 | Accounts administration | Profile | deletion date | scrive | hc/accounts/models.py:400 | self.save() |
| 3 | Accounts administration | Profile | deletion date cleared | scrive | hc/accounts/admin.py:242 | deletion_scheduled_date=None |

### Log record review

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Log records administration, Log record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Log records administration | the list of log records of the panel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Log records administration | the records with their tracebacks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Log records administration | opening of the list | attiva | hc/logs/management/commands/sendlogs.py:21 | admin:logs_record_changelist |
| 2 | Log record | Log records administration | records | legge | hc/logs/admin.py:13 | admin.register(Record) |

### Removal of unused accounts

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Account pruning, User, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Account pruning | manage.py pruneusers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | unused accounts are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Account pruning | command | attiva | README.md:267 | pruneusers |
| 2 | Account pruning | User | accounts never used, deleted | scrive | hc/accounts/management/commands/pruneusers.py:33 | q.delete() |
| 3 | Profile | Account pruning | profiles whose notice expired | legge | hc/accounts/management/commands/pruneusers.py:39 | deletion_notice_date__lt=month_ago |
| 4 | Account pruning | User | their accounts deleted | scrive | hc/accounts/management/commands/pruneusers.py:45 | profile.user.delete() |

### Notice to inactive accounts

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Inactivity notices, Profile, Ping, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Inactivity notices | manage.py sendinactivitynotices |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile | Inactivity notices | accounts with no activity for a year | legge | hc/accounts/management/commands/sendinactivitynotices.py:44 | Profile.objects.order_by |
| 2 | Ping | Inactivity notices | pings of the last year | legge | hc/accounts/management/commands/sendinactivitynotices.py:66 | Ping.objects.filter |
| 3 | Inactivity notices | Profile | date of the notice | scrive | hc/accounts/management/commands/sendinactivitynotices.py:76 | profile.save() |
| 4 | Inactivity notices | Outgoing e-mail | deletion notice | chiama | hc/accounts/management/commands/sendinactivitynotices.py:79 | emails.deletion_notice |
| 5 | Outgoing e-mail | SMTP server | e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Notice of a scheduled account deletion

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduled deletion notices, Profile, Outgoing e-mail, SMTP server, Notification dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Scheduled deletion notices | manage.py senddeletionscheduled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile | Scheduled deletion notices | accounts with a deletion date ahead | legge | hc/accounts/management/commands/senddeletionscheduled.py:71 | deletion_scheduled_date__gt=now() |
| 2 | Scheduled deletion notices | Outgoing e-mail | notice to the owner and the team | chiama | hc/accounts/management/commands/senddeletionscheduled.py:88 | emails.deletion_scheduled |
| 3 | Outgoing e-mail | SMTP server | e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |
| 4 | Scheduled deletion notices | Notification dispatcher | notice as a made-up check, in the last 14 days | chiama | hc/accounts/management/commands/senddeletionscheduled.py:60 | channel.notify(dummy_flip |

### Notice of a flapping check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Flapping notices, Check, Outgoing e-mail, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Flapping notices | manage.py sendflappingnotices |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Check | Flapping notices | checks with too many status changes | legge | hc/accounts/management/commands/sendflappingnotices.py:27 | Count("flip") |
| 2 | Flapping notices | Outgoing e-mail | notice to the team | chiama | hc/accounts/management/commands/sendflappingnotices.py:44 | emails.flapping_notice |
| 3 | Outgoing e-mail | SMTP server | e-mail | trasferisce | hc/lib/emails.py:25 | self.message.send() |

### Log digest to the administrators

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Log digest, Log record, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Log digest | manage.py sendlogs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the digest |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Log record | Log digest | records of the last day | legge | hc/logs/management/commands/sendlogs.py:19 | Record.objects.filter |
| 2 | Log digest | SMTP server | e-mail with the count | trasferisce | hc/logs/management/commands/sendlogs.py:28 | mail_admins( |

### Rate limit records pruning

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Rate limit pruning, Rate limit bucket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Rate limit pruning | manage.py prunetokenbucket |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Rate limit bucket | old records are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Rate limit pruning | command | attiva | README.md:275 | prunetokenbucket |
| 2 | Rate limit pruning | Rate limit bucket | records older than a day, deleted | scrive | hc/api/management/commands/prunetokenbucket.py:18 | q.delete() |

### Pruning of the pings of every check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Ping history pruning, Ping, Object storage client, AWS S3 compatible object storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Ping history pruning | manage.py prunepingsslow |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ping | only the latest pings stay |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ping history pruning | Ping | old pings deleted, check by check | scrive | hc/api/management/commands/prunepingsslow.py:31 | check.prune(wait=True) |
| 2 | Ping history pruning | Object storage client | check and oldest number to keep | chiama | hc/api/models.py:582 | remove_objects( |
| 3 | Object storage client | AWS S3 compatible object storage | old bodies deleted | scrive | hc/lib/s3.py:133 | remove_objects(settings.S3_BUCKET |

### Pruning of orphan ping bodies

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Object storage pruning, Check, AWS S3 compatible object storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Object storage pruning | manage.py pruneobjects |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | AWS S3 compatible object storage | no body of a deleted check is left |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Object storage pruning | command | attiva | README.md:288 | pruneobjects |
| 2 | Check | Object storage pruning | ids of the existing checks | legge | hc/api/management/commands/pruneobjects.py:21 | Check.objects.values_list |
| 3 | Object storage pruning | AWS S3 compatible object storage | bodies of the other checks, deleted | scrive | hc/api/management/commands/pruneobjects.py:41 | remove_objects(settings.S3_BUCKET |

### Instance health probe

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Monitoring system, Instance status endpoints, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Instance status endpoints | GET /health, GET /api/v3/status/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Monitoring system | OK when the database answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitoring system | Instance status endpoints | request | chiama | docker/fetchstatus.py:17 | /health |
| 2 | Database | Instance status endpoints | test query | legge | hc/api/middleware.py:14 | SELECT 1 |

### Instance metrics reading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Monitoring system, Instance status endpoints, Ping, Notification, Flip |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Instance status endpoints | GET /api/v3/metrics/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Monitoring system | the counters |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitoring system | Instance status endpoints | metrics key | chiama | hc/api/views.py:876 | X-Metrics-Key |
| 2 | Ping | Instance status endpoints | highest id | legge | hc/api/views.py:882 | max_ping_id |
| 3 | Notification | Instance status endpoints | highest id | legge | hc/api/views.py:883 | max_notification_id |
| 4 | Flip | Instance status endpoints | length of the queue | legge | hc/api/views.py:884 | num_unprocessed_flips |

### Operational metrics

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Alert sender, Object storage client, Metrics client, StatsD server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Alert sender | every alert processed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | StatsD server | the metrics |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Alert sender | Metrics client | deliveries and their times | chiama | hc/api/management/commands/sendalerts.py:53 | statsd.timing |
| 2 | Object storage client | Metrics client | reads and errors | chiama | hc/lib/s3.py:82 | statsd.incr |
| 3 | Metrics client | StatsD server | counters and timings | trasferisce | hc/lib/statsd.py:39 | StatsClient( |

### Program log in the database

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Alert sender, Log handler, Log record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Log handler | a record of the hc loggers, or an unhandled request error |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Log record | the record is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Alert sender | Log handler | errors of a delivery | chiama | hc/api/management/commands/sendalerts.py:88 | logger.error |
| 2 | Log handler | Log record | record with its traceback | scrive | hc/logs/__init__.py:21 | Record.objects.create |

### Account e-mail address copies

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | User, Integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User | the creation of the account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Integration | a copy that a later change of address does not follow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Integration | e-mail address, also in the first e-mail integration of the account | stessa informazione | hc/accounts/views.py:95 | channel.value = email |

### Container start-up

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Container image, Database, Alert sender, Report sender, SMTP listener, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container image | start of the web container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Web application | the whole instance runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Container image | compose command | attiva | docker/README.md:27 | docker compose up |
| 2 | Container image | Database | pending migrations | scrive | docker/run.sh:15 | ./manage.py migrate |
| 3 | Container image | Alert sender | process start | attiva | docker/run.sh:18 | sendalerts |
| 4 | Container image | Report sender | process start | attiva | docker/run.sh:19 | sendreports --loop |
| 5 | Container image | SMTP listener | process start, when SMTPD_PORT is set | attiva | docker/run.sh:23 | smtpd --port |
| 6 | Container image | Web application | web server start | attiva | docker/run.sh:27 | gunicorn |

### Static files preparation

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Container image, Collected static files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Container image | build of the image |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Collected static files | the files the server serves |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | Collected static files | static files and compressed bundles | scrive | docker/Dockerfile:48 | ./manage.py compress |

### Automated tests

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Continuous integration, Test suite, Database, Coveralls |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | push or pull request on master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Coveralls | the coverage report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Continuous integration | Test suite | run on each engine and Python version | attiva | .github/workflows/tests.yml:59 | manage.py test |
| 2 | Test suite | Database | test data | scrive | hc/test.py:39 | self.project.save() |
| 3 | Continuous integration | Coveralls | coverage of the tests | trasferisce | .github/workflows/coverage.yml:32 | coveralls --service=github |

### Type check

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Continuous integration, Healthchecks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | push or pull request on master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Continuous integration | whether the types hold |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Healthchecks | Continuous integration | source code | legge | .github/workflows/mypy.yml:28 | mypy --strict |

### Container image release

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Continuous integration, Container image, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | a published release, or a start by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Docker Hub | the new image is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Continuous integration | Container image | source code | usa | .github/workflows/publish_docker_image.yml:40 | docker/Dockerfile |
| 2 | Continuous integration | Docker Hub | images for three processors | trasferisce | .github/workflows/publish_docker_image.yml:42 | push: true |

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
| documentation | yes |
| development and release | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | requirements.txt |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | dev_manifest | start | test | lint | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | pip | requirements.txt |  | python, markup, css, javascript, less | `[{"tool": "python", "version": "3.14.10", "declared_in": "docker/Dockerfile"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/coverage.yml"}, {"tool": "python", "version": "3.12, 3.13, 3.14, 3.15", "declared_in": ".github/workflows/tests.yml"}]` | django, pydantic, bootstrap, gunicorn, docker, docker-compose, less, django-compressor, whitenoise, psycopg, mysqlclient, pycurl, pyjwt, pyotp, fido2, minismtpd, cronsim, oncalendar, statsd, minio, apprise, jquery, mypy | requirements-dev.txt | `{"command": "/opt/healthchecks/run.sh", "declared_in": "docker/Dockerfile", "port": 8000}` | `{"command": "python manage.py test", "declared_in": ".github/workflows/tests.yml"}` | `{"command": "mypy --strict --show-traceback hc", "declared_in": ".github/workflows/mypy.yml"}` | Healthchecks, a Django service that monitors cron jobs and scheduled tasks through pings and sends alerts when they fail to check in. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | hc/settings.py:224, docker/docker-compose.yml:6, requirements.txt:8 | postgresql | hc/accounts/models.py, hc/api/models.py, hc/logs/models.py, hc/payments/models.py |
|  | database | hc/settings.py:245, docker/Dockerfile:15 | mysql | hc/accounts/models.py, hc/api/models.py, hc/api/apps.py::mariadb_uuid_check |
|  | database | hc/settings.py:210 | sqlite | hc/accounts/models.py, hc/api/models.py, hc/front/views.py::docs_search, hc/front/management/commands/populate_searchdb.py::Command |
| SMTP server | servizio o API | hc/settings.py:324, docker/.env.example:34 |  | hc/lib/emails.py::EmailThread.run, hc/logs/management/commands/sendlogs.py::Command.handle, hc/api/models.py::Channel.send_signal_captcha_alert |
|  | database | hc/settings.py:345, requirements-dev.txt:4, docker/Dockerfile:15 | aws.s3 | hc/lib/s3.py::client, hc/lib/s3.py::get_object, hc/lib/s3.py::put_object, hc/lib/s3.py::_remove_objects, hc/api/management/commands/pruneobjects.py::Command.handle |
| StatsD server | servizio o API | hc/settings.py:353, requirements.txt:14 |  | hc/lib/statsd.py::get_client |
|  | servizio o API | hc/settings.py:395 | prometheus | hc/integrations/prometheus/views.py::metrics |
| Apprise target | servizio o API | hc/settings.py:358, requirements-dev.txt:1 |  | hc/integrations/apprise/transport.py::Apprise.notify |
|  | servizio o API | hc/settings.py:429 | twilio | hc/integrations/call/transport.py::Call.notify, hc/integrations/sms/transport.py::Sms.notify, hc/integrations/whatsapp/transport.py::WhatsApp.notify |
|  | servizio o API | hc/settings.py:361 | discord | hc/integrations/discord/transport.py::Discord.notify, hc/integrations/discord/views.py::add, hc/integrations/discord/views.py::add_complete |
|  | servizio o API | hc/settings.py:365 | github | hc/integrations/github/transport.py::GitHub.notify, hc/integrations/github/client.py, hc/integrations/github/views.py::add |
|  | servizio o API | hc/settings.py:111 | google.chat | hc/integrations/googlechat/transport.py::GoogleChat.notify |
| Gotify | servizio o API | hc/settings.py:112 |  | hc/integrations/gotify/transport.py::Gotify.notify |
|  | servizio o API | hc/settings.py:371 | matrix | hc/integrations/matrix/transport.py::Matrix.notify, hc/integrations/matrix/client.py::join |
|  | servizio o API | hc/settings.py:376 | mattermost | hc/integrations/mattermost/transport.py::Mattermost.notify |
| Microsoft Teams | servizio o API | hc/settings.py:379 |  | hc/integrations/msteamsw/transport.py::MsTeamsWorkflow.notify |
| ntfy | servizio o API | hc/settings.py:117 |  | hc/integrations/ntfy/transport.py::Ntfy.notify |
|  | servizio o API | hc/settings.py:385 | opsgenie | hc/integrations/opsgenie/transport.py::Opsgenie.notify |
|  | servizio o API | hc/settings.py:388 | pagertree | hc/integrations/pagertree/transport.py::PagerTree.notify |
|  | servizio o API | hc/settings.py:391 | pagerduty | hc/integrations/pd/transport.py::PagerDuty.notify, hc/integrations/pd/views.py::add |
|  | servizio o API | hc/settings.py:399 | pushover | hc/integrations/po/transport.py::Pushover.notify, hc/integrations/po/views.py::add |
|  | servizio o API | hc/settings.py:404 | pushbullet | hc/integrations/pushbullet/transport.py::Pushbullet.notify, hc/integrations/pushbullet/views.py::add_complete |
|  | servizio o API | hc/settings.py:408 | rocket-chat | hc/integrations/rocketchat/transport.py::RocketChat.notify |
| Operating system shell | altro | hc/settings.py:411 |  | hc/integrations/shell/transport.py::Shell.notify |
| Signal | servizio o API | hc/settings.py:414 |  | hc/integrations/signal/transport.py::Signal._read_replies |
|  | servizio o API | hc/settings.py:417 | slack | hc/integrations/slack/transport.py::Slack.notify, hc/integrations/slack/views.py::add_complete |
| Spike | servizio o API | hc/settings.py:422 |  | hc/integrations/spike/transport.py::Spike.notify |
|  | servizio o API | hc/settings.py:425 | telegram | hc/integrations/telegram/transport.py::Telegram.send, hc/api/management/commands/settelegramwebhook.py::Command.handle |
|  | servizio o API | hc/settings.py:437 | atlassian.trello | hc/integrations/trello/transport.py::Trello.notify, hc/integrations/trello/views.py::trello_settings |
| VictorOps (Splunk On-Call) | servizio o API | hc/settings.py:441 |  | hc/integrations/victorops/transport.py::VictorOps.notify |
| Webhook receiver | servizio o API | hc/settings.py:444 |  | hc/integrations/webhook/transport.py::Webhook.notify |
| Zulip | servizio o API | hc/settings.py:448 |  | hc/integrations/zulip/transport.py::Zulip.notify |
| Identity-aware reverse proxy | autenticazione | hc/settings.py:161 |  | hc/accounts/middleware.py::CustomHeaderMiddleware |
|  | servizio o API | .github/workflows/tests.yml, .github/workflows/coverage.yml, .github/workflows/mypy.yml, .github/workflows/publish_docker_image.yml | github.actions |  |
|  | altro | .github/workflows/publish_docker_image.yml:19 | docker-hub |  |
|  | servizio o API | .github/workflows/coverage.yml:32 | coveralls |  |

## 9. Entry points

### route

| name | module | method | path | handler | at | literal | note | included_at | dispatcher | prefixes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | GET, POST | /admin/login/ | hc/accounts/views.py::login | hc/urls.py:16 | admin/login/ |  |  |  |  |
|  | . | ANY | /admin/* | hc/urls.py::admin | hc/urls.py:17 | admin/ | Django's admin site; the addresses of its lists and forms come from the registered models |  |  |  |
|  | . | ANY | /health | hc/api/middleware.py::HealthMiddleware | hc/api/middleware.py:12 |  | answered by a middleware, not by the URL configuration |  |  |  |
| hc-add-project | . | POST | /projects/add/ | hc/accounts/views.py::add_project | hc/accounts/urls.py:8 | projects/add/ |  |  |  |  |
| hc-project-settings | . | GET, POST | /projects/<uuid:code>/settings/ | hc/accounts/views.py::project | hc/accounts/urls.py:9 | projects/<uuid:code>/settings/ |  |  |  |  |
| hc-remove-project | . | POST | /projects/<uuid:code>/remove/ | hc/accounts/views.py::remove_project | hc/accounts/urls.py:11 | projects/<uuid:code>/remove/ |  |  |  |  |
| hc-login | . | GET, POST | /accounts/login/ | hc/accounts/views.py::login | hc/accounts/urls.py:13 | accounts/login/ |  |  |  |  |
| hc-login-webauthn | . | GET, POST | /accounts/login/two_factor/ | hc/accounts/views.py::login_webauthn | hc/accounts/urls.py:14 | accounts/login/two_factor/ |  |  |  |  |
| hc-login-totp | . | GET, POST | /accounts/login/two_factor/totp/ | hc/accounts/views.py::login_totp | hc/accounts/urls.py:15 | accounts/login/two_factor/totp/ |  |  |  |  |
| hc-logout | . | POST | /accounts/logout/ | hc/accounts/views.py::logout | hc/accounts/urls.py:16 | accounts/logout/ |  |  |  |  |
|  | . | GET | /accounts/signup/csrf/ | hc/accounts/views.py::signup_csrf | hc/accounts/urls.py:17 | accounts/signup/csrf/ |  |  |  |  |
| hc-signup | . | POST | /accounts/signup/ | hc/accounts/views.py::signup | hc/accounts/urls.py:18 | accounts/signup/ |  |  |  |  |
| hc-login-link-sent | . | GET | /accounts/login_link_sent/ | hc/accounts/views.py::login_link_sent | hc/accounts/urls.py:19 | accounts/login_link_sent/ |  |  |  |  |
| hc-check-token | . | GET, POST | /accounts/check_token/<str:username>/<str:token>/ | hc/accounts/views.py::check_token | hc/accounts/urls.py:21 | accounts/check_token/<str:username>/<str:token>/ |  |  |  |  |
| hc-profile | . | GET, POST | /accounts/profile/ | hc/accounts/views.py::profile | hc/accounts/urls.py:25 | accounts/profile/ |  |  |  |  |
| hc-appearance | . | GET, POST | /accounts/profile/appearance/ | hc/accounts/views.py::appearance | hc/accounts/urls.py:26 | accounts/profile/appearance/ |  |  |  |  |
| hc-notifications | . | GET, POST | /accounts/profile/notifications/ | hc/accounts/views.py::notifications | hc/accounts/urls.py:28 | accounts/profile/notifications/ |  |  |  |  |
| hc-close | . | GET, POST | /accounts/close/ | hc/accounts/views.py::close | hc/accounts/urls.py:30 | accounts/close/ |  |  |  |  |
| hc-unsubscribe-reports | . | GET, POST | /accounts/unsubscribe_reports/<str:signed_username>/ | hc/accounts/views.py::unsubscribe_reports | hc/accounts/urls.py:32 | accounts/unsubscribe_reports/<str:signed_username>/ |  |  |  |  |
| hc-set-password | . | GET, POST | /accounts/set_password/ | hc/accounts/views.py::set_password | hc/accounts/urls.py:36 | accounts/set_password/ |  |  |  |  |
| hc-change-email | . | GET, POST | /accounts/change_email/ | hc/accounts/views.py::change_email | hc/accounts/urls.py:37 | accounts/change_email/ |  |  |  |  |
| hc-change-email-verify | . | GET, POST | /accounts/change_email/<str:signed_payload>/ | hc/accounts/views.py::change_email_verify | hc/accounts/urls.py:39 | accounts/change_email/<str:signed_payload>/ |  |  |  |  |
| hc-add-webauthn | . | GET, POST | /accounts/two_factor/webauthn/ | hc/accounts/views.py::add_webauthn | hc/accounts/urls.py:43 | accounts/two_factor/webauthn/ |  |  |  |  |
| hc-add-totp | . | GET, POST | /accounts/two_factor/totp/ | hc/accounts/views.py::add_totp | hc/accounts/urls.py:44 | accounts/two_factor/totp/ |  |  |  |  |
| hc-remove-totp | . | GET, POST | /accounts/two_factor/totp/remove/ | hc/accounts/views.py::remove_totp | hc/accounts/urls.py:45 | accounts/two_factor/totp/remove/ |  |  |  |  |
| hc-remove-credential | . | GET, POST | /accounts/two_factor/<uuid:code>/remove/ | hc/accounts/views.py::remove_credential | hc/accounts/urls.py:47 | accounts/two_factor/<uuid:code>/remove/ |  |  |  |  |
|  | . | ANY | /ping/<uuid:code> | hc/api/views.py::ping | hc/api/urls.py:75 | ping/<uuid:code> |  |  |  |  |
|  | . | ANY | /ping/<uuid:code>/ | hc/api/views.py::ping | hc/api/urls.py:34 | views.ping |  | hc/api/urls.py:76 |  |  |
|  | . | ANY | /ping/<uuid:code>/fail | hc/api/views.py::ping | hc/api/urls.py:35 | fail |  | hc/api/urls.py:76 |  |  |
|  | . | ANY | /ping/<uuid:code>/start | hc/api/views.py::ping | hc/api/urls.py:36 | start |  | hc/api/urls.py:76 |  |  |
|  | . | ANY | /ping/<uuid:code>/log | hc/api/views.py::ping | hc/api/urls.py:37 | log |  | hc/api/urls.py:76 |  |  |
|  | . | ANY | /ping/<uuid:code>/<int:exitstatus> | hc/api/views.py::ping | hc/api/urls.py:38 | <int:exitstatus> |  | hc/api/urls.py:76 |  |  |
|  | . | ANY | /ping/<slug:ping_key>/<slug:slug> | hc/api/views.py::ping_by_slug | hc/api/urls.py:77 | ping/<slug:ping_key>/<slug:slug> |  |  |  |  |
|  | . | ANY | /ping/<slug:ping_key>/<slug:slug>/fail | hc/api/views.py::ping_by_slug | hc/api/urls.py:42 | fail |  | hc/api/urls.py:78 |  |  |
|  | . | ANY | /ping/<slug:ping_key>/<slug:slug>/start | hc/api/views.py::ping_by_slug | hc/api/urls.py:43 | start |  | hc/api/urls.py:78 |  |  |
|  | . | ANY | /ping/<slug:ping_key>/<slug:slug>/log | hc/api/views.py::ping_by_slug | hc/api/urls.py:44 | log |  | hc/api/urls.py:78 |  |  |
|  | . | ANY | /ping/<slug:ping_key>/<slug:slug>/<int:exitstatus> | hc/api/views.py::ping_by_slug | hc/api/urls.py:45 | <int:exitstatus> |  | hc/api/urls.py:78 |  |  |
|  | . | GET | /api/v3/checks/ | hc/api/views.py::get_checks | hc/api/urls.py:49 | checks/ |  |  | hc/api/views.py::checks | /api/v1/, /api/v2/, /api/v3/ |
|  | . | POST | /api/v3/checks/ | hc/api/views.py::create_check | hc/api/urls.py:49 | checks/ |  |  | hc/api/views.py::checks | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-single | . | GET | /api/v3/checks/<uuid:code> | hc/api/views.py::get_check | hc/api/urls.py:50 | checks/<uuid:code> |  |  | hc/api/views.py::single | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-single | . | POST | /api/v3/checks/<uuid:code> | hc/api/views.py::update_check | hc/api/urls.py:50 | checks/<uuid:code> |  |  | hc/api/views.py::single | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-single | . | DELETE | /api/v3/checks/<uuid:code> | hc/api/views.py::delete_check | hc/api/urls.py:50 | checks/<uuid:code> |  |  | hc/api/views.py::single | /api/v1/, /api/v2/, /api/v3/ |
|  | . | GET | /api/v3/checks/<sha1:unique_key> | hc/api/views.py::get_check_by_unique_key | hc/api/urls.py:51 | checks/<sha1:unique_key> |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-pause | . | POST | /api/v3/checks/<uuid:code>/pause | hc/api/views.py::pause | hc/api/urls.py:52 | checks/<uuid:code>/pause |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-resume | . | POST | /api/v3/checks/<uuid:code>/resume | hc/api/views.py::resume | hc/api/urls.py:53 | checks/<uuid:code>/resume |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-notification-status | . | POST | /api/v3/notifications/<uuid:code>/status | hc/api/views.py::notification_status | hc/api/urls.py:55 | notifications/<uuid:code>/status |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-pings | . | GET | /api/v3/checks/<uuid:code>/pings/ | hc/api/views.py::pings | hc/api/urls.py:59 | checks/<uuid:code>/pings/ |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-ping-body | . | GET | /api/v3/checks/<uuid:code>/pings/<int:n>/body | hc/api/views.py::ping_body | hc/api/urls.py:61 | checks/<uuid:code>/pings/<int:n>/body |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
| hc-api-flips | . | GET | /api/v3/checks/<uuid:code>/flips/ | hc/api/views.py::flips_by_uuid | hc/api/urls.py:65 | checks/<uuid:code>/flips/ |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
|  | . | GET | /api/v3/checks/<sha1:unique_key>/flips/ | hc/api/views.py::flips_by_unique_key | hc/api/urls.py:66 | checks/<sha1:unique_key>/flips/ |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
|  | . | GET | /api/v3/channels/ | hc/api/views.py::channels | hc/api/urls.py:67 | channels/ |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
|  | . | GET | /api/v3/badges/ | hc/api/views.py::badges | hc/api/urls.py:68 | badges/ |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
|  | . | ANY | /api/v3/metrics/ | hc/api/views.py::metrics | hc/api/urls.py:69 | metrics/ |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
|  | . | ANY | /api/v3/status/ | hc/api/views.py::status | hc/api/urls.py:70 | status/ |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
|  | . | ANY | /api/v3/bounces/ | hc/api/views.py::bounces | hc/api/urls.py:71 | bounces/ |  |  |  | /api/v1/, /api/v2/, /api/v3/ |
| hc-badge | . | GET | /badge/<slug:badge_key>/<slug:signature>/<quoted:tag>.<slug:fmt> | hc/api/views.py::badge | hc/api/urls.py:83 | badge/<slug:badge_key>/<slug:signature>/<quoted:tag>.<slug:fmt> |  |  |  |  |
| hc-badge-all | . | GET | /badge/<slug:badge_key>/<slug:signature>.<slug:fmt> | hc/api/views.py::badge | hc/api/urls.py:88 | badge/<slug:badge_key>/<slug:signature>.<slug:fmt> |  |  |  |  |
| hc-badge-check | . | GET | /b/<int:states>/<uuid:badge_key>.<slug:fmt> | hc/api/views.py::check_badge | hc/api/urls.py:94 | b/<int:states>/<uuid:badge_key>.<slug:fmt> |  |  |  |  |
| hc-update-name | . | POST | /checks/<uuid:code>/name/ | hc/front/views.py::update_name | hc/front/urls.py:9 | name/ |  | hc/front/urls.py:57 |  |  |
| hc-details | . | GET | /checks/<uuid:code>/details/ | hc/front/views.py::details | hc/front/urls.py:10 | details/ |  | hc/front/urls.py:57 |  |  |
| hc-filtering-rules | . | POST | /checks/<uuid:code>/filtering_rules/ | hc/front/views.py::filtering_rules | hc/front/urls.py:11 | filtering_rules/ |  | hc/front/urls.py:57 |  |  |
| hc-update-timeout | . | POST | /checks/<uuid:code>/timeout/ | hc/front/views.py::update_timeout | hc/front/urls.py:12 | timeout/ |  | hc/front/urls.py:57 |  |  |
| hc-pause | . | POST | /checks/<uuid:code>/pause/ | hc/front/views.py::pause | hc/front/urls.py:13 | pause/ |  | hc/front/urls.py:57 |  |  |
| hc-resume | . | POST | /checks/<uuid:code>/resume/ | hc/front/views.py::resume | hc/front/urls.py:14 | resume/ |  | hc/front/urls.py:57 |  |  |
| hc-remove-check | . | POST | /checks/<uuid:code>/remove/ | hc/front/views.py::remove_check | hc/front/urls.py:15 | remove/ |  | hc/front/urls.py:57 |  |  |
| hc-clear-events | . | POST | /checks/<uuid:code>/clear_events/ | hc/front/views.py::clear_events | hc/front/urls.py:16 | clear_events/ |  | hc/front/urls.py:57 |  |  |
| hc-log | . | GET | /checks/<uuid:code>/log/ | hc/front/views.py::log | hc/front/urls.py:17 | log/ |  | hc/front/urls.py:57 |  |  |
| hc-log-events | . | GET | /checks/<uuid:code>/log_events/ | hc/front/views.py::log_events | hc/front/urls.py:18 | log_events/ |  | hc/front/urls.py:57 |  |  |
| hc-status-single | . | GET | /checks/<uuid:code>/status/ | hc/front/views.py::status_single | hc/front/urls.py:19 | status/ |  | hc/front/urls.py:57 |  |  |
| hc-last-ping | . | GET | /checks/<uuid:code>/last_ping/ | hc/front/views.py::ping_details | hc/front/urls.py:20 | last_ping/ |  | hc/front/urls.py:57 |  |  |
| hc-transfer | . | GET, POST | /checks/<uuid:code>/transfer/ | hc/front/views.py::transfer | hc/front/urls.py:21 | transfer/ |  | hc/front/urls.py:57 |  |  |
| hc-copy | . | POST | /checks/<uuid:code>/copy/ | hc/front/views.py::copy | hc/front/urls.py:22 | copy/ |  | hc/front/urls.py:57 |  |  |
| hc-switch-channel | . | POST | /checks/<uuid:code>/channels/<uuid:channel_code>/enabled | hc/front/views.py::switch_channel | hc/front/urls.py:24 | channels/<uuid:channel_code>/enabled |  | hc/front/urls.py:57 |  |  |
| hc-ping-details | . | GET | /checks/<uuid:code>/pings/<int:n>/ | hc/front/views.py::ping_details | hc/front/urls.py:28 | pings/<int:n>/ |  | hc/front/urls.py:57 |  |  |
| hc-ping-body | . | GET | /checks/<uuid:code>/pings/<int:n>/body/ | hc/front/views.py::ping_body | hc/front/urls.py:29 | pings/<int:n>/body/ |  | hc/front/urls.py:57 |  |  |
| hc-channel-checks | . | GET | /integrations/<uuid:code>/checks/ | hc/front/views.py::channel_checks | hc/front/urls.py:34 | <uuid:code>/checks/ |  | hc/front/urls.py:59 |  |  |
| hc-channel-name | . | POST | /integrations/<uuid:code>/name/ | hc/front/views.py::update_channel_name | hc/front/urls.py:35 | <uuid:code>/name/ |  | hc/front/urls.py:59 |  |  |
| hc-edit-channel | . | GET, POST | /integrations/<uuid:code>/edit/ | hc/front/views.py::edit_channel | hc/front/urls.py:36 | <uuid:code>/edit/ |  | hc/front/urls.py:59 |  |  |
| hc-channel-test | . | POST | /integrations/<uuid:code>/test/ | hc/front/views.py::send_test_notification | hc/front/urls.py:37 | <uuid:code>/test/ |  | hc/front/urls.py:59 |  |  |
| hc-remove-channel | . | POST | /integrations/<uuid:code>/remove/ | hc/front/views.py::remove_channel | hc/front/urls.py:38 | <uuid:code>/remove/ |  | hc/front/urls.py:59 |  |  |
| hc-badges | . | GET, POST | /projects/<uuid:code>/badges/ | hc/front/views.py::badges | hc/front/urls.py:43 | badges/ |  | hc/front/urls.py:61 |  |  |
| hc-checks | . | GET | /projects/<uuid:code>/checks/ | hc/front/views.py::checks | hc/front/urls.py:44 | checks/ |  | hc/front/urls.py:61 |  |  |
| hc-add-check | . | POST | /projects/<uuid:code>/checks/add/ | hc/front/views.py::add_check | hc/front/urls.py:45 | checks/add/ |  | hc/front/urls.py:61 |  |  |
| hc-status | . | GET | /projects/<uuid:code>/checks/status/ | hc/front/views.py::status | hc/front/urls.py:46 | checks/status/ |  | hc/front/urls.py:61 |  |  |
| hc-channels | . | GET, POST | /projects/<uuid:code>/integrations/ | hc/front/views.py::channels | hc/front/urls.py:47 | integrations/ |  | hc/front/urls.py:61 |  |  |
| hc-index | . | GET | / | hc/front/views.py::index | hc/front/urls.py:52 | views.index |  |  |  |  |
| hc-dashboard | . | GET | /tv/ | hc/front/views.py::dashboard | hc/front/urls.py:53 | tv/ |  |  |  |  |
|  | . | POST | /checks/cron_preview/ | hc/front/views.py::cron_preview | hc/front/urls.py:54 | checks/cron_preview/ |  |  |  |  |
|  | . | POST | /checks/oncalendar_preview/ | hc/front/views.py::oncalendar_preview | hc/front/urls.py:55 | checks/oncalendar_preview/ |  |  |  |  |
|  | . | GET | /checks/validate_schedule/ | hc/front/views.py::validate_schedule | hc/front/urls.py:56 | checks/validate_schedule/ |  |  |  |  |
| hc-uncloak | . | GET | /cloaked/<sha1:unique_key>/ | hc/front/views.py::uncloak | hc/front/urls.py:58 | cloaked/<sha1:unique_key>/ |  |  |  |  |
| hc-projects-menu | . | GET | /projects/menu/ | hc/front/views.py::projects_menu | hc/front/urls.py:60 | projects/menu/ |  |  |  |  |
| hc-docs | . | GET | /docs/ | hc/front/views.py::serve_doc | hc/front/urls.py:62 | docs/ |  |  |  |  |
| hc-docs-cron | . | GET | /docs/cron/ | hc/front/views.py::docs_cron | hc/front/urls.py:63 | docs/cron/ |  |  |  |  |
| hc-docs-search | . | GET | /docs/search/ | hc/front/views.py::docs_search | hc/front/urls.py:64 | docs/search/ |  |  |  |  |
| hc-serve-doc | . | GET | /docs/<slug:doc>/ | hc/front/views.py::serve_doc | hc/front/urls.py:65 | docs/<slug:doc>/ |  |  |  |  |
| hc-contact-vcf | . | GET | /contact.vcf | hc/front/views.py::contact_vcf | hc/front/urls.py:66 | contact.vcf |  |  |  |  |
| hc-p-pricing | . | GET | /projects/<uuid:code>/pricing/ | hc/payments/views.py::pricing | hc/payments/urls.py:8 | projects/<uuid:code>/pricing/ |  |  |  |  |
| hc-pricing | . | GET | /pricing/ | hc/payments/views.py::pricing | hc/payments/urls.py:9 | pricing/ |  |  |  |  |
| hc-billing | . | GET | /accounts/profile/billing/ | hc/payments/views.py::billing | hc/payments/urls.py:10 | accounts/profile/billing/ |  |  |  |  |
| hc-add-apprise | . | GET, POST | /projects/<uuid:code>/add_apprise/ | hc/integrations/apprise/views.py::add | hc/integrations/apprise/urls.py:8 | projects/<uuid:code>/add_apprise/ |  |  |  |  |
| hc-add-call | . | GET, POST | /projects/<uuid:code>/add_call/ | hc/integrations/call/views.py::add | hc/integrations/call/urls.py:8 | projects/<uuid:code>/add_call/ |  |  |  |  |
|  | . | GET | /integrations/add_discord/ | hc/integrations/discord/views.py::add_complete | hc/integrations/discord/urls.py:8 | integrations/add_discord/ |  |  |  |  |
| hc-add-discord | . | GET | /projects/<uuid:code>/add_discord/ | hc/integrations/discord/views.py::add | hc/integrations/discord/urls.py:9 | projects/<uuid:code>/add_discord/ |  |  |  |  |
| hc-verify-email | . | GET | /integrations/<uuid:code>/verify/<slug:token>/ | hc/integrations/email/views.py::verify | hc/integrations/email/urls.py:9 | integrations/<uuid:code>/verify/<slug:token>/ |  |  |  |  |
| hc-unsubscribe-alerts | . | GET, POST | /integrations/<uuid:code>/unsub/<str:signed_token>/ | hc/integrations/email/views.py::unsubscribe | hc/integrations/email/urls.py:14 | integrations/<uuid:code>/unsub/<str:signed_token>/ |  |  |  |  |
| hc-add-email | . | GET, POST | /projects/<uuid:code>/add_email/ | hc/integrations/email/views.py::add | hc/integrations/email/urls.py:18 | projects/<uuid:code>/add_email/ |  |  |  |  |
|  | . | GET | /integrations/add_github/ | hc/integrations/github/views.py::select | hc/integrations/github/urls.py:8 | integrations/add_github/ |  |  |  |  |
| hc-add-github | . | GET | /projects/<uuid:code>/add_github/ | hc/integrations/github/views.py::add | hc/integrations/github/urls.py:9 | projects/<uuid:code>/add_github/ |  |  |  |  |
| hc-add-github-save | . | POST | /projects/<uuid:code>/add_github/save/ | hc/integrations/github/views.py::save | hc/integrations/github/urls.py:11 | projects/<uuid:code>/add_github/save/ |  |  |  |  |
| hc-googlechat-help | . | GET | /integrations/googlechat/ | hc/integrations/googlechat/views.py::help | hc/integrations/googlechat/urls.py:8 | integrations/googlechat/ |  |  |  |  |
| hc-add-googlechat | . | GET, POST | /projects/<uuid:code>/add_googlechat/ | hc/integrations/googlechat/views.py::add | hc/integrations/googlechat/urls.py:9 | projects/<uuid:code>/add_googlechat/ |  |  |  |  |
| hc-add-gotify | . | GET, POST | /projects/<uuid:code>/add_gotify/ | hc/integrations/gotify/views.py::add | hc/integrations/gotify/urls.py:8 | projects/<uuid:code>/add_gotify/ |  |  |  |  |
| hc-add-group | . | GET, POST | /projects/<uuid:code>/add_group/ | hc/integrations/group/views.py::add | hc/integrations/group/urls.py:8 | projects/<uuid:code>/add_group/ |  |  |  |  |
| hc-add-matrix | . | GET, POST | /projects/<uuid:code>/add_matrix/ | hc/integrations/matrix/views.py::add | hc/integrations/matrix/urls.py:8 | projects/<uuid:code>/add_matrix/ |  |  |  |  |
| hc-mattermost-help | . | GET | /integrations/mattermost/ | hc/integrations/mattermost/views.py::mattermost_help | hc/integrations/mattermost/urls.py:8 | integrations/mattermost/ |  |  |  |  |
| hc-add-mattermost | . | GET, POST | /projects/<uuid:code>/add_mattermost/ | hc/integrations/mattermost/views.py::add | hc/integrations/mattermost/urls.py:9 | projects/<uuid:code>/add_mattermost/ |  |  |  |  |
| hc-add-msteams | . | GET, POST | /projects/<uuid:code>/add_msteams/ | hc/integrations/msteamsw/views.py::add_msteams | hc/integrations/msteamsw/urls.py:8 | projects/<uuid:code>/add_msteams/ |  |  |  |  |
| hc-add-ntfy | . | GET, POST | /projects/<uuid:code>/add_ntfy/ | hc/integrations/ntfy/views.py::add | hc/integrations/ntfy/urls.py:8 | projects/<uuid:code>/add_ntfy/ |  |  |  |  |
| hc-add-opsgenie | . | GET, POST | /projects/<uuid:code>/add_opsgenie/ | hc/integrations/opsgenie/views.py::add | hc/integrations/opsgenie/urls.py:8 | projects/<uuid:code>/add_opsgenie/ |  |  |  |  |
| hc-add-pagertree | . | GET, POST | /projects/<uuid:code>/add_pagertree/ | hc/integrations/pagertree/views.py::add | hc/integrations/pagertree/urls.py:8 | projects/<uuid:code>/add_pagertree/ |  |  |  |  |
| hc-add-pd-complete | . | GET | /integrations/add_pagerduty/ | hc/integrations/pd/views.py::add_complete | hc/integrations/pd/urls.py:8 | integrations/add_pagerduty/ |  |  |  |  |
| hc-pagerduty-help | . | GET | /integrations/pagerduty/ | hc/integrations/pd/views.py::pd_help | hc/integrations/pd/urls.py:9 | integrations/pagerduty/ |  |  |  |  |
| hc-add-pd | . | GET, POST | /projects/<uuid:code>/add_pd/ | hc/integrations/pd/views.py::add | hc/integrations/pd/urls.py:10 | projects/<uuid:code>/add_pd/ |  |  |  |  |
| hc-pushover-help | . | GET | /integrations/add_pushover/ | hc/integrations/po/views.py::pushover_help | hc/integrations/po/urls.py:8 | integrations/add_pushover/ |  |  |  |  |
| hc-add-pushover | . | GET, POST | /projects/<uuid:code>/add_pushover/ | hc/integrations/po/views.py::add | hc/integrations/po/urls.py:9 | projects/<uuid:code>/add_pushover/ |  |  |  |  |
| hc-add-prometheus | . | GET | /projects/<uuid:code>/add_prometheus/ | hc/integrations/prometheus/views.py::add_prometheus | hc/integrations/prometheus/urls.py:9 | projects/<uuid:code>/add_prometheus/ |  |  |  |  |
|  | . | ANY | /projects/<uuid:code>/checks/metrics/<slug:key> | hc/integrations/prometheus/views.py::metrics | hc/integrations/prometheus/urls.py:14 | projects/<uuid:code>/checks/metrics/<slug:key> |  |  |  |  |
| hc-metrics | . | ANY | /projects/<uuid:code>/metrics/<slug:key> | hc/integrations/prometheus/views.py::metrics | hc/integrations/prometheus/urls.py:18 | projects/<uuid:code>/metrics/<slug:key> |  |  |  |  |
| hc-auth-metrics | . | ANY | /projects/<uuid:code>/metrics/ | hc/integrations/prometheus/views.py::metrics | hc/integrations/prometheus/urls.py:22 | projects/<uuid:code>/metrics/ |  |  |  |  |
|  | . | GET | /integrations/add_pushbullet/ | hc/integrations/pushbullet/views.py::add_complete | hc/integrations/pushbullet/urls.py:8 | integrations/add_pushbullet/ |  |  |  |  |
| hc-add-pushbullet | . | GET | /projects/<uuid:code>/add_pushbullet/ | hc/integrations/pushbullet/views.py::add | hc/integrations/pushbullet/urls.py:9 | projects/<uuid:code>/add_pushbullet/ |  |  |  |  |
| hc-rocketchat-help | . | GET | /integrations/rocketchat/ | hc/integrations/rocketchat/views.py::rocketchat_help | hc/integrations/rocketchat/urls.py:8 | integrations/rocketchat/ |  |  |  |  |
| hc-add-rocketchat | . | GET, POST | /projects/<uuid:code>/add_rocketchat/ | hc/integrations/rocketchat/views.py::add | hc/integrations/rocketchat/urls.py:9 | projects/<uuid:code>/add_rocketchat/ |  |  |  |  |
| hc-add-shell | . | GET, POST | /projects/<uuid:code>/add_shell/ | hc/integrations/shell/views.py::add | hc/integrations/shell/urls.py:8 | projects/<uuid:code>/add_shell/ |  |  |  |  |
| hc-add-signal | . | GET, POST | /projects/<uuid:code>/add_signal/ | hc/integrations/signal/views.py::add_signal | hc/integrations/signal/urls.py:8 | projects/<uuid:code>/add_signal/ |  |  |  |  |
| hc-signal-captcha | . | GET, POST | /signal_captcha/ | hc/integrations/signal/views.py::signal_captcha | hc/integrations/signal/urls.py:9 | signal_captcha/ |  |  |  |  |
| hc-signal-verify | . | POST | /signal_verify/ | hc/integrations/signal/views.py::verify_signal_number | hc/integrations/signal/urls.py:10 | signal_verify/ |  |  |  |  |
| hc-slack-help | . | GET | /integrations/add_slack/ | hc/integrations/slack/views.py::slack_help | hc/integrations/slack/urls.py:8 | integrations/add_slack/ |  |  |  |  |
|  | . | GET | /integrations/add_slack_btn/ | hc/integrations/slack/views.py::add_complete | hc/integrations/slack/urls.py:9 | integrations/add_slack_btn/ |  |  |  |  |
| hc-add-slack | . | GET, POST | /projects/<uuid:code>/add_slack/ | hc/integrations/slack/views.py::add | hc/integrations/slack/urls.py:10 | projects/<uuid:code>/add_slack/ |  |  |  |  |
| hc-add-slack-btn | . | GET | /projects/<uuid:code>/add_slack_btn/ | hc/integrations/slack/views.py::add_btn | hc/integrations/slack/urls.py:11 | projects/<uuid:code>/add_slack_btn/ |  |  |  |  |
| hc-add-sms | . | GET, POST | /projects/<uuid:code>/add_sms/ | hc/integrations/sms/views.py::add | hc/integrations/sms/urls.py:8 | projects/<uuid:code>/add_sms/ |  |  |  |  |
| hc-add-spike | . | GET, POST | /projects/<uuid:code>/add_spike/ | hc/integrations/spike/views.py::add_spike | hc/integrations/spike/urls.py:8 | projects/<uuid:code>/add_spike/ |  |  |  |  |
| hc-telegram-help | . | GET | /integrations/telegram/ | hc/integrations/telegram/views.py::telegram_help | hc/integrations/telegram/urls.py:8 | integrations/telegram/ |  |  |  |  |
| hc-telegram-webhook | . | POST | /integrations/telegram/bot/ | hc/integrations/telegram/views.py::telegram_bot | hc/integrations/telegram/urls.py:9 | integrations/telegram/bot/ |  |  |  |  |
| hc-add-telegram | . | GET, POST | /integrations/add_telegram/ | hc/integrations/telegram/views.py::add | hc/integrations/telegram/urls.py:10 | integrations/add_telegram/ |  |  |  |  |
| hc-trello-settings | . | POST | /integrations/add_trello/settings/ | hc/integrations/trello/views.py::trello_settings | hc/integrations/trello/urls.py:9 | integrations/add_trello/settings/ |  |  |  |  |
| hc-add-trello | . | GET, POST | /projects/<uuid:code>/add_trello/ | hc/integrations/trello/views.py::add | hc/integrations/trello/urls.py:13 | projects/<uuid:code>/add_trello/ |  |  |  |  |
| hc-add-victorops | . | GET, POST | /projects/<uuid:code>/add_victorops/ | hc/integrations/victorops/views.py::add | hc/integrations/victorops/urls.py:8 | projects/<uuid:code>/add_victorops/ |  |  |  |  |
| hc-add-webhook | . | GET, POST | /projects/<uuid:code>/add_webhook/ | hc/integrations/webhook/views.py::add | hc/integrations/webhook/urls.py:8 | projects/<uuid:code>/add_webhook/ |  |  |  |  |
| hc-add-whatsapp | . | GET, POST | /projects/<uuid:code>/add_whatsapp/ | hc/integrations/whatsapp/views.py::add | hc/integrations/whatsapp/urls.py:8 | projects/<uuid:code>/add_whatsapp/ |  |  |  |  |
| hc-add-zulip | . | GET, POST | /projects/<uuid:code>/add_zulip/ | hc/integrations/zulip/views.py::add | hc/integrations/zulip/urls.py:8 | projects/<uuid:code>/add_zulip/ |  |  |  |  |

### page

| module | template | title | rendered_by | at | route | fragment | includes | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | templates/accounts/login.html | Log In - {{ site_name }} | hc/accounts/views.py::login | hc/accounts/views.py:201 | /accounts/login/ |  |  |  |
| . | templates/accounts/login_link_sent.html | Check Your Email! | hc/accounts/views.py::login_link_sent | hc/accounts/views.py:251 | /accounts/login_link_sent/ |  |  |  |
| . | templates/accounts/check_token_submit.html |  | hc/accounts/views.py::check_token | hc/accounts/views.py:267 | /accounts/check_token/<str:username>/<str:token>/ |  |  |  |
| . | templates/accounts/login_webauthn.html | Two-factor Authentication | hc/accounts/views.py::login_webauthn | hc/accounts/views.py:880 | /accounts/login/two_factor/ |  |  |  |
| . | templates/accounts/login_totp.html | Two-factor Authentication | hc/accounts/views.py::login_totp | hc/accounts/views.py:923 | /accounts/login/two_factor/totp/ |  |  |  |
| . | templates/accounts/signup_result.html |  | hc/accounts/views.py::signup | hc/accounts/views.py:243 | /accounts/signup/ | yes |  |  |
| . | templates/accounts/sudo.html | Enter a Confirmation Code | hc/accounts/decorators.py::require_sudo_mode | hc/accounts/decorators.py:55 | every view behind require_sudo_mode |  |  |  |
| . | templates/try_later.html |  | hc/accounts/decorators.py::require_sudo_mode | hc/accounts/decorators.py:36 | over a rate limit |  |  |  |
| . | templates/accounts/profile.html | Account Settings - {{ site_name }} | hc/accounts/views.py::profile | hc/accounts/views.py:343 | /accounts/profile/ |  |  |  |
| . | templates/accounts/appearance.html | Account Settings - {{ site_name }} | hc/accounts/views.py::appearance | hc/accounts/views.py:943 | /accounts/profile/appearance/ |  |  |  |
| . | templates/accounts/notifications.html | Account Settings - {{ site_name }} | hc/accounts/views.py::notifications | hc/accounts/views.py:574 | /accounts/profile/notifications/ |  |  |  |
| . | templates/accounts/project.html | Project Settings - {{ project }} | hc/accounts/views.py::project | hc/accounts/views.py:542 | /projects/<uuid:code>/settings/ |  |  |  |
| . | templates/accounts/set_password.html | Set a Password | hc/accounts/views.py::set_password | hc/accounts/views.py:598 | /accounts/set_password/ |  |  |  |
| . | templates/accounts/change_email.html | Change Account's Email Address | hc/accounts/views.py::change_email | hc/accounts/views.py:628 | /accounts/change_email/ |  |  |  |
| . | templates/accounts/change_email_instructions.html |  | hc/accounts/views.py::change_email | hc/accounts/views.py:606 | /accounts/change_email/ |  |  |  |
| . | templates/bad_link.html |  | hc/accounts/views.py::change_email_verify | hc/accounts/views.py:635 | /accounts/change_email/<str:signed_payload>/ |  |  |  |
| . | templates/accounts/unsubscribe_submit.html | Unsubscribe | hc/accounts/views.py::unsubscribe_reports | hc/accounts/views.py:671 | /accounts/unsubscribe_reports/<str:signed_username>/ |  |  |  |
| . | templates/accounts/unsubscribed.html | Unsubscribed | hc/accounts/views.py::unsubscribe_reports | hc/accounts/views.py:680 | /accounts/unsubscribe_reports/<str:signed_username>/ |  |  |  |
| . | templates/accounts/close_account.html | Close Account? | hc/accounts/views.py::close | hc/accounts/views.py:705 | /accounts/close/ |  |  |  |
| . | templates/accounts/add_credential.html | Add Security Key | hc/accounts/views.py::add_webauthn | hc/accounts/views.py:751 | /accounts/two_factor/webauthn/ |  |  |  |
| . | templates/accounts/add_totp.html | Set Up Authenticator App | hc/accounts/views.py::add_totp | hc/accounts/views.py:786 | /accounts/two_factor/totp/ |  |  |  |
| . | templates/accounts/remove_totp.html | Disable Authenticator App | hc/accounts/views.py::remove_totp | hc/accounts/views.py:800 | /accounts/two_factor/totp/remove/ |  |  |  |
| . | templates/accounts/remove_credential.html | Remove Security Key? | hc/accounts/views.py::remove_credential | hc/accounts/views.py:825 | /accounts/two_factor/<uuid:code>/remove/ |  |  |  |
| . | templates/front/projects.html | {{ site_name }} | hc/front/views.py::index | hc/front/views.py:420 | / |  |  |  |
| . | templates/front/projects_menu.html |  | hc/front/views.py::projects_menu | hc/front/views.py:438 | /projects/menu/ | yes |  |  |
| . | templates/front/checks.html | {{ num_down\|num_down_title }} | hc/front/views.py::checks | hc/front/views.py:314 | /projects/<uuid:code>/checks/ |  | templates/front/checks_table.html, templates/front/update_name_modal.html, templates/front/update_timeout_modal.html, templates/front/add_check_modal.html |  |
| . | templates/front/cron_preview.html |  | hc/front/views.py::cron_preview | hc/front/views.py:691 | /checks/cron_preview/ | yes |  |  |
| . | templates/front/oncalendar_preview.html |  | hc/front/views.py::oncalendar_preview | hc/front/views.py:721 | /checks/oncalendar_preview/ | yes |  |  |
| . | templates/front/ping_details.html |  | hc/front/views.py::ping_details | hc/front/views.py:810 | /checks/<uuid:code>/pings/<int:n>/ | yes |  |  |
| . | templates/front/ping_details_not_found.html |  | hc/front/views.py::ping_details | hc/front/views.py:766 | /checks/<uuid:code>/last_ping/ | yes |  |  |
| . | templates/front/log.html | Event Log - {{ site_name }} | hc/front/views.py::log | hc/front/views.py:998 | /checks/<uuid:code>/log/ |  |  |  |
| . | templates/front/log_rows.html |  | hc/front/views.py::log_events | hc/front/views.py:1426 | /checks/<uuid:code>/log_events/ | yes |  |  |
| . | templates/front/details.html | {{ check\|down_title }} | hc/front/views.py::details | hc/front/views.py:1049 | /checks/<uuid:code>/details/ |  |  |  |
| . | templates/front/transfer_modal.html |  | hc/front/views.py::transfer | hc/front/views.py:1083 | /checks/<uuid:code>/transfer/ | yes |  |  |
| . | templates/front/badges.html | Status Badges - {{ site_name }} | hc/front/views.py::badges | hc/front/views.py:1209 | /projects/<uuid:code>/badges/ |  |  |  |
| . | templates/front/badges_preview.html |  | hc/front/views.py::badges | hc/front/views.py:1191 | /projects/<uuid:code>/badges/ | yes |  |  |
| . | templates/front/channels.html | Integrations - {{ site_name }} | hc/front/views.py::channels | hc/front/views.py:1285 | /projects/<uuid:code>/integrations/ |  |  |  |
| . | templates/front/channel_checks.html |  | hc/front/views.py::channel_checks | hc/front/views.py:1296 | /integrations/<uuid:code>/checks/ | yes |  |  |
| . | templates/front/dashboard.html | {{ site_name }} | hc/front/views.py::dashboard | hc/front/views.py:442 | /tv/ |  |  |  |
| . | templates/front/docs_single.html | {{ first_line\|striptags }} - {{ site_name }} | hc/front/views.py::serve_doc | hc/front/views.py:497 | /docs/<slug:doc>/ |  |  |  |
| . | templates/front/docs_search.html |  | hc/front/views.py::docs_search | hc/front/views.py:522 | /docs/search/ | yes |  |  |
| . | templates/front/docs_cron.html | Cron Expression Syntax Cheatsheet - {{ site_name }} | hc/front/views.py::docs_cron | hc/front/views.py:526 | /docs/cron/ |  |  |  |
| . | templates/contact.vcf |  | hc/front/views.py::contact_vcf | hc/front/views.py:1443 | /contact.vcf | yes |  |  |
| . | templates/front/signal_captcha.html |  | hc/integrations/signal/views.py::signal_captcha | hc/integrations/signal/views.py:95 | /signal_captcha/ |  |  |  |
| . | templates/front/verify_email_success.html |  | hc/integrations/email/views.py::verify | hc/integrations/email/views.py:80 | /integrations/<uuid:code>/verify/<slug:token>/ |  |  |  |
| . | templates/front/unsubscribe_success.html | Unsubscribed | hc/integrations/email/views.py::unsubscribe | hc/integrations/email/views.py:115 | /integrations/<uuid:code>/unsub/<str:signed_token>/ |  |  |  |
| . | hc/integrations/apprise/templates/add_apprise.html | Apprise Integration for {{ site_name }} | hc/integrations/apprise/views.py::add | hc/integrations/apprise/views.py:36 | /projects/<uuid:code>/add_apprise/ |  |  |  |
| . | hc/integrations/call/templates/add_call.html | Add Phone Call Integration - {{ site_name }} | hc/integrations/call/views.py::add | hc/integrations/call/views.py:41 | /projects/<uuid:code>/add_call/ |  |  |  |
| . | hc/integrations/discord/templates/add_discord.html | Discord Integration for {{ site_name }} | hc/integrations/discord/views.py::add | hc/integrations/discord/views.py:42 | /projects/<uuid:code>/add_discord/ |  |  |  |
| . | hc/integrations/email/templates/email_form.html |  | hc/integrations/email/views.py::email_form | hc/integrations/email/views.py:65 | /projects/<uuid:code>/add_email/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/github/templates/add_github.html |  | hc/integrations/github/views.py::add | hc/integrations/github/views.py:41 | /projects/<uuid:code>/add_github/ |  |  |  |
| . | hc/integrations/github/templates/add_github_form.html |  | hc/integrations/github/views.py::select | hc/integrations/github/views.py:89 | /integrations/add_github/ |  |  |  |
| . | hc/integrations/googlechat/templates/add_googlechat.html | Google Chat Integration for {{ site_name }} | hc/integrations/googlechat/views.py::add | hc/integrations/googlechat/views.py:38 | /projects/<uuid:code>/add_googlechat/ |  |  | /integrations/googlechat/ |
| . | hc/integrations/gotify/templates/gotify_form.html | Gotify Integration for {{ site_name }} | hc/integrations/gotify/views.py::gotify_form | hc/integrations/gotify/views.py:47 | /projects/<uuid:code>/add_gotify/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/group/templates/group_form.html | Group Integration for {{ site_name }} | hc/integrations/group/views.py::group_form | hc/integrations/group/views.py:37 | /projects/<uuid:code>/add_group/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/matrix/templates/add_matrix.html | Matrix Integration for {{ site_name }} | hc/integrations/matrix/views.py::add | hc/integrations/matrix/views.py:47 | /projects/<uuid:code>/add_matrix/ |  |  |  |
| . | hc/integrations/mattermost/templates/add_mattermost.html | Mattermost Integration for {{ site_name }} | hc/integrations/mattermost/views.py::add | hc/integrations/mattermost/views.py:39 | /projects/<uuid:code>/add_mattermost/ |  |  | /integrations/mattermost/ |
| . | hc/integrations/msteamsw/templates/add_msteams.html | Microsoft Teams Integration for {{ site_name }} | hc/integrations/msteamsw/views.py::add_msteams | hc/integrations/msteamsw/views.py:34 | /projects/<uuid:code>/add_msteams/ |  |  |  |
| . | hc/integrations/ntfy/templates/ntfy_form.html | ntfy Integration for {{ site_name }} | hc/integrations/ntfy/views.py::ntfy_form | hc/integrations/ntfy/views.py:40 | /projects/<uuid:code>/add_ntfy/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/opsgenie/templates/add_opsgenie.html | Opsgenie Integration for {{ site_name }} | hc/integrations/opsgenie/views.py::add | hc/integrations/opsgenie/views.py:36 | /projects/<uuid:code>/add_opsgenie/ |  |  |  |
| . | hc/integrations/pagertree/templates/add_pagertree.html | PagerTree Integration for {{ site_name }} | hc/integrations/pagertree/views.py::add | hc/integrations/pagertree/views.py:37 | /projects/<uuid:code>/add_pagertree/ |  |  |  |
| . | hc/integrations/pd/templates/add_pd.html | PagerDuty Integration for {{ site_name }} | hc/integrations/pd/views.py::add | hc/integrations/pd/views.py:57 | /projects/<uuid:code>/add_pd/ |  |  |  |
| . | hc/integrations/pd/templates/add_pd_simple.html | PagerDuty Integration for {{ site_name }} | hc/integrations/pd/views.py::add | hc/integrations/pd/views.py:42 | /projects/<uuid:code>/add_pd/ |  |  | /integrations/pagerduty/ |
| . | hc/integrations/po/templates/add_pushover.html | Pushover Integration for {{ site_name }} | hc/integrations/po/views.py::add | hc/integrations/po/views.py:94 | /projects/<uuid:code>/add_pushover/ |  |  |  |
| . | hc/integrations/po/templates/add_pushover_help.html | Pushover Integration for {{ site_name }} | hc/integrations/po/views.py::pushover_help | hc/integrations/po/views.py:30 | /integrations/add_pushover/ |  |  |  |
| . | hc/integrations/prometheus/templates/add_prometheus.html | Prometheus Integration for {{ site_name }} | hc/integrations/prometheus/views.py::add_prometheus | hc/integrations/prometheus/views.py:34 | /projects/<uuid:code>/add_prometheus/ |  |  |  |
| . | hc/integrations/pushbullet/templates/add_pushbullet.html | Pushbullet Integration for {{ site_name }} | hc/integrations/pushbullet/views.py::add | hc/integrations/pushbullet/views.py:47 | /projects/<uuid:code>/add_pushbullet/ |  |  |  |
| . | hc/integrations/rocketchat/templates/add_rocketchat.html | Rocket.Chat Integration for {{ site_name }} | hc/integrations/rocketchat/views.py::add | hc/integrations/rocketchat/views.py:39 | /projects/<uuid:code>/add_rocketchat/ |  |  | /integrations/rocketchat/ |
| . | hc/integrations/shell/templates/shell_form.html |  | hc/integrations/shell/views.py::shell_form | hc/integrations/shell/views.py:42 | /projects/<uuid:code>/add_shell/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/signal/templates/signal_form.html |  | hc/integrations/signal/views.py::signal_form | hc/integrations/signal/views.py:53 | /projects/<uuid:code>/add_signal/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/signal/templates/signal_result.html |  | hc/integrations/signal/views.py::verify_signal_number | hc/integrations/signal/views.py:103 | /signal_verify/ | yes |  |  |
| . | hc/integrations/slack/templates/add_slack.html | {{ site_name }} Integration for Slack | hc/integrations/slack/views.py::add | hc/integrations/slack/views.py:46 | /projects/<uuid:code>/add_slack/ |  |  |  |
| . | hc/integrations/slack/templates/add_slack_btn.html |  | hc/integrations/slack/views.py::add_btn | hc/integrations/slack/views.py:78 | /projects/<uuid:code>/add_slack_btn/ |  |  | /integrations/add_slack/ |
| . | hc/integrations/sms/templates/sms_form.html |  | hc/integrations/sms/views.py::sms_form | hc/integrations/sms/views.py:50 | /projects/<uuid:code>/add_sms/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/spike/templates/add_spike.html | Spike.sh Integration for {{ site_name }} | hc/integrations/spike/views.py::add_spike | hc/integrations/spike/views.py:34 | /projects/<uuid:code>/add_spike/ |  |  |  |
| . | hc/integrations/telegram/templates/add_telegram.html | Telegram Integration for {{ site_name }} | hc/integrations/telegram/views.py::add | hc/integrations/telegram/views.py:136 | /integrations/add_telegram/ |  |  | /integrations/telegram/ |
| . | hc/integrations/trello/templates/add_trello.html | Trello Integration for {{ site_name }} | hc/integrations/trello/views.py::add | hc/integrations/trello/views.py:59 | /projects/<uuid:code>/add_trello/ |  |  |  |
| . | hc/integrations/trello/templates/trello_settings.html |  | hc/integrations/trello/views.py::trello_settings | hc/integrations/trello/views.py:102 | /integrations/add_trello/settings/ | yes |  |  |
| . | hc/integrations/victorops/templates/add_victorops.html | Splunk On-Call Integration for {{ site_name }} | hc/integrations/victorops/views.py::add | hc/integrations/victorops/views.py:34 | /projects/<uuid:code>/add_victorops/ |  |  |  |
| . | hc/integrations/webhook/templates/webhook_form.html |  | hc/integrations/webhook/views.py::webhook_form | hc/integrations/webhook/views.py:50 | /projects/<uuid:code>/add_webhook/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/whatsapp/templates/whatsapp_form.html |  | hc/integrations/whatsapp/views.py::whatsapp_form | hc/integrations/whatsapp/views.py:48 | /projects/<uuid:code>/add_whatsapp/ |  |  | /integrations/<uuid:code>/edit/ |
| . | hc/integrations/zulip/templates/add_zulip.html | Zulip Integration for {{ site_name }} | hc/integrations/zulip/views.py::add | hc/integrations/zulip/views.py:34 | /projects/<uuid:code>/add_zulip/ |  |  |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Email Me a Link | templates/accounts/login.html | templates/accounts/login.html:59 | POST /accounts/login/ (form #magic-link-form) |  |
| Log In | templates/accounts/login.html | templates/accounts/login.html:107 | POST /accounts/login/ with action=login (form #login-form) |  |
| Sign Up | templates/base.html | templates/base.html:193 | opens the dialog whose button sends POST /accounts/signup/ | static/js/signup.js:45 |
| Log Out | templates/base.html | templates/base.html:179 | POST /accounts/logout/ |  |
| Checks | templates/base.html | templates/base.html:122 | GET /projects/<code>/checks/ |  |
| Integrations | templates/base.html | templates/base.html:127 | GET /projects/<code>/integrations/ |  |
| Badges | templates/base.html | templates/base.html:135 | GET /projects/<code>/badges/ |  |
| Settings | templates/base.html | templates/base.html:139 | GET /projects/<code>/settings/ |  |
| Docs | templates/base.html | templates/base.html:156 | GET /docs/ |  |
| Account Settings | templates/base.html | templates/base.html:174 | GET /accounts/profile/ |  |
| Site Administration | templates/base.html | templates/base.html:167 | GET /admin/ |  |
| All Projects | templates/base.html | templates/base.html:95 | GET / |  |
| New Project… | templates/base.html | templates/base.html:99 | opens the dialog that sends POST /projects/add/ |  |
| Save (new check) | templates/front/add_check_modal.html | templates/front/add_check_modal.html:182 | POST /projects/<code>/checks/add/ |  |
| name of a check (checks list) | templates/front/checks_table.html | static/js/checks.js:5 | opens the name dialog; its form sends POST /checks/<code>/name/ |  |
| Save (name dialog) | templates/front/update_name_modal.html | templates/front/update_name_modal.html:103 | POST /checks/<code>/name/ |  |
| icon of an integration (checks list) | templates/front/checks_table.html | static/js/checks.js:32 | POST /checks/<code>/channels/<code>/enabled |  |
| last ping (checks list) | templates/front/checks_table.html | static/js/checks.js:53 | GET /checks/<code>/last_ping/ into the ping dialog |  |
| Filtering Rules… | templates/front/details.html | templates/front/details.html:119 | opens the dialog that sends POST /checks/<code>/filtering_rules/ |  |
| Usage Examples | templates/front/details.html | templates/front/details.html:125 | opens the dialog with the code samples |  |
| Pause | templates/front/details.html | templates/front/details.html:148 | POST /checks/<code>/pause/ |  |
| (Resume Now) | templates/front/log_status_text.html | templates/front/log_status_text.html:12 | submits #resume-form: POST /checks/<code>/resume/ | static/js/details.js:47 |
| Ping Now! | templates/front/details.html | templates/front/details.html:162 | POST to the ping address of the check | static/js/details.js:57 |
| Change Schedule… | templates/front/details.html | templates/front/details.html:224 | opens the schedule dialog that sends POST /checks/<code>/timeout/ |  |
| ON / OFF (notification method) | templates/front/details.html | templates/front/details.html:252 | POST /checks/<code>/channels/<code>/enabled | static/js/details.js:70 |
| Create a Copy… | templates/front/details.html | templates/front/details.html:285 | opens the dialog that sends POST /checks/<code>/copy/ |  |
| Transfer to Another Project… | templates/front/details.html | templates/front/details.html:293 | GET /checks/<code>/transfer/ into a dialog that sends POST /checks/<code>/transfer/ |  |
| Clear Events | templates/front/details.html | templates/front/details.html:299 | opens the dialog that sends POST /checks/<code>/clear_events/ |  |
| Remove | templates/front/details.html | templates/front/details.html:303 | opens the dialog that sends POST /checks/<code>/remove/ |  |
| Download Original | templates/front/ping_details.html | templates/front/ping_details.html:131 | GET /checks/<code>/pings/<n>/body/ |  |
| event filters | templates/front/log.html | templates/front/log.html:48 | GET /checks/<code>/log_events/ | static/js/log.js:40 |
| badge settings | templates/front/badges.html | templates/front/badges.html:31 | POST /projects/<code>/badges/ and shows the preview | static/js/badges.js:5 |
| {n} of {total} (assigned checks) | templates/front/channels.html | templates/front/channels.html:47 | GET /integrations/<code>/checks/ into a dialog | static/js/channels.js:5 |
| Save Changes (assigned checks) | templates/front/channel_checks.html | templates/front/channel_checks.html:48 | POST /projects/<code>/integrations/ |  |
| Edit / Fix… | templates/front/channels.html | templates/front/channels.html:83 | GET /integrations/<code>/edit/ |  |
| Test! | templates/front/channels.html | templates/front/channels.html:87 | POST /integrations/<code>/test/ |  |
| remove integration | templates/front/channels.html | templates/front/channels.html:100 | opens the dialog that sends POST /integrations/<code>/remove/ | static/js/channels.js:41 |
| Add Integration (30 links, one per integration) | templates/front/channels.html | templates/front/channels.html:132 | GET /projects/<code>/add_<integration>/ (Telegram: /integrations/add_telegram/) |  |
| Save Integration | hc/integrations/email/templates/email_form.html | hc/integrations/email/templates/email_form.html:88 | POST to the page's own address; the same button closes every integration form |  |
| Connect Discord | hc/integrations/discord/templates/add_discord.html | hc/integrations/discord/templates/add_discord.html:21 | opens the authorization page of Discord |  |
| Connect GitHub | hc/integrations/github/templates/add_github.html | hc/integrations/github/templates/add_github.html:15 | opens the authorization page of GitHub |  |
| Connect PagerDuty | hc/integrations/pd/templates/add_pd_simple.html | hc/integrations/pd/templates/add_pd_simple.html:24 | opens the install page of PagerDuty |  |
| Subscribe with Pushover | hc/integrations/po/templates/add_pushover.html | hc/integrations/po/templates/add_pushover.html:80 | POST /projects/<code>/add_pushover/, which redirects to Pushover |  |
| Connect Pushbullet | hc/integrations/pushbullet/templates/add_pushbullet.html | hc/integrations/pushbullet/templates/add_pushbullet.html:22 | opens the authorization page of Pushbullet |  |
| Add to Slack | hc/integrations/slack/templates/add_slack_btn.html | hc/integrations/slack/templates/add_slack_btn.html:24 | opens the authorization page of Slack |  |
| Connect Trello | hc/integrations/trello/templates/add_trello.html | hc/integrations/trello/templates/add_trello.html:20 | opens the authorization page of Trello |  |
| Send Test Message! | hc/integrations/signal/templates/signal_form.html | hc/integrations/signal/templates/signal_form.html:66 | POST /signal_verify/ | hc/integrations/signal/static/js/signal_form.js:9 |
| Submit (Signal CAPTCHA) | templates/front/signal_captcha.html | templates/front/signal_captcha.html:41 | POST /signal_captcha/ |  |
| Create (API or ping key) | templates/accounts/project.html | templates/accounts/project.html:100 | POST /projects/<code>/settings/ with create_key |  |
| Revoke | templates/accounts/project.html | templates/accounts/project.html:98 | opens the dialog that sends POST /projects/<code>/settings/ with revoke_key |  |
| Invite a Team Member | templates/accounts/project.html | templates/accounts/project.html:234 | opens the dialog that sends POST /projects/<code>/settings/ with invite_team_member |  |
| Change Project Name | templates/accounts/project.html | templates/accounts/project.html:67 | opens the dialog that sends POST /projects/<code>/settings/ with set_project_name |  |
| Transfer Project… | templates/accounts/project.html | templates/accounts/project.html:279 | opens the dialog that sends POST /projects/<code>/settings/ with transfer_project |  |
| Accept | templates/accounts/project.html | templates/accounts/project.html:49 | POST /projects/<code>/settings/ with accept_transfer |  |
| Reject | templates/accounts/project.html | templates/accounts/project.html:44 | POST /projects/<code>/settings/ with reject_transfer |  |
| Cancel Transfer | templates/accounts/project.html | templates/accounts/project.html:269 | POST /projects/<code>/settings/ with cancel_transfer |  |
| Remove Project | templates/accounts/project.html | templates/accounts/project.html:306 | opens the dialog that sends POST /projects/<code>/remove/ |  |
| Save Changes (time zone) | templates/accounts/profile.html | templates/accounts/profile.html:308 | POST /accounts/profile/ |  |
| Leave Project | templates/accounts/profile.html | templates/accounts/profile.html:355 | POST /accounts/profile/ with leave_project |  |
| Close Account | templates/accounts/close_account.html | templates/accounts/close_account.html:45 | POST /accounts/close/ |  |
| Save Changes (reports) | templates/accounts/notifications.html | templates/accounts/notifications.html:119 | POST /accounts/profile/notifications/ |  |
| Save Security Key | templates/accounts/add_credential.html | templates/accounts/add_credential.html:73 | POST /accounts/two_factor/webauthn/ |  |

### main

| module | symbol | how |
| --- | --- | --- |
| . | hc/wsgi.py::application | WSGI application started by gunicorn (docker/run.sh:27) |
| . | manage.py | Django command line |
| . | docker/run.sh | command of the container: migrations, then the processes of the instance |
| . | docker/fetchstatus.py | health check of the container |
| . | hc/api/management/commands/sendalerts.py::Command.handle | manage.py sendalerts, a long-lived process |
| . | hc/api/management/commands/sendreports.py::Command.handle | manage.py sendreports, one pass, or a long-lived process with --loop |
| . | hc/api/management/commands/smtpd.py::Command.handle | manage.py smtpd, a long-lived process that listens on the SMTP port |

### command

| name | module | symbol | at |
| --- | --- | --- | --- |
| createsuperuser | . | hc/accounts/management/commands/createsuperuser.py::Command.handle | hc/accounts/management/commands/createsuperuser.py:52 |
| pruneusers | . | hc/accounts/management/commands/pruneusers.py::Command.handle | hc/accounts/management/commands/pruneusers.py:25 |
| senddeletionscheduled | . | hc/accounts/management/commands/senddeletionscheduled.py::Command.handle | hc/accounts/management/commands/senddeletionscheduled.py:69 |
| sendflappingnotices | . | hc/accounts/management/commands/sendflappingnotices.py::Command.handle | hc/accounts/management/commands/sendflappingnotices.py:24 |
| sendinactivitynotices | . | hc/accounts/management/commands/sendinactivitynotices.py::Command.handle | hc/accounts/management/commands/sendinactivitynotices.py:43 |
| pruneobjects | . | hc/api/management/commands/pruneobjects.py::Command.handle | hc/api/management/commands/pruneobjects.py:17 |
| prunepingsslow | . | hc/api/management/commands/prunepingsslow.py::Command.handle | hc/api/management/commands/prunepingsslow.py:17 |
| prunetokenbucket | . | hc/api/management/commands/prunetokenbucket.py::Command.handle | hc/api/management/commands/prunetokenbucket.py:15 |
| sendalerts | . | hc/api/management/commands/sendalerts.py::Command.handle | hc/api/management/commands/sendalerts.py:184 |
| sendreports | . | hc/api/management/commands/sendreports.py::Command.handle | hc/api/management/commands/sendreports.py:100 |
| settelegramwebhook | . | hc/api/management/commands/settelegramwebhook.py::Command.handle | hc/api/management/commands/settelegramwebhook.py:17 |
| smtpd | . | hc/api/management/commands/smtpd.py::Command.handle | hc/api/management/commands/smtpd.py:138 |
| submitchallenge | . | hc/api/management/commands/submitchallenge.py::Command.handle | hc/api/management/commands/submitchallenge.py:23 |
| populate_searchdb | . | hc/front/management/commands/populate_searchdb.py::Command.handle | hc/front/management/commands/populate_searchdb.py:16 |
| pygmentize | . | hc/front/management/commands/pygmentize.py::Command.handle | hc/front/management/commands/pygmentize.py:31 |
| render_docs | . | hc/front/management/commands/render_docs.py::Command.handle | hc/front/management/commands/render_docs.py:14 |
| sendlogs | . | hc/logs/management/commands/sendlogs.py::Command.handle | hc/logs/management/commands/sendlogs.py:17 |

### middleware

| module | symbol | at | runs |
| --- | --- | --- | --- |
| . | hc/api/middleware.py::HealthMiddleware | hc/settings.py:143 | on every request; answers /health itself |
| . | hc/accounts/middleware.py::CustomHeaderMiddleware | hc/settings.py:147 | on every request when REMOTE_USER_HEADER is set; signs the person in |
| . | hc/accounts/middleware.py::TeamAccessMiddleware | hc/settings.py:150 | on every request of a signed-in person; attaches the profile |

### admin

| module | symbol | at | actions |
| --- | --- | --- | --- |
| . | hc/accounts/admin.py::ProfileAdmin | hc/accounts/admin.py:76 | login, send_report, send_nag, remove_totp, schedule_for_deletion, unschedule_for_deletion, delete_user |
| . | hc/accounts/admin.py::ProjectAdmin | hc/accounts/admin.py:258 |  |
| . | hc/accounts/admin.py::HcUserAdmin | hc/accounts/admin.py:304 | activate, deactivate |
| . | hc/accounts/admin.py::CredentialAdmin | hc/accounts/admin.py:349 |  |
| . | hc/api/admin.py::ChecksAdmin | hc/api/admin.py:29 |  |
| . | hc/api/admin.py::PingsAdmin | hc/api/admin.py:133 |  |
| . | hc/api/admin.py::ChannelsAdmin | hc/api/admin.py:193 | disable |
| . | hc/api/admin.py::NotificationsAdmin | hc/api/admin.py:294 |  |
| . | hc/api/admin.py::FlipsAdmin | hc/api/admin.py:323 |  |
| . | hc/logs/admin.py::RecordsAdmin | hc/logs/admin.py:13 |  |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| . | checks past their alert date, and unprocessed status changes | hc/api/management/commands/sendalerts.py::Command.handle | hc/api/management/commands/sendalerts.py:213 | two seconds when idle, in a loop | docker/run.sh:18 |
| . | due reports and reminders | hc/api/management/commands/sendreports.py::Command.handle | hc/api/management/commands/sendreports.py:131 | ten seconds between passes, in a loop, with --loop | docker/run.sh:19 |

### event

| what | at | symbol | runs_in |
| --- | --- | --- | --- |
| ping e-mail received by the SMTP listener | hc/api/management/commands/smtpd.py:117 | hc/api/management/commands/smtpd.py::_process_message |  |
| log record of the hc loggers, or an unhandled request error | hc/logs/__init__.py:12 | hc/logs/__init__.py::Handler.emit |  |
| Tests, on a push or a pull request on master | .github/workflows/tests.yml:3 |  | Github Actions |
| Coverage, on a push or a pull request on master | .github/workflows/coverage.yml:3 |  | Github Actions |
| Mypy, on a push or a pull request on master | .github/workflows/mypy.yml:3 |  | Github Actions |
| Publish Docker image, on a published release or by hand | .github/workflows/publish_docker_image.yml:3 |  | Github Actions |

### check

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | Django system check of the settings | hc/api/apps.py::settings_check | hc/api/apps.py:17 |
| . | Django system check of UUID columns on MariaDB | hc/api/apps.py::mariadb_uuid_check | hc/api/apps.py:85 |

### test

| module | at | runner | files |
| --- | --- | --- | --- |
| . | hc/accounts/tests | django test | 32 |
| . | hc/api/tests | django test | 34 |
| . | hc/front/tests | django test | 41 |
| . | hc/lib/tests | django test | 9 |
| . | hc/logs/tests | django test | 1 |
| . | hc/integrations/apprise/tests | django test | 2 |
| . | hc/integrations/call/tests | django test | 2 |
| . | hc/integrations/discord/tests | django test | 3 |
| . | hc/integrations/email/tests | django test | 5 |
| . | hc/integrations/github/tests | django test | 4 |
| . | hc/integrations/googlechat/tests | django test | 2 |
| . | hc/integrations/gotify/tests | django test | 3 |
| . | hc/integrations/group/tests | django test | 3 |
| . | hc/integrations/matrix/tests | django test | 2 |
| . | hc/integrations/mattermost/tests | django test | 3 |
| . | hc/integrations/msteamsw/tests | django test | 2 |
| . | hc/integrations/ntfy/tests | django test | 3 |
| . | hc/integrations/opsgenie/tests | django test | 2 |
| . | hc/integrations/pagertree/tests | django test | 2 |
| . | hc/integrations/pd/tests | django test | 4 |
| . | hc/integrations/po/tests | django test | 3 |
| . | hc/integrations/prometheus/tests | django test | 2 |
| . | hc/integrations/pushbullet/tests | django test | 3 |
| . | hc/integrations/rocketchat/tests | django test | 2 |
| . | hc/integrations/shell/tests | django test | 3 |
| . | hc/integrations/signal/tests | django test | 5 |
| . | hc/integrations/slack/tests | django test | 5 |
| . | hc/integrations/sms/tests | django test | 3 |
| . | hc/integrations/spike/tests | django test | 2 |
| . | hc/integrations/telegram/tests | django test | 2 |
| . | hc/integrations/trello/tests | django test | 3 |
| . | hc/integrations/victorops/tests | django test | 2 |
| . | hc/integrations/webhook/tests | django test | 3 |
| . | hc/integrations/whatsapp/tests | django test | 3 |
| . | hc/integrations/zulip/tests | django test | 2 |

## 10. Routes and their callers

| module | method | path | caller | handler | built_at | form | sent_at | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | GET | / | templates/base.html:95 | hc/front/views.py::index |  |  |  |  |
| . | GET | / | templates/base.html:105 | hc/front/views.py::index |  |  |  |  |
| . | GET | / | static/js/projects.js:10 | hc/front/views.py::index |  |  |  |  |
| . | GET | /projects/<uuid:code>/checks/ | templates/base.html:122 | hc/front/views.py::checks |  |  |  |  |
| . | GET | /projects/<uuid:code>/checks/ | templates/accounts/profile.html:225 | hc/front/views.py::checks |  |  |  |  |
| . | GET | /projects/<uuid:code>/checks/ | templates/accounts/profile.html:243 | hc/front/views.py::checks |  |  |  |  |
| . | GET | /projects/<uuid:code>/checks/ | templates/admin/profile_list_projects.html:4 | hc/front/views.py::checks |  |  |  |  |
| . | GET | /projects/<uuid:code>/checks/ | templates/front/log.html:10 | hc/front/views.py::checks |  |  |  |  |
| . | GET | /projects/<uuid:code>/checks/ | templates/front/projects.html:24 | hc/front/views.py::checks |  |  |  |  |
| . | GET | /projects/<uuid:code>/checks/ | templates/front/projects_menu.html:3 | hc/front/views.py::checks |  |  |  |  |
| . | GET | /projects/<uuid:code>/checks/ | templates/emails/alert-body-html.html:151 | hc/front/views.py::checks | hc/accounts/models.py:536 |  |  |  |
| . | GET | /projects/<uuid:code>/checks/status/ | static/js/checks.js:283 | hc/front/views.py::status | templates/front/checks_table.html:6 |  |  |  |
| . | GET | /projects/<uuid:code>/integrations/ | templates/base.html:127 | hc/front/views.py::channels |  |  |  |  |
| . | GET | /projects/<uuid:code>/integrations/ | templates/front/details.html:269 | hc/front/views.py::channels |  |  |  |  |
| . | POST | /projects/<uuid:code>/integrations/ | templates/front/channel_checks.html:4 | hc/front/views.py::channels |  | no action: posts to the page the fragment is loaded into |  |  |
| . | GET | /projects/<uuid:code>/badges/ | templates/base.html:135 | hc/front/views.py::badges |  |  |  |  |
| . | POST | /projects/<uuid:code>/badges/ | static/js/badges.js:5 | hc/front/views.py::badges |  |  |  |  |
| . | GET | /badge/<slug:badge_key>/<slug:signature>/<quoted:tag>.<slug:fmt> | static/js/badges.js:13 | hc/api/views.py::badge | hc/front/views.py:1179 |  |  |  |
| . | GET | /projects/<uuid:code>/settings/ | templates/base.html:139 | hc/accounts/views.py::project |  |  |  |  |
| . | GET | /projects/<uuid:code>/settings/ | templates/accounts/profile.html:233 | hc/accounts/views.py::project |  |  |  |  |
| . | GET | /projects/<uuid:code>/settings/ | templates/front/details.html:101 | hc/accounts/views.py::project |  |  |  |  |
| . | GET | /projects/<uuid:code>/settings/ | templates/front/details.html:369 | hc/accounts/views.py::project |  |  |  |  |
| . | POST | /projects/<uuid:code>/settings/ | templates/accounts/project.html:39 | hc/accounts/views.py::project |  | no action |  |  |
| . | POST | /projects/<uuid:code>/settings/ | templates/accounts/project.html:264 | hc/accounts/views.py::project |  | no action |  |  |
| . | POST | /projects/<uuid:code>/settings/ | templates/accounts/project.html:316 | hc/accounts/views.py::project |  | no action |  |  |
| . | POST | /projects/<uuid:code>/settings/ | templates/accounts/project.html:325 | hc/accounts/views.py::project |  | no action |  |  |
| . | POST | /projects/<uuid:code>/settings/ | templates/accounts/project.html:359 | hc/accounts/views.py::project |  | no action |  |  |
| . | POST | /projects/<uuid:code>/settings/ | templates/accounts/project.html:390 | hc/accounts/views.py::project |  | no action |  |  |
| . | POST | /projects/<uuid:code>/settings/ | templates/accounts/project.html:475 | hc/accounts/views.py::project |  | no action |  |  |
| . | POST | /projects/<uuid:code>/settings/ | templates/accounts/project.html:540 | hc/accounts/views.py::project |  | no action |  |  |
| . | POST | /projects/<uuid:code>/remove/ | templates/accounts/project.html:512 | hc/accounts/views.py::remove_project |  |  |  |  |
| . | POST | /projects/add/ | templates/accounts/add_project_modal.html:3 | hc/accounts/views.py::add_project |  |  |  |  |
| . | GET | /projects/menu/ | static/js/projects_menu.js:12 | hc/front/views.py::projects_menu |  |  |  |  |
| . | GET | /projects/<uuid:code>/pricing/ | templates/base.html:148 | hc/payments/views.py::pricing |  |  |  |  |
| . | GET | /pricing/ | templates/base.html:150 | hc/payments/views.py::pricing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | templates/accounts/appearance.html:22 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | templates/accounts/notifications.html:22 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | templates/accounts/profile.html:30 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | templates/accounts/project.html:33 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | templates/front/checks.html:55 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | templates/front/checks.html:190 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | hc/integrations/call/templates/add_call.html:26 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | hc/integrations/sms/templates/sms_form.html:29 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /accounts/profile/billing/ | hc/integrations/whatsapp/templates/whatsapp_form.html:30 | hc/payments/views.py::billing |  |  |  |  |
| . | GET | /docs/ | templates/base.html:156 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/ | templates/front/docs_single.html:25 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | templates/front/docs_nav_item.html:2 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | templates/front/docs_search.html:6 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | templates/front/details.html:107 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | templates/front/details.html:110 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | templates/front/filtering_rules_modal.html:120 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | templates/front/show_usage_modal.html:100 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | templates/accounts/project.html:148 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | templates/accounts/project.html:149 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/<slug:doc>/ | hc/integrations/webhook/templates/webhook_form.html:255 | hc/front/views.py::serve_doc |  |  |  |  |
| . | GET | /docs/cron/ | templates/front/docs_single.html:71 | hc/front/views.py::docs_cron |  |  |  |  |
| . | GET | /docs/cron/ | templates/front/cron_preview.html:6 | hc/front/views.py::docs_cron |  |  |  |  |
| . | GET | /docs/cron/ | templates/front/update_timeout_modal.html:84 | hc/front/views.py::docs_cron |  |  |  |  |
| . | GET | /docs/search/ | static/js/search.js:13 | hc/front/views.py::docs_search |  |  |  |  |
| . | POST | /checks/cron_preview/ | static/js/docs_cron.js:18 | hc/front/views.py::cron_preview |  |  |  |  |
| . | POST | /checks/cron_preview/ | static/js/update-timeout-modal.js:215 | hc/front/views.py::cron_preview |  |  |  |  |
| . | POST | /checks/oncalendar_preview/ | static/js/update-timeout-modal.js:247 | hc/front/views.py::oncalendar_preview |  |  |  |  |
| . | GET | /checks/validate_schedule/ | static/js/add-check-modal.js:86 | hc/front/views.py::validate_schedule |  |  |  |  |
| . | POST | /checks/<uuid:code>/timeout/ | static/js/update-timeout-modal.js:19 | hc/front/views.py::update_timeout |  | the address is the action given to #update-timeout-form, #update-cron-form and #update-oncalendar-form |  |  |
| . | POST | /projects/<uuid:code>/checks/add/ | templates/front/add_check_modal.html:3 | hc/front/views.py::add_check |  |  |  |  |
| . | POST | /checks/<uuid:code>/name/ | templates/front/update_name_modal.html:5 | hc/front/views.py::update_name |  |  |  |  |
| . | POST | /checks/<uuid:code>/name/ | static/js/checks.js:7 | hc/front/views.py::update_name |  | the address is the action given to #update-name-form |  |  |
| . | POST | /checks/<uuid:code>/channels/<uuid:channel_code>/enabled | static/js/checks.js:43 | hc/front/views.py::switch_channel |  |  |  |  |
| . | POST | /checks/<uuid:code>/channels/<uuid:channel_code>/enabled | static/js/details.js:75 | hc/front/views.py::switch_channel | templates/front/details.html:252 |  |  |  |
| . | GET | /checks/<uuid:code>/last_ping/ | static/js/checks.js:58 | hc/front/views.py::ping_details |  |  | static/js/ping_details.js:6 |  |
| . | GET | /checks/<uuid:code>/pings/<int:n>/ | templates/front/details_events.html:6 | hc/front/views.py::ping_details |  |  | static/js/ping_details.js:6 |  |
| . | GET | /checks/<uuid:code>/pings/<int:n>/ | templates/front/log.html:32 | hc/front/views.py::ping_details |  |  | static/js/ping_details.js:6 |  |
| . | GET | /checks/<uuid:code>/pings/<int:n>/body/ | templates/front/ping_details.html:131 | hc/front/views.py::ping_body |  |  |  |  |
| . | GET | /checks/<uuid:code>/log/ | static/js/checks.js:61 | hc/front/views.py::log |  |  |  |  |
| . | GET | /checks/<uuid:code>/log/ | templates/front/details_events.html:7 | hc/front/views.py::log |  |  |  |  |
| . | GET | /checks/<uuid:code>/log_events/ | static/js/log.js:40 | hc/front/views.py::log_events | templates/front/log.html:33 |  |  |  |
| . | GET | /checks/<uuid:code>/log_events/ | static/js/log.js:103 | hc/front/views.py::log_events | templates/front/log.html:33 |  |  |  |
| . | POST | /checks/<uuid:code>/pause/ | static/js/checks.js:245 | hc/front/views.py::pause | static/js/checks.js:243 |  |  |  |
| . | POST | /checks/<uuid:code>/pause/ | templates/front/details.html:142 | hc/front/views.py::pause |  |  |  |  |
| . | POST | /checks/<uuid:code>/resume/ | templates/front/details.html:340 | hc/front/views.py::resume |  |  |  |  |
| . | GET | /checks/<uuid:code>/details/ | templates/front/checks_table.html:127 | hc/front/views.py::details |  |  |  |  |
| . | GET | /checks/<uuid:code>/details/ | templates/front/log.html:12 | hc/front/views.py::details |  |  |  |  |
| . | GET | /checks/<uuid:code>/status/ | static/js/details.js:91 | hc/front/views.py::status_single | templates/front/details.html:309 |  |  |  |
| . | POST | /checks/<uuid:code>/filtering_rules/ | templates/front/filtering_rules_modal.html:6 | hc/front/views.py::filtering_rules |  |  |  |  |
| . | POST | /checks/<uuid:code>/remove/ | templates/front/remove_check_modal.html:3 | hc/front/views.py::remove_check |  |  |  |  |
| . | POST | /checks/<uuid:code>/clear_events/ | templates/front/clear_events_modal.html:3 | hc/front/views.py::clear_events |  |  |  |  |
| . | POST | /checks/<uuid:code>/copy/ | templates/front/copy_modal.html:3 | hc/front/views.py::copy |  |  |  |  |
| . | GET | /checks/<uuid:code>/transfer/ | static/js/details.js:159 | hc/front/views.py::transfer | templates/front/details.html:291 |  |  |  |
| . | POST | /checks/<uuid:code>/transfer/ | templates/front/transfer_modal.html:5 | hc/front/views.py::transfer |  |  |  |  |
| . | GET | /cloaked/<sha1:unique_key>/ | templates/emails/alert-body-html.html:12 | hc/front/views.py::uncloak | hc/api/models.py:275 |  |  |  |
| . | GET | /cloaked/<sha1:unique_key>/ | templates/emails/alert-body-html.html:130 | hc/front/views.py::uncloak | hc/api/models.py:275 |  |  |  |
| . | GET | /cloaked/<sha1:unique_key>/ | templates/emails/alert-body-html.html:136 | hc/front/views.py::uncloak | hc/api/models.py:275 |  |  |  |
| . | GET | /cloaked/<sha1:unique_key>/ | templates/emails/flapping-notice-body-html.html:7 | hc/front/views.py::uncloak | hc/api/models.py:275 |  |  |  |
| . | GET | /cloaked/<sha1:unique_key>/ | templates/emails/nag-summary-html.html:53 | hc/front/views.py::uncloak | hc/api/models.py:275 |  |  |  |
| . | POST | /ping/<uuid:code> | static/js/details.js:59 | hc/api/views.py::ping | templates/front/details.html:163 |  |  | or /ping/<ping key>/<slug> when the project shows slugs; the address starts with PING_ENDPOINT |
| . | GET | /api/v3/checks/ | templates/front/dashboard.html:206 | hc/api/views.py::get_checks |  |  |  |  |
| . | GET | /health | docker/fetchstatus.py:17 | hc/api/middleware.py::HealthMiddleware |  |  |  |  |
| . | POST | /api/v3/notifications/<uuid:code>/status | hc/api/models.py:1353 | hc/api/views.py::notification_status |  |  |  | the address given to Twilio as StatusCallback |
| . | GET | /integrations/<uuid:code>/checks/ | static/js/channels.js:5 | hc/front/views.py::channel_checks | templates/front/channels.html:47 |  |  |  |
| . | GET | /integrations/<uuid:code>/edit/ | templates/front/channels.html:83 | hc/front/views.py::edit_channel |  |  |  |  |
| . | GET | /integrations/<uuid:code>/edit/ | templates/front/channels.html:578 | hc/front/views.py::edit_channel |  |  |  |  |
| . | GET | /integrations/<uuid:code>/edit/ | templates/front/channels.html:580 | hc/front/views.py::edit_channel |  |  |  |  |
| . | POST | /integrations/<uuid:code>/test/ | templates/front/channels.html:87 | hc/front/views.py::send_test_notification |  |  |  |  |
| . | POST | /integrations/<uuid:code>/remove/ | static/js/channels.js:41 | hc/front/views.py::remove_channel | templates/front/channels.html:100 | the address is the action given to #remove-channel-form |  |  |
| . | POST | /integrations/<uuid:code>/name/ | templates/front/channels.html:499 | hc/front/views.py::update_channel_name |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_email/ | templates/front/channels.html:132 | hc/integrations/email/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_webhook/ | templates/front/channels.html:142 | hc/integrations/webhook/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_apprise/ | templates/front/channels.html:153 | hc/integrations/apprise/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_discord/ | templates/front/channels.html:164 | hc/integrations/discord/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_github/ | templates/front/channels.html:173 | hc/integrations/github/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_googlechat/ | templates/front/channels.html:181 | hc/integrations/googlechat/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_gotify/ | templates/front/channels.html:188 | hc/integrations/gotify/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_group/ | templates/front/channels.html:195 | hc/integrations/group/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_matrix/ | templates/front/channels.html:205 | hc/integrations/matrix/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_mattermost/ | templates/front/channels.html:216 | hc/integrations/mattermost/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_msteams/ | templates/front/channels.html:227 | hc/integrations/msteamsw/views.py::add_msteams |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_ntfy/ | templates/front/channels.html:237 | hc/integrations/ntfy/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_opsgenie/ | templates/front/channels.html:247 | hc/integrations/opsgenie/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_pd/ | templates/front/channels.html:258 | hc/integrations/pd/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_pagertree/ | templates/front/channels.html:269 | hc/integrations/pagertree/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_call/ | templates/front/channels.html:280 | hc/integrations/call/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_prometheus/ | templates/front/channels.html:291 | hc/integrations/prometheus/views.py::add_prometheus |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_pushbullet/ | templates/front/channels.html:302 | hc/integrations/pushbullet/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_pushover/ | templates/front/channels.html:313 | hc/integrations/po/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_rocketchat/ | templates/front/channels.html:324 | hc/integrations/rocketchat/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_shell/ | templates/front/channels.html:335 | hc/integrations/shell/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_signal/ | templates/front/channels.html:346 | hc/integrations/signal/views.py::add_signal |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_slack_btn/ | templates/front/channels.html:358 | hc/integrations/slack/views.py::add_btn |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_slack/ | templates/front/channels.html:360 | hc/integrations/slack/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_sms/ | templates/front/channels.html:372 | hc/integrations/sms/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_spike/ | templates/front/channels.html:383 | hc/integrations/spike/views.py::add_spike |  |  |  |  |
| . | GET | /integrations/add_telegram/ | templates/front/channels.html:394 | hc/integrations/telegram/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_trello/ | templates/front/channels.html:405 | hc/integrations/trello/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_victorops/ | templates/front/channels.html:416 | hc/integrations/victorops/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_whatsapp/ | templates/front/channels.html:427 | hc/integrations/whatsapp/views.py::add |  |  |  |  |
| . | GET | /projects/<uuid:code>/add_zulip/ | templates/front/channels.html:438 | hc/integrations/zulip/views.py::add |  |  |  |  |
| . | POST | /projects/<uuid:code>/add_apprise/ | hc/integrations/apprise/templates/add_apprise.html:21 | hc/integrations/apprise/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_call/ | hc/integrations/call/templates/add_call.html:33 | hc/integrations/call/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_email/ | hc/integrations/email/templates/email_form.html:29 | hc/integrations/email/views.py::add |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/email/templates/email_form.html:29 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_github/save/ | hc/integrations/github/templates/add_github_form.html:12 | hc/integrations/github/views.py::save |  |  |  |  |
| . | POST | /projects/<uuid:code>/add_googlechat/ | hc/integrations/googlechat/templates/add_googlechat.html:104 | hc/integrations/googlechat/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_gotify/ | hc/integrations/gotify/templates/gotify_form.html:65 | hc/integrations/gotify/views.py::add |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/gotify/templates/gotify_form.html:65 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_group/ | hc/integrations/group/templates/group_form.html:15 | hc/integrations/group/views.py::add |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/group/templates/group_form.html:15 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_matrix/ | hc/integrations/matrix/templates/add_matrix.html:99 | hc/integrations/matrix/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_mattermost/ | hc/integrations/mattermost/templates/add_mattermost.html:124 | hc/integrations/mattermost/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_msteams/ | hc/integrations/msteamsw/templates/add_msteams.html:81 | hc/integrations/msteamsw/views.py::add_msteams |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_ntfy/ | hc/integrations/ntfy/templates/ntfy_form.html:21 | hc/integrations/ntfy/views.py::add |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/ntfy/templates/ntfy_form.html:21 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_opsgenie/ | hc/integrations/opsgenie/templates/add_opsgenie.html:87 | hc/integrations/opsgenie/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_pagertree/ | hc/integrations/pagertree/templates/add_pagertree.html:75 | hc/integrations/pagertree/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_pd/ | hc/integrations/pd/templates/add_pd.html:66 | hc/integrations/pd/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_pushover/ | hc/integrations/po/templates/add_pushover.html:22 | hc/integrations/po/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_rocketchat/ | hc/integrations/rocketchat/templates/add_rocketchat.html:137 | hc/integrations/rocketchat/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_shell/ | hc/integrations/shell/templates/shell_form.html:28 | hc/integrations/shell/views.py::add |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/shell/templates/shell_form.html:28 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_signal/ | hc/integrations/signal/templates/signal_form.html:22 | hc/integrations/signal/views.py::add_signal |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/signal/templates/signal_form.html:22 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /signal_verify/ | hc/integrations/signal/static/js/signal_form.js:14 | hc/integrations/signal/views.py::verify_signal_number | hc/integrations/signal/templates/signal_form.html:65 |  |  |  |
| . | POST | /signal_captcha/ | templates/front/signal_captcha.html:20 | hc/integrations/signal/views.py::signal_captcha |  | no action |  |  |
| . | GET | /signal_captcha/ | hc/api/models.py:1092 | hc/integrations/signal/views.py::signal_captcha |  |  |  | link in the e-mail to the administrators |
| . | POST | /projects/<uuid:code>/add_slack/ | hc/integrations/slack/templates/add_slack.html:46 | hc/integrations/slack/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_sms/ | hc/integrations/sms/templates/sms_form.html:35 | hc/integrations/sms/views.py::add |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/sms/templates/sms_form.html:35 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_spike/ | hc/integrations/spike/templates/add_spike.html:83 | hc/integrations/spike/views.py::add_spike |  | no action |  |  |
| . | POST | /integrations/add_telegram/ | hc/integrations/telegram/templates/add_telegram.html:32 | hc/integrations/telegram/views.py::add |  | no action |  |  |
| . | GET | /integrations/add_telegram/ | hc/integrations/telegram/templates/telegram_invite.html:5 | hc/integrations/telegram/views.py::add |  |  |  | link in the message of the bot |
| . | POST | /integrations/telegram/bot/ | hc/api/management/commands/settelegramwebhook.py:22 | hc/integrations/telegram/views.py::telegram_bot |  |  |  | the address given to Telegram as the webhook of the bot |
| . | POST | /integrations/add_trello/settings/ | hc/integrations/trello/static/js/add_trello.js:17 | hc/integrations/trello/views.py::trello_settings |  |  |  |  |
| . | POST | /projects/<uuid:code>/add_trello/ | hc/integrations/trello/templates/trello_settings.html:5 | hc/integrations/trello/views.py::add |  | no action: posts to the page the fragment is loaded into |  |  |
| . | GET | /projects/<uuid:code>/add_trello/ | hc/integrations/trello/views.py:41 | hc/integrations/trello/views.py::add |  |  |  | the return address given to Trello |
| . | POST | /projects/<uuid:code>/add_victorops/ | hc/integrations/victorops/templates/add_victorops.html:59 | hc/integrations/victorops/views.py::add |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_webhook/ | hc/integrations/webhook/templates/webhook_form.html:35 | hc/integrations/webhook/views.py::add |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/webhook/templates/webhook_form.html:35 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_whatsapp/ | hc/integrations/whatsapp/templates/whatsapp_form.html:36 | hc/integrations/whatsapp/views.py::add |  | no action |  |  |
| . | POST | /integrations/<uuid:code>/edit/ | hc/integrations/whatsapp/templates/whatsapp_form.html:36 | hc/front/views.py::edit_channel |  | no action |  |  |
| . | POST | /projects/<uuid:code>/add_zulip/ | hc/integrations/zulip/templates/add_zulip.html:123 | hc/integrations/zulip/views.py::add |  | no action |  |  |
| . | GET | /integrations/add_discord/ | hc/integrations/discord/views.py:33 | hc/integrations/discord/views.py::add_complete |  |  |  | the redirect address given to Discord |
| . | GET | /integrations/add_pagerduty/ | hc/integrations/pd/views.py:35 | hc/integrations/pd/views.py::add_complete |  |  |  | the redirect address given to PagerDuty |
| . | GET | /projects/<uuid:code>/add_pushover/ | hc/integrations/po/views.py:42 | hc/integrations/po/views.py::add |  |  |  | the success address given to Pushover |
| . | GET | /projects/<uuid:code>/integrations/ | hc/integrations/po/views.py:41 | hc/front/views.py::channels |  |  |  | the failure address given to Pushover |
| . | GET | /integrations/add_pushbullet/ | hc/integrations/pushbullet/views.py:34 | hc/integrations/pushbullet/views.py::add_complete |  |  |  | the redirect address given to Pushbullet |
| . | GET | /projects/<uuid:code>/metrics/ | hc/integrations/prometheus/templates/add_prometheus.html:67 | hc/integrations/prometheus/views.py::metrics | hc/accounts/models.py:539 |  |  | the address shown for the configuration of Prometheus |
| . | GET | /projects/<uuid:code>/metrics/<slug:key> | hc/integrations/prometheus/templates/add_prometheus.html:54 | hc/integrations/prometheus/views.py::metrics |  |  |  | the address shown for the configuration of Prometheus |
| . | GET | /contact.vcf | hc/integrations/call/templates/add_call.html:18 | hc/front/views.py::contact_vcf |  |  |  |  |
| . | GET | /contact.vcf | hc/integrations/sms/templates/sms_form.html:21 | hc/front/views.py::contact_vcf |  |  |  |  |
| . | GET | /integrations/<uuid:code>/verify/<slug:token>/ | hc/api/models.py:1079 | hc/integrations/email/views.py::verify |  |  |  | link in an e-mail |
| . | GET | /integrations/<uuid:code>/unsub/<str:signed_token>/ | hc/api/models.py:1086 | hc/integrations/email/views.py::unsubscribe |  |  |  | link in an e-mail, and POST as the one-click header |
| . | POST | /integrations/<uuid:code>/unsub/<str:signed_token>/ | templates/accounts/unsubscribe_submit.html:8 | hc/integrations/email/views.py::unsubscribe |  | no action |  |  |
| . | POST | /accounts/unsubscribe_reports/<str:signed_username>/ | templates/accounts/unsubscribe_submit.html:8 | hc/accounts/views.py::unsubscribe_reports |  | no action |  |  |
| . | GET | /accounts/unsubscribe_reports/<str:signed_username>/ | hc/accounts/models.py:234 | hc/accounts/views.py::unsubscribe_reports |  |  |  | link in a report, and POST as the one-click header |
| . | GET | /accounts/profile/notifications/ | hc/accounts/models.py:242 | hc/accounts/views.py::notifications |  |  |  | link in a report |
| . | GET | /accounts/check_token/<str:username>/<str:token>/ | hc/accounts/models.py:149 | hc/accounts/views.py::check_token |  |  |  | link in an e-mail |
| . | GET | /accounts/check_token/<str:username>/<str:token>/ | hc/accounts/models.py:178 | hc/accounts/views.py::check_token |  |  |  | link in an e-mail |
| . | POST | /accounts/check_token/<str:username>/<str:token>/ | templates/accounts/check_token_submit.html:42 | hc/accounts/views.py::check_token |  | no action |  |  |
| . | GET | /accounts/change_email/<str:signed_payload>/ | hc/accounts/models.py:167 | hc/accounts/views.py::change_email_verify |  |  |  | link in an e-mail |
| . | GET | /accounts/profile/ | templates/base.html:174 | hc/accounts/views.py::profile |  |  |  |  |
| . | GET | /accounts/profile/ | templates/accounts/appearance.html:19 | hc/accounts/views.py::profile |  |  |  |  |
| . | GET | /accounts/profile/ | templates/accounts/notifications.html:19 | hc/accounts/views.py::profile |  |  |  |  |
| . | GET | /accounts/profile/ | templates/accounts/profile.html:27 | hc/accounts/views.py::profile |  |  |  |  |
| . | GET | /accounts/profile/ | templates/accounts/profile.html:303 | hc/accounts/views.py::profile |  |  |  |  |
| . | GET | /accounts/profile/ | templates/accounts/close_account.html:39 | hc/accounts/views.py::profile |  |  |  |  |
| . | GET | /accounts/profile/ | templates/accounts/remove_credential.html:27 | hc/accounts/views.py::profile |  |  |  |  |
| . | GET | /accounts/profile/ | templates/accounts/remove_totp.html:27 | hc/accounts/views.py::profile |  |  |  |  |
| . | POST | /accounts/profile/ | templates/accounts/profile.html:280 | hc/accounts/views.py::profile |  | no action |  |  |
| . | POST | /accounts/profile/ | templates/accounts/profile.html:332 | hc/accounts/views.py::profile |  | no action |  |  |
| . | GET | /accounts/profile/appearance/ | templates/accounts/appearance.html:20 | hc/accounts/views.py::appearance |  |  |  |  |
| . | GET | /accounts/profile/appearance/ | templates/accounts/notifications.html:20 | hc/accounts/views.py::appearance |  |  |  |  |
| . | GET | /accounts/profile/appearance/ | templates/accounts/profile.html:28 | hc/accounts/views.py::appearance |  |  |  |  |
| . | POST | /accounts/profile/appearance/ | templates/accounts/appearance.html:31 | hc/accounts/views.py::appearance |  | no action |  |  |
| . | GET | /accounts/profile/notifications/ | templates/accounts/appearance.html:24 | hc/accounts/views.py::notifications |  |  |  |  |
| . | GET | /accounts/profile/notifications/ | templates/accounts/notifications.html:24 | hc/accounts/views.py::notifications |  |  |  |  |
| . | GET | /accounts/profile/notifications/ | templates/accounts/profile.html:32 | hc/accounts/views.py::notifications |  |  |  |  |
| . | POST | /accounts/profile/notifications/ | templates/accounts/notifications.html:31 | hc/accounts/views.py::notifications |  | no action |  |  |
| . | GET | /accounts/change_email/ | templates/accounts/profile.html:47 | hc/accounts/views.py::change_email |  |  |  |  |
| . | POST | /accounts/change_email/ | templates/accounts/change_email.html:31 | hc/accounts/views.py::change_email |  | no action |  |  |
| . | GET | /accounts/set_password/ | templates/accounts/profile.html:55 | hc/accounts/views.py::set_password |  |  |  |  |
| . | GET | /accounts/set_password/ | templates/accounts/profile.html:62 | hc/accounts/views.py::set_password |  |  |  |  |
| . | POST | /accounts/set_password/ | templates/accounts/set_password.html:15 | hc/accounts/views.py::set_password |  | no action |  |  |
| . | GET | /accounts/two_factor/<uuid:code>/remove/ | templates/accounts/profile.html:96 | hc/accounts/views.py::remove_credential |  |  |  |  |
| . | POST | /accounts/two_factor/<uuid:code>/remove/ | templates/accounts/remove_credential.html:6 | hc/accounts/views.py::remove_credential |  | no action |  |  |
| . | GET | /accounts/two_factor/totp/remove/ | templates/accounts/profile.html:119 | hc/accounts/views.py::remove_totp |  |  |  |  |
| . | POST | /accounts/two_factor/totp/remove/ | templates/accounts/remove_totp.html:6 | hc/accounts/views.py::remove_totp |  | no action |  |  |
| . | GET | /accounts/two_factor/totp/ | templates/accounts/profile.html:168 | hc/accounts/views.py::add_totp |  |  |  |  |
| . | POST | /accounts/two_factor/totp/ | templates/accounts/add_totp.html:7 | hc/accounts/views.py::add_totp |  | no action |  |  |
| . | GET | /accounts/two_factor/webauthn/ | templates/accounts/profile.html:175 | hc/accounts/views.py::add_webauthn |  |  |  |  |
| . | POST | /accounts/two_factor/webauthn/ | templates/accounts/add_credential.html:7 | hc/accounts/views.py::add_webauthn |  | no action |  |  |
| . | GET | /accounts/close/ | templates/accounts/profile.html:323 | hc/accounts/views.py::close |  |  |  |  |
| . | POST | /accounts/close/ | templates/accounts/close_account.html:7 | hc/accounts/views.py::close |  | no action |  |  |
| . | POST | /accounts/logout/ | templates/base.html:177 | hc/accounts/views.py::logout |  |  |  |  |
| . | GET | /accounts/login/ | templates/base.html:186 | hc/accounts/views.py::login |  |  |  |  |
| . | GET | /accounts/login/ | templates/accounts/login.html:9 | hc/accounts/views.py::login |  |  |  |  |
| . | GET | /accounts/login/ | hc/integrations/googlechat/templates/add_googlechat.html:28 | hc/accounts/views.py::login |  |  |  |  |
| . | GET | /accounts/login/ | hc/integrations/mattermost/templates/add_mattermost.html:33 | hc/accounts/views.py::login |  |  |  |  |
| . | GET | /accounts/login/ | hc/integrations/pd/templates/add_pd_simple.html:41 | hc/accounts/views.py::login |  |  |  |  |
| . | GET | /accounts/login/ | hc/integrations/po/templates/add_pushover_help.html:32 | hc/accounts/views.py::login |  |  |  |  |
| . | GET | /accounts/login/ | hc/integrations/rocketchat/templates/add_rocketchat.html:33 | hc/accounts/views.py::login |  |  |  |  |
| . | GET | /accounts/login/ | hc/integrations/slack/templates/add_slack_btn.html:40 | hc/accounts/views.py::login |  |  |  |  |
| . | POST | /accounts/login/ | templates/accounts/login.html:35 | hc/accounts/views.py::login |  | no action |  |  |
| . | POST | /accounts/login/ | templates/accounts/login.html:73 | hc/accounts/views.py::login |  | no action |  |  |
| . | GET | /accounts/login/two_factor/totp/ | templates/accounts/login_webauthn.html:21 | hc/accounts/views.py::login_totp | hc/accounts/views.py:874 |  |  |  |
| . | POST | /accounts/login/two_factor/totp/ | templates/accounts/login_totp.html:7 | hc/accounts/views.py::login_totp |  | no action |  |  |
| . | POST | /accounts/login/two_factor/ | templates/accounts/login_webauthn.html:7 | hc/accounts/views.py::login_webauthn |  | no action |  |  |
| . | GET | /accounts/signup/csrf/ | static/js/signup.js:24 | hc/accounts/views.py::signup_csrf |  |  |  |  |
| . | POST | /accounts/signup/ | static/js/signup.js:31 | hc/accounts/views.py::signup |  |  |  |  |
| . | GET | /admin/* | templates/base.html:167 | hc/urls.py::admin |  |  |  |  |
| . | GET | /admin/* | templates/admin/base_site.html:11 | hc/urls.py::admin |  |  |  |  |
| . | GET | /admin/* | hc/logs/management/commands/sendlogs.py:21 | hc/urls.py::admin |  |  |  | link in the e-mail to the administrators |

## 11. Calls to external services

| method | to | what | caller |
| --- | --- | --- | --- |
|  | SMTP server | every e-mail to a user, on a thread or inline, up to three tries | hc/lib/emails.py:25 |
|  | SMTP server | e-mail to the administrators with the count of new log records | hc/logs/management/commands/sendlogs.py:28 |
|  | SMTP server | e-mail to the administrators with a Signal rate limit challenge | hc/api/models.py:1104 |
|  | aws.s3 | read of a ping body | hc/lib/s3.py:87 |
|  | aws.s3 | write of a ping body over 100 bytes | hc/lib/s3.py:109 |
|  | aws.s3 | list of the old bodies of a check | hc/lib/s3.py:127 |
|  | aws.s3 | removal of the old bodies of a check | hc/lib/s3.py:133 |
|  | aws.s3 | list of the bodies of a check that no longer exists | hc/api/management/commands/pruneobjects.py:37 |
|  | aws.s3 | removal of those bodies | hc/api/management/commands/pruneobjects.py:41 |
|  | StatsD server | UDP client of the counters and timings | hc/lib/statsd.py:39 |
|  | Apprise target | notification through the Apprise library | hc/integrations/apprise/transport.py:34 |
| POST | twilio | https://api.twilio.com/2010-04-01/Accounts/{account}/Calls.json | hc/integrations/call/transport.py:65 |
| POST | twilio | https://api.twilio.com/2010-04-01/Accounts/{account}/Messages.json | hc/integrations/sms/transport.py:75 |
| POST | twilio | https://api.twilio.com/2010-04-01/Accounts/{account}/Messages.json, to a whatsapp: address | hc/integrations/whatsapp/transport.py:91 |
| POST | discord | stored webhook address with /slack | hc/integrations/discord/transport.py:23 |
| POST | discord | https://discordapp.com/api/oauth2/token | hc/integrations/discord/views.py:69 |
| POST | github | https://api.github.com/repos/{repo}/issues | hc/integrations/github/transport.py:56 |
| POST | github | https://github.com/login/oauth/access_token | hc/integrations/github/client.py:34 |
| GET | github | https://api.github.com/user/installations | hc/integrations/github/client.py:57 |
| GET | github | https://api.github.com/user/installations/{id}/repositories | hc/integrations/github/client.py:100 |
| POST | github | https://api.github.com/app/installations/{id}/access_tokens | hc/integrations/github/client.py:128 |
| POST | google.chat | stored webhook address | hc/integrations/googlechat/transport.py:77 |
| POST | Gotify | {server}/message with the application token | hc/integrations/gotify/transport.py:44 |
| PUT | matrix | {homeserver}/_matrix/client/v3/rooms/{room}/send/m.room.message/{id} | hc/integrations/matrix/transport.py:40 |
| POST | matrix | {homeserver}/_matrix/client/v3/join/{alias} | hc/integrations/matrix/client.py:33 |
| POST | mattermost | stored webhook address | hc/integrations/mattermost/transport.py:16 |
| POST | Microsoft Teams | stored workflow address | hc/integrations/msteamsw/transport.py:114 |
| POST | ntfy | stored server address, with a token when there is one | hc/integrations/ntfy/transport.py:55 |
| POST | opsgenie | https://api.opsgenie.com/v2/alerts or the EU address, and its /close | hc/integrations/opsgenie/transport.py:75 |
| POST | pagertree | stored webhook address | hc/integrations/pagertree/transport.py:32 |
| POST | pagerduty | https://events.pagerduty.com/generic/2010-04-15/create_event.json | hc/integrations/pd/transport.py:51 |
| POST | pushover | https://api.pushover.net/1/receipts/cancel_by_tag/{tag}.json | hc/integrations/po/transport.py:71 |
| POST | pushover | https://api.pushover.net/1/messages.json | hc/integrations/po/transport.py:101 |
| POST | pushbullet | https://api.pushbullet.com/v2/pushes | hc/integrations/pushbullet/transport.py:23 |
| POST | pushbullet | https://api.pushbullet.com/oauth2/token | hc/integrations/pushbullet/views.py:77 |
| POST | rocket-chat | stored webhook address | hc/integrations/rocketchat/transport.py:65 |
|  | Operating system shell | the command the user configured | hc/integrations/shell/transport.py:44 |
|  | Signal | JSON-RPC request over the socket of signal-cli | hc/integrations/signal/transport.py:137 |
| POST | slack | stored webhook address | hc/integrations/slack/transport.py:126 |
| POST | slack | https://slack.com/api/oauth.v2.access | hc/integrations/slack/views.py:103 |
| POST | Spike | stored webhook address | hc/integrations/spike/transport.py:29 |
| POST | telegram | https://api.telegram.org/bot{token}/sendMessage | hc/integrations/telegram/transport.py:65 |
| POST | telegram | https://api.telegram.org/bot{token}/setWebhook | hc/api/management/commands/settelegramwebhook.py:27 |
| POST | atlassian.trello | https://api.trello.com/1/cards | hc/integrations/trello/transport.py:32 |
| GET | atlassian.trello | https://api.trello.com/1/members/me/boards | hc/integrations/trello/views.py:93 |
| POST | VictorOps (Splunk On-Call) | stored REST endpoint address | hc/integrations/victorops/transport.py:38 |
|  | Webhook receiver | request with the method, address, headers and body the user defined | hc/integrations/webhook/transport.py:96 |
| POST | Zulip | {site}/api/v1/messages | hc/integrations/zulip/transport.py:53 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| database/auth_user | relational table of Django's own User model | hc/settings.py:95 | entità | hc/accounts/views.py::_make_user, hc/accounts/views.py::check_token, hc/accounts/views.py::set_password, hc/accounts/views.py::close, hc/accounts/management/commands/createsuperuser.py::Command.handle, hc/accounts/management/commands/pruneusers.py::Command.handle, hc/accounts/admin.py::HcUserAdmin | hc/accounts/backends.py::EmailBackend.authenticate, hc/accounts/backends.py::CustomHeaderBackend.authenticate, hc/accounts/forms.py::EmailLoginForm.clean_identity, hc/accounts/views.py::signup, hc/accounts/views.py::project, hc/accounts/views.py::login_webauthn, hc/accounts/views.py::login_totp, hc/accounts/views.py::unsubscribe_reports |  |
| database/accounts_profile | relational table | hc/accounts/models.py:83 | entità | hc/accounts/models.py::ProfileManager.for_user, hc/accounts/models.py::Profile.prepare_token, hc/accounts/models.py::Profile.authorize_sms, hc/accounts/models.py::Profile.authorize_call, hc/accounts/models.py::Profile.update_next_nag_date, hc/accounts/models.py::Profile.schedule_for_deletion, hc/accounts/views.py::_make_user, hc/accounts/views.py::check_token, hc/accounts/views.py::profile, hc/accounts/views.py::notifications, hc/accounts/views.py::appearance, hc/accounts/views.py::set_password, hc/accounts/views.py::add_totp, hc/accounts/views.py::remove_totp, hc/accounts/views.py::unsubscribe_reports, hc/front/views.py::checks, hc/front/views.py::_refresh_last_active_date, hc/api/views.py::bounces, hc/api/management/commands/sendreports.py::Command.handle_one_report, hc/api/management/commands/sendreports.py::Command.handle_one_nag, hc/accounts/management/commands/sendinactivitynotices.py::Command.handle, hc/accounts/admin.py::ProfileAdmin | hc/accounts/middleware.py::TeamAccessMiddleware, hc/accounts/backends.py::ProfileBackend.authenticate, hc/api/views.py::pings, hc/api/views.py::ping_body, hc/integrations/email/transport.py::Email.notify, hc/api/management/commands/sendreports.py::Command.handle_one_report, hc/api/management/commands/sendreports.py::Command.handle_one_nag, hc/accounts/management/commands/senddeletionscheduled.py::Command.handle, hc/accounts/management/commands/sendinactivitynotices.py::Command.handle, hc/accounts/management/commands/pruneusers.py::Command.handle |  |
| database/accounts_project | relational table | hc/accounts/models.py:449 | entità | hc/accounts/views.py::_make_user, hc/accounts/views.py::add_project, hc/accounts/views.py::project, hc/accounts/views.py::remove_project, hc/front/views.py::checks, hc/front/views.py::details | hc/accounts/models.py::ProjectManager.for_api_key, hc/accounts/models.py::Profile.projects, hc/front/views.py::_get_project_for_user, hc/api/views.py::ping_by_slug, hc/accounts/views.py::project |  |
| database/accounts_member | relational table | hc/accounts/models.py:607 | entità | hc/accounts/models.py::Project.invite, hc/accounts/views.py::project, hc/accounts/views.py::profile | hc/accounts/models.py::Profile.project_ids, hc/accounts/models.py::Project.update_next_nag_dates, hc/front/views.py::_get_check_for_user, hc/front/views.py::_get_channel_for_user, hc/front/views.py::_get_project_for_user, hc/accounts/views.py::project, hc/accounts/management/commands/sendinactivitynotices.py |  |
| database/accounts_credential | relational table | hc/accounts/models.py:633 | entità | hc/accounts/views.py::add_webauthn, hc/accounts/views.py::remove_credential | hc/accounts/views.py::_check_2fa, hc/accounts/views.py::login_webauthn, hc/accounts/views.py::add_webauthn |  |
| database/api_check | relational table | hc/api/models.py:192 | entità | hc/api/models.py::Check.ping, hc/api/models.py::Check.rename_and_delete, hc/api/views.py::_update, hc/api/views.py::pause, hc/api/views.py::resume, hc/api/views.py::ping_by_slug, hc/front/views.py::add_check, hc/front/views.py::update_name, hc/front/views.py::filtering_rules, hc/front/views.py::update_timeout, hc/front/views.py::pause, hc/front/views.py::resume, hc/front/views.py::clear_events, hc/front/views.py::transfer, hc/front/views.py::copy, hc/accounts/views.py::_make_user, hc/api/management/commands/sendalerts.py::Command.handle_going_down | hc/api/views.py::ping, hc/api/views.py::ping_by_slug, hc/api/views.py::get_checks, hc/api/views.py::get_check, hc/api/views.py::badge, hc/api/views.py::check_badge, hc/api/views.py::badges, hc/api/management/commands/smtpd.py::_process_message, hc/api/management/commands/sendalerts.py::Command.handle_going_down, hc/api/management/commands/pruneobjects.py::Command.handle, hc/api/management/commands/prunepingsslow.py::Command.handle, hc/accounts/management/commands/sendflappingnotices.py::Command.handle, hc/accounts/models.py::Profile.send_report, hc/front/views.py::checks, hc/front/views.py::status, hc/front/views.py::_get_project_summary, hc/front/views.py::details, hc/integrations/prometheus/views.py::metrics |  |
| database/api_ping | relational table | hc/api/models.py:688 | entità | hc/api/models.py::Check.ping, hc/api/models.py::Check.prune, hc/front/views.py::clear_events | hc/api/views.py::pings, hc/api/views.py::ping_body, hc/api/views.py::metrics, hc/front/views.py::ping_details, hc/front/views.py::ping_body, hc/front/views.py::_get_events, hc/api/transports.py::Transport.last_ping, hc/accounts/management/commands/sendinactivitynotices.py::Command.handle |  |
| database/api_flip | relational table; a row with no processing date is a message of the alert queue | hc/api/models.py:1361 | entità | hc/api/models.py::Check.create_flip, hc/api/models.py::Check.prune, hc/front/views.py::clear_events, hc/api/management/commands/sendalerts.py::Command.handle_going_down, hc/api/management/commands/sendalerts.py::Command | hc/api/management/commands/sendalerts.py::Command, hc/api/models.py::Check.downtimes_by_boundary, hc/api/views.py::flips, hc/api/views.py::metrics, hc/front/views.py::_get_events, hc/accounts/management/commands/sendflappingnotices.py::Command.handle |  |
| database/api_channel | relational table, with a many-to-many table to checks | hc/api/models.py:1018 | entità | hc/api/models.py::Channel.notify, hc/api/models.py::Channel.update_telegram_id, hc/api/models.py::Channel.assign_all_checks, hc/api/models.py::Check.assign_all_channels, hc/api/views.py::_update, hc/api/views.py::notification_status, hc/api/views.py::bounces, hc/accounts/views.py::_make_user, hc/front/views.py::switch_channel, hc/front/views.py::channels, hc/front/views.py::update_channel_name, hc/front/views.py::remove_channel, hc/front/views.py::copy, hc/integrations/apprise/views.py::add, hc/integrations/call/views.py::add, hc/integrations/discord/views.py::add_complete, hc/integrations/email/views.py::email_form, hc/integrations/email/views.py::verify, hc/integrations/email/views.py::unsubscribe, hc/integrations/github/views.py::save, hc/integrations/googlechat/views.py::add, hc/integrations/gotify/views.py::gotify_form, hc/integrations/group/views.py::group_form, hc/integrations/matrix/views.py::add, hc/integrations/mattermost/views.py::add, hc/integrations/msteamsw/views.py::add_msteams, hc/integrations/ntfy/views.py::ntfy_form, hc/integrations/opsgenie/views.py::add, hc/integrations/pagertree/views.py::add, hc/integrations/pd/views.py::add, hc/integrations/pd/views.py::add_complete, hc/integrations/po/views.py::add, hc/integrations/pushbullet/views.py::add_complete, hc/integrations/rocketchat/views.py::add, hc/integrations/shell/views.py::shell_form, hc/integrations/signal/views.py::signal_form, hc/integrations/slack/views.py::add, hc/integrations/slack/views.py::add_complete, hc/integrations/sms/views.py::sms_form, hc/integrations/spike/views.py::add_spike, hc/integrations/telegram/views.py::add, hc/integrations/trello/views.py::add, hc/integrations/victorops/views.py::add, hc/integrations/webhook/views.py::webhook_form, hc/integrations/whatsapp/views.py::whatsapp_form, hc/integrations/zulip/views.py::add | hc/api/models.py::Flip.select_channels, hc/api/models.py::Channel.group_channels, hc/api/views.py::channels, hc/api/views.py::_update, hc/front/views.py::_get_channel_for_user, hc/front/views.py::channels, hc/front/views.py::details, hc/integrations/email/views.py::verify, hc/integrations/email/views.py::unsubscribe, hc/accounts/models.py::Project.have_channel_issues |  |
| database/api_notification | relational table | hc/api/models.py:1339 | entità | hc/api/models.py::Channel.notify, hc/api/models.py::Check.prune, hc/api/views.py::notification_status, hc/api/views.py::bounces, hc/front/views.py::clear_events, hc/front/views.py::send_test_notification | hc/api/views.py::notification_status, hc/api/views.py::bounces, hc/api/views.py::metrics, hc/front/views.py::_get_events |  |
| database/api_tokenbucket | relational table | hc/api/models.py:1437 | entità | hc/api/models.py::TokenBucket.authorize, hc/api/management/commands/prunetokenbucket.py::Command.handle | hc/api/models.py::TokenBucket.authorize, hc/api/models.py::TokenBucket.s3_is_healthy | `{"writes": ["hc/accounts/forms.py::SignupForm.clean_identity", "hc/accounts/forms.py::EmailLoginForm.clean_identity", "hc/accounts/forms.py::PasswordLoginForm.clean", "hc/accounts/decorators.py::require_sudo_mode", "hc/accounts/views.py::project", "hc/accounts/views.py::login_totp", "hc/integrations/telegram/transport.py::Telegram.notify", "hc/integrations/signal/transport.py::Signal.notify", "hc/integrations/signal/views.py::verify_signal_number", "hc/integrations/po/transport.py::Pushover.notify", "hc/integrations/ntfy/transport.py::Ntfy.notify"]}` |
| database/logs_record | relational table | hc/logs/models.py:18 | entità | hc/logs/__init__.py::Handler.emit | hc/logs/management/commands/sendlogs.py::Command.handle, hc/logs/admin.py::RecordsAdmin |  |
| database/payments_subscription | relational table | hc/payments/models.py:7 | entità |  | hc/accounts/views.py::close, hc/accounts/management/commands/sendinactivitynotices.py::Command.handle, hc/accounts/admin.py::ProfileAdmin |  |
| database/django_session | relational table of Django's sessions | hc/settings.py:98 | entità | hc/accounts/views.py::_check_2fa, hc/accounts/views.py::logout, hc/accounts/views.py::login_webauthn, hc/accounts/views.py::login_totp, hc/accounts/views.py::add_webauthn, hc/accounts/views.py::add_totp, hc/accounts/views.py::close, hc/accounts/decorators.py::require_sudo_mode, hc/accounts/middleware.py::CustomHeaderMiddleware, hc/accounts/admin.py::ProfileAdmin.login, hc/front/views.py::checks, hc/integrations/discord/views.py::add, hc/integrations/github/views.py::add, hc/integrations/github/views.py::select, hc/integrations/pd/views.py::add, hc/integrations/po/views.py::add, hc/integrations/pushbullet/views.py::add, hc/integrations/slack/views.py::add_btn | hc/accounts/views.py::login_webauthn, hc/accounts/views.py::login_totp, hc/accounts/views.py::profile, hc/accounts/decorators.py::_session_unsign, hc/front/views.py::index, hc/integrations/discord/views.py::add_complete, hc/integrations/github/views.py::select, hc/integrations/github/views.py::save, hc/integrations/pd/views.py::add_complete, hc/integrations/po/views.py::add, hc/integrations/pushbullet/views.py::add_complete, hc/integrations/slack/views.py::add_complete |  |
| cookies/auto-login | browser cookie for five minutes: the sign-in link was asked for from this browser | hc/accounts/views.py:152 | entità | hc/accounts/views.py::_set_autologin_cookie | hc/accounts/views.py::check_token |  |
| object storage/<check code>/<n> | S3 object with the body of one ping | hc/lib/s3.py:105 | database | hc/lib/s3.py::put_object, hc/lib/s3.py::_remove_objects, hc/api/management/commands/pruneobjects.py::Command.handle | hc/lib/s3.py::get_object |  |
| files/search.db | tracked SQLite file with a full text table | hc/front/views.py:517, hc/front/management/commands/populate_searchdb.py:17 | filesystem | hc/front/management/commands/populate_searchdb.py::Command.handle | hc/front/views.py::docs_search |  |
| files/templates/docs | rendered documentation fragments | hc/front/views.py:482 | filesystem | hc/front/management/commands/render_docs.py::Command.handle | hc/front/views.py::serve_doc, hc/front/management/commands/populate_searchdb.py::Command.handle |  |
| files/static-collected | collected static files | hc/settings.py:290 | filesystem | docker/Dockerfile | hc/settings.py |  |

## 13. Configuration

| declared_in | key | reads | used_by |
| --- | --- | --- | --- |
| docker/.env.example:72 | SECRET_KEY | hc/settings.py:69 | hc/accounts/models.py::Project._make_api_key, hc/api/models.py::Channel.make_token |
|  | METRICS_KEY | hc/settings.py:70 | hc/api/views.py::metrics |
| docker/.env.example:30 | DEBUG | hc/settings.py:71 |  |
| docker/.env.example:33 | DEFAULT_FROM_EMAIL | hc/settings.py:72 | hc/lib/emails.py::make_message |
|  | SUPPORT_EMAIL | hc/settings.py:73 |  |
|  | USE_PAYMENTS | hc/settings.py:74 |  |
| docker/.env.example:53 | REGISTRATION_OPEN | hc/settings.py:75 | hc/accounts/views.py::signup |
| docker/.env.example:15 | ADMINS | hc/settings.py:76 |  |
|  | SECURE_PROXY_SSL_HEADER | hc/settings.py:79 |  |
| docker/Dockerfile:54 | USE_GZIP_MIDDLEWARE | hc/settings.py:153 |  |
| docker/.env.example:56 | REMOTE_USER_HEADER | hc/settings.py:161 | hc/accounts/middleware.py::CustomHeaderMiddleware |
| docker/.env.example:18, .github/workflows/tests.yml:55 | DB | hc/settings.py:221, hc/settings.py:242 |  |
| docker/.env.example:20 | DB_HOST | hc/settings.py:225, hc/settings.py:246 |  |
| docker/.env.example:23 | DB_PORT | hc/settings.py:226, hc/settings.py:247 |  |
| docker/.env.example:21 | DB_NAME | hc/settings.py:211, hc/settings.py:227, hc/settings.py:248, docker/docker-compose.yml:10 |  |
| docker/.env.example:26, .github/workflows/tests.yml:56 | DB_USER | hc/settings.py:228, hc/settings.py:249 |  |
| docker/.env.example:22, .github/workflows/tests.yml:57 | DB_PASSWORD | hc/settings.py:229, hc/settings.py:250, docker/docker-compose.yml:11 |  |
| docker/.env.example:19 | DB_CONN_MAX_AGE | hc/settings.py:230 |  |
| docker/.env.example:24 | DB_SSLMODE | hc/settings.py:234 |  |
| docker/.env.example:25 | DB_TARGET_SESSION_ATTRS | hc/settings.py:236 |  |
| docker/.env.example:78 | SITE_ROOT | hc/settings.py:267 | hc/urls.py, hc/lib/urls.py |
| docker/.env.example:76 | SITE_NAME | hc/settings.py:268 | hc/front/context_processors.py::branding |
| docker/.env.example:74 | SITE_LOGO_URL | hc/settings.py:269 | hc/front/context_processors.py::branding |
|  | MASTER_BADGE_LABEL | hc/settings.py:270 | hc/api/views.py::badge |
| docker/.env.example:51 | PING_ENDPOINT | hc/settings.py:271 |  |
| docker/.env.example:49 | PING_EMAIL_DOMAIN | hc/settings.py:272 |  |
| docker/.env.example:47 | PING_BODY_LIMIT | hc/settings.py:273 | hc/api/views.py::ping |
|  | ALLOWED_HOSTS | hc/settings.py:281 |  |
| docker/.env.example:39 | EMAIL_USE_VERIFICATION | hc/settings.py:317 | hc/integrations/email/views.py::email_form |
|  | EMAIL_MAIL_FROM_TMPL | hc/settings.py:318 | hc/lib/emails.py::make_message |
| docker/.env.example:34 | EMAIL_HOST | hc/settings.py:321, hc/settings.py:326 |  |
| docker/.env.example:37 | EMAIL_PORT | hc/settings.py:327 |  |
| docker/.env.example:38 | EMAIL_USE_TLS | hc/settings.py:328 |  |
|  | EMAIL_USE_SSL | hc/settings.py:329 |  |
| docker/.env.example:36 | EMAIL_HOST_USER | hc/settings.py:330 |  |
| docker/.env.example:35 | EMAIL_HOST_PASSWORD | hc/settings.py:331 |  |
| docker/.env.example:59 | RP_ID | hc/settings.py:339 | hc/accounts/views.py::add_webauthn, hc/accounts/views.py::login_webauthn |
| docker/.env.example:62 | S3_ACCESS_KEY | hc/settings.py:343 | hc/lib/s3.py::client |
| docker/.env.example:66 | S3_SECRET_KEY | hc/settings.py:344 | hc/lib/s3.py::client |
| docker/.env.example:64 | S3_ENDPOINT | hc/settings.py:345 | hc/lib/s3.py::client |
| docker/.env.example:65 | S3_REGION | hc/settings.py:346 | hc/lib/s3.py::client |
| docker/.env.example:63 | S3_BUCKET | hc/settings.py:347 | hc/api/models.py::Check.ping, hc/lib/s3.py::get_object |
| docker/.env.example:67 | S3_TIMEOUT | hc/settings.py:348 | hc/lib/s3.py::client |
| docker/.env.example:68 | S3_SECURE | hc/settings.py:349 | hc/lib/s3.py::client |
|  | STATSD_HOST | hc/settings.py:353 | hc/lib/statsd.py::get_client |
| docker/.env.example:83 | APPRISE_ENABLED | hc/settings.py:358 |  |
| docker/.env.example:84 | DISCORD_CLIENT_ID | hc/settings.py:361 |  |
| docker/.env.example:85 | DISCORD_CLIENT_SECRET | hc/settings.py:362 |  |
| docker/.env.example:86 | GITHUB_CLIENT_ID | hc/settings.py:365 |  |
| docker/.env.example:87 | GITHUB_CLIENT_SECRET | hc/settings.py:366 |  |
| docker/.env.example:88 | GITHUB_PRIVATE_KEY | hc/settings.py:367 |  |
| docker/.env.example:89 | GITHUB_PUBLIC_LINK | hc/settings.py:368 |  |
| docker/.env.example:91 | MATRIX_HOMESERVER | hc/settings.py:371 |  |
| docker/.env.example:92 | MATRIX_USER_ID | hc/settings.py:372 |  |
| docker/.env.example:90 | MATRIX_ACCESS_TOKEN | hc/settings.py:373 |  |
| docker/.env.example:93 | MATTERMOST_ENABLED | hc/settings.py:376 |  |
| docker/.env.example:94 | MSTEAMS_ENABLED | hc/settings.py:379 |  |
| docker/.env.example:95 | NTFY_SH_TOKEN | hc/settings.py:382 |  |
| docker/.env.example:96 | OPSGENIE_ENABLED | hc/settings.py:385 |  |
| docker/.env.example:97 | PAGERTREE_ENABLED | hc/settings.py:388 |  |
| docker/.env.example:99 | PD_ENABLED | hc/settings.py:391 |  |
| docker/.env.example:98 | PD_APP_ID | hc/settings.py:392 |  |
| docker/.env.example:100 | PROMETHEUS_ENABLED | hc/settings.py:395 |  |
| docker/.env.example:103 | PUSHOVER_API_TOKEN | hc/settings.py:398 |  |
| docker/.env.example:106 | PUSHOVER_SUBSCRIPTION_URL | hc/settings.py:399 |  |
| docker/.env.example:105 | PUSHOVER_EMERGENCY_RETRY_DELAY | hc/settings.py:400 |  |
| docker/.env.example:104 | PUSHOVER_EMERGENCY_EXPIRATION | hc/settings.py:401 |  |
| docker/.env.example:101 | PUSHBULLET_CLIENT_ID | hc/settings.py:404 |  |
| docker/.env.example:102 | PUSHBULLET_CLIENT_SECRET | hc/settings.py:405 |  |
| docker/.env.example:107 | ROCKETCHAT_ENABLED | hc/settings.py:408 |  |
| docker/.env.example:108 | SHELL_ENABLED | hc/settings.py:411 |  |
| docker/.env.example:109 | SIGNAL_CLI_SOCKET | hc/settings.py:414 |  |
| docker/.env.example:110 | SLACK_CLIENT_ID | hc/settings.py:417 |  |
| docker/.env.example:111 | SLACK_CLIENT_SECRET | hc/settings.py:418 |  |
| docker/.env.example:112 | SLACK_ENABLED | hc/settings.py:419 |  |
| docker/.env.example:113 | SPIKE_ENABLED | hc/settings.py:422 |  |
| docker/.env.example:114 | TELEGRAM_BOT_NAME | hc/settings.py:425 |  |
| docker/.env.example:115 | TELEGRAM_TOKEN | hc/settings.py:426 |  |
| docker/.env.example:117 | TWILIO_ACCOUNT | hc/settings.py:429 |  |
| docker/.env.example:118 | TWILIO_AUTH | hc/settings.py:430 |  |
| docker/.env.example:119 | TWILIO_FROM | hc/settings.py:431 |  |
| docker/.env.example:120 | TWILIO_MESSAGING_SERVICE_SID | hc/settings.py:432 |  |
| docker/.env.example:121 | TWILIO_USE_WHATSAPP | hc/settings.py:433 |  |
| docker/.env.example:124 | WHATSAPP_DOWN_CONTENT_SID | hc/settings.py:434 |  |
| docker/.env.example:125 | WHATSAPP_UP_CONTENT_SID | hc/settings.py:435 |  |
| docker/.env.example:116 | TRELLO_APP_KEY | hc/settings.py:438 |  |
| docker/.env.example:122 | VICTOROPS_ENABLED | hc/settings.py:441 |  |
| docker/.env.example:123 | WEBHOOKS_ENABLED | hc/settings.py:444 |  |
| docker/.env.example:43 | INTEGRATIONS_ALLOW_PRIVATE_IPS | hc/settings.py:445 | hc/lib/curl.py, hc/api/apps.py::settings_check |
| docker/.env.example:126 | ZULIP_ENABLED | hc/settings.py:448 |  |
| docker/.env.example:80 | SMTPD_PORT | docker/run.sh:22 |  |
| docker/.env.example:5 | GUNICORN_WORKERS | docker/gunicorn.conf.py:11 |  |
|  | UWSGI_PROCESSES | docker/gunicorn.conf.py:11 |  |
| docker/.env.example:8 | GUNICORN_PORT | docker/gunicorn.conf.py:13, docker/fetchstatus.py:16 |  |
| docker/.env.example:12 | LISTEN_IPV6 | docker/gunicorn.conf.py:14 |  |
| docker/.env.example:10 | GUNICORN_DISABLE_LOGGING | docker/gunicorn.conf.py:18 |  |
|  | UWSGI_DISABLE_LOGGING | docker/gunicorn.conf.py:18 |  |
| manage.py:7, hc/wsgi.py:16 | DJANGO_SETTINGS_MODULE | manage.py:7, hc/wsgi.py:16 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | before | note | in_daodan | whole_system | from_docs | configured_in | surface | port | port_in | ports | shell | env | interactive | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  |  | . | python, manage.py, test | ci | dichiarato | .github/workflows/tests.yml:59 | python manage.py test | Runs the whole Django test suite on each database engine. | django test | unit | `{"services": [{"name": "MySQL, when the matrix says mysql", "at": ".github/workflows/tests.yml:38"}, {"name": "PostgreSQL, when the matrix says postgres", "at": ".github/workflows/tests.yml:42"}, {"name": "MariaDB, when the matrix says mariadb", "at": ".github/workflows/tests.yml:45"}], "env": [{"name": "DB", "at": ".github/workflows/tests.yml:55"}, {"name": "DB_USER", "at": ".github/workflows/tests.yml:56"}, {"name": "DB_PASSWORD", "at": ".github/workflows/tests.yml:57"}, {"name": "SECRET_KEY", "at": ".github/workflows/tests.yml:58"}], "tools": [{"name": "Python 3.12, 3.13, 3.14, 3.15", "at": ".github/workflows/tests.yml:17"}, {"name": "libcurl4-openssl-dev libpython3-dev libssl-dev", "at": ".github/workflows/tests.yml:50"}]}` | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "-qq"], "declared_in": ".github/workflows/tests.yml:49"}, {"root": ".", "argv": ["sudo", "apt-get", "install", "-y", "libcurl4-openssl-dev", "libpython3-dev", "libssl-dev"], "declared_in": ".github/workflows/tests.yml:50"}, {"root": ".", "argv": ["python", "-m", "pip", "install", "--upgrade", "pip"], "declared_in": ".github/workflows/tests.yml:51"}, {"root": ".", "argv": ["pip", "install", "-r", "requirements.txt", "-r", "requirements-dev.txt", "mysqlclient"], "declared_in": ".github/workflows/tests.yml:52"}]` | SQLite needs no service; the same command without DB runs on SQLite. The tests call views through Django's client and replace the outgoing HTTP calls. README.md:126 documents it as ./manage.py test. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | coverage, run, --omit=*/tests/*,*/migrations/*, --source=hc, manage.py, test | ci | dichiarato | .github/workflows/coverage.yml:30 | coverage run | Runs the test suite on SQLite and measures its coverage. | django test | unit | `{"env": [{"name": "SECRET_KEY", "at": ".github/workflows/coverage.yml:29"}], "tools": [{"name": "Python 3.12", "at": ".github/workflows/coverage.yml:19"}, {"name": "coverage", "at": ".github/workflows/coverage.yml:26"}]}` | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "-qq"], "declared_in": ".github/workflows/coverage.yml:22"}, {"root": ".", "argv": ["sudo", "apt-get", "install", "-y", "libcurl4-openssl-dev", "libpython3-dev", "libssl-dev"], "declared_in": ".github/workflows/coverage.yml:23"}, {"root": ".", "argv": ["python", "-m", "pip", "install", "--upgrade", "pip"], "declared_in": ".github/workflows/coverage.yml:24"}, {"root": ".", "argv": ["pip", "install", "-r", "requirements.txt", "-r", "requirements-dev.txt"], "declared_in": ".github/workflows/coverage.yml:25"}, {"root": ".", "argv": ["pip", "install", "coverage", "coveralls"], "declared_in": ".github/workflows/coverage.yml:26"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web application |  | docker | docker, compose, up | project | dichiarato | docker/README.md:27 | docker compose up | Starts PostgreSQL and the container with the web server, the alert sender, the report sender and, when SMTPD_PORT is set, the SMTP listener. |  |  | `{"files": [{"name": "docker/.env, copied from docker/.env.example", "at": "docker/docker-compose.yml:20"}], "env": [{"name": "DB_NAME", "at": "docker/docker-compose.yml:10"}, {"name": "DB_PASSWORD", "at": "docker/docker-compose.yml:11"}], "tools": [{"name": "Docker Compose", "at": "docker/README.md:4"}]}` |  |  | not measured | yes | yes | docker/docker-compose.yml:4 | web | 8000 | docker/docker-compose.yml:22 | `[{"service": "web", "port": 8000, "port_in": "docker/docker-compose.yml:22"}]` |  |  |  |  |
| starts | . | Web application |  | . | bash, -c, while !</dev/tcp/db/5432; do sleep 1; done; /opt/healthchecks/run.sh | project | dichiarato | docker/docker-compose.yml:28 | /opt/healthchecks/run.sh | Waits for the database of the compose file, then runs the start script of the container. |  |  | `{"services": [{"name": "db (PostgreSQL 16)", "at": "docker/docker-compose.yml:6"}]}` |  | Runs inside the container, in /opt/healthchecks. | not measured |  |  |  | web | 8000 | docker/docker-compose.yml:22 |  | yes |  |  |  |
| starts | . | Web application |  | . | /opt/healthchecks/run.sh | project | dichiarato | docker/Dockerfile:56 | /opt/healthchecks/run.sh | Command of the image: migrations, then every process of the instance. |  |  |  |  | The script runs the entries whose inside is docker/run.sh and ends when one of the processes ends. | not measured |  |  |  | web | 8000 | docker/gunicorn.conf.py:13 |  |  |  |  |  |
| starts | . | Web application | docker/run.sh | . | gunicorn, hc.wsgi:application | project | dichiarato | docker/run.sh:27 | gunicorn hc.wsgi:application | Starts the production web server. |  |  | `{"commands": [{"name": "./manage.py migrate", "at": "docker/run.sh:15"}], "tools": [{"name": "gunicorn", "at": "docker/Dockerfile:15"}], "files": [{"name": "gunicorn.conf.py beside the working folder", "at": "docker/Dockerfile:43"}]}` |  | Also serves the API, the badges and the administration panel. gunicorn is installed by the Dockerfile and is in no requirements file. | not measured |  |  |  | web | 8000 | docker/gunicorn.conf.py:13 |  |  |  |  |  |
| starts | . | Web application |  | . | ./manage.py, runserver | project | dichiarato | README.md:132 | ./manage.py runserver | Starts Django's development server. |  |  | `{"commands": [{"name": "./manage.py migrate", "at": "README.md:116"}]}` |  | With no variables set it uses the SQLite file hc.sqlite. | not measured |  | yes | manage.py:7 | web | 8000 | README.md:135 |  |  |  |  |  |
| starts | . | Administration panel |  | . | ./manage.py, runserver | project | dichiarato | README.md:132 | ./manage.py runserver | The same development server, whose /admin/ is the administration panel. |  |  | `{"commands": [{"name": "./manage.py migrate", "at": "README.md:116"}, {"name": "./manage.py createsuperuser", "at": "README.md:117"}]}` |  |  | not measured |  | yes | hc/urls.py:17 | web | 8000 | README.md:135 |  |  |  |  |  |
| starts | . | Web application |  | . | uwsgi, --http, :8000, --module, hc.wsgi | project | dichiarato | README.md:571 | uwsgi --http :8000 --module hc.wsgi | Example of a production web server without the image. |  |  | `{"tools": [{"name": "uWSGI", "at": "README.md:570"}]}` |  |  | not measured |  | yes | hc/wsgi.py:16 | web | 8000 | README.md:571 |  |  |  |  |  |
| starts | . |  | docker/run.sh | . | ./manage.py, sendalerts, --skip-checks | project | dichiarato | docker/run.sh:18 | sendalerts --skip-checks | Starts the alert sender, a long-lived process. |  |  |  |  | Listens on no port. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | . |  |  | . | ./manage.py, sendalerts | project | dichiarato | README.md:230 | ./manage.py sendalerts | Starts the alert sender outside the image. |  |  |  |  | Listens on no port. | not measured |  | yes | hc/api/management/commands/sendalerts.py:58 |  |  |  |  |  |  |  |  |
| starts | . |  | docker/run.sh | . | ./manage.py, sendreports, --loop, --skip-checks | project | dichiarato | docker/run.sh:19 | sendreports --loop --skip-checks | Starts the report sender, a long-lived process. |  |  |  |  | Listens on no port. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | . |  |  | . | ./manage.py, sendreports, --loop | project | dichiarato | README.md:249 | ./manage.py sendreports --loop | Starts the report sender outside the image. |  |  |  |  | Listens on no port. | not measured |  | yes | hc/api/management/commands/sendreports.py:27 |  |  |  |  |  |  |  |  |
| starts | . |  |  | . | ./manage.py, sendreports | project | dichiarato | README.md:243 | ./manage.py sendreports | Sends the due reports and reminders once and ends. |  |  |  |  | One pass, for a cron job. | not measured |  | yes | hc/api/management/commands/sendreports.py:125 |  |  |  |  |  |  |  |  |
| starts | . |  | docker/run.sh | . | ./manage.py, smtpd, --port, $SMTPD_PORT | project | dichiarato | docker/run.sh:23 | smtpd --port $SMTPD_PORT | Starts the SMTP listener, only when SMTPD_PORT is set. |  |  | `{"env": [{"name": "SMTPD_PORT", "at": "docker/run.sh:22"}]}` |  | The port is the value of the variable; docker/docker-compose.yml:25 shows 2525 in a comment. | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| starts | . |  |  | . | ./manage.py, smtpd, --port, 2525 | project | dichiarato | README.md:210 | ./manage.py smtpd --port 2525 | Starts the SMTP listener outside the image. |  |  |  |  |  | not measured |  | yes | hc/api/management/commands/smtpd.py:135 |  | 2525 | README.md:210 |  |  |  |  |  |
| builds | . |  |  | . | ./manage.py, collectstatic, --noinput | project | dichiarato | docker/Dockerfile:47 | ./manage.py collectstatic --noinput | Collects the static files in static-collected. |  |  | `{"env": [{"name": "SECRET_KEY", "at": "docker/Dockerfile:47"}]}` |  | The line also sets SECRET_KEY in front of the command, with a value written there. | not measured |  |  |  |  |  |  |  |  | `{"DEBUG": "False"}` |  |  |
| builds | . |  |  | . | ./manage.py, compress | project | dichiarato | docker/Dockerfile:48 | ./manage.py compress | Writes the combined script and style bundles. |  |  | `{"env": [{"name": "SECRET_KEY", "at": "docker/Dockerfile:48"}]}` |  | The line also sets SECRET_KEY in front of the command, with a value written there. | not measured |  |  |  |  |  |  |  |  | `{"DEBUG": "False"}` |  |  |
| builds | . |  |  | . | ./manage.py, render_docs | project | dichiarato | CONTRIBUTING.md:36 | ./manage.py render_docs | Renders the Markdown documentation to the fragments the site serves. |  |  | `{"tools": [{"name": "Markdown", "at": "requirements-dev.txt:3"}, {"name": "Pygments", "at": "requirements-dev.txt:6"}]}` |  |  | not measured |  | yes | hc/front/management/commands/render_docs.py:11 |  |  |  |  |  |  |  |  |
| builds | . |  |  | stuff | lessc, bootstrap/bootstrap.less, ../static/css/bootstrap.css | project | dichiarato | stuff/bootstrap.sh:1 | lessc bootstrap/bootstrap.less | Compiles the vendored Bootstrap sources to the style sheet of the site. |  |  | `{"tools": [{"name": "lessc", "at": "stuff/bootstrap.sh:1"}]}` |  | The result is committed; no manifest declares lessc. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | docker/run.sh | . | ./manage.py, migrate | project | dichiarato | docker/run.sh:15 | ./manage.py migrate | Creates or updates the tables of the database. |  |  |  |  | README.md:116 documents the same words for local use. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | ./manage.py, createsuperuser | project | dichiarato | README.md:117 | ./manage.py createsuperuser | Creates the account of the administrator, asking for e-mail and password. |  |  | `{"commands": [{"name": "./manage.py migrate", "at": "README.md:116"}]}` |  | It takes --email and --password (hc/accounts/management/commands/createsuperuser.py:41 and 46) and then asks nothing. | not measured |  | yes | hc/accounts/management/commands/createsuperuser.py:16 |  |  |  |  |  |  | yes |  |
| prepares | . |  |  | docker | docker, compose, run, web, /opt/healthchecks/manage.py, createsuperuser | project | dichiarato | docker/README.md:33 | /opt/healthchecks/manage.py createsuperuser | Creates the account of the administrator in the compose system. |  |  |  |  |  | not measured |  | yes | docker/docker-compose.yml:12 |  |  |  |  |  |  | yes |  |
| prepares | . |  |  | . | pip, install, -r, requirements.txt, -r, requirements-dev.txt, mysqlclient | ci | dichiarato | .github/workflows/tests.yml:52 | requirements-dev.txt mysqlclient | Installs the dependencies, with the MySQL driver. |  |  | `{"tools": [{"name": "libcurl4-openssl-dev libpython3-dev libssl-dev", "at": ".github/workflows/tests.yml:50"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | pip, install, -r, requirements.txt, -r, requirements-dev.txt | ci | dichiarato | .github/workflows/coverage.yml:25 | pip install -r requirements.txt -r requirements-dev.txt | Installs the dependencies and the development ones. |  |  | `{"tools": [{"name": "libcurl4-openssl-dev libpython3-dev libssl-dev", "at": ".github/workflows/coverage.yml:23"}]}` |  | README.md:97 documents it from the parent folder. | not measured |  |  |  |  |  |  |  |  |  |  | .github/workflows/mypy.yml:25 |
| prepares | . |  |  | . | pip, install, coverage, coveralls | ci | dichiarato | .github/workflows/coverage.yml:26 | pip install coverage coveralls | Installs the coverage tools. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | python, -m, pip, install, --upgrade, pip | ci | dichiarato | .github/workflows/tests.yml:51 | python -m pip install --upgrade pip | Updates pip. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | .github/workflows/coverage.yml:24, .github/workflows/mypy.yml:24 |
| prepares | . |  |  | . | sudo, apt-get, install, -y, libcurl4-openssl-dev, libpython3-dev, libssl-dev | ci | dichiarato | .github/workflows/tests.yml:50 | libcurl4-openssl-dev libpython3-dev libssl-dev | Installs the headers pycurl is compiled with. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | .github/workflows/coverage.yml:23, .github/workflows/mypy.yml:23 |
| prepares | . |  |  | . | sudo, systemctl, start, mysql.service | ci | dichiarato | .github/workflows/tests.yml:38 | systemctl start mysql.service | Starts MySQL for the tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | sudo, systemctl, start, postgresql.service | ci | dichiarato | .github/workflows/tests.yml:42 | systemctl start postgresql.service | Starts PostgreSQL for the tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | sudo, -u, postgres, createuser, -s, runner | ci | dichiarato | .github/workflows/tests.yml:43 | createuser -s runner | Creates the PostgreSQL user of the tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | apt-get, install, -y, build-essential, libffi-dev, libpq-dev, libmariadb-dev, libcurl4-openssl-dev, pkg-config | project | dichiarato | docker/Dockerfile:14 | apt-get install -y build-essential | Installs what the wheels of the image are compiled with. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | pip, wheel, --wheel-dir, /wheels, apprise, gunicorn, mysqlclient, minio==7.2.20, psycopg[c], -r, /tmp/requirements.txt | project | dichiarato | docker/Dockerfile:15 | pip wheel --wheel-dir /wheels | Builds the wheels of the dependencies for the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | apt-get, install, -y, libcurl4t64, libpq5, libmariadb3 | project | dichiarato | docker/Dockerfile:32 | apt-get install -y libcurl4t64 | Installs the libraries the image runs with. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | pip, install, --no-cache, /wheels/* | project | dichiarato | docker/Dockerfile:38 | pip install --no-cache /wheels/* | Installs the wheels in the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | . |  |  | . | python3, -m, venv, .venv | project | dichiarato | README.md:84 | python3 -m venv .venv | Creates the virtual environment for local use. |  |  |  |  | The documentation runs it in the parent folder of the checkout. | not measured |  | yes |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | rests_on | before | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | . | Web application | . | python, -m, debugpy, --listen, 5678, --wait-for-client, manage.py, runserver, --noreload | proposal | proposto | Starts the development server waiting for a debugger. | debugpy is the documented way to attach to a Python program, and the development server is started by manage.py; --noreload keeps it in one process. | web | manage.py:13, README.md:132 | `[{"root": ".", "argv": ["pip", "install", "debugpy"]}]` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SECRET_KEY | Key of the signatures, sessions and key hashes. | yes | . | tests, starts, builds | hc/settings.py:69 | no | hc/settings.py:69 | `[{"where": "template", "at": "docker/.env.example:72", "how": "literal"}, {"where": "ci", "at": ".github/workflows/tests.yml:58", "how": "literal"}, {"where": "ci", "at": ".github/workflows/coverage.yml:29", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:47", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:48", "how": "literal"}]` |  |
| SECRET_KEY_FILE | Path of a file that holds SECRET_KEY. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| METRICS_KEY | Key a caller of the metrics endpoint must send. | yes | . | starts | hc/settings.py:70 | no |  |  | instance metrics endpoint |
| DEBUG | Django's debug mode. | no | . | starts, builds | hc/settings.py:71 | no | hc/settings.py:71 | `[{"where": "template", "at": "docker/.env.example:30", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:47", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:48", "how": "literal"}]` |  |
| DEFAULT_FROM_EMAIL | Sender of the e-mails. | no | . | starts | hc/settings.py:72 | no | hc/settings.py:72 | `[{"where": "template", "at": "docker/.env.example:33", "how": "literal"}]` |  |
| SUPPORT_EMAIL | Address users are told to write to. | no | . | starts | hc/settings.py:73 | no |  |  | support address shown to users |
| USE_PAYMENTS | Shows the pricing and billing links. | no | . | starts | hc/settings.py:74 | no | hc/settings.py:74 |  | pricing links |
| REGISTRATION_OPEN | Whether visitors can sign up. | no | . | starts | hc/settings.py:75 | no | hc/settings.py:75 | `[{"where": "template", "at": "docker/.env.example:53", "how": "literal"}]` |  |
| ADMINS | Addresses of the administrators. | no | . | starts | hc/settings.py:76 | no |  | `[{"where": "template", "at": "docker/.env.example:15", "how": "empty"}]` | e-mails to the administrators |
| SECURE_PROXY_SSL_HEADER | Header and value by which a reverse proxy says the request came over HTTPS. | no | . | starts | hc/settings.py:79 | no |  |  | detection of HTTPS behind a proxy |
| USE_GZIP_MIDDLEWARE | Compresses the responses. | no | . | starts | hc/settings.py:153 | no | hc/settings.py:153 | `[{"where": "dockerfile", "at": "docker/Dockerfile:54", "how": "literal"}]` |  |
| REMOTE_USER_HEADER | Header that carries the e-mail of the person a proxy authenticated. | no | . | starts | hc/settings.py:161 | no |  | `[{"where": "template", "at": "docker/.env.example:56", "how": "empty"}]` | sign-in through a reverse proxy |
| DB | Database engine: postgres, mysql or mariadb; SQLite when it is another value or absent. | no | . | tests, starts, prepares | hc/settings.py:221 | no |  | `[{"where": "template", "at": "docker/.env.example:18", "how": "literal"}, {"where": "ci", "at": ".github/workflows/tests.yml:55", "how": "variable"}]` |  |
| DB_HOST | Host of the database. | no | . | tests, starts, prepares | hc/settings.py:225 | no | hc/settings.py:225 | `[{"where": "template", "at": "docker/.env.example:20", "how": "literal"}]` |  |
| DB_PORT | Port of the database. | no | . | tests, starts, prepares | hc/settings.py:226 | no | hc/settings.py:226 | `[{"where": "template", "at": "docker/.env.example:23", "how": "literal"}]` |  |
| DB_NAME | Name of the database, or the path of the SQLite file. | no | . | tests, starts, prepares | hc/settings.py:227 | no | hc/settings.py:227 | `[{"where": "template", "at": "docker/.env.example:21", "how": "literal"}]` |  |
| DB_USER | User of the database. | no | . | tests, starts, prepares | hc/settings.py:228 | no | hc/settings.py:228 | `[{"where": "template", "at": "docker/.env.example:26", "how": "literal"}, {"where": "ci", "at": ".github/workflows/tests.yml:56", "how": "variable"}]` |  |
| DB_PASSWORD | Password of the database; the default is empty, the compose system needs one. | yes | . | tests, starts, prepares | hc/settings.py:229 | no | hc/settings.py:229 | `[{"where": "template", "at": "docker/.env.example:22", "how": "literal"}, {"where": "ci", "at": ".github/workflows/tests.yml:57", "how": "variable"}]` |  |
| DB_PASSWORD_FILE | Path of a file that holds DB_PASSWORD. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| DB_CONN_MAX_AGE | How long a PostgreSQL connection is kept. | no | . | starts | hc/settings.py:230 | no | hc/settings.py:230 | `[{"where": "template", "at": "docker/.env.example:19", "how": "literal"}]` |  |
| DB_SSLMODE | TLS mode of the PostgreSQL connection. | no | . | starts | hc/settings.py:234 | no | hc/settings.py:234 | `[{"where": "template", "at": "docker/.env.example:24", "how": "literal"}]` |  |
| DB_TARGET_SESSION_ATTRS | Which PostgreSQL server of a cluster is accepted. | no | . | starts | hc/settings.py:236 | no | hc/settings.py:236 | `[{"where": "template", "at": "docker/.env.example:25", "how": "literal"}]` |  |
| POSTGRES_DB | Database the PostgreSQL image creates, from DB_NAME. | no |  | starts | docker/docker-compose.yml:10 | no |  | `[{"where": "compose", "at": "docker/docker-compose.yml:10", "how": "reference"}]` |  |
| POSTGRES_PASSWORD | Password the PostgreSQL image sets, from DB_PASSWORD. | yes |  | starts | docker/docker-compose.yml:11 | yes |  | `[{"where": "compose", "at": "docker/docker-compose.yml:11", "how": "reference"}]` |  |
| SITE_ROOT | Public address of the instance; its path becomes the prefix of every route. | no | . | starts | hc/settings.py:267 | no | hc/settings.py:267 | `[{"where": "template", "at": "docker/.env.example:78", "how": "literal"}]` |  |
| SITE_NAME | Name shown on the pages and in the e-mails. | no | . | starts | hc/settings.py:268 | no | hc/settings.py:268 | `[{"where": "template", "at": "docker/.env.example:76", "how": "literal"}]` |  |
| SITE_LOGO_URL | Address of the logo. | no | . | starts | hc/settings.py:269 | no |  | `[{"where": "template", "at": "docker/.env.example:74", "how": "empty"}]` | custom logo |
| MASTER_BADGE_LABEL | Label of the badge of a whole project. | no | . | starts | hc/settings.py:270 | no | hc/settings.py:270 |  |  |
| PING_ENDPOINT | Address shown as the start of the ping addresses. | no | . | starts | hc/settings.py:271 | no | hc/settings.py:271 | `[{"where": "template", "at": "docker/.env.example:51", "how": "literal"}]` |  |
| PING_EMAIL_DOMAIN | Domain shown in the ping e-mail addresses. | no | . | starts | hc/settings.py:272 | no | hc/settings.py:272 | `[{"where": "template", "at": "docker/.env.example:49", "how": "literal"}]` |  |
| PING_BODY_LIMIT | How many bytes of a ping body are kept. | no | . | starts | hc/settings.py:273 | no | hc/settings.py:273 | `[{"where": "template", "at": "docker/.env.example:47", "how": "literal"}]` |  |
| ALLOWED_HOSTS | Host names the server answers to; the host of SITE_ROOT when it is not set. | no | . | starts | hc/settings.py:281 | no | hc/settings.py:287 |  |  |
| EMAIL_USE_VERIFICATION | Whether an alert address must be verified. | no | . | starts | hc/settings.py:317 | no | hc/settings.py:317 | `[{"where": "template", "at": "docker/.env.example:39", "how": "literal"}]` |  |
| EMAIL_MAIL_FROM_TMPL | Template of the sender address that identifies a bounced message. | no | . | starts | hc/settings.py:318 | no | hc/settings.py:318 |  | bounce handling |
| EMAIL_HOST | Mail server; without it no e-mail is sent and the sign-in by link is hidden. | no | . | starts | hc/settings.py:321 | no |  | `[{"where": "template", "at": "docker/.env.example:34", "how": "empty"}]` | outgoing e-mail |
| EMAIL_PORT | Port of the mail server. | no | . | starts | hc/settings.py:327 | no | hc/settings.py:327 | `[{"where": "template", "at": "docker/.env.example:37", "how": "literal"}]` |  |
| EMAIL_USE_TLS | STARTTLS with the mail server. | no | . | starts | hc/settings.py:328 | no | hc/settings.py:328 | `[{"where": "template", "at": "docker/.env.example:38", "how": "literal"}]` |  |
| EMAIL_USE_SSL | Implicit TLS with the mail server. | no | . | starts | hc/settings.py:329 | no | hc/settings.py:329 |  |  |
| EMAIL_HOST_USER | User of the mail server. | no | . | starts | hc/settings.py:330 | no | hc/settings.py:330 | `[{"where": "template", "at": "docker/.env.example:36", "how": "empty"}]` | authenticated outgoing e-mail |
| EMAIL_HOST_PASSWORD | Password of the mail server. | yes | . | starts | hc/settings.py:331 | no | hc/settings.py:331 | `[{"where": "template", "at": "docker/.env.example:35", "how": "empty"}]` | authenticated outgoing e-mail |
| EMAIL_HOST_PASSWORD_FILE | Path of a file that holds EMAIL_HOST_PASSWORD. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| RP_ID | Domain that security keys are bound to. | no | . | starts | hc/settings.py:339 | no |  | `[{"where": "template", "at": "docker/.env.example:59", "how": "empty"}]` | security keys |
| S3_ACCESS_KEY | Access key of the object storage. | yes | . | starts | hc/settings.py:343 | no |  | `[{"where": "template", "at": "docker/.env.example:62", "how": "empty"}]` | ping bodies in object storage |
| S3_SECRET_KEY | Secret key of the object storage. | yes | . | starts | hc/settings.py:344 | no |  | `[{"where": "template", "at": "docker/.env.example:66", "how": "empty"}]` | ping bodies in object storage |
| S3_SECRET_KEY_FILE | Path of a file that holds S3_SECRET_KEY. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| S3_ENDPOINT | Host of the object storage. | no | . | starts | hc/settings.py:345 | no |  | `[{"where": "template", "at": "docker/.env.example:64", "how": "empty"}]` | ping bodies in object storage |
| S3_REGION | Region of the object storage. | no | . | starts | hc/settings.py:346 | no |  | `[{"where": "template", "at": "docker/.env.example:65", "how": "empty"}]` | ping bodies in object storage |
| S3_BUCKET | Bucket; without it bodies stay in the database. | no | . | starts | hc/settings.py:347 | no |  | `[{"where": "template", "at": "docker/.env.example:63", "how": "empty"}]` | ping bodies in object storage |
| S3_TIMEOUT | Timeout of the object storage calls. | no | . | starts | hc/settings.py:348 | no | hc/settings.py:348 | `[{"where": "template", "at": "docker/.env.example:67", "how": "literal"}]` |  |
| S3_SECURE | HTTPS with the object storage. | no | . | starts | hc/settings.py:349 | no | hc/settings.py:349 | `[{"where": "template", "at": "docker/.env.example:68", "how": "literal"}]` |  |
| STATSD_HOST | StatsD host and port. | no | . | starts | hc/settings.py:353 | no |  |  | operational metrics |
| APPRISE_ENABLED | Turns the Apprise integration on. | no | . | starts | hc/settings.py:358 | no | hc/settings.py:358 | `[{"where": "template", "at": "docker/.env.example:83", "how": "literal"}]` | Apprise integration |
| DISCORD_CLIENT_ID | Id of the Discord application. | no | . | starts | hc/settings.py:361 | no |  | `[{"where": "template", "at": "docker/.env.example:84", "how": "empty"}]` | Discord integration |
| DISCORD_CLIENT_SECRET | Secret of the Discord application. | yes | . | starts | hc/settings.py:362 | no |  | `[{"where": "template", "at": "docker/.env.example:85", "how": "empty"}]` | Discord integration |
| DISCORD_CLIENT_SECRET_FILE | Path of a file that holds DISCORD_CLIENT_SECRET. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| GITHUB_CLIENT_ID | Id of the GitHub App. | no | . | starts | hc/settings.py:365 | no |  | `[{"where": "template", "at": "docker/.env.example:86", "how": "empty"}]` | GitHub integration |
| GITHUB_CLIENT_SECRET | Secret of the GitHub App. | yes | . | starts | hc/settings.py:366 | no |  | `[{"where": "template", "at": "docker/.env.example:87", "how": "empty"}]` | GitHub integration |
| GITHUB_CLIENT_SECRET_FILE | Path of a file that holds GITHUB_CLIENT_SECRET. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| GITHUB_PRIVATE_KEY | Private key that signs the requests of the GitHub App. | yes | . | starts | hc/settings.py:367 | no |  | `[{"where": "template", "at": "docker/.env.example:88", "how": "empty"}]` | GitHub integration |
| GITHUB_PRIVATE_KEY_FILE | Path of a file that holds GITHUB_PRIVATE_KEY. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| GITHUB_PUBLIC_LINK | Public page of the GitHub App. | no | . | starts | hc/settings.py:368 | no |  | `[{"where": "template", "at": "docker/.env.example:89", "how": "empty"}]` | GitHub integration |
| MATRIX_HOMESERVER | Address of the Matrix homeserver. | no | . | starts | hc/settings.py:371 | no |  | `[{"where": "template", "at": "docker/.env.example:91", "how": "empty"}]` | Matrix integration |
| MATRIX_USER_ID | Matrix user that posts the alerts. | no | . | starts | hc/settings.py:372 | no |  | `[{"where": "template", "at": "docker/.env.example:92", "how": "empty"}]` | Matrix integration |
| MATRIX_ACCESS_TOKEN | Access token of that Matrix user. | yes | . | starts | hc/settings.py:373 | no |  | `[{"where": "template", "at": "docker/.env.example:90", "how": "empty"}]` | Matrix integration |
| MATRIX_ACCESS_TOKEN_FILE | Path of a file that holds MATRIX_ACCESS_TOKEN. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| MATTERMOST_ENABLED | Turns the Mattermost integration off. | no | . | starts | hc/settings.py:376 | no | hc/settings.py:376 | `[{"where": "template", "at": "docker/.env.example:93", "how": "literal"}]` | Mattermost integration |
| MSTEAMS_ENABLED | Turns the Microsoft Teams integration off. | no | . | starts | hc/settings.py:379 | no | hc/settings.py:379 | `[{"where": "template", "at": "docker/.env.example:94", "how": "literal"}]` | Microsoft Teams integration |
| NTFY_SH_TOKEN | Token for ntfy.sh. | yes | . | starts | hc/settings.py:382 | no |  | `[{"where": "template", "at": "docker/.env.example:95", "how": "empty"}]` | authenticated ntfy.sh messages |
| NTFY_SH_TOKEN_FILE | Path of a file that holds NTFY_SH_TOKEN. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| OPSGENIE_ENABLED | Turns the Opsgenie integration off. | no | . | starts | hc/settings.py:385 | no | hc/settings.py:385 | `[{"where": "template", "at": "docker/.env.example:96", "how": "literal"}]` | Opsgenie integration |
| PAGERTREE_ENABLED | Turns the PagerTree integration off. | no | . | starts | hc/settings.py:388 | no | hc/settings.py:388 | `[{"where": "template", "at": "docker/.env.example:97", "how": "literal"}]` | PagerTree integration |
| PD_ENABLED | Turns the PagerDuty integration off. | no | . | starts | hc/settings.py:391 | no | hc/settings.py:391 | `[{"where": "template", "at": "docker/.env.example:99", "how": "literal"}]` | PagerDuty integration |
| PD_APP_ID | Id of the PagerDuty application. | no | . | starts | hc/settings.py:392 | no |  | `[{"where": "template", "at": "docker/.env.example:98", "how": "empty"}]` | PagerDuty install redirect |
| PROMETHEUS_ENABLED | Turns the Prometheus integration off. | no | . | starts | hc/settings.py:395 | no | hc/settings.py:395 | `[{"where": "template", "at": "docker/.env.example:100", "how": "literal"}]` | Prometheus integration |
| PUSHOVER_API_TOKEN | Token of the Pushover application. | yes | . | starts | hc/settings.py:398 | no |  | `[{"where": "template", "at": "docker/.env.example:103", "how": "empty"}]` | Pushover integration |
| PUSHOVER_API_TOKEN_FILE | Path of a file that holds PUSHOVER_API_TOKEN. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| PUSHOVER_SUBSCRIPTION_URL | Subscription page of the Pushover application. | no | . | starts | hc/settings.py:399 | no |  | `[{"where": "template", "at": "docker/.env.example:106", "how": "empty"}]` | Pushover integration |
| PUSHOVER_EMERGENCY_RETRY_DELAY | Seconds between the repeats of an emergency message. | no | . | starts | hc/settings.py:400 | no | hc/settings.py:400 | `[{"where": "template", "at": "docker/.env.example:105", "how": "literal"}]` |  |
| PUSHOVER_EMERGENCY_EXPIRATION | Seconds after which an emergency message stops repeating. | no | . | starts | hc/settings.py:401 | no | hc/settings.py:401 | `[{"where": "template", "at": "docker/.env.example:104", "how": "literal"}]` |  |
| PUSHBULLET_CLIENT_ID | Id of the Pushbullet application. | no | . | starts | hc/settings.py:404 | no |  | `[{"where": "template", "at": "docker/.env.example:101", "how": "empty"}]` | Pushbullet integration |
| PUSHBULLET_CLIENT_SECRET | Secret of the Pushbullet application. | yes | . | starts | hc/settings.py:405 | no |  | `[{"where": "template", "at": "docker/.env.example:102", "how": "empty"}]` | Pushbullet integration |
| PUSHBULLET_CLIENT_SECRET_FILE | Path of a file that holds PUSHBULLET_CLIENT_SECRET. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| ROCKETCHAT_ENABLED | Turns the Rocket.Chat integration off. | no | . | starts | hc/settings.py:408 | no | hc/settings.py:408 | `[{"where": "template", "at": "docker/.env.example:107", "how": "literal"}]` | Rocket.Chat integration |
| SHELL_ENABLED | Turns the Shell Command integration on. | no | . | starts | hc/settings.py:411 | no | hc/settings.py:411 | `[{"where": "template", "at": "docker/.env.example:108", "how": "literal"}]` | Shell Command integration |
| SIGNAL_CLI_SOCKET | Socket of the signal-cli daemon: a path, or host and port. | no | . | starts | hc/settings.py:414 | no |  | `[{"where": "template", "at": "docker/.env.example:109", "how": "empty"}]` | Signal integration |
| SLACK_CLIENT_ID | Id of the Slack application. | no | . | starts | hc/settings.py:417 | no |  | `[{"where": "template", "at": "docker/.env.example:110", "how": "empty"}]` | Add to Slack button |
| SLACK_CLIENT_SECRET | Secret of the Slack application. | yes | . | starts | hc/settings.py:418 | no |  | `[{"where": "template", "at": "docker/.env.example:111", "how": "empty"}]` | Add to Slack button |
| SLACK_CLIENT_SECRET_FILE | Path of a file that holds SLACK_CLIENT_SECRET. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| SLACK_ENABLED | Turns the Slack integration off. | no | . | starts | hc/settings.py:419 | no | hc/settings.py:419 | `[{"where": "template", "at": "docker/.env.example:112", "how": "literal"}]` | Slack integration |
| SPIKE_ENABLED | Turns the Spike integration off. | no | . | starts | hc/settings.py:422 | no | hc/settings.py:422 | `[{"where": "template", "at": "docker/.env.example:113", "how": "literal"}]` | Spike integration |
| TELEGRAM_BOT_NAME | Name of the Telegram bot. | no | . | starts | hc/settings.py:425 | no | hc/settings.py:425 | `[{"where": "template", "at": "docker/.env.example:114", "how": "literal"}]` | Telegram integration |
| TELEGRAM_TOKEN | Token of the Telegram bot. | yes | . | starts | hc/settings.py:426 | no |  | `[{"where": "template", "at": "docker/.env.example:115", "how": "empty"}]` | Telegram integration |
| TELEGRAM_TOKEN_FILE | Path of a file that holds TELEGRAM_TOKEN. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| TWILIO_ACCOUNT | Id of the Twilio account. | no | . | starts | hc/settings.py:429 | no |  | `[{"where": "template", "at": "docker/.env.example:117", "how": "empty"}]` | phone calls, SMS and WhatsApp |
| TWILIO_AUTH | Token of the Twilio account. | yes | . | starts | hc/settings.py:430 | no |  | `[{"where": "template", "at": "docker/.env.example:118", "how": "empty"}]` | phone calls, SMS and WhatsApp |
| TWILIO_AUTH_FILE | Path of a file that holds TWILIO_AUTH. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| TWILIO_FROM | Number calls and messages come from. | no | . | starts | hc/settings.py:431 | no |  | `[{"where": "template", "at": "docker/.env.example:119", "how": "empty"}]` | phone calls, SMS and WhatsApp |
| TWILIO_MESSAGING_SERVICE_SID | Id of the Twilio messaging service. | no | . | starts | hc/settings.py:432 | no |  | `[{"where": "template", "at": "docker/.env.example:120", "how": "empty"}]` | WhatsApp, and SMS through a messaging service |
| TWILIO_USE_WHATSAPP | Turns the WhatsApp integration on. | no | . | starts | hc/settings.py:433 | no | hc/settings.py:433 | `[{"where": "template", "at": "docker/.env.example:121", "how": "literal"}]` | WhatsApp integration |
| WHATSAPP_DOWN_CONTENT_SID | Id of the message template for a check that is down. | no | . | starts | hc/settings.py:434 | no |  | `[{"where": "template", "at": "docker/.env.example:124", "how": "empty"}]` | WhatsApp integration |
| WHATSAPP_UP_CONTENT_SID | Id of the message template for a check that is up. | no | . | starts | hc/settings.py:435 | no |  | `[{"where": "template", "at": "docker/.env.example:125", "how": "empty"}]` | WhatsApp integration |
| TRELLO_APP_KEY | Key of the Trello application. | yes | . | starts | hc/settings.py:438 | no |  | `[{"where": "template", "at": "docker/.env.example:116", "how": "empty"}]` | Trello integration |
| TRELLO_APP_KEY_FILE | Path of a file that holds TRELLO_APP_KEY. | no | . | starts | hc/settings.py:57 | no |  |  |  |
| VICTOROPS_ENABLED | Turns the Splunk On-Call integration off. | no | . | starts | hc/settings.py:441 | no | hc/settings.py:441 | `[{"where": "template", "at": "docker/.env.example:122", "how": "literal"}]` | Splunk On-Call integration |
| WEBHOOKS_ENABLED | Turns the Webhook integration off. | no | . | starts | hc/settings.py:444 | no | hc/settings.py:444 | `[{"where": "template", "at": "docker/.env.example:123", "how": "literal"}]` | Webhook integration |
| INTEGRATIONS_ALLOW_PRIVATE_IPS | Whether integrations may call private addresses. | no | . | starts | hc/settings.py:445 | no | hc/settings.py:445 | `[{"where": "template", "at": "docker/.env.example:43", "how": "literal"}]` |  |
| ZULIP_ENABLED | Turns the Zulip integration off. | no | . | starts | hc/settings.py:448 | no | hc/settings.py:448 | `[{"where": "template", "at": "docker/.env.example:126", "how": "literal"}]` | Zulip integration |
| SMTPD_PORT | Port of the SMTP listener in the container; not started without it. | no | . | starts | docker/run.sh:22 | no |  | `[{"where": "template", "at": "docker/.env.example:80", "how": "empty"}]` | pings by e-mail |
| GUNICORN_WORKERS | Number of web server processes. | no | . | starts | docker/gunicorn.conf.py:11 | no | docker/gunicorn.conf.py:11 | `[{"where": "template", "at": "docker/.env.example:5", "how": "literal"}]` |  |
| UWSGI_PROCESSES | Older name of GUNICORN_WORKERS. | no | . | starts | docker/gunicorn.conf.py:11 | no | docker/gunicorn.conf.py:11 |  |  |
| GUNICORN_PORT | Port of the web server, also read by the health check. | no | . | starts | docker/gunicorn.conf.py:13 | no | docker/gunicorn.conf.py:13 | `[{"where": "template", "at": "docker/.env.example:8", "how": "literal"}]` |  |
| LISTEN_IPV6 | Listens on IPv6 too. | no | . | starts | docker/gunicorn.conf.py:14 | no |  | `[{"where": "template", "at": "docker/.env.example:12", "how": "empty"}]` |  |
| GUNICORN_DISABLE_LOGGING | Turns the access log off. | no | . | starts | docker/gunicorn.conf.py:18 | no |  | `[{"where": "template", "at": "docker/.env.example:10", "how": "empty"}]` |  |
| UWSGI_DISABLE_LOGGING | Older name of GUNICORN_DISABLE_LOGGING. | no | . | starts | docker/gunicorn.conf.py:18 | no |  |  |  |
| DJANGO_SETTINGS_MODULE | Settings module of Django. | no | . | tests, starts, builds, prepares | manage.py:7 | no | manage.py:7 | `[{"where": "script", "at": "hc/wsgi.py:16", "how": "literal"}]` |  |
| GITHUB_TOKEN | Token the coverage upload identifies the repository with. | yes |  | release | .github/workflows/coverage.yml:34 | yes |  | `[{"where": "ci", "at": ".github/workflows/coverage.yml:34", "how": "secret"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub account of the published image. | yes |  | release | .github/workflows/publish_docker_image.yml:21 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish_docker_image.yml:21", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Token of that Docker Hub account. | yes |  | release | .github/workflows/publish_docker_image.yml:22 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish_docker_image.yml:22", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | Web application | form | login-form | E-mail and password, with the superuser that createsuperuser creates. | templates/accounts/login.html:73 | hc/accounts/backends.py:59 | `{"from": "seed", "env": [], "at": "hc/accounts/management/commands/createsuperuser.py:85", "documented_in": "README.md:117"}` | Sign-in with a password, Check creation, Integration set-up with a form |  |
| . | Administration panel | form | admin/login/ | The same sign-in page, for an account with the superuser flag. | hc/urls.py:16 | hc/accounts/backends.py:59 | `{"from": "seed", "env": [], "at": "hc/accounts/management/commands/createsuperuser.py:88", "documented_in": "README.md:117"}` | Sign-in as another user, Report sent by hand, Account deletion scheduling, Log record review |  |
| . | Web application | token | Email Me a Link | A one-time link sent by e-mail, to an account a visitor opens with the Sign Up dialog; it needs a mail server (EMAIL_HOST). | templates/accounts/login.html:59 | hc/accounts/models.py:142 | `{"from": "registration", "env": [], "at": "hc/accounts/views.py:236"}` | Sign-in link request, Sign-in with an e-mailed link, Account sign-up |  |
| . | Web application | form | login-form | Alice, the account the tests create: owner of a project with a team. | templates/accounts/login.html:73 | hc/accounts/backends.py:59 | `{"from": "fixture", "env": [], "at": "hc/test.py:31", "user": "alice"}` | tests of . |  |
| . | Web application | form | login-form | Bob, the account the tests create: a member of Alice's team. | templates/accounts/login.html:73 | hc/accounts/backends.py:59 | `{"from": "fixture", "env": [], "at": "hc/test.py:45", "user": "bob"}` | tests of . |  |
| . | Web application | form | login-form | Charlie, the account the tests create: no access to Alice's project. | templates/accounts/login.html:73 | hc/accounts/backends.py:59 | `{"from": "fixture", "env": [], "at": "hc/test.py:61", "user": "charlie"}` | tests of . |  |
| . | Two-factor Authentication | token | Two-factor Authentication | The code of an authenticator app, for an account that set one up. | templates/accounts/login_totp.html:8 | hc/accounts/views.py:911 | `{"from": "registration", "env": [], "at": "hc/accounts/views.py:769"}` | Second factor verification with an authenticator code |  |
| . | Two-factor Authentication | certificate | Waiting for security key | A challenge signed by a security key, for an account that registered one; it needs RP_ID. | templates/accounts/login_webauthn.html:31 | hc/accounts/views.py:859 | `{"from": "registration", "env": [], "at": "hc/accounts/views.py:744"}` | Second factor verification with a security key |  |
| . | Enter a Confirmation Code | token | Enter a Confirmation Code | A code sent by e-mail to the signed-in person before a sensitive change; it needs a mail server (EMAIL_HOST). | templates/accounts/sudo.html:7 | hc/accounts/decorators.py:41 | `{"from": "registration", "env": [], "at": "hc/accounts/decorators.py:49"}` | Password change, E-mail address change, Security key registration, Security key removal, Authenticator app set-up, Authenticator app removal, Account closing |  |
| . | Web application | external provider | REMOTE_USER_HEADER | The e-mail address a trusted proxy puts in a header; the account is created when there is none. | hc/accounts/middleware.py:49 | hc/accounts/backends.py:88 | `{"from": "external", "env": [], "at": "hc/accounts/backends.py:90"}` | Sign-in through a trusted header | Identity-aware reverse proxy |
| . |  | api key | X-Api-Key | The key of a project, read-write or read-only, that a person creates in Project Settings. | hc/api/decorators.py:49 | hc/api/decorators.py:59 | `{"from": "registration", "env": [], "at": "hc/accounts/views.py:390"}` | Check listing over the API, Check creation and update over the API, Check removal over the API, Check pause over the API, Check resume over the API, Event history over the API, Integration and badge listing over the API |  |
| . |  | api key | X-Api-Key | The API key of the project the tests create for Alice. | hc/api/decorators.py:49 | hc/api/decorators.py:59 | `{"from": "fixture", "env": [], "at": "hc/test.py:35"}` | tests of . |  |
| . | Status dashboard | api key | X-Api-Key | The read-only key of a project, in the fragment of the address. | templates/front/dashboard.html:207 | hc/api/decorators.py:82 | `{"from": "registration", "env": [], "at": "hc/accounts/views.py:392"}` | Wall dashboard refresh |  |
| . |  | token | Authorization | The read-only key of a project, as a bearer token or in the address. | hc/integrations/prometheus/views.py:41 | hc/integrations/prometheus/views.py:50 | `{"from": "registration", "env": [], "at": "hc/accounts/views.py:392"}` | Prometheus scrape |  |
| . |  | api key | X-Metrics-Key | The key of the instance metrics, set by METRICS_KEY; without the variable the address is closed. | hc/api/views.py:876 | hc/api/views.py:877 | `{"from": "none", "env": ["METRICS_KEY"], "at": "hc/settings.py:70"}` | Instance metrics reading |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| payments and subscriptions | hc/payments has a Subscription model and three addresses that answer 'not implemented'; nothing in the repository writes a subscription, so the area is absent here (the hosted service adds it). |
| schedule of the maintenance commands | the repository documents pruneusers, pruneobjects and the others but declares no schedule for any; they are entries of kind command, not scheduled jobs. |
| who posts the bounces | the bounces route reads a raw message from the request body; the program that posts it is nowhere in the repository, so the external node Bounce reporter stands for it and is not joined to the SMTP server. |
| caller of the Management API with v1 and v2 | the same route list is mounted three times; the nodes list the v3 paths only. |
| services reached through Apprise and webhooks | the destination is an address the user types, so no service is named; one external node stands for each. |
| table names of the stores | no model sets db_table: auth_user, accounts_profile, api_check and the others are Django's convention. |
| static delivery | WhiteNoise serves the collected files inside the web server (a middleware of hc/settings.py); no line of the project calls it, so no flow draws the reading of Collected static files. |
| stuff | development sources of the vendored Bootstrap, icons and favicon (lessc writes static/css/bootstrap.css); not part of the running system. |
| search.db, CHANGELOG.md, README.md, CONTRIBUTING.md, SECURITY.md, LICENSE, .gitignore, .github/FUNDING.yml, .github/pull_request_template.md, hc/local_settings.py.example | data, documentation and repository files; CHANGELOG.md is read at start for the version number (hc/settings.py:85). |

### Of the graph

| what | class |
| --- | --- |
| every route list is included under a prefix taken from the path of SITE_ROOT (hc/urls.py:11): the paths written here hold for an instance at the root of its domain | address_from_environment |
| a Django path accepts every method: the methods come from require_POST, from the cors decorator and from the branches of each view on request.method; where nothing narrows them, GET for a view that only reads or shows a page, ANY for the ping, metrics, status, health and bounces routes that outside programs call | method_from_the_handler |
| the fifteen paths of api_urls are mounted three times (hc/api/urls.py:79 to 81) and the version changes the answer through request.v: they are listed once with v3 and the three prefixes | mounted_more_than_once |
| /api/.../checks/ and /api/.../checks/<uuid> have one view each that calls another by method, so the handler of a method is one call away from the route | indirect_handler |
| the routes of Django's admin site come from the 10 registered models (and from Django's own Group), none is written in the project: listed as entry points of kind admin | framework_routes |
| the callers name a route by its URL name ({% url 'hc-...' %}, reverse, absolute_reverse), never by its path: the join needs the name of the path() call | named_route |
| the server's own redirects are not listed as callers: 73 lines with redirect("hc-...") in 32 files of views and admin, those built with reverse() first, and LOGIN_URL of login_required | redirects_not_enumerated |
| links inside the documentation pages (templates/docs) and inside the plain-text e-mails are not listed as callers; of the HTML e-mails only the links built by a model method are | callers_not_enumerated |
| the transport of an integration is found by a dotted path written as a string (hc/api/models.py:48) and imported at first use, so the call from Channel.notify to a transport is not in an import | dynamic_import |
| every HTTP call of a transport goes through HttpTransport.request and hc/lib/curl.py (pycurl); the caller is the line of the transport that names the address | wrapper_call |
| the addresses of the webhook-like integrations (Discord, Google Chat, Mattermost, Microsoft Teams, PagerTree, Rocket.Chat, Slack, Spike, Splunk On-Call, Webhook) are stored values typed by a user or returned by the service: no host is written in the code | address_from_data |
| POST /api/v3/bounces/, GET /api/v3/metrics/, GET /api/v3/status/, the ping routes and most of the Management API have no caller in the repository: outside programs call them | external_caller |
| the forms of discord and pushbullet (add_discord.html:19, add_pushbullet.html:20) and of templates/accounts/profile.html:39 and 77 hold links and no submit button: not listed as callers | form_without_submit |
| templates/accounts/sudo.html:14 posts to whichever page asked for the confirmation (set_password, change_email, close, add_webauthn, add_totp, remove_totp, remove_credential): not listed as a caller | form_posts_to_many |
| tests are listed per folder with the number of files: 202 files with 1,785 methods named test_ | tests_per_folder |
| table names are Django's convention (no db_table in the project) | convention |
| the many-to-many table between checks and integrations has no model of its own; its writes are under database/api_channel | implicit_table |
| expected.json of the case knows frameworks and services only; the module, its toolchains and technologies are read from the manifests | partial_premap |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | no test drives the Web application or the Administration panel in a browser | the tests use Django's test client; no Selenium, Playwright or live server test is in the repository. | no_ui_tests |
| . | mypy --strict --show-traceback hc (.github/workflows/mypy.yml:28, after touch hc/local_settings.py); coveralls --service=github (.github/workflows/coverage.yml:32); the image build and push of publish_docker_image.yml (an action, no command words); ./manage.py pruneusers (README.md:267), prunetokenbucket (README.md:275) and pruneobjects (README.md:288), settelegramwebhook (README.md:480); docker compose stop and the upgrade of the PostgreSQL volume (docker/README.md:145 to 158) | type check, coverage upload, release and maintenance are none of the five kinds. | other_kind |
| . | the words that run populate_searchdb, pygmentize, prunepingsslow, sendinactivitynotices, senddeletionscheduled, sendflappingnotices, sendlogs and submitchallenge | they are management commands of the project and no script, workflow or documentation page that was read writes their command line (submitchallenge is written in the text of an e-mail, hc/api/models.py:1097). | not_established |
| . | the port of the SMTP listener in the container | it is the value of SMTPD_PORT, which the template leaves empty; outside the container the command's own default is in hc/api/management/commands/smtpd.py:135. | port_not_declared |
| . | the default of SECRET_KEY (hc/settings.py:69) | a value is written in the code. | secret_in_source |
| . | SECRET_KEY in front of the collectstatic and compress commands (docker/Dockerfile:47, docker/Dockerfile:48) | a value is written in the Dockerfile, for the build only. | secret_in_source |
| . | SECRET_KEY of the test and coverage jobs (.github/workflows/tests.yml:58, .github/workflows/coverage.yml:29) and one database password of the matrix (.github/workflows/tests.yml:24) | the values are written in the workflows; the other two database passwords of the matrix are empty. | secret_in_source |
| . | the values of DB_PASSWORD and SECRET_KEY in the template (docker/.env.example:22, docker/.env.example:72) | the template gives both a value to start from. | secret_in_source |
| . | the passwords of the three accounts of the tests (hc/test.py:32, hc/test.py:46, hc/test.py:62) and the API key of their project (hc/test.py:35) | they are written in the base class of the tests. | secret_in_source |
| . | a local start of the Discord, GitHub, Matrix, PagerDuty install, Pushbullet, Pushover, Add to Slack, Telegram, Trello, Twilio and Signal integrations | each is hidden until the keys of an account at the service, or a signal-cli daemon, are configured; the tests need none. | external_account_required |
| . | variables of the documentation only: PYCURL_VERSION, OPENSSL_LOCATION, PYCURL_SSL_LIBRARY, LDFLAGS, CPPFLAGS (README.md:103 to 107) | they are for compiling pycurl on macOS and nothing of the project reads them, so environment does not list them. | not_established |
| . | settings given by hc/local_settings.py | an optional untracked file that can override any setting (hc/settings.py:451); only its example is in the repository. | not_established |
