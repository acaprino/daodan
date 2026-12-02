# linkding (`linkding`)

Written by `python tests/references/case_pages.py` from the references in `examples/linkding/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/sissbruecker/linkding |
| commit | 27b7303baf41bb28babc610ac8eaa486e1ddfab5 |
| licence | MIT |
| why | Self-hosted Django bookmark manager with uWSGI, Huey background worker, esbuild/Lit/Turbo frontend assets, SQLite/PostgreSQL storage, and an Astro/Starlight documentation site. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 65 |
| flows | 26 |
| flow steps | 153 |
| modules | 3 |
| entry points | 156 |
| routes joined to callers | 70 |
| external calls | 16 |
| stores | 19 |
| declared commands | 66 |
| proposed commands | 4 |
| environment variables | 66 |
| of which secret | 5 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linkding | altro |  |  |  | Self-hosted Django bookmark manager with a server-rendered Turbo/Lit web interface, REST API, RSS feeds, Huey background worker, Django admin, and an Astro/Starlight documentation site. | . | `[{"at": "pyproject.toml:2", "has": "name = \"linkding\""}, {"at": "README.md:11", "has": "linkding is a bookmark manager"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | linkding | Browser | Django web application served by uWSGI (or manage.py runserver in development) with esbuild-bundled Lit web components and Hotwired Turbo. | bookmarks/views, bookmarks/templates, bookmarks/frontend, bookmarks/styles, bookmarks/static, bookmarks/templatetags, bookmarks/forms.py, bookmarks/widgets.py, bookmarks/validators.py, bookmarks/utils.py, bookmarks/type_defs.py, bookmarks/context_processors.py, bookmarks/middlewares.py, bookmarks/urls.py, bookmarks/wsgi.py, bookmarks/apps.py, bookmarks/services, bookmarks/management, manage.py, uwsgi.ini, package.json, package-lock.json, pyproject.toml, uv.lock, version.txt | `[{"at": "bookmarks/wsgi.py:13", "has": "application = get_wsgi_application()"}, {"at": "uwsgi.ini:2", "has": "module = bookmarks.wsgi:application"}]` |  |  |  |  |  |  |
| REST API | servizio o API |  | linkding |  | Django REST Framework JSON API for bookmarks, assets, tags, bundles, and user profile, with API token or session authentication and optional CORS. | bookmarks/api, bookmarks/middlewares.py::CorsMiddleware | `[{"at": "bookmarks/urls.py:92", "has": "path(\"api/\", include(api_routes.default_router.urls))"}, {"at": "bookmarks/settings/base.py:145", "has": "REST_FRAMEWORK = {"}]` |  |  |  |  |  |  |
| RSS feeds | servizio o API |  | linkding |  | Django syndication RSS feeds exposing a user's all, unread, or shared bookmarks via a per-user feed token, plus publicly shared bookmarks. | bookmarks/feeds.py | `[{"at": "bookmarks/urls.py:102", "has": "feeds.AllBookmarksFeed()"}, {"at": "bookmarks/feeds.py:35", "has": "class BaseBookmarksFeed(Feed):"}]` | GET /feeds/<feed_key>/all, GET /feeds/<feed_key>/unread, GET /feeds/<feed_key>/shared, GET /feeds/shared |  |  |  |  |  |
| Background worker | coda |  | linkding |  | Huey background consumer running under supervisord (or manage.py run_huey) to capture HTML snapshots, Wayback Machine archives, favicons, preview images, and metadata refreshes. | bookmarks/tasks.py, bookmarks/services/tasks.py, supervisord-tasks.conf, supervisord-all.conf | `[{"at": "supervisord-tasks.conf:9", "has": "command=python manage.py run_huey -f"}, {"at": "bookmarks/tasks.py:3", "has": "import bookmarks.services.tasks"}]` |  |  |  |  |  |  |
| Admin panel | applicazione |  | linkding | Browser | Customized Django Admin site for managing users, profiles, bookmarks, assets, tags, bundles, tokens, toasts, and inspecting queued Huey background tasks. | bookmarks/admin.py, bookmarks/templates/admin/background_tasks.html | `[{"at": "bookmarks/urls.py:150", "has": "path(\"admin/\", linkding_admin_site.urls)"}, {"at": "bookmarks/admin.py:77", "has": "class LinkdingAdminSite(AdminSite):"}]` | GET /admin/, GET /admin/tasks/ |  |  |  |  |  |
| Database | database |  | linkding | SQLite, Postgres | Relational schema managed by Django migrations, stored in SQLite (data/db.sqlite3, with optional compiled ICU collation extension) by default or in PostgreSQL when LD_DB_ENGINE=postgres. | bookmarks/models.py, bookmarks/migrations, bookmarks/settings/base.py, bookmarks/signals.py, bookmarks/queries.py | `[{"at": "bookmarks/settings/base.py:293", "has": "DATABASES = {\"default\": default_database}"}, {"at": "bookmarks/signals.py:7", "has": "def extend_sqlite("}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | linkding | Browser | Standalone Astro and Starlight documentation website for linkding (published separately at linkding.link). | docs | `[{"at": "docs/package.json:2", "has": "\"name\": \"linkding-docs\""}, {"at": "docs/astro.config.mjs:8", "has": "starlight({"}]` |  |  |  |  |  |  |
| Deployment and CI | altro |  | linkding |  | Container build definitions (Debian and Alpine, base and plus variants), bootstrap scripts, developer tooling, test suites, and GitHub Actions CI/release workflows. | docker, docker-compose.yml, bootstrap.sh, install-linkding.sh, Makefile, scripts, .github, .devcontainer, .env.sample, pytest.ini, .coveragerc, bookmarks/tests, bookmarks/tests_e2e | `[{"at": "docker/default.Dockerfile:51", "has": "AS linkding"}, {"at": ".github/workflows/main.yaml:1", "has": "name: linkding CI"}]` |  |  |  |  |  |  |
| Bookmarks page | schermata |  | Web app | Browser | Active, archived, and shared bookmark list screens with search autocomplete, saved search preferences, bundle sidebar, tag cloud, bulk edit bar, and Turbo-frame bookmark details modal. | bookmarks/views/bookmarks.py::index, bookmarks/views/bookmarks.py::archived, bookmarks/views/bookmarks.py::shared, bookmarks/views/contexts.py, bookmarks/templates/bookmarks/bookmark_page.html, bookmarks/templates/bookmarks/bookmark_list.html, bookmarks/templates/bookmarks/bulk_edit_bar.html, bookmarks/templates/bookmarks/bundle_section.html, bookmarks/templates/bookmarks/empty_bookmarks.html, bookmarks/templates/bookmarks/search.html, bookmarks/templates/bookmarks/tag_cloud.html, bookmarks/templates/bookmarks/tag_section.html, bookmarks/templates/bookmarks/user_section.html, bookmarks/templates/bookmarks/details, bookmarks/frontend/components/bookmark-page.js, bookmarks/frontend/components/details-modal.js, bookmarks/frontend/components/search-autocomplete.js, bookmarks/frontend/components/filter-drawer.js, bookmarks/frontend/api.js, bookmarks/frontend/utils/tag-cache.js | `[{"at": "bookmarks/urls.py:25", "has": "path(\"bookmarks\", bookmarks_views.index"}, {"at": "bookmarks/templates/bookmarks/bookmark_page.html:9", "has": "bookmark_list.list_title"}]` | GET /bookmarks, POST /bookmarks, GET /bookmarks/archived, POST /bookmarks/archived, GET /bookmarks/shared, POST /bookmarks/shared |  |  |  |  |  |
| Bookmark form | schermata |  | Web app | Browser | Screens for creating and editing a bookmark with live URL duplicate check, automatic website title/description scraping, auto-tag preview, tag autocomplete, and bookmarklet auto-close. | bookmarks/views/bookmarks.py::new, bookmarks/views/bookmarks.py::edit, bookmarks/views/bookmarks.py::close, bookmarks/templates/bookmarks/new.html, bookmarks/templates/bookmarks/edit.html, bookmarks/templates/bookmarks/form.html, bookmarks/templates/bookmarks/close.html, bookmarks/forms.py::BookmarkForm, bookmarks/frontend/components/tag-autocomplete.js | `[{"at": "bookmarks/urls.py:41", "has": "path(\"bookmarks/new\", bookmarks_views.new"}, {"at": "bookmarks/templates/bookmarks/new.html:9", "has": "New bookmark"}]` | GET /bookmarks/new, POST /bookmarks/new, GET /bookmarks/<int:bookmark_id>/edit, POST /bookmarks/<int:bookmark_id>/edit, GET /bookmarks/close |  |  |  |  |  |
| Reader view | schermata |  | Web app | Browser | Sandboxed reader-mode screen that parses a saved HTML snapshot in the browser using vendored Mozilla Readability. | bookmarks/views/assets.py::read, bookmarks/templates/bookmarks/read.html, bookmarks/static/vendor/Readability.js | `[{"at": "bookmarks/urls.py:53", "has": "\"assets/<int:asset_id>/read\""}, {"at": "bookmarks/templates/bookmarks/read.html:7", "has": "<title>Reader view</title>"}]` | GET /assets/<int:asset_id>/read |  |  |  |  |  |
| Tags page | schermata |  | Web app | Browser | Tag listing, search, creation, rename, deletion, and multi-tag merge screens using Turbo frames and modals. | bookmarks/views/tags.py, bookmarks/templates/tags, bookmarks/forms.py::TagForm, bookmarks/forms.py::TagMergeForm | `[{"at": "bookmarks/urls.py:64", "has": "path(\"tags\", tags_views.tags_index"}, {"at": "bookmarks/templates/tags/index.html:11", "has": "<h1 id=\"main-heading\">Tags</h1>"}]` | GET /tags, POST /tags, GET /tags/new, POST /tags/new, GET /tags/<int:tag_id>/edit, POST /tags/<int:tag_id>/edit, GET /tags/merge, POST /tags/merge |  |  |  |  |  |
| Bundles page | schermata |  | Web app | Browser | Saved-filter bundle listing, reordering, deletion, creation, editing, and live Turbo-frame bookmark preview screens. | bookmarks/views/bundles.py, bookmarks/templates/bundles, bookmarks/forms.py::BookmarkBundleForm | `[{"at": "bookmarks/urls.py:58", "has": "path(\"bundles\", bundles_views.index"}, {"at": "bookmarks/templates/bundles/index.html:9", "has": "<h1 id=\"main-heading\">Bundles</h1>"}]` | GET /bundles, POST /bundles/action, GET /bundles/new, POST /bundles/new, GET /bundles/<int:bundle_id>/edit, POST /bundles/<int:bundle_id>/edit, GET /bundles/preview, POST /bundles/preview |  |  |  |  |  |
| General settings | schermata |  | Web app | Browser | User profile preferences, custom CSS, auto-tagging rules, superuser global settings, Netscape HTML import/export, favicon/snapshot bulk triggers, and version info screen. | bookmarks/views/settings.py::general, bookmarks/views/settings.py::update, bookmarks/views/settings.py::bookmark_import, bookmarks/views/settings.py::bookmark_export, bookmarks/views/settings.py::get_version_info, bookmarks/templates/settings/general.html, bookmarks/forms.py::UserProfileForm, bookmarks/forms.py::GlobalSettingsForm | `[{"at": "bookmarks/urls.py:70", "has": "path(\"settings/general\", settings_views.general"}, {"at": "bookmarks/templates/settings/general.html:8", "has": "<h1 id=\"main-heading\">Settings</h1>"}]` | GET /settings, GET /settings/general, POST /settings/update, POST /settings/import, GET /settings/export |  |  |  |  |  |
| Integrations settings | schermata |  | Web app | Browser | Integrations screen offering bookmarklets, browser extension links, API token creation/deletion, and private/public RSS feed URLs. | bookmarks/views/settings.py::integrations, bookmarks/views/settings.py::create_api_token, bookmarks/views/settings.py::delete_api_token, bookmarks/templates/settings/integrations.html, bookmarks/templates/settings/create_api_token_modal.html, bookmarks/templates/settings/bookmarklet.js, bookmarks/templates/settings/bookmarklet_clientside.js | `[{"at": "bookmarks/urls.py:74", "has": "settings_views.integrations"}, {"at": "bookmarks/templates/settings/integrations.html:7", "has": "<h1 id=\"main-heading\">Integrations</h1>"}]` | GET /settings/integrations, GET /settings/integrations/create-api-token, POST /settings/integrations/create-api-token, POST /settings/integrations/delete-api-token |  |  |  |  |  |
| Sign-in and password screens | schermata |  | Web app | Browser | Credential sign-in page (with optional OIDC login button), sign-out endpoint, and password change screens. | bookmarks/views/auth.py, bookmarks/templates/registration | `[{"at": "bookmarks/urls.py:132", "has": "\"login/\""}, {"at": "bookmarks/templates/registration/login.html:9", "has": "<h1 id=\"main-heading\">Login</h1>"}]` | GET /login/, POST /login/, POST /logout/, GET /change-password/, POST /change-password/, GET /password-change-done/ |  |  |  |  |  |
| Bookmark action routes | servizio o API |  | Web app |  | POST handlers for single-item and bulk bookmark mutations (archive, delete, tag, unread, share, upload/remove asset, snapshot, state update) returning Turbo streams or redirects, plus toast dismissal. | bookmarks/views/bookmarks.py::index_action, bookmarks/views/bookmarks.py::archived_action, bookmarks/views/bookmarks.py::shared_action, bookmarks/views/bookmarks.py::handle_action, bookmarks/views/toasts.py::acknowledge | `[{"at": "bookmarks/urls.py:27", "has": "\"bookmarks/action\", bookmarks_views.index_action"}, {"at": "bookmarks/views/bookmarks.py:361", "has": "def handle_action("}]` | POST /bookmarks/action, POST /bookmarks/archived/action, POST /bookmarks/shared/action, POST /toasts/acknowledge |  |  |  |  |  |
| Asset download route | servizio o API |  | Web app |  | Streams stored bookmark snapshot and uploaded asset files inline with Content-Security-Policy sandboxing. | bookmarks/views/assets.py::view, bookmarks/services/assets.py | `[{"at": "bookmarks/urls.py:48", "has": "\"assets/<int:asset_id>\""}, {"at": "bookmarks/views/assets.py:8", "has": "def view(request, asset_id: int):"}]` | GET /assets/<int:asset_id> |  |  |  |  |  |
| Utility and PWA routes | servizio o API |  | Web app |  | Root landing redirect, database health check, PWA web manifest, user custom CSS stylesheet, OpenSearch descriptor, and debug-only SSE live reload endpoint. | bookmarks/views/root.py, bookmarks/views/health.py, bookmarks/views/manifest.py, bookmarks/views/custom_css.py, bookmarks/views/opensearch.py, bookmarks/views/reload.py, bookmarks/static/live-reload.js | `[{"at": "bookmarks/urls.py:111", "has": "path(\"health\", health_view"}, {"at": "bookmarks/urls.py:124", "has": "path(\"live_reload\", reload.live_reload"}]` | GET /, GET /health, GET /manifest.json, GET /custom_css, GET /opensearch.xml, GET /live_reload |  |  |  |  |  |
| Authentication and access control | autenticazione |  | Web app |  | Django session auth, optional OIDC backend (mozilla-django-oidc), optional auth-proxy RemoteUser middleware, API Token/Bearer auth, and per-object read/write access checks. | bookmarks/middlewares.py::CustomRemoteUserMiddleware, bookmarks/middlewares.py::LinkdingMiddleware, bookmarks/views/access.py, bookmarks/api/auth.py, bookmarks/utils.py::generate_username | `[{"at": "bookmarks/settings/base.py:215", "has": "mozilla_django_oidc.auth.OIDCAuthenticationBackend"}, {"at": "bookmarks/middlewares.py:15", "has": "class CustomRemoteUserMiddleware"}]` | GET /oidc/authenticate/, GET /oidc/callback/, POST /oidc/logout/ |  |  |  |  |  |
| Bookmark and asset services | funzionalità |  | Web app |  | Domain service layer for bookmark CRUD, auto-tagging, search query parsing, Netscape HTML import/export, SSRF-guarded HTTP fetching, website scraping, and snapshot creation. | bookmarks/services/bookmarks.py, bookmarks/services/tags.py, bookmarks/services/bundles.py, bookmarks/services/auto_tagging.py, bookmarks/services/importer.py, bookmarks/services/exporter.py, bookmarks/services/parser.py, bookmarks/services/http_client.py, bookmarks/services/website_loader.py, bookmarks/services/favicon_loader.py, bookmarks/services/preview_image_loader.py, bookmarks/services/singlefile.py, bookmarks/services/monolith.py, bookmarks/services/wayback.py, bookmarks/services/search_query_parser.py | `[{"at": "bookmarks/services/bookmarks.py:12", "has": "def create_bookmark("}, {"at": "bookmarks/services/http_client.py:184", "has": "def create_guarded_connection("}]` |  |  |  |  |  |  |
| Management CLI | funzionalità |  | Web app |  | Custom Django management commands for secret key generation, initial/ensured superuser creation, SQLite WAL activation, legacy task migration, Netscape HTML import, and SQLite/full ZIP backups. | bookmarks/management/commands | `[{"at": "bookmarks/management/commands/create_initial_superuser.py:10", "has": "class Command(BaseCommand):"}, {"at": "bookmarks/management/commands/full_backup.py:9", "has": "class Command(BaseCommand):"}]` |  |  |  |  |  |  |
| Asset storage | filesystem |  | Web app |  | Folder data/assets holding gzipped HTML/PDF snapshots and user-uploaded bookmark attachment files. | bookmarks/settings/base.py::LD_ASSET_FOLDER, store:files/data/assets | `[{"at": "bookmarks/settings/base.py:323", "has": "LD_ASSET_FOLDER = os.path.join(BASE_DIR, \"data\", \"assets\")"}, {"at": "bookmarks/services/assets.py:67", "has": "settings.LD_ASSET_FOLDER"}]` |  |  |  |  |  |  |
| Favicon storage | filesystem |  | Web app |  | Folder data/favicons caching downloaded website favicon images served under /static. | bookmarks/settings/base.py::LD_FAVICON_FOLDER, store:files/data/favicons | `[{"at": "bookmarks/settings/base.py:302", "has": "LD_FAVICON_FOLDER = os.path.join(BASE_DIR, \"data\", \"favicons\")"}, {"at": "uwsgi.ini:6", "has": "static-map = /static=data/favicons"}]` |  |  |  |  |  |  |
| Preview image storage | filesystem |  | Web app |  | Folder data/previews caching downloaded Open Graph preview images served under /static. | bookmarks/settings/base.py::LD_PREVIEW_FOLDER, store:files/data/previews | `[{"at": "bookmarks/settings/base.py:311", "has": "LD_PREVIEW_FOLDER = os.path.join(BASE_DIR, \"data\", \"previews\")"}, {"at": "uwsgi.ini:7", "has": "static-map = /static=data/previews"}]` |  |  |  |  |  |  |
| Secret key file | filesystem |  | Web app |  | File data/secretkey.txt generated on container bootstrap and read by production settings as Django SECRET_KEY. | bookmarks/management/commands/generate_secret_key.py, bookmarks/settings/prod.py, store:files/data/secretkey.txt | `[{"at": "bookmarks/management/commands/generate_secret_key.py:14", "has": "os.path.join(\"data\", \"secretkey.txt\")"}, {"at": "bookmarks/settings/prod.py:19", "has": "\"data\", \"secretkey.txt\""}]` |  |  |  |  |  |  |
| Static files | filesystem |  | Web app |  | Compiled JS/CSS bundles (bundle.js, theme-light.css, theme-dark.css), icons, robots.txt, and Readability.js collected into static/ and served by uWSGI with a sandbox CSP header. | bookmarks/static, uwsgi.ini | `[{"at": "uwsgi.ini:5", "has": "static-map = /static=static"}, {"at": "bookmarks/settings/base.py:142", "has": "STATIC_ROOT = os.path.join(BASE_DIR, \"static\")"}]` |  |  |  |  |  |  |
| Browser session and search history | entità |  | Web app | Browser | Browser-side state: Django session and CSRF cookies (ld_sessionid, ld_csrftoken) and recent bookmark search queries stored in localStorage. | bookmarks/settings/base.py::SESSION_COOKIE_NAME, bookmarks/frontend/utils/search-history.js, store:cookies/ld_sessionid, store:cookies/ld_csrftoken, store:localStorage/searchHistory | `[{"at": "bookmarks/settings/base.py:123", "has": "SESSION_COOKIE_NAME = \"ld_sessionid\""}, {"at": "bookmarks/frontend/utils/search-history.js:6", "has": "localStorage.getItem(SEARCH_HISTORY_KEY)"}]` |  |  |  |  |  |  |
| Bookmark API routes | servizio o API |  | REST API |  | REST endpoints for bookmark CRUD, archived/shared listings, archive/unarchive actions, URL check with metadata/auto-tags, and SingleFile HTML snapshot upload. | bookmarks/api/routes.py::BookmarkViewSet, bookmarks/api/serializers.py::BookmarkSerializer | `[{"at": "bookmarks/api/routes.py:34", "has": "class BookmarkViewSet("}, {"at": "bookmarks/urls.py:93", "has": "path(\"api/bookmarks/\""}]` | GET /api/bookmarks/, POST /api/bookmarks/, GET /api/bookmarks/<pk>/, PUT /api/bookmarks/<pk>/, PATCH /api/bookmarks/<pk>/, DELETE /api/bookmarks/<pk>/, GET /api/bookmarks/archived/, GET /api/bookmarks/shared/, POST /api/bookmarks/<pk>/archive/, POST /api/bookmarks/<pk>/unarchive/, GET /api/bookmarks/check/, POST /api/bookmarks/singlefile/ |  |  |  |  |  |
| Asset API routes | servizio o API |  | REST API |  | Nested REST endpoints for listing, retrieving, downloading, uploading, and deleting bookmark assets. | bookmarks/api/routes.py::BookmarkAssetViewSet, bookmarks/api/serializers.py::BookmarkAssetSerializer | `[{"at": "bookmarks/api/routes.py:169", "has": "class BookmarkAssetViewSet("}, {"at": "bookmarks/urls.py:95", "has": "\"api/bookmarks/<int:bookmark_id>/assets/\""}]` | GET /api/bookmarks/<int:bookmark_id>/assets/, GET /api/bookmarks/<int:bookmark_id>/assets/<pk>/, DELETE /api/bookmarks/<int:bookmark_id>/assets/<pk>/, GET /api/bookmarks/<int:bookmark_id>/assets/<pk>/download/, POST /api/bookmarks/<int:bookmark_id>/assets/upload/ |  |  |  |  |  |
| Tag, bundle and profile API routes | servizio o API |  | REST API |  | REST endpoints for tags, bookmark bundles, and the authenticated user's profile and application version. | bookmarks/api/routes.py::TagViewSet, bookmarks/api/routes.py::BookmarkBundleViewSet, bookmarks/api/routes.py::UserViewSet, bookmarks/api/serializers.py::TagSerializer, bookmarks/api/serializers.py::BookmarkBundleSerializer, bookmarks/api/serializers.py::UserProfileSerializer | `[{"at": "bookmarks/api/routes.py:240", "has": "class TagViewSet("}, {"at": "bookmarks/api/routes.py:258", "has": "class UserViewSet("}, {"at": "bookmarks/api/routes.py:264", "has": "class BookmarkBundleViewSet("}]` | GET /api/tags/, POST /api/tags/, GET /api/tags/<pk>/, DELETE /api/tags/<pk>/, GET /api/bundles/, POST /api/bundles/, GET /api/bundles/<pk>/, PUT /api/bundles/<pk>/, PATCH /api/bundles/<pk>/, DELETE /api/bundles/<pk>/, GET /api/user/profile/ |  |  |  |  |  |
| Huey task queue | coda |  | Background worker | SQLite | SQLite-backed Huey queue file (data/tasks.sqlite3) holding queued background jobs and the HTML snapshot task lock. | bookmarks/settings/base.py::HUEY, store:huey/tasks.sqlite3 | `[{"at": "bookmarks/settings/base.py:179", "has": "\"huey_class\": \"huey.SqliteHuey\""}, {"at": "bookmarks/settings/base.py:180", "has": "\"data\", \"tasks.sqlite3\""}]` |  |  |  |  |  |  |
| HTML snapshot processor | funzionalità |  | Background worker |  | Serialized Huey worker loop (locked via html-snapshots-lock and resumed on startup) that invokes single-file/Chromium or downloads PDFs for pending snapshot assets. | bookmarks/services/tasks.py::_process_html_snapshots_task, bookmarks/services/tasks.py::_process_html_snapshots_on_startup, bookmarks/services/singlefile.py | `[{"at": "bookmarks/services/tasks.py:304", "has": "def _process_html_snapshots_task():"}, {"at": "bookmarks/services/tasks.py:328", "has": "def _process_html_snapshots_on_startup():"}]` |  |  |  |  |  |  |
| Web archive, favicon and preview tasks | funzionalità |  | Background worker |  | Huey tasks with exponential backoff that save URLs on Internet Archive Wayback Machine, download favicons and preview images, and refresh bookmark metadata. | bookmarks/services/tasks.py::_create_web_archive_snapshot_task, bookmarks/services/tasks.py::_load_favicon_task, bookmarks/services/tasks.py::_load_preview_image_task, bookmarks/services/tasks.py::_refresh_metadata_task | `[{"at": "bookmarks/services/tasks.py:70", "has": "def _create_web_archive_snapshot_task("}, {"at": "bookmarks/services/tasks.py:127", "has": "def _load_favicon_task("}, {"at": "bookmarks/services/tasks.py:182", "has": "def _load_preview_image_task("}]` |  |  |  |  |  |  |
| Bookmark | entità |  | Database | Database | Saved URL record with normalized URL, title, description, Markdown notes, flags (unread, archived, shared), favicon/preview references, latest snapshot link, and tag relations. | bookmarks/models.py::Bookmark, store:database/bookmarks_bookmark | `[{"at": "bookmarks/models.py:53", "has": "class Bookmark(models.Model):"}]` |  |  |  |  |  |  |
| Bookmark asset | entità |  | Database | Database | Metadata row for a local HTML/PDF snapshot or uploaded file attached to a bookmark, tracking file name, size, content type, gzip flag, and processing status. | bookmarks/models.py::BookmarkAsset, store:database/bookmarks_bookmarkasset | `[{"at": "bookmarks/models.py:129", "has": "class BookmarkAsset(models.Model):"}]` |  |  |  |  |  |  |
| Tag | entità |  | Database | Database | Per-user bookmark tag linked via the bookmark-tag many-to-many table. | bookmarks/models.py::Tag, store:database/bookmarks_tag | `[{"at": "bookmarks/models.py:21", "has": "class Tag(models.Model):"}]` |  |  |  |  |  |  |
| Bookmark bundle | entità |  | Database | Database | Ordered saved bookmark filter defining search terms, included/excluded tags, and unread/shared states. | bookmarks/models.py::BookmarkBundle, store:database/bookmarks_bookmarkbundle | `[{"at": "bookmarks/models.py:183", "has": "class BookmarkBundle(models.Model):"}]` |  |  |  |  |  |  |
| User and profile | entità |  | Database | Database | Django auth user and one-to-one UserProfile storing theme, display preferences, custom CSS, auto-tagging rules, search preferences, and feature toggles. | bookmarks/models.py::UserProfile, store:database/auth_user, store:database/bookmarks_userprofile | `[{"at": "bookmarks/models.py:348", "has": "class UserProfile(models.Model):"}]` |  |  |  |  |  |  |
| API and feed tokens | entità |  | Database | Database | Named per-user REST API tokens (multiple per user) and one-to-one RSS feed access tokens. | bookmarks/models.py::ApiToken, bookmarks/models.py::FeedToken, store:database/bookmarks_apitoken, store:database/bookmarks_feedtoken | `[{"at": "bookmarks/models.py:492", "has": "class FeedToken(models.Model):"}, {"at": "bookmarks/models.py:518", "has": "class ApiToken(models.Model):"}]` |  |  |  |  |  |  |
| Global settings and toasts | entità |  | Database | Database | Singleton instance-wide configuration (landing page, guest profile user, link prefetch) and per-user dismissible feature announcement toasts. | bookmarks/models.py::GlobalSettings, bookmarks/models.py::Toast, store:database/bookmarks_globalsettings, store:database/bookmarks_toast | `[{"at": "bookmarks/models.py:485", "has": "class Toast(models.Model):"}, {"at": "bookmarks/models.py:541", "has": "class GlobalSettings(models.Model):"}]` |  |  |  |  |  |  |
| Container images | altro |  | Deployment and CI |  | Multi-stage Dockerfiles building Debian and Alpine images (standard and plus with Chromium, single-file-cli, and uBlock Origin Lite), plus compose and container bootstrap scripts. | docker/default.Dockerfile, docker/alpine.Dockerfile, docker-compose.yml, bootstrap.sh, install-linkding.sh, scripts/setup-ublock.sh, scripts/build-docker.sh, scripts/run-docker.sh | `[{"at": "docker/default.Dockerfile:95", "has": "FROM linkding AS linkding-plus"}, {"at": "bootstrap.sh:39", "has": "exec uwsgi --http"}]` |  |  |  |  |  |  |
| CI and release workflows | altro |  | Deployment and CI | Github Actions | GitHub Actions workflows running pytest unit and Playwright E2E suites and building/publishing multi-architecture Docker images, plus Dependabot and release scripts. | .github/workflows/main.yaml, .github/workflows/build.yaml, .github/workflows/build-test.yaml, .github/dependabot.yml, scripts/release.sh, scripts/generate-changelog.py | `[{"at": ".github/workflows/main.yaml:10", "has": "unit_tests:"}, {"at": ".github/workflows/build.yaml:36", "has": "docker/build-push-action@v6"}]` |  |  |  |  |  |  |
| Local development and test environments | altro |  | Deployment and CI |  | Makefile workflows, devcontainer config, unit/integration and Playwright E2E test suites, and local Docker test stacks for PostgreSQL and Authelia OIDC. | Makefile, .devcontainer/devcontainer.json, scripts/coverage.sh, scripts/run-postgres.sh, scripts/test-postgres.sh, scripts/test-environments, bookmarks/tests, bookmarks/tests_e2e | `[{"at": "Makefile:17", "has": "test:"}, {"at": "scripts/test-environments/authelia-oidc/compose.yml:30", "has": "authelia:"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Signed-in person who saves, searches, tags, bundles, archives, imports, and exports bookmarks. |  | `[{"at": "bookmarks/templates/bookmarks/new.html:9", "has": "New bookmark"}]` |  | bookmarks/templates/registration/login.html:12, bookmarks/templates/bookmarks/bookmark_page.html:9 |  |  |  |  |
| Guest | attore | external |  |  | Unauthenticated visitor viewing publicly shared bookmarks or the public shared RSS feed. |  | `[{"at": "bookmarks/views/root.py:13", "has": "LANDING_PAGE_SHARED_BOOKMARKS"}]` |  | bookmarks/views/root.py:13, bookmarks/views/bookmarks.py:120 |  |  |  |  |
| Administrator | attore | external |  |  | Superuser managing users, global settings, queued Huey tasks in the admin panel, and server backups. |  | `[{"at": "bookmarks/admin.py:78", "has": "linkding administration"}]` |  | bookmarks/admin.py:77, bookmarks/views/settings.py:45 |  |  |  |  |
| API client | attore | external |  |  | External application, browser extension, SingleFile extension, or RSS reader consuming the REST API or RSS feeds. |  | `[{"at": "bookmarks/api/routes.py:137", "has": "def singlefile("}]` |  | bookmarks/api/routes.py:34, bookmarks/feeds.py:35 |  |  |  |  |
| Developer | attore | external |  |  | Person developing, testing, building, and releasing linkding. |  | `[{"at": "Makefile:5", "has": "init:"}]` |  | Makefile:5, .github/workflows/main.yaml:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the Django/Turbo/Lit web app, Reader view, admin panel, and documentation site, and storing session cookies and search history. |  | `[{"at": "bookmarks/templates/shared/head.html:22", "has": "width=device-width"}]` |  | bookmarks/templates/shared/head.html:21, bookmarks/tests_e2e/helpers.py:52 |  |  |  |  |
| SQLite | database | external |  |  | Default embedded SQLite engine storing application tables (with optional compiled ICU extension) and the Huey task queue. |  | `[{"at": "bookmarks/settings/base.py:284", "has": "\"data\", \"db.sqlite3\""}]` |  | bookmarks/settings/base.py:283, bookmarks/settings/base.py:179 | sqlite | provider | embedded relational database and task queue store | local database files data/db.sqlite3 and data/tasks.sqlite3 via Django and Huey |
| Postgres | database | external |  |  | Optional PostgreSQL server used instead of SQLite when LD_DB_ENGINE is set to postgres. |  | `[{"at": "bookmarks/settings/base.py:273", "has": "django.db.backends.postgresql_psycopg2"}]` |  | bookmarks/settings/base.py:271, pyproject.toml:43 | postgresql | provider | optional relational database server | TCP database connection via psycopg when LD_DB_ENGINE=postgres |
| Bookmarked websites | servizio o API | external |  |  | User-supplied web pages fetched for title/description scraping, Open Graph preview images, PDF downloads, and SingleFile HTML snapshots. |  | `[{"at": "bookmarks/services/website_loader.py:103", "has": "http_client.get(url"}, {"at": "bookmarks/services/singlefile.py:27", "has": "subprocess.Popen(args"}]` |  | bookmarks/services/website_loader.py:103, bookmarks/services/preview_image_loader.py:38, bookmarks/services/assets.py:103, bookmarks/services/singlefile.py:27 |  | piattaforma di integrazione | source of bookmarked page metadata, preview images, PDFs, and HTML snapshots | SSRF-guarded HTTP GET/HEAD requests and headless Chromium via single-file |
| Internet Archive | servizio o API | external |  |  | Internet Archive Wayback Machine used to save public snapshots of bookmarked URLs when web archive integration is enabled. |  | `[{"at": "bookmarks/services/tasks.py:60", "has": "waybackpy.WaybackMachineSaveAPI("}, {"at": "bookmarks/services/wayback.py:20", "has": "https://web.archive.org/web/"}]` |  | bookmarks/services/tasks.py:60, bookmarks/services/wayback.py:20 | internet-archive | piattaforma di integrazione | external web archiving service | Wayback Machine Save API via waybackpy and web.archive.org links |
| Google Favicon service | servizio o API | external |  |  | Google static favicon endpoint (t1.gstatic.com/faviconV2) used by default to download domain favicons. |  | `[{"at": "bookmarks/settings/base.py:300", "has": "https://t1.gstatic.com/faviconV2"}, {"at": "bookmarks/services/favicon_loader.py:76", "has": "requests.get(favicon_url"}]` |  | bookmarks/settings/base.py:300, bookmarks/services/favicon_loader.py:76 | google | provider | default website favicon provider | HTTP GET requests from the background worker (configurable via LD_FAVICON_PROVIDER) |
| OpenID Connect provider | autenticazione | external |  |  | Admin-configured OpenID Connect identity provider used for SSO login when LD_ENABLE_OIDC is enabled. |  | `[{"at": "bookmarks/settings/base.py:218", "has": "OIDC_OP_AUTHORIZATION_ENDPOINT"}]` |  | bookmarks/settings/base.py:215, bookmarks/urls.py:154 |  | provider | optional SSO identity provider | browser OIDC redirects and token/userinfo/JWKS HTTP calls via mozilla-django-oidc |
| Authentication proxy | autenticazione | external |  |  | Optional external authentication proxy (such as Authelia) injecting a trusted username header into requests. |  | `[{"at": "bookmarks/settings/base.py:245", "has": "CustomRemoteUserMiddleware"}]` |  | bookmarks/settings/base.py:242, bookmarks/middlewares.py:15 |  | provider | optional reverse-proxy authentication gateway | authenticated username passed in HTTP request header (LD_AUTH_PROXY_USERNAME_HEADER) |
| GitHub | servizio o API | external |  |  | GitHub API queried by General settings to check the latest linkding release, by Docker builds to fetch uBlock Origin Lite, and by changelog generation. |  | `[{"at": "bookmarks/views/settings.py:144", "has": "api.github.com/repos/sissbruecker/linkding/releases/latest"}, {"at": "scripts/setup-ublock.sh:8", "has": "api.github.com/repos/uBlockOrigin/uBOL-home/releases"}]` |  | bookmarks/views/settings.py:144, scripts/setup-ublock.sh:8, scripts/generate-changelog.py:8 | github | provider | release metadata and uBlock Origin Lite release host | HTTPS REST API GET calls |
| Github Actions | servizio o API | external |  |  | Runs unit and Playwright E2E tests and builds/pushes multi-arch Docker images. |  | `[{"at": ".github/workflows/main.yaml:12", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/main.yaml, .github/workflows/build.yaml, .github/workflows/build-test.yaml | github.actions | provider | CI test and container release runner | workflow files triggered on pull requests, pushes to master, and workflow_dispatch |
| Docker Hub | altro | external |  |  | Supplies base node/python/postgres/traefik/authelia images and hosts published sissbruecker/linkding images. |  | `[{"at": ".github/workflows/build.yaml:42", "has": "sissbruecker/linkding:latest"}]` |  | docker/default.Dockerfile:2, docker/alpine.Dockerfile:14, .github/workflows/build.yaml:42 | docker-hub | provider | base image source and published container registry | image pull at build time and image push from CI or release scripts |
| GitHub Container Registry | altro | external |  |  | Hosts ghcr.io/sissbruecker/linkding release/test images and Docker Buildx cache layers. |  | `[{"at": ".github/workflows/build.yaml:44", "has": "ghcr.io/sissbruecker/linkding:latest"}]` |  | .github/workflows/build.yaml:25, .github/workflows/build-test.yaml:21 |  | provider | secondary container registry and build cache | Docker Buildx push and registry build cache |
| Dependabot | servizio o API | external |  |  | GitHub bot configured to propose weekly security updates for /docs npm packages. |  | `[{"at": ".github/dependabot.yml:4", "has": "directory: \"/docs\""}]` |  | .github/dependabot.yml | dependabot | provider | automated documentation dependency security updates | weekly configuration check of /docs npm dependencies |
| Authelia | autenticazione | external |  |  | Containerized Authelia instance used only in the local OIDC development test environment. |  | `[{"at": "scripts/test-environments/authelia-oidc/compose.yml:31", "has": "image: 'authelia/authelia:latest'"}]` |  | scripts/test-environments/authelia-oidc/compose.yml:30 | authelia | provider | local development OIDC test identity provider | Docker Compose OIDC test stack |
| Traefik | gateway | external |  |  | Containerized Traefik v3 proxy routing local HTTPS domains for the Authelia OIDC test stack. |  | `[{"at": "scripts/test-environments/authelia-oidc/compose.yml:43", "has": "image: 'traefik:v3.5.0'"}]` |  | scripts/test-environments/authelia-oidc/compose.yml:42 | traefik | provider | local development HTTPS reverse proxy for OIDC testing | Docker Compose TLS router |

## 4. Flows

### Credential sign-in and sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign-in and password screens, User and profile, Browser session and search history, Bookmarks page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and password screens | Login form at /login/ and Logout form in navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser session and search history | session cookie created on login and cleared on logout |
| shown value | Bookmarks page | authenticated user's bookmarks list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign-in and password screens | username and password submission | attiva | bookmarks/templates/registration/login.html:12 | action="{% url 'login' %}" |
| 2 | User and profile | Sign-in and password screens | stored user credentials | legge | bookmarks/settings/base.py:212 | django.contrib.auth.backends.ModelBackend |
| 3 | Sign-in and password screens | Browser session and search history | authenticated session cookie ld_sessionid | scrive | bookmarks/settings/base.py:123 | SESSION_COOKIE_NAME = "ld_sessionid" |
| 4 | Sign-in and password screens | Bookmarks page | post-login redirect to /bookmarks | chiama | bookmarks/settings/base.py:114 | LOGIN_REDIRECT_URL |
| 5 | User | Sign-in and password screens | logout form submission | attiva | bookmarks/templates/shared/nav_menu.html:48 | action="{% url 'logout' %}" |

### OpenID Connect sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign-in and password screens, Authentication and access control, OpenID Connect provider, User and profile, Browser session and search history, Bookmarks page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and password screens | OIDC login link when LD_ENABLE_OIDC is enabled |
| rotta | Authentication and access control | GET /oidc/callback/ returned from the OIDC provider |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and profile | user and UserProfile created on first OIDC login |
| shown value | Bookmarks page | authenticated bookmarks page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign-in and password screens | click on Login with OIDC | attiva | bookmarks/templates/registration/login.html:31 | oidc_authentication_init |
| 2 | Sign-in and password screens | Authentication and access control | GET /oidc/authenticate/ | chiama | bookmarks/urls.py:154 | mozilla_django_oidc.urls |
| 3 | Authentication and access control | OpenID Connect provider | authorization redirect and code/token/userinfo exchange | chiama | bookmarks/settings/base.py:218 | OIDC_OP_AUTHORIZATION_ENDPOINT |
| 4 | OpenID Connect provider | Authentication and access control | authorization code callback and user claims | chiama | bookmarks/settings/base.py:220 | OIDC_OP_USER_ENDPOINT |
| 5 | Authentication and access control | User and profile | matched or newly created user account | scrive | bookmarks/utils.py:158 | def generate_username( |
| 6 | Authentication and access control | Browser session and search history | authenticated session cookie | scrive | bookmarks/settings/base.py:215 | OIDCAuthenticationBackend |
| 7 | Authentication and access control | Bookmarks page | redirect to /bookmarks | chiama | bookmarks/settings/base.py:114 | LOGIN_REDIRECT_URL |

### Authentication proxy sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Authentication proxy, Authentication and access control, User and profile, Bookmarks page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication and access control | Incoming request carrying the configured remote user header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and profile | user authenticated or provisioned via RemoteUserBackend |
| shown value | Bookmarks page | bookmarks page rendered for the proxied user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Authentication proxy | HTTP request with proxy session | attiva | bookmarks/settings/base.py:231 | LD_ENABLE_AUTH_PROXY |
| 2 | Authentication proxy | Authentication and access control | request with LD_AUTH_PROXY_USERNAME_HEADER | chiama | bookmarks/middlewares.py:16 | LD_AUTH_PROXY_USERNAME_HEADER |
| 3 | Authentication and access control | User and profile | remote user lookup or creation | scrive | bookmarks/settings/base.py:247 | RemoteUserBackend |
| 4 | Authentication and access control | Bookmarks page | authenticated request forwarded to view | chiama | bookmarks/middlewares.py:47 | self.get_response(request) |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, General settings, Sign-in and password screens, User and profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General settings | Change password link and form at /change-password/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and profile | user password updated |
| shown value | Sign-in and password screens | Password Changed confirmation screen at /password-change-done/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | General settings | click on Change password | attiva | bookmarks/templates/settings/general.html:15 | {% url 'change_password' %} |
| 2 | General settings | Sign-in and password screens | GET /change-password/ | chiama | bookmarks/urls.py:138 | "change-password/" |
| 3 | User | Sign-in and password screens | old and new password form submission | attiva | bookmarks/templates/registration/password_change_form.html:11 | action="{% url 'change_password' %}" |
| 4 | Sign-in and password screens | User and profile | updated password hash | scrive | bookmarks/views/auth.py:36 | class LinkdingPasswordChangeView |

### API token creation and revocation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Integrations settings, API and feed tokens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Integrations settings | Create API token modal and Delete button on /settings/integrations |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API and feed tokens | API token created or deleted |
| shown value | Integrations settings | one-time display of newly created token key and updated token list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Integrations settings | new token name submitted in Create API Token modal | attiva | bookmarks/templates/settings/create_api_token_modal.html:3 | settings.integrations.create_api_token |
| 2 | Integrations settings | API and feed tokens | new ApiToken row with generated 40-char hex key | scrive | bookmarks/views/settings.py:209 | token = ApiToken(user=request.user |
| 3 | User | Integrations settings | delete token form submission | attiva | bookmarks/templates/settings/integrations.html:129 | settings.integrations.delete_api_token |
| 4 | Integrations settings | API and feed tokens | deletion of owned ApiToken row | scrive | bookmarks/views/settings.py:227 | def delete_api_token( |

### Bookmark creation with live metadata check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bookmark form, Bookmark API routes, Bookmark and asset services, Bookmarked websites, Bookmark, Tag, Huey task queue, Bookmarks page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bookmark form | New bookmark form at /bookmarks/new |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | bookmark persisted with normalized URL and tags |
| state change | Huey task queue | background enrichment and snapshot tasks queued |
| shown value | Bookmarks page | updated bookmarks list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bookmark form | URL input on /bookmarks/new | attiva | bookmarks/templates/bookmarks/form.html:231 | urlInput.addEventListener('input' |
| 2 | Bookmark form | Bookmark API routes | GET /api/bookmarks/check?url=... | chiama | bookmarks/templates/bookmarks/form.html:136 | bookmarks/check?url= |
| 3 | Bookmark | Bookmark API routes | existing bookmark duplicate check | legge | bookmarks/api/routes.py:108 | Bookmark.query_existing( |
| 4 | Bookmark API routes | Bookmark and asset services | URL for metadata scraping and auto-tagging | chiama | bookmarks/api/routes.py:113 | website_loader.load_website_metadata( |
| 5 | Bookmark and asset services | Bookmarked websites | SSRF-guarded HTTP GET for page head metadata | chiama | bookmarks/services/website_loader.py:103 | http_client.get(url |
| 6 | User | Bookmark form | bookmark form submission | attiva | bookmarks/templates/bookmarks/new.html:12 | action="{% url 'linkding:bookmarks.new' %}" |
| 7 | Bookmark form | Bookmark and asset services | validated bookmark fields and tag string | chiama | bookmarks/forms.py:97 | create_bookmark(bookmark, tag_string |
| 8 | Bookmark and asset services | Bookmark | created or merged bookmark row | scrive | bookmarks/services/bookmarks.py:12 | def create_bookmark( |
| 9 | Bookmark and asset services | Tag | resolved and auto-tagged Tag rows | scrive | bookmarks/services/bookmarks.py:243 | tags = get_or_create_tags(tag_names, user) |
| 10 | Bookmark and asset services | Huey task queue | enqueued Wayback, favicon, preview, and HTML snapshot tasks | scrive | bookmarks/services/bookmarks.py:40 | tasks.create_web_archive_snapshot( |
| 11 | Bookmark form | Bookmarks page | redirect to /bookmarks (or /bookmarks/close) | chiama | bookmarks/views/bookmarks.py:229 | reverse("linkding:bookmarks.index") |

### Bookmark browsing, search and autocomplete

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bookmarks page, Browser session and search history, Bookmark API routes, Tag, bundle and profile API routes, Bookmark, Tag, Bookmark bundle |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Bookmarks page | GET /bookmarks, /bookmarks/archived, or /bookmarks/shared |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Bookmarks page | filtered bookmark list, tag cloud, bundles sidebar, and live autocomplete suggestions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bookmarks page | search query, tag filter, or bundle selection | attiva | bookmarks/templates/bookmarks/search.html:3 | <form id="search" |
| 2 | Browser session and search history | Bookmarks page | recent search queries from localStorage | legge | bookmarks/frontend/utils/search-history.js:6 | localStorage.getItem(SEARCH_HISTORY_KEY) |
| 3 | Bookmarks page | Browser session and search history | updated recent search history in localStorage | scrive | bookmarks/frontend/utils/search-history.js:39 | localStorage.setItem(SEARCH_HISTORY_KEY |
| 4 | Bookmarks page | Tag, bundle and profile API routes | GET /api/tags/ for cached tag autocomplete | chiama | bookmarks/frontend/api.js:23 | tags/?limit= |
| 5 | Bookmarks page | Bookmark API routes | GET /api/bookmarks/ for instant search suggestions | chiama | bookmarks/frontend/api.js:15 | bookmarks${options.path}/? |
| 6 | Bookmark | Bookmarks page | filtered, sorted, and paginated bookmarks | legge | bookmarks/queries.py:33 | def query_bookmarks( |
| 7 | Tag | Bookmarks page | tag cloud for current bookmark query | legge | bookmarks/queries.py:312 | def query_bookmark_tags( |
| 8 | Bookmark bundle | Bookmarks page | user bundles in sidebar and bundle filters | legge | bookmarks/views/contexts.py:645 | class BundlesContext: |

### Bookmark item and bulk actions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bookmarks page, Bookmark action routes, Bookmark and asset services, Bookmark, Bookmark asset, Asset storage, Huey task queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bookmarks page | Item buttons, details modal actions, and bulk edit bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | selected bookmarks modified or removed |
| state change | Asset storage | uploaded asset saved or removed on disk |
| shown value | Bookmarks page | updated bookmark list, tag cloud, and details modal via Turbo stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bookmarks page | archive, delete, mark read, bulk edit, upload asset, or snapshot click | attiva | bookmarks/templates/bookmarks/bookmark_page.html:25 | action="{{ bookmark_list.action_url\|safe }}" |
| 2 | Bookmarks page | Bookmark action routes | POST /bookmarks/action (or archived/shared action) | chiama | bookmarks/views/bookmarks.py:313 | def index_action( |
| 3 | Bookmark action routes | Bookmark and asset services | selected bookmark IDs, action type, or uploaded file | chiama | bookmarks/views/bookmarks.py:361 | def handle_action( |
| 4 | Bookmark and asset services | Bookmark | updated flags, tags, or deleted rows | scrive | bookmarks/services/bookmarks.py:94 | def archive_bookmarks( |
| 5 | Bookmark and asset services | Bookmark asset | uploaded or pending snapshot asset record | scrive | bookmarks/services/assets.py:176 | def upload_asset( |
| 6 | Bookmark and asset services | Asset storage | stored uploaded asset file in data/assets | scrive | bookmarks/services/assets.py:194 | settings.LD_ASSET_FOLDER |
| 7 | Bookmark and asset services | Huey task queue | enqueued metadata refresh, preview, or HTML snapshot jobs | scrive | bookmarks/services/bookmarks.py:215 | tasks.create_html_snapshots( |
| 8 | Bookmark action routes | Bookmarks page | Turbo stream partial update or redirect | trasferisce | bookmarks/views/bookmarks.py:173 | return turbo.stream( |

### Snapshot viewing and reader mode

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bookmarks page, Asset download route, Reader view, Bookmark asset, Asset storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bookmarks page | Snapshot and asset links in bookmark item or details modal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Asset download route | streamed snapshot or attachment with CSP headers |
| shown value | Reader view | readable article view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bookmarks page | click on snapshot View or Reader link | attiva | bookmarks/templates/bookmarks/details/form.html:23 | linkding:assets.read |
| 2 | Bookmarks page | Asset download route | GET /assets/<asset_id> | chiama | bookmarks/templates/bookmarks/details/assets.html:18 | linkding:assets.view |
| 3 | Bookmarks page | Reader view | GET /assets/<asset_id>/read | chiama | bookmarks/views/assets.py:25 | def read(request, asset_id: int): |
| 4 | Bookmark asset | Asset download route | asset record and authorization check | legge | bookmarks/views/assets.py:9 | access.asset_read( |
| 5 | Asset storage | Asset download route | gzipped or raw asset file stream | legge | bookmarks/services/assets.py:246 | def stream_asset_file( |
| 6 | Bookmark asset | Reader view | authorized HTML snapshot record | legge | bookmarks/views/assets.py:26 | access.asset_read( |
| 7 | Asset storage | Reader view | decompressed HTML snapshot content | legge | bookmarks/views/assets.py:28 | assets.open_asset_file(asset) |
| 8 | Reader view | User | Readability-parsed article inside sandbox CSP | trasferisce | bookmarks/templates/bookmarks/read.html:66 | new Readability(dom).parse() |

### Tag creation, editing, deletion and merging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tags page, Tag, Bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tags page | Tag forms and modals under /tags |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Tag | tags created, updated, deleted, or merged |
| state change | Bookmark | bookmarks re-linked to the target tag on merge |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tags page | create, edit, delete, or merge tag submission | attiva | bookmarks/templates/tags/index.html:16 | linkding:tags.merge |
| 2 | Tag | Tags page | user tags annotated with bookmark counts | legge | bookmarks/views/tags.py:18 | def tags_index( |
| 3 | Tags page | Tag | created, renamed, or deleted Tag rows | scrive | bookmarks/views/tags.py:65 | def tag_new( |
| 4 | Tags page | Bookmark | reassigned bookmark-tag links during merge | scrive | bookmarks/views/tags.py:141 | BookmarkTag.objects.bulk_create( |

### Bundle configuration and live preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bundles page, Bookmark bundle, Bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bundles page | Bundle list, editor, and preview frame under /bundles |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark bundle | bundle saved, moved, or removed |
| shown value | Bundles page | live preview of bookmarks matched by the bundle |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bundles page | bundle filter criteria or reorder/delete action | attiva | bookmarks/templates/bundles/form.html:57 | linkding:bundles.preview |
| 2 | Bookmark | Bundles page | matching bookmarks rendered in preview Turbo frame | legge | bookmarks/views/bundles.py:91 | def preview( |
| 3 | Bundles page | Bookmark bundle | created, edited, reordered, or deleted bundle | scrive | bookmarks/views/bundles.py:60 | bundles.create_bundle( |
| 4 | Bookmark bundle | Bundles page | ordered list of user bundles | legge | bookmarks/views/bundles.py:16 | def index( |

### Public shared bookmarks browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Guest, Utility and PWA routes, Global settings and toasts, Bookmarks page, Bookmark, User and profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Utility and PWA routes | GET / or GET /bookmarks/shared as an unauthenticated visitor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Bookmarks page | publicly shared bookmarks filtered by enable_public_sharing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | Utility and PWA routes | GET / | attiva | bookmarks/views/root.py:7 | def root(request): |
| 2 | Global settings and toasts | Utility and PWA routes | landing_page setting | legge | bookmarks/views/root.py:13 | LANDING_PAGE_SHARED_BOOKMARKS |
| 3 | Utility and PWA routes | Bookmarks page | redirect to /bookmarks/shared | chiama | bookmarks/views/root.py:15 | reverse("linkding:bookmarks.shared") |
| 4 | User and profile | Bookmarks page | guest profile theme and public sharing flags | legge | bookmarks/middlewares.py:42 | global_settings.guest_profile_user |
| 5 | Bookmark | Bookmarks page | publicly shared bookmarks | legge | bookmarks/queries.py:47 | def query_shared_bookmarks( |
| 6 | Bookmarks page | Guest | read-only shared bookmarks page | trasferisce | bookmarks/views/bookmarks.py:120 | def shared( |

### REST API bookmark and asset operations

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Authentication and access control, API and feed tokens, Bookmark API routes, Asset API routes, Tag, bundle and profile API routes, Bookmark, Bookmark asset, Tag, Bookmark bundle, Asset storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication and access control | Authenticated REST calls under /api/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | bookmarks, tags, bundles, and assets created, modified, or deleted |
| state change | Asset storage | uploaded assets and SingleFile snapshots persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Authentication and access control | HTTP request with Authorization Token/Bearer header | attiva | bookmarks/api/auth.py:15 | ["Token", "Bearer"] |
| 2 | API and feed tokens | Authentication and access control | matched ApiToken and owning user | legge | bookmarks/api/auth.py:14 | model = ApiToken |
| 3 | Authentication and access control | Bookmark API routes | authenticated bookmark CRUD or SingleFile snapshot upload | chiama | bookmarks/api/routes.py:34 | class BookmarkViewSet( |
| 4 | Authentication and access control | Asset API routes | authenticated asset list, download, upload, or delete | chiama | bookmarks/api/routes.py:169 | class BookmarkAssetViewSet( |
| 5 | Authentication and access control | Tag, bundle and profile API routes | authenticated tag, bundle, or profile request | chiama | bookmarks/api/routes.py:240 | class TagViewSet( |
| 6 | Bookmark API routes | Bookmark | created, updated, archived, or deleted bookmark | scrive | bookmarks/api/serializers.py:139 | bookmarks.create_bookmark( |
| 7 | Bookmark API routes | Asset storage | SingleFile uploaded HTML snapshot | scrive | bookmarks/api/routes.py:161 | assets.upload_snapshot( |
| 8 | Asset API routes | Bookmark asset | uploaded or removed asset record | scrive | bookmarks/api/routes.py:223 | assets.upload_asset( |
| 9 | Asset storage | Asset API routes | streamed asset download bytes | legge | bookmarks/api/routes.py:193 | assets.stream_asset_file( |
| 10 | Tag, bundle and profile API routes | Tag | created or deleted tag | scrive | bookmarks/api/serializers.py:203 | get_or_create_tag( |
| 11 | Tag, bundle and profile API routes | Bookmark bundle | created, updated, or deleted bundle | scrive | bookmarks/api/serializers.py:62 | bundles.create_bundle( |

### RSS feed syndication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, RSS feeds, API and feed tokens, Bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | RSS feeds | GET /feeds/<feed_key>/all, /unread, /shared, or /feeds/shared |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | RSS feeds | RSS XML document of up to 100 (or limit query param) bookmarks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | RSS feeds | GET /feeds/<feed_key>/{all,unread,shared} or /feeds/shared | attiva | bookmarks/urls.py:102 | feeds.AllBookmarksFeed() |
| 2 | API and feed tokens | RSS feeds | FeedToken resolving feed owner | legge | bookmarks/feeds.py:37 | FeedToken.objects.get( |
| 3 | Bookmark | RSS feeds | matching bookmarks and prefetched tags | legge | bookmarks/feeds.py:59 | prefetch_related_objects(data, "tags") |
| 4 | RSS feeds | API client | RSS XML feed | trasferisce | bookmarks/feeds.py:35 | class BaseBookmarksFeed(Feed): |

### Netscape HTML bookmark import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, General settings, Bookmark and asset services, Bookmark, Tag, Huey task queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General settings | Import form POST /settings/import (also available via manage.py import_netscape) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bookmark | bookmarks and tags imported |
| state change | Huey task queue | favicon and preview backfill tasks enqueued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | General settings | uploaded Netscape HTML file and import options | attiva | bookmarks/templates/settings/general.html:294 | linkding:settings.import |
| 2 | General settings | Bookmark and asset services | HTML content and ImportOptions | chiama | bookmarks/views/settings.py:257 | importer.import_netscape_html( |
| 3 | Bookmark and asset services | Tag | bulk-created missing tags | scrive | bookmarks/services/importer.py:96 | def _create_missing_tags( |
| 4 | Bookmark and asset services | Bookmark | created and updated bookmarks in batches | scrive | bookmarks/services/importer.py:59 | def import_netscape_html( |
| 5 | Bookmark and asset services | Huey task queue | scheduled favicon and preview image loading jobs | scrive | bookmarks/services/importer.py:86 | tasks.schedule_bookmarks_without_favicons( |

### Netscape HTML bookmark export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, General settings, Bookmark and asset services, Bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General settings | Download (.html) button GET /settings/export |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | General settings | Netscape bookmarks HTML file download |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | General settings | click on Download (.html) | attiva | bookmarks/templates/settings/general.html:325 | linkding:settings.export |
| 2 | Bookmark | General settings | all user bookmarks with tags | legge | bookmarks/views/settings.py:278 | def bookmark_export( |
| 3 | General settings | Bookmark and asset services | bookmarks list to serialize | chiama | bookmarks/views/settings.py:284 | exporter.export_netscape_html( |
| 4 | General settings | User | Netscape HTML attachment download | trasferisce | bookmarks/views/settings.py:288 | bookmarks_%Y-%m-%d_%H-%M-%S.html |

### User preferences and custom CSS update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, General settings, User and profile, Huey task queue, Utility and PWA routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General settings | Profile settings form POST /settings/update |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User and profile | user preferences and custom CSS persisted |
| state change | Huey task queue | optional background refresh tasks scheduled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | General settings | profile form submission or refresh/snapshot action | attiva | bookmarks/templates/settings/general.html:238 | name="update_profile" |
| 2 | General settings | User and profile | updated theme, display flags, auto-tagging rules, and custom CSS hash | scrive | bookmarks/views/settings.py:106 | UserProfileForm(request.POST |
| 3 | General settings | Huey task queue | optional favicon/preview backfill or missing HTML snapshot tasks | scrive | bookmarks/views/settings.py:79 | tasks.schedule_refresh_favicons( |
| 4 | User and profile | Utility and PWA routes | custom CSS text served at /custom_css | legge | bookmarks/views/custom_css.py:6 | def custom_css( |

### Background HTML and PDF snapshot capture

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Huey task queue, HTML snapshot processor, Bookmark and asset services, Bookmarked websites, Asset storage, Bookmark asset, Bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Huey task queue | _process_html_snapshots_task or Huey worker startup hook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Asset storage | gzipped snapshot file written in data/assets |
| state change | Bookmark asset | asset status updated to complete or failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Huey task queue | HTML snapshot processor | serialized snapshot processing task or consumer startup hook | attiva | bookmarks/services/tasks.py:304 | def _process_html_snapshots_task(): |
| 2 | Bookmark asset | HTML snapshot processor | next pending snapshot BookmarkAsset | legge | bookmarks/services/tasks.py:313 | _get_next_pending_asset() |
| 3 | HTML snapshot processor | Bookmark and asset services | pending asset to capture | chiama | bookmarks/services/tasks.py:340 | assets.create_snapshot(asset) |
| 4 | Bookmark and asset services | Bookmarked websites | single-file/Chromium capture or SSRF-guarded PDF download | chiama | bookmarks/services/assets.py:63 | singlefile.create_snapshot( |
| 5 | Bookmark and asset services | Asset storage | gzipped HTML or PDF snapshot file in data/assets | scrive | bookmarks/services/assets.py:70 | gzip.open(filepath, "wb") |
| 6 | Bookmark and asset services | Bookmark asset | completed or failed status and file size | scrive | bookmarks/services/assets.py:42 | def create_snapshot( |
| 7 | Bookmark and asset services | Bookmark | updated latest_snapshot pointer | scrive | bookmarks/services/assets.py:87 | asset.bookmark.latest_snapshot = asset |

### Background Wayback archive, favicon and preview fetch

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Huey task queue, Web archive, favicon and preview tasks, Bookmark and asset services, Internet Archive, Google Favicon service, Bookmarked websites, Favicon storage, Preview image storage, Bookmark |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Huey task queue | Queued Wayback, favicon, preview image, and metadata refresh tasks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Favicon storage | domain favicon cached in data/favicons |
| state change | Preview image storage | preview image cached in data/previews |
| state change | Bookmark | bookmark metadata and archive/image references updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Huey task queue | Web archive, favicon and preview tasks | queued bookmark_id task message | attiva | bookmarks/services/tasks.py:38 | huey.task(retries=retries |
| 2 | Bookmark | Web archive, favicon and preview tasks | bookmark URL | legge | bookmarks/services/tasks.py:72 | Bookmark.objects.get(id=bookmark_id) |
| 3 | Web archive, favicon and preview tasks | Internet Archive | Wayback Machine Save API request | chiama | bookmarks/services/tasks.py:60 | waybackpy.WaybackMachineSaveAPI( |
| 4 | Web archive, favicon and preview tasks | Bookmark and asset services | favicon, preview image, or metadata refresh call | chiama | bookmarks/services/tasks.py:135 | favicon_loader.load_favicon( |
| 5 | Bookmark and asset services | Google Favicon service | HTTP GET for domain favicon | chiama | bookmarks/services/favicon_loader.py:76 | requests.get(favicon_url |
| 6 | Bookmark and asset services | Favicon storage | cached favicon image file | scrive | bookmarks/services/favicon_loader.py:81 | with open(favicon_path, "wb") |
| 7 | Bookmark and asset services | Bookmarked websites | SSRF-guarded GET for og:image preview and metadata | chiama | bookmarks/services/preview_image_loader.py:38 | http_client.get(image_url |
| 8 | Bookmark and asset services | Preview image storage | cached preview image file | scrive | bookmarks/services/preview_image_loader.py:78 | with open(preview_image_path, "wb") |
| 9 | Web archive, favicon and preview tasks | Bookmark | saved web_archive_snapshot_url, favicon_file, preview_image_file, or refreshed metadata | scrive | bookmarks/services/tasks.py:65 | update_fields=["web_archive_snapshot_url"] |

### Latest release version check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | User, General settings, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | General settings | GET /settings or /settings/general |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | General settings | version string with latest release comparison |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | General settings | GET /settings/general | attiva | bookmarks/views/settings.py:32 | def general( |
| 2 | General settings | GitHub | cached hourly GET to linkding latest release API | chiama | bookmarks/views/settings.py:146 | requests.get(latest_version_url |
| 3 | General settings | User | installed version and latest release badge | trasferisce | bookmarks/views/settings.py:41 | version_info = get_version_info( |

### Admin data and background task queue inspection

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin panel, Database, Huey task queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin panel | Django Admin under /admin/ and /admin/tasks/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | models created, edited, or deleted by staff |
| shown value | Admin panel | admin tables and queued Huey tasks page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin panel | admin model actions or GET /admin/tasks/ | attiva | bookmarks/admin.py:85 | "tasks/" |
| 2 | Database | Admin panel | registered models (bookmarks, assets, tags, bundles, users, tokens, toasts) | legge | bookmarks/admin.py:337 | linkding_admin_site.register(Bookmark |
| 3 | Admin panel | Database | admin edits and bulk bookmark/tag actions | scrive | bookmarks/admin.py:145 | def delete_selected_bookmarks( |
| 4 | Huey task queue | Admin panel | paginated serialized Huey tasks from task table | legge | bookmarks/admin.py:52 | select data from task where queue=? |

### Global settings configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, General settings, Global settings and toasts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General settings | Superuser global settings section on /settings/general |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Global settings and toasts | singleton GlobalSettings updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | General settings | global settings form submission | attiva | bookmarks/templates/settings/general.html:278 | name="update_global_settings" |
| 2 | General settings | Global settings and toasts | updated landing_page, guest_profile_user, and enable_link_prefetch | scrive | bookmarks/views/settings.py:132 | GlobalSettingsForm(request.POST |

### Database and full data backup

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Administrator, Management CLI, Database, Asset storage, Favicon storage, Preview image storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Management CLI | manage.py full_backup and manage.py backup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Management CLI | compressed zip archive of database and data directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Management CLI | python manage.py full_backup <dest> (or backup) | attiva | bookmarks/management/commands/full_backup.py:9 | class Command(BaseCommand): |
| 2 | Database | Management CLI | SQLite online backup of data/db.sqlite3 | legge | bookmarks/management/commands/full_backup.py:73 | source_db.backup(backup_db |
| 3 | Asset storage | Management CLI | files from data/assets archived into zip | legge | bookmarks/management/commands/full_backup.py:36 | zip_file.write(file_path, os.path.join("assets", file)) |
| 4 | Favicon storage | Management CLI | files from data/favicons archived into zip | legge | bookmarks/management/commands/full_backup.py:49 | zip_file.write(file_path, os.path.join("favicons", file)) |
| 5 | Preview image storage | Management CLI | files from data/previews archived into zip | legge | bookmarks/management/commands/full_backup.py:62 | zip_file.write(file_path, os.path.join("previews", file)) |

### Container startup and health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Container images, Management CLI, Secret key file, Database, User and profile, Huey task queue, Background worker, Web app, Utility and PWA routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container images | Container CMD ./bootstrap.sh |
| orario | Container images | Docker HEALTHCHECK every 30 seconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app | uWSGI HTTP server listening on LD_SERVER_PORT (default 9090) |
| state change | Background worker | Huey task consumer running under supervisord |
| returned value | Utility and PWA routes | 200 JSON healthy or 500 unhealthy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container images | Management CLI | bootstrap.sh runs generate_secret_key, migrate, enable_wal, create_initial_superuser, migrate_tasks | chiama | bootstrap.sh:17 | python manage.py generate_secret_key |
| 2 | Management CLI | Secret key file | random Django secret key if absent | scrive | bookmarks/management/commands/generate_secret_key.py:21 | open(secret_key_file, "w") |
| 3 | Management CLI | Database | Django migrations and SQLite WAL journal mode | scrive | bootstrap.sh:19 | python manage.py migrate |
| 4 | Management CLI | User and profile | initial superuser from LD_SUPERUSER_NAME/PASSWORD | scrive | bookmarks/management/commands/create_initial_superuser.py:38 | user.save() |
| 5 | Management CLI | Huey task queue | migrated legacy background tasks | scrive | bootstrap.sh:25 | python manage.py migrate_tasks |
| 6 | Container images | Background worker | supervisord starting python manage.py run_huey -f | attiva | bootstrap.sh:37 | supervisord -c supervisord-tasks.conf |
| 7 | Container images | Web app | uwsgi serving bookmarks.wsgi:application on port 9090 | attiva | bootstrap.sh:39 | exec uwsgi --http |
| 8 | Secret key file | Web app | SECRET_KEY loaded by bookmarks.settings.prod | legge | bookmarks/settings/prod.py:20 | SECRET_KEY = f.read().strip() |
| 9 | Container images | Utility and PWA routes | Docker HEALTHCHECK curl GET /health every 30s | chiama | docker/default.Dockerfile:80 | curl -f http://localhost: |
| 10 | Database | Utility and PWA routes | default connection liveness check | legge | bookmarks/views/health.py:12 | connections["default"].ensure_connection() |

### Development asset live reload

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Static files, Utility and PWA routes, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Static files | Modified CSS, JS, or HTML file watched by Django autoreloader in DEBUG mode |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | browser reloads the page via window.location.reload() |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Static files | Utility and PWA routes | Django autoreload file_changed signal for CSS/JS/HTML | attiva | bookmarks/views/reload.py:54 | def handle_file_changed( |
| 2 | Utility and PWA routes | Browser | Server-Sent Events connected and file_change stream on /live_reload | trasferisce | bookmarks/views/reload.py:42 | content_type="text/event-stream" |
| 3 | Browser | Utility and PWA routes | EventSource connection from live-reload.js | chiama | bookmarks/static/live-reload.js:9 | new EventSource(RELOAD_URL) |

### CI testing and multi-architecture container release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI and release workflows, Github Actions, Local development and test environments, Container images, Docker Hub, GitHub Container Registry, GitHub, Dependabot, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Push to master, pull request, or manual workflow_dispatch |
| orario | Dependabot | Weekly npm security check for /docs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | updated release container images published |
| state change | GitHub Container Registry | updated release/test images and cache published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to master, pull request, or workflow_dispatch | attiva | .github/workflows/main.yaml:4 | pull_request: |
| 2 | Github Actions | CI and release workflows | execution of main.yaml, build.yaml, or build-test.yaml | attiva | .github/workflows/main.yaml:12 | runs-on: ubuntu-latest |
| 3 | CI and release workflows | Local development and test environments | pytest unit tests and Playwright E2E browser tests | chiama | .github/workflows/main.yaml:33 | uv run pytest -n auto |
| 4 | Docker Hub | Container images | node:22-alpine and python:3.13.7 base images | legge | docker/default.Dockerfile:2 | node:22-alpine |
| 5 | GitHub | Container images | latest uBlock Origin Lite release archive for plus images | legge | scripts/setup-ublock.sh:8 | uBlockOrigin/uBOL-home/releases |
| 6 | CI and release workflows | Container images | multi-arch Docker Buildx build of default, alpine, plus, and plus-alpine targets | chiama | .github/workflows/build.yaml:36 | docker/build-push-action@v6 |
| 7 | Container images | Docker Hub | pushed sissbruecker/linkding release images | scrive | .github/workflows/build.yaml:42 | sissbruecker/linkding:latest |
| 8 | Container images | GitHub Container Registry | pushed ghcr.io/sissbruecker/linkding images and buildcache | scrive | .github/workflows/build.yaml:44 | ghcr.io/sissbruecker/linkding:latest |
| 9 | Dependabot | Documentation site | weekly security update check on /docs npm packages | chiama | .github/dependabot.yml:4 | directory: "/docs" |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | pyproject.toml |
| npm-package | . | package.json |
| npm-package | docs | docs/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linkding | . | uv | pyproject.toml | uv.lock | python, markup, css, javascript, shell, xml | `[{"tool": "python", "version": ">=3.13", "declared_in": "pyproject.toml"}, {"tool": "python", "version": "3.13", "declared_in": ".github/workflows/main.yaml"}, {"tool": "python", "version": "3.13.7-slim-trixie", "declared_in": "docker/default.Dockerfile"}, {"tool": "python", "version": "3.13.7-alpine3.22", "declared_in": "docker/alpine.Dockerfile"}, {"tool": "python", "version": "3.13", "declared_in": ".devcontainer/devcontainer.json"}, {"tool": "uv", "version": "0.8.13", "declared_in": "docker/default.Dockerfile"}]` | python, django, djangorestframework, huey, mozilla-django-oidc, beautifulsoup4, bleach, bleach-allowlist, markdown, requests, waybackpy, uwsgi, supervisor, psycopg, sqlite, postgresql, pytest, pytest-django, pytest-xdist, playwright, coverage, cryptography, django-debug-toolbar, ruff, djlint, uv, docker, docker-compose, make, bash, single-file, chromium, readability | `{"command": "uv run manage.py runserver 127.0.0.1:8000", "declared_in": "Makefile:12", "port": 8000}` | `{"command": "uv run pytest -n auto", "declared_in": "Makefile:18", "runner": "pytest"}` |  |
| linkding-frontend | . | npm | package.json | package-lock.json | javascript, css | `[{"tool": "node", "version": "20", "declared_in": ".github/workflows/main.yaml"}, {"tool": "node", "version": "22-alpine", "declared_in": "docker/default.Dockerfile"}]` | javascript, css, esbuild, lit, @hotwired/turbo, @floating-ui/dom, prettier, npm |  |  | `{"command": "npm run build", "declared_in": "package.json:4"}` |
| linkding-docs | docs | npm | docs/package.json | docs/package-lock.json | typescript, javascript, astro, css, mdx, markdown |  | astro, @astrojs/starlight, @astrojs/check, typescript, sharp, npm | `{"command": "npm run dev", "declared_in": "docs/package.json:6", "port": 4321}` |  | `{"command": "npm run build", "declared_in": "docs/package.json:8"}` |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| static-asset | linkding-frontend | linkding | package.json:5, package.json:6, package.json:7, bookmarks/templates/shared/head.html:63, docker/default.Dockerfile:59 | package.json:5 | esbuild bundles bookmarks/frontend/index.js (or dev.js) and bookmarks/styles/theme-{light,dark}.css into bookmarks/static/ served by Django templates and uWSGI |
| script | linkding | linkding-frontend | Makefile:9, Makefile:26, Makefile:32, Makefile:40, .github/workflows/main.yaml:27, .github/workflows/main.yaml:59 | Makefile:9 | Makefile targets init, prepare-e2e, format, and frontend and GitHub Actions CI invoke npm install/ci, npm run build, npm run dev, and npx prettier |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | bookmarks/settings/base.py:283, bookmarks/settings/base.py:179 | sqlite | bookmarks/settings/base.py:284, bookmarks/settings/base.py:180, bookmarks/signals.py::extend_sqlite, bookmarks/management/commands/enable_wal.py::Command, bookmarks/management/commands/backup.py::Command, bookmarks/management/commands/full_backup.py::Command, bookmarks/management/commands/migrate_tasks.py::Command |  |
|  | database | bookmarks/settings/base.py:271, pyproject.toml:29, pyproject.toml:43 | postgresql | bookmarks/settings/base.py:273, scripts/run-postgres.sh, scripts/test-postgres.sh, scripts/test-environments/postgres/compose.yml |  |
| Bookmarked websites | servizio o API | bookmarks/services/http_client.py:286, bookmarks/services/singlefile.py:17 |  | bookmarks/services/website_loader.py::load_page, bookmarks/services/website_loader.py::detect_content_type, bookmarks/services/preview_image_loader.py::load_preview_image, bookmarks/services/assets.py::_create_pdf_snapshot, bookmarks/services/singlefile.py::create_snapshot |  |
|  | servizio o API | pyproject.toml:19, bookmarks/services/tasks.py:60, bookmarks/services/wayback.py:20 | internet-archive | bookmarks/services/tasks.py::_create_snapshot, bookmarks/services/wayback.py::generate_fallback_webarchive_url | https://web.archive.org |
| Google Favicon service | servizio o API | bookmarks/settings/base.py:300 | google | bookmarks/services/favicon_loader.py::load_favicon | https://t1.gstatic.com/faviconV2 |
| OpenID Connect provider | autenticazione | pyproject.toml:15, bookmarks/settings/base.py:215, bookmarks/urls.py:154 |  | bookmarks/settings/base.py:218, bookmarks/utils.py::generate_username, bookmarks/templates/registration/login.html:31 |  |
| Authentication proxy | autenticazione | bookmarks/settings/base.py:231, bookmarks/middlewares.py:15 |  | bookmarks/middlewares.py::CustomRemoteUserMiddleware |  |
|  | servizio o API | bookmarks/views/settings.py:144, scripts/setup-ublock.sh:8, scripts/generate-changelog.py:8 | github | bookmarks/views/settings.py::get_version_info, scripts/setup-ublock.sh, scripts/generate-changelog.py::load_releases_page | https://api.github.com |
|  | servizio o API | .github/workflows/main.yaml:12, .github/workflows/build.yaml:7, .github/workflows/build-test.yaml:7 | github.actions | .github/workflows/main.yaml, .github/workflows/build.yaml, .github/workflows/build-test.yaml |  |
|  | altro | docker/default.Dockerfile:2, docker/alpine.Dockerfile:14, docker-compose.yml:4, .github/workflows/build.yaml:42 | docker-hub | docker/default.Dockerfile, docker/alpine.Dockerfile, docker-compose.yml, install-linkding.sh, .github/workflows/build.yaml, scripts/build-docker.sh |  |
| GitHub Container Registry | altro | .github/workflows/build.yaml:25, .github/workflows/build-test.yaml:21 |  | .github/workflows/build.yaml, .github/workflows/build-test.yaml | https://ghcr.io |
|  | servizio o API | .github/dependabot.yml:2 | dependabot | .github/dependabot.yml |  |
|  | autenticazione | scripts/test-environments/authelia-oidc/compose.yml:30 | authelia | scripts/test-environments/authelia-oidc/compose.yml, scripts/test-environments/authelia-oidc/setup.sh |  |
|  | gateway | scripts/test-environments/authelia-oidc/compose.yml:42 | traefik | scripts/test-environments/authelia-oidc/compose.yml |  |
|  | servizio o API | docker/default.Dockerfile:101 | nodesource | docker/default.Dockerfile | https://deb.nodesource.com |

## 9. Entry points

### route

| module | method | path | literal | handler | at | auth | prefix_at | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linkding | GET | / | r"^$" | bookmarks/views/root.py::root | bookmarks/urls.py:23 |  |  |  |
| linkding | GET | /bookmarks | "bookmarks" | bookmarks/views/bookmarks.py::index | bookmarks/urls.py:25 | login_required |  |  |
| linkding | POST | /bookmarks | "bookmarks" | bookmarks/views/bookmarks.py::index | bookmarks/urls.py:25 | login_required |  |  |
| linkding | POST | /bookmarks/action | "bookmarks/action" | bookmarks/views/bookmarks.py::index_action | bookmarks/urls.py:27 | login_required |  |  |
| linkding | GET | /bookmarks/archived | "bookmarks/archived" | bookmarks/views/bookmarks.py::archived | bookmarks/urls.py:29 | login_required |  |  |
| linkding | POST | /bookmarks/archived | "bookmarks/archived" | bookmarks/views/bookmarks.py::archived | bookmarks/urls.py:29 | login_required |  |  |
| linkding | POST | /bookmarks/archived/action | "bookmarks/archived/action" | bookmarks/views/bookmarks.py::archived_action | bookmarks/urls.py:31 | login_required |  |  |
| linkding | GET | /bookmarks/shared | "bookmarks/shared" | bookmarks/views/bookmarks.py::shared | bookmarks/urls.py:35 |  |  |  |
| linkding | POST | /bookmarks/shared | "bookmarks/shared" | bookmarks/views/bookmarks.py::shared | bookmarks/urls.py:35 |  |  |  |
| linkding | POST | /bookmarks/shared/action | "bookmarks/shared/action" | bookmarks/views/bookmarks.py::shared_action | bookmarks/urls.py:37 | login_required |  |  |
| linkding | GET | /bookmarks/new | "bookmarks/new" | bookmarks/views/bookmarks.py::new | bookmarks/urls.py:41 | login_required |  |  |
| linkding | POST | /bookmarks/new | "bookmarks/new" | bookmarks/views/bookmarks.py::new | bookmarks/urls.py:41 | login_required |  |  |
| linkding | GET | /bookmarks/close | "bookmarks/close" | bookmarks/views/bookmarks.py::close | bookmarks/urls.py:42 | login_required |  |  |
| linkding | GET | /bookmarks/<int:bookmark_id>/edit | "bookmarks/<int:bookmark_id>/edit" | bookmarks/views/bookmarks.py::edit | bookmarks/urls.py:44 | login_required |  |  |
| linkding | POST | /bookmarks/<int:bookmark_id>/edit | "bookmarks/<int:bookmark_id>/edit" | bookmarks/views/bookmarks.py::edit | bookmarks/urls.py:44 | login_required |  |  |
| linkding | GET | /assets/<int:asset_id> | "assets/<int:asset_id>" | bookmarks/views/assets.py::view | bookmarks/urls.py:48 |  |  |  |
| linkding | GET | /assets/<int:asset_id>/read | "assets/<int:asset_id>/read" | bookmarks/views/assets.py::read | bookmarks/urls.py:53 |  |  |  |
| linkding | GET | /bundles | "bundles" | bookmarks/views/bundles.py::index | bookmarks/urls.py:58 | login_required |  |  |
| linkding | POST | /bundles/action | "bundles/action" | bookmarks/views/bundles.py::action | bookmarks/urls.py:59 | login_required |  |  |
| linkding | GET | /bundles/new | "bundles/new" | bookmarks/views/bundles.py::new | bookmarks/urls.py:60 | login_required |  |  |
| linkding | POST | /bundles/new | "bundles/new" | bookmarks/views/bundles.py::new | bookmarks/urls.py:60 | login_required |  |  |
| linkding | GET | /bundles/<int:bundle_id>/edit | "bundles/<int:bundle_id>/edit" | bookmarks/views/bundles.py::edit | bookmarks/urls.py:61 | login_required |  |  |
| linkding | POST | /bundles/<int:bundle_id>/edit | "bundles/<int:bundle_id>/edit" | bookmarks/views/bundles.py::edit | bookmarks/urls.py:61 | login_required |  |  |
| linkding | GET | /bundles/preview | "bundles/preview" | bookmarks/views/bundles.py::preview | bookmarks/urls.py:62 | login_required |  |  |
| linkding | POST | /bundles/preview | "bundles/preview" | bookmarks/views/bundles.py::preview | bookmarks/urls.py:62 | login_required |  |  |
| linkding | GET | /tags | "tags" | bookmarks/views/tags.py::tags_index | bookmarks/urls.py:64 | login_required |  |  |
| linkding | POST | /tags | "tags" | bookmarks/views/tags.py::tags_index | bookmarks/urls.py:64 | login_required |  |  |
| linkding | GET | /tags/new | "tags/new" | bookmarks/views/tags.py::tag_new | bookmarks/urls.py:65 | login_required |  |  |
| linkding | POST | /tags/new | "tags/new" | bookmarks/views/tags.py::tag_new | bookmarks/urls.py:65 | login_required |  |  |
| linkding | GET | /tags/<int:tag_id>/edit | "tags/<int:tag_id>/edit" | bookmarks/views/tags.py::tag_edit | bookmarks/urls.py:66 | login_required |  |  |
| linkding | POST | /tags/<int:tag_id>/edit | "tags/<int:tag_id>/edit" | bookmarks/views/tags.py::tag_edit | bookmarks/urls.py:66 | login_required |  |  |
| linkding | GET | /tags/merge | "tags/merge" | bookmarks/views/tags.py::tag_merge | bookmarks/urls.py:67 | login_required |  |  |
| linkding | POST | /tags/merge | "tags/merge" | bookmarks/views/tags.py::tag_merge | bookmarks/urls.py:67 | login_required |  |  |
| linkding | GET | /settings | "settings" | bookmarks/views/settings.py::general | bookmarks/urls.py:69 | login_required |  |  |
| linkding | GET | /settings/general | "settings/general" | bookmarks/views/settings.py::general | bookmarks/urls.py:70 | login_required |  |  |
| linkding | POST | /settings/update | "settings/update" | bookmarks/views/settings.py::update | bookmarks/urls.py:71 | login_required |  |  |
| linkding | GET | /settings/integrations | "settings/integrations" | bookmarks/views/settings.py::integrations | bookmarks/urls.py:73 | login_required |  |  |
| linkding | GET | /settings/integrations/create-api-token | "settings/integrations/create-api-token" | bookmarks/views/settings.py::create_api_token | bookmarks/urls.py:78 | login_required |  |  |
| linkding | POST | /settings/integrations/create-api-token | "settings/integrations/create-api-token" | bookmarks/views/settings.py::create_api_token | bookmarks/urls.py:78 | login_required |  |  |
| linkding | POST | /settings/integrations/delete-api-token | "settings/integrations/delete-api-token" | bookmarks/views/settings.py::delete_api_token | bookmarks/urls.py:83 | login_required |  |  |
| linkding | POST | /settings/import | "settings/import" | bookmarks/views/settings.py::bookmark_import | bookmarks/urls.py:87 | login_required |  |  |
| linkding | GET | /settings/export | "settings/export" | bookmarks/views/settings.py::bookmark_export | bookmarks/urls.py:88 | login_required |  |  |
| linkding | POST | /toasts/acknowledge | "toasts/acknowledge" | bookmarks/views/toasts.py::acknowledge | bookmarks/urls.py:90 | login_required |  |  |
| linkding | GET | /api/ | "api/" |  | bookmarks/urls.py:92 | token or session |  |  |
| linkding | GET | /api/bookmarks/ | class BookmarkViewSet( | bookmarks/api/routes.py::BookmarkViewSet | bookmarks/api/routes.py:34 | token or session | bookmarks/urls.py:93 |  |
| linkding | POST | /api/bookmarks/ | class BookmarkViewSet( | bookmarks/api/routes.py::BookmarkViewSet | bookmarks/api/routes.py:34 | token or session | bookmarks/urls.py:93 |  |
| linkding | GET | /api/bookmarks/<pk>/ | class BookmarkViewSet( | bookmarks/api/routes.py::BookmarkViewSet | bookmarks/api/routes.py:34 | token or session | bookmarks/urls.py:93 |  |
| linkding | PUT | /api/bookmarks/<pk>/ | class BookmarkViewSet( | bookmarks/api/routes.py::BookmarkViewSet | bookmarks/api/routes.py:34 | token or session | bookmarks/urls.py:93 |  |
| linkding | PATCH | /api/bookmarks/<pk>/ | class BookmarkViewSet( | bookmarks/api/routes.py::BookmarkViewSet | bookmarks/api/routes.py:34 | token or session | bookmarks/urls.py:93 |  |
| linkding | DELETE | /api/bookmarks/<pk>/ | class BookmarkViewSet( | bookmarks/api/routes.py::BookmarkViewSet | bookmarks/api/routes.py:34 | token or session | bookmarks/urls.py:93 |  |
| linkding | GET | /api/bookmarks/archived/ | def archived( | bookmarks/api/routes.py::BookmarkViewSet.archived | bookmarks/api/routes.py:85 | token or session | bookmarks/urls.py:93 |  |
| linkding | GET | /api/bookmarks/shared/ | def shared( | bookmarks/api/routes.py::BookmarkViewSet.shared | bookmarks/api/routes.py:89 | AllowAny | bookmarks/urls.py:93 |  |
| linkding | POST | /api/bookmarks/<pk>/archive/ | def archive( | bookmarks/api/routes.py::BookmarkViewSet.archive | bookmarks/api/routes.py:93 | token or session | bookmarks/urls.py:93 |  |
| linkding | POST | /api/bookmarks/<pk>/unarchive/ | def unarchive( | bookmarks/api/routes.py::BookmarkViewSet.unarchive | bookmarks/api/routes.py:99 | token or session | bookmarks/urls.py:93 |  |
| linkding | GET | /api/bookmarks/check/ | def check( | bookmarks/api/routes.py::BookmarkViewSet.check | bookmarks/api/routes.py:105 | token or session | bookmarks/urls.py:93 |  |
| linkding | POST | /api/bookmarks/singlefile/ | def singlefile( | bookmarks/api/routes.py::BookmarkViewSet.singlefile | bookmarks/api/routes.py:137 | token or session | bookmarks/urls.py:93 |  |
| linkding | GET | /api/bookmarks/<int:bookmark_id>/assets/ | class BookmarkAssetViewSet( | bookmarks/api/routes.py::BookmarkAssetViewSet | bookmarks/api/routes.py:169 | token or session | bookmarks/urls.py:95 |  |
| linkding | GET | /api/bookmarks/<int:bookmark_id>/assets/<pk>/ | class BookmarkAssetViewSet( | bookmarks/api/routes.py::BookmarkAssetViewSet | bookmarks/api/routes.py:169 | token or session | bookmarks/urls.py:95 |  |
| linkding | DELETE | /api/bookmarks/<int:bookmark_id>/assets/<pk>/ | class BookmarkAssetViewSet( | bookmarks/api/routes.py::BookmarkAssetViewSet | bookmarks/api/routes.py:169 | token or session | bookmarks/urls.py:95 |  |
| linkding | GET | /api/bookmarks/<int:bookmark_id>/assets/<pk>/download/ | def download( | bookmarks/api/routes.py::BookmarkAssetViewSet.download | bookmarks/api/routes.py:190 | token or session | bookmarks/urls.py:95 |  |
| linkding | POST | /api/bookmarks/<int:bookmark_id>/assets/upload/ | def upload( | bookmarks/api/routes.py::BookmarkAssetViewSet.upload | bookmarks/api/routes.py:208 | token or session | bookmarks/urls.py:95 |  |
| linkding | GET | /api/tags/ | class TagViewSet( | bookmarks/api/routes.py::TagViewSet | bookmarks/api/routes.py:240 | token or session | bookmarks/urls.py:98 |  |
| linkding | POST | /api/tags/ | class TagViewSet( | bookmarks/api/routes.py::TagViewSet | bookmarks/api/routes.py:240 | token or session | bookmarks/urls.py:98 |  |
| linkding | GET | /api/tags/<pk>/ | class TagViewSet( | bookmarks/api/routes.py::TagViewSet | bookmarks/api/routes.py:240 | token or session | bookmarks/urls.py:98 |  |
| linkding | DELETE | /api/tags/<pk>/ | class TagViewSet( | bookmarks/api/routes.py::TagViewSet | bookmarks/api/routes.py:240 | token or session | bookmarks/urls.py:98 |  |
| linkding | GET | /api/bundles/ | class BookmarkBundleViewSet( | bookmarks/api/routes.py::BookmarkBundleViewSet | bookmarks/api/routes.py:264 | token or session | bookmarks/urls.py:99 |  |
| linkding | POST | /api/bundles/ | class BookmarkBundleViewSet( | bookmarks/api/routes.py::BookmarkBundleViewSet | bookmarks/api/routes.py:264 | token or session | bookmarks/urls.py:99 |  |
| linkding | GET | /api/bundles/<pk>/ | class BookmarkBundleViewSet( | bookmarks/api/routes.py::BookmarkBundleViewSet | bookmarks/api/routes.py:264 | token or session | bookmarks/urls.py:99 |  |
| linkding | PUT | /api/bundles/<pk>/ | class BookmarkBundleViewSet( | bookmarks/api/routes.py::BookmarkBundleViewSet | bookmarks/api/routes.py:264 | token or session | bookmarks/urls.py:99 |  |
| linkding | PATCH | /api/bundles/<pk>/ | class BookmarkBundleViewSet( | bookmarks/api/routes.py::BookmarkBundleViewSet | bookmarks/api/routes.py:264 | token or session | bookmarks/urls.py:99 |  |
| linkding | DELETE | /api/bundles/<pk>/ | class BookmarkBundleViewSet( | bookmarks/api/routes.py::BookmarkBundleViewSet | bookmarks/api/routes.py:264 | token or session | bookmarks/urls.py:99 |  |
| linkding | GET | /api/user/profile/ | def profile( | bookmarks/api/routes.py::UserViewSet.profile | bookmarks/api/routes.py:260 | token or session | bookmarks/urls.py:100 |  |
| linkding | GET | /feeds/<str:feed_key>/all | "feeds/<str:feed_key>/all" | bookmarks/feeds.py::AllBookmarksFeed | bookmarks/urls.py:102 | feed_key |  |  |
| linkding | GET | /feeds/<str:feed_key>/unread | "feeds/<str:feed_key>/unread" | bookmarks/feeds.py::UnreadBookmarksFeed | bookmarks/urls.py:104 | feed_key |  |  |
| linkding | GET | /feeds/<str:feed_key>/shared | "feeds/<str:feed_key>/shared" | bookmarks/feeds.py::SharedBookmarksFeed | bookmarks/urls.py:107 | feed_key |  |  |
| linkding | GET | /feeds/shared | "feeds/shared" | bookmarks/feeds.py::PublicSharedBookmarksFeed | bookmarks/urls.py:109 |  |  |  |
| linkding | GET | /health | "health" | bookmarks/views/health.py::health | bookmarks/urls.py:111 |  |  |  |
| linkding | GET | /manifest.json | "manifest.json" | bookmarks/views/manifest.py::manifest | bookmarks/urls.py:113 |  |  |  |
| linkding | GET | /custom_css | "custom_css" | bookmarks/views/custom_css.py::custom_css | bookmarks/urls.py:115 |  |  |  |
| linkding | GET | /opensearch.xml | "opensearch.xml" | bookmarks/views/opensearch.py::opensearch | bookmarks/urls.py:117 |  |  |  |
| linkding | GET | /live_reload | "live_reload" | bookmarks/views/reload.py::live_reload | bookmarks/urls.py:124 |  |  | registered only when settings.DEBUG is True |
| linkding | GET | /login/ | "login/" | bookmarks/views/auth.py::LinkdingLoginView | bookmarks/urls.py:132 |  |  |  |
| linkding | POST | /login/ | "login/" | bookmarks/views/auth.py::LinkdingLoginView | bookmarks/urls.py:132 |  |  |  |
| linkding | POST | /logout/ | "logout/" |  | bookmarks/urls.py:136 |  |  |  |
| linkding | GET | /change-password/ | "change-password/" | bookmarks/views/auth.py::LinkdingPasswordChangeView | bookmarks/urls.py:138 | login_required |  |  |
| linkding | POST | /change-password/ | "change-password/" | bookmarks/views/auth.py::LinkdingPasswordChangeView | bookmarks/urls.py:138 | login_required |  |  |
| linkding | GET | /password-change-done/ | "password-change-done/" |  | bookmarks/urls.py:143 | login_required |  |  |
| linkding | GET | /admin/ | "admin/" |  | bookmarks/urls.py:150 | staff |  |  |
| linkding | GET | /admin/tasks/ | "tasks/" | bookmarks/admin.py::background_task_view | bookmarks/admin.py:85 | staff | bookmarks/urls.py:150 |  |
| linkding | GET | /oidc/* | "oidc/" |  | bookmarks/urls.py:154 |  |  | registered only when settings.LD_ENABLE_OIDC is True; mounts mozilla_django_oidc.urls |
| linkding | GET | /static/* | static-map = /static=static |  | uwsgi.ini:5 |  |  | served by uWSGI from static/, data/favicons/, and data/previews/ with CSP sandbox |
| linkding | GET | /robots.txt | static-map = /robots.txt=static/robots.txt |  | uwsgi.ini:8 |  |  |  |

### page

| kind | module | template | rendered_by | at | route | note |
| --- | --- | --- | --- | --- | --- | --- |
|  | linkding | bookmarks/templates/bookmarks/bookmark_page.html | bookmarks/views/bookmarks.py::render_bookmarks_view | bookmarks/views/bookmarks.py:165 | /bookmarks |  |
| turbo-frame | linkding | bookmarks/templates/bookmarks/details/modal.html | bookmarks/views/bookmarks.py::render_bookmarks_view | bookmarks/views/bookmarks.py:163 | /bookmarks |  |
|  | linkding | bookmarks/templates/bookmarks/new.html | bookmarks/views/bookmarks.py::new | bookmarks/views/bookmarks.py:234 | /bookmarks/new |  |
|  | linkding | bookmarks/templates/bookmarks/edit.html | bookmarks/views/bookmarks.py::edit | bookmarks/views/bookmarks.py:252 | /bookmarks/<int:bookmark_id>/edit |  |
|  | linkding | bookmarks/templates/bookmarks/close.html | bookmarks/views/bookmarks.py::close | bookmarks/views/bookmarks.py:427 | /bookmarks/close |  |
|  | linkding | bookmarks/templates/bookmarks/read.html | bookmarks/views/assets.py::read | bookmarks/views/assets.py:33 | /assets/<int:asset_id>/read |  |
|  | linkding | bookmarks/templates/bundles/index.html | bookmarks/views/bundles.py::index | bookmarks/views/bundles.py:19 | /bundles |  |
|  | linkding | bookmarks/templates/bundles/new.html | bookmarks/views/bundles.py::new | bookmarks/views/bundles.py:80 | /bundles/new |  |
|  | linkding | bookmarks/templates/bundles/edit.html | bookmarks/views/bundles.py::edit | bookmarks/views/bundles.py:87 | /bundles/<int:bundle_id>/edit |  |
| turbo-frame | linkding | bookmarks/templates/bundles/preview.html | bookmarks/views/bundles.py::preview | bookmarks/views/bundles.py:94 | /bundles/preview |  |
|  | linkding | bookmarks/templates/tags/index.html | bookmarks/views/tags.py::tags_index | bookmarks/views/tags.py:61 | /tags |  |
| turbo-frame | linkding | bookmarks/templates/tags/new.html | bookmarks/views/tags.py::tag_new | bookmarks/views/tags.py:85 | /tags/new |  |
| turbo-frame | linkding | bookmarks/templates/tags/edit.html | bookmarks/views/tags.py::tag_edit | bookmarks/views/tags.py:109 | /tags/<int:tag_id>/edit |  |
| turbo-frame | linkding | bookmarks/templates/tags/merge.html | bookmarks/views/tags.py::tag_merge | bookmarks/views/tags.py:168 | /tags/merge |  |
|  | linkding | bookmarks/templates/settings/general.html | bookmarks/views/settings.py::general | bookmarks/views/settings.py:51 | /settings/general |  |
|  | linkding | bookmarks/templates/settings/integrations.html | bookmarks/views/settings.py::integrations | bookmarks/views/settings.py:185 | /settings/integrations |  |
| turbo-frame | linkding | bookmarks/templates/settings/create_api_token_modal.html | bookmarks/views/settings.py::create_api_token | bookmarks/views/settings.py:223 | /settings/integrations/create-api-token |  |
|  | linkding | bookmarks/templates/registration/login.html | bookmarks/views/auth.py::LinkdingLoginView | bookmarks/views/auth.py:7 | /login/ |  |
|  | linkding | bookmarks/templates/registration/password_change_form.html | bookmarks/views/auth.py::LinkdingPasswordChangeView | bookmarks/views/auth.py:36 | /change-password/ |  |
|  | linkding | bookmarks/templates/registration/password_change_done.html |  | bookmarks/urls.py:144 | /password-change-done/ |  |
|  | linkding | bookmarks/templates/admin/background_tasks.html | bookmarks/admin.py::background_task_view | bookmarks/admin.py:74 | /admin/tasks/ |  |
| xml | linkding | bookmarks/templates/opensearch.xml | bookmarks/views/opensearch.py::opensearch | bookmarks/views/opensearch.py:9 | /opensearch.xml |  |
|  | linkding-docs | docs/src/content/docs/index.mdx |  | docs/astro.config.mjs:8 | / | Starlight docs collection serves 15 Markdown/MDX pages under docs/src/content/docs/ |

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| linkding | Django CLI entry point for runserver, migrate, run_huey, collectstatic, and custom management commands | manage.py::main | manage.py:7 |
| linkding | WSGI callable loaded by uwsgi.ini | bookmarks/wsgi.py::application | bookmarks/wsgi.py:13 |
| linkding | Generates CHANGELOG.md from GitHub Releases API | scripts/generate-changelog.py::generate_change_log | scripts/generate-changelog.py:38 |
| linkding-frontend | Production JS bundle entry registering Turbo, custom Lit web components, and keyboard shortcuts |  | bookmarks/frontend/index.js:1 |
| linkding-frontend | Development JS bundle entry adding ld-dev-tool |  | bookmarks/frontend/dev.js:2 |
| linkding-docs | Astro/Starlight documentation site entry configuration |  | docs/astro.config.mjs:6 |

### cli

| name | module | symbol | at |
| --- | --- | --- | --- |
| backup | linkding | bookmarks/management/commands/backup.py::Command | bookmarks/management/commands/backup.py:7 |
| create_initial_superuser | linkding | bookmarks/management/commands/create_initial_superuser.py::Command | bookmarks/management/commands/create_initial_superuser.py:10 |
| enable_wal | linkding | bookmarks/management/commands/enable_wal.py::Command | bookmarks/management/commands/enable_wal.py:10 |
| ensure_superuser | linkding | bookmarks/management/commands/ensure_superuser.py::Command | bookmarks/management/commands/ensure_superuser.py:5 |
| full_backup | linkding | bookmarks/management/commands/full_backup.py::Command | bookmarks/management/commands/full_backup.py:9 |
| generate_secret_key | linkding | bookmarks/management/commands/generate_secret_key.py::Command | bookmarks/management/commands/generate_secret_key.py:10 |
| import_netscape | linkding | bookmarks/management/commands/import_netscape.py::Command | bookmarks/management/commands/import_netscape.py:7 |
| migrate_tasks | linkding | bookmarks/management/commands/migrate_tasks.py::Command | bookmarks/management/commands/migrate_tasks.py:9 |

### task

| kind | module | symbol | at | queue |
| --- | --- | --- | --- | --- |
|  | linkding | bookmarks/services/tasks.py::_create_web_archive_snapshot_task | bookmarks/services/tasks.py:70 | huey/tasks.sqlite3 |
|  | linkding | bookmarks/services/tasks.py::_load_favicon_task | bookmarks/services/tasks.py:127 | huey/tasks.sqlite3 |
|  | linkding | bookmarks/services/tasks.py::_schedule_bookmarks_without_favicons_task | bookmarks/services/tasks.py:151 | huey/tasks.sqlite3 |
|  | linkding | bookmarks/services/tasks.py::_schedule_refresh_favicons_task | bookmarks/services/tasks.py:167 | huey/tasks.sqlite3 |
|  | linkding | bookmarks/services/tasks.py::_load_preview_image_task | bookmarks/services/tasks.py:182 | huey/tasks.sqlite3 |
|  | linkding | bookmarks/services/tasks.py::_schedule_bookmarks_without_previews_task | bookmarks/services/tasks.py:206 | huey/tasks.sqlite3 |
|  | linkding | bookmarks/services/tasks.py::_refresh_metadata_task | bookmarks/services/tasks.py:227 | huey/tasks.sqlite3 |
|  | linkding | bookmarks/services/tasks.py::_process_html_snapshots_task | bookmarks/services/tasks.py:304 | huey/tasks.sqlite3 |
| huey.on_startup | linkding | bookmarks/services/tasks.py::_process_html_snapshots_on_startup | bookmarks/services/tasks.py:328 | huey/tasks.sqlite3 |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| linkding | Django connection_created signal loads SQLite ICU extension | bookmarks/signals.py::extend_sqlite | bookmarks/signals.py:7 |
| linkding | Django post_delete on Bookmark removes preview image file | bookmarks/models.py::bookmark_deleted | bookmarks/models.py:117 |
| linkding | Django post_delete on BookmarkAsset removes asset file | bookmarks/models.py::bookmark_asset_deleted | bookmarks/models.py:173 |
| linkding | Django post_save on User creates UserProfile | bookmarks/models.py::create_user_profile | bookmarks/models.py:475 |
| linkding | Django post_save on User saves UserProfile | bookmarks/models.py::save_user_profile | bookmarks/models.py:481 |
| linkding | Django autoreload_started watches styles and bundle.js in DEBUG mode | bookmarks/views/reload.py::handle_auto_reload | bookmarks/views/reload.py:48 |
| linkding | Django file_changed pushes SSE reload events | bookmarks/views/reload.py::handle_file_changed | bookmarks/views/reload.py:54 |
| linkding-frontend | EventSource listener for dev live reload |  | bookmarks/static/live-reload.js:9 |

### test

| module | at | runner | scope | note |
| --- | --- | --- | --- | --- |
| linkding | bookmarks/tests/test_bookmarks_api.py | pytest | integration | representative of 80 unit/integration test files under bookmarks/tests/ |
| linkding | bookmarks/tests/test_bookmarks_tasks.py | pytest | unit |  |
| linkding | bookmarks/tests/test_http_client.py | pytest | unit |  |
| linkding | bookmarks/tests/test_oidc_support.py | pytest | integration |  |
| linkding | bookmarks/tests/test_auth_proxy_support.py | pytest | integration |  |
| linkding | bookmarks/tests_e2e/e2e_test_new_bookmark_form.py | pytest+playwright | ui | representative of 15 Playwright E2E test files under bookmarks/tests_e2e/ |
| linkding | bookmarks/tests_e2e/e2e_test_bookmark_page_bulk_edit.py | pytest+playwright | ui |  |
| linkding | bookmarks/tests_e2e/e2e_test_bookmark_details_modal.py | pytest+playwright | ui |  |
| linkding | bookmarks/tests_e2e/e2e_test_tag_management.py | pytest+playwright | ui |  |
| linkding | bookmarks/tests_e2e/e2e_test_settings_integrations.py | pytest+playwright | ui |  |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
|  | linkding | GET | / | bookmarks/templates/shared/layout.html:28 | bookmarks/views/root.py::root |
|  | linkding | POST | /toasts/acknowledge | bookmarks/templates/shared/layout.html:12 | bookmarks/views/toasts.py::acknowledge |
|  | linkding | GET | /login/ | bookmarks/templates/shared/layout.html:38 | bookmarks/views/auth.py::LinkdingLoginView |
|  | linkding | GET | /manifest.json | bookmarks/templates/shared/head.html:15 | bookmarks/views/manifest.py::manifest |
|  | linkding | GET | /opensearch.xml | bookmarks/templates/shared/head.html:19 | bookmarks/views/opensearch.py::opensearch |
|  | linkding | GET | /custom_css | bookmarks/templates/shared/head.html:56 | bookmarks/views/custom_css.py::custom_css |
|  | linkding | GET | /static/* | bookmarks/templates/shared/head.html:63 |  |
|  | linkding | GET | /live_reload | bookmarks/static/live-reload.js:9 | bookmarks/views/reload.py::live_reload |
|  | linkding | GET | /bookmarks/new | bookmarks/templates/shared/nav_menu.html:5 | bookmarks/views/bookmarks.py::new |
|  | linkding | GET | /bookmarks | bookmarks/templates/shared/nav_menu.html:11 | bookmarks/views/bookmarks.py::index |
|  | linkding | GET | /bookmarks/archived | bookmarks/templates/shared/nav_menu.html:14 | bookmarks/views/bookmarks.py::archived |
|  | linkding | GET | /bookmarks/shared | bookmarks/templates/shared/nav_menu.html:18 | bookmarks/views/bookmarks.py::shared |
|  | linkding | GET | /settings/general | bookmarks/templates/shared/nav_menu.html:35 | bookmarks/views/settings.py::general |
|  | linkding | GET | /settings/integrations | bookmarks/templates/shared/nav_menu.html:38 | bookmarks/views/settings.py::integrations |
|  | linkding | GET | /admin/ | bookmarks/templates/shared/nav_menu.html:42 |  |
|  | linkding | POST | /logout/ | bookmarks/templates/shared/nav_menu.html:48 |  |
|  | linkding | POST | /login/ | bookmarks/templates/registration/login.html:12 | bookmarks/views/auth.py::LinkdingLoginView |
|  | linkding | GET | /oidc/* | bookmarks/templates/registration/login.html:31 |  |
|  | linkding | POST | /change-password/ | bookmarks/templates/registration/password_change_form.html:11 | bookmarks/views/auth.py::LinkdingPasswordChangeView |
|  | linkding | POST | /bookmarks/action | bookmarks/templates/bookmarks/bookmark_page.html:25 | bookmarks/views/bookmarks.py::index_action |
|  | linkding | POST | /bookmarks/archived/action | bookmarks/templates/bookmarks/bookmark_page.html:25 | bookmarks/views/bookmarks.py::archived_action |
|  | linkding | POST | /bookmarks/shared/action | bookmarks/templates/bookmarks/bookmark_page.html:25 | bookmarks/views/bookmarks.py::shared_action |
|  | linkding | POST | /bookmarks | bookmarks/templates/bookmarks/search.html:25 | bookmarks/views/bookmarks.py::index |
|  | linkding | POST | /bookmarks/archived | bookmarks/templates/bookmarks/search.html:25 | bookmarks/views/bookmarks.py::archived |
|  | linkding | POST | /bookmarks/shared | bookmarks/templates/bookmarks/search.html:25 | bookmarks/views/bookmarks.py::shared |
|  | linkding | GET | /bookmarks/<int:bookmark_id>/edit | bookmarks/templates/bookmarks/bookmark_list.html:86 | bookmarks/views/bookmarks.py::edit |
|  | linkding | POST | /bookmarks/new | bookmarks/templates/bookmarks/new.html:12 | bookmarks/views/bookmarks.py::new |
|  | linkding | POST | /bookmarks/<int:bookmark_id>/edit | bookmarks/templates/bookmarks/edit.html:12 | bookmarks/views/bookmarks.py::edit |
|  | linkding | GET | /api/bookmarks/check/ | bookmarks/templates/bookmarks/form.html:136 | bookmarks/api/routes.py::BookmarkViewSet.check |
|  | linkding | GET | /api/bookmarks/check/ | bookmarks/templates/bookmarks/form.html:194 | bookmarks/api/routes.py::BookmarkViewSet.check |
|  | linkding-frontend | GET | /api/bookmarks/ | bookmarks/frontend/api.js:17 | bookmarks/api/routes.py::BookmarkViewSet |
|  | linkding-frontend | GET | /api/bookmarks/archived/ | bookmarks/frontend/api.js:17 | bookmarks/api/routes.py::BookmarkViewSet.archived |
|  | linkding-frontend | GET | /api/bookmarks/shared/ | bookmarks/frontend/api.js:17 | bookmarks/api/routes.py::BookmarkViewSet.shared |
|  | linkding-frontend | GET | /api/tags/ | bookmarks/frontend/api.js:25 | bookmarks/api/routes.py::TagViewSet |
|  | linkding-frontend | GET | /bookmarks/new | bookmarks/frontend/shortcuts.js:60 | bookmarks/views/bookmarks.py::new |
|  | linkding-frontend | POST | /settings/update | bookmarks/frontend/components/dev-tool.js:216 | bookmarks/views/settings.py::update |
|  | linkding | GET | /assets/<int:asset_id> | bookmarks/templates/bookmarks/details/assets.html:18 | bookmarks/views/assets.py::view |
|  | linkding | GET | /assets/<int:asset_id>/read | bookmarks/templates/bookmarks/details/form.html:23 | bookmarks/views/assets.py::read |
|  | linkding | GET | /bundles | bookmarks/templates/bookmarks/bundle_section.html:14 | bookmarks/views/bundles.py::index |
|  | linkding | GET | /bundles/new | bookmarks/templates/bookmarks/bundle_section.html:18 | bookmarks/views/bundles.py::new |
|  | linkding | POST | /bundles/action | bookmarks/templates/bundles/index.html:14 | bookmarks/views/bundles.py::action |
|  | linkding | GET | /bundles/<int:bundle_id>/edit | bookmarks/templates/bundles/index.html:38 | bookmarks/views/bundles.py::edit |
|  | linkding | POST | /bundles/new | bookmarks/templates/bundles/new.html:13 | bookmarks/views/bundles.py::new |
|  | linkding | POST | /bundles/<int:bundle_id>/edit | bookmarks/templates/bundles/edit.html:13 | bookmarks/views/bundles.py::edit |
|  | linkding | GET | /bundles/preview | bookmarks/templates/bundles/form.html:57 | bookmarks/views/bundles.py::preview |
|  | linkding | GET | /tags | bookmarks/templates/bookmarks/tag_section.html:14 | bookmarks/views/tags.py::tags_index |
|  | linkding | GET | /tags/new | bookmarks/templates/tags/index.html:13 | bookmarks/views/tags.py::tag_new |
|  | linkding | GET | /tags/merge | bookmarks/templates/tags/index.html:16 | bookmarks/views/tags.py::tag_merge |
|  | linkding | POST | /tags | bookmarks/templates/tags/index.html:77 | bookmarks/views/tags.py::tags_index |
|  | linkding | GET | /tags/<int:tag_id>/edit | bookmarks/templates/tags/index.html:102 | bookmarks/views/tags.py::tag_edit |
|  | linkding | POST | /tags/new | bookmarks/templates/tags/new.html:3 | bookmarks/views/tags.py::tag_new |
|  | linkding | POST | /tags/<int:tag_id>/edit | bookmarks/templates/tags/edit.html:3 | bookmarks/views/tags.py::tag_edit |
|  | linkding | POST | /tags/merge | bookmarks/templates/tags/merge.html:4 | bookmarks/views/tags.py::tag_merge |
|  | linkding | GET | /change-password/ | bookmarks/templates/settings/general.html:15 | bookmarks/views/auth.py::LinkdingPasswordChangeView |
|  | linkding | POST | /settings/update | bookmarks/templates/settings/general.html:17 | bookmarks/views/settings.py::update |
|  | linkding | POST | /settings/import | bookmarks/templates/settings/general.html:294 | bookmarks/views/settings.py::bookmark_import |
|  | linkding | GET | /settings/export | bookmarks/templates/settings/general.html:325 | bookmarks/views/settings.py::bookmark_export |
|  | linkding | POST | /settings/integrations/delete-api-token | bookmarks/templates/settings/integrations.html:129 | bookmarks/views/settings.py::delete_api_token |
|  | linkding | GET | /settings/integrations/create-api-token | bookmarks/templates/settings/integrations.html:161 | bookmarks/views/settings.py::create_api_token |
|  | linkding | POST | /settings/integrations/create-api-token | bookmarks/templates/settings/create_api_token_modal.html:3 | bookmarks/views/settings.py::create_api_token |
|  | linkding | GET | /feeds/<str:feed_key>/all | bookmarks/templates/settings/integrations.html:191 | bookmarks/feeds.py::AllBookmarksFeed |
|  | linkding | GET | /feeds/<str:feed_key>/unread | bookmarks/templates/settings/integrations.html:194 | bookmarks/feeds.py::UnreadBookmarksFeed |
|  | linkding | GET | /feeds/<str:feed_key>/shared | bookmarks/templates/settings/integrations.html:197 | bookmarks/feeds.py::SharedBookmarksFeed |
|  | linkding | GET | /feeds/shared | bookmarks/templates/settings/integrations.html:200 | bookmarks/feeds.py::PublicSharedBookmarksFeed |
| redirect | linkding | GET | /bookmarks/close | bookmarks/views/bookmarks.py:227 | bookmarks/views/bookmarks.py::close |
| redirect | linkding | GET | /bookmarks/shared | bookmarks/views/root.py:15 | bookmarks/views/bookmarks.py::shared |
| redirect | linkding | GET | /bookmarks | bookmarks/views/root.py:18 | bookmarks/views/bookmarks.py::index |
|  | linkding | GET | /admin/tasks/ | bookmarks/admin.py:103 | bookmarks/admin.py::background_task_view |
| healthcheck | linkding | GET | /health | docker/default.Dockerfile:80 | bookmarks/views/health.py::health |
| healthcheck | linkding | GET | /health | docker/alpine.Dockerfile:85 | bookmarks/views/health.py::health |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| GET |  | Bookmarked websites | SSRF-guarded streaming GET of page head for title, meta description, and og:image | bookmarks/services/website_loader.py:103 |
| HEAD |  | Bookmarked websites | SSRF-guarded HEAD request to detect PDF vs HTML content type | bookmarks/services/website_loader.py:156 |
| GET |  | Bookmarked websites | SSRF-guarded fallback GET to detect content type when HEAD fails | bookmarks/services/website_loader.py:169 |
| GET |  | Bookmarked websites | SSRF-guarded streaming download of Open Graph preview image up to LD_PREVIEW_MAX_SIZE | bookmarks/services/preview_image_loader.py:38 |
| GET |  | Bookmarked websites | SSRF-guarded streaming download of PDF snapshot up to LD_SNAPSHOT_PDF_MAX_SIZE | bookmarks/services/assets.py:103 |
|  |  | Bookmarked websites | spawns single-file CLI with Chromium and uBlock Origin Lite to archive HTML snapshot | bookmarks/services/singlefile.py:27 |
|  |  | internet-archive | Wayback Machine Save API request via waybackpy | bookmarks/services/tasks.py:60 |
| GET |  | google | downloads domain favicon from LD_FAVICON_PROVIDER (default Google t1.gstatic.com/faviconV2) | bookmarks/services/favicon_loader.py:76 |
| GET | /repos/sissbruecker/linkding/releases/latest | github | hourly cached check of latest linkding release on General settings page | bookmarks/views/settings.py:146 |
| GET | /repos/uBlockOrigin/uBOL-home/releases | github | downloads latest uBlock Origin Lite Chromium release during plus Docker builds | scripts/setup-ublock.sh:8 |
| GET | /repos/sissbruecker/linkding/releases | github | fetches release history to build CHANGELOG.md | scripts/generate-changelog.py:9 |
|  |  | OpenID Connect provider | OIDC authorization, token, userinfo, and JWKS endpoints via mozilla-django-oidc | bookmarks/settings/base.py:218 |
|  |  | docker-hub | pulls node:22-alpine and python:3.13.7-slim-trixie base images | docker/default.Dockerfile:2 |
| GET |  | nodesource | installs Node 22 APT repository for single-file-cli in linkding-plus image | docker/default.Dockerfile:101 |
|  |  | docker-hub | pushes multi-arch sissbruecker/linkding release images | .github/workflows/build.yaml:36 |
|  |  | GitHub Container Registry | pushes multi-arch ghcr.io/sissbruecker/linkding release images and build cache | .github/workflows/build.yaml:44 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/bookmarks_bookmark | Django SQL table (SQLite or PostgreSQL) | bookmarks/models.py:53 | entità | bookmarks/services/bookmarks.py::create_bookmark, bookmarks/services/bookmarks.py::update_bookmark, bookmarks/services/bookmarks.py::archive_bookmark, bookmarks/services/bookmarks.py::unarchive_bookmark, bookmarks/services/bookmarks.py::delete_bookmarks, bookmarks/services/bookmarks.py::tag_bookmarks, bookmarks/services/bookmarks.py::untag_bookmarks, bookmarks/services/bookmarks.py::mark_bookmarks_as_read, bookmarks/services/bookmarks.py::mark_bookmarks_as_unread, bookmarks/services/bookmarks.py::share_bookmarks, bookmarks/services/bookmarks.py::unshare_bookmarks, bookmarks/services/importer.py::import_netscape_html, bookmarks/services/tasks.py::_create_snapshot, bookmarks/services/tasks.py::_load_favicon_task, bookmarks/services/tasks.py::_load_preview_image_task, bookmarks/services/tasks.py::_refresh_metadata_task, bookmarks/services/assets.py::create_snapshot, bookmarks/views/bookmarks.py::update_state, bookmarks/admin.py::AdminBookmark | bookmarks/queries.py::query_bookmarks, bookmarks/queries.py::query_archived_bookmarks, bookmarks/queries.py::query_shared_bookmarks, bookmarks/models.py::Bookmark.query_existing, bookmarks/views/access.py::bookmark_read, bookmarks/views/access.py::bookmark_write, bookmarks/views/settings.py::bookmark_export, bookmarks/api/routes.py::BookmarkViewSet, bookmarks/feeds.py::BaseBookmarksFeed |
| database/bookmarks_bookmarkasset | Django SQL table | bookmarks/models.py:129 | entità | bookmarks/services/assets.py::create_snapshot, bookmarks/services/assets.py::upload_snapshot, bookmarks/services/assets.py::upload_asset, bookmarks/services/assets.py::remove_asset, bookmarks/services/tasks.py::create_html_snapshot, bookmarks/services/tasks.py::create_html_snapshots | bookmarks/views/access.py::asset_read, bookmarks/views/access.py::asset_write, bookmarks/services/tasks.py::_get_next_pending_asset, bookmarks/api/routes.py::BookmarkAssetViewSet, bookmarks/admin.py::AdminBookmarkAsset |
| database/bookmarks_tag | Django SQL table | bookmarks/models.py:21 | entità | bookmarks/services/tags.py::get_or_create_tags, bookmarks/services/tags.py::get_or_create_tag, bookmarks/services/importer.py::_create_missing_tags, bookmarks/forms.py::TagForm, bookmarks/views/tags.py::tags_index, bookmarks/views/tags.py::tag_merge, bookmarks/api/routes.py::TagViewSet, bookmarks/admin.py::AdminTag | bookmarks/queries.py::query_bookmark_tags, bookmarks/queries.py::query_archived_bookmark_tags, bookmarks/queries.py::query_shared_bookmark_tags, bookmarks/queries.py::get_user_tags, bookmarks/views/tags.py::tags_index, bookmarks/api/routes.py::TagViewSet |
| database/bookmarks_bookmarkbundle | Django SQL table | bookmarks/models.py:183 | entità | bookmarks/services/bundles.py::create_bundle, bookmarks/services/bundles.py::move_bundle, bookmarks/services/bundles.py::delete_bundle, bookmarks/views/bundles.py::_handle_edit, bookmarks/api/routes.py::BookmarkBundleViewSet | bookmarks/views/access.py::bundle_write, bookmarks/views/bundles.py::index, bookmarks/views/contexts.py::BundlesContext, bookmarks/models.py::BookmarkSearch.from_request, bookmarks/api/routes.py::BookmarkBundleViewSet |
| database/auth_user | Django auth_user SQL table | bookmarks/settings/base.py:44 | entità | bookmarks/management/commands/create_initial_superuser.py::Command, bookmarks/management/commands/ensure_superuser.py::Command, bookmarks/views/auth.py::LinkdingPasswordChangeView, bookmarks/admin.py::AdminCustomUser | bookmarks/queries.py::query_shared_bookmark_users, bookmarks/views/auth.py::LinkdingLoginView, bookmarks/middlewares.py::LinkdingMiddleware, bookmarks/management/commands/import_netscape.py::Command |
| database/bookmarks_userprofile | Django SQL table | bookmarks/models.py:348 | entità | bookmarks/models.py::create_user_profile, bookmarks/models.py::save_user_profile, bookmarks/views/settings.py::update_profile, bookmarks/views/bookmarks.py::search_action, bookmarks/admin.py::AdminUserProfileInline | bookmarks/middlewares.py::LinkdingMiddleware, bookmarks/views/custom_css.py::custom_css, bookmarks/views/settings.py::general, bookmarks/api/routes.py::UserViewSet.profile |
| database/bookmarks_apitoken | Django SQL table | bookmarks/models.py:518 | entità | bookmarks/views/settings.py::create_api_token, bookmarks/views/settings.py::delete_api_token, bookmarks/admin.py::AdminApiToken | bookmarks/api/auth.py::LinkdingTokenAuthentication, bookmarks/views/settings.py::integrations, bookmarks/views/access.py::api_token_write |
| database/bookmarks_feedtoken | Django SQL table | bookmarks/models.py:492 | entità | bookmarks/views/settings.py::integrations, bookmarks/admin.py::AdminFeedToken | bookmarks/feeds.py::BaseBookmarksFeed.get_object, bookmarks/views/settings.py::integrations |
| database/bookmarks_globalsettings | Django singleton SQL table | bookmarks/models.py:541 | entità | bookmarks/views/settings.py::update_global_settings | bookmarks/models.py::GlobalSettings.get, bookmarks/middlewares.py::LinkdingMiddleware, bookmarks/views/root.py::root, bookmarks/views/settings.py::general |
| database/bookmarks_toast | Django SQL table | bookmarks/models.py:485 | entità | bookmarks/views/toasts.py::acknowledge, bookmarks/admin.py::AdminToast | bookmarks/context_processors.py::toasts, bookmarks/views/access.py::toast_write |
| huey/tasks.sqlite3 | SQLite-backed Huey task queue at data/tasks.sqlite3 | bookmarks/settings/base.py:180 | coda | bookmarks/services/tasks.py::create_web_archive_snapshot, bookmarks/services/tasks.py::load_favicon, bookmarks/services/tasks.py::schedule_bookmarks_without_favicons, bookmarks/services/tasks.py::schedule_refresh_favicons, bookmarks/services/tasks.py::load_preview_image, bookmarks/services/tasks.py::schedule_bookmarks_without_previews, bookmarks/services/tasks.py::refresh_metadata, bookmarks/services/tasks.py::_trigger_html_snapshot_processing, bookmarks/management/commands/migrate_tasks.py::Command | supervisord-tasks.conf:9, supervisord-all.conf:21, Makefile:15, bookmarks/admin.py::TaskPaginator.enqueued_items |
| files/data/assets | directory of gzipped HTML/PDF snapshots and uploaded bookmark assets | bookmarks/settings/base.py:323 | filesystem | bookmarks/services/assets.py::_create_html_snapshot, bookmarks/services/assets.py::_create_pdf_snapshot, bookmarks/services/assets.py::upload_snapshot, bookmarks/services/assets.py::upload_asset, bookmarks/models.py::bookmark_asset_deleted | bookmarks/services/assets.py::open_asset_file, bookmarks/services/assets.py::stream_asset_file, bookmarks/management/commands/full_backup.py::Command |
| files/data/favicons | directory of cached favicon images served under /static | bookmarks/settings/base.py:302 | filesystem | bookmarks/services/favicon_loader.py::load_favicon | uwsgi.ini:6, bookmarks/settings/dev.py:27, bookmarks/management/commands/full_backup.py::Command |
| files/data/previews | directory of cached preview images served under /static | bookmarks/settings/base.py:311 | filesystem | bookmarks/services/preview_image_loader.py::load_preview_image, bookmarks/models.py::bookmark_deleted | uwsgi.ini:7, bookmarks/settings/dev.py:28, bookmarks/management/commands/full_backup.py::Command |
| files/data/secretkey.txt | generated production Django secret key file | bookmarks/management/commands/generate_secret_key.py:14 | filesystem | bookmarks/management/commands/generate_secret_key.py::Command | bookmarks/settings/prod.py:19 |
| files/data/db.sqlite3 | default SQLite database file | bookmarks/settings/base.py:284 | filesystem | bookmarks/management/commands/enable_wal.py::Command, bookmarks/management/commands/migrate_tasks.py::Command | bookmarks/management/commands/backup.py::Command, bookmarks/management/commands/full_backup.py::Command |
| cookies/ld_sessionid | Django session cookie | bookmarks/settings/base.py:123 | entità | bookmarks/views/auth.py::LinkdingLoginView, bookmarks/views/settings.py::create_api_token | bookmarks/views/settings.py::integrations, bookmarks/middlewares.py::LinkdingMiddleware |
| cookies/ld_csrftoken | Django CSRF cookie | bookmarks/settings/base.py:121 | entità | bookmarks/settings/base.py:60 | bookmarks/settings/base.py:60 |
| localStorage/searchHistory | browser localStorage JSON object of recent bookmark searches | bookmarks/frontend/utils/search-history.js:1 | entità | bookmarks/frontend/utils/search-history.js::SearchHistory | bookmarks/frontend/utils/search-history.js::SearchHistory, bookmarks/frontend/components/search-autocomplete.js::SearchAutocomplete |

## 13. Configuration

| declared_in | key | reads | value |
| --- | --- | --- | --- |
| manage.py:8, bookmarks/wsgi.py:11, uwsgi.ini:3, pytest.ini:2 | DJANGO_SETTINGS_MODULE | manage.py:8, bookmarks/wsgi.py:11 |  |
| bookmarks/settings/base.py:111, uwsgi.ini:19 | LD_CONTEXT_PATH | bookmarks/urls.py:162, bookmarks/admin.py:94, bookmarks/middlewares.py:65, bookmarks/views/manifest.py:12 |  |
| bookmarks/settings/base.py:263 | LD_DB_ENGINE | bookmarks/settings/base.py:271 | sqlite |
| bookmarks/settings/base.py:264 | LD_DB_HOST | bookmarks/settings/base.py:277 | localhost |
| bookmarks/settings/base.py:265 | LD_DB_DATABASE | bookmarks/settings/base.py:274 | linkding |
| bookmarks/settings/base.py:266 | LD_DB_USER | bookmarks/settings/base.py:275 | linkding |
| bookmarks/settings/base.py:267 | LD_DB_PASSWORD | bookmarks/settings/base.py:276 |  |
| bookmarks/settings/base.py:268 | LD_DB_PORT | bookmarks/settings/base.py:278 |  |
| bookmarks/settings/base.py:269 | LD_DB_OPTIONS | bookmarks/settings/base.py:279, bookmarks/settings/base.py:285 |  |
| bookmarks/management/commands/create_initial_superuser.py:15 | LD_SUPERUSER_NAME | bookmarks/management/commands/create_initial_superuser.py:15 |  |
| bookmarks/management/commands/create_initial_superuser.py:16 | LD_SUPERUSER_PASSWORD | bookmarks/management/commands/create_initial_superuser.py:16 |  |
| bookmarks/settings/base.py:210 | LD_ENABLE_OIDC | bookmarks/urls.py:153, bookmarks/views/auth.py:21 |  |
| bookmarks/settings/base.py:231 | LD_ENABLE_AUTH_PROXY | bookmarks/settings/base.py:242 |  |
| bookmarks/settings/base.py:237 | LD_AUTH_PROXY_USERNAME_HEADER | bookmarks/middlewares.py:16 |  |
| bookmarks/settings/base.py:240 | LD_AUTH_PROXY_LOGOUT_URL | bookmarks/settings/base.py:249 |  |
| bookmarks/settings/base.py:202 | LD_DISABLE_LOGIN_FORM | bookmarks/views/auth.py:22 |  |
| bookmarks/settings/base.py:170, bootstrap.sh:36 | LD_DISABLE_BACKGROUND_TASKS | bookmarks/services/tasks.py:44, bookmarks/services/tasks.py:110, bookmarks/services/tasks.py:117, bookmarks/services/tasks.py:222, bookmarks/services/tasks.py:247 |  |
| bookmarks/settings/base.py:325, docker/default.Dockerfile:116 | LD_ENABLE_SNAPSHOTS | bookmarks/services/tasks.py:247, bookmarks/views/settings.py:34, bookmarks/views/contexts.py:241, bookmarks/views/contexts.py:590 |  |
| bookmarks/settings/base.py:331 | LD_DISABLE_ASSET_UPLOAD | bookmarks/api/routes.py:138, bookmarks/api/routes.py:209, bookmarks/views/bookmarks.py:288, bookmarks/views/contexts.py:591 |  |
| bookmarks/settings/base.py:301 | LD_FAVICON_PROVIDER | bookmarks/services/favicon_loader.py:71 |  |
| bookmarks/settings/base.py:167 | LD_ALLOWED_INTERNAL_HOSTS | bookmarks/services/http_client.py:176 |  |
| bookmarks/settings/base.py:258 | LD_CORS_ALLOWED_ORIGINS | bookmarks/middlewares.py:67 |  |
| bookmarks/settings/base.py:253 | LD_CSRF_TRUSTED_ORIGINS | bookmarks/settings/base.py:254 |  |
| bootstrap.sh:32 | LD_SUPERVISOR_MANAGED | bootstrap.sh:32 |  |
| bootstrap.sh:4, supervisord-all.conf:9 | LD_SERVER_HOST | bootstrap.sh:39, supervisord-all.conf:9 |  |
| bootstrap.sh:5, supervisord-all.conf:9, docker/default.Dockerfile:80 | LD_SERVER_PORT | bootstrap.sh:39, supervisord-all.conf:9 |  |
| bookmarks/settings/prod.py:26 | HOST_NAME | bookmarks/settings/prod.py:27 |  |
| bookmarks/settings/base.py:130 | TZ | bookmarks/settings/base.py:130 | UTC |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | configured_in | before | needs | in_daodan | surface | port | note | whole_system | also_in | targets | shell | from_docs | interactive | port_in | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | linkding |  |  | . | uv, run, pytest, -n, auto | ci | dichiarato | .github/workflows/main.yaml:33 | uv run pytest -n auto | Runs the Django unit and integration test suite in parallel under pytest in CI. | pytest | integration | pytest.ini:1 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/main.yaml:27"}, {"root": ".", "argv": ["uv", "sync"], "declared_in": ".github/workflows/main.yaml:30"}, {"root": ".", "argv": ["mkdir", "data"], "declared_in": ".github/workflows/main.yaml:31"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/main.yaml:18"}, {"name": "uv", "at": ".github/workflows/main.yaml:20"}, {"name": "node", "at": ".github/workflows/main.yaml:24"}], "files": [{"name": "pytest.ini", "at": "pytest.ini:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | linkding | Web app |  | . | uv, run, pytest, bookmarks/tests_e2e, -n, auto, -o, python_files=e2e_test_*.py | ci | dichiarato | .github/workflows/main.yaml:62 | uv run pytest bookmarks/tests_e2e -n auto | Runs the 15 Playwright headless Chromium E2E browser test files in CI against Django LiveServerTestCase. | pytest | ui | pytest.ini:1 | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/main.yaml:51"}, {"root": ".", "argv": ["uv", "sync"], "declared_in": ".github/workflows/main.yaml:54"}, {"root": ".", "argv": ["uv", "run", "playwright", "install", "chromium"], "declared_in": ".github/workflows/main.yaml:55"}, {"root": ".", "argv": ["mkdir", "data"], "declared_in": ".github/workflows/main.yaml:56"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/main.yaml:59"}, {"root": ".", "argv": ["uv", "run", "manage.py", "collectstatic"], "declared_in": ".github/workflows/main.yaml:60"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/main.yaml:42"}, {"name": "uv", "at": ".github/workflows/main.yaml:44"}, {"name": "node", "at": ".github/workflows/main.yaml:48"}], "env": [{"name": "DJANGO_ALLOW_ASYNC_UNSAFE", "at": "bookmarks/tests_e2e/helpers.py:11"}]}` | not measured | web |  | LiveServerTestCase binds an ephemeral localhost port per worker. |  |  |  |  |  |  |  |  |
| tests | linkding |  |  | . | make, test | project | dichiarato | Makefile:17 | test: | Makefile target running the unit and integration pytest suite. | pytest | integration | pytest.ini:1 | `[{"root": ".", "argv": ["make", "init"], "declared_in": "Makefile:5"}]` | `{"tools": [{"name": "make", "at": "Makefile:17"}, {"name": "uv", "at": "Makefile:18"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | linkding |  | Makefile | . | uv, run, pytest, -n, auto | project | dichiarato | Makefile:18 | uv run pytest -n auto | Runs all 80 unit and integration test files in parallel using pytest-django and pytest-xdist. | pytest | integration | pytest.ini:1 |  | `{"tools": [{"name": "uv", "at": "Makefile:18"}], "commands": [{"name": "uv sync", "at": "Makefile:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | linkding | Web app |  | . | make, e2e | project | dichiarato | Makefile:35 | e2e: | Makefile target that runs make prepare-e2e (static assets and Chromium) then runs Playwright E2E browser tests. | pytest | ui | pytest.ini:1 |  | `{"tools": [{"name": "make", "at": "Makefile:35"}, {"name": "uv", "at": "Makefile:37"}]}` | not measured | web |  |  |  |  |  |  |  |  |  |  |
| tests | linkding | Web app | Makefile | . | uv, run, pytest, bookmarks/tests_e2e, -n, auto, -o, python_files=e2e_test_*.py | project | dichiarato | Makefile:37 | uv run pytest bookmarks/tests_e2e -n auto | Runs Playwright Chromium browser E2E tests against LiveServerTestCase. | pytest | ui | pytest.ini:1 | `[{"root": ".", "argv": ["uv", "run", "playwright", "install", "chromium"], "declared_in": "Makefile:30"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": "Makefile:32"}, {"root": ".", "argv": ["uv", "run", "manage.py", "collectstatic", "--no-input"], "declared_in": "Makefile:33"}]` | `{"tools": [{"name": "uv", "at": "Makefile:37"}], "env": [{"name": "DJANGO_ALLOW_ASYNC_UNSAFE", "at": "bookmarks/tests_e2e/helpers.py:11"}]}` | not measured | web |  |  |  |  |  |  |  |  |  |  |
| tests | linkding |  |  | . | ./scripts/coverage.sh | project | dichiarato | scripts/coverage.sh:4 | uv run coverage run manage.py test | Runs the Django test suite under coverage.py and prints a sorted coverage report. | django | integration | .coveragerc:1 |  | `{"tools": [{"name": "uv", "at": "scripts/coverage.sh:4"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | linkding |  | scripts/coverage.sh | . | uv, run, coverage, run, manage.py, test | project | dichiarato | scripts/coverage.sh:4 | uv run coverage run manage.py test | Runs Django's manage.py test runner under coverage. | django | integration | .coveragerc:1 |  | `{"tools": [{"name": "uv", "at": "scripts/coverage.sh:4"}], "commands": [{"name": "uv sync", "at": "Makefile:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests |  | Web app |  | . | ./scripts/test-postgres.sh | project | dichiarato | scripts/test-postgres.sh:26 | make test | Starts a temporary PostgreSQL Docker container and runs both make test and make e2e against PostgreSQL. | pytest | ui |  |  | `{"tools": [{"name": "docker", "at": "scripts/test-postgres.sh:9"}, {"name": "make", "at": "scripts/test-postgres.sh:26"}], "services": [{"name": "postgres", "at": "scripts/test-postgres.sh:15"}], "env": [{"name": "POSTGRES_DB", "at": "scripts/test-postgres.sh:10"}, {"name": "POSTGRES_USER", "at": "scripts/test-postgres.sh:11"}, {"name": "POSTGRES_PASSWORD", "at": "scripts/test-postgres.sh:12"}, {"name": "LD_DB_ENGINE", "at": "scripts/test-postgres.sh:22"}, {"name": "LD_DB_USER", "at": "scripts/test-postgres.sh:23"}, {"name": "LD_DB_PASSWORD", "at": "scripts/test-postgres.sh:24"}]}` | not measured | web |  |  | yes |  |  |  |  |  |  |  |
| prepares | linkding-frontend |  |  | . | npm, ci | ci | dichiarato | .github/workflows/main.yaml:27 | run: npm ci | Installs locked frontend Node dependencies in CI. |  |  |  |  | `{"files": [{"name": "package-lock.json", "at": ".github/workflows/main.yaml:25"}], "tools": [{"name": "node", "at": ".github/workflows/main.yaml:24"}]}` | not measured |  |  |  |  | .github/workflows/main.yaml:51 |  |  |  |  |  |  |
| prepares | linkding |  |  | . | uv, sync | ci | dichiarato | .github/workflows/main.yaml:30 | uv sync | Installs locked Python dependencies including dev group via uv in CI. |  |  |  |  | `{"files": [{"name": "uv.lock", "at": "pyproject.toml:1"}], "tools": [{"name": "python", "at": ".github/workflows/main.yaml:18"}, {"name": "uv", "at": ".github/workflows/main.yaml:20"}]}` | not measured |  |  |  |  | .github/workflows/main.yaml:54 |  |  |  |  |  |  |
| prepares | linkding |  |  | . | mkdir, data | ci | dichiarato | .github/workflows/main.yaml:31 | mkdir data | Creates the data directory required for SQLite and asset storage in CI. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/main.yaml:56 |  |  |  |  |  |  |
| prepares | linkding |  |  | . | uv, run, playwright, install, chromium | ci | dichiarato | .github/workflows/main.yaml:55 | uv run playwright install chromium | Downloads the Chromium browser binary for Playwright E2E tests in CI. |  |  |  |  | `{"commands": [{"name": "uv sync", "at": ".github/workflows/main.yaml:54"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  |  | . | uv, run, manage.py, collectstatic | ci | dichiarato | .github/workflows/main.yaml:60 | uv run manage.py collectstatic | Collects built JS/CSS bundles and static assets into static/ before E2E tests in CI. |  |  |  |  | `{"commands": [{"name": "uv sync", "at": ".github/workflows/main.yaml:54"}, {"name": "npm run build", "at": ".github/workflows/main.yaml:59"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  |  | . | make, init | project | dichiarato | Makefile:5 | init: | Initializes the local development environment: syncs Python deps, creates data dirs, migrates SQLite, and installs npm deps. |  |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:5"}, {"name": "uv", "at": "Makefile:6"}, {"name": "npm", "at": "Makefile:9"}]}` | not measured |  |  |  |  |  | linkding, linkding-frontend |  |  |  |  |  |
| prepares | linkding |  | Makefile | . | uv, sync | project | dichiarato | Makefile:6 | uv sync | Creates the local virtual environment and installs Python dependencies with uv. |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:1"}, {"name": "uv.lock", "at": "uv.lock:1"}], "tools": [{"name": "uv", "at": "Makefile:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  | Makefile | . | [, -d, data, ], \|\|, mkdir, data, data/assets, data/favicons, data/previews | project | dichiarato | Makefile:7 | mkdir data data/assets data/favicons data/previews | Creates the local data directory tree for SQLite, assets, favicons, and previews. |  |  |  |  |  | not measured |  |  |  |  |  |  | yes |  |  |  |  |
| prepares | linkding |  | Makefile | . | uv, run, manage.py, migrate | project | dichiarato | Makefile:8 | uv run manage.py migrate | Applies Django database migrations. |  |  |  |  | `{"commands": [{"name": "uv sync", "at": "Makefile:6"}]}` | not measured |  |  |  |  | scripts/run-postgres.sh:28 |  |  |  |  |  |  |
| prepares | linkding-frontend |  | Makefile | . | npm, install | project | dichiarato | Makefile:9 | npm install | Installs frontend Node dependencies for esbuild and Lit components. |  |  |  |  | `{"files": [{"name": "package.json", "at": "package.json:1"}], "tools": [{"name": "npm", "at": "Makefile:9"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  |  | . | make, prepare-e2e | project | dichiarato | Makefile:29 | prepare-e2e: | Installs Playwright Chromium, rebuilds frontend JS/CSS assets, and runs Django collectstatic. |  |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:29"}, {"name": "uv", "at": "Makefile:30"}, {"name": "npm", "at": "Makefile:32"}]}` | not measured |  |  |  |  |  | linkding, linkding-frontend |  |  |  |  |  |
| prepares | linkding |  | Makefile | . | uv, run, playwright, install, chromium | project | dichiarato | Makefile:30 | uv run playwright install chromium | Installs Chromium for local Playwright E2E tests. |  |  |  |  | `{"commands": [{"name": "uv sync", "at": "Makefile:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  | Makefile | . | uv, run, manage.py, collectstatic, --no-input | project | dichiarato | Makefile:33 | uv run manage.py collectstatic --no-input | Collects static files into static/ without prompting. |  |  |  |  | `{"commands": [{"name": "npm run build", "at": "Makefile:32"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  |  | . | pip, install, uv, &&, uv, sync, --group, dev, &&, npm, install, &&, mkdir, -p, data, &&, uv, run, manage.py, migrate | project | dichiarato | .devcontainer/devcontainer.json:17 | postCreateCommand | Initializes the VS Code devcontainer with uv, Python dev dependencies, npm packages, data directory, and migrations. |  |  |  |  |  | not measured |  |  |  |  |  | linkding, linkding-frontend | yes |  |  |  |  |
| prepares | linkding-frontend |  |  | . | npm, ci | project | dichiarato | docker/default.Dockerfile:6 | RUN npm ci | Installs locked frontend Node dependencies inside the node-build Docker stage. |  |  |  |  | `{"files": [{"name": "package.json", "at": "docker/default.Dockerfile:5"}, {"name": "package-lock.json", "at": "docker/default.Dockerfile:5"}], "tools": [{"name": "node", "at": "docker/default.Dockerfile:2"}]}` | not measured |  |  |  |  | docker/alpine.Dockerfile:6 |  |  |  |  |  |  |
| prepares | linkding |  |  | . | /root/.local/bin/uv, sync, --no-dev, --group, postgres | project | dichiarato | docker/default.Dockerfile:27 | uv sync --no-dev --group postgres | Installs production Python dependencies plus compiled psycopg[c] inside the build-deps Docker stage. |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "docker/default.Dockerfile:26"}, {"name": "uv.lock", "at": "docker/default.Dockerfile:26"}], "tools": [{"name": "python", "at": "docker/default.Dockerfile:14"}, {"name": "uv", "at": "docker/default.Dockerfile:23"}]}` | not measured |  |  |  |  | docker/alpine.Dockerfile:28 |  |  |  |  |  |  |
| prepares | linkding |  |  | . | python, manage.py, collectstatic | project | dichiarato | docker/default.Dockerfile:69 | python manage.py collectstatic | Collects static assets into static/ during the container image build. |  |  |  |  | `{"commands": [{"name": "npm run build", "at": "docker/default.Dockerfile:11"}]}` | not measured |  |  |  |  | docker/alpine.Dockerfile:74 |  |  |  |  |  |  |
| prepares | linkding |  |  | . | sh, setup-ublock.sh | project | dichiarato | docker/default.Dockerfile:92 | sh setup-ublock.sh | Downloads and patches uBlock Origin Lite for Chromium HTML snapshot capture in the linkding-plus image. |  |  |  |  | `{"files": [{"name": "scripts/setup-ublock.sh", "at": "docker/default.Dockerfile:88"}], "tools": [{"name": "curl", "at": "docker/default.Dockerfile:91"}, {"name": "jq", "at": "docker/default.Dockerfile:91"}]}` | not measured |  |  |  |  | docker/alpine.Dockerfile:97 |  |  |  |  |  |  |
| prepares | linkding |  |  | . | npm, install, -g, single-file-cli@2.0.75 | project | dichiarato | docker/default.Dockerfile:107 | npm install -g single-file-cli@2.0.75 | Installs single-file-cli globally in the linkding-plus image for local HTML snapshotting. |  |  |  |  | `{"tools": [{"name": "node", "at": "docker/default.Dockerfile:103"}]}` | not measured |  |  | Followed by pinning simple-cdp@1.8.6 inside single-file-cli (docker/default.Dockerfile:108). |  | docker/alpine.Dockerfile:105 |  |  |  |  |  |  |
| prepares | linkding |  | bootstrap.sh | . | python, manage.py, generate_secret_key | project | dichiarato | bootstrap.sh:17 | python manage.py generate_secret_key | Generates data/secretkey.txt on container startup if absent. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  | bootstrap.sh | . | python, manage.py, migrate | project | dichiarato | bootstrap.sh:19 | python manage.py migrate | Runs Django database migrations on container startup. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  | bootstrap.sh | . | python, manage.py, enable_wal | project | dichiarato | bootstrap.sh:21 | python manage.py enable_wal | Enables SQLite WAL journal mode on data/db.sqlite3 when SQLite is active. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  | bootstrap.sh | . | python, manage.py, create_initial_superuser | project | dichiarato | bootstrap.sh:23 | python manage.py create_initial_superuser | Creates an initial superuser from LD_SUPERUSER_NAME and LD_SUPERUSER_PASSWORD if not already present. |  |  |  |  | `{"env": [{"name": "LD_SUPERUSER_NAME", "at": "bookmarks/management/commands/create_initial_superuser.py:15"}, {"name": "LD_SUPERUSER_PASSWORD", "at": "bookmarks/management/commands/create_initial_superuser.py:16"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  | bootstrap.sh | . | python, manage.py, migrate_tasks | project | dichiarato | bootstrap.sh:25 | python manage.py migrate_tasks | Migrates any legacy django-background-tasks rows into Huey on container startup. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  | scripts/run-postgres.sh | . | uv, run, manage.py, create_initial_superuser | project | dichiarato | scripts/run-postgres.sh:29 | uv run manage.py create_initial_superuser | Seeds the initial admin superuser in the local PostgreSQL development database. |  |  |  |  | `{"env": [{"name": "LD_SUPERUSER_NAME", "at": "scripts/run-postgres.sh:25"}, {"name": "LD_SUPERUSER_PASSWORD", "at": "scripts/run-postgres.sh:26"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | linkding |  |  | . | uv, run, manage.py, createsuperuser, --username=joe, --email=joe@example.com | project | dichiarato | README.md:78 | uv run manage.py createsuperuser --username=joe | Interactively creates a local development superuser account. |  |  |  |  | `{"commands": [{"name": "make init", "at": "README.md:72"}]}` | not measured |  |  |  |  | README.md:122 |  |  | yes | yes |  |  |
| prepares | linkding |  |  | scripts/test-environments/authelia-oidc | ./setup.sh | project | dichiarato | scripts/test-environments/authelia-oidc/setup.sh:27 | authelia crypto certificate rsa generate | Adds *.example.com entries to /etc/hosts and generates a self-signed TLS certificate for the local Authelia OIDC test stack. |  |  |  |  | `{"tools": [{"name": "docker", "at": "scripts/test-environments/authelia-oidc/setup.sh:27"}]}` | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| prepares | linkding-docs |  |  | docs | npm, install | project | dichiarato | docs/README.md:46 | npm install | Installs Astro and Starlight dependencies for the documentation site. |  |  |  |  | `{"files": [{"name": "docs/package.json", "at": "docs/package.json:1"}]}` | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| builds | linkding-frontend |  |  | . | npm, run, build | ci | dichiarato | .github/workflows/main.yaml:59 | npm run build | Builds minified production JS and light/dark CSS bundles via esbuild in CI. |  |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/main.yaml:51"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | linkding-frontend |  |  | . | npm, run, build | project | dichiarato | package.json:4 | "build": "npm run build-js && npm run build-theme-light && npm run build-theme-dark" | Builds production bundle.js, theme-light.css, and theme-dark.css into bookmarks/static/. |  |  |  |  | `{"commands": [{"name": "npm install", "at": "Makefile:9"}]}` | not measured |  |  |  |  | Makefile:32, docker/default.Dockerfile:11, docker/alpine.Dockerfile:11 |  |  |  |  |  |  |
| builds | linkding-frontend |  | package.json | . | esbuild, bookmarks/frontend/index.js, --bundle, --minify, --sourcemap, --format=iife, --outfile=bookmarks/static/bundle.js | project | dichiarato | package.json:5 | "build-js": "esbuild bookmarks/frontend/index.js | Bundles and minifies bookmarks/frontend/index.js into bookmarks/static/bundle.js. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | linkding-frontend |  | package.json | . | esbuild, bookmarks/styles/theme-light.css, --bundle, --minify, --external:*.svg, --target=chrome109,firefox115,safari16, --outfile=bookmarks/static/theme-light.css | project | dichiarato | package.json:6 | "build-theme-light": "esbuild bookmarks/styles/theme-light.css | Bundles and minifies the light theme stylesheet into bookmarks/static/theme-light.css. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | linkding-frontend |  | package.json | . | esbuild, bookmarks/styles/theme-dark.css, --bundle, --minify, --external:*.svg, --target=chrome109,firefox115,safari16, --outfile=bookmarks/static/theme-dark.css | project | dichiarato | package.json:7 | "build-theme-dark": "esbuild bookmarks/styles/theme-dark.css | Bundles and minifies the dark theme stylesheet into bookmarks/static/theme-dark.css. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | linkding-frontend |  |  | . | make, frontend | project | dichiarato | Makefile:39 | frontend: | Makefile wrapper invoking npm run dev to watch and rebuild the development JS bundle. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | linkding-frontend |  |  | . | npm, run, dev | project | dichiarato | package.json:8 | "dev": "esbuild bookmarks/frontend/dev.js | Runs esbuild in watch mode on bookmarks/frontend/dev.js to emit bookmarks/static/bundle.js with dev-tool. |  |  |  |  |  | not measured |  |  | Long-running file watcher, not an HTTP server; Django runserver serves bookmarks/static/bundle.js. |  | Makefile:40 |  |  |  |  |  |  |
| builds | linkding |  |  | . | gcc, -fPIC, -shared, icu.c, `pkg-config --libs --cflags icu-uc icu-io`, -o, libicu.so | project | dichiarato | docker/default.Dockerfile:48 | gcc -fPIC -shared icu.c | Compiles the SQLite ICU shared library extension libicu.so during Docker image builds. |  |  |  |  |  | not measured |  |  |  |  | docker/alpine.Dockerfile:49 |  | yes |  |  |  |  |
| builds | linkding |  | scripts/run-docker.sh | . | docker, build, -f, docker/$variant.Dockerfile, --target, linkding, -t, sissbruecker/linkding:local, . | project | dichiarato | scripts/run-docker.sh:5 | docker build -f "docker/$variant.Dockerfile" | Builds a local linkding container image from docker/default.Dockerfile or docker/alpine.Dockerfile. |  |  |  |  | `{"tools": [{"name": "docker", "at": "scripts/run-docker.sh:5"}]}` | not measured |  |  |  |  |  |  | yes |  |  |  |  |
| builds | linkding |  |  | . | ./scripts/build-docker.sh | project | dichiarato | scripts/build-docker.sh:6 | docker buildx build --target linkding | Builds and pushes multi-architecture default, alpine, plus, and plus-alpine Docker images via docker buildx. |  |  |  |  | `{"tools": [{"name": "docker", "at": "scripts/build-docker.sh:6"}], "files": [{"name": "version.txt", "at": "scripts/build-docker.sh:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | linkding-docs |  |  | docs | npm, run, build | project | dichiarato | docs/package.json:8 | "build": "rm -rf dist && astro check && astro build" | Type-checks and builds the static Astro/Starlight documentation site into docs/dist/. |  |  |  |  | `{"files": [{"name": "docs/astro.config.mjs", "at": "docs/astro.config.mjs:6"}, {"name": "docs/tsconfig.json", "at": "docs/tsconfig.json:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | linkding | Web app |  | . | make, serve | project | dichiarato | Makefile:11 | serve: | Makefile target starting the Django development server on 127.0.0.1:8000 (configurable via BIND). |  |  |  | `[{"root": ".", "argv": ["make", "init"], "declared_in": "Makefile:5"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": "package.json:4"}]` | `{"tools": [{"name": "make", "at": "Makefile:11"}, {"name": "uv", "at": "Makefile:12"}], "env": [{"name": "BIND", "at": "Makefile:3"}]}` | not measured | web | 8000 | For live JS rebuilding during development, README.md:83 runs make frontend (esbuild --watch) concurrently in a separate terminal. |  |  |  |  |  |  | Makefile:3 |  |
| starts | linkding | Web app | Makefile | . | uv, run, manage.py, runserver, $(BIND) | project | dichiarato | Makefile:12 | uv run manage.py runserver $(BIND) | Starts the Django development HTTP server for the Web app, REST API, RSS feeds, and Admin panel. |  |  |  |  | `{"commands": [{"name": "uv sync", "at": "Makefile:6"}, {"name": "uv run manage.py migrate", "at": "Makefile:8"}], "env": [{"name": "BIND", "at": "Makefile:12"}]}` | not measured | web | 8000 |  |  |  |  | yes |  |  | Makefile:3 |  |
| starts | linkding |  |  | . | make, tasks | project | dichiarato | Makefile:14 | tasks: | Makefile target starting the local Huey background task consumer. |  |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:14"}, {"name": "uv", "at": "Makefile:15"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | linkding |  | Makefile | . | uv, run, manage.py, run_huey, -f | project | dichiarato | Makefile:15 | uv run manage.py run_huey -f | Runs the Huey background worker consuming queued tasks from data/tasks.sqlite3. |  |  |  |  | `{"commands": [{"name": "uv sync", "at": "Makefile:6"}, {"name": "uv run manage.py migrate", "at": "Makefile:8"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | linkding |  |  | . | python, manage.py, run_huey, -f | project | dichiarato | supervisord-tasks.conf:9 | command=python manage.py run_huey -f | Runs the Huey background worker process under supervisord inside the container. |  |  |  |  | `{"tools": [{"name": "supervisor", "at": "supervisord-tasks.conf:1"}]}` | not measured |  |  |  |  | supervisord-all.conf:21 |  |  |  |  |  |  |
| starts | linkding |  | bootstrap.sh | . | supervisord, -c, supervisord-tasks.conf | project | dichiarato | bootstrap.sh:37 | supervisord -c supervisord-tasks.conf | Starts supervisord as a daemon managing only the Huey background task worker. |  |  |  |  | `{"files": [{"name": "supervisord-tasks.conf", "at": "supervisord-tasks.conf:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | linkding | Web app | bootstrap.sh | . | exec, uwsgi, --http, $LD_SERVER_HOST:$LD_SERVER_PORT, uwsgi.ini | project | dichiarato | bootstrap.sh:39 | exec uwsgi --http $LD_SERVER_HOST:$LD_SERVER_PORT uwsgi.ini | Starts the production uWSGI HTTP server for linkding using bookmarks.settings.prod. |  |  | uwsgi.ini:1 |  | `{"files": [{"name": "uwsgi.ini", "at": "uwsgi.ini:1"}], "env": [{"name": "LD_SERVER_HOST", "at": "bootstrap.sh:4"}, {"name": "LD_SERVER_PORT", "at": "bootstrap.sh:5"}]}` | not measured | web | 9090 |  |  |  |  | yes |  |  | bootstrap.sh:5 | `[{"service": "uwsgi-http", "port": 9090, "port_in": "bootstrap.sh:5"}, {"service": "uwsgi-stats", "port": 9191, "port_in": "uwsgi.ini:13"}]` |
| starts | linkding | Web app |  | . | /bin/bash, -c, uwsgi --http ${LD_SERVER_HOST:-[::]}:${LD_SERVER_PORT:-9090} uwsgi.ini | project | dichiarato | supervisord-all.conf:9 | uwsgi --http ${LD_SERVER_HOST:-[::]}:${LD_SERVER_PORT:-9090} uwsgi.ini | Runs uWSGI under supervisord when LD_SUPERVISOR_MANAGED=True. |  |  | uwsgi.ini:1 |  | `{"files": [{"name": "uwsgi.ini", "at": "uwsgi.ini:1"}], "env": [{"name": "LD_SERVER_HOST", "at": "supervisord-all.conf:9"}, {"name": "LD_SERVER_PORT", "at": "supervisord-all.conf:9"}]}` | not measured | web | 9090 |  |  |  |  | yes |  |  | supervisord-all.conf:9 | `[{"service": "uwsgi-http", "port": 9090, "port_in": "supervisord-all.conf:9"}, {"service": "uwsgi-stats", "port": 9191, "port_in": "uwsgi.ini:13"}]` |
| starts |  | Web app | bootstrap.sh | . | exec, supervisord, -c, supervisord-all.conf | project | dichiarato | bootstrap.sh:33 | exec supervisord -c supervisord-all.conf | Starts supervisord in foreground managing both uWSGI and the Huey background worker together. |  |  | supervisord-all.conf:1 |  | `{"files": [{"name": "supervisord-all.conf", "at": "supervisord-all.conf:1"}, {"name": "uwsgi.ini", "at": "uwsgi.ini:1"}], "env": [{"name": "LD_SUPERVISOR_MANAGED", "at": "bootstrap.sh:32"}]}` | not measured | web | 9090 |  | yes |  |  | yes |  |  | supervisord-all.conf:9 | `[{"service": "uwsgi-http", "port": 9090, "port_in": "supervisord-all.conf:9"}, {"service": "uwsgi-stats", "port": 9191, "port_in": "uwsgi.ini:13"}]` |
| starts |  | Web app |  | . | ./bootstrap.sh | project | dichiarato | docker/default.Dockerfile:82 | CMD ["./bootstrap.sh"] | Container entrypoint script that initializes data directories, secret key, migrations, WAL, and superuser, then starts Huey and uWSGI. |  |  |  |  | `{"files": [{"name": "bootstrap.sh", "at": "bootstrap.sh:1"}, {"name": "uwsgi.ini", "at": "uwsgi.ini:1"}], "env": [{"name": "LD_SERVER_HOST", "at": "bootstrap.sh:4"}, {"name": "LD_SERVER_PORT", "at": "bootstrap.sh:5"}, {"name": "LD_DISABLE_BACKGROUND_TASKS", "at": "bootstrap.sh:36"}, {"name": "LD_SUPERVISOR_MANAGED", "at": "bootstrap.sh:32"}]}` | not measured | web | 9090 |  | yes | docker/alpine.Dockerfile:87 |  |  |  |  | docker/default.Dockerfile:74 | `[{"service": "uwsgi-http", "port": 9090, "port_in": "docker/default.Dockerfile:74"}, {"service": "uwsgi-stats", "port": 9191, "port_in": "uwsgi.ini:13"}]` |
| starts |  | Web app |  | . | docker, compose, up | convention | dichiarato | docker-compose.yml:2 | linkding: | Starts the containerized linkding web server and background worker via Docker Compose. |  |  | docker-compose.yml:1 |  | `{"tools": [{"name": "docker", "at": "docker-compose.yml:1"}], "env": [{"name": "LD_CONTAINER_NAME", "at": "docker-compose.yml:3"}, {"name": "LD_HOST_PORT", "at": "docker-compose.yml:6"}, {"name": "LD_HOST_DATA_DIR", "at": "docker-compose.yml:8"}]}` | not measured | web | 9090 | docker-compose.yml:10 loads .env (not tracked; .env.sample is the template). | yes |  |  |  |  |  | docker-compose.yml:6 |  |
| starts |  | Web app |  | . | ./scripts/run-docker.sh | project | dichiarato | scripts/run-docker.sh:9 | docker run --name linkding-local --rm -p 9090:9090 | Builds and runs a local linkding container on port 9090 with supervisor-managed uWSGI and Huey. |  |  |  |  | `{"tools": [{"name": "docker", "at": "scripts/run-docker.sh:5"}], "env": [{"name": "LD_SUPERUSER_NAME", "at": "scripts/run-docker.sh:10"}, {"name": "LD_SUPERUSER_PASSWORD", "at": "scripts/run-docker.sh:11"}, {"name": "LD_SUPERVISOR_MANAGED", "at": "scripts/run-docker.sh:12"}]}` | not measured | web | 9090 |  | yes |  |  |  |  |  | scripts/run-docker.sh:9 |  |
| starts |  | Web app |  | . | ./scripts/run-postgres.sh | project | dichiarato | scripts/run-postgres.sh:30 | uv run manage.py runserver | Starts a local PostgreSQL Docker container, migrates, creates admin superuser, and starts the Django dev server. |  |  |  |  | `{"tools": [{"name": "docker", "at": "scripts/run-postgres.sh:7"}, {"name": "uv", "at": "scripts/run-postgres.sh:28"}], "services": [{"name": "postgres", "at": "scripts/run-postgres.sh:14"}], "env": [{"name": "POSTGRES_DB", "at": "scripts/run-postgres.sh:8"}, {"name": "POSTGRES_USER", "at": "scripts/run-postgres.sh:9"}, {"name": "POSTGRES_PASSWORD", "at": "scripts/run-postgres.sh:10"}, {"name": "LD_DB_ENGINE", "at": "scripts/run-postgres.sh:21"}, {"name": "LD_DB_USER", "at": "scripts/run-postgres.sh:22"}, {"name": "LD_DB_PASSWORD", "at": "scripts/run-postgres.sh:23"}, {"name": "LD_SUPERUSER_NAME", "at": "scripts/run-postgres.sh:25"}, {"name": "LD_SUPERUSER_PASSWORD", "at": "scripts/run-postgres.sh:26"}]}` | not measured | web |  |  | yes |  |  |  |  |  |  | `[{"service": "postgres", "port": 5432, "port_in": "scripts/run-postgres.sh:11"}]` |
| starts |  | Web app |  | . | ./install-linkding.sh | project | dichiarato | install-linkding.sh:38 | docker run -d | Pulls sissbruecker/linkding:latest and starts or recreates the Docker container on LD_HOST_PORT. |  |  |  |  | `{"tools": [{"name": "docker", "at": "install-linkding.sh:36"}], "env": [{"name": "LD_CONTAINER_NAME", "at": "install-linkding.sh:16"}, {"name": "LD_HOST_PORT", "at": "install-linkding.sh:19"}, {"name": "LD_HOST_DATA_DIR", "at": "install-linkding.sh:22"}]}` | not measured | web | 9090 |  | yes |  |  |  |  |  | install-linkding.sh:20 |  |
| starts |  | Web app |  | scripts/test-environments/postgres | docker, compose, up | convention | dichiarato | scripts/test-environments/postgres/compose.yml:5 | services: | Starts the local PostgreSQL + linkding Docker Compose test environment on port 9090. |  |  | scripts/test-environments/postgres/compose.yml:5 |  | `{"tools": [{"name": "docker", "at": "scripts/test-environments/postgres/compose.yml:5"}], "services": [{"name": "postgres", "at": "scripts/test-environments/postgres/compose.yml:7"}]}` | not measured | web | 9090 |  | yes |  |  |  |  |  | scripts/test-environments/postgres/compose.yml:30 |  |
| starts |  | Web app |  | scripts/test-environments/authelia-oidc | docker, compose, up | project | dichiarato | scripts/test-environments/authelia-oidc/setup.sh:34 | docker compose up | Starts the local linkding + Authelia + Traefik HTTPS OIDC testing stack. |  |  | scripts/test-environments/authelia-oidc/compose.yml:9 | `[{"root": "scripts/test-environments/authelia-oidc", "argv": ["./setup.sh"], "declared_in": "scripts/test-environments/authelia-oidc/setup.sh:27"}]` | `{"tools": [{"name": "docker", "at": "scripts/test-environments/authelia-oidc/compose.yml:9"}], "services": [{"name": "authelia", "at": "scripts/test-environments/authelia-oidc/compose.yml:31"}, {"name": "traefik", "at": "scripts/test-environments/authelia-oidc/compose.yml:43"}]}` | not measured | web | 443 |  | yes |  |  |  |  |  | scripts/test-environments/authelia-oidc/compose.yml:58 | `[{"service": "traefik-http", "port": 80, "port_in": "scripts/test-environments/authelia-oidc/compose.yml:57"}, {"service": "traefik-https", "port": 443, "port_in": "scripts/test-environments/authelia-oidc/compose.yml:58"}]` |
| starts | linkding-docs | Documentation site |  | docs | npm, run, dev | project | dichiarato | docs/package.json:6 | "dev": "astro dev" | Starts the Astro/Starlight documentation development server on localhost:4321. |  |  |  |  | `{"files": [{"name": "docs/astro.config.mjs", "at": "docs/astro.config.mjs:6"}]}` | not measured | web | 4321 |  |  | docs/package.json:7 |  |  |  |  | docs/README.md:47 |  |
| starts | linkding-docs | Documentation site |  | docs | npm, run, preview | project | dichiarato | docs/package.json:9 | "preview": "astro preview" | Serves the built Astro documentation site from docs/dist/ locally for preview. |  |  |  | `[{"root": "docs", "argv": ["npm", "run", "build"], "declared_in": "docs/package.json:8"}]` |  | not measured | web |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | port_in | surface | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web app | . | uv, run, manage.py, runserver, 127.0.0.1:8000 | proposal | proposto | Starts the full linkding web app and background worker locally without Docker. | Outside Docker, no single command starts the Django server, Huey worker, and built frontend assets together; run make init, build frontend assets, start Huey in a background terminal, and start runserver on port 8000. | yes | 8000 | Makefile:3 | web | `[{"root": ".", "argv": ["make", "init"], "declared_in": "Makefile:5"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": "package.json:4"}, {"root": ".", "argv": ["uv", "run", "manage.py", "run_huey", "-f"], "declared_in": "Makefile:15"}]` | Makefile:5, Makefile:12, Makefile:15, package.json:4, README.md:72 | not measured |
| debug | linkding | Web app | . | uv, run, --with, debugpy, python, -m, debugpy, --listen, 5678, manage.py, runserver, 127.0.0.1:8000, --noreload | proposal | proposto | Starts the Django web server under debugpy listening on port 5678. | No debug launcher is declared; debugpy is the standard Python DAP debugger attached to manage.py runserver with --noreload so one process accepts debugger connections. |  | 8000 | Makefile:3 | web | `[{"root": ".", "argv": ["make", "init"], "declared_in": "Makefile:5"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": "package.json:4"}]` | Makefile:12, manage.py:7, pyproject.toml:11, bookmarks/settings/dev.py:12 | not measured |
| debug | linkding |  | . | uv, run, --with, debugpy, python, -m, debugpy, --listen, 5679, manage.py, run_huey, -f | proposal | proposto | Starts the Huey background worker under debugpy listening on port 5679. | No debug launcher is declared for the Huey consumer; debugpy attaches to the Python worker process. |  |  |  |  | `[{"root": ".", "argv": ["make", "init"], "declared_in": "Makefile:5"}]` | Makefile:15, manage.py:7, bookmarks/settings/base.py:178 | not measured |
| debug | linkding-docs | Documentation site | docs | node, --inspect, ./node_modules/.bin/astro, dev | proposal | proposto | Starts the Astro documentation dev server with Node.js inspector enabled. | No debug launcher is declared for docs/; node --inspect is the standard Node.js debugger convention wrapping astro dev. |  | 4321 | docs/README.md:47 | web | `[{"root": "docs", "argv": ["npm", "install"], "declared_in": "docs/README.md:46"}]` | docs/package.json:6, docs/astro.config.mjs:6 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BIND | Host and port binding for make serve / manage.py runserver (default 127.0.0.1:8000). | no | linkding | starts | Makefile:12 | no | Makefile:3 |  |  |
| DJANGO_SETTINGS_MODULE | Selects the Django settings module (bookmarks.settings.dev in pytest/dev, bookmarks.settings.prod in uWSGI). | no | linkding | starts, tests, prepares, debug | manage.py:8, bookmarks/wsgi.py:11 | no | manage.py:8 | `[{"where": "script", "at": "uwsgi.ini:3", "how": "literal"}, {"where": "script", "at": "pytest.ini:2", "how": "literal"}]` |  |
| DJANGO_ALLOW_ASYNC_UNSAFE | Allows Django ORM calls inside Playwright's sync/async event loop during E2E tests. | no | linkding | tests | bookmarks/tests_e2e/helpers.py:11 | no | bookmarks/tests_e2e/helpers.py:11 | `[{"where": "script", "at": "bookmarks/tests_e2e/helpers.py:11", "how": "literal"}]` |  |
| HOST_NAME | Optional production hostname for Django ALLOWED_HOSTS (defaults to '*'). | no | linkding | starts | bookmarks/settings/prod.py:26 | no | bookmarks/settings/prod.py:30 |  | restrict ALLOWED_HOSTS in production |
| TZ | Django TIME_ZONE setting (defaults to UTC). | no | linkding | starts, tests, prepares | bookmarks/settings/base.py:130 | no | bookmarks/settings/base.py:130 |  |  |
| LD_USE_X_FORWARDED_HOST | Enables Django USE_X_FORWARDED_HOST. | no | linkding | starts | bookmarks/settings/base.py:32 | no | bookmarks/settings/base.py:32 |  | honor X-Forwarded-Host behind reverse proxy |
| LD_CONTEXT_PATH | Optional URL prefix ending with a slash (e.g. linkding/) for all routes, cookies, and static maps. | no | linkding | starts, prepares | bookmarks/settings/base.py:111, bookmarks/admin.py:94, uwsgi.ini:19, docker/default.Dockerfile:80, docker/alpine.Dockerfile:85 | no | bookmarks/settings/base.py:111 | `[{"where": "template", "at": ".env.sample:10", "how": "empty"}]` | serve linkding under a URL subpath |
| LD_SESSION_COOKIE_AGE | Session cookie lifetime in seconds (default 1209600 / 2 weeks). | no | linkding | starts | bookmarks/settings/base.py:199 | no | bookmarks/settings/base.py:199 |  |  |
| LD_SUPERUSER_NAME | Username of the initial Django superuser created by create_initial_superuser. | no | linkding | prepares, starts | bookmarks/management/commands/create_initial_superuser.py:15 | no | bookmarks/management/commands/create_initial_superuser.py:15 | `[{"where": "template", "at": ".env.sample:12", "how": "empty"}, {"where": "script", "at": "scripts/run-docker.sh:10", "how": "literal"}, {"where": "script", "at": "scripts/run-postgres.sh:25", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:21", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:13", "how": "literal"}]` | automatic initial superuser creation |
| LD_SUPERUSER_PASSWORD | Password for the initial superuser; leaving empty creates an unusable password for proxy auth. | yes | linkding | prepares, starts | bookmarks/management/commands/create_initial_superuser.py:16 | no | bookmarks/management/commands/create_initial_superuser.py:16 | `[{"where": "template", "at": ".env.sample:14", "how": "empty"}, {"where": "script", "at": "scripts/run-docker.sh:11", "how": "literal"}, {"where": "script", "at": "scripts/run-postgres.sh:26", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:22", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:14", "how": "literal"}]` | password for automatic initial superuser |
| LD_DISABLE_LOGIN_FORM | Hides the standard Django username/password login form. | no | linkding | starts | bookmarks/settings/base.py:202 | no | bookmarks/settings/base.py:202 | `[{"where": "template", "at": ".env.sample:28", "how": "literal"}]` | hide username/password login form to enforce OIDC |
| LD_ENABLE_OIDC | Enables mozilla-django-oidc authentication backend and /oidc/ routes. | no | linkding | starts | bookmarks/settings/base.py:210 | no | bookmarks/settings/base.py:210 | `[{"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:15", "how": "literal"}]` | OpenID Connect SSO login |
| OIDC_OP_AUTHORIZATION_ENDPOINT | OIDC provider authorization URL. | no | linkding | starts | bookmarks/settings/base.py:218 | no |  | `[{"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:18", "how": "literal"}]` | OpenID Connect SSO login |
| OIDC_OP_TOKEN_ENDPOINT | OIDC provider token exchange URL. | no | linkding | starts | bookmarks/settings/base.py:219 | no |  | `[{"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:19", "how": "literal"}]` | OpenID Connect SSO login |
| OIDC_OP_USER_ENDPOINT | OIDC provider userinfo URL. | no | linkding | starts | bookmarks/settings/base.py:220 | no |  | `[{"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:20", "how": "literal"}]` | OpenID Connect SSO login |
| OIDC_OP_JWKS_ENDPOINT | OIDC provider JWKS key set URL. | no | linkding | starts | bookmarks/settings/base.py:221 | no |  | `[{"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:21", "how": "literal"}]` | OpenID Connect SSO login |
| OIDC_RP_CLIENT_ID | OIDC relying-party client ID. | no | linkding | starts | bookmarks/settings/base.py:222 | no |  | `[{"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:16", "how": "literal"}]` | OpenID Connect SSO login |
| OIDC_RP_CLIENT_SECRET | OIDC relying-party client secret. | yes | linkding | starts | bookmarks/settings/base.py:223 | no |  | `[{"where": "compose", "at": "scripts/test-environments/authelia-oidc/compose.yml:17", "how": "literal"}]` | OpenID Connect SSO login |
| OIDC_RP_SIGN_ALGO | OIDC JWT signature algorithm (default RS256). | no | linkding | starts | bookmarks/settings/base.py:224 | no | bookmarks/settings/base.py:224 |  | OpenID Connect SSO login |
| OIDC_RP_SCOPES | OIDC requested scopes (default 'openid email profile'). | no | linkding | starts | bookmarks/settings/base.py:225 | no | bookmarks/settings/base.py:225 |  | OpenID Connect SSO login |
| OIDC_USE_PKCE | Enables PKCE in OIDC login (default True). | no | linkding | starts | bookmarks/settings/base.py:226 | no | bookmarks/settings/base.py:226 |  | OpenID Connect SSO login |
| OIDC_VERIFY_SSL | Verifies TLS certificates on OIDC provider requests (default True). | no | linkding | starts | bookmarks/settings/base.py:227 | no | bookmarks/settings/base.py:227 |  | OpenID Connect SSO login |
| OIDC_USERNAME_CLAIM | OIDC claim used to derive Django usernames (default email). | no | linkding | starts | bookmarks/settings/base.py:228 | no | bookmarks/settings/base.py:228 |  | OpenID Connect SSO login |
| LD_ENABLE_AUTH_PROXY | Enables CustomRemoteUserMiddleware and RemoteUserBackend. | no | linkding | starts | bookmarks/settings/base.py:231 | no | bookmarks/settings/base.py:231 | `[{"where": "template", "at": ".env.sample:20", "how": "literal"}]` | reverse proxy header authentication |
| LD_AUTH_PROXY_USERNAME_HEADER | Request meta header carrying the authenticated username from an auth proxy (default REMOTE_USER). | no | linkding | starts | bookmarks/settings/base.py:238 | no | bookmarks/settings/base.py:238 | `[{"where": "template", "at": ".env.sample:23", "how": "empty"}]` | reverse proxy header authentication |
| LD_AUTH_PROXY_LOGOUT_URL | Redirect URL after logout when using an authentication proxy. | no | linkding | starts | bookmarks/settings/base.py:240 | no | bookmarks/settings/base.py:240 | `[{"where": "template", "at": ".env.sample:26", "how": "empty"}]` | reverse proxy logout redirect |
| LD_CSRF_TRUSTED_ORIGINS | Comma-separated list of trusted origins for Django CSRF_TRUSTED_ORIGINS. | no | linkding | starts | bookmarks/settings/base.py:253 | no | bookmarks/settings/base.py:253 | `[{"where": "template", "at": ".env.sample:31", "how": "empty"}]` | CSRF trusted origins for reverse proxies |
| LD_CORS_ALLOWED_ORIGINS | Comma-separated allowed cross-origin API origins for CorsMiddleware. | no | linkding | starts | bookmarks/settings/base.py:258 | no | bookmarks/settings/base.py:258 |  | CORS headers on /api/ endpoints |
| LD_DISABLE_URL_VALIDATION | Disables BookmarkURLValidator checks when saving bookmarks. | no | linkding | starts, tests | bookmarks/settings/base.py:156 | no | bookmarks/settings/base.py:156 | `[{"where": "template", "at": ".env.sample:18", "how": "literal"}]` | skip bookmark URL format validation |
| LD_ALLOWED_INTERNAL_HOSTS | Comma-separated hostnames, IPs, CIDRs, or '*' exempted from http_client SSRF blocking. | no | linkding | starts | bookmarks/settings/base.py:167 | no | bookmarks/settings/base.py:167 |  | SSRF allowlist for private/local bookmark URLs |
| LD_DISABLE_BACKGROUND_TASKS | Disables enqueuing background tasks and skips starting supervisord-tasks in bootstrap.sh. | no | linkding | starts | bookmarks/settings/base.py:170, bootstrap.sh:36 | no | bookmarks/settings/base.py:170 | `[{"where": "template", "at": ".env.sample:16", "how": "literal"}]` | disable Huey background worker and tasks |
| LD_SUPERVISOR_MANAGED | When 'True', bootstrap.sh runs supervisord-all.conf to manage both uWSGI and Huey. | no | linkding | starts | bootstrap.sh:32 | no |  | `[{"where": "script", "at": "scripts/run-docker.sh:12", "how": "literal"}]` | supervisord managing both uWSGI and Huey with stdout logs |
| LD_DB_ENGINE | Database backend selector: sqlite (default) or postgres. | no | linkding | starts, prepares, tests | bookmarks/settings/base.py:263 | no | bookmarks/settings/base.py:263 | `[{"where": "template", "at": ".env.sample:38", "how": "empty"}, {"where": "script", "at": "scripts/run-postgres.sh:21", "how": "literal"}, {"where": "script", "at": "scripts/test-postgres.sh:22", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:23", "how": "literal"}]` | PostgreSQL database backend |
| LD_DB_HOST | PostgreSQL hostname (default localhost). | no | linkding | starts, prepares, tests | bookmarks/settings/base.py:264 | no | bookmarks/settings/base.py:264 | `[{"where": "template", "at": ".env.sample:46", "how": "empty"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:24", "how": "literal"}]` | PostgreSQL database backend |
| LD_DB_DATABASE | PostgreSQL database name (default linkding). | no | linkding | starts, prepares, tests | bookmarks/settings/base.py:265 | no | bookmarks/settings/base.py:265 | `[{"where": "template", "at": ".env.sample:40", "how": "empty"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:26", "how": "literal"}]` | PostgreSQL database backend |
| LD_DB_USER | PostgreSQL username (default linkding). | no | linkding | starts, prepares, tests | bookmarks/settings/base.py:266 | no | bookmarks/settings/base.py:266 | `[{"where": "template", "at": ".env.sample:42", "how": "empty"}, {"where": "script", "at": "scripts/run-postgres.sh:22", "how": "literal"}, {"where": "script", "at": "scripts/test-postgres.sh:23", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:27", "how": "literal"}]` | PostgreSQL database backend |
| LD_DB_PASSWORD | PostgreSQL database password. | yes | linkding | starts, prepares, tests | bookmarks/settings/base.py:267 | no | bookmarks/settings/base.py:267 | `[{"where": "template", "at": ".env.sample:44", "how": "empty"}, {"where": "script", "at": "scripts/run-postgres.sh:23", "how": "literal"}, {"where": "script", "at": "scripts/test-postgres.sh:24", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:28", "how": "literal"}]` | PostgreSQL database backend |
| LD_DB_PORT | PostgreSQL port (uses PostgreSQL default 5432 when unset). | no | linkding | starts, prepares, tests | bookmarks/settings/base.py:268 | no | bookmarks/settings/base.py:268 | `[{"where": "template", "at": ".env.sample:49", "how": "empty"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:25", "how": "literal"}]` | PostgreSQL database backend |
| LD_DB_OPTIONS | JSON-encoded dictionary passed as Django DATABASES['default']['OPTIONS']. | no | linkding | starts, prepares | bookmarks/settings/base.py:269 | no | bookmarks/settings/base.py:269 | `[{"where": "template", "at": ".env.sample:51", "how": "empty"}]` | custom Django DATABASES OPTIONS |
| LD_FAVICON_PROVIDER | URL template used by favicon_loader (defaults to Google faviconV2). | no | linkding | starts | bookmarks/settings/base.py:301 | no | bookmarks/settings/base.py:300 |  | custom favicon provider URL |
| LD_ENABLE_REFRESH_FAVICONS | Enables scheduling bulk favicon refreshes (default True). | no | linkding | starts | bookmarks/settings/base.py:303 | no | bookmarks/settings/base.py:303 |  | manual favicon refresh button |
| LD_PREVIEW_MAX_SIZE | Maximum preview image download size in bytes (default 5242880). | no | linkding | starts | bookmarks/settings/base.py:312 | no | bookmarks/settings/base.py:312 |  |  |
| LD_ENABLE_SNAPSHOTS | Enables local HTML/PDF snapshot capture (enabled in linkding-plus images). | no | linkding | starts | bookmarks/settings/base.py:325 | no | bookmarks/settings/base.py:325 | `[{"where": "dockerfile", "at": "docker/default.Dockerfile:116", "how": "literal"}, {"where": "dockerfile", "at": "docker/alpine.Dockerfile:114", "how": "literal"}]` | local HTML and PDF snapshot archiving |
| LD_DISABLE_ASSET_UPLOAD | Disables uploading bookmark assets and SingleFile snapshots via UI and API. | no | linkding | starts | bookmarks/settings/base.py:331 | no | bookmarks/settings/base.py:331 |  | disable user asset and SingleFile uploads |
| LD_SINGLEFILE_PATH | Executable path for single-file CLI (default 'single-file'). | no | linkding | starts | bookmarks/settings/base.py:337 | no | bookmarks/settings/base.py:337 |  | local HTML snapshot capture |
| LD_SINGLEFILE_UBLOCK_OPTIONS | Chromium/uBlock CLI options passed to single-file. | no | linkding | starts | bookmarks/settings/base.py:339 | no | bookmarks/settings/base.py:340 |  | local HTML snapshot capture |
| LD_SINGLEFILE_OPTIONS | Additional user CLI options passed to single-file. | no | linkding | starts | bookmarks/settings/base.py:349 | no | bookmarks/settings/base.py:349 |  | local HTML snapshot capture |
| LD_SINGLEFILE_TIMEOUT_SEC | Timeout in seconds for single-file snapshot capture (default 120). | no | linkding | starts | bookmarks/settings/base.py:350 | no | bookmarks/settings/base.py:350 |  | local HTML snapshot capture |
| LD_SNAPSHOT_PDF_MAX_SIZE | Maximum PDF snapshot download size in bytes (default 15MB). | no | linkding | starts | bookmarks/settings/base.py:351 | no | bookmarks/settings/base.py:351 |  | local PDF snapshot capture |
| LD_MONOLITH_PATH | Executable path for the unused legacy monolith snapshot module. | no | linkding | tests | bookmarks/settings/base.py:356 | no | bookmarks/settings/base.py:356 |  | legacy unused monolith snapshot prototype |
| LD_MONOLITH_OPTIONS | CLI flags for the unused legacy monolith snapshot module. | no | linkding | tests | bookmarks/settings/base.py:357 | no | bookmarks/settings/base.py:357 |  | legacy unused monolith snapshot prototype |
| LD_SERVER_HOST | uWSGI bind host inside the container (default [::]). | no | linkding | starts | bootstrap.sh:4, supervisord-all.conf:9 | no | bootstrap.sh:4 |  |  |
| LD_SERVER_PORT | uWSGI HTTP listening port inside the container (default 9090). | no | linkding | starts | bootstrap.sh:5, supervisord-all.conf:9, docker/default.Dockerfile:80, docker/alpine.Dockerfile:85 | no | bootstrap.sh:5 |  |  |
| LD_REQUEST_TIMEOUT | Sets uWSGI http-timeout, socket-timeout, and harakiri. | no | linkding | starts | uwsgi.ini:27 | no |  |  | uWSGI request/harakiri timeout override |
| LD_REQUEST_MAX_CONTENT_LENGTH | Sets uWSGI limit-post maximum request size. | no | linkding | starts | uwsgi.ini:33 | no |  |  | uWSGI POST body size limit |
| LD_LOG_X_FORWARDED_FOR | Enables uWSGI log-x-forwarded-for logging. | no | linkding | starts | uwsgi.ini:37 | no |  |  | log client X-Forwarded-For IP in uWSGI |
| LD_DISABLE_REQUEST_LOGS | When 'true', disables normal uWSGI access logs while keeping 4xx/5xx. | no | linkding | starts | uwsgi.ini:41 | no |  |  | suppress 2xx/3xx uWSGI access logs |
| UWSGI_MAX_FD | Caps file descriptors used by uWSGI inside containers (4096). | no | linkding | starts | docker/default.Dockerfile:72 | no | docker/default.Dockerfile:72 | `[{"where": "dockerfile", "at": "docker/default.Dockerfile:72", "how": "literal"}, {"where": "dockerfile", "at": "docker/alpine.Dockerfile:77", "how": "literal"}]` |  |
| LD_CONTAINER_NAME | Docker container name used by docker-compose.yml and install-linkding.sh. | no |  | starts | docker-compose.yml:3, install-linkding.sh:16 | no | docker-compose.yml:3 | `[{"where": "template", "at": ".env.sample:2", "how": "literal"}]` |  |
| LD_HOST_PORT | Host TCP port published to container port 9090. | no |  | starts | docker-compose.yml:6, install-linkding.sh:19 | no | docker-compose.yml:6 | `[{"where": "template", "at": ".env.sample:4", "how": "literal"}]` |  |
| LD_HOST_DATA_DIR | Host data directory bind-mounted to /etc/linkding/data. | no |  | starts | docker-compose.yml:8, install-linkding.sh:22 | no | docker-compose.yml:8 | `[{"where": "template", "at": ".env.sample:6", "how": "literal"}]` |  |
| POSTGRES_DB | Database name passed to the local PostgreSQL test container. | no |  | starts, tests | scripts/run-postgres.sh:8, scripts/test-postgres.sh:10, scripts/test-environments/postgres/compose.yml:9 | no |  | `[{"where": "script", "at": "scripts/run-postgres.sh:8", "how": "literal"}, {"where": "script", "at": "scripts/test-postgres.sh:10", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:9", "how": "literal"}]` |  |
| POSTGRES_USER | Database user passed to the local PostgreSQL test container. | no |  | starts, tests | scripts/run-postgres.sh:9, scripts/test-postgres.sh:11, scripts/test-environments/postgres/compose.yml:10 | no |  | `[{"where": "script", "at": "scripts/run-postgres.sh:9", "how": "literal"}, {"where": "script", "at": "scripts/test-postgres.sh:11", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:10", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Superuser password for the local PostgreSQL test container. | yes |  | starts, tests | scripts/run-postgres.sh:10, scripts/test-postgres.sh:12, scripts/test-environments/postgres/compose.yml:11 | no |  | `[{"where": "script", "at": "scripts/run-postgres.sh:10", "how": "literal"}, {"where": "script", "at": "scripts/test-postgres.sh:12", "how": "literal"}, {"where": "compose", "at": "scripts/test-environments/postgres/compose.yml:11", "how": "literal"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub username for pushing multi-architecture release images in GitHub Actions. | no |  | release | .github/workflows/build.yaml:19, .github/workflows/build-test.yaml:15 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yaml:19", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build-test.yaml:15", "how": "variable"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub access token secret for pushing release images in GitHub Actions. | yes |  | release | .github/workflows/build.yaml:20, .github/workflows/build-test.yaml:16 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yaml:20", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-test.yaml:16", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linkding | Web app | form | "login/" | Standard Django username/password login form; seeded automatically via LD_SUPERUSER_NAME/LD_SUPERUSER_PASSWORD or created via manage.py createsuperuser. | bookmarks/urls.py:132 | bookmarks/settings/base.py:212 | `{"from": "seed", "env": ["LD_SUPERUSER_NAME", "LD_SUPERUSER_PASSWORD"], "at": "bookmarks/management/commands/create_initial_superuser.py:15", "user": "admin", "documented_in": "docs/src/content/docs/options.md:27"}` | Credential sign-in and sign-out, Bookmark creation with live metadata check, Bookmark browsing, search and autocomplete, Bookmark item and bulk actions, Snapshot viewing and reader mode, Tag creation, editing, deletion and merging, Bundle configuration and live preview, Netscape HTML bookmark import, Netscape HTML bookmark export, User preferences and custom CSS update, Password change, API token creation and revocation |  |
| linkding | Web app | form | "login/" | Unit and Playwright E2E tests create an in-test Django user and inject the ld_sessionid cookie via force_login. | bookmarks/urls.py:132 | bookmarks/tests_e2e/helpers.py:16 | `{"from": "fixture", "env": [], "at": "bookmarks/tests/helpers.py:281"}` | tests of linkding |  |
| linkding | Web app | external provider | oidc_authentication_init | Optional OpenID Connect SSO via mozilla-django-oidc when LD_ENABLE_OIDC=True; local test stack uses Authelia user 'admin'. | bookmarks/templates/registration/login.html:31 | bookmarks/settings/base.py:215 | `{"from": "external", "env": ["OIDC_RP_CLIENT_ID", "OIDC_RP_CLIENT_SECRET"], "at": "scripts/test-environments/authelia-oidc/authelia/users_database.yml:10", "user": "admin"}` | OpenID Connect sign-in | OpenID Connect provider |
| linkding | Web app | external provider | class CustomRemoteUserMiddleware | Optional passwordless login authenticating requests from the trusted LD_AUTH_PROXY_USERNAME_HEADER header. | bookmarks/middlewares.py:15 | bookmarks/settings/base.py:247 | `{"from": "external", "env": ["LD_ENABLE_AUTH_PROXY", "LD_AUTH_PROXY_USERNAME_HEADER"], "at": "bookmarks/settings/base.py:231"}` | Authentication proxy sign-in | Authentication proxy |
| linkding | Admin panel | form | linkding_admin_site.urls | Staff/superuser Django Admin sign-in using the seeded superuser account. | bookmarks/urls.py:150 | bookmarks/admin.py:77 | `{"from": "seed", "env": ["LD_SUPERUSER_NAME", "LD_SUPERUSER_PASSWORD"], "at": "bookmarks/management/commands/create_initial_superuser.py:31", "user": "admin"}` | Admin data and background task queue inspection, Global settings configuration |  |
| linkding |  | token | ["Token", "Bearer"] | REST API Authorization header accepting 'Token <key>' or 'Bearer <key>' backed by bookmarks.models.ApiToken (or Django session auth). | bookmarks/api/auth.py:15 | bookmarks/api/auth.py:38 | `{"from": "fixture", "env": [], "at": "bookmarks/tests/helpers.py:383"}` | REST API bookmark and asset operations |  |
| linkding |  | token | FeedToken.objects.get( | Per-user 40-character FeedToken embedded in /feeds/<feed_key>/{all,unread,shared} URLs, auto-created on visiting /settings/integrations. | bookmarks/feeds.py:37 | bookmarks/feeds.py:37 | `{"from": "seed", "env": [], "at": "bookmarks/views/settings.py:178"}` | RSS feed syndication |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level folder assets/ (Affinity Designer sources and PNG/SVG branding art) | Design assets and README graphics, not loaded at runtime by the web application. |
| Deployment of the Documentation site (docs/) to linkding.link | No CI workflow or hosting manifest in the repository deploys docs/; docs/README.md is the default Starlight starter template. |
| Browser extensions (Firefox and Chrome) and Apple Shortcut integration | The browser extensions live in a separate repository (sissbruecker/linkding-extension); docs/src/assets/Add To Linkding.shortcut is a binary shortcut artifact outside the server runtime. |
| Legacy Monolith snapshot backend (bookmarks/services/monolith.py) | Kept in the codebase with settings LD_MONOLITH_PATH/LD_MONOLITH_OPTIONS and unit tests, but unused at runtime after switching to single-file. |
| Third-party build download hosts in Dockerfiles (PyPI, npm registry, astral.sh, sqlite.org, deb.nodesource.com, Debian/Alpine apt/apk mirrors) | Build-time package/source downloads inside docker/default.Dockerfile and docker/alpine.Dockerfile rather than runtime application integrations; recorded in graph.json external_calls. |

### Of the graph

| what | class |
| --- | --- |
| Both pyproject.toml:2 and package.json:2 at repository root declare name 'linkding'; the root npm frontend asset bundler is named 'linkding-frontend' in graph.json and commands.json so (name, root) stays unique across modules | note |
| All application routes can be prefixed dynamically at runtime when LD_CONTEXT_PATH is non-empty (bookmarks/urls.py:162) | prefix_elsewhere |
| Django templates resolve URLs by named route via {% url 'linkding:...' %} and DRF registers CRUD/action endpoints dynamically through SimpleRouter and DefaultRouter (bookmarks/api/routes.py:289-304) | reverse_routing |
| Most REST API mutation endpoints (POST/PUT/PATCH/DELETE /api/bookmarks/, /archive/, /unarchive/, /singlefile/, /api/bookmarks/<id>/assets/*, /api/bundles/*, POST/DELETE /api/tags/, GET /api/user/profile/) have no caller in the repository because they serve external clients and browser extensions | no_caller_in_repository |
| Only representative test files are listed under entry_points.test: bookmarks/tests/ holds 80 unit/integration test files and bookmarks/tests_e2e/ holds 15 Playwright E2E test files | not_enumerated |
| The 15 documentation pages under docs/src/content/docs/ are mapped by Starlight's content collection loader (docs/src/content.config.ts) rather than individual Astro route files | dynamic_url |
| Django Admin under /admin/ and OIDC endpoints under /oidc/ (when LD_ENABLE_OIDC=True) are mounted from third-party packages (django.contrib.admin, mozilla_django_oidc.urls) rather than declared individually in project code | address_in_library |
| bookmarks/services/monolith.py and settings LD_MONOLITH_PATH/LD_MONOLITH_OPTIONS have no runtime callers (retained prototype tested in bookmarks/tests/test_monolith_service.py) | no_caller_in_repository |
| bookmarks/services/tasks.py retains four empty legacy Huey task stubs (_load_web_archive_snapshot_task, _schedule_bookmarks_without_snapshots_task, _schedule_html_snapshots_task, _create_html_snapshot_task) for queue backwards compatibility | note |
| bookmarks/management/commands/migrate_tasks.py dynamically imports legacy task functions via importlib.import_module from SQLite background_task rows | dynamic_dispatch |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| linkding-frontend | No JavaScript unit test runner or JS test files are declared in package.json. | Frontend web components and Turbo interactions are tested end-to-end through Python Playwright tests in linkding (bookmarks/tests_e2e/). | no_tests |
| linkding-docs | No test suite is declared in docs/package.json. | docs/ only runs astro check during npm run build. | no_tests |
| linkding-docs | Documentation site has no browser UI tests. | No Playwright or Cypress tests exist under docs/. | no_ui_tests |
| linkding-frontend | linkding-frontend has no standalone start command. | package.json only runs esbuild to compile bookmarks/static/bundle.js and theme CSS served by the Django/uWSGI server. | not_started |
| linkding-frontend | No debug command for linkding-frontend. | It is a static esbuild bundle compiled to disk rather than a runtime server process. | no_debug |
| linkding | Port of uv run manage.py runserver inside scripts/run-postgres.sh:30 and of Django LiveServerTestCase during Playwright E2E tests. | scripts/run-postgres.sh omits a host:port argument (relying on Django's default 8000) and LiveServerTestCase binds an ephemeral OS port. | port_not_declared |
| linkding-docs | Port of astro preview (docs/package.json:9). | docs/package.json and docs/README.md do not name the preview server port. | port_not_declared |
| linkding | Hardcoded development SECRET_KEY in bookmarks/settings/base.py:25 and hardcoded test user password in bookmarks/tests/helpers.py:281. | Development and test defaults are written directly in Python source; values were masked and not read. | secret_in_source |
| linkding | Hardcoded local development passwords and OIDC secrets in scripts/run-docker.sh:11, scripts/run-postgres.sh:10,23,26, scripts/test-postgres.sh:12,24, scripts/test-environments/postgres/compose.yml:11,22,28, scripts/test-environments/authelia-oidc/compose.yml:14,17, scripts/test-environments/authelia-oidc/authelia/configuration.yml, and scripts/test-environments/authelia-oidc/authelia/users_database.yml:13. | Local test scripts and test-only compose/Authelia files contain literal test credentials; all secret values were masked and not read. | secret_in_source |
| linkding | make lint (uv run ruff check bookmarks), make format (ruff format, djlint), scripts/release.sh, scripts/generate-changelog.py, and admin/utility management commands (backup, full_backup, ensure_superuser, import_netscape). | Linting, formatting, release tagging, changelog generation, and operational backup/import utilities fall outside tests, starts, builds, prepares, and debug. | other_kind |
| linkding-frontend | npx prettier bookmarks/frontend --write and npx prettier bookmarks/styles --write (Makefile:26-27). | Code formatting commands fall outside the five command kinds. | other_kind |
| linkding-docs | npm run astro (docs/package.json:10). | Generic Astro CLI passthrough script. | other_kind |
|  | Docker Hub and GitHub Container Registry release pushes in .github/workflows/build.yaml and build-test.yaml require DOCKERHUB_USERNAME, DOCKERHUB_TOKEN, and GitHub package write credentials. | Container image release pushes require external registry credentials. | external_account_required |
