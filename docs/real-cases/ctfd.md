# CTFd (`stack-ctfd`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-ctfd/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/CTFd/CTFd |
| commit | 485d59e7bff790424f093be80ea9f6031b631f2d |
| licence | Apache-2.0 |
| why | Flask back end with two Vite and Vue theme packages; databases in compose, CI service containers and an ini file, plus an OAuth provider named only in code |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 139 |
| flows | 56 |
| flow steps | 372 |
| modules | 3 |
| entry points | 524 |
| routes joined to callers | 245 |
| external calls | 37 |
| stores | 36 |
| declared commands | 46 |
| proposed commands | 2 |
| environment variables | 108 |
| of which secret | 21 |
| logins | 12 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CTFd | altro |  |  |  | A capture-the-flag platform: one Flask server offers the competition site, the admin panel and a REST API over one database. | . | `[{"at": "CTFd/__init__.py:187", "has": "def create_app"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | A person without a session: reads the public pages, registers or signs in. |  | `[{"at": "CTFd/views.py:382", "has": "def static_html"}]` | CTFd/views.py:380, CTFd/auth.py:234 |  |  |  |  |  |
| Participant | attore | external |  |  | A signed-in player, alone or in a team: solves challenges and follows the scoreboard. |  | `[{"at": "CTFd/utils/decorators/__init__.py:85", "has": "def authed_only"}]` | CTFd/challenges.py:19, CTFd/utils/decorators/__init__.py:85 |  |  |  |  |  |
| Administrator | attore | external |  |  | An organiser with an admin account: sets the competition up and runs it from the admin panel. |  | `[{"at": "CTFd/utils/decorators/__init__.py:125", "has": "def admins_only"}]` | CTFd/utils/decorators/__init__.py:125, CTFd/admin/__init__.py:75 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the pages of both themes. |  | `[{"at": "CTFd/themes/core/templates/base.html:6", "has": "name=\"viewport\""}]` | CTFd/themes/core/templates/base.html:6, CTFd/themes/admin/templates/base.html |  |  |  |  |  |
| MajorLeagueCyber | autenticazione | external |  |  | The only OAuth provider of the login, named by default addresses in the code. |  | `[{"at": "CTFd/auth.py:521", "has": "auth.majorleaguecyber.org/oauth/authorize"}]` | CTFd/auth.py:521, CTFd/auth.py:559, CTFd/auth.py:580, CTFd/config.ini:388 | majorleaguecyber | provider | sign-in with an external account and team identity | OAuth 2 authorization code: browser redirect, then token and user API calls |  |
| SMTP server | servizio o API | external |  |  | The mail server named by MAIL_SERVER or by the mail_server setting. |  | `[{"at": "CTFd/utils/email/providers/smtp.py:80", "has": "smtplib.SMTP(host, port"}]` | CTFd/utils/email/providers/smtp.py:80, CTFd/config.ini:169 |  | provider | outgoing e-mail | mail protocol |  |
| Mailgun | servizio o API | external |  |  | The mail API used instead of SMTP when its key and base address are set. |  | `[{"at": "CTFd/utils/email/providers/mailgun.py:27", "has": "mailgun_base_url + \"/messages\""}]` | CTFd/utils/email/providers/mailgun.py:26, CTFd/config.ini:206 | mailgun | provider | outgoing e-mail | API calls |  |
| AWS S3 | servizio o API | external |  |  | The bucket, or an S3-compatible endpoint, that holds uploads when UPLOAD_PROVIDER is s3. |  | `[{"at": "CTFd/utils/uploads/uploaders.py:148", "has": "boto3.client("}]` | CTFd/utils/uploads/uploaders.py:148, CTFd/config.ini:240 | aws.s3 | provider | storage of the uploaded files | S3 API calls through boto3 and presigned download links |  |
| Redis | database | external |  |  | The cache server of the compose deployment. |  | `[{"at": "docker-compose.yml:67", "has": "image: redis:4"}]` | docker-compose.yml:67, CTFd/config.py:125, CTFd/utils/events/__init__.py:73 | redis | provider | cache, session store and channel of the live events | Redis protocol, keys and publish/subscribe |  |
| MariaDB | database | external |  |  | The database server of the compose deployment, also a CI service container. |  | `[{"at": "docker-compose.yml:51", "has": "image: mariadb:10.11"}]` | docker-compose.yml:51, .github/workflows/mariadb.yml:18 | mariadb | provider | database engine of the compose deployment | SQL over the network through PyMySQL |  |
| MySQL | database | external |  |  | MySQL 5.7 and 8.0, present only as CI service containers. |  | `[{"at": ".github/workflows/mysql.yml:18", "has": "image: mysql:5.7"}]` | .github/workflows/mysql.yml:18, .github/workflows/mysql8.yml:18 | mysql | provider | database engine the tests also run on | SQL over the network through PyMySQL |  |
| Postgres | database | external |  |  | PostgreSQL, present only as a CI service container. |  | `[{"at": ".github/workflows/postgres.yml:18", "has": "image: postgres"}]` | .github/workflows/postgres.yml:18 | postgresql | provider | database engine the tests also run on | SQL over the network through psycopg2 |  |
| SQLite | database | external |  |  | The embedded engine whose file CTFd/ctfd.db is the default database. |  | `[{"at": "CTFd/config.py:123", "has": "sqlite:///"}]` | CTFd/config.py:123, .github/workflows/sqlite.yml:40 | sqlite | provider | default database engine when no address is configured | a file beside the code, opened in process |  |
| Nginx | gateway | external |  |  | The proxy container of the compose deployment, on port 80. |  | `[{"at": "conf/nginx/http.conf:13", "has": "server ctfd:8000"}]` | docker-compose.yml:41, conf/nginx/http.conf:13 | nginx | provider | reverse proxy in front of the server | HTTP proxying to the server's port 8000 |  |
| GitHub | servizio o API | external |  |  | GitHub or a GitHub Enterprise server, one of the two git providers of the repository integration. |  | `[{"at": "CTFd/utils/git/github.py:14", "has": "https://api.github.com"}]` | CTFd/utils/git/github.py:13, CTFd/config.ini:402, .github/workflows/mirror-core-theme.yml:30 | github | piattaforma di integrazione | host of the ctfcli challenge repository and of its CI secrets | OAuth device login and REST API calls |  |
| GitLab | servizio o API | external |  |  | GitLab or a self-hosted instance, the other git provider of the repository integration. |  | `[{"at": "CTFd/utils/git/gitlab.py:12", "has": "https://gitlab.com"}]` | CTFd/utils/git/gitlab.py:12, CTFd/config.ini:413 | gitlab | piattaforma di integrazione | host of the ctfcli challenge repository and of its CI variables | OAuth device login and REST API calls |  |
| CTFd update server | servizio o API | external |  |  | The versioning service of ctfd.io. |  | `[{"at": "CTFd/utils/updates/__init__.py:59", "has": "https://versioning.ctfd.io/check"}]` | CTFd/utils/updates/__init__.py:59, CTFd/config.ini:301 |  | provider | notice of a newer version, in exchange for anonymous usage figures | one HTTPS GET at start and from the admin statistics page |  |
| GitHub Actions | servizio o API | external |  |  | The CI service that runs the workflows of the repository. |  | `[{"at": ".github/workflows/sqlite.yml:15", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/sqlite.yml:15, .github/workflows/docker-build.yml:9 | github.actions | provider | runner of the tests, the checks and the release | workflow files run on repository events |  |
| Docker Hub | servizio o API | external |  |  | The registry the release workflow logs in to first. |  | `[{"at": ".github/workflows/docker-build.yml:23", "has": "Login to DockerHub"}]` | .github/workflows/docker-build.yml:23 | docker-hub | provider | public registry of the released image | image push from the release workflow |  |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io, where the release workflow pushes the same tags. |  | `[{"at": ".github/workflows/docker-build.yml:31", "has": "registry: ghcr.io"}]` | .github/workflows/docker-build.yml:31 |  | provider | second registry of the released image | image push from the release workflow |  |
| Codecov | servizio o API | external |  |  | The coverage service every database workflow uploads to. |  | `[{"at": ".github/workflows/sqlite.yml:43", "has": "codecov/codecov-action"}]` | .github/workflows/sqlite.yml:43, .codecov.yml | codecov | provider | test coverage reports | upload of coverage.xml from the test workflows |  |
| Crowdin | servizio o API | external |  |  | The translation platform that maps messages.pot to the .po files. |  | `[{"at": "crowdin.yml:3", "has": "messages.pot"}]` | crowdin.yml:3 | crowdin | piattaforma di integrazione | translation of the message catalogue | file mapping of crowdin.yml, synchronised outside the repository |  |
| Secret key file | filesystem | external |  |  | The file .ctfd_secret_key in the working folder: the signing key generated at first start when SECRET_KEY is not set. |  | `[{"at": "CTFd/config.py:90", "has": ".ctfd_secret_key"}]` | CTFd/config.py:80, CTFd/config.py:90 |  |  |  |  |  |
| Temporary folder | filesystem | external |  |  | The system's temporary folder: the backup archive being built or imported and the drawn share images. |  | `[{"at": "CTFd/utils/social/__init__.py:142", "has": "tempfile.gettempdir()"}]` | CTFd/utils/social/__init__.py:142, CTFd/utils/exports/__init__.py:52, CTFd/utils/exports/__init__.py:515 |  |  |  |  |  |
| Cache folder | filesystem | external |  |  | The folder .data/filesystem_cache: the cache on disk used when no Redis address is configured. |  | `[{"at": "CTFd/config.py:151", "has": "filesystem_cache"}]` | CTFd/config.py:150 |  |  |  |  |  |
| Competition site | applicazione |  | CTFd | Browser | The pages players and visitors open, rendered by the server in the configured theme. | CTFd/views.py, CTFd/auth.py, CTFd/challenges.py, CTFd/scoreboard.py, CTFd/teams.py, CTFd/users.py, CTFd/share.py, CTFd/errors.py, CTFd/git.py, CTFd/forms, CTFd/themes/core, CTFd/themes/core-deprecated | `[{"at": "CTFd/__init__.py:336", "has": "app.register_blueprint(views)"}]` |  |  |  |  |  |  |
| Admin Panel | applicazione |  | CTFd | Browser | The pages under /admin, for administrators only, in their own theme. | CTFd/admin, CTFd/themes/admin | `[{"at": "CTFd/__init__.py:346", "has": "app.register_blueprint(admin)"}]` |  |  |  |  |  |  |
| REST API | servizio o API |  | CTFd |  | The JSON API under /api/v1 that both themes and access-token clients call. | CTFd/api, CTFd/schemas | `[{"at": "CTFd/api/__init__.py:34", "has": "url_prefix=\"/api/v1\""}]` |  |  |  |  |  |  |
| Application server | servizio o API |  | CTFd |  | The Flask application: the factory that wires the blueprints and the services every part shares. | CTFd/__init__.py, CTFd/config.py, CTFd/config.ini, CTFd/utils, CTFd/events, CTFd/constants, CTFd/exceptions, CTFd/translations, CTFd/fonts, CTFd/logs, CTFd/uploads, wsgi.py, serve.py | `[{"at": "CTFd/__init__.py:188", "has": "CTFdFlask(__name__)"}]` |  |  |  |  |  |  |
| Plugins | funzionalità |  | CTFd |  | The plugin folder loaded at start: the challenge types and the flag types ship as plugins. | CTFd/plugins | `[{"at": "CTFd/__init__.py:353", "has": "init_plugins(app)"}]` |  |  |  |  |  |  |
| Command line | funzionalità |  | CTFd |  | The commands and scripts an operator runs beside the server. | manage.py, CTFd/cli, populate.py, import.py, export.py, ping.py | `[{"at": "manage.py:7", "has": "FlaskGroup(app)"}]` |  |  |  |  |  |  |
| Database | database |  | CTFd | MariaDB, SQLite, MySQL, Postgres | The relational database of the competition, defined by the SQLAlchemy models and the Alembic migrations. | CTFd/models, migrations, CTFd/utils/migrations | `[{"at": "CTFd/models/__init__.py:12", "has": "db = SQLAlchemy()"}]` |  |  |  |  |  |  |
| Cache | database |  | CTFd | Redis, Cache folder | The key-value cache: sessions, memoized queries, rate-limit counters and import status. | CTFd/cache | `[{"at": "CTFd/cache/__init__.py:45", "has": "cache = CTFdCache()"}]` |  |  |  |  |  |  |
| Docker deployment | altro |  | CTFd |  | The image, its entrypoint and the compose file that start the server with its database, cache and proxy. | Dockerfile, docker-compose.yml, docker-entrypoint.sh, conf/nginx, .dockerignore, Vagrantfile, scripts, prepare.sh | `[{"at": "docker-compose.yml:3", "has": "build: ."}]` |  |  |  |  |  |  |
| CI workflows | altro |  | CTFd | GitHub Actions | The workflows that test, check and release the project, with the Makefile they call. | .github/workflows, CTFd/themes/core/.github/workflows, Makefile, .codecov.yml | `[{"at": ".github/workflows/sqlite.yml:36", "has": "uv run make test"}]` |  |  |  |  |  |  |
| Test suite | altro |  | CTFd |  | The pytest suite that drives the application through Flask's test client. | tests, CTFd/plugins/flags/tests | `[{"at": "tests/helpers.py:129", "has": "def create_ctfd"}]` |  |  |  |  |  |  |
| Setup | schermata |  | Competition site | Browser | The first-run wizard: name, mode, visibility, theme, dates and the administrator account. | CTFd/views.py::setup, CTFd/views.py::integrations, CTFd/themes/core/templates/setup.html, CTFd/themes/core/assets/js/setup.js, CTFd/forms/setup.py | `[{"at": "CTFd/views.py:78", "has": "\"/setup\""}]` |  |  |  |  |  | GET /setup, POST /setup, GET /setup/integrations, POST /setup/integrations |
| Git connector | servizio o API |  | Competition site |  | The routes that link a ctfcli challenge repository on GitHub or GitLab, during setup or later by an admin. | CTFd/git.py, CTFd/utils/git, CTFd/constants/git.py | `[{"at": "CTFd/git.py:19", "has": "url_prefix=\"/setup/git\""}]` |  |  |  |  |  | GET /setup/git, DELETE /setup/git, POST /setup/git/<provider_id>/device, POST /setup/git/<provider_id>/device/token, POST /setup/git/<provider_id>/token, GET /setup/git/<provider_id>/repositories, POST /setup/git/<provider_id>/repositories |
| Login | schermata |  | Competition site | Browser | The sign-in form with name or e-mail and password, and the sign-out link. | CTFd/auth.py::login, CTFd/auth.py::logout, CTFd/themes/core/templates/login.html, CTFd/forms/auth.py | `[{"at": "CTFd/auth.py:440", "has": "\"/login\""}]` |  |  |  |  |  | GET /login, POST /login, GET /logout |
| OAuth sign-in routes | autenticazione |  | Competition site |  | The two routes of the MajorLeagueCyber sign-in: the redirect to the provider and its return. | CTFd/auth.py::oauth_login, CTFd/auth.py::oauth_redirect, CTFd/utils/config/integrations.py | `[{"at": "CTFd/auth.py:516", "has": "\"/oauth\""}]` |  |  |  |  |  | GET /oauth, GET /redirect |
| Register | schermata |  | Competition site | Browser | The registration form, with the custom fields, the bracket and the registration code. | CTFd/auth.py::register, CTFd/themes/core/templates/register.html | `[{"at": "CTFd/auth.py:234", "has": "\"/register\""}]` |  |  |  |  |  | GET /register, POST /register |
| Email confirmation | schermata |  | Competition site | Browser | The page that asks to confirm the e-mail address, resends the link and receives it. | CTFd/auth.py::confirm, CTFd/themes/core/templates/confirm.html | `[{"at": "CTFd/auth.py:36", "has": "\"/confirm/<data>\""}]` |  |  |  |  |  | GET /confirm, POST /confirm, GET /confirm/<data>, POST /confirm/<data> |
| Reset Password | schermata |  | Competition site | Browser | The form that asks for a reset link and the one that sets the new password. | CTFd/auth.py::reset_password, CTFd/themes/core/templates/reset_password.html | `[{"at": "CTFd/auth.py:118", "has": "\"/reset_password/<data>\""}]` |  |  |  |  |  | GET /reset_password, POST /reset_password, GET /reset_password/<data>, POST /reset_password/<data> |
| Challenges | schermata |  | Competition site | Browser | The challenge board and the window of one challenge: description, files, hints, flag input, solves, rating. | CTFd/challenges.py, CTFd/themes/core/templates/challenges.html, CTFd/themes/core/templates/challenge.html, CTFd/themes/core/assets/js/challenges.js | `[{"at": "CTFd/challenges.py:19", "has": "\"/challenges\""}]` |  |  |  |  |  | GET /challenges |
| Scoreboard | schermata |  | Competition site | Browser | The standings table and the score graph of the top accounts. | CTFd/scoreboard.py, CTFd/themes/core/templates/scoreboard.html, CTFd/themes/core/assets/js/scoreboard.js | `[{"at": "CTFd/scoreboard.py:16", "has": "\"/scoreboard\""}]` |  |  |  |  |  | GET /scoreboard |
| Users | schermata |  | Competition site | Browser | The list of users, the public profile of one and the signed-in user's own profile. | CTFd/users.py, CTFd/themes/core/templates/users, CTFd/themes/core/assets/js/users | `[{"at": "CTFd/users.py:16", "has": "\"/users\""}]` |  |  |  |  |  | GET /users, GET /users/<int:user_id>, GET /profile, GET /user |
| Teams | schermata |  | Competition site | Browser | The list of teams, the public page of one and the member's own team page with its settings. | CTFd/teams.py::listing, CTFd/teams.py::public, CTFd/teams.py::private, CTFd/themes/core/templates/teams/teams.html, CTFd/themes/core/templates/teams/public.html, CTFd/themes/core/templates/teams/private.html, CTFd/themes/core/assets/js/teams | `[{"at": "CTFd/teams.py:22", "has": "\"/teams\""}]` |  |  |  |  |  | GET /teams, GET /teams/<int:team_id>, GET /team |
| Team enrollment | schermata |  | Competition site | Browser | The forms to create a team, to join one with its password and to accept an invite link. | CTFd/teams.py::new, CTFd/teams.py::join, CTFd/teams.py::invite, CTFd/themes/core/templates/teams/new_team.html, CTFd/themes/core/templates/teams/join_team.html, CTFd/themes/core/templates/teams/invite.html, CTFd/themes/core/templates/teams/team_enrollment.html, CTFd/forms/teams.py | `[{"at": "CTFd/teams.py:188", "has": "\"/teams/new\""}]` |  |  |  |  |  | GET /teams/new, POST /teams/new, GET /teams/join, POST /teams/join, GET /teams/invite, POST /teams/invite |
| Settings | schermata |  | Competition site | Browser | The signed-in user's profile form and the list of access tokens. | CTFd/views.py::settings, CTFd/themes/core/templates/settings.html, CTFd/themes/core/assets/js/settings.js, CTFd/forms/self.py | `[{"at": "CTFd/views.py:336", "has": "\"/settings\""}]` |  |  |  |  |  | GET /settings |
| Notifications | schermata |  | Competition site | Browser | The list of the announcements, and the alerts and toasts that show a new one on any page. | CTFd/views.py::notifications, CTFd/themes/core/templates/notifications.html, CTFd/themes/core/assets/js/notifications.js, CTFd/themes/core/assets/js/utils/notifications | `[{"at": "CTFd/views.py:330", "has": "\"/notifications\""}]` |  |  |  |  |  | GET /notifications |
| Content pages | schermata |  | Competition site | Browser | The index and every page an administrator wrote, plus the terms and the privacy policy. | CTFd/views.py::static_html, CTFd/views.py::tos, CTFd/views.py::privacy, CTFd/themes/core/templates/page.html, CTFd/themes/core/assets/js/page.js, CTFd/utils/config/pages.py | `[{"at": "CTFd/views.py:381", "has": "\"/<path:route>\""}]` |  |  |  |  |  | GET /, GET /<path:route>, GET /tos, GET /privacy |
| Error pages | schermata |  | Competition site | Browser | The pages for the 401, 403, 404, 429, 500 and 502 answers. | CTFd/errors.py, CTFd/themes/core/templates/errors | `[{"at": "CTFd/errors.py:15", "has": "errors/{}.html"}]` |  |  |  |  |  |  |
| File downloads | servizio o API |  | Competition site |  | The route that serves an uploaded file after the visibility, time and token checks. | CTFd/views.py::files | `[{"at": "CTFd/views.py:423", "has": "\"/files/<path:path>\""}]` |  |  |  |  |  | GET /files, GET /files/<path:path> |
| Theme assets | servizio o API |  | Competition site |  | The built scripts, styles, fonts and images of the themes, served from each theme's static folder. | CTFd/views.py::themes, CTFd/views.py::themes_beta, CTFd/themes/core/static, CTFd/themes/admin/static, CTFd/themes/core-deprecated/static | `[{"at": "CTFd/views.py:525", "has": "/themes/<theme>/static/<path:path>"}]` |  |  |  |  |  | GET /themes/<theme>/static/<path:path> |
| Health and diagnostics | servizio o API |  | Competition site |  | The health probe, the request dump of safe mode and robots.txt. | CTFd/views.py::healthcheck, CTFd/views.py::debug, CTFd/views.py::robots, CTFd/utils/health | `[{"at": "CTFd/views.py:570", "has": "\"/healthcheck\""}]` |  |  |  |  |  | GET /healthcheck, GET /debug, GET /robots.txt |
| Social share pages | servizio o API |  | Competition site |  | The public page and image a solve share link points to. | CTFd/share.py, CTFd/utils/social | `[{"at": "CTFd/share.py:24", "has": "\"/share/<type>\""}]` |  |  |  |  |  | GET /share/<type>, GET /share/<type>/assets/<path> |
| Admin Statistics | schermata |  | Admin Panel | Browser | The landing page of the panel: counts, solve graphs and the progression matrix. | CTFd/admin/__init__.py::view, CTFd/admin/statistics.py, CTFd/themes/admin/templates/statistics.html, CTFd/themes/admin/assets/js/pages/statistics.js, CTFd/themes/admin/assets/js/components/statistics | `[{"at": "CTFd/admin/statistics.py:10", "has": "\"/admin/statistics\""}]` |  |  |  |  |  | GET /admin, GET /admin/statistics |
| Admin Notifications | schermata |  | Admin Panel | Browser | The form that sends an announcement to everyone and the list of those sent. | CTFd/admin/notifications.py, CTFd/themes/admin/templates/notifications.html, CTFd/themes/admin/assets/js/pages/notifications.js, CTFd/themes/admin/assets/js/components/notifications | `[{"at": "CTFd/admin/notifications.py:8", "has": "\"/admin/notifications\""}]` |  |  |  |  |  | GET /admin/notifications |
| Admin Pages | schermata |  | Admin Panel | Browser | The list of content pages and the editor of one, with its preview. | CTFd/admin/pages.py, CTFd/themes/admin/templates/pages.html, CTFd/themes/admin/templates/editor.html, CTFd/themes/admin/templates/page.html, CTFd/themes/admin/assets/js/pages/pages.js, CTFd/themes/admin/assets/js/pages/editor.js | `[{"at": "CTFd/admin/pages.py:10", "has": "\"/admin/pages\""}]` |  |  |  |  |  | GET /admin/pages, GET /admin/pages/new, POST /admin/pages/preview, GET /admin/pages/<int:page_id> |
| Admin Users | schermata |  | Admin Panel | Browser | The list of users, the creation form and the page of one user with solves, awards, addresses and mail. | CTFd/admin/users.py, CTFd/themes/admin/templates/users, CTFd/themes/admin/templates/modals/users, CTFd/themes/admin/templates/modals/mail, CTFd/themes/admin/assets/js/pages/users.js, CTFd/themes/admin/assets/js/pages/user.js | `[{"at": "CTFd/admin/users.py:11", "has": "\"/admin/users\""}]` |  |  |  |  |  | GET /admin/users, GET /admin/users/new, GET /admin/users/<int:user_id> |
| Admin Teams | schermata |  | Admin Panel | Browser | The list of teams, the creation form and the page of one team with members, solves and awards. | CTFd/admin/teams.py, CTFd/themes/admin/templates/teams, CTFd/themes/admin/templates/modals/teams, CTFd/themes/admin/assets/js/pages/teams.js, CTFd/themes/admin/assets/js/pages/team.js, CTFd/themes/admin/assets/js/components/teams | `[{"at": "CTFd/admin/teams.py:9", "has": "\"/admin/teams\""}]` |  |  |  |  |  | GET /admin/teams, GET /admin/teams/new, GET /admin/teams/<int:team_id> |
| Admin Scoreboard | schermata |  | Admin Panel | Browser | The standings with hidden accounts, where accounts are hidden or shown. | CTFd/admin/scoreboard.py, CTFd/themes/admin/templates/scoreboard.html, CTFd/themes/admin/templates/scoreboard, CTFd/themes/admin/assets/js/pages/scoreboard.js | `[{"at": "CTFd/admin/scoreboard.py:9", "has": "\"/admin/scoreboard\""}]` |  |  |  |  |  | GET /admin/scoreboard |
| Admin Challenges | schermata |  | Admin Panel | Browser | The list of challenges, the creation form and the editor of one: flags, files, hints, tags, topics, requirements, solution. | CTFd/admin/challenges.py, CTFd/themes/admin/templates/challenges, CTFd/themes/admin/templates/modals/challenges, CTFd/themes/admin/assets/js/pages/challenges.js, CTFd/themes/admin/assets/js/pages/challenge.js, CTFd/themes/admin/assets/js/challenges, CTFd/themes/admin/assets/js/components/flags, CTFd/themes/admin/assets/js/components/hints, CTFd/themes/admin/assets/js/components/files, CTFd/themes/admin/assets/js/components/tags, CTFd/themes/admin/assets/js/components/topics, CTFd/themes/admin/assets/js/components/requirements, CTFd/themes/admin/assets/js/components/next, CTFd/themes/admin/assets/js/components/solution, CTFd/themes/admin/assets/js/components/ratings | `[{"at": "CTFd/admin/challenges.py:12", "has": "\"/admin/challenges\""}]` |  |  |  |  |  | GET /admin/challenges, GET /admin/challenges/new, GET /admin/challenges/<int:challenge_id>, GET /admin/challenges/preview/<int:challenge_id> |
| Admin Modules | schermata |  | Admin Panel | Browser | The groups of challenges that can be reserved to audiences. | CTFd/admin/modules.py, CTFd/themes/admin/templates/modules, CTFd/themes/admin/assets/js/pages/module.js | `[{"at": "CTFd/admin/modules.py:9", "has": "\"/admin/modules\""}]` |  |  |  |  |  | GET /admin/modules, GET /admin/modules/new, GET /admin/modules/<int:module_id> |
| Admin Audiences | schermata |  | Admin Panel | Browser | The groups of users or teams that may access a module. | CTFd/admin/audiences.py, CTFd/themes/admin/templates/audiences, CTFd/themes/admin/assets/js/pages/audience.js | `[{"at": "CTFd/admin/audiences.py:10", "has": "\"/admin/audiences\""}]` |  |  |  |  |  | GET /admin/audiences, GET /admin/audiences/new, GET /admin/audiences/<int:audience_id> |
| Admin Submissions | schermata |  | Admin Panel | Browser | Every submitted flag, correct or not, with the actions to mark or delete them. | CTFd/admin/submissions.py, CTFd/themes/admin/templates/submissions.html, CTFd/themes/admin/assets/js/pages/submissions.js | `[{"at": "CTFd/admin/submissions.py:11", "has": "\"/admin/submissions/<submission_type>\""}]` |  |  |  |  |  | GET /admin/submissions, GET /admin/submissions/<submission_type> |
| Admin Config | schermata |  | Admin Panel | Browser | The settings of the competition in sections: general, visibility, time, e-mail, theme, fields, brackets, legal, backup. | CTFd/admin/__init__.py::config, CTFd/themes/admin/templates/config.html, CTFd/themes/admin/templates/configs, CTFd/themes/admin/templates/integrations.html, CTFd/themes/admin/assets/js/pages/configs.js, CTFd/themes/admin/assets/js/components/configs | `[{"at": "CTFd/admin/__init__.py:191", "has": "\"/admin/config\""}]` |  |  |  |  |  | GET /admin/config, POST /admin/config |
| Admin Import and Export | schermata |  | Admin Panel | Browser | The backup section: download an export, upload one, and import or export CSV tables. | CTFd/admin/__init__.py::import_ctf, CTFd/admin/__init__.py::export_ctf, CTFd/admin/__init__.py::import_csv, CTFd/admin/__init__.py::export_csv, CTFd/themes/admin/templates/import.html, CTFd/themes/admin/templates/configs/backup.html | `[{"at": "CTFd/admin/__init__.py:110", "has": "\"/admin/import\""}]` |  |  |  |  |  | GET /admin/import, POST /admin/import, GET /admin/export, POST /admin/export, POST /admin/import/csv, GET /admin/export/csv |
| Admin Reset | schermata |  | Admin Panel | Browser | The form that deletes chosen kinds of data: pages, notifications, challenges, accounts, submissions. | CTFd/admin/__init__.py::reset, CTFd/themes/admin/templates/reset.html, CTFd/themes/admin/assets/js/pages/reset.js | `[{"at": "CTFd/admin/__init__.py:223", "has": "\"/admin/reset\""}]` |  |  |  |  |  | GET /admin/reset, POST /admin/reset |
| Admin Plugin configuration | schermata |  | Admin Panel | Browser | The configuration page a plugin ships as config.html, and the route that saves its values. | CTFd/admin/__init__.py::plugin | `[{"at": "CTFd/admin/__init__.py:82", "has": "\"/admin/plugins/<plugin>\""}]` |  |  |  |  |  | GET /admin/plugins/<plugin>, POST /admin/plugins/<plugin> |
| Challenges API | servizio o API |  | REST API |  | Challenges: list, detail, creation, change, the attempt of a flag, and the solves, files, tags, hints, flags and ratings of one. | CTFd/api/v1/challenges.py, CTFd/schemas/challenges.py, CTFd/schemas/ratings.py | `[{"at": "CTFd/api/__init__.py:56", "has": "add_namespace(challenges_namespace"}]` |  |  |  |  |  | GET /api/v1/challenges, POST /api/v1/challenges, GET /api/v1/challenges/types, GET /api/v1/challenges/<challenge_id>, PATCH /api/v1/challenges/<challenge_id>, DELETE /api/v1/challenges/<challenge_id>, POST /api/v1/challenges/attempt, GET /api/v1/challenges/<challenge_id>/solves, GET /api/v1/challenges/<challenge_id>/files, GET /api/v1/challenges/<challenge_id>/tags, GET /api/v1/challenges/<challenge_id>/topics, GET /api/v1/challenges/<challenge_id>/hints, GET /api/v1/challenges/<challenge_id>/flags, GET /api/v1/challenges/<challenge_id>/requirements, GET /api/v1/challenges/<challenge_id>/ratings, PUT /api/v1/challenges/<challenge_id>/ratings, GET /api/v1/challenges/<challenge_id>/solution |
| Tags API | servizio o API |  | REST API |  | The tags shown on a challenge. | CTFd/api/v1/tags.py, CTFd/schemas/tags.py | `[{"at": "CTFd/api/__init__.py:57", "has": "add_namespace(tags_namespace"}]` |  |  |  |  |  | GET /api/v1/tags, POST /api/v1/tags, GET /api/v1/tags/<tag_id>, PATCH /api/v1/tags/<tag_id>, DELETE /api/v1/tags/<tag_id> |
| Topics API | servizio o API |  | REST API |  | The topics, admin-only labels of a challenge. | CTFd/api/v1/topics.py, CTFd/schemas/topics.py | `[{"at": "CTFd/api/__init__.py:58", "has": "add_namespace(topics_namespace"}]` |  |  |  |  |  | GET /api/v1/topics, POST /api/v1/topics, DELETE /api/v1/topics, GET /api/v1/topics/<topic_id>, DELETE /api/v1/topics/<topic_id> |
| Awards API | servizio o API |  | REST API |  | Points given or taken outside a challenge. | CTFd/api/v1/awards.py, CTFd/schemas/awards.py | `[{"at": "CTFd/api/__init__.py:59", "has": "add_namespace(awards_namespace"}]` |  |  |  |  |  | GET /api/v1/awards, POST /api/v1/awards, GET /api/v1/awards/<award_id>, DELETE /api/v1/awards/<award_id> |
| Hints API | servizio o API |  | REST API |  | The hints of a challenge, shown whole only once unlocked. | CTFd/api/v1/hints.py, CTFd/schemas/hints.py | `[{"at": "CTFd/api/__init__.py:60", "has": "add_namespace(hints_namespace"}]` |  |  |  |  |  | GET /api/v1/hints, POST /api/v1/hints, GET /api/v1/hints/<hint_id>, PATCH /api/v1/hints/<hint_id>, DELETE /api/v1/hints/<hint_id> |
| Flags API | servizio o API |  | REST API |  | The accepted answers of a challenge and the flag types, for admins. | CTFd/api/v1/flags.py, CTFd/schemas/flags.py | `[{"at": "CTFd/api/__init__.py:61", "has": "add_namespace(flags_namespace"}]` |  |  |  |  |  | GET /api/v1/flags, POST /api/v1/flags, GET /api/v1/flags/types, GET /api/v1/flags/types/<type_name>, GET /api/v1/flags/<flag_id>, PATCH /api/v1/flags/<flag_id>, DELETE /api/v1/flags/<flag_id> |
| Submissions API | servizio o API |  | REST API |  | The recorded attempts, listed, marked correct or deleted by admins. | CTFd/api/v1/submissions.py, CTFd/schemas/submissions.py | `[{"at": "CTFd/api/__init__.py:62", "has": "add_namespace(submissions_namespace"}]` |  |  |  |  |  | GET /api/v1/submissions, POST /api/v1/submissions, GET /api/v1/submissions/<submission_id>, PATCH /api/v1/submissions/<submission_id>, DELETE /api/v1/submissions/<submission_id> |
| Scoreboard API | servizio o API |  | REST API |  | The standings and the score history of the top accounts. | CTFd/api/v1/scoreboard.py | `[{"at": "CTFd/api/__init__.py:63", "has": "add_namespace(scoreboard_namespace"}]` |  |  |  |  |  | GET /api/v1/scoreboard, GET /api/v1/scoreboard/top/<int:count> |
| Teams API | servizio o API |  | REST API |  | Teams: list, one team, the member's own team, members, invite codes, solves, fails and awards. | CTFd/api/v1/teams.py, CTFd/schemas/teams.py | `[{"at": "CTFd/api/__init__.py:64", "has": "add_namespace(teams_namespace"}]` |  |  |  |  |  | GET /api/v1/teams, POST /api/v1/teams, GET /api/v1/teams/<int:team_id>, PATCH /api/v1/teams/<int:team_id>, DELETE /api/v1/teams/<int:team_id>, GET /api/v1/teams/me, PATCH /api/v1/teams/me, DELETE /api/v1/teams/me, POST /api/v1/teams/me/members, GET /api/v1/teams/<team_id>/members, POST /api/v1/teams/<team_id>/members, DELETE /api/v1/teams/<team_id>/members, GET /api/v1/teams/me/solves, GET /api/v1/teams/me/fails, GET /api/v1/teams/me/awards, GET /api/v1/teams/<team_id>/solves, GET /api/v1/teams/<team_id>/fails, GET /api/v1/teams/<team_id>/awards |
| Users API | servizio o API |  | REST API |  | Users: list, one user, the signed-in user, solves, fails, awards, and an e-mail to one user. | CTFd/api/v1/users.py, CTFd/schemas/users.py | `[{"at": "CTFd/api/__init__.py:65", "has": "add_namespace(users_namespace"}]` |  |  |  |  |  | GET /api/v1/users, POST /api/v1/users, GET /api/v1/users/<int:user_id>, PATCH /api/v1/users/<int:user_id>, DELETE /api/v1/users/<int:user_id>, GET /api/v1/users/me, PATCH /api/v1/users/me, GET /api/v1/users/me/submissions, GET /api/v1/users/me/solves, GET /api/v1/users/me/fails, GET /api/v1/users/me/awards, GET /api/v1/users/<user_id>/solves, GET /api/v1/users/<user_id>/fails, GET /api/v1/users/<user_id>/awards, POST /api/v1/users/<int:user_id>/email |
| Statistics API | servizio o API |  | REST API |  | The counts and distributions of the admin statistics page. | CTFd/api/v1/statistics | `[{"at": "CTFd/api/__init__.py:66", "has": "add_namespace(statistics_namespace"}]` |  |  |  |  |  | GET /api/v1/statistics/challenges/<column>, GET /api/v1/statistics/challenges/solves, GET /api/v1/statistics/challenges/solves/percentages, GET /api/v1/statistics/progression/matrix, GET /api/v1/statistics/scores/distribution, GET /api/v1/statistics/submissions/<column>, GET /api/v1/statistics/teams, GET /api/v1/statistics/users, GET /api/v1/statistics/users/<column> |
| Files API | servizio o API |  | REST API |  | The uploaded files of challenges, pages and solutions, for admins. | CTFd/api/v1/files.py, CTFd/schemas/files.py | `[{"at": "CTFd/api/__init__.py:67", "has": "add_namespace(files_namespace"}]` |  |  |  |  |  | GET /api/v1/files, POST /api/v1/files, GET /api/v1/files/<file_id>, DELETE /api/v1/files/<file_id> |
| Notifications API | servizio o API |  | REST API |  | The announcements: read by everyone, sent and deleted by admins. | CTFd/api/v1/notifications.py, CTFd/schemas/notifications.py | `[{"at": "CTFd/api/__init__.py:68", "has": "add_namespace(notifications_namespace"}]` |  |  |  |  |  | GET /api/v1/notifications, HEAD /api/v1/notifications, POST /api/v1/notifications, GET /api/v1/notifications/<notification_id>, DELETE /api/v1/notifications/<notification_id> |
| Configs API | servizio o API |  | REST API |  | The settings of the competition and the custom fields of users and teams, for admins. | CTFd/api/v1/config.py, CTFd/schemas/config.py, CTFd/schemas/fields.py | `[{"at": "CTFd/api/__init__.py:69", "has": "add_namespace(configs_namespace"}]` |  |  |  |  |  | GET /api/v1/configs, POST /api/v1/configs, PATCH /api/v1/configs, GET /api/v1/configs/<config_key>, PATCH /api/v1/configs/<config_key>, DELETE /api/v1/configs/<config_key>, GET /api/v1/configs/fields, POST /api/v1/configs/fields, GET /api/v1/configs/fields/<field_id>, PATCH /api/v1/configs/fields/<field_id>, DELETE /api/v1/configs/fields/<field_id> |
| Pages API | servizio o API |  | REST API |  | The content pages, for admins. | CTFd/api/v1/pages.py, CTFd/schemas/pages.py | `[{"at": "CTFd/api/__init__.py:70", "has": "add_namespace(pages_namespace"}]` |  |  |  |  |  | GET /api/v1/pages, POST /api/v1/pages, GET /api/v1/pages/<page_id>, PATCH /api/v1/pages/<page_id>, DELETE /api/v1/pages/<page_id> |
| Unlocks API | servizio o API |  | REST API |  | The purchase of a hint or of a solution with points. | CTFd/api/v1/unlocks.py, CTFd/schemas/unlocks.py | `[{"at": "CTFd/api/__init__.py:71", "has": "add_namespace(unlocks_namespace"}]` |  |  |  |  |  | GET /api/v1/unlocks, POST /api/v1/unlocks |
| Tokens API | servizio o API |  | REST API |  | The access tokens of the signed-in user. | CTFd/api/v1/tokens.py, CTFd/schemas/tokens.py | `[{"at": "CTFd/api/__init__.py:72", "has": "add_namespace(tokens_namespace"}]` |  |  |  |  |  | GET /api/v1/tokens, POST /api/v1/tokens, GET /api/v1/tokens/<token_id>, DELETE /api/v1/tokens/<token_id> |
| Comments API | servizio o API |  | REST API |  | The admin notes on a challenge, a user, a team or a page. | CTFd/api/v1/comments.py, CTFd/schemas/comments.py | `[{"at": "CTFd/api/__init__.py:73", "has": "add_namespace(comments_namespace"}]` |  |  |  |  |  | GET /api/v1/comments, POST /api/v1/comments, DELETE /api/v1/comments/<comment_id> |
| Shares API | servizio o API |  | REST API |  | The link that shares a solve on a social network. | CTFd/api/v1/shares.py | `[{"at": "CTFd/api/__init__.py:74", "has": "add_namespace(shares_namespace"}]` |  |  |  |  |  | POST /api/v1/shares |
| Brackets API | servizio o API |  | REST API |  | The scoreboard brackets accounts choose at registration. | CTFd/api/v1/brackets.py, CTFd/schemas/brackets.py | `[{"at": "CTFd/api/__init__.py:75", "has": "add_namespace(brackets_namespace"}]` |  |  |  |  |  | GET /api/v1/brackets, POST /api/v1/brackets, PATCH /api/v1/brackets/<int:bracket_id>, DELETE /api/v1/brackets/<int:bracket_id> |
| Audiences API | servizio o API |  | REST API |  | The audiences and their members, for admins. | CTFd/api/v1/audiences.py, CTFd/schemas/audiences.py | `[{"at": "CTFd/api/__init__.py:76", "has": "add_namespace(audiences_namespace"}]` |  |  |  |  |  | GET /api/v1/audiences, POST /api/v1/audiences, GET /api/v1/audiences/<int:audience_id>, PATCH /api/v1/audiences/<int:audience_id>, DELETE /api/v1/audiences/<int:audience_id>, GET /api/v1/audiences/<int:audience_id>/members, POST /api/v1/audiences/<int:audience_id>/members, DELETE /api/v1/audiences/<int:audience_id>/members/<int:member_id> |
| Modules API | servizio o API |  | REST API |  | The modules, their challenges and the audiences that may access them, for admins. | CTFd/api/v1/modules.py, CTFd/schemas/modules.py | `[{"at": "CTFd/api/__init__.py:77", "has": "add_namespace(modules_namespace"}]` |  |  |  |  |  | GET /api/v1/modules, POST /api/v1/modules, GET /api/v1/modules/<int:module_id>, PATCH /api/v1/modules/<int:module_id>, DELETE /api/v1/modules/<int:module_id>, GET /api/v1/modules/<int:module_id>/challenges, POST /api/v1/modules/<int:module_id>/challenges, GET /api/v1/modules/<int:module_id>/audiences, POST /api/v1/modules/<int:module_id>/audiences, DELETE /api/v1/modules/<int:module_id>/audiences/<int:audience_id> |
| Exports API | servizio o API |  | REST API |  | A backup archive on request, for admins and their tokens. | CTFd/api/v1/exports.py | `[{"at": "CTFd/api/__init__.py:78", "has": "add_namespace(exports_namespace"}]` |  |  |  |  |  | POST /api/v1/exports/raw |
| Solutions API | servizio o API |  | REST API |  | The written solution of a challenge, visible once released or unlocked. | CTFd/api/v1/solutions.py, CTFd/schemas/solutions.py | `[{"at": "CTFd/api/__init__.py:79", "has": "add_namespace(solutions_namespace"}]` |  |  |  |  |  | GET /api/v1/solutions, POST /api/v1/solutions, GET /api/v1/solutions/<solution_id>, PATCH /api/v1/solutions/<solution_id>, DELETE /api/v1/solutions/<solution_id> |
| Configuration | funzionalità |  | Application server |  | The settings of the server: config.ini, whose empty keys are filled from the environment, and the settings kept in the database. | CTFd/config.py, CTFd/config.ini, CTFd/utils/config, CTFd/utils/__init__.py, CTFd/constants/config.py | `[{"at": "CTFd/config.py:98", "has": "EnvInterpolation()"}]` |  |  |  |  |  |  |
| Sessions and access control | autenticazione |  | Application server |  | The server-side session, the access-token lookup, the CSRF nonce, the bans, the rate limits and the decorators that gate routes. | CTFd/utils/sessions, CTFd/utils/security, CTFd/utils/decorators, CTFd/utils/user, CTFd/utils/initialization/__init__.py::init_request_processors, CTFd/utils/crypto | `[{"at": "CTFd/utils/security/auth.py:15", "has": "def login_user"}]` |  |  |  |  |  |  |
| E-mail sending | funzionalità |  | Application server |  | The messages the server writes (confirmation, reset, registration, account created) and the provider that sends them. | CTFd/utils/email, CTFd/constants/email.py, CTFd/utils/security/email.py | `[{"at": "CTFd/utils/email/__init__.py:29", "has": "def sendmail"}]` |  |  |  |  |  |  |
| Upload storage | funzionalità |  | Application server |  | The uploader that stores, serves and deletes files, on disk or on S3. | CTFd/utils/uploads | `[{"at": "CTFd/utils/uploads/__init__.py:9", "has": "\"s3\": S3Uploader"}]` |  |  |  |  |  |  |
| Upload folder | filesystem |  | Application server |  | The folder of the uploaded files, CTFd/uploads or the one UPLOAD_FOLDER names. | CTFd/uploads | `[{"at": "CTFd/config.py:252", "has": "UPLOAD_FOLDER"}]` |  |  |  |  |  |  |
| Log files | filesystem |  | Application server |  | The rotating files submissions.log, logins.log and registrations.log of the log folder. | CTFd/logs, CTFd/utils/logging | `[{"at": "CTFd/utils/initialization/__init__.py:161", "has": "submissions.log"}]` |  |  |  |  |  |  |
| Event stream | servizio o API |  | Application server |  | The server-sent events a signed-in page listens to, fed in process or through a Redis channel. | CTFd/events, CTFd/utils/events | `[{"at": "CTFd/events/__init__.py:10", "has": "\"/events\""}]` |  |  |  |  |  | GET /events |
| Update check | funzionalità |  | Application server |  | The request that asks the update server for the latest version and keeps its answer in the settings. | CTFd/utils/updates | `[{"at": "CTFd/utils/updates/__init__.py:15", "has": "def update_check"}]` |  |  |  |  |  |  |
| Export and import | funzionalità |  | Application server |  | The backup archive of the database and the uploads, its import, and the CSV loaders and dumps. | CTFd/utils/exports, CTFd/utils/csv | `[{"at": "CTFd/utils/exports/__init__.py:41", "has": "def export_ctf"}]` |  |  |  |  |  |  |
| Scoring | funzionalità |  | Application server |  | The cached queries behind the standings, the solve counts and the challenges an account may see. | CTFd/utils/scores, CTFd/utils/scoreboard, CTFd/utils/challenges, CTFd/utils/modules | `[{"at": "CTFd/utils/scores/__init__.py:11", "has": "def get_standings"}]` |  |  |  |  |  |  |
| Localisation | funzionalità |  | Application server |  | The message catalogues of Flask-Babel and the choice of the language of a request. | CTFd/translations, CTFd/constants/languages.py, CTFd/utils/user/__init__.py::get_locale, messages.pot, babel.cfg, crowdin.yml | `[{"at": "CTFd/__init__.py:257", "has": "babel.locale_selector_func = get_locale"}]` |  |  |  |  |  |  |
| Challenge types | funzionalità |  | Plugins |  | The standard and the dynamic-value challenge: how one is created, read, attempted and solved, with its form assets. | CTFd/plugins/challenges, CTFd/plugins/dynamic_challenges | `[{"at": "CTFd/plugins/challenges/__init__.py:368", "has": "CHALLENGE_CLASSES = {\"standard\""}]` |  |  |  |  |  | GET /plugins/challenges/assets/<path:path>, GET /plugins/dynamic_challenges/assets/<path:path> |
| Flag types | funzionalità |  | Plugins |  | The static and the regex flag: how a submission is compared with the stored answer. | CTFd/plugins/flags | `[{"at": "CTFd/plugins/flags/__init__.py:75", "has": "def get_flag_class"}]` |  |  |  |  |  | GET /plugins/flags/assets/<path:path> |
| Plugin loader | funzionalità |  | Plugins |  | The start-up import of every folder of CTFd/plugins and the helpers a plugin registers assets, scripts and menus with. | CTFd/plugins/__init__.py, CTFd/plugins/migrations.py, CTFd/utils/plugins | `[{"at": "CTFd/plugins/__init__.py:215", "has": "module.load(app)"}]` |  |  |  |  |  |  |
| Management commands | funzionalità |  | Command line |  | The flask commands get_config, set_config, build, export_ctf and import_ctf, the older import and export scripts and the database wait script. | manage.py, CTFd/cli, import.py, export.py, ping.py | `[{"at": "CTFd/cli/__init__.py:73", "has": "\"import_ctf\""}]` |  |  |  |  |  |  |
| Demo data script | funzionalità |  | Command line |  | The script that fills a database with generated users, teams, challenges, solves and awards. | populate.py | `[{"at": "populate.py:47", "has": "app = create_app()"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account, player or admin. | CTFd/models/__init__.py::Users, CTFd/models/__init__.py::Admins, store:database/users, store:database/admins | `[{"at": "CTFd/models/__init__.py:401", "has": "__tablename__ = \"users\""}]` |  |  |  |  |  |  |
| Team | entità |  | Database | Database | A team of users, with its captain and password. | CTFd/models/__init__.py::Teams, store:database/teams | `[{"at": "CTFd/models/__init__.py:627", "has": "__tablename__ = \"teams\""}]` |  |  |  |  |  |  |
| Challenge | entità |  | Database | Database | A task with its value, category, state and type. | CTFd/models/__init__.py::Challenges, CTFd/plugins/dynamic_challenges/__init__.py::DynamicChallenge, store:database/challenges | `[{"at": "CTFd/models/__init__.py:111", "has": "__tablename__ = \"challenges\""}]` |  |  |  |  |  |  |
| Flag | entità |  | Database | Database | An accepted answer of a challenge. | CTFd/models/__init__.py::Flags, store:database/flags | `[{"at": "CTFd/models/__init__.py:382", "has": "__tablename__ = \"flags\""}]` |  |  |  |  |  |  |
| Hint | entità |  | Database | Database | A hint of a challenge, with its cost. | CTFd/models/__init__.py::Hints, store:database/hints | `[{"at": "CTFd/models/__init__.py:197", "has": "__tablename__ = \"hints\""}]` |  |  |  |  |  |  |
| Tag | entità |  | Database | Database | A public label of a challenge. | CTFd/models/__init__.py::Tags, store:database/tags | `[{"at": "CTFd/models/__init__.py:279", "has": "__tablename__ = \"tags\""}]` |  |  |  |  |  |  |
| Topic | entità |  | Database | Database | An admin-only label of challenges. | CTFd/models/__init__.py::Topics, CTFd/models/__init__.py::ChallengeTopics, store:database/topics, store:database/challenge_topics | `[{"at": "CTFd/models/__init__.py:291", "has": "__tablename__ = \"topics\""}]` |  |  |  |  |  |  |
| Solution | entità |  | Database | Database | The written solution of a challenge. | CTFd/models/__init__.py::Solutions, store:database/solutions | `[{"at": "CTFd/models/__init__.py:316", "has": "__tablename__ = \"solutions\""}]` |  |  |  |  |  |  |
| File | entità |  | Database | Database | The record of an uploaded file: its location and the challenge, page or solution it belongs to. | CTFd/models/__init__.py::Files, store:database/files | `[{"at": "CTFd/models/__init__.py:339", "has": "__tablename__ = \"files\""}]` |  |  |  |  |  |  |
| Submission | entità |  | Database | Database | An attempt on a challenge: correct (a solve), incorrect, partial, discarded or rate-limited. | CTFd/models/__init__.py::Submissions, CTFd/models/__init__.py::Solves, store:database/submissions, store:database/solves | `[{"at": "CTFd/models/__init__.py:880", "has": "__tablename__ = \"submissions\""}]` |  |  |  |  |  |  |
| Award | entità |  | Database | Database | Points added or removed outside a solve, such as the cost of a hint. | CTFd/models/__init__.py::Awards, store:database/awards | `[{"at": "CTFd/models/__init__.py:243", "has": "__tablename__ = \"awards\""}]` |  |  |  |  |  |  |
| Unlock | entità |  | Database | Database | A hint or solution an account has bought. | CTFd/models/__init__.py::Unlocks, store:database/unlocks | `[{"at": "CTFd/models/__init__.py:982", "has": "__tablename__ = \"unlocks\""}]` |  |  |  |  |  |  |
| Notification | entità |  | Database | Database | An announcement sent to everyone. | CTFd/models/__init__.py::Notifications, store:database/notifications | `[{"at": "CTFd/models/__init__.py:56", "has": "__tablename__ = \"notifications\""}]` |  |  |  |  |  |  |
| Page | entità |  | Database | Database | A content page with its route. | CTFd/models/__init__.py::Pages, store:database/pages | `[{"at": "CTFd/models/__init__.py:79", "has": "__tablename__ = \"pages\""}]` |  |  |  |  |  |  |
| Configuration value | entità |  | Database | Database, Cache | A setting of the competition kept as a key and a value, memoized in the cache. | CTFd/models/__init__.py::Configs, store:database/config, CTFd/utils/__init__.py::_get_config | `[{"at": "CTFd/models/__init__.py:1037", "has": "__tablename__ = \"config\""}]` |  |  |  |  |  |  |
| Token | entità |  | Database | Database | An access token of a user for the API. | CTFd/models/__init__.py::Tokens, CTFd/models/__init__.py::UserTokens, store:database/tokens | `[{"at": "CTFd/models/__init__.py:1047", "has": "__tablename__ = \"tokens\""}]` |  |  |  |  |  |  |
| Comment | entità |  | Database | Database | An admin note on a challenge, user, team or page. | CTFd/models/__init__.py::Comments, store:database/comments | `[{"at": "CTFd/models/__init__.py:1075", "has": "__tablename__ = \"comments\""}]` |  |  |  |  |  |  |
| Custom field | entità |  | Database | Database | An extra field of users or teams, and the answers given to it. | CTFd/models/__init__.py::Fields, CTFd/models/__init__.py::FieldEntries, store:database/fields, store:database/field_entries | `[{"at": "CTFd/models/__init__.py:1116", "has": "__tablename__ = \"fields\""}]` |  |  |  |  |  |  |
| Bracket | entità |  | Database | Database | A division of the scoreboard. | CTFd/models/__init__.py::Brackets, store:database/brackets | `[{"at": "CTFd/models/__init__.py:1176", "has": "__tablename__ = \"brackets\""}]` |  |  |  |  |  |  |
| Tracking record | entità |  | Database | Database | An address and user agent a user was seen with, and when. | CTFd/models/__init__.py::Tracking, store:database/tracking | `[{"at": "CTFd/models/__init__.py:1016", "has": "__tablename__ = \"tracking\""}]` |  |  |  |  |  |  |
| Audience | entità |  | Database | Database | A group of users or teams. | CTFd/models/__init__.py::Audiences, CTFd/models/__init__.py::AudienceMembers, store:database/audiences, store:database/audience_members | `[{"at": "CTFd/models/__init__.py:1184", "has": "__tablename__ = \"audiences\""}]` |  |  |  |  |  |  |
| Module | entità |  | Database | Database | A group of challenges and the audiences that may access it. | CTFd/models/__init__.py::Modules, CTFd/models/__init__.py::ModuleAudienceAccess, store:database/modules, store:database/module_audience_access | `[{"at": "CTFd/models/__init__.py:1235", "has": "__tablename__ = \"modules\""}]` |  |  |  |  |  |  |
| Rating | entità |  | Database | Database | A solver's vote and review of a challenge. | CTFd/models/__init__.py::Ratings, store:database/ratings | `[{"at": "CTFd/models/__init__.py:1266", "has": "__tablename__ = \"ratings\""}]` |  |  |  |  |  |  |
| Database test workflows | altro |  | CI workflows | GitHub Actions | Five workflows that run the test suite on SQLite, MySQL 5.7, MySQL 8.0, MariaDB and PostgreSQL. | .github/workflows/sqlite.yml, .github/workflows/mysql.yml, .github/workflows/mysql8.yml, .github/workflows/mariadb.yml, .github/workflows/postgres.yml | `[{"at": ".github/workflows/mysql.yml:48", "has": "uv run make test"}]` |  |  |  |  |  |  |
| Linting workflow | altro |  | CI workflows | GitHub Actions | The workflow that lints Python, the themes, the Dockerfile, the compose file and the translations, and checks the generated files are current. | .github/workflows/lint.yml | `[{"at": ".github/workflows/lint.yml:36", "has": "uv run make lint"}]` |  |  |  |  |  |  |
| Theme verification workflow | altro |  | CI workflows | GitHub Actions | The workflow that rebuilds both themes and fails when the committed static files differ. | .github/workflows/verify-themes.yml | `[{"at": ".github/workflows/verify-themes.yml:37", "has": "yarn verify"}]` |  |  |  |  |  |  |
| Docker image release workflow | altro |  | CI workflows | GitHub Actions | The workflow that builds the image for two platforms and pushes it when a release is published. | .github/workflows/docker-build.yml | `[{"at": ".github/workflows/docker-build.yml:35", "has": "docker/build-push-action"}]` |  |  |  |  |  |  |
| Core theme mirror workflow | altro |  | CI workflows | GitHub Actions | The workflow that pushes the folder of the core theme to its own repository, which keeps the theme's two workflows. | .github/workflows/mirror-core-theme.yml, CTFd/themes/core/.github/workflows | `[{"at": ".github/workflows/mirror-core-theme.yml:30", "has": "git subtree push"}]` |  |  |  |  |  |  |

## 4. Flows

### Registration of an account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Register, User, Custom field, Sessions and access control, E-mail sending, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Register | the registration form is submitted (POST /register) |

**Effects**

| node | what |
| --- | --- |
| User | the account exists |
| Sessions and access control | the new user is signed in |
| E-mail sending | a verification or welcome message is requested |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Register | registration form | attiva | CTFd/themes/core/templates/register.html:29 | <form method="post" |
| 2 | Register | User | new account | scrive | CTFd/auth.py:388 | db.session.add(user) |
| 3 | Register | Custom field | answers to the custom fields | scrive | CTFd/auth.py:393 | UserFieldEntries( |
| 4 | Register | Sessions and access control | session of the new user | chiama | CTFd/auth.py:399 | login_user(user) |
| 5 | Register | E-mail sending | address to verify | chiama | CTFd/auth.py:415 | email.verify_email_address(user.email) |
| 6 | Register | Log files | registration line | scrive | CTFd/auth.py:425 | "registrations" |

### Sign-in with name and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, User, Sessions and access control, Cache, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the login form is submitted (POST /login) |

**Effects**

| node | what |
| --- | --- |
| Cache | the session holds the user's id |
| Log files | the attempt is in logins.log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | name or e-mail and password | attiva | CTFd/themes/core/templates/login.html:26 | <form method="post" |
| 2 | User | Login | account by name or e-mail | legge | CTFd/auth.py:470 | Users.query.filter_by(email=name) |
| 3 | Login | Sessions and access control | signed-in user | chiama | CTFd/auth.py:485 | login_user(user) |
| 4 | Sessions and access control | Cache | session content under its id | scrive | CTFd/utils/sessions/__init__.py:113 | cache.set( |
| 5 | Login | Log files | login line | scrive | CTFd/auth.py:486 | log("logins" |

### Sign-in with MajorLeagueCyber

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, OAuth sign-in routes, MajorLeagueCyber, User, Team, Sessions and access control |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the MajorLeagueCyber button opens GET /oauth |
| rotta | OAuth sign-in routes | GET /redirect, where the provider sends the browser back |

**Effects**

| node | what |
| --- | --- |
| User | an account is created or linked to the provider's id |
| Team | in teams mode the user's team exists and has the user |
| Sessions and access control | the user is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | click on the provider's button | attiva | CTFd/themes/core/templates/login.html:18 | auth.oauth_login |
| 2 | Login | OAuth sign-in routes | request to start the sign-in | chiama | CTFd/themes/core/templates/login.html:18 | url_for('auth.oauth_login') |
| 3 | OAuth sign-in routes | MajorLeagueCyber | browser redirect with client id, scope and state | trasferisce | CTFd/auth.py:539 | response_type=code |
| 4 | MajorLeagueCyber | OAuth sign-in routes | authorization code and state | chiama | CTFd/auth.py:545 | "/redirect" |
| 5 | OAuth sign-in routes | MajorLeagueCyber | authorization code, for an access token | chiama | CTFd/auth.py:573 | requests.post(url |
| 6 | MajorLeagueCyber | OAuth sign-in routes | user and team profile | trasferisce | CTFd/auth.py:587 | requests.get(url=user_url |
| 7 | OAuth sign-in routes | User | account of the provider's user | scrive | CTFd/auth.py:606 | user = Users( |
| 8 | OAuth sign-in routes | Team | team of the provider's user | scrive | CTFd/auth.py:638 | Teams(name=team_name |
| 9 | OAuth sign-in routes | Sessions and access control | signed-in user | chiama | CTFd/auth.py:661 | login_user(user) |

### Email address confirmation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Participant, Email confirmation, E-mail sending, Cache, User, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Email confirmation | the resend form is submitted (POST /confirm) |
| rotta | Email confirmation | GET /confirm/<data>, the link of the message |

**Effects**

| node | what |
| --- | --- |
| User | the account is verified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Email confirmation | request to send the link again | attiva | CTFd/themes/core/templates/confirm.html:44 | auth.confirm |
| 2 | Email confirmation | E-mail sending | address to verify | chiama | CTFd/auth.py:103 | email.verify_email_address(user.email) |
| 3 | E-mail sending | Cache | random token and the address it confirms, for thirty minutes | scrive | CTFd/utils/security/email.py:13 | cache.set(f"confirm_email_{nonce}" |
| 4 | E-mail sending | Email confirmation | confirmation link with a random token | trasferisce | CTFd/utils/email/__init__.py:79 | "auth.confirm" |
| 5 | Cache | Email confirmation | address of the token | legge | CTFd/auth.py:54 | verify_email_confirm_token(data) |
| 6 | Email confirmation | User | verified flag | scrive | CTFd/auth.py:75 | user.verified = True |
| 7 | Email confirmation | Log files | confirmation line | scrive | CTFd/auth.py:77 | "registrations" |

### Password reset by email

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Reset Password, User, Cache, E-mail sending, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset Password | the request form is submitted (POST /reset_password) |
| rotta | Reset Password | GET and POST /reset_password/<data>, the link of the message |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |
| E-mail sending | the reset link and then the change alert are requested |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Reset Password | e-mail address of the account | attiva | CTFd/themes/core/templates/reset_password.html:42 | <form method="post" |
| 2 | User | Reset Password | account by e-mail | legge | CTFd/auth.py:187 | Users.query.filter_by(email=email_address) |
| 3 | Reset Password | Cache | counter of the attempts of the account | scrive | CTFd/auth.py:212 | cache.inc( |
| 4 | Reset Password | E-mail sending | address for the reset link | chiama | CTFd/auth.py:221 | email.forgot_password(user.email) |
| 5 | E-mail sending | Cache | random token and the address it resets, for thirty minutes | scrive | CTFd/utils/security/email.py:30 | cache.set(f"reset_password_{nonce}" |
| 6 | E-mail sending | Reset Password | reset link with a random token | trasferisce | CTFd/utils/email/__init__.py:60 | "auth.reset_password" |
| 7 | Cache | Reset Password | address of the token | legge | CTFd/auth.py:133 | verify_reset_password_token(data) |
| 8 | Reset Password | E-mail sending | address to alert of the change | chiama | CTFd/auth.py:182 | email.password_change_alert(user.email) |
| 9 | Reset Password | User | new password | scrive | CTFd/auth.py:171 | user.password = password |
| 10 | Reset Password | Log files | reset line | scrive | CTFd/auth.py:177 | "logins" |

### Sign-in of the preset administrator

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Login, Configuration, Sessions and access control, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the login form is submitted with the credentials of the server configuration |

**Effects**

| node | what |
| --- | --- |
| User | the preset administrator exists |
| Sessions and access control | the administrator is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Login | preset name or e-mail and password | attiva | CTFd/themes/core/templates/login.html:26 | <form method="post" |
| 2 | Configuration | Login | preset name, e-mail and password | legge | CTFd/auth.py:448 | get_app_config("PRESET_ADMIN_NAME") |
| 3 | Login | Sessions and access control | request of the preset account | chiama | CTFd/auth.py:458 | generate_preset_admin() |
| 4 | Sessions and access control | User | the admin account, when it does not exist yet | scrive | CTFd/utils/security/auth.py:58 | db.session.add(user) |
| 5 | Login | Sessions and access control | signed-in administrator | chiama | CTFd/auth.py:460 | login_user(user=admin) |

### Forced password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sessions and access control, E-mail sending, Cache, Reset Password, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sessions and access control | any request of a user an administrator marked to change the password |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed and the mark is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sessions and access control | change-password mark of the signed-in user | legge | CTFd/utils/initialization/__init__.py:346 | user.change_password |
| 2 | Sessions and access control | E-mail sending | request of a reset token | chiama | CTFd/utils/initialization/__init__.py:359 | generate_password_reset_token(user.email) |
| 3 | E-mail sending | Cache | random token and its address | scrive | CTFd/utils/security/email.py:30 | cache.set(f"reset_password_{nonce}" |
| 4 | Sessions and access control | Reset Password | redirect with the token | attiva | CTFd/utils/initialization/__init__.py:362 | url_for("auth.reset_password", data=reset_token) |
| 5 | Reset Password | User | new password, with the mark removed | scrive | CTFd/auth.py:172 | user.change_password = False |

### Profile update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Participant, Settings, Users API, User, Sessions and access control, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | the profile form is submitted (PATCH /api/v1/users/me) |

**Effects**

| node | what |
| --- | --- |
| User | the profile, the e-mail or the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Settings | changed profile values | attiva | CTFd/themes/core/templates/settings.html:40 | updateProfile() |
| 2 | Settings | Users API | changed profile values | chiama | CTFd/themes/core/assets/js/settings.js:41 | CTFd.pages.settings.updateSettings(data) |
| 3 | Users API | User | changed profile values | scrive | CTFd/api/v1/users.py:340 | db.session.commit() |
| 4 | Users API | Sessions and access control | new hash of the session | chiama | CTFd/api/v1/users.py:343 | update_user(user) |
| 5 | Users API | Cache | removal of the cached standings and challenges | scrive | CTFd/api/v1/users.py:348 | clear_standings() |

### Language choice

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Visitor, Competition site, Users API, User, Localisation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Competition site | a language of the navigation bar is chosen |

**Effects**

| node | what |
| --- | --- |
| Localisation | the next pages are in that language |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Competition site | language of the menu | attiva | CTFd/themes/core/templates/components/navbar.html:188 | @click="set" |
| 2 | Competition site | Users API | language, when a user is signed in | chiama | CTFd/themes/core/assets/js/components/language.js:12 | CTFd.fetch("/api/v1/users/me" |
| 3 | Users API | User | language of the user | scrive | CTFd/api/v1/users.py:340 | db.session.commit() |
| 4 | User | Localisation | language of the user, before the cookie and the default | legge | CTFd/utils/user/__init__.py:266 | return user.language |
| 5 | Competition site | Localisation | language cookie | usa | CTFd/utils/user/__init__.py:268 | request.cookies.get("language") |

### Access token creation and use

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Participant, Settings, Tokens API, Sessions and access control, Token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | the token form is submitted |
| rotta | Sessions and access control | any JSON request that carries an Authorization header |

**Effects**

| node | what |
| --- | --- |
| Token | the token is stored, and a later request with it is signed in as its user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Settings | expiry and description of the token | attiva | CTFd/themes/core/templates/settings.html:124 | generateToken() |
| 2 | Settings | Tokens API | token request | chiama | CTFd/themes/core/assets/js/settings.js:71 | CTFd.pages.settings.generateToken |
| 3 | Tokens API | Sessions and access control | user, expiry and description | chiama | CTFd/api/v1/tokens.py:93 | generate_user_token( |
| 4 | Sessions and access control | Token | new token | scrive | CTFd/utils/security/auth.py:79 | token = UserTokens( |
| 5 | Token | Sessions and access control | token of an Authorization header | legge | CTFd/utils/security/auth.py:93 | UserTokens.query.filter_by(value=token) |

### Challenge list and detail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Challenges, Challenges API, Scoring, Challenge, Challenge types, Cache, Tracking record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Challenges | the board opens, or a challenge is clicked |

**Effects**

| node | what |
| --- | --- |
| Challenges | the board and the window of the challenge are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Challenges | click on a challenge of the board | attiva | CTFd/themes/core/templates/challenges.html:54 | loadChallenge(c.id) |
| 2 | Challenges | Challenges API | request of the visible challenges | chiama | CTFd/themes/core/assets/js/challenges.js:286 | CTFd.pages.challenges.getChallenges() |
| 3 | Challenges API | Scoring | filters of the list | chiama | CTFd/api/v1/challenges.py:188 | get_all_challenges( |
| 4 | Challenge | Scoring | visible challenges already released | legge | CTFd/utils/challenges/__init__.py:47 | Challenges.scheduled_at <= |
| 5 | Scoring | Cache | result of the query, for sixty seconds | scrive | CTFd/utils/challenges/__init__.py:37 | @cache.memoize(timeout=60) |
| 6 | Challenges | Challenges API | request of the chosen challenge | chiama | CTFd/themes/core/assets/js/challenges.js:353 | CTFd.pages.challenge.displayChallenge(challengeId |
| 7 | Challenges API | Challenge types | one challenge, read by the class of its type | chiama | CTFd/api/v1/challenges.py:361 | get_chal_class(chal.type) |
| 8 | Challenges API | Tracking record | first opening of the challenge by the user | scrive | CTFd/api/v1/challenges.py:600 | type="challenges.open" |

### Flag submission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Challenges, Challenges API, Challenge types, Flag, Flag types, Submission, Challenge, Log files, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Challenges | Submit in the challenge window (POST /api/v1/challenges/attempt) |

**Effects**

| node | what |
| --- | --- |
| Submission | a solve or a fail is recorded |
| Challenges | the answer says correct, incorrect, already solved or rate limited |
| Cache | standings and challenge data are recomputed at the next read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Challenges | flag typed in the challenge window | attiva | CTFd/themes/core/templates/challenge.html:185 | submitChallenge() |
| 2 | Challenges | Challenges API | challenge id and submission | chiama | CTFd/themes/core/assets/js/challenges.js:214 | CTFd.pages.challenge.submitChallenge( |
| 3 | Challenges API | Challenge types | challenge and request | chiama | CTFd/api/v1/challenges.py:889 | chal_class.attempt(challenge, request) |
| 4 | Flag | Challenge types | flags of the challenge | legge | CTFd/plugins/challenges/__init__.py:233 | Flags.query.filter_by(challenge_id=challenge.id) |
| 5 | Challenge types | Flag types | stored flag and submission to compare | chiama | CTFd/plugins/challenges/logic.py:12 | get_flag_class(flag.type).compare(flag, submission) |
| 6 | Challenges API | Challenge types | correct answer to record | chiama | CTFd/api/v1/challenges.py:902 | chal_class.solve( |
| 7 | Challenge types | Submission | solve | scrive | CTFd/plugins/challenges/__init__.py:285 | solve = Solves( |
| 8 | Challenge types | Submission | failed attempt | scrive | CTFd/plugins/challenges/__init__.py:318 | wrong = Fails( |
| 9 | Challenge types | Challenge | new value of a challenge whose value decays with its solves | scrive | CTFd/plugins/challenges/__init__.py:54 | challenge.value = value |
| 10 | Challenges API | Cache | counter of the attempts of the account on the challenge | scrive | CTFd/api/v1/challenges.py:796 | cache.inc(acc_kpm_key) |
| 11 | Challenges API | Log files | submission line | scrive | CTFd/api/v1/challenges.py:934 | "submissions" |
| 12 | Challenges API | Cache | removal of the cached standings and challenges | scrive | CTFd/api/v1/challenges.py:930 | clear_standings() |

### Challenge rating

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Challenges, Challenges API, Scoring, Rating, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Challenges | Submit in the rating box (PUT /api/v1/challenges/<id>/ratings) |

**Effects**

| node | what |
| --- | --- |
| Rating | the vote of the user is stored or replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Challenges | vote and review of a solved challenge | attiva | CTFd/themes/core/templates/challenge.html:274 | submitRating() |
| 2 | Challenges | Challenges API | vote and review | chiama | CTFd/themes/core/assets/js/challenges.js:266 | CTFd.pages.challenge.submitRating( |
| 3 | Challenges API | Scoring | solves of the user, to allow a vote only after a solve | chiama | CTFd/api/v1/challenges.py:1265 | get_solve_ids_for_user_id(user_id=user.id) |
| 4 | Challenges API | Rating | the vote | scrive | CTFd/api/v1/challenges.py:1320 | db.session.add(rating) |
| 5 | Challenges API | Cache | removal of the cached averages | scrive | CTFd/api/v1/challenges.py:1325 | clear_ratings() |

### Solution display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Challenges, Solutions API, Solution, Unlocks API, Unlock |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Challenges | the Solution tab of the challenge window is opened (GET /api/v1/solutions/<id>) |

**Effects**

| node | what |
| --- | --- |
| Challenges | the solution is shown |
| Unlock | the account has unlocked the solution |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Challenges | click on the Solution tab | attiva | CTFd/themes/core/templates/challenge.html:29 | showSolution() |
| 2 | Challenges | Solutions API | request of the solution | chiama | CTFd/themes/core/assets/js/challenges.js:162 | CTFd.pages.challenge.displaySolution(solution_id) |
| 3 | Solution | Solutions API | solution and its state | legge | CTFd/api/v1/solutions.py:165 | Solutions.query.filter_by(id=solution_id) |
| 4 | Unlock | Solutions API | unlock of the account, which decides the locked or whole view | legge | CTFd/api/v1/solutions.py:191 | SolutionUnlocks.query.filter_by( |
| 5 | Challenges | Unlocks API | solution to unlock, in the built script | chiama | CTFd/themes/core/static/assets/index.0eace8c9.js:3 | "/api/v1/unlocks" |
| 6 | Unlocks API | Unlock | the unlock of the account, without a cost | scrive | CTFd/api/v1/unlocks.py:298 | db.session.add(response.data) |

### Solve sharing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Challenges, Shares API, Social share pages, Visitor, Submission, Upload storage, Temporary folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Challenges | Share on a solved challenge (POST /api/v1/shares) |
| rotta | Social share pages | GET /share/<type> and its image, opened by anyone who has the address |

**Effects**

| node | what |
| --- | --- |
| Challenges | the address to copy is shown |
| Social share pages | the page and the image of the solve are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Challenges | click on Share | attiva | CTFd/themes/core/templates/challenge.html:215 | getShareUrl() |
| 2 | Challenges | Shares API | solved challenge to share | chiama | CTFd/themes/core/assets/js/challenges.js:193 | CTFd.fetch("/api/v1/shares" |
| 3 | Shares API | Social share pages | address signed for the user and the challenge | usa | CTFd/api/v1/shares.py:24 | share.url |
| 4 | Visitor | Social share pages | shared address | attiva | CTFd/share.py:24 | "/share/<type>" |
| 5 | Submission | Social share pages | the solve and its challenge | legge | CTFd/utils/social/__init__.py:75 | Solves.query.filter_by( |
| 6 | Social share pages | Upload storage | logo drawn on the image | chiama | CTFd/utils/social/__init__.py:40 | uploader.open(logo |
| 7 | Social share pages | Temporary folder | the drawn image, kept for the next request | scrive | CTFd/utils/social/__init__.py:205 | img.save(target) |

### Hint unlock

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Challenges, Unlocks API, Unlock, Award, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Challenges | a hint is opened and its cost accepted (POST /api/v1/unlocks) |

**Effects**

| node | what |
| --- | --- |
| Unlock | the hint is unlocked for the account |
| Award | the cost is taken from the score |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Challenges | click on a locked hint | attiva | CTFd/themes/core/templates/challenge.html:110 | x-data="Hint" |
| 2 | Challenges | Unlocks API | hint to unlock | chiama | CTFd/themes/core/assets/js/challenges.js:47 | CTFd.pages.challenge.loadUnlock(this.id) |
| 3 | Unlocks API | Unlock | the unlock of the account | scrive | CTFd/api/v1/unlocks.py:238 | db.session.add(response.data) |
| 4 | Unlocks API | Award | negative award for the cost | scrive | CTFd/api/v1/unlocks.py:251 | db.session.add(award.data) |
| 5 | Unlocks API | Cache | removal of the cached standings | scrive | CTFd/api/v1/unlocks.py:253 | clear_standings() |

### Scoreboard display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Scoreboard, Scoring, Submission, Award, Scoreboard API, Brackets API, Bracket, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Scoreboard | GET /scoreboard |

**Effects**

| node | what |
| --- | --- |
| Scoreboard | the table and the graph of the scores are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scoreboard | Scoring | request of the standings | chiama | CTFd/scoreboard.py:28 | get_standings() |
| 2 | Submission | Scoring | solves by account | legge | CTFd/utils/scores/__init__.py:26 | Solves.account_id |
| 3 | Award | Scoring | awards by account | legge | CTFd/utils/scores/__init__.py:39 | db.func.sum(Awards.value) |
| 4 | Scoring | Cache | standings, for sixty seconds | scrive | CTFd/utils/scores/__init__.py:10 | @cache.memoize(timeout=60) |
| 5 | Scoreboard | Scoreboard API | request of the score history of the top ten | chiama | CTFd/themes/core/assets/js/scoreboard.js:18 | CTFd.pages.scoreboard.getScoreboardDetail(10 |
| 6 | Scoreboard API | Scoring | count and bracket | chiama | CTFd/api/v1/scoreboard.py:98 | get_scoreboard_detail( |
| 7 | Scoreboard | Scoreboard API | request of the rows of the table | chiama | CTFd/themes/core/assets/js/scoreboard.js:43 | CTFd.pages.scoreboard.getScoreboard() |
| 8 | Scoreboard API | Scoring | request of the standings | chiama | CTFd/api/v1/scoreboard.py:29 | get_standings() |
| 9 | Scoreboard | Brackets API | request of the brackets of the mode | chiama | CTFd/themes/core/assets/js/scoreboard.js:42 | CTFd.pages.scoreboard.getBrackets( |
| 10 | Bracket | Brackets API | brackets of the type | legge | CTFd/api/v1/brackets.py:37 | Brackets.query |
| 11 | Participant | Scoreboard | opening of the page | attiva | CTFd/themes/core/templates/components/navbar.html:51 | scoreboard.listing |

### Team creation and joining

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Team enrollment, Team, User, Teams, Teams API, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team enrollment | the create, join or invite form is submitted (POST /teams/new, /teams/join, /teams/invite) |
| controllo dell'interfaccia | Teams | the captain asks for an invite link |

**Effects**

| node | what |
| --- | --- |
| Team | the team exists |
| User | the user is a member of the team |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Team enrollment | team name and password | attiva | CTFd/themes/core/templates/teams/new_team.html:16 | <form method="POST"> |
| 2 | Team enrollment | Team | new team with its captain | scrive | CTFd/teams.py:319 | db.session.add(team) |
| 3 | Team | Team enrollment | team by name, to check its password | legge | CTFd/teams.py:151 | Teams.query.filter_by(name=teamname) |
| 4 | Team enrollment | User | team of the user | scrive | CTFd/teams.py:172 | user.team_id = team.id |
| 5 | Team enrollment | Cache | removal of the cached user and team attributes | scrive | CTFd/teams.py:179 | clear_user_session(user_id=user.id) |
| 6 | Teams | Teams API | request of an invite code, by the captain | chiama | CTFd/themes/core/assets/js/teams/private.js:116 | CTFd.pages.teams.getInviteToken |
| 7 | Team | Teams API | invite code of the team | legge | CTFd/api/v1/teams.py:424 | team.get_invite_code() |

### Team administration by its captain

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Teams, Teams API, Team, User, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Teams | the captain's edit, captain or disband dialog is confirmed (PATCH or DELETE /api/v1/teams/me) |

**Effects**

| node | what |
| --- | --- |
| Team | the team is changed or deleted |
| User | the members of a disbanded team have none |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Teams | new profile or new captain of the team | attiva | CTFd/themes/core/templates/teams/private.html:16 | id="team-info-form" |
| 2 | Participant | Teams | confirmation to disband the team | attiva | CTFd/themes/core/templates/teams/private.html:207 | disbandTeam() |
| 3 | Teams | Teams API | changed values of the team | chiama | CTFd/themes/core/assets/js/teams/private.js:41 | CTFd.pages.teams.updateTeamSettings(data) |
| 4 | Teams | Teams API | request to disband the team | chiama | CTFd/themes/core/assets/js/teams/private.js:92 | CTFd.pages.teams.disbandTeam() |
| 5 | Teams API | Team | changed values of the team | scrive | CTFd/api/v1/teams.py:327 | TeamSchema(view="self", instance=team |
| 6 | Teams API | User | members without a team | scrive | CTFd/api/v1/teams.py:392 | member.team_id = None |
| 7 | Teams API | Team | deletion of a team with no actions | scrive | CTFd/api/v1/teams.py:395 | db.session.delete(team) |
| 8 | Teams API | Cache | removal of the cached team attributes | scrive | CTFd/api/v1/teams.py:333 | clear_team_session(team_id=team.id) |

### Public profile and score graph

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Users, Users API, User, Submission, Award |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Users | GET /users/<id>, when accounts and scores are visible |

**Effects**

| node | what |
| --- | --- |
| Users | the solves, the awards, the place and the graphs of the user are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Users | choice of a user of the list | attiva | CTFd/themes/core/templates/users/users.html:57 | users.public |
| 2 | User | Users | the user, unless hidden or banned | legge | CTFd/users.py:75 | Users.query.filter_by(id=user_id, banned=False, hidden=False) |
| 3 | Submission | Users API | solves of the user | legge | CTFd/api/v1/users.py:445 | user.get_solves( |
| 4 | Award | Users API | awards of the user | legge | CTFd/api/v1/users.py:497 | user.get_awards( |
| 5 | Users | Users API | request of solves, fails and awards for the graphs | chiama | CTFd/themes/core/assets/js/users/public.js:59 | CTFd.pages.users.userSolves(window.USER.id) |

### Challenge file download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Participant, Challenges, Challenges API, File downloads, File, Upload storage, Upload folder, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Challenges | a file button of the challenge window is clicked |
| rotta | File downloads | GET /files/<path>, which accepts a signed token in place of a session |

**Effects**

| node | what |
| --- | --- |
| File downloads | the file is sent, or the browser is redirected to the bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Participant | Challenges | click on a file of the challenge | attiva | CTFd/themes/core/templates/challenge.html:144 | btn-file |
| 2 | Challenges | Challenges API | request of the chosen challenge | chiama | CTFd/themes/core/assets/js/challenges.js:353 | CTFd.pages.challenge.displayChallenge(challengeId |
| 3 | Challenges API | File downloads | address of each file, with a signed token for a signed-in user | usa | CTFd/api/v1/challenges.py:465 | url_for("views.files", path=f.location, token=serialize(token)) |
| 4 | Challenges | File downloads | request of the file | chiama | CTFd/themes/core/templates/challenge.html:145 | href="{{ file }}" |
| 5 | File | File downloads | file record by its location | legge | CTFd/views.py:430 | Files.query.filter_by(location=path) |
| 6 | File downloads | Upload storage | location to send | chiama | CTFd/views.py:520 | uploader.download(f.location) |
| 7 | Upload folder | Upload storage | content of the file | legge | CTFd/utils/uploads/uploaders.py:103 | send_file(safe_join(self.base_path, filename) |
| 8 | Upload storage | AWS S3 | request of a presigned link, to which the browser is redirected | chiama | CTFd/utils/uploads/uploaders.py:206 | generate_presigned_url( |

### Notification broadcast

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, operativo |
| nodes | Administrator, Admin Notifications, Notifications API, Notification, Event stream, Redis, Admin Panel, Competition site, Notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Notifications | the notification form is submitted (POST /api/v1/notifications) |
| messaggio | Event stream | a message of the Redis channel ctf reaches a worker |

**Effects**

| node | what |
| --- | --- |
| Notification | the announcement is stored |
| Event stream | every open page receives the event on GET /events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Notifications | title, content, type and sound | attiva | CTFd/themes/admin/templates/notifications.html:13 | id="notifications_form" |
| 2 | Admin Notifications | Notifications API | new notification | chiama | CTFd/themes/admin/assets/js/pages/notifications.js:19 | CTFd.api.post_notification_list( |
| 3 | Notifications API | Notification | the notification | scrive | CTFd/api/v1/notifications.py:140 | db.session.add(result.data) |
| 4 | Notifications API | Event stream | notification event | chiama | CTFd/api/v1/notifications.py:151 | events_manager.publish( |
| 5 | Event stream | Redis | event on the channel ctf | scrive | CTFd/utils/events/__init__.py:79 | self.client.publish(message=message, channel=channel) |
| 6 | Redis | Event stream | event, in every worker | trasferisce | CTFd/utils/events/__init__.py:86 | pubsub.subscribe(channel) |
| 7 | Admin Panel | Event stream | subscription to the events | chiama | CTFd/themes/admin/assets/js/compat/events.js:11 | new EventSource(root + "/events") |
| 8 | Competition site | Event stream | subscription to the events, in the built script of every page | chiama | CTFd/themes/core/static/assets/index.0eace8c9.js:21 | new EventSource(e+"/events") |
| 9 | Event stream | Admin Panel | the notification event | trasferisce | CTFd/themes/admin/assets/js/compat/events.js:24 | "notification" |
| 10 | Event stream | Competition site | the notification event, shown as an alert or a toast | trasferisce | CTFd/themes/core/assets/js/utils/notifications/alerts.js:9 | eventAlert = data |
| 11 | Notification | Notifications API | notifications after the last one read | legge | CTFd/api/v1/notifications.py:74 | Notifications.id > since_id |
| 12 | Notifications | Notifications API | request of the notifications after the last one read | chiama | CTFd/themes/core/assets/js/notifications.js:9 | /api/v1/notifications?since_id= |

### E-mail from an administrator to a user

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Administrator, Admin Users, Users API, E-mail sending |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Users | the mail form of a user's page is submitted (POST /api/v1/users/<id>/email) |

**Effects**

| node | what |
| --- | --- |
| E-mail sending | the message is handed to the mail provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Users | text of the message | attiva | CTFd/themes/admin/templates/modals/mail/send.html:2 | id="user-mail-form" |
| 2 | Admin Users | Users API | text for one user | chiama | CTFd/themes/admin/assets/js/pages/user.js:187 | "/email" |
| 3 | Users API | E-mail sending | address, subject and text | chiama | CTFd/api/v1/users.py:537 | sendmail(addr=user.email |

### Outgoing e-mail delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | E-mail sending, Configuration, SMTP server, Mailgun |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | E-mail sending | a route asks for a message (registration, confirmation, reset, account created, admin mail) |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the message is accepted for delivery |
| Mailgun | the message is accepted for delivery |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration | E-mail sending | choice of the provider from the settings | legge | CTFd/utils/email/__init__.py:31 | get_mail_provider() |
| 2 | E-mail sending | SMTP server | the message | trasferisce | CTFd/utils/email/providers/smtp.py:63 | smtp.send_message(msg) |
| 3 | E-mail sending | Mailgun | the message | chiama | CTFd/utils/email/providers/mailgun.py:26 | requests.post( |

### Initial setup of the competition

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Setup, Configuration value, User, Page, Sessions and access control, Upload storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Setup | the setup form is submitted (POST /setup); before that every route redirects to /setup |

**Effects**

| node | what |
| --- | --- |
| Configuration value | the competition is marked as set up |
| User | the first administrator exists and is signed in |
| Page | the index page exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Setup | name, mode, visibility, theme and admin account | attiva | CTFd/themes/core/templates/setup.html:32 | <form |
| 2 | Setup | Configuration value | settings of the competition | scrive | CTFd/views.py:89 | set_config("ctf_name", ctf_name) |
| 3 | Setup | Upload storage | logo, icon and banner | chiama | CTFd/views.py:122 | upload_file(file=ctf_logo) |
| 4 | Setup | User | administrator account | scrive | CTFd/views.py:258 | db.session.add(admin) |
| 5 | Setup | Page | index page | scrive | CTFd/views.py:264 | db.session.add(page) |
| 6 | Setup | Sessions and access control | session of the administrator | chiama | CTFd/views.py:269 | login_user(admin) |

### Challenge authoring

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Challenges, Challenges API, Challenge types, Challenge, Flags API, Flag, Files API, Upload storage, File, Upload folder, AWS S3, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Challenges | the creation form, then the options form, are submitted |

**Effects**

| node | what |
| --- | --- |
| Challenge | the challenge exists |
| Flag | its flag exists |
| File | its files are stored and recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Challenges | name, category, description, value and type | attiva | CTFd/themes/admin/templates/challenges/new.html:101 | create-chal-entry-div |
| 2 | Admin Challenges | Challenges API | new challenge | chiama | CTFd/themes/admin/assets/js/pages/challenge.js:34 | CTFd.fetch("/api/v1/challenges" |
| 3 | Challenges API | Challenge types | request, created by the class of the type | chiama | CTFd/api/v1/challenges.py:301 | get_chal_class(challenge_type) |
| 4 | Challenge types | Challenge | the challenge | scrive | CTFd/plugins/challenges/__init__.py:96 | db.session.add(challenge) |
| 5 | Challenges API | Cache | removal of the cached challenges | scrive | CTFd/api/v1/challenges.py:309 | clear_challenges() |
| 6 | Admin Challenges | Flags API | flag of the new challenge | chiama | CTFd/themes/admin/assets/js/pages/challenge.js:113 | CTFd.fetch("/api/v1/flags" |
| 7 | Flags API | Flag | the flag | scrive | CTFd/api/v1/flags.py:104 | db.session.add(response.data) |
| 8 | Admin Challenges | Files API | files of the challenge | chiama | CTFd/themes/admin/assets/js/compat/helpers.js:31 | "/api/v1/files" |
| 9 | Files API | Upload storage | each uploaded file | chiama | CTFd/api/v1/files.py:128 | uploads.upload_file(file=f |
| 10 | Upload storage | Upload folder | content of the file, under a random folder | scrive | CTFd/utils/uploads/uploaders.py:80 | open(location, "wb") |
| 11 | Upload storage | AWS S3 | content of the file | scrive | CTFd/utils/uploads/uploaders.py:193 | self.s3.upload_fileobj(file_obj, self.bucket, s3_dst) |
| 12 | Upload storage | File | record of the file with its location and hash | scrive | CTFd/utils/uploads/__init__.py:68 | db.session.add(file_row) |

### Competition configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Config, Configs API, Configuration, Configuration value, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Config | Update in a section of the config page (PATCH /api/v1/configs) |

**Effects**

| node | what |
| --- | --- |
| Configuration value | the settings are stored |
| Cache | every part reads the new values |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Config | values of one section of the settings | attiva | CTFd/themes/admin/templates/configs/general.html:2 | <form method="POST" |
| 2 | Admin Config | Configs API | changed keys and values | chiama | CTFd/themes/admin/assets/js/pages/configs.js:83 | CTFd.api.patch_config_list( |
| 3 | Configs API | Configuration | each key and value | chiama | CTFd/api/v1/config.py:119 | set_config(key=key, value=value) |
| 4 | Configuration | Configuration value | the value | scrive | CTFd/utils/__init__.py:90 | Configs(key=key, value=value) |
| 5 | Configs API | Cache | removal of the cached settings, standings and challenges | scrive | CTFd/api/v1/config.py:121 | clear_config() |

### Page publishing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Pages, Pages API, Page, Cache, Content pages, Visitor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Pages | Save in the page editor (POST /api/v1/pages or PATCH /api/v1/pages/<id>) |
| rotta | Content pages | GET /<route> of a published page |

**Effects**

| node | what |
| --- | --- |
| Page | the page is stored |
| Content pages | the page is shown at its route and in the navigation bar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Pages | title, route, content and options of the page | attiva | CTFd/themes/admin/templates/editor.html:29 | id="page-edit" |
| 2 | Admin Pages | Pages API | new or changed page | chiama | CTFd/themes/admin/assets/js/pages/editor.js:30 | CTFd.fetch(target |
| 3 | Pages API | Page | the page | scrive | CTFd/api/v1/pages.py:108 | db.session.add(response.data) |
| 4 | Pages API | Cache | removal of the cached pages | scrive | CTFd/api/v1/pages.py:114 | clear_pages() |
| 5 | Visitor | Content pages | address of the page | attiva | CTFd/themes/core/templates/components/navbar.html:27 | page.route |
| 6 | Page | Content pages | page by its route | legge | CTFd/views.py:388 | get_page(route) |

### Submission review

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Submissions, Submissions API, Submission, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Submissions | Delete, mark correct or mark incorrect on the selected rows |

**Effects**

| node | what |
| --- | --- |
| Submission | the submissions are deleted or change type |
| Cache | the scores are recomputed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Submissions | selected submissions and the action | attiva | CTFd/themes/admin/templates/submissions.html:69 | submission-delete-button |
| 2 | Admin Submissions | Submissions API | deletion of a submission | chiama | CTFd/themes/admin/assets/js/pages/submissions.js:46 | CTFd.api.delete_submission |
| 3 | Admin Submissions | Submissions API | new type of a submission | chiama | CTFd/themes/admin/assets/js/pages/submissions.js:67 | /api/v1/submissions/${subId} |
| 4 | Submissions API | Submission | removal of the submission | scrive | CTFd/api/v1/submissions.py:263 | db.session.delete(submission) |
| 5 | Submissions API | Submission | solve made from an incorrect submission | scrive | CTFd/api/v1/submissions.py:206 | solve = Solves( |
| 6 | Submissions API | Cache | removal of the cached standings and challenges | scrive | CTFd/api/v1/submissions.py:273 | clear_standings() |

### Account creation by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Users, Users API, User, E-mail sending, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Users | the creation form is submitted (POST /api/v1/users) |

**Effects**

| node | what |
| --- | --- |
| User | the account exists |
| E-mail sending | the credentials are sent when notify is chosen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Users | name, e-mail, password and options of the user | attiva | CTFd/themes/admin/templates/modals/users/create.html:3 | id="user-info-create-form" |
| 2 | Admin Users | Users API | new user, with the request to notify | chiama | CTFd/themes/admin/assets/js/pages/user.js:37 | CTFd.fetch(url |
| 3 | Users API | User | the account | scrive | CTFd/api/v1/users.py:173 | db.session.add(response.data) |
| 4 | Users API | E-mail sending | name and password of the new account | chiama | CTFd/api/v1/users.py:181 | user_created_notification( |
| 5 | Users API | Cache | removal of the cached standings and challenges | scrive | CTFd/api/v1/users.py:183 | clear_standings() |

### Award by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Users, Awards API, Award, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Users | the award form of a user's page is submitted (POST /api/v1/awards) |

**Effects**

| node | what |
| --- | --- |
| Award | points are added to or taken from the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Users | name, value and category of the award | attiva | CTFd/themes/admin/templates/users/user.html:169 | award-user |
| 2 | Admin Users | Awards API | new award of the user | chiama | CTFd/themes/admin/assets/js/pages/user.js:151 | CTFd.fetch("/api/v1/awards" |
| 3 | Awards API | Award | the award | scrive | CTFd/api/v1/awards.py:129 | db.session.add(response.data) |
| 4 | Awards API | Cache | removal of the cached standings | scrive | CTFd/api/v1/awards.py:136 | clear_standings() |

### Administrator comment

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Challenges, Admin Users, Admin Teams, Admin Pages, Comments API, Comment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Challenges | the comment box of a challenge is submitted (POST /api/v1/comments) |
| controllo dell'interfaccia | Admin Users | the comment box of a user is submitted |
| controllo dell'interfaccia | Admin Teams | the comment box of a team is submitted |
| controllo dell'interfaccia | Admin Pages | the comment box of a page is submitted |

**Effects**

| node | what |
| --- | --- |
| Comment | the note is kept beside the challenge, user, team or page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Challenges | opening of the comments of a challenge | attiva | CTFd/themes/admin/templates/challenges/challenge.html:95 | Comments |
| 2 | Administrator | Admin Users | note on a user | attiva | CTFd/themes/admin/templates/users/user.html:440 | id="comment-box" |
| 3 | Administrator | Admin Teams | note on a team | attiva | CTFd/themes/admin/assets/js/pages/team.js:580 | #comment-box |
| 4 | Administrator | Admin Pages | note on a page | attiva | CTFd/themes/admin/assets/js/pages/editor.js:106 | #comment-box |
| 5 | Admin Challenges | Comments API | note on a challenge | chiama | CTFd/themes/admin/assets/js/pages/challenge.js:498 | Vue.extend(CommentBox) |
| 6 | Admin Users | Comments API | note on a user | chiama | CTFd/themes/admin/assets/js/pages/user.js:504 | Vue.extend(CommentBox) |
| 7 | Admin Teams | Comments API | note on a team | chiama | CTFd/themes/admin/assets/js/pages/team.js:578 | Vue.extend(CommentBox) |
| 8 | Admin Pages | Comments API | note on a page | chiama | CTFd/themes/admin/assets/js/pages/editor.js:104 | Vue.extend(CommentBox) |
| 9 | Comments API | Comment | the note and its author | scrive | CTFd/api/v1/comments.py:135 | db.session.add(m) |

### Account visibility on the scoreboard

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Scoreboard, Users API, Teams API, User, Team, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Scoreboard | Hide/Unhide Accounts, or the Visible/Hidden button of a row |

**Effects**

| node | what |
| --- | --- |
| User | the user is hidden from or shown on the scoreboard |
| Team | the team is hidden from or shown on the scoreboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Scoreboard | selected accounts to hide or show | attiva | CTFd/themes/admin/templates/scoreboard.html:14 | id="scoreboard-edit-button" |
| 2 | Admin Scoreboard | Users API | hidden mark of a user | chiama | CTFd/themes/admin/assets/js/pages/scoreboard.js:8 | CTFd.api.patch_user_public( |
| 3 | Admin Scoreboard | Teams API | hidden mark of a team | chiama | CTFd/themes/admin/assets/js/pages/scoreboard.js:9 | CTFd.api.patch_team_public( |
| 4 | Users API | User | hidden mark | scrive | CTFd/api/v1/users.py:247 | UserSchema(view="admin", instance=user |
| 5 | Teams API | Team | hidden mark | scrive | CTFd/api/v1/teams.py:229 | TeamSchema(view="admin", instance=team |
| 6 | Users API | Cache | removal of the cached standings | scrive | CTFd/api/v1/users.py:261 | clear_standings() |
| 7 | Teams API | Cache | removal of the cached standings | scrive | CTFd/api/v1/teams.py:239 | clear_standings() |

### Module access by audience

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Modules, Admin Audiences, Modules API, Audiences API, Challenges API, Module, Audience, Challenge, Scoring, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Modules | an audience is linked or challenges are added on a module's page |
| controllo dell'interfaccia | Admin Audiences | a member is added on an audience's page |
| rotta | Challenges API | GET /api/v1/challenges of an account |

**Effects**

| node | what |
| --- | --- |
| Module | only the members of its audiences see its challenges |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Modules | challenges and audiences of the module | attiva | CTFd/themes/admin/templates/modules/module.html:64 | id="link-audience-form" |
| 2 | Administrator | Admin Audiences | members of the audience | attiva | CTFd/themes/admin/templates/audiences/audience.html:113 | id="add-member-form" |
| 3 | Admin Modules | Modules API | audience that may access the module | chiama | CTFd/themes/admin/assets/js/pages/module.js:97 | /audiences |
| 4 | Admin Modules | Challenges API | module of a challenge | chiama | CTFd/themes/admin/assets/js/pages/module.js:146 | "/api/v1/challenges/" + id |
| 5 | Challenges API | Challenge | module of the challenge | scrive | CTFd/api/v1/challenges.py:633 | challenge_class.update(challenge, request) |
| 6 | Admin Audiences | Audiences API | new member | chiama | CTFd/themes/admin/assets/js/pages/audience.js:98 | /members |
| 7 | Modules API | Module | access of the audience to the module | scrive | CTFd/api/v1/modules.py:166 | db.session.add(response.data) |
| 8 | Audiences API | Audience | the member | scrive | CTFd/api/v1/audiences.py:147 | db.session.add(response.data) |
| 9 | Modules API | Cache | removal of the cached access of every account | scrive | CTFd/api/v1/modules.py:168 | clear_accessible_module_ids() |
| 10 | Audiences API | Cache | removal of the cached access of every account | scrive | CTFd/api/v1/audiences.py:149 | clear_accessible_module_ids() |
| 11 | Module | Scoring | modules the account may access | legge | CTFd/utils/modules/__init__.py:20 | Modules.query.with_entities(Modules.id) |
| 12 | Audience | Scoring | audiences of the account | legge | CTFd/utils/modules/__init__.py:23 | AudienceMembers |
| 13 | Challenges API | Scoring | account whose modules filter the challenges | chiama | CTFd/api/v1/challenges.py:193 | get_accessible_module_ids(user) |

### Competition statistics

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Statistics, Statistics API, Submission, Challenge |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin Statistics | GET /admin/statistics |

**Effects**

| node | what |
| --- | --- |
| Admin Statistics | the counts, the graphs and the matrix are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Statistics | opening of the panel | attiva | CTFd/admin/__init__.py:78 | url_for("admin.statistics") |
| 2 | Challenge | Admin Statistics | counts and points of the challenges | legge | CTFd/admin/statistics.py:32 | Challenges.query.count() |
| 3 | Submission | Admin Statistics | solves and fails of visible accounts | legge | CTFd/admin/statistics.py:27 | Solves.query.join(Model |
| 4 | Admin Statistics | Statistics API | request of the distributions of the graphs | chiama | CTFd/themes/admin/assets/js/pages/statistics.js:11 | CTFd.api.get_challenge_solve_statistics() |
| 5 | Admin Statistics | Statistics API | request of the progression matrix | chiama | CTFd/themes/admin/assets/js/components/statistics/ScoreboardMatrix.vue:476 | /api/v1/statistics/progression/matrix |
| 6 | Submission | Statistics API | solves of each challenge | legge | CTFd/api/v1/statistics/challenges.py:56 | db.func.count(Solves.challenge_id) |

### Plugin configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Plugin configuration, Plugins, Configuration, Configuration value, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin Plugin configuration | GET and POST /admin/plugins/<plugin>, for a plugin that ships config.html |

**Effects**

| node | what |
| --- | --- |
| Configuration value | the settings of the plugin are stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Plugin configuration | values of a plugin's form | attiva | CTFd/admin/__init__.py:82 | "/admin/plugins/<plugin>" |
| 2 | Plugins | Admin Plugin configuration | config.html of the plugin | legge | CTFd/admin/__init__.py:96 | "config.html" |
| 3 | Admin Plugin configuration | Configuration | each key and value | chiama | CTFd/admin/__init__.py:104 | set_config(k, v) |
| 4 | Configuration | Configuration value | the value | scrive | CTFd/utils/__init__.py:90 | Configs(key=key, value=value) |
| 5 | Admin Plugin configuration | Cache | removal of the cached settings | scrive | CTFd/admin/__init__.py:106 | clear_config() |

### Competition reset

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin Reset, Page, Notification, Challenge, User, Team, Submission, Award, Unlock, Tracking record, Upload storage, Configuration value, Sessions and access control, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Reset | the reset form is confirmed (POST /admin/reset) |

**Effects**

| node | what |
| --- | --- |
| Submission | the chosen data are gone |
| Configuration value | with the accounts deleted the setup starts again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Reset | kinds of data to delete | attiva | CTFd/themes/admin/templates/reset.html:16 | id="reset-ctf-form" |
| 2 | Admin Reset | Upload storage | files of the deleted pages and challenges | chiama | CTFd/admin/__init__.py:237 | delete_file(file_id=f.id) |
| 3 | Admin Reset | Page | deletion of every page | scrive | CTFd/admin/__init__.py:239 | Pages.query.delete() |
| 4 | Admin Reset | Notification | deletion of every notification | scrive | CTFd/admin/__init__.py:242 | Notifications.query.delete() |
| 5 | Admin Reset | Challenge | deletion of every challenge | scrive | CTFd/admin/__init__.py:249 | Challenges.query.delete() |
| 6 | Admin Reset | User | deletion of every account | scrive | CTFd/admin/__init__.py:252 | Users.query.delete() |
| 7 | Admin Reset | Team | deletion of every team | scrive | CTFd/admin/__init__.py:253 | Teams.query.delete() |
| 8 | Admin Reset | Submission | deletion of every solve and submission | scrive | CTFd/admin/__init__.py:259 | Submissions.query.delete() |
| 9 | Admin Reset | Award | deletion of every award | scrive | CTFd/admin/__init__.py:260 | Awards.query.delete() |
| 10 | Admin Reset | Unlock | deletion of every unlock | scrive | CTFd/admin/__init__.py:261 | Unlocks.query.delete() |
| 11 | Admin Reset | Tracking record | deletion of every tracking record | scrive | CTFd/admin/__init__.py:262 | Tracking.query.delete() |
| 12 | Admin Reset | Sessions and access control | end of the administrator's session when accounts are deleted | chiama | CTFd/admin/__init__.py:274 | logout_user() |
| 13 | Admin Reset | Configuration value | setup flag back to false when accounts are deleted | scrive | CTFd/admin/__init__.py:272 | set_config("setup", False) |
| 14 | Admin Reset | Cache | removal of every cached value | scrive | CTFd/admin/__init__.py:273 | cache.clear() |

### Backup export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administrator, Admin Import and Export, Exports API, Export and import, Database, Upload storage, Upload folder, Temporary folder, Management commands |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Import and Export | Export in the backup section (GET /admin/export) |
| rotta | Exports API | POST /api/v1/exports/raw |
| comando | Management commands | flask export_ctf |

**Effects**

| node | what |
| --- | --- |
| Admin Import and Export | a zip of the database and the uploads is downloaded |
| Management commands | the zip is written to the given path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Export and import | Temporary folder | the zip while it is built | scrive | CTFd/utils/exports/__init__.py:52 | tempfile.NamedTemporaryFile() |
| 2 | Administrator | Admin Import and Export | click on Export | attiva | CTFd/themes/admin/templates/configs/backup.html:24 | admin.export_ctf |
| 3 | Admin Import and Export | Export and import | request of the archive | chiama | CTFd/admin/__init__.py:134 | export_ctf_util() |
| 4 | Exports API | Export and import | request of the archive | chiama | CTFd/api/v1/exports.py:39 | export_ctf_util() |
| 5 | Management commands | Export and import | request of the archive | chiama | CTFd/cli/__init__.py:57 | export_ctf_util() |
| 6 | Database | Export and import | every table, as JSON | legge | CTFd/utils/exports/__init__.py:49 | dataset.connect( |
| 7 | Export and import | Upload storage | copy of the remote uploads to the upload folder | chiama | CTFd/utils/exports/__init__.py:78 | uploader.sync() |
| 8 | Upload folder | Export and import | every uploaded file | legge | CTFd/utils/exports/__init__.py:83 | os.walk(upload_folder) |

### Backup import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | Administrator, Admin Import and Export, Export and import, Management commands, Cache, Database, Upload storage, Temporary folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Import and Export | Import in the backup section (POST /admin/import) |
| comando | Management commands | flask import_ctf <path> |

**Effects**

| node | what |
| --- | --- |
| Database | the data of the archive replace the current ones |
| Upload storage | the uploads of the archive are stored |
| Cache | while the import runs every other request answers that an import is in progress |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Import and Export | backup archive | attiva | CTFd/themes/admin/templates/configs/backup.html:44 | id="import-button" |
| 2 | Export and import | Temporary folder | uploaded archive, deleted when the import ends | scrive | CTFd/utils/exports/__init__.py:518 | backup.save(f.name) |
| 3 | Admin Import and Export | Export and import | uploaded archive | chiama | CTFd/admin/__init__.py:127 | background_import_ctf(backup) |
| 4 | Export and import | Management commands | path of the saved archive, to a new process | attiva | CTFd/utils/exports/__init__.py:523 | "import_ctf", "--delete_import_on_finish" |
| 5 | Management commands | Export and import | path of the archive | chiama | CTFd/cli/__init__.py:83 | import_ctf_util(path) |
| 6 | Export and import | Cache | status, error and times of the import | scrive | CTFd/utils/exports/__init__.py:104 | cache.set(key="import_status" |
| 7 | Export and import | Database | every table of the archive, after the old ones are dropped | scrive | CTFd/utils/exports/__init__.py:256 | dataset.connect( |
| 8 | Export and import | Upload storage | every file of the archive | chiama | CTFd/utils/exports/__init__.py:468 | uploader.store(fileobj=source, filename=filename) |
| 9 | Cache | Admin Import and Export | status of the import, shown while it runs | legge | CTFd/admin/__init__.py:116 | cache.get("import_status") |

### CSV import and export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administrator, Admin Import and Export, Export and import, User, Team, Challenge, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Import and Export | the CSV import form (POST /admin/import/csv) or the CSV export form (GET /admin/export/csv) |

**Effects**

| node | what |
| --- | --- |
| User | the rows of the file are accounts, teams or challenges |
| Admin Import and Export | a CSV file of the chosen table is downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin Import and Export | CSV file and its kind | attiva | CTFd/themes/admin/templates/configs/backup.html:65 | id="import-csv-form" |
| 2 | Admin Import and Export | Export and import | rows of the file | chiama | CTFd/admin/__init__.py:167 | loader(reader) |
| 3 | Export and import | User | users of the file | scrive | CTFd/utils/csv/__init__.py:455 | db.session.add(response.data) |
| 4 | Export and import | Team | teams of the file | scrive | CTFd/utils/csv/__init__.py:470 | db.session.add(response.data) |
| 5 | Export and import | Challenge | challenges of the file | scrive | CTFd/utils/csv/__init__.py:502 | db.session.add(challenge) |
| 6 | Admin Import and Export | Export and import | name of the table to dump | chiama | CTFd/admin/__init__.py:179 | dump_csv(name=table) |
| 7 | Database | Export and import | rows of the chosen table | legge | CTFd/utils/csv/__init__.py:431 | model.query.all() |

### Visit tracking

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, dati |
| nodes | Sessions and access control, Tracking record, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sessions and access control | every request of a signed-in user, before its route |

**Effects**

| node | what |
| --- | --- |
| Tracking record | the address and the user agent are recorded with the time |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sessions and access control | Tracking record | address, user agent and time of a signed-in request | scrive | CTFd/utils/initialization/__init__.py:289 | track = Tracking( |
| 2 | Sessions and access control | Cache | removal of the cached recent addresses of the user | scrive | CTFd/utils/initialization/__init__.py:304 | clear_user_recent_ips( |
| 3 | Tracking record | Sessions and access control | addresses of the last hour | legge | CTFd/utils/user/__init__.py:309 | Tracking.query.with_entities(Tracking.ip, Tracking.user_agent) |

### Challenge repository connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Setup, Admin Config, Git connector, GitHub, GitLab, Sessions and access control, Token, Configuration value |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Setup | the integrations step of the setup wizard |
| controllo dell'interfaccia | Admin Config | Connect in the Challenge Repository section of the config page |

**Effects**

| node | what |
| --- | --- |
| GitHub | the repository holds the credentials and the pipeline that syncs challenges |
| GitLab | the project holds the credentials and the pipeline that syncs challenges |
| Configuration value | the linked repository is recorded |
| Token | a token of the admin exists for the pipeline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Setup | choice of the provider and of the repository | attiva | CTFd/themes/core/templates/setup.html:369 | selectGitProvider('github') |
| 2 | Setup | Git connector | requests of the device login and of the repositories | chiama | CTFd/themes/core/assets/js/setup.js:53 | CTFd.fetch(url, options) |
| 3 | Administrator | Admin Config | choice of the provider and of the repository on a live instance | attiva | CTFd/themes/admin/templates/configs/repository.html:21 | id="repo-connect-btn" |
| 4 | Admin Config | Git connector | requests of the device login and of the repositories | chiama | CTFd/themes/admin/templates/configs/repository.html:108 | return fetch(url |
| 5 | Setup | Git connector | linked repository to provision when the setup form is submitted | chiama | CTFd/views.py:276 | provision_ctfcli_integration( |
| 6 | Git connector | GitHub | device code request | chiama | CTFd/utils/git/github.py:63 | /login/device/code |
| 7 | Git connector | GitLab | device code request | chiama | CTFd/utils/git/gitlab.py:47 | /oauth/authorize_device |
| 8 | GitHub | Git connector | access token of the device login | trasferisce | CTFd/utils/git/github.py:81 | /login/oauth/access_token |
| 9 | GitHub | Git connector | the user's repositories | trasferisce | CTFd/utils/git/github.py:111 | /user/repos |
| 10 | GitLab | Git connector | access token of the device login | trasferisce | CTFd/utils/git/gitlab.py:65 | /oauth/token |
| 11 | GitLab | Git connector | the user's projects | trasferisce | CTFd/utils/git/gitlab.py:100 | /projects |
| 12 | Git connector | Sessions and access control | request of a sync token for the admin | chiama | CTFd/git.py:24 | generate_user_token( |
| 13 | Sessions and access control | Token | the sync token, valid one year | scrive | CTFd/utils/security/auth.py:79 | token = UserTokens( |
| 14 | Git connector | GitHub | address and token of this instance, as repository secrets | scrive | CTFd/utils/git/github.py:197 | /actions/secrets/ |
| 15 | Git connector | GitHub | the sync workflow file | scrive | CTFd/git.py:37 | provider.create_files( |
| 16 | Git connector | GitLab | the sync pipeline file | scrive | CTFd/utils/git/gitlab.py:159 | /repository/commits |
| 17 | Git connector | GitLab | address and token of this instance, as CI variables | scrive | CTFd/utils/git/gitlab.py:187 | /variables |
| 18 | Git connector | Configuration value | provider, repository and id of the token | scrive | CTFd/git.py:55 | set_config("git_provider", provider.id) |

### Update check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Application server, Admin Statistics, Update check, CTFd update server, Configuration value, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application server | the application is created |
| rotta | Admin Statistics | GET /admin/statistics |

**Effects**

| node | what |
| --- | --- |
| Configuration value | the admin panel shows a notice when a newer version exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application server | Update check | forced check | chiama | CTFd/__init__.py:317 | update_check(force=True) |
| 2 | Admin Statistics | Update check | check when the saved time has passed | chiama | CTFd/admin/statistics.py:13 | update_check() |
| 3 | Database | Update check | counts of challenges, users and teams | legge | CTFd/utils/updates/__init__.py:50 | Challenges.query.count() |
| 4 | Update check | CTFd update server | version, counts, mode, theme and a hash of the name | chiama | CTFd/utils/updates/__init__.py:58 | requests.get( |
| 5 | Update check | Configuration value | link of the newer version and time of the next check | scrive | CTFd/utils/updates/__init__.py:70 | set_config("version_latest", html_url) |

### Session storage

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Application server, Sessions and access control, Cache, Redis, Cache folder, Configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sessions and access control | every request opens its session and saves it with the response |

**Effects**

| node | what |
| --- | --- |
| Cache | the session lives in the cache, not in the cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application server | Sessions and access control | session interface of the application | usa | CTFd/__init__.py:55 | CachingSessionInterface(key_prefix="session") |
| 2 | Cache | Sessions and access control | session by the id of the signed cookie | legge | CTFd/utils/sessions/__init__.py:82 | cache.get(self.key_prefix + sid) |
| 3 | Sessions and access control | Cache | session content, for its lifetime | scrive | CTFd/utils/sessions/__init__.py:113 | cache.set( |
| 4 | Cache | Configuration | kind and address of the cache | legge | CTFd/__init__.py:195 | cache.init_app(app) |
| 5 | Cache | Redis | keys and values, when a Redis address is set | usa | CTFd/config.py:147 | CACHE_TYPE: str = "redis" |
| 6 | Cache | Cache folder | keys and values, when no Redis address is set | usa | CTFd/config.py:149 | CACHE_TYPE: str = "filesystem" |

### Settings kept in the database and in the cache

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Configuration, Configuration value, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Configuration | set_config writes a key |

**Effects**

| node | what |
| --- | --- |
| Cache | the next read takes the value from the database again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration value | Configuration | value of a key | legge | CTFd/utils/__init__.py:47 | Configs.__table__.select().where(Configs.key == key) |
| 2 | Configuration value | Cache | value of a key | stessa informazione | CTFd/utils/__init__.py:44 | @cache.memoize() |
| 3 | Configuration | Cache | removal of the cached value after a write | scrive | CTFd/utils/__init__.py:98 | cache.delete_memoized(_get_config, key) |

### Signing key generation at first start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Configuration, Secret key file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Configuration | the configuration is imported without a SECRET_KEY |

**Effects**

| node | what |
| --- | --- |
| Secret key file | the key is kept for the next start, when the folder is writable |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Secret key file | Configuration | key of an earlier start | legge | CTFd/config.py:80 | open(".ctfd_secret_key", "rb") |
| 2 | Configuration | Secret key file | new random key | scrive | CTFd/config.py:90 | open(".ctfd_secret_key", "wb") |

### Health probe

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Health and diagnostics, Database, Cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Health and diagnostics | GET /healthcheck |

**Effects**

| node | what |
| --- | --- |
| Health and diagnostics | the answer is OK, or ERR with status 500 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Health and diagnostics | existence of the database | legge | CTFd/utils/health/__init__.py:11 | database_exists( |
| 2 | Health and diagnostics | Cache | value written to probe the cache | scrive | CTFd/utils/health/__init__.py:18 | cache.set(key, value) |
| 3 | Cache | Health and diagnostics | value read back | legge | CTFd/utils/health/__init__.py:19 | cache.get(key) == value |

### Server start in the containers

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Docker deployment, Management commands, Database, MariaDB, Redis, Application server, Nginx |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Docker deployment | docker compose up starts the containers, and the image its entrypoint |

**Effects**

| node | what |
| --- | --- |
| Application server | the server answers on port 8000, and through the proxy on port 80 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker deployment | MariaDB | database container and its volume | usa | docker-compose.yml:51 | image: mariadb:10.11 |
| 2 | Docker deployment | Redis | cache container and its volume | usa | docker-compose.yml:67 | image: redis:4 |
| 3 | Docker deployment | Nginx | proxy container and its configuration | usa | docker-compose.yml:41 | image: nginx:stable |
| 4 | Docker deployment | Management commands | wait for the database server | chiama | docker-entrypoint.sh:25 | python ping.py |
| 5 | Management commands | Database | connection attempts, one a second | usa | ping.py:28 | engine.raw_connection() |
| 6 | Docker deployment | Database | schema upgrade | chiama | docker-entrypoint.sh:29 | flask db upgrade |
| 7 | Docker deployment | Application server | gunicorn workers on port 8000 | attiva | docker-entrypoint.sh:33 | gunicorn 'CTFd:create_app()' |
| 8 | Nginx | Application server | requests of port 80 | chiama | conf/nginx/http.conf:45 | proxy_pass http://app_servers |

### Database schema migration at start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Application server, Database, Configuration, MariaDB, SQLite, Plugin loader, Challenge types |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application server | create_app runs, in every worker and command |
| avvio di un processo | Plugin loader | init_plugins runs at the end of create_app |

**Effects**

| node | what |
| --- | --- |
| Database | the schema is at the latest revision of the core and of the plugins |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration | Application server | address of the database | legge | CTFd/__init__.py:190 | app.config.from_object(config) |
| 2 | Application server | Database | creation of the database when missing | chiama | CTFd/__init__.py:244 | create_database() |
| 3 | Application server | Database | upgrade to the latest revision | scrive | CTFd/__init__.py:280 | upgrade() |
| 4 | Database | SQLite | tables created directly, then stamped at the latest revision | usa | CTFd/__init__.py:275 | db.create_all() |
| 5 | Database | MariaDB | address of the compose deployment | usa | docker-compose.yml:9 | DATABASE_URL=mysql+pymysql |
| 6 | Plugin loader | Challenge types | load of each plugin | chiama | CTFd/plugins/__init__.py:215 | module.load(app) |
| 7 | Challenge types | Plugin loader | name of the plugin whose migrations to run | chiama | CTFd/plugins/dynamic_challenges/__init__.py:154 | upgrade(plugin_name="dynamic_challenges") |
| 8 | Plugin loader | Database | migrations of the plugin | scrive | CTFd/plugins/migrations.py:111 | r.module.upgrade(op=op) |

### Test run on each database engine

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Database test workflows, Test suite, Application server, SQLite, MySQL, MariaDB, Postgres, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Database test workflows | a push to master or a pull request against it |

**Effects**

| node | what |
| --- | --- |
| Codecov | the coverage of the run is uploaded |
| Database test workflows | the run passes or fails on each engine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Database test workflows | push or pull request on master | attiva | .github/workflows/mysql.yml:8 | pull_request: |
| 2 | Database test workflows | Test suite | test command | chiama | .github/workflows/mysql.yml:48 | uv run make test |
| 3 | Test suite | Application server | test configuration | chiama | tests/helpers.py:156 | create_app(config) |
| 4 | Database test workflows | SQLite | in-memory database address | usa | .github/workflows/sqlite.yml:40 | TESTING_DATABASE_URL |
| 5 | Database test workflows | MySQL | address of the service container | usa | .github/workflows/mysql.yml:52 | job.services.mysql.ports |
| 6 | Database test workflows | MariaDB | address of the service container | usa | .github/workflows/mariadb.yml:52 | job.services.mariadb.ports |
| 7 | Database test workflows | Postgres | address of the service container | usa | .github/workflows/postgres.yml:59 | job.services.postgres.ports |
| 8 | Database test workflows | Codecov | coverage report | trasferisce | .github/workflows/mysql.yml:57 | ./coverage.xml |

### Theme asset build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Theme verification workflow, Admin Panel, Competition site, Theme assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Theme verification workflow | a push or pull request on master under CTFd/themes |
| comando | Competition site | yarn build, or yarn dev while developing, in a theme's folder |

**Effects**

| node | what |
| --- | --- |
| Theme assets | the committed static files match the sources |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Theme verification workflow | push or pull request that touches a theme | attiva | .github/workflows/verify-themes.yml:9 | CTFd/themes/** |
| 2 | Theme verification workflow | Admin Panel | build of the admin theme and diff of its static folder | chiama | .github/workflows/verify-themes.yml:37 | yarn verify |
| 3 | Theme verification workflow | Competition site | build of the core theme and diff of its static folder | chiama | .github/workflows/verify-themes.yml:45 | yarn verify |
| 4 | Admin Panel | Theme assets | compiled scripts, styles and manifest | scrive | CTFd/themes/admin/vite.config.js:18 | outDir: "static" |
| 5 | Competition site | Theme assets | compiled scripts, styles and manifest | scrive | CTFd/themes/core/vite.config.js:16 | outDir: "static" |

### Docker image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Docker image release workflow, Docker deployment, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Docker image release workflow | a release is published |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | the image of the release is public |
| GitHub Container Registry | the image of the release is public |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Docker image release workflow | published release | attiva | .github/workflows/docker-build.yml:5 | types: [published] |
| 2 | Docker image release workflow | Docker deployment | build context and Dockerfile | usa | .github/workflows/docker-build.yml:37 | context: . |
| 3 | Docker image release workflow | Docker Hub | image tagged latest and with the release tag | trasferisce | .github/workflows/docker-build.yml:41 | env.IMAGE_NAME }}:latest |
| 4 | Docker image release workflow | GitHub Container Registry | image tagged latest and with the release tag | trasferisce | .github/workflows/docker-build.yml:42 | ghcr.io/${{ env.IMAGE_NAME }}:latest |

### Core theme mirror

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Core theme mirror workflow, Competition site, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Core theme mirror workflow | a push to main |

**Effects**

| node | what |
| --- | --- |
| GitHub | the repository of the core theme has the new commits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Core theme mirror workflow | push to main, or a manual start | attiva | .github/workflows/mirror-core-theme.yml:6 | workflow_dispatch |
| 2 | Competition site | Core theme mirror workflow | history of the folder of the core theme | legge | .github/workflows/mirror-core-theme.yml:30 | --prefix="CTFd/themes/core" |
| 3 | Core theme mirror workflow | GitHub | the theme as its own repository | trasferisce | .github/workflows/mirror-core-theme.yml:30 | CTFd/core-theme.git |

### Lint and consistency checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Linting workflow, CI workflows, Docker deployment, Localisation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Linting workflow | any push or pull request |

**Effects**

| node | what |
| --- | --- |
| Linting workflow | the run fails on a lint error or on a generated file that is not current |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Linting workflow | any push or pull request | attiva | .github/workflows/lint.yml:4 | on: [push, pull_request] |
| 2 | Linting workflow | CI workflows | lint target of the Makefile | chiama | .github/workflows/lint.yml:36 | uv run make lint |
| 3 | Docker deployment | Linting workflow | Dockerfile and compose file to check | legge | .github/workflows/lint.yml:47 | docker compose -f docker-compose.yml config |
| 4 | Linting workflow | Localisation | catalogues to lint and to compile again | chiama | .github/workflows/lint.yml:55 | make translations-compile |

### Translation catalogue update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI workflows, Localisation, Application server, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CI workflows | make translations-extract, translations-update, translations-compile |

**Effects**

| node | what |
| --- | --- |
| Localisation | the catalogues and their compiled files are current |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI workflows | Localisation | extraction of the messages into messages.pot | scrive | Makefile:44 | pybabel extract -F babel.cfg |
| 2 | Application server | Localisation | translatable strings of the Python sources | legge | babel.cfg:1 | python: CTFd/**/*.py |
| 3 | Localisation | Crowdin | messages.pot, mapped to one .po file per language | stessa informazione | crowdin.yml:4 | LC_MESSAGES/messages.po |

### Demo data population

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Demo data script, Application server, Challenge, Team, User, Submission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Demo data script | python populate.py, with the amounts as options |

**Effects**

| node | what |
| --- | --- |
| Submission | the database holds a generated competition |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Demo data script | Application server | application with the configured database | chiama | populate.py:47 | app = create_app() |
| 2 | Demo data script | Challenge | generated challenges | scrive | populate.py:154 | chal = Challenges( |
| 3 | Demo data script | Team | generated teams | scrive | populate.py:238 | team = Teams( |
| 4 | Demo data script | User | generated users | scrive | populate.py:264 | user = Users( |
| 5 | Demo data script | Submission | generated solves | scrive | populate.py:353 | solve = Solves( |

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
| python-package | . | pyproject.toml |
| npm-package | CTFd/themes/admin | CTFd/themes/admin/package.json |
| npm-package | CTFd/themes/core | CTFd/themes/core/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | lint | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ctfd | . | uv | pyproject.toml | uv.lock | python, markup, javascript, shell | `[{"tool": "python", "version": ">=3.11,<3.12", "declared_in": "pyproject.toml:7"}, {"tool": "python", "version": "3.11", "declared_in": ".python-version"}, {"tool": "python", "version": "3.11", "declared_in": "Dockerfile:1"}]` | flask, sqlalchemy, marshmallow, pydantic, jinja, alembic, gunicorn, redis, boto3, pillow, babel, pytest, ruff, uv, docker, docker-compose | `{"command": "gunicorn 'CTFd:create_app()' --bind '0.0.0.0:8000' --workers $WORKERS --worker-tmp-dir \"$WORKER_TEMP_DIR\" --worker-class \"$WORKER_CLASS\" --access-logfile \"$ACCESS_LOG\" --error-logfile \"$ERROR_LOG\"", "declared_in": "docker-entrypoint.sh:33", "port": 8000}` | `{"command": "uv run make test", "declared_in": ".github/workflows/sqlite.yml:36"}` | `{"command": "ruff check CTFd/ migrations/ tests/", "declared_in": "Makefile:4"}` |  |
| admin | CTFd/themes/admin | yarn | CTFd/themes/admin/package.json | CTFd/themes/admin/yarn.lock | javascript, vue, css, markup | `[{"tool": "node", "version": "20.19", "declared_in": ".node-version"}]` | vue, vite, bootstrap, alpinejs, codemirror, fontawesome, prettier, eslint, yarn |  |  | `{"command": "eslint assets/ && prettier --check assets/", "declared_in": "CTFd/themes/admin/package.json:10"}` | `{"command": "vite build", "declared_in": "CTFd/themes/admin/package.json:8"}` |
| core-beta | CTFd/themes/core | yarn | CTFd/themes/core/package.json | CTFd/themes/core/yarn.lock | javascript, css, markup | `[{"tool": "node", "version": "20.19", "declared_in": ".node-version"}, {"tool": "node", "version": "16.x", "declared_in": "CTFd/themes/core/.github/workflows/build.yml:19"}]` | vue, vite, bootstrap, alpinejs, fontawesome, prettier, yarn |  |  | `{"command": "prettier --check assets/", "declared_in": "CTFd/themes/core/package.json:9"}` | `{"command": "vite build", "declared_in": "CTFd/themes/core/package.json:7"}` |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| http | admin | ctfd | CTFd/themes/admin/assets/js/compat/CTFd.js:35 | same origin, urlRoot + /api/v1 |
| http | core-beta | ctfd | CTFd/themes/core/assets/js/index.js:21 | same origin, the client @ctfdio/ctfd-js started with window.init |
| templates and built files | ctfd | admin | CTFd/__init__.py:215 | ThemeLoader of the admin theme; the built files come from its manifest |
| templates and built files | ctfd | core-beta | CTFd/__init__.py:213 | ThemeLoader of DEFAULT_THEME; the built files come from its manifest |
| build files served | ctfd | admin | CTFd/views.py:525 | /themes/<theme>/static/<path:path> |
| build files served | ctfd | core-beta | CTFd/views.py:525 | /themes/<theme>/static/<path:path> |
| code generation | ctfd | core-beta | CTFd/cli/__init__.py:24 | flask build jsenums writes assets/js/constants.js, a file that is not in the repository |
| alias | admin | core-beta | CTFd/themes/admin/vite.config.js:12 | the alias core points at ../core/assets/js/; no file of the admin theme imports through it |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | autenticazione | CTFd/auth.py, CTFd/config.ini | majorleaguecyber | CTFd/auth.py::oauth_login, CTFd/auth.py::oauth_redirect |
| SMTP server | servizio o API | CTFd/config.py, CTFd/config.ini |  | CTFd/utils/email/providers/smtp.py::SMTPEmailProvider.sendmail, CTFd/utils/email/providers/smtp.py::get_smtp |
|  | servizio o API | CTFd/config.py, CTFd/config.ini | mailgun | CTFd/utils/email/providers/mailgun.py::MailgunEmailProvider.sendmail |
|  | servizio o API | pyproject.toml, CTFd/config.py, CTFd/config.ini | aws.s3 | CTFd/utils/uploads/uploaders.py::S3Uploader |
|  | database | pyproject.toml, docker-compose.yml, CTFd/config.py | redis | CTFd/cache/__init__.py::CTFdCache, CTFd/utils/events/__init__.py::RedisEventManager |
|  | database | docker-compose.yml, .github/workflows/mariadb.yml | mariadb | CTFd/models/__init__.py::db, ping.py:24 |
|  | database | .github/workflows/mysql.yml, .github/workflows/mysql8.yml, pyproject.toml | mysql | CTFd/models/__init__.py::db |
|  | database | .github/workflows/postgres.yml, pyproject.toml | postgresql | CTFd/models/__init__.py::db |
|  | database | CTFd/config.py | sqlite | CTFd/models/__init__.py::db, CTFd/__init__.py:275 |
|  | gateway | docker-compose.yml, conf/nginx/http.conf | nginx |  |
|  | servizio o API | CTFd/config.py, CTFd/config.ini | github | CTFd/utils/git/github.py::GitHubProvider |
|  | servizio o API | CTFd/config.py, CTFd/config.ini | gitlab | CTFd/utils/git/gitlab.py::GitLabProvider |
| CTFd update server | servizio o API | CTFd/utils/updates/__init__.py, CTFd/config.ini |  | CTFd/utils/updates/__init__.py::update_check |
|  | servizio o API | .github/workflows | github.actions |  |
|  | servizio o API | .github/workflows/docker-build.yml | docker-hub |  |
| GitHub Container Registry | servizio o API | .github/workflows/docker-build.yml |  |  |
|  | servizio o API | .github/workflows/sqlite.yml, .codecov.yml | codecov |  |
|  | servizio o API | crowdin.yml | crowdin |  |

## 9. Entry points

### route

| module | method | path | handler | at | note | literal | prefix_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ctfd | GET | /setup | CTFd/views.py::setup | CTFd/views.py:78 |  |  |  |
| ctfd | POST | /setup | CTFd/views.py::setup | CTFd/views.py:78 |  |  |  |
| ctfd | GET | /setup/integrations | CTFd/views.py::integrations | CTFd/views.py:302 |  |  |  |
| ctfd | POST | /setup/integrations | CTFd/views.py::integrations | CTFd/views.py:302 |  |  |  |
| ctfd | GET | /notifications | CTFd/views.py::notifications | CTFd/views.py:330 |  |  |  |
| ctfd | GET | /settings | CTFd/views.py::settings | CTFd/views.py:336 |  |  |  |
| ctfd | GET | / | CTFd/views.py::static_html | CTFd/views.py:380 |  |  |  |
| ctfd | GET | /<path:route> | CTFd/views.py::static_html | CTFd/views.py:381 |  |  |  |
| ctfd | GET | /tos | CTFd/views.py::tos | CTFd/views.py:398 |  |  |  |
| ctfd | GET | /privacy | CTFd/views.py::privacy | CTFd/views.py:410 |  |  |  |
| ctfd | GET | /files | CTFd/views.py::files | CTFd/views.py:422 |  |  |  |
| ctfd | GET | /files/<path:path> | CTFd/views.py::files | CTFd/views.py:423 |  |  |  |
| ctfd | GET | /themes/<theme>/static/<path:path> | CTFd/views.py::themes | CTFd/views.py:525 |  |  |  |
| ctfd | GET | /themes/<theme>/static/<path:path> | CTFd/views.py::themes_beta | CTFd/views.py:547 | same rule as views.themes, registered after it; used to build addresses |  |  |
| ctfd | GET | /healthcheck | CTFd/views.py::healthcheck | CTFd/views.py:570 |  |  |  |
| ctfd | GET | /debug | CTFd/views.py::debug | CTFd/views.py:579 |  |  |  |
| ctfd | GET | /robots.txt | CTFd/views.py::robots | CTFd/views.py:596 |  |  |  |
| ctfd | GET | /setup/git | CTFd/git.py::repository | CTFd/git.py:88 |  | git.route("" | CTFd/git.py:19 |
| ctfd | DELETE | /setup/git | CTFd/git.py::repository | CTFd/git.py:88 |  | git.route("" | CTFd/git.py:19 |
| ctfd | POST | /setup/git/<provider_id>/device | CTFd/git.py::device | CTFd/git.py:127 |  | /<provider_id>/device |  |
| ctfd | POST | /setup/git/<provider_id>/device/token | CTFd/git.py::device_token | CTFd/git.py:139 |  | /<provider_id>/device/token |  |
| ctfd | POST | /setup/git/<provider_id>/token | CTFd/git.py::token | CTFd/git.py:161 |  | /<provider_id>/token |  |
| ctfd | GET | /setup/git/<provider_id>/repositories | CTFd/git.py::repositories | CTFd/git.py:177 |  | /<provider_id>/repositories |  |
| ctfd | POST | /setup/git/<provider_id>/repositories | CTFd/git.py::repositories | CTFd/git.py:177 |  | /<provider_id>/repositories |  |
| ctfd | GET | /confirm | CTFd/auth.py::confirm | CTFd/auth.py:35 |  |  |  |
| ctfd | POST | /confirm | CTFd/auth.py::confirm | CTFd/auth.py:35 |  |  |  |
| ctfd | GET | /confirm/<data> | CTFd/auth.py::confirm | CTFd/auth.py:36 |  |  |  |
| ctfd | POST | /confirm/<data> | CTFd/auth.py::confirm | CTFd/auth.py:36 |  |  |  |
| ctfd | GET | /reset_password | CTFd/auth.py::reset_password | CTFd/auth.py:117 |  |  |  |
| ctfd | POST | /reset_password | CTFd/auth.py::reset_password | CTFd/auth.py:117 |  |  |  |
| ctfd | GET | /reset_password/<data> | CTFd/auth.py::reset_password | CTFd/auth.py:118 |  |  |  |
| ctfd | POST | /reset_password/<data> | CTFd/auth.py::reset_password | CTFd/auth.py:118 |  |  |  |
| ctfd | GET | /register | CTFd/auth.py::register | CTFd/auth.py:234 |  |  |  |
| ctfd | POST | /register | CTFd/auth.py::register | CTFd/auth.py:234 |  |  |  |
| ctfd | GET | /login | CTFd/auth.py::login | CTFd/auth.py:440 |  |  |  |
| ctfd | POST | /login | CTFd/auth.py::login | CTFd/auth.py:440 |  |  |  |
| ctfd | GET | /oauth | CTFd/auth.py::oauth_login | CTFd/auth.py:516 |  |  |  |
| ctfd | GET | /redirect | CTFd/auth.py::oauth_redirect | CTFd/auth.py:545 |  |  |  |
| ctfd | GET | /logout | CTFd/auth.py::logout | CTFd/auth.py:676 |  |  |  |
| ctfd | GET | /challenges | CTFd/challenges.py::listing | CTFd/challenges.py:19 |  |  |  |
| ctfd | GET | /events | CTFd/events/__init__.py::subscribe | CTFd/events/__init__.py:10 |  |  |  |
| ctfd | GET | /scoreboard | CTFd/scoreboard.py::listing | CTFd/scoreboard.py:16 |  |  |  |
| ctfd | GET | /share/<type>/assets/<path> | CTFd/share.py::assets | CTFd/share.py:9 |  |  |  |
| ctfd | GET | /share/<type> | CTFd/share.py::share | CTFd/share.py:24 |  |  |  |
| ctfd | GET | /teams | CTFd/teams.py::listing | CTFd/teams.py:22 |  |  |  |
| ctfd | GET | /teams/invite | CTFd/teams.py::invite | CTFd/teams.py:56 |  |  |  |
| ctfd | POST | /teams/invite | CTFd/teams.py::invite | CTFd/teams.py:56 |  |  |  |
| ctfd | GET | /teams/join | CTFd/teams.py::join | CTFd/teams.py:124 |  |  |  |
| ctfd | POST | /teams/join | CTFd/teams.py::join | CTFd/teams.py:124 |  |  |  |
| ctfd | GET | /teams/new | CTFd/teams.py::new | CTFd/teams.py:188 |  |  |  |
| ctfd | POST | /teams/new | CTFd/teams.py::new | CTFd/teams.py:188 |  |  |  |
| ctfd | GET | /team | CTFd/teams.py::private | CTFd/teams.py:336 |  |  |  |
| ctfd | GET | /teams/<int:team_id> | CTFd/teams.py::public | CTFd/teams.py:373 |  |  |  |
| ctfd | GET | /users | CTFd/users.py::listing | CTFd/users.py:16 |  |  |  |
| ctfd | GET | /profile | CTFd/users.py::private | CTFd/users.py:48 |  |  |  |
| ctfd | GET | /user | CTFd/users.py::private | CTFd/users.py:49 |  |  |  |
| ctfd | GET | /users/<int:user_id> | CTFd/users.py::public | CTFd/users.py:69 |  |  |  |
| ctfd | GET | /admin | CTFd/admin/__init__.py::view | CTFd/admin/__init__.py:75 |  |  |  |
| ctfd | GET | /admin/plugins/<plugin> | CTFd/admin/__init__.py::plugin | CTFd/admin/__init__.py:82 |  |  |  |
| ctfd | POST | /admin/plugins/<plugin> | CTFd/admin/__init__.py::plugin | CTFd/admin/__init__.py:82 |  |  |  |
| ctfd | GET | /admin/import | CTFd/admin/__init__.py::import_ctf | CTFd/admin/__init__.py:110 |  |  |  |
| ctfd | POST | /admin/import | CTFd/admin/__init__.py::import_ctf | CTFd/admin/__init__.py:110 |  |  |  |
| ctfd | GET | /admin/export | CTFd/admin/__init__.py::export_ctf | CTFd/admin/__init__.py:131 |  |  |  |
| ctfd | POST | /admin/export | CTFd/admin/__init__.py::export_ctf | CTFd/admin/__init__.py:131 |  |  |  |
| ctfd | POST | /admin/import/csv | CTFd/admin/__init__.py::import_csv | CTFd/admin/__init__.py:143 |  |  |  |
| ctfd | GET | /admin/export/csv | CTFd/admin/__init__.py::export_csv | CTFd/admin/__init__.py:174 |  |  |  |
| ctfd | GET | /admin/config | CTFd/admin/__init__.py::config | CTFd/admin/__init__.py:191 |  |  |  |
| ctfd | POST | /admin/config | CTFd/admin/__init__.py::config | CTFd/admin/__init__.py:191 |  |  |  |
| ctfd | GET | /admin/reset | CTFd/admin/__init__.py::reset | CTFd/admin/__init__.py:223 |  |  |  |
| ctfd | POST | /admin/reset | CTFd/admin/__init__.py::reset | CTFd/admin/__init__.py:223 |  |  |  |
| ctfd | GET | /admin/audiences | CTFd/admin/audiences.py::audiences_listing | CTFd/admin/audiences.py:10 |  |  |  |
| ctfd | GET | /admin/audiences/new | CTFd/admin/audiences.py::audiences_new | CTFd/admin/audiences.py:25 |  |  |  |
| ctfd | GET | /admin/audiences/<int:audience_id> | CTFd/admin/audiences.py::audiences_detail | CTFd/admin/audiences.py:31 |  |  |  |
| ctfd | GET | /admin/challenges | CTFd/admin/challenges.py::challenges_listing | CTFd/admin/challenges.py:12 |  |  |  |
| ctfd | GET | /admin/challenges/<int:challenge_id> | CTFd/admin/challenges.py::challenges_detail | CTFd/admin/challenges.py:37 |  |  |  |
| ctfd | GET | /admin/challenges/preview/<int:challenge_id> | CTFd/admin/challenges.py::challenges_preview | CTFd/admin/challenges.py:77 |  |  |  |
| ctfd | GET | /admin/challenges/new | CTFd/admin/challenges.py::challenges_new | CTFd/admin/challenges.py:116 |  |  |  |
| ctfd | GET | /admin/modules | CTFd/admin/modules.py::modules_listing | CTFd/admin/modules.py:9 |  |  |  |
| ctfd | GET | /admin/modules/new | CTFd/admin/modules.py::modules_new | CTFd/admin/modules.py:24 |  |  |  |
| ctfd | GET | /admin/modules/<int:module_id> | CTFd/admin/modules.py::modules_detail | CTFd/admin/modules.py:30 |  |  |  |
| ctfd | GET | /admin/notifications | CTFd/admin/notifications.py::notifications | CTFd/admin/notifications.py:8 |  |  |  |
| ctfd | GET | /admin/pages | CTFd/admin/pages.py::pages_listing | CTFd/admin/pages.py:10 |  |  |  |
| ctfd | GET | /admin/pages/new | CTFd/admin/pages.py::pages_new | CTFd/admin/pages.py:17 |  |  |  |
| ctfd | POST | /admin/pages/preview | CTFd/admin/pages.py::pages_preview | CTFd/admin/pages.py:23 |  |  |  |
| ctfd | GET | /admin/pages/<int:page_id> | CTFd/admin/pages.py::pages_detail | CTFd/admin/pages.py:38 |  |  |  |
| ctfd | GET | /admin/scoreboard | CTFd/admin/scoreboard.py::scoreboard_listing | CTFd/admin/scoreboard.py:9 |  |  |  |
| ctfd | GET | /admin/statistics | CTFd/admin/statistics.py::statistics | CTFd/admin/statistics.py:10 |  |  |  |
| ctfd | GET | /admin/submissions | CTFd/admin/submissions.py::submissions_listing | CTFd/admin/submissions.py:10 |  |  |  |
| ctfd | GET | /admin/submissions/<submission_type> | CTFd/admin/submissions.py::submissions_listing | CTFd/admin/submissions.py:11 |  |  |  |
| ctfd | GET | /admin/teams | CTFd/admin/teams.py::teams_listing | CTFd/admin/teams.py:9 |  |  |  |
| ctfd | GET | /admin/teams/new | CTFd/admin/teams.py::teams_new | CTFd/admin/teams.py:41 |  |  |  |
| ctfd | GET | /admin/teams/<int:team_id> | CTFd/admin/teams.py::teams_detail | CTFd/admin/teams.py:47 |  |  |  |
| ctfd | GET | /admin/users | CTFd/admin/users.py::users_listing | CTFd/admin/users.py:11 |  |  |  |
| ctfd | GET | /admin/users/new | CTFd/admin/users.py::users_new | CTFd/admin/users.py:52 |  |  |  |
| ctfd | GET | /admin/users/<int:user_id> | CTFd/admin/users.py::users_detail | CTFd/admin/users.py:58 |  |  |  |
| ctfd | GET | /plugins/challenges/assets/<path:path> | CTFd/plugins/__init__.py::register_plugin_assets_directory | CTFd/plugins/challenges/__init__.py:372 |  | /plugins/challenges/assets/ |  |
| ctfd | GET | /plugins/dynamic_challenges/assets/<path:path> | CTFd/plugins/__init__.py::register_plugin_assets_directory | CTFd/plugins/dynamic_challenges/__init__.py:157 |  | /plugins/dynamic_challenges/assets/ |  |
| ctfd | GET | /plugins/flags/assets/<path:path> | CTFd/plugins/__init__.py::register_plugin_assets_directory | CTFd/plugins/flags/__init__.py:83 |  | /plugins/flags/assets/ |  |
| ctfd | GET | /api/v1/audiences | CTFd/api/v1/audiences.py::AudienceList.get | CTFd/api/v1/audiences.py:17 |  | route("") |  |
| ctfd | POST | /api/v1/audiences | CTFd/api/v1/audiences.py::AudienceList.post | CTFd/api/v1/audiences.py:17 |  | route("") |  |
| ctfd | GET | /api/v1/audiences/<int:audience_id> | CTFd/api/v1/audiences.py::Audience.get | CTFd/api/v1/audiences.py:70 |  | /<int:audience_id> |  |
| ctfd | PATCH | /api/v1/audiences/<int:audience_id> | CTFd/api/v1/audiences.py::Audience.patch | CTFd/api/v1/audiences.py:70 |  | /<int:audience_id> |  |
| ctfd | DELETE | /api/v1/audiences/<int:audience_id> | CTFd/api/v1/audiences.py::Audience.delete | CTFd/api/v1/audiences.py:70 |  | /<int:audience_id> |  |
| ctfd | GET | /api/v1/audiences/<int:audience_id>/members | CTFd/api/v1/audiences.py::AudienceMemberList.get | CTFd/api/v1/audiences.py:106 |  | /<int:audience_id>/members |  |
| ctfd | POST | /api/v1/audiences/<int:audience_id>/members | CTFd/api/v1/audiences.py::AudienceMemberList.post | CTFd/api/v1/audiences.py:106 |  | /<int:audience_id>/members |  |
| ctfd | DELETE | /api/v1/audiences/<int:audience_id>/members/<int:member_id> | CTFd/api/v1/audiences.py::AudienceMember.delete | CTFd/api/v1/audiences.py:155 |  | /<int:audience_id>/members/<int:member_id> |  |
| ctfd | GET | /api/v1/awards | CTFd/api/v1/awards.py::AwardList.get | CTFd/api/v1/awards.py:39 |  | route("") |  |
| ctfd | POST | /api/v1/awards | CTFd/api/v1/awards.py::AwardList.post | CTFd/api/v1/awards.py:39 |  | route("") |  |
| ctfd | GET | /api/v1/awards/<award_id> | CTFd/api/v1/awards.py::Award.get | CTFd/api/v1/awards.py:141 |  | /<award_id> |  |
| ctfd | DELETE | /api/v1/awards/<award_id> | CTFd/api/v1/awards.py::Award.delete | CTFd/api/v1/awards.py:141 |  | /<award_id> |  |
| ctfd | GET | /api/v1/brackets | CTFd/api/v1/brackets.py::BracketList.get | CTFd/api/v1/brackets.py:14 |  | route("") |  |
| ctfd | POST | /api/v1/brackets | CTFd/api/v1/brackets.py::BracketList.post | CTFd/api/v1/brackets.py:14 |  | route("") |  |
| ctfd | PATCH | /api/v1/brackets/<int:bracket_id> | CTFd/api/v1/brackets.py::Bracket.patch | CTFd/api/v1/brackets.py:62 |  | /<int:bracket_id> |  |
| ctfd | DELETE | /api/v1/brackets/<int:bracket_id> | CTFd/api/v1/brackets.py::Bracket.delete | CTFd/api/v1/brackets.py:62 |  | /<int:bracket_id> |  |
| ctfd | GET | /api/v1/challenges | CTFd/api/v1/challenges.py::ChallengeList.get | CTFd/api/v1/challenges.py:108 |  | route("") |  |
| ctfd | POST | /api/v1/challenges | CTFd/api/v1/challenges.py::ChallengeList.post | CTFd/api/v1/challenges.py:108 |  | route("") |  |
| ctfd | GET | /api/v1/challenges/types | CTFd/api/v1/challenges.py::ChallengeTypes.get | CTFd/api/v1/challenges.py:314 |  | /types |  |
| ctfd | GET | /api/v1/challenges/<challenge_id> | CTFd/api/v1/challenges.py::Challenge.get | CTFd/api/v1/challenges.py:334 |  | /<challenge_id> |  |
| ctfd | PATCH | /api/v1/challenges/<challenge_id> | CTFd/api/v1/challenges.py::Challenge.patch | CTFd/api/v1/challenges.py:334 |  | /<challenge_id> |  |
| ctfd | DELETE | /api/v1/challenges/<challenge_id> | CTFd/api/v1/challenges.py::Challenge.delete | CTFd/api/v1/challenges.py:334 |  | /<challenge_id> |  |
| ctfd | POST | /api/v1/challenges/attempt | CTFd/api/v1/challenges.py::ChallengeAttempt.post | CTFd/api/v1/challenges.py:660 |  | /attempt |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/solves | CTFd/api/v1/challenges.py::ChallengeSolves.get | CTFd/api/v1/challenges.py:1069 |  | /<challenge_id>/solves |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/files | CTFd/api/v1/challenges.py::ChallengeFiles.get | CTFd/api/v1/challenges.py:1102 |  | /<challenge_id>/files |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/tags | CTFd/api/v1/challenges.py::ChallengeTags.get | CTFd/api/v1/challenges.py:1124 |  | /<challenge_id>/tags |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/topics | CTFd/api/v1/challenges.py::ChallengeTopics.get | CTFd/api/v1/challenges.py:1139 |  | /<challenge_id>/topics |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/hints | CTFd/api/v1/challenges.py::ChallengeHints.get | CTFd/api/v1/challenges.py:1159 |  | /<challenge_id>/hints |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/flags | CTFd/api/v1/challenges.py::ChallengeFlags.get | CTFd/api/v1/challenges.py:1173 |  | /<challenge_id>/flags |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/requirements | CTFd/api/v1/challenges.py::ChallengeRequirements.get | CTFd/api/v1/challenges.py:1187 |  | /<challenge_id>/requirements |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/ratings | CTFd/api/v1/challenges.py::ChallengeRatings.get | CTFd/api/v1/challenges.py:1195 |  | /<challenge_id>/ratings |  |
| ctfd | PUT | /api/v1/challenges/<challenge_id>/ratings | CTFd/api/v1/challenges.py::ChallengeRatings.put | CTFd/api/v1/challenges.py:1195 |  | /<challenge_id>/ratings |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/solution | CTFd/api/v1/challenges.py::ChallengeSolution.get | CTFd/api/v1/challenges.py:1340 |  | /<challenge_id>/solution |  |
| ctfd | GET | /api/v1/comments | CTFd/api/v1/comments.py::CommentList.get | CTFd/api/v1/comments.py:60 |  | route("") |  |
| ctfd | POST | /api/v1/comments | CTFd/api/v1/comments.py::CommentList.post | CTFd/api/v1/comments.py:60 |  | route("") |  |
| ctfd | DELETE | /api/v1/comments/<comment_id> | CTFd/api/v1/comments.py::Comment.delete | CTFd/api/v1/comments.py:146 |  | /<comment_id> |  |
| ctfd | GET | /api/v1/configs | CTFd/api/v1/config.py::ConfigList.get | CTFd/api/v1/config.py:40 |  | route("") |  |
| ctfd | POST | /api/v1/configs | CTFd/api/v1/config.py::ConfigList.post | CTFd/api/v1/config.py:40 |  | route("") |  |
| ctfd | PATCH | /api/v1/configs | CTFd/api/v1/config.py::ConfigList.patch | CTFd/api/v1/config.py:40 |  | route("") |  |
| ctfd | GET | /api/v1/configs/<config_key> | CTFd/api/v1/config.py::Config.get | CTFd/api/v1/config.py:128 |  | /<config_key> |  |
| ctfd | PATCH | /api/v1/configs/<config_key> | CTFd/api/v1/config.py::Config.patch | CTFd/api/v1/config.py:128 |  | /<config_key> |  |
| ctfd | DELETE | /api/v1/configs/<config_key> | CTFd/api/v1/config.py::Config.delete | CTFd/api/v1/config.py:128 |  | /<config_key> |  |
| ctfd | GET | /api/v1/configs/fields | CTFd/api/v1/config.py::FieldList.get | CTFd/api/v1/config.py:203 |  | /fields |  |
| ctfd | POST | /api/v1/configs/fields | CTFd/api/v1/config.py::FieldList.post | CTFd/api/v1/config.py:203 |  | /fields |  |
| ctfd | GET | /api/v1/configs/fields/<field_id> | CTFd/api/v1/config.py::Field.get | CTFd/api/v1/config.py:247 |  | /fields/<field_id> |  |
| ctfd | PATCH | /api/v1/configs/fields/<field_id> | CTFd/api/v1/config.py::Field.patch | CTFd/api/v1/config.py:247 |  | /fields/<field_id> |  |
| ctfd | DELETE | /api/v1/configs/fields/<field_id> | CTFd/api/v1/config.py::Field.delete | CTFd/api/v1/config.py:247 |  | /fields/<field_id> |  |
| ctfd | POST | /api/v1/exports/raw | CTFd/api/v1/exports.py::ExportList.post | CTFd/api/v1/exports.py:14 |  | /raw |  |
| ctfd | GET | /api/v1/files | CTFd/api/v1/files.py::FilesList.get | CTFd/api/v1/files.py:38 |  | route("") |  |
| ctfd | POST | /api/v1/files | CTFd/api/v1/files.py::FilesList.post | CTFd/api/v1/files.py:38 |  | route("") |  |
| ctfd | GET | /api/v1/files/<file_id> | CTFd/api/v1/files.py::FilesDetail.get | CTFd/api/v1/files.py:145 |  | /<file_id> |  |
| ctfd | DELETE | /api/v1/files/<file_id> | CTFd/api/v1/files.py::FilesDetail.delete | CTFd/api/v1/files.py:145 |  | /<file_id> |  |
| ctfd | GET | /api/v1/flags | CTFd/api/v1/flags.py::FlagList.get | CTFd/api/v1/flags.py:38 |  | route("") |  |
| ctfd | POST | /api/v1/flags | CTFd/api/v1/flags.py::FlagList.post | CTFd/api/v1/flags.py:38 |  | route("") |  |
| ctfd | GET | /api/v1/flags/types | CTFd/api/v1/flags.py::FlagTypes.get | CTFd/api/v1/flags.py:113 |  | /types |  |
| ctfd | GET | /api/v1/flags/types/<type_name> | CTFd/api/v1/flags.py::FlagType.get | CTFd/api/v1/flags.py:127 |  | /types/<type_name> |  |
| ctfd | GET | /api/v1/flags/<flag_id> | CTFd/api/v1/flags.py::Flag.get | CTFd/api/v1/flags.py:136 |  | /<flag_id> |  |
| ctfd | DELETE | /api/v1/flags/<flag_id> | CTFd/api/v1/flags.py::Flag.delete | CTFd/api/v1/flags.py:136 |  | /<flag_id> |  |
| ctfd | PATCH | /api/v1/flags/<flag_id> | CTFd/api/v1/flags.py::Flag.patch | CTFd/api/v1/flags.py:136 |  | /<flag_id> |  |
| ctfd | GET | /api/v1/hints | CTFd/api/v1/hints.py::HintList.get | CTFd/api/v1/hints.py:41 |  | route("") |  |
| ctfd | POST | /api/v1/hints | CTFd/api/v1/hints.py::HintList.post | CTFd/api/v1/hints.py:41 |  | route("") |  |
| ctfd | GET | /api/v1/hints/<hint_id> | CTFd/api/v1/hints.py::Hint.get | CTFd/api/v1/hints.py:108 |  | /<hint_id> |  |
| ctfd | PATCH | /api/v1/hints/<hint_id> | CTFd/api/v1/hints.py::Hint.patch | CTFd/api/v1/hints.py:108 |  | /<hint_id> |  |
| ctfd | DELETE | /api/v1/hints/<hint_id> | CTFd/api/v1/hints.py::Hint.delete | CTFd/api/v1/hints.py:108 |  | /<hint_id> |  |
| ctfd | GET | /api/v1/modules | CTFd/api/v1/modules.py::ModuleList.get | CTFd/api/v1/modules.py:19 |  | route("") |  |
| ctfd | POST | /api/v1/modules | CTFd/api/v1/modules.py::ModuleList.post | CTFd/api/v1/modules.py:19 |  | route("") |  |
| ctfd | GET | /api/v1/modules/<int:module_id> | CTFd/api/v1/modules.py::Module.get | CTFd/api/v1/modules.py:68 |  | /<int:module_id> |  |
| ctfd | PATCH | /api/v1/modules/<int:module_id> | CTFd/api/v1/modules.py::Module.patch | CTFd/api/v1/modules.py:68 |  | /<int:module_id> |  |
| ctfd | DELETE | /api/v1/modules/<int:module_id> | CTFd/api/v1/modules.py::Module.delete | CTFd/api/v1/modules.py:68 |  | /<int:module_id> |  |
| ctfd | GET | /api/v1/modules/<int:module_id>/challenges | CTFd/api/v1/modules.py::ModuleChallengeList.get | CTFd/api/v1/modules.py:104 |  | /<int:module_id>/challenges |  |
| ctfd | POST | /api/v1/modules/<int:module_id>/challenges | CTFd/api/v1/modules.py::ModuleChallengeList.post | CTFd/api/v1/modules.py:104 |  | /<int:module_id>/challenges |  |
| ctfd | GET | /api/v1/modules/<int:module_id>/audiences | CTFd/api/v1/modules.py::ModuleAudienceAccessList.get | CTFd/api/v1/modules.py:138 |  | /<int:module_id>/audiences |  |
| ctfd | POST | /api/v1/modules/<int:module_id>/audiences | CTFd/api/v1/modules.py::ModuleAudienceAccessList.post | CTFd/api/v1/modules.py:138 |  | /<int:module_id>/audiences |  |
| ctfd | DELETE | /api/v1/modules/<int:module_id>/audiences/<int:audience_id> | CTFd/api/v1/modules.py::ModuleAudienceAccessItem.delete | CTFd/api/v1/modules.py:174 |  | /<int:module_id>/audiences/<int:audience_id> |  |
| ctfd | GET | /api/v1/notifications | CTFd/api/v1/notifications.py::NotificantionList.get | CTFd/api/v1/notifications.py:40 |  | route("") |  |
| ctfd | HEAD | /api/v1/notifications | CTFd/api/v1/notifications.py::NotificantionList.head | CTFd/api/v1/notifications.py:40 |  | route("") |  |
| ctfd | POST | /api/v1/notifications | CTFd/api/v1/notifications.py::NotificantionList.post | CTFd/api/v1/notifications.py:40 |  | route("") |  |
| ctfd | GET | /api/v1/notifications/<notification_id> | CTFd/api/v1/notifications.py::Notification.get | CTFd/api/v1/notifications.py:156 |  | /<notification_id> |  |
| ctfd | DELETE | /api/v1/notifications/<notification_id> | CTFd/api/v1/notifications.py::Notification.delete | CTFd/api/v1/notifications.py:156 |  | /<notification_id> |  |
| ctfd | GET | /api/v1/pages | CTFd/api/v1/pages.py::PageList.get | CTFd/api/v1/pages.py:40 |  | route("") |  |
| ctfd | POST | /api/v1/pages | CTFd/api/v1/pages.py::PageList.post | CTFd/api/v1/pages.py:40 |  | route("") |  |
| ctfd | GET | /api/v1/pages/<page_id> | CTFd/api/v1/pages.py::PageDetail.get | CTFd/api/v1/pages.py:119 |  | /<page_id> |  |
| ctfd | PATCH | /api/v1/pages/<page_id> | CTFd/api/v1/pages.py::PageDetail.patch | CTFd/api/v1/pages.py:119 |  | /<page_id> |  |
| ctfd | DELETE | /api/v1/pages/<page_id> | CTFd/api/v1/pages.py::PageDetail.delete | CTFd/api/v1/pages.py:119 |  | /<page_id> |  |
| ctfd | GET | /api/v1/scoreboard | CTFd/api/v1/scoreboard.py::ScoreboardList.get | CTFd/api/v1/scoreboard.py:23 |  | route("") |  |
| ctfd | GET | /api/v1/scoreboard/top/<int:count> | CTFd/api/v1/scoreboard.py::ScoreboardDetail.get | CTFd/api/v1/scoreboard.py:89 |  | /top/<int:count> |  |
| ctfd | POST | /api/v1/shares | CTFd/api/v1/shares.py::Share.post | CTFd/api/v1/shares.py:12 |  | route("") |  |
| ctfd | GET | /api/v1/solutions | CTFd/api/v1/solutions.py::SolutionList.get | CTFd/api/v1/solutions.py:51 |  | route("") |  |
| ctfd | POST | /api/v1/solutions | CTFd/api/v1/solutions.py::SolutionList.post | CTFd/api/v1/solutions.py:51 |  | route("") |  |
| ctfd | GET | /api/v1/solutions/<solution_id> | CTFd/api/v1/solutions.py::Solution.get | CTFd/api/v1/solutions.py:147 |  | /<solution_id> |  |
| ctfd | PATCH | /api/v1/solutions/<solution_id> | CTFd/api/v1/solutions.py::Solution.patch | CTFd/api/v1/solutions.py:147 |  | /<solution_id> |  |
| ctfd | DELETE | /api/v1/solutions/<solution_id> | CTFd/api/v1/solutions.py::Solution.delete | CTFd/api/v1/solutions.py:147 |  | /<solution_id> |  |
| ctfd | GET | /api/v1/statistics/challenges/<column> | CTFd/api/v1/statistics/challenges.py::ChallengePropertyCounts.get | CTFd/api/v1/statistics/challenges.py:13 |  | /challenges/<column> |  |
| ctfd | GET | /api/v1/statistics/challenges/solves | CTFd/api/v1/statistics/challenges.py::ChallengeSolveStatistics.get | CTFd/api/v1/statistics/challenges.py:40 |  | /challenges/solves |  |
| ctfd | GET | /api/v1/statistics/challenges/solves/percentages | CTFd/api/v1/statistics/challenges.py::ChallengeSolvePercentages.get | CTFd/api/v1/statistics/challenges.py:90 |  | /challenges/solves/percentages |  |
| ctfd | GET | /api/v1/statistics/progression/matrix | CTFd/api/v1/statistics/progression.py::ProgressionMatrix.get | CTFd/api/v1/statistics/progression.py:12 |  | /progression/matrix |  |
| ctfd | GET | /api/v1/statistics/scores/distribution | CTFd/api/v1/statistics/scores.py::ScoresDistribution.get | CTFd/api/v1/statistics/scores.py:11 |  | /scores/distribution |  |
| ctfd | GET | /api/v1/statistics/submissions/<column> | CTFd/api/v1/statistics/submissions.py::SubmissionPropertyCounts.get | CTFd/api/v1/statistics/submissions.py:9 |  | /submissions/<column> |  |
| ctfd | GET | /api/v1/statistics/teams | CTFd/api/v1/statistics/teams.py::TeamStatistics.get | CTFd/api/v1/statistics/teams.py:8 |  | /teams |  |
| ctfd | GET | /api/v1/statistics/users | CTFd/api/v1/statistics/users.py::UserStatistics.get | CTFd/api/v1/statistics/users.py:9 |  | /users |  |
| ctfd | GET | /api/v1/statistics/users/<column> | CTFd/api/v1/statistics/users.py::UserPropertyCounts.get | CTFd/api/v1/statistics/users.py:19 |  | /users/<column> |  |
| ctfd | GET | /api/v1/submissions | CTFd/api/v1/submissions.py::SubmissionsList.get | CTFd/api/v1/submissions.py:44 |  | route("") |  |
| ctfd | POST | /api/v1/submissions | CTFd/api/v1/submissions.py::SubmissionsList.post | CTFd/api/v1/submissions.py:44 |  | route("") |  |
| ctfd | GET | /api/v1/submissions/<submission_id> | CTFd/api/v1/submissions.py::Submission.get | CTFd/api/v1/submissions.py:151 |  | /<submission_id> |  |
| ctfd | PATCH | /api/v1/submissions/<submission_id> | CTFd/api/v1/submissions.py::Submission.patch | CTFd/api/v1/submissions.py:151 |  | /<submission_id> |  |
| ctfd | DELETE | /api/v1/submissions/<submission_id> | CTFd/api/v1/submissions.py::Submission.delete | CTFd/api/v1/submissions.py:151 |  | /<submission_id> |  |
| ctfd | GET | /api/v1/tags | CTFd/api/v1/tags.py::TagList.get | CTFd/api/v1/tags.py:36 |  | route("") |  |
| ctfd | POST | /api/v1/tags | CTFd/api/v1/tags.py::TagList.post | CTFd/api/v1/tags.py:36 |  | route("") |  |
| ctfd | GET | /api/v1/tags/<tag_id> | CTFd/api/v1/tags.py::Tag.get | CTFd/api/v1/tags.py:107 |  | /<tag_id> |  |
| ctfd | PATCH | /api/v1/tags/<tag_id> | CTFd/api/v1/tags.py::Tag.patch | CTFd/api/v1/tags.py:107 |  | /<tag_id> |  |
| ctfd | DELETE | /api/v1/tags/<tag_id> | CTFd/api/v1/tags.py::Tag.delete | CTFd/api/v1/tags.py:107 |  | /<tag_id> |  |
| ctfd | GET | /api/v1/teams | CTFd/api/v1/teams.py::TeamList.get | CTFd/api/v1/teams.py:62 |  | route("") |  |
| ctfd | POST | /api/v1/teams | CTFd/api/v1/teams.py::TeamList.post | CTFd/api/v1/teams.py:62 |  | route("") |  |
| ctfd | GET | /api/v1/teams/<int:team_id> | CTFd/api/v1/teams.py::TeamPublic.get | CTFd/api/v1/teams.py:180 |  | /<int:team_id> |  |
| ctfd | PATCH | /api/v1/teams/<int:team_id> | CTFd/api/v1/teams.py::TeamPublic.patch | CTFd/api/v1/teams.py:180 |  | /<int:team_id> |  |
| ctfd | DELETE | /api/v1/teams/<int:team_id> | CTFd/api/v1/teams.py::TeamPublic.delete | CTFd/api/v1/teams.py:180 |  | /<int:team_id> |  |
| ctfd | GET | /api/v1/teams/me | CTFd/api/v1/teams.py::TeamPrivate.get | CTFd/api/v1/teams.py:271 |  | /me |  |
| ctfd | PATCH | /api/v1/teams/me | CTFd/api/v1/teams.py::TeamPrivate.patch | CTFd/api/v1/teams.py:271 |  | /me |  |
| ctfd | DELETE | /api/v1/teams/me | CTFd/api/v1/teams.py::TeamPrivate.delete | CTFd/api/v1/teams.py:271 |  | /me |  |
| ctfd | POST | /api/v1/teams/me/members | CTFd/api/v1/teams.py::TeamPrivateMembers.post | CTFd/api/v1/teams.py:407 |  | /me/members |  |
| ctfd | GET | /api/v1/teams/<team_id>/members | CTFd/api/v1/teams.py::TeamMembers.get | CTFd/api/v1/teams.py:429 |  | /<team_id>/members |  |
| ctfd | POST | /api/v1/teams/<team_id>/members | CTFd/api/v1/teams.py::TeamMembers.post | CTFd/api/v1/teams.py:429 |  | /<team_id>/members |  |
| ctfd | DELETE | /api/v1/teams/<team_id>/members | CTFd/api/v1/teams.py::TeamMembers.delete | CTFd/api/v1/teams.py:429 |  | /<team_id>/members |  |
| ctfd | GET | /api/v1/teams/me/solves | CTFd/api/v1/teams.py::TeamPrivateSolves.get | CTFd/api/v1/teams.py:520 |  | /me/solves |  |
| ctfd | GET | /api/v1/teams/me/fails | CTFd/api/v1/teams.py::TeamPrivateFails.get | CTFd/api/v1/teams.py:541 |  | /me/fails |  |
| ctfd | GET | /api/v1/teams/me/awards | CTFd/api/v1/teams.py::TeamPrivateAwards.get | CTFd/api/v1/teams.py:571 |  | /me/awards |  |
| ctfd | GET | /api/v1/teams/<team_id>/solves | CTFd/api/v1/teams.py::TeamPublicSolves.get | CTFd/api/v1/teams.py:591 |  | /<team_id>/solves |  |
| ctfd | GET | /api/v1/teams/<team_id>/fails | CTFd/api/v1/teams.py::TeamPublicFails.get | CTFd/api/v1/teams.py:616 |  | /<team_id>/fails |  |
| ctfd | GET | /api/v1/teams/<team_id>/awards | CTFd/api/v1/teams.py::TeamPublicAwards.get | CTFd/api/v1/teams.py:650 |  | /<team_id>/awards |  |
| ctfd | GET | /api/v1/tokens | CTFd/api/v1/tokens.py::TokenList.get | CTFd/api/v1/tokens.py:47 |  | route("") |  |
| ctfd | POST | /api/v1/tokens | CTFd/api/v1/tokens.py::TokenList.post | CTFd/api/v1/tokens.py:47 |  | route("") |  |
| ctfd | GET | /api/v1/tokens/<token_id> | CTFd/api/v1/tokens.py::TokenDetail.get | CTFd/api/v1/tokens.py:107 |  | /<token_id> |  |
| ctfd | DELETE | /api/v1/tokens/<token_id> | CTFd/api/v1/tokens.py::TokenDetail.delete | CTFd/api/v1/tokens.py:107 |  | /<token_id> |  |
| ctfd | GET | /api/v1/topics | CTFd/api/v1/topics.py::TopicList.get | CTFd/api/v1/topics.py:37 |  | route("") |  |
| ctfd | POST | /api/v1/topics | CTFd/api/v1/topics.py::TopicList.post | CTFd/api/v1/topics.py:37 |  | route("") |  |
| ctfd | DELETE | /api/v1/topics | CTFd/api/v1/topics.py::TopicList.delete | CTFd/api/v1/topics.py:37 |  | route("") |  |
| ctfd | GET | /api/v1/topics/<topic_id> | CTFd/api/v1/topics.py::Topic.get | CTFd/api/v1/topics.py:148 |  | /<topic_id> |  |
| ctfd | DELETE | /api/v1/topics/<topic_id> | CTFd/api/v1/topics.py::Topic.delete | CTFd/api/v1/topics.py:148 |  | /<topic_id> |  |
| ctfd | GET | /api/v1/unlocks | CTFd/api/v1/unlocks.py::UnlockList.get | CTFd/api/v1/unlocks.py:57 |  | route("") |  |
| ctfd | POST | /api/v1/unlocks | CTFd/api/v1/unlocks.py::UnlockList.post | CTFd/api/v1/unlocks.py:57 |  | route("") |  |
| ctfd | GET | /api/v1/users | CTFd/api/v1/users.py::UserList.get | CTFd/api/v1/users.py:69 |  | route("") |  |
| ctfd | POST | /api/v1/users | CTFd/api/v1/users.py::UserList.post | CTFd/api/v1/users.py:69 |  | route("") |  |
| ctfd | GET | /api/v1/users/<int:user_id> | CTFd/api/v1/users.py::UserPublic.get | CTFd/api/v1/users.py:191 |  | /<int:user_id> |  |
| ctfd | PATCH | /api/v1/users/<int:user_id> | CTFd/api/v1/users.py::UserPublic.patch | CTFd/api/v1/users.py:191 |  | /<int:user_id> |  |
| ctfd | DELETE | /api/v1/users/<int:user_id> | CTFd/api/v1/users.py::UserPublic.delete | CTFd/api/v1/users.py:191 |  | /<int:user_id> |  |
| ctfd | GET | /api/v1/users/me | CTFd/api/v1/users.py::UserPrivate.get | CTFd/api/v1/users.py:296 |  | /me |  |
| ctfd | PATCH | /api/v1/users/me | CTFd/api/v1/users.py::UserPrivate.patch | CTFd/api/v1/users.py:296 |  | /me |  |
| ctfd | GET | /api/v1/users/me/submissions | CTFd/api/v1/users.py::UserPrivateSubmissions.get | CTFd/api/v1/users.py:354 |  | /me/submissions |  |
| ctfd | GET | /api/v1/users/me/solves | CTFd/api/v1/users.py::UserPrivateSolves.get | CTFd/api/v1/users.py:374 |  | /me/solves |  |
| ctfd | GET | /api/v1/users/me/fails | CTFd/api/v1/users.py::UserPrivateFails.get | CTFd/api/v1/users.py:391 |  | /me/fails |  |
| ctfd | GET | /api/v1/users/me/awards | CTFd/api/v1/users.py::UserPrivateAwards.get | CTFd/api/v1/users.py:416 |  | /me/awards |  |
| ctfd | GET | /api/v1/users/<user_id>/solves | CTFd/api/v1/users.py::UserPublicSolves.get | CTFd/api/v1/users.py:434 |  | /<user_id>/solves |  |
| ctfd | GET | /api/v1/users/<user_id>/fails | CTFd/api/v1/users.py::UserPublicFails.get | CTFd/api/v1/users.py:457 |  | /<user_id>/fails |  |
| ctfd | GET | /api/v1/users/<user_id>/awards | CTFd/api/v1/users.py::UserPublicAwards.get | CTFd/api/v1/users.py:487 |  | /<user_id>/awards |  |
| ctfd | POST | /api/v1/users/<int:user_id>/email | CTFd/api/v1/users.py::UserEmails.post | CTFd/api/v1/users.py:509 |  | /<int:user_id>/email |  |

### page

| module | template | title | rendered_by | at | route | scripts | also |
| --- | --- | --- | --- | --- | --- | --- | --- |
| core-beta | CTFd/themes/core/templates/setup.html | Setup | CTFd/views.py::setup | CTFd/views.py:294 | /setup | CTFd/themes/core/assets/js/setup.js |  |
| core-beta | CTFd/themes/core/templates/login.html | Login | CTFd/auth.py::login | CTFd/auth.py:513 | /login |  |  |
| core-beta | CTFd/themes/core/templates/register.html | Register | CTFd/auth.py::register | CTFd/auth.py:437 | /register |  |  |
| core-beta | CTFd/themes/core/templates/confirm.html | Confirm | CTFd/auth.py::confirm | CTFd/auth.py:114 | /confirm |  |  |
| core-beta | CTFd/themes/core/templates/reset_password.html | Reset Password | CTFd/auth.py::reset_password | CTFd/auth.py:231 | /reset_password |  | /reset_password/<data> with mode set |
| core-beta | CTFd/themes/core/templates/challenges.html | Challenges | CTFd/challenges.py::listing | CTFd/challenges.py:49 | /challenges | CTFd/themes/core/assets/js/challenges.js |  |
| core-beta | CTFd/themes/core/templates/challenge.html | window of one challenge | CTFd/api/v1/challenges.py::Challenge.get | CTFd/api/v1/challenges.py:574 | /api/v1/challenges/<challenge_id> |  | the rendered HTML is a field of the JSON answer |
| core-beta | CTFd/themes/core/templates/scoreboard.html | Scoreboard | CTFd/scoreboard.py::listing | CTFd/scoreboard.py:29 | /scoreboard | CTFd/themes/core/assets/js/scoreboard.js |  |
| core-beta | CTFd/themes/core/templates/notifications.html | Notifications | CTFd/views.py::notifications | CTFd/views.py:333 | /notifications | CTFd/themes/core/assets/js/notifications.js |  |
| core-beta | CTFd/themes/core/templates/settings.html | Settings | CTFd/views.py::settings | CTFd/views.py:365 | /settings | CTFd/themes/core/assets/js/settings.js |  |
| core-beta | CTFd/themes/core/templates/page.html | {page.title} | CTFd/views.py::static_html | CTFd/views.py:395 | /<path:route> | CTFd/themes/core/assets/js/page.js | /tos, /privacy, /share/<type>, /admin/pages/preview and /confirm/<data> render the same template |
| core-beta | CTFd/themes/core/templates/teams/teams.html | Teams | CTFd/teams.py::listing | CTFd/teams.py:46 | /teams | CTFd/themes/core/assets/js/teams/list.js |  |
| core-beta | CTFd/themes/core/templates/teams/public.html | {team.name} | CTFd/teams.py::public | CTFd/teams.py:393 | /teams/<int:team_id> | CTFd/themes/core/assets/js/teams/public.js |  |
| core-beta | CTFd/themes/core/templates/teams/private.html | {team.name} | CTFd/teams.py::private | CTFd/teams.py:359 | /team | CTFd/themes/core/assets/js/teams/private.js |  |
| core-beta | CTFd/themes/core/templates/teams/team_enrollment.html | Team | CTFd/teams.py::private | CTFd/teams.py:345 | /team |  | when the user has no team |
| core-beta | CTFd/themes/core/templates/teams/new_team.html | Create Team | CTFd/teams.py::new | CTFd/teams.py:222 | /teams/new |  |  |
| core-beta | CTFd/themes/core/templates/teams/join_team.html | Join Team | CTFd/teams.py::join | CTFd/teams.py:145 | /teams/join |  |  |
| core-beta | CTFd/themes/core/templates/teams/invite.html | Join Team | CTFd/teams.py::invite | CTFd/teams.py:88 | /teams/invite |  |  |
| core-beta | CTFd/themes/core/templates/users/users.html | Users | CTFd/users.py::listing | CTFd/users.py:38 | /users | CTFd/themes/core/assets/js/users/list.js |  |
| core-beta | CTFd/themes/core/templates/users/private.html | {user.name} | CTFd/users.py::private | CTFd/users.py:60 | /user | CTFd/themes/core/assets/js/users/private.js | /profile |
| core-beta | CTFd/themes/core/templates/users/public.html | {user.name} | CTFd/users.py::public | CTFd/users.py:80 | /users/<int:user_id> | CTFd/themes/core/assets/js/users/public.js |  |
| core-beta | CTFd/themes/core/templates/errors | error pages 401, 403, 404, 429, 500 and 502 | CTFd/errors.py::render_error | CTFd/errors.py:15 | any |  |  |
| admin | CTFd/themes/admin/templates/statistics.html | Statistics | CTFd/admin/statistics.py::statistics | CTFd/admin/statistics.py:75 | /admin/statistics | CTFd/themes/admin/assets/js/pages/statistics.js |  |
| admin | CTFd/themes/admin/templates/notifications.html | Notifications | CTFd/admin/notifications.py::notifications | CTFd/admin/notifications.py:12 | /admin/notifications | CTFd/themes/admin/assets/js/pages/notifications.js |  |
| admin | CTFd/themes/admin/templates/pages.html | Pages | CTFd/admin/pages.py::pages_listing | CTFd/admin/pages.py:14 | /admin/pages | CTFd/themes/admin/assets/js/pages/pages.js |  |
| admin | CTFd/themes/admin/templates/editor.html | page editor | CTFd/admin/pages.py::pages_detail | CTFd/admin/pages.py:50 | /admin/pages/<int:page_id> | CTFd/themes/admin/assets/js/pages/editor.js | /admin/pages/new |
| admin | CTFd/themes/admin/templates/users/users.html | Users | CTFd/admin/users.py::users_listing | CTFd/admin/users.py:42 | /admin/users | CTFd/themes/admin/assets/js/pages/users.js |  |
| admin | CTFd/themes/admin/templates/users/new.html | Create User | CTFd/admin/users.py::users_new | CTFd/admin/users.py:55 | /admin/users/new | CTFd/themes/admin/assets/js/pages/user.js |  |
| admin | CTFd/themes/admin/templates/users/user.html | {user.name} | CTFd/admin/users.py::users_detail | CTFd/admin/users.py:99 | /admin/users/<int:user_id> | CTFd/themes/admin/assets/js/pages/user.js |  |
| admin | CTFd/themes/admin/templates/teams/teams.html | Teams | CTFd/admin/teams.py::teams_listing | CTFd/admin/teams.py:31 | /admin/teams | CTFd/themes/admin/assets/js/pages/teams.js |  |
| admin | CTFd/themes/admin/templates/teams/new.html | Create Team | CTFd/admin/teams.py::teams_new | CTFd/admin/teams.py:44 | /admin/teams/new | CTFd/themes/admin/assets/js/pages/team.js |  |
| admin | CTFd/themes/admin/templates/teams/team.html | {team.name} | CTFd/admin/teams.py::teams_detail | CTFd/admin/teams.py:75 | /admin/teams/<int:team_id> | CTFd/themes/admin/assets/js/pages/team.js |  |
| admin | CTFd/themes/admin/templates/scoreboard.html | Scoreboard | CTFd/admin/scoreboard.py::scoreboard_listing | CTFd/admin/scoreboard.py:14 | /admin/scoreboard | CTFd/themes/admin/assets/js/pages/scoreboard.js |  |
| admin | CTFd/themes/admin/templates/challenges/challenges.html | Challenges | CTFd/admin/challenges.py::challenges_listing | CTFd/admin/challenges.py:28 | /admin/challenges | CTFd/themes/admin/assets/js/pages/challenges.js |  |
| admin | CTFd/themes/admin/templates/challenges/new.html | Create Challenge | CTFd/admin/challenges.py::challenges_new | CTFd/admin/challenges.py:120 | /admin/challenges/new | CTFd/themes/admin/assets/js/pages/challenge.js |  |
| admin | CTFd/themes/admin/templates/challenges/challenge.html | {challenge.name} | CTFd/admin/challenges.py::challenges_detail | CTFd/admin/challenges.py:66 | /admin/challenges/<int:challenge_id> | CTFd/themes/admin/assets/js/pages/challenge.js |  |
| admin | CTFd/themes/admin/templates/challenges/preview.html | challenge preview | CTFd/admin/challenges.py::challenges_preview | CTFd/admin/challenges.py:111 | /admin/challenges/preview/<int:challenge_id> | CTFd/themes/core/assets/js/challenges.js |  |
| admin | CTFd/themes/admin/templates/modules/modules.html | Modules | CTFd/admin/modules.py::modules_listing | CTFd/admin/modules.py:19 | /admin/modules |  |  |
| admin | CTFd/themes/admin/templates/modules/new.html | Create Module | CTFd/admin/modules.py::modules_new | CTFd/admin/modules.py:27 | /admin/modules/new | CTFd/themes/admin/assets/js/pages/module.js |  |
| admin | CTFd/themes/admin/templates/modules/module.html | {module.name} | CTFd/admin/modules.py::modules_detail | CTFd/admin/modules.py:56 | /admin/modules/<int:module_id> | CTFd/themes/admin/assets/js/pages/module.js |  |
| admin | CTFd/themes/admin/templates/audiences/audiences.html | Audiences | CTFd/admin/audiences.py::audiences_listing | CTFd/admin/audiences.py:20 | /admin/audiences |  |  |
| admin | CTFd/themes/admin/templates/audiences/new.html | Create Audience | CTFd/admin/audiences.py::audiences_new | CTFd/admin/audiences.py:28 | /admin/audiences/new | CTFd/themes/admin/assets/js/pages/audience.js |  |
| admin | CTFd/themes/admin/templates/audiences/audience.html | {audience.name} | CTFd/admin/audiences.py::audiences_detail | CTFd/admin/audiences.py:50 | /admin/audiences/<int:audience_id> | CTFd/themes/admin/assets/js/pages/audience.js |  |
| admin | CTFd/themes/admin/templates/submissions.html | Submissions | CTFd/admin/submissions.py::submissions_listing | CTFd/admin/submissions.py:47 | /admin/submissions | CTFd/themes/admin/assets/js/pages/submissions.js | /admin/submissions/<submission_type> |
| admin | CTFd/themes/admin/templates/config.html | Configuration | CTFd/admin/__init__.py::config | CTFd/admin/__init__.py:215 | /admin/config | CTFd/themes/admin/assets/js/pages/configs.js | its 21 sections are the templates of configs |
| admin | CTFd/themes/admin/templates/import.html | Import | CTFd/admin/__init__.py::import_ctf | CTFd/admin/__init__.py:118 | /admin/import |  |  |
| admin | CTFd/themes/admin/templates/reset.html | Reset | CTFd/admin/__init__.py::reset | CTFd/admin/__init__.py:291 | /admin/reset | CTFd/themes/admin/assets/js/pages/reset.js |  |
| admin | CTFd/themes/admin/templates/integrations.html | integration stored | CTFd/views.py::integrations | CTFd/views.py:321 | /setup/integrations |  |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| registration form | CTFd/themes/core/templates/register.html | CTFd/themes/core/templates/register.html:29 | POST /register |  |
| login form | CTFd/themes/core/templates/login.html | CTFd/themes/core/templates/login.html:26 | POST /login |  |
| Login with Major League Cyber | CTFd/themes/core/templates/login.html | CTFd/themes/core/templates/login.html:18 | GET /oauth |  |
| Forgot your password? | CTFd/themes/core/templates/login.html | CTFd/themes/core/templates/login.html:45 | GET /reset_password |  |
| Login with Major League Cyber | CTFd/themes/core/templates/register.html | CTFd/themes/core/templates/register.html:18 | GET /oauth |  |
| resend confirmation email | CTFd/themes/core/templates/confirm.html | CTFd/themes/core/templates/confirm.html:44 | POST /confirm |  |
| password reset form | CTFd/themes/core/templates/reset_password.html | CTFd/themes/core/templates/reset_password.html:42 | POST /reset_password |  |
| a challenge of the board | CTFd/themes/core/templates/challenges.html | CTFd/themes/core/templates/challenges.html:54 | GET /api/v1/challenges/<challenge_id> | CTFd/themes/core/assets/js/challenges.js:353 |
| Submit a flag | CTFd/themes/core/templates/challenge.html | CTFd/themes/core/templates/challenge.html:185 | POST /api/v1/challenges/attempt | CTFd/themes/core/assets/js/challenges.js:214 |
| open a hint | CTFd/themes/core/templates/challenge.html | CTFd/themes/core/templates/challenge.html:117 | GET /api/v1/hints/<hint_id>, then POST /api/v1/unlocks when its cost is accepted | CTFd/themes/core/assets/js/challenges.js:33 |
| Submissions tab | CTFd/themes/core/templates/challenge.html | CTFd/themes/core/templates/challenge.html:18 | GET /api/v1/users/me/submissions | CTFd/themes/core/assets/js/challenges.js:132 |
| Solution tab | CTFd/themes/core/templates/challenge.html | CTFd/themes/core/templates/challenge.html:29 | GET /api/v1/solutions/<solution_id>, after POST /api/v1/unlocks when locked | CTFd/themes/core/assets/js/challenges.js:162 |
| Solves tab | CTFd/themes/core/templates/challenge.html | CTFd/themes/core/templates/challenge.html:38 | GET /api/v1/challenges/<challenge_id>/solves | CTFd/themes/core/assets/js/challenges.js:123 |
| a file of the challenge | CTFd/themes/core/templates/challenge.html | CTFd/themes/core/templates/challenge.html:145 | GET /files/<path:path> |  |
| Share | CTFd/themes/core/templates/challenge.html | CTFd/themes/core/templates/challenge.html:215 | POST /api/v1/shares | CTFd/themes/core/assets/js/challenges.js:193 |
| submit a rating | CTFd/themes/core/templates/challenge.html | CTFd/themes/core/templates/challenge.html:274 | PUT /api/v1/challenges/<challenge_id>/ratings | CTFd/themes/core/assets/js/challenges.js:266 |
| profile form | CTFd/themes/core/templates/settings.html | CTFd/themes/core/templates/settings.html:40 | PATCH /api/v1/users/me | CTFd/themes/core/assets/js/settings.js:41 |
| Generate an access token | CTFd/themes/core/templates/settings.html | CTFd/themes/core/templates/settings.html:124 | POST /api/v1/tokens | CTFd/themes/core/assets/js/settings.js:71 |
| delete an access token | CTFd/themes/core/templates/settings.html | CTFd/themes/core/templates/settings.html:213 | DELETE /api/v1/tokens/<token_id> | CTFd/themes/core/assets/js/settings.js:91 |
| create a team | CTFd/themes/core/templates/teams/new_team.html | CTFd/themes/core/templates/teams/new_team.html:16 | POST /teams/new |  |
| join a team | CTFd/themes/core/templates/teams/join_team.html | CTFd/themes/core/templates/teams/join_team.html:15 | POST /teams/join |  |
| accept an invite | CTFd/themes/core/templates/teams/invite.html | CTFd/themes/core/templates/teams/invite.html:27 | POST /teams/invite |  |
| edit the team | CTFd/themes/core/templates/teams/private.html | CTFd/themes/core/templates/teams/private.html:16 | PATCH /api/v1/teams/me | CTFd/themes/core/assets/js/teams/private.js:41 |
| choose the captain | CTFd/themes/core/templates/teams/private.html | CTFd/themes/core/templates/teams/private.html:110 | PATCH /api/v1/teams/me | CTFd/themes/core/assets/js/teams/private.js:67 |
| invite members | CTFd/themes/core/templates/teams/private.html | CTFd/themes/core/templates/teams/private.html:288 | POST /api/v1/teams/me/members | CTFd/themes/core/assets/js/teams/private.js:116 |
| disband the team | CTFd/themes/core/templates/teams/private.html | CTFd/themes/core/templates/teams/private.html:207 | DELETE /api/v1/teams/me | CTFd/themes/core/assets/js/teams/private.js:92 |
| choose a language | CTFd/themes/core/templates/components/navbar.html | CTFd/themes/core/templates/components/navbar.html:188 | language cookie, and PATCH /api/v1/users/me when signed in | CTFd/themes/core/assets/js/components/language.js:12 |
| Logout | CTFd/themes/core/templates/components/navbar.html | CTFd/themes/core/templates/components/navbar.html:135 | GET /logout |  |
| setup form | CTFd/themes/core/templates/setup.html | CTFd/themes/core/templates/setup.html:32 | POST /setup |  |
| log in to a git provider | CTFd/themes/core/templates/setup.html | CTFd/themes/core/templates/setup.html:382 | POST /setup/git/<provider_id>/device | CTFd/themes/core/assets/js/setup.js:88 |
| connect with a personal token | CTFd/themes/core/templates/setup.html | CTFd/themes/core/templates/setup.html:392 | POST /setup/git/<provider_id>/token | CTFd/themes/core/assets/js/setup.js:122 |
| link a repository | CTFd/themes/core/templates/setup.html | CTFd/themes/core/templates/setup.html:448 | POST /setup/git/<provider_id>/repositories | CTFd/themes/core/assets/js/setup.js:154 |
| create a repository | CTFd/themes/core/templates/setup.html | CTFd/themes/core/templates/setup.html:464 | POST /setup/git/<provider_id>/repositories | CTFd/themes/core/assets/js/setup.js:154 |
| Disconnect | CTFd/themes/core/templates/setup.html | CTFd/themes/core/templates/setup.html:427 | DELETE /setup/git | CTFd/themes/core/assets/js/setup.js:189 |
| Connect a challenge repository | CTFd/themes/admin/templates/configs/repository.html | CTFd/themes/admin/templates/configs/repository.html:21 | GET /setup/git | CTFd/themes/admin/templates/configs/repository.html:170 |
| Disconnect the challenge repository | CTFd/themes/admin/templates/configs/repository.html | CTFd/themes/admin/templates/configs/repository.html:16 | DELETE /setup/git | CTFd/themes/admin/templates/configs/repository.html:181 |
| Update a section of the configuration | CTFd/themes/admin/templates/configs/general.html | CTFd/themes/admin/assets/js/pages/configs.js:436 | PATCH /api/v1/configs | CTFd/themes/admin/assets/js/pages/configs.js:83 |
| Export | CTFd/themes/admin/templates/configs/backup.html | CTFd/themes/admin/templates/configs/backup.html:24 | GET /admin/export |  |
| Import | CTFd/themes/admin/templates/configs/backup.html | CTFd/themes/admin/templates/configs/backup.html:44 | POST /admin/import | CTFd/themes/admin/assets/js/pages/configs.js:297 |
| Download CSV | CTFd/themes/admin/templates/configs/backup.html | CTFd/themes/admin/templates/configs/backup.html:54 | GET /admin/export/csv |  |
| Import CSV | CTFd/themes/admin/templates/configs/backup.html | CTFd/themes/admin/templates/configs/backup.html:65 | POST /admin/import/csv | CTFd/themes/admin/assets/js/pages/configs.js:228 |
| reset form | CTFd/themes/admin/templates/reset.html | CTFd/themes/admin/templates/reset.html:16 | POST /admin/reset | CTFd/themes/admin/assets/js/pages/reset.js:17 |
| notification form | CTFd/themes/admin/templates/notifications.html | CTFd/themes/admin/templates/notifications.html:13 | POST /api/v1/notifications | CTFd/themes/admin/assets/js/pages/notifications.js:19 |
| Save a page | CTFd/themes/admin/templates/editor.html | CTFd/themes/admin/assets/js/pages/editor.js:93 | POST /api/v1/pages or PATCH /api/v1/pages/<page_id> | CTFd/themes/admin/assets/js/pages/editor.js:30 |
| Preview a page | CTFd/themes/admin/templates/editor.html | CTFd/themes/admin/assets/js/pages/editor.js:98 | POST /admin/pages/preview | CTFd/themes/admin/assets/js/pages/editor.js:73 |
| create a user | CTFd/themes/admin/templates/modals/users/create.html | CTFd/themes/admin/templates/modals/users/create.html:3 | POST /api/v1/users | CTFd/themes/admin/assets/js/pages/user.js:37 |
| edit a user | CTFd/themes/admin/templates/modals/users/edit.html | CTFd/themes/admin/templates/modals/users/edit.html:3 | PATCH /api/v1/users/<int:user_id> | CTFd/themes/admin/assets/js/pages/user.js:88 |
| send an e-mail to a user | CTFd/themes/admin/templates/modals/mail/send.html | CTFd/themes/admin/templates/modals/mail/send.html:2 | POST /api/v1/users/<int:user_id>/email | CTFd/themes/admin/assets/js/pages/user.js:187 |
| award a user | CTFd/themes/admin/templates/modals/awards/create.html | CTFd/themes/admin/templates/modals/awards/create.html:2 | POST /api/v1/awards | CTFd/themes/admin/assets/js/pages/user.js:151 |
| create a team | CTFd/themes/admin/templates/modals/teams/create.html | CTFd/themes/admin/templates/modals/teams/create.html:3 | POST /api/v1/teams | CTFd/themes/admin/assets/js/pages/team.js:31 |
| edit a team | CTFd/themes/admin/templates/modals/teams/edit.html | CTFd/themes/admin/templates/modals/teams/edit.html:3 | PATCH /api/v1/teams/<int:team_id> | CTFd/themes/admin/assets/js/pages/team.js:84 |
| choose a team's captain | CTFd/themes/admin/templates/modals/teams/captain.html | CTFd/themes/admin/templates/modals/teams/captain.html:1 | PATCH /api/v1/teams/<int:team_id> | CTFd/themes/admin/assets/js/pages/team.js:366 |
| create a challenge | CTFd/themes/admin/templates/challenges/new.html | CTFd/themes/admin/assets/js/pages/challenge.js:31 | POST /api/v1/challenges | CTFd/themes/admin/assets/js/pages/challenge.js:34 |
| finish a new challenge (flag, files, state) | CTFd/themes/admin/templates/challenges/new.html | CTFd/themes/admin/templates/challenges/new.html:23 | POST /api/v1/flags, POST /api/v1/files, PATCH /api/v1/challenges/<challenge_id> | CTFd/themes/admin/assets/js/pages/challenge.js:323 |
| update a challenge | CTFd/themes/admin/templates/challenges/challenge.html | CTFd/themes/admin/assets/js/pages/challenge.js:251 | GET /api/v1/challenges/<challenge_id>/flags, then PATCH /api/v1/challenges/<challenge_id> | CTFd/themes/admin/assets/js/pages/challenge.js:260 |
| delete a challenge | CTFd/themes/admin/templates/challenges/challenge.html | CTFd/themes/admin/assets/js/pages/challenge.js:219 | DELETE /api/v1/challenges/<challenge_id> | CTFd/themes/admin/assets/js/pages/challenge.js:226 |
| create a module | CTFd/themes/admin/templates/modules/new.html | CTFd/themes/admin/templates/modules/new.html:10 | POST /api/v1/modules | CTFd/themes/admin/assets/js/pages/module.js:29 |
| link an audience to a module | CTFd/themes/admin/templates/modules/module.html | CTFd/themes/admin/templates/modules/module.html:64 | POST /api/v1/modules/<int:module_id>/audiences | CTFd/themes/admin/assets/js/pages/module.js:97 |
| add challenges to a module | CTFd/themes/admin/templates/modules/module.html | CTFd/themes/admin/templates/modules/module.html:110 | PATCH /api/v1/challenges/<challenge_id> | CTFd/themes/admin/assets/js/pages/module.js:146 |
| create an audience | CTFd/themes/admin/templates/audiences/new.html | CTFd/themes/admin/templates/audiences/new.html:10 | POST /api/v1/audiences | CTFd/themes/admin/assets/js/pages/audience.js:29 |
| add a member to an audience | CTFd/themes/admin/templates/audiences/audience.html | CTFd/themes/admin/templates/audiences/audience.html:113 | POST /api/v1/audiences/<int:audience_id>/members | CTFd/themes/admin/assets/js/pages/audience.js:98 |
| delete selected submissions | CTFd/themes/admin/templates/submissions.html | CTFd/themes/admin/templates/submissions.html:69 | DELETE /api/v1/submissions/<submission_id> | CTFd/themes/admin/assets/js/pages/submissions.js:46 |
| mark submissions correct | CTFd/themes/admin/templates/submissions.html | CTFd/themes/admin/assets/js/pages/submissions.js:164 | PATCH /api/v1/submissions/<submission_id> | CTFd/themes/admin/assets/js/pages/submissions.js:67 |
| mark submissions incorrect | CTFd/themes/admin/templates/submissions.html | CTFd/themes/admin/assets/js/pages/submissions.js:165 | PATCH /api/v1/submissions/<submission_id> | CTFd/themes/admin/assets/js/pages/submissions.js:97 |
| hide or show accounts | CTFd/themes/admin/templates/scoreboard.html | CTFd/themes/admin/templates/scoreboard.html:14 | PATCH /api/v1/users/<int:user_id> or PATCH /api/v1/teams/<int:team_id> | CTFd/themes/admin/assets/js/pages/scoreboard.js:48 |

### main

| module | symbol | how |
| --- | --- | --- |
| ctfd | CTFd/__init__.py::create_app | application factory: gunicorn 'CTFd:create_app()', also called by every script below |
| ctfd | wsgi.py:11 | flask run, or python wsgi.py on port 4000 |
| ctfd | serve.py:43 | python serve.py, the debug server on port 4000 by default |
| ctfd | manage.py:11 | python manage.py <command>, a FlaskGroup |
| ctfd | docker-entrypoint.sh:33 | the image's entrypoint: waits for the database, migrates, starts gunicorn |
| ctfd | ping.py:26 | python ping.py, waits until the database server answers |
| ctfd | import.py:15 | python import.py export.zip, the older form of the import_ctf command |
| ctfd | export.py:14 | python export.py [file], the older form of the export_ctf command |
| ctfd | populate.py:147 | python populate.py, fills the database with generated data |
| ctfd | migrations/1_2_0_upgrade_2_0_0.py | a one-off script that moves the data of version 1.2.0 to 2.0.0 |
| admin | CTFd/themes/admin/vite.config.js:57 | 17 page scripts and 5 style sheets built by vite, loaded by the templates through the manifest |
| core-beta | CTFd/themes/core/vite.config.js:55 | 14 scripts and 1 style sheet built by vite, loaded by the templates through the manifest |

### command

| name | module | what | symbol | at |
| --- | --- | --- | --- | --- |
| get_config <key> | ctfd |  | CTFd/cli/__init__.py::get_config | CTFd/cli/__init__.py:34 |
| set_config <key> <value> | ctfd |  | CTFd/cli/__init__.py::set_config | CTFd/cli/__init__.py:40 |
| build <cmd> | ctfd |  | CTFd/cli/__init__.py::build | CTFd/cli/__init__.py:47 |
| export_ctf [path] | ctfd |  | CTFd/cli/__init__.py::export_ctf | CTFd/cli/__init__.py:54 |
| import_ctf <path> [--delete_import_on_finish] | ctfd |  | CTFd/cli/__init__.py::import_ctf | CTFd/cli/__init__.py:73 |
| db | ctfd | the commands of Flask-Migrate (flask db upgrade), added by migrations.init_app | CTFd/__init__.py:254 |  |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.force_subdirectory_redirect | CTFd/utils/initialization/__init__.py:212 | before every request, only when APPLICATION_ROOT is not / |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.inject_theme | CTFd/utils/initialization/__init__.py:219 | when an address with a theme is built |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.needs_setup | CTFd/utils/initialization/__init__.py:226 | before every request: redirect to /setup, or 403 while an import runs |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.tracker | CTFd/utils/initialization/__init__.py:252 | before every request of a signed-in user: tracking record |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.banned | CTFd/utils/initialization/__init__.py:307 | before every request: 403 for a banned user or team |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.change_password | CTFd/utils/initialization/__init__.py:333 | before every request: redirect to the reset page of a user who must change the password |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.tokens | CTFd/utils/initialization/__init__.py:364 | before every request: sign-in by the Authorization header |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.csrf | CTFd/utils/initialization/__init__.py:392 | before every request: nonce check of unsafe methods |
| ctfd | CTFd/utils/initialization/__init__.py::init_request_processors.response_headers | CTFd/utils/initialization/__init__.py:430 | after every request: Cross-Origin-Opener-Policy |
| ctfd | CTFd/errors.py::render_error | CTFd/__init__.py:349 | on the errors 401, 403, 404, 500 and 502 |
| ctfd | CTFd/git.py::handle_git_error | CTFd/git.py:83 | on a GitError of the git blueprint |
| ctfd | CTFd/utils/sessions/__init__.py::CachingSessionInterface.open_session | CTFd/__init__.py:55 | at the start of every request; save_session at its end |
| ctfd | CTFd/plugins/__init__.py::init_plugins | CTFd/__init__.py:353 | at start: load(app) of every folder of CTFd/plugins, unless SAFE_MODE |
| ctfd | CTFd/plugins/challenges/__init__.py::load | CTFd/plugins/challenges/__init__.py:371 | at start, by init_plugins |
| ctfd | CTFd/plugins/dynamic_challenges/__init__.py::load | CTFd/plugins/dynamic_challenges/__init__.py:153 | at start, by init_plugins: migrations of the plugin, then its challenge type |
| ctfd | CTFd/plugins/flags/__init__.py::load | CTFd/plugins/flags/__init__.py:82 | at start, by init_plugins |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| core-beta | refresh of the score graph and of the table while the page is open | CTFd/themes/core/assets/js/scoreboard.js:30 | CTFd/themes/core/assets/js/scoreboard.js:30 | window.scoreboardUpdateInterval, five minutes by default, in the browser |
| core-beta | refresh of the rows of the table while the page is open | CTFd/themes/core/assets/js/scoreboard.js:53 | CTFd/themes/core/assets/js/scoreboard.js:53 | window.scoreboardUpdateInterval, five minutes by default, in the browser |
| admin | refresh of the statistics graphs while the page is open | CTFd/themes/admin/assets/js/pages/statistics.js:681 | CTFd/themes/admin/assets/js/pages/statistics.js:681 | five minutes, in the browser |
| admin | refresh of a team's graphs while its window is open | CTFd/themes/admin/assets/js/pages/team.js:601 | CTFd/themes/admin/assets/js/pages/team.js:601 | a timer in the browser |
| admin | refresh of a user's graphs while its window is open | CTFd/themes/admin/assets/js/pages/user.js:517 | CTFd/themes/admin/assets/js/pages/user.js:517 | a timer in the browser |

### event

| module | what | at | runs_in |
| --- | --- | --- | --- |
| ctfd | message of the Redis channel ctf, handed to the open event streams of the worker | CTFd/utils/events/__init__.py:86 | a greenlet of every worker, when the cache is Redis |
|  | CTFd SQLite CI, on a push or a pull request to master | .github/workflows/sqlite.yml:4 | Github Actions |
|  | CTFd MySQL CI, on a push or a pull request to master | .github/workflows/mysql.yml:4 | Github Actions |
|  | CTFd MySQL 8.0 CI, on a push or a pull request to master | .github/workflows/mysql8.yml:4 | Github Actions |
|  | CTFd MariaDB CI, on a push or a pull request to master | .github/workflows/mariadb.yml:4 | Github Actions |
|  | CTFd Postgres CI, on a push or a pull request to master | .github/workflows/postgres.yml:4 | Github Actions |
|  | Linting, on any push or pull request | .github/workflows/lint.yml:4 | Github Actions |
|  | Theme Verification, on a push or a pull request to master that touches CTFd/themes | .github/workflows/verify-themes.yml:4 | Github Actions |
|  | Docker build image on release, when a release is published | .github/workflows/docker-build.yml:4 | Github Actions |
|  | Mirror core-theme, on a push to main or by hand | .github/workflows/mirror-core-theme.yml:2 | Github Actions |
|  | build of the core theme, on a push to main of the mirrored repository | CTFd/themes/core/.github/workflows/build.yml:3 | Github Actions of the mirrored repository only |
|  | prettier of the core theme, on a pull request of the mirrored repository | CTFd/themes/core/.github/workflows/prettier.yml:3 | Github Actions of the mirrored repository only |

### test

| module | at | runner |
| --- | --- | --- |
| ctfd | CTFd/plugins/flags/tests/test_flags.py | pytest |
| ctfd | tests/admin/test_challenges.py | pytest |
| ctfd | tests/admin/test_config.py | pytest |
| ctfd | tests/admin/test_csv.py | pytest |
| ctfd | tests/admin/test_fields.py | pytest |
| ctfd | tests/admin/test_notifications.py | pytest |
| ctfd | tests/admin/test_pages.py | pytest |
| ctfd | tests/admin/test_scoreboard.py | pytest |
| ctfd | tests/admin/test_statistics.py | pytest |
| ctfd | tests/admin/test_submissions.py | pytest |
| ctfd | tests/admin/test_teams.py | pytest |
| ctfd | tests/admin/test_users.py | pytest |
| ctfd | tests/admin/test_views.py | pytest |
| ctfd | tests/api/test_tokens.py | pytest |
| ctfd | tests/api/v1/challenges/requirements/test_requirements.py | pytest |
| ctfd | tests/api/v1/statistics/test_scores.py | pytest |
| ctfd | tests/api/v1/teams/test_scoring.py | pytest |
| ctfd | tests/api/v1/teams/test_team_members.py | pytest |
| ctfd | tests/api/v1/teams/test_teams.py | pytest |
| ctfd | tests/api/v1/test_audiences.py | pytest |
| ctfd | tests/api/v1/test_awards.py | pytest |
| ctfd | tests/api/v1/test_brackets.py | pytest |
| ctfd | tests/api/v1/test_challenges.py | pytest |
| ctfd | tests/api/v1/test_comments.py | pytest |
| ctfd | tests/api/v1/test_config.py | pytest |
| ctfd | tests/api/v1/test_csrf.py | pytest |
| ctfd | tests/api/v1/test_exports.py | pytest |
| ctfd | tests/api/v1/test_fields.py | pytest |
| ctfd | tests/api/v1/test_files.py | pytest |
| ctfd | tests/api/v1/test_flags.py | pytest |
| ctfd | tests/api/v1/test_hints.py | pytest |
| ctfd | tests/api/v1/test_modules.py | pytest |
| ctfd | tests/api/v1/test_notifications.py | pytest |
| ctfd | tests/api/v1/test_pages.py | pytest |
| ctfd | tests/api/v1/test_scoreboard.py | pytest |
| ctfd | tests/api/v1/test_solutions.py | pytest |
| ctfd | tests/api/v1/test_submissions.py | pytest |
| ctfd | tests/api/v1/test_tags.py | pytest |
| ctfd | tests/api/v1/test_teams.py | pytest |
| ctfd | tests/api/v1/test_tokens.py | pytest |
| ctfd | tests/api/v1/test_topics.py | pytest |
| ctfd | tests/api/v1/test_unlocks.py | pytest |
| ctfd | tests/api/v1/test_users.py | pytest |
| ctfd | tests/api/v1/user/test_admin_access.py | pytest |
| ctfd | tests/api/v1/user/test_challenges.py | pytest |
| ctfd | tests/api/v1/user/test_hints.py | pytest |
| ctfd | tests/api/v1/users/test_scoring.py | pytest |
| ctfd | tests/api/v1/users/test_users.py | pytest |
| ctfd | tests/brackets/test_brackets.py | pytest |
| ctfd | tests/cache/test_cache.py | pytest |
| ctfd | tests/cache/test_challenges.py | pytest |
| ctfd | tests/challenges/test_base_challenge.py | pytest |
| ctfd | tests/challenges/test_challenge_logic.py | pytest |
| ctfd | tests/challenges/test_challenge_types.py | pytest |
| ctfd | tests/challenges/test_dynamic.py | pytest |
| ctfd | tests/challenges/test_ratings.py | pytest |
| ctfd | tests/challenges/test_standard_dynamic.py | pytest |
| ctfd | tests/constants/test_constants.py | pytest |
| ctfd | tests/models/test_model_utils.py | pytest |
| ctfd | tests/oauth/test_redirect.py | pytest |
| ctfd | tests/oauth/test_teams.py | pytest |
| ctfd | tests/oauth/test_users.py | pytest |
| ctfd | tests/teams/test_auth.py | pytest |
| ctfd | tests/teams/test_challenges.py | pytest |
| ctfd | tests/teams/test_fields.py | pytest |
| ctfd | tests/teams/test_hidden_team_scores.py | pytest |
| ctfd | tests/teams/test_hints.py | pytest |
| ctfd | tests/teams/test_invites.py | pytest |
| ctfd | tests/teams/test_scoreboard.py | pytest |
| ctfd | tests/teams/test_teams.py | pytest |
| ctfd | tests/test_config.py | pytest |
| ctfd | tests/test_git.py | pytest |
| ctfd | tests/test_legal.py | pytest |
| ctfd | tests/test_plugin_utils.py | pytest |
| ctfd | tests/test_setup.py | pytest |
| ctfd | tests/test_share.py | pytest |
| ctfd | tests/test_themes.py | pytest |
| ctfd | tests/test_views.py | pytest |
| ctfd | tests/users/test_auth.py | pytest |
| ctfd | tests/users/test_challenges.py | pytest |
| ctfd | tests/users/test_fields.py | pytest |
| ctfd | tests/users/test_hints.py | pytest |
| ctfd | tests/users/test_profile.py | pytest |
| ctfd | tests/users/test_scoreboard.py | pytest |
| ctfd | tests/users/test_settings.py | pytest |
| ctfd | tests/users/test_setup.py | pytest |
| ctfd | tests/users/test_submissions.py | pytest |
| ctfd | tests/users/test_tracking.py | pytest |
| ctfd | tests/users/test_users.py | pytest |
| ctfd | tests/utils/test_ctftime.py | pytest |
| ctfd | tests/utils/test_email.py | pytest |
| ctfd | tests/utils/test_encoding.py | pytest |
| ctfd | tests/utils/test_events.py | pytest |
| ctfd | tests/utils/test_exports.py | pytest |
| ctfd | tests/utils/test_formatters.py | pytest |
| ctfd | tests/utils/test_humanize.py | pytest |
| ctfd | tests/utils/test_markdown.py | pytest |
| ctfd | tests/utils/test_module_access.py | pytest |
| ctfd | tests/utils/test_passwords.py | pytest |
| ctfd | tests/utils/test_plugins.py | pytest |
| ctfd | tests/utils/test_ratelimit.py | pytest |
| ctfd | tests/utils/test_sanitize.py | pytest |
| ctfd | tests/utils/test_scheduled_challenges.py | pytest |
| ctfd | tests/utils/test_sessions.py | pytest |
| ctfd | tests/utils/test_updates.py | pytest |
| ctfd | tests/utils/test_uploaders.py | pytest |
| ctfd | tests/utils/test_validators.py | pytest |

## 10. Routes and their callers

| module | method | path | from | caller | handler | via | url_at | sent_at | note | callers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ctfd | GET | /events | core-beta | CTFd/themes/core/assets/js/index.js:21 | CTFd/events/__init__.py::subscribe | CTFd.init of @ctfdio/ctfd-js (EventSource) | CTFd/themes/core/static/assets/index.0eace8c9.js:21 |  |  |  |
| ctfd | HEAD | /api/v1/notifications | core-beta | CTFd/themes/core/assets/js/index.js:21 | CTFd/api/v1/notifications.py::NotificantionList.head | CTFd.init of @ctfdio/ctfd-js | CTFd/themes/core/static/assets/index.0eace8c9.js:21 |  |  |  |
| ctfd | GET | /api/v1/hints/<hint_id> | core-beta | CTFd/themes/core/assets/js/challenges.js:33 | CTFd/api/v1/hints.py::Hint.get | @ctfdio/ctfd-js loadHint | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | POST | /api/v1/unlocks | core-beta | CTFd/themes/core/assets/js/challenges.js:47 | CTFd/api/v1/unlocks.py::UnlockList.post | @ctfdio/ctfd-js loadUnlock | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/hints/<hint_id> | core-beta | CTFd/themes/core/assets/js/challenges.js:50 | CTFd/api/v1/hints.py::Hint.get | @ctfdio/ctfd-js loadHint | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/solves | core-beta | CTFd/themes/core/assets/js/challenges.js:123 | CTFd/api/v1/challenges.py::ChallengeSolves.get | @ctfdio/ctfd-js loadSolves | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/users/me/submissions | core-beta | CTFd/themes/core/assets/js/challenges.js:132 | CTFd/api/v1/users.py::UserPrivateSubmissions.get | @ctfdio/ctfd-js userSubmissions | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/solutions/<solution_id> | core-beta | CTFd/themes/core/assets/js/challenges.js:162 | CTFd/api/v1/solutions.py::Solution.get | @ctfdio/ctfd-js displaySolution | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | POST | /api/v1/unlocks | core-beta | CTFd/themes/core/assets/js/challenges.js:162 | CTFd/api/v1/unlocks.py::UnlockList.post | @ctfdio/ctfd-js displaySolution, when the solution is locked | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | POST | /api/v1/shares | core-beta | CTFd/themes/core/assets/js/challenges.js:193 | CTFd/api/v1/shares.py::Share.post |  |  |  |  |  |
| ctfd | POST | /api/v1/challenges/attempt | core-beta | CTFd/themes/core/assets/js/challenges.js:214 | CTFd/api/v1/challenges.py::ChallengeAttempt.post | @ctfdio/ctfd-js submitChallenge | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/solution | core-beta | CTFd/themes/core/assets/js/challenges.js:247 | CTFd/api/v1/challenges.py::ChallengeSolution.get | @ctfdio/ctfd-js getSolution | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | PUT | /api/v1/challenges/<challenge_id>/ratings | core-beta | CTFd/themes/core/assets/js/challenges.js:266 | CTFd/api/v1/challenges.py::ChallengeRatings.put | @ctfdio/ctfd-js submitRating | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/challenges | core-beta | CTFd/themes/core/assets/js/challenges.js:286 | CTFd/api/v1/challenges.py::ChallengeList.get | @ctfdio/ctfd-js getChallenges | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/challenges | core-beta | CTFd/themes/core/assets/js/challenges.js:349 | CTFd/api/v1/challenges.py::ChallengeList.get | @ctfdio/ctfd-js getChallenges | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id> | core-beta | CTFd/themes/core/assets/js/challenges.js:353 | CTFd/api/v1/challenges.py::Challenge.get | @ctfdio/ctfd-js displayChallenge | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | PATCH | /api/v1/users/me | core-beta | CTFd/themes/core/assets/js/components/language.js:12 | CTFd/api/v1/users.py::UserPrivate.patch |  |  |  |  |  |
| ctfd | GET | /api/v1/notifications | core-beta | CTFd/themes/core/assets/js/notifications.js:9 | CTFd/api/v1/notifications.py::NotificantionList.get |  |  |  |  |  |
| ctfd | GET | /api/v1/scoreboard/top/<int:count> | core-beta | CTFd/themes/core/assets/js/scoreboard.js:18 | CTFd/api/v1/scoreboard.py::ScoreboardDetail.get | @ctfdio/ctfd-js getScoreboardDetail | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/brackets | core-beta | CTFd/themes/core/assets/js/scoreboard.js:42 | CTFd/api/v1/brackets.py::BracketList.get | @ctfdio/ctfd-js getBrackets | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/scoreboard | core-beta | CTFd/themes/core/assets/js/scoreboard.js:43 | CTFd/api/v1/scoreboard.py::ScoreboardList.get | @ctfdio/ctfd-js getScoreboard | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | PATCH | /api/v1/users/me | core-beta | CTFd/themes/core/assets/js/settings.js:41 | CTFd/api/v1/users.py::UserPrivate.patch | @ctfdio/ctfd-js updateSettings | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | POST | /api/v1/tokens | core-beta | CTFd/themes/core/assets/js/settings.js:71 | CTFd/api/v1/tokens.py::TokenList.post | @ctfdio/ctfd-js generateToken | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | DELETE | /api/v1/tokens/<token_id> | core-beta | CTFd/themes/core/assets/js/settings.js:91 | CTFd/api/v1/tokens.py::TokenDetail.delete | @ctfdio/ctfd-js deleteToken | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | POST | /setup/git/<provider_id>/device | core-beta | CTFd/themes/core/assets/js/setup.js:88 | CTFd/git.py::device |  |  | CTFd/themes/core/assets/js/setup.js:53 |  |  |
| ctfd | POST | /setup/git/<provider_id>/device/token | core-beta | CTFd/themes/core/assets/js/setup.js:103 | CTFd/git.py::device_token |  |  | CTFd/themes/core/assets/js/setup.js:53 |  |  |
| ctfd | POST | /setup/git/<provider_id>/token | core-beta | CTFd/themes/core/assets/js/setup.js:122 | CTFd/git.py::token |  |  | CTFd/themes/core/assets/js/setup.js:53 |  |  |
| ctfd | GET | /setup/git/<provider_id>/repositories | core-beta | CTFd/themes/core/assets/js/setup.js:141 | CTFd/git.py::repositories |  |  | CTFd/themes/core/assets/js/setup.js:53 |  |  |
| ctfd | POST | /setup/git/<provider_id>/repositories | core-beta | CTFd/themes/core/assets/js/setup.js:154 | CTFd/git.py::repositories |  |  | CTFd/themes/core/assets/js/setup.js:53 |  |  |
| ctfd | DELETE | /setup/git | core-beta | CTFd/themes/core/assets/js/setup.js:189 | CTFd/git.py::repository |  |  | CTFd/themes/core/assets/js/setup.js:53 |  |  |
| ctfd | PATCH | /api/v1/teams/me | core-beta | CTFd/themes/core/assets/js/teams/private.js:41 | CTFd/api/v1/teams.py::TeamPrivate.patch | @ctfdio/ctfd-js updateTeamSettings | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | PATCH | /api/v1/teams/me | core-beta | CTFd/themes/core/assets/js/teams/private.js:67 | CTFd/api/v1/teams.py::TeamPrivate.patch | @ctfdio/ctfd-js updateTeamSettings | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | DELETE | /api/v1/teams/me | core-beta | CTFd/themes/core/assets/js/teams/private.js:92 | CTFd/api/v1/teams.py::TeamPrivate.delete | @ctfdio/ctfd-js disbandTeam | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | POST | /api/v1/teams/me/members | core-beta | CTFd/themes/core/assets/js/teams/private.js:116 | CTFd/api/v1/teams.py::TeamPrivateMembers.post | @ctfdio/ctfd-js getInviteToken | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/teams/me/solves | core-beta | CTFd/themes/core/assets/js/teams/private.js:186 | CTFd/api/v1/teams.py::TeamPrivateSolves.get | @ctfdio/ctfd-js teamSolves | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/teams/me/fails | core-beta | CTFd/themes/core/assets/js/teams/private.js:187 | CTFd/api/v1/teams.py::TeamPrivateFails.get | @ctfdio/ctfd-js teamFails | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/teams/me/awards | core-beta | CTFd/themes/core/assets/js/teams/private.js:188 | CTFd/api/v1/teams.py::TeamPrivateAwards.get | @ctfdio/ctfd-js teamAwards | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/solves | core-beta | CTFd/themes/core/assets/js/teams/public.js:56 | CTFd/api/v1/teams.py::TeamPublicSolves.get | @ctfdio/ctfd-js teamSolves | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/fails | core-beta | CTFd/themes/core/assets/js/teams/public.js:57 | CTFd/api/v1/teams.py::TeamPublicFails.get | @ctfdio/ctfd-js teamFails | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/awards | core-beta | CTFd/themes/core/assets/js/teams/public.js:58 | CTFd/api/v1/teams.py::TeamPublicAwards.get | @ctfdio/ctfd-js teamAwards | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/users/me/solves | core-beta | CTFd/themes/core/assets/js/users/private.js:59 | CTFd/api/v1/users.py::UserPrivateSolves.get | @ctfdio/ctfd-js userSolves | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/users/me/fails | core-beta | CTFd/themes/core/assets/js/users/private.js:60 | CTFd/api/v1/users.py::UserPrivateFails.get | @ctfdio/ctfd-js userFails | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/users/me/awards | core-beta | CTFd/themes/core/assets/js/users/private.js:61 | CTFd/api/v1/users.py::UserPrivateAwards.get | @ctfdio/ctfd-js userAwards | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/solves | core-beta | CTFd/themes/core/assets/js/users/public.js:59 | CTFd/api/v1/users.py::UserPublicSolves.get | @ctfdio/ctfd-js userSolves | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/fails | core-beta | CTFd/themes/core/assets/js/users/public.js:60 | CTFd/api/v1/users.py::UserPublicFails.get | @ctfdio/ctfd-js userFails | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/awards | core-beta | CTFd/themes/core/assets/js/users/public.js:61 | CTFd/api/v1/users.py::UserPublicAwards.get | @ctfdio/ctfd-js userAwards | CTFd/themes/core/static/assets/index.0eace8c9.js:3 |  |  |  |
| ctfd | POST | /register | core-beta | CTFd/themes/core/templates/register.html:29 | CTFd/auth.py::register |  |  |  |  |  |
| ctfd | GET | /oauth | core-beta | CTFd/themes/core/templates/register.html:18 | CTFd/auth.py::oauth_login |  |  |  |  |  |
| ctfd | POST | /login | core-beta | CTFd/themes/core/templates/login.html:26 | CTFd/auth.py::login |  |  |  |  |  |
| ctfd | GET | /oauth | core-beta | CTFd/themes/core/templates/login.html:18 | CTFd/auth.py::oauth_login |  |  |  |  |  |
| ctfd | GET | /reset_password | core-beta | CTFd/themes/core/templates/login.html:45 | CTFd/auth.py::reset_password |  |  |  |  |  |
| ctfd | POST | /confirm | core-beta | CTFd/themes/core/templates/confirm.html:44 | CTFd/auth.py::confirm |  |  |  |  |  |
| ctfd | GET | /settings | core-beta | CTFd/themes/core/templates/confirm.html:50 | CTFd/views.py::settings |  |  |  |  |  |
| ctfd | POST | /reset_password | core-beta | CTFd/themes/core/templates/reset_password.html:42 | CTFd/auth.py::reset_password |  |  |  |  |  |
| ctfd | POST | /setup | core-beta | CTFd/themes/core/templates/setup.html:32 | CTFd/views.py::setup |  |  |  |  |  |
| ctfd | GET | /files/<path:path> | core-beta | CTFd/themes/core/templates/challenge.html:145 | CTFd/views.py::files |  | CTFd/api/v1/challenges.py:465 |  |  |  |
| ctfd | POST | /teams/new | core-beta | CTFd/themes/core/templates/teams/new_team.html:16 | CTFd/teams.py::new |  |  |  |  |  |
| ctfd | POST | /teams/join | core-beta | CTFd/themes/core/templates/teams/join_team.html:15 | CTFd/teams.py::join |  |  |  |  |  |
| ctfd | POST | /teams/invite | core-beta | CTFd/themes/core/templates/teams/invite.html:27 | CTFd/teams.py::invite |  |  |  |  |  |
| ctfd | GET | /teams/invite | core-beta | CTFd/themes/core/assets/js/teams/private.js:120 | CTFd/teams.py::invite |  |  |  | the address is shown to the captain, who sends it |  |
| ctfd | GET | /oauth | core-beta | CTFd/themes/core/templates/teams/team_enrollment.html:22 | CTFd/auth.py::oauth_login |  |  |  |  |  |
| ctfd | GET | /teams/join | core-beta | CTFd/themes/core/templates/teams/team_enrollment.html:27 | CTFd/teams.py::join |  |  |  |  |  |
| ctfd | GET | /teams/new | core-beta | CTFd/themes/core/templates/teams/team_enrollment.html:30 | CTFd/teams.py::new |  |  |  |  |  |
| ctfd | GET | /teams/<int:team_id> | core-beta | CTFd/themes/core/templates/teams/teams.html:61 | CTFd/teams.py::public |  |  |  |  |  |
| ctfd | GET | /users/<int:user_id> | core-beta | CTFd/themes/core/templates/users/users.html:57 | CTFd/users.py::public |  |  |  |  |  |
| ctfd | GET | / | core-beta | CTFd/themes/core/templates/components/navbar.html:3 | CTFd/views.py::static_html |  |  |  |  |  |
| ctfd | GET | /<path:route> | core-beta | CTFd/themes/core/templates/components/navbar.html:27 | CTFd/views.py::static_html |  |  |  |  |  |
| ctfd | GET | /users | core-beta | CTFd/themes/core/templates/components/navbar.html:35 | CTFd/users.py::listing |  |  |  |  |  |
| ctfd | GET | /teams | core-beta | CTFd/themes/core/templates/components/navbar.html:42 | CTFd/teams.py::listing |  |  |  |  |  |
| ctfd | GET | /scoreboard | core-beta | CTFd/themes/core/templates/components/navbar.html:51 | CTFd/scoreboard.py::listing |  |  |  |  |  |
| ctfd | GET | /challenges | core-beta | CTFd/themes/core/templates/components/navbar.html:58 | CTFd/challenges.py::listing |  |  |  |  |  |
| ctfd | GET | /admin | core-beta | CTFd/themes/core/templates/components/navbar.html:71 | CTFd/admin/__init__.py::view |  |  |  |  |  |
| ctfd | GET | /notifications | core-beta | CTFd/themes/core/templates/components/navbar.html:84 | CTFd/views.py::notifications |  |  |  |  |  |
| ctfd | GET | /team | core-beta | CTFd/themes/core/templates/components/navbar.html:98 | CTFd/teams.py::private |  |  |  |  |  |
| ctfd | GET | /user | core-beta | CTFd/themes/core/templates/components/navbar.html:111 | CTFd/users.py::private |  |  |  |  |  |
| ctfd | GET | /settings | core-beta | CTFd/themes/core/templates/components/navbar.html:123 | CTFd/views.py::settings |  |  |  |  |  |
| ctfd | GET | /logout | core-beta | CTFd/themes/core/templates/components/navbar.html:135 | CTFd/auth.py::logout |  |  |  |  |  |
| ctfd | GET | /register | core-beta | CTFd/themes/core/templates/components/navbar.html:150 | CTFd/auth.py::register |  |  |  |  |  |
| ctfd | GET | /login | core-beta | CTFd/themes/core/templates/components/navbar.html:163 | CTFd/auth.py::login |  |  |  |  |  |
| ctfd | POST | /api/v1/challenges/attempt | ctfd | CTFd/plugins/challenges/assets/view.js:26 | CTFd/api/v1/challenges.py::ChallengeAttempt.post | CTFd.api.post_challenge_attempt of the page's theme |  |  |  |  |
| ctfd | POST | /api/v1/challenges/attempt | ctfd | CTFd/plugins/dynamic_challenges/assets/view.js:26 | CTFd/api/v1/challenges.py::ChallengeAttempt.post | CTFd.api.post_challenge_attempt of the page's theme |  |  |  |  |
| ctfd | GET | /admin/statistics | admin | CTFd/themes/admin/templates/base.html:50 | CTFd/admin/statistics.py::statistics |  |  |  |  |  |
| ctfd | GET | /admin/notifications | admin | CTFd/themes/admin/templates/base.html:51 | CTFd/admin/notifications.py::notifications |  |  |  |  |  |
| ctfd | GET | /admin/pages | admin | CTFd/themes/admin/templates/base.html:56 | CTFd/admin/pages.py::pages_listing |  |  |  |  |  |
| ctfd | GET | /admin/pages/new | admin | CTFd/themes/admin/templates/base.html:57 | CTFd/admin/pages.py::pages_new |  |  |  |  |  |
| ctfd | GET | /admin/users | admin | CTFd/themes/admin/templates/base.html:60 | CTFd/admin/users.py::users_listing |  |  |  |  |  |
| ctfd | GET | /admin/teams | admin | CTFd/themes/admin/templates/base.html:62 | CTFd/admin/teams.py::teams_listing |  |  |  |  |  |
| ctfd | GET | /admin/scoreboard | admin | CTFd/themes/admin/templates/base.html:64 | CTFd/admin/scoreboard.py::scoreboard_listing |  |  |  |  |  |
| ctfd | GET | /admin/challenges | admin | CTFd/themes/admin/templates/base.html:65 | CTFd/admin/challenges.py::challenges_listing |  |  |  |  |  |
| ctfd | GET | /admin/modules | admin | CTFd/themes/admin/templates/base.html:66 | CTFd/admin/modules.py::modules_listing |  |  |  |  |  |
| ctfd | GET | /admin/audiences | admin | CTFd/themes/admin/templates/base.html:67 | CTFd/admin/audiences.py::audiences_listing |  |  |  |  |  |
| ctfd | GET | /admin/submissions | admin | CTFd/themes/admin/templates/base.html:72 | CTFd/admin/submissions.py::submissions_listing |  |  |  |  |  |
| ctfd | GET | /admin/submissions/<submission_type> | admin | CTFd/themes/admin/templates/base.html:73 | CTFd/admin/submissions.py::submissions_listing |  |  |  |  |  |
| ctfd | GET | /admin/submissions/<submission_type> | admin | CTFd/themes/admin/templates/base.html:74 | CTFd/admin/submissions.py::submissions_listing |  |  |  |  |  |
| ctfd | GET | /admin/config | admin | CTFd/themes/admin/templates/base.html:77 | CTFd/admin/__init__.py::config |  |  |  |  |  |
| ctfd | GET | /admin/export | admin | CTFd/themes/admin/templates/configs/backup.html:24 | CTFd/admin/__init__.py::export_ctf |  |  |  |  |  |
| ctfd | GET | /admin/export/csv | admin | CTFd/themes/admin/templates/configs/backup.html:54 | CTFd/admin/__init__.py::export_csv |  |  |  |  |  |
| ctfd | POST | /admin/reset | admin | CTFd/themes/admin/templates/reset.html:16 | CTFd/admin/__init__.py::reset |  |  |  |  |  |
| ctfd | GET | /setup/git/<provider_id>/repositories | admin | CTFd/themes/admin/templates/configs/repository.html:133 | CTFd/git.py::repositories |  |  | CTFd/themes/admin/templates/configs/repository.html:108 |  |  |
| ctfd | POST | /setup/git/<provider_id>/device/token | admin | CTFd/themes/admin/templates/configs/repository.html:152 | CTFd/git.py::device_token |  |  | CTFd/themes/admin/templates/configs/repository.html:108 |  |  |
| ctfd | GET | /setup/git | admin | CTFd/themes/admin/templates/configs/repository.html:170 | CTFd/git.py::repository |  |  | CTFd/themes/admin/templates/configs/repository.html:108 |  |  |
| ctfd | DELETE | /setup/git | admin | CTFd/themes/admin/templates/configs/repository.html:181 | CTFd/git.py::repository |  |  | CTFd/themes/admin/templates/configs/repository.html:108 |  |  |
| ctfd | POST | /setup/git/<provider_id>/device | admin | CTFd/themes/admin/templates/configs/repository.html:206 | CTFd/git.py::device |  |  | CTFd/themes/admin/templates/configs/repository.html:108 |  |  |
| ctfd | POST | /setup/git/<provider_id>/token | admin | CTFd/themes/admin/templates/configs/repository.html:217 | CTFd/git.py::token |  |  | CTFd/themes/admin/templates/configs/repository.html:108 |  |  |
| ctfd | POST | /setup/git/<provider_id>/repositories | admin | CTFd/themes/admin/templates/configs/repository.html:233 | CTFd/git.py::repositories |  |  | CTFd/themes/admin/templates/configs/repository.html:108 |  |  |
| ctfd | POST | /setup/git/<provider_id>/repositories | admin | CTFd/themes/admin/templates/configs/repository.html:245 | CTFd/git.py::repositories |  |  | CTFd/themes/admin/templates/configs/repository.html:108 |  |  |
| ctfd | GET | /events | admin | CTFd/themes/admin/assets/js/compat/events.js:11 | CTFd/events/__init__.py::subscribe |  |  |  |  |  |
| ctfd | POST | /api/v1/files | admin | CTFd/themes/admin/assets/js/compat/helpers.js:31 | CTFd/api/v1/files.py::FilesList.post |  |  |  |  | ChallengeFilesList.vue:99, MediaLibrary.vue:254, pages/challenge.js:134, pages/configs.js:100 and 170 |
| ctfd | GET | /api/v1/comments | admin | CTFd/themes/admin/assets/js/compat/helpers.js:71 | CTFd/api/v1/comments.py::CommentList.get |  |  |  |  | CommentBox.vue:165 |
| ctfd | POST | /api/v1/comments | admin | CTFd/themes/admin/assets/js/compat/helpers.js:89 | CTFd/api/v1/comments.py::CommentList.post |  |  |  |  | CommentBox.vue:178 |
| ctfd | DELETE | /api/v1/comments/<comment_id> | admin | CTFd/themes/admin/assets/js/compat/helpers.js:109 | CTFd/api/v1/comments.py::Comment.delete |  |  |  |  | CommentBox.vue:191 |
| ctfd | PATCH | /api/v1/brackets/<int:bracket_id> | admin | CTFd/themes/admin/assets/js/components/configs/brackets/Bracket.vue:101 | CTFd/api/v1/brackets.py::Bracket.patch |  | CTFd/themes/admin/assets/js/components/configs/brackets/Bracket.vue:93 |  |  |  |
| ctfd | POST | /api/v1/brackets | admin | CTFd/themes/admin/assets/js/components/configs/brackets/Bracket.vue:101 | CTFd/api/v1/brackets.py::BracketList.post |  | CTFd/themes/admin/assets/js/components/configs/brackets/Bracket.vue:97 |  |  |  |
| ctfd | DELETE | /api/v1/brackets/<int:bracket_id> | admin | CTFd/themes/admin/assets/js/components/configs/brackets/Bracket.vue:127 | CTFd/api/v1/brackets.py::Bracket.delete |  |  |  |  |  |
| ctfd | GET | /api/v1/brackets | admin | CTFd/themes/admin/assets/js/components/configs/brackets/BracketList.vue:41 | CTFd/api/v1/brackets.py::BracketList.get |  |  |  |  |  |
| ctfd | PATCH | /api/v1/configs/fields/<field_id> | admin | CTFd/themes/admin/assets/js/components/configs/fields/Field.vue:125 | CTFd/api/v1/config.py::Field.patch |  |  |  |  |  |
| ctfd | POST | /api/v1/configs/fields | admin | CTFd/themes/admin/assets/js/components/configs/fields/Field.vue:148 | CTFd/api/v1/config.py::FieldList.post |  |  |  |  |  |
| ctfd | DELETE | /api/v1/configs/fields/<field_id> | admin | CTFd/themes/admin/assets/js/components/configs/fields/Field.vue:175 | CTFd/api/v1/config.py::Field.delete |  |  |  |  |  |
| ctfd | GET | /api/v1/configs/fields | admin | CTFd/themes/admin/assets/js/components/configs/fields/FieldList.vue:46 | CTFd/api/v1/config.py::FieldList.get |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/files | admin | CTFd/themes/admin/assets/js/components/files/ChallengeFilesList.vue:81 | CTFd/api/v1/challenges.py::ChallengeFiles.get |  |  |  |  |  |
| ctfd | DELETE | /api/v1/files/<file_id> | admin | CTFd/themes/admin/assets/js/components/files/ChallengeFilesList.vue:110 | CTFd/api/v1/files.py::FilesDetail.delete |  |  |  |  |  |
| ctfd | GET | /api/v1/files | admin | CTFd/themes/admin/assets/js/components/files/MediaLibrary.vue:217 | CTFd/api/v1/files.py::FilesList.get |  |  |  |  |  |
| ctfd | DELETE | /api/v1/files/<file_id> | admin | CTFd/themes/admin/assets/js/components/files/MediaLibrary.vue:269 | CTFd/api/v1/files.py::FilesDetail.delete |  |  |  |  |  |
| ctfd | GET | /api/v1/flags/types | admin | CTFd/themes/admin/assets/js/components/flags/FlagCreationForm.vue:105 | CTFd/api/v1/flags.py::FlagTypes.get |  |  |  |  |  |
| ctfd | POST | /api/v1/flags | admin | CTFd/themes/admin/assets/js/components/flags/FlagCreationForm.vue:120 | CTFd/api/v1/flags.py::FlagList.post |  |  |  |  |  |
| ctfd | GET | /api/v1/flags/<flag_id> | admin | CTFd/themes/admin/assets/js/components/flags/FlagEditForm.vue:63 | CTFd/api/v1/flags.py::Flag.get |  |  |  |  |  |
| ctfd | PATCH | /api/v1/flags/<flag_id> | admin | CTFd/themes/admin/assets/js/components/flags/FlagEditForm.vue:94 | CTFd/api/v1/flags.py::Flag.patch |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/flags | admin | CTFd/themes/admin/assets/js/components/flags/FlagList.vue:86 | CTFd/api/v1/challenges.py::ChallengeFlags.get |  |  |  |  |  |
| ctfd | DELETE | /api/v1/flags/<flag_id> | admin | CTFd/themes/admin/assets/js/components/flags/FlagList.vue:130 | CTFd/api/v1/flags.py::Flag.delete |  |  |  |  |  |
| ctfd | POST | /api/v1/hints | admin | CTFd/themes/admin/assets/js/components/hints/HintCreationForm.vue:152 | CTFd/api/v1/hints.py::HintList.post |  |  |  |  |  |
| ctfd | GET | /api/v1/hints/<hint_id> | admin | CTFd/themes/admin/assets/js/components/hints/HintEditForm.vue:152 | CTFd/api/v1/hints.py::Hint.get |  |  |  |  |  |
| ctfd | PATCH | /api/v1/hints/<hint_id> | admin | CTFd/themes/admin/assets/js/components/hints/HintEditForm.vue:206 | CTFd/api/v1/hints.py::Hint.patch |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/hints | admin | CTFd/themes/admin/assets/js/components/hints/HintsList.vue:85 | CTFd/api/v1/challenges.py::ChallengeHints.get |  |  |  |  |  |
| ctfd | DELETE | /api/v1/hints/<hint_id> | admin | CTFd/themes/admin/assets/js/components/hints/HintsList.vue:138 | CTFd/api/v1/hints.py::Hint.delete |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/components/next/NextChallenge.vue:66 | CTFd/api/v1/challenges.py::Challenge.get |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges | admin | CTFd/themes/admin/assets/js/components/next/NextChallenge.vue:85 | CTFd/api/v1/challenges.py::ChallengeList.get |  |  |  |  |  |
| ctfd | PATCH | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/components/next/NextChallenge.vue:103 | CTFd/api/v1/challenges.py::Challenge.patch |  |  |  |  |  |
| ctfd | DELETE | /api/v1/notifications/<notification_id> | admin | CTFd/themes/admin/assets/js/components/notifications/Notification.vue:45 | CTFd/api/v1/notifications.py::Notification.delete | CTFd/themes/admin/assets/js/compat/api.js:1710 |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/ratings | admin | CTFd/themes/admin/assets/js/components/ratings/RatingsViewer.vue:169 | CTFd/api/v1/challenges.py::ChallengeRatings.get |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges | admin | CTFd/themes/admin/assets/js/components/requirements/Requirements.vue:114 | CTFd/api/v1/challenges.py::ChallengeList.get |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/requirements | admin | CTFd/themes/admin/assets/js/components/requirements/Requirements.vue:138 | CTFd/api/v1/challenges.py::ChallengeRequirements.get |  |  |  |  |  |
| ctfd | PATCH | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/components/requirements/Requirements.vue:173 | CTFd/api/v1/challenges.py::Challenge.patch |  |  |  |  |  |
| ctfd | GET | /api/v1/solutions/<solution_id> | admin | CTFd/themes/admin/assets/js/components/solution/SolutionEditor.vue:75 | CTFd/api/v1/solutions.py::Solution.get |  |  |  |  |  |
| ctfd | PATCH | /api/v1/solutions/<solution_id> | admin | CTFd/themes/admin/assets/js/components/solution/SolutionEditor.vue:160 | CTFd/api/v1/solutions.py::Solution.patch |  | CTFd/themes/admin/assets/js/components/solution/SolutionEditor.vue:151 |  |  |  |
| ctfd | POST | /api/v1/solutions | admin | CTFd/themes/admin/assets/js/components/solution/SolutionEditor.vue:160 | CTFd/api/v1/solutions.py::SolutionList.post |  | CTFd/themes/admin/assets/js/components/solution/SolutionEditor.vue:156 |  |  |  |
| ctfd | GET | /api/v1/statistics/progression/matrix | admin | CTFd/themes/admin/assets/js/components/statistics/ScoreboardMatrix.vue:476 | CTFd/api/v1/statistics/progression.py::ProgressionMatrix.get |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/tags | admin | CTFd/themes/admin/assets/js/components/tags/TagsList.vue:47 | CTFd/api/v1/challenges.py::ChallengeTags.get |  |  |  |  |  |
| ctfd | POST | /api/v1/tags | admin | CTFd/themes/admin/assets/js/components/tags/TagsList.vue:70 | CTFd/api/v1/tags.py::TagList.post | CTFd/themes/admin/assets/js/compat/api.js:2517 |  |  |  |  |
| ctfd | DELETE | /api/v1/tags/<tag_id> | admin | CTFd/themes/admin/assets/js/components/tags/TagsList.vue:79 | CTFd/api/v1/tags.py::Tag.delete | CTFd/themes/admin/assets/js/compat/api.js:2634 |  |  |  |  |
| ctfd | GET | /api/v1/users | admin | CTFd/themes/admin/assets/js/components/teams/UserAddForm.vue:99 | CTFd/api/v1/users.py::UserList.get |  |  |  |  |  |
| ctfd | POST | /api/v1/teams/<team_id>/members | admin | CTFd/themes/admin/assets/js/components/teams/UserAddForm.vue:158 | CTFd/api/v1/teams.py::TeamMembers.post |  |  |  |  |  |
| ctfd | DELETE | /api/v1/teams/<team_id>/members | admin | CTFd/themes/admin/assets/js/components/teams/UserAddForm.vue:177 | CTFd/api/v1/teams.py::TeamMembers.delete |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/topics | admin | CTFd/themes/admin/assets/js/components/topics/TopicsList.vue:65 | CTFd/api/v1/challenges.py::ChallengeTopics.get |  |  |  |  |  |
| ctfd | GET | /api/v1/topics | admin | CTFd/themes/admin/assets/js/components/topics/TopicsList.vue:89 | CTFd/api/v1/topics.py::TopicList.get |  |  |  |  |  |
| ctfd | POST | /api/v1/topics | admin | CTFd/themes/admin/assets/js/components/topics/TopicsList.vue:121 | CTFd/api/v1/topics.py::TopicList.post |  |  |  |  |  |
| ctfd | DELETE | /api/v1/topics | admin | CTFd/themes/admin/assets/js/components/topics/TopicsList.vue:136 | CTFd/api/v1/topics.py::TopicList.delete |  |  |  |  |  |
| ctfd | POST | /api/v1/audiences | admin | CTFd/themes/admin/assets/js/pages/audience.js:29 | CTFd/api/v1/audiences.py::AudienceList.post |  |  |  |  |  |
| ctfd | PATCH | /api/v1/audiences/<int:audience_id> | admin | CTFd/themes/admin/assets/js/pages/audience.js:54 | CTFd/api/v1/audiences.py::Audience.patch |  |  |  |  |  |
| ctfd | DELETE | /api/v1/audiences/<int:audience_id> | admin | CTFd/themes/admin/assets/js/pages/audience.js:76 | CTFd/api/v1/audiences.py::Audience.delete |  |  |  |  |  |
| ctfd | POST | /api/v1/audiences/<int:audience_id>/members | admin | CTFd/themes/admin/assets/js/pages/audience.js:98 | CTFd/api/v1/audiences.py::AudienceMemberList.post |  |  |  |  |  |
| ctfd | DELETE | /api/v1/audiences/<int:audience_id>/members/<int:member_id> | admin | CTFd/themes/admin/assets/js/pages/audience.js:120 | CTFd/api/v1/audiences.py::AudienceMember.delete |  |  |  |  |  |
| ctfd | POST | /api/v1/modules/<int:module_id>/audiences | admin | CTFd/themes/admin/assets/js/pages/audience.js:139 | CTFd/api/v1/modules.py::ModuleAudienceAccessList.post |  |  |  |  |  |
| ctfd | DELETE | /api/v1/modules/<int:module_id>/audiences/<int:audience_id> | admin | CTFd/themes/admin/assets/js/pages/audience.js:161 | CTFd/api/v1/modules.py::ModuleAudienceAccessItem.delete |  |  |  |  |  |
| ctfd | GET | /api/v1/teams | admin | CTFd/themes/admin/assets/js/pages/audience.js:224 | CTFd/api/v1/teams.py::TeamList.get |  | CTFd/themes/admin/assets/js/pages/audience.js:185 |  |  |  |
| ctfd | GET | /api/v1/users | admin | CTFd/themes/admin/assets/js/pages/audience.js:224 | CTFd/api/v1/users.py::UserList.get |  | CTFd/themes/admin/assets/js/pages/audience.js:185 |  |  |  |
| ctfd | POST | /api/v1/challenges | admin | CTFd/themes/admin/assets/js/pages/challenge.js:34 | CTFd/api/v1/challenges.py::ChallengeList.post |  |  |  |  |  |
| ctfd | PATCH | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/pages/challenge.js:82 | CTFd/api/v1/challenges.py::Challenge.patch |  |  |  |  |  |
| ctfd | POST | /api/v1/flags | admin | CTFd/themes/admin/assets/js/pages/challenge.js:113 | CTFd/api/v1/flags.py::FlagList.post |  |  |  |  |  |
| ctfd | DELETE | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/pages/challenge.js:226 | CTFd/api/v1/challenges.py::Challenge.delete |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/<challenge_id>/flags | admin | CTFd/themes/admin/assets/js/pages/challenge.js:260 | CTFd/api/v1/challenges.py::ChallengeFlags.get |  |  |  |  |  |
| ctfd | PATCH | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/pages/challenge.js:273 | CTFd/api/v1/challenges.py::Challenge.patch |  |  |  |  |  |
| ctfd | GET | /api/v1/challenges/types | admin | CTFd/themes/admin/assets/js/pages/challenge.js:516 | CTFd/api/v1/challenges.py::ChallengeTypes.get |  |  |  |  |  |
| ctfd | DELETE | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/pages/challenges.js:20 | CTFd/api/v1/challenges.py::Challenge.delete |  |  |  |  |  |
| ctfd | PATCH | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/pages/challenges.js:82 | CTFd/api/v1/challenges.py::Challenge.patch |  |  |  |  |  |
| ctfd | PATCH | /api/v1/solutions/<solution_id> | admin | CTFd/themes/admin/assets/js/pages/challenges.js:94 | CTFd/api/v1/solutions.py::Solution.patch |  |  |  |  |  |
| ctfd | PATCH | /api/v1/configs | admin | CTFd/themes/admin/assets/js/pages/configs.js:83 | CTFd/api/v1/config.py::ConfigList.patch | CTFd/themes/admin/assets/js/compat/api.js:785 |  |  |  |  |
| ctfd | PATCH | /api/v1/configs/<config_key> | admin | CTFd/themes/admin/assets/js/pages/configs.js:105 | CTFd/api/v1/config.py::Config.patch |  |  |  |  |  |
| ctfd | POST | /admin/reset | admin | CTFd/themes/admin/assets/js/pages/configs.js:139 | CTFd/admin/__init__.py::reset |  |  |  |  |  |
| ctfd | PATCH | /api/v1/configs/<config_key> | admin | CTFd/themes/admin/assets/js/pages/configs.js:158 | CTFd/api/v1/config.py::Config.patch | CTFd/themes/admin/assets/js/compat/api.js:858 |  |  |  |  |
| ctfd | PATCH | /api/v1/configs/<config_key> | admin | CTFd/themes/admin/assets/js/pages/configs.js:175 | CTFd/api/v1/config.py::Config.patch |  |  |  |  |  |
| ctfd | PATCH | /api/v1/configs/<config_key> | admin | CTFd/themes/admin/assets/js/pages/configs.js:204 | CTFd/api/v1/config.py::Config.patch | CTFd/themes/admin/assets/js/compat/api.js:858 |  |  |  |  |
| ctfd | POST | /admin/import/csv | admin | CTFd/themes/admin/assets/js/pages/configs.js:228 | CTFd/admin/__init__.py::import_csv |  |  |  |  |  |
| ctfd | POST | /admin/import | admin | CTFd/themes/admin/assets/js/pages/configs.js:297 | CTFd/admin/__init__.py::import_ctf |  |  |  |  |  |
| ctfd | GET | /admin/import | admin | CTFd/themes/admin/assets/js/pages/configs.js:326 | CTFd/admin/__init__.py::import_ctf |  |  |  |  |  |
| ctfd | POST | /api/v1/pages | admin | CTFd/themes/admin/assets/js/pages/editor.js:30 | CTFd/api/v1/pages.py::PageList.post |  | CTFd/themes/admin/assets/js/pages/editor.js:16 |  |  |  |
| ctfd | PATCH | /api/v1/pages/<page_id> | admin | CTFd/themes/admin/assets/js/pages/editor.js:30 | CTFd/api/v1/pages.py::PageDetail.patch |  | CTFd/themes/admin/assets/js/pages/editor.js:21 |  |  |  |
| ctfd | POST | /admin/pages/preview | admin | CTFd/themes/admin/assets/js/pages/editor.js:73 | CTFd/admin/pages.py::pages_preview |  |  |  |  |  |
| ctfd | POST | /api/v1/modules | admin | CTFd/themes/admin/assets/js/pages/module.js:29 | CTFd/api/v1/modules.py::ModuleList.post |  |  |  |  |  |
| ctfd | PATCH | /api/v1/modules/<int:module_id> | admin | CTFd/themes/admin/assets/js/pages/module.js:54 | CTFd/api/v1/modules.py::Module.patch |  |  |  |  |  |
| ctfd | DELETE | /api/v1/modules/<int:module_id> | admin | CTFd/themes/admin/assets/js/pages/module.js:76 | CTFd/api/v1/modules.py::Module.delete |  |  |  |  |  |
| ctfd | POST | /api/v1/modules/<int:module_id>/audiences | admin | CTFd/themes/admin/assets/js/pages/module.js:97 | CTFd/api/v1/modules.py::ModuleAudienceAccessList.post |  |  |  |  |  |
| ctfd | DELETE | /api/v1/modules/<int:module_id>/audiences/<int:audience_id> | admin | CTFd/themes/admin/assets/js/pages/module.js:119 | CTFd/api/v1/modules.py::ModuleAudienceAccessItem.delete |  |  |  |  |  |
| ctfd | PATCH | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/pages/module.js:146 | CTFd/api/v1/challenges.py::Challenge.patch |  |  |  |  |  |
| ctfd | PATCH | /api/v1/challenges/<challenge_id> | admin | CTFd/themes/admin/assets/js/pages/module.js:182 | CTFd/api/v1/challenges.py::Challenge.patch |  |  |  |  |  |
| ctfd | POST | /api/v1/notifications | admin | CTFd/themes/admin/assets/js/pages/notifications.js:19 | CTFd/api/v1/notifications.py::NotificantionList.post | CTFd/themes/admin/assets/js/compat/api.js:1637 |  |  |  |  |
| ctfd | DELETE | /api/v1/notifications/<notification_id> | admin | CTFd/themes/admin/assets/js/pages/notifications.js:55 | CTFd/api/v1/notifications.py::Notification.delete | CTFd/themes/admin/assets/js/compat/api.js:1710 |  |  |  |  |
| ctfd | DELETE | /api/v1/pages/<page_id> | admin | CTFd/themes/admin/assets/js/pages/pages.js:19 | CTFd/api/v1/pages.py::PageDetail.delete |  |  |  |  |  |
| ctfd | PATCH | /api/v1/users/<int:user_id> | admin | CTFd/themes/admin/assets/js/pages/scoreboard.js:8 | CTFd/api/v1/users.py::UserPublic.patch | CTFd/themes/admin/assets/js/compat/api.js:3356 |  |  |  |  |
| ctfd | PATCH | /api/v1/teams/<int:team_id> | admin | CTFd/themes/admin/assets/js/pages/scoreboard.js:9 | CTFd/api/v1/teams.py::TeamPublic.patch | CTFd/themes/admin/assets/js/compat/api.js:2876 |  |  |  |  |
| ctfd | GET | /api/v1/statistics/challenges/solves | admin | CTFd/themes/admin/assets/js/pages/statistics.js:11 | CTFd/api/v1/statistics/challenges.py::ChallengeSolveStatistics.get | CTFd/themes/admin/assets/js/compat/api.js:2081 |  |  |  |  |
| ctfd | GET | /api/v1/statistics/submissions/<column> | admin | CTFd/themes/admin/assets/js/pages/statistics.js:100 | CTFd/api/v1/statistics/submissions.py::SubmissionPropertyCounts.get | CTFd/themes/admin/assets/js/compat/api.js:2198 |  |  |  |  |
| ctfd | GET | /api/v1/statistics/challenges/<column> | admin | CTFd/themes/admin/assets/js/pages/statistics.js:191 | CTFd/api/v1/statistics/challenges.py::ChallengePropertyCounts.get | CTFd/themes/admin/assets/js/compat/api.js:2154 |  |  |  |  |
| ctfd | GET | /api/v1/statistics/challenges/<column> | admin | CTFd/themes/admin/assets/js/pages/statistics.js:290 | CTFd/api/v1/statistics/challenges.py::ChallengePropertyCounts.get |  |  |  |  |  |
| ctfd | GET | /api/v1/statistics/challenges/solves/percentages | admin | CTFd/themes/admin/assets/js/pages/statistics.js:415 | CTFd/api/v1/statistics/challenges.py::ChallengeSolvePercentages.get | CTFd/themes/admin/assets/js/compat/api.js:2117 |  |  |  |  |
| ctfd | GET | /api/v1/statistics/scores/distribution | admin | CTFd/themes/admin/assets/js/pages/statistics.js:543 | CTFd/api/v1/statistics/scores.py::ScoresDistribution.get |  |  |  |  |  |
| ctfd | DELETE | /api/v1/submissions/<submission_id> | admin | CTFd/themes/admin/assets/js/pages/submissions.js:24 | CTFd/api/v1/submissions.py::Submission.delete | CTFd/themes/admin/assets/js/compat/api.js:2430 |  |  |  |  |
| ctfd | DELETE | /api/v1/submissions/<submission_id> | admin | CTFd/themes/admin/assets/js/pages/submissions.js:46 | CTFd/api/v1/submissions.py::Submission.delete | CTFd/themes/admin/assets/js/compat/api.js:2430 |  |  |  |  |
| ctfd | PATCH | /api/v1/submissions/<submission_id> | admin | CTFd/themes/admin/assets/js/pages/submissions.js:67 | CTFd/api/v1/submissions.py::Submission.patch |  |  |  |  |  |
| ctfd | PATCH | /api/v1/submissions/<submission_id> | admin | CTFd/themes/admin/assets/js/pages/submissions.js:97 | CTFd/api/v1/submissions.py::Submission.patch |  |  |  |  |  |
| ctfd | POST | /api/v1/teams | admin | CTFd/themes/admin/assets/js/pages/team.js:31 | CTFd/api/v1/teams.py::TeamList.post |  |  |  |  |  |
| ctfd | PATCH | /api/v1/teams/<int:team_id> | admin | CTFd/themes/admin/assets/js/pages/team.js:84 | CTFd/api/v1/teams.py::TeamPublic.patch |  |  |  |  |  |
| ctfd | PATCH | /api/v1/submissions/<submission_id> | admin | CTFd/themes/admin/assets/js/pages/team.js:130 | CTFd/api/v1/submissions.py::Submission.patch |  |  |  |  |  |
| ctfd | DELETE | /api/v1/submissions/<submission_id> | admin | CTFd/themes/admin/assets/js/pages/team.js:178 | CTFd/api/v1/submissions.py::Submission.delete | CTFd/themes/admin/assets/js/compat/api.js:2430 |  |  |  |  |
| ctfd | DELETE | /api/v1/awards/<award_id> | admin | CTFd/themes/admin/assets/js/pages/team.js:199 | CTFd/api/v1/awards.py::Award.delete |  |  |  |  |  |
| ctfd | POST | /api/v1/submissions | admin | CTFd/themes/admin/assets/js/pages/team.js:252 | CTFd/api/v1/submissions.py::SubmissionsList.post |  |  |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/solves | admin | CTFd/themes/admin/assets/js/pages/team.js:274 | CTFd/api/v1/teams.py::TeamPublicSolves.get | CTFd/themes/admin/assets/js/compat/api.js:3096 |  |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/fails | admin | CTFd/themes/admin/assets/js/pages/team.js:275 | CTFd/api/v1/teams.py::TeamPublicFails.get | CTFd/themes/admin/assets/js/compat/api.js:3052 |  |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/awards | admin | CTFd/themes/admin/assets/js/pages/team.js:276 | CTFd/api/v1/teams.py::TeamPublicAwards.get | CTFd/themes/admin/assets/js/compat/api.js:3008 |  |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/solves | admin | CTFd/themes/admin/assets/js/pages/team.js:279 | CTFd/api/v1/users.py::UserPublicSolves.get | CTFd/themes/admin/assets/js/compat/api.js:3576 |  |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/fails | admin | CTFd/themes/admin/assets/js/pages/team.js:280 | CTFd/api/v1/users.py::UserPublicFails.get | CTFd/themes/admin/assets/js/compat/api.js:3532 |  |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/awards | admin | CTFd/themes/admin/assets/js/pages/team.js:281 | CTFd/api/v1/users.py::UserPublicAwards.get | CTFd/themes/admin/assets/js/compat/api.js:3488 |  |  |  |  |
| ctfd | PATCH | /api/v1/teams/<int:team_id> | admin | CTFd/themes/admin/assets/js/pages/team.js:366 | CTFd/api/v1/teams.py::TeamPublic.patch |  |  |  |  |  |
| ctfd | POST | /api/v1/teams/<team_id>/members | admin | CTFd/themes/admin/assets/js/pages/team.js:406 | CTFd/api/v1/teams.py::TeamMembers.post |  |  |  |  |  |
| ctfd | POST | /api/v1/awards | admin | CTFd/themes/admin/assets/js/pages/team.js:466 | CTFd/api/v1/awards.py::AwardList.post |  |  |  |  |  |
| ctfd | DELETE | /api/v1/teams/<team_id>/members | admin | CTFd/themes/admin/assets/js/pages/team.js:517 | CTFd/api/v1/teams.py::TeamMembers.delete |  |  |  |  |  |
| ctfd | DELETE | /api/v1/teams/<int:team_id> | admin | CTFd/themes/admin/assets/js/pages/team.js:540 | CTFd/api/v1/teams.py::TeamPublic.delete |  |  |  |  |  |
| ctfd | DELETE | /api/v1/teams/<int:team_id> | admin | CTFd/themes/admin/assets/js/pages/teams.js:20 | CTFd/api/v1/teams.py::TeamPublic.delete |  |  |  |  |  |
| ctfd | PATCH | /api/v1/teams/<int:team_id> | admin | CTFd/themes/admin/assets/js/pages/teams.js:65 | CTFd/api/v1/teams.py::TeamPublic.patch |  |  |  |  |  |
| ctfd | POST | /api/v1/users | admin | CTFd/themes/admin/assets/js/pages/user.js:37 | CTFd/api/v1/users.py::UserList.post |  | CTFd/themes/admin/assets/js/pages/user.js:30 |  |  |  |
| ctfd | PATCH | /api/v1/users/<int:user_id> | admin | CTFd/themes/admin/assets/js/pages/user.js:88 | CTFd/api/v1/users.py::UserPublic.patch |  |  |  |  |  |
| ctfd | DELETE | /api/v1/users/<int:user_id> | admin | CTFd/themes/admin/assets/js/pages/user.js:131 | CTFd/api/v1/users.py::UserPublic.delete |  |  |  |  |  |
| ctfd | POST | /api/v1/awards | admin | CTFd/themes/admin/assets/js/pages/user.js:151 | CTFd/api/v1/awards.py::AwardList.post |  |  |  |  |  |
| ctfd | POST | /api/v1/users/<int:user_id>/email | admin | CTFd/themes/admin/assets/js/pages/user.js:187 | CTFd/api/v1/users.py::UserEmails.post |  |  |  |  |  |
| ctfd | PATCH | /api/v1/submissions/<submission_id> | admin | CTFd/themes/admin/assets/js/pages/user.js:241 | CTFd/api/v1/submissions.py::Submission.patch |  |  |  |  |  |
| ctfd | DELETE | /api/v1/submissions/<submission_id> | admin | CTFd/themes/admin/assets/js/pages/user.js:289 | CTFd/api/v1/submissions.py::Submission.delete | CTFd/themes/admin/assets/js/compat/api.js:2430 |  |  |  |  |
| ctfd | DELETE | /api/v1/awards/<award_id> | admin | CTFd/themes/admin/assets/js/pages/user.js:310 | CTFd/api/v1/awards.py::Award.delete |  |  |  |  |  |
| ctfd | POST | /api/v1/submissions | admin | CTFd/themes/admin/assets/js/pages/user.js:352 | CTFd/api/v1/submissions.py::SubmissionsList.post |  |  |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/solves | admin | CTFd/themes/admin/assets/js/pages/user.js:372 | CTFd/api/v1/teams.py::TeamPublicSolves.get | CTFd/themes/admin/assets/js/compat/api.js:3096 |  |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/fails | admin | CTFd/themes/admin/assets/js/pages/user.js:373 | CTFd/api/v1/teams.py::TeamPublicFails.get | CTFd/themes/admin/assets/js/compat/api.js:3052 |  |  |  |  |
| ctfd | GET | /api/v1/teams/<team_id>/awards | admin | CTFd/themes/admin/assets/js/pages/user.js:374 | CTFd/api/v1/teams.py::TeamPublicAwards.get | CTFd/themes/admin/assets/js/compat/api.js:3008 |  |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/solves | admin | CTFd/themes/admin/assets/js/pages/user.js:377 | CTFd/api/v1/users.py::UserPublicSolves.get | CTFd/themes/admin/assets/js/compat/api.js:3576 |  |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/fails | admin | CTFd/themes/admin/assets/js/pages/user.js:378 | CTFd/api/v1/users.py::UserPublicFails.get | CTFd/themes/admin/assets/js/compat/api.js:3532 |  |  |  |  |
| ctfd | GET | /api/v1/users/<user_id>/awards | admin | CTFd/themes/admin/assets/js/pages/user.js:379 | CTFd/api/v1/users.py::UserPublicAwards.get | CTFd/themes/admin/assets/js/compat/api.js:3488 |  |  |  |  |
| ctfd | DELETE | /api/v1/users/<int:user_id> | admin | CTFd/themes/admin/assets/js/pages/users.js:20 | CTFd/api/v1/users.py::UserPublic.delete |  |  |  |  |  |
| ctfd | PATCH | /api/v1/users/<int:user_id> | admin | CTFd/themes/admin/assets/js/pages/users.js:73 | CTFd/api/v1/users.py::UserPublic.patch |  |  |  |  |  |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
|  |  | majorleaguecyber | browser redirect to the authorization address with client id, scope and state | CTFd/auth.py:542 |  |
| POST | /oauth/token | majorleaguecyber | authorization code exchanged for an access token | CTFd/auth.py:573 |  |
| GET | /user | majorleaguecyber | profile and team of the signed-in user | CTFd/auth.py:587 |  |
|  |  | SMTP server | connection, with TLS and login when set, and one message | CTFd/utils/email/providers/smtp.py:52 |  |
| POST | /messages | mailgun | one message | CTFd/utils/email/providers/mailgun.py:26 |  |
|  |  | aws.s3 | upload of a file of an imported archive | CTFd/utils/uploads/uploaders.py:167 |  |
|  |  | aws.s3 | upload of a file | CTFd/utils/uploads/uploaders.py:193 |  |
|  |  | aws.s3 | presigned download link, computed without a network call | CTFd/utils/uploads/uploaders.py:206 |  |
|  |  | aws.s3 | deletion of a file | CTFd/utils/uploads/uploaders.py:228 |  |
|  |  | aws.s3 | list of the objects of the prefix, for an export | CTFd/utils/uploads/uploaders.py:235 |  |
|  |  | aws.s3 | list of the objects of the bucket, for an export | CTFd/utils/uploads/uploaders.py:239 |  |
|  |  | aws.s3 | download of every object into the upload folder, for an export | CTFd/utils/uploads/uploaders.py:261 |  |
|  |  | aws.s3 | download of one object into the upload folder, for the logo of a share image | CTFd/utils/uploads/uploaders.py:271 |  |
| GET | /check | CTFd update server | latest version, against the version, counts, mode and a hash of the name | CTFd/utils/updates/__init__.py:58 |  |
| POST | /login/device/code | github | start of the device login | CTFd/utils/git/github.py:63 | CTFd/utils/git/github.py:52 |
| POST | /login/oauth/access_token | github | access token of the device login | CTFd/utils/git/github.py:81 | CTFd/utils/git/github.py:52 |
| GET | /user | github | login of the user, to check the token | CTFd/utils/git/github.py:103 | CTFd/utils/git/github.py:52 |
| GET | /user/repos | github | repositories of the user | CTFd/utils/git/github.py:111 | CTFd/utils/git/github.py:52 |
| GET | /repos/{id}/contents/{path} | github | presence of a file | CTFd/utils/git/github.py:138 | CTFd/utils/git/github.py:52 |
| POST | /user/repos | github | new repository | CTFd/utils/git/github.py:146 | CTFd/utils/git/github.py:52 |
| PUT | /repos/{id}/contents/{path} | github | commit of a file | CTFd/utils/git/github.py:166 | CTFd/utils/git/github.py:52 |
| GET | /repos/{id}/actions/secrets/public-key | github | key to encrypt the secrets with | CTFd/utils/git/github.py:184 | CTFd/utils/git/github.py:52 |
| PUT | /repos/{id}/actions/secrets/{name} | github | address and token of this instance, as secrets | CTFd/utils/git/github.py:197 | CTFd/utils/git/github.py:52 |
| POST | /oauth/authorize_device | gitlab | start of the device login | CTFd/utils/git/gitlab.py:47 | CTFd/utils/git/gitlab.py:36 |
| POST | /oauth/token | gitlab | access token of the device login | CTFd/utils/git/gitlab.py:66 | CTFd/utils/git/gitlab.py:36 |
| GET | /user | gitlab | name of the user, to check the token | CTFd/utils/git/gitlab.py:92 | CTFd/utils/git/gitlab.py:36 |
| GET | /projects | gitlab | projects of the user | CTFd/utils/git/gitlab.py:100 | CTFd/utils/git/gitlab.py:36 |
| GET | /projects/{id}/repository/files/{path} | gitlab | presence of a file | CTFd/utils/git/gitlab.py:128 | CTFd/utils/git/gitlab.py:36 |
| POST | /projects | gitlab | new project | CTFd/utils/git/gitlab.py:137 | CTFd/utils/git/gitlab.py:36 |
| POST | /projects/{id}/repository/commits | gitlab | commit of files | CTFd/utils/git/gitlab.py:159 | CTFd/utils/git/gitlab.py:36 |
| POST | /projects/{id}/variables | gitlab | address and token of this instance, as CI variables | CTFd/utils/git/gitlab.py:187 | CTFd/utils/git/gitlab.py:36 |
| PUT | /projects/{id}/variables/{key} | gitlab | the same, when the variable exists | CTFd/utils/git/gitlab.py:194 | CTFd/utils/git/gitlab.py:36 |
|  |  | redis | publish on the channel ctf | CTFd/utils/events/__init__.py:79 |  |
|  |  | redis | subscription to the channel ctf | CTFd/utils/events/__init__.py:86 |  |
|  |  | redis | cache and sessions through Flask-Caching, when CACHE_TYPE is redis | CTFd/__init__.py:195 |  |
|  |  | mariadb | connection attempts until the database server answers, whichever DATABASE_URL names | ping.py:28 |  |
|  |  | mariadb | SQLAlchemy engine of the address in DATABASE_URL: MariaDB in compose, SQLite when empty, MySQL and PostgreSQL in CI | CTFd/__init__.py:251 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/users | relational table (with admins, joined) | CTFd/models/__init__.py:401, CTFd/models/__init__.py:622 | entità | CTFd/auth.py::register, CTFd/auth.py::oauth_redirect, CTFd/auth.py::confirm, CTFd/auth.py::reset_password, CTFd/views.py::setup, CTFd/teams.py::new, CTFd/teams.py::join, CTFd/teams.py::invite, CTFd/api/v1/users.py::UserList.post, CTFd/api/v1/users.py::UserPublic.patch, CTFd/api/v1/users.py::UserPublic.delete, CTFd/api/v1/users.py::UserPrivate.patch, CTFd/api/v1/teams.py::TeamPrivate.delete, CTFd/api/v1/teams.py::TeamMembers.post, CTFd/utils/security/auth.py::generate_preset_admin, CTFd/utils/csv/__init__.py::load_users_csv, CTFd/utils/csv/__init__.py::load_users_teams_csv, CTFd/admin/__init__.py::reset, populate.py:264 | CTFd/auth.py::login, CTFd/users.py::listing, CTFd/users.py::public, CTFd/admin/users.py::users_listing, CTFd/api/v1/users.py::UserList.get, CTFd/utils/user/__init__.py::get_current_user, CTFd/utils/social/__init__.py::SolveSocialShare, CTFd/utils/updates/__init__.py::update_check, CTFd/api/v1/statistics/users.py::UserStatistics.get |
| database/teams | relational table | CTFd/models/__init__.py:627 | entità | CTFd/teams.py::new, CTFd/teams.py::join, CTFd/auth.py::oauth_redirect, CTFd/api/v1/teams.py::TeamList.post, CTFd/api/v1/teams.py::TeamPublic.patch, CTFd/api/v1/teams.py::TeamPublic.delete, CTFd/api/v1/teams.py::TeamPrivate.patch, CTFd/api/v1/teams.py::TeamPrivate.delete, CTFd/api/v1/teams.py::TeamMembers.post, CTFd/api/v1/teams.py::TeamMembers.delete, CTFd/utils/csv/__init__.py::load_teams_csv, CTFd/utils/csv/__init__.py::load_users_teams_csv, CTFd/admin/__init__.py::reset, populate.py:238 | CTFd/teams.py::listing, CTFd/teams.py::public, CTFd/teams.py::private, CTFd/admin/teams.py::teams_listing, CTFd/api/v1/teams.py::TeamList.get, CTFd/api/v1/statistics/teams.py::TeamStatistics.get, CTFd/utils/updates/__init__.py::update_check |
| database/challenges | relational table (with dynamic_challenge, joined) | CTFd/models/__init__.py:111, CTFd/plugins/dynamic_challenges/__init__.py:15 | entità | CTFd/plugins/challenges/__init__.py::BaseChallenge.create, CTFd/plugins/challenges/__init__.py::BaseChallenge.update, CTFd/plugins/challenges/__init__.py::BaseChallenge.delete, CTFd/plugins/challenges/__init__.py::calculate_value, CTFd/plugins/dynamic_challenges/__init__.py::DynamicValueChallenge.calculate_value, CTFd/plugins/dynamic_challenges/__init__.py::DynamicValueChallenge.update, CTFd/api/v1/modules.py::ModuleChallengeList.post, CTFd/utils/csv/__init__.py::load_challenges_csv, CTFd/admin/__init__.py::reset, populate.py:154 | CTFd/api/v1/challenges.py::ChallengeList.get, CTFd/api/v1/challenges.py::Challenge.get, CTFd/api/v1/challenges.py::ChallengeAttempt.post, CTFd/utils/challenges/__init__.py::get_all_challenges, CTFd/utils/scores/__init__.py::get_standings, CTFd/admin/challenges.py::challenges_listing, CTFd/admin/statistics.py::statistics, CTFd/utils/updates/__init__.py::update_check |
| database/flags | relational table | CTFd/models/__init__.py:382 | entità | CTFd/api/v1/flags.py::FlagList.post, CTFd/api/v1/flags.py::Flag.patch, CTFd/api/v1/flags.py::Flag.delete, CTFd/plugins/challenges/__init__.py::BaseChallenge.delete, CTFd/utils/csv/__init__.py::load_challenges_csv | CTFd/api/v1/flags.py::FlagList.get, CTFd/api/v1/flags.py::Flag.get, CTFd/api/v1/challenges.py::ChallengeFlags.get, CTFd/plugins/challenges/__init__.py::BaseChallenge.attempt |
| database/hints | relational table | CTFd/models/__init__.py:197 | entità | CTFd/api/v1/hints.py::HintList.post, CTFd/api/v1/hints.py::Hint.patch, CTFd/api/v1/hints.py::Hint.delete, CTFd/plugins/challenges/__init__.py::BaseChallenge.delete, CTFd/utils/csv/__init__.py::load_challenges_csv | CTFd/api/v1/hints.py::HintList.get, CTFd/api/v1/hints.py::Hint.get, CTFd/api/v1/challenges.py::Challenge.get, CTFd/api/v1/challenges.py::ChallengeHints.get, CTFd/api/v1/unlocks.py::UnlockList.post |
| database/tags | relational table | CTFd/models/__init__.py:279 | entità | CTFd/api/v1/tags.py::TagList.post, CTFd/api/v1/tags.py::Tag.patch, CTFd/api/v1/tags.py::Tag.delete, CTFd/utils/csv/__init__.py::load_challenges_csv | CTFd/api/v1/tags.py::TagList.get, CTFd/api/v1/challenges.py::ChallengeTags.get, CTFd/utils/challenges/__init__.py::get_all_challenges |
| database/topics | relational tables topics and challenge_topics | CTFd/models/__init__.py:291, CTFd/models/__init__.py:300 | entità | CTFd/api/v1/topics.py::TopicList.post, CTFd/api/v1/topics.py::TopicList.delete, CTFd/api/v1/topics.py::Topic.delete | CTFd/api/v1/topics.py::TopicList.get, CTFd/api/v1/topics.py::Topic.get, CTFd/api/v1/challenges.py::ChallengeTopics.get |
| database/solutions | relational table | CTFd/models/__init__.py:316 | entità | CTFd/api/v1/solutions.py::SolutionList.post, CTFd/api/v1/solutions.py::Solution.patch, CTFd/api/v1/solutions.py::Solution.delete | CTFd/api/v1/solutions.py::SolutionList.get, CTFd/api/v1/solutions.py::Solution.get, CTFd/api/v1/challenges.py::ChallengeSolution.get, CTFd/views.py::files |
| database/files | relational table | CTFd/models/__init__.py:339 | entità | CTFd/utils/uploads/__init__.py::upload_file, CTFd/utils/uploads/__init__.py::delete_file, CTFd/api/v1/files.py::FilesDetail.delete | CTFd/views.py::files, CTFd/api/v1/files.py::FilesList.get, CTFd/api/v1/files.py::FilesDetail.get, CTFd/api/v1/challenges.py::ChallengeFiles.get |
| database/submissions | relational tables submissions and solves (joined), with fails, partials, discards and ratelimiteds by type | CTFd/models/__init__.py:880, CTFd/models/__init__.py:934 | entità | CTFd/plugins/challenges/__init__.py::BaseChallenge.solve, CTFd/plugins/challenges/__init__.py::BaseChallenge.fail, CTFd/plugins/challenges/__init__.py::BaseChallenge.partial, CTFd/plugins/challenges/__init__.py::BaseChallenge.ratelimited, CTFd/api/v1/submissions.py::SubmissionsList.post, CTFd/api/v1/submissions.py::Submission.patch, CTFd/api/v1/submissions.py::Submission.delete, CTFd/api/v1/users.py::UserPublic.delete, CTFd/api/v1/teams.py::TeamMembers.delete, CTFd/admin/__init__.py::reset, populate.py:353 | CTFd/utils/scores/__init__.py::get_standings, CTFd/utils/user/__init__.py::get_wrong_submissions_per_delta, CTFd/api/v1/challenges.py::ChallengeAttempt.post, CTFd/api/v1/submissions.py::SubmissionsList.get, CTFd/admin/submissions.py::submissions_listing, CTFd/admin/statistics.py::statistics, CTFd/utils/social/__init__.py::SolveSocialShare, CTFd/utils/scoreboard/__init__.py::get_scoreboard_detail, CTFd/api/v1/statistics/challenges.py::ChallengeSolveStatistics.get |
| database/awards | relational table | CTFd/models/__init__.py:243 | entità | CTFd/api/v1/awards.py::AwardList.post, CTFd/api/v1/awards.py::Award.delete, CTFd/api/v1/unlocks.py::UnlockList.post, CTFd/api/v1/users.py::UserPublic.delete, CTFd/api/v1/teams.py::TeamMembers.delete, CTFd/admin/__init__.py::reset, populate.py:412 | CTFd/utils/scores/__init__.py::get_standings, CTFd/utils/scoreboard/__init__.py::get_scoreboard_detail, CTFd/api/v1/awards.py::AwardList.get, CTFd/api/v1/awards.py::Award.get |
| database/unlocks | relational table | CTFd/models/__init__.py:982 | entità | CTFd/api/v1/unlocks.py::UnlockList.post, CTFd/api/v1/users.py::UserPublic.delete, CTFd/api/v1/teams.py::TeamMembers.delete, CTFd/admin/__init__.py::reset | CTFd/api/v1/unlocks.py::UnlockList.get, CTFd/api/v1/hints.py::Hint.get, CTFd/api/v1/challenges.py::Challenge.get, CTFd/api/v1/solutions.py::Solution.get |
| database/notifications | relational table | CTFd/models/__init__.py:56 | entità | CTFd/api/v1/notifications.py::NotificantionList.post, CTFd/api/v1/notifications.py::Notification.delete, CTFd/api/v1/users.py::UserPublic.delete, CTFd/admin/__init__.py::reset | CTFd/views.py::notifications, CTFd/api/v1/notifications.py::NotificantionList.get, CTFd/api/v1/notifications.py::Notification.get, CTFd/admin/notifications.py::notifications |
| database/pages | relational table | CTFd/models/__init__.py:79 | entità | CTFd/views.py::setup, CTFd/api/v1/pages.py::PageList.post, CTFd/api/v1/pages.py::PageDetail.patch, CTFd/api/v1/pages.py::PageDetail.delete, CTFd/admin/__init__.py::reset | CTFd/utils/config/pages.py::get_pages, CTFd/utils/config/pages.py::get_page, CTFd/admin/pages.py::pages_listing, CTFd/api/v1/pages.py::PageList.get |
| database/config | relational table of keys and values, memoized in the cache | CTFd/models/__init__.py:1037 | entità | CTFd/utils/__init__.py::set_config, CTFd/api/v1/config.py::ConfigList.post, CTFd/api/v1/config.py::Config.patch, CTFd/api/v1/config.py::Config.delete | CTFd/utils/__init__.py::_get_config, CTFd/api/v1/config.py::ConfigList.get, CTFd/api/v1/config.py::Config.get, CTFd/admin/__init__.py::config |
| database/tokens | relational table | CTFd/models/__init__.py:1047 | entità | CTFd/utils/security/auth.py::generate_user_token, CTFd/api/v1/tokens.py::TokenDetail.delete, CTFd/git.py::repository, CTFd/git.py::provision_ctfcli_integration | CTFd/utils/security/auth.py::lookup_user_token, CTFd/api/v1/tokens.py::TokenList.get, CTFd/api/v1/tokens.py::TokenDetail.get, CTFd/views.py::settings |
| database/comments | relational table | CTFd/models/__init__.py:1075 | entità | CTFd/api/v1/comments.py::CommentList.post, CTFd/api/v1/comments.py::Comment.delete | CTFd/api/v1/comments.py::CommentList.get |
| database/fields | relational tables fields and field_entries | CTFd/models/__init__.py:1116, CTFd/models/__init__.py:1138 | entità | CTFd/api/v1/config.py::FieldList.post, CTFd/api/v1/config.py::Field.patch, CTFd/api/v1/config.py::Field.delete, CTFd/auth.py::register, CTFd/teams.py::new | CTFd/api/v1/config.py::FieldList.get, CTFd/api/v1/config.py::Field.get, CTFd/auth.py::register, CTFd/utils/csv/__init__.py::dump_scoreboard_csv |
| database/brackets | relational table | CTFd/models/__init__.py:1176 | entità | CTFd/api/v1/brackets.py::BracketList.post, CTFd/api/v1/brackets.py::Bracket.patch, CTFd/api/v1/brackets.py::Bracket.delete | CTFd/api/v1/brackets.py::BracketList.get, CTFd/auth.py::register, CTFd/api/v1/scoreboard.py::ScoreboardList.get, CTFd/utils/scores/__init__.py::get_standings |
| database/tracking | relational table | CTFd/models/__init__.py:1016 | entità | CTFd/utils/initialization/__init__.py::init_request_processors.tracker, CTFd/api/v1/challenges.py::Challenge.get, CTFd/api/v1/users.py::UserPublic.delete, CTFd/admin/__init__.py::reset | CTFd/utils/user/__init__.py::get_user_recent_ips, CTFd/utils/user/__init__.py::get_user_recent_tracking, CTFd/admin/statistics.py::statistics |
| database/audiences | relational tables audiences and audience_members | CTFd/models/__init__.py:1184, CTFd/models/__init__.py:1202 | entità | CTFd/api/v1/audiences.py::AudienceList.post, CTFd/api/v1/audiences.py::Audience.patch, CTFd/api/v1/audiences.py::Audience.delete, CTFd/api/v1/audiences.py::AudienceMemberList.post, CTFd/api/v1/audiences.py::AudienceMember.delete | CTFd/api/v1/audiences.py::AudienceList.get, CTFd/api/v1/audiences.py::AudienceMemberList.get, CTFd/utils/modules/__init__.py::get_accessible_module_ids_for_account_id, CTFd/admin/audiences.py::audiences_listing |
| database/modules | relational tables modules and module_audience_access | CTFd/models/__init__.py:1235, CTFd/models/__init__.py:1248 | entità | CTFd/api/v1/modules.py::ModuleList.post, CTFd/api/v1/modules.py::Module.patch, CTFd/api/v1/modules.py::Module.delete, CTFd/api/v1/modules.py::ModuleAudienceAccessList.post, CTFd/api/v1/modules.py::ModuleAudienceAccessItem.delete | CTFd/api/v1/modules.py::ModuleList.get, CTFd/api/v1/modules.py::ModuleAudienceAccessList.get, CTFd/utils/modules/__init__.py::get_accessible_module_ids_for_account_id, CTFd/admin/modules.py::modules_listing |
| database/ratings | relational table | CTFd/models/__init__.py:1266 | entità | CTFd/api/v1/challenges.py::ChallengeRatings.put | CTFd/api/v1/challenges.py::ChallengeRatings.get, CTFd/utils/challenges/__init__.py::get_rating_average_for_challenge_id |
| database/every table | whole database | CTFd/models/__init__.py:12, migrations | database | CTFd/utils/exports/__init__.py::import_ctf, CTFd/__init__.py:275, CTFd/__init__.py:280, CTFd/plugins/migrations.py::upgrade | CTFd/utils/exports/__init__.py::export_ctf, CTFd/utils/csv/__init__.py::dump_database_table, CTFd/utils/health/__init__.py::check_database |
| cache/sessions | key-value cache | CTFd/utils/sessions/__init__.py:42 | database | CTFd/utils/sessions/__init__.py::CachingSessionInterface.save_session | CTFd/utils/sessions/__init__.py::CachingSessionInterface.open_session |
| cache/memoized queries | key-value cache | CTFd/cache/__init__.py:45 | database | CTFd/cache/__init__.py::clear_config, CTFd/cache/__init__.py::clear_standings, CTFd/cache/__init__.py::clear_challenges, CTFd/cache/__init__.py::clear_pages, CTFd/cache/__init__.py::clear_ratings, CTFd/cache/__init__.py::clear_accessible_module_ids | CTFd/utils/__init__.py::_get_config, CTFd/utils/scores/__init__.py::get_standings, CTFd/utils/challenges/__init__.py::get_all_challenges, CTFd/utils/modules/__init__.py::get_accessible_module_ids_for_account_id |
| cache/counters, locks and tokens | key-value cache | CTFd/cache/__init__.py:45 | database | CTFd/utils/decorators/__init__.py::ratelimit, CTFd/api/v1/challenges.py::ChallengeAttempt.post, CTFd/api/v1/unlocks.py::UnlockList.post, CTFd/auth.py::reset_password, CTFd/utils/security/email.py::generate_email_confirm_token, CTFd/utils/security/email.py::generate_password_reset_token | CTFd/utils/decorators/__init__.py::ratelimit, CTFd/utils/security/email.py::verify_email_confirm_token, CTFd/utils/security/email.py::verify_reset_password_token |
| cache/import status | key-value cache | CTFd/utils/exports/__init__.py:104 | database | CTFd/utils/exports/__init__.py::set_import_status, CTFd/utils/exports/__init__.py::set_import_error, CTFd/utils/exports/__init__.py::set_import_start_time, CTFd/utils/exports/__init__.py::set_import_end_time | CTFd/admin/__init__.py::import_ctf, CTFd/utils/__init__.py::import_in_progress |
| filesystem/uploads | folder UPLOAD_FOLDER, CTFd/uploads by default | CTFd/config.py:252, CTFd/uploads | filesystem | CTFd/utils/uploads/uploaders.py::FilesystemUploader.store, CTFd/utils/uploads/uploaders.py::FilesystemUploader.delete, CTFd/utils/uploads/uploaders.py::S3Uploader.sync, CTFd/utils/uploads/uploaders.py::S3Uploader.open | CTFd/utils/uploads/uploaders.py::FilesystemUploader.download, CTFd/utils/uploads/uploaders.py::FilesystemUploader.open, CTFd/utils/exports/__init__.py::export_ctf |
| filesystem/logs | rotating files submissions.log, logins.log and registrations.log of LOG_FOLDER | CTFd/utils/initialization/__init__.py:161, CTFd/config.py:245 | filesystem | CTFd/utils/logging/__init__.py::log |  |
| filesystem/.ctfd_secret_key | file of the working folder | CTFd/config.py:80 | filesystem | CTFd/config.py::gen_secret_key | CTFd/config.py::gen_secret_key, docker-entrypoint.sh:13 |
| filesystem/.data/filesystem_cache | folder of the cache without Redis | CTFd/config.py:151 | filesystem | CTFd/cache/__init__.py::cache | CTFd/cache/__init__.py::cache |
| filesystem/temporary folder | the system's temporary folder | CTFd/utils/social/__init__.py:142, CTFd/utils/exports/__init__.py:515 | filesystem | CTFd/utils/social/__init__.py::SolveSocialShare.asset, CTFd/utils/exports/__init__.py::background_import_ctf, CTFd/utils/exports/__init__.py::export_ctf | CTFd/utils/social/__init__.py::SolveSocialShare.asset, CTFd/cli/__init__.py::import_ctf |
| filesystem/theme manifests | manifest.json of each theme's static folder | CTFd/themes/core/static/manifest.json, CTFd/themes/admin/static/manifest.json | filesystem | CTFd/themes/core/vite.config.js:15, CTFd/themes/admin/vite.config.js:17 | CTFd/constants/assets.py, CTFd/utils/__init__.py::_get_asset_json |
| cookies/session | cookie with the signed session id | CTFd/utils/sessions/__init__.py:67 | entità | CTFd/utils/sessions/__init__.py::CachingSessionInterface.save_session | CTFd/utils/sessions/__init__.py::CachingSessionInterface.open_session |
| cookies/language | cookie, with a copy in localStorage | CTFd/themes/core/assets/js/components/language.js:7 | entità | CTFd/themes/core/assets/js/components/language.js:7 | CTFd/utils/user/__init__.py::get_locale |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| ini key filled from the environment variable of the same name when empty | CTFd/config.ini | every key of config.ini | CTFd/config.py:17, CTFd/config.py:101 |
|  | CTFd/config.ini:23 | SECRET_KEY | CTFd/config.py:106, docker-entrypoint.sh:9 |
|  | CTFd/config.ini:31, docker-compose.yml:9 | DATABASE_URL | CTFd/config.py:109 |
|  | CTFd/config.ini:39 | DATABASE_HOST | CTFd/config.py:111 |
|  | CTFd/config.ini:67, docker-compose.yml:10 | REDIS_URL | CTFd/config.py:125 |
|  | CTFd/config.ini:75 | REDIS_HOST | CTFd/config.py:127 |
|  | CTFd/config.ini:169 | MAIL_SERVER | CTFd/config.py:222, CTFd/utils/config/__init__.py:70, CTFd/utils/email/providers/smtp.py:27 |
|  | CTFd/config.ini:206 | MAILGUN_API_KEY | CTFd/config.py:238, CTFd/utils/email/providers/mailgun.py:24 |
|  | CTFd/config.ini:217 | MAIL_PROVIDER | CTFd/config.py:242, CTFd/utils/config/__init__.py:63 |
|  | CTFd/config.ini:223 | UPLOAD_PROVIDER | CTFd/config.py:249, CTFd/utils/uploads/__init__.py:13 |
|  | CTFd/config.ini:228, docker-compose.yml:8 | UPLOAD_FOLDER | CTFd/config.py:252, CTFd/utils/uploads/uploaders.py:69 |
|  | CTFd/config.ini:240 | AWS_S3_BUCKET | CTFd/config.py:260, CTFd/utils/uploads/uploaders.py:135 |
|  | CTFd/config.ini:269, docker-compose.yml:12 | LOG_FOLDER | CTFd/config.py:245, CTFd/utils/initialization/__init__.py:156 |
|  | CTFd/config.ini:278, docker-compose.yml:15 | REVERSE_PROXY | CTFd/config.py:273, CTFd/__init__.py:290 |
|  | CTFd/config.ini:306 | APPLICATION_ROOT | CTFd/config.py:287, CTFd/utils/initialization/__init__.py:209 |
|  | CTFd/config.ini:316 | SERVER_SENT_EVENTS | CTFd/config.py:291, CTFd/events/__init__.py:19 |
|  | CTFd/config.ini:301 | UPDATE_CHECK | CTFd/config.py:285, CTFd/utils/updates/__init__.py:25 |
|  | CTFd/config.ini:351 | SAFE_MODE | CTFd/config.py:295, CTFd/plugins/__init__.py:211, CTFd/views.py:581 |
|  | CTFd/config.ini:359 | PRESET_ADMIN_NAME | CTFd/config.py:323, CTFd/auth.py:448 |
|  | CTFd/config.ini:372 | PRESET_ADMIN_TOKEN | CTFd/config.py:326, CTFd/utils/security/auth.py:88 |
|  | CTFd/config.ini:388 | OAUTH_CLIENT_ID | CTFd/config.py:313, CTFd/auth.py:529 |
| read from the application configuration or the database, not a key of config.ini | CTFd/auth.py:519 | OAUTH_AUTHORIZATION_ENDPOINT | CTFd/auth.py:519 |
|  | CTFd/config.ini:402 | GITHUB_CLIENT_ID | CTFd/config.py:317, CTFd/utils/git/provider.py:114 |
|  | CTFd/config.ini:413 | GITLAB_CLIENT_ID | CTFd/config.py:319, CTFd/utils/git/provider.py:114 |
|  | .github/workflows/mysql.yml:52, .github/workflows/sqlite.yml:40 | TESTING_DATABASE_URL | CTFd/config.py:348 |
|  | CTFd/config.py:349 | TESTING_MAIL_SERVER | CTFd/config.py:349 |
|  | docker-entrypoint.sh:4, docker-compose.yml:11 | WORKERS | docker-entrypoint.sh:35 |
| set by flask run | wsgi.py:4 | FLASK_RUN_FROM_CLI | wsgi.py:4 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | also_in | needs | before | note | in_daodan | from_docs | configured_in | shell | port | port_in | surface | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | ctfd |  |  | . | uv, run, make, test | ci | dichiarato | .github/workflows/sqlite.yml:36 | uv run make test | Runs the test suite through the Makefile. | pytest | integration | .github/workflows/mysql.yml:48, .github/workflows/mysql8.yml:48, .github/workflows/mariadb.yml:48, .github/workflows/postgres.yml:55 | `{"tools": [{"name": "uv", "at": ".github/workflows/sqlite.yml:25"}, {"name": "python 3.11", "at": ".github/workflows/sqlite.yml:28"}], "env": [{"name": "TESTING_DATABASE_URL", "at": "CTFd/config.py:348"}, {"name": "AWS_ACCESS_KEY_ID", "at": ".github/workflows/sqlite.yml:38"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": ".github/workflows/sqlite.yml:39"}], "services": [{"name": "mysql:5.7", "at": ".github/workflows/mysql.yml:18"}, {"name": "mysql:8.0", "at": ".github/workflows/mysql8.yml:18"}, {"name": "mariadb:10.11", "at": ".github/workflows/mariadb.yml:18"}, {"name": "postgres", "at": ".github/workflows/postgres.yml:18"}, {"name": "redis", "at": ".github/workflows/mysql.yml:25"}]}` | `[{"root": ".", "argv": ["sudo", "yarn", "install", "--non-interactive"], "declared_in": ".github/workflows/sqlite.yml:31"}, {"root": ".", "argv": ["sudo", "rm", "-f", "/etc/boto.cfg"], "declared_in": ".github/workflows/sqlite.yml:35"}]` | sqlite.yml has no service container and runs on an in-memory SQLite database; each of the other four workflows has its own database container and a Redis container. | not measured |  |  |  |  |  |  |  |  |
| tests | ctfd |  | Makefile:22 | . | pytest, -rf, --cov=CTFd, --cov-context=test, --cov-report=xml, --ignore-glob=**/node_modules/, --ignore=node_modules/, -W, ignore::sqlalchemy.exc.SADeprecationWarning, -W, ignore::sqlalchemy.exc.SAWarning, -n, auto | project | dichiarato | Makefile:23 | pytest -rf --cov=CTFd | Runs every test in parallel with coverage. | pytest | integration |  | `{"tools": [{"name": "pytest-cov", "at": "pyproject.toml:53"}, {"name": "pytest-xdist", "at": "pyproject.toml:52"}]}` |  | Without TESTING_DATABASE_URL the tests use an in-memory SQLite database. | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | . | sudo, yarn, install, --non-interactive | ci | dichiarato | .github/workflows/sqlite.yml:31 | sudo yarn install --non-interactive | Installs the npm packages of the root folder. |  |  | .github/workflows/mysql.yml:43, .github/workflows/mysql8.yml:43, .github/workflows/mariadb.yml:43, .github/workflows/postgres.yml:50 |  |  | The root has no package.json, so nothing is installed. | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | . | sudo, rm, -f, /etc/boto.cfg | ci | dichiarato | .github/workflows/sqlite.yml:35 | sudo rm -f /etc/boto.cfg | Removes the runner's boto configuration before the tests. |  |  | .github/workflows/mysql.yml:47, .github/workflows/mysql8.yml:47, .github/workflows/mariadb.yml:47, .github/workflows/postgres.yml:54 |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | . | uv, sync | project | dichiarato | README.md:61 | uv sync | Creates a virtual environment with the dependencies of uv.lock. |  |  |  |  |  |  | not measured | yes | pyproject.toml:48 |  |  |  |  |  |  |
| prepares | ctfd |  | prepare.sh | . | pip, install, -r, requirements.txt | project | dichiarato | prepare.sh:4 | pip install -r requirements.txt | Installs the dependencies exported to requirements.txt. |  |  | README.md:62 |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  | prepare.sh | . | sudo, apt-get, update | project | dichiarato | prepare.sh:2 | sudo apt-get update | Refreshes the package lists. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  | prepare.sh | . | sudo, DEBIAN_FRONTEND=noninteractive, apt-get, install, -y, build-essential, python-dev, python-pip, libffi-dev | project | dichiarato | prepare.sh:3 | build-essential python-dev | Installs the system packages of the older setup. |  |  |  |  |  | python-dev and python-pip are packages of Python 2 distributions. | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | /opt/CTFd | apt-get, update, &&, apt-get, install, -y, --no-install-recommends, build-essential, libffi-dev, libssl-dev, git, &&, apt-get, clean, &&, rm, -rf, /var/lib/apt/lists/*, &&, python, -m, pip, uninstall, -y, pip, &&, python, -m, venv, /opt/venv | project | dichiarato | Dockerfile:6 | RUN apt-get update | Installs the build packages and creates the image's virtual environment. |  |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |  |
| prepares | ctfd |  |  | /opt/CTFd | python, -m, pip, install, --no-cache-dir, pip @ https://files.pythonhosted.org/packages/3f/06/3e4420302363fbb71be3c7f35ce042f54bfca330e3e66b3a2e3c4cca579f/pip-26.2.2-py3-none-any.whl#sha256=fd7f4dfa8190e014013b9f08f3e973f4e4c26ffd179a204895533a7254813a70 | project | dichiarato | Dockerfile:21 | RUN python -m pip install --no-cache-dir | Installs a pinned pip in the image's virtual environment. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | /opt/CTFd | pip, install, --no-cache-dir, -r, requirements.txt, &&, for, d, in, CTFd/plugins/*;, do, if, [, -f, $d/requirements.txt, ];, then, pip, install, --no-cache-dir, -r, $d/requirements.txt;, fi;, done; | project | dichiarato | Dockerfile:25 | pip install --no-cache-dir -r requirements.txt | Installs the dependencies of the server and of every plugin in the image. |  |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |  |
| prepares | ctfd |  |  | /opt/CTFd | apt-get, update, &&, apt-get, install, -y, --no-install-recommends, libffi8, libssl3, &&, apt-get, clean, &&, rm, -rf, /var/lib/apt/lists/* | project | dichiarato | Dockerfile:37 | RUN apt-get update | Installs the run-time packages of the release image. |  |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |  |
| prepares | ctfd |  |  | . | chown, -R, 1001:1001, /var/uploads, /var/log/CTFd | project | dichiarato | docker-compose.yml:38 | chown -R 1001:1001 | Gives the server's user the upload and log folders, in a container that ends before the server starts. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | . | mysqld, --character-set-server=utf8mb4, --collation-server=utf8mb4_unicode_ci, --wait_timeout=28800, --log-warnings=0 | project | dichiarato | docker-compose.yml:64 | mysqld, --character-set-server=utf8mb4 | Starts the database server of the compose deployment. |  |  |  | `{"env": [{"name": "MARIADB_ROOT_PASSWORD", "at": "docker-compose.yml:54"}, {"name": "MARIADB_PASSWORD", "at": "docker-compose.yml:56"}]}` |  | The command of the service db, which is no module of the project. | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  | docker-entrypoint.sh | . | python, ping.py | project | dichiarato | docker-entrypoint.sh:25 | python ping.py | Waits until the database server answers. |  |  |  | `{"services": [{"name": "the database of DATABASE_URL, unless it is SQLite", "at": "ping.py:16"}]}` |  | Skipped when SKIP_DB_PING is not false. | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  | docker-entrypoint.sh | . | flask, db, upgrade | project | dichiarato | docker-entrypoint.sh:29 | flask db upgrade | Applies the migrations. |  |  |  |  |  | create_app applies them too, or creates the tables on SQLite. | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | . | python, manage.py, db, upgrade | project | dichiarato | Vagrantfile:43 | python manage.py db upgrade | Applies the migrations in the virtual machine. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | . | ./prepare.sh | project | dichiarato | Vagrantfile:24 | ./prepare.sh | Installs the system packages and the dependencies in the virtual machine. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | . | pip, install, -r, development.txt | project | dichiarato | Vagrantfile:25 | pip install -r development.txt | Installs the development dependencies in the virtual machine. |  |  |  |  |  | development.txt is not in the repository: the command cannot work. | not measured |  |  |  |  |  |  |  |  |
| prepares | ctfd |  |  | . | echo, ${commands}, \|, sudo, /usr/bin/mysql, -u, root, -p$MYSQL_ROOT_PASSWORD | project | dichiarato | Vagrantfile:32 | sudo /usr/bin/mysql -u root | Creates the database and its user in the virtual machine. |  |  |  | `{"services": [{"name": "mariadb-server", "at": "Vagrantfile:15"}]}` |  | The passwords are written in the file. | not measured |  |  | yes |  |  |  |  |  |
| starts | ctfd | Competition site | Makefile:33 | . | python, serve.py | project | dichiarato | Makefile:34 | python serve.py | Starts the debug server. |  |  |  |  |  | Listens on 127.0.0.1; without a database address it uses a SQLite file. | not measured |  |  |  | 4000 | serve.py:4 | web |  |  |
| starts | ctfd | Admin Panel | Makefile:33 | . | python, serve.py | project | dichiarato | Makefile:34 | python serve.py | Starts the debug server, which serves the panel under /admin. |  |  |  |  |  |  | not measured |  |  |  | 4000 | serve.py:4 | web |  |  |
| starts | ctfd | Competition site | docker-entrypoint.sh | . | gunicorn, CTFd:create_app(), --bind, 0.0.0.0:8000, --workers, $WORKERS, --worker-tmp-dir, $WORKER_TEMP_DIR, --worker-class, $WORKER_CLASS, --access-logfile, $ACCESS_LOG, --error-logfile, $ERROR_LOG | project | dichiarato | docker-entrypoint.sh:33 | exec gunicorn 'CTFd:create_app()' | Starts the production server. |  |  |  | `{"env": [{"name": "WORKERS", "at": "docker-entrypoint.sh:4"}, {"name": "WORKER_CLASS", "at": "docker-entrypoint.sh:5"}, {"name": "WORKER_TEMP_DIR", "at": "docker-entrypoint.sh:8"}, {"name": "ACCESS_LOG", "at": "docker-entrypoint.sh:6"}, {"name": "ERROR_LOG", "at": "docker-entrypoint.sh:7"}]}` | `[{"root": ".", "argv": ["python", "ping.py"], "declared_in": "docker-entrypoint.sh:25"}, {"root": ".", "argv": ["flask", "db", "upgrade"], "declared_in": "docker-entrypoint.sh:29"}]` |  | not measured |  |  | yes | 8000 | docker-entrypoint.sh:34 | web |  |  |
| starts | ctfd | Admin Panel | docker-entrypoint.sh | . | gunicorn, CTFd:create_app(), --bind, 0.0.0.0:8000, --workers, $WORKERS, --worker-tmp-dir, $WORKER_TEMP_DIR, --worker-class, $WORKER_CLASS, --access-logfile, $ACCESS_LOG, --error-logfile, $ERROR_LOG | project | dichiarato | docker-entrypoint.sh:33 | exec gunicorn 'CTFd:create_app()' | Starts the production server, which serves the panel under /admin. |  |  |  |  | `[{"root": ".", "argv": ["python", "ping.py"], "declared_in": "docker-entrypoint.sh:25"}, {"root": ".", "argv": ["flask", "db", "upgrade"], "declared_in": "docker-entrypoint.sh:29"}]` |  | not measured |  |  | yes | 8000 | docker-entrypoint.sh:34 | web |  |  |
| starts | ctfd |  |  | /opt/CTFd | /opt/CTFd/docker-entrypoint.sh | project | dichiarato | Dockerfile:64 | ENTRYPOINT | Entrypoint of the image: waits for the database, migrates and starts gunicorn. |  |  |  |  |  |  | not measured |  |  |  | 8000 | Dockerfile:63 |  |  |  |
| starts | ctfd |  |  | . | uv, run, serve.py | project | dichiarato | README.md:64 | uv run serve.py | Starts the debug server in the virtual environment. |  |  |  |  | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": "README.md:61"}]` |  | not measured | yes | serve.py:43 |  | 4000 | serve.py:4 |  |  |  |
| starts | ctfd |  |  | . | uv, run, flask, run | project | dichiarato | README.md:64 | uv run flask run | Starts Flask's own server on wsgi.py. |  |  |  | `{"env": [{"name": "FLASK_RUN_PORT", "at": ".flaskenv"}, {"name": "FLASK_ENV", "at": ".flaskenv"}]}` | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": "README.md:61"}]` | The port is a value of .flaskenv, which was not read. | not measured | yes | wsgi.py:11 |  |  |  |  |  |  |
| starts | ctfd |  |  | . | gunicorn, --bind, 0.0.0.0:8000, -w, 4, CTFd:create_app() | project | dichiarato | Vagrantfile:46 | gunicorn --bind 0.0.0.0:8000 -w 4 | Starts the server in a tmux session of the virtual machine. |  |  |  | `{"env": [{"name": "DATABASE_URL", "at": "Vagrantfile:40"}]}` | `[{"root": ".", "argv": ["python", "manage.py", "db", "upgrade"], "declared_in": "Vagrantfile:43"}]` |  | not measured |  |  |  | 8000 | Vagrantfile:46 |  |  |  |
| starts | ctfd |  |  | . | docker, run, -p, 8000:8000, -it, ctfd/ctfd | project | dichiarato | README.md:57 | docker run -p 8000:8000 -it ctfd/ctfd | Starts the published image alone, with a SQLite database inside the container. |  |  |  |  |  |  | not measured | yes | Dockerfile:63 |  | 8000 | Dockerfile:63 |  |  |  |
| starts |  |  |  | . | docker, compose, up | project | dichiarato | README.md:53 | docker compose up | Builds the image and starts the server with its proxy, MariaDB and Redis. |  |  |  | `{"tools": [{"name": "docker compose", "at": "docker-compose.yml:1"}]}` |  |  | not measured | yes | docker-compose.yml:2 |  | 80 | docker-compose.yml:46 | web | yes | `[{"service": "ctfd", "port": 8000, "port_in": "docker-compose.yml:6"}, {"service": "nginx", "port": 80, "port_in": "docker-compose.yml:46"}]` |
| builds | ctfd |  |  | . | uv, run, make, translations-compile | ci | dichiarato | .github/workflows/lint.yml:55 | uv run make translations-compile | Compiles the message catalogues, to check that the committed ones are current. |  |  |  | `{"tools": [{"name": "uv", "at": ".github/workflows/lint.yml:15"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | ctfd |  | Makefile:49 | . | pybabel, compile, -f, -d, CTFd/translations | project | dichiarato | Makefile:50 | pybabel compile -f -d CTFd/translations | Compiles the message catalogues. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | admin |  |  | . | sudo, yarn, --cwd, CTFd/themes/admin, install, --non-interactive | ci | dichiarato | .github/workflows/lint.yml:32 | yarn --cwd CTFd/themes/admin install | Installs the packages of the admin theme. |  |  |  | `{"tools": [{"name": "node of .node-version", "at": ".github/workflows/lint.yml:25"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | admin |  |  | CTFd/themes/admin | yarn, install, --frozen-lockfile | ci | dichiarato | .github/workflows/verify-themes.yml:36 | yarn install --frozen-lockfile | Installs the packages of the admin theme from its lockfile. |  |  |  | `{"tools": [{"name": "node of .node-version", "at": ".github/workflows/verify-themes.yml:27"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | admin |  |  | CTFd/themes/admin | yarn, verify | ci | dichiarato | .github/workflows/verify-themes.yml:37 | yarn verify | Builds the admin theme and fails when the committed files differ. |  |  |  |  | `[{"root": "CTFd/themes/admin", "argv": ["yarn", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/verify-themes.yml:36"}]` |  | not measured |  |  |  |  |  |  |  |  |
| builds | admin |  |  | CTFd/themes/admin | vite, build, &&, git, add, -N, --, static, &&, git, diff, --exit-code, --, static | project | dichiarato | CTFd/themes/admin/package.json:11 | "verify": "vite build | The script verify. |  |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |  |
| builds | admin |  |  | CTFd/themes/admin | vite, build | project | dichiarato | CTFd/themes/admin/package.json:8 | "build": "vite build" | Builds the admin theme into its static folder. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | admin |  |  | CTFd/themes/admin | vite, build, --watch, --mode=development | project | dichiarato | CTFd/themes/admin/package.json:7 | vite build --watch --mode=development | Builds the admin theme again at every change. |  |  |  |  |  | The script is called dev but serves nothing: the pages come from the server. | not measured |  |  |  |  |  |  |  |  |
| prepares | core-beta |  |  | . | sudo, yarn, --cwd, CTFd/themes/core, install, --non-interactive | ci | dichiarato | .github/workflows/lint.yml:33 | yarn --cwd CTFd/themes/core install | Installs the packages of the core theme. |  |  |  | `{"tools": [{"name": "node of .node-version", "at": ".github/workflows/lint.yml:25"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | core-beta |  |  | CTFd/themes/core | yarn, install, --frozen-lockfile | ci | dichiarato | .github/workflows/verify-themes.yml:44 | yarn install --frozen-lockfile | Installs the packages of the core theme from its lockfile. |  |  |  | `{"tools": [{"name": "node of .node-version", "at": ".github/workflows/verify-themes.yml:27"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | core-beta |  |  | CTFd/themes/core | yarn, --frozen-lockfile | project | dichiarato | CTFd/themes/core/.github/workflows/build.yml:21 | yarn --frozen-lockfile | Installs the packages of the core theme in its mirrored repository. |  |  | CTFd/themes/core/.github/workflows/prettier.yml:19 |  |  | A workflow file inside a subfolder: it runs only in the mirrored repository. | not measured |  |  |  |  |  |  |  |  |
| builds | core-beta |  |  | CTFd/themes/core | yarn, verify | ci | dichiarato | .github/workflows/verify-themes.yml:45 | yarn verify | Builds the core theme and fails when the committed files differ. |  |  |  |  | `[{"root": "CTFd/themes/core", "argv": ["yarn", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/verify-themes.yml:44"}]` |  | not measured |  |  |  |  |  |  |  |  |
| builds | core-beta |  |  | CTFd/themes/core | yarn, build | project | dichiarato | CTFd/themes/core/.github/workflows/build.yml:25 | yarn build | Builds the core theme in its mirrored repository, where the result is committed. |  |  |  |  |  | A workflow file inside a subfolder: it runs only in the mirrored repository. | not measured |  |  |  |  |  |  |  |  |
| builds | core-beta |  |  | CTFd/themes/core | vite, build, &&, git, add, -N, --, static, &&, git, diff, --exit-code, --, static | project | dichiarato | CTFd/themes/core/package.json:10 | "verify": "vite build | The script verify. |  |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |  |
| builds | core-beta |  |  | CTFd/themes/core | vite, build | project | dichiarato | CTFd/themes/core/package.json:7 | "build": "vite build" | Builds the core theme into its static folder. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | core-beta |  |  | CTFd/themes/core | vite, build, --watch, --mode=development | project | dichiarato | CTFd/themes/core/package.json:6 | vite build --watch --mode=development | Builds the core theme again at every change. |  |  |  |  |  | The script is called dev but serves nothing: the pages come from the server. | not measured |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | needs | in_daodan | port | port_in | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | ctfd | . | python, populate.py | proposal | proposto | Fills the database with generated users, teams, challenges, solves and awards. | populate.py parses its own options and fills the configured database with generated data; no file of the project names the command. | populate.py:32, populate.py:47, populate.py:147 | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": "README.md:61"}]` | `{"tools": [{"name": "Faker", "at": "pyproject.toml:61"}]}` | not measured |  |  |  |
| debug | ctfd | . | python, -m, debugpy, --listen, 5678, --wait-for-client, serve.py, --disable-gevent | proposal | proposto | Starts the debug server under debugpy. | serve.py is the declared start and debugpy runs a Python script and waits for a debugger; --disable-gevent avoids the monkey patching of threads. | serve.py:43, serve.py:9, Makefile:34 | `[{"root": ".", "argv": ["pip", "install", "debugpy"]}]` |  | not measured | 4000 | serve.py:4 | debugpy is not a dependency of the project, and app.run(debug=True) restarts the program in a child process, which the debugger must follow. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SECRET_KEY | Key that signs sessions and tokens; docker-entrypoint.sh requires it, or the key file, with more than one worker. | yes | ctfd | starts | CTFd/config.py:106 | no | CTFd/config.py:107 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| DATABASE_URL | Address of the database, with its user and password. | yes | ctfd | starts, prepares | CTFd/config.py:109 | no | CTFd/config.py:123 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:9", "how": "literal"}, {"where": "script", "at": "Vagrantfile:40", "how": "literal"}]` |  |
| DATABASE_HOST | Host of the database, when the address is given in parts. | no | ctfd | starts, prepares | CTFd/config.py:111 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| DATABASE_PROTOCOL | Dialect and driver of the database. | no | ctfd | starts, prepares | CTFd/config.py:114 | no | CTFd/config.py:114 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| DATABASE_USER | User of the database. | no | ctfd | starts, prepares | CTFd/config.py:115 | no | CTFd/config.py:115 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| DATABASE_PASSWORD | Password of the database. | yes | ctfd | starts, prepares | CTFd/config.py:116 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| DATABASE_PORT | Port of the database. | no | ctfd | starts, prepares | CTFd/config.py:118 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| DATABASE_NAME | Name of the database. | no | ctfd | starts, prepares | CTFd/config.py:119 | no | CTFd/config.py:119 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| REDIS_URL | Address of Redis, which can hold a password. | yes | ctfd | starts | CTFd/config.py:125 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:10", "how": "literal"}]` | cache, sessions and live events shared between workers |
| REDIS_HOST | Host of Redis, when the address is given in parts. | no | ctfd | starts | CTFd/config.py:127 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | cache, sessions and live events shared between workers |
| REDIS_PROTOCOL | Protocol of Redis. | no | ctfd | starts | CTFd/config.py:128 | no | CTFd/config.py:128 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| REDIS_USER | User of Redis. | no | ctfd | starts | CTFd/config.py:129 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| REDIS_PASSWORD | Password of Redis. | yes | ctfd | starts | CTFd/config.py:130 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| REDIS_PORT | Port of Redis. | no | ctfd | starts | CTFd/config.py:131 | no | CTFd/config.py:131 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| REDIS_DB | Database number of Redis. | no | ctfd | starts | CTFd/config.py:132 | no | CTFd/config.py:132 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| TRUSTED_HOSTS | Host names the server accepts. | no | ctfd | starts | CTFd/config.py:169 | no | CTFd/config.py:168 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| SESSION_COOKIE_HTTPONLY | Whether the session cookie is hidden from scripts. | no | ctfd | starts | CTFd/config.py:157 | no | CTFd/config.py:157 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| SESSION_COOKIE_SAMESITE | SameSite rule of the session cookie. | no | ctfd | starts | CTFd/config.py:159 | no | CTFd/config.py:160 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| PERMANENT_SESSION_LIFETIME | Seconds a session lasts. | no | ctfd | starts | CTFd/config.py:162 | no | CTFd/config.py:163 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| CROSS_ORIGIN_OPENER_POLICY | Value of the response header of the same name. | no | ctfd | starts | CTFd/config.py:165 | no | CTFd/config.py:166 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_DISABLE | Turns the rate limits off. | no | ctfd | starts | CTFd/config.py:196 | no | CTFd/config.py:196 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_DEFAULT | Requests and seconds of the default limit. | no | ctfd | starts | CTFd/config.py:198 | no | CTFd/config.py:198 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_CONFIRM | Limit of the e-mail confirmation. | no | ctfd | starts | CTFd/config.py:200 | no | CTFd/config.py:200 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_RESET_PASSWORD | Limit of the password reset. | no | ctfd | starts | CTFd/config.py:202 | no | CTFd/config.py:202 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_REGISTER | Limit of the registration. | no | ctfd | starts | CTFd/config.py:204 | no | CTFd/config.py:204 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_LOGIN | Limit of the login. | no | ctfd | starts | CTFd/config.py:206 | no | CTFd/config.py:206 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_OAUTH_REDIRECT | Limit of the return of the OAuth sign-in. | no | ctfd | starts | CTFd/config.py:208 | no | CTFd/config.py:208 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_JOIN_TEAM | Limit of joining a team. | no | ctfd | starts | CTFd/config.py:210 | no | CTFd/config.py:210 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_EXPORT | Limit of the export API. | no | ctfd | starts | CTFd/config.py:212 | no | CTFd/config.py:212 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_EMAIL_USER | Limit of the e-mails an administrator sends. | no | ctfd | starts | CTFd/config.py:214 | no | CTFd/config.py:214 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RATELIMIT_EVENTS | Limit of the event stream. | no | ctfd | starts | CTFd/config.py:216 | no | CTFd/config.py:216 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| MAILFROM_ADDR | Sender address of the messages. | no | ctfd | starts | CTFd/config.py:219 | no | CTFd/config.py:220 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| MAIL_SERVER | Host of the SMTP server. | no | ctfd | starts | CTFd/config.py:222 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | outgoing e-mail |
| MAIL_PORT | Port of the SMTP server. | no | ctfd | starts | CTFd/config.py:224 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | outgoing e-mail |
| MAIL_USEAUTH | Whether to log in to the SMTP server. | no | ctfd | starts | CTFd/config.py:226 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| MAIL_USERNAME | User of the SMTP server. | no | ctfd | starts | CTFd/config.py:228 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| MAIL_PASSWORD | Password of the SMTP server. | yes | ctfd | starts | CTFd/config.py:230 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| MAIL_TLS | Whether to start TLS. | no | ctfd | starts | CTFd/config.py:232 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| MAIL_SSL | Whether to connect with SSL. | no | ctfd | starts | CTFd/config.py:234 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| MAILSENDER_ADDR | Envelope sender of the messages. | no | ctfd | starts | CTFd/config.py:236 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| MAILGUN_API_KEY | Key of the Mailgun API. | yes | ctfd | starts | CTFd/config.py:238 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | outgoing e-mail through Mailgun |
| MAILGUN_BASE_URL | Base address of the Mailgun API. | no | ctfd | starts | CTFd/config.py:240 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | outgoing e-mail through Mailgun |
| MAIL_PROVIDER | Forces smtp or mailgun. | no | ctfd | starts | CTFd/config.py:242 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| LOG_FOLDER | Folder of the log files. | no | ctfd | starts | CTFd/config.py:245 | no | CTFd/config.py:246 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:12", "how": "literal"}]` |  |
| UPLOAD_PROVIDER | filesystem or s3. | no | ctfd | starts | CTFd/config.py:249 | no | CTFd/config.py:250 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| UPLOAD_FOLDER | Folder of the uploads. | no | ctfd | starts | CTFd/config.py:252 | no | CTFd/config.py:253 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:8", "how": "literal"}]` |  |
| AWS_ACCESS_KEY_ID | Access key of S3; the tests use an example value with a simulated S3. | yes | ctfd | starts, tests | CTFd/config.py:256 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}, {"where": "ci", "at": ".github/workflows/sqlite.yml:38", "how": "literal"}]` | uploads on S3 |
| AWS_SECRET_ACCESS_KEY | Secret key of S3; the tests use an example value with a simulated S3. | yes | ctfd | starts, tests | CTFd/config.py:258 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}, {"where": "ci", "at": ".github/workflows/sqlite.yml:39", "how": "literal"}]` | uploads on S3 |
| AWS_S3_BUCKET | Bucket of the uploads. | no | ctfd | starts | CTFd/config.py:260 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | uploads on S3 |
| AWS_S3_ENDPOINT_URL | Address of an S3-compatible service. | no | ctfd | starts | CTFd/config.py:262 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | uploads on an S3-compatible service |
| AWS_S3_REGION | Region of the bucket. | no | ctfd | starts | CTFd/config.py:264 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | uploads on S3 |
| AWS_S3_CUSTOM_DOMAIN | Domain of the download links. | no | ctfd | starts | CTFd/config.py:266 | no | CTFd/config.py:266 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| AWS_S3_CUSTOM_PREFIX | Prefix of the objects. | no | ctfd | starts | CTFd/config.py:268 | no | CTFd/config.py:268 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| AWS_S3_ADDRESSING_STYLE | Addressing style of S3. | no | ctfd | starts | CTFd/config.py:270 | no | CTFd/config.py:270 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| REVERSE_PROXY | Whether the forwarded headers of a proxy are trusted. | no | ctfd | starts | CTFd/config.py:273 | no | CTFd/config.py:273 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:15", "how": "literal"}]` |  |
| TEMPLATES_AUTO_RELOAD | Reloads changed templates. | no | ctfd | starts | CTFd/config.py:275 | no | CTFd/config.py:275 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| THEME_FALLBACK | Takes missing templates from the default theme. | no | ctfd | starts | CTFd/config.py:277 | no | CTFd/config.py:277 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| SQLALCHEMY_TRACK_MODIFICATIONS | Change tracking of Flask-SQLAlchemy. | no | ctfd | starts | CTFd/config.py:279 | no | CTFd/config.py:279 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| SWAGGER_UI | Shows the Swagger page of the API. | no | ctfd | starts | CTFd/config.py:281 | no | CTFd/config.py:281 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | page of the API documentation |
| UPDATE_CHECK | Whether to ask the update server for a newer version. | no | ctfd | starts | CTFd/config.py:285 | no | CTFd/config.py:285 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| APPLICATION_ROOT | Sub-path the server is mounted on. | no | ctfd | starts | CTFd/config.py:287 | no | CTFd/config.py:287 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| RUN_ID | Identifier of the run. | no | ctfd | starts | CTFd/config.py:289 | no | CTFd/__init__.py:75 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| SERVER_SENT_EVENTS | Whether the event stream is on. | no | ctfd | starts | CTFd/config.py:291 | no | CTFd/config.py:291 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | live notifications |
| HTML_SANITIZATION | Forces the cleaning of HTML written by administrators. | no | ctfd | starts | CTFd/config.py:293 | no | CTFd/config.py:293 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| SAFE_MODE | Starts without plugins and without PRESET_CONFIGS. | no | ctfd | starts | CTFd/config.py:295 | no | CTFd/config.py:295 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| EMAIL_CONFIRMATION_REQUIRE_INTERACTION | Asks for a click before an address is confirmed. | no | ctfd | starts | CTFd/config.py:297 | no | CTFd/config.py:297 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| EXTRA_CONFIGS_FORCE_TYPES | Types of the extra keys. | no | ctfd | starts | CTFd/config.py:299 | no | CTFd/config.py:299 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| SQLALCHEMY_MAX_OVERFLOW | Extra connections of the pool. | no | ctfd | starts | CTFd/config.py:308 | no | CTFd/config.py:308 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| SQLALCHEMY_POOL_PRE_PING | Tests a connection before its use. | no | ctfd | starts | CTFd/config.py:309 | no | CTFd/config.py:309 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| OAUTH_CLIENT_ID | Client id of the OAuth sign-in. | no | ctfd | starts | CTFd/config.py:313 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | sign-in with MajorLeagueCyber |
| OAUTH_CLIENT_SECRET | Client secret of the OAuth sign-in. | yes | ctfd | starts | CTFd/config.py:314 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | sign-in with MajorLeagueCyber |
| GITHUB_CLIENT_ID | Client id of the GitHub device login. | no | ctfd | starts | CTFd/config.py:317 | no | CTFd/utils/git/github.py:22 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| GITHUB_URL | Address of a GitHub Enterprise server. | no | ctfd | starts | CTFd/config.py:318 | no | CTFd/utils/git/github.py:13 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| GITLAB_CLIENT_ID | Client id of the GitLab device login. | no | ctfd | starts | CTFd/config.py:319 | no | CTFd/utils/git/gitlab.py:18 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| GITLAB_URL | Address of a self-hosted GitLab. | no | ctfd | starts | CTFd/config.py:320 | no | CTFd/utils/git/gitlab.py:12 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| PRESET_ADMIN_NAME | Name of the preset administrator. | no | ctfd | starts | CTFd/config.py:323 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | preset administrator |
| PRESET_ADMIN_EMAIL | E-mail of the preset administrator. | no | ctfd | starts | CTFd/config.py:324 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | preset administrator |
| PRESET_ADMIN_PASSWORD | Password of the preset administrator. | yes | ctfd | starts | CTFd/config.py:325 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | preset administrator |
| PRESET_ADMIN_TOKEN | Access token of the preset administrator. | yes | ctfd | starts | CTFd/config.py:326 | no |  | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` | API token of the preset administrator |
| PRESET_CONFIGS | JSON of settings that win over the database. | no | ctfd | starts | CTFd/config.py:327 | no | CTFd/config.py:335 | `[{"where": "env file", "at": "CTFd/config.ini", "how": "literal"}]` |  |
| TESTING_DATABASE_URL | Address of the test database, with its password. | yes | ctfd | tests | CTFd/config.py:348 | no | CTFd/config.py:348 | `[{"where": "ci", "at": ".github/workflows/sqlite.yml:40", "how": "literal"}, {"where": "ci", "at": ".github/workflows/mysql.yml:52", "how": "literal"}, {"where": "ci", "at": ".github/workflows/mysql8.yml:52", "how": "literal"}, {"where": "ci", "at": ".github/workflows/mariadb.yml:52", "how": "literal"}, {"where": "ci", "at": ".github/workflows/postgres.yml:59", "how": "literal"}, {"where": "ci", "at": ".github/workflows/lint.yml:38", "how": "literal"}]` |  |
| TESTING_MAIL_SERVER | Mail server of the tests. | no | ctfd | tests | CTFd/config.py:349 | no |  |  |  |
| WORKERS | Number of gunicorn workers. | no | ctfd | starts | docker-entrypoint.sh:4 | no | docker-entrypoint.sh:4 | `[{"where": "compose", "at": "docker-compose.yml:11", "how": "literal"}]` |  |
| WORKER_CLASS | Class of the gunicorn workers. | no | ctfd | starts | docker-entrypoint.sh:5 | no | docker-entrypoint.sh:5 |  |  |
| ACCESS_LOG | Access log of gunicorn. | no | ctfd | starts | docker-entrypoint.sh:6 | no | docker-entrypoint.sh:6 | `[{"where": "compose", "at": "docker-compose.yml:13", "how": "literal"}]` |  |
| ERROR_LOG | Error log of gunicorn. | no | ctfd | starts | docker-entrypoint.sh:7 | no | docker-entrypoint.sh:7 | `[{"where": "compose", "at": "docker-compose.yml:14", "how": "literal"}]` |  |
| WORKER_TEMP_DIR | Temporary folder of the gunicorn workers. | no | ctfd | starts | docker-entrypoint.sh:8 | no | docker-entrypoint.sh:8 |  |  |
| SKIP_DB_PING | Skips the wait for the database. | no | ctfd | starts | docker-entrypoint.sh:10 | no | docker-entrypoint.sh:10 |  |  |
| FLASK_ENV | Environment of Flask, read by the flask command. | no | ctfd | starts | .flaskenv | no |  | `[{"where": "env file", "at": ".flaskenv", "how": "literal"}]` |  |
| FLASK_RUN_PORT | Port of flask run. | no | ctfd | starts | .flaskenv | no |  | `[{"where": "env file", "at": ".flaskenv", "how": "literal"}]` |  |
| FLASK_RUN_FROM_CLI | Set by flask run; wsgi.py then leaves the standard library unpatched. | no | ctfd | starts | wsgi.py:4 | no |  |  |  |
| MARIADB_ROOT_PASSWORD | Root password of the database container. | yes |  | starts | docker-compose.yml:54 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:54", "how": "literal"}]` |  |
| MARIADB_USER | User the database container creates. | no |  | starts | docker-compose.yml:55 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:55", "how": "literal"}]` |  |
| MARIADB_PASSWORD | Password of that user. | yes |  | starts | docker-compose.yml:56 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:56", "how": "literal"}]` |  |
| MARIADB_DATABASE | Database the container creates. | no |  | starts | docker-compose.yml:57 | no |  | `[{"where": "compose", "at": "docker-compose.yml:57", "how": "literal"}]` |  |
| MARIADB_AUTO_UPGRADE | Upgrades the system tables of the container. | no |  | starts | docker-compose.yml:58 | no |  | `[{"where": "compose", "at": "docker-compose.yml:58", "how": "literal"}]` |  |
| MYSQL_ROOT_PASSWORD | Root password of the test database container. | yes |  | tests | .github/workflows/mysql.yml:20 | yes |  | `[{"where": "ci", "at": ".github/workflows/mysql.yml:20", "how": "literal"}, {"where": "ci", "at": ".github/workflows/mysql8.yml:20", "how": "literal"}, {"where": "ci", "at": ".github/workflows/mariadb.yml:20", "how": "literal"}]` |  |
| MYSQL_DATABASE | Database the MariaDB test container creates. | no |  | tests | .github/workflows/mariadb.yml:21 | no |  | `[{"where": "ci", "at": ".github/workflows/mariadb.yml:21", "how": "literal"}]` |  |
| POSTGRES_HOST_AUTH_METHOD | How the PostgreSQL test container authenticates. | no |  | tests | .github/workflows/postgres.yml:22 | no |  | `[{"where": "ci", "at": ".github/workflows/postgres.yml:22", "how": "literal"}]` |  |
| POSTGRES_DB | Database the PostgreSQL test container creates. | no |  | tests | .github/workflows/postgres.yml:23 | no |  | `[{"where": "ci", "at": ".github/workflows/postgres.yml:23", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the PostgreSQL test container. | yes |  | tests | .github/workflows/postgres.yml:24 | no |  | `[{"where": "ci", "at": ".github/workflows/postgres.yml:24", "how": "literal"}]` |  |
| DOCKERHUB_USERNAME | Account of Docker Hub, kept as a secret of the repository. | yes |  | release | .github/workflows/docker-build.yml:26 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build.yml:26", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Token of Docker Hub. | yes |  | release | .github/workflows/docker-build.yml:27 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build.yml:27", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token GitHub gives to the workflow, to push to its container registry. | yes |  | release | .github/workflows/docker-build.yml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build.yml:33", "how": "secret"}]` |  |
| IMAGE_NAME | Name of the image, the repository's name in lower case. | no |  | release | .github/workflows/docker-build.yml:41 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build.yml:16", "how": "reference"}]` |  |
| GITHUB_REPOSITORY | Name of the repository, given by GitHub Actions. | no |  | release | .github/workflows/docker-build.yml:16 | yes |  |  |  |
| CORE_THEME_DEPLOY_KEY | SSH key that pushes the core theme to its own repository. | yes |  | release | .github/workflows/mirror-core-theme.yml:19 | yes |  | `[{"where": "ci", "at": ".github/workflows/mirror-core-theme.yml:19", "how": "secret"}]` |  |
| DEBIAN_FRONTEND | Makes the package installation ask no question. | no |  | prepares | prepare.sh:3 | no |  | `[{"where": "script", "at": "prepare.sh:3", "how": "literal"}, {"where": "script", "at": "Vagrantfile:7", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ctfd | Login | form | <form method="post" | A player registers with a name, an e-mail and a password and signs in with them. | CTFd/themes/core/templates/login.html:26 | CTFd/auth.py:482 | `{"from": "registration", "at": "CTFd/auth.py:374"}` | Flag submission, Access token creation and use, Team creation and joining, Challenge rating |  |
| ctfd | Login | form | <form method="post" | The first administrator is the account a person writes in the setup form. | CTFd/themes/core/templates/login.html:26 | CTFd/auth.py:482 | `{"from": "registration", "at": "CTFd/views.py:198"}` | Challenge authoring, Competition configuration, Backup export |  |
| ctfd | Login | form | <form method="post" | The administrator of the server configuration, created at the first sign-in with its credentials. | CTFd/themes/core/templates/login.html:26 | CTFd/auth.py:455 | `{"from": "seed", "env": ["PRESET_ADMIN_NAME", "PRESET_ADMIN_EMAIL", "PRESET_ADMIN_PASSWORD"], "at": "CTFd/utils/security/auth.py:51"}` | Sign-in of the preset administrator, Challenge authoring |  |
| ctfd | Login | form | <form method="post" | The player the tests register through the form. | CTFd/themes/core/templates/login.html:26 | CTFd/auth.py:482 | `{"from": "fixture", "at": "tests/helpers.py:210", "user": "user"}` | tests of ctfd |  |
| ctfd | Login | form | <form method="post" | The administrator the tests create through the setup form. | CTFd/themes/core/templates/login.html:26 | CTFd/auth.py:482 | `{"from": "fixture", "at": "tests/helpers.py:173", "user": "admin"}` | tests of ctfd |  |
| ctfd | Login | form | <form method="post" | The players populate.py generates, with random names and one password written in the script. | CTFd/themes/core/templates/login.html:26 | CTFd/auth.py:482 | `{"from": "seed", "at": "populate.py:264"}` | Demo data population |  |
| ctfd | Login | external provider | auth.oauth_login | An account of MajorLeagueCyber, when the client id and secret are set. | CTFd/themes/core/templates/login.html:18 | CTFd/auth.py:573 | `{"from": "external", "env": ["OAUTH_CLIENT_ID", "OAUTH_CLIENT_SECRET"], "at": "CTFd/auth.py:606"}` | Sign-in with MajorLeagueCyber | MajorLeagueCyber |
| ctfd |  | token | "AccessToken" | A token a signed-in user creates in the settings, sent in the Authorization header of a JSON request. | CTFd/api/__init__.py:40 | CTFd/utils/security/auth.py:93 | `{"from": "registration", "at": "CTFd/api/v1/tokens.py:93"}` | Access token creation and use, Backup export |  |
| ctfd |  | token | "AccessToken" | The token of the preset administrator, from the server configuration. | CTFd/api/__init__.py:40 | CTFd/utils/security/auth.py:89 | `{"from": "seed", "env": ["PRESET_ADMIN_TOKEN"], "at": "CTFd/utils/security/auth.py:90"}` | Backup export |  |
| ctfd | Setup | external provider | startDeviceLogin(git.selecting) | The device login of GitHub, to link a challenge repository. | CTFd/themes/core/templates/setup.html:382 | CTFd/git.py:146 | `{"from": "external", "env": ["GITHUB_CLIENT_ID"], "at": "CTFd/git.py:150"}` | Challenge repository connection | GitHub |
| ctfd | Setup | external provider | startDeviceLogin(git.selecting) | The device login of GitLab, to link a challenge repository. | CTFd/themes/core/templates/setup.html:382 | CTFd/git.py:146 | `{"from": "external", "env": ["GITLAB_CLIENT_ID"], "at": "CTFd/git.py:150"}` | Challenge repository connection | GitLab |
| ctfd | Setup | token | tokenLogin(git.selecting) | A personal access token of GitHub, or of GitLab, pasted instead of the device login; the config page of the admin panel offers the same. | CTFd/themes/core/templates/setup.html:392 | CTFd/git.py:168 | `{"from": "external", "at": "CTFd/git.py:169"}` | Challenge repository connection | GitHub |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| which API route each CTFd.pages.* call of the core theme reaches, from the sources alone | they are functions of the dependency @ctfdio/ctfd-js, whose source is outside the repository: the arrows cite the call, and the paths are written only in the committed minified bundle CTFd/themes/core/static/assets/index.0eace8c9.js, as is the EventSource of the core theme |
| the caller of GET and POST /setup/integrations in the current theme | only the old theme's setup script opens it (CTFd/themes/core-deprecated/assets/js/pages/setup.js); the current interface stores the MajorLeagueCyber keys as settings of Admin Config |
| the Jinja templates babel.cfg extracts messages from | babel.cfg names CTFd/themes/core-beta/templates, a folder that does not exist: the theme is in CTFd/themes/core |
| where a push of the core theme mirror comes from | mirror-core-theme.yml runs on the branch main, the other workflows on master; the branches of the hosted repository are not in the checkout |
| whether a deployment uses Redis or the cache folder, MariaDB or another engine, S3 or the upload folder, SMTP or Mailgun | each is chosen by a key of config.ini or by an environment variable at run time; the compose file is the only declared deployment |
| the hosts a self-hosted GitHub Enterprise or GitLab instance and an S3-compatible endpoint would have | GITHUB_URL, GITLAB_URL and AWS_S3_ENDPOINT_URL are empty keys of config.ini |
| the calls a linked repository's pipeline makes back to the API with its token | the workflow text is a constant pushed to the repository (CTFd/utils/git/provider.py) and runs ctfcli, which is outside this project |
| how Crowdin and the repository exchange the catalogues | only the file mapping of crowdin.yml is in the repository; no workflow or command calls Crowdin |
| the old core theme (CTFd/themes/core-deprecated) as screens of its own | it renders the same routes as the core theme when chosen as ctf_theme; it has sources and built files but no package.json, so it is kept as a member of the Competition site |
| pages a plugin adds | the three bundled plugins add only asset routes; other plugins are folders dropped into CTFd/plugins at deployment |
| documentation, licence and repository settings (README.md, CHANGELOG.md, CONTRIBUTING.md, SECURITY.md, LICENSE, .github/FUNDING.yml, .github/ISSUE_TEMPLATE.md, .eslintrc.js, .flaskenv, setup.cfg, requirements.txt, uv.lock) | documentation, tooling configuration and generated dependency lists: no node owns them |

### Of the graph

| what | class |
| --- | --- |
| the 34 calls of the core theme through CTFd.pages.* name a function of the npm package @ctfdio/ctfd-js: the method and the path are not in the theme's source, only in the committed minified bundle CTFd/themes/core/static/assets/index.0eace8c9.js (line 3), which url_at cites | client_in_dependency |
| callers not enumerated: 13 of the 36 url_for of the core templates and 62 of the 79 of the admin templates (links of table rows, pagination, assets and logos); the forms and links that open a page or start an action are joined | not_enumerated |
| the old theme CTFd/themes/core-deprecated (no package.json) is not enumerated: 62 url_for in its templates and 24 lines that call the API in its scripts reach the same routes as the core theme; only its setup script opens /setup/integrations | not_enumerated |
| actions: 65 of the controls are written; the rest is not enumerated (the templates hold 66 + 99 buttons and 18 + 48 forms, the Vue components 50 @click or @submit, the admin scripts 134 jQuery handlers, which also cover dialogs and bulk selections) | not_enumerated |
| the routes of CTFd/themes/admin/assets/js/challenges (challenge.js, new.js, tags.js) are not joined: no file imports these three scripts and vite does not list them | dead_code |
| CTFd/themes/admin/assets/js/compat/api.js is a generated client with one function per API operation, 3,619 lines; only the functions a page calls are joined, and each join cites the function's line | generated_client |
| API handlers are methods of Resource classes and their path is the namespace prefix of CTFd/api/__init__.py:56 to 79 plus the decorator's text, so the decorator's line holds only the second part | path_in_two_places |
| routes that no decorator of the project writes: flask-restx registers /api/v1/swagger.json and, when SWAGGER_UI is on, its page; Flask registers /static/<path:filename>; serve.py --profile adds those of flask_profiler and of the debug toolbar | framework_route |
| routes of plugins outside the repository: every folder put in CTFd/plugins may add its own | runtime_plugin |
| routes joined to no caller of the project: GET /setup/integrations in the current theme, GET /healthcheck, GET /debug, GET /robots.txt and the API reads no page uses (for example GET /api/v1/configs, GET /api/v1/unlocks, GET /api/v1/modules); they serve access-token clients, probes and plugins | external_caller |
| which database, cache, mail provider and upload store a deployment uses: each is chosen by a key read at start | address_from_environment |
| the values of CTFd/config.ini and .flaskenv were not read: config lists the 22 of the 80 keys of the ini file that choose a service or a behaviour, commands.json has them all | not_enumerated |
| the version is written twice and differs: 3.8.6 in pyproject.toml:3, 3.8.9 in CTFd/__init__.py:36, which the program uses | version_mismatch |
| babel.cfg:2 extracts the templates of CTFd/themes/core-beta, a folder that does not exist (the package is called core-beta, its folder is core) | stale_path |
| the store lists name the functions that write or read a table directly; reads through relationships of the models and through marshmallow schemas are not enumerated | not_enumerated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| admin | The admin theme has no test. | No test file and no test script; the pytest suite opens its pages through the server. | no_tests |
| core-beta | The core theme has no test. | No test file and no test script; the pytest suite opens its pages through the server. | no_tests |
| ctfd | No test drives the Competition site in a browser. | The suite uses Flask's test client, which runs no script. | no_ui_tests |
| ctfd | No test drives the Admin Panel in a browser. | The suite uses Flask's test client, which runs no script. | no_ui_tests |
| admin | The admin theme is not started. | Its scripts build files that the server serves; dev is a build in watch mode. | not_started |
| core-beta | The core theme is not started. | Its scripts build files that the server serves; dev is a build in watch mode. | not_started |
| admin | No debug command. | The module is not started. | no_debug |
| core-beta | No debug command. | The module is not started. | no_debug |
| ctfd | The port of flask run. | It is the value of FLASK_RUN_PORT in .flaskenv, whose values were not read. | port_not_declared |
| ctfd | CTFd/config.ini is a tracked file of values: its 80 names were read, its values were not. | The code takes the environment variable of the same name only where the file's value is empty (CTFd/config.py:18); which keys are empty was not read. The brief's grep finds no name there, because a space precedes the equals sign: the same grep with an optional space was used. | environment_file |
| ctfd | .flaskenv is a tracked file of values: its 2 names were read, its values were not. | The flask command loads it. | environment_file |
| ctfd | docker-compose.yml:9, 54 and 56 write the passwords of the database. | The compose file takes them from no variable. | secret_in_source |
| ctfd | .github/workflows/mysql.yml:20 and 52, mysql8.yml:20 and 52, mariadb.yml:20 and 52, postgres.yml:24 and 59, lint.yml:38 write the passwords or addresses of the test databases. | The workflows take them from no secret. | secret_in_source |
| ctfd | The test workflows write an AWS access key and a secret key (sqlite.yml:38 and 39, and the same lines of the other four). | They are example values, for a simulated S3. | secret_in_source |
| ctfd | Vagrantfile:29, 30, 32 and 40 write the passwords of the virtual machine's database. | The file takes them from no variable. | secret_in_source |
| ctfd | CTFd/config.py:344 writes the signing key of the tests. | TestingConfig sets it as a literal. | secret_in_source |
| ctfd | populate.py:238 and 264 and tests/helpers.py write the passwords of generated accounts. | They are literals of scripts for test data. | secret_in_source |
| ctfd | Makefile: lint, format, requirements, coverage, shell, translations-init, translations-extract, translations-update, translations-lint. Workflows: uv lock --check, uv run make lint, hadolint, docker compose config, uv run make translations-lint, make requirements, git subtree push, docker/build-push-action. Command line: get_config, set_config, build jsenums, export_ctf, import_ctf, import.py, export.py, manage.py shell. Vagrantfile: installation of tmux, MariaDB and Docker. | Lint, format, documentation, data and release commands. | other_kind |
| admin | Scripts lint and format. | Lint and format. | other_kind |
| core-beta | Scripts lint and format, also in the two workflows of the mirrored repository. | Lint and format. | other_kind |
| ctfd | The sign-in with MajorLeagueCyber needs a registered event and an account there. | The client id and secret have no default, and the tests answer in its place (tests/helpers.py:265). | external_account_required |
| ctfd | The challenge repository connection needs an account of GitHub or GitLab. | The device login and the personal token are checked by the provider. | external_account_required |
| ctfd | The migration of the catalogues to and from Crowdin. | crowdin.yml holds only the mapping of the files. | outside_repository |
| ctfd | Whether the build of the image is a command: docker-compose.yml:3 has build: . and the release workflow uses an action. | No file writes the words of a docker build. | not_established |
| ctfd | Keys the code reads from the application configuration and no file declares: OAUTH_AUTHORIZATION_ENDPOINT, OAUTH_TOKEN_ENDPOINT, OAUTH_API_ENDPOINT, GEOIP_DATABASE_PATH, MAX_CONTENT_LENGTH. | They can be set only as names of the section extra of config.ini (CTFd/config.py:360), not through the environment. | not_established |
