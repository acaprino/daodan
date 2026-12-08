# wger (`wger`)

Written by `python tests/references/case_pages.py` from the references in `examples/wger/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/wger-project/wger |
| commit | d4cc7d7769e6d77354242510a08cac89e8704c69 |
| licence | AGPL-3.0 |
| why | Django app whose Python project and npm package share name and root folder; services only in environment-driven settings and a side compose file for the Open Food Facts import |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 194 |
| flows | 86 |
| flow steps | 311 |
| modules | 2 |
| entry points | 876 |
| routes joined to callers | 208 |
| external calls | 45 |
| stores | 73 |
| declared commands | 48 |
| proposed commands | 1 |
| environment variables | 136 |
| of which secret | 19 |
| logins | 10 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | where | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wger | altro |  |  |  | A self-hosted manager of workouts, nutrition, body measurements and gyms, with a web site and a REST API. | . | `[{"at": "pyproject.toml:6", "has": "name = \"wger\""}]` |  |  |  |  |  |  |  |
| User | attore | external |  |  | A person who tracks workouts, nutrition and measurements. |  | `[{"at": "wger/core/templates/navigation.html:28", "has": "Training"}]` | wger/core/templates/navigation.html:24 |  |  |  |  |  |  |
| Visitor | attore | external |  |  | A person without an account, who can try the site as a guest. |  | `[{"at": "wger/core/templates/navigation.html:263", "has": "not user.is_authenticated"}]` | wger/software/templates/features.html:285 |  |  |  |  |  |  |
| Trainer | attore | external |  |  | A gym trainer who follows the members and can log in as one of them. |  | `[{"at": "wger/gym/views/gym.py:121", "has": "gym.gym_trainer"}]` | wger/core/views/user.py:210 |  |  |  |  |  |  |
| Gym manager | attore | external |  |  | The person who manages the members, contracts and settings of a gym. |  | `[{"at": "wger/gym/views/gym.py:387", "has": "gym.manage_gym"}]` | wger/gym/views/gym.py:121 |  |  |  |  |  |  |
| Administrator | attore | external |  |  | The person who maintains exercises, reference data, users and gyms. |  | `[{"at": "wger/core/templates/navigation.html:340", "has": "Administration"}]` | wger/core/templates/navigation.html:340 |  |  |  |  |  |  |
| Operator | attore | external |  |  | The person who installs an instance and runs its management commands. |  | `[{"at": "extras/docker/production/entrypoint.sh:80", "has": "Please start the process manually"}]` | extras/open-food-facts/README.md:38 |  |  |  |  |  |  |
| Developer | attore | external |  |  | The person who changes the code and pushes it. |  | `[{"at": ".github/workflows/ci.yml:3", "has": "on:"}]` | .github/workflows/ci.yml:3 |  |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the site. |  | `[{"at": "wger/core/templates/template.html:28", "has": "viewport"}]` | wger/core/templates/template.html:28 |  |  |  |  |  |  |
| Mobile phone | dispositivo | external |  |  | The Android or iOS phone that runs the mobile app. |  | `[{"at": "wger/core/templates/template.html:130", "has": "play.google.com"}]` | wger/core/templates/template.html:130 |  |  |  |  |  |  |
| Postgres | database | external |  |  | The database server of a production installation. |  | `[{"at": "settings/local_dev.py:101", "has": "backends.postgresql"}, {"at": "pyproject.toml:64", "has": "psycopg"}]` | settings/local_dev.py:101 | postgresql | provider | relational database | SQL connection of the Django ORM |  |  |
| SQLite | database | external |  |  | The file database of local development, of the tests and of the demo image. |  | `[{"at": "settings/local_dev.py:111", "has": "backends.sqlite3"}]` | settings/local_dev.py:111, settings/ci.py:53, extras/docker/demo/Dockerfile:112 | sqlite | provider | relational database | file opened by the Django ORM |  |  |
| Redis | database | external |  |  | The broker and result store of Celery and the optional shared cache. |  | `[{"at": "settings/main.py:330", "has": "redis://cache:6379/2"}]` | settings/main.py:330, settings/local_dev.py:76 | redis | provider | task broker and cache | Redis protocol |  |  |
| SMTP server | servizio o API | external |  |  | The mail server that delivers the messages of the site. |  | `[{"at": "settings/main.py:168", "has": "smtp.EmailBackend"}]` | settings/main.py:168 |  | provider | outgoing e-mail | mail protocol |  |  |
| AWS S3 | database | external |  |  | An optional object store, or one compatible with it, for uploaded and static files. |  | `[{"at": "settings/main.py:410", "has": "S3Boto3Storage"}]` | settings/main.py:394, settings/main.py:410 | aws.s3 | provider | storage of media and static files | API calls of django-storages |  |  |
| Google reCAPTCHA | servizio o API | external |  |  | An optional check that a form is sent by a person. |  | `[{"at": "wger/core/captcha.py:131", "has": "ReCaptchaField("}]` | wger/core/captcha.py:131, settings/main.py:132 | google.recaptcha | provider | captcha of the forms | page widget and server verification by django-recaptcha |  |  |
| Cloudflare Turnstile | servizio o API | external |  |  | An optional check that a form is sent by a person. |  | `[{"at": "wger/core/captcha.py:45", "has": "turnstile/v0/siteverify"}]` | wger/core/captcha.py:45, settings/main.py:137 | cloudflare.turnstile | provider | captcha of the forms | page widget and verification API call |  |  |
| PowerSync | servizio o API | external |  |  | The sync service that gives the apps a local copy of the tables. |  | `[{"at": "settings/main.py:104", "has": "POWERSYNC_URL"}]` | settings/main.py:104, wger/core/api/powersync.py:47 | powersync | provider | offline synchronisation of the apps | signed token, public keys and a replica of Postgres |  |  |
| Open Food Facts | servizio o API | external |  |  | The open food database from which products and their images come. |  | `[{"at": "wger/nutrition/consts.py:60", "has": "static.openfoodfacts.org"}]` | wger/nutrition/models/ingredient.py:543, wger/nutrition/consts.py:60 | open-food-facts | piattaforma di integrazione | source of the ingredients | API calls and download of dumps |  |  |
| wger.de | servizio o API | external |  |  | The upstream instance, or another one named in the settings, from which exercises and ingredients are copied. |  | `[{"at": "settings/settings_global.py:686", "has": "https://wger.de"}]` | settings/settings_global.py:686, wger/tasks.py:44 |  | piattaforma di integrazione | source of exercises and ingredients | REST API calls and download of dumps |  |  |
| USDA FoodData Central | servizio o API | external |  |  | The food database of the United States Department of Agriculture. |  | `[{"at": "wger/nutrition/management/commands/import-usda-products.py:56", "has": "fdc.nal.usda.gov"}]` | wger/nutrition/management/commands/import-usda-products.py:56 |  | piattaforma di integrazione | source of ingredients | download of a data set |  |  |
| Prometheus | servizio o API | external |  |  | The monitoring server that reads the metrics of the application. |  | `[{"at": "wger/urls.py:400", "has": "django_prometheus.urls"}]` | settings/main.py:336, wger/urls.py:400 | prometheus | provider | monitoring | reads the metrics route |  |  |
| MongoDB | database | external |  |  | The temporary database where an Open Food Facts dump is restored. |  | `[{"at": "extras/open-food-facts/docker-compose.yml:3", "has": "image: mongo"}]` | extras/open-food-facts/docker-compose.yml:3 | mongodb | provider | staging of the Open Food Facts dump | driver connection on the local machine |  |  |
| Mongo Express | servizio o API | external |  |  | The web administration page of the temporary MongoDB. |  | `[{"at": "extras/open-food-facts/docker-compose.yml:13", "has": "image: mongo-express"}]` | extras/open-food-facts/docker-compose.yml:13 | mongoexpress | provider | inspection of the restored dump | container beside the database |  |  |
| GitHub | servizio o API | external |  |  | The host of the repositories, asked for the stars and for the commits. |  | `[{"at": "wger/software/views.py:36", "has": "api.github.com"}]` | wger/software/views.py:36, extras/authors/generate_authors_api.py:96 | github | piattaforma di integrazione | source of project statistics and contributors | API calls |  |  |
| Github Actions | servizio o API | external |  |  | The runner of the tests, checks and image builds. |  | `[{"at": ".github/workflows/ci.yml:1", "has": "Continuous Integration"}]` | .github/workflows/ci.yml:1, .github/workflows/docker.yml:2 | github.actions | provider | continuous integration and release | workflow files |  |  |
| GitHub CodeQL | servizio o API | external |  |  | The security analysis of the code. |  | `[{"at": ".github/workflows/codeql-analysis.yml:34", "has": "codeql-action/init"}]` | .github/workflows/codeql-analysis.yml:34 | github.codeql | provider | security analysis | workflow action |  |  |
| Coveralls | servizio o API | external |  |  | The service that shows the test coverage. |  | `[{"at": ".github/workflows/ci.yml:74", "has": "coverallsapp/github-action"}]` | .github/workflows/ci.yml:74 | coveralls | provider | coverage report | workflow action that uploads a file |  |  |
| Docker Hub | servizio o API | external |  |  | The registry that receives the images. |  | `[{"at": ".github/workflows/docker.yml:94", "has": "Login to Docker Hub"}]` | .github/workflows/docker.yml:94 | docker-hub | provider | image registry | push of images |  |  |
| Dependabot | servizio o API | external |  |  | The service that proposes dependency updates. |  | `[{"at": ".github/dependabot.yml:8", "has": "package-ecosystem"}]` | .github/dependabot.yml:8 | dependabot | provider | dependency updates | configuration file in the repository |  |  |
| Social login provider | servizio o API | external |  |  | Any provider of allauth that the operator enables by name; none is named in the code. |  | `[{"at": "settings/main.py:292", "has": "allauth.socialaccount.providers"}]` | settings/main.py:288 |  | provider | external sign-in | OAuth redirect handled by allauth |  |  |
| Authentication proxy | servizio o API | external |  |  | A reverse proxy that has already signed the person in and passes the user name in a header. |  | `[{"at": "wger/core/middleware.py:43", "has": "AuthProxyHeaderMiddleware"}]` | settings/main.py:222, wger/core/middleware.py:43 |  | provider | single sign-on | trusted request headers |  |  |
| OAuth client application | servizio o API | external |  |  | A third-party application that a user lets read or change their data. |  | `[{"at": "wger/core/views/oidc.py:48", "has": "class ConnectedApplication"}]` | settings/settings_global.py:143, wger/core/views/oidc.py:48 |  | piattaforma di integrazione | client of the API on behalf of a user | OAuth2 and OpenID Connect |  |  |
| React components | applicazione | unseen | wger | Browser | The React front end of the routines, nutrition, measurements, exercises and trophies pages, loaded as a prebuilt bundle. |  | `[{"at": "wger/core/templates/template.html:54", "has": "react-components/build/main.js"}, {"at": "package.json:19", "has": "@wger-project/react-components"}]` |  |  |  |  |  | the npm package @wger-project/react-components, built in the repository wger-project/react |  |
| Mobile app | applicazione | unseen | wger | Mobile phone | The Flutter client of the REST API and of the sync service. |  | `[{"at": "wger/urls.py:306", "has": "Flutter app"}]` |  |  |  |  |  | the repository wger-project/flutter |  |
| Docker compose deployment | altro | unseen | wger |  | The production compose files, environment files and sync rules that start every service together. |  | `[{"at": "extras/docker/production/Dockerfile:9", "has": "wger-project/docker"}]` |  |  |  |  |  | the repository wger-project/docker |  |
| Web application | applicazione |  | wger | Browser | The server-rendered site: its own pages and the pages that mount the React components. | wger/core, wger/software, wger/gym, wger/mailer, wger/config, wger/gallery, wger/weight, wger/nutrition, wger/exercises, wger/manager, wger/measurements, wger/trophies, wger/locale, wger/i18n.tpl, wger/wsgi.py | `[{"at": "wger/urls.py:273", "has": "wger.core.urls"}]` |  |  |  |  |  |  |  |
| REST API | servizio o API |  | wger |  | The versioned API under /api/v2 used by the React components, the mobile app and other programs. | wger/urls.py, wger/core/api, wger/exercises/api, wger/gallery/api, wger/manager/api, wger/measurements/api, wger/nutrition/api, wger/trophies/api, wger/weight/api, wger/utils | `[{"at": "wger/urls.py:330", "has": "api/v2/"}]` |  |  |  |  |  |  |  |
| Background worker | servizio o API |  | wger |  | The Celery worker, its scheduler and its monitor. | wger/celery_configuration.py, wger/core/tasks.py, wger/exercises/tasks.py, wger/nutrition/tasks.py, wger/measurements/tasks.py, wger/trophies/tasks.py, extras/docker/production/celery | `[{"at": "extras/docker/production/celery/start-worker:6", "has": "celery --app wger worker"}]` |  |  |  |  |  |  |  |
| Management commands | funzionalità |  | wger |  | The commands an operator or a schedule runs on the server. | manage.py, wger/__main__.py, wger/tasks.py, wger/core/management, wger/exercises/management, wger/gallery/management, wger/gym/management, wger/mailer/management, wger/manager/management, wger/measurements/management, wger/nutrition/management, wger/trophies/management, wger/weight/management | `[{"at": "wger/tasks.py:307", "has": "def make_program"}]` |  |  |  |  |  |  |  |
| Accounts and sign-in | autenticazione |  | wger |  | Registration, sign-in and sign-out of people, on top of allauth. | wger/core/account_adapter.py, wger/core/backends.py, wger/core/middleware.py, wger/core/forms.py, wger/core/captcha.py, wger/core/signals.py, wger/utils/middleware.py | `[{"at": "settings/settings_global.py:271", "has": "WgerAccountAdapter"}]` |  |  |  |  |  |  |  |
| Outgoing email | funzionalità |  | wger |  | The backend that queues every message for a worker, or sends it directly. | wger/core/mail.py, wger/utils/mail.py | `[{"at": "wger/core/mail.py:46", "has": "class CeleryEmailBackend"}]` |  |  |  |  |  |  |  |
| Database | database |  | wger | Postgres, SQLite | The relational database behind the Django models. | wger/core/models, wger/core/migrations, wger/exercises/models, wger/exercises/migrations, wger/manager/models, wger/manager/migrations, wger/nutrition/models, wger/nutrition/migrations, wger/measurements/models, wger/gallery/models, wger/gym/models, wger/mailer/models, wger/trophies/models, wger/config/models | `[{"at": "settings/main.py:67", "has": "DATABASES"}]` |  |  |  |  |  |  |  |
| Application cache | database |  | wger | Redis | The Django cache of exercises, routines, nutrition values and the API schema, in Redis or in the memory of the process. | wger/utils/cache.py, wger/exercises/cache.py | `[{"at": "settings/settings_global.py:474", "has": "CACHES"}, {"at": "settings/main.py:230", "has": "CACHES"}]` |  |  |  |  |  |  |  |
| Task queue | coda |  | wger | Redis | The Celery queue between the web processes and the worker. | wger/celery_configuration.py | `[{"at": "wger/celery_configuration.py:25", "has": "Celery('wger')"}]` |  |  |  |  |  |  |  |
| Media files | filesystem |  | wger |  | The uploaded images, videos and documents, on disk or in the object store. | wger/gallery/models/image.py::gallery_upload_dir, wger/exercises/models/image.py::exercise_image_upload_dir, wger/exercises/models/video.py::exercise_video_upload_dir, wger/nutrition/models/image.py::ingredient_image_upload_dir, wger/gym/models/user_document.py::gym_document_upload_dir | `[{"at": "settings/main.py:147", "has": "MEDIA_ROOT"}]` |  |  |  |  |  |  |  |
| Front-end assets | altro |  | wger |  | The style sheets, scripts and npm libraries of the pages; the Bootstrap style is compiled from Sass. | package.json, package-lock.json, wger/core/static, wger/software/static, wger/nutrition/static, wger/trophies/static | `[{"at": "package.json:22", "has": "build:css:sass"}]` |  |  |  |  |  |  |  |
| Build and release | altro |  | wger |  | The workflows, images and scripts that test, package and publish the project. | .github, extras/docker, extras/authors, extras/scripts, pyproject.toml, uv.lock | `[{"at": ".github/workflows/docker.yml:2", "has": "Build production Docker images"}]` |  |  |  |  |  |  |  |
| Settings | altro |  | wger |  | The Django settings: shared, production from the environment, local development and tests. | settings | `[{"at": "settings/main.py:26", "has": "settings_global"}]` |  |  |  |  |  |  |  |
| Open Food Facts import kit | altro |  | wger |  | The compose file and notes that restore an Open Food Facts dump for the import. | extras/open-food-facts | `[{"at": "extras/open-food-facts/docker-compose.yml:1", "has": "services:"}]` |  |  |  |  |  |  |  |
| Landing page | schermata |  | Web application | Browser | The page a visitor sees first, with the features and the sign-up form. | wger/software/views.py, wger/software/templates/features.html | `[{"at": "wger/software/urls.py:39", "has": "features"}]` |  |  |  |  |  |  | GET /software/features |
| Information pages | schermata |  | Web application | Browser | Support and community, REST API, terms of service and imprint. | wger/software/urls.py, wger/software/templates/about_us.html, wger/software/templates/api.html, wger/software/templates/tos.html, wger/core/templates/misc/about.html | `[{"at": "wger/software/urls.py:49", "has": "about-us"}]` |  |  |  |  |  |  | GET /software/about-us, GET /software/api, GET /software/terms-of-service, GET /software/code, GET /imprint |
| Sitemap and robots | servizio o API |  | Web application |  | What search engines read about the site. | wger/exercises/sitemap.py, wger/core/templates/robots.txt | `[{"at": "wger/urls.py:288", "has": "sitemap.xml"}]` |  |  |  |  |  |  | GET /sitemap.xml, GET /sitemap-<section>.xml, GET /robots.txt |
| Dashboard | schermata |  | Web application | Browser | The home page of a signed-in user, drawn by the React components. | wger/core/views/misc.py::index, wger/core/views/react.py | `[{"at": "wger/core/urls.py:181", "has": "dashboard"}]` |  |  |  |  |  |  | GET /, GET /dashboard |
| Training | schermata |  | Web application | Browser | The pages about routines, templates and the workout calendar. | wger/manager/urls.py, wger/manager/views | `[{"at": "wger/core/templates/navigation.html:28", "has": "Training"}]` |  |  |  |  |  |  |  |
| Routines | schermata |  | Training | Browser | Overview, editor, logs, statistics and table of the routines, drawn by the React components. | wger/manager/urls.py::patterns_routine | `[{"at": "wger/core/templates/navigation.html:36", "has": "Routines"}]` |  |  |  |  |  |  | GET /routine/overview, GET /routine/add, GET /routine/<int:pk>/edit, GET /routine/<int:pk>/edit/progression/<int:progression_pk>, GET /routine/<int:pk>/statistics, GET /routine/<int:pk>/logs, GET /routine/<int:pk>/view, GET /routine/<int:pk>/table, GET /routine/<int:routine_pk>/day/<int:day_pk>/add-logs |
| Calendar | schermata |  | Training | Browser | The calendar of the training days, drawn by the React components. | wger/manager/urls.py | `[{"at": "wger/manager/urls.py:122", "has": "calendar"}]` |  |  |  |  |  |  | GET /routine/calendar |
| Workout templates | schermata |  | Training | Browser | The user's own and the public templates, drawn by the React components. | wger/manager/urls.py::patterns_templates | `[{"at": "wger/core/templates/navigation.html:79", "has": "Workout templates"}]` |  |  |  |  |  |  | GET /routine/templates/overview/private, GET /routine/templates/overview/public, GET /routine/templates/<int:pk>/view |
| Routine copy and exports | servizio o API |  | Training |  | The copy of a routine and its PDF and iCalendar files. | wger/manager/views/routine.py, wger/manager/views/pdf.py, wger/manager/views/ical.py, wger/manager/helpers.py | `[{"at": "wger/manager/urls.py:107", "has": "pdf/log"}]` |  |  |  |  |  |  | GET /routine/<int:pk>/copy, GET /routine/<int:pk>/pdf/log, GET /routine/<int:pk>/pdf/table, GET /routine/<int:pk>/ical |
| Exercises | schermata |  | Web application | Browser | Overview, detail and contribution pages of the exercises, drawn by the React components. | wger/exercises/urls.py::patterns_exercise | `[{"at": "wger/core/templates/navigation.html:103", "has": "Exercises"}]` |  |  |  |  |  |  | GET /exercise/overview/, GET /exercise/<int:pk>/view, GET /exercise/<int:pk>/view/<slug:slug>, GET /exercise/contribute |
| Nutrition | schermata |  | Web application | Browser | The pages about nutrition plans, ingredients and calories. | wger/nutrition/urls.py, wger/nutrition/views, wger/nutrition/templates | `[{"at": "wger/core/templates/navigation.html:146", "has": "Nutrition"}]` |  |  |  |  |  |  |  |
| Nutrition plans | schermata |  | Nutrition | Browser | Overview, detail and diary of the nutrition plans, drawn by the React components. | wger/nutrition/urls.py::patterns_plan | `[{"at": "wger/core/templates/navigation.html:154", "has": "Nutrition plans"}]` |  |  |  |  |  |  | GET /nutrition/overview/, GET /nutrition/<uuid:id>/view/, GET /nutrition/<uuid:id>/diary/, GET /nutrition/<id>/<date>/ |
| Nutrition plan copy and PDF | servizio o API |  | Nutrition |  | The copy of a plan and its PDF. | wger/nutrition/views/plan.py | `[{"at": "wger/nutrition/urls.py:66", "has": "pdf"}]` |  |  |  |  |  |  | GET /nutrition/<uuid:pk>/copy, GET /nutrition/<uuid:id>/pdf |
| BMI calculator | schermata |  | Nutrition | Browser | The body mass index page, drawn by the React components. | wger/nutrition/urls.py::patterns_bmi | `[{"at": "wger/core/templates/navigation.html:163", "has": "BMI calculator"}]` |  |  |  |  |  |  | GET /nutrition/calculator/bmi/ |
| Daily calories calculator | schermata |  | Nutrition | Browser | The page that computes the basal rate and the daily calories. | wger/nutrition/views/calculator.py, wger/nutrition/templates/rate/form.html, wger/nutrition/static/js/nutrition.js | `[{"at": "wger/nutrition/templates/rate/form.html:17", "has": "Daily calories calculator"}]` |  |  |  |  |  |  | GET /nutrition/calculator/calories/, POST /nutrition/calculator/calories/bmr, POST /nutrition/calculator/calories/activities |
| Ingredient overview | schermata |  | Nutrition | Browser | The list and detail of the ingredients, with the forms that edit them and their units. | wger/nutrition/views/ingredient.py, wger/nutrition/views/unit_ingredient.py, wger/nutrition/templates/ingredient | `[{"at": "wger/nutrition/templates/ingredient/overview.html:10", "has": "Ingredient overview"}]` |  |  |  |  |  |  | GET /nutrition/ingredient/overview/, GET /nutrition/ingredient/<int:pk>/view/, GET /nutrition/ingredient/<int:pk>/view/<slug:slug>/, POST /nutrition/ingredient/add/, POST /nutrition/ingredient/<int:pk>/edit/, POST /nutrition/ingredient/<int:pk>/delete/, POST /nutrition/unit-to-ingredient/add/<int:ingredient_pk>/, POST /nutrition/unit-to-ingredient/<int:pk>/edit/, POST /nutrition/unit-to-ingredient/<int:pk>/delete/ |
| Weight overview | schermata |  | Web application | Browser | The body weight page, drawn by the React components. | wger/weight/urls.py | `[{"at": "wger/core/templates/navigation.html:200", "has": "Weight overview"}]` |  |  |  |  |  |  | GET /weight/overview |
| Weight CSV import and export | schermata |  | Web application | Browser | The form that imports weight entries from pasted text and the file that exports them. | wger/weight/views.py, wger/weight/forms.py, wger/weight/helpers.py, wger/weight/templates | `[{"at": "wger/weight/templates/import_csv_form.html:4", "has": "Import weight logs"}]` |  |  |  |  |  |  | GET /weight/export-csv/, GET /weight/import-csv/, POST /weight/import-csv/ |
| Measurements | schermata |  | Web application | Browser | The measurement categories and their entries, drawn by the React components. | wger/measurements/urls.py | `[{"at": "wger/core/templates/navigation.html:53", "has": "Measurements"}]` |  |  |  |  |  |  | GET /measurement/, GET /measurement/category/<uuid:pk> |
| Gallery | schermata |  | Web application | Browser | The progress photos of the user. | wger/gallery/views, wger/gallery/templates, wger/gallery/forms.py, wger/gallery/urls.py | `[{"at": "wger/gallery/templates/images/overview.html:6", "has": "Gallery"}]` |  |  |  |  |  |  | GET /gallery/overview, POST /gallery/add, POST /gallery/<int:pk>/edit, POST /gallery/<int:pk>/delete |
| Trophies | schermata |  | Web application | Browser | The trophies of the user, drawn by the React components. | wger/trophies/urls.py | `[{"at": "wger/core/templates/navigation.html:74", "has": "Trophies"}]` |  |  |  |  |  |  | GET /trophies/ |
| Account pages | schermata |  | Web application | Browser | Sign-in, registration and the settings of one's own account. | wger/core/views/user.py, wger/core/views/oidc.py, wger/core/templates/account, wger/core/templates/user | `[{"at": "wger/core/urls.py:69", "has": "patterns_user"}]` |  |  |  |  |  |  |  |
| Login | schermata |  | Account pages | Browser | The sign-in form, with a passkey and the enabled external providers. | wger/core/views/user.py::WgerLoginView, wger/core/templates/account/login.html, wger/core/templates/user/social_login.html | `[{"at": "wger/core/templates/account/login.html:29", "has": "Login"}]` |  |  |  |  |  |  | GET /user/login, POST /user/login |
| Register | schermata |  | Account pages | Browser | The registration form. | wger/core/views/user.py::WgerSignupView, wger/core/templates/account/signup.html | `[{"at": "wger/core/templates/account/signup.html:4", "has": "Register"}]` |  |  |  |  |  |  | GET /user/registration, POST /user/registration |
| Password Reset | schermata |  | Account pages | Browser | The pages that ask for a reset link and set a new password. | wger/core/templates/account/password_reset.html, wger/core/templates/account/password_reset_from_key.html, wger/core/templates/account/password_reset_from_key_done.html | `[{"at": "wger/core/templates/account/password_reset.html:4", "has": "Password Reset"}]` |  |  |  |  |  |  |  |
| Email address | schermata |  | Account pages | Browser | The page that changes and verifies the email address. | wger/core/templates/account/email_change.html | `[{"at": "wger/core/templates/account/email_change.html:4", "has": "Email address"}]` |  |  |  |  |  |  |  |
| Preferences | schermata |  | Account pages | Browser | The preferences of the user, with the links to security and deletion. | wger/core/views/user.py::preferences, wger/core/templates/user/preferences.html | `[{"at": "wger/core/templates/user/preferences.html:4", "has": "Preferences"}]` |  |  |  |  |  |  | GET /user/preferences, POST /user/preferences |
| Account deletion page | schermata |  | Account pages | Browser | The confirmation that deletes an account with its data. | wger/core/views/user.py::delete, wger/core/templates/user/delete_account.html | `[{"at": "wger/core/urls.py:72", "has": "user.delete"}]` |  |  |  |  |  |  | GET /user/delete, POST /user/delete, GET /user/<int:user_pk>/delete, POST /user/<int:user_pk>/delete |
| API access | schermata |  | Account pages | Browser | The page that creates and revokes the API key and the long-lived refresh tokens. | wger/core/views/user.py::api_key, wger/core/templates/user/api_key.html | `[{"at": "wger/core/templates/user/api_key.html:4", "has": "API access"}]` |  |  |  |  |  |  | GET /user/api-key, POST /user/api-key |
| Connected applications | schermata |  | Account pages | Browser | The applications that have access to the account, and the button that takes it back. | wger/core/views/oidc.py, wger/core/templates/user/connected_applications.html | `[{"at": "wger/core/templates/user/connected_applications.html:4", "has": "Connected applications"}]` |  |  |  |  |  |  | GET /user/connected-applications, POST /user/connected-applications |
| Authorize | schermata |  | Account pages | Browser | The consent page shown before an application gets access. | wger/core/templates/idp/oidc/authorization_form.html | `[{"at": "wger/core/templates/idp/oidc/authorization_form.html:9", "has": "Authorize"}]` |  |  |  |  |  |  | GET /identity/o/authorize, POST /identity/o/authorize |
| Return to app | schermata |  | Account pages | Browser | The page that hands a refresh token to the mobile app. | wger/core/views/user.py::app_auth_handoff, wger/core/templates/user/app_auth_handoff.html | `[{"at": "wger/core/templates/user/app_auth_handoff.html:7", "has": "Return to app"}]` |  |  |  |  |  |  | GET /user/app-auth/ |
| Administration | schermata |  | Web application | Browser | The pages that maintain exercises, reference data and users. | wger/exercises/views, wger/core/views/languages.py, wger/core/views/license.py, wger/core/views/repetition_units.py, wger/core/views/weight_units.py, wger/trophies/views.py | `[{"at": "wger/core/templates/navigation.html:340", "has": "Administration"}]` |  |  |  |  |  |  |  |
| Exercise admin history | schermata |  | Administration | Browser | The changes users made to the exercises, with the button that reverts one. | wger/exercises/views/history.py, wger/exercises/templates/history/overview.html | `[{"at": "wger/exercises/templates/history/overview.html:7", "has": "Exercise admin history"}]` |  |  |  |  |  |  | GET /exercise/history/admin-control, POST /exercise/history/admin-control/revert/<int:history_pk>/<int:content_type_id> |
| Equipment list | schermata |  | Administration | Browser | The list of the equipment with its forms. | wger/exercises/views/equipment.py, wger/exercises/templates/equipment/admin-overview.html | `[{"at": "wger/exercises/templates/equipment/admin-overview.html:4", "has": "Equipment list"}]` |  |  |  |  |  |  | GET /exercise/equipment/list, POST /exercise/equipment/add, POST /exercise/equipment/<int:pk>/edit, POST /exercise/equipment/<int:pk>/delete |
| Muscle overview | schermata |  | Administration | Browser | The list of the muscles with its forms. | wger/exercises/views/muscles.py, wger/exercises/templates/muscles/admin-overview.html | `[{"at": "wger/exercises/templates/muscles/admin-overview.html:4", "has": "Muscle overview"}]` |  |  |  |  |  |  | GET /exercise/muscle/admin-overview/, POST /exercise/muscle/add/, POST /exercise/muscle/<int:pk>/edit/, POST /exercise/muscle/<int:pk>/delete/ |
| Categories | schermata |  | Administration | Browser | The list of the exercise categories with its forms. | wger/exercises/views/categories.py, wger/exercises/templates/categories/admin-overview.html | `[{"at": "wger/exercises/templates/categories/admin-overview.html:4", "has": "Categories"}]` |  |  |  |  |  |  | GET /exercise/category/list, POST /exercise/category/add/, POST /exercise/category/<int:pk>/edit/, POST /exercise/category/<int:pk>/delete/ |
| Languages | schermata |  | Administration | Browser | The list of the languages with its forms. | wger/core/views/languages.py, wger/core/templates/language | `[{"at": "wger/core/templates/language/overview.html:4", "has": "Languages"}]` |  |  |  |  |  |  | GET /language/list, GET /language/<int:pk>/view, POST /language/add, POST /language/<int:pk>/edit, POST /language/<int:pk>/delete |
| License list | schermata |  | Administration | Browser | The list of the content licences with its forms. | wger/core/views/license.py, wger/core/templates/license | `[{"at": "wger/core/templates/license/list.html:4", "has": "License list"}]` |  |  |  |  |  |  | GET /license/license/list, POST /license/license/add, POST /license/license/<int:pk>/edit, POST /license/license/<int:pk>/delete |
| Repetition units | schermata |  | Administration | Browser | The list of the repetition units with its forms. | wger/core/views/repetition_units.py, wger/core/templates/repetition_unit | `[{"at": "wger/core/templates/repetition_unit/list.html:4", "has": "Repetition units"}]` |  |  |  |  |  |  | GET /repetition-unit/list, POST /repetition-unit/add, POST /repetition-unit/<int:pk>/edit, POST /repetition-unit/<int:pk>/delete |
| Weight units | schermata |  | Administration | Browser | The list of the weight units with its forms. | wger/core/views/weight_units.py, wger/core/templates/weight_unit | `[{"at": "wger/core/templates/weight_unit/list.html:4", "has": "Weight units"}]` |  |  |  |  |  |  | GET /weight-unit/list, POST /weight-unit/add, POST /weight-unit/<int:pk>/edit, POST /weight-unit/<int:pk>/delete |
| Trophy administration | schermata |  | Administration | Browser | The list of all trophies for an administrator. | wger/trophies/views.py, wger/trophies/templates | `[{"at": "wger/trophies/views.py:41", "has": "trophies/overview.html"}]` |  |  |  |  |  |  | GET /trophies/admin |
| User list | schermata |  | Administration | Browser | The list of all users of the installation. | wger/core/views/user.py::UserListView, wger/core/templates/user/list.html | `[{"at": "wger/core/templates/user/list.html:4", "has": "User list"}]` |  |  |  |  |  |  | GET /user/list |
| Gym management | schermata |  | Web application | Browser | The pages with which trainers and managers run a gym. | wger/gym, wger/mailer, wger/config | `[{"at": "wger/urls.py:280", "has": "wger.gym.urls"}]` |  |  |  |  |  |  |  |
| Gym list | schermata |  | Gym management | Browser | The gyms of the installation, with their forms and the default gym. | wger/gym/views/gym.py::GymListView, wger/gym/templates/gym/list.html, wger/config/views/gym_config.py | `[{"at": "wger/gym/templates/gym/list.html:6", "has": "Gym list"}]` |  |  |  |  |  |  | GET /gym/list, POST /gym/add, POST /gym/<int:pk>/edit, POST /gym/<int:pk>/delete, POST /config/gym-config/edit |
| Gym members | schermata |  | Gym management | Browser | The members and staff of one gym, with the forms that add them, change roles and export them. | wger/gym/views/gym.py, wger/gym/views/config.py, wger/gym/views/admin_config.py, wger/gym/views/export.py, wger/gym/templates/gym | `[{"at": "wger/gym/views/gym.py:122", "has": "gym/member_list.html"}]` |  |  |  |  |  |  | GET /gym/<int:pk>/members, POST /gym/<int:gym_pk>/add-member, POST /gym/user/<int:user_pk>/permission-edit, POST /gym/user/<int:user_pk>/reset-user-password, GET /gym/export/users/<int:gym_pk>, GET /gym/new-user-data/view, GET /gym/new-user-data/export |
| Member overview | schermata |  | Gym management | Browser | One member with routines, weight, nutrition, contracts, notes and documents, and the button to log in as that member. | wger/core/views/user.py::UserDetailView, wger/core/templates/user/overview.html, wger/gym/views/user_config.py | `[{"at": "wger/core/views/user.py:615", "has": "user/overview.html"}]` |  |  |  |  |  |  | GET /user/<int:pk>/overview, POST /user/<int:user_pk>/trainer-login, POST /user/<int:pk>/edit, POST /user/<int:pk>/activate, POST /user/<int:pk>/deactivate |
| Contracts | schermata |  | Gym management | Browser | The contracts of the members with their types and options. | wger/gym/views/contract.py, wger/gym/views/contract_type.py, wger/gym/views/contract_option.py, wger/gym/templates/contract, wger/gym/templates/contract_type, wger/gym/templates/contract_option | `[{"at": "wger/gym/templates/contract/list.html:4", "has": "Contracts"}]` |  |  |  |  |  |  | GET /gym/contract/list/<int:user_pk>, GET /gym/contract/view/<int:pk>, POST /gym/contract/add/<int:user_pk>, POST /gym/contract/edit/<int:pk>, GET /gym/contract-type/list/<int:gym_pk>, GET /gym/contract-option/list/<int:gym_pk> |
| Documents | schermata |  | Gym management | Browser | The documents uploaded for a member. | wger/gym/views/document.py, wger/gym/templates/document | `[{"at": "wger/gym/templates/document/list.html:4", "has": "Documents"}]` |  |  |  |  |  |  | GET /gym/document/list/user/<int:user_pk>, POST /gym/document/add/user/<int:user_pk>, POST /gym/document/<int:pk>/edit, POST /gym/document/<int:pk>/delete |
| User notes | schermata |  | Gym management | Browser | The notes of the staff about a member. | wger/gym/views/admin_notes.py, wger/gym/templates/admin_notes | `[{"at": "wger/gym/templates/admin_notes/list.html:4", "has": "User notes"}]` |  |  |  |  |  |  | GET /gym/notes/list/user/<int:user_pk>, POST /gym/notes/add/user/<int:user_pk>, POST /gym/notes/<int:pk>/edit, POST /gym/notes/<int:pk>/delete |
| Gym emails | schermata |  | Gym management | Browser | The messages sent to all members of a gym, with their preview. | wger/mailer/views, wger/mailer/urls.py, wger/mailer/forms.py, wger/mailer/templates | `[{"at": "wger/mailer/templates/mailer/gym/overview.html:4", "has": "Email"}]` |  |  |  |  |  |  | GET /email/overview/gym/<int:gym_pk>, GET /email/add/gym/<int:gym_pk>, POST /email/add/gym/<int:gym_pk> |
| Routine API | servizio o API |  | REST API |  | Routines, templates, days, slots, entries and their progression settings. | wger/manager/api/views.py::RoutineViewSet, wger/manager/api/views.py::UserRoutineTemplateViewSet, wger/manager/api/views.py::PublicRoutineTemplateViewSet, wger/manager/api/views.py::RoutineDayViewSet, wger/manager/api/views.py::SlotViewSet, wger/manager/api/views.py::SlotEntryViewSet, wger/manager/api/views.py::AbstractConfigViewSet | `[{"at": "wger/urls.py:66", "has": "routine"}]` |  |  |  |  |  |  | GET /api/v2/routine/, POST /api/v2/routine/, GET /api/v2/routine/{pk}/date-sequence-gym/, GET /api/v2/templates/, GET /api/v2/public-templates/, POST /api/v2/day/, POST /api/v2/slot/, POST /api/v2/slot-entry/, POST /api/v2/weight-config/ |
| Workout diary API | servizio o API |  | REST API |  | The training sessions and the logged sets. | wger/manager/api/views.py::WorkoutSessionViewSet, wger/manager/api/views.py::WorkoutLogViewSet | `[{"at": "wger/urls.py:135", "has": "workoutlog"}]` |  |  |  |  |  |  | GET /api/v2/workoutsession/, POST /api/v2/workoutsession/, GET /api/v2/workoutlog/, POST /api/v2/workoutlog/ |
| Exercise API | servizio o API |  | REST API |  | The exercises with translations, images, videos, comments, muscles, categories and equipment. | wger/exercises/api/views.py | `[{"at": "wger/urls.py:153", "has": "exerciseinfo"}]` |  |  |  |  |  |  | GET /api/v2/exerciseinfo/, GET /api/v2/exercise/, POST /api/v2/exercise/, DELETE /api/v2/exercise/{pk}/, GET /api/v2/exerciseimage/, POST /api/v2/exerciseimage/, GET /api/v2/video/, GET /api/v2/deletion-log/, GET /api/v2/muscle/, GET /api/v2/equipment/, GET /api/v2/exercisecategory/ |
| Exercise submission API | servizio o API |  | REST API |  | The submission of a complete new exercise in one request. | wger/exercises/api/views.py::ExerciseSubmissionViewSet, wger/exercises/api/serializers.py::ExerciseSubmissionSerializer | `[{"at": "wger/urls.py:315", "has": "exercise-submission"}]` |  |  |  |  |  |  | POST /api/v2/exercise-submission/, POST /api/v2/check-language/ |
| Nutrition API | servizio o API |  | REST API |  | Nutrition plans, meals, meal items and the diary. | wger/nutrition/api/views.py::NutritionPlanViewSet, wger/nutrition/api/views.py::NutritionPlanInfoViewSet, wger/nutrition/api/views.py::MealViewSet, wger/nutrition/api/views.py::MealItemViewSet, wger/nutrition/api/views.py::LogItemViewSet | `[{"at": "wger/urls.py:225", "has": "nutritionplan"}]` |  |  |  |  |  |  | GET /api/v2/nutritionplan/, POST /api/v2/nutritionplan/, GET /api/v2/nutritionplaninfo/, POST /api/v2/meal/, POST /api/v2/mealitem/, POST /api/v2/nutritiondiary/ |
| Ingredient API | servizio o API |  | REST API |  | The food database: search, values, images, units and the feed other instances copy. | wger/nutrition/api/views.py::IngredientViewSet, wger/nutrition/api/views.py::IngredientInfoViewSet, wger/nutrition/api/views.py::IngredientSyncViewSet, wger/nutrition/api/views.py::ImageViewSet, wger/nutrition/api/views.py::IngredientWeightUnitViewSet, wger/nutrition/api/filtersets.py | `[{"at": "wger/urls.py:210", "has": "ingredient"}]` |  |  |  |  |  |  | GET /api/v2/ingredient/, GET /api/v2/ingredientinfo/, GET /api/v2/ingredient-sync/, GET /api/v2/ingredient-image/, GET /api/v2/ingredientweightunit/, GET /api/v2/ingredient/{pk}/get_values/ |
| Body weight API | servizio o API |  | REST API |  | The older endpoint for body weight, kept over the measurements. | wger/weight/api | `[{"at": "wger/urls.py:236", "has": "weightentry"}]` |  |  |  |  |  |  | GET /api/v2/weightentry/, POST /api/v2/weightentry/ |
| Measurements API | servizio o API |  | REST API |  | The measurement categories, their entries and the values condensed for charts. | wger/measurements/api | `[{"at": "wger/urls.py:243", "has": "measurement"}]` |  |  |  |  |  |  | GET /api/v2/measurement/, POST /api/v2/measurement/, GET /api/v2/measurement/aggregate/, GET /api/v2/measurement/value-counts/, POST /api/v2/measurement-category/ |
| Gallery API | servizio o API |  | REST API |  | The progress photos. | wger/gallery/api | `[{"at": "wger/urls.py:239", "has": "gallery"}]` |  |  |  |  |  |  | GET /api/v2/gallery/, POST /api/v2/gallery/ |
| Trophies API | servizio o API |  | REST API |  | The trophies, those earned and the statistics of the user. | wger/trophies/api | `[{"at": "wger/urls.py:254", "has": "trophy"}]` |  |  |  |  |  |  | GET /api/v2/trophy/, GET /api/v2/trophy/progress/, GET /api/v2/user-trophy/, GET /api/v2/user-statistics/ |
| Reference data API | servizio o API |  | REST API |  | Languages, licences, repetition units and weight units. | wger/core/api/views.py::LanguageViewSet, wger/core/api/views.py::LicenseViewSet, wger/core/api/views.py::RepetitionUnitViewSet, wger/core/api/views.py::RoutineWeightUnitViewSet | `[{"at": "wger/urls.py:138", "has": "language"}]` |  |  |  |  |  |  | GET /api/v2/language/, GET /api/v2/license/, GET /api/v2/setting-repetitionunit/, GET /api/v2/setting-weightunit/ |
| User profile API | servizio o API |  | REST API |  | The profile of the signed-in user and the verification email. | wger/core/api/views.py::UserProfileView, wger/core/api/views.py::VerifyEmailView | `[{"at": "wger/urls.py:321", "has": "userprofile"}]` |  |  |  |  |  |  | GET /api/v2/userprofile/, PATCH /api/v2/userprofile/, POST /api/v2/userprofile/, POST /api/v2/userprofile/verify-email/ |
| API token authentication | autenticazione |  | REST API |  | The ways a client proves who it is: API key, headless JWT, OpenID Connect token and simple JWT. | wger/utils/headless_auth.py, wger/utils/headless_long_lived.py, wger/utils/api_token.py, wger/utils/timezone_auth.py, wger/utils/oidc_auth.py::OidcTokenAuthentication | `[{"at": "settings/settings_global.py:527", "has": "DEFAULT_AUTHENTICATION_CLASSES"}]` |  |  |  |  |  |  | POST /api/v2/token/refresh, POST /api/v2/token/verify |
| OAuth2 and OpenID Connect provider | autenticazione |  | REST API |  | The provider that lets other applications act for a user, on only when a signing key is set. | wger/utils/oidc_auth.py | `[{"at": "wger/utils/oidc_auth.py:56", "has": "def authorization_view"}]` |  |  |  |  |  |  |  |
| PowerSync API | servizio o API |  | REST API |  | The token and the keys of the sync service and the upload of the rows changed on a device. | wger/core/api/powersync.py, wger/utils/powersync.py, wger/core/powersync.py, wger/manager/powersync.py, wger/measurements/powersync.py, wger/nutrition/powersync.py, wger/gallery/powersync.py | `[{"at": "wger/urls.py:365", "has": "upload-powersync-data"}]` |  |  |  |  |  |  | GET /api/v2/powersync-token, GET /api/v2/powersync-keys, PUT /api/v2/upload-powersync-data, PATCH /api/v2/upload-powersync-data, DELETE /api/v2/upload-powersync-data |
| Server information API | servizio o API |  | REST API |  | The version, the minimum versions and the permissions of the user. | wger/core/api/views.py::ApplicationVersionView, wger/core/api/views.py::PermissionView, wger/core/api/views.py::RequiredApplicationVersionView, wger/core/api/views.py::RequiredServerVersionView, wger/version.py | `[{"at": "wger/urls.py:335", "has": "api/v2/version/"}]` |  |  |  |  |  |  | GET /api/v2/version/, GET /api/v2/check-permission/, GET /api/v2/min-app-version/, GET /api/v2/min-server-version/ |
| API documentation | schermata |  | REST API | Browser | The OpenAPI schema with its Swagger and Redoc pages. | wger/utils/api_schema.py, wger/core/api/docs.py | `[{"at": "wger/urls.py:380", "has": "api/v2/schema/ui"}]` |  |  |  |  |  |  | GET /api/v2/schema, GET /api/v2/schema/ui, GET /api/v2/schema/redoc |
| Prometheus metrics | servizio o API |  | REST API |  | The metrics route, present only when the settings expose it. | wger/urls.py | `[{"at": "wger/urls.py:400", "has": "prometheus/"}]` |  |  |  |  |  |  | GET /prometheus/metrics |
| Guest access | funzionalità |  | Accounts and sign-in |  | The temporary account created when a visitor opens the dashboard or asks for demo entries. | wger/core/demo.py, wger/utils/middleware.py | `[{"at": "wger/core/demo.py:31", "has": "def create_temporary_user"}]` |  |  |  |  |  |  |  |
| Proxy sign-in | autenticazione |  | Accounts and sign-in |  | The sign-in from the headers of a trusted proxy. | wger/core/backends.py, wger/core/middleware.py::AuthProxyHeaderMiddleware | `[{"at": "wger/core/backends.py:32", "has": "class AuthProxyUserBackend"}]` |  |  |  |  |  |  |  |
| Trophy awarding | funzionalità |  | wger |  | The statistics of a user and the rules that award trophies after a workout. | wger/trophies/services, wger/trophies/checkers, wger/trophies/signals.py | `[{"at": "wger/trophies/services/trophy.py:87", "has": "def evaluate_trophy"}]` |  |  |  |  |  |  |  |
| Dynamic measurements | funzionalità |  | wger |  | The measurement categories whose rows are computed from other data. | wger/measurements/dynamic, wger/measurements/signals.py | `[{"at": "wger/measurements/dynamic/engine.py:49", "has": "def reconcile"}]` |  |  |  |  |  |  |  |
| Catalogue synchronisation | funzionalità |  | wger |  | The code that copies exercises, ingredients and their media from another instance or from Open Food Facts. | wger/exercises/sync.py, wger/nutrition/sync.py, wger/nutrition/extract_info, wger/utils/requests.py | `[{"at": "wger/exercises/sync.py:71", "has": "def sync_exercises"}]` |  |  |  |  |  |  |  |
| Routine cache reset | funzionalità |  | wger |  | The handlers that drop the cached routine when one of its parts changes. | wger/manager/signals.py | `[{"at": "wger/manager/signals.py:83", "has": "def update_cache_routine"}]` |  |  |  |  |  |  |  |
| Expired JWT token cleanup | lavoro a orario |  | Background worker |  | Deletes the expired refresh tokens once a day. | wger/core/tasks.py::flush_expired_jwt_tokens_task | `[{"at": "wger/core/tasks.py:103", "has": "flush_expired_jwt_tokens_task"}]` |  |  |  |  |  |  |  |
| Expired session cleanup | lavoro a orario |  | Background worker |  | Deletes the expired sessions once a day. | wger/core/tasks.py::flush_expired_long_lived_sessions_task | `[{"at": "wger/core/tasks.py:111", "has": "flush_expired_long_lived_sessions_task"}]` |  |  |  |  |  |  |  |
| Expired OIDC token cleanup | lavoro a orario |  | Background worker |  | Deletes the expired tokens of the provider once a day. | wger/core/tasks.py::flush_expired_oidc_tokens_task | `[{"at": "wger/core/tasks.py:119", "has": "flush_expired_oidc_tokens_task"}]` |  |  |  |  |  |  |  |
| Exercise synchronisation | lavoro a orario |  | Background worker |  | Copies the exercises from the upstream instance once a week, when enabled. | wger/exercises/tasks.py::sync_exercises_task | `[{"at": "wger/exercises/tasks.py:85", "has": "SYNC_EXERCISES_CELERY"}]` |  |  |  |  |  |  |  |
| Exercise image download | lavoro a orario |  | Background worker |  | Copies the exercise images once a week, when enabled. | wger/exercises/tasks.py::sync_images_task | `[{"at": "wger/exercises/tasks.py:96", "has": "SYNC_EXERCISE_IMAGES_CELERY"}]` |  |  |  |  |  |  |  |
| Exercise video download | lavoro a orario |  | Background worker |  | Copies the exercise videos once a week, when enabled. | wger/exercises/tasks.py::sync_videos_task | `[{"at": "wger/exercises/tasks.py:107", "has": "SYNC_EXERCISE_VIDEOS_CELERY"}]` |  |  |  |  |  |  |  |
| Exercise cache warm-up | lavoro a orario |  | Background worker |  | Fills the cache of the exercise API once a week, when enabled. | wger/exercises/tasks.py::cache_api_exercises_task | `[{"at": "wger/exercises/tasks.py:118", "has": "CACHE_API_EXERCISES_CELERY"}]` |  |  |  |  |  |  |  |
| Ingredient synchronisation | lavoro a orario |  | Background worker |  | Copies the ingredients once a month, when enabled. | wger/nutrition/tasks.py::sync_ingredients_bulk_or_api_task | `[{"at": "wger/nutrition/tasks.py:215", "has": "SYNC_INGREDIENTS_CELERY"}]` |  |  |  |  |  |  |  |
| Ingredient dump export | lavoro a orario |  | Background worker |  | Writes the ingredient dump for other instances twice a month, when enabled. | wger/nutrition/tasks.py::export_ingredients_dump_task | `[{"at": "wger/nutrition/tasks.py:227", "has": "EXPORT_INGREDIENTS_BULK_CELERY"}]` |  |  |  |  |  |  |  |
| Open Food Facts daily delta | lavoro a orario |  | Background worker |  | Imports the latest product changes once a day, when enabled. | wger/nutrition/tasks.py::sync_off_daily_delta | `[{"at": "wger/nutrition/tasks.py:239", "has": "SYNC_OFF_DAILY_DELTA_CELERY"}]` |  |  |  |  |  |  |  |
| Dynamic measurement reconciliation | lavoro a orario |  | Background worker |  | Recomputes all computed measurement categories once a day. | wger/measurements/tasks.py::reconcile_all_dynamic_categories_task | `[{"at": "wger/measurements/tasks.py:75", "has": "reconcile_all_dynamic_categories_task"}]` |  |  |  |  |  |  |  |
| Email delivery task | coda |  | Background worker |  | Sends one queued message. | wger/core/tasks.py::send_email_task | `[{"at": "wger/core/tasks.py:48", "has": "def send_email_task"}]` |  |  |  |  |  |  |  |
| Ingredient image task | coda |  | Background worker |  | Fetches the image of one ingredient in use. | wger/nutrition/tasks.py::fetch_ingredient_image_task | `[{"at": "wger/nutrition/tasks.py:61", "has": "def fetch_ingredient_image_task"}]` |  |  |  |  |  |  |  |
| Ingredient range task | coda |  | Background worker |  | Splits the ingredient synchronisation in ranges and copies each one. | wger/nutrition/tasks.py::sync_ingredient_id_range_task, wger/nutrition/tasks.py::sync_all_ingredients_chunked_task | `[{"at": "wger/nutrition/tasks.py:84", "has": "def sync_ingredient_id_range_task"}]` |  |  |  |  |  |  |  |
| Trophy evaluation task | coda |  | Background worker |  | Evaluates the trophies of one user. | wger/trophies/tasks.py::evaluate_user_trophies_task | `[{"at": "wger/trophies/tasks.py:45", "has": "def evaluate_user_trophies_task"}]` |  |  |  |  |  |  |  |
| Dynamic category task | coda |  | Background worker |  | Recomputes one computed measurement category. | wger/measurements/tasks.py::reconcile_dynamic_category_task | `[{"at": "wger/measurements/tasks.py:40", "has": "def reconcile_dynamic_category_task"}]` |  |  |  |  |  |  |  |
| Celery monitor | schermata |  | Background worker | Browser | The Flower page that shows the tasks. | extras/docker/production/celery/start-flower | `[{"at": "extras/docker/production/celery/start-flower:6", "has": "flower"}]` |  |  |  |  |  |  |  |
| Installation command line | funzionalità |  | Management commands |  | The wger command that prepares the database, the fixtures, the administrator and the assets. | wger/__main__.py, wger/tasks.py | `[{"at": "wger/tasks.py:80", "has": "def bootstrap"}]` |  |  |  |  |  |  |  |
| Product import commands | funzionalità |  | Management commands |  | The commands that import ingredients from Open Food Facts and USDA. | wger/nutrition/management/products.py, wger/nutrition/management/commands/import-off-products.py, wger/nutrition/management/commands/import-usda-products.py, wger/nutrition/management/commands/find-deleted-off-products.py | `[{"at": "wger/nutrition/management/commands/import-off-products.py:54", "has": "Import an Open Food Facts dump"}]` |  |  |  |  |  |  |  |
| Catalogue commands | funzionalità |  | Management commands |  | The commands that copy the catalogue from another instance. | wger/exercises/management/commands/sync-exercises.py, wger/exercises/management/commands/download-exercise-images.py, wger/exercises/management/commands/download-exercise-videos.py, wger/exercises/management/commands/warmup-exercise-api-cache.py, wger/nutrition/management/commands/sync-ingredients.py, wger/nutrition/management/commands/sync-ingredients-async.py, wger/nutrition/management/commands/sync-ingredients-bulk.py, wger/nutrition/management/commands/export-ingredients.py, wger/nutrition/management/commands/download-ingredient-images.py | `[{"at": "wger/exercises/management/commands/sync-exercises.py:38", "has": "Synchronizes exercise data"}]` |  |  |  |  |  |  |  |
| Demo data generators | funzionalità |  | Management commands |  | The commands that fill the database with sample entries. | wger/core/management/commands/dummy-generator.py, wger/core/management/commands/dummy-generator-users.py, wger/gym/management/commands/dummy-generator-gyms.py, wger/manager/management/commands/dummy-generator-routines.py, wger/manager/management/commands/dummy-generator-workout-diary.py, wger/measurements/management/commands, wger/nutrition/management/commands/dummy-generator-nutrition.py | `[{"at": "wger/manager/management/commands/dummy-generator-routines.py:53", "has": "Dummy generator for routines"}]` |  |  |  |  |  |  |  |
| Key and sync setup commands | funzionalità |  | Management commands |  | The commands that create signing keys, the storage of the sync service and the site address. | wger/core/management/commands/generate-jwt-keys.py, wger/core/management/commands/generate-oidc-key.py, wger/core/management/commands/setup-powersync-storage.py, wger/core/management/commands/set-site-url.py | `[{"at": "wger/core/management/commands/setup-powersync-storage.py:29", "has": "PowerSync bucket storage"}]` |  |  |  |  |  |  |  |
| Routine reminder emails | lavoro a orario |  | Management commands |  | Reminds users of an expired routine; daily in the demo image. | wger/manager/management/commands/email-reminders.py | `[{"at": "extras/docker/demo/crontab:4", "has": "email-reminders"}]` |  |  |  |  |  |  |  |
| Weight reminder emails | funzionalità |  | Management commands |  | Reminds users to enter their weight. | wger/weight/management/commands/email-weight-reminder.py | `[{"at": "wger/weight/management/commands/email-weight-reminder.py:37", "has": "remind the user to enter the weight"}]` |  |  |  |  |  |  |  |
| Inactive member emails | lavoro a orario |  | Management commands |  | Tells trainers which members are inactive; daily in the demo image. | wger/gym/management/commands/inactive-members.py | `[{"at": "extras/docker/demo/crontab:6", "has": "inactive-members"}]` |  |  |  |  |  |  |  |
| Guest account cleanup | lavoro a orario |  | Management commands |  | Deletes the guest accounts older than a week; weekly in the demo image. | wger/core/management/commands/delete-temp-users.py | `[{"at": "extras/docker/demo/crontab:3", "has": "delete-temp-users"}]` |  |  |  |  |  |  |  |
| Mass email delivery | funzionalità |  | Management commands |  | Sends the prepared messages of the gyms, a hundred at a time. | wger/mailer/management/commands/send-mass-emails.py | `[{"at": "wger/mailer/management/commands/send-mass-emails.py:28", "has": "Sends the prepared mass emails"}]` |  |  |  |  |  |  |  |
| User account | entità |  | Database | Database | The Django user with name, email and password hash. | wger/core/fixtures/users.json | `[{"at": "wger/core/demo.py:39", "has": "User.objects.create_user"}]` |  |  |  |  |  |  |  |
| User profile | entità |  | Database | Database | The personal data and preferences of a user. | wger/core/models/profile.py | `[{"at": "wger/core/models/profile.py:92", "has": "class UserProfile"}]` |  |  |  |  |  |  |  |
| User activity | entità |  | Database | Database | The date of the last activity of a user. | wger/core/models/cache.py | `[{"at": "wger/core/models/cache.py:22", "has": "class UserCache"}]` |  |  |  |  |  |  |  |
| Long-lived session | entità |  | Database | Database | The index of the sessions behind long-lived refresh tokens. | wger/core/models/long_lived_session.py | `[{"at": "wger/core/models/long_lived_session.py:23", "has": "class LongLivedSession"}]` |  |  |  |  |  |  |  |
| API key | entità |  | Database | Database | The permanent token of a user, a row of Django REST framework. | wger/utils/api_token.py::create_token | `[{"at": "wger/utils/api_token.py:49", "has": "Token.objects.create"}]` |  |  |  |  |  |  |  |
| Application grant | entità |  | Database | Database | The tokens given to an application, rows of allauth. | wger/core/views/oidc.py::connected_applications | `[{"at": "wger/core/views/oidc.py:77", "has": "Token.objects.valid()"}]` |  |  |  |  |  |  |  |
| Language | entità |  | Database | Database | A language of the content. | wger/core/models/language.py | `[{"at": "wger/core/models/language.py:23", "has": "class Language"}]` |  |  |  |  |  |  |  |
| License | entità |  | Database | Database | A licence of the content. | wger/core/models/license.py | `[{"at": "wger/core/models/license.py:22", "has": "class License"}]` |  |  |  |  |  |  |  |
| Unit | entità |  | Database | Database | A repetition or weight unit. | wger/core/models/rep_unit.py, wger/core/models/weight_unit.py | `[{"at": "wger/core/models/rep_unit.py:22", "has": "class RepetitionUnit"}]` |  |  |  |  |  |  |  |
| Exercise | entità |  | Database | Database | An exercise with its translations, aliases and comments. | wger/exercises/models/base.py, wger/exercises/models/translation.py, wger/exercises/models/exercise_alias.py, wger/exercises/models/comment.py | `[{"at": "wger/exercises/models/base.py:90", "has": "class Exercise"}]` |  |  |  |  |  |  |  |
| Exercise classification | entità |  | Database | Database | The categories, muscles and equipment. | wger/exercises/models/category.py, wger/exercises/models/muscle.py, wger/exercises/models/equipment.py | `[{"at": "wger/exercises/models/category.py:21", "has": "class ExerciseCategory"}]` |  |  |  |  |  |  |  |
| Exercise image | entità |  | Database | Database | An image of an exercise. | wger/exercises/models/image.py | `[{"at": "wger/exercises/models/image.py:46", "has": "class ExerciseImage"}]` |  |  |  |  |  |  |  |
| Exercise video | entità |  | Database | Database | A video of an exercise. | wger/exercises/models/video.py | `[{"at": "wger/exercises/models/video.py:95", "has": "class ExerciseVideo"}]` |  |  |  |  |  |  |  |
| Deletion log | entità |  | Database | Database | The exercises and parts deleted, which other instances follow. | wger/exercises/models/deletion_log.py | `[{"at": "wger/exercises/models/deletion_log.py:23", "has": "class DeletionLog"}]` |  |  |  |  |  |  |  |
| Routine | entità |  | Database | Database | A routine with its days, slots, entries and progression settings. | wger/manager/models/routine.py, wger/manager/models/day.py, wger/manager/models/slot.py, wger/manager/models/slot_entry.py, wger/manager/models/abstract_config.py, wger/manager/models/label.py | `[{"at": "wger/manager/models/routine.py:60", "has": "class Routine"}]` |  |  |  |  |  |  |  |
| Workout session | entità |  | Database | Database | One training session. | wger/manager/models/session.py | `[{"at": "wger/manager/models/session.py:32", "has": "class WorkoutSession"}]` |  |  |  |  |  |  |  |
| Workout log | entità |  | Database | Database | One logged set. | wger/manager/models/log.py | `[{"at": "wger/manager/models/log.py:48", "has": "class WorkoutLog"}]` |  |  |  |  |  |  |  |
| Nutrition plan | entità |  | Database | Database | A nutrition plan with its meals and their items. | wger/nutrition/models/plan.py, wger/nutrition/models/meal.py, wger/nutrition/models/meal_item.py | `[{"at": "wger/nutrition/models/plan.py:39", "has": "class NutritionPlan"}]` |  |  |  |  |  |  |  |
| Nutrition diary entry | entità |  | Database | Database | One thing eaten. | wger/nutrition/models/log.py | `[{"at": "wger/nutrition/models/log.py:39", "has": "class LogItem"}]` |  |  |  |  |  |  |  |
| Ingredient | entità |  | Database | Database | A food with its nutrients and units. | wger/nutrition/models/ingredient.py, wger/nutrition/models/ingredient_category.py, wger/nutrition/models/ingredient_weight_unit.py | `[{"at": "wger/nutrition/models/ingredient.py:62", "has": "class Ingredient"}]` |  |  |  |  |  |  |  |
| Ingredient image | entità |  | Database | Database | The image of a food. | wger/nutrition/models/image.py | `[{"at": "wger/nutrition/models/image.py:44", "has": "class Image"}]` |  |  |  |  |  |  |  |
| Measurement category | entità |  | Database | Database | What is measured, body weight included. | wger/measurements/models/category.py | `[{"at": "wger/measurements/models/category.py:151", "has": "class Category"}]` |  |  |  |  |  |  |  |
| Measurement | entità |  | Database | Database | One measured value, body weight included. | wger/measurements/models/measurement.py | `[{"at": "wger/measurements/models/measurement.py:51", "has": "class Measurement"}]` |  |  |  |  |  |  |  |
| Gallery image | entità |  | Database | Database | A progress photo. | wger/gallery/models/image.py | `[{"at": "wger/gallery/models/image.py:37", "has": "class Image"}]` |  |  |  |  |  |  |  |
| Gym | entità |  | Database | Database | A gym with its settings and those of its members and staff. | wger/gym/models/gym.py, wger/gym/models/gym_config.py, wger/gym/models/user_config.py, wger/config/models/gym_config.py | `[{"at": "wger/gym/models/gym.py:26", "has": "class Gym"}]` |  |  |  |  |  |  |  |
| Contract | entità |  | Database | Database | The contract of a member, with its type and options. | wger/gym/models/contract.py | `[{"at": "wger/gym/models/contract.py:130", "has": "class Contract"}]` |  |  |  |  |  |  |  |
| Member document | entità |  | Database | Database | A document uploaded for a member. | wger/gym/models/user_document.py | `[{"at": "wger/gym/models/user_document.py:33", "has": "class UserDocument"}]` |  |  |  |  |  |  |  |
| Member note | entità |  | Database | Database | A note of the staff about a member. | wger/gym/models/admin_user_note.py | `[{"at": "wger/gym/models/admin_user_note.py:23", "has": "class AdminUserNote"}]` |  |  |  |  |  |  |  |
| Email log | entità |  | Database | Database | A message written for the members of a gym. | wger/mailer/models/log.py | `[{"at": "wger/mailer/models/log.py:25", "has": "class Log"}]` |  |  |  |  |  |  |  |
| Queued mass email | entità |  | Database | Database | A recipient that has not received the message yet. | wger/mailer/models/cron.py | `[{"at": "wger/mailer/models/cron.py:24", "has": "class CronEntry"}]` |  |  |  |  |  |  |  |
| Trophy | entità |  | Database | Database | An achievement and its rule. | wger/trophies/models/trophy.py | `[{"at": "wger/trophies/models/trophy.py:24", "has": "class Trophy"}]` |  |  |  |  |  |  |  |
| Earned trophy | entità |  | Database | Database | A trophy a user has. | wger/trophies/models/user_trophy.py | `[{"at": "wger/trophies/models/user_trophy.py:32", "has": "class UserTrophy"}]` |  |  |  |  |  |  |  |
| User statistics | entità |  | Database | Database | The totals and streaks of a user. | wger/trophies/models/user_statistics.py | `[{"at": "wger/trophies/models/user_statistics.py:22", "has": "class UserStatistics"}]` |  |  |  |  |  |  |  |
| Test workflow | altro |  | Build and release |  | Checks the migrations and runs the tests on three Python versions. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:70", "has": "./manage.py test"}]` |  |  |  |  |  |  |  |
| Code check workflows | altro |  | Build and release |  | Lint, formatting, Markdown and security checks. | .github/workflows/ruff.yml, .github/workflows/formatter.yml, .github/workflows/linter.yml, .github/workflows/codeql-analysis.yml, .github/linters | `[{"at": ".github/workflows/ruff.yml:34", "has": "ruff check"}]` |  |  |  |  |  |  |  |
| Image workflows | altro |  | Build and release |  | Build and publish the base, demo and server images. | .github/workflows/docker.yml, .github/workflows/docker-base.yml, .github/workflows/docker-demo.yml | `[{"at": ".github/workflows/docker.yml:107", "has": "extras/docker/production/Dockerfile"}]` |  |  |  |  |  |  |  |
| Base image | altro |  | Build and release |  | Ubuntu with the packages the other images need. | extras/docker/base | `[{"at": "extras/docker/base/Dockerfile:11", "has": "FROM ubuntu:24.04"}]` |  |  |  |  |  |  |  |
| Server image | altro |  | Build and release |  | The production image: web server, worker, scheduler and monitor, chosen by the start script. | extras/docker/production | `[{"at": "extras/docker/production/Dockerfile:114", "has": "entrypoint.sh"}]` |  |  |  |  |  |  |  |
| Demo image | altro |  | Build and release |  | A complete installation with Apache, cron and SQLite. | extras/docker/demo | `[{"at": "extras/docker/demo/Dockerfile:138", "has": "apache2ctl"}]` |  |  |  |  |  |  |  |
| Development image | altro |  | Build and release |  | The server image with development tools. | extras/docker/development | `[{"at": "extras/docker/development/Dockerfile:7", "has": "FROM wger/server:latest"}]` |  |  |  |  |  |  |  |
| Contributor list script | altro |  | Build and release |  | Writes the lists of contributors and translators of the repositories. | extras/authors | `[{"at": "extras/authors/generate_authors_api.py:23", "has": "REPOSITORIES"}]` |  |  |  |  |  |  |  |
| Fixture filter script | altro |  | Build and release |  | Splits a database dump into fixture files. | extras/scripts | `[{"at": "extras/scripts/filter-fixtures.py:34", "has": "def filter_dump"}]` |  |  |  |  |  |  |  |

## 4. Flows

### Sign-in with name and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login, Accounts and sign-in, User account, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Login button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Dashboard | the dashboard of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | user name or email and password | usa | wger/core/templates/account/login.html:31 | method="post" |
| 2 | Login | Accounts and sign-in | credentials | chiama | settings/settings_global.py:286 | WgerLoginForm |
| 3 | User account | Accounts and sign-in | account | legge | settings/settings_global.py:198 | ModelBackend |
| 4 | Login | Dashboard | signed-in session | chiama | settings/main.py:154 | LOGIN_REDIRECT_URL |

### Sign-in with a social provider

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login, Social login provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | button of the provider |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Social login provider | the sign-in starts at the provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | chosen provider | usa | wger/core/templates/user/social_login.html:7 | button |
| 2 | Login | Social login provider | sign-in request | chiama | wger/core/templates/user/social_login.html:5 | provider_login_url |

### Sign-in through an authentication proxy

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Authentication proxy, Proxy sign-in, User account, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Proxy sign-in | GET /user/login with the trusted header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Dashboard | the dashboard of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authentication proxy | Proxy sign-in | user name, email and display name headers | chiama | wger/core/middleware.py:110 | request.META.get(header_key) |
| 2 | User account | Proxy sign-in | account with that name | legge | wger/core/backends.py:57 | User.objects.get |
| 3 | Proxy sign-in | User account | new account, when allowed | scrive | wger/core/backends.py:62 | User.objects.create_user |
| 4 | Proxy sign-in | Dashboard | signed-in session | chiama | wger/core/middleware.py:155 | core:dashboard |

### Registration of an account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Landing page, Register, Accounts and sign-in, Google reCAPTCHA, Cloudflare Turnstile, User account, User profile, User activity, Measurement category, Gym, Outgoing email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Register | registration form |
| controllo dell'interfaccia | Landing page | sign-up form of the landing page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | a new account |
| evento emesso | Outgoing email | the confirmation email |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Register | name, email and password | usa | wger/core/templates/account/signup.html:12 | core:user:registration |
| 2 | Landing page | Register | sign-up form | chiama | wger/software/templates/features.html:353 | core:user:registration |
| 3 | Register | Accounts and sign-in | sign-up form | chiama | settings/settings_global.py:287 | WgerSignupForm |
| 4 | Accounts and sign-in | Google reCAPTCHA | captcha answer | chiama | wger/core/captcha.py:131 | ReCaptchaField( |
| 5 | Accounts and sign-in | Cloudflare Turnstile | captcha token | chiama | wger/core/captcha.py:95 | requests.post |
| 6 | Accounts and sign-in | User account | new account | scrive | wger/core/account_adapter.py:70 | super().save_user |
| 7 | Accounts and sign-in | User profile | new profile | scrive | wger/core/signals.py:44 | UserProfile.objects.create |
| 8 | Accounts and sign-in | User activity | empty activity | scrive | wger/core/signals.py:54 | UserCache.objects.create |
| 9 | Accounts and sign-in | Measurement category | body weight category | scrive | wger/core/signals.py:45 | get_or_create_body_weight |
| 10 | Gym | Accounts and sign-in | default gym | legge | wger/core/account_adapter.py:77 | gym_config |
| 11 | Accounts and sign-in | Outgoing email | confirmation email | chiama | wger/core/account_adapter.py:122 | super().send_mail |

### Password reset by email

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Password Reset, Accounts and sign-in, Outgoing email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password Reset | reset form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Outgoing email | an email with the reset link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Password Reset | email address | usa | wger/core/templates/account/password_reset.html:12 | account_reset_password |
| 2 | Password Reset | Accounts and sign-in | reset request | chiama | settings/settings_global.py:288 | WgerResetPasswordForm |
| 3 | Accounts and sign-in | Outgoing email | reset link | chiama | wger/core/account_adapter.py:120 | super().send_mail |

### Email address verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Email address, User profile API, Accounts and sign-in, Outgoing email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Email address | email form |
| rotta | User profile API | POST /api/v2/userprofile/verify-email/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Outgoing email | the confirmation email |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Email address | email address | usa | wger/core/templates/account/email_change.html:50 | account_email |
| 2 | User profile API | Accounts and sign-in | request to verify | chiama | wger/core/api/views.py:172 | send_confirmation |
| 3 | Accounts and sign-in | Outgoing email | confirmation link | chiama | wger/core/account_adapter.py:122 | super().send_mail |

### Guest account with demo entries

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Landing page, Guest access, Dashboard, User account, User profile, Demo data generators |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Landing page | Try wger now |
| rotta | Dashboard | GET /dashboard without a session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | a temporary account with sample data |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Landing page | Try wger now | usa | wger/software/templates/features.html:289 | Try wger now |
| 2 | Landing page | Guest access | request of demo entries | chiama | wger/software/templates/features.html:285 | core:user:demo-entries |
| 3 | Guest access | User account | temporary account | scrive | wger/core/demo.py:39 | create_user |
| 4 | Guest access | User profile | temporary mark | scrive | wger/core/demo.py:42 | is_temporary = True |
| 5 | Guest access | Demo data generators | user id | chiama | wger/core/demo.py:54 | call_command( |
| 6 | Guest access | Dashboard | signed-in guest | chiama | wger/core/views/misc.py:79 | core:dashboard |
| 7 | Dashboard | Guest access | first visit without an account | chiama | wger/utils/middleware.py:69 | create_temporary_user(request) |

### Guest account removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Guest account cleanup, User profile, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Guest account cleanup | @weekly, as the crontab of the demo image declares |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | old guest accounts are deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User profile | Guest account cleanup | temporary profiles | legge | wger/core/management/commands/delete-temp-users.py:34 | is_temporary=True |
| 2 | Guest account cleanup | User account | deletion after a week | scrive | wger/core/management/commands/delete-temp-users.py:41 | user.delete() |

### Guest account removal at sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Accounts and sign-in, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts and sign-in | Logout |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | the guest account is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Accounts and sign-in | sign-out | attiva | wger/core/templates/navigation.html:295 | account_logout |
| 2 | Accounts and sign-in | User account | deletion of the guest | scrive | wger/core/signals.py:89 | user.delete() |

### Sign-in hand-over to the mobile app

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Mobile app, Return to app, API token authentication, Long-lived session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Return to app | GET /user/app-auth/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Mobile app | the refresh token of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile app | Return to app | state of the hand-over | chiama | wger/core/views/user.py:590 | request.GET.get('state' |
| 2 | Return to app | API token authentication | signed-in user | chiama | wger/core/views/user.py:585 | mint_long_lived_refresh_token( |
| 3 | API token authentication | Long-lived session | session of the token | scrive | wger/utils/headless_long_lived.py:85 | LongLivedSession.objects.update_or_create |
| 4 | Return to app | Mobile app | refresh token | trasferisce | wger/core/templates/user/app_auth_handoff.html:5 | return_uri |

### API key creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, API access, API token authentication, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API access | new API key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | API key | a key that clients can send |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | API access | request of a new key | usa | wger/core/templates/user/api_key.html:151 | new_key |
| 2 | API access | API token authentication | user | chiama | wger/core/views/user.py:516 | create_token(request.user |
| 3 | API token authentication | API key | new key | scrive | wger/utils/api_token.py:49 | Token.objects.create |

### API key revocation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, API access, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API access | delete API key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | API key | the key no longer works |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | API access | request to delete the key | usa | wger/core/templates/user/api_key.html:170 | delete_key |
| 2 | API access | API key | deletion | scrive | wger/core/views/user.py:522 | Token.objects.filter |

### Long-lived refresh token creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, API access, API token authentication, Long-lived session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API access | new refresh token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | API access | the token, shown once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | API access | request of a new refresh token | usa | wger/core/templates/user/api_key.html:30 | new_refresh_token |
| 2 | API access | API token authentication | user and lifetime | chiama | wger/core/views/user.py:533 | mint_long_lived_refresh_token( |
| 3 | API token authentication | Long-lived session | session of the token | scrive | wger/utils/headless_long_lived.py:85 | LongLivedSession.objects.update_or_create |

### Refresh token revocation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, API access, API token authentication, Long-lived session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API access | revoke |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Long-lived session | the token no longer works |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | API access | token to revoke | usa | wger/core/templates/user/api_key.html:83 | revoke_refresh_token |
| 2 | API access | API token authentication | session of the token | chiama | wger/core/views/user.py:543 | revoke_long_lived_session( |
| 3 | API token authentication | Long-lived session | deletion | scrive | wger/utils/headless_long_lived.py:134 | entry.delete() |

### Member activation and deactivation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Trainer, Member overview, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Member overview | deactivate or activate, then confirm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | the member can or cannot sign in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Trainer | Member overview | member to deactivate or activate | usa | wger/core/templates/user/overview.html:233 | core:user:deactivate |
| 2 | Member overview | User account | active state | scrive | wger/core/views/user.py:367 | edit_user.save() |

### Access grant to an application

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | OAuth client application, OAuth2 and OpenID Connect provider, Authorize, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OAuth2 and OpenID Connect provider | GET /identity/o/authorize |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Authorize | the consent page, whose answer the provider handles |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OAuth client application | OAuth2 and OpenID Connect provider | authorization request | chiama | wger/urls.py:311 | identity/o/authorize |
| 2 | OAuth2 and OpenID Connect provider | Authorize | scopes asked for | chiama | wger/utils/oidc_auth.py:71 | authorization( |
| 3 | User | Authorize | consent | usa | wger/core/templates/idp/oidc/authorization_form.html:27 | idp:oidc:authorization |

### Access withdrawal from an application

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Connected applications, Application grant |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connected applications | disconnect |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Application grant | the application has no access |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Connected applications | application to disconnect | usa | wger/core/templates/user/connected_applications.html:43 | hx-post |
| 2 | Application grant | Connected applications | granted tokens | legge | wger/core/views/oidc.py:77 | Token.objects.valid() |
| 3 | Connected applications | Application grant | deletion | scrive | wger/core/views/oidc.py:129 | tokens.delete() |

### Trainer sign-in as a member

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Trainer, Member overview, Accounts and sign-in, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Member overview | log in as this user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Accounts and sign-in | the trainer acts as the member and can switch back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Trainer | Member overview | member to act for | usa | wger/core/templates/user/overview.html:491 | core:user:trainer-login |
| 2 | Member overview | Accounts and sign-in | session of the member | chiama | wger/core/views/user.py:250 | django_login( |
| 3 | User account | Member overview | member | legge | wger/core/views/user.py:205 | get_object_or_404(User |

### Preference change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Preferences, User profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Preferences | save preferences |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User profile | the profile holds the new preferences |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Preferences | preferences | usa | wger/core/views/user.py:307 | request.method == 'POST' |
| 2 | Preferences | User profile | preferences | scrive | wger/core/views/user.py:312 | form.save() |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Account deletion page, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account deletion page | delete account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | the account and its data are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Account deletion page | password or user name | usa | wger/core/views/user.py:178 | form.is_valid() |
| 2 | Account deletion page | User account | deletion | scrive | wger/core/views/user.py:179 | user.delete() |

### Routine editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Routines, React components, Routine API, Routine, Routine cache reset, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Routines | GET /routine/overview |
| rotta | Routine API | POST /api/v2/routine/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Routine | the routine is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Routines | routine page | usa | wger/core/templates/navigation.html:31 | manager:routine:overview |
| 2 | Routines | React components | page to draw | chiama | wger/core/templates/react/react-page.html:32 | div_id |
| 3 | Routine API | Routine | routine of the user | scrive | wger/manager/api/views.py:125 | serializer.save(user=self.request.user) |
| 4 | Routine | Routine cache reset | change of the routine | attiva | wger/manager/signals.py:148 | update_cache_routine |
| 5 | Routine cache reset | Application cache | removal of the cached sequence | scrive | wger/manager/helpers.py:191 | cache.delete |

### Routine day sequence

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Routine API, Application cache, Routine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Routine API | GET /api/v2/routine/{pk}/date-sequence-gym/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Routine API | what to train on each day |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application cache | Routine API | cached sequence | legge | wger/manager/api/views.py:155 | cache.get(cache_key) |
| 2 | Routine | Routine API | days and sets | legge | wger/manager/api/views.py:130 | get_date_sequence |
| 3 | Routine API | Application cache | computed sequence | scrive | wger/manager/api/views.py:160 | cache.set(cache_key |

### Routine copy

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Routine copy and exports, Routine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Routine copy and exports | GET /routine/<int:pk>/copy |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Routine | a copy that belongs to the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Routine | Routine copy and exports | routine to copy | legge | wger/manager/views/routine.py:48 | get_object_or_404(Routine |
| 2 | Routine copy and exports | Routine | copied routine | scrive | wger/manager/views/routine.py:77 | routine_copy.save() |

### Routine PDF export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Routine copy and exports, Routine, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Routine copy and exports | GET /routine/<int:pk>/pdf/log |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Browser | a PDF of the routine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Routine | Routine copy and exports | routine | legge | wger/manager/views/pdf.py:62 | get_object_or_404(Routine |
| 2 | Routine copy and exports | Browser | PDF file | trasferisce | wger/manager/views/pdf.py:65 | application/pdf |

### Routine calendar export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Routine copy and exports, Routine, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Routine copy and exports | GET /routine/<int:pk>/ical |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Browser | a calendar of the training days |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Routine | Routine copy and exports | routine | legge | wger/manager/views/ical.py:95 | get_object_or_404(Routine |
| 2 | Routine copy and exports | Browser | iCalendar file | trasferisce | wger/manager/views/ical.py:104 | text/calendar |

### Workout logging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Workout diary API, Workout log, Workout session, User activity, Routine cache reset, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Workout diary API | POST /api/v2/workoutlog/ |
| rotta | Workout diary API | POST /api/v2/workoutsession/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Workout log | the set is in the diary |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workout diary API | Workout log | logged set | scrive | wger/manager/api/views.py:318 | serializer.save(user=self.request.user) |
| 2 | Workout diary API | Workout session | session | scrive | wger/manager/api/views.py:284 | serializer.save(user=self.request.user) |
| 3 | Workout log | Routine cache reset | new set | attiva | wger/manager/signals.py:143 | handle_workout_log_change |
| 4 | Workout session | Routine cache reset | new session | attiva | wger/manager/signals.py:142 | handle_workout_session_change |
| 5 | Routine cache reset | User activity | date of the last activity | scrive | wger/manager/signals.py:80 | usercache.save() |
| 6 | Routine cache reset | Application cache | removal of the cached logs | scrive | wger/manager/signals.py:111 | cache.delete |

### Trophy award after a workout

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Workout log, Workout session, Trophy awarding, User statistics, Task queue, Trophy evaluation task, Trophy, Earned trophy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Trophy awarding | a workout log or session is saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Earned trophy | the user has a new trophy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workout log | Trophy awarding | saved set | attiva | wger/trophies/signals.py:75 | sender=WorkoutLog |
| 2 | Workout session | Trophy awarding | saved session | attiva | wger/trophies/signals.py:146 | sender=WorkoutSession |
| 3 | Trophy awarding | User statistics | totals and streaks | scrive | wger/trophies/services/statistics.py:225 | stats.save() |
| 4 | Trophy awarding | Task queue | user id, with Celery on | scrive | wger/trophies/signals.py:63 | evaluate_user_trophies_task.delay |
| 5 | Task queue | Trophy evaluation task | user id | attiva | wger/trophies/tasks.py:44 | @app.task |
| 6 | Trophy evaluation task | Trophy awarding | user | chiama | wger/trophies/tasks.py:56 | TrophyService.evaluate_all_trophies |
| 7 | Trophy | Trophy awarding | active rules | legge | wger/trophies/services/trophy.py:76 | Trophy.objects.filter |
| 8 | Trophy awarding | Earned trophy | award | scrive | wger/trophies/services/trophy.py:156 | UserTrophy.objects.get_or_create |

### Exercise lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Exercise API, Application cache, Exercise |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Exercise API | GET /api/v2/exerciseinfo/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Exercise API | the exercises with all their information |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application cache | Exercise API | cached exercises | legge | wger/exercises/api/views.py:273 | cache.get_many |
| 2 | Exercise | Exercise API | exercises not cached | legge | wger/exercises/api/views.py:278 | uuid__in=missing |
| 3 | Exercise API | Application cache | exercise as returned | scrive | wger/exercises/api/serializers.py:714 | cache.set(key |

### Exercise submission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Exercise submission API, Exercise, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Exercise submission API | POST /api/v2/exercise-submission/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Exercise | a new exercise in the catalogue |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Exercise submission API | Exercise | new exercise | scrive | wger/exercises/api/serializers.py:810 | Exercise.objects.create |
| 2 | Exercise submission API | Exercise | translations | scrive | wger/exercises/api/serializers.py:647 | Translation.objects.create |
| 3 | Exercise | Application cache | removal of the cached exercise | scrive | wger/exercises/models/translation.py:159 | reset_exercise_api_cache |

### Exercise deletion with replacement

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Exercise API, Exercise, Deletion log, Routine, Workout log, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Exercise API | DELETE /api/v2/exercise/{pk}/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Deletion log | the deletion other instances will follow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Exercise API | Exercise | exercise and its replacement | scrive | wger/exercises/api/views.py:144 | instance.delete( |
| 2 | Exercise | Deletion log | deleted exercise and replacement | scrive | wger/exercises/models/base.py:334 | DeletionLog.objects.update_or_create |
| 3 | Exercise | Routine | replacement in the entries | scrive | wger/exercises/models/base.py:361 | SlotEntry.objects.filter |
| 4 | Exercise | Workout log | replacement in the diary | scrive | wger/exercises/models/base.py:362 | WorkoutLog.objects.filter |
| 5 | Exercise | Application cache | removal of the cached exercise | scrive | wger/exercises/models/base.py:400 | reset_exercise_api_cache |

### Exercise change revert

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Exercise admin history, Exercise |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Exercise admin history | revert |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Exercise | the earlier version is back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Exercise admin history | change to revert | usa | wger/exercises/templates/history/overview.html:216 | exercise:history:revert |
| 2 | Exercise admin history | Exercise | earlier version | scrive | wger/exercises/views/history.py:308 | history.instance.save() |

### Reference data editing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Equipment list, Muscle overview, Categories, Languages, License list, Repetition units, Weight units, Exercise classification, Language, License, Unit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Equipment list | add or edit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Exercise classification | the list is changed |
| cambio di stato | Language | the list is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Equipment list | equipment | usa | wger/core/templates/navigation.html:118 | exercise:equipment:list |
| 2 | Administrator | Muscle overview | muscle | usa | wger/core/templates/navigation.html:124 | exercise:muscle:admin-list |
| 3 | Administrator | Categories | category | usa | wger/core/templates/navigation.html:130 | exercise:category:list |
| 4 | Administrator | Languages | language | usa | wger/core/templates/navigation.html:344 | core:language:overview |
| 5 | Administrator | License list | licence | usa | wger/core/templates/navigation.html:352 | core:license:list |
| 6 | Administrator | Repetition units | unit | usa | wger/core/templates/navigation.html:360 | core:repetition-unit:list |
| 7 | Administrator | Weight units | unit | usa | wger/core/templates/navigation.html:368 | core:weight-unit:list |
| 8 | Equipment list | Exercise classification | equipment | scrive | wger/exercises/views/equipment.py:85 | class EquipmentAddView |
| 9 | Muscle overview | Exercise classification | muscle | scrive | wger/exercises/views/muscles.py:60 | class MuscleAddView |
| 10 | Categories | Exercise classification | category | scrive | wger/exercises/views/categories.py:59 | class ExerciseCategoryAddView |
| 11 | Languages | Language | language | scrive | wger/core/views/languages.py:74 | class LanguageCreateView |
| 12 | License list | License | licence | scrive | wger/core/views/license.py:58 | class LicenseAddView |
| 13 | Repetition units | Unit | unit | scrive | wger/core/views/repetition_units.py:69 | class AddView |
| 14 | Weight units | Unit | unit | scrive | wger/core/views/weight_units.py:59 | class UnitAddView |

### Exercise copy from the upstream instance

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Exercise synchronisation, Catalogue commands, Catalogue synchronisation, wger.de, Exercise, Exercise classification, Language, License |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Exercise synchronisation | once a week at a random time, when enabled |
| comando | Catalogue commands | manage.py sync-exercises |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Exercise | the local catalogue equals the upstream one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Exercise synchronisation | Catalogue synchronisation | copy request | chiama | wger/exercises/tasks.py:54 | sync_exercises( |
| 2 | Catalogue commands | Catalogue synchronisation | copy request | chiama | wger/exercises/management/commands/sync-exercises.py:70 | sync_exercises( |
| 3 | Catalogue synchronisation | wger.de | exercises asked page by page | chiama | wger/exercises/sync.py:80 | get_paginated(url |
| 4 | Catalogue synchronisation | Language | languages | scrive | wger/exercises/sync.py:171 | Language.objects.update_or_create |
| 5 | Catalogue synchronisation | License | licences | scrive | wger/exercises/sync.py:196 | License.objects.update_or_create |
| 6 | Catalogue synchronisation | Exercise classification | categories, muscles and equipment | scrive | wger/exercises/sync.py:221 | ExerciseCategory.objects.update_or_create |
| 7 | Catalogue synchronisation | Exercise | exercises and translations | scrive | wger/exercises/sync.py:90 | Exercise.objects.update_or_create |
| 8 | Catalogue synchronisation | wger.de | deletions asked for | chiama | wger/exercises/sync.py:307 | get_paginated(url |
| 9 | Catalogue synchronisation | Exercise | deletions | scrive | wger/exercises/sync.py:333 | old_exercise.delete |

### Exercise image copy

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Exercise image download, Catalogue synchronisation, wger.de, Exercise image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Exercise image download | once a week at a random time, when enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Exercise image | the images are local |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Exercise image download | Catalogue synchronisation | copy request | chiama | wger/exercises/tasks.py:63 | download_exercise_images( |
| 2 | Catalogue synchronisation | wger.de | images asked for | chiama | wger/exercises/sync.py:415 | requests.get( |
| 3 | Catalogue synchronisation | Exercise image | image | scrive | wger/exercises/sync.py:419 | ExerciseImage.from_json |

### Exercise video copy

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Exercise video download, Catalogue synchronisation, wger.de, Exercise video |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Exercise video download | once a week at a random time, when enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Exercise video | the videos are local |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Exercise video download | Catalogue synchronisation | copy request | chiama | wger/exercises/tasks.py:71 | download_exercise_videos( |
| 2 | Catalogue synchronisation | wger.de | videos asked for | chiama | wger/exercises/sync.py:468 | requests.get( |
| 3 | Catalogue synchronisation | Exercise video | video | scrive | wger/exercises/sync.py:488 | video.video.save |

### Exercise cache filling

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Exercise cache warm-up, Exercise, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Exercise cache warm-up | once a week at a random time, when enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Application cache | every exercise is cached |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Exercise | Exercise cache warm-up | all exercises | legge | wger/exercises/cache.py:46 | Exercise.with_translations.all() |
| 2 | Exercise cache warm-up | Application cache | exercises as returned by the API | scrive | wger/exercises/api/serializers.py:714 | cache.set(key |

### Nutrition planning

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Nutrition plans, React components, Nutrition API, Nutrition plan, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Nutrition plans | GET /nutrition/overview/ |
| rotta | Nutrition API | POST /api/v2/nutritionplan/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Nutrition plan | the plan is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Nutrition plans | plan page | usa | wger/core/templates/navigation.html:149 | nutrition:plan:overview |
| 2 | Nutrition plans | React components | page to draw | chiama | wger/core/templates/react/react-page.html:32 | div_id |
| 3 | Nutrition API | Nutrition plan | plan of the user | scrive | wger/nutrition/api/views.py:298 | serializer.save(user=self.request.user) |
| 4 | Nutrition plan | Application cache | removal of the cached values | scrive | wger/nutrition/signals.py:40 | cache.delete |

### Nutrition plan copy

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Nutrition plan copy and PDF, Nutrition plan |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Nutrition plan copy and PDF | GET /nutrition/<uuid:pk>/copy |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Nutrition plan | a copy of the plan |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Nutrition plan | Nutrition plan copy and PDF | plan to copy | legge | wger/nutrition/views/plan.py:74 | get_object_or_404(NutritionPlan |
| 2 | Nutrition plan copy and PDF | Nutrition plan | copied plan | scrive | wger/nutrition/views/plan.py:81 | NutritionPlan.objects.create |

### Nutrition plan PDF export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Nutrition plan copy and PDF, Nutrition plan, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Nutrition plan copy and PDF | GET /nutrition/<uuid:id>/pdf |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Browser | a PDF of the plan |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Nutrition plan | Nutrition plan copy and PDF | plan and its values | legge | wger/nutrition/views/plan.py:122 | get_nutritional_values |
| 2 | Nutrition plan copy and PDF | Browser | PDF file | trasferisce | wger/nutrition/views/plan.py:125 | application/pdf |

### Ingredient image fetch on use

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Nutrition diary entry, Nutrition plan, Ingredient, Task queue, Ingredient image task, Catalogue synchronisation, wger.de, Open Food Facts, Ingredient image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Ingredient | a meal item or diary entry is saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ingredient image | the food has an image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Nutrition diary entry | Ingredient | food eaten | attiva | wger/nutrition/signals.py:62 | sender=LogItem |
| 2 | Nutrition plan | Ingredient | food planned | attiva | wger/nutrition/signals.py:61 | sender=MealItem |
| 3 | Ingredient | Task queue | id of the food, with Celery on | scrive | wger/nutrition/models/ingredient.py:446 | fetch_ingredient_image_task.delay |
| 4 | Task queue | Ingredient image task | id of the food | attiva | wger/nutrition/tasks.py:60 | @app.task |
| 5 | Ingredient image task | Catalogue synchronisation | id of the food | chiama | wger/nutrition/tasks.py:66 | fetch_ingredient_image(pk) |
| 6 | Catalogue synchronisation | wger.de | image asked for | chiama | wger/nutrition/sync.py:186 | requests.get(url |
| 7 | Catalogue synchronisation | Open Food Facts | image asked for | chiama | wger/nutrition/sync.py:232 | off_api.product.get |
| 8 | Catalogue synchronisation | Ingredient image | image | scrive | wger/nutrition/sync.py:202 | Image.from_json |

### Food search by barcode

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Ingredient API, Ingredient, Open Food Facts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Ingredient API | GET /api/v2/ingredient/?code= |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Ingredient API | the food with that barcode |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ingredient | Ingredient API | food with that code | legge | wger/nutrition/api/filtersets.py:97 | queryset.filter(code=value) |
| 2 | Ingredient API | Open Food Facts | barcode unknown here | chiama | wger/nutrition/models/ingredient.py:544 | api.product.get(code) |
| 3 | Ingredient API | Ingredient | product found | scrive | wger/nutrition/models/ingredient.py:613 | ingredient.save() |

### Nutritional value calculation of a food

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Ingredient overview, Ingredient API, Ingredient |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Ingredient overview | amount field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Ingredient overview | the values for that amount |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Ingredient overview | amount and unit | usa | wger/nutrition/static/js/nutrition.js:69 | id_amount |
| 2 | Ingredient overview | Ingredient API | amount and unit | chiama | wger/nutrition/static/js/nutrition.js:31 | fetch(url |
| 3 | Ingredient | Ingredient API | nutrients | legge | wger/nutrition/api/views.py:131 | def get_values |

### Basal rate and activity calculation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Daily calories calculator, User profile, Measurement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Daily calories calculator | calculate |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Daily calories calculator | the basal rate and the daily calories |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Daily calories calculator | age, height, weight and activities | usa | wger/nutrition/templates/rate/form.html:29 | nutrition:calories:bmr |
| 2 | Daily calories calculator | User profile | age, height, gender and activities | scrive | wger/nutrition/views/calculator.py:75 | form.save() |
| 3 | Daily calories calculator | Measurement | body weight | scrive | wger/nutrition/views/calculator.py:78 | user_bodyweight |

### Ingredient copy from the upstream instance

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Ingredient synchronisation, Catalogue synchronisation, wger.de, Ingredient, Task queue, Ingredient range task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Ingredient synchronisation | once a month at a random time, when enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ingredient | the local foods equal the upstream ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ingredient synchronisation | Catalogue synchronisation | dump asked for | chiama | wger/nutrition/tasks.py:185 | download_ingredient_dump |
| 2 | Catalogue synchronisation | wger.de | ingredient dump | chiama | wger/nutrition/sync.py:651 | requests.get( |
| 3 | Catalogue synchronisation | Ingredient | foods of the dump | scrive | wger/nutrition/sync.py:588 | Ingredient.objects.update_or_create |
| 4 | Ingredient synchronisation | Task queue | copy by pages, when there is no dump | scrive | wger/nutrition/tasks.py:192 | sync_all_ingredients_chunked_task.delay() |
| 5 | Task queue | Ingredient range task | range of ids | attiva | wger/nutrition/tasks.py:159 | apply_async() |
| 6 | Ingredient range task | Catalogue synchronisation | range of ids | chiama | wger/nutrition/tasks.py:104 | sync_ingredients( |
| 7 | Catalogue synchronisation | wger.de | foods asked page by page | chiama | wger/nutrition/sync.py:413 | get_paginated(url |
| 8 | Catalogue synchronisation | Ingredient | foods of the page | scrive | wger/nutrition/sync.py:108 | Ingredient.objects.update_or_create |

### Ingredient dump for other instances

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Ingredient dump export, Catalogue commands, Catalogue synchronisation, Ingredient, Media files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Ingredient dump export | the 1st and 15th of the month, when enabled |
| comando | Catalogue commands | manage.py export-ingredients |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Media files | a dump other instances can download |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ingredient dump export | Catalogue synchronisation | export request | chiama | wger/nutrition/tasks.py:200 | export_ingredient_dump |
| 2 | Catalogue commands | Catalogue synchronisation | export request | chiama | wger/nutrition/management/commands/export-ingredients.py:33 | export_ingredient_dump( |
| 3 | Ingredient | Catalogue synchronisation | all foods | legge | wger/nutrition/sync.py:450 | Ingredient.objects.select_related |
| 4 | Catalogue synchronisation | Media files | compressed dump | scrive | wger/nutrition/sync.py:488 | default_storage.save |

### Product delta import from Open Food Facts

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Open Food Facts daily delta, Product import commands, Open Food Facts, Ingredient |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Open Food Facts daily delta | once a day at a random time, when enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ingredient | the changed products are imported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Open Food Facts daily delta | Product import commands | delta import | chiama | wger/nutrition/tasks.py:208 | import-off-products |
| 2 | Product import commands | Open Food Facts | latest delta file | chiama | wger/nutrition/management/commands/import-off-products.py:104 | requests.get(index_url |
| 3 | Product import commands | Ingredient | products | scrive | wger/nutrition/management/products.py:127 | Ingredient.objects.update_or_create |

### Product import from an Open Food Facts dump

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Operator, Open Food Facts import kit, MongoDB, Mongo Express, Product import commands, Open Food Facts, Ingredient |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Product import commands | manage.py import-off-products |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ingredient | the products are imported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Open Food Facts import kit | start of the containers | usa | extras/open-food-facts/README.md:26 | docker compose up |
| 2 | Open Food Facts import kit | MongoDB | database container | attiva | extras/open-food-facts/docker-compose.yml:3 | image: mongo |
| 3 | Open Food Facts import kit | Mongo Express | administration container | attiva | extras/open-food-facts/docker-compose.yml:13 | image: mongo-express |
| 4 | Operator | Product import commands | import request | usa | extras/open-food-facts/README.md:41 | import-off-products |
| 5 | MongoDB | Product import commands | products of the known languages | legge | wger/nutrition/management/commands/import-off-products.py:90 | db.products.find |
| 6 | Product import commands | Open Food Facts | complete dump, with the jsonl option | chiama | wger/nutrition/management/commands/import-off-products.py:133 | OFF_FULL_DUMP_URL |
| 7 | Product import commands | Ingredient | products | scrive | wger/nutrition/management/products.py:127 | Ingredient.objects.update_or_create |

### Product import from USDA

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Product import commands, USDA FoodData Central, Ingredient |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Product import commands | manage.py import-usda-products |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ingredient | the foods are imported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product import commands | USDA FoodData Central | data set | chiama | wger/nutrition/management/commands/import-usda-products.py:69 | download_file(dataset_url |
| 2 | Product import commands | Ingredient | foods | scrive | wger/nutrition/management/products.py:127 | Ingredient.objects.update_or_create |

### Ingredient contribution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Ingredient overview, Ingredient |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Ingredient overview | add ingredient |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ingredient | a new food |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Ingredient overview | new food | usa | wger/nutrition/templates/ingredient/overview.html:134 | nutrition:ingredient:add |
| 2 | Ingredient overview | Ingredient | food | scrive | wger/nutrition/views/ingredient.py:242 | class IngredientCreateView |

### Body weight recording

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Body weight API, Measurement category, Measurement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Body weight API | POST /api/v2/weightentry/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Measurement | the weight is a measurement |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Measurement category | Body weight API | official body weight category | legge | wger/weight/api/views.py:59 | get_or_create_body_weight |
| 2 | Body weight API | Measurement | weight | scrive | wger/weight/api/views.py:60 | serializer.save(category=category |

### Body weight in two endpoints

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Body weight API, Measurements API, Measurement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Body weight API | GET /api/v2/weightentry/ |
| rotta | Measurements API | GET /api/v2/measurement/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Measurement | one row seen from both endpoints |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Body weight API | Measurement | body weight entries | stessa informazione | wger/weight/api/views.py:51 | Measurement.body_weight_for |
| 2 | Measurements API | Measurement | body weight entries among the others | stessa informazione | wger/measurements/api/views.py:130 | class MeasurementViewSet |

### Weight import from CSV

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Weight CSV import and export, Measurement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Weight CSV import and export | import form and its preview |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Measurement | the weights are saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Weight CSV import and export | pasted lines | usa | wger/weight/templates/import_csv_form.html:7 | method="post" |
| 2 | Weight CSV import and export | Measurement | weights | scrive | wger/weight/views.py:89 | Measurement.objects.bulk_create |

### Weight export to CSV

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Weight CSV import and export, Measurement, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Weight CSV import and export | GET /weight/export-csv/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Browser | a file with the weights |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Measurement | Weight CSV import and export | weights | legge | wger/weight/views.py:53 | body_weight_for |
| 2 | Weight CSV import and export | Browser | CSV file | trasferisce | wger/weight/views.py:61 | Weightdata.csv |

### Measurement chart data

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Measurements API, Measurement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Measurements API | GET /api/v2/measurement/aggregate/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Measurements API | one row per period |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Measurement | Measurements API | entries of the period | legge | wger/measurements/api/views.py:209 | bucket_rows( |

### Computed measurement update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, tecnico |
| nodes | Measurement category, Dynamic measurements, Application cache, Task queue, Dynamic category task, Measurement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Dynamic measurements | a source value or a category is saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Measurement | the computed rows are current |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Measurement category | Dynamic measurements | changed category | attiva | wger/measurements/signals.py:103 | sender=Category |
| 2 | Measurement | Dynamic measurements | changed source value | attiva | wger/measurements/signals.py:99 | post_save.connect |
| 3 | Dynamic measurements | Application cache | mark of a queued update | scrive | wger/measurements/dynamic/engine.py:130 | cache.add |
| 4 | Dynamic measurements | Task queue | category id, with Celery on | scrive | wger/measurements/dynamic/engine.py:131 | reconcile_dynamic_category_task.apply_async |
| 5 | Task queue | Dynamic category task | category id | attiva | wger/measurements/tasks.py:39 | @app.task |
| 6 | Dynamic category task | Dynamic measurements | category id | chiama | wger/measurements/tasks.py:47 | reconcile_by_id |
| 7 | Dynamic measurements | Measurement | computed rows | scrive | wger/measurements/dynamic/engine.py:75 | Measurement.objects.get_or_create |

### Daily reconciliation of computed measurements

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Dynamic measurement reconciliation, Measurement category, Dynamic measurements, Measurement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dynamic measurement reconciliation | once a day at a random time |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Measurement | the computed rows are current |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Measurement category | Dynamic measurement reconciliation | computed categories | legge | wger/measurements/tasks.py:57 | Category.objects.exclude |
| 2 | Dynamic measurement reconciliation | Dynamic measurements | category | chiama | wger/measurements/tasks.py:61 | reconcile(category) |
| 3 | Dynamic measurements | Measurement | computed rows | scrive | wger/measurements/dynamic/engine.py:75 | Measurement.objects.get_or_create |

### Progress photo upload

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Gallery, Gallery API, Gallery image, Media files, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gallery | add a photo |
| rotta | Gallery API | POST /api/v2/gallery/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Media files | the photo is stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Gallery | photo | usa | wger/gallery/templates/images/overview.html:68 | gallery:images:add |
| 2 | Gallery | Gallery image | photo of the user | scrive | wger/gallery/views/images.py:79 | form.instance.user |
| 3 | Gallery API | Gallery image | photo of the user | scrive | wger/gallery/api/views.py:64 | serializer.save |
| 4 | Gallery image | Media files | image file | scrive | wger/gallery/models/image.py:56 | upload_to=gallery_upload_dir |
| 5 | Media files | AWS S3 | file, when the object store is on | scrive | settings/main.py:410 | S3Boto3Storage |

### Sync token for an app

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Mobile app, PowerSync API, PowerSync |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | PowerSync API | GET /api/v2/powersync-token |
| rotta | PowerSync API | GET /api/v2/powersync-keys |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Mobile app | the token with which the app opens its sync |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PowerSync API | Mobile app | signed token and address of the service | trasferisce | wger/core/api/views.py:376 | powersync.create_token |
| 2 | PowerSync API | PowerSync | public key | trasferisce | wger/core/api/views.py:395 | public_jwk() |

### Upload of changes made offline

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | Mobile app, PowerSync API, Workout log, Workout session, Routine, Measurement, Measurement category, Nutrition plan, Nutrition diary entry, Gallery image, User profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | PowerSync API | PUT, PATCH or DELETE /api/v2/upload-powersync-data |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Workout log | the rows changed on the device are in the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile app | PowerSync API | changed row | chiama | wger/core/api/views.py:423 | 'PUT', 'PATCH', 'DELETE' |
| 2 | PowerSync API | Workout log | set | scrive | wger/manager/powersync.py:45 | model = WorkoutLog |
| 3 | PowerSync API | Workout session | session | scrive | wger/manager/powersync.py:53 | model = WorkoutSession |
| 4 | PowerSync API | Routine | changed routine | scrive | wger/manager/powersync.py:65 | model = Routine |
| 5 | PowerSync API | Measurement category | category | scrive | wger/measurements/powersync.py:43 | model = Category |
| 6 | PowerSync API | Measurement | value | scrive | wger/measurements/powersync.py:66 | model = Measurement |
| 7 | PowerSync API | Nutrition plan | plan, meal or item | scrive | wger/nutrition/powersync.py:43 | model = NutritionPlan |
| 8 | PowerSync API | Nutrition diary entry | diary entry | scrive | wger/nutrition/powersync.py:80 | model = LogItem |
| 9 | PowerSync API | Gallery image | photo data | scrive | wger/gallery/powersync.py:38 | model = Image |
| 10 | PowerSync API | User profile | profile | scrive | wger/core/powersync.py:32 | model = UserProfile |

### Sync storage setup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Key and sync setup commands, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Key and sync setup commands | manage.py setup-powersync-storage |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Postgres | the storage of the sync service exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Key and sync setup commands | Postgres | role and schema of the sync service | scrive | wger/core/management/commands/setup-powersync-storage.py:106 | cursor.execute( |

### Email sending

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, tecnico |
| nodes | Outgoing email, Task queue, Email delivery task, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Outgoing email | a message of the application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the message is delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Outgoing email | Task queue | message | scrive | wger/core/mail.py:62 | send_email_task.delay |
| 2 | Task queue | Email delivery task | message | attiva | wger/core/tasks.py:43 | @app.task( |
| 3 | Email delivery task | SMTP server | message | trasferisce | wger/core/tasks.py:54 | message.send() |
| 4 | Outgoing email | SMTP server | message, when it cannot be queued | trasferisce | wger/core/mail.py:72 | send_messages(direct) |

### Routine expiry reminder

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Routine reminder emails, User profile, Routine, Outgoing email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Routine reminder emails | daily at 05:00, as the crontab of the demo image declares |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Outgoing email | an email about the expired routine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User profile | Routine reminder emails | users who want reminders | legge | wger/manager/management/commands/email-reminders.py:43 | workout_reminder_active=True |
| 2 | Routine | Routine reminder emails | last routine | legge | wger/manager/management/commands/email-reminders.py:51 | Routine.objects.filter |
| 3 | Routine reminder emails | User profile | date of the reminder | scrive | wger/manager/management/commands/email-reminders.py:69 | profile.save() |
| 4 | Routine reminder emails | Outgoing email | reminder | chiama | wger/manager/management/commands/email-reminders.py:91 | mail.send_mail( |

### Weight entry reminder

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Weight reminder emails, User profile, Measurement, Outgoing email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Weight reminder emails | manage.py email-weight-reminder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Outgoing email | an email that asks for the weight |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User profile | Weight reminder emails | users who want reminders | legge | wger/weight/management/commands/email-weight-reminder.py:40 | num_days_weight_reminder__gt |
| 2 | Measurement | Weight reminder emails | last weight | legge | wger/weight/management/commands/email-weight-reminder.py:51 | body_weight_for |
| 3 | Weight reminder emails | Outgoing email | reminder | chiama | wger/weight/management/commands/email-weight-reminder.py:80 | mail.send_mail( |

### Inactive member overview

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Inactive member emails, Gym, User activity, Outgoing email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Inactive member emails | daily at 05:30, as the crontab of the demo image declares |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Outgoing email | an email to each trainer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gym | Inactive member emails | gyms and their limit of weeks | legge | wger/gym/management/commands/inactive-members.py:45 | Gym.objects.all() |
| 2 | User activity | Inactive member emails | last activity of each member | legge | wger/gym/management/commands/inactive-members.py:78 | usercache.last_activity |
| 3 | Inactive member emails | Outgoing email | list of inactive members | chiama | wger/gym/management/commands/inactive-members.py:102 | mail.send_mail( |

### Gym member creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Gym manager, Gym members, User account, User profile, Gym, Outgoing email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gym members | add member |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | the member can sign in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gym manager | Gym members | data and role of the member | usa | wger/gym/templates/gym/member_list.html:337 | gym:gym:add-user |
| 2 | Gym | Gym members | gym | legge | wger/gym/views/gym.py:438 | Gym.objects.get |
| 3 | Gym members | User account | new account | scrive | wger/gym/views/gym.py:440 | User.objects.create_user |
| 4 | Gym members | User profile | gym and birth date | scrive | wger/gym/views/gym.py:450 | userprofile.save() |
| 5 | Gym members | Outgoing email | confirmation email, through allauth | chiama | wger/gym/views/gym.py:455 | confirm=True |
| 6 | Gym members | Gym | settings of the member | scrive | wger/gym/views/gym.py:477 | config.save() |

### Member password reset by staff

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Gym manager, Gym members, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gym members | reset password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | a new password, shown once to the staff |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gym manager | Gym members | member to reset | usa | wger/core/templates/user/overview.html:241 | gym:gym:reset-user-password |
| 2 | Gym members | User account | new random password | scrive | wger/gym/views/gym.py:296 | user.save() |

### Member list export

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Gym manager, Gym members, User profile, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gym members | GET /gym/export/users/<int:gym_pk> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Browser | a file with the members |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gym manager | Gym members | export request | usa | wger/gym/templates/gym/member_list.html:98 | gym:export:users |
| 2 | User profile | Gym members | members and addresses | legge | wger/gym/views/export.py:73 | userprofile.address |
| 3 | Gym members | Browser | CSV file | trasferisce | wger/gym/views/export.py:53 | text/csv |

### Member contract

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Gym manager, Contracts, Contract |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Contracts | add contract |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Contract | the contract is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gym manager | Contracts | contract data | usa | wger/core/templates/user/overview.html:330 | gym:contract:add |
| 2 | Contracts | Contract | contract of the member | scrive | wger/gym/views/contract.py:118 | form.instance.member |

### Member document upload

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Trainer, Documents, Member document, Media files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documents | add document |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Media files | the document is stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Trainer | Documents | document | usa | wger/core/templates/user/overview.html:408 | gym:document:add |
| 2 | Documents | Member document | document of the member | scrive | wger/gym/views/document.py:126 | form.instance.member |
| 3 | Member document | Media files | file | scrive | wger/gym/models/user_document.py:72 | upload_to=gym_document_upload_dir |

### Member note

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Trainer, User notes, Member note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User notes | add note |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Member note | the note is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Trainer | User notes | note | usa | wger/core/templates/user/overview.html:371 | gym:admin_note:add |
| 2 | User notes | Member note | note about the member | scrive | wger/gym/views/admin_notes.py:123 | form.instance.member |

### Message to all members of a gym

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Gym manager, Gym emails, Outgoing email, Email log, Queued mass email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gym emails | write, preview and confirm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Queued mass email | the recipients wait for delivery |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gym manager | Gym emails | subject and text | usa | wger/mailer/templates/mailer/gym/form.html:19 | <form |
| 2 | Gym emails | Outgoing email | preview to the managers | chiama | wger/mailer/views/gym.py:113 | mail.send_mail( |
| 3 | Gym emails | Email log | message | scrive | wger/mailer/views/gym.py:142 | email_log.save() |
| 4 | Gym emails | Queued mass email | recipients | scrive | wger/mailer/views/gym.py:145 | CronEntry.objects.bulk_create |

### Delivery of the queued gym messages

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Mass email delivery, Queued mass email, Email log, Outgoing email |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Mass email delivery | manage.py send-mass-emails |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Outgoing email | the members get the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Queued mass email | Mass email delivery | up to a hundred recipients | legge | wger/mailer/management/commands/send-mass-emails.py:36 | CronEntry.objects.all()[:100] |
| 2 | Email log | Mass email delivery | subject and text | legge | wger/mailer/management/commands/send-mass-emails.py:38 | email.log.subject |
| 3 | Mass email delivery | Outgoing email | message | chiama | wger/mailer/management/commands/send-mass-emails.py:37 | mail.send_mail( |
| 4 | Mass email delivery | Queued mass email | removal of the recipient | scrive | wger/mailer/management/commands/send-mass-emails.py:44 | email.delete() |

### Project figures on the landing page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Landing page, Application cache, User account, Exercise, Ingredient, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Landing page | GET /software/features |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Landing page | users, exercises, foods and stars |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application cache | Landing page | cached figures | legge | wger/software/views.py:43 | cache.get(CACHE_KEY) |
| 2 | User account | Landing page | number of users | legge | wger/software/views.py:48 | User.objects.count() |
| 3 | Exercise | Landing page | number of exercises | legge | wger/software/views.py:49 | Exercise.objects.count() |
| 4 | Ingredient | Landing page | number of foods | legge | wger/software/views.py:50 | Ingredient.objects.count() |
| 5 | Landing page | GitHub | stars asked for | chiama | wger/software/views.py:55 | requests.get(GITHUB_API_URL |
| 6 | Landing page | Application cache | figures | scrive | wger/software/views.py:63 | cache.set(CACHE_KEY |

### Metrics reading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Prometheus, Prometheus metrics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Prometheus metrics | GET /prometheus/metrics, when exposed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Prometheus | the metrics of the process |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus metrics | Prometheus | metrics | legge | wger/urls.py:400 | django_prometheus.urls |

### Expired token and session removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Expired JWT token cleanup, Expired session cleanup, Expired OIDC token cleanup, Database, Long-lived session, Application grant |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Expired JWT token cleanup | once a day at a random time |
| orario | Expired session cleanup | once a day at a random time |
| orario | Expired OIDC token cleanup | once a day at a random time |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Database | no expired tokens or sessions are left |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Expired JWT token cleanup | Database | expired refresh tokens | scrive | wger/core/tasks.py:68 | flushexpiredtokens |
| 2 | Expired session cleanup | Long-lived session | rows without a session | scrive | wger/core/tasks.py:79 | LongLivedSession.objects.filter |
| 3 | Expired OIDC token cleanup | Application grant | expired tokens | scrive | wger/core/tasks.py:93 | oidc_cleartokens |

### Start of the server container

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, tecnico |
| nodes | Server image, Installation command line, Database, User account, Exercise, Catalogue commands, Key and sync setup commands, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server image | start of the container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Web application | the site answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server image | Installation command line | bootstrap | chiama | extras/docker/production/entrypoint.sh:20 | wger bootstrap --no-process-static |
| 2 | Installation command line | Database | tables of an empty database | scrive | wger/tasks.py:126 | call_command('migrate') |
| 3 | Installation command line | Exercise | initial exercises | scrive | wger/tasks.py:156 | exercise-base-data.json |
| 4 | Installation command line | User account | default administrator | scrive | wger/tasks.py:286 | users.json |
| 5 | Server image | Database | migrations | scrive | extras/docker/production/entrypoint.sh:42 | manage.py migrate |
| 6 | Server image | Catalogue commands | exercise copy, when asked | chiama | extras/docker/production/entrypoint.sh:52 | sync-exercises |
| 7 | Server image | Key and sync setup commands | site address | chiama | extras/docker/production/entrypoint.sh:85 | set-site-url |
| 8 | Server image | Web application | web server | attiva | extras/docker/production/entrypoint.sh:92 | gunicorn wger.wsgi:application |

### Initial food download

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Installation command line, wger.de, Ingredient |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Installation command line | wger load-online-fixtures |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Ingredient | the initial foods |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Installation command line | wger.de | fixture file asked for | chiama | wger/tasks.py:173 | requests.get(FIXTURE_URL |
| 2 | Installation command line | Ingredient | foods of the fixture | scrive | wger/tasks.py:193 | call_command('loaddata', f.name |

### Test run and coverage

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Test workflow, Coveralls |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Test workflow | push to master or pull request that touches Python |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Coveralls | the coverage of the tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Github Actions | Test workflow | job per Python version | attiva | .github/workflows/ci.yml:17 | runs-on |
| 3 | Test workflow | Coveralls | coverage file | trasferisce | .github/workflows/ci.yml:74 | coverallsapp/github-action |

### Code checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Code check workflows, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Code check workflows | push or pull request |
| orario | Code check workflows | CodeQL every Monday at 03:12 UTC |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Code check workflows | the problems found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | pull request | attiva | .github/workflows/ruff.yml:4 | pull_request |
| 2 | Github Actions | Code check workflows | jobs | attiva | .github/workflows/ruff.yml:13 | runs-on |
| 3 | Code check workflows | GitHub CodeQL | analysis | chiama | .github/workflows/codeql-analysis.yml:42 | codeql-action/analyze |

### Server image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Image workflows, Server image, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Image workflows | push to master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Docker Hub | the server image of the version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to master | attiva | .github/workflows/docker.yml:6 | push: |
| 2 | Github Actions | Image workflows | job per platform | attiva | .github/workflows/docker.yml:23 | runs-on |
| 3 | Image workflows | Server image | build | chiama | .github/workflows/docker.yml:107 | extras/docker/production/Dockerfile |
| 4 | Image workflows | Docker Hub | image and its tags | trasferisce | .github/workflows/docker.yml:176 | imagetools create |

### Base image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Image workflows, Base image, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Image workflows | the first of each month at 05:00 |
| evento del repository | Image workflows | change of the base Dockerfile |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Docker Hub | a new base image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Image workflows | monthly run | attiva | .github/workflows/docker-base.yml:14 | cron |
| 2 | Image workflows | Base image | build | chiama | .github/workflows/docker-base.yml:50 | extras/docker/base/Dockerfile |
| 3 | Image workflows | Docker Hub | image | trasferisce | .github/workflows/docker-base.yml:49 | push: true |

### Demo image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Image workflows, Demo image, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Image workflows | the 1st and 15th of each month at 06:00 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Docker Hub | a new demo image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Image workflows | run every two weeks | attiva | .github/workflows/docker-demo.yml:15 | cron |
| 2 | Image workflows | Demo image | build | chiama | .github/workflows/docker-demo.yml:47 | extras/docker/demo/Dockerfile |
| 3 | Image workflows | Docker Hub | image | trasferisce | .github/workflows/docker-demo.yml:46 | push: true |

### Style sheet build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Server image, Installation command line, Front-end assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Server image | docker build |
| comando | Installation command line | wger bootstrap |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Front-end assets | bootstrap-compiled.css |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server image | Front-end assets | npm libraries and compiled Bootstrap | chiama | extras/docker/production/Dockerfile:63 | npm run build:css:sass |
| 2 | Installation command line | Front-end assets | npm libraries and compiled Bootstrap | chiama | wger/tasks.py:96 | npm run build:css:sass |

### Contributor list generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor list script, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Contributor list script | uv run generate_authors_api.py |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Contributor list script | the lists of contributors and translators |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor list script | GitHub | commits of the repositories | chiama | extras/authors/generate_authors_api.py:107 | requests.get(url |

### Dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot, Front-end assets, Build and release |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | daily |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Dependabot | a pull request per update |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Front-end assets | Dependabot | newer npm versions | legge | .github/dependabot.yml:8 | npm |
| 2 | Build and release | Dependabot | newer Python, action and image versions | legge | .github/dependabot.yml:16 | uv |

### Exercise catalogue in several places

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati |
| nodes | wger.de, Exercise, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | wger.de | a change upstream |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Application cache | the same exercise in the cache |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | wger.de | Exercise | exercise by its identifier | stessa informazione | wger/exercises/sync.py:90 | Exercise.objects.update_or_create |
| 2 | Exercise | Application cache | exercise as the API returns it | stessa informazione | wger/exercises/api/serializers.py:714 | cache.set(key |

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
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | lint | description | declared_name | note | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wger | module | app | web | yes | . | uv | pyproject.toml | uv.lock | python, markup, javascript, css, shell | `[{"tool": "python", "version": ">=3.12", "declared_in": "pyproject.toml"}, {"tool": "python", "version": "3.12, 3.13, 3.14", "declared_in": ".github/workflows/ci.yml"}, {"tool": "hatchling", "version": ">=1.33.0", "declared_in": "pyproject.toml"}]` | django, django-rest-framework, celery, django-allauth, simplejwt, drf-spectacular, django-crispy-forms, django-filter, django-storages, django-prometheus, django-axes, django-recaptcha, django-simple-history, django-activity-stream, easy-thumbnails, redis, psycopg, flower, gevent, gunicorn, invoke, reportlab, openfoodfacts, requests, coverage, ruff, uv, docker | `{"command": "gunicorn wger.wsgi:application --preload --bind 0.0.0.0:$PORT", "declared_in": "extras/docker/production/entrypoint.sh", "port": 8000}` | `{"command": "uv run ./manage.py test --parallel auto", "declared_in": ".github/workflows/ci.yml"}` | `{"command": "uv run ruff check --output-format=github", "declared_in": ".github/workflows/ruff.yml"}` | wger, a self-hosted Django web app and REST API to manage workouts, nutrition and body weight, with Celery tasks. |  |  |  |
|  | support | config |  | no | . | npm | package.json | package-lock.json | css | `[{"tool": "npm", "version": "10.5.0", "declared_in": "package.json"}, {"tool": "node", "version": "22", "declared_in": "extras/docker/production/Dockerfile"}]` | bootstrap, htmx, react, datatables, popper, sass, npm |  |  |  | npm manifest of the front-end libraries that Django serves, with the script that compiles the Bootstrap style sheet. | wger | package.json declares the name wger, the same as pyproject.toml at the same root: the name is null so that the root (.) names this module and wger names the Python one | `{"command": "sass wger/core/static/scss/main.scss wger/core/static/bootstrap-compiled.css", "declared_in": "package.json"}` |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| assets | wger | .@npm | settings/settings_global.py:238 | STATICFILES_DIRS serves node_modules under the prefix node |
| build-dependency | wger | .@npm | wger/tasks.py:96 | wger bootstrap runs npm install and npm run build:css:sass |
| assets | .@npm | wger | package.json:22 | the Sass source and the compiled style sheet are in wger/core/static |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | settings/local_dev.py, settings/main.py, pyproject.toml | postgresql | settings/main.py:68, settings/local_dev.py:101, wger/core/management/commands/setup-powersync-storage.py:105 |
|  | database | settings/local_dev.py, settings/ci.py, extras/docker/demo/Dockerfile | sqlite | settings/local_dev.py:111, settings/ci.py:53 |
|  | database | settings/main.py, settings/local_dev.py, pyproject.toml | redis | settings/main.py:330, settings/main.py:331, settings/main.py:232 |
| SMTP server | servizio o API | settings/main.py |  | settings/main.py:168, wger/utils/mail.py::get_delivery_connection |
|  | database | settings/main.py, pyproject.toml | aws.s3 | settings/main.py:410, settings/main.py:420 |
|  | servizio o API | settings/main.py, pyproject.toml | google.recaptcha | wger/core/captcha.py::RecaptchaProvider |
|  | servizio o API | settings/main.py | cloudflare.turnstile | wger/core/captcha.py::TurnstileField |
|  | servizio o API | settings/main.py | powersync | wger/core/api/views.py::get_powersync_token, wger/core/api/powersync.py::create_token, wger/core/management/commands/setup-powersync-storage.py |
|  | servizio o API | pyproject.toml, wger/nutrition/consts.py | open-food-facts | wger/nutrition/models/ingredient.py::_fetch_off_product, wger/nutrition/sync.py::fetch_image_from_off, wger/nutrition/management/commands/import-off-products.py |
| wger.de | servizio o API | settings/settings_global.py |  | wger/exercises/sync.py, wger/nutrition/sync.py, wger/nutrition/tasks.py, wger/tasks.py, wger/core/api/min_server_version.py |
|  | servizio o API | pyproject.toml, settings/main.py | prometheus | wger/urls.py:400, settings/settings_global.py:149 |
|  | database | extras/open-food-facts/docker-compose.yml | mongodb | wger/nutrition/management/commands/import-off-products.py:90 |
|  | servizio o API | extras/open-food-facts/docker-compose.yml | mongoexpress |  |
| USDA FoodData Central | servizio o API | wger/nutrition/management/commands/import-usda-products.py |  | wger/nutrition/management/commands/import-usda-products.py:69 |
|  | servizio o API | wger/software/views.py, extras/authors/generate_authors_api.py | github | wger/software/views.py::fetch_github_stats, extras/authors/generate_authors_api.py::fetch_commits_from_github |
|  | servizio o API | .github/workflows | github.actions |  |
|  | servizio o API | .github/workflows/codeql-analysis.yml | github.codeql |  |
|  | servizio o API | .github/workflows/ci.yml | coveralls |  |
|  | servizio o API | .github/workflows/docker.yml, .github/workflows/docker-base.yml, .github/workflows/docker-demo.yml | docker-hub |  |
|  | servizio o API | .github/dependabot.yml | dependabot |  |
| Social login provider | servizio o API | settings/main.py |  | wger/core/templates/user/social_login.html:5 |
| Authentication proxy | servizio o API | settings/main.py |  | wger/core/middleware.py::AuthProxyHeaderMiddleware |

## 9. Entry points

### route

| module | method | path | handler | at | literal | template | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| wger | GET | / | wger/core/views/misc.py::index | wger/core/urls.py:180 | path('', misc.index |  |  |
| wger | GET | /dashboard | wger/core/views/react.py::ReactView | wger/core/urls.py:181 | 'dashboard' |  |  |
| wger | GET | /imprint |  | wger/core/urls.py:183 | 'imprint' | wger/core/templates/misc/about.html |  |
| wger | GET | /language/list | wger/core/views/languages.py::LanguageListView | wger/core/urls.py:41 | 'list' |  |  |
| wger | GET | /language/<int:pk>/view | wger/core/views/languages.py::LanguageDetailView | wger/core/urls.py:46 | '<int:pk>/view' |  |  |
| wger | GET | /language/<int:pk>/delete | wger/core/views/languages.py::LanguageDeleteView | wger/core/urls.py:51 | '<int:pk>/delete' |  |  |
| wger | POST | /language/<int:pk>/delete | wger/core/views/languages.py::LanguageDeleteView | wger/core/urls.py:51 | '<int:pk>/delete' |  |  |
| wger | GET | /language/<int:pk>/edit | wger/core/views/languages.py::LanguageEditView | wger/core/urls.py:56 | '<int:pk>/edit' |  |  |
| wger | POST | /language/<int:pk>/edit | wger/core/views/languages.py::LanguageEditView | wger/core/urls.py:56 | '<int:pk>/edit' |  |  |
| wger | GET | /language/add | wger/core/views/languages.py::LanguageCreateView | wger/core/urls.py:61 | 'add' |  |  |
| wger | POST | /language/add | wger/core/views/languages.py::LanguageCreateView | wger/core/urls.py:61 | 'add' |  |  |
| wger | GET | /language/browser_language/ | wger/core/views/languages.py::use_browser_language | wger/core/urls.py:65 | 'browser_language/' |  |  |
| wger | GET | /user/login | wger/core/views/user.py::WgerLoginView | wger/core/urls.py:70 | 'login' |  |  |
| wger | POST | /user/login | wger/core/views/user.py::WgerLoginView | wger/core/urls.py:70 | 'login' |  |  |
| wger | GET | /user/logout | wger/core/views/user.py::logout | wger/core/urls.py:71 | 'logout' |  |  |
| wger | GET | /user/delete | wger/core/views/user.py::delete | wger/core/urls.py:72 | 'delete' |  |  |
| wger | POST | /user/delete | wger/core/views/user.py::delete | wger/core/urls.py:72 | 'delete' |  |  |
| wger | GET | /user/<int:user_pk>/delete | wger/core/views/user.py::delete | wger/core/urls.py:73 | '<int:user_pk>/delete' |  |  |
| wger | POST | /user/<int:user_pk>/delete | wger/core/views/user.py::delete | wger/core/urls.py:73 | '<int:user_pk>/delete' |  |  |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/views/user.py::trainer_login | wger/core/urls.py:74 | '<int:user_pk>/trainer-login' |  |  |
| wger | GET | /user/registration | wger/core/views/user.py::WgerSignupView | wger/core/urls.py:75 | 'registration' |  |  |
| wger | POST | /user/registration | wger/core/views/user.py::WgerSignupView | wger/core/urls.py:75 | 'registration' |  |  |
| wger | GET | /user/preferences | wger/core/views/user.py::preferences | wger/core/urls.py:76 | 'preferences' |  |  |
| wger | POST | /user/preferences | wger/core/views/user.py::preferences | wger/core/urls.py:76 | 'preferences' |  |  |
| wger | GET | /user/api-key | wger/core/views/user.py::api_key | wger/core/urls.py:77 | 'api-key' |  |  |
| wger | POST | /user/api-key | wger/core/views/user.py::api_key | wger/core/urls.py:77 | 'api-key' |  |  |
| wger | GET | /user/connected-applications | wger/core/views/oidc.py::overview | wger/core/urls.py:79 | 'connected-applications' |  |  |
| wger | POST | /user/connected-applications | wger/core/views/oidc.py::overview | wger/core/urls.py:79 | 'connected-applications' |  |  |
| wger | GET | /user/app-auth/ | wger/core/views/user.py::app_auth_handoff | wger/core/urls.py:83 | 'app-auth/' |  |  |
| wger | GET | /user/demo-entries | wger/core/views/misc.py::demo_entries | wger/core/urls.py:84 | 'demo-entries' |  |  |
| wger | GET | /user/<int:pk>/activate | wger/core/views/user.py::UserActivateView | wger/core/urls.py:85 | '<int:pk>/activate' |  |  |
| wger | POST | /user/<int:pk>/activate | wger/core/views/user.py::UserActivateView | wger/core/urls.py:85 | '<int:pk>/activate' |  |  |
| wger | GET | /user/<int:pk>/deactivate | wger/core/views/user.py::UserDeactivateView | wger/core/urls.py:86 | '<int:pk>/deactivate' |  |  |
| wger | POST | /user/<int:pk>/deactivate | wger/core/views/user.py::UserDeactivateView | wger/core/urls.py:86 | '<int:pk>/deactivate' |  |  |
| wger | GET | /user/<int:pk>/edit | wger/core/views/user.py::UserEditView | wger/core/urls.py:87 | '<int:pk>/edit' |  |  |
| wger | POST | /user/<int:pk>/edit | wger/core/views/user.py::UserEditView | wger/core/urls.py:87 | '<int:pk>/edit' |  |  |
| wger | GET | /user/<int:pk>/overview | wger/core/views/user.py::UserDetailView | wger/core/urls.py:88 | '<int:pk>/overview' |  |  |
| wger | GET | /user/list | wger/core/views/user.py::UserListView | wger/core/urls.py:89 | 'list' |  |  |
| wger | GET | /user/password/change | wger/core/views/user.py::WgerPasswordChangeView | wger/core/urls.py:91 | 'password/change' |  |  |
| wger | POST | /user/password/change | wger/core/views/user.py::WgerPasswordChangeView | wger/core/urls.py:91 | 'password/change' |  |  |
| wger | GET | /user/password/reset/ |  | wger/core/urls.py:97 | 'password/reset/' |  | redirects to account_reset_password of allauth |
| wger | GET | /license/license/list | wger/core/views/license.py::LicenseListView | wger/core/urls.py:106 | 'license/list' |  |  |
| wger | GET | /license/license/add | wger/core/views/license.py::LicenseAddView | wger/core/urls.py:111 | 'license/add' |  |  |
| wger | POST | /license/license/add | wger/core/views/license.py::LicenseAddView | wger/core/urls.py:111 | 'license/add' |  |  |
| wger | GET | /license/license/<int:pk>/edit | wger/core/views/license.py::LicenseUpdateView | wger/core/urls.py:116 | 'license/<int:pk>/edit' |  |  |
| wger | POST | /license/license/<int:pk>/edit | wger/core/views/license.py::LicenseUpdateView | wger/core/urls.py:116 | 'license/<int:pk>/edit' |  |  |
| wger | GET | /license/license/<int:pk>/delete | wger/core/views/license.py::LicenseDeleteView | wger/core/urls.py:121 | 'license/<int:pk>/delete' |  |  |
| wger | POST | /license/license/<int:pk>/delete | wger/core/views/license.py::LicenseDeleteView | wger/core/urls.py:121 | 'license/<int:pk>/delete' |  |  |
| wger | GET | /repetition-unit/list | wger/core/views/repetition_units.py::UnitListView | wger/core/urls.py:130 | 'list' |  |  |
| wger | GET | /repetition-unit/add | wger/core/views/repetition_units.py::AddView | wger/core/urls.py:135 | 'add' |  |  |
| wger | POST | /repetition-unit/add | wger/core/views/repetition_units.py::AddView | wger/core/urls.py:135 | 'add' |  |  |
| wger | GET | /repetition-unit/<int:pk>/edit | wger/core/views/repetition_units.py::UnitUpdateView | wger/core/urls.py:140 | '<int:pk>/edit' |  |  |
| wger | POST | /repetition-unit/<int:pk>/edit | wger/core/views/repetition_units.py::UnitUpdateView | wger/core/urls.py:140 | '<int:pk>/edit' |  |  |
| wger | GET | /repetition-unit/<int:pk>/delete | wger/core/views/repetition_units.py::UnitDeleteView | wger/core/urls.py:145 | '<int:pk>/delete' |  |  |
| wger | POST | /repetition-unit/<int:pk>/delete | wger/core/views/repetition_units.py::UnitDeleteView | wger/core/urls.py:145 | '<int:pk>/delete' |  |  |
| wger | GET | /weight-unit/list | wger/core/views/weight_units.py::UnitListView | wger/core/urls.py:154 | 'list' |  |  |
| wger | GET | /weight-unit/add | wger/core/views/weight_units.py::UnitAddView | wger/core/urls.py:159 | 'add' |  |  |
| wger | POST | /weight-unit/add | wger/core/views/weight_units.py::UnitAddView | wger/core/urls.py:159 | 'add' |  |  |
| wger | GET | /weight-unit/<int:pk>/edit | wger/core/views/weight_units.py::UnitUpdateView | wger/core/urls.py:164 | '<int:pk>/edit' |  |  |
| wger | POST | /weight-unit/<int:pk>/edit | wger/core/views/weight_units.py::UnitUpdateView | wger/core/urls.py:164 | '<int:pk>/edit' |  |  |
| wger | GET | /weight-unit/<int:pk>/delete | wger/core/views/weight_units.py::UnitDeleteView | wger/core/urls.py:169 | '<int:pk>/delete' |  |  |
| wger | POST | /weight-unit/<int:pk>/delete | wger/core/views/weight_units.py::UnitDeleteView | wger/core/urls.py:169 | '<int:pk>/delete' |  |  |
| wger | GET | /routine/templates/overview/private | wger/core/views/react.py::ReactView | wger/manager/urls.py:34 | 'overview/private' |  |  |
| wger | GET | /routine/templates/overview/public | wger/core/views/react.py::ReactView | wger/manager/urls.py:39 | 'overview/public' |  |  |
| wger | GET | /routine/templates/<int:pk>/view | wger/core/views/react.py::ReactView | wger/manager/urls.py:44 | '<int:pk>/view' |  |  |
| wger | GET | /routine/<int:routine_pk>/day/<int:day_pk>/add-logs | wger/core/views/react.py::ReactView | wger/manager/urls.py:53 | '<int:day_pk>/add-logs' |  |  |
| wger | GET | /routine/overview | wger/core/views/react.py::ReactView | wger/manager/urls.py:62 | 'overview' |  |  |
| wger | GET | /routine/add | wger/core/views/react.py::ReactView | wger/manager/urls.py:67 | 'add' |  |  |
| wger | GET | /routine/<int:pk>/edit | wger/core/views/react.py::ReactView | wger/manager/urls.py:72 | '<int:pk>/edit' |  |  |
| wger | GET | /routine/<int:pk>/edit/progression/<int:progression_pk> | wger/core/views/react.py::ReactView | wger/manager/urls.py:77 | '<int:pk>/edit/progression/<int:progression_pk>' |  |  |
| wger | GET | /routine/<int:pk>/statistics | wger/core/views/react.py::ReactView | wger/manager/urls.py:82 | '<int:pk>/statistics' |  |  |
| wger | GET | /routine/<int:pk>/logs | wger/core/views/react.py::ReactView | wger/manager/urls.py:87 | '<int:pk>/logs' |  |  |
| wger | GET | /routine/<int:pk>/view | wger/core/views/react.py::ReactView | wger/manager/urls.py:92 | '<int:pk>/view' |  |  |
| wger | GET | /routine/<int:pk>/table | wger/core/views/react.py::ReactView | wger/manager/urls.py:97 | '<int:pk>/table' |  |  |
| wger | GET | /routine/<int:pk>/copy | wger/manager/views/routine.py::copy_routine | wger/manager/urls.py:102 | '<int:pk>/copy' |  |  |
| wger | GET | /routine/<int:pk>/pdf/log | wger/manager/views/pdf.py::workout_log | wger/manager/urls.py:107 | '<int:pk>/pdf/log' |  |  |
| wger | GET | /routine/<int:pk>/pdf/table | wger/manager/views/pdf.py::workout_view | wger/manager/urls.py:112 | '<int:pk>/pdf/table' |  |  |
| wger | GET | /routine/<int:pk>/ical | wger/manager/views/ical.py::export | wger/manager/urls.py:117 | '<int:pk>/ical' |  |  |
| wger | GET | /routine/calendar | wger/core/views/react.py::ReactView | wger/manager/urls.py:122 | 'calendar' |  |  |
| wger | GET | /exercise/muscle/admin-overview/ | wger/exercises/views/muscles.py::MuscleAdminListView | wger/exercises/urls.py:47 | 'admin-overview/' |  |  |
| wger | GET | /exercise/muscle/add/ | wger/exercises/views/muscles.py::MuscleAddView | wger/exercises/urls.py:52 | 'add/' |  |  |
| wger | POST | /exercise/muscle/add/ | wger/exercises/views/muscles.py::MuscleAddView | wger/exercises/urls.py:52 | 'add/' |  |  |
| wger | GET | /exercise/muscle/<int:pk>/edit/ | wger/exercises/views/muscles.py::MuscleUpdateView | wger/exercises/urls.py:57 | '<int:pk>/edit/' |  |  |
| wger | POST | /exercise/muscle/<int:pk>/edit/ | wger/exercises/views/muscles.py::MuscleUpdateView | wger/exercises/urls.py:57 | '<int:pk>/edit/' |  |  |
| wger | GET | /exercise/muscle/<int:pk>/delete/ | wger/exercises/views/muscles.py::MuscleDeleteView | wger/exercises/urls.py:62 | '<int:pk>/delete/' |  |  |
| wger | POST | /exercise/muscle/<int:pk>/delete/ | wger/exercises/views/muscles.py::MuscleDeleteView | wger/exercises/urls.py:62 | '<int:pk>/delete/' |  |  |
| wger | GET | /exercise/category/list | wger/exercises/views/categories.py::ExerciseCategoryListView | wger/exercises/urls.py:71 | 'list' |  |  |
| wger | GET | /exercise/category/<int:pk>/edit/ | wger/exercises/views/categories.py::ExerciseCategoryUpdateView | wger/exercises/urls.py:76 | '<int:pk>/edit/' |  |  |
| wger | POST | /exercise/category/<int:pk>/edit/ | wger/exercises/views/categories.py::ExerciseCategoryUpdateView | wger/exercises/urls.py:76 | '<int:pk>/edit/' |  |  |
| wger | GET | /exercise/category/add/ | wger/exercises/views/categories.py::ExerciseCategoryAddView | wger/exercises/urls.py:81 | 'add/' |  |  |
| wger | POST | /exercise/category/add/ | wger/exercises/views/categories.py::ExerciseCategoryAddView | wger/exercises/urls.py:81 | 'add/' |  |  |
| wger | GET | /exercise/category/<int:pk>/delete/ | wger/exercises/views/categories.py::ExerciseCategoryDeleteView | wger/exercises/urls.py:86 | '<int:pk>/delete/' |  |  |
| wger | POST | /exercise/category/<int:pk>/delete/ | wger/exercises/views/categories.py::ExerciseCategoryDeleteView | wger/exercises/urls.py:86 | '<int:pk>/delete/' |  |  |
| wger | GET | /exercise/equipment/list | wger/exercises/views/equipment.py::EquipmentListView | wger/exercises/urls.py:95 | 'list' |  |  |
| wger | GET | /exercise/equipment/add | wger/exercises/views/equipment.py::EquipmentAddView | wger/exercises/urls.py:100 | 'add' |  |  |
| wger | POST | /exercise/equipment/add | wger/exercises/views/equipment.py::EquipmentAddView | wger/exercises/urls.py:100 | 'add' |  |  |
| wger | GET | /exercise/equipment/<int:pk>/edit | wger/exercises/views/equipment.py::EquipmentEditView | wger/exercises/urls.py:105 | '<int:pk>/edit' |  |  |
| wger | POST | /exercise/equipment/<int:pk>/edit | wger/exercises/views/equipment.py::EquipmentEditView | wger/exercises/urls.py:105 | '<int:pk>/edit' |  |  |
| wger | GET | /exercise/equipment/<int:pk>/delete | wger/exercises/views/equipment.py::EquipmentDeleteView | wger/exercises/urls.py:110 | '<int:pk>/delete' |  |  |
| wger | POST | /exercise/equipment/<int:pk>/delete | wger/exercises/views/equipment.py::EquipmentDeleteView | wger/exercises/urls.py:110 | '<int:pk>/delete' |  |  |
| wger | GET | /exercise/history/admin-control | wger/exercises/views/history.py::control | wger/exercises/urls.py:36 | 'admin-control' |  |  |
| wger | POST | /exercise/history/admin-control/revert/<int:history_pk>/<int:content_type_id> | wger/exercises/views/history.py::history_revert | wger/exercises/urls.py:38 | 'admin-control/revert/<int:history_pk>/<int:content_type_id>' |  |  |
| wger | GET | /exercise/overview/ | wger/core/views/react.py::ReactView | wger/exercises/urls.py:119 | 'overview/' |  |  |
| wger | GET | /exercise/<int:pk>/view | wger/core/views/react.py::ReactView | wger/exercises/urls.py:124 | '<int:pk>/view' |  |  |
| wger | GET | /exercise/<int:pk>/view/<slug:slug> | wger/core/views/react.py::ReactView | wger/exercises/urls.py:129 | '<int:pk>/view/<slug:slug>' |  |  |
| wger | GET | /exercise/contribute | wger/core/views/react.py::ReactView | wger/exercises/urls.py:134 | 'contribute' |  |  |
| wger | GET | /weight/export-csv/ | wger/weight/views.py::export_csv | wger/weight/urls.py:33 | 'export-csv/' |  |  |
| wger | GET | /weight/import-csv/ | wger/weight/views.py::WeightCsvImportFormPreview | wger/weight/urls.py:38 | 'import-csv/' |  |  |
| wger | POST | /weight/import-csv/ | wger/weight/views.py::WeightCsvImportFormPreview | wger/weight/urls.py:38 | 'import-csv/' |  |  |
| wger | GET | /weight/overview | wger/core/views/react.py::ReactView | wger/weight/urls.py:43 | 'overview' |  | re_path without anchors |
| wger | GET | /nutrition/overview/ | wger/core/views/react.py::ReactView | wger/nutrition/urls.py:39 | 'overview/' |  |  |
| wger | GET | /nutrition/<uuid:id>/view/ | wger/core/views/react.py::ReactView | wger/nutrition/urls.py:44 | '<uuid:id>/view/' |  |  |
| wger | GET | /nutrition/<uuid:id>/diary/ | wger/core/views/react.py::ReactView | wger/nutrition/urls.py:51 | '<uuid:id>/diary/' |  |  |
| wger | GET | /nutrition/<id>/<date>/ | wger/core/views/react.py::ReactView | wger/nutrition/urls.py:56 | (?P<id>[0-9a-f-]+) |  |  |
| wger | GET | /nutrition/<uuid:pk>/copy | wger/nutrition/views/plan.py::copy | wger/nutrition/urls.py:61 | '<uuid:pk>/copy' |  |  |
| wger | GET | /nutrition/<uuid:id>/pdf | wger/nutrition/views/plan.py::export_pdf | wger/nutrition/urls.py:66 | '<uuid:id>/pdf' |  |  |
| wger | GET | /nutrition/ingredient/<int:pk>/delete/ | wger/nutrition/views/ingredient.py::IngredientDeleteView | wger/nutrition/urls.py:75 | '<int:pk>/delete/' |  |  |
| wger | POST | /nutrition/ingredient/<int:pk>/delete/ | wger/nutrition/views/ingredient.py::IngredientDeleteView | wger/nutrition/urls.py:75 | '<int:pk>/delete/' |  |  |
| wger | GET | /nutrition/ingredient/<int:pk>/edit/ | wger/nutrition/views/ingredient.py::IngredientEditView | wger/nutrition/urls.py:80 | '<int:pk>/edit/' |  |  |
| wger | POST | /nutrition/ingredient/<int:pk>/edit/ | wger/nutrition/views/ingredient.py::IngredientEditView | wger/nutrition/urls.py:80 | '<int:pk>/edit/' |  |  |
| wger | GET | /nutrition/ingredient/add/ | wger/nutrition/views/ingredient.py::IngredientCreateView | wger/nutrition/urls.py:85 | 'add/' |  |  |
| wger | POST | /nutrition/ingredient/add/ | wger/nutrition/views/ingredient.py::IngredientCreateView | wger/nutrition/urls.py:85 | 'add/' |  |  |
| wger | GET | /nutrition/ingredient/overview/ | wger/nutrition/views/ingredient.py::IngredientListView | wger/nutrition/urls.py:90 | 'overview/' |  |  |
| wger | GET | /nutrition/ingredient/<int:pk>/view/ | wger/nutrition/views/ingredient.py::view | wger/nutrition/urls.py:95 | '<int:pk>/view/' |  |  |
| wger | GET | /nutrition/ingredient/<int:pk>/view/<slug:slug>/ | wger/nutrition/views/ingredient.py::view | wger/nutrition/urls.py:100 | '<int:pk>/view/<slug:slug>/' |  |  |
| wger | GET | /nutrition/unit-to-ingredient/add/<int:ingredient_pk>/ | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientCreateView | wger/nutrition/urls.py:109 | 'add/<int:ingredient_pk>/' |  |  |
| wger | POST | /nutrition/unit-to-ingredient/add/<int:ingredient_pk>/ | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientCreateView | wger/nutrition/urls.py:109 | 'add/<int:ingredient_pk>/' |  |  |
| wger | GET | /nutrition/unit-to-ingredient/<int:pk>/edit/ | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientUpdateView | wger/nutrition/urls.py:114 | '<int:pk>/edit/' |  |  |
| wger | POST | /nutrition/unit-to-ingredient/<int:pk>/edit/ | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientUpdateView | wger/nutrition/urls.py:114 | '<int:pk>/edit/' |  |  |
| wger | GET | /nutrition/unit-to-ingredient/<int:pk>/delete/ | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientDeleteView | wger/nutrition/urls.py:119 | '<int:pk>/delete/' |  |  |
| wger | POST | /nutrition/unit-to-ingredient/<int:pk>/delete/ | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientDeleteView | wger/nutrition/urls.py:119 | '<int:pk>/delete/' |  |  |
| wger | GET | /nutrition/calculator/bmi/ | wger/core/views/react.py::ReactView | wger/nutrition/urls.py:176 | 'calculator/bmi/' |  |  |
| wger | GET | /nutrition/calculator/calories/ | wger/nutrition/views/calculator.py::view | wger/nutrition/urls.py:183 | 'calculator/calories/' |  |  |
| wger | POST | /nutrition/calculator/calories/bmr | wger/nutrition/views/calculator.py::calculate_bmr | wger/nutrition/urls.py:142 | 'bmr' |  |  |
| wger | POST | /nutrition/calculator/calories/activities | wger/nutrition/views/calculator.py::calculate_activities | wger/nutrition/urls.py:147 | 'activities' |  |  |
| wger | GET | /software/terms-of-service |  | wger/software/urls.py:34 | 'terms-of-service' | wger/software/templates/tos.html |  |
| wger | GET | /software/features | wger/software/views.py::features | wger/software/urls.py:39 | 'features' |  |  |
| wger | GET | /software/code |  | wger/software/urls.py:44 | 'code' |  | redirects to the repository on GitHub |
| wger | GET | /software/about-us |  | wger/software/urls.py:49 | 'about-us' | wger/software/templates/about_us.html |  |
| wger | GET | /software/api |  | wger/software/urls.py:57 | 'api' | wger/software/templates/api.html |  |
| wger | GET | /config/gym-config/edit | wger/config/views/gym_config.py::GymConfigUpdateView | wger/config/urls.py:28 | 'edit' |  |  |
| wger | POST | /config/gym-config/edit | wger/config/views/gym_config.py::GymConfigUpdateView | wger/config/urls.py:28 | 'edit' |  |  |
| wger | GET | /gym/list | wger/gym/views/gym.py::GymListView | wger/gym/urls.py:39 | 'list' |  |  |
| wger | GET | /gym/new-user-data/view | wger/gym/views/gym.py::gym_new_user_info | wger/gym/urls.py:44 | 'new-user-data/view' |  |  |
| wger | GET | /gym/new-user-data/export | wger/gym/views/gym.py::gym_new_user_info_export | wger/gym/urls.py:49 | 'new-user-data/export' |  |  |
| wger | GET | /gym/<int:pk>/members | wger/gym/views/gym.py::GymUserListView | wger/gym/urls.py:54 | '<int:pk>/members' |  |  |
| wger | GET | /gym/<int:gym_pk>/add-member | wger/gym/views/gym.py::GymAddUserView | wger/gym/urls.py:59 | '<int:gym_pk>/add-member' |  |  |
| wger | POST | /gym/<int:gym_pk>/add-member | wger/gym/views/gym.py::GymAddUserView | wger/gym/urls.py:59 | '<int:gym_pk>/add-member' |  |  |
| wger | GET | /gym/add | wger/gym/views/gym.py::GymAddView | wger/gym/urls.py:64 | 'add' |  |  |
| wger | POST | /gym/add | wger/gym/views/gym.py::GymAddView | wger/gym/urls.py:64 | 'add' |  |  |
| wger | GET | /gym/<int:pk>/edit | wger/gym/views/gym.py::GymUpdateView | wger/gym/urls.py:69 | '<int:pk>/edit' |  |  |
| wger | POST | /gym/<int:pk>/edit | wger/gym/views/gym.py::GymUpdateView | wger/gym/urls.py:69 | '<int:pk>/edit' |  |  |
| wger | GET | /gym/<int:pk>/delete | wger/gym/views/gym.py::GymDeleteView | wger/gym/urls.py:74 | '<int:pk>/delete' |  |  |
| wger | POST | /gym/<int:pk>/delete | wger/gym/views/gym.py::GymDeleteView | wger/gym/urls.py:74 | '<int:pk>/delete' |  |  |
| wger | GET | /gym/user/<int:user_pk>/permission-edit | wger/gym/views/gym.py::gym_permissions_user_edit | wger/gym/urls.py:79 | 'user/<int:user_pk>/permission-edit' |  |  |
| wger | POST | /gym/user/<int:user_pk>/permission-edit | wger/gym/views/gym.py::gym_permissions_user_edit | wger/gym/urls.py:79 | 'user/<int:user_pk>/permission-edit' |  |  |
| wger | GET | /gym/user/<int:user_pk>/reset-user-password | wger/gym/views/gym.py::reset_user_password | wger/gym/urls.py:84 | 'user/<int:user_pk>/reset-user-password' |  |  |
| wger | POST | /gym/user/<int:user_pk>/reset-user-password | wger/gym/views/gym.py::reset_user_password | wger/gym/urls.py:84 | 'user/<int:user_pk>/reset-user-password' |  |  |
| wger | GET | /gym/config/<int:pk>/edit | wger/gym/views/config.py::GymConfigUpdateView | wger/gym/urls.py:93 | '<int:pk>/edit' |  |  |
| wger | POST | /gym/config/<int:pk>/edit | wger/gym/views/config.py::GymConfigUpdateView | wger/gym/urls.py:93 | '<int:pk>/edit' |  |  |
| wger | GET | /gym/admin-config/<int:pk>/edit | wger/gym/views/admin_config.py::ConfigUpdateView | wger/gym/urls.py:102 | '<int:pk>/edit' |  |  |
| wger | POST | /gym/admin-config/<int:pk>/edit | wger/gym/views/admin_config.py::ConfigUpdateView | wger/gym/urls.py:102 | '<int:pk>/edit' |  |  |
| wger | GET | /gym/user-config/<int:pk>/edit | wger/gym/views/user_config.py::ConfigUpdateView | wger/gym/urls.py:111 | '<int:pk>/edit' |  |  |
| wger | POST | /gym/user-config/<int:pk>/edit | wger/gym/views/user_config.py::ConfigUpdateView | wger/gym/urls.py:111 | '<int:pk>/edit' |  |  |
| wger | GET | /gym/notes/list/user/<int:user_pk> | wger/gym/views/admin_notes.py::ListView | wger/gym/urls.py:120 | 'list/user/<int:user_pk>' |  |  |
| wger | GET | /gym/notes/add/user/<int:user_pk> | wger/gym/views/admin_notes.py::AddView | wger/gym/urls.py:125 | 'add/user/<int:user_pk>' |  |  |
| wger | POST | /gym/notes/add/user/<int:user_pk> | wger/gym/views/admin_notes.py::AddView | wger/gym/urls.py:125 | 'add/user/<int:user_pk>' |  |  |
| wger | GET | /gym/notes/<int:pk>/edit | wger/gym/views/admin_notes.py::UpdateView | wger/gym/urls.py:130 | '<int:pk>/edit' |  |  |
| wger | POST | /gym/notes/<int:pk>/edit | wger/gym/views/admin_notes.py::UpdateView | wger/gym/urls.py:130 | '<int:pk>/edit' |  |  |
| wger | GET | /gym/notes/<int:pk>/delete | wger/gym/views/admin_notes.py::DeleteView | wger/gym/urls.py:135 | '<int:pk>/delete' |  |  |
| wger | POST | /gym/notes/<int:pk>/delete | wger/gym/views/admin_notes.py::DeleteView | wger/gym/urls.py:135 | '<int:pk>/delete' |  |  |
| wger | GET | /gym/document/list/user/<int:user_pk> | wger/gym/views/document.py::ListView | wger/gym/urls.py:144 | 'list/user/<int:user_pk>' |  |  |
| wger | GET | /gym/document/add/user/<int:user_pk> | wger/gym/views/document.py::AddView | wger/gym/urls.py:149 | 'add/user/<int:user_pk>' |  |  |
| wger | POST | /gym/document/add/user/<int:user_pk> | wger/gym/views/document.py::AddView | wger/gym/urls.py:149 | 'add/user/<int:user_pk>' |  |  |
| wger | GET | /gym/document/<int:pk>/edit | wger/gym/views/document.py::UpdateView | wger/gym/urls.py:154 | '<int:pk>/edit' |  |  |
| wger | POST | /gym/document/<int:pk>/edit | wger/gym/views/document.py::UpdateView | wger/gym/urls.py:154 | '<int:pk>/edit' |  |  |
| wger | GET | /gym/document/<int:pk>/delete | wger/gym/views/document.py::DeleteView | wger/gym/urls.py:159 | '<int:pk>/delete' |  |  |
| wger | POST | /gym/document/<int:pk>/delete | wger/gym/views/document.py::DeleteView | wger/gym/urls.py:159 | '<int:pk>/delete' |  |  |
| wger | GET | /gym/contract/add/<int:user_pk> | wger/gym/views/contract.py::AddView | wger/gym/urls.py:168 | 'add/<int:user_pk>' |  |  |
| wger | POST | /gym/contract/add/<int:user_pk> | wger/gym/views/contract.py::AddView | wger/gym/urls.py:168 | 'add/<int:user_pk>' |  |  |
| wger | GET | /gym/contract/view/<int:pk> | wger/gym/views/contract.py::DetailView | wger/gym/urls.py:173 | 'view/<int:pk>' |  |  |
| wger | GET | /gym/contract/edit/<int:pk> | wger/gym/views/contract.py::UpdateView | wger/gym/urls.py:178 | 'edit/<int:pk>' |  |  |
| wger | POST | /gym/contract/edit/<int:pk> | wger/gym/views/contract.py::UpdateView | wger/gym/urls.py:178 | 'edit/<int:pk>' |  |  |
| wger | GET | /gym/contract/list/<int:user_pk> | wger/gym/views/contract.py::ListView | wger/gym/urls.py:183 | 'list/<int:user_pk>' |  |  |
| wger | GET | /gym/contract-type/add/<int:gym_pk> | wger/gym/views/contract_type.py::AddView | wger/gym/urls.py:192 | 'add/<int:gym_pk>' |  |  |
| wger | POST | /gym/contract-type/add/<int:gym_pk> | wger/gym/views/contract_type.py::AddView | wger/gym/urls.py:192 | 'add/<int:gym_pk>' |  |  |
| wger | GET | /gym/contract-type/edit/<int:pk> | wger/gym/views/contract_type.py::UpdateView | wger/gym/urls.py:197 | 'edit/<int:pk>' |  |  |
| wger | POST | /gym/contract-type/edit/<int:pk> | wger/gym/views/contract_type.py::UpdateView | wger/gym/urls.py:197 | 'edit/<int:pk>' |  |  |
| wger | GET | /gym/contract-type/delete/<int:pk> | wger/gym/views/contract_type.py::DeleteView | wger/gym/urls.py:202 | 'delete/<int:pk>' |  |  |
| wger | POST | /gym/contract-type/delete/<int:pk> | wger/gym/views/contract_type.py::DeleteView | wger/gym/urls.py:202 | 'delete/<int:pk>' |  |  |
| wger | GET | /gym/contract-type/list/<int:gym_pk> | wger/gym/views/contract_type.py::ListView | wger/gym/urls.py:207 | 'list/<int:gym_pk>' |  |  |
| wger | GET | /gym/contract-option/add/<int:gym_pk> | wger/gym/views/contract_option.py::AddView | wger/gym/urls.py:216 | 'add/<int:gym_pk>' |  |  |
| wger | POST | /gym/contract-option/add/<int:gym_pk> | wger/gym/views/contract_option.py::AddView | wger/gym/urls.py:216 | 'add/<int:gym_pk>' |  |  |
| wger | GET | /gym/contract-option/edit/<int:pk> | wger/gym/views/contract_option.py::UpdateView | wger/gym/urls.py:221 | 'edit/<int:pk>' |  |  |
| wger | POST | /gym/contract-option/edit/<int:pk> | wger/gym/views/contract_option.py::UpdateView | wger/gym/urls.py:221 | 'edit/<int:pk>' |  |  |
| wger | GET | /gym/contract-option/delete/<int:pk> | wger/gym/views/contract_option.py::DeleteView | wger/gym/urls.py:226 | 'delete/<int:pk>' |  |  |
| wger | POST | /gym/contract-option/delete/<int:pk> | wger/gym/views/contract_option.py::DeleteView | wger/gym/urls.py:226 | 'delete/<int:pk>' |  |  |
| wger | GET | /gym/contract-option/list/<int:gym_pk> | wger/gym/views/contract_option.py::ListView | wger/gym/urls.py:231 | 'list/<int:gym_pk>' |  |  |
| wger | GET | /gym/export/users/<int:gym_pk> | wger/gym/views/export.py::users | wger/gym/urls.py:240 | 'users/<int:gym_pk>' |  |  |
| wger | GET | /gallery/overview | wger/gallery/views/images.py::overview | wger/gallery/urls.py:28 | 'overview' |  |  |
| wger | GET | /gallery/<int:pk>/edit | wger/gallery/views/images.py::ImageUpdateView | wger/gallery/urls.py:33 | '<int:pk>/edit' |  |  |
| wger | POST | /gallery/<int:pk>/edit | wger/gallery/views/images.py::ImageUpdateView | wger/gallery/urls.py:33 | '<int:pk>/edit' |  |  |
| wger | GET | /gallery/add | wger/gallery/views/images.py::ImageAddView | wger/gallery/urls.py:38 | 'add' |  |  |
| wger | POST | /gallery/add | wger/gallery/views/images.py::ImageAddView | wger/gallery/urls.py:38 | 'add' |  |  |
| wger | GET | /gallery/<int:pk>/delete | wger/gallery/views/images.py::ImageDeleteView | wger/gallery/urls.py:43 | '<int:pk>/delete' |  |  |
| wger | POST | /gallery/<int:pk>/delete | wger/gallery/views/images.py::ImageDeleteView | wger/gallery/urls.py:43 | '<int:pk>/delete' |  |  |
| wger | GET | /trophies/ | wger/core/views/react.py::ReactView | wger/trophies/urls.py:28 | '' |  |  |
| wger | GET | /trophies/admin | wger/trophies/views.py::TrophiesOverview | wger/trophies/urls.py:33 | 'admin' |  |  |
| wger | GET | /measurement/ | wger/core/views/react.py::ReactView | wger/measurements/urls.py:25 | '' |  |  |
| wger | GET | /measurement/category/<uuid:pk> | wger/core/views/react.py::ReactView | wger/measurements/urls.py:30 | 'category/<uuid:pk>' |  |  |
| wger | GET | /email/overview/gym/<int:gym_pk> | wger/mailer/views/gym.py::EmailLogListView | wger/mailer/urls.py:29 | 'overview/gym/<int:gym_pk>' |  |  |
| wger | GET | /email/add/gym/<int:gym_pk> | wger/mailer/views/gym.py::EmailListFormPreview | wger/mailer/urls.py:34 | 'add/gym/<int:gym_pk>' |  |  |
| wger | POST | /email/add/gym/<int:gym_pk> | wger/mailer/views/gym.py::EmailListFormPreview | wger/mailer/urls.py:34 | 'add/gym/<int:gym_pk>' |  |  |
| wger | GET | /sitemap.xml | wger/exercises/sitemap.py::ExercisesSitemap | wger/urls.py:288 | 'sitemap.xml' |  |  |
| wger | GET | /sitemap-<section>.xml | wger/exercises/sitemap.py::ExercisesSitemap | wger/urls.py:290 | 'sitemap-<section>.xml' |  |  |
| wger | GET | /robots.txt | wger/utils/generic_views.py::TextTemplateView | wger/urls.py:302 | 'robots.txt' | wger/core/templates/robots.txt |  |
| wger | POST | /i18n/* |  | wger/urls.py:301 | 'i18n/' |  | django.conf.urls.i18n: setlang/ |
| wger | * | /account/* |  | wger/urls.py:305 | 'account/' |  | allauth.urls |
| wger | * | /allauth/* |  | wger/urls.py:307 | 'allauth/' |  | allauth.headless.urls |
| wger | GET | /identity/o/authorize | wger/utils/oidc_auth.py::authorization_view | wger/urls.py:311 | 'identity/o/authorize' |  |  |
| wger | POST | /identity/o/authorize | wger/utils/oidc_auth.py::authorization_view | wger/urls.py:311 | 'identity/o/authorize' |  |  |
| wger | * | /* |  | wger/urls.py:312 | allauth.idp.urls |  | allauth.idp.urls: the discovery document, the token, revocation and key endpoints of the OpenID Connect provider |
| wger | GET | /prometheus/* |  | wger/urls.py:400 | 'prometheus/' |  | django_prometheus.urls, only with EXPOSE_PROMETHEUS_METRICS |
| wger | GET | /media/* |  | wger/urls.py:396 | settings.MEDIA_URL |  | uploaded files, served by Django only with DEBUG |
| wger | POST | /api/v2/exercise-submission/ | wger/exercises/api/views.py::ExerciseSubmissionViewSet | wger/urls.py:315 | 'api/v2/exercise-submission/' |  |  |
| wger | POST | /api/v2/check-language/ | wger/core/api/views.py::check_language | wger/urls.py:319 | 'api/v2/check-language/' |  |  |
| wger | GET | /api/v2/userprofile/ | wger/core/api/views.py::UserProfileView | wger/urls.py:321 | 'api/v2/userprofile/' |  |  |
| wger | PUT | /api/v2/userprofile/ | wger/core/api/views.py::UserProfileView | wger/urls.py:321 | 'api/v2/userprofile/' |  |  |
| wger | PATCH | /api/v2/userprofile/ | wger/core/api/views.py::UserProfileView | wger/urls.py:321 | 'api/v2/userprofile/' |  |  |
| wger | POST | /api/v2/userprofile/ | wger/core/api/views.py::UserProfileView.post | wger/urls.py:321 | 'api/v2/userprofile/' |  |  |
| wger | POST | /api/v2/userprofile/verify-email/ | wger/core/api/views.py::VerifyEmailView | wger/urls.py:326 | 'api/v2/userprofile/verify-email/' |  |  |
| wger | GET | /api/v2/ |  | wger/urls.py:330 | 'api/v2/' |  | root view of the DefaultRouter |
| wger | POST | /api/v2/token/refresh |  | wger/urls.py:331 | 'api/v2/token/refresh' |  | TokenRefreshView of simplejwt |
| wger | POST | /api/v2/token/verify |  | wger/urls.py:332 | 'api/v2/token/verify' |  | TokenVerifyView of simplejwt |
| wger | GET | /api/v2/version/ | wger/core/api/views.py::ApplicationVersionView | wger/urls.py:335 | 'api/v2/version/' |  |  |
| wger | GET | /api/v2/check-permission/ | wger/core/api/views.py::PermissionView | wger/urls.py:340 | 'api/v2/check-permission/' |  |  |
| wger | GET | /api/v2/min-app-version/ | wger/core/api/views.py::RequiredApplicationVersionView | wger/urls.py:345 | 'api/v2/min-app-version/' |  |  |
| wger | GET | /api/v2/min-server-version/ | wger/core/api/views.py::RequiredServerVersionView | wger/urls.py:350 | 'api/v2/min-server-version/' |  |  |
| wger | GET | /api/v2/powersync-token | wger/core/api/views.py::get_powersync_token | wger/urls.py:355 | 'api/v2/powersync-token' |  |  |
| wger | GET | /api/v2/powersync-keys | wger/core/api/views.py::get_powersync_keys | wger/urls.py:360 | 'api/v2/powersync-keys' |  |  |
| wger | PUT | /api/v2/upload-powersync-data | wger/core/api/views.py::upload_powersync_data | wger/urls.py:365 | 'api/v2/upload-powersync-data' |  |  |
| wger | PATCH | /api/v2/upload-powersync-data | wger/core/api/views.py::upload_powersync_data | wger/urls.py:365 | 'api/v2/upload-powersync-data' |  |  |
| wger | DELETE | /api/v2/upload-powersync-data | wger/core/api/views.py::upload_powersync_data | wger/urls.py:365 | 'api/v2/upload-powersync-data' |  |  |
| wger | GET | /api/v2/schema | wger/utils/api_schema.py::CachedSchemaGenerator | wger/urls.py:375 | 'api/v2/schema' |  |  |
| wger | GET | /api/v2/schema/ui |  | wger/urls.py:380 | 'api/v2/schema/ui' |  | SpectacularSwaggerView |
| wger | GET | /api/v2/schema/redoc |  | wger/urls.py:385 | 'api/v2/schema/redoc' |  | SpectacularRedocView |
| wger | GET | /api/v2/routine/ | wger/manager/api/views.py::RoutineViewSet | wger/urls.py:66 | 'routine' |  |  |
| wger | POST | /api/v2/routine/ | wger/manager/api/views.py::RoutineViewSet | wger/urls.py:66 | 'routine' |  |  |
| wger | GET | /api/v2/routine/{pk}/ | wger/manager/api/views.py::RoutineViewSet | wger/urls.py:66 | 'routine' |  |  |
| wger | PUT | /api/v2/routine/{pk}/ | wger/manager/api/views.py::RoutineViewSet | wger/urls.py:66 | 'routine' |  |  |
| wger | PATCH | /api/v2/routine/{pk}/ | wger/manager/api/views.py::RoutineViewSet | wger/urls.py:66 | 'routine' |  |  |
| wger | DELETE | /api/v2/routine/{pk}/ | wger/manager/api/views.py::RoutineViewSet | wger/urls.py:66 | 'routine' |  |  |
| wger | GET | /api/v2/routine/{pk}/date-sequence-display/ | wger/manager/api/views.py::RoutineViewSet.date_sequence_display_mode | wger/manager/api/views.py:133 | 'date-sequence-display' |  |  |
| wger | GET | /api/v2/routine/{pk}/date-sequence-gym/ | wger/manager/api/views.py::RoutineViewSet.date_sequence_gym_mode | wger/manager/api/views.py:149 | 'date-sequence-gym' |  |  |
| wger | GET | /api/v2/routine/{pk}/structure/ | wger/manager/api/views.py::RoutineViewSet.structure | wger/manager/api/views.py:166 | structure |  |  |
| wger | GET | /api/v2/routine/{pk}/logs/ | wger/manager/api/views.py::RoutineViewSet.logs | wger/manager/api/views.py:180 | 'logs' |  |  |
| wger | GET | /api/v2/routine/{pk}/stats/ | wger/manager/api/views.py::RoutineViewSet.stats | wger/manager/api/views.py:195 | 'stats' |  |  |
| wger | GET | /api/v2/templates/ | wger/manager/api/views.py::UserRoutineTemplateViewSet | wger/urls.py:67 | 'templates' |  |  |
| wger | GET | /api/v2/templates/{pk}/ | wger/manager/api/views.py::UserRoutineTemplateViewSet | wger/urls.py:67 | 'templates' |  |  |
| wger | GET | /api/v2/public-templates/ | wger/manager/api/views.py::PublicRoutineTemplateViewSet | wger/urls.py:69 | 'public-templates' |  |  |
| wger | GET | /api/v2/public-templates/{pk}/ | wger/manager/api/views.py::PublicRoutineTemplateViewSet | wger/urls.py:69 | 'public-templates' |  |  |
| wger | GET | /api/v2/workoutsession/ | wger/manager/api/views.py::WorkoutSessionViewSet | wger/urls.py:74 | 'workoutsession' |  |  |
| wger | POST | /api/v2/workoutsession/ | wger/manager/api/views.py::WorkoutSessionViewSet | wger/urls.py:74 | 'workoutsession' |  |  |
| wger | GET | /api/v2/workoutsession/{pk}/ | wger/manager/api/views.py::WorkoutSessionViewSet | wger/urls.py:74 | 'workoutsession' |  |  |
| wger | PUT | /api/v2/workoutsession/{pk}/ | wger/manager/api/views.py::WorkoutSessionViewSet | wger/urls.py:74 | 'workoutsession' |  |  |
| wger | PATCH | /api/v2/workoutsession/{pk}/ | wger/manager/api/views.py::WorkoutSessionViewSet | wger/urls.py:74 | 'workoutsession' |  |  |
| wger | DELETE | /api/v2/workoutsession/{pk}/ | wger/manager/api/views.py::WorkoutSessionViewSet | wger/urls.py:74 | 'workoutsession' |  |  |
| wger | GET | /api/v2/day/ | wger/manager/api/views.py::RoutineDayViewSet | wger/urls.py:79 | 'day' |  |  |
| wger | POST | /api/v2/day/ | wger/manager/api/views.py::RoutineDayViewSet | wger/urls.py:79 | 'day' |  |  |
| wger | GET | /api/v2/day/{pk}/ | wger/manager/api/views.py::RoutineDayViewSet | wger/urls.py:79 | 'day' |  |  |
| wger | PUT | /api/v2/day/{pk}/ | wger/manager/api/views.py::RoutineDayViewSet | wger/urls.py:79 | 'day' |  |  |
| wger | PATCH | /api/v2/day/{pk}/ | wger/manager/api/views.py::RoutineDayViewSet | wger/urls.py:79 | 'day' |  |  |
| wger | DELETE | /api/v2/day/{pk}/ | wger/manager/api/views.py::RoutineDayViewSet | wger/urls.py:79 | 'day' |  |  |
| wger | GET | /api/v2/slot/ | wger/manager/api/views.py::SlotViewSet | wger/urls.py:84 | 'slot' |  |  |
| wger | POST | /api/v2/slot/ | wger/manager/api/views.py::SlotViewSet | wger/urls.py:84 | 'slot' |  |  |
| wger | GET | /api/v2/slot/{pk}/ | wger/manager/api/views.py::SlotViewSet | wger/urls.py:84 | 'slot' |  |  |
| wger | PUT | /api/v2/slot/{pk}/ | wger/manager/api/views.py::SlotViewSet | wger/urls.py:84 | 'slot' |  |  |
| wger | PATCH | /api/v2/slot/{pk}/ | wger/manager/api/views.py::SlotViewSet | wger/urls.py:84 | 'slot' |  |  |
| wger | DELETE | /api/v2/slot/{pk}/ | wger/manager/api/views.py::SlotViewSet | wger/urls.py:84 | 'slot' |  |  |
| wger | GET | /api/v2/slot-entry/ | wger/manager/api/views.py::SlotEntryViewSet | wger/urls.py:89 | 'slot-entry' |  |  |
| wger | POST | /api/v2/slot-entry/ | wger/manager/api/views.py::SlotEntryViewSet | wger/urls.py:89 | 'slot-entry' |  |  |
| wger | GET | /api/v2/slot-entry/{pk}/ | wger/manager/api/views.py::SlotEntryViewSet | wger/urls.py:89 | 'slot-entry' |  |  |
| wger | PUT | /api/v2/slot-entry/{pk}/ | wger/manager/api/views.py::SlotEntryViewSet | wger/urls.py:89 | 'slot-entry' |  |  |
| wger | PATCH | /api/v2/slot-entry/{pk}/ | wger/manager/api/views.py::SlotEntryViewSet | wger/urls.py:89 | 'slot-entry' |  |  |
| wger | DELETE | /api/v2/slot-entry/{pk}/ | wger/manager/api/views.py::SlotEntryViewSet | wger/urls.py:89 | 'slot-entry' |  |  |
| wger | GET | /api/v2/weight-config/ | wger/manager/api/views.py::WeightConfigViewSet | wger/urls.py:94 | 'weight-config' |  |  |
| wger | POST | /api/v2/weight-config/ | wger/manager/api/views.py::WeightConfigViewSet | wger/urls.py:94 | 'weight-config' |  |  |
| wger | GET | /api/v2/weight-config/{pk}/ | wger/manager/api/views.py::WeightConfigViewSet | wger/urls.py:94 | 'weight-config' |  |  |
| wger | PUT | /api/v2/weight-config/{pk}/ | wger/manager/api/views.py::WeightConfigViewSet | wger/urls.py:94 | 'weight-config' |  |  |
| wger | PATCH | /api/v2/weight-config/{pk}/ | wger/manager/api/views.py::WeightConfigViewSet | wger/urls.py:94 | 'weight-config' |  |  |
| wger | DELETE | /api/v2/weight-config/{pk}/ | wger/manager/api/views.py::WeightConfigViewSet | wger/urls.py:94 | 'weight-config' |  |  |
| wger | GET | /api/v2/max-weight-config/ | wger/manager/api/views.py::MaxWeightConfigViewSet | wger/urls.py:99 | 'max-weight-config' |  |  |
| wger | POST | /api/v2/max-weight-config/ | wger/manager/api/views.py::MaxWeightConfigViewSet | wger/urls.py:99 | 'max-weight-config' |  |  |
| wger | GET | /api/v2/max-weight-config/{pk}/ | wger/manager/api/views.py::MaxWeightConfigViewSet | wger/urls.py:99 | 'max-weight-config' |  |  |
| wger | PUT | /api/v2/max-weight-config/{pk}/ | wger/manager/api/views.py::MaxWeightConfigViewSet | wger/urls.py:99 | 'max-weight-config' |  |  |
| wger | PATCH | /api/v2/max-weight-config/{pk}/ | wger/manager/api/views.py::MaxWeightConfigViewSet | wger/urls.py:99 | 'max-weight-config' |  |  |
| wger | DELETE | /api/v2/max-weight-config/{pk}/ | wger/manager/api/views.py::MaxWeightConfigViewSet | wger/urls.py:99 | 'max-weight-config' |  |  |
| wger | GET | /api/v2/repetitions-config/ | wger/manager/api/views.py::RepetitionsConfigViewSet | wger/urls.py:104 | 'repetitions-config' |  |  |
| wger | POST | /api/v2/repetitions-config/ | wger/manager/api/views.py::RepetitionsConfigViewSet | wger/urls.py:104 | 'repetitions-config' |  |  |
| wger | GET | /api/v2/repetitions-config/{pk}/ | wger/manager/api/views.py::RepetitionsConfigViewSet | wger/urls.py:104 | 'repetitions-config' |  |  |
| wger | PUT | /api/v2/repetitions-config/{pk}/ | wger/manager/api/views.py::RepetitionsConfigViewSet | wger/urls.py:104 | 'repetitions-config' |  |  |
| wger | PATCH | /api/v2/repetitions-config/{pk}/ | wger/manager/api/views.py::RepetitionsConfigViewSet | wger/urls.py:104 | 'repetitions-config' |  |  |
| wger | DELETE | /api/v2/repetitions-config/{pk}/ | wger/manager/api/views.py::RepetitionsConfigViewSet | wger/urls.py:104 | 'repetitions-config' |  |  |
| wger | GET | /api/v2/max-repetitions-config/ | wger/manager/api/views.py::MaxRepetitionsConfigViewSet | wger/urls.py:109 | 'max-repetitions-config' |  |  |
| wger | POST | /api/v2/max-repetitions-config/ | wger/manager/api/views.py::MaxRepetitionsConfigViewSet | wger/urls.py:109 | 'max-repetitions-config' |  |  |
| wger | GET | /api/v2/max-repetitions-config/{pk}/ | wger/manager/api/views.py::MaxRepetitionsConfigViewSet | wger/urls.py:109 | 'max-repetitions-config' |  |  |
| wger | PUT | /api/v2/max-repetitions-config/{pk}/ | wger/manager/api/views.py::MaxRepetitionsConfigViewSet | wger/urls.py:109 | 'max-repetitions-config' |  |  |
| wger | PATCH | /api/v2/max-repetitions-config/{pk}/ | wger/manager/api/views.py::MaxRepetitionsConfigViewSet | wger/urls.py:109 | 'max-repetitions-config' |  |  |
| wger | DELETE | /api/v2/max-repetitions-config/{pk}/ | wger/manager/api/views.py::MaxRepetitionsConfigViewSet | wger/urls.py:109 | 'max-repetitions-config' |  |  |
| wger | GET | /api/v2/sets-config/ | wger/manager/api/views.py::SetsConfigViewSet | wger/urls.py:114 | 'sets-config' |  |  |
| wger | POST | /api/v2/sets-config/ | wger/manager/api/views.py::SetsConfigViewSet | wger/urls.py:114 | 'sets-config' |  |  |
| wger | GET | /api/v2/sets-config/{pk}/ | wger/manager/api/views.py::SetsConfigViewSet | wger/urls.py:114 | 'sets-config' |  |  |
| wger | PUT | /api/v2/sets-config/{pk}/ | wger/manager/api/views.py::SetsConfigViewSet | wger/urls.py:114 | 'sets-config' |  |  |
| wger | PATCH | /api/v2/sets-config/{pk}/ | wger/manager/api/views.py::SetsConfigViewSet | wger/urls.py:114 | 'sets-config' |  |  |
| wger | DELETE | /api/v2/sets-config/{pk}/ | wger/manager/api/views.py::SetsConfigViewSet | wger/urls.py:114 | 'sets-config' |  |  |
| wger | GET | /api/v2/max-sets-config/ | wger/manager/api/views.py::MaxSetsConfigViewSet | wger/urls.py:119 | 'max-sets-config' |  |  |
| wger | POST | /api/v2/max-sets-config/ | wger/manager/api/views.py::MaxSetsConfigViewSet | wger/urls.py:119 | 'max-sets-config' |  |  |
| wger | GET | /api/v2/max-sets-config/{pk}/ | wger/manager/api/views.py::MaxSetsConfigViewSet | wger/urls.py:119 | 'max-sets-config' |  |  |
| wger | PUT | /api/v2/max-sets-config/{pk}/ | wger/manager/api/views.py::MaxSetsConfigViewSet | wger/urls.py:119 | 'max-sets-config' |  |  |
| wger | PATCH | /api/v2/max-sets-config/{pk}/ | wger/manager/api/views.py::MaxSetsConfigViewSet | wger/urls.py:119 | 'max-sets-config' |  |  |
| wger | DELETE | /api/v2/max-sets-config/{pk}/ | wger/manager/api/views.py::MaxSetsConfigViewSet | wger/urls.py:119 | 'max-sets-config' |  |  |
| wger | GET | /api/v2/rest-config/ | wger/manager/api/views.py::RestConfigViewSet | wger/urls.py:124 | 'rest-config' |  |  |
| wger | POST | /api/v2/rest-config/ | wger/manager/api/views.py::RestConfigViewSet | wger/urls.py:124 | 'rest-config' |  |  |
| wger | GET | /api/v2/rest-config/{pk}/ | wger/manager/api/views.py::RestConfigViewSet | wger/urls.py:124 | 'rest-config' |  |  |
| wger | PUT | /api/v2/rest-config/{pk}/ | wger/manager/api/views.py::RestConfigViewSet | wger/urls.py:124 | 'rest-config' |  |  |
| wger | PATCH | /api/v2/rest-config/{pk}/ | wger/manager/api/views.py::RestConfigViewSet | wger/urls.py:124 | 'rest-config' |  |  |
| wger | DELETE | /api/v2/rest-config/{pk}/ | wger/manager/api/views.py::RestConfigViewSet | wger/urls.py:124 | 'rest-config' |  |  |
| wger | GET | /api/v2/max-rest-config/ | wger/manager/api/views.py::MaxRestConfigViewSet | wger/urls.py:129 | 'max-rest-config' |  |  |
| wger | POST | /api/v2/max-rest-config/ | wger/manager/api/views.py::MaxRestConfigViewSet | wger/urls.py:129 | 'max-rest-config' |  |  |
| wger | GET | /api/v2/max-rest-config/{pk}/ | wger/manager/api/views.py::MaxRestConfigViewSet | wger/urls.py:129 | 'max-rest-config' |  |  |
| wger | PUT | /api/v2/max-rest-config/{pk}/ | wger/manager/api/views.py::MaxRestConfigViewSet | wger/urls.py:129 | 'max-rest-config' |  |  |
| wger | PATCH | /api/v2/max-rest-config/{pk}/ | wger/manager/api/views.py::MaxRestConfigViewSet | wger/urls.py:129 | 'max-rest-config' |  |  |
| wger | DELETE | /api/v2/max-rest-config/{pk}/ | wger/manager/api/views.py::MaxRestConfigViewSet | wger/urls.py:129 | 'max-rest-config' |  |  |
| wger | GET | /api/v2/rir-config/ | wger/manager/api/views.py::RiRConfigViewSet | wger/urls.py:133 | 'rir-config' |  |  |
| wger | POST | /api/v2/rir-config/ | wger/manager/api/views.py::RiRConfigViewSet | wger/urls.py:133 | 'rir-config' |  |  |
| wger | GET | /api/v2/rir-config/{pk}/ | wger/manager/api/views.py::RiRConfigViewSet | wger/urls.py:133 | 'rir-config' |  |  |
| wger | PUT | /api/v2/rir-config/{pk}/ | wger/manager/api/views.py::RiRConfigViewSet | wger/urls.py:133 | 'rir-config' |  |  |
| wger | PATCH | /api/v2/rir-config/{pk}/ | wger/manager/api/views.py::RiRConfigViewSet | wger/urls.py:133 | 'rir-config' |  |  |
| wger | DELETE | /api/v2/rir-config/{pk}/ | wger/manager/api/views.py::RiRConfigViewSet | wger/urls.py:133 | 'rir-config' |  |  |
| wger | GET | /api/v2/max-rir-config/ | wger/manager/api/views.py::MaxRiRConfigViewSet | wger/urls.py:134 | 'max-rir-config' |  |  |
| wger | POST | /api/v2/max-rir-config/ | wger/manager/api/views.py::MaxRiRConfigViewSet | wger/urls.py:134 | 'max-rir-config' |  |  |
| wger | GET | /api/v2/max-rir-config/{pk}/ | wger/manager/api/views.py::MaxRiRConfigViewSet | wger/urls.py:134 | 'max-rir-config' |  |  |
| wger | PUT | /api/v2/max-rir-config/{pk}/ | wger/manager/api/views.py::MaxRiRConfigViewSet | wger/urls.py:134 | 'max-rir-config' |  |  |
| wger | PATCH | /api/v2/max-rir-config/{pk}/ | wger/manager/api/views.py::MaxRiRConfigViewSet | wger/urls.py:134 | 'max-rir-config' |  |  |
| wger | DELETE | /api/v2/max-rir-config/{pk}/ | wger/manager/api/views.py::MaxRiRConfigViewSet | wger/urls.py:134 | 'max-rir-config' |  |  |
| wger | GET | /api/v2/workoutlog/ | wger/manager/api/views.py::WorkoutLogViewSet | wger/urls.py:135 | 'workoutlog' |  |  |
| wger | POST | /api/v2/workoutlog/ | wger/manager/api/views.py::WorkoutLogViewSet | wger/urls.py:135 | 'workoutlog' |  |  |
| wger | GET | /api/v2/workoutlog/{pk}/ | wger/manager/api/views.py::WorkoutLogViewSet | wger/urls.py:135 | 'workoutlog' |  |  |
| wger | PUT | /api/v2/workoutlog/{pk}/ | wger/manager/api/views.py::WorkoutLogViewSet | wger/urls.py:135 | 'workoutlog' |  |  |
| wger | PATCH | /api/v2/workoutlog/{pk}/ | wger/manager/api/views.py::WorkoutLogViewSet | wger/urls.py:135 | 'workoutlog' |  |  |
| wger | DELETE | /api/v2/workoutlog/{pk}/ | wger/manager/api/views.py::WorkoutLogViewSet | wger/urls.py:135 | 'workoutlog' |  |  |
| wger | GET | /api/v2/language/ | wger/core/api/views.py::LanguageViewSet | wger/urls.py:138 | 'language' |  |  |
| wger | GET | /api/v2/language/{pk}/ | wger/core/api/views.py::LanguageViewSet | wger/urls.py:138 | 'language' |  |  |
| wger | GET | /api/v2/license/ | wger/core/api/views.py::LicenseViewSet | wger/urls.py:139 | 'license' |  |  |
| wger | GET | /api/v2/license/{pk}/ | wger/core/api/views.py::LicenseViewSet | wger/urls.py:139 | 'license' |  |  |
| wger | GET | /api/v2/setting-repetitionunit/ | wger/core/api/views.py::RepetitionUnitViewSet | wger/urls.py:143 | 'setting-repetitionunit' |  |  |
| wger | GET | /api/v2/setting-repetitionunit/{pk}/ | wger/core/api/views.py::RepetitionUnitViewSet | wger/urls.py:143 | 'setting-repetitionunit' |  |  |
| wger | GET | /api/v2/setting-weightunit/ | wger/core/api/views.py::RoutineWeightUnitViewSet | wger/urls.py:148 | 'setting-weightunit' |  |  |
| wger | GET | /api/v2/setting-weightunit/{pk}/ | wger/core/api/views.py::RoutineWeightUnitViewSet | wger/urls.py:148 | 'setting-weightunit' |  |  |
| wger | GET | /api/v2/exerciseinfo/ | wger/exercises/api/views.py::ExerciseInfoViewset.list | wger/urls.py:153 | 'exerciseinfo' |  |  |
| wger | GET | /api/v2/exerciseinfo/{pk}/ | wger/exercises/api/views.py::ExerciseInfoViewset | wger/urls.py:153 | 'exerciseinfo' |  |  |
| wger | GET | /api/v2/exercise-translation/ | wger/exercises/api/views.py::ExerciseTranslationViewSet | wger/urls.py:159 | 'exercise-translation' |  |  |
| wger | POST | /api/v2/exercise-translation/ | wger/exercises/api/views.py::ExerciseTranslationViewSet | wger/urls.py:159 | 'exercise-translation' |  |  |
| wger | GET | /api/v2/exercise-translation/{pk}/ | wger/exercises/api/views.py::ExerciseTranslationViewSet | wger/urls.py:159 | 'exercise-translation' |  |  |
| wger | PUT | /api/v2/exercise-translation/{pk}/ | wger/exercises/api/views.py::ExerciseTranslationViewSet | wger/urls.py:159 | 'exercise-translation' |  |  |
| wger | PATCH | /api/v2/exercise-translation/{pk}/ | wger/exercises/api/views.py::ExerciseTranslationViewSet | wger/urls.py:159 | 'exercise-translation' |  |  |
| wger | DELETE | /api/v2/exercise-translation/{pk}/ | wger/exercises/api/views.py::ExerciseTranslationViewSet | wger/urls.py:159 | 'exercise-translation' |  |  |
| wger | GET | /api/v2/exercise/ | wger/exercises/api/views.py::ExerciseViewSet | wger/urls.py:164 | 'exercise' |  |  |
| wger | POST | /api/v2/exercise/ | wger/exercises/api/views.py::ExerciseViewSet | wger/urls.py:164 | 'exercise' |  |  |
| wger | GET | /api/v2/exercise/{pk}/ | wger/exercises/api/views.py::ExerciseViewSet | wger/urls.py:164 | 'exercise' |  |  |
| wger | PUT | /api/v2/exercise/{pk}/ | wger/exercises/api/views.py::ExerciseViewSet | wger/urls.py:164 | 'exercise' |  |  |
| wger | PATCH | /api/v2/exercise/{pk}/ | wger/exercises/api/views.py::ExerciseViewSet | wger/urls.py:164 | 'exercise' |  |  |
| wger | DELETE | /api/v2/exercise/{pk}/ | wger/exercises/api/views.py::ExerciseViewSet | wger/urls.py:164 | 'exercise' |  |  |
| wger | GET | /api/v2/equipment/ | wger/exercises/api/views.py::EquipmentViewSet | wger/urls.py:169 | 'equipment' |  |  |
| wger | GET | /api/v2/equipment/{pk}/ | wger/exercises/api/views.py::EquipmentViewSet | wger/urls.py:169 | 'equipment' |  |  |
| wger | GET | /api/v2/deletion-log/ | wger/exercises/api/views.py::DeletionLogViewSet | wger/urls.py:174 | 'deletion-log' |  |  |
| wger | GET | /api/v2/deletion-log/{pk}/ | wger/exercises/api/views.py::DeletionLogViewSet | wger/urls.py:174 | 'deletion-log' |  |  |
| wger | GET | /api/v2/exercisecategory/ | wger/exercises/api/views.py::ExerciseCategoryViewSet | wger/urls.py:179 | 'exercisecategory' |  |  |
| wger | GET | /api/v2/exercisecategory/{pk}/ | wger/exercises/api/views.py::ExerciseCategoryViewSet | wger/urls.py:179 | 'exercisecategory' |  |  |
| wger | GET | /api/v2/video/ | wger/exercises/api/views.py::ExerciseVideoViewSet | wger/urls.py:184 | 'video' |  |  |
| wger | POST | /api/v2/video/ | wger/exercises/api/views.py::ExerciseVideoViewSet | wger/urls.py:184 | 'video' |  |  |
| wger | GET | /api/v2/video/{pk}/ | wger/exercises/api/views.py::ExerciseVideoViewSet | wger/urls.py:184 | 'video' |  |  |
| wger | PUT | /api/v2/video/{pk}/ | wger/exercises/api/views.py::ExerciseVideoViewSet | wger/urls.py:184 | 'video' |  |  |
| wger | PATCH | /api/v2/video/{pk}/ | wger/exercises/api/views.py::ExerciseVideoViewSet | wger/urls.py:184 | 'video' |  |  |
| wger | DELETE | /api/v2/video/{pk}/ | wger/exercises/api/views.py::ExerciseVideoViewSet | wger/urls.py:184 | 'video' |  |  |
| wger | GET | /api/v2/exerciseimage/ | wger/exercises/api/views.py::ExerciseImageViewSet | wger/urls.py:189 | 'exerciseimage' |  |  |
| wger | POST | /api/v2/exerciseimage/ | wger/exercises/api/views.py::ExerciseImageViewSet | wger/urls.py:189 | 'exerciseimage' |  |  |
| wger | GET | /api/v2/exerciseimage/{pk}/ | wger/exercises/api/views.py::ExerciseImageViewSet | wger/urls.py:189 | 'exerciseimage' |  |  |
| wger | PUT | /api/v2/exerciseimage/{pk}/ | wger/exercises/api/views.py::ExerciseImageViewSet | wger/urls.py:189 | 'exerciseimage' |  |  |
| wger | PATCH | /api/v2/exerciseimage/{pk}/ | wger/exercises/api/views.py::ExerciseImageViewSet | wger/urls.py:189 | 'exerciseimage' |  |  |
| wger | DELETE | /api/v2/exerciseimage/{pk}/ | wger/exercises/api/views.py::ExerciseImageViewSet | wger/urls.py:189 | 'exerciseimage' |  |  |
| wger | GET | /api/v2/exerciseimage/{pk}/thumbnails/ | wger/exercises/api/views.py::ExerciseImageViewSet.thumbnails | wger/exercises/api/views.py:373 | thumbnails |  |  |
| wger | GET | /api/v2/exercisecomment/ | wger/exercises/api/views.py::ExerciseCommentViewSet | wger/urls.py:194 | 'exercisecomment' |  |  |
| wger | POST | /api/v2/exercisecomment/ | wger/exercises/api/views.py::ExerciseCommentViewSet | wger/urls.py:194 | 'exercisecomment' |  |  |
| wger | GET | /api/v2/exercisecomment/{pk}/ | wger/exercises/api/views.py::ExerciseCommentViewSet | wger/urls.py:194 | 'exercisecomment' |  |  |
| wger | PUT | /api/v2/exercisecomment/{pk}/ | wger/exercises/api/views.py::ExerciseCommentViewSet | wger/urls.py:194 | 'exercisecomment' |  |  |
| wger | PATCH | /api/v2/exercisecomment/{pk}/ | wger/exercises/api/views.py::ExerciseCommentViewSet | wger/urls.py:194 | 'exercisecomment' |  |  |
| wger | DELETE | /api/v2/exercisecomment/{pk}/ | wger/exercises/api/views.py::ExerciseCommentViewSet | wger/urls.py:194 | 'exercisecomment' |  |  |
| wger | GET | /api/v2/exercisealias/ | wger/exercises/api/views.py::ExerciseAliasViewSet | wger/urls.py:199 | 'exercisealias' |  |  |
| wger | POST | /api/v2/exercisealias/ | wger/exercises/api/views.py::ExerciseAliasViewSet | wger/urls.py:199 | 'exercisealias' |  |  |
| wger | GET | /api/v2/exercisealias/{pk}/ | wger/exercises/api/views.py::ExerciseAliasViewSet | wger/urls.py:199 | 'exercisealias' |  |  |
| wger | PUT | /api/v2/exercisealias/{pk}/ | wger/exercises/api/views.py::ExerciseAliasViewSet | wger/urls.py:199 | 'exercisealias' |  |  |
| wger | PATCH | /api/v2/exercisealias/{pk}/ | wger/exercises/api/views.py::ExerciseAliasViewSet | wger/urls.py:199 | 'exercisealias' |  |  |
| wger | DELETE | /api/v2/exercisealias/{pk}/ | wger/exercises/api/views.py::ExerciseAliasViewSet | wger/urls.py:199 | 'exercisealias' |  |  |
| wger | GET | /api/v2/muscle/ | wger/exercises/api/views.py::MuscleViewSet | wger/urls.py:204 | 'muscle' |  |  |
| wger | GET | /api/v2/muscle/{pk}/ | wger/exercises/api/views.py::MuscleViewSet | wger/urls.py:204 | 'muscle' |  |  |
| wger | GET | /api/v2/ingredient/ | wger/nutrition/api/views.py::IngredientViewSet | wger/urls.py:210 | 'ingredient' |  |  |
| wger | GET | /api/v2/ingredient/{pk}/ | wger/nutrition/api/views.py::IngredientViewSet | wger/urls.py:210 | 'ingredient' |  |  |
| wger | GET | /api/v2/ingredient/{pk}/get_values/ | wger/nutrition/api/views.py::IngredientViewSet.get_values | wger/nutrition/api/views.py:131 | get_values |  |  |
| wger | GET | /api/v2/ingredientinfo/ | wger/nutrition/api/views.py::IngredientInfoViewSet | wger/urls.py:212 | 'ingredientinfo' |  |  |
| wger | GET | /api/v2/ingredientinfo/{pk}/ | wger/nutrition/api/views.py::IngredientInfoViewSet | wger/urls.py:212 | 'ingredientinfo' |  |  |
| wger | GET | /api/v2/ingredientinfo/{pk}/get_values/ | wger/nutrition/api/views.py::IngredientViewSet.get_values | wger/nutrition/api/views.py:131 | get_values |  | inherited |
| wger | GET | /api/v2/ingredient-sync/ | wger/nutrition/api/views.py::IngredientSyncViewSet | wger/urls.py:215 | 'ingredient-sync' |  |  |
| wger | GET | /api/v2/ingredient-sync/{pk}/ | wger/nutrition/api/views.py::IngredientSyncViewSet | wger/urls.py:215 | 'ingredient-sync' |  |  |
| wger | GET | /api/v2/ingredientweightunit/ | wger/nutrition/api/views.py::IngredientWeightUnitViewSet | wger/urls.py:220 | 'ingredientweightunit' |  |  |
| wger | GET | /api/v2/ingredientweightunit/{pk}/ | wger/nutrition/api/views.py::IngredientWeightUnitViewSet | wger/urls.py:220 | 'ingredientweightunit' |  |  |
| wger | GET | /api/v2/nutritionplan/ | wger/nutrition/api/views.py::NutritionPlanViewSet | wger/urls.py:225 | 'nutritionplan' |  |  |
| wger | POST | /api/v2/nutritionplan/ | wger/nutrition/api/views.py::NutritionPlanViewSet | wger/urls.py:225 | 'nutritionplan' |  |  |
| wger | GET | /api/v2/nutritionplan/{pk}/ | wger/nutrition/api/views.py::NutritionPlanViewSet | wger/urls.py:225 | 'nutritionplan' |  |  |
| wger | PUT | /api/v2/nutritionplan/{pk}/ | wger/nutrition/api/views.py::NutritionPlanViewSet | wger/urls.py:225 | 'nutritionplan' |  |  |
| wger | PATCH | /api/v2/nutritionplan/{pk}/ | wger/nutrition/api/views.py::NutritionPlanViewSet | wger/urls.py:225 | 'nutritionplan' |  |  |
| wger | DELETE | /api/v2/nutritionplan/{pk}/ | wger/nutrition/api/views.py::NutritionPlanViewSet | wger/urls.py:225 | 'nutritionplan' |  |  |
| wger | GET | /api/v2/nutritionplan/{pk}/nutritional_values/ | wger/nutrition/api/views.py::NutritionPlanViewSet.nutritional_values | wger/nutrition/api/views.py:302 | nutritional_values |  |  |
| wger | GET | /api/v2/nutritionplaninfo/ | wger/nutrition/api/views.py::NutritionPlanInfoViewSet | wger/urls.py:228 | 'nutritionplaninfo' |  |  |
| wger | GET | /api/v2/nutritionplaninfo/{pk}/ | wger/nutrition/api/views.py::NutritionPlanInfoViewSet | wger/urls.py:228 | 'nutritionplaninfo' |  |  |
| wger | GET | /api/v2/nutritionplaninfo/{pk}/nutritional_values/ | wger/nutrition/api/views.py::NutritionPlanViewSet.nutritional_values | wger/nutrition/api/views.py:302 | nutritional_values |  | inherited |
| wger | GET | /api/v2/nutritiondiary/ | wger/nutrition/api/views.py::LogItemViewSet | wger/urls.py:230 | 'nutritiondiary' |  |  |
| wger | POST | /api/v2/nutritiondiary/ | wger/nutrition/api/views.py::LogItemViewSet | wger/urls.py:230 | 'nutritiondiary' |  |  |
| wger | GET | /api/v2/nutritiondiary/{pk}/ | wger/nutrition/api/views.py::LogItemViewSet | wger/urls.py:230 | 'nutritiondiary' |  |  |
| wger | PUT | /api/v2/nutritiondiary/{pk}/ | wger/nutrition/api/views.py::LogItemViewSet | wger/urls.py:230 | 'nutritiondiary' |  |  |
| wger | PATCH | /api/v2/nutritiondiary/{pk}/ | wger/nutrition/api/views.py::LogItemViewSet | wger/urls.py:230 | 'nutritiondiary' |  |  |
| wger | DELETE | /api/v2/nutritiondiary/{pk}/ | wger/nutrition/api/views.py::LogItemViewSet | wger/urls.py:230 | 'nutritiondiary' |  |  |
| wger | GET | /api/v2/nutritiondiary/{pk}/nutritional_values/ | wger/nutrition/api/views.py::LogItemViewSet.nutritional_values | wger/nutrition/api/views.py:482 | nutritional_values |  |  |
| wger | GET | /api/v2/meal/ | wger/nutrition/api/views.py::MealViewSet | wger/urls.py:231 | 'meal' |  |  |
| wger | POST | /api/v2/meal/ | wger/nutrition/api/views.py::MealViewSet | wger/urls.py:231 | 'meal' |  |  |
| wger | GET | /api/v2/meal/{pk}/ | wger/nutrition/api/views.py::MealViewSet | wger/urls.py:231 | 'meal' |  |  |
| wger | PUT | /api/v2/meal/{pk}/ | wger/nutrition/api/views.py::MealViewSet | wger/urls.py:231 | 'meal' |  |  |
| wger | PATCH | /api/v2/meal/{pk}/ | wger/nutrition/api/views.py::MealViewSet | wger/urls.py:231 | 'meal' |  |  |
| wger | DELETE | /api/v2/meal/{pk}/ | wger/nutrition/api/views.py::MealViewSet | wger/urls.py:231 | 'meal' |  |  |
| wger | GET | /api/v2/meal/{pk}/nutritional_values/ | wger/nutrition/api/views.py::MealViewSet.nutritional_values | wger/nutrition/api/views.py:396 | nutritional_values |  |  |
| wger | GET | /api/v2/mealitem/ | wger/nutrition/api/views.py::MealItemViewSet | wger/urls.py:232 | 'mealitem' |  |  |
| wger | POST | /api/v2/mealitem/ | wger/nutrition/api/views.py::MealItemViewSet | wger/urls.py:232 | 'mealitem' |  |  |
| wger | GET | /api/v2/mealitem/{pk}/ | wger/nutrition/api/views.py::MealItemViewSet | wger/urls.py:232 | 'mealitem' |  |  |
| wger | PUT | /api/v2/mealitem/{pk}/ | wger/nutrition/api/views.py::MealItemViewSet | wger/urls.py:232 | 'mealitem' |  |  |
| wger | PATCH | /api/v2/mealitem/{pk}/ | wger/nutrition/api/views.py::MealItemViewSet | wger/urls.py:232 | 'mealitem' |  |  |
| wger | DELETE | /api/v2/mealitem/{pk}/ | wger/nutrition/api/views.py::MealItemViewSet | wger/urls.py:232 | 'mealitem' |  |  |
| wger | GET | /api/v2/mealitem/{pk}/nutritional_values/ | wger/nutrition/api/views.py::MealItemViewSet.nutritional_values | wger/nutrition/api/views.py:445 | nutritional_values |  |  |
| wger | GET | /api/v2/ingredient-image/ | wger/nutrition/api/views.py::ImageViewSet | wger/urls.py:233 | 'ingredient-image' |  |  |
| wger | GET | /api/v2/ingredient-image/{pk}/ | wger/nutrition/api/views.py::ImageViewSet | wger/urls.py:233 | 'ingredient-image' |  |  |
| wger | GET | /api/v2/weightentry/ | wger/weight/api/views.py::WeightEntryViewSet | wger/urls.py:236 | 'weightentry' |  |  |
| wger | POST | /api/v2/weightentry/ | wger/weight/api/views.py::WeightEntryViewSet | wger/urls.py:236 | 'weightentry' |  |  |
| wger | GET | /api/v2/weightentry/{pk}/ | wger/weight/api/views.py::WeightEntryViewSet | wger/urls.py:236 | 'weightentry' |  |  |
| wger | PUT | /api/v2/weightentry/{pk}/ | wger/weight/api/views.py::WeightEntryViewSet | wger/urls.py:236 | 'weightentry' |  |  |
| wger | PATCH | /api/v2/weightentry/{pk}/ | wger/weight/api/views.py::WeightEntryViewSet | wger/urls.py:236 | 'weightentry' |  |  |
| wger | DELETE | /api/v2/weightentry/{pk}/ | wger/weight/api/views.py::WeightEntryViewSet | wger/urls.py:236 | 'weightentry' |  |  |
| wger | GET | /api/v2/gallery/ | wger/gallery/api/views.py::GalleryImageViewSet | wger/urls.py:239 | 'gallery' |  |  |
| wger | POST | /api/v2/gallery/ | wger/gallery/api/views.py::GalleryImageViewSet | wger/urls.py:239 | 'gallery' |  |  |
| wger | GET | /api/v2/gallery/{pk}/ | wger/gallery/api/views.py::GalleryImageViewSet | wger/urls.py:239 | 'gallery' |  |  |
| wger | PUT | /api/v2/gallery/{pk}/ | wger/gallery/api/views.py::GalleryImageViewSet | wger/urls.py:239 | 'gallery' |  |  |
| wger | PATCH | /api/v2/gallery/{pk}/ | wger/gallery/api/views.py::GalleryImageViewSet | wger/urls.py:239 | 'gallery' |  |  |
| wger | DELETE | /api/v2/gallery/{pk}/ | wger/gallery/api/views.py::GalleryImageViewSet | wger/urls.py:239 | 'gallery' |  |  |
| wger | GET | /api/v2/measurement/ | wger/measurements/api/views.py::MeasurementViewSet | wger/urls.py:243 | 'measurement' |  |  |
| wger | POST | /api/v2/measurement/ | wger/measurements/api/views.py::MeasurementViewSet | wger/urls.py:243 | 'measurement' |  |  |
| wger | GET | /api/v2/measurement/{pk}/ | wger/measurements/api/views.py::MeasurementViewSet | wger/urls.py:243 | 'measurement' |  |  |
| wger | PUT | /api/v2/measurement/{pk}/ | wger/measurements/api/views.py::MeasurementViewSet | wger/urls.py:243 | 'measurement' |  |  |
| wger | PATCH | /api/v2/measurement/{pk}/ | wger/measurements/api/views.py::MeasurementViewSet | wger/urls.py:243 | 'measurement' |  |  |
| wger | DELETE | /api/v2/measurement/{pk}/ | wger/measurements/api/views.py::MeasurementViewSet | wger/urls.py:243 | 'measurement' |  |  |
| wger | GET | /api/v2/measurement/aggregate/ | wger/measurements/api/views.py::MeasurementViewSet.aggregate | wger/measurements/api/views.py:197 | aggregate |  |  |
| wger | GET | /api/v2/measurement/value-counts/ | wger/measurements/api/views.py::MeasurementViewSet.value_counts | wger/measurements/api/views.py:235 | 'value-counts' |  |  |
| wger | GET | /api/v2/measurement-category/ | wger/measurements/api/views.py::CategoryViewSet | wger/urls.py:248 | 'measurement-category' |  |  |
| wger | POST | /api/v2/measurement-category/ | wger/measurements/api/views.py::CategoryViewSet | wger/urls.py:248 | 'measurement-category' |  |  |
| wger | GET | /api/v2/measurement-category/{pk}/ | wger/measurements/api/views.py::CategoryViewSet | wger/urls.py:248 | 'measurement-category' |  |  |
| wger | PUT | /api/v2/measurement-category/{pk}/ | wger/measurements/api/views.py::CategoryViewSet | wger/urls.py:248 | 'measurement-category' |  |  |
| wger | PATCH | /api/v2/measurement-category/{pk}/ | wger/measurements/api/views.py::CategoryViewSet | wger/urls.py:248 | 'measurement-category' |  |  |
| wger | DELETE | /api/v2/measurement-category/{pk}/ | wger/measurements/api/views.py::CategoryViewSet | wger/urls.py:248 | 'measurement-category' |  |  |
| wger | GET | /api/v2/measurement-category/dynamic-types/ | wger/measurements/api/views.py::CategoryViewSet.dynamic_types | wger/measurements/api/views.py:112 | 'dynamic-types' |  |  |
| wger | GET | /api/v2/trophy/ | wger/trophies/api/views.py::TrophyViewSet | wger/urls.py:254 | 'trophy' |  |  |
| wger | GET | /api/v2/trophy/{pk}/ | wger/trophies/api/views.py::TrophyViewSet | wger/urls.py:254 | 'trophy' |  |  |
| wger | GET | /api/v2/trophy/progress/ | wger/trophies/api/views.py::TrophyViewSet.progress | wger/trophies/api/views.py:108 | progress |  |  |
| wger | GET | /api/v2/user-trophy/ | wger/trophies/api/views.py::UserTrophyViewSet | wger/urls.py:255 | 'user-trophy' |  |  |
| wger | GET | /api/v2/user-trophy/{pk}/ | wger/trophies/api/views.py::UserTrophyViewSet | wger/urls.py:255 | 'user-trophy' |  |  |
| wger | GET | /api/v2/user-statistics/ | wger/trophies/api/views.py::UserStatisticsViewSet | wger/urls.py:257 | 'user-statistics' |  |  |
| wger | GET | /api/v2/user-statistics/{pk}/ | wger/trophies/api/views.py::UserStatisticsViewSet | wger/urls.py:257 | 'user-statistics' |  |  |

### page

| module | template | rendered_by | at | route | title | note | includes | scripts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wger | wger/core/templates/react/react-page.html | wger/core/views/react.py::ReactView | wger/core/views/react.py:27 | 27 routes of core, manager, exercises, weight, nutrition, trophies and measurements |  | mounts the React bundle in the element react-page-no-shadow-dom |  |  |
| wger | wger/software/templates/features.html | wger/software/views.py::features | wger/software/views.py:82 | /software/features |  |  |  |  |
| wger | wger/software/templates/about_us.html | wger/software/urls.py | wger/software/urls.py:51 | /software/about-us | Support & Get Involved |  |  |  |
| wger | wger/software/templates/api.html | wger/software/urls.py | wger/software/urls.py:58 | /software/api | REST API |  |  |  |
| wger | wger/software/templates/tos.html | wger/software/urls.py | wger/software/urls.py:35 | /software/terms-of-service | Terms of service |  |  |  |
| wger | wger/core/templates/misc/about.html | wger/core/urls.py | wger/core/urls.py:184 | /imprint |  |  |  |  |
| wger | wger/core/templates/account/login.html | wger/core/views/user.py::WgerLoginView | wger/core/urls.py:70 | /user/login | Login |  | wger/core/templates/user/social_login.html |  |
| wger | wger/core/templates/account/signup.html | wger/core/views/user.py::WgerSignupView | wger/core/urls.py:75 | /user/registration | Register |  |  |  |
| wger | wger/core/templates/account/password_reset.html | wger/urls.py | wger/urls.py:305 | /account/password/reset/ of allauth | Password Reset |  |  |  |
| wger | wger/core/templates/account/password_reset_from_key.html | wger/urls.py | wger/urls.py:305 | /account/password/reset/key/ of allauth |  |  |  |  |
| wger | wger/core/templates/account/password_reset_from_key_done.html | wger/urls.py | wger/urls.py:305 | /account/password/reset/key/done/ of allauth | Password reset complete |  |  |  |
| wger | wger/core/templates/account/email_change.html | wger/urls.py | wger/urls.py:305 | /account/email/ of allauth | Email address |  |  |  |
| wger | wger/core/templates/idp/oidc/authorization_form.html | wger/utils/oidc_auth.py::authorization_view | wger/utils/oidc_auth.py:71 | /identity/o/authorize | Authorize |  |  |  |
| wger | wger/core/templates/user/preferences.html | wger/core/views/user.py::preferences | wger/core/views/user.py:330 | /user/preferences | Preferences |  |  |  |
| wger | wger/core/templates/user/delete_account.html | wger/core/views/user.py::delete | wger/core/views/user.py:193 | /user/delete |  |  |  |  |
| wger | wger/core/templates/user/api_key.html | wger/core/views/user.py::api_key | wger/core/views/user.py:562 | /user/api-key | API access |  |  |  |
| wger | wger/core/templates/user/connected_applications.html | wger/core/views/oidc.py::overview | wger/core/views/oidc.py:135 | /user/connected-applications | Connected applications |  |  |  |
| wger | wger/core/templates/user/app_auth_handoff.html | wger/core/views/user.py::app_auth_handoff | wger/core/views/user.py:601 | /user/app-auth/ | Return to app |  |  |  |
| wger | wger/core/templates/user/overview.html | wger/core/views/user.py::UserDetailView | wger/core/views/user.py:615 | /user/<int:pk>/overview |  |  |  |  |
| wger | wger/core/templates/user/list.html | wger/core/views/user.py::UserListView | wger/core/views/user.py:686 | /user/list | User list |  |  |  |
| wger | wger/core/templates/language/overview.html | wger/core/views/languages.py::LanguageListView | wger/core/views/languages.py:62 | /language/list | Languages |  |  |  |
| wger | wger/core/templates/language/view.html | wger/core/views/languages.py::LanguageDetailView | wger/core/views/languages.py:69 | /language/<int:pk>/view |  |  |  |  |
| wger | wger/core/templates/license/list.html | wger/core/views/license.py::LicenseListView | wger/core/views/license.py:55 | /license/license/list | License list |  |  |  |
| wger | wger/core/templates/repetition_unit/list.html | wger/core/views/repetition_units.py::UnitListView | wger/core/views/repetition_units.py:54 | /repetition-unit/list | Repetition units |  |  |  |
| wger | wger/core/templates/weight_unit/list.html | wger/core/views/weight_units.py::UnitListView | wger/core/views/weight_units.py:56 | /weight-unit/list | Weight units |  |  |  |
| wger | wger/exercises/templates/history/overview.html | wger/exercises/views/history.py::control | wger/exercises/views/history.py:282 | /exercise/history/admin-control | Exercise admin history |  |  |  |
| wger | wger/exercises/templates/muscles/admin-overview.html | wger/exercises/views/muscles.py::MuscleAdminListView | wger/exercises/views/muscles.py:57 | /exercise/muscle/admin-overview/ | Muscle overview |  |  |  |
| wger | wger/exercises/templates/equipment/admin-overview.html | wger/exercises/views/equipment.py::EquipmentListView | wger/exercises/views/equipment.py:62 | /exercise/equipment/list | Equipment list |  |  |  |
| wger | wger/exercises/templates/categories/admin-overview.html | wger/exercises/views/categories.py::ExerciseCategoryListView | wger/exercises/views/categories.py:56 | /exercise/category/list | Categories |  |  |  |
| wger | wger/gallery/templates/images/overview.html | wger/gallery/views/images.py::overview | wger/gallery/views/images.py:53 | /gallery/overview | Gallery |  |  |  |
| wger | wger/nutrition/templates/ingredient/overview.html | wger/nutrition/views/ingredient.py::IngredientListView | wger/nutrition/views/ingredient.py:79 | /nutrition/ingredient/overview/ | Ingredient overview |  |  |  |
| wger | wger/nutrition/templates/ingredient/view.html | wger/nutrition/views/ingredient.py::view | wger/nutrition/views/ingredient.py:196 | /nutrition/ingredient/<int:pk>/view/ |  |  |  | wger/nutrition/static/js/nutrition.js |
| wger | wger/nutrition/templates/rate/form.html | wger/nutrition/views/calculator.py::view | wger/nutrition/views/calculator.py:60 | /nutrition/calculator/calories/ | Daily calories calculator |  |  | wger/nutrition/static/js/nutrition.js |
| wger | wger/weight/templates/import_csv_form.html | wger/weight/views.py::WeightCsvImportFormPreview | wger/weight/views.py:68 | /weight/import-csv/ | Import weight logs |  |  |  |
| wger | wger/weight/templates/import_csv_preview.html | wger/weight/views.py::WeightCsvImportFormPreview | wger/weight/views.py:67 | /weight/import-csv/ | Preview imported CSV entries |  |  |  |
| wger | wger/trophies/templates/trophies/overview.html | wger/trophies/views.py::TrophiesOverview | wger/trophies/views.py:41 | /trophies/admin | Trophies |  |  |  |
| wger | wger/gym/templates/gym/list.html | wger/gym/views/gym.py::GymListView | wger/gym/views/gym.py:104 | /gym/list | Gym list |  |  |  |
| wger | wger/gym/templates/gym/member_list.html | wger/gym/views/gym.py::GymUserListView | wger/gym/views/gym.py:122 | /gym/<int:pk>/members |  |  | wger/gym/templates/gym/partial_user_list.html |  |
| wger | wger/gym/templates/gym/new_user.html | wger/gym/views/gym.py::gym_new_user_info | wger/gym/views/gym.py:203 | /gym/new-user-data/view |  |  |  |  |
| wger | wger/gym/templates/gym/reset_user_password.html | wger/gym/views/gym.py::reset_user_password | wger/gym/views/gym.py:299 | /gym/user/<int:user_pk>/reset-user-password |  |  |  |  |
| wger | wger/gym/templates/admin_notes/list.html | wger/gym/views/admin_notes.py::ListView | wger/gym/views/admin_notes.py:58 | /gym/notes/list/user/<int:user_pk> | User notes |  |  |  |
| wger | wger/gym/templates/document/list.html | wger/gym/views/document.py::ListView | wger/gym/views/document.py:58 | /gym/document/list/user/<int:user_pk> | Documents |  |  |  |
| wger | wger/gym/templates/contract/list.html | wger/gym/views/contract.py::ListView | wger/gym/views/contract.py:198 | /gym/contract/list/<int:user_pk> | Contracts |  |  |  |
| wger | wger/gym/templates/contract/view.html | wger/gym/views/contract.py::DetailView | wger/gym/views/contract.py:129 | /gym/contract/view/<int:pk> | Contract |  |  |  |
| wger | wger/gym/templates/contract_type/list.html | wger/gym/views/contract_type.py::ListView | wger/gym/views/contract_type.py:170 | /gym/contract-type/list/<int:gym_pk> | Contract types |  |  |  |
| wger | wger/gym/templates/contract_option/list.html | wger/gym/views/contract_option.py::ListView | wger/gym/views/contract_option.py:170 | /gym/contract-option/list/<int:gym_pk> | Contract options |  |  |  |
| wger | wger/mailer/templates/mailer/gym/overview.html | wger/mailer/views/gym.py::EmailLogListView | wger/mailer/views/gym.py:48 | /email/overview/gym/<int:gym_pk> | Email |  |  |  |
| wger | wger/mailer/templates/mailer/gym/form.html | wger/mailer/views/gym.py::EmailListFormPreview | wger/mailer/views/gym.py:82 | /email/add/gym/<int:gym_pk> |  |  |  |  |
| wger | wger/mailer/templates/mailer/gym/preview.html | wger/mailer/views/gym.py::EmailListFormPreview | wger/mailer/views/gym.py:81 | /email/add/gym/<int:gym_pk> |  |  |  |  |
| wger | wger/core/templates/form.html | wger/utils/generic_views.py::WgerFormMixin | wger/utils/generic_views.py:111 | the add and edit forms of the class views |  |  |  |  |
| wger | wger/core/templates/confirm.html | wger/core/views/user.py::UserActivationConfirmMixin.get | wger/core/views/user.py:356 | /user/<int:pk>/activate and /user/<int:pk>/deactivate |  |  |  |  |
| wger | wger/core/templates/delete.html | wger/utils/generic_views.py::WgerDeleteMixin | wger/utils/generic_views.py:242 | the delete confirmations of the class views |  |  |  |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Login | wger/core/templates/account/login.html | wger/core/templates/account/login.html:80 | POST /user/login |  |
| name of the social provider | wger/core/templates/user/social_login.html | wger/core/templates/user/social_login.html:7 | POST to the sign-in of the provider (allauth) |  |
| Register | wger/core/templates/account/signup.html | wger/core/templates/account/signup.html:12 | POST /user/registration |  |
| Sign Up Now For Free | wger/software/templates/features.html | wger/software/templates/features.html:352 | POST /user/registration |  |
| Try wger now | wger/software/templates/features.html | wger/software/templates/features.html:289 | GET /user/demo-entries for a visitor, when guests are allowed |  |
| Create some demo entries | wger/core/templates/template.html | wger/core/templates/template.html:108 | GET /user/demo-entries |  |
| Logout | wger/core/templates/navigation.html | wger/core/templates/navigation.html:327 | POST account_logout of allauth |  |
| language of the menu | wger/core/templates/template.html | wger/core/templates/template.html:188 | POST /i18n/setlang/ | wger/core/static/js/language.js::submitLanguageForm |
| new API key | wger/core/templates/user/api_key.html | wger/core/templates/user/api_key.html:150 | hx-post /user/api-key |  |
| delete the API key | wger/core/templates/user/api_key.html | wger/core/templates/user/api_key.html:169 | hx-post /user/api-key |  |
| new long-lived refresh token | wger/core/templates/user/api_key.html | wger/core/templates/user/api_key.html:29 | hx-post /user/api-key |  |
| revoke a refresh token | wger/core/templates/user/api_key.html | wger/core/templates/user/api_key.html:82 | hx-post /user/api-key |  |
| revoke all refresh tokens | wger/core/templates/user/api_key.html | wger/core/templates/user/api_key.html:100 | hx-post /user/api-key |  |
| revoke the API sessions | wger/core/templates/user/api_key.html | wger/core/templates/user/api_key.html:118 | hx-post /user/api-key |  |
| disconnect an application | wger/core/templates/user/connected_applications.html | wger/core/templates/user/connected_applications.html:43 | hx-post /user/connected-applications |  |
| Authorize | wger/core/templates/idp/oidc/authorization_form.html | wger/core/templates/idp/oidc/authorization_form.html:27 | POST /identity/o/authorize |  |
| log in as the member | wger/core/templates/user/overview.html | wger/core/templates/user/overview.html:491 | POST /user/<int:user_pk>/trainer-login |  |
| back to the trainer | wger/core/templates/base.html | wger/core/templates/base.html:14 | POST /user/<int:user_pk>/trainer-login |  |
| back to the trainer | wger/core/templates/base_wide.html | wger/core/templates/base_wide.html:11 | POST /user/<int:user_pk>/trainer-login |  |
| revert a change | wger/exercises/templates/history/overview.html | wger/exercises/templates/history/overview.html:215 | POST /exercise/history/admin-control/revert/<int:history_pk>/<int:content_type_id> |  |
| amount of the ingredient | wger/nutrition/templates/ingredient/view.html | wger/nutrition/templates/ingredient/view.html:9 | GET /api/v2/ingredient/{pk}/get_values/ | wger/nutrition/static/js/nutrition.js::updateIngredientValue |
| filter of the ingredients | wger/nutrition/templates/ingredient/overview.html | wger/nutrition/templates/ingredient/overview.html:94 | GET /nutrition/ingredient/overview/ |  |
| calculate the basal rate and activities | wger/nutrition/templates/rate/form.html | wger/nutrition/templates/rate/form.html:29 | POST /nutrition/calculator/calories/bmr, then POST /nutrition/calculator/calories/activities | wger/nutrition/static/js/nutrition.js::wgerInitCaloriesCalculator |
| save the daily calories | wger/nutrition/templates/rate/form.html | wger/nutrition/templates/rate/form.html:93 | POST /api/v2/userprofile/ | wger/nutrition/static/js/nutrition.js:101 |
| import weights | wger/weight/templates/import_csv_form.html | wger/weight/templates/import_csv_form.html:7 | POST /weight/import-csv/ |  |
| write to the members | wger/mailer/templates/mailer/gym/form.html | wger/mailer/templates/mailer/gym/form.html:19 | POST /email/add/gym/<int:gym_pk> |  |
| any link drawn by the modal_link tag | wger/core/templates/tags/modal_link.html | wger/core/templates/tags/modal_link.html:6 | hx-get of the form into the dialog of the page |  |

### main

| module | symbol | how |
| --- | --- | --- |
| wger | manage.py | python manage.py, settings.main unless DJANGO_SETTINGS_MODULE says otherwise |
| wger | wger/wsgi.py::application | WSGI application for gunicorn and Apache |
| wger | wger/__main__.py::main | console script wger (pyproject.toml), an invoke program |
| wger | wger/celery_configuration.py::app | Celery application of the worker, the scheduler and the monitor |
| wger | extras/docker/production/entrypoint.sh | start of the server image |
| wger | extras/docker/production/celery/start-worker | start of the worker |
| wger | extras/docker/production/celery/start-beat | start of the scheduler |
| wger | extras/docker/production/celery/start-flower | start of the monitor |
| wger | extras/authors/generate_authors_api.py | script with inline dependencies, run with uv run |
| wger | extras/scripts/filter-fixtures.py::main | script run by hand |

### command

| name | module | symbol | at |
| --- | --- | --- | --- |
| wger bootstrap | wger | wger/tasks.py::bootstrap | wger/tasks.py:80 |
| wger create-or-reset-admin | wger | wger/tasks.py::create_or_reset_admin | wger/tasks.py:100 |
| wger migrate-db | wger | wger/tasks.py::migrate_db | wger/tasks.py:120 |
| wger load-fixtures | wger | wger/tasks.py::load_fixtures | wger/tasks.py:130 |
| wger load-online-fixtures | wger | wger/tasks.py::load_online_fixtures | wger/tasks.py:166 |
| add-user-rest | wger | wger/core/management/commands/add-user-rest.py |  |
| clear-cache | wger | wger/core/management/commands/clear-cache.py |  |
| delete-temp-users | wger | wger/core/management/commands/delete-temp-users.py |  |
| dummy-generator | wger | wger/core/management/commands/dummy-generator.py |  |
| dummy-generator-users | wger | wger/core/management/commands/dummy-generator-users.py |  |
| extract-i18n | wger | wger/core/management/commands/extract-i18n.py |  |
| extract-i18n-flutter-exercises | wger | wger/core/management/commands/extract-i18n-flutter-exercises.py |  |
| generate-jwt-keys | wger | wger/core/management/commands/generate-jwt-keys.py |  |
| generate-oidc-key | wger | wger/core/management/commands/generate-oidc-key.py |  |
| list-users-api | wger | wger/core/management/commands/list-users-api.py |  |
| prune-thumbnails | wger | wger/core/management/commands/prune-thumbnails.py |  |
| set-site-url | wger | wger/core/management/commands/set-site-url.py |  |
| setup-powersync-storage | wger | wger/core/management/commands/setup-powersync-storage.py |  |
| update-user-cache | wger | wger/core/management/commands/update-user-cache.py |  |
| change-exercise-author | wger | wger/exercises/management/commands/change-exercise-author.py |  |
| download-exercise-images | wger | wger/exercises/management/commands/download-exercise-images.py |  |
| download-exercise-videos | wger | wger/exercises/management/commands/download-exercise-videos.py |  |
| exercises-health-check | wger | wger/exercises/management/commands/exercises-health-check.py |  |
| submitted-exercises | wger | wger/exercises/management/commands/submitted-exercises.py |  |
| sync-exercises | wger | wger/exercises/management/commands/sync-exercises.py |  |
| warmup-exercise-api-cache | wger | wger/exercises/management/commands/warmup-exercise-api-cache.py |  |
| check_gallery_images | wger | wger/gallery/management/commands/check_gallery_images.py |  |
| dummy-generator-gyms | wger | wger/gym/management/commands/dummy-generator-gyms.py |  |
| gym-user-config | wger | wger/gym/management/commands/gym-user-config.py |  |
| inactive-members | wger | wger/gym/management/commands/inactive-members.py |  |
| send-mass-emails | wger | wger/mailer/management/commands/send-mass-emails.py |  |
| dummy-generator-routines | wger | wger/manager/management/commands/dummy-generator-routines.py |  |
| dummy-generator-workout-diary | wger | wger/manager/management/commands/dummy-generator-workout-diary.py |  |
| email-reminders | wger | wger/manager/management/commands/email-reminders.py |  |
| reset-routine-cache | wger | wger/manager/management/commands/reset-routine-cache.py |  |
| dummy-generator-body-weight | wger | wger/measurements/management/commands/dummy-generator-body-weight.py |  |
| dummy-generator-health-measurements | wger | wger/measurements/management/commands/dummy-generator-health-measurements.py |  |
| dummy-generator-measurement-categories | wger | wger/measurements/management/commands/dummy-generator-measurement-categories.py |  |
| dummy-generator-measurements | wger | wger/measurements/management/commands/dummy-generator-measurements.py |  |
| download-ingredient-images | wger | wger/nutrition/management/commands/download-ingredient-images.py |  |
| dummy-generator-nutrition | wger | wger/nutrition/management/commands/dummy-generator-nutrition.py |  |
| export-ingredients | wger | wger/nutrition/management/commands/export-ingredients.py |  |
| find-deleted-off-products | wger | wger/nutrition/management/commands/find-deleted-off-products.py |  |
| import-off-products | wger | wger/nutrition/management/commands/import-off-products.py |  |
| import-usda-products | wger | wger/nutrition/management/commands/import-usda-products.py |  |
| migrate-ingredient-image-paths | wger | wger/nutrition/management/commands/migrate-ingredient-image-paths.py |  |
| sync-ingredients | wger | wger/nutrition/management/commands/sync-ingredients.py |  |
| sync-ingredients-async | wger | wger/nutrition/management/commands/sync-ingredients-async.py |  |
| sync-ingredients-bulk | wger | wger/nutrition/management/commands/sync-ingredients-bulk.py |  |
| evaluate_trophies | wger | wger/trophies/management/commands/evaluate_trophies.py |  |
| recalculate_statistics | wger | wger/trophies/management/commands/recalculate_statistics.py |  |
| email-weight-reminder | wger | wger/weight/management/commands/email-weight-reminder.py |  |

### scheduled

| module | what | symbol | at | every | runs_in |
| --- | --- | --- | --- | --- | --- |
| wger | flush the expired JWT tokens | wger/core/tasks.py::flush_expired_jwt_tokens_task | wger/core/tasks.py:98 | day, at a random time chosen at start |  |
| wger | flush the expired sessions | wger/core/tasks.py::flush_expired_long_lived_sessions_task | wger/core/tasks.py:106 | day, at a random time |  |
| wger | flush the expired OpenID Connect tokens | wger/core/tasks.py::flush_expired_oidc_tokens_task | wger/core/tasks.py:114 | day, at a random time |  |
| wger | sync the exercises | wger/exercises/tasks.py::sync_exercises_task | wger/exercises/tasks.py:86 | week, at a random time, with SYNC_EXERCISES_CELERY |  |
| wger | sync the exercise images | wger/exercises/tasks.py::sync_images_task | wger/exercises/tasks.py:97 | week, at a random time, with SYNC_EXERCISE_IMAGES_CELERY |  |
| wger | sync the exercise videos | wger/exercises/tasks.py::sync_videos_task | wger/exercises/tasks.py:108 | week, at a random time, with SYNC_EXERCISE_VIDEOS_CELERY |  |
| wger | warm up the exercise cache | wger/exercises/tasks.py::cache_api_exercises_task | wger/exercises/tasks.py:119 | week, at a random time, with CACHE_API_EXERCISES_CELERY |  |
| wger | sync the ingredients | wger/nutrition/tasks.py::sync_ingredients_bulk_or_api_task | wger/nutrition/tasks.py:216 | month, on a random day, with SYNC_INGREDIENTS_CELERY |  |
| wger | export the ingredient dump | wger/nutrition/tasks.py::export_ingredients_dump_task | wger/nutrition/tasks.py:228 | 1st and 15th of the month, with EXPORT_INGREDIENTS_BULK_CELERY |  |
| wger | import the Open Food Facts delta | wger/nutrition/tasks.py::sync_off_daily_delta | wger/nutrition/tasks.py:240 | day, with SYNC_OFF_DAILY_DELTA_CELERY |  |
| wger | reconcile the dynamic measurement categories | wger/measurements/tasks.py::reconcile_all_dynamic_categories_task | wger/measurements/tasks.py:70 | day, at a random time |  |
| wger | clearsessions of Django | extras/docker/demo/venvwrapper | extras/docker/demo/crontab:2 | @daily, demo image |  |
| wger | delete the guest accounts | wger/core/management/commands/delete-temp-users.py | extras/docker/demo/crontab:3 | @weekly, demo image |  |
| wger | routine reminders | wger/manager/management/commands/email-reminders.py | extras/docker/demo/crontab:4 | 0 5 * * *, demo image |  |
| wger | email-weight-reminders, a command that does not exist (the command is email-weight-reminder) | extras/docker/demo/venvwrapper | extras/docker/demo/crontab:5 | 15 5 * * *, demo image |  |
| wger | inactive members | wger/gym/management/commands/inactive-members.py | extras/docker/demo/crontab:6 | 30 5 * * *, demo image |  |
|  | CodeQL analysis |  | .github/workflows/codeql-analysis.yml:9 | 12 3 * * 1 | Github Actions |
|  | base image build |  | .github/workflows/docker-base.yml:14 | 0 5 1 * * | Github Actions |
|  | demo image build |  | .github/workflows/docker-demo.yml:15 | 0 6 1,15 * * | Github Actions |

### middleware

| module | what | symbol | at |
| --- | --- | --- | --- |
| wger | signs in the user named by a trusted proxy, on the login page only | wger/core/middleware.py::AuthProxyHeaderMiddleware | wger/core/middleware.py:43 |
| wger | answers forms sent by script with the path to go to | wger/utils/middleware.py::JavascriptAJAXRedirectionMiddleware | wger/utils/middleware.py:104 |
| wger | creates a guest account when the dashboard is opened without one | wger/utils/middleware.py::WgerAuthenticationMiddleware | wger/utils/middleware.py:76 |
| wger | activates the time zone of the user | wger/core/middleware.py::TimezoneMiddleware | wger/core/middleware.py:171 |
| wger | blocks the account pages while a trainer acts as a member | wger/core/middleware.py::TrainerLoginMiddleware | wger/core/middleware.py:197 |
| wger | keeps the guest pages out of search engines | wger/utils/middleware.py::RobotsExclusionMiddleware | wger/utils/middleware.py:91 |

### event

| module | what | handler | at | runs_in |
| --- | --- | --- | --- | --- |
| wger | a user is created: profile and body weight category | wger/core/signals.py::create_user_profile | wger/core/signals.py:71 |  |
| wger | a user is created: activity row | wger/core/signals.py::create_user_cache | wger/core/signals.py:72 |  |
| wger | a profile is about to be saved: age from the birth date | wger/core/signals.py::set_user_age | wger/core/signals.py:57 |  |
| wger | a user signs out: the guest account is deleted | wger/core/signals.py::delete_temporary_user_on_logout | wger/core/signals.py:75 |  |
| wger | an exercise image is deleted: its files | wger/exercises/signals.py::delete_exercise_image_on_delete | wger/exercises/signals.py:39 |  |
| wger | an exercise image changes: the old file | wger/exercises/signals.py::delete_exercise_image_on_update | wger/exercises/signals.py:49 |  |
| wger | a thumbnailed file is saved: its aliases | wger/exercises/signals.py::generate_aliases | wger/exercises/signals.py:73 |  |
| wger | an exercise video is deleted: its file | wger/exercises/signals.py::auto_delete_video_on_delete | wger/exercises/signals.py:76 |  |
| wger | an exercise video changes: the old file | wger/exercises/signals.py::delete_exercise_video_on_update | wger/exercises/signals.py:85 |  |
| wger | a translation is about to be deleted: deletion log | wger/exercises/signals.py::add_deletion_log_translation | wger/exercises/signals.py:104 |  |
| wger | an exercise image is about to be deleted: deletion log | wger/exercises/signals.py::add_deletion_log_image | wger/exercises/signals.py:115 |  |
| wger | an exercise video is about to be deleted: deletion log | wger/exercises/signals.py::add_deletion_log_video | wger/exercises/signals.py:123 |  |
| wger | a gym is saved: its settings | wger/gym/signals.py::gym_config | wger/gym/signals.py:32 |  |
| wger | a member document is deleted: its file | wger/gym/signals.py::delete_user_document_on_delete | wger/gym/signals.py:45 |  |
| wger | a workout session is saved or about to be deleted: activity and cached logs | wger/manager/signals.py::handle_workout_session_change | wger/manager/signals.py:142 |  |
| wger | a workout log is saved or about to be deleted: activity and cached logs | wger/manager/signals.py::handle_workout_log_change | wger/manager/signals.py:143 |  |
| wger | a profile is about to be saved: remembers its time zone | wger/manager/signals.py::remember_time_zone | wger/manager/signals.py:145 |  |
| wger | a profile is saved with another time zone: cached routines | wger/manager/signals.py::handle_time_zone_change | wger/manager/signals.py:146 |  |
| wger | a routine is saved or about to be deleted: cached routine | wger/manager/signals.py::update_cache_routine | wger/manager/signals.py:148 |  |
| wger | a day is saved or about to be deleted: cached routine | wger/manager/signals.py::update_cache_day | wger/manager/signals.py:149 |  |
| wger | a slot is saved or about to be deleted: cached routine | wger/manager/signals.py::update_cache_slot | wger/manager/signals.py:150 |  |
| wger | a slot entry is saved or about to be deleted: cached routine | wger/manager/signals.py::update_cache_slot_entry | wger/manager/signals.py:151 |  |
| wger | one of the ten progression settings is saved or about to be deleted: cached routine | wger/manager/signals.py::handle_config_change | wger/manager/signals.py:153 |  |
| wger | a source of a computed measurement is saved | wger/measurements/signals.py::_source_saved | wger/measurements/signals.py:99 |  |
| wger | a source of a computed measurement is deleted | wger/measurements/signals.py::_source_deleted | wger/measurements/signals.py:100 |  |
| wger | a measurement category is saved: computed rows | wger/measurements/signals.py::_category_saved | wger/measurements/signals.py:103 |  |
| wger | a plan, meal or meal item is saved or deleted: cached values | wger/nutrition/signals.py::reset_nutritional_values_canonical_form | wger/nutrition/signals.py:43 |  |
| wger | a meal item is saved: ingredient image | wger/nutrition/signals.py::fetch_ingredient_image | wger/nutrition/signals.py:61 |  |
| wger | a diary entry is saved: ingredient image | wger/nutrition/signals.py::fetch_ingredient_image | wger/nutrition/signals.py:62 |  |
| wger | an ingredient image is deleted: its files | wger/nutrition/signals.py::auto_delete_file_on_delete | wger/nutrition/signals.py:77 |  |
| wger | a workout log is saved: statistics and trophies | wger/trophies/signals.py::workout_log_saved | wger/trophies/signals.py:75 |  |
| wger | a workout log is deleted: statistics | wger/trophies/signals.py::workout_log_deleted | wger/trophies/signals.py:122 |  |
| wger | a workout session is saved: statistics and trophies | wger/trophies/signals.py::workout_session_saved | wger/trophies/signals.py:146 |  |
| wger | a workout session is deleted: statistics | wger/trophies/signals.py::workout_session_deleted | wger/trophies/signals.py:181 |  |
|  | Continuous Integration, on a push to master or a pull request that touches Python |  | .github/workflows/ci.yml:3 | Github Actions |
|  | CodeQL, on a push to master or a pull request |  | .github/workflows/codeql-analysis.yml:3 | Github Actions |
|  | base image, on a push that changes its Dockerfile or by hand |  | .github/workflows/docker-base.yml:5 | Github Actions |
|  | demo image, on a push that changes its Dockerfile or by hand |  | .github/workflows/docker-demo.yml:6 | Github Actions |
|  | server image, on a push to master or by hand |  | .github/workflows/docker.yml:4 | Github Actions |
|  | automatic formatting, on a push to master that touches Python |  | .github/workflows/formatter.yml:3 | Github Actions |
|  | Markdown lint, on a push or pull request that touches Markdown |  | .github/workflows/linter.yml:3 | Github Actions |
|  | Ruff, on a pull request that touches Python |  | .github/workflows/ruff.yml:3 | Github Actions |

### test

| module | at | runner |
| --- | --- | --- |
| wger | wger/config/tests/test_custom_header.py:26 | django test |
| wger | wger/config/tests/test_gym_config.py:32 | django test |
| wger | wger/core/tests/api/test_language_check.py:21 | django test |
| wger | wger/core/tests/api/test_permission_api.py:24 | django test |
| wger | wger/core/tests/api/test_schema.py:36 | django test |
| wger | wger/core/tests/test_account_email_links.py:28 | django test |
| wger | wger/core/tests/test_api_schema.py:24 | django test |
| wger | wger/core/tests/test_api_timezone.py:32 | django test |
| wger | wger/core/tests/test_apikey.py:55 | django test |
| wger | wger/core/tests/test_app_auth_handoff.py:27 | django test |
| wger | wger/core/tests/test_app_store_links.py:26 | django test |
| wger | wger/core/tests/test_auth_proxy_middleware.py:40 | django test |
| wger | wger/core/tests/test_auth_social.py:33 | django test |
| wger | wger/core/tests/test_axes.py:35 | django test |
| wger | wger/core/tests/test_captcha.py:49 | django test |
| wger | wger/core/tests/test_change_password.py:36 | django test |
| wger | wger/core/tests/test_check_min_server_version.py:34 | django test |
| wger | wger/core/tests/test_checks.py:27 | django test |
| wger | wger/core/tests/test_cli.py:40 | django test |
| wger | wger/core/tests/test_delete_user.py:38 | django test |
| wger | wger/core/tests/test_generator.py:23 | django test |
| wger | wger/core/tests/test_headless.py:40 | django test |
| wger | wger/core/tests/test_language.py:35 | django test |
| wger | wger/core/tests/test_license.py:28 | django test |
| wger | wger/core/tests/test_login_rate_limit.py:39 | django test |
| wger | wger/core/tests/test_mail.py:45 | django test |
| wger | wger/core/tests/test_oidc_provider.py:91 | django test |
| wger | wger/core/tests/test_password_reset.py:33 | django test |
| wger | wger/core/tests/test_plural_messages.py:15 | django test |
| wger | wger/core/tests/test_powersync.py:39 | django test |
| wger | wger/core/tests/test_preferences.py:35 | django test |
| wger | wger/core/tests/test_registration.py:38 | django test |
| wger | wger/core/tests/test_repetition_unit.py:28 | django test |
| wger | wger/core/tests/test_robots_txt.py:23 | django test |
| wger | wger/core/tests/test_sitemap.py:22 | django test |
| wger | wger/core/tests/test_temporary_users.py:48 | django test |
| wger | wger/core/tests/test_trainer_login_account.py:26 | django test |
| wger | wger/core/tests/test_user.py:41 | django test |
| wger | wger/core/tests/test_user_login.py:39 | django test |
| wger | wger/core/tests/test_user_profile_api.py:23 | django test |
| wger | wger/core/tests/test_verification.py:45 | django test |
| wger | wger/core/tests/test_version.py:34 | django test |
| wger | wger/core/tests/test_weight_unit.py:28 | django test |
| wger | wger/exercises/tests/api/test_create_throttle.py:38 | django test |
| wger | wger/exercises/tests/api/test_equipment_filter_api.py:13 | django test |
| wger | wger/exercises/tests/api/test_exercise_api_cache.py:33 | django test |
| wger | wger/exercises/tests/api/test_exercise_delete_api.py:32 | django test |
| wger | wger/exercises/tests/api/test_exercise_info_search_api.py:36 | django test |
| wger | wger/exercises/tests/api/test_exercise_submission_api.py:35 | django test |
| wger | wger/exercises/tests/api/test_search_api.py:29 | django test |
| wger | wger/exercises/tests/test_alias.py:21 | django test |
| wger | wger/exercises/tests/test_cache.py:23 | django test |
| wger | wger/exercises/tests/test_categories.py:27 | django test |
| wger | wger/exercises/tests/test_change_exercise_author.py:27 | django test |
| wger | wger/exercises/tests/test_deletion_log.py:37 | django test |
| wger | wger/exercises/tests/test_equipment.py:31 | django test |
| wger | wger/exercises/tests/test_exercise.py:36 | django test |
| wger | wger/exercises/tests/test_exercise_comments.py:25 | django test |
| wger | wger/exercises/tests/test_exercise_images.py:37 | django test |
| wger | wger/exercises/tests/test_exercise_model.py:26 | django test |
| wger | wger/exercises/tests/test_exercise_translation.py:38 | django test |
| wger | wger/exercises/tests/test_exercise_videos.py:41 | django test |
| wger | wger/exercises/tests/test_history.py:38 | django test |
| wger | wger/exercises/tests/test_management_commands.py:34 | django test |
| wger | wger/exercises/tests/test_muscles.py:27 | django test |
| wger | wger/exercises/tests/test_sync.py:70 | django test |
| wger | wger/exercises/tests/test_translation_model.py:20 | django test |
| wger | wger/gallery/tests/test_api.py:25 | django test |
| wger | wger/gallery/tests/test_gallery_image.py:33 | django test |
| wger | wger/gallery/tests/test_gallery_overview.py:23 | django test |
| wger | wger/gallery/tests/test_powersync.py:24 | django test |
| wger | wger/gym/tests/test_admin_config.py:27 | django test |
| wger | wger/gym/tests/test_admin_user_notes.py:29 | django test |
| wger | wger/gym/tests/test_config.py:27 | django test |
| wger | wger/gym/tests/test_contract_options.py:29 | django test |
| wger | wger/gym/tests/test_contract_types.py:29 | django test |
| wger | wger/gym/tests/test_contracts.py:27 | django test |
| wger | wger/gym/tests/test_export.py:29 | django test |
| wger | wger/gym/tests/test_generator.py:23 | django test |
| wger | wger/gym/tests/test_gym.py:32 | django test |
| wger | wger/gym/tests/test_inactive_members.py:23 | django test |
| wger | wger/gym/tests/test_routine.py:26 | django test |
| wger | wger/gym/tests/test_user.py:39 | django test |
| wger | wger/gym/tests/test_user_config.py:20 | django test |
| wger | wger/gym/tests/test_user_documents.py:29 | django test |
| wger | wger/gym/tests/test_user_last_activity.py:32 | django test |
| wger | wger/mailer/tests/test_gym_emails.py:30 | django test |
| wger | wger/mailer/tests/test_send_mass_emails.py:30 | django test |
| wger | wger/manager/tests/test_api_config_filter.py:27 | django test |
| wger | wger/manager/tests/test_api_ownership_checks.py:31 | django test |
| wger | wger/manager/tests/test_api_rir.py:25 | django test |
| wger | wger/manager/tests/test_change_config_model.py:27 | django test |
| wger | wger/manager/tests/test_copy_routine.py:34 | django test |
| wger | wger/manager/tests/test_dataclasses_helper.py:25 | django test |
| wger | wger/manager/tests/test_day.py:29 | django test |
| wger | wger/manager/tests/test_email_reminder.py:29 | django test |
| wger | wger/manager/tests/test_generator.py:26 | django test |
| wger | wger/manager/tests/test_history_retention.py:31 | django test |
| wger | wger/manager/tests/test_ical.py:25 | django test |
| wger | wger/manager/tests/test_log_model.py:34 | django test |
| wger | wger/manager/tests/test_log_session_api.py:41 | django test |
| wger | wger/manager/tests/test_migration_session_datetime.py:44 | django test |
| wger | wger/manager/tests/test_pdf.py:34 | django test |
| wger | wger/manager/tests/test_powersync.py:38 | django test |
| wger | wger/manager/tests/test_requirements_validator.py:27 | django test |
| wger | wger/manager/tests/test_routine.py:45 | django test |
| wger | wger/manager/tests/test_routine_cache.py:35 | django test |
| wger | wger/manager/tests/test_routine_endpoints.py:34 | django test |
| wger | wger/manager/tests/test_routine_statistics.py:30 | django test |
| wger | wger/manager/tests/test_set_config_data.py:29 | django test |
| wger | wger/manager/tests/test_signals.py:28 | django test |
| wger | wger/manager/tests/test_slot.py:25 | django test |
| wger | wger/manager/tests/test_slot_entry.py:46 | django test |
| wger | wger/manager/tests/test_templates.py:27 | django test |
| wger | wger/manager/tests/test_weight_log.py:31 | django test |
| wger | wger/manager/tests/test_workout_session.py:40 | django test |
| wger | wger/measurements/tests/test_aggregates.py:32 | django test |
| wger | wger/measurements/tests/test_categories.py:26 | django test |
| wger | wger/measurements/tests/test_dynamic.py:57 | django test |
| wger | wger/measurements/tests/test_generator.py:27 | django test |
| wger | wger/measurements/tests/test_measurement_source.py:47 | django test |
| wger | wger/measurements/tests/test_measurements.py:38 | django test |
| wger | wger/measurements/tests/test_migration_weight.py:42 | django test |
| wger | wger/measurements/tests/test_powersync.py:38 | django test |
| wger | wger/nutrition/tests/test_calories_calculator.py:31 | django test |
| wger | wger/nutrition/tests/test_copy_plan.py:23 | django test |
| wger | wger/nutrition/tests/test_dataclass.py:40 | django test |
| wger | wger/nutrition/tests/test_generator.py:23 | django test |
| wger | wger/nutrition/tests/test_helpers.py:26 | django test |
| wger | wger/nutrition/tests/test_import_products.py:54 | django test |
| wger | wger/nutrition/tests/test_ingredient.py:64 | django test |
| wger | wger/nutrition/tests/test_ingredient_overview.py:24 | django test |
| wger | wger/nutrition/tests/test_log_item_api.py:42 | django test |
| wger | wger/nutrition/tests/test_meal.py:29 | django test |
| wger | wger/nutrition/tests/test_meal_item.py:25 | django test |
| wger | wger/nutrition/tests/test_nutrition_plan_info_api.py:30 | django test |
| wger | wger/nutrition/tests/test_nutritional_cache.py:16 | django test |
| wger | wger/nutrition/tests/test_nutritional_calculations.py:34 | django test |
| wger | wger/nutrition/tests/test_nutritional_values.py:22 | django test |
| wger | wger/nutrition/tests/test_off.py:27 | django test |
| wger | wger/nutrition/tests/test_pdf.py:37 | django test |
| wger | wger/nutrition/tests/test_plan.py:35 | django test |
| wger | wger/nutrition/tests/test_powersync.py:44 | django test |
| wger | wger/nutrition/tests/test_search_api.py:36 | django test |
| wger | wger/nutrition/tests/test_sync.py:49 | django test |
| wger | wger/nutrition/tests/test_sync_bulk.py:120 | django test |
| wger | wger/nutrition/tests/test_tasks.py:65 | django test |
| wger | wger/nutrition/tests/test_usda.py:28 | django test |
| wger | wger/nutrition/tests/test_weight_unit_ingredient.py:30 | django test |
| wger | wger/software/tests/test_github_stats.py:38 | django test |
| wger | wger/trophies/tests/test_api.py:38 | django test |
| wger | wger/trophies/tests/test_checkers.py:48 | django test |
| wger | wger/trophies/tests/test_integration.py:43 | django test |
| wger | wger/trophies/tests/test_models.py:31 | django test |
| wger | wger/trophies/tests/test_overview.py:25 | django test |
| wger | wger/trophies/tests/test_services.py:39 | django test |
| wger | wger/trophies/tests/test_statistics_streaks.py:39 | django test |
| wger | wger/utils/tests/test_helpers.py:26 | django test |
| wger | wger/utils/tests/test_imagemixin.py:8 | django test |
| wger | wger/utils/tests/test_images.py:54 | django test |
| wger | wger/utils/tests/test_make_token.py:26 | django test |
| wger | wger/utils/tests/test_markdown.py:25 | django test |
| wger | wger/utils/tests/test_middleware.py:29 | django test |
| wger | wger/utils/tests/test_remove_language_code.py:22 | django test |
| wger | wger/utils/tests/test_requests.py:31 | django test |
| wger | wger/utils/tests/test_unit_conversion.py:24 | django test |
| wger | wger/utils/tests/test_url.py:31 | django test |
| wger | wger/utils/tests/test_username.py:26 | django test |
| wger | wger/utils/tests/test_uuid.py:26 | django test |
| wger | wger/weight/tests/test_csv_blank_lines.py:27 | django test |
| wger | wger/weight/tests/test_csv_export.py:28 | django test |
| wger | wger/weight/tests/test_csv_import.py:29 | django test |
| wger | wger/weight/tests/test_email_weight_reminder.py:32 | django test |
| wger | wger/weight/tests/test_entry.py:36 | django test |
| wger | wger/weight/tests/test_overview.py:28 | django test |

### job

| kind | module | symbol | at | queued_at |
| --- | --- | --- | --- | --- |
| task | wger | wger/core/tasks.py::send_email_task | wger/core/tasks.py:43 | wger/core/mail.py:62 |
| task | wger | wger/nutrition/tasks.py::fetch_ingredient_image_task | wger/nutrition/tasks.py:60 | wger/nutrition/models/ingredient.py:446 |
| task | wger | wger/nutrition/tasks.py::fetch_all_ingredient_images_task | wger/nutrition/tasks.py:69 |  |
| task | wger | wger/nutrition/tasks.py::sync_ingredient_id_range_task | wger/nutrition/tasks.py:78 | wger/nutrition/tasks.py:159 |
| task | wger | wger/nutrition/tasks.py::sync_all_ingredients_chunked_task | wger/nutrition/tasks.py:113 | wger/nutrition/tasks.py:192, wger/nutrition/management/commands/sync-ingredients-async.py:33 |
| task | wger | wger/measurements/tasks.py::reconcile_dynamic_category_task | wger/measurements/tasks.py:39 | wger/measurements/dynamic/engine.py:131 |
| task | wger | wger/trophies/tasks.py::evaluate_user_trophies_task | wger/trophies/tasks.py:44 | wger/trophies/signals.py:63 |
| task | wger | wger/trophies/tasks.py::evaluate_all_users_trophies_task | wger/trophies/tasks.py:65 |  |
| task | wger | wger/trophies/tasks.py::update_user_statistics_task | wger/trophies/tasks.py:96 |  |
| task | wger | wger/trophies/tasks.py::recalculate_all_statistics_task | wger/trophies/tasks.py:119 |  |

## 10. Routes and their callers

| module | method | path | caller | handler | via |
| --- | --- | --- | --- | --- | --- |
| wger | GET | /api/v2/ingredient/{pk}/get_values/ | wger/nutrition/static/js/nutrition.js:31 | wger/nutrition/api/views.py::IngredientViewSet.get_values | address from wger/nutrition/templates/ingredient/view.html:9 |
| wger | GET | /api/v2/ingredient/{pk}/get_values/ | wger/nutrition/templates/ingredient/view.html:64 | wger/nutrition/api/views.py::IngredientViewSet.get_values | form |
| wger | POST | /api/v2/userprofile/ | wger/nutrition/static/js/nutrition.js:101 | wger/core/api/views.py::UserProfileView.post | fetch with form data |
| wger | POST | /nutrition/calculator/calories/bmr | wger/nutrition/static/js/nutrition.js:117 | wger/nutrition/views/calculator.py::calculate_bmr | action of the form at wger/nutrition/templates/rate/form.html:29 |
| wger | POST | /nutrition/calculator/calories/activities | wger/nutrition/static/js/nutrition.js:128 | wger/nutrition/views/calculator.py::calculate_activities | action of the form at wger/nutrition/templates/rate/form.html:51 |
| wger | POST | /user/login | wger/core/templates/account/login.html:31 | wger/core/views/user.py::WgerLoginView | form |
| wger | POST | /user/registration | wger/core/templates/account/signup.html:12 | wger/core/views/user.py::WgerSignupView | form |
| wger | POST | /user/registration | wger/software/templates/features.html:353 | wger/core/views/user.py::WgerSignupView | form |
| wger | POST | /account/* | wger/core/templates/account/password_reset.html:12 |  | form to account_reset_password |
| wger | POST | /account/* | wger/core/templates/account/password_reset_from_key.html:14 |  | form |
| wger | POST | /account/* | wger/core/templates/account/email_change.html:34 |  | form to account_email |
| wger | POST | /account/* | wger/core/templates/account/email_change.html:50 |  | form to account_email |
| wger | POST | /account/* | wger/core/templates/navigation.html:295 |  | form to account_logout |
| wger | POST | /account/* | wger/core/templates/navigation.html:325 |  | form to account_logout |
| wger | POST | /identity/o/authorize | wger/core/templates/idp/oidc/authorization_form.html:27 | wger/utils/oidc_auth.py::authorization_view | form |
| wger | POST | /i18n/* | wger/core/templates/template.html:188 |  | form to set_language |
| wger | POST | /i18n/* | wger/software/templates/features.html:601 |  | form to set_language |
| wger | GET | /language/browser_language/ | wger/core/templates/template.html:182 | wger/core/views/languages.py::use_browser_language | link |
| wger | GET | /language/browser_language/ | wger/software/templates/features.html:596 | wger/core/views/languages.py::use_browser_language | link |
| wger | POST | /user/api-key | wger/core/templates/user/api_key.html:29 | wger/core/views/user.py::api_key | hx-post |
| wger | POST | /user/api-key | wger/core/templates/user/api_key.html:82 | wger/core/views/user.py::api_key | hx-post |
| wger | POST | /user/api-key | wger/core/templates/user/api_key.html:100 | wger/core/views/user.py::api_key | hx-post |
| wger | POST | /user/api-key | wger/core/templates/user/api_key.html:118 | wger/core/views/user.py::api_key | hx-post |
| wger | POST | /user/api-key | wger/core/templates/user/api_key.html:150 | wger/core/views/user.py::api_key | hx-post |
| wger | POST | /user/api-key | wger/core/templates/user/api_key.html:169 | wger/core/views/user.py::api_key | hx-post |
| wger | POST | /user/connected-applications | wger/core/templates/user/connected_applications.html:43 | wger/core/views/oidc.py::overview | hx-post |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/base.html:14 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/base_wide.html:11 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/user/overview.html:26 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/user/overview.html:49 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/user/overview.html:76 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/user/overview.html:124 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/user/overview.html:160 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/user/overview.html:185 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /user/<int:user_pk>/trainer-login | wger/core/templates/user/overview.html:491 | wger/core/views/user.py::trainer_login | form |
| wger | POST | /exercise/history/admin-control/revert/<int:history_pk>/<int:content_type_id> | wger/exercises/templates/history/overview.html:216 | wger/exercises/views/history.py::history_revert | form |
| wger | GET | /exercise/history/admin-control | wger/exercises/templates/history/overview.html:41 | wger/exercises/views/history.py::control | form |
| wger | GET | /nutrition/ingredient/overview/ | wger/nutrition/templates/ingredient/overview.html:94 | wger/nutrition/views/ingredient.py::IngredientListView | form |
| wger | POST | /email/add/gym/<int:gym_pk> | wger/mailer/templates/mailer/gym/form.html:19 | wger/mailer/views/gym.py::EmailListFormPreview | form |
| wger | POST | /email/add/gym/<int:gym_pk> | wger/mailer/templates/mailer/gym/preview.html:23 | wger/mailer/views/gym.py::EmailListFormPreview | form |
| wger | POST | /email/add/gym/<int:gym_pk> | wger/mailer/templates/mailer/gym/preview.html:52 | wger/mailer/views/gym.py::EmailListFormPreview | form |
| wger | POST | /weight/import-csv/ | wger/weight/templates/import_csv_form.html:7 | wger/weight/views.py::WeightCsvImportFormPreview | form |
| wger | POST | /weight/import-csv/ | wger/weight/templates/import_csv_preview.html:64 | wger/weight/views.py::WeightCsvImportFormPreview | form |
| wger | POST | /weight/import-csv/ | wger/weight/templates/import_csv_preview.html:79 | wger/weight/views.py::WeightCsvImportFormPreview | form |
| wger | GET | /gallery/<int:pk>/delete | wger/gallery/templates/images/overview.html:37 | wger/gallery/views/images.py::ImageDeleteView | hx-get |
| wger | GET | /gallery/<int:pk>/edit | wger/gallery/templates/images/overview.html:45 | wger/gallery/views/images.py::ImageUpdateView | link |
| wger | GET | /gallery/add | wger/gallery/templates/images/overview.html:68 | wger/gallery/views/images.py::ImageAddView | link |
| wger | GET | /gym/user/<int:user_pk>/permission-edit | wger/gym/templates/gym/member_list.html:64 | wger/gym/views/gym.py::gym_permissions_user_edit | hx-get |
| wger | GET | /gym/<int:pk>/edit | wger/gym/templates/gym/member_list.html:96 | wger/gym/views/gym.py::GymUpdateView | modal_link |
| wger | GET | /gym/export/users/<int:gym_pk> | wger/gym/templates/gym/member_list.html:98 | wger/gym/views/export.py::users | link |
| wger | GET | /gym/config/<int:pk>/edit | wger/gym/templates/gym/member_list.html:154 | wger/gym/views/config.py::GymConfigUpdateView | modal_link |
| wger | GET | /gym/admin-config/<int:pk>/edit | wger/gym/templates/gym/member_list.html:192 | wger/gym/views/admin_config.py::ConfigUpdateView | modal_link |
| wger | GET | /gym/contract-type/list/<int:gym_pk> | wger/gym/templates/gym/member_list.html:226 | wger/gym/views/contract_type.py::ListView | link |
| wger | GET | /gym/contract-type/add/<int:gym_pk> | wger/gym/templates/gym/member_list.html:230 | wger/gym/views/contract_type.py::AddView | modal_link |
| wger | GET | /gym/contract-option/list/<int:gym_pk> | wger/gym/templates/gym/member_list.html:262 | wger/gym/views/contract_option.py::ListView | link |
| wger | GET | /gym/contract-option/add/<int:gym_pk> | wger/gym/templates/gym/member_list.html:266 | wger/gym/views/contract_option.py::AddView | modal_link |
| wger | GET | /email/overview/gym/<int:gym_pk> | wger/gym/templates/gym/member_list.html:302 | wger/mailer/views/gym.py::EmailLogListView | link |
| wger | GET | /email/add/gym/<int:gym_pk> | wger/gym/templates/gym/member_list.html:303 | wger/mailer/views/gym.py::EmailListFormPreview | link |
| wger | GET | /gym/<int:gym_pk>/add-member | wger/gym/templates/gym/member_list.html:338 | wger/gym/views/gym.py::GymAddUserView | modal_link |
| wger | GET | /user/<int:pk>/overview | wger/gym/templates/gym/partial_user_list.html:41 | wger/core/views/user.py::UserDetailView | link |
| wger | GET | /gym/new-user-data/export | wger/gym/templates/gym/new_user.html:56 | wger/gym/views/gym.py::gym_new_user_info_export | link |
| wger | GET | /gym/<int:pk>/edit | wger/gym/templates/gym/list.html:21 | wger/gym/views/gym.py::GymUpdateView | modal_link |
| wger | GET | /gym/<int:pk>/delete | wger/gym/templates/gym/list.html:25 | wger/gym/views/gym.py::GymDeleteView | modal_link |
| wger | GET | /gym/<int:pk>/members | wger/gym/templates/gym/list.html:28 | wger/gym/views/gym.py::GymUserListView | link |
| wger | GET | /config/gym-config/edit | wger/gym/templates/gym/list.html:49 | wger/config/views/gym_config.py::GymConfigUpdateView | modal_link |
| wger | GET | /gym/add | wger/gym/templates/gym/list.html:70 | wger/gym/views/gym.py::GymAddView | modal_link |
| wger | GET | /gym/notes/<int:pk>/edit | wger/gym/templates/admin_notes/list.html:33 | wger/gym/views/admin_notes.py::UpdateView | modal_link |
| wger | GET | /gym/notes/<int:pk>/delete | wger/gym/templates/admin_notes/list.html:39 | wger/gym/views/admin_notes.py::DeleteView | modal_link |
| wger | GET | /gym/notes/add/user/<int:user_pk> | wger/gym/templates/admin_notes/list.html:66 | wger/gym/views/admin_notes.py::AddView | modal_link |
| wger | GET | /gym/contract/edit/<int:pk> | wger/gym/templates/contract/list.html:32 | wger/gym/views/contract.py::UpdateView | modal_link |
| wger | GET | /gym/contract/view/<int:pk> | wger/gym/templates/contract/list.html:36 | wger/gym/views/contract.py::DetailView | modal_link |
| wger | GET | /gym/contract/add/<int:user_pk> | wger/gym/templates/contract/list.html:71 | wger/gym/views/contract.py::AddView | modal_link |
| wger | GET | /gym/contract/edit/<int:pk> | wger/gym/templates/contract/view.html:108 | wger/gym/views/contract.py::UpdateView | modal_link |
| wger | GET | /gym/contract-option/edit/<int:pk> | wger/gym/templates/contract_option/list.html:31 | wger/gym/views/contract_option.py::UpdateView | modal_link |
| wger | GET | /gym/contract-option/delete/<int:pk> | wger/gym/templates/contract_option/list.html:37 | wger/gym/views/contract_option.py::DeleteView | modal_link |
| wger | GET | /gym/contract-option/add/<int:gym_pk> | wger/gym/templates/contract_option/list.html:67 | wger/gym/views/contract_option.py::AddView | modal_link |
| wger | GET | /gym/contract-type/edit/<int:pk> | wger/gym/templates/contract_type/list.html:32 | wger/gym/views/contract_type.py::UpdateView | modal_link |
| wger | GET | /gym/contract-type/delete/<int:pk> | wger/gym/templates/contract_type/list.html:38 | wger/gym/views/contract_type.py::DeleteView | modal_link |
| wger | GET | /gym/contract-type/add/<int:gym_pk> | wger/gym/templates/contract_type/list.html:68 | wger/gym/views/contract_type.py::AddView | modal_link |
| wger | GET | /gym/document/<int:pk>/edit | wger/gym/templates/document/list.html:40 | wger/gym/views/document.py::UpdateView | modal_link |
| wger | GET | /gym/document/<int:pk>/delete | wger/gym/templates/document/list.html:48 | wger/gym/views/document.py::DeleteView | modal_link |
| wger | GET | /gym/document/add/user/<int:user_pk> | wger/gym/templates/document/list.html:80 | wger/gym/views/document.py::AddView | modal_link |
| wger | GET | /email/add/gym/<int:gym_pk> | wger/mailer/templates/mailer/gym/overview.html:42 | wger/mailer/views/gym.py::EmailListFormPreview | link |
| wger | GET | /user/<int:pk>/edit | wger/core/templates/user/overview.html:228 | wger/core/views/user.py::UserEditView | modal_link |
| wger | GET | /user/<int:pk>/deactivate | wger/core/templates/user/overview.html:234 | wger/core/views/user.py::UserDeactivateView | modal_link |
| wger | GET | /user/<int:pk>/activate | wger/core/templates/user/overview.html:238 | wger/core/views/user.py::UserActivateView | modal_link |
| wger | GET | /gym/user/<int:user_pk>/reset-user-password | wger/core/templates/user/overview.html:242 | wger/gym/views/gym.py::reset_user_password | modal_link |
| wger | GET | /gym/user/<int:user_pk>/permission-edit | wger/core/templates/user/overview.html:247 | wger/gym/views/gym.py::gym_permissions_user_edit | modal_link |
| wger | GET | /user/<int:user_pk>/delete | wger/core/templates/user/overview.html:253 | wger/core/views/user.py::delete | modal_link |
| wger | GET | /gym/contract/list/<int:user_pk> | wger/core/templates/user/overview.html:329 | wger/gym/views/contract.py::ListView | link |
| wger | GET | /gym/contract/add/<int:user_pk> | wger/core/templates/user/overview.html:330 | wger/gym/views/contract.py::AddView | link |
| wger | GET | /gym/notes/list/user/<int:user_pk> | wger/core/templates/user/overview.html:368 | wger/gym/views/admin_notes.py::ListView | link |
| wger | GET | /gym/notes/add/user/<int:user_pk> | wger/core/templates/user/overview.html:372 | wger/gym/views/admin_notes.py::AddView | modal_link |
| wger | GET | /gym/document/list/user/<int:user_pk> | wger/core/templates/user/overview.html:407 | wger/gym/views/document.py::ListView | link |
| wger | GET | /gym/document/add/user/<int:user_pk> | wger/core/templates/user/overview.html:408 | wger/gym/views/document.py::AddView | link |
| wger | GET | /gym/user-config/<int:pk>/edit | wger/core/templates/user/overview.html:455 | wger/gym/views/user_config.py::ConfigUpdateView | modal_link |
| wger | GET | /user/password/change | wger/core/templates/user/preferences.html:34 | wger/core/views/user.py::WgerPasswordChangeView | link |
| wger | GET | /user/api-key | wger/core/templates/user/preferences.html:64 | wger/core/views/user.py::api_key | link |
| wger | GET | /user/connected-applications | wger/core/templates/user/preferences.html:71 | wger/core/views/oidc.py::overview | link |
| wger | GET | /user/delete | wger/core/templates/user/preferences.html:93 | wger/core/views/user.py::delete | modal_link |
| wger | GET | /language/<int:pk>/view | wger/core/templates/language/overview.html:10 | wger/core/views/languages.py::LanguageDetailView | link |
| wger | GET | /language/add | wger/core/templates/language/overview.html:35 | wger/core/views/languages.py::LanguageCreateView | modal_link |
| wger | GET | /language/<int:pk>/edit | wger/core/templates/language/view.html:66 | wger/core/views/languages.py::LanguageEditView | modal_link |
| wger | GET | /language/<int:pk>/delete | wger/core/templates/language/view.html:72 | wger/core/views/languages.py::LanguageDeleteView | modal_link |
| wger | GET | /license/license/<int:pk>/edit | wger/core/templates/license/list.html:19 | wger/core/views/license.py::LicenseUpdateView | modal_link |
| wger | GET | /license/license/<int:pk>/delete | wger/core/templates/license/list.html:23 | wger/core/views/license.py::LicenseDeleteView | modal_link |
| wger | GET | /license/license/add | wger/core/templates/license/list.html:44 | wger/core/views/license.py::LicenseAddView | modal_link |
| wger | GET | /repetition-unit/<int:pk>/edit | wger/core/templates/repetition_unit/list.html:20 | wger/core/views/repetition_units.py::UnitUpdateView | modal_link |
| wger | GET | /repetition-unit/<int:pk>/delete | wger/core/templates/repetition_unit/list.html:24 | wger/core/views/repetition_units.py::UnitDeleteView | modal_link |
| wger | GET | /repetition-unit/add | wger/core/templates/repetition_unit/list.html:45 | wger/core/views/repetition_units.py::AddView | modal_link |
| wger | GET | /weight-unit/<int:pk>/edit | wger/core/templates/weight_unit/list.html:20 | wger/core/views/weight_units.py::UnitUpdateView | modal_link |
| wger | GET | /weight-unit/<int:pk>/delete | wger/core/templates/weight_unit/list.html:24 | wger/core/views/weight_units.py::UnitDeleteView | modal_link |
| wger | GET | /weight-unit/add | wger/core/templates/weight_unit/list.html:47 | wger/core/views/weight_units.py::UnitAddView | modal_link |
| wger | GET | /exercise/category/<int:pk>/edit/ | wger/exercises/templates/categories/admin-overview.html:19 | wger/exercises/views/categories.py::ExerciseCategoryUpdateView | modal_link |
| wger | GET | /exercise/category/<int:pk>/delete/ | wger/exercises/templates/categories/admin-overview.html:23 | wger/exercises/views/categories.py::ExerciseCategoryDeleteView | modal_link |
| wger | GET | /exercise/category/add/ | wger/exercises/templates/categories/admin-overview.html:41 | wger/exercises/views/categories.py::ExerciseCategoryAddView | modal_link |
| wger | GET | /exercise/equipment/<int:pk>/edit | wger/exercises/templates/equipment/admin-overview.html:19 | wger/exercises/views/equipment.py::EquipmentEditView | modal_link |
| wger | GET | /exercise/equipment/<int:pk>/delete | wger/exercises/templates/equipment/admin-overview.html:23 | wger/exercises/views/equipment.py::EquipmentDeleteView | modal_link |
| wger | GET | /exercise/equipment/add | wger/exercises/templates/equipment/admin-overview.html:40 | wger/exercises/views/equipment.py::EquipmentAddView | modal_link |
| wger | GET | /exercise/muscle/<int:pk>/edit/ | wger/exercises/templates/muscles/admin-overview.html:18 | wger/exercises/views/muscles.py::MuscleUpdateView | modal_link |
| wger | GET | /exercise/muscle/<int:pk>/delete/ | wger/exercises/templates/muscles/admin-overview.html:22 | wger/exercises/views/muscles.py::MuscleDeleteView | modal_link |
| wger | GET | /exercise/muscle/add/ | wger/exercises/templates/muscles/admin-overview.html:41 | wger/exercises/views/muscles.py::MuscleAddView | modal_link |
| wger | GET | /nutrition/ingredient/add/ | wger/nutrition/templates/ingredient/overview.html:134 | wger/nutrition/views/ingredient.py::IngredientCreateView | modal_link |
| wger | GET | /nutrition/ingredient/add/ | wger/nutrition/templates/ingredient/overview.html:42 | wger/nutrition/views/ingredient.py::IngredientCreateView | link |
| wger | GET | /nutrition/unit-to-ingredient/add/<int:ingredient_pk>/ | wger/nutrition/templates/ingredient/view.html:235 | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientCreateView | modal_link |
| wger | GET | /nutrition/unit-to-ingredient/<int:pk>/edit/ | wger/nutrition/templates/ingredient/view.html:256 | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientUpdateView | modal_link |
| wger | GET | /nutrition/unit-to-ingredient/<int:pk>/delete/ | wger/nutrition/templates/ingredient/view.html:260 | wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientDeleteView | modal_link |
| wger | GET | /nutrition/ingredient/<int:pk>/edit/ | wger/nutrition/templates/ingredient/view.html:299 | wger/nutrition/views/ingredient.py::IngredientEditView | modal_link |
| wger | GET | /nutrition/ingredient/<int:pk>/delete/ | wger/nutrition/templates/ingredient/view.html:305 | wger/nutrition/views/ingredient.py::IngredientDeleteView | modal_link |
| wger | GET | /api/v2/ | wger/software/templates/api.html:14 |  | link |
| wger | GET | /api/v2/schema/redoc | wger/software/templates/api.html:15 |  | link |
| wger | GET | /api/v2/schema/ui | wger/software/templates/api.html:16 |  | link |
| wger | GET | /api/v2/schema | wger/software/templates/api.html:17 | wger/utils/api_schema.py::CachedSchemaGenerator | link |
| wger | GET | /user/demo-entries | wger/software/templates/features.html:285 | wger/core/views/misc.py::demo_entries | link |
| wger | GET | /user/demo-entries | wger/core/templates/template.html:106 | wger/core/views/misc.py::demo_entries | link |
| wger | GET | /imprint | wger/core/templates/template.html:152 |  | link |
| wger | GET | /software/terms-of-service | wger/core/templates/template.html:157 |  | link |
| wger | GET | / | wger/core/templates/navigation.html:5 | wger/core/views/misc.py::index | link |
| wger | GET | /routine/overview | wger/core/templates/navigation.html:31 | wger/core/views/react.py::ReactView | link |
| wger | GET | /routine/calendar | wger/core/templates/navigation.html:42 | wger/core/views/react.py::ReactView | link |
| wger | GET | /measurement/ | wger/core/templates/navigation.html:49 | wger/core/views/react.py::ReactView | link |
| wger | GET | /gallery/overview | wger/core/templates/navigation.html:59 | wger/gallery/views/images.py::overview | link |
| wger | GET | /trophies/ | wger/core/templates/navigation.html:69 | wger/core/views/react.py::ReactView | link |
| wger | GET | /routine/templates/overview/private | wger/core/templates/navigation.html:82 | wger/core/views/react.py::ReactView | link |
| wger | GET | /routine/templates/overview/public | wger/core/templates/navigation.html:90 | wger/core/views/react.py::ReactView | link |
| wger | GET | /exercise/overview/ | wger/core/templates/navigation.html:102 | wger/core/views/react.py::ReactView | link |
| wger | GET | /exercise/history/admin-control | wger/core/templates/navigation.html:112 | wger/exercises/views/history.py::control | link |
| wger | GET | /exercise/equipment/list | wger/core/templates/navigation.html:118 | wger/exercises/views/equipment.py::EquipmentListView | link |
| wger | GET | /exercise/muscle/admin-overview/ | wger/core/templates/navigation.html:124 | wger/exercises/views/muscles.py::MuscleAdminListView | link |
| wger | GET | /exercise/category/list | wger/core/templates/navigation.html:130 | wger/exercises/views/categories.py::ExerciseCategoryListView | link |
| wger | GET | /nutrition/overview/ | wger/core/templates/navigation.html:149 | wger/core/views/react.py::ReactView | link |
| wger | GET | /nutrition/calculator/bmi/ | wger/core/templates/navigation.html:158 | wger/core/views/react.py::ReactView | link |
| wger | GET | /nutrition/calculator/calories/ | wger/core/templates/navigation.html:167 | wger/nutrition/views/calculator.py::view | link |
| wger | GET | /nutrition/ingredient/overview/ | wger/core/templates/navigation.html:177 | wger/nutrition/views/ingredient.py::IngredientListView | link |
| wger | GET | /weight/overview | wger/core/templates/navigation.html:198 | wger/core/views/react.py::ReactView | link |
| wger | GET | /software/about-us | wger/core/templates/navigation.html:219 |  | link |
| wger | GET | /software/api | wger/core/templates/navigation.html:226 |  | link |
| wger | GET | /user/login | wger/core/templates/navigation.html:274 | wger/core/views/user.py::WgerLoginView | link |
| wger | GET | /user/registration | wger/core/templates/navigation.html:281 | wger/core/views/user.py::WgerSignupView | link |
| wger | GET | /account/* | wger/core/templates/navigation.html:288 |  | link to account_reset_password |
| wger | GET | /user/preferences | wger/core/templates/navigation.html:318 | wger/core/views/user.py::preferences | link |
| wger | GET | /language/list | wger/core/templates/navigation.html:344 | wger/core/views/languages.py::LanguageListView | link |
| wger | GET | /license/license/list | wger/core/templates/navigation.html:352 | wger/core/views/license.py::LicenseListView | link |
| wger | GET | /repetition-unit/list | wger/core/templates/navigation.html:360 | wger/core/views/repetition_units.py::UnitListView | link |
| wger | GET | /weight-unit/list | wger/core/templates/navigation.html:368 | wger/core/views/weight_units.py::UnitListView | link |
| wger | GET | /user/list | wger/core/templates/navigation.html:376 | wger/core/views/user.py::UserListView | link |
| wger | GET | /gym/list | wger/core/templates/navigation.html:382 | wger/gym/views/gym.py::GymListView | link |
| wger | GET | /gym/<int:pk>/members | wger/core/templates/navigation.html:393 | wger/gym/views/gym.py::GymUserListView | link |
| wger | GET | /trophies/admin | wger/core/templates/navigation.html:403 | wger/trophies/views.py::TrophiesOverview | link |
| wger | GET | /routine/overview | wger/core/templates/navigation.html:25 | wger/core/views/react.py::ReactView | link |
| wger | GET | /nutrition/overview/ | wger/core/templates/navigation.html:143 | wger/core/views/react.py::ReactView | link |
| wger | GET | /weight/overview | wger/core/templates/navigation.html:190 | wger/core/views/react.py::ReactView | link |
| wger | GET | /account/* | wger/core/templates/account/login.html:75 |  | link to account_reset_password |
| wger | GET | /user/registration | wger/core/templates/account/login.html:91 | wger/core/views/user.py::WgerSignupView | link |
| wger | GET | /account/* | wger/core/templates/account/password_reset_from_key.html:9 |  | link to account_reset_password |
| wger | GET | /user/login | wger/core/templates/account/password_reset_from_key_done.html:10 | wger/core/views/user.py::WgerLoginView | link |
| wger | GET | /user/login | wger/core/templates/account/signup.html:28 | wger/core/views/user.py::WgerLoginView | link |
| wger | GET | /user/registration | wger/core/templates/template.html:113 | wger/core/views/user.py::WgerSignupView | link |
| wger | GET | /software/api | wger/core/templates/user/api_key.html:214 |  | link |
| wger | GET | /user/preferences | wger/core/templates/user/connected_applications.html:89 | wger/core/views/user.py::preferences | link |
| wger | GET | /account/* | wger/core/templates/user/preferences.html:23 |  | link to account_email |
| wger | GET | /account/* | wger/core/templates/user/preferences.html:40 |  | link to account_set_password |
| wger | GET | /account/* | wger/core/templates/user/preferences.html:46 |  | link to mfa_index |
| wger | GET | /account/* | wger/core/templates/user/preferences.html:58 |  | link to socialaccount_connections |
| wger | GET | /exercise/history/admin-control | wger/exercises/templates/history/overview.html:50 | wger/exercises/views/history.py::control | link |
| wger | GET | /exercise/history/admin-control | wger/exercises/templates/history/overview.html:237 | wger/exercises/views/history.py::control | link |
| wger | GET | /nutrition/ingredient/overview/ | wger/nutrition/templates/ingredient/overview.html:121 | wger/nutrition/views/ingredient.py::IngredientListView | link |
| wger | GET | /exercise/overview/ | wger/software/templates/about_us.html:81 | wger/core/views/react.py::ReactView | link |
| wger | GET | /user/api-key | wger/software/templates/api.html:36 | wger/core/views/user.py::api_key | link |
| wger | GET | / | wger/software/templates/features.html:29 | wger/core/views/misc.py::index | link |
| wger | GET | /software/about-us | wger/software/templates/features.html:45 |  | link |
| wger | GET | /exercise/overview/ | wger/software/templates/features.html:50 | wger/core/views/react.py::ReactView | link |
| wger | GET | /user/login | wger/software/templates/features.html:83 | wger/core/views/user.py::WgerLoginView | link |
| wger | GET | /user/registration | wger/software/templates/features.html:88 | wger/core/views/user.py::WgerSignupView | link |
| wger | GET | / | wger/software/templates/features.html:121 | wger/core/views/misc.py::index | link |
| wger | GET | /user/registration | wger/software/templates/features.html:123 | wger/core/views/user.py::WgerSignupView | link |
| wger | GET | / | wger/software/templates/features.html:287 | wger/core/views/misc.py::index | link |
| wger | GET | /user/registration | wger/software/templates/features.html:444 | wger/core/views/user.py::WgerSignupView | link |
| wger | GET | /user/login | wger/software/templates/features.html:450 | wger/core/views/user.py::WgerLoginView | link |
| wger | GET | / | wger/software/templates/features.html:455 | wger/core/views/misc.py::index | link |
| wger | GET | /routine/overview | wger/software/templates/features.html:460 | wger/core/views/react.py::ReactView | link |
| wger | GET | /weight/overview | wger/software/templates/features.html:465 | wger/core/views/react.py::ReactView | link |
| wger | GET | /nutrition/overview/ | wger/software/templates/features.html:470 | wger/core/views/react.py::ReactView | link |
| wger | GET | /exercise/overview/ | wger/software/templates/features.html:482 | wger/core/views/react.py::ReactView | link |
| wger | GET | /routine/templates/overview/public | wger/software/templates/features.html:487 | wger/core/views/react.py::ReactView | link |
| wger | GET | /software/api | wger/software/templates/features.html:531 |  | link |
| wger | GET | /software/terms-of-service | wger/software/templates/features.html:569 |  | link |
| wger | GET | /imprint | wger/software/templates/features.html:575 |  | link |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| wger.de | GET /api/v2/exerciseinfo/ of WGER_INSTANCE, page by page | wger/exercises/sync.py:80 |
| wger.de | GET /api/v2/language/ of WGER_INSTANCE | wger/exercises/sync.py:166 |
| wger.de | GET /api/v2/license/ of WGER_INSTANCE | wger/exercises/sync.py:191 |
| wger.de | GET /api/v2/exercisecategory/ of WGER_INSTANCE | wger/exercises/sync.py:217 |
| wger.de | GET /api/v2/muscle/ of WGER_INSTANCE | wger/exercises/sync.py:242 |
| wger.de | GET /api/v2/equipment/ of WGER_INSTANCE | wger/exercises/sync.py:277 |
| wger.de | GET /api/v2/deletion-log/ of WGER_INSTANCE | wger/exercises/sync.py:307 |
| wger.de | GET /api/v2/exerciseimage/ of WGER_INSTANCE | wger/exercises/sync.py:389 |
| wger.de | GET of the image file named by the answer | wger/exercises/sync.py:415 |
| wger.de | GET /api/v2/video/ of WGER_INSTANCE | wger/exercises/sync.py:437 |
| wger.de | GET of the video file named by the answer | wger/exercises/sync.py:468 |
| wger.de | GET /api/v2/ingredient-image/ of WGER_INSTANCE, for one ingredient | wger/nutrition/sync.py:186 |
| wger.de | GET of the image file named by the answer | wger/nutrition/sync.py:198 |
| wger.de | GET /api/v2/ingredient-image/ of WGER_INSTANCE, all pages | wger/nutrition/sync.py:302 |
| wger.de | GET of the image file named by the answer | wger/nutrition/sync.py:321 |
| wger.de | GET /api/v2/ingredient/ of WGER_INSTANCE, for the count | wger/nutrition/sync.py:388 |
| wger.de | GET /api/v2/ingredient-sync/ of WGER_INSTANCE, page by page | wger/nutrition/sync.py:413 |
| wger.de | GET of the ingredient dump at SYNC_INGREDIENTS_DUMP_URL | wger/nutrition/sync.py:651 |
| wger.de | GET /api/v2/ingredient/ of WGER_INSTANCE, for the highest id | wger/nutrition/tasks.py:142 |
| wger.de | GET /api/v2/min-server-version/ of WGER_INSTANCE | wger/core/api/min_server_version.py:31 |
| wger.de | GET of the initial ingredient fixture | wger/tasks.py:173 |
| open-food-facts | product API, images of one product | wger/nutrition/sync.py:232 |
| open-food-facts | download of a product image | wger/nutrition/sync.py:261 |
| open-food-facts | product API, one product by barcode | wger/nutrition/models/ingredient.py:544 |
| open-food-facts | GET of the index of the delta files | wger/nutrition/management/commands/import-off-products.py:104 |
| open-food-facts | download of the latest delta file | wger/nutrition/management/commands/import-off-products.py:113 |
| open-food-facts | download of the complete dump | wger/nutrition/management/commands/import-off-products.py:133 |
| open-food-facts | download of the complete dump | wger/nutrition/management/commands/find-deleted-off-products.py:113 |
| mongodb | find in the products collection of the admin database on 127.0.0.1:27017 | wger/nutrition/management/commands/import-off-products.py:90 |
| USDA FoodData Central | download of a data set | wger/nutrition/management/commands/import-usda-products.py:69 |
| github | GET of the repository, for the stars | wger/software/views.py:55 |
| github | GET of the commits of five repositories | extras/authors/generate_authors_api.py:107 |
| cloudflare.turnstile | POST siteverify | wger/core/captcha.py:95 |
| google.recaptcha | verification by django-recaptcha, score v3 | wger/core/captcha.py:131 |
| Social login provider | start of the sign-in, by allauth | wger/core/templates/user/social_login.html:5 |
| SMTP server | delivery of a queued message | wger/core/tasks.py:54 |
| SMTP server | direct delivery, for attachments or without a broker | wger/core/mail.py:72 |
| redis | queues send_email_task | wger/core/mail.py:62 |
| redis | queues fetch_ingredient_image_task | wger/nutrition/models/ingredient.py:446 |
| redis | queues the group of range tasks | wger/nutrition/tasks.py:159 |
| redis | queues sync_all_ingredients_chunked_task | wger/nutrition/tasks.py:192 |
| redis | queues sync_all_ingredients_chunked_task | wger/nutrition/management/commands/sync-ingredients-async.py:33 |
| redis | queues reconcile_dynamic_category_task | wger/measurements/dynamic/engine.py:131 |
| redis | queues evaluate_user_trophies_task | wger/trophies/signals.py:63 |
| postgresql | creates the role and the schema of the sync storage | wger/core/management/commands/setup-powersync-storage.py:106 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/auth_user | table of Django | settings/settings_global.py:63 | entità | wger/core/demo.py::create_temporary_user, wger/core/account_adapter.py::WgerAccountAdapter.save_user, wger/core/backends.py::AuthProxyUserBackend.authenticate, wger/gym/views/gym.py::GymAddUserView.form_valid, wger/gym/views/gym.py::reset_user_password, wger/core/views/user.py::delete, wger/core/management/commands/delete-temp-users.py, wger/tasks.py::load_admin_fixture | wger/core/views/user.py::UserListView, wger/software/views.py::fetch_github_stats, wger/core/backends.py::AuthProxyUserBackend.authenticate |
| database/core_userprofile | table | wger/core/models/profile.py:92 | entità | wger/core/signals.py::create_user_profile, wger/core/views/user.py::preferences, wger/core/api/views.py::UserProfileView, wger/core/powersync.py::UserProfileHandler, wger/core/account_adapter.py::WgerAccountAdapter.save_user, wger/nutrition/views/calculator.py::calculate_bmr, wger/nutrition/views/calculator.py::calculate_activities, wger/manager/management/commands/email-reminders.py | wger/manager/management/commands/email-reminders.py, wger/weight/management/commands/email-weight-reminder.py, wger/gym/views/export.py::users |
| database/core_usercache | table | wger/core/models/cache.py:22 | entità | wger/core/signals.py::create_user_cache, wger/manager/signals.py::update_activity_cache | wger/gym/management/commands/inactive-members.py |
| database/core_language | table | wger/core/models/language.py:23 | entità | wger/exercises/sync.py::sync_languages, wger/core/views/languages.py::LanguageCreateView, wger/core/views/languages.py::LanguageEditView, wger/core/views/languages.py::LanguageDeleteView, wger/tasks.py::load_fixtures | wger/core/api/views.py::LanguageViewSet, wger/core/views/languages.py::LanguageListView, wger/utils/language.py |
| database/core_license | table | wger/core/models/license.py:22 | entità | wger/exercises/sync.py::sync_licenses, wger/core/views/license.py::LicenseAddView, wger/core/views/license.py::LicenseUpdateView, wger/core/views/license.py::LicenseDeleteView, wger/tasks.py::load_fixtures | wger/core/api/views.py::LicenseViewSet, wger/core/views/license.py::LicenseListView |
| database/core_longlivedsession | table | wger/core/models/long_lived_session.py:23 | entità | wger/utils/headless_long_lived.py::mint_long_lived_refresh_token, wger/utils/headless_long_lived.py::revoke_long_lived_session, wger/utils/headless_long_lived.py::revoke_all_long_lived_sessions, wger/core/tasks.py::flush_expired_long_lived_sessions_task | wger/utils/headless_long_lived.py::list_long_lived_sessions |
| database/core_repetitionunit | table | wger/core/models/rep_unit.py:22 | entità | wger/core/views/repetition_units.py::AddView, wger/core/views/repetition_units.py::UnitUpdateView, wger/core/views/repetition_units.py::UnitDeleteView, wger/tasks.py::load_fixtures | wger/core/api/views.py::RepetitionUnitViewSet, wger/core/views/repetition_units.py::UnitListView |
| database/core_weightunit | table | wger/core/models/weight_unit.py:28 | entità | wger/core/views/weight_units.py::UnitAddView, wger/core/views/weight_units.py::UnitUpdateView, wger/core/views/weight_units.py::UnitDeleteView, wger/tasks.py::load_fixtures | wger/core/api/views.py::RoutineWeightUnitViewSet, wger/core/views/weight_units.py::UnitListView |
| database/authtoken_token | table of Django REST framework | settings/settings_global.py:106 | entità | wger/utils/api_token.py::create_token, wger/core/views/user.py::api_key | wger/utils/timezone_auth.py::TimezoneTokenAuthentication, wger/core/views/user.py::api_key |
| database/allauth OpenID Connect token | table of allauth | settings/settings_global.py:143 | entità | wger/core/views/oidc.py::overview, wger/core/tasks.py::flush_expired_oidc_tokens_task | wger/core/views/oidc.py::connected_applications, wger/utils/oidc_auth.py::OidcTokenAuthentication |
| database/simplejwt outstanding and blacklisted tokens | tables of simplejwt | settings/settings_global.py:109 | entità | wger/utils/api_token.py::blacklist_jwt_refresh_tokens, wger/core/tasks.py::flush_expired_jwt_tokens_task | wger/utils/api_token.py::count_active_jwt_refresh_tokens |
| database/django_session | table of Django, also in the cache in production | settings/main.py:161 | entità | wger/utils/headless_long_lived.py::mint_long_lived_refresh_token, wger/utils/headless_auth.py::WgerJWTTokenStrategy, wger/core/tasks.py::flush_expired_long_lived_sessions_task, wger/core/views/user.py::trainer_login, wger/core/views/misc.py::demo_entries | wger/utils/headless_long_lived.py::list_long_lived_sessions, wger/core/middleware.py::TrainerLoginMiddleware |
| database/config_gymconfig | table | wger/config/models/gym_config.py:36 | entità | wger/config/views/gym_config.py::GymConfigUpdateView, wger/tasks.py::load_fixtures | wger/core/account_adapter.py::WgerAccountAdapter.save_user, wger/utils/context_processor.py::get_custom_header |
| database/exercises_exercise | table with history | wger/exercises/models/base.py:90 | entità | wger/exercises/api/views.py::ExerciseViewSet, wger/exercises/api/serializers.py::ExerciseSubmissionSerializer, wger/exercises/sync.py::sync_exercises, wger/exercises/sync.py::handle_deleted_entries, wger/exercises/views/history.py::history_revert, wger/tasks.py::load_fixtures | wger/exercises/api/views.py::ExerciseInfoViewset, wger/exercises/cache.py::cache_api_exercises, wger/software/views.py::fetch_github_stats |
| database/exercises_translation | table with history | wger/exercises/models/translation.py:44 | entità | wger/exercises/api/views.py::ExerciseTranslationViewSet, wger/exercises/api/serializers.py::ExerciseTranslationSubmissionSerializer, wger/exercises/sync.py::sync_exercises | wger/exercises/api/views.py::ExerciseTranslationViewSet, wger/exercises/sitemap.py::ExercisesSitemap |
| database/exercises_alias | table with history | wger/exercises/models/exercise_alias.py:34 | entità | wger/exercises/api/views.py::ExerciseAliasViewSet, wger/exercises/sync.py::sync_exercises | wger/exercises/api/views.py::ExerciseAliasViewSet |
| database/exercises_exercisecomment | table with history | wger/exercises/models/comment.py:33 | entità | wger/exercises/api/views.py::ExerciseCommentViewSet, wger/exercises/sync.py::sync_exercises | wger/exercises/api/views.py::ExerciseCommentViewSet |
| database/exercises_exerciseimage | table with history | wger/exercises/models/image.py:46 | entità | wger/exercises/api/views.py::ExerciseImageViewSet, wger/exercises/sync.py::download_exercise_images | wger/exercises/api/views.py::ExerciseImageViewSet |
| database/exercises_exercisevideo | table with history | wger/exercises/models/video.py:95 | entità | wger/exercises/api/views.py::ExerciseVideoViewSet, wger/exercises/sync.py::download_exercise_videos | wger/exercises/api/views.py::ExerciseVideoViewSet |
| database/exercises_exercisecategory | table | wger/exercises/models/category.py:21 | entità | wger/exercises/sync.py::sync_categories, wger/exercises/views/categories.py::ExerciseCategoryAddView, wger/exercises/views/categories.py::ExerciseCategoryUpdateView, wger/exercises/views/categories.py::ExerciseCategoryDeleteView, wger/tasks.py::load_fixtures | wger/exercises/api/views.py::ExerciseCategoryViewSet, wger/exercises/views/categories.py::ExerciseCategoryListView |
| database/exercises_muscle | table | wger/exercises/models/muscle.py:29 | entità | wger/exercises/sync.py::sync_muscles, wger/exercises/views/muscles.py::MuscleAddView, wger/exercises/views/muscles.py::MuscleUpdateView, wger/exercises/views/muscles.py::MuscleDeleteView, wger/tasks.py::load_fixtures | wger/exercises/api/views.py::MuscleViewSet, wger/exercises/views/muscles.py::MuscleAdminListView |
| database/exercises_equipment | table | wger/exercises/models/equipment.py:21 | entità | wger/exercises/sync.py::sync_equipment, wger/exercises/views/equipment.py::EquipmentAddView, wger/exercises/views/equipment.py::EquipmentEditView, wger/exercises/views/equipment.py::EquipmentDeleteView, wger/tasks.py::load_fixtures | wger/exercises/api/views.py::EquipmentViewSet, wger/exercises/views/equipment.py::EquipmentListView |
| database/exercises_deletionlog | table | wger/exercises/models/deletion_log.py:23 | entità | wger/exercises/models/base.py::Exercise.delete, wger/exercises/signals.py::add_deletion_log_translation, wger/exercises/signals.py::add_deletion_log_image, wger/exercises/signals.py::add_deletion_log_video | wger/exercises/api/views.py::DeletionLogViewSet |
| database/manager_routine | table | wger/manager/models/routine.py:60 | entità | wger/manager/api/views.py::RoutineViewSet, wger/manager/powersync.py::RoutineHandler, wger/manager/views/routine.py::copy_routine, wger/manager/management/commands/dummy-generator-routines.py | wger/manager/api/views.py::RoutineViewSet, wger/manager/api/views.py::UserRoutineTemplateViewSet, wger/manager/api/views.py::PublicRoutineTemplateViewSet, wger/manager/views/pdf.py::workout_log, wger/manager/views/pdf.py::workout_view, wger/manager/views/ical.py::export, wger/manager/management/commands/email-reminders.py |
| database/manager_day | table | wger/manager/models/day.py:35 | entità | wger/manager/api/views.py::RoutineDayViewSet, wger/manager/views/routine.py::copy_routine | wger/manager/api/views.py::RoutineDayViewSet |
| database/manager_slot | table | wger/manager/models/slot.py:12 | entità | wger/manager/api/views.py::SlotViewSet, wger/manager/views/routine.py::copy_routine | wger/manager/api/views.py::SlotViewSet |
| database/manager_slotentry | table | wger/manager/models/slot_entry.py:210 | entità | wger/manager/api/views.py::SlotEntryViewSet, wger/manager/views/routine.py::copy_routine, wger/exercises/models/base.py::Exercise.delete | wger/manager/api/views.py::SlotEntryViewSet |
| database/manager progression settings | ten tables over one abstract model | wger/manager/models/abstract_config.py:60 | entità | wger/manager/api/views.py::AbstractConfigViewSet, wger/manager/views/routine.py::copy_routine | wger/manager/api/views.py::AbstractConfigViewSet |
| database/manager_workoutsession | table | wger/manager/models/session.py:32 | entità | wger/manager/api/views.py::WorkoutSessionViewSet, wger/manager/powersync.py::WorkoutSessionHandler, wger/manager/management/commands/dummy-generator-workout-diary.py | wger/manager/api/views.py::WorkoutSessionViewSet, wger/trophies/services/statistics.py::UserStatisticsService, wger/gym/helpers.py::get_user_last_activity |
| database/manager_workoutlog | table | wger/manager/models/log.py:48 | entità | wger/manager/api/views.py::WorkoutLogViewSet, wger/manager/powersync.py::WorkoutLogHandler, wger/exercises/models/base.py::Exercise.delete, wger/manager/management/commands/dummy-generator-workout-diary.py | wger/manager/api/views.py::WorkoutLogViewSet, wger/trophies/services/statistics.py::UserStatisticsService, wger/gym/helpers.py::get_user_last_activity, wger/measurements/dynamic/types.py::OneRepMax |
| database/nutrition_nutritionplan | table | wger/nutrition/models/plan.py:39 | entità | wger/nutrition/api/views.py::NutritionPlanViewSet, wger/nutrition/powersync.py::NutritionPlanHandler, wger/nutrition/views/plan.py::copy, wger/nutrition/management/commands/dummy-generator-nutrition.py | wger/nutrition/api/views.py::NutritionPlanInfoViewSet, wger/nutrition/views/plan.py::export_pdf |
| database/nutrition_meal | table | wger/nutrition/models/meal.py:35 | entità | wger/nutrition/api/views.py::MealViewSet, wger/nutrition/powersync.py::MealHandler, wger/nutrition/views/plan.py::copy | wger/nutrition/api/views.py::MealViewSet |
| database/nutrition_mealitem | table | wger/nutrition/models/meal_item.py:41 | entità | wger/nutrition/api/views.py::MealItemViewSet, wger/nutrition/powersync.py::MealItemHandler, wger/nutrition/views/plan.py::copy | wger/nutrition/api/views.py::MealItemViewSet |
| database/nutrition_logitem | table | wger/nutrition/models/log.py:39 | entità | wger/nutrition/api/views.py::LogItemViewSet, wger/nutrition/powersync.py::LogItemHandler | wger/nutrition/api/views.py::LogItemViewSet |
| database/nutrition_ingredient | table | wger/nutrition/models/ingredient.py:62 | entità | wger/nutrition/sync.py::_sync_ingredient_from_api_data, wger/nutrition/sync.py::sync_ingredients_from_dump, wger/nutrition/models/ingredient.py::Ingredient.fetch_ingredient_from_off, wger/nutrition/management/products.py, wger/nutrition/views/ingredient.py::IngredientCreateView, wger/nutrition/views/ingredient.py::IngredientEditView, wger/nutrition/views/ingredient.py::IngredientDeleteView, wger/tasks.py::load_online_fixtures | wger/nutrition/api/views.py::IngredientViewSet, wger/nutrition/api/views.py::IngredientSyncViewSet, wger/nutrition/views/ingredient.py::IngredientListView, wger/nutrition/views/ingredient.py::view, wger/nutrition/sync.py::export_ingredient_dump |
| database/nutrition_ingredientweightunit | table | wger/nutrition/models/ingredient_weight_unit.py:33 | entità | wger/nutrition/sync.py::sync_weight_units, wger/nutrition/models/ingredient.py::Ingredient.update_or_create_serving_unit_from_off, wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientCreateView, wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientUpdateView, wger/nutrition/views/unit_ingredient.py::WeightUnitIngredientDeleteView | wger/nutrition/api/views.py::IngredientWeightUnitViewSet |
| database/nutrition_image | table | wger/nutrition/models/image.py:44 | entità | wger/nutrition/sync.py::fetch_image_from_wger_instance, wger/nutrition/sync.py::fetch_image_from_off, wger/nutrition/sync.py::download_ingredient_images | wger/nutrition/api/views.py::ImageViewSet |
| database/measurements_category | table | wger/measurements/models/category.py:151 | entità | wger/measurements/api/views.py::CategoryViewSet, wger/measurements/powersync.py::CategoryHandler, wger/measurements/models/category.py::Category.get_or_create_body_weight | wger/measurements/api/views.py::CategoryViewSet, wger/measurements/tasks.py::reconcile_all_dynamic_categories_task |
| database/measurements_measurement | table | wger/measurements/models/measurement.py:51 | entità | wger/measurements/api/views.py::MeasurementViewSet, wger/weight/api/views.py::WeightEntryViewSet, wger/weight/views.py::WeightCsvImportFormPreview, wger/measurements/powersync.py::MeasurementHandler, wger/measurements/dynamic/engine.py::reconcile, wger/core/models/profile.py::UserProfile.user_bodyweight | wger/measurements/api/views.py::MeasurementViewSet, wger/weight/api/views.py::WeightEntryViewSet, wger/weight/views.py::export_csv, wger/weight/management/commands/email-weight-reminder.py |
| database/gallery_image | table | wger/gallery/models/image.py:37 | entità | wger/gallery/api/views.py::GalleryImageViewSet, wger/gallery/views/images.py::ImageAddView, wger/gallery/views/images.py::ImageUpdateView, wger/gallery/views/images.py::ImageDeleteView, wger/gallery/powersync.py::ImageHandler | wger/gallery/api/views.py::GalleryImageViewSet, wger/gallery/views/images.py::overview |
| database/gym_gym | table | wger/gym/models/gym.py:26 | entità | wger/gym/views/gym.py::GymAddView, wger/gym/views/gym.py::GymUpdateView, wger/gym/views/gym.py::GymDeleteView, wger/tasks.py::load_fixtures | wger/gym/views/gym.py::GymListView, wger/gym/management/commands/inactive-members.py |
| database/gym_gymconfig | table | wger/gym/models/gym_config.py:28 | entità | wger/gym/signals.py::gym_config, wger/gym/views/config.py::GymConfigUpdateView | wger/gym/management/commands/inactive-members.py |
| database/gym_gymadminconfig | table | wger/gym/models/user_config.py:53 | entità | wger/gym/views/gym.py::GymAddUserView.form_valid, wger/gym/views/admin_config.py::ConfigUpdateView | wger/gym/management/commands/inactive-members.py |
| database/gym_gymuserconfig | table | wger/gym/models/user_config.py:80 | entità | wger/gym/views/gym.py::GymAddUserView.form_valid, wger/gym/views/user_config.py::ConfigUpdateView, wger/core/account_adapter.py::WgerAccountAdapter.save_user | wger/gym/management/commands/inactive-members.py |
| database/gym_contract | table | wger/gym/models/contract.py:130 | entità | wger/gym/views/contract.py::AddView, wger/gym/views/contract.py::UpdateView | wger/gym/views/contract.py::ListView, wger/gym/views/contract.py::DetailView, wger/core/views/user.py::UserDetailView |
| database/gym_contracttype | table | wger/gym/models/contract.py:30 | entità | wger/gym/views/contract_type.py::AddView, wger/gym/views/contract_type.py::UpdateView, wger/gym/views/contract_type.py::DeleteView | wger/gym/views/contract_type.py::ListView |
| database/gym_contractoption | table | wger/gym/models/contract.py:79 | entità | wger/gym/views/contract_option.py::AddView, wger/gym/views/contract_option.py::UpdateView, wger/gym/views/contract_option.py::DeleteView | wger/gym/views/contract_option.py::ListView |
| database/gym_userdocument | table | wger/gym/models/user_document.py:33 | entità | wger/gym/views/document.py::AddView, wger/gym/views/document.py::UpdateView, wger/gym/views/document.py::DeleteView | wger/gym/views/document.py::ListView |
| database/gym_adminusernote | table | wger/gym/models/admin_user_note.py:23 | entità | wger/gym/views/admin_notes.py::AddView, wger/gym/views/admin_notes.py::UpdateView, wger/gym/views/admin_notes.py::DeleteView | wger/gym/views/admin_notes.py::ListView, wger/core/views/user.py::UserDetailView |
| database/mailer_log | table | wger/mailer/models/log.py:25 | entità | wger/mailer/views/gym.py::EmailListFormPreview.done | wger/mailer/views/gym.py::EmailLogListView, wger/mailer/management/commands/send-mass-emails.py |
| database/mailer_cronentry | table | wger/mailer/models/cron.py:24 | entità | wger/mailer/views/gym.py::EmailListFormPreview.done, wger/mailer/management/commands/send-mass-emails.py | wger/mailer/management/commands/send-mass-emails.py |
| database/trophies_trophy | table | wger/trophies/models/trophy.py:24 | entità | wger/trophies/migrations/0002_load_initial_trophies.py::load_initial_trophies | wger/trophies/api/views.py::TrophyViewSet, wger/trophies/views.py::TrophiesOverview, wger/trophies/services/trophy.py::TrophyService |
| database/trophies_usertrophy | table | wger/trophies/models/user_trophy.py:32 | entità | wger/trophies/services/trophy.py::TrophyService.award_trophy | wger/trophies/api/views.py::UserTrophyViewSet, wger/trophies/services/trophy.py::TrophyService.evaluate_trophy |
| database/trophies_userstatistics | table | wger/trophies/models/user_statistics.py:22 | entità | wger/trophies/services/statistics.py::UserStatisticsService | wger/trophies/api/views.py::UserStatisticsViewSet, wger/trophies/checkers |
| cache/exercise API | cache key per exercise | wger/utils/cache.py | database | wger/exercises/api/serializers.py:714, wger/utils/cache.py::reset_exercise_api_cache | wger/exercises/api/views.py::ExerciseInfoViewset.list, wger/exercises/api/serializers.py:709 |
| cache/routine | cache keys per routine and user | wger/utils/cache.py | database | wger/manager/api/views.py::RoutineViewSet, wger/manager/models/routine.py:345, wger/manager/models/slot_entry.py:590, wger/manager/helpers.py::reset_routine_cache, wger/manager/signals.py::handle_workout_log_change | wger/manager/api/views.py::RoutineViewSet, wger/manager/models/routine.py:195, wger/manager/models/slot_entry.py:434 |
| cache/nutritional values | cache key per plan | wger/utils/cache.py | database | wger/nutrition/models/plan.py:170, wger/nutrition/signals.py::reset_nutritional_values_canonical_form | wger/nutrition/models/plan.py:133 |
| cache/landing page figures | cache key landing-page-context | wger/software/views.py:35 | database | wger/software/views.py::fetch_github_stats | wger/software/views.py::fetch_github_stats |
| cache/API schema | cache key | wger/utils/api_schema.py:101 | database | wger/utils/api_schema.py:122 | wger/utils/api_schema.py:119 |
| cache/language | cache key per language | wger/utils/language.py | database | wger/utils/language.py:53 | wger/utils/language.py:41 |
| cache/reconcile marker | cache key per measurement category | wger/measurements/dynamic/engine.py:45 | database | wger/measurements/dynamic/engine.py:130, wger/measurements/tasks.py::reconcile_dynamic_category_task | wger/measurements/dynamic/engine.py:130 |
| session/trainer.identity | session key | wger/core/views/user.py:253 | altro | wger/core/views/user.py::trainer_login | wger/core/views/user.py::api_key, wger/core/middleware.py::TrainerLoginMiddleware, wger/utils/context_processor.py::processor, wger/utils/oidc_auth.py::authorization_view, wger/manager/views/routine.py::copy_routine |
| session/gym.user | session key with the new member and the generated password | wger/gym/views/gym.py:467 | altro | wger/gym/views/gym.py::GymAddUserView.form_valid | wger/gym/views/gym.py::gym_new_user_info, wger/gym/views/gym.py::gym_new_user_info_export |
| session/has_demo_data | session key | wger/core/views/misc.py:69 | altro | wger/core/views/misc.py::demo_entries | wger/core/views/misc.py::demo_entries, wger/utils/context_processor.py::processor |
| media/gallery | folder of the media root | wger/gallery/models/image.py:30 | filesystem | wger/gallery/views/images.py::ImageAddView, wger/gallery/api/views.py::GalleryImageViewSet | wger/gallery/management/commands/check_gallery_images.py |
| media/exercise images and videos | folders of the media root | wger/exercises/models/image.py:38, wger/exercises/models/video.py:87 | filesystem | wger/exercises/api/views.py::ExerciseImageViewSet, wger/exercises/api/views.py::ExerciseVideoViewSet, wger/exercises/sync.py::download_exercise_images, wger/exercises/sync.py::download_exercise_videos, wger/exercises/signals.py::delete_exercise_image_on_delete |  |
| media/ingredient images | folder of the media root | wger/nutrition/models/image.py:32 | filesystem | wger/nutrition/sync.py::fetch_image_from_off, wger/nutrition/sync.py::fetch_image_from_wger_instance, wger/nutrition/management/commands/migrate-ingredient-image-paths.py, wger/nutrition/signals.py::auto_delete_file_on_delete | wger/nutrition/management/commands/migrate-ingredient-image-paths.py |
| media/gym documents | folder of the media root | wger/gym/models/user_document.py:26 | filesystem | wger/gym/views/document.py::AddView, wger/gym/signals.py::delete_user_document_on_delete |  |
| media/ingredients.jsonl.gz | dump in the media root | wger/nutrition/api/endpoints.py | filesystem | wger/nutrition/sync.py::export_ingredient_dump |  |
| celery queue | Redis list of Celery | settings/main.py:330 | coda | wger/core/mail.py:62, wger/nutrition/models/ingredient.py:446, wger/nutrition/tasks.py:159, wger/nutrition/tasks.py:192, wger/measurements/dynamic/engine.py:131, wger/trophies/signals.py:63 | extras/docker/production/celery/start-worker |
| beat schedule | file /home/wger/beat/celerybeat-schedule | extras/docker/production/celery/start-beat:7 | filesystem | extras/docker/production/celery/start-beat | extras/docker/production/celery/start-beat |
| mongodb/products | collection of the restored Open Food Facts dump | wger/nutrition/management/commands/import-off-products.py:90 | database |  | wger/nutrition/management/commands/import-off-products.py |
| commits_cache | folder of cached answers of the contributor script | extras/authors/generate_authors_api.py:25 | filesystem | extras/authors/generate_authors_api.py::fetch_commits_from_github | extras/authors/generate_authors_api.py::fetch_commits_from_github |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| .github/workflows/ci.yml:23, extras/docker/production/Dockerfile:83, extras/docker/demo/Dockerfile:109 | DJANGO_SETTINGS_MODULE | manage.py:12, wger/wsgi.py:24, wger/celery_configuration.py:24, wger/tasks.py:210 |
|  | DJANGO_DEBUG | settings/main.py:56, extras/docker/production/entrypoint.sh:32 |
|  | DJANGO_ADMINS | settings/main.py:58, settings/main.py:60 |
|  | PS_DATABASE_URI | settings/main.py:64, settings/main.py:65 |
| extras/docker/demo/Dockerfile:112 | DJANGO_DB_ENGINE | settings/main.py:69 |
| extras/docker/demo/Dockerfile:113 | DJANGO_DB_DATABASE | settings/main.py:70 |
|  | DJANGO_DB_USER | settings/main.py:71 |
|  | DJANGO_DB_PASSWORD | settings/main.py:72 |
|  | DJANGO_DB_HOST | settings/main.py:73 |
|  | DJANGO_DB_PORT | settings/main.py:74 |
|  | PS_STORAGE_PG_URI | settings/main.py:78 |
|  | TIME_ZONE | settings/main.py:82 |
|  | SECRET_KEY | settings/main.py:89 |
|  | JWT_PUBLIC_KEY | settings/main.py:101 |
|  | JWT_PRIVATE_KEY | settings/main.py:102 |
|  | POWERSYNC_URL_PATH | settings/main.py:103 |
|  | POWERSYNC_URL | settings/main.py:104 |
|  | POWERSYNC_TOKEN_LIFETIME | settings/main.py:105 |
|  | WGER_REQUEST_TIMEOUT | settings/main.py:106 |
|  | IDP_OIDC_PRIVATE_KEY | settings/main.py:128 |
|  | RECAPTCHA_PUBLIC_KEY | settings/main.py:132 |
|  | RECAPTCHA_PRIVATE_KEY | settings/main.py:133 |
|  | RECAPTCHA_REQUIRED_SCORE | settings/main.py:134 |
|  | TURNSTILE_SITE_KEY | settings/main.py:137 |
|  | TURNSTILE_SECRET_KEY | settings/main.py:138 |
|  | CAPTCHA_PROVIDER | settings/main.py:201 |
|  | USE_RECAPTCHA | settings/main.py:203 |
|  | SITE_URL | settings/main.py:143 |
| .github/workflows/ci.yml:24 | DJANGO_MEDIA_ROOT | settings/main.py:147 |
|  | DJANGO_STATIC_ROOT | settings/main.py:148 |
|  | MEDIA_URL | settings/main.py:151 |
|  | STATIC_URL | settings/main.py:152 |
|  | LOGIN_REDIRECT_URL | settings/main.py:154 |
|  | ENABLE_EMAIL | settings/main.py:167 |
|  | EMAIL_HOST | settings/main.py:169 |
|  | EMAIL_PORT | settings/main.py:170 |
|  | EMAIL_HOST_USER | settings/main.py:171 |
|  | EMAIL_HOST_PASSWORD | settings/main.py:172 |
|  | EMAIL_USE_TLS | settings/main.py:173 |
|  | EMAIL_USE_SSL | settings/main.py:174 |
|  | FROM_EMAIL | settings/main.py:178 |
|  | ALLOW_GUEST_USERS | settings/main.py:184 |
|  | ALLOW_REGISTRATION | settings/main.py:185 |
|  | ALLOW_UPLOAD_VIDEOS | settings/main.py:186 |
|  | DOWNLOAD_INGREDIENTS_FROM | settings/main.py:187 |
|  | EXERCISE_CACHE_TTL | settings/main.py:188 |
|  | MIN_ACCOUNT_AGE_TO_TRUST | settings/main.py:189 |
|  | SYNC_EXERCISES_CELERY | settings/main.py:190 |
|  | SYNC_EXERCISE_IMAGES_CELERY | settings/main.py:191 |
|  | SYNC_EXERCISE_VIDEOS_CELERY | settings/main.py:192 |
|  | SYNC_INGREDIENTS_CELERY | settings/main.py:193 |
|  | SYNC_INGREDIENTS_DUMP_URL | settings/main.py:195 |
|  | SYNC_OFF_DAILY_DELTA_CELERY | settings/main.py:198 |
|  | EXPORT_INGREDIENTS_BULK_CELERY | settings/main.py:199 |
|  | USE_CELERY | settings/main.py:204 |
|  | CACHE_API_EXERCISES_CELERY | settings/main.py:205 |
|  | CACHE_API_EXERCISES_CELERY_FORCE_UPDATE | settings/main.py:207 |
|  | WGER_SHOW_APP_STORE_LINKS | settings/main.py:216 |
|  | WGER_MAX_SESSION_LENGTH_HOURS | settings/main.py:217 |
|  | AUTH_PROXY_HEADER | settings/main.py:222 |
|  | AUTH_PROXY_TRUSTED_IPS | settings/main.py:223 |
|  | AUTH_PROXY_CREATE_UNKNOWN_USER | settings/main.py:224 |
|  | AUTH_PROXY_USER_EMAIL_HEADER | settings/main.py:225 |
|  | AUTH_PROXY_USER_NAME_HEADER | settings/main.py:226 |
| extras/docker/demo/Dockerfile:114 | DJANGO_CACHE_BACKEND | settings/main.py:229, settings/main.py:232 |
|  | DJANGO_CACHE_LOCATION | settings/main.py:233 |
|  | DJANGO_CACHE_TIMEOUT | settings/main.py:234 |
|  | DJANGO_CACHE_CLIENT_CLASS | settings/main.py:235 |
|  | DJANGO_CACHE_CLIENT_PASSWORD | settings/main.py:239 |
|  | DJANGO_CACHE_CLIENT_SSL_KEYFILE | settings/main.py:243 |
|  | DJANGO_CACHE_CLIENT_SSL_CERTFILE | settings/main.py:246 |
|  | DJANGO_CACHE_CLIENT_SSL_CERT_REQS | settings/main.py:249 |
|  | DJANGO_CACHE_CLIENT_SSL_CHECK_HOSTNAME | settings/main.py:252 |
|  | MFA_SUPPORTED_TYPES | settings/main.py:268 |
|  | AXES_ENABLED | settings/main.py:275 |
|  | AXES_LOCKOUT_PARAMETERS | settings/main.py:276 |
|  | AXES_FAILURE_LIMIT | settings/main.py:277 |
|  | AXES_COOLOFF_TIME | settings/main.py:278 |
|  | AXES_HANDLER | settings/main.py:279 |
|  | AXES_IPWARE_PROXY_COUNT | settings/main.py:280 |
|  | AXES_IPWARE_META_PRECEDENCE_ORDER | settings/main.py:282 |
|  | WGER_SOCIAL_PROVIDERS | settings/main.py:288 |
|  | REFRESH_TOKEN_LIFETIME | settings/main.py:296 |
|  | ACCESS_TOKEN_LIFETIME | settings/main.py:297 |
|  | CSRF_TRUSTED_ORIGINS | settings/main.py:310 |
|  | X_FORWARDED_PROTO_HEADER_SET | settings/main.py:314 |
|  | SECURE_PROXY_SSL_HEADER | settings/main.py:316 |
|  | USE_X_FORWARDED_HOST | settings/main.py:323 |
|  | NUMBER_OF_PROXIES | settings/main.py:325 |
|  | CELERY_BROKER | settings/main.py:330, extras/docker/production/celery/start-flower:6 |
|  | CELERY_BACKEND | settings/main.py:331 |
|  | EXPOSE_PROMETHEUS_METRICS | settings/main.py:336 |
|  | LOG_LEVEL_PYTHON | settings/main.py:359 |
|  | DJANGO_STORAGES_DEFAULT_BACKEND | settings/main.py:371 |
|  | DJANGO_STORAGES_STATICFILES_BACKEND | settings/main.py:378 |
|  | USE_S3_MEDIA_FILES | settings/main.py:389 |
|  | USE_S3_STATIC_FILES | settings/main.py:390 |
|  | AWS_ACCESS_KEY_ID | settings/main.py:392 |
|  | AWS_SECRET_ACCESS_KEY | settings/main.py:393 |
|  | AWS_STORAGE_BUCKET_NAME | settings/main.py:394 |
|  | AWS_S3_REGION_NAME | settings/main.py:395 |
|  | AWS_S3_DOMAIN | settings/main.py:396 |
|  | AWS_S3_ENDPOINT_URL | settings/main.py:398 |
|  | AWS_S3_CUSTOM_DOMAIN | settings/main.py:402 |
|  | AWS_DEFAULT_ACL | settings/main.py:406 |
|  | S3_MEDIA_FILES_LOCATION | settings/main.py:412 |
|  | USE_S3_URL_FOR_MEDIA | settings/main.py:415 |
|  | S3_STATIC_FILES_LOCATION | settings/main.py:422 |
|  | USE_S3_URL_FOR_STATIC | settings/main.py:425 |
| extras/docker/production/Dockerfile:80 | APP_BUILD_COMMIT | wger/version.py:59 |
| extras/docker/production/Dockerfile:81 | APP_BUILD_DATE | wger/version.py:67 |
|  | YARN_PROCESS_STATIC | extras/docker/production/entrypoint.sh:10 |
|  | DJANGO_CLEAR_STATIC_FIRST | extras/docker/production/entrypoint.sh:26 |
|  | DJANGO_COLLECTSTATIC_ON_STARTUP | extras/docker/production/entrypoint.sh:32 |
|  | DJANGO_PERFORM_MIGRATIONS | extras/docker/production/entrypoint.sh:39 |
|  | SYNC_EXERCISES_ON_STARTUP | extras/docker/production/entrypoint.sh:49 |
|  | DOWNLOAD_EXERCISE_IMAGES_ON_STARTUP | extras/docker/production/entrypoint.sh:56 |
|  | DOWNLOAD_EXERCISE_VIDEOS_ON_STARTUP | extras/docker/production/entrypoint.sh:63 |
|  | LOAD_ONLINE_FIXTURES_ON_STARTUP | extras/docker/production/entrypoint.sh:70 |
|  | SYNC_INGREDIENTS_ON_STARTUP | extras/docker/production/entrypoint.sh:77 |
|  | WGER_PORT | extras/docker/production/entrypoint.sh:88 |
|  | WGER_USE_GUNICORN | extras/docker/production/entrypoint.sh:89 |
|  | CELERY_WORKER_CONCURRENCY | extras/docker/production/celery/start-worker:8 |
|  | CELERY_FLOWER_PASSWORD | extras/docker/production/celery/start-flower:6 |
| extras/docker/demo/Dockerfile:110 | MEDIA_ROOT |  |
| extras/docker/demo/Dockerfile:111 | STATIC_ROOT |  |
|  | GITHUB_TOKEN | extras/authors/generate_authors_api.py:57 |
| .mcp.json | WGER_MCP_BASE_URL | .mcp.json |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | before | note | in_daodan | shell | env | from_docs | configured_in | targets | also_in | ports | port | port_in | surface | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | wger |  |  | . | uv, run, ./manage.py, test, --parallel, auto | ci | dichiarato | .github/workflows/ci.yml:70 | uv run ./manage.py test --parallel auto | Runs all the Django tests in parallel on SQLite, without migrations. | django test | unit | `{"env": [{"name": "DJANGO_SETTINGS_MODULE", "at": ".github/workflows/ci.yml:23"}], "tools": [{"name": "python", "at": ".github/workflows/ci.yml:37"}, {"name": "uv", "at": ".github/workflows/ci.yml:42"}]}` | `[{"root": ".", "argv": ["uv", "sync", "--group", "dev", "--python", "${{ matrix.python-version }}"], "declared_in": ".github/workflows/ci.yml:51"}, {"root": ".", "argv": ["mkdir", "/tmp/wger-test"], "declared_in": ".github/workflows/ci.yml:52"}]` | run for Python 3.12 and 3.14; the suite mixes unit tests and tests through Django's test client | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | wger |  |  | . | uv, run, coverage, run, --source='.', ./manage.py, test, --parallel, auto | ci | dichiarato | .github/workflows/ci.yml:64 | uv run coverage run | Runs all the Django tests with coverage, on Python 3.13. | django test | unit | `{"env": [{"name": "DJANGO_SETTINGS_MODULE", "at": ".github/workflows/ci.yml:23"}], "tools": [{"name": "python", "at": ".github/workflows/ci.yml:37"}, {"name": "uv", "at": ".github/workflows/ci.yml:42"}]}` | `[{"root": ".", "argv": ["uv", "sync", "--group", "dev", "--python", "${{ matrix.python-version }}"], "declared_in": ".github/workflows/ci.yml:51"}, {"root": ".", "argv": ["mkdir", "/tmp/wger-test"], "declared_in": ".github/workflows/ci.yml:52"}, {"root": ".", "argv": ["uv", "run", "./manage.py", "makemigrations", "--check", "--dry-run"], "declared_in": ".github/workflows/ci.yml:58"}]` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | wger |  |  | . | uv, run, ./manage.py, test, wger.<app>, --parallel, auto | project | dichiarato | AGENTS.md:9 | uv run ./manage.py test wger.<app> | Runs the tests of one application; <app> is its name. | django test | unit | `{"tools": [{"name": "uv", "at": "AGENTS.md:22"}], "env": [{"name": "DJANGO_SETTINGS_MODULE", "at": "AGENTS.md:9"}]}` | `[{"root": ".", "argv": ["uv", "sync", "--group", "dev"], "declared_in": "AGENTS.md:22"}]` |  | not measured |  | `{"DJANGO_SETTINGS_MODULE": "settings.ci"}` | yes | settings/ci.py:53 |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | uv, sync, --group, dev, --python, ${{ matrix.python-version }} | ci | dichiarato | .github/workflows/ci.yml:51 | uv sync --group dev | Installs the Python dependencies and the development group. |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | mkdir, /tmp/wger-test | ci | dichiarato | .github/workflows/ci.yml:52 | mkdir /tmp/wger-test | Creates the media folder named by the workflow. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | uv, sync, --group, dev | project | dichiarato | AGENTS.md:22 | uv sync --group dev | Installs everything for development. |  |  |  |  |  | not measured |  |  | yes | pyproject.toml:72 |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | wger, bootstrap | project | dichiarato | extras/docker/production/entrypoint.sh:14 | wger bootstrap | Migrates an empty database, loads the fixtures, creates the administrator, installs the npm packages and compiles the style. |  |  | `{"tools": [{"name": "npm", "at": "wger/tasks.py:95"}, {"name": "sass", "at": "package.json:22"}], "env": [{"name": "DJANGO_SETTINGS_MODULE", "at": "wger/tasks.py:210"}], "files": [{"name": "manage.py", "at": "wger/tasks.py:217"}]}` |  | run from the checkout; without DJANGO_SETTINGS_MODULE it uses settings.main | not measured |  |  | yes | wger/tasks.py:80 | wger |  |  |  |  |  |  |
| prepares | wger |  | extras/docker/production/entrypoint.sh | . | wger, bootstrap, --no-process-static | project | dichiarato | extras/docker/production/entrypoint.sh:20 | wger bootstrap --no-process-static | Migrates an empty database, loads the fixtures and creates the administrator. |  |  | `{"env": [{"name": "DJANGO_DB_ENGINE", "at": "settings/main.py:69"}, {"name": "DJANGO_DB_DATABASE", "at": "settings/main.py:70"}]}` |  |  | not measured |  |  |  |  |  | extras/docker/demo/Dockerfile:126 |  |  |  |  |  |
| prepares | wger |  | extras/docker/production/entrypoint.sh | . | python3, manage.py, collectstatic, --no-input, $clear_static | project | dichiarato | extras/docker/production/entrypoint.sh:35 | collectstatic --no-input | Collects the static files. |  |  | `{"env": [{"name": "DJANGO_DEBUG", "at": "extras/docker/production/entrypoint.sh:32"}]}` |  | run only when DJANGO_DEBUG is exactly False | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | python3, manage.py, collectstatic, --no-input | project | dichiarato | extras/docker/demo/Dockerfile:130 | collectstatic --no-input | Collects the static files in the demo image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  | extras/docker/production/entrypoint.sh | . | python3, manage.py, migrate | project | dichiarato | extras/docker/production/entrypoint.sh:42 | python3 manage.py migrate | Migrates the database. |  |  | `{"env": [{"name": "DJANGO_DB_ENGINE", "at": "settings/main.py:69"}, {"name": "DJANGO_DB_DATABASE", "at": "settings/main.py:70"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  | extras/docker/production/entrypoint.sh | . | python3, manage.py, sync-exercises | project | dichiarato | extras/docker/production/entrypoint.sh:52 | manage.py sync-exercises | Copies the exercises from the upstream instance. |  |  | `{"services": [{"name": "wger.de", "at": "settings/settings_global.py:686"}]}` |  |  | not measured |  |  |  |  |  | extras/docker/demo/Dockerfile:127 |  |  |  |  |  |
| prepares | wger |  | extras/docker/production/entrypoint.sh | . | python3, manage.py, download-exercise-images | project | dichiarato | extras/docker/production/entrypoint.sh:59 | manage.py download-exercise-images | Copies the exercise images from the upstream instance. |  |  | `{"services": [{"name": "wger.de", "at": "settings/settings_global.py:686"}]}` |  |  | not measured |  |  |  |  |  | extras/docker/demo/Dockerfile:129 |  |  |  |  |  |
| prepares | wger |  | extras/docker/production/entrypoint.sh | . | python3, manage.py, download-exercise-videos | project | dichiarato | extras/docker/production/entrypoint.sh:66 | manage.py download-exercise-videos | Copies the exercise videos from the upstream instance. |  |  | `{"services": [{"name": "wger.de", "at": "settings/settings_global.py:686"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  | extras/docker/production/entrypoint.sh | . | wger, load-online-fixtures | project | dichiarato | extras/docker/production/entrypoint.sh:73 | wger load-online-fixtures | Downloads and loads the initial ingredients. |  |  | `{"services": [{"name": "wger.de", "at": "wger/tasks.py:44"}]}` |  |  | not measured |  |  |  |  |  | extras/docker/demo/Dockerfile:128 |  |  |  |  |  |
| prepares | wger |  | extras/docker/production/entrypoint.sh | . | python3, manage.py, set-site-url | project | dichiarato | extras/docker/production/entrypoint.sh:85 | manage.py set-site-url | Writes the address of the site in the database. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | ./manage.py, generate-jwt-keys | project | dichiarato | settings/main.py:120 | ./manage.py generate-jwt-keys | Prints a new key pair for the environment file. |  |  |  |  | named by a warning of the settings, not run by any file | not measured |  |  | yes | wger/core/management/commands/generate-jwt-keys.py |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | pip3, install, --break-system-packages, --no-cache-dir, --user, /wheels/* | project | dichiarato | extras/docker/production/Dockerfile:108 | --no-cache-dir --user /wheels/* | Installs the built wheels in the server image. |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | pip3, install, --break-system-packages, --user, . | project | dichiarato | extras/docker/production/Dockerfile:109 | --break-system-packages --user . | Installs the project in the server image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | pip, install, --no-cache, /wheels/* | project | dichiarato | extras/docker/demo/Dockerfile:122 | pip install --no-cache /wheels/* | Installs the built wheels in the demo image. |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | pip, install, -e, . | project | dichiarato | extras/docker/demo/Dockerfile:123 | pip install -e . | Installs the project in the demo image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | pip3, install, --break-system-packages, --user, --group, dev, --editable, . | project | dichiarato | extras/docker/development/Dockerfile:26 | --group dev --editable . | Installs the project and the development group in the development image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wger |  |  | extras/open-food-facts | docker, compose, up | project | dichiarato | extras/open-food-facts/README.md:26 | docker compose up | Starts MongoDB and its administration page for a product import. |  |  | `{"tools": [{"name": "docker", "at": "extras/open-food-facts/README.md:26"}], "files": [{"name": "the unpacked dump under dump/dump", "at": "extras/open-food-facts/README.md:16"}]}` |  |  | not measured |  |  | yes | extras/open-food-facts/docker-compose.yml:1 |  |  | `[{"service": "mongodb", "port": 27017, "port_in": "extras/open-food-facts/docker-compose.yml:5"}, {"service": "mongo-express", "port": 8081, "port_in": "extras/open-food-facts/docker-compose.yml:16"}]` |  |  |  |  |
| prepares | wger |  |  | extras/open-food-facts | docker, compose, exec, mongodb, mongorestore, --username, off, --password, $MONGO_INITDB_ROOT_PASSWORD, -d, admin, -c, products, /dump/off/products.bson | project | dichiarato | extras/open-food-facts/README.md:27 | docker compose exec mongodb mongorestore | Restores the Open Food Facts dump in MongoDB. |  |  |  | `[{"root": "extras/open-food-facts", "argv": ["docker", "compose", "up"], "declared_in": "extras/open-food-facts/README.md:26"}]` | the password is written in the line and is not copied | not measured |  |  | yes | extras/open-food-facts/docker-compose.yml:3 |  |  |  |  |  |  |  |
| prepares | wger |  |  | . | python, manage.py, import-off-products | project | dichiarato | extras/open-food-facts/README.md:41 | python manage.py import-off-products | Imports the products from MongoDB. |  |  | `{"services": [{"name": "MongoDB", "at": "extras/open-food-facts/docker-compose.yml:3"}], "tools": [{"name": "pymongo", "at": "wger/nutrition/management/commands/import-off-products.py:83"}]}` |  |  | not measured |  |  | yes | wger/nutrition/management/commands/import-off-products.py:54 |  |  |  |  |  |  |  |
| builds | wger |  |  | . | pip3, wheel, --no-cache-dir, --wheel-dir, /wheels, --group, docker, . | project | dichiarato | extras/docker/production/Dockerfile:50 | pip3 wheel | Builds the wheels of the project and of its dependencies. |  |  |  |  | the words go on to line 53 of the file | not measured |  |  |  |  |  | extras/docker/demo/Dockerfile:52 |  |  |  |  |  |
| builds | wger |  |  | wger | env, -u, DJANGO_SETTINGS_MODULE, django-admin, compilemessages | project | dichiarato | extras/docker/production/Dockerfile:112 | django-admin compilemessages | Compiles the translations. |  |  | `{"tools": [{"name": "gettext", "at": "extras/docker/base/Dockerfile:27"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | wger |  |  | . | docker, build, -f, extras/docker/production/Dockerfile, --tag, wger/server, . | project | dichiarato | extras/docker/production/Dockerfile:7 | docker build -f extras/docker/production/Dockerfile | Builds the server image. |  |  | `{"tools": [{"name": "docker", "at": "extras/docker/production/Dockerfile:7"}]}` |  | a comment of the Dockerfile; the workflow builds the same file with docker/build-push-action | not measured |  |  | yes | .github/workflows/docker.yml:107 |  |  |  |  |  |  |  |
| builds | wger |  |  | . | docker, build, -f, extras/docker/demo/Dockerfile, --tag, wger/demo, . | project | dichiarato | extras/docker/demo/Dockerfile:5 | docker build -f extras/docker/demo/Dockerfile | Builds the demo image. |  |  | `{"tools": [{"name": "docker", "at": "extras/docker/demo/Dockerfile:5"}]}` |  |  | not measured |  |  | yes | .github/workflows/docker-demo.yml:47 |  | extras/docker/demo/README.md:41 |  |  |  |  |  |
| builds | wger |  |  | extras/docker/base | docker, build, --tag, wger/base, . | project | dichiarato | extras/docker/base/Dockerfile:8 | docker build --tag wger/base . | Builds the base image. |  |  | `{"tools": [{"name": "docker", "at": "extras/docker/base/Dockerfile:8"}]}` |  | the comment names no folder: the Dockerfile is found only from its own | not measured |  |  | yes | .github/workflows/docker-base.yml:50 |  |  |  |  |  |  |  |
| starts | wger | Web application |  | . | /home/wger/entrypoint.sh | project | dichiarato | extras/docker/production/Dockerfile:114 | /home/wger/entrypoint.sh | Prepares the installation and starts the web server in the server image. |  |  | `{"env": [{"name": "DJANGO_SETTINGS_MODULE", "at": "extras/docker/production/Dockerfile:83"}, {"name": "DJANGO_DB_ENGINE", "at": "settings/main.py:69"}, {"name": "DJANGO_DB_DATABASE", "at": "settings/main.py:70"}]}` |  |  | not measured |  |  |  |  |  |  |  | 8000 | extras/docker/production/entrypoint.sh:88 | web |  |
| starts | wger | Web application | extras/docker/production/entrypoint.sh | . | gunicorn, wger.wsgi:application, --preload, --bind, 0.0.0.0:$PORT | project | dichiarato | extras/docker/production/entrypoint.sh:92 | gunicorn wger.wsgi:application --preload | Serves the site and the API with gunicorn. |  |  | `{"env": [{"name": "WGER_USE_GUNICORN", "at": "extras/docker/production/entrypoint.sh:89"}, {"name": "DJANGO_DB_ENGINE", "at": "settings/main.py:69"}, {"name": "DJANGO_DB_DATABASE", "at": "settings/main.py:70"}], "tools": [{"name": "gunicorn", "at": "pyproject.toml:83"}]}` |  |  | not measured | yes |  |  |  |  |  |  | 8000 | extras/docker/production/entrypoint.sh:88 | web |  |
| starts | wger | Web application | extras/docker/production/entrypoint.sh | . | python3, manage.py, runserver, 0.0.0.0:$PORT | project | dichiarato | extras/docker/production/entrypoint.sh:95 | manage.py runserver 0.0.0.0:$PORT | Serves the site and the API with Django's development server in the server image. |  |  | `{"env": [{"name": "DJANGO_DB_ENGINE", "at": "settings/main.py:69"}, {"name": "DJANGO_DB_DATABASE", "at": "settings/main.py:70"}]}` |  |  | not measured | yes |  |  |  |  |  |  | 8000 | extras/docker/production/entrypoint.sh:88 | web |  |
| starts | wger | Web application |  | . | python, manage.py, runserver | project | dichiarato | settings/README.md:11 | python manage.py runserver | Serves the site and the API locally on SQLite. |  |  | `{"env": [{"name": "DJANGO_SETTINGS_MODULE", "at": "settings/README.md:10"}]}` |  | the variable is exported on the line before; the port is Django's default, the one local_dev trusts | not measured |  | `{"DJANGO_SETTINGS_MODULE": "settings.local_dev"}` | yes | settings/local_dev.py:9 |  |  |  | 8000 | settings/local_dev.py:47 | web |  |
| starts | wger | Web application |  | . | manage.py, runserver, 8100 | project | dichiarato | AGENTS.md:24 | manage.py runserver 8100 | Serves the site locally on the port of the editor's launch file. |  |  | `{"env": [{"name": "DJANGO_SETTINGS_MODULE", "at": "AGENTS.md:24"}]}` |  | the launch file it describes, .claude/launch.json, is not tracked | not measured |  |  | yes | settings/local_dev.py:9 |  |  |  | 8100 | AGENTS.md:24 | web |  |
| starts | wger | API documentation |  | . | python, manage.py, runserver | project | dichiarato | settings/README.md:11 | python manage.py runserver | Serves the Swagger and Redoc pages with the rest of the site, at /api/v2/schema/ui and /api/v2/schema/redoc. |  |  | `{"env": [{"name": "DJANGO_SETTINGS_MODULE", "at": "settings/README.md:10"}]}` |  |  | not measured |  | `{"DJANGO_SETTINGS_MODULE": "settings.local_dev"}` | yes | settings/local_dev.py:9 |  |  |  | 8000 | settings/local_dev.py:47 | web |  |
| starts | wger |  |  | . | celery, --app, wger, worker, --pool=gevent, --concurrency=${CELERY_WORKER_CONCURRENCY:-1}, --loglevel, INFO | project | dichiarato | extras/docker/production/celery/start-worker:6 | celery --app wger worker | Starts the Celery worker. |  |  | `{"services": [{"name": "Redis", "at": "settings/main.py:330"}], "env": [{"name": "USE_CELERY", "at": "settings/main.py:204"}, {"name": "DJANGO_DB_ENGINE", "at": "settings/main.py:69"}, {"name": "DJANGO_DB_DATABASE", "at": "settings/main.py:70"}]}` |  | it listens on no port; the words go on to line 9 of the file | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| starts | wger |  |  | . | celery, --app, wger, beat, --loglevel, INFO, --schedule, /home/wger/beat/celerybeat-schedule | project | dichiarato | extras/docker/production/celery/start-beat:7 | celery --app wger beat | Starts the Celery scheduler. |  |  | `{"services": [{"name": "Redis", "at": "settings/main.py:330"}], "env": [{"name": "DJANGO_DB_ENGINE", "at": "settings/main.py:69"}, {"name": "DJANGO_DB_DATABASE", "at": "settings/main.py:70"}]}` | `[{"root": ".", "argv": ["rm", "-f", "./celerybeat.pid"], "declared_in": "extras/docker/production/celery/start-beat:6"}]` | it listens on no port | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | wger | Celery monitor |  | . | celery, --app, wger, --broker=${CELERY_BROKER}, flower, --basic_auth=wger:${CELERY_FLOWER_PASSWORD} | project | dichiarato | extras/docker/production/celery/start-flower:6 | celery --app wger | Starts the Flower page that shows the tasks. |  |  | `{"services": [{"name": "Redis", "at": "extras/docker/production/celery/start-flower:6"}], "env": [{"name": "CELERY_BROKER", "at": "extras/docker/production/celery/start-flower:6"}, {"name": "CELERY_FLOWER_PASSWORD", "at": "extras/docker/production/celery/start-flower:6"}]}` |  |  | not measured | yes |  |  |  |  |  |  |  |  | web |  |
| starts | wger | Web application |  | . | /usr/sbin/apache2ctl, -D, FOREGROUND | project | dichiarato | extras/docker/demo/Dockerfile:138 | apache2ctl | Serves the site with Apache and mod_wsgi in the demo image. |  |  | `{"files": [{"name": "extras/docker/demo/wger.conf", "at": "extras/docker/demo/Dockerfile:79"}]}` |  |  | not measured |  |  |  |  |  |  |  | 80 | extras/docker/demo/Dockerfile:64 | web |  |
| starts |  | Web application |  | . | docker, run, -ti, --name, wger.demo, --publish, 8000:80, wger/demo | project | dichiarato | extras/docker/demo/README.md:22 | docker run -ti --name wger.demo | Starts a complete demo installation, with Apache and SQLite, in one container. |  |  | `{"tools": [{"name": "docker", "at": "extras/docker/demo/README.md:22"}]}` |  | no worker, broker or sync service: Celery is off by default | not measured |  |  | yes | extras/docker/demo/Dockerfile:138 |  |  |  | 8000 | extras/docker/demo/README.md:22 | web | yes |
| starts |  | Web application |  | . | docker, run, --rm, --name, wger.demo, --publish, 8000:80, wger/demo | project | dichiarato | extras/docker/demo/Dockerfile:8 | docker run --rm --name wger.demo | The same demo, in a container that is removed at the end. |  |  | `{"tools": [{"name": "docker", "at": "extras/docker/demo/Dockerfile:8"}]}` |  |  | not measured |  |  | yes | extras/docker/demo/Dockerfile:138 |  |  |  | 8000 | extras/docker/demo/Dockerfile:8 | web | yes |
| prepares | .@npm |  | wger/tasks.py | . | npm, install | project | dichiarato | wger/tasks.py:95 | npm install | Installs the npm packages the pages load. |  |  |  |  | the unit . is the npm module of package.json, which shares the name and the folder of the Python one | not measured |  |  |  |  |  | extras/docker/development/Dockerfile:24 |  |  |  |  |  |
| prepares | .@npm |  |  | . | npm, ci, --production | project | dichiarato | extras/docker/production/Dockerfile:62 | npm ci --production | Installs the npm packages in the images, without the React bundle. |  |  |  |  | npm module of package.json | not measured |  |  |  |  |  | extras/docker/demo/Dockerfile:45 |  |  |  |  |  |
| prepares | .@npm |  |  | . | npm, pack, ${PACKAGE_NAME}@${PACKAGE_VERSION} | project | dichiarato | extras/docker/production/Dockerfile:66 | npm pack | Fetches the React bundle, a development dependency, to unpack it in node_modules. |  |  |  |  | npm module of package.json; the lines around read the version and unpack the archive | not measured | yes |  |  |  |  | extras/docker/demo/Dockerfile:49 |  |  |  |  |  |
| prepares | .@npm |  |  | . | npm, install, -g, sass | project | dichiarato | extras/docker/production/Dockerfile:54 | npm install -g sass | Installs the Sass compiler, which package.json does not list. |  |  |  |  | npm module of package.json | not measured |  |  |  |  |  | extras/docker/demo/Dockerfile:38, extras/docker/development/Dockerfile:20 |  |  |  |  |  |
| builds | .@npm |  |  | . | sass, wger/core/static/scss/main.scss, wger/core/static/bootstrap-compiled.css | project | dichiarato | package.json:22 | sass wger/core/static/scss/main.scss | Compiles the Bootstrap style sheet. |  |  | `{"tools": [{"name": "sass", "at": "extras/docker/production/Dockerfile:54"}]}` |  | npm module of package.json, script build:css:sass | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@npm |  | wger/tasks.py | . | npm, run, build:css:sass | project | dichiarato | wger/tasks.py:96 | npm run build:css:sass | Runs the script that compiles the style sheet. |  |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "wger/tasks.py:95"}]` | npm module of package.json | not measured |  |  |  |  |  | extras/docker/production/Dockerfile:63, extras/docker/demo/Dockerfile:46, extras/docker/development/Dockerfile:25 |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | port | port_in | surface | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | wger | Web application | . | uv, run, --with, debugpy, python, -m, debugpy, --listen, 5678, --wait-for-client, manage.py, runserver, --noreload | proposal | proposto | Starts the site and waits for a debugger on port 5678. | No debug command is declared; debugpy in front of the declared runserver is the documented way to attach to a Python process, and --noreload keeps it in the process that listens. | `{"DJANGO_SETTINGS_MODULE": "settings.local_dev"}` | 8000 | settings/local_dev.py:47 | web | `{"env": [{"name": "DJANGO_SETTINGS_MODULE", "at": "settings/README.md:10"}], "tools": [{"name": "uv", "at": "AGENTS.md:22"}]}` | settings/README.md:11, manage.py:13, settings/local_dev.py:9 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DJANGO_SETTINGS_MODULE | Which settings Django loads; settings.main when unset. | no | wger | tests, starts, prepares, debug | manage.py:12, wger/wsgi.py:24, wger/celery_configuration.py:24, wger/tasks.py:210 | no | manage.py:12 | `[{"where": "ci", "at": ".github/workflows/ci.yml:23", "how": "literal"}, {"where": "dockerfile", "at": "extras/docker/production/Dockerfile:83", "how": "literal"}, {"where": "dockerfile", "at": "extras/docker/demo/Dockerfile:109", "how": "literal"}, {"where": "docs", "at": "settings/README.md:10", "how": "literal"}, {"where": "docs", "at": "AGENTS.md:9", "how": "literal"}]` |  |
| DJANGO_DEBUG | Turns on the debug mode. | no | wger | starts, prepares | settings/main.py:56, extras/docker/production/entrypoint.sh:32 | no | settings/main.py:37 |  |  |
| DJANGO_ADMINS | Name and address of the administrator. | no | wger | starts | settings/main.py:58, settings/main.py:60 | no |  |  | error mails to the administrators |
| PS_DATABASE_URI | Address of the database, in place of the DJANGO_DB variables. | yes | wger | starts, prepares | settings/main.py:64, settings/main.py:65 | no |  |  |  |
| DJANGO_DB_ENGINE | Django's database engine; required with settings.main unless PS_DATABASE_URI is set. | no | wger | starts, prepares | settings/main.py:69 | yes |  | `[{"where": "dockerfile", "at": "extras/docker/demo/Dockerfile:112", "how": "literal"}]` |  |
| DJANGO_DB_DATABASE | Name or file of the database; required with settings.main unless PS_DATABASE_URI is set. | no | wger | starts, prepares | settings/main.py:70 | yes |  | `[{"where": "dockerfile", "at": "extras/docker/demo/Dockerfile:113", "how": "literal"}]` |  |
| DJANGO_DB_USER | User of the database. | no | wger | starts, prepares | settings/main.py:71 | no | settings/main.py:71 |  |  |
| DJANGO_DB_PASSWORD | Password of the database. | yes | wger | starts, prepares | settings/main.py:72 | no | settings/main.py:72 |  |  |
| DJANGO_DB_HOST | Host of the database. | no | wger | starts, prepares | settings/main.py:73 | no | settings/main.py:73 |  |  |
| DJANGO_DB_PORT | Port of the database. | no | wger | starts, prepares | settings/main.py:74 | no | settings/main.py:74 |  |  |
| PS_STORAGE_PG_URI | Address, role and password of the storage of PowerSync. | yes | wger | prepares | settings/main.py:78 | no | settings/main.py:78 |  | storage of the sync service |
| TIME_ZONE | Time zone of the installation. | no | wger | starts | settings/main.py:82 | no | settings/main.py:82 |  |  |
| SECRET_KEY | Django's secret key; a random one is made when it is missing. | yes | wger | starts | settings/main.py:89 | no | settings/main.py:91 |  | sessions that survive a restart |
| JWT_PUBLIC_KEY | Public key of the tokens. | no | wger | starts | settings/main.py:101 | no | settings/main.py:101 | `[{"where": "script", "at": "wger/core/management/commands/generate-jwt-keys.py:79", "how": "reference"}]` | JWT sign-in and the sync service |
| JWT_PRIVATE_KEY | Private key that signs the tokens. | yes | wger | starts | settings/main.py:102 | no | settings/main.py:102 | `[{"where": "script", "at": "wger/core/management/commands/generate-jwt-keys.py:78", "how": "reference"}]` | JWT sign-in and the sync service |
| POWERSYNC_URL_PATH | Path of the sync service under the site address. | no | wger | starts | settings/main.py:103 | no | settings/main.py:103 |  |  |
| POWERSYNC_URL | Address of the sync service, when it is not under the site address. | no | wger | starts | settings/main.py:104 | no | settings/main.py:104 |  |  |
| POWERSYNC_TOKEN_LIFETIME | Seconds a sync token lasts. | no | wger | starts | settings/main.py:105 | no | settings/main.py:105 |  |  |
| WGER_REQUEST_TIMEOUT | Seconds to wait for a remote server. | no | wger | starts, prepares | settings/main.py:106 | no | settings/main.py:106 |  |  |
| IDP_OIDC_PRIVATE_KEY | Signing key of the provider. | yes | wger | starts | settings/main.py:128 | no | settings/main.py:128 | `[{"where": "script", "at": "wger/core/management/commands/generate-oidc-key.py:66", "how": "reference"}]` | acting as an OpenID Connect provider |
| RECAPTCHA_PUBLIC_KEY | Site key of reCAPTCHA. | no | wger | starts | settings/main.py:132 | no | settings/main.py:132 |  | reCAPTCHA |
| RECAPTCHA_PRIVATE_KEY | Secret key of reCAPTCHA. | yes | wger | starts | settings/main.py:133 | no | settings/main.py:133 |  | reCAPTCHA |
| RECAPTCHA_REQUIRED_SCORE | Score a visitor needs. | no | wger | starts | settings/main.py:134 | no | settings/main.py:134 |  |  |
| TURNSTILE_SITE_KEY | Site key of Turnstile. | no | wger | starts | settings/main.py:137 | no | settings/main.py:137 |  | Turnstile |
| TURNSTILE_SECRET_KEY | Secret key of Turnstile. | yes | wger | starts | settings/main.py:138 | no | settings/main.py:138 |  | Turnstile |
| CAPTCHA_PROVIDER | recaptcha, turnstile or none. | no | wger | starts | settings/main.py:201 | no | settings/main.py:201 |  | captcha of the forms |
| USE_RECAPTCHA | Older switch of reCAPTCHA. | no | wger | starts | settings/main.py:203 | no | settings/main.py:203 |  |  |
| SITE_URL | Address of the site, used in emails and links. | no | wger | starts, prepares | settings/main.py:143 | no | settings/main.py:143 |  |  |
| DJANGO_MEDIA_ROOT | Folder of the uploaded files; the settings of the tests do not read it. | no | wger | starts, prepares | settings/main.py:147 | no | settings/main.py:147 | `[{"where": "ci", "at": ".github/workflows/ci.yml:24", "how": "literal"}]` |  |
| DJANGO_STATIC_ROOT | Folder of the collected static files. | no | wger | starts, prepares | settings/main.py:148 | no | settings/main.py:148 |  |  |
| MEDIA_URL | Address prefix of the uploaded files. | no | wger | starts | settings/main.py:151 | no | settings/main.py:151 |  |  |
| STATIC_URL | Address prefix of the static files. | no | wger | starts | settings/main.py:152 | no | settings/main.py:152 |  |  |
| LOGIN_REDIRECT_URL | Where the sign-in leads. | no | wger | starts | settings/main.py:154 | no | settings/main.py:154 |  |  |
| ENABLE_EMAIL | Turns on the mail server. | no | wger | starts | settings/main.py:167 | no | settings/main.py:167 |  | outgoing e-mail |
| EMAIL_HOST | Host of the mail server; needed with ENABLE_EMAIL. | no | wger | starts | settings/main.py:169 | no |  |  | outgoing e-mail |
| EMAIL_PORT | Port of the mail server; needed with ENABLE_EMAIL. | no | wger | starts | settings/main.py:170 | no |  |  | outgoing e-mail |
| EMAIL_HOST_USER | User of the mail server; needed with ENABLE_EMAIL. | no | wger | starts | settings/main.py:171 | no |  |  | outgoing e-mail |
| EMAIL_HOST_PASSWORD | Password of the mail server; needed with ENABLE_EMAIL. | yes | wger | starts | settings/main.py:172 | no |  |  | outgoing e-mail |
| EMAIL_USE_TLS | STARTTLS with the mail server. | no | wger | starts | settings/main.py:173 | no | settings/main.py:173 |  |  |
| EMAIL_USE_SSL | TLS with the mail server. | no | wger | starts | settings/main.py:174 | no | settings/main.py:174 |  |  |
| FROM_EMAIL | Sender of the messages. | no | wger | starts | settings/main.py:178 | no | settings/main.py:178 |  |  |
| ALLOW_GUEST_USERS | Allows guest accounts. | no | wger | starts | settings/main.py:184 | no | settings/main.py:184 |  | guest accounts |
| ALLOW_REGISTRATION | Allows registration. | no | wger | starts | settings/main.py:185 | no | settings/main.py:185 |  | registration |
| ALLOW_UPLOAD_VIDEOS | Allows the upload of exercise videos. | no | wger | starts | settings/main.py:186 | no | settings/main.py:186 |  |  |
| DOWNLOAD_INGREDIENTS_FROM | Where ingredient images come from. | no | wger | starts | settings/main.py:187 | no | settings/main.py:187 |  |  |
| EXERCISE_CACHE_TTL | Seconds an exercise stays cached. | no | wger | starts | settings/main.py:188 | no | settings/main.py:188 |  |  |
| MIN_ACCOUNT_AGE_TO_TRUST | Days before an account may contribute exercises. | no | wger | starts | settings/main.py:189 | no | settings/main.py:189 |  |  |
| SYNC_EXERCISES_CELERY | Schedules the exercise copy. | no | wger | starts | settings/main.py:190 | no | settings/main.py:190 |  | weekly copy of the exercises |
| SYNC_EXERCISE_IMAGES_CELERY | Schedules the image copy. | no | wger | starts | settings/main.py:191 | no | settings/main.py:191 |  | weekly copy of the exercise images |
| SYNC_EXERCISE_VIDEOS_CELERY | Schedules the video copy. | no | wger | starts | settings/main.py:192 | no | settings/main.py:192 |  | weekly copy of the exercise videos |
| SYNC_INGREDIENTS_CELERY | Schedules the ingredient copy. | no | wger | starts | settings/main.py:193 | no | settings/main.py:193 |  | monthly copy of the ingredients |
| SYNC_INGREDIENTS_DUMP_URL | Address of the ingredient dump. | no | wger | starts, prepares | settings/main.py:195 | no | settings/main.py:196 |  |  |
| SYNC_OFF_DAILY_DELTA_CELERY | Schedules the delta import. | no | wger | starts | settings/main.py:198 | no | settings/main.py:198 |  | daily import from Open Food Facts |
| EXPORT_INGREDIENTS_BULK_CELERY | Schedules the dump. | no | wger | starts | settings/main.py:199 | no | settings/main.py:199 |  | ingredient dump for other instances |
| USE_CELERY | Queues work and messages for a worker. | no | wger | starts | settings/main.py:204 | no | settings/main.py:204 |  | work in the background |
| CACHE_API_EXERCISES_CELERY | Schedules the warm-up. | no | wger | starts | settings/main.py:205 | no | settings/main.py:205 |  | weekly warm-up of the exercise cache |
| CACHE_API_EXERCISES_CELERY_FORCE_UPDATE | Makes the warm-up replace cached exercises. | no | wger | starts | settings/main.py:207 | no | settings/main.py:207 |  |  |
| WGER_SHOW_APP_STORE_LINKS | Shows the links to the app stores. | no | wger | starts | settings/main.py:216 | no | settings/main.py:216 |  |  |
| WGER_MAX_SESSION_LENGTH_HOURS | Longest workout session, in hours. | no | wger | starts | settings/main.py:217 | no | settings/main.py:217 |  |  |
| AUTH_PROXY_HEADER | Header with the user name. | no | wger | starts | settings/main.py:222 | no | settings/main.py:222 |  | sign-in through a proxy |
| AUTH_PROXY_TRUSTED_IPS | Addresses of the trusted proxy. | no | wger | starts | settings/main.py:223 | no | settings/main.py:223 |  | sign-in through a proxy |
| AUTH_PROXY_CREATE_UNKNOWN_USER | Creates the accounts the proxy names. | no | wger | starts | settings/main.py:224 | no | settings/main.py:224 |  |  |
| AUTH_PROXY_USER_EMAIL_HEADER | Header with the email address. | no | wger | starts | settings/main.py:225 | no | settings/main.py:225 |  |  |
| AUTH_PROXY_USER_NAME_HEADER | Header with the display name. | no | wger | starts | settings/main.py:226 | no | settings/main.py:226 |  |  |
| DJANGO_CACHE_BACKEND | Django's cache backend; memory of the process when unset. | no | wger | starts, prepares | settings/main.py:229, settings/main.py:232 | no | settings/settings_global.py:476 | `[{"where": "dockerfile", "at": "extras/docker/demo/Dockerfile:114", "how": "literal"}]` |  |
| DJANGO_CACHE_LOCATION | Address of the cache. | no | wger | starts | settings/main.py:233 | no | settings/main.py:233 |  |  |
| DJANGO_CACHE_TIMEOUT | Seconds a value stays cached. | no | wger | starts | settings/main.py:234 | no | settings/main.py:234 |  |  |
| DJANGO_CACHE_CLIENT_CLASS | Client class of the cache. | no | wger | starts | settings/main.py:235 | no | settings/main.py:235 |  |  |
| DJANGO_CACHE_CLIENT_PASSWORD | Password of the cache. | yes | wger | starts | settings/main.py:239, settings/main.py:240 | no |  |  |  |
| DJANGO_CACHE_CLIENT_SSL_KEYFILE | Path of the key for the cache connection. | no | wger | starts | settings/main.py:243, settings/main.py:244 | no |  |  |  |
| DJANGO_CACHE_CLIENT_SSL_CERTFILE | Path of the certificate for the cache connection. | no | wger | starts | settings/main.py:246, settings/main.py:247 | no |  |  |  |
| DJANGO_CACHE_CLIENT_SSL_CERT_REQS | How the certificate of the cache is checked. | no | wger | starts | settings/main.py:249, settings/main.py:250 | no |  |  |  |
| DJANGO_CACHE_CLIENT_SSL_CHECK_HOSTNAME | Whether the host name of the cache is checked. | no | wger | starts | settings/main.py:252, settings/main.py:254 | no |  |  |  |
| MFA_SUPPORTED_TYPES | Second factors a user can choose. | no | wger | starts | settings/main.py:268 | no | settings/main.py:269 |  |  |
| AXES_ENABLED | Turns on the lock-out. | no | wger | starts | settings/main.py:275 | no | settings/main.py:275 |  | lock-out after failed sign-ins |
| AXES_LOCKOUT_PARAMETERS | What a lock-out counts. | no | wger | starts | settings/main.py:276 | no | settings/main.py:276 |  |  |
| AXES_FAILURE_LIMIT | Failed sign-ins before a lock-out. | no | wger | starts | settings/main.py:277 | no | settings/main.py:277 |  |  |
| AXES_COOLOFF_TIME | Minutes a lock-out lasts. | no | wger | starts | settings/main.py:278 | no | settings/main.py:278 |  |  |
| AXES_HANDLER | Where the failures are kept. | no | wger | starts | settings/main.py:279 | no | settings/main.py:279 |  |  |
| AXES_IPWARE_PROXY_COUNT | Proxies in front of the site. | no | wger | starts | settings/main.py:280 | no | settings/main.py:280 |  |  |
| AXES_IPWARE_META_PRECEDENCE_ORDER | Headers read for the client address. | no | wger | starts | settings/main.py:282 | no | settings/main.py:282 |  |  |
| WGER_SOCIAL_PROVIDERS | Names of the enabled providers. | no | wger | starts | settings/main.py:288 | no | settings/main.py:288 |  | sign-in with external providers |
| REFRESH_TOKEN_LIFETIME | Hours a refresh token lasts. | no | wger | starts | settings/main.py:296 | no | settings/main.py:296 |  |  |
| ACCESS_TOKEN_LIFETIME | How long an access token lasts. | no | wger | starts | settings/main.py:297 | no | settings/main.py:297 |  |  |
| CSRF_TRUSTED_ORIGINS | Origins whose forms are accepted. | no | wger | starts | settings/main.py:310 | no | settings/main.py:311 |  |  |
| X_FORWARDED_PROTO_HEADER_SET | Says that the proxy sets the protocol header. | no | wger | starts | settings/main.py:314 | no | settings/main.py:314 |  |  |
| SECURE_PROXY_SSL_HEADER | Name of the protocol header. | no | wger | starts | settings/main.py:316 | no | settings/main.py:316 |  |  |
| USE_X_FORWARDED_HOST | Takes the host from the proxy header. | no | wger | starts | settings/main.py:323 | no | settings/main.py:323 |  |  |
| NUMBER_OF_PROXIES | Proxies counted by the API limits. | no | wger | starts | settings/main.py:325 | no | settings/main.py:325 |  |  |
| CELERY_BROKER | Address of the broker; start-flower has no default for it. | no | wger | starts | settings/main.py:330, extras/docker/production/celery/start-flower:6 | no | settings/main.py:330 |  |  |
| CELERY_BACKEND | Address of the result store. | no | wger | starts | settings/main.py:331 | no | settings/main.py:331 |  |  |
| CELERY_WORKER_CONCURRENCY | Tasks the worker runs at once. | no | wger | starts | extras/docker/production/celery/start-worker:8 | no | extras/docker/production/celery/start-worker:8 |  |  |
| CELERY_FLOWER_PASSWORD | Password of the Flower page; the script stops without it (nounset). | yes | wger | starts | extras/docker/production/celery/start-flower:6 | yes |  |  |  |
| EXPOSE_PROMETHEUS_METRICS | Adds the metrics route. | no | wger | starts | settings/main.py:336 | no | settings/main.py:336 |  | metrics |
| LOG_LEVEL_PYTHON | Level of the log. | no | wger | starts | settings/main.py:359 | no | settings/main.py:359 |  |  |
| DJANGO_STORAGES_DEFAULT_BACKEND | Storage of the uploaded files. | no | wger | starts | settings/main.py:371 | no | settings/main.py:372 |  |  |
| DJANGO_STORAGES_STATICFILES_BACKEND | Storage of the static files. | no | wger | starts, prepares | settings/main.py:378 | no | settings/main.py:379 |  |  |
| USE_S3_MEDIA_FILES | Keeps the uploaded files in S3. | no | wger | starts | settings/main.py:389 | no | settings/main.py:389 |  | uploaded files in an object store |
| USE_S3_STATIC_FILES | Keeps the static files in S3. | no | wger | starts, prepares | settings/main.py:390 | no | settings/main.py:390 |  | static files in an object store |
| AWS_ACCESS_KEY_ID | Key id of the object store; needed with S3. | yes | wger | starts | settings/main.py:392 | no |  |  | object store |
| AWS_SECRET_ACCESS_KEY | Secret key of the object store; needed with S3. | yes | wger | starts | settings/main.py:393 | no |  |  | object store |
| AWS_STORAGE_BUCKET_NAME | Bucket; needed with S3. | no | wger | starts | settings/main.py:394 | no |  |  | object store |
| AWS_S3_REGION_NAME | Region; needed with S3. | no | wger | starts | settings/main.py:395 | no |  |  | object store |
| AWS_S3_DOMAIN | Domain of the store; needed with S3. | no | wger | starts | settings/main.py:396 | no |  |  | object store |
| AWS_S3_ENDPOINT_URL | Address of the store. | no | wger | starts | settings/main.py:398 | no | settings/main.py:399 |  |  |
| AWS_S3_CUSTOM_DOMAIN | Domain from which the files are served. | no | wger | starts | settings/main.py:402 | no | settings/main.py:403 |  |  |
| AWS_DEFAULT_ACL | Access rule of the stored files. | no | wger | starts | settings/main.py:406 | no | settings/main.py:406 |  |  |
| S3_MEDIA_FILES_LOCATION | Folder of the uploaded files in the bucket. | no | wger | starts | settings/main.py:412 | no | settings/main.py:412 |  |  |
| USE_S3_URL_FOR_MEDIA | Serves the uploaded files from the store. | no | wger | starts | settings/main.py:415 | no | settings/main.py:415 |  |  |
| S3_STATIC_FILES_LOCATION | Folder of the static files in the bucket. | no | wger | starts | settings/main.py:422 | no | settings/main.py:422 |  |  |
| USE_S3_URL_FOR_STATIC | Serves the static files from the store. | no | wger | starts | settings/main.py:425 | no | settings/main.py:425 |  |  |
| APP_BUILD_COMMIT | Commit shown with the version. | no | wger | starts | wger/version.py:59 | no | wger/version.py:59 | `[{"where": "dockerfile", "at": "extras/docker/production/Dockerfile:80", "how": "reference"}]` |  |
| APP_BUILD_DATE | Build date shown with the version. | no | wger | starts | wger/version.py:67 | no |  | `[{"where": "dockerfile", "at": "extras/docker/production/Dockerfile:81", "how": "reference"}]` |  |
| BUILD_COMMIT | Build argument with the commit. | no | wger | builds, release | extras/docker/production/Dockerfile:76, extras/docker/production/Dockerfile:80 | no |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:114", "how": "variable"}]` |  |
| BUILD_DATE | Build argument with the date, also the tag of the base image. | no | wger | builds, release | extras/docker/production/Dockerfile:77, extras/docker/production/Dockerfile:81, .github/workflows/docker-base.yml:54 | no |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:113", "how": "reference"}, {"where": "ci", "at": ".github/workflows/docker-base.yml:41", "how": "literal"}]` |  |
| YARN_PROCESS_STATIC | Removed option: the start stops when it is True. | no | wger | starts | extras/docker/production/entrypoint.sh:10 | no |  |  |  |
| DJANGO_CLEAR_STATIC_FIRST | Empties the static folder first, unless False. | no | wger | starts, prepares | extras/docker/production/entrypoint.sh:26 | no | extras/docker/production/entrypoint.sh:29 |  |  |
| DJANGO_COLLECTSTATIC_ON_STARTUP | Collects the static files at start. | no | wger | starts, prepares | extras/docker/production/entrypoint.sh:32 | no | extras/docker/production/entrypoint.sh:32 |  |  |
| DJANGO_PERFORM_MIGRATIONS | Migrates the database at start. | no | wger | starts, prepares | extras/docker/production/entrypoint.sh:39 | no | extras/docker/production/entrypoint.sh:39 |  |  |
| SYNC_EXERCISES_ON_STARTUP | Copies the exercises at start. | no | wger | starts, prepares | extras/docker/production/entrypoint.sh:49 | no |  |  |  |
| DOWNLOAD_EXERCISE_IMAGES_ON_STARTUP | Copies the images at start. | no | wger | starts, prepares | extras/docker/production/entrypoint.sh:56 | no |  |  |  |
| DOWNLOAD_EXERCISE_VIDEOS_ON_STARTUP | Copies the videos at start. | no | wger | starts, prepares | extras/docker/production/entrypoint.sh:63 | no |  |  |  |
| LOAD_ONLINE_FIXTURES_ON_STARTUP | Loads the initial ingredients at start. | no | wger | starts, prepares | extras/docker/production/entrypoint.sh:70 | no |  |  |  |
| SYNC_INGREDIENTS_ON_STARTUP | Removed option: the start stops when it is True. | no | wger | starts | extras/docker/production/entrypoint.sh:77 | no |  |  |  |
| WGER_PORT | Port of the web server. | no | wger | starts | extras/docker/production/entrypoint.sh:88 | no | extras/docker/production/entrypoint.sh:88 |  |  |
| WGER_USE_GUNICORN | Serves with gunicorn when True, else with Django's server. | no | wger | starts | extras/docker/production/entrypoint.sh:89 | no | extras/docker/production/entrypoint.sh:93 |  |  |
| MONGO_INITDB_ROOT_USERNAME | User of the temporary MongoDB. | no |  | prepares | extras/open-food-facts/docker-compose.yml:9 | no |  | `[{"where": "compose", "at": "extras/open-food-facts/docker-compose.yml:9", "how": "literal"}]` |  |
| MONGO_INITDB_ROOT_PASSWORD | Password of the temporary MongoDB. | yes |  | prepares | extras/open-food-facts/docker-compose.yml:10 | no |  | `[{"where": "compose", "at": "extras/open-food-facts/docker-compose.yml:10", "how": "literal"}]` |  |
| ME_CONFIG_MONGODB_ADMINUSERNAME | User with which Mongo Express reads the database. | no |  | prepares | extras/open-food-facts/docker-compose.yml:18 | no |  | `[{"where": "compose", "at": "extras/open-food-facts/docker-compose.yml:18", "how": "literal"}]` |  |
| ME_CONFIG_MONGODB_ADMINPASSWORD | Password with which Mongo Express reads the database. | yes |  | prepares | extras/open-food-facts/docker-compose.yml:19 | no |  | `[{"where": "compose", "at": "extras/open-food-facts/docker-compose.yml:19", "how": "literal"}]` |  |
| ME_CONFIG_MONGODB_URL | Address of the database for Mongo Express, with a password in it. | yes |  | prepares | extras/open-food-facts/docker-compose.yml:20 | no |  | `[{"where": "compose", "at": "extras/open-food-facts/docker-compose.yml:20", "how": "literal"}]` |  |
| DOCKERHUB_USERNAME | User of the image registry. | yes |  | release | .github/workflows/docker.yml:96, .github/workflows/docker-base.yml:37, .github/workflows/docker-demo.yml:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:96", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Token of the image registry. | yes |  | release | .github/workflows/docker.yml:97, .github/workflows/docker-base.yml:38, .github/workflows/docker-demo.yml:40 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:97", "how": "secret"}]` |  |
| REGISTRY_REPO | Repository of the images in the registry. | no |  | release | .github/workflows/docker.yml:11, .github/workflows/docker-base.yml:53, .github/workflows/docker-demo.yml:49 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:11", "how": "variable"}]` |  |
| GITHUB_TOKEN | Token for the coverage report, the Markdown lint and the contributor script, which asks for one when it is missing. | yes | wger | release | extras/authors/generate_authors_api.py:57, .github/workflows/ci.yml:76, .github/workflows/linter.yml:39 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:76", "how": "secret"}, {"where": "ci", "at": ".github/workflows/linter.yml:39", "how": "secret"}]` |  |
| WGER_MCP_BASE_URL | Address of the instance the editor's MCP server talks to. | no |  | debug | .mcp.json:11 | no | .mcp.json:11 |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wger | Login | form | <form method="post" | The administrator that the bootstrap creates in an empty database. | wger/core/templates/account/login.html:31 | settings/settings_global.py:198 | `{"from": "seed", "env": [], "at": "wger/tasks.py:286", "user": "admin", "documented_in": "wger/tasks.py:273"}` | starts of wger, Sign-in with name and password, Gym member creation, Reference data editing |  |
| wger | Login | form | user.WgerLoginView.as_view() | The accounts of the test fixtures: admin, test, trainers, managers and members. | wger/core/urls.py:70 | settings/settings_global.py:198 | `{"from": "fixture", "env": [], "at": "wger/core/fixtures/test-user-data.json:6", "user": "admin"}` | tests of wger |  |
| wger | Register | form | core:user:registration | A person registers, when registration is allowed. | wger/core/templates/account/signup.html:12 | settings/settings_global.py:287 | `{"from": "registration", "env": [], "at": "wger/core/account_adapter.py:70"}` | Registration of an account, Routine editing, Nutrition planning |  |
| wger | Login | external provider | provider_login_url | An account of a provider that the operator enabled. | wger/core/templates/user/social_login.html:5 | settings/main.py:292 | `{"from": "external", "env": [], "at": "settings/main.py:288"}` | Sign-in with a social provider | Social login provider |
| wger | Login | external provider | request.META.get(header_key) | The user named by a trusted proxy. | wger/core/middleware.py:110 | wger/core/middleware.py:140 | `{"from": "external", "env": [], "at": "wger/core/backends.py:57"}` | Sign-in through an authentication proxy | Authentication proxy |
| wger |  | api key | TimezoneTokenAuthentication | The permanent API key a user creates on the API access page. | settings/settings_global.py:531 | wger/utils/timezone_auth.py:52 | `{"from": "registration", "env": [], "at": "wger/utils/api_token.py:49"}` | API key creation |  |
| wger |  | token | HeadlessJWTAuthentication | The headless JWT of the mobile app, from the sign-in API of allauth or from a long-lived refresh token. | settings/settings_global.py:532 | wger/utils/headless_auth.py:49 | `{"from": "registration", "env": [], "at": "wger/utils/headless_long_lived.py:75"}` | Sign-in hand-over to the mobile app, Sync token for an app |  |
| wger |  | token | OidcTokenAuthentication | The access token a user grants to an application, with a scope to read or write. | settings/settings_global.py:536 | wger/utils/oidc_auth.py:85 | `{"from": "registration", "env": ["IDP_OIDC_PRIVATE_KEY"], "at": "wger/core/templates/idp/oidc/authorization_form.html:27"}` | Access grant to an application |  |
| wger |  | token | TimezoneJWTAuthentication | The older simple JWT: the routes only refresh and verify a token, none of them gives the first one. | settings/settings_global.py:537 | wger/utils/timezone_auth.py:56 | `{"from": "none", "env": [], "at": "wger/urls.py:331"}` |  |  |
| wger | Celery monitor | basic | --basic_auth | The fixed user of the Flower page, with the password of the variable. | extras/docker/production/celery/start-flower:6 | extras/docker/production/celery/start-flower:6 | `{"from": "seed", "env": ["CELERY_FLOWER_PASSWORD"], "at": "extras/docker/production/celery/start-flower:6", "user": "wger"}` |  |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| which API routes each React page and each screen of the mobile app calls | their code is in other repositories (wger-project/react, wger-project/flutter); here only the page that mounts the bundle and the routes exist |
| the production system as a whole: web, worker, scheduler, Postgres, Redis, PowerSync and reverse proxy together | the compose files and the environment files are in the repository wger-project/docker |
| the sync rules of PowerSync, that is which tables reach a device | they are in the repository wger-project/docker |
| the daily weight reminder of the demo image | extras/docker/demo/crontab:5 runs email-weight-reminders, but the command is email-weight-reminder: no command has that name |
| who runs send-mass-emails | no schedule of the repository starts it; the demo crontab does not name it |
| whether the cron daemon of the demo image runs | the Dockerfile installs cron and the crontab, but CMD starts only Apache |
| the update of the daily calories from the calculator page | nutrition.js:101 posts form data to /api/v2/userprofile/, while the API accepts only JSON (settings/settings_global.py:526): by reading, the request is refused, so no arrow is drawn |
| the external sign-in after the redirect, the token endpoint of the provider, two-factor and passkey sign-in | they happen inside allauth, whose routes are included but not declared here |
| which social providers exist | WGER_SOCIAL_PROVIDERS is empty by default and is set outside the repository |
| .mcp.json starts the program wger-mcp | it is a tool of the developer's editor, fetched by uvx, not a part of this repository |
| wger/*/tests and the test fixtures are not nodes of their own | test code; they belong to the folders of the parts |
| AGENTS.md, AUTHORS.md, CHANGELOG.md, SECURITY.md, README.md and LICENSE.txt have no node | documentation |

### Of the graph

| what | class |
| --- | --- |
| pyproject.toml and package.json at the root both declare the name wger: the Python module keeps it, the npm module has a null name and is named by its root, a dot | duplicate_module_name |
| every route of wger/urls.py lines 272 to 296 is inside i18n_patterns: at run time its path begins with a language code (/en/user/login); the paths here are written without it | route_prefix |
| the path of a web route is split over two or three urls.py files (include with a namespace) and that of an API route over register, the DefaultRouter and the path api/v2/: the cited line holds only the last piece, given in literal | nested_include |
| list, create, retrieve, update, partial_update and destroy of a viewset have no line of their own: their routes come from the class of the viewset. The DefaultRouter also answers the same paths with a format suffix, which are not listed | generated_route |
| the routes of allauth (account, headless, identity provider), of django_prometheus and of i18n are mounted whole: only the mount is listed | library_route |
| 27 routes mount the React bundle of @wger-project/react-components and the Flutter app calls the same API: both live in other repositories, so almost every API route has no caller here (6 routes of /api/v2 have one) | external_frontend |
| the forms of the class views post to the path of the page (form.helper.form_action = self.request.path, wger/utils/generic_views.py:204 and 268): the POST routes of about 45 add, edit and delete views have no caller line of their own | form_posts_to_itself |
| redirects after a form or a view (reverse with a route name, about 59 occurrences in the views and models) are not listed as callers | redirects_not_listed |
| a caller names a route by its name ({% url %} or reverse), never by its path; the join goes through the namespaces of the urls.py files | reverse_by_name |
| the synchronisation calls the API of another instance (WGER_INSTANCE, https://wger.de) that this same code serves: the calls are in external_calls with the path of the local route | same_api_remote |
| nutrition.js:101 sends form data to POST /api/v2/userprofile/, while DEFAULT_PARSER_CLASSES accepts only JSON (settings/settings_global.py:526) and the view sets no parser: by reading, the call is refused | content_type |
| extras/docker/demo/crontab:5 runs email-weight-reminders, a command that does not exist (email-weight-reminder does) | broken_schedule |
| the five crontab rows of the demo image are declared, but its CMD starts only Apache (extras/docker/demo/Dockerfile:138): whether a cron daemon runs is not established | schedule_not_proved |
| send-mass-emails, evaluate_all_users_trophies_task, recalculate_all_statistics_task, update_user_statistics_task and fetch_all_ingredient_images_task have no caller and no schedule in the repository | unscheduled |
| the invoke task start of wger/tasks.py:58 is not in the collection of make_program (wger/tasks.py:307): wger start is not a command | not_registered |
| the demo image sets MEDIA_ROOT and STATIC_ROOT, while the settings read DJANGO_MEDIA_ROOT and DJANGO_STATIC_ROOT; ci.yml sets DJANGO_MEDIA_ROOT, which settings/ci.py does not read | unused_variable |
| pymongo, needed by the import from MongoDB, is in no manifest (import-off-products.py:83 imports it only there); the sass compiler is installed globally by the Dockerfiles, not by package.json | undeclared_dependency |
| React is not a direct dependency: it comes with the development dependency @wger-project/react-components (package.json:19, resolved in package-lock.json:2914), whose prebuilt bundle is loaded by wger/core/templates/template.html:54; no React source is in the repository | prebuilt_bundle |
| no model sets db_table: the names of the tables are Django's convention (application and model); tables of installed applications (allauth, axes, actstream, easy_thumbnails, simple_history) are listed only where the code reads or writes them | table_not_declared |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| wger | no browser test drives the site | the tests use Django's test client; there is no Selenium, Playwright or Cypress in the manifests | no_ui_tests |
| wger | uv run ruff check --output-format=github and ruff format --check (.github/workflows/ruff.yml:34 and 37), ruff check --fix --exit-zero and ruff format (formatter.yml:36 and 39), uv sync --only-group dev for them, makemigrations --check --dry-run and coverage lcov (ci.yml:58 and 65), docker buildx imagetools (docker.yml:176 and 181), makemessages (AGENTS.md:93), uv run generate_authors_api.py (extras/authors/README.md:17), filter-fixtures.py and dumpdata (extras/open-food-facts/README.md:47 to 49) | lint, format, migration check, coverage report, release and maintenance | other_kind |
| wger | the port of the Flower page | start-flower names none and no file of the project does; the default of the tool applies | port_not_declared |
| wger | default secret key and token key refused in production, settings/main.py:43 to 48, with the digests of the shipped key pair at lines 51 and 52 | known default values are written in the code to be recognised | secret_in_source |
| wger | default of PS_STORAGE_PG_URI, settings/main.py:78 | an address with a password is written as the default; it was not read | secret_in_source |
| wger | Django secret key and JWT key pair of the tests, settings/ci.py:65, 74 and 104 | fixed keys for the tests | secret_in_source |
| wger | Django secret key and database password of local development, settings/local_dev.py:16 and 104 | fixed values for local use | secret_in_source |
| wger | password of the default administrator, wger/tasks.py:112 and 273 | printed by the command and written in its documentation | secret_in_source |
| wger | address of MongoDB with a password, wger/nutrition/management/commands/import-off-products.py:88 | fixed values of the import kit | secret_in_source |
|  | passwords of MongoDB and Mongo Express, extras/open-food-facts/docker-compose.yml:10, 19 and 20, and extras/open-food-facts/README.md:27 and 34 | fixed values of the import kit | secret_in_source |
| wger | password of the test accounts, wger/core/tests/base_testcase.py:206 | fixed value of the tests | secret_in_source |
|  | the compose files and the environment file that start the whole production system (Postgres, Redis, worker, scheduler, PowerSync, reverse proxy) | they are in the repository wger-project/docker (README.md:46 and 48, extras/docker/production/README.md:13) | outside_repository |
| wger | .claude/launch.json, which AGENTS.md:24 says starts wger-dev | the file is not tracked | outside_repository |
| wger | client id and secret of the social providers | the settings only name the providers; the application of each one is stored in the database by the operator | outside_repository |
| wger | captcha, object store, mail server and social sign-in need real accounts | keys of third parties; all these features are off by default | external_account_required |
| wger | whether the administrator of the fixture can sign in with a local start on settings.local_dev | wger bootstrap creates it, but the local start of settings/README.md names neither the bootstrap nor the installation; settings/local_dev.py:112 puts the SQLite file in the folder db, which is not tracked | not_established |
| wger | guest access is not among the logins | no method of the list fits it: with ALLOW_GUEST_USERS the first visit of /dashboard creates and signs in a temporary account without any credential (wger/utils/middleware.py:69), so the signed-in pages can be explored without a form | not_established |
| wger | where the first simple JWT comes from | the repository mounts only its refresh and verify routes | not_established |
| wger | wger start | the task exists at wger/tasks.py:58 but make_program does not register it (wger/tasks.py:308), so it is not a command | not_established |
