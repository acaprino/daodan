# Microblog (`microblog`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-microblog/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/miguelgrinberg/microblog |
| commit | a975ef64864354867c88e0ed3a17ba7d17dca752 |
| licence | MIT |
| why | one Flask app with blueprints, a database through an ORM, a job queue with its worker, mail, a search engine and a translation API |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 73 |
| flows | 46 |
| flow steps | 240 |
| modules | 1 |
| entry points | 127 |
| routes joined to callers | 70 |
| external calls | 19 |
| stores | 14 |
| declared commands | 16 |
| proposed commands | 3 |
| environment variables | 14 |
| of which secret | 6 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Microblog | altro |  |  |  | The whole system: a microblogging site with a REST API, a background worker, its database and its deployment files. | . | `[{"at": "microblog.py:6", "has": "app = create_app()"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who is not signed in. |  | `[{"at": "app/templates/base.html:41", "has": "current_user.is_anonymous"}]` | app/auth/routes.py:39, app/templates/base.html:41 |  |  |  |  |  |
| Registered user | attore | external |  |  | A person with an account, signed in to the site. |  | `[{"at": "app/main/routes.py:27", "has": "@login_required"}]` | app/main/routes.py:27 |  |  |  |  |  |
| Administrator | attore | external |  |  | The person who receives the failure e-mails. |  | `[{"at": "app/__init__.py:73", "has": "app.config['ADMINS']"}]` | app/__init__.py:73, config.py:20 |  |  |  |  |  |
| Developer | attore | external |  |  | The person who runs the command line, translates, builds and deploys. |  | `[{"at": "app/cli.py:10", "has": "Translation and localization commands"}]` | app/cli.py:8, microblog.py:9 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the pages and runs the inline script of the base page. |  | `[{"at": "app/templates/base.html:5", "has": "width=device-width"}]` | app/templates/base.html:5 |  |  |  |  |  |
| Ubuntu server | dispositivo | external |  |  | The Ubuntu machine whose paths Nginx and Supervisor name; the Vagrantfile describes a virtual one of the same kind. |  | `[{"at": "deployment/supervisor/microblog.conf:3", "has": "/home/ubuntu/microblog"}, {"at": "Vagrantfile:2", "has": "ubuntu/jammy64"}]` | deployment/supervisor/microblog.conf:3, deployment/nginx/microblog:34, Vagrantfile:2 |  |  |  |  |  |
| API client | applicazione | external |  |  | Any program that calls the REST API; none is in the repository. |  | `[{"at": "app/api/tokens.py:6", "has": "/tokens"}]` | app/api/tokens.py:6, app/api/users.py:16 | piattaforma di integrazione | program of others that uses the REST API | HTTP requests with basic or bearer credentials |  |  |
| Microsoft Translator | servizio o API | external |  |  | Translates the text of a post into the language of the reader. |  | `[{"at": "app/translate.py:15", "has": "api.cognitive.microsofttranslator.com"}]` | app/translate.py:15 | provider | translation of posts | API calls with a subscription key |  |  |
| Gravatar | servizio o API | external |  |  | Serves the avatar of a user from the digest of the e-mail address. |  | `[{"at": "app/models.py:142", "has": "www.gravatar.com/avatar"}]` | app/models.py:142 | provider | avatar images of the users | image addresses built by the server and loaded by the browser | gravatar |  |
| jsDelivr | servizio o API | external |  |  | The content delivery network the pages load Bootstrap from. |  | `[{"at": "app/templates/base.html:12", "has": "cdn.jsdelivr.net"}]` | app/templates/base.html:12, app/templates/base.html:91 | provider | delivery of the Bootstrap style sheet and script | files loaded by the browser |  |  |
| SMTP mail server | servizio o API | external |  |  | The mail server named by MAIL_SERVER: it carries reset links, post archives and failure reports. |  | `[{"at": "config.py:15", "has": "MAIL_SERVER"}]` | config.py:15, app/email.py:9, app/__init__.py:70 | provider | outgoing e-mail | mail protocol |  |  |
| Redis | database | external |  |  | Holds the microblog-tasks queue and the progress of each job. |  | `[{"at": "app/__init__.py:43", "has": "Redis.from_url"}]` | app/__init__.py:43, config.py:24, requirements.txt:43 | provider | store of the task queue and of the job metadata | Redis protocol through RQ | redis |  |
| Elasticsearch | database | external |  |  | Holds the post index; search is off when ELASTICSEARCH_URL is not set. |  | `[{"at": "app/__init__.py:41", "has": "Elasticsearch("}]` | app/__init__.py:41, config.py:23, requirements.txt:13 | provider | full-text search of the posts | API calls of its Python client | elasticsearch |  |
| Postgres | database | external |  |  | One of the servers the database can sit on. |  | `[{"at": "config.py:12", "has": "postgresql://"}, {"at": "requirements.txt:37", "has": "psycopg2-binary"}]` | config.py:12, requirements.txt:37 | provider | host of the database where DATABASE_URL names it | SQL connection through SQLAlchemy | postgresql |  |
| Mysql | database | external |  |  | One of the servers the database can sit on: the container image installs its driver. |  | `[{"at": "Dockerfile:5", "has": "pymysql"}]` | Dockerfile:5 | provider | host of the database where DATABASE_URL names it | SQL connection through SQLAlchemy and PyMySQL | mysql |  |
| PyPI | servizio o API | external |  |  | The package index pip installs the requirements from. |  | `[{"at": "Dockerfile:4", "has": "pip install -r requirements.txt"}]` | Dockerfile:4 | provider | source of the Python packages | download by pip while the image is built |  |  |
| Docker Hub | servizio o API | external |  |  | The registry the python:slim image is taken from. |  | `[{"at": "Dockerfile:1", "has": "python:slim"}]` | Dockerfile:1 | provider | source of the base image | image download while the image is built | docker-hub |  |
| Web app | applicazione |  | Microblog | Browser, Ubuntu server | The Flask site people open: its pages, its routes and the logic behind them. | app/__init__.py, app/main, app/auth, app/errors, app/templates, app/static, app/translations, app/email.py, app/search.py, app/translate.py, microblog.py, config.py | `[{"at": "app/__init__.py:53", "has": "register_blueprint(main_bp)"}]` |  |  |  |  |  |  |
| REST API | servizio o API |  | Microblog | Ubuntu server | The JSON API under /api, served by the same Flask process as the site. | app/api | `[{"at": "app/__init__.py:59", "has": "url_prefix='/api'"}]` |  |  |  |  |  |  |
| Task worker | coda |  | Microblog | Ubuntu server | The RQ process that consumes the microblog-tasks queue. | app/tasks.py | `[{"at": "Procfile:2", "has": "rq worker microblog-tasks"}]` |  |  |  |  |  |  |
| Task queue | coda |  | Microblog | Redis | The RQ queue named microblog-tasks, where the site leaves the jobs. | app/models.py::User.launch_task, store:redis/microblog-tasks | `[{"at": "app/__init__.py:44", "has": "rq.Queue('microblog-tasks'"}]` |  |  |  |  |  |  |
| Database | database |  | Microblog | Database file, Postgres, Mysql | The relational database: a SQLite file by default, the server of DATABASE_URL otherwise. | app/models.py, migrations | `[{"at": "config.py:11", "has": "SQLALCHEMY_DATABASE_URI"}]` |  |  |  |  |  |  |
| Command line | funzionalità |  | Microblog |  | The flask commands of the project: the translate group and the objects of flask shell. | app/cli.py, babel.cfg, microblog.py::make_shell_context | `[{"at": "app/cli.py:5", "has": "Blueprint('cli'"}]` |  |  |  |  |  |  |
| Nginx proxy | gateway |  | Microblog | Ubuntu server | The Nginx site: sends HTTP to HTTPS, serves the static files and forwards the rest to Gunicorn on port 8000. | deployment/nginx | `[{"at": "deployment/nginx/microblog:25", "has": "proxy_pass"}]` |  |  |  |  |  |  |
| Supervisor processes | altro |  | Microblog | Ubuntu server | The Supervisor configuration that keeps the site and the worker running. | deployment/supervisor | `[{"at": "deployment/supervisor/microblog.conf:1", "has": "[program:microblog]"}]` |  |  |  |  |  |  |
| Procfile | altro |  | Microblog |  | The web and worker processes declared for a platform that reads a Procfile. | Procfile | `[{"at": "Procfile:1", "has": "web:"}]` |  |  |  |  |  |  |
| Container image | altro |  | Microblog |  | The Docker image of the site and the script that boots it. | Dockerfile, boot.sh | `[{"at": "Dockerfile:16", "has": "./boot.sh"}]` |  |  |  |  |  |  |
| Vagrant machine | altro |  | Microblog |  | The virtual Ubuntu machine declared for Vagrant on VirtualBox. | Vagrantfile | `[{"at": "Vagrantfile:2", "has": "config.vm.box"}]` |  |  |  |  |  |  |
| Page frame | schermata |  | Web app | Browser | What every page carries: navigation bar, search box, unread badge, tasks in progress, flashed messages, form macros and the inline script. | app/templates/base.html, app/templates/bootstrap_wtf.html | `[{"at": "app/templates/base.html:18", "has": "navbar"}]` |  |  |  |  |  |  |
| Sign In | schermata |  | Web app | Browser | The sign-in form, with the links to register and to reset the password. | app/templates/auth/login.html | `[{"at": "app/templates/auth/login.html:5", "has": "Sign In"}]` |  |  |  |  |  |  |
| Register | schermata |  | Web app | Browser | The registration form. | app/templates/auth/register.html | `[{"at": "app/templates/auth/register.html:5", "has": "Register"}]` |  |  |  |  |  |  |
| Reset Password | schermata |  | Web app | Browser | The form that asks for a reset link by e-mail address. | app/templates/auth/reset_password_request.html | `[{"at": "app/templates/auth/reset_password_request.html:5", "has": "Reset Password"}]` |  |  |  |  |  |  |
| Reset Your Password | schermata |  | Web app | Browser | The form opened by the reset link, where the new password is written. | app/templates/auth/reset_password.html | `[{"at": "app/templates/auth/reset_password.html:5", "has": "Reset Your Password"}]` |  |  |  |  |  |  |
| Home | schermata |  | Web app | Browser | The form for a new post and the posts of the user and of who the user follows. | app/templates/index.html, app/main/forms.py::PostForm | `[{"at": "app/main/routes.py:49", "has": "title=_('Home')"}]` |  |  |  |  |  |  |
| Explore | schermata |  | Web app | Browser | The posts of everyone, newest first: the Home template without the form. | app/templates/index.html, app/main/routes.py::explore | `[{"at": "app/main/routes.py:66", "has": "title=_('Explore')"}]` |  |  |  |  |  |  |
| Post card | schermata |  | Web app | Browser | One post, or one private message, as every list shows it: avatar, author, time, text and the Translate link. | app/templates/_post.html | `[{"at": "app/templates/_post.html:17", "has": "post.body"}]` |  |  |  |  |  |  |
| Profile | schermata |  | Web app | Browser | The page of a user: avatar, counts, posts and the links to edit, export, follow, unfollow or write a message. | app/templates/user.html | `[{"at": "app/templates/user.html:8", "has": "user.username"}]` |  |  |  |  |  |  |
| Profile popup | schermata |  | Web app | Browser | The preview of a user shown when the pointer rests on a name. | app/templates/user_popup.html | `[{"at": "app/templates/user_popup.html:3", "has": "user.username"}]` |  |  |  |  |  |  |
| Edit Profile | schermata |  | Web app | Browser | The form for the username and the About me text. | app/templates/edit_profile.html | `[{"at": "app/templates/edit_profile.html:5", "has": "Edit Profile"}]` |  |  |  |  |  |  |
| Search Results | schermata |  | Web app | Browser | The posts that match the search text. | app/templates/search.html | `[{"at": "app/templates/search.html:4", "has": "Search Results"}]` |  |  |  |  |  |  |
| Send Message | schermata |  | Web app | Browser | The form for a private message to one user. | app/templates/send_message.html | `[{"at": "app/templates/send_message.html:5", "has": "Send Message to"}]` |  |  |  |  |  |  |
| Messages | schermata |  | Web app | Browser | The private messages received, newest first. | app/templates/messages.html | `[{"at": "app/templates/messages.html:4", "has": "Messages"}]` |  |  |  |  |  |  |
| Error pages | schermata |  | Web app | Browser | The Not Found page and the page of an unexpected error. | app/templates/errors | `[{"at": "app/templates/errors/404.html:4", "has": "Not Found"}, {"at": "app/templates/errors/500.html:4", "has": "An unexpected error has occurred"}]` |  |  |  |  |  |  |
| Authentication routes | servizio o API |  | Web app |  | Sign-in, sign-out, registration and password reset. | app/auth/routes.py, app/auth/forms.py | `[{"at": "app/auth/routes.py:14", "has": "/login"}]` |  |  |  |  |  | GET /auth/login, POST /auth/login, GET /auth/logout, GET /auth/register, POST /auth/register, GET /auth/reset_password_request, POST /auth/reset_password_request, GET /auth/reset_password/<token>, POST /auth/reset_password/<token> |
| Post routes | servizio o API |  | Web app |  | The lists of posts, the publication of a post and the search. | app/main/routes.py::index, app/main/routes.py::explore, app/main/routes.py::search, app/main/forms.py::PostForm, app/main/forms.py::SearchForm | `[{"at": "app/main/routes.py:25", "has": "@bp.route('/'"}]` |  |  |  |  |  | GET /, POST /, GET /index, POST /index, GET /explore, GET /search |
| Translation route | servizio o API |  | Web app |  | Translates a text through Microsoft Translator for the script of the page. | app/main/routes.py::translate_text, app/translate.py | `[{"at": "app/main/routes.py:156", "has": "/translate"}]` |  |  |  |  |  | POST /translate |
| Profile routes | servizio o API |  | Web app |  | Profile pages, profile changes, follow and unfollow. | app/main/routes.py::user, app/main/routes.py::user_popup, app/main/routes.py::edit_profile, app/main/routes.py::follow, app/main/routes.py::unfollow, app/main/forms.py::EditProfileForm, app/main/forms.py::EmptyForm | `[{"at": "app/main/routes.py:71", "has": "/user/<username>"}]` |  |  |  |  |  | GET /user/<username>, GET /user/<username>/popup, GET /edit_profile, POST /edit_profile, POST /follow/<username>, POST /unfollow/<username> |
| Message routes | servizio o API |  | Web app |  | Sending and reading private messages. | app/main/routes.py::send_message, app/main/routes.py::messages, app/main/forms.py::MessageForm | `[{"at": "app/main/routes.py:181", "has": "/send_message/<recipient>"}]` |  |  |  |  |  | GET /send_message/<recipient>, POST /send_message/<recipient>, GET /messages |
| Notification route | servizio o API |  | Web app |  | Gives the page the notifications newer than a timestamp. | app/main/routes.py::notifications | `[{"at": "app/main/routes.py:230", "has": "/notifications"}]` |  |  |  |  |  | GET /notifications |
| Posts export route | servizio o API |  | Web app |  | Starts the export of the posts of the user, one at a time. | app/main/routes.py::export_posts | `[{"at": "app/main/routes.py:219", "has": "/export_posts"}]` |  |  |  |  |  | GET /export_posts |
| Login manager | autenticazione |  | Web app |  | Flask-Login: recognises the signed-in user and sends the others to the sign-in page. | app/models.py::load_user, app/__init__.py::login | `[{"at": "app/__init__.py:24", "has": "login.login_view"}]` |  |  |  |  |  |  |
| Session | entità |  | Web app | Browser | The signed cookies that say who is signed in, kept by the browser. | app/models.py::load_user, store:cookies/session | `[{"at": "app/auth/routes.py:25", "has": "login_user"}]` |  |  |  |  |  |  |
| Request preparation | funzionalità |  | Web app |  | What runs before every request: the time of the last visit, the search form and the locale. | app/main/routes.py::before_request | `[{"at": "app/main/routes.py:16", "has": "before_app_request"}]` |  |  |  |  |  |  |
| E-mail sending | funzionalità |  | Web app |  | Builds and sends the e-mails, in a thread or at once. | app/email.py, app/auth/email.py, app/templates/email | `[{"at": "app/email.py:12", "has": "def send_email"}]` |  |  |  |  |  |  |
| Search index | funzionalità |  | Web app |  | Keeps the search index in step with the committed posts and queries it. | app/search.py, app/models.py::SearchableMixin | `[{"at": "app/models.py:60", "has": "after_commit"}]` |  |  |  |  |  |  |
| Error handlers | funzionalità |  | Web app |  | Answers a missing page or a failure with a page, or with JSON where the client prefers it. | app/errors | `[{"at": "app/errors/handlers.py:19", "has": "app_errorhandler(500)"}]` |  |  |  |  |  |  |
| Application log | funzionalità |  | Web app |  | The log handlers set up outside debug and tests: e-mail for errors, file or standard output for the rest. | app/__init__.py::create_app | `[{"at": "app/__init__.py:70", "has": "SMTPHandler"}]` |  |  |  |  |  |  |
| Log files | filesystem |  | Web app |  | logs/microblog.log and its ten backups, written when LOG_TO_STDOUT is not set. | app/__init__.py::create_app | `[{"at": "app/__init__.py:85", "has": "logs/microblog.log"}]` |  |  |  |  |  |  |
| Translation catalogues | filesystem |  | Web app |  | The message catalogues of the interface: the Spanish source in the repository, its compiled form written by a command. | app/translations | `[{"at": "app/cli.py:39", "has": "app/translations"}]` |  |  |  |  |  |  |
| API authentication | autenticazione |  | REST API |  | Checks basic credentials for a new token and bearer tokens for the rest. | app/api/auth.py | `[{"at": "app/api/auth.py:7", "has": "HTTPBasicAuth"}]` |  |  |  |  |  |  |
| Token endpoints | servizio o API |  | REST API |  | Issues and revokes the access token of a user. | app/api/tokens.py | `[{"at": "app/api/tokens.py:6", "has": "/tokens"}]` |  |  |  |  |  | POST /api/tokens, DELETE /api/tokens |
| User endpoints | servizio o API |  | REST API |  | Reads, creates and changes users, with their followers and who they follow. | app/api/users.py, app/models.py::PaginatedAPIMixin | `[{"at": "app/api/users.py:10", "has": "/users/<int:id>"}]` |  |  |  |  |  | GET /api/users/<int:id>, GET /api/users, GET /api/users/<int:id>/followers, GET /api/users/<int:id>/following, POST /api/users, PUT /api/users/<int:id> |
| API errors | funzionalità |  | REST API |  | The JSON form of an error, for the API and for the error handlers of the site. | app/api/errors.py | `[{"at": "app/api/errors.py:17", "has": "errorhandler(HTTPException)"}]` |  |  |  |  |  |  |
| Posts export job | coda |  | Task worker |  | Collects the posts of a user, reports its progress and e-mails the archive. | app/tasks.py::export_posts, app/tasks.py::_set_task_progress | `[{"at": "app/tasks.py:28", "has": "def export_posts"}]` |  |  |  |  |  |  |
| Database file | filesystem |  | Database |  | app.db, the SQLite file used when DATABASE_URL is not set. | config.py::Config | `[{"at": "config.py:13", "has": "app.db"}]` |  |  |  |  |  |  |
| Schema migrations | funzionalità |  | Database |  | The nine Alembic migrations that build the tables. | migrations | `[{"at": "migrations/env.py:80", "has": "context.run_migrations"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account: name, e-mail, password hash, About me, last visit, last reading of messages and API token. | app/models.py::User, store:database/user | `[{"at": "app/models.py:98", "has": "class User"}]` |  |  |  |  |  |  |
| Follow | entità |  | Database | Database | Who follows whom. | app/models.py::followers, store:database/followers | `[{"at": "app/models.py:89", "has": "followers"}]` |  |  |  |  |  |  |
| Post | entità |  | Database | Database, Elasticsearch | A post of at most 140 characters with its detected language, copied in the search index. | app/models.py::Post, store:database/post, store:elasticsearch/post | `[{"at": "app/models.py:287", "has": "class Post"}]` |  |  |  |  |  |  |
| Message | entità |  | Database | Database | A private message from one user to another. | app/models.py::Message, store:database/message | `[{"at": "app/models.py:303", "has": "class Message"}]` |  |  |  |  |  |  |
| Notification | entità |  | Database | Database | The latest value of a thing the page must show: unread messages or progress of a task. | app/models.py::Notification, store:database/notification | `[{"at": "app/models.py:324", "has": "class Notification"}]` |  |  |  |  |  |  |
| Task | entità |  | Database | Database | A background job asked by a user and whether it is complete. | app/models.py::Task, store:database/task | `[{"at": "app/models.py:338", "has": "class Task"}]` |  |  |  |  |  |  |

## 4. Flows

### Account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Register, Authentication routes, User, Sign In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Register | Register button |

**Effects**

| node | what |
| --- | --- |
| User | the new account is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign In | click on Click to Register! | attiva | app/templates/auth/login.html:7 | Click to Register! |
| 2 | Sign In | Authentication routes | request of the registration form | chiama | app/templates/auth/login.html:7 | auth.register |
| 3 | Authentication routes | Register | empty registration form | trasferisce | app/auth/routes.py:51 | render_template('auth/register.html' |
| 4 | Visitor | Register | username, e-mail and password | attiva | app/templates/auth/register.html:6 | wtf.quick_form(form) |
| 5 | Register | Authentication routes | registration form | chiama | app/auth/routes.py:39 | /register |
| 6 | User | Authentication routes | whether the username and the e-mail are taken | legge | app/auth/forms.py:27 | sa.select(User) |
| 7 | Authentication routes | User | new user with the password hash | scrive | app/auth/routes.py:47 | db.session.add(user) |
| 8 | Authentication routes | Sign In | redirect with the confirmation | attiva | app/auth/routes.py:50 | url_for('auth.login') |

### Sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign In, Authentication routes, User, Session, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign In | Sign In button |

**Effects**

| node | what |
| --- | --- |
| Session | the user is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign In | username, password and Remember Me | attiva | app/templates/auth/login.html:6 | wtf.quick_form(form) |
| 2 | Sign In | Authentication routes | sign-in form | chiama | app/auth/routes.py:14 | /login |
| 3 | User | Authentication routes | user and password hash | legge | app/auth/routes.py:21 | sa.select(User) |
| 4 | Authentication routes | Session | signed-in user | scrive | app/auth/routes.py:25 | login_user(user |
| 5 | Authentication routes | Home | redirect, or to the page first asked for | attiva | app/auth/routes.py:28 | url_for('main.index') |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Registered user, Page frame, Authentication routes, Session, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page frame | Logout link |

**Effects**

| node | what |
| --- | --- |
| Session | nobody is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authentication routes | Home | redirect, which the access check turns into the sign-in form | attiva | app/auth/routes.py:36 | url_for('main.index') |
| 2 | Registered user | Page frame | click on Logout | attiva | app/templates/base.html:60 | auth.logout |
| 3 | Page frame | Authentication routes | sign-out request | chiama | app/auth/routes.py:33 | /logout |
| 4 | Authentication routes | Session | removal of the signed-in user | scrive | app/auth/routes.py:35 | logout_user() |

### Access check of a page

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Session, Login manager, User, Sign In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Login manager | a request of a page behind login_required |

**Effects**

| node | what |
| --- | --- |
| Sign In | a visitor is sent to the sign-in form |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session | Login manager | id of the signed-in user | legge | app/models.py:283 | def load_user(id) |
| 2 | User | Login manager | signed-in user | legge | app/models.py:284 | db.session.get(User |
| 3 | Login manager | Sign In | redirect of a visitor with the notice to log in | attiva | app/__init__.py:24 | login.login_view |

### Password reset request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign In, Reset Password, Authentication routes, User, E-mail sending, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset Password | Request Password Reset button |

**Effects**

| node | what |
| --- | --- |
| SMTP mail server | the reset link is sent, valid for ten minutes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign In | click on Click to Reset It | attiva | app/templates/auth/login.html:10 | Click to Reset It |
| 2 | Sign In | Authentication routes | request of the form | chiama | app/templates/auth/login.html:10 | auth.reset_password_request |
| 3 | Authentication routes | Reset Password | empty form | trasferisce | app/auth/routes.py:68 | auth/reset_password_request.html |
| 4 | Visitor | Reset Password | e-mail address | attiva | app/templates/auth/reset_password_request.html:6 | wtf.quick_form(form) |
| 5 | Reset Password | Authentication routes | e-mail address | chiama | app/auth/routes.py:55 | /reset_password_request |
| 6 | User | Authentication routes | user with that e-mail address | legge | app/auth/routes.py:62 | User.email |
| 7 | Authentication routes | E-mail sending | user who asked | chiama | app/auth/routes.py:64 | send_password_reset_email(user) |
| 8 | User | E-mail sending | signed reset token and address | legge | app/auth/email.py:7 | user.get_reset_password |
| 9 | E-mail sending | SMTP mail server | e-mail with the reset link | chiama | app/email.py:9 | mail.send(msg) |
| 10 | SMTP mail server | Visitor | e-mail with the reset link | trasferisce | app/auth/email.py:10 | recipients=[user.email] |

### Password change by reset link

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Reset Your Password, Authentication routes, User, Sign In |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset Your Password | Request Password Reset button of the page the e-mailed link opens |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Reset Your Password | new password | attiva | app/templates/auth/reset_password.html:6 | wtf.quick_form(form) |
| 2 | Reset Your Password | Authentication routes | reset token and new password | chiama | app/auth/routes.py:72 | /reset_password/<token> |
| 3 | User | Authentication routes | user the token names | legge | app/auth/routes.py:76 | User.verify_reset_password_token |
| 4 | Authentication routes | User | new password hash | scrive | app/auth/routes.py:81 | user.set_password( |
| 5 | Authentication routes | Sign In | redirect with the confirmation | attiva | app/auth/routes.py:84 | url_for('auth.login') |

### API token issue

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, Token endpoints, API authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token endpoints | POST /api/tokens |

**Effects**

| node | what |
| --- | --- |
| API client | the token is returned |
| User | the token is saved on the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Token endpoints | username and password | chiama | app/api/tokens.py:6 | /tokens |
| 2 | Token endpoints | API authentication | basic credentials | chiama | app/api/tokens.py:7 | @basic_auth.login_required |
| 3 | User | API authentication | user and password hash | legge | app/api/auth.py:13 | sa.select(User) |
| 4 | API authentication | Token endpoints | user whose credentials are right | trasferisce | app/api/auth.py:15 | return user |
| 5 | Token endpoints | User | token and its expiration | scrive | app/api/tokens.py:10 | db.session.commit() |
| 6 | Token endpoints | API client | token valid for one hour | trasferisce | app/api/tokens.py:11 | return {'token' |

### API token revocation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, Token endpoints, API authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token endpoints | DELETE /api/tokens |

**Effects**

| node | what |
| --- | --- |
| User | the token is expired |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Token endpoints | bearer token | chiama | app/api/tokens.py:14 | methods=['DELETE'] |
| 2 | Token endpoints | API authentication | bearer token | chiama | app/api/tokens.py:15 | @token_auth.login_required |
| 3 | User | API authentication | user who holds the token | legge | app/api/auth.py:25 | User.check_token |
| 4 | API authentication | Token endpoints | user who holds the token | trasferisce | app/api/auth.py:25 | return User.check_token |
| 5 | Token endpoints | User | expiration in the past | scrive | app/api/tokens.py:17 | revoke_token() |
| 6 | Token endpoints | API client | empty answer | trasferisce | app/api/tokens.py:19 | 204 |

### User lookup over the API

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | API client, User endpoints, API authentication, User, Follow, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User endpoints | GET /api/users/<int:id> |
| rotta | User endpoints | GET /api/users |
| rotta | User endpoints | GET /api/users/<int:id>/followers |
| rotta | User endpoints | GET /api/users/<int:id>/following |

**Effects**

| node | what |
| --- | --- |
| API client | the users are returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | User endpoints | user id or page, with the bearer token | chiama | app/api/users.py:10 | /users/<int:id> |
| 2 | User endpoints | API authentication | bearer token | chiama | app/api/users.py:11 | @token_auth.login_required |
| 3 | User | API authentication | user who holds the token | legge | app/api/auth.py:25 | User.check_token |
| 4 | API authentication | User endpoints | user who holds the token | trasferisce | app/api/auth.py:25 | return User.check_token |
| 5 | User | User endpoints | one user or a page of users | legge | app/api/users.py:13 | db.get_or_404(User, id) |
| 6 | Follow | User endpoints | followers and followed users | legge | app/api/users.py:31 | user.followers.select() |
| 7 | Post | User endpoints | number of posts | legge | app/models.py:238 | self.posts_count() |
| 8 | User endpoints | API client | users as JSON with the links of the pages | trasferisce | app/api/users.py:21 | User.to_collection_dict |

### Account registration over the API

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, User endpoints, User, API errors |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User endpoints | POST /api/users |

**Effects**

| node | what |
| --- | --- |
| User | the new account is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | User endpoints | username, e-mail and password | chiama | app/api/users.py:45 | methods=['POST'] |
| 2 | User | User endpoints | whether the username and the e-mail are taken | legge | app/api/users.py:50 | sa.select(User) |
| 3 | User endpoints | API errors | reason of a refused request | chiama | app/api/users.py:52 | bad_request( |
| 4 | API errors | API client | error as JSON | trasferisce | app/api/errors.py:10 | return payload, status_code |
| 5 | User endpoints | User | new user with the password hash | scrive | app/api/users.py:58 | db.session.add(user) |
| 6 | User endpoints | API client | new user as JSON and its address | trasferisce | app/api/users.py:60 | 201 |

### Profile change over the API

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | API client, User endpoints, API authentication, User, API errors |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User endpoints | PUT /api/users/<int:id> |

**Effects**

| node | what |
| --- | --- |
| User | the user's own profile is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | User endpoints | username, e-mail or About me, with the bearer token | chiama | app/api/users.py:64 | methods=['PUT'] |
| 2 | User endpoints | API authentication | bearer token | chiama | app/api/users.py:65 | @token_auth.login_required |
| 3 | User | API authentication | user who holds the token | legge | app/api/auth.py:25 | User.check_token |
| 4 | API authentication | User endpoints | user who holds the token | trasferisce | app/api/users.py:67 | token_auth.current_user() |
| 5 | User | User endpoints | user to change and whether the new names are taken | legge | app/api/users.py:69 | db.get_or_404(User, id) |
| 6 | User endpoints | API errors | reason of a refused request | chiama | app/api/users.py:74 | bad_request( |
| 7 | API errors | API client | error as JSON | trasferisce | app/api/errors.py:10 | return payload, status_code |
| 8 | User endpoints | User | changed fields | scrive | app/api/users.py:79 | user.from_dict(data |
| 9 | User endpoints | API client | changed user as JSON | trasferisce | app/api/users.py:81 | user.to_dict() |

### Post publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Home, Post routes, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | Submit button of the post form |

**Effects**

| node | what |
| --- | --- |
| Post | the post is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Home | text of the post | attiva | app/templates/index.html:7 | wtf.quick_form(form) |
| 2 | Home | Post routes | text of the post | chiama | app/main/routes.py:25 | methods=['GET', 'POST'] |
| 3 | Post routes | Post | post with its author and detected language | scrive | app/main/routes.py:37 | db.session.add(post) |
| 4 | Post routes | Home | redirect with the confirmation | attiva | app/main/routes.py:40 | url_for('main.index') |

### Home timeline

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Page frame, Post routes, Post, Follow, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page frame | Home link |
| rotta | Post routes | GET / |
| rotta | Post routes | GET /index |

**Effects**

| node | what |
| --- | --- |
| Home | the posts are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Page frame | click on Home | attiva | app/templates/base.html:27 | main.index |
| 2 | Page frame | Post routes | page number | chiama | app/main/routes.py:25 | @bp.route('/' |
| 3 | Post | Post routes | own posts and posts of the followed users | legge | app/main/routes.py:42 | current_user.following_posts() |
| 4 | Follow | Post routes | who the user follows | legge | app/models.py:172 | Author.followers |
| 5 | Post routes | Home | page of posts | trasferisce | app/main/routes.py:49 | render_template('index.html' |

### Explore timeline

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Page frame, Post routes, Post, Explore |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page frame | Explore link |

**Effects**

| node | what |
| --- | --- |
| Explore | the posts are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Page frame | click on Explore | attiva | app/templates/base.html:30 | main.explore |
| 2 | Page frame | Post routes | page number | chiama | app/main/routes.py:54 | /explore |
| 3 | Post | Post routes | posts of everyone | legge | app/main/routes.py:58 | sa.select(Post) |
| 4 | Post routes | Explore | page of posts | trasferisce | app/main/routes.py:66 | title=_('Explore') |

### Post search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Page frame, Post routes, Search index, Elasticsearch, Post, Search Results |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page frame | Search box |

**Effects**

| node | what |
| --- | --- |
| Search Results | the matching posts are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Page frame | search text | attiva | app/templates/base.html:33 | main.search |
| 2 | Page frame | Post routes | search text | chiama | app/main/routes.py:165 | /search |
| 3 | Post routes | Search index | search text and page | chiama | app/main/routes.py:171 | Post.search( |
| 4 | Search index | Elasticsearch | query | chiama | app/search.py:22 | elasticsearch.search( |
| 5 | Elasticsearch | Search index | ids of the matching posts and their total | legge | app/search.py:27 | search['hits'] |
| 6 | Post | Search index | matching posts in the order of the ids | legge | app/models.py:28 | sa.select(cls) |
| 7 | Search index | Post routes | matching posts and their total | trasferisce | app/models.py:30 | return db.session.scalars(query), total |
| 8 | Post routes | Search Results | page of matching posts | trasferisce | app/main/routes.py:177 | render_template('search.html' |

### Post translation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Registered user, Post card, Page frame, Translation route, Microsoft Translator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Post card | Translate link |

**Effects**

| node | what |
| --- | --- |
| Post card | the translated text takes the place of the link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Post card | click on Translate | attiva | app/templates/_post.html:25 | Translate |
| 2 | Post card | Page frame | post, its language and the language of the reader | chiama | app/templates/_post.html:21 | javascript:translate( |
| 3 | Page frame | Translation route | text and the two languages | chiama | app/templates/base.html:101 | fetch('/translate' |
| 4 | Translation route | Microsoft Translator | text and the two languages | chiama | app/translate.py:14 | requests.post( |
| 5 | Microsoft Translator | Translation route | translated text | legge | app/translate.py:21 | ['translations'] |
| 6 | Translation route | Page frame | translated text or the error | trasferisce | app/main/routes.py:160 | return {'text' |
| 7 | Page frame | Post card | translated text | scrive | app/templates/base.html:111 | innerText = data.text |

### Profile view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Page frame, Post card, Profile routes, User, Post, Follow, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page frame | Profile link |
| controllo dell'interfaccia | Post card | avatar or name of the author |

**Effects**

| node | what |
| --- | --- |
| Profile | the profile is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Page frame | click on Profile | attiva | app/templates/base.html:57 | main.user |
| 2 | Page frame | Profile routes | own username | chiama | app/main/routes.py:71 | /user/<username> |
| 3 | Registered user | Post card | click on the avatar or on the name of the author | attiva | app/templates/_post.html:4 | main.user |
| 4 | Post card | Profile routes | username of the author | chiama | app/templates/_post.html:4 | username=post.author.username |
| 5 | User | Profile routes | user with that name | legge | app/main/routes.py:74 | sa.select(User) |
| 6 | Post | Profile routes | posts of the user | legge | app/main/routes.py:76 | user.posts.select() |
| 7 | Profile routes | Profile | user and page of posts | trasferisce | app/main/routes.py:85 | render_template('user.html' |
| 8 | Follow | Profile | counts of followers and followed users | legge | app/templates/user.html:13 | user.followers_count() |

### Profile preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Post card, Page frame, Profile routes, User, Follow, Profile popup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Post card | pointer or focus on the name of the author |

**Effects**

| node | what |
| --- | --- |
| Profile popup | the preview is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Post card | pointer or focus on the name of the author | attiva | app/templates/_post.html:10 | class="user_popup" |
| 2 | Post card | Page frame | show event of the popover | attiva | app/templates/base.html:127 | show.bs.popover |
| 3 | Page frame | Profile routes | username | chiama | app/templates/base.html:131 | /popup |
| 4 | User | Profile routes | user with that name | legge | app/main/routes.py:92 | sa.select(User) |
| 5 | Profile routes | Profile popup | user | trasferisce | app/main/routes.py:94 | render_template('user_popup.html' |
| 6 | Follow | Profile popup | counts of followers and followed users | legge | app/templates/user_popup.html:9 | user.followers_count() |
| 7 | Profile popup | Page frame | content of the popover | trasferisce | app/templates/base.html:136 | popover.setContent |

### Profile change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Registered user, Profile, Edit Profile, Profile routes, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit Profile | Submit button |

**Effects**

| node | what |
| --- | --- |
| User | the profile is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Profile | click on Edit your profile | attiva | app/templates/user.html:15 | Edit your profile |
| 2 | Profile | Profile routes | request of the form | chiama | app/templates/user.html:15 | main.edit_profile |
| 3 | Profile routes | Edit Profile | form with the present values | trasferisce | app/main/routes.py:110 | render_template('edit_profile.html' |
| 4 | Registered user | Edit Profile | username and About me | attiva | app/templates/edit_profile.html:6 | wtf.quick_form(form) |
| 5 | Edit Profile | Profile routes | username and About me | chiama | app/main/routes.py:97 | /edit_profile |
| 6 | User | Profile routes | whether the new username is taken | legge | app/main/forms.py:23 | sa.select(User) |
| 7 | Profile routes | User | username and About me | scrive | app/main/routes.py:102 | current_user.username = form.username.data |

### Follow of a user

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Profile, Profile popup, Profile routes, User, Follow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile | Follow button |
| controllo dell'interfaccia | Profile popup | Follow button |

**Effects**

| node | what |
| --- | --- |
| Follow | the follow is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Profile | click on Follow | attiva | app/templates/user.html:23 | _('Follow') |
| 2 | Profile | Profile routes | username to follow | chiama | app/templates/user.html:21 | main.follow |
| 3 | Registered user | Profile popup | click on Follow | attiva | app/templates/user_popup.html:15 | _('Follow') |
| 4 | Profile popup | Profile routes | username to follow | chiama | app/templates/user_popup.html:13 | main.follow |
| 5 | User | Profile routes | user with that name | legge | app/main/routes.py:120 | sa.select(User) |
| 6 | Profile routes | Follow | new follow | scrive | app/main/routes.py:127 | current_user.follow(user) |
| 7 | Profile routes | Profile | redirect with the confirmation | attiva | app/main/routes.py:130 | url_for('main.user' |

### Unfollow of a user

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Profile, Profile popup, Profile routes, User, Follow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile | Unfollow button |
| controllo dell'interfaccia | Profile popup | Unfollow button |

**Effects**

| node | what |
| --- | --- |
| Follow | the follow is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Profile | click on Unfollow | attiva | app/templates/user.html:30 | _('Unfollow') |
| 2 | Profile | Profile routes | username to unfollow | chiama | app/templates/user.html:28 | main.unfollow |
| 3 | Registered user | Profile popup | click on Unfollow | attiva | app/templates/user_popup.html:22 | _('Unfollow') |
| 4 | Profile popup | Profile routes | username to unfollow | chiama | app/templates/user_popup.html:20 | main.unfollow |
| 5 | User | Profile routes | user with that name | legge | app/main/routes.py:141 | sa.select(User) |
| 6 | Profile routes | Follow | removed follow | scrive | app/main/routes.py:148 | current_user.unfollow(user) |
| 7 | Profile routes | Profile | redirect with the confirmation | attiva | app/main/routes.py:151 | url_for('main.user' |

### Private message

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Registered user, Profile, Send Message, Message routes, User, Message, Notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Send Message | Submit button |

**Effects**

| node | what |
| --- | --- |
| Message | the message is saved |
| Notification | the recipient has a new count |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Profile | click on Send private message | attiva | app/templates/user.html:35 | Send private message |
| 2 | Profile | Message routes | username of the recipient | chiama | app/templates/user.html:35 | main.send_message |
| 3 | Message routes | Send Message | form and recipient | trasferisce | app/main/routes.py:195 | render_template('send_message.html' |
| 4 | Registered user | Send Message | text of the message | attiva | app/templates/send_message.html:6 | wtf.quick_form(form) |
| 5 | Send Message | Message routes | text and recipient | chiama | app/main/routes.py:181 | /send_message/<recipient> |
| 6 | User | Message routes | recipient | legge | app/main/routes.py:184 | sa.select(User) |
| 7 | Message routes | Message | new message | scrive | app/main/routes.py:189 | db.session.add(msg) |
| 8 | Message | Message routes | unread messages of the recipient | legge | app/main/routes.py:191 | unread_message_count() |
| 9 | Message routes | Notification | count of unread messages | scrive | app/main/routes.py:190 | add_notification('unread_message_count' |
| 10 | Message routes | Profile | redirect with the confirmation | attiva | app/main/routes.py:194 | url_for('main.user' |

### Message reading

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Registered user, Page frame, Message routes, User, Notification, Message, Messages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page frame | Messages link |

**Effects**

| node | what |
| --- | --- |
| Messages | the messages are shown |
| Notification | the unread count goes to zero |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Page frame | click on Messages | attiva | app/templates/base.html:47 | main.messages |
| 2 | Page frame | Message routes | page number | chiama | app/main/routes.py:199 | /messages |
| 3 | Message routes | User | time of the last reading | scrive | app/main/routes.py:202 | last_message_read_time |
| 4 | Message routes | Notification | no unread messages | scrive | app/main/routes.py:203 | add_notification('unread_message_count', 0) |
| 5 | Message | Message routes | messages received | legge | app/main/routes.py:206 | messages_received.select() |
| 6 | Message routes | Messages | page of messages | trasferisce | app/main/routes.py:215 | render_template('messages.html' |

### Unread message badge

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, operativo |
| nodes | Page frame, Message, Notification route, Notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Page frame | timer of the page, every ten seconds |

**Effects**

| node | what |
| --- | --- |
| Page frame | the badge shows the unread messages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message | Page frame | unread messages when the page is made | legge | app/templates/base.html:48 | current_user.unread_message_count() |
| 2 | Page frame | Notification route | timestamp of the last notification seen | chiama | app/templates/base.html:161 | main.notifications |
| 3 | Notification | Notification route | newer notifications | legge | app/main/routes.py:234 | current_user.notifications.select() |
| 4 | Notification route | Page frame | count of unread messages | trasferisce | app/templates/base.html:166 | set_message_count |

### Posts export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | Registered user, Profile, Posts export route, Task, Task queue, Posts export job, User, Post, E-mail sending, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile | Export your posts link |
| messaggio | Posts export job | job of the microblog-tasks queue |

**Effects**

| node | what |
| --- | --- |
| SMTP mail server | the archive of the posts is sent |
| Task | the task is complete |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Profile | click on Export your posts | attiva | app/templates/user.html:17 | Export your posts |
| 2 | Profile | Posts export route | export request | chiama | app/main/routes.py:219 | /export_posts |
| 3 | Task | Posts export route | whether an export is in progress | legge | app/main/routes.py:222 | get_task_in_progress('export_posts') |
| 4 | Posts export route | Task queue | job with the id of the user | scrive | app/models.py:210 | task_queue.enqueue |
| 5 | Posts export route | Task | new task | scrive | app/models.py:214 | db.session.add(task) |
| 6 | Posts export route | Profile | redirect to the own profile | attiva | app/main/routes.py:227 | url_for('main.user' |
| 7 | Task queue | Posts export job | job with the id of the user | attiva | Procfile:2 | rq worker microblog-tasks |
| 8 | User | Posts export job | user who asked | legge | app/tasks.py:30 | db.session.get(User, user_id) |
| 9 | Post | Posts export job | posts of the user, oldest first | legge | app/tasks.py:36 | user.posts.select() |
| 10 | Posts export job | E-mail sending | posts.json and the address of the user | chiama | app/tasks.py:44 | send_email( |
| 11 | E-mail sending | SMTP mail server | e-mail with the archive | chiama | app/email.py:21 | mail.send(msg) |
| 12 | SMTP mail server | Registered user | e-mail with the archive | trasferisce | app/tasks.py:46 | recipients=[user.email] |
| 13 | Posts export job | Task | task complete | scrive | app/tasks.py:24 | task.complete = True |

### Export progress

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, operativo |
| nodes | Posts export job, Redis, Notification, Task, Notification route, Page frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Posts export job | job of the microblog-tasks queue |
| orario | Page frame | timer of the page, every ten seconds |

**Effects**

| node | what |
| --- | --- |
| Page frame | the percentage is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Posts export job | Redis | percentage in the job metadata | scrive | app/tasks.py:19 | job.save_meta() |
| 2 | Posts export job | Notification | task and percentage | scrive | app/tasks.py:21 | add_notification('task_progress' |
| 3 | Task | Page frame | tasks in progress when the page is made | legge | app/templates/base.html:69 | get_tasks_in_progress() |
| 4 | Redis | Page frame | percentage when the page is made | legge | app/models.py:349 | Job.fetch |
| 5 | Page frame | Notification route | timestamp of the last notification seen | chiama | app/templates/base.html:161 | main.notifications |
| 6 | Notification | Notification route | newer notifications | legge | app/main/routes.py:234 | current_user.notifications.select() |
| 7 | Notification route | Page frame | task and percentage | trasferisce | app/templates/base.html:169 | set_task_progress |

### Avatar display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Post card, Profile, Profile popup, Gravatar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Post card | any page that shows a post or a message |
| rotta | Profile | GET /user/<username> |
| rotta | Profile popup | GET /user/<username>/popup |

**Effects**

| node | what |
| --- | --- |
| Post card | the avatar is shown |
| Profile | the avatar is shown |
| Profile popup | the avatar is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Post card | digest of the e-mail address | legge | app/models.py:141 | self.email.lower() |
| 2 | Post card | Gravatar | digest and size | chiama | app/templates/_post.html:5 | avatar(70) |
| 3 | User | Profile | digest of the e-mail address | legge | app/models.py:141 | self.email.lower() |
| 4 | Profile | Gravatar | digest and size | chiama | app/templates/user.html:6 | avatar(256) |
| 5 | User | Profile popup | digest of the e-mail address | legge | app/models.py:141 | self.email.lower() |
| 6 | Profile popup | Gravatar | digest and size | chiama | app/templates/user_popup.html:2 | avatar(64) |
| 7 | Gravatar | Post card | image | trasferisce | app/templates/_post.html:5 | <img src |
| 8 | Gravatar | Profile | image | trasferisce | app/templates/user.html:6 | <img src |
| 9 | Gravatar | Profile popup | image | trasferisce | app/templates/user_popup.html:2 | <img src |

### Page assets

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Page frame, jsDelivr, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Page frame | any page of the site |

**Effects**

| node | what |
| --- | --- |
| Browser | the page has its style and popovers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page frame | jsDelivr | addresses of the style sheet and of the script | chiama | app/templates/base.html:12 | bootstrap.min.css |
| 2 | jsDelivr | Browser | Bootstrap style sheet and script | trasferisce | app/templates/base.html:91 | bootstrap.bundle.min.js |

### Search index update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, operativo |
| nodes | Post, Search index, Elasticsearch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Post | commit of the database session |

**Effects**

| node | what |
| --- | --- |
| Elasticsearch | the post can be found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Post | Search index | new, changed or deleted posts of the commit | attiva | app/models.py:60 | 'after_commit' |
| 2 | Search index | Elasticsearch | text of the post under its id, or its removal | scrive | app/search.py:10 | elasticsearch.index( |

### Last visit record

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Browser, Request preparation, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request preparation | any route of the application |

**Effects**

| node | what |
| --- | --- |
| User | the last visit is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Request preparation | any request of a signed-in user | attiva | app/main/routes.py:16 | before_app_request |
| 2 | Request preparation | User | time of the last visit | scrive | app/main/routes.py:19 | current_user.last_seen |

### Interface language

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Browser, Web app, Translation catalogues |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web app | any page of the site |

**Effects**

| node | what |
| --- | --- |
| Browser | the page is in English or in Spanish |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Web app | accepted languages | chiama | app/__init__.py:18 | request.accept_languages |
| 2 | Translation catalogues | Web app | texts in the chosen language | legge | app/__init__.py:40 | babel.init_app |
| 3 | Web app | Browser | locale of the dates and texts | trasferisce | app/templates/base.html:96 | moment.lang(g.locale) |

### Error answer

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Error handlers, Error pages, API errors, API client, Browser, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Error handlers | a request without a route or one that fails |
| rotta | API errors | a request of the API that ends with an HTTP error other than 404 and 500 |

**Effects**

| node | what |
| --- | --- |
| Browser | an error page is shown |
| API client | an error in JSON is returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Error handlers | Database | rollback of the open transaction after a failure | chiama | app/errors/handlers.py:21 | db.session.rollback() |
| 2 | Error handlers | Error pages | missing page or failure | trasferisce | app/errors/handlers.py:16 | errors/404.html |
| 3 | Error handlers | API errors | status code, when the client prefers JSON | chiama | app/errors/handlers.py:15 | api_error_response(404) |
| 4 | API errors | API client | error as JSON | trasferisce | app/api/errors.py:10 | return payload, status_code |
| 5 | Error pages | Browser | error page with the link Back | trasferisce | app/templates/errors/404.html:5 | Back |

### Failure report

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Posts export job, Application log, SMTP mail server, Administrator, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Posts export job | a job that fails |

**Effects**

| node | what |
| --- | --- |
| Administrator | the error arrives by e-mail |
| Log files | the error is written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Posts export job | Application log | exception of the job | chiama | app/tasks.py:54 | app.logger.error |
| 2 | Application log | SMTP mail server | e-mail with the error | chiama | app/__init__.py:70 | SMTPHandler( |
| 3 | SMTP mail server | Administrator | e-mail with the error | trasferisce | app/__init__.py:73 | toaddrs=app.config['ADMINS'] |
| 4 | Application log | Log files | log lines | scrive | app/__init__.py:85 | logs/microblog.log |

### Start record in the log

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Application log, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | start of the site |

**Effects**

| node | what |
| --- | --- |
| Log files | the start is written, or printed when LOG_TO_STDOUT is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Application log | start of the application | chiama | microblog.py:6 | create_app() |
| 2 | Application log | Log files | line of the start, outside debug and tests | scrive | app/__init__.py:94 | Microblog startup |

### Request delivery over HTTPS

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, API client, Nginx proxy, Web app, REST API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Nginx proxy | ports 80 and 443 |

**Effects**

| node | what |
| --- | --- |
| Web app | the request arrives on port 8000 |
| REST API | the request arrives on port 8000 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Nginx proxy | request of a page or of a file | chiama | deployment/nginx/microblog:12 | listen 443 ssl |
| 2 | Nginx proxy | Browser | redirect from HTTP to HTTPS | trasferisce | deployment/nginx/microblog:7 | return 301 https:// |
| 3 | Nginx proxy | Browser | static files | trasferisce | deployment/nginx/microblog:34 | app/static |
| 4 | Nginx proxy | Web app | request with the client's address | chiama | deployment/nginx/microblog:25 | proxy_pass http://localhost:8000 |
| 5 | API client | Nginx proxy | request of the API | chiama | deployment/nginx/microblog:12 | listen 443 ssl |
| 6 | Nginx proxy | REST API | request of the API | chiama | deployment/nginx/microblog:25 | proxy_pass http://localhost:8000 |

### Post text in the database and in the search index

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Post, Elasticsearch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Post | a post is saved |

**Effects**

| node | what |
| --- | --- |
| Elasticsearch | a copy of the text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Post | Elasticsearch | text of the post | stessa informazione | app/models.py:288 | __searchable__ = ['body'] |

### Export percentage in Redis and in the notifications

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Redis, Notification, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Redis | the job reports its progress |

**Effects**

| node | what |
| --- | --- |
| Notification | the same percentage |
| Task | the flag of completion |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Redis | Notification | percentage of the export | stessa informazione | app/tasks.py:21 | add_notification('task_progress' |
| 2 | Redis | Task | whether the export is complete | stessa informazione | app/tasks.py:23 | progress >= 100 |

### Database schema upgrade

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Container image, Procfile, Schema migrations, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Schema migrations | flask db upgrade |
| avvio di un processo | Container image | start of the container |
| avvio di un processo | Procfile | start of the web process |

**Effects**

| node | what |
| --- | --- |
| Database | the schema is at the last migration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | Schema migrations | upgrade at every start, repeated until it succeeds | attiva | boot.sh:4 | flask db upgrade |
| 2 | Procfile | Schema migrations | upgrade at every start | attiva | Procfile:1 | flask db upgrade |
| 3 | Schema migrations | Database | tables, columns and indexes | scrive | migrations/env.py:80 | context.run_migrations() |

### Container image build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Docker Hub, PyPI, Container image, Command line, Translation catalogues |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Container image | build of the Dockerfile |

**Effects**

| node | what |
| --- | --- |
| Container image | the image is ready, listening on port 5000 |
| Translation catalogues | compiled catalogues are written into the image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker Hub | Container image | python:slim base image | trasferisce | Dockerfile:1 | FROM python:slim |
| 2 | PyPI | Container image | Python packages | trasferisce | Dockerfile:4 | pip install -r requirements.txt |
| 3 | Container image | Command line | compilation of the catalogues | chiama | Dockerfile:13 | flask translate compile |
| 4 | Command line | Translation catalogues | compiled catalogues | scrive | app/cli.py:39 | pybabel compile |

### Container start

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Container image, Schema migrations, Web app, REST API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container image | entry point boot.sh |

**Effects**

| node | what |
| --- | --- |
| Web app | the site answers |
| REST API | the API answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | Schema migrations | upgrade, repeated until it succeeds | attiva | boot.sh:4 | flask db upgrade |
| 2 | Container image | Web app | Gunicorn on port 5000 | attiva | boot.sh:11 | exec gunicorn -b :5000 |
| 3 | Container image | REST API | Gunicorn on port 5000 | attiva | boot.sh:11 | microblog:app |

### Server start under Supervisor

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Supervisor processes, Web app, REST API, Task worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Supervisor processes | start of Supervisor, or the end of one of the two processes |

**Effects**

| node | what |
| --- | --- |
| Web app | the site runs and is restarted when it stops |
| REST API | the API runs and is restarted when it stops |
| Task worker | the worker runs and is restarted when it stops |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Supervisor processes | Web app | Gunicorn with four workers on port 8000 | attiva | deployment/supervisor/microblog.conf:2 | gunicorn -b localhost:8000 |
| 2 | Supervisor processes | REST API | Gunicorn with four workers on port 8000 | attiva | deployment/supervisor/microblog.conf:2 | microblog:app |
| 3 | Supervisor processes | Task worker | RQ worker of the microblog-tasks queue | attiva | deployment/supervisor/microblog-tasks.conf:2 | rq worker microblog-tasks |

### Platform start from the Procfile

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Procfile, Schema migrations, Command line, Web app, REST API, Task worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Procfile | web and worker processes |

**Effects**

| node | what |
| --- | --- |
| Web app | the site answers |
| REST API | the API answers |
| Task worker | the worker waits for jobs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Procfile | Schema migrations | upgrade of the schema | attiva | Procfile:1 | flask db upgrade |
| 2 | Procfile | Command line | compilation of the catalogues | chiama | Procfile:1 | flask translate compile |
| 3 | Procfile | Web app | Gunicorn | attiva | Procfile:1 | gunicorn microblog:app |
| 4 | Procfile | REST API | Gunicorn | attiva | Procfile:1 | gunicorn microblog:app |
| 5 | Procfile | Task worker | RQ worker of the microblog-tasks queue | attiva | Procfile:2 | rq worker microblog-tasks |

### Virtual machine for the deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Vagrant machine, Ubuntu server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Vagrant machine | start of the Vagrantfile |

**Effects**

| node | what |
| --- | --- |
| Ubuntu server | a virtual Ubuntu machine on the private network |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vagrant machine | Ubuntu server | Ubuntu box, private address and memory | attiva | Vagrantfile:2 | config.vm.box |

### New interface language

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Command line, Web app, Translation catalogues |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command line | flask translate init |

**Effects**

| node | what |
| --- | --- |
| Translation catalogues | a catalogue to translate |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Command line | language code | attiva | app/cli.py:15 | @click.argument('lang') |
| 2 | Web app | Command line | texts of the code and of the pages | legge | app/cli.py:18 | pybabel extract |
| 3 | Command line | Translation catalogues | new catalogue | scrive | app/cli.py:21 | pybabel init |

### Catalogue update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Command line, Web app, Translation catalogues |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command line | flask translate update |

**Effects**

| node | what |
| --- | --- |
| Translation catalogues | every catalogue holds the current texts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Command line | update command | attiva | app/cli.py:27 | def update() |
| 2 | Web app | Command line | texts of the code and of the pages | legge | app/cli.py:29 | pybabel extract |
| 3 | Command line | Translation catalogues | new and changed texts | scrive | app/cli.py:31 | pybabel update |

### Catalogue compilation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Command line, Translation catalogues |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command line | flask translate compile |

**Effects**

| node | what |
| --- | --- |
| Translation catalogues | the site can use the translations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Command line | compile command | attiva | app/cli.py:37 | def compile() |
| 2 | Translation catalogues | Command line | translated texts | legge | app/cli.py:39 | app/translations |
| 3 | Command line | Translation catalogues | compiled catalogues | scrive | app/cli.py:39 | pybabel compile |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | requirements.txt |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | pip | requirements.txt |  | python, markup, javascript, shell, ruby | `[{"tool": "python", "version": "slim (image tag without a version)", "declared_in": "Dockerfile"}]` | python, flask, jinja, werkzeug, click, flask-sqlalchemy, sqlalchemy, flask-migrate, alembic, mako, flask-login, flask-mail, flask-moment, momentjs, flask-babel, babel, flask-wtf, wtforms, email-validator, flask-httpauth, pyjwt, elasticsearch, redis, rq, requests, langdetect, python-dotenv, psycopg2, pymysql, cryptography, gunicorn, bootstrap, httpie, aiosmtpd, unittest, sqlite, postgresql, mysql, gravatar, pybabel, docker, bash, nginx, supervisor, vagrant, virtualbox | `{"command": "./boot.sh", "declared_in": "Dockerfile", "port": 5000}` | `{"command": "python tests.py", "declared_in": "tests.py:106", "runner": "unittest", "source": "convention"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | requirements.txt:43, requirements.txt:47, config.py:24 | redis | app/__init__.py::create_app, app/models.py::User.launch_task, app/models.py::Task.get_rq_job, app/tasks.py::_set_task_progress |  |
|  | database | requirements.txt:13, config.py:23 | elasticsearch | app/__init__.py::create_app, app/search.py::add_to_index, app/search.py::remove_from_index, app/search.py::query_index |  |
|  | database | config.py:13, tests.py:11 | sqlite | app/__init__.py::db |  |
|  | database | config.py:12, requirements.txt:37 | postgresql | app/__init__.py::db |  |
|  | database | Dockerfile:5 | mysql | app/__init__.py::db |  |
|  | servizio o API | app/models.py:142 | gravatar | app/models.py::User.avatar, app/templates/_post.html:5, app/templates/user.html:6, app/templates/user_popup.html:2 |  |
| Microsoft Translator | servizio o API | app/translate.py:15, config.py:22 |  | app/translate.py::translate | https://api.cognitive.microsofttranslator.com |
| SMTP mail server | servizio o API | config.py:15, requirements.txt:19 |  | app/email.py::send_email, app/email.py::send_async_email, app/__init__.py::create_app |  |
| jsDelivr | servizio o API | app/templates/base.html:12, app/templates/base.html:91 |  | app/templates/base.html | https://cdn.jsdelivr.net |
|  | gateway | deployment/nginx/microblog | nginx |  |  |
|  | servizio o API | Dockerfile:1 | docker-hub | Dockerfile |  |
| PyPI | servizio o API | Dockerfile:4, Dockerfile:5 |  | Dockerfile |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | auth | literal | prefix_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | GET | / | app/main/routes.py::index | app/main/routes.py:25 | login_required |  |  |
|  | . | POST | / | app/main/routes.py::index | app/main/routes.py:25 | login_required |  |  |
|  | . | GET | /index | app/main/routes.py::index | app/main/routes.py:26 | login_required |  |  |
|  | . | POST | /index | app/main/routes.py::index | app/main/routes.py:26 | login_required |  |  |
|  | . | GET | /explore | app/main/routes.py::explore | app/main/routes.py:54 | login_required |  |  |
|  | . | GET | /user/<username> | app/main/routes.py::user | app/main/routes.py:71 | login_required |  |  |
|  | . | GET | /user/<username>/popup | app/main/routes.py::user_popup | app/main/routes.py:89 | login_required |  |  |
|  | . | GET | /edit_profile | app/main/routes.py::edit_profile | app/main/routes.py:97 | login_required |  |  |
|  | . | POST | /edit_profile | app/main/routes.py::edit_profile | app/main/routes.py:97 | login_required |  |  |
|  | . | POST | /follow/<username> | app/main/routes.py::follow | app/main/routes.py:114 | login_required |  |  |
|  | . | POST | /unfollow/<username> | app/main/routes.py::unfollow | app/main/routes.py:135 | login_required |  |  |
|  | . | POST | /translate | app/main/routes.py::translate_text | app/main/routes.py:156 | login_required |  |  |
|  | . | GET | /search | app/main/routes.py::search | app/main/routes.py:165 | login_required |  |  |
|  | . | GET | /send_message/<recipient> | app/main/routes.py::send_message | app/main/routes.py:181 | login_required |  |  |
|  | . | POST | /send_message/<recipient> | app/main/routes.py::send_message | app/main/routes.py:181 | login_required |  |  |
|  | . | GET | /messages | app/main/routes.py::messages | app/main/routes.py:199 | login_required |  |  |
|  | . | GET | /export_posts | app/main/routes.py::export_posts | app/main/routes.py:219 | login_required |  |  |
|  | . | GET | /notifications | app/main/routes.py::notifications | app/main/routes.py:230 | login_required |  |  |
|  | . | GET | /auth/login | app/auth/routes.py::login | app/auth/routes.py:14 |  | /login | app/__init__.py:50 |
|  | . | POST | /auth/login | app/auth/routes.py::login | app/auth/routes.py:14 |  | /login | app/__init__.py:50 |
|  | . | GET | /auth/logout | app/auth/routes.py::logout | app/auth/routes.py:33 |  | /logout | app/__init__.py:50 |
|  | . | GET | /auth/register | app/auth/routes.py::register | app/auth/routes.py:39 |  | /register | app/__init__.py:50 |
|  | . | POST | /auth/register | app/auth/routes.py::register | app/auth/routes.py:39 |  | /register | app/__init__.py:50 |
|  | . | GET | /auth/reset_password_request | app/auth/routes.py::reset_password_request | app/auth/routes.py:55 |  | /reset_password_request | app/__init__.py:50 |
|  | . | POST | /auth/reset_password_request | app/auth/routes.py::reset_password_request | app/auth/routes.py:55 |  | /reset_password_request | app/__init__.py:50 |
|  | . | GET | /auth/reset_password/<token> | app/auth/routes.py::reset_password | app/auth/routes.py:72 |  | /reset_password/<token> | app/__init__.py:50 |
|  | . | POST | /auth/reset_password/<token> | app/auth/routes.py::reset_password | app/auth/routes.py:72 |  | /reset_password/<token> | app/__init__.py:50 |
|  | . | POST | /api/tokens | app/api/tokens.py::get_token | app/api/tokens.py:6 | basic | /tokens | app/__init__.py:59 |
|  | . | DELETE | /api/tokens | app/api/tokens.py::revoke_token | app/api/tokens.py:14 | bearer token | /tokens | app/__init__.py:59 |
|  | . | GET | /api/users/<int:id> | app/api/users.py::get_user | app/api/users.py:10 | bearer token | /users/<int:id> | app/__init__.py:59 |
|  | . | GET | /api/users | app/api/users.py::get_users | app/api/users.py:16 | bearer token | /users | app/__init__.py:59 |
|  | . | GET | /api/users/<int:id>/followers | app/api/users.py::get_followers | app/api/users.py:25 | bearer token | /users/<int:id>/followers | app/__init__.py:59 |
|  | . | GET | /api/users/<int:id>/following | app/api/users.py::get_following | app/api/users.py:35 | bearer token | /users/<int:id>/following | app/__init__.py:59 |
|  | . | POST | /api/users | app/api/users.py::create_user | app/api/users.py:45 |  | /users | app/__init__.py:59 |
|  | . | PUT | /api/users/<int:id> | app/api/users.py::update_user | app/api/users.py:64 | bearer token, only of the same user | /users/<int:id> | app/__init__.py:59 |
| static files, added by Flask; Nginx serves the same path itself (deployment/nginx/microblog:32) | . | GET | /static/<path:filename> |  | app/__init__.py:32 |  | Flask(__name__) |  |

### page

| kind | module | template | title | rendered_by | at | route | includes | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | app/templates/auth/login.html | Sign In | app/auth/routes.py::login | app/auth/routes.py:30 | /auth/login | app/templates/base.html, app/templates/bootstrap_wtf.html |  |
|  | . | app/templates/auth/register.html | Register | app/auth/routes.py::register | app/auth/routes.py:51 | /auth/register | app/templates/base.html, app/templates/bootstrap_wtf.html |  |
|  | . | app/templates/auth/reset_password_request.html | Reset Password | app/auth/routes.py::reset_password_request | app/auth/routes.py:68 | /auth/reset_password_request | app/templates/base.html, app/templates/bootstrap_wtf.html |  |
|  | . | app/templates/auth/reset_password.html | Welcome to Microblog (no title given); heading Reset Your Password | app/auth/routes.py::reset_password | app/auth/routes.py:85 | /auth/reset_password/<token> | app/templates/base.html, app/templates/bootstrap_wtf.html |  |
|  | . | app/templates/index.html | Home | app/main/routes.py::index | app/main/routes.py:49 | / | app/templates/base.html, app/templates/bootstrap_wtf.html, app/templates/_post.html | /index |
|  | . | app/templates/index.html | Explore | app/main/routes.py::explore | app/main/routes.py:66 | /explore | app/templates/base.html, app/templates/bootstrap_wtf.html, app/templates/_post.html |  |
|  | . | app/templates/user.html | Welcome to Microblog (no title given); heading User: {username} | app/main/routes.py::user | app/main/routes.py:85 | /user/<username> | app/templates/base.html, app/templates/_post.html |  |
| fragment | . | app/templates/user_popup.html |  | app/main/routes.py::user_popup | app/main/routes.py:94 | /user/<username>/popup |  |  |
|  | . | app/templates/edit_profile.html | Edit Profile | app/main/routes.py::edit_profile | app/main/routes.py:110 | /edit_profile | app/templates/base.html, app/templates/bootstrap_wtf.html |  |
|  | . | app/templates/search.html | Search | app/main/routes.py::search | app/main/routes.py:177 | /search | app/templates/base.html, app/templates/_post.html |  |
|  | . | app/templates/send_message.html | Send Message | app/main/routes.py::send_message | app/main/routes.py:195 | /send_message/<recipient> | app/templates/base.html, app/templates/bootstrap_wtf.html |  |
|  | . | app/templates/messages.html | Welcome to Microblog (no title given); heading Messages | app/main/routes.py::messages | app/main/routes.py:215 | /messages | app/templates/base.html, app/templates/_post.html |  |
|  | . | app/templates/errors/404.html | Welcome to Microblog (no title given); heading Not Found | app/errors/handlers.py::not_found_error | app/errors/handlers.py:16 |  | app/templates/base.html |  |
|  | . | app/templates/errors/500.html | Welcome to Microblog (no title given); heading An unexpected error has occurred | app/errors/handlers.py::internal_error | app/errors/handlers.py:24 |  | app/templates/base.html |  |

### partial

| kind | template | used_by |
| --- | --- | --- |
| layout every page extends | app/templates/base.html | app/templates/auth/login.html, app/templates/auth/register.html, app/templates/auth/reset_password.html, app/templates/auth/reset_password_request.html, app/templates/edit_profile.html, app/templates/errors/404.html, app/templates/errors/500.html, app/templates/index.html, app/templates/messages.html, app/templates/search.html, app/templates/send_message.html, app/templates/user.html |
| include, one per post or message | app/templates/_post.html | app/templates/index.html:10, app/templates/messages.html:6, app/templates/search.html:6, app/templates/user.html:41 |
| macros form_field and quick_form | app/templates/bootstrap_wtf.html | app/templates/auth/login.html:6, app/templates/auth/register.html:6, app/templates/auth/reset_password.html:6, app/templates/auth/reset_password_request.html:6, app/templates/edit_profile.html:6, app/templates/index.html:7, app/templates/send_message.html:6 |

### email

| module | template | also | subject | rendered_by | at |
| --- | --- | --- | --- | --- | --- |
| . | app/templates/email/reset_password.html | app/templates/email/reset_password.txt | [Microblog] Reset Your Password | app/auth/email.py::send_password_reset_email | app/auth/email.py:13 |
| . | app/templates/email/export_posts.html | app/templates/email/export_posts.txt | [Microblog] Your blog posts | app/tasks.py::export_posts | app/tasks.py:48 |

### action

| label | in | at | does | form | handler |
| --- | --- | --- | --- | --- | --- |
| Microblog | app/templates/base.html | app/templates/base.html:20 | GET /index |  |  |
| Toggle navigation | app/templates/base.html | app/templates/base.html:21 | opens the navigation bar on a narrow screen (Bootstrap collapse) |  |  |
| Home | app/templates/base.html | app/templates/base.html:27 | GET /index |  |  |
| Explore | app/templates/base.html | app/templates/base.html:30 | GET /explore |  |  |
| Search | app/templates/base.html | app/templates/base.html:33 | GET /search?q= (signed-in users only) |  |  |
| Login | app/templates/base.html | app/templates/base.html:43 | GET /auth/login (visitors only) |  |  |
| Messages | app/templates/base.html | app/templates/base.html:47 | GET /messages |  |  |
| Profile | app/templates/base.html | app/templates/base.html:57 | GET /user/<username> |  |  |
| Logout | app/templates/base.html | app/templates/base.html:60 | GET /auth/logout |  |  |
| Sign In | app/templates/auth/login.html | app/templates/auth/login.html:6 | POST /auth/login | app/auth/forms.py::LoginForm |  |
| Click to Register! | app/templates/auth/login.html | app/templates/auth/login.html:7 | GET /auth/register |  |  |
| Click to Reset It | app/templates/auth/login.html | app/templates/auth/login.html:10 | GET /auth/reset_password_request |  |  |
| Register | app/templates/auth/register.html | app/templates/auth/register.html:6 | POST /auth/register | app/auth/forms.py::RegistrationForm |  |
| Request Password Reset | app/templates/auth/reset_password_request.html | app/templates/auth/reset_password_request.html:6 | POST /auth/reset_password_request | app/auth/forms.py::ResetPasswordRequestForm |  |
| Request Password Reset | app/templates/auth/reset_password.html | app/templates/auth/reset_password.html:6 | POST /auth/reset_password/<token> | app/auth/forms.py::ResetPasswordForm |  |
| Submit | app/templates/index.html | app/templates/index.html:7 | POST / or /index, whichever the page was opened with (Home only) | app/main/forms.py::PostForm |  |
| Newer posts | app/templates/index.html | app/templates/index.html:15 | GET /index?page= or /explore?page= |  |  |
| Older posts | app/templates/index.html | app/templates/index.html:20 | GET /index?page= or /explore?page= |  |  |
| avatar of the author | app/templates/_post.html | app/templates/_post.html:4 | GET /user/<username> |  |  |
| {username} of the author | app/templates/_post.html | app/templates/_post.html:10 | GET /user/<username>; on hover or focus GET /user/<username>/popup |  | app/templates/base.html:127 |
| Translate | app/templates/_post.html | app/templates/_post.html:21 | POST /translate |  | app/templates/base.html::translate |
| Edit your profile | app/templates/user.html | app/templates/user.html:15 | GET /edit_profile |  |  |
| Export your posts | app/templates/user.html | app/templates/user.html:17 | GET /export_posts |  |  |
| Follow | app/templates/user.html | app/templates/user.html:23 | POST /follow/<username> | app/main/forms.py::EmptyForm |  |
| Unfollow | app/templates/user.html | app/templates/user.html:30 | POST /unfollow/<username> | app/main/forms.py::EmptyForm |  |
| Send private message | app/templates/user.html | app/templates/user.html:35 | GET /send_message/<recipient> |  |  |
| Newer posts | app/templates/user.html | app/templates/user.html:46 | GET /user/<username>?page= |  |  |
| Older posts | app/templates/user.html | app/templates/user.html:51 | GET /user/<username>?page= |  |  |
| {username} | app/templates/user_popup.html | app/templates/user_popup.html:3 | GET /user/<username> |  |  |
| Follow | app/templates/user_popup.html | app/templates/user_popup.html:15 | POST /follow/<username> | app/main/forms.py::EmptyForm |  |
| Unfollow | app/templates/user_popup.html | app/templates/user_popup.html:22 | POST /unfollow/<username> | app/main/forms.py::EmptyForm |  |
| Submit | app/templates/edit_profile.html | app/templates/edit_profile.html:6 | POST /edit_profile | app/main/forms.py::EditProfileForm |  |
| Newer posts | app/templates/search.html | app/templates/search.html:11 | GET /search?q=&page= |  |  |
| Older posts | app/templates/search.html | app/templates/search.html:16 | GET /search?q=&page= |  |  |
| Submit | app/templates/send_message.html | app/templates/send_message.html:6 | POST /send_message/<recipient> | app/main/forms.py::MessageForm |  |
| Newer messages | app/templates/messages.html | app/templates/messages.html:11 | nothing: the address is # |  |  |
| Older messages | app/templates/messages.html | app/templates/messages.html:16 | nothing: the address is # |  |  |
| Back | app/templates/errors/404.html | app/templates/errors/404.html:5 | GET /index |  |  |
| Back | app/templates/errors/500.html | app/templates/errors/500.html:6 | GET /index |  |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| . | microblog.py::app | microblog.py:6 | gunicorn microblog:app (boot.sh:11, Procfile:1, deployment/supervisor/microblog.conf:2); FLASK_APP for the flask command |
| . | app/__init__.py::create_app | app/__init__.py:31 | application factory, called by microblog.py, by app/tasks.py and by the tests |
| . | app/tasks.py::app | app/tasks.py:11 | application of the worker, made when RQ imports app.tasks |
| . | boot.sh | boot.sh:1 | entry point of the container (Dockerfile:16) |
| . | migrations/env.py | migrations/env.py:84 | run by the flask db commands |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | flask translate init LANG | app/cli.py::init | app/cli.py:14 |
| . | flask translate update | app/cli.py::update | app/cli.py:26 |
| . | flask translate compile | app/cli.py::compile | app/cli.py:36 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| . | app/main/routes.py::before_request | app/main/routes.py:16 | before every request of the application, API included |
| . | app/models.py::load_user | app/models.py:282 | when Flask-Login needs the signed-in user |
| . | app/__init__.py::get_locale | app/__init__.py:40 | when Flask-Babel needs the locale of a request |
| . | app/errors/handlers.py::not_found_error | app/errors/handlers.py:12 | on any 404, of the API too: Flask looks for a handler of the code before one of the class |
| . | app/errors/handlers.py::internal_error | app/errors/handlers.py:19 | on a 500 |
| . | app/api/errors.py::handle_exception | app/api/errors.py:17 | on an HTTP error other than 404 and 500 raised by a route of the API |
| . | app/api/auth.py::verify_password | app/api/auth.py:11 | on a route behind basic_auth.login_required |
| . | app/api/auth.py::basic_auth_error | app/api/auth.py:18 | on refused basic credentials |
| . | app/api/auth.py::verify_token | app/api/auth.py:23 | on a route behind token_auth.login_required |
| . | app/api/auth.py::token_auth_error | app/api/auth.py:28 | on a refused token |
| . | microblog.py::make_shell_context | microblog.py:9 | on flask shell |
| . | app/auth/forms.py::RegistrationForm.validate_username | app/auth/forms.py:26 | by WTForms when the registration form is validated |
| . | app/auth/forms.py::RegistrationForm.validate_email | app/auth/forms.py:32 | by WTForms when the registration form is validated |
| . | app/main/forms.py::EditProfileForm.validate_username | app/main/forms.py:21 | by WTForms when the profile form is validated |

### job

| module | what | symbol | at | enqueued_at | asked_at | consumer |
| --- | --- | --- | --- | --- | --- | --- |
| . | export_posts of the queue microblog-tasks | app/tasks.py::export_posts | app/tasks.py:28 | app/models.py:210 | app/main/routes.py:225 | rq worker microblog-tasks (Procfile:2, deployment/supervisor/microblog-tasks.conf:2) |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | before_commit of the database session | app/models.py::SearchableMixin.before_commit | app/models.py:59 |
| . | after_commit of the database session | app/models.py::SearchableMixin.after_commit | app/models.py:60 |
| . | DOMContentLoaded: sets up the popovers | app/templates/base.html::initialize_popovers | app/templates/base.html:142 |
| . | show.bs.popover on the name of an author: loads the preview | app/templates/base.html::initialize_popovers | app/templates/base.html:127 |
| . | DOMContentLoaded of a signed-in user: starts the notification timer | app/templates/base.html::initialize_notifications | app/templates/base.html:177 |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| . | notification refresh, in the browser of a signed-in user | app/templates/base.html::initialize_notifications | app/templates/base.html:160 | 10000 milliseconds | app/templates/base.html:177 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| . | tests.py:27 | tests.py::UserModelCase.test_password_hashing | unittest |
| . | tests.py:33 | tests.py::UserModelCase.test_avatar | unittest |
| . | tests.py:39 | tests.py::UserModelCase.test_follow | unittest |
| . | tests.py:66 | tests.py::UserModelCase.test_follow_posts | unittest |

## 10. Routes and their callers

| kind | module | method | path | from | caller | handler | through | built_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | GET | /index |  | app/templates/base.html:20 | app/main/routes.py::index |  |  |
|  | . | GET | /index |  | app/templates/base.html:27 | app/main/routes.py::index |  |  |
|  | . | GET | /explore |  | app/templates/base.html:30 | app/main/routes.py::explore |  |  |
|  | . | GET | /search |  | app/templates/base.html:33 | app/main/routes.py::search |  |  |
|  | . | GET | /auth/login |  | app/templates/base.html:43 | app/auth/routes.py::login |  |  |
|  | . | GET | /messages |  | app/templates/base.html:47 | app/main/routes.py::messages |  |  |
|  | . | GET | /user/<username> |  | app/templates/base.html:57 | app/main/routes.py::user |  |  |
|  | . | GET | /auth/logout |  | app/templates/base.html:60 | app/auth/routes.py::logout |  |  |
|  | . | GET | /static/<path:filename> |  | app/templates/base.html:100 |  |  |  |
|  | . | POST | /translate | app/templates/_post.html:21 | app/templates/base.html:101 | app/main/routes.py::translate_text |  |  |
|  | . | GET | /user/<username>/popup | app/templates/_post.html:10 | app/templates/base.html:131 | app/main/routes.py::user_popup |  |  |
|  | . | GET | /notifications |  | app/templates/base.html:161 | app/main/routes.py::notifications |  |  |
|  | . | POST | /auth/login |  | app/templates/auth/login.html:6 | app/auth/routes.py::login | app/templates/bootstrap_wtf.html:48 |  |
|  | . | GET | /auth/register |  | app/templates/auth/login.html:7 | app/auth/routes.py::register |  |  |
|  | . | GET | /auth/reset_password_request |  | app/templates/auth/login.html:10 | app/auth/routes.py::reset_password_request |  |  |
|  | . | POST | /auth/register |  | app/templates/auth/register.html:6 | app/auth/routes.py::register | app/templates/bootstrap_wtf.html:48 |  |
|  | . | POST | /auth/reset_password_request |  | app/templates/auth/reset_password_request.html:6 | app/auth/routes.py::reset_password_request | app/templates/bootstrap_wtf.html:48 |  |
|  | . | POST | /auth/reset_password/<token> |  | app/templates/auth/reset_password.html:6 | app/auth/routes.py::reset_password | app/templates/bootstrap_wtf.html:48 |  |
| link in an e-mail | . | GET | /auth/reset_password/<token> |  | app/templates/email/reset_password.html:7 | app/auth/routes.py::reset_password |  |  |
| address written in an e-mail | . | GET | /auth/reset_password/<token> |  | app/templates/email/reset_password.html:12 | app/auth/routes.py::reset_password |  |  |
| address written in an e-mail | . | GET | /auth/reset_password/<token> |  | app/templates/email/reset_password.txt:5 | app/auth/routes.py::reset_password |  |  |
|  | . | POST | / |  | app/templates/index.html:7 | app/main/routes.py::index | app/templates/bootstrap_wtf.html:48 |  |
|  | . | POST | /index |  | app/templates/index.html:7 | app/main/routes.py::index | app/templates/bootstrap_wtf.html:48 |  |
|  | . | GET | /index |  | app/templates/index.html:15 | app/main/routes.py::index |  | app/main/routes.py:47 |
|  | . | GET | /index |  | app/templates/index.html:20 | app/main/routes.py::index |  | app/main/routes.py:45 |
|  | . | GET | /explore |  | app/templates/index.html:15 | app/main/routes.py::explore |  | app/main/routes.py:64 |
|  | . | GET | /explore |  | app/templates/index.html:20 | app/main/routes.py::explore |  | app/main/routes.py:62 |
|  | . | GET | /user/<username> |  | app/templates/_post.html:4 | app/main/routes.py::user |  |  |
|  | . | GET | /user/<username> |  | app/templates/_post.html:10 | app/main/routes.py::user |  |  |
|  | . | GET | /edit_profile |  | app/templates/user.html:15 | app/main/routes.py::edit_profile |  |  |
|  | . | GET | /export_posts |  | app/templates/user.html:17 | app/main/routes.py::export_posts |  |  |
|  | . | POST | /follow/<username> |  | app/templates/user.html:21 | app/main/routes.py::follow |  |  |
|  | . | POST | /unfollow/<username> |  | app/templates/user.html:28 | app/main/routes.py::unfollow |  |  |
|  | . | GET | /send_message/<recipient> |  | app/templates/user.html:35 | app/main/routes.py::send_message |  |  |
|  | . | GET | /user/<username> |  | app/templates/user.html:46 | app/main/routes.py::user |  | app/main/routes.py:82 |
|  | . | GET | /user/<username> |  | app/templates/user.html:51 | app/main/routes.py::user |  | app/main/routes.py:80 |
|  | . | GET | /user/<username> |  | app/templates/user_popup.html:3 | app/main/routes.py::user |  |  |
|  | . | POST | /follow/<username> |  | app/templates/user_popup.html:13 | app/main/routes.py::follow |  |  |
|  | . | POST | /unfollow/<username> |  | app/templates/user_popup.html:20 | app/main/routes.py::unfollow |  |  |
|  | . | POST | /edit_profile |  | app/templates/edit_profile.html:6 | app/main/routes.py::edit_profile | app/templates/bootstrap_wtf.html:48 |  |
|  | . | GET | /search |  | app/templates/search.html:11 | app/main/routes.py::search |  | app/main/routes.py:175 |
|  | . | GET | /search |  | app/templates/search.html:16 | app/main/routes.py::search |  | app/main/routes.py:173 |
|  | . | POST | /send_message/<recipient> |  | app/templates/send_message.html:6 | app/main/routes.py::send_message | app/templates/bootstrap_wtf.html:48 |  |
|  | . | GET | /index |  | app/templates/errors/404.html:5 | app/main/routes.py::index |  |  |
|  | . | GET | /index |  | app/templates/errors/500.html:6 | app/main/routes.py::index |  |  |
| redirect by Flask-Login of a visitor | . | GET | /auth/login |  | app/__init__.py:24 | app/auth/routes.py::login |  |  |
| redirect | . | GET | /index |  | app/auth/routes.py:17 | app/main/routes.py::index |  |  |
| redirect | . | GET | /auth/login |  | app/auth/routes.py:24 | app/auth/routes.py::login |  |  |
| redirect, to the next parameter where there is one | . | GET | /index |  | app/auth/routes.py:29 | app/main/routes.py::index |  | app/auth/routes.py:28 |
| redirect | . | GET | /index |  | app/auth/routes.py:36 | app/main/routes.py::index |  |  |
| redirect | . | GET | /index |  | app/auth/routes.py:42 | app/main/routes.py::index |  |  |
| redirect | . | GET | /auth/login |  | app/auth/routes.py:50 | app/auth/routes.py::login |  |  |
| redirect | . | GET | /index |  | app/auth/routes.py:58 | app/main/routes.py::index |  |  |
| redirect | . | GET | /auth/login |  | app/auth/routes.py:67 | app/auth/routes.py::login |  |  |
| redirect | . | GET | /index |  | app/auth/routes.py:75 | app/main/routes.py::index |  |  |
| redirect | . | GET | /index |  | app/auth/routes.py:78 | app/main/routes.py::index |  |  |
| redirect | . | GET | /auth/login |  | app/auth/routes.py:84 | app/auth/routes.py::login |  |  |
| redirect | . | GET | /index |  | app/main/routes.py:40 | app/main/routes.py::index |  |  |
| redirect | . | GET | /edit_profile |  | app/main/routes.py:106 | app/main/routes.py::edit_profile |  |  |
| redirect | . | GET | /index |  | app/main/routes.py:123 | app/main/routes.py::index |  |  |
| redirect | . | GET | /user/<username> |  | app/main/routes.py:126 | app/main/routes.py::user |  |  |
| redirect | . | GET | /user/<username> |  | app/main/routes.py:130 | app/main/routes.py::user |  |  |
| redirect | . | GET | /index |  | app/main/routes.py:132 | app/main/routes.py::index |  |  |
| redirect | . | GET | /index |  | app/main/routes.py:144 | app/main/routes.py::index |  |  |
| redirect | . | GET | /user/<username> |  | app/main/routes.py:147 | app/main/routes.py::user |  |  |
| redirect | . | GET | /user/<username> |  | app/main/routes.py:151 | app/main/routes.py::user |  |  |
| redirect | . | GET | /index |  | app/main/routes.py:153 | app/main/routes.py::index |  |  |
| redirect | . | GET | /explore |  | app/main/routes.py:169 | app/main/routes.py::explore |  |  |
| redirect | . | GET | /user/<username> |  | app/main/routes.py:194 | app/main/routes.py::user |  |  |
| redirect | . | GET | /user/<username> |  | app/main/routes.py:227 | app/main/routes.py::user |  |  |

## 11. Calls to external services

| method | path | to | what | caller | used_by | built_at |
| --- | --- | --- | --- | --- | --- | --- |
| POST | /translate | Microsoft Translator | text of a post, with the two languages and the subscription key | app/translate.py:14 | app/main/routes.py:160 |  |
|  |  | elasticsearch | indexes the text of a post under its id | app/search.py:10 | app/models.py:44, app/models.py:47, app/models.py:56 |  |
|  |  | elasticsearch | removes a post from the index | app/search.py:16 | app/models.py:50 |  |
|  |  | elasticsearch | multi_match query with page and size | app/search.py:22 | app/models.py:22 |  |
|  |  | redis | client of REDIS_URL for the queue and the jobs | app/__init__.py:43 |  |  |
|  |  | redis | enqueues the job app.tasks.export_posts in microblog-tasks | app/models.py:210 | app/main/routes.py:225 |  |
|  |  | redis | fetches a job to read its progress | app/models.py:349 | app/templates/base.html:74 |  |
|  |  | redis | saves the progress in the metadata of the job | app/tasks.py:19 |  |  |
|  |  | SMTP mail server | sends an e-mail in a thread: the reset link | app/email.py:9 | app/auth/email.py:8 |  |
|  |  | SMTP mail server | sends an e-mail at once: the archive of the posts | app/email.py:21 | app/tasks.py:44 |  |
|  |  | SMTP mail server | log handler that e-mails every error to ADMINS, outside debug and tests, when MAIL_SERVER is set | app/__init__.py:70 |  |  |
|  |  | gravatar | avatar image of 70 pixels, loaded by the browser | app/templates/_post.html:5 |  | app/models.py:142 |
|  |  | gravatar | avatar image of 256 pixels, loaded by the browser | app/templates/user.html:6 |  | app/models.py:142 |
|  |  | gravatar | avatar image of 64 pixels, loaded by the browser | app/templates/user_popup.html:2 |  | app/models.py:142 |
|  |  | jsDelivr | Bootstrap 5.3.2 style sheet, loaded by the browser | app/templates/base.html:12 |  |  |
|  |  | jsDelivr | Bootstrap 5.3.2 script, loaded by the browser | app/templates/base.html:91 |  |  |
|  |  | docker-hub | python:slim base image, at build | Dockerfile:1 |  |  |
|  |  | PyPI | packages of requirements.txt, at build | Dockerfile:4 |  |  |
|  |  | PyPI | gunicorn, pymysql and cryptography, at build | Dockerfile:5 |  |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| database/user | SQL table | app/models.py:98, migrations/versions/e517276bb1c2_users_table.py:21, migrations/versions/37f06a334dbf_new_fields_in_user_model.py:22, migrations/versions/d049de007ccf_private_messages.py:38, migrations/versions/834b1a697901_user_tokens.py:21 | entità | app/auth/routes.py::register, app/auth/routes.py::reset_password, app/main/routes.py::before_request, app/main/routes.py::edit_profile, app/main/routes.py::messages, app/api/users.py::create_user, app/api/users.py::update_user, app/api/tokens.py::get_token, app/api/tokens.py::revoke_token | app/models.py::load_user, app/models.py::User.verify_reset_password_token, app/models.py::User.check_token, app/auth/routes.py::login, app/auth/routes.py::reset_password_request, app/auth/routes.py::reset_password, app/auth/forms.py::RegistrationForm.validate_username, app/auth/forms.py::RegistrationForm.validate_email, app/main/forms.py::EditProfileForm.validate_username, app/main/routes.py::user, app/main/routes.py::user_popup, app/main/routes.py::follow, app/main/routes.py::unfollow, app/main/routes.py::send_message, app/api/auth.py::verify_password, app/api/users.py::get_user, app/api/users.py::get_users, app/api/users.py::get_followers, app/api/users.py::get_following, app/api/users.py::create_user, app/api/users.py::update_user, app/tasks.py::export_posts |  |
| database/followers | SQL association table | app/models.py:88, migrations/versions/ae346256b650_followers.py:21 | entità | app/models.py::User.follow, app/models.py::User.unfollow | app/models.py::User.is_following, app/models.py::User.followers_count, app/models.py::User.following_count, app/models.py::User.following_posts, app/api/users.py::get_followers, app/api/users.py::get_following | `{"writes": ["app/main/routes.py::follow", "app/main/routes.py::unfollow"], "reads": ["app/main/routes.py::index", "app/templates/user.html:13", "app/templates/user.html:19", "app/templates/user_popup.html:9", "app/templates/user_popup.html:11", "app/models.py::User.to_dict"]}` |
| database/post | SQL table | app/models.py:287, migrations/versions/780739b227a7_posts_table.py:21, migrations/versions/2b017edaa91f_add_language_to_posts.py:22 | entità | app/main/routes.py::index | app/models.py::User.following_posts, app/models.py::User.posts_count, app/models.py::SearchableMixin.search, app/models.py::SearchableMixin.reindex, app/main/routes.py::index, app/main/routes.py::explore, app/main/routes.py::user, app/tasks.py::export_posts |  |
| database/message | SQL table | app/models.py:303, migrations/versions/d049de007ccf_private_messages.py:21 | entità | app/main/routes.py::send_message | app/main/routes.py::messages, app/models.py::User.unread_message_count | `{"reads": ["app/main/routes.py::send_message", "app/templates/base.html:48"]}` |
| database/notification | SQL table, one row per user and name | app/models.py:324, migrations/versions/f7ac3d27bb1d_notifications.py:21 | entità | app/models.py::User.add_notification | app/main/routes.py::notifications | `{"writes": ["app/main/routes.py::send_message", "app/main/routes.py::messages", "app/tasks.py::_set_task_progress"]}` |
| database/task | SQL table | app/models.py:338, migrations/versions/c81bac34faab_tasks.py:21 | entità | app/models.py::User.launch_task, app/tasks.py::_set_task_progress | app/models.py::User.get_tasks_in_progress, app/models.py::User.get_task_in_progress, app/tasks.py::_set_task_progress | `{"writes": ["app/main/routes.py::export_posts"], "reads": ["app/main/routes.py::export_posts", "app/templates/base.html:69", "app/templates/user.html:16"]}` |
| elasticsearch/post | search index, named by the table | app/models.py:288 | entità | app/search.py::add_to_index, app/search.py::remove_from_index | app/search.py::query_index | `{"writes": ["app/models.py::SearchableMixin.after_commit", "app/models.py::SearchableMixin.reindex"], "reads": ["app/models.py::SearchableMixin.search", "app/main/routes.py::search"]}` |
| redis/microblog-tasks | RQ queue | app/__init__.py:44 | coda | app/models.py::User.launch_task | Procfile:2, deployment/supervisor/microblog-tasks.conf:2 |  |
| redis/job meta | metadata of an RQ job: progress | app/tasks.py:18 | entità | app/tasks.py::_set_task_progress | app/models.py::Task.get_progress | `{"reads": ["app/templates/base.html:74"]}` |
| cookies/flashed messages | messages of Flask in the session cookie | app/templates/base.html:81 | entità | app/auth/routes.py::login, app/auth/routes.py::register, app/auth/routes.py::reset_password_request, app/auth/routes.py::reset_password, app/main/routes.py::index, app/main/routes.py::edit_profile, app/main/routes.py::follow, app/main/routes.py::unfollow, app/main/routes.py::send_message, app/main/routes.py::export_posts | app/templates/base.html:81 |  |
| cookies/session | cookies of Flask and Flask-Login in the browser: signed-in user and remember-me; Flask-WTF keeps its CSRF token there too | app/__init__.py:23 | entità | app/auth/routes.py::login, app/auth/routes.py::logout | app/models.py::load_user |  |
| files/app.db | SQLite file in the folder of config.py, when DATABASE_URL is not set | config.py:13 | filesystem | app/__init__.py::db | app/__init__.py::db |  |
| files/logs | logs/microblog.log, rotated at 10240 bytes with ten backups; when LOG_TO_STDOUT is not set, outside debug and tests | app/__init__.py:85 | filesystem | app/__init__.py::create_app, app/tasks.py::export_posts |  |  |
| files/translations | gettext catalogues: .po in the repository, .mo compiled and ignored by Git | app/cli.py:39, app/translations/es/LC_MESSAGES/messages.po | filesystem | app/cli.py::init, app/cli.py::update, app/cli.py::compile | app/__init__.py:40, app/cli.py::compile |  |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  | config.py:9 | SECRET_KEY | app/models.py:184, app/models.py:189 | also read by Flask for the session and by Flask-WTF for the CSRF token |  |
|  | config.py:10 | SERVER_NAME |  | read by Flask itself |  |
|  | config.py:11 | DATABASE_URL | migrations/env.py:22 | becomes SQLALCHEMY_DATABASE_URI, also read by Flask-SQLAlchemy; default the file app.db |  |
|  | config.py:14 | LOG_TO_STDOUT | app/__init__.py:78 |  |  |
|  | config.py:15 | MAIL_SERVER | app/__init__.py:62, app/__init__.py:71, app/__init__.py:72 | also read by Flask-Mail, as the other MAIL_ keys |  |
|  | config.py:16 | MAIL_PORT | app/__init__.py:71 |  | 25 |
|  | config.py:17 | MAIL_USE_TLS | app/__init__.py:68 |  |  |
|  | config.py:18 | MAIL_USERNAME | app/__init__.py:64, app/__init__.py:65 |  |  |
|  | config.py:19 | MAIL_PASSWORD | app/__init__.py:64, app/__init__.py:66 |  |  |
|  | config.py:22 | MS_TRANSLATOR_KEY | app/translate.py:7, app/translate.py:8, app/translate.py:11 |  |  |
|  | config.py:23 | ELASTICSEARCH_URL | app/__init__.py:41, app/__init__.py:42 |  |  |
|  | config.py:24 | REDIS_URL | app/__init__.py:43 |  | redis:// |
| literal constant, not an environment key | config.py:20 | ADMINS | app/__init__.py:73, app/auth/email.py:9, app/tasks.py:46 |  |  |
| literal constant | config.py:21 | LANGUAGES | app/__init__.py:18 |  | en, es |
| literal constant | config.py:25 | POSTS_PER_PAGE | app/main/routes.py:43, app/main/routes.py:60, app/main/routes.py:78, app/main/routes.py:172, app/main/routes.py:174, app/main/routes.py:209 |  | 25 |
| literal constant | app/translate.py:12 | Ocp-Apim-Subscription-Region | app/translate.py:17 |  | westus |
| environment key of the flask command | .flaskenv, Dockerfile:12 | FLASK_APP |  |  |  |
| environment key of the flask command | .flaskenv | FLASK_DEBUG | app/__init__.py:61 |  |  |
| file of variables beside config.py, not in the repository | config.py:5 | .env |  |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | evidence | before | note | in_daodan | needs | also_in | port | port_in | surface | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  |  | . | python, tests.py | convention | dichiarato | tests.py:106 | unittest.main(verbosity=2) | Runs the four tests of the user model on an in-memory SQLite database. | unittest | unit | tests.py:15, tests.py:1 | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "Dockerfile:4"}]` | No file writes the command: the test file runs unittest when it is started as a program. The tests set their own database and no search engine (tests.py:11, tests.py:12), so no service is needed. | not measured |  |  |  |  |  |  |
| prepares | . |  |  | . | pip, install, -r, requirements.txt | project | dichiarato | Dockerfile:4 | pip install -r requirements.txt | Installs the Python packages. |  |  |  |  |  | not measured | `{"files": [{"name": "requirements.txt", "at": "Dockerfile:3"}], "tools": [{"name": "python", "at": "Dockerfile:1"}]}` |  |  |  |  |  |
| prepares | . |  |  | . | pip, install, gunicorn, pymysql, cryptography | project | dichiarato | Dockerfile:5 | pip install gunicorn pymysql cryptography | Installs the web server and the MySQL driver of the container. |  |  |  |  |  | not measured | `{"tools": [{"name": "python", "at": "Dockerfile:1"}]}` |  |  |  |  |  |
| prepares | . |  |  | . | chmod, a+x, boot.sh | project | dichiarato | Dockerfile:10 | chmod a+x boot.sh | Makes the boot script of the container executable. |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | . |  |  | . | flask, translate, compile | project | dichiarato | Dockerfile:13 | flask translate compile | Compiles the translation catalogues. |  |  |  |  |  | not measured | `{"env": [{"name": "FLASK_APP", "at": "Dockerfile:12"}], "commands": [{"name": "pip install -r requirements.txt", "at": "Dockerfile:4"}]}` | Procfile:1 |  |  |  |  |
| prepares | . |  | app/cli.py | . | pybabel, compile, -d, app/translations | project | dichiarato | app/cli.py:39 | pybabel compile -d app/translations | The line of flask translate compile that does the work. |  |  |  |  |  | not measured | `{"commands": [{"name": "pip install -r requirements.txt", "at": "Dockerfile:4"}]}` |  |  |  |  |  |
| prepares | . |  | boot.sh | . | flask, db, upgrade | project | dichiarato | boot.sh:4 | flask db upgrade | Brings the database schema to the last migration. |  |  |  |  | Without DATABASE_URL it creates the SQLite file app.db (config.py:13). boot.sh repeats it every five seconds until it succeeds. | not measured | `{"env": [{"name": "FLASK_APP", "at": "Dockerfile:12"}], "commands": [{"name": "pip install -r requirements.txt", "at": "Dockerfile:4"}]}` | Procfile:1 |  |  |  |  |
| prepares | . |  |  | . | vagrant, up | convention | dichiarato | Vagrantfile:1 | Vagrant.configure | Starts the empty Ubuntu machine for a deployment on a server. |  |  |  |  | The Vagrantfile provisions nothing: the machine is bare. | not measured | `{"tools": [{"name": "virtualbox", "at": "Vagrantfile:4"}]}` |  |  |  |  |  |
| builds | . |  |  | . | docker, build, . | convention | dichiarato | Dockerfile:1 | FROM python:slim | Builds the container image of the site. |  |  |  |  | No file writes the command or the name of the image. | not measured | `{"tools": [{"name": "docker", "at": "Dockerfile:1"}]}` |  |  |  |  |  |
| starts | . | Web app |  | . | ./boot.sh | project | dichiarato | Dockerfile:16 | ENTRYPOINT ["./boot.sh"] | Starts the site and the API in the container, after the migrations. |  |  |  |  |  | not measured | `{"env": [{"name": "FLASK_APP", "at": "Dockerfile:12"}], "commands": [{"name": "pip install -r requirements.txt", "at": "Dockerfile:4"}, {"name": "pip install gunicorn pymysql cryptography", "at": "Dockerfile:5"}, {"name": "flask translate compile", "at": "Dockerfile:13"}]}` |  | 5000 | boot.sh:11 | web |  |
| starts | . | Web app | boot.sh | . | exec, gunicorn, -b, :5000, --access-logfile, -, --error-logfile, -, microblog:app | project | dichiarato | boot.sh:11 | exec gunicorn -b :5000 | The line of boot.sh that starts the site and the API. |  |  |  |  |  | not measured | `{"commands": [{"name": "flask db upgrade", "at": "boot.sh:4"}]}` |  | 5000 | boot.sh:11 | web | yes |
| starts | . | Web app |  | . | flask, db, upgrade;, flask, translate, compile;, gunicorn, microblog:app | project | dichiarato | Procfile:1 | web: flask db upgrade | The web process of the Procfile: migrations, catalogues, then the site and the API. |  |  |  |  |  | not measured | `{"env": [{"name": "FLASK_APP", "at": "Procfile:1"}]}` |  |  |  | web | yes |
| starts | . | Web app | Procfile | . | gunicorn, microblog:app | project | dichiarato | Procfile:1 | gunicorn microblog:app | The part of the web process that starts the site and the API. |  |  |  |  |  | not measured | `{"commands": [{"name": "flask db upgrade", "at": "Procfile:1"}, {"name": "flask translate compile", "at": "Procfile:1"}]}` |  |  |  | web |  |
| starts | . | Web app |  | . | /home/ubuntu/microblog/venv/bin/gunicorn, -b, localhost:8000, -w, 4, microblog:app | project | dichiarato | deployment/supervisor/microblog.conf:2 | gunicorn -b localhost:8000 -w 4 microblog:app | Starts the site and the API on the server, under Supervisor and behind Nginx. |  |  |  |  | On the server the root of the project is /home/ubuntu/microblog (deployment/supervisor/microblog.conf:3), with its own virtual environment. | not measured | `{"tools": [{"name": "supervisor", "at": "deployment/supervisor/microblog.conf:1"}, {"name": "nginx", "at": "deployment/nginx/microblog:25"}]}` |  | 8000 | deployment/supervisor/microblog.conf:2 | web |  |
| starts | . |  |  | . | rq, worker, microblog-tasks | project | dichiarato | Procfile:2 | rq worker microblog-tasks | Starts the worker of the background jobs. |  |  |  |  | No address of Redis is passed to it, and it listens on no port. | not measured | `{"services": [{"name": "redis", "at": "app/__init__.py:43"}], "commands": [{"name": "pip install -r requirements.txt", "at": "Dockerfile:4"}]}` |  |  |  |  |  |
| starts | . |  |  | . | /home/ubuntu/microblog/venv/bin/rq, worker, microblog-tasks | project | dichiarato | deployment/supervisor/microblog-tasks.conf:2 | venv/bin/rq worker microblog-tasks | Starts the worker on the server, under Supervisor. |  |  |  |  | On the server the root of the project is /home/ubuntu/microblog (deployment/supervisor/microblog-tasks.conf:4), with its own virtual environment; it listens on no port. | not measured | `{"services": [{"name": "redis", "at": "app/__init__.py:43"}], "tools": [{"name": "supervisor", "at": "deployment/supervisor/microblog-tasks.conf:1"}]}` |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | surface | before | needs | rests_on | in_daodan | whole_system | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | . | Web app | . | flask, run | proposal | proposto | Starts the site and the API with the development server of Flask. | The project declares only Gunicorn starts; it keeps FLASK_APP and FLASK_DEBUG in .flaskenv, which the flask command reads, so the development server is its local start. |  | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "Dockerfile:4"}, {"root": ".", "argv": ["flask", "translate", "compile"], "declared_in": "Dockerfile:13"}, {"root": ".", "argv": ["flask", "db", "upgrade"], "declared_in": "boot.sh:4"}]` | `{"env": [{"name": "FLASK_APP", "at": "Dockerfile:12"}], "commands": [{"name": "flask db upgrade", "at": "boot.sh:4"}]}` | microblog.py:6, requirements.txt:15, requirements.txt:41, .flaskenv | not measured |  |  |
| starts |  | Web app | . | flask, run | proposal | proposto | Starts the worker in its own terminal and the site beside it. | No file starts the site and the worker together: the Procfile names the two processes, and the site needs the schema first and Redis for the jobs. |  | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "Dockerfile:4"}, {"root": ".", "argv": ["flask", "translate", "compile"], "declared_in": "Dockerfile:13"}, {"root": ".", "argv": ["flask", "db", "upgrade"], "declared_in": "boot.sh:4"}, {"root": ".", "argv": ["rq", "worker", "microblog-tasks"], "declared_in": "Procfile:2"}]` | `{"services": [{"name": "redis", "at": "app/__init__.py:43"}, {"name": "elasticsearch", "at": "config.py:23"}], "env": [{"name": "FLASK_APP", "at": "Dockerfile:12"}, {"name": "ELASTICSEARCH_URL", "at": "config.py:23"}]}` | Procfile:1, Procfile:2, boot.sh:4, app/__init__.py:43, config.py:23, .flaskenv | not measured | yes | Elasticsearch is needed for the search only. |
| debug | . | Web app | . | python, -m, debugpy, --listen, 5678, -m, flask, run, --no-reload | proposal | proposto | Starts the site under debugpy. | debugpy is the documented way to attach to a Python program; it goes in front of the proposed start, and the reloader is off so that one process is debugged. |  | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "Dockerfile:4"}, {"root": ".", "argv": ["flask", "db", "upgrade"], "declared_in": "boot.sh:4"}]` | `{"env": [{"name": "FLASK_APP", "at": "Dockerfile:12"}], "tools": [{"name": "debugpy", "at": "requirements.txt:15"}]}` | microblog.py:6, requirements.txt:15, .flaskenv | not measured |  | debugpy is not among the packages of the project: it must be installed. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FLASK_APP | The module the flask command loads the application from. | no | . | starts, prepares, debug | boot.sh:4, Dockerfile:13, Procfile:1 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:12", "how": "literal"}, {"where": "env file", "at": ".flaskenv", "how": "literal"}]` |  |
| FLASK_DEBUG | Debug mode of Flask; in debug mode the log handlers are not set up. | no | . | starts, debug | app/__init__.py:61 | no |  | `[{"where": "env file", "at": ".flaskenv", "how": "literal"}]` |  |
| SECRET_KEY | Key that signs the sessions, the form tokens and the reset links. | yes | . | starts | config.py:9 | no | config.py:9 |  |  |
| SERVER_NAME | Host name Flask uses for absolute addresses. | no | . | starts | config.py:10 | no |  |  | fixed host name in the addresses |
| DATABASE_URL | Address of the database; without it a SQLite file beside config.py. | yes | . | starts, prepares | config.py:11 | no | config.py:13 |  |  |
| LOG_TO_STDOUT | Sends the log to standard output. | no | . | starts | config.py:14 | no |  |  | log on standard output instead of a file |
| MAIL_SERVER | Host of the mail server. | no | . | starts | config.py:15 | no |  |  | failure e-mails; the other e-mails go to no configured server |
| MAIL_PORT | Port of the mail server. | no | . | starts | config.py:16 | no | config.py:16 |  | outgoing e-mail |
| MAIL_USE_TLS | Turns TLS on for the mail server, whatever its value. | no | . | starts | config.py:17 | no |  |  | encrypted connection to the mail server |
| MAIL_USERNAME | Account of the mail server. | no | . | starts | config.py:18 | no |  |  | sign-in at the mail server |
| MAIL_PASSWORD | Password of the account of the mail server. | yes | . | starts | config.py:19 | no |  |  | sign-in at the mail server |
| MS_TRANSLATOR_KEY | Subscription key of Microsoft Translator. | yes | . | starts | config.py:22 | no |  |  | translation of posts |
| ELASTICSEARCH_URL | Address of Elasticsearch, which can carry its credentials. | yes | . | starts | config.py:23 | no |  |  | search of posts |
| REDIS_URL | Address of Redis, which can carry a password; the application reads it, the rq command does not. | yes | . | starts | config.py:24 | no | config.py:24 |  | background jobs |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | Web app | form | '/login' | A person signs in with username and password; anyone can register. | app/auth/routes.py:14 | app/auth/routes.py:22 | `{"from": "registration", "env": [], "at": "app/auth/routes.py:45"}` | Sign-in, Sign-out, Post publication, Home timeline, Explore timeline, Post search, Post translation, Profile view, Profile preview, Profile change, Follow of a user, Unfollow of a user, Private message, Message reading, Unread message badge, Posts export, Export progress, Avatar display, Last visit record |
| . |  | basic | @basic_auth.login_required | A client gives username and password to have a token; an account can be created on the API without signing in, or on the site. | app/api/tokens.py:7 | app/api/auth.py:14 | `{"from": "registration", "env": [], "at": "app/api/users.py:45"}` | API token issue |
| . |  | token | @token_auth.login_required | A client calls the API with the bearer token of its user, valid for one hour. | app/api/users.py:11 | app/api/auth.py:25 | `{"from": "registration", "env": [], "at": "app/api/tokens.py:9"}` | User lookup over the API, Profile change over the API, API token revocation |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| where the dates script (Moment.js) is loaded from | app/templates/base.html:95 calls Flask-Moment, which writes the address: it is in the library, not in the repository |
| which platform reads the Procfile | no file names it: the process format and the postgres:// replacement of config.py:12 are those of Heroku, but there is no configuration of it |
| how the worker finds Redis | rq worker is started without an address (Procfile:2, deployment/supervisor/microblog-tasks.conf:2); REDIS_URL is read by the application only (config.py:24) |
| how the worker runs beside the container | Dockerfile and boot.sh start the site only; no file starts a worker in a container |
| rebuild of the search index | SearchableMixin.reindex (app/models.py:54) has no caller in the repository: it is a method to call by hand, for example in flask shell |
| an arrow from a failing page to the application log | Flask logs an unhandled exception by itself before the handler of app/errors/handlers.py:19 runs; no line of the project makes the call. The page of the error 500 (app/templates/errors/500.html:5) says that the administrator is told |
| access and error logs and the certificate of Nginx | they are files outside the repository, written and read by Nginx itself (deployment/nginx/microblog:16, :20, :21) |
| tests.py, requirements.txt, README.md, LICENSE and the dot files belong to no node | tests, manifest, documentation and tooling; they are only under the node of the whole system |
| a call that joins the queue to the function of the job | the name of the job is a string, app.tasks.{name} (app/models.py:210), and the worker is started outside the code (Procfile:2): the arrow cites the start of the worker on that queue |
| which database is used in production | DATABASE_URL decides (config.py:11); requirements.txt has the Postgres driver and the Dockerfile the MySQL one, and no file chooses |
| the keys inside the session cookies | Flask-Login, Flask and Flask-WTF write them; the project calls login_user, logout_user, flash and hidden_tag |
| the pages of Messages after the first | the handler builds next_url and prev_url (app/main/routes.py:211), and the template links to # (app/templates/messages.html:11) |
| a link from the Vagrant machine to the deployment files | the Vagrantfile provisions nothing and no file names it |
| the values of .flaskenv | a tracked file of values: only its names (FLASK_APP, FLASK_DEBUG) were read |

### Of the graph

| what | class |
| --- | --- |
| the routes of the site and of the API are declared on blueprints: the prefixes /auth and /api are in app/__init__.py, so a full path is two lines | prefix_elsewhere |
| a link names its route by endpoint (url_for('main.user')), not by path: the join is endpoint to handler; for main.index Flask builds /index, the rule nearest to the function, so / has no caller but the form posted to the address the page was opened with | reverse_routing |
| the forms of quick_form have an empty action (app/templates/bootstrap_wtf.html:47): each is posted to the address of its own page, / or /index for Home | indirect_call |
| the addresses of the previous and next page are built in the handlers and used in the templates; messages.html receives them and writes # instead, so the other pages of the messages have no link | indirect_call |
| the 8 routes under /api have no caller in the repository, which holds no client: the addresses in the JSON answers (app/models.py:77 to 83, 242 to 245, app/api/users.py:60) are returned to the client | no_caller_in_repository |
| the function of a job is named by a string built at run time, app.tasks.{name} (app/models.py:210); the only name passed is export_posts (app/main/routes.py:225) | dynamic_dispatch |
| SearchableMixin.reindex (app/models.py:54) has no caller in the repository | no_caller_in_repository |
| no code deletes a post: the removal from the index (app/search.py:13) is reached only by a deletion made by hand | no_caller_in_repository |
| the address of the Moment.js script is written by Flask-Moment (app/templates/base.html:95), not by the project | address_in_library |
| rq worker is started without a Redis address (Procfile:2, deployment/supervisor/microblog-tasks.conf:2): REDIS_URL is not passed to it | address_from_environment |
| gunicorn, pymysql and cryptography: the Dockerfile installs them without a version; gunicorn is also pinned in requirements.txt, pymysql and cryptography are not there | dependency_outside_manifest |
| langdetect, requests, redis, rq, PyJWT, psycopg2-binary, httpie and aiosmtpd are pinned in one list with the transitive packages: which are direct is known from the imports; httpie and aiosmtpd are imported by nothing (tools of the developer) | direct_and_transitive_together |
| app/tasks.py::export_posts (the job) and app/main/routes.py::export_posts (the route) have the same name and are two functions: the route enqueues the job, it does not call it | forbidden_link |
| POST /translate of the site (app/main/routes.py:156) and POST /translate of Microsoft Translator (app/translate.py:14) have the same method and path: the outgoing call must not be joined to the route | forbidden_link |
| before_request, the error handlers, the user loader, the checks of credentials and the two session listeners are called by the framework on an event, never by a call of the project; after_commit runs on every commit and reaches Elasticsearch only for a Post | framework_callback |
| the popover address is a concatenation (app/templates/base.html:131) and /translate is a literal in the script (app/templates/base.html:101), not url_for | dynamic_url |
| the sign-in redirect takes its address from the request parameter next (app/auth/routes.py:26) | dynamic_url |
| the address of url_for('main.index') was not checked by running: /index is the rule the inner decorator registers first (app/main/routes.py:26) | dynamic_url |
| POST /api/users has no authentication decorator (app/api/users.py:45), alone among the routes of the API | note |
| the docstring of migrations/versions/d049de007ccf_private_messages.py names 834b1a697901 as the revision before, its down_revision (line 14) names 2b017edaa91f: the chain follows down_revision | note |
| observing every flow needs services no file starts: Redis and a worker for the export, a mail server for the e-mails, Elasticsearch for the search, a Microsoft Translator key for the translation | needs_live_service |
| the values of .flaskenv were not read, only its names | environment_file |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | the site has no tests that drive a browser or its routes | tests.py holds only tests of the user model | no_ui_tests |
| . | port of gunicorn microblog:app in the Procfile | Procfile:1 binds no address; the default of Gunicorn or the PORT of the platform decides | port_not_declared |
| . | port of flask run | no file names it; the 5000 of the Dockerfile and boot.sh is Gunicorn's | port_not_declared |
| . | .flaskenv holds FLASK_APP and FLASK_DEBUG | a tracked file of values: its names were read, its values were not | environment_file |
| . | a default of SECRET_KEY is written at config.py:9 | the value after `or` is used when the variable is not set; it was not read | secret_in_source |
| . | the password of a test user at tests.py:29 | the tests set and check it on an in-memory database; it was not read | secret_in_source |
| . | flask translate init, flask translate update (app/cli.py:14, app/cli.py:26) with the pybabel extract, init and update lines they run, and flask shell (microblog.py:9) | upkeep of the catalogues and an interactive console: none of the five kinds | other_kind |
| . | how the worker is given the address of Redis | neither Procfile:2 nor deployment/supervisor/microblog-tasks.conf:2 passes one, and REDIS_URL is read by the application only | not_established |
| . | which platform reads the Procfile | no file names it | not_established |
| . | the variables of the .env file | config.py:5 loads a .env beside it, which is not in the repository; its names are those config.py reads | not_established |
| . | how the site is run in containers with its database, Redis, Elasticsearch and worker | there is a Dockerfile and no compose file; README.md sends to the tutorial | outside_repository |
| . | a debug command of the worker | none is declared, and RQ runs each job in a child process, so attaching to its start is not a plain convention | no_debug |
