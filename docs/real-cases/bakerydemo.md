# The Wagtail Bakery (`bakerydemo`)

Written by `python tests/references/case_pages.py` from the references in `examples/bakerydemo/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/wagtail/bakerydemo |
| commit | 890285b95dcf980215ab9e9942d64ed2b47c48c3 |
| licence | BSD-3-Clause |
| why | Wagtail CMS on Django from requirements files only; services split between compose, settings and environment variables |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 81 |
| flows | 30 |
| flow steps | 126 |
| modules | 2 |
| entry points | 105 |
| routes joined to callers | 29 |
| external calls | 19 |
| stores | 41 |
| declared commands | 32 |
| proposed commands | 1 |
| environment variables | 55 |
| of which secret | 12 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The Wagtail Bakery | altro |  |  |  | Demonstration site of a bakery built with the Wagtail CMS on Django: public pages, editorial admin, content APIs and demo data. | . | `[{"at": "bakerydemo/settings/base.py:273", "has": "WAGTAIL_SITE_NAME = \"The Wagtail Bakery\""}]` |  |  |  |  |  |  |
| Site | applicazione |  | The Wagtail Bakery | Browser, Heroku | The Django project that serves the public pages, the Wagtail admin, the APIs, the files and the management commands. | bakerydemo, manage.py, public | `[{"at": "bakerydemo/settings/base.py:102", "has": "ROOT_URLCONF = \"bakerydemo.urls\""}, {"at": "bakerydemo/wsgi.py:19", "has": "get_wsgi_application()"}]` |  |  |  |  |  |  |
| Database | database |  | The Wagtail Bakery | Postgres, SQLite | The relational database of the site: SQLite locally, Postgres when DATABASE_URL is set; the schema is in the migrations of the apps. | bakerydemo/base/migrations, bakerydemo/blog/migrations, bakerydemo/breads/migrations, bakerydemo/locations/migrations, bakerydemo/people/migrations, bakerydemo/recipes/migrations, bakerydemo/settings/base.py | `[{"at": "bakerydemo/settings/base.py:130", "has": "dj_database_url.config"}, {"at": "bakerydemo/settings/base.py:136", "has": "django.db.backends.sqlite3"}]` |  |  |  |  |  |  |
| Continuous integration | altro |  | The Wagtail Bakery | Github Actions | The three workflows: checks and tests on every push, the container build with the tests inside Docker Compose, the nightly release. | .github/workflows | `[{"at": ".github/workflows/ci.yml:41", "has": "manage.py test"}, {"at": ".github/workflows/nightly.yml:5", "has": "cron: '0 2 * * *'"}]` |  |  |  |  |  |  |
| Packaging and release | altro |  | The Wagtail Bakery | Heroku | The Docker image with uWSGI, the compose file for a local trial and the files Heroku reads to build and release. | Dockerfile, docker-compose.yml, docker-entrypoint.sh, etc/uwsgi.ini, Procfile, heroku.yml, runtime.txt | `[{"at": "Dockerfile:74", "has": "CMD [\"uwsgi\", \"/code/etc/uwsgi.ini\"]"}, {"at": "heroku.yml:4", "has": "dockerfile: Dockerfile"}]` |  |  |  |  |  |  |
| Site frame | schermata |  | Site | Browser | What every public page has around it: main menu, search box, theme toggle, breadcrumbs and footer. | bakerydemo/templates/base.html, bakerydemo/templates/includes/header.html, bakerydemo/templates/includes/footer.html, bakerydemo/templates/includes/messages.html, bakerydemo/templates/tags/top_menu.html, bakerydemo/templates/tags/breadcrumbs.html, bakerydemo/templates/base/include/footer_text.html, bakerydemo/base/templatetags/navigation_tags.py, bakerydemo/static/js/main.js, bakerydemo/static/css | `[{"at": "bakerydemo/templates/base.html:64", "has": "includes/header.html"}, {"at": "bakerydemo/templates/includes/header.html:57", "has": "role=\"search\""}]` |  |  |  |  |  |  |
| Home page | schermata |  | Site | Browser | The opening page: hero image and text, a promotional area and three featured sections with their child pages. | bakerydemo/templates/base/home_page.html, bakerydemo/base/models.py::HomePage | `[{"at": "bakerydemo/base/models.py:270", "has": "class HomePage(Page)"}, {"at": "bakerydemo/templates/base/home_page.html:33", "has": "featured_section_1"}]` |  |  |  |  |  |  |
| Blog | schermata |  | Site | Browser | The blog section: the list of posts, also by tag, and the post. | bakerydemo/blog/models.py, bakerydemo/templates/blog | `[{"at": "bakerydemo/templates/blog/blog_index_page.html:19", "has": "<h1 class=\"index-header__title\">Blog</h1>"}]` |  |  |  |  |  |  |
| Blog index page | schermata |  | Blog | Browser | The published posts, newest first, and the tag pills; the sub-routes tags/ and tags/<tag>/ of the page filter by tag. | bakerydemo/blog/models.py::BlogIndexPage, bakerydemo/templates/blog/blog_index_page.html, bakerydemo/templates/includes/card/blog-listing-card.html | `[{"at": "bakerydemo/blog/models.py:160", "has": "class BlogIndexPage(RoutablePageMixin, Page)"}, {"at": "bakerydemo/blog/models.py:213", "has": "name=\"tag_archive\""}]` |  |  |  |  |  |  |
| Blog post page | schermata |  | Blog | Browser | One post with its authors, date, block body and tags. | bakerydemo/blog/models.py::BlogPage, bakerydemo/templates/blog/blog_page.html, bakerydemo/templates/base/include/header-blog.html | `[{"at": "bakerydemo/blog/models.py:53", "has": "class BlogPage(Page)"}, {"at": "bakerydemo/templates/blog/blog_page.html:14", "has": "page.authors"}]` |  |  |  |  |  |  |
| Breads | schermata |  | Site | Browser | The breads section: the paginated list and the page of one bread. | bakerydemo/breads/models.py, bakerydemo/templates/breads | `[{"at": "bakerydemo/breads/models.py:227", "has": "subpage_types = [\"BreadPage\"]"}]` |  |  |  |  |  |  |
| Bread index page | schermata |  | Breads | Browser | The published breads, twelve per page, newest first. | bakerydemo/breads/models.py::BreadsIndexPage, bakerydemo/templates/breads/breads_index_page.html, bakerydemo/templates/includes/pagination.html | `[{"at": "bakerydemo/breads/models.py:202", "has": "class BreadsIndexPage(Page)"}, {"at": "bakerydemo/breads/models.py:252", "has": "Paginator(self.get_breads(), 12)"}]` |  |  |  |  |  |  |
| Bread page | schermata |  | Breads | Browser | One bread with its origin, type and ingredients. | bakerydemo/breads/models.py::BreadPage, bakerydemo/templates/breads/bread_page.html | `[{"at": "bakerydemo/breads/models.py:116", "has": "class BreadPage(Page)"}, {"at": "bakerydemo/templates/breads/bread_page.html:35", "has": "page.ordered_ingredients"}]` |  |  |  |  |  |  |
| Locations | schermata |  | Site | Browser | The section of the bakery's locations: the list and the page of one location. | bakerydemo/locations, bakerydemo/templates/locations, bakerydemo/static/js/location-status.js | `[{"at": "bakerydemo/locations/models.py:128", "has": "subpage_types = [\"LocationPage\"]"}]` |  |  |  |  |  |  |
| Location index page | schermata |  | Locations | Browser | The published locations in title order. | bakerydemo/locations/models.py::LocationsIndexPage, bakerydemo/templates/locations/locations_index_page.html, bakerydemo/templates/includes/card/picture-card.html | `[{"at": "bakerydemo/locations/models.py:112", "has": "class LocationsIndexPage(Page)"}]` |  |  |  |  |  |  |
| Location page | schermata |  | Locations | Browser | One location with its address, opening hours and the open or closed status the browser asks the v3 API for. | bakerydemo/locations/models.py::LocationPage, bakerydemo/templates/locations/location_page.html, bakerydemo/static/js/location-status.js | `[{"at": "bakerydemo/locations/models.py:157", "has": "class LocationPage(Page)"}, {"at": "bakerydemo/templates/locations/location_page.html:40", "has": "<location-status url="}]` |  |  |  |  |  |  |
| Recipes | schermata |  | Site | Browser | The recipes section: the list and the page of one recipe. | bakerydemo/recipes, bakerydemo/templates/recipes, bakerydemo/templates/blocks/recipe_step_block.html | `[{"at": "bakerydemo/recipes/models.py:168", "has": "subpage_types = [\"RecipePage\"]"}]` |  |  |  |  |  |  |
| Recipe index page | schermata |  | Recipes | Browser | The published recipes, newest first. | bakerydemo/recipes/models.py::RecipeIndexPage, bakerydemo/templates/recipes/recipe_index_page.html | `[{"at": "bakerydemo/recipes/models.py:150", "has": "class RecipeIndexPage(Page)"}]` |  |  |  |  |  |  |
| Recipe page | schermata |  | Recipes | Browser | One recipe with its authors, backstory, ingredients and steps. | bakerydemo/recipes/models.py::RecipePage, bakerydemo/recipes/blocks.py, bakerydemo/templates/recipes/recipe_page.html | `[{"at": "bakerydemo/recipes/models.py:46", "has": "class RecipePage(Page)"}]` |  |  |  |  |  |  |
| People | schermata |  | Site | Browser | The people section: the paginated list and the page of one person. | bakerydemo/people, bakerydemo/templates/people | `[{"at": "bakerydemo/people/models.py:155", "has": "subpage_types = [\"PersonPage\"]"}]` |  |  |  |  |  |  |
| People index page | schermata |  | People | Browser | The published person pages, twelve per page. | bakerydemo/people/models.py::PeopleIndexPage, bakerydemo/templates/people/people_index_page.html | `[{"at": "bakerydemo/people/models.py:132", "has": "class PeopleIndexPage(Page)"}]` |  |  |  |  |  |  |
| Person page | schermata |  | People | Browser | One person with a country, a text and links to social profiles. | bakerydemo/people/models.py::PersonPage, bakerydemo/templates/people/person_page.html | `[{"at": "bakerydemo/people/models.py:51", "has": "class PersonPage(Page)"}]` |  |  |  |  |  |  |
| Gallery | schermata |  | Site | Browser | The images of a collection the editor chose. | bakerydemo/base/models.py::GalleryPage, bakerydemo/templates/base/gallery_page.html, bakerydemo/templates/tags/gallery.html, bakerydemo/base/templatetags/gallery_tags.py | `[{"at": "bakerydemo/base/models.py:467", "has": "class GalleryPage(Page)"}, {"at": "bakerydemo/templates/base/gallery_page.html:16", "has": "{% gallery page.collection %}"}]` |  |  |  |  |  |  |
| Contact form | schermata |  | Site | Browser | A form whose fields the editor defines, with the thank-you page after the submission. | bakerydemo/base/models.py::FormPage, bakerydemo/templates/base/form_page.html, bakerydemo/templates/base/form_page_landing.html | `[{"at": "bakerydemo/base/models.py:532", "has": "class FormPage(AbstractEmailForm)"}, {"at": "bakerydemo/templates/base/form_page.html:29", "has": "method=\"POST\""}]` |  |  |  |  |  |  |
| Standard page | schermata |  | Site | Browser | A generic page with a title, an image, an introduction and a block body. | bakerydemo/base/models.py::StandardPage, bakerydemo/templates/base/standard_page.html, bakerydemo/base/blocks.py, bakerydemo/templates/blocks | `[{"at": "bakerydemo/base/models.py:234", "has": "class StandardPage(Page)"}]` |  |  |  |  |  |  |
| Search results | schermata |  | Site | Browser | The results of a search over blog posts, breads, locations and recipes, ten per page, with the search promotions when nothing is found. | bakerydemo/search, bakerydemo/templates/search/search_results.html | `[{"at": "bakerydemo/urls.py:25", "has": "path(\"search/\", search_views.search"}, {"at": "bakerydemo/templates/search/search_results.html:14", "has": "<h1>Search results</h1>"}]` | GET /search/ |  |  |  |  |  |
| Error pages | schermata |  | Site | Browser | The pages «Page not found» and «Internal server error»; with DEBUG they also open from test404/ and test500/. | bakerydemo/templates/404.html, bakerydemo/templates/500.html | `[{"at": "bakerydemo/urls.py:51", "has": "template_name=\"404.html\""}]` | GET /test404/, GET /test500/ |  |  |  |  |  |
| Wagtail admin | schermata |  | Site | Browser | The editorial interface Wagtail offers under admin/, with its own sign-in; the project adds menus, filters, previews and settings to it. | bakerydemo/base/wagtail_hooks.py, bakerydemo/breads/wagtail_hooks.py, bakerydemo/base/filters.py, bakerydemo/templates/base/preview, bakerydemo/templates/wagtailcore | `[{"at": "bakerydemo/urls.py:18", "has": "path(\"admin/\", include(wagtailadmin_urls))"}]` | GET /admin/ |  |  |  |  |  |
| Bakery Misc (admin menu) | schermata |  | Wagtail admin | Browser | The admin menu item with the lists of People and Footer text, with filters and export. | bakerydemo/base/wagtail_hooks.py::BakerySnippetViewSetGroup, bakerydemo/base/wagtail_hooks.py::PersonViewSet, bakerydemo/base/wagtail_hooks.py::FooterTextViewSet | `[{"at": "bakerydemo/base/wagtail_hooks.py:86", "has": "menu_label = \"Bakery Misc\""}]` |  |  |  |  |  |  |
| Breads (admin menu) | schermata |  | Wagtail admin | Browser | The admin menu item with the filterable list of bread pages and the lists of ingredients, bread types and countries of origin. | bakerydemo/breads/wagtail_hooks.py::BreadMenuGroup, bakerydemo/breads/wagtail_hooks.py::BreadPageListingViewSet, bakerydemo/breads/wagtail_hooks.py::BreadIngredientSnippetViewSet, bakerydemo/breads/wagtail_hooks.py::BreadTypeSnippetViewSet, bakerydemo/breads/wagtail_hooks.py::CountryModelViewSet | `[{"at": "bakerydemo/breads/wagtail_hooks.py:101", "has": "menu_label = \"Breads\""}]` |  |  |  |  |  |  |
| Settings (admin) | schermata |  | Wagtail admin | Browser | The two settings forms the project registers in the admin: social links and the title suffix. | bakerydemo/base/models.py::GenericSettings, bakerydemo/base/models.py::SiteSettings | `[{"at": "bakerydemo/base/models.py:580", "has": "@register_setting(icon=\"cog\")"}, {"at": "bakerydemo/base/models.py:601", "has": "@register_setting(icon=\"site\")"}]` |  |  |  |  |  |  |
| User approval task | funzionalità |  | Wagtail admin |  | A task type of Wagtail's approval workflows that only the named user can approve, reject or cancel. | bakerydemo/base/models.py::UserApprovalTask, bakerydemo/base/models.py::UserApprovalTaskState | `[{"at": "bakerydemo/base/models.py:619", "has": "class UserApprovalTask(Task)"}]` |  |  |  |  |  |  |
| Django admin | schermata |  | Site | Browser | Django's admin under django-admin/, with no model registered by the project. | bakerydemo/urls.py::admin | `[{"at": "bakerydemo/urls.py:17", "has": "path(\"django-admin/\", admin.site.urls)"}]` | GET /django-admin/ |  |  |  |  |  |
| Content API v2 | servizio o API |  | Site |  | Wagtail's read-only API with five groups of routes: pages, images, documents, redirects and persons. | bakerydemo/api.py, bakerydemo/base/api.py | `[{"at": "bakerydemo/urls.py:27", "has": "path(\"api/v2/\", api_router.urls)"}, {"at": "bakerydemo/api.py:20", "has": "register_endpoint(\"persons\", PersonApiViewSet)"}]` | GET /api/v2/pages/, GET /api/v2/images/, GET /api/v2/documents/, GET /api/v2/redirects/, GET /api/v2/persons/ |  |  |  |  |  |
| API v3 preview | servizio o API |  | Site |  | Wagtail's v3 API mounted under api/v3-preview/: it reads the pages and, with a token, writes them; the location page uses it for the opening status. | bakerydemo/urls.py::api | `[{"at": "bakerydemo/urls.py:28", "has": "path(\"api/v3-preview/\", api.urls)"}, {"at": "bakerydemo/settings/base.py:55", "has": "wagtail.api.v3"}]` | GET /api/v3-preview/ |  |  |  |  |  |
| Images and documents | servizio o API |  | Site |  | The routes that serve the documents and the images resized on request. | bakerydemo/urls.py::ServeView, bakerydemo/urls.py::wagtaildocs_urls | `[{"at": "bakerydemo/urls.py:19", "has": "path(\"documents/\", include(wagtaildocs_urls))"}, {"at": "bakerydemo/urls.py:22", "has": "ServeView.as_view()"}]` | GET /documents/, GET /images/{signature}/{id}/{filter}/{filename} |  |  |  |  |  |
| Sitemap and robots | servizio o API |  | Site |  | The sitemap Wagtail generates and the robots.txt file WhiteNoise serves from the public folder. | bakerydemo/urls.py::sitemap, public/robots.txt | `[{"at": "bakerydemo/urls.py:26", "has": "path(\"sitemap.xml\", sitemap)"}, {"at": "bakerydemo/settings/base.py:195", "has": "WHITENOISE_ROOT = os.path.join(BASE_DIR, \"public\")"}]` | GET /sitemap.xml, GET /robots.txt |  |  |  |  |  |
| Site basic auth | autenticazione |  | Site |  | The protection of the whole site with a user name and a password, on in production only when BASIC_AUTH_ENABLED is true. | bakerydemo/templates/base/basic_auth.html, bakerydemo/settings/production.py | `[{"at": "bakerydemo/settings/production.py:232", "has": "baipw.middleware.BasicAuthIPWhitelistMiddleware"}, {"at": "bakerydemo/templates/base/basic_auth.html:22", "has": "Authentication Required"}]` |  |  |  |  |  |  |
| Management commands | funzionalità |  | Site |  | The four manage.py commands the project adds for the data of the demo. | bakerydemo/base/management/commands | `[{"at": "bakerydemo/base/management/commands/load_initial_data.py:10", "has": "class Command(BaseCommand)"}]` |  |  |  |  |  |  |
| Demo data load | funzionalità |  | Management commands |  | The command load_initial_data: copies the fixture's files to the storage, loads the fixture into the database and rebuilds the indexes. | bakerydemo/base/management/commands/load_initial_data.py | `[{"at": "bakerydemo/base/management/commands/load_initial_data.py:40", "has": "call_command(\"loaddata\", fixture_file"}]` |  |  |  |  |  |  |
| Demo reset | funzionalità |  | Management commands |  | The command reset_demo, on PostgreSQL only: deletes the files, resets the schema, migrates, clears the caches, reloads the data and resets the admin password. | bakerydemo/base/management/commands/reset_demo.py | `[{"at": "bakerydemo/base/management/commands/reset_demo.py:32", "has": "call_command(\"reset_schema\""}]` |  |  |  |  |  |  |
| Admin password reset | funzionalità |  | Management commands |  | The command reset_admin_password: gives the user admin the password of the setting ADMIN_PASSWORD. | bakerydemo/base/management/commands/reset_admin_password.py | `[{"at": "bakerydemo/base/management/commands/reset_admin_password.py:13", "has": "set_password(settings.ADMIN_PASSWORD)"}]` |  |  |  |  |  |  |
| Random data generation | funzionalità |  | Management commands |  | The command create_random_data: creates random pages, snippets and images for load tests. | bakerydemo/base/management/commands/create_random_data.py | `[{"at": "bakerydemo/base/management/commands/create_random_data.py:27", "has": "Creates random data"}]` |  |  |  |  |  |  |
| Uploaded files | filesystem |  | Site |  | The media folder with the uploaded images and documents, used when the default storage is the disk. | bakerydemo/media | `[{"at": "bakerydemo/settings/base.py:190", "has": "MEDIA_ROOT = os.path.join(PROJECT_DIR, \"media\")"}]` |  |  |  |  |  |  |
| Demo data fixture | filesystem |  | Site |  | The file bakerydemo.json with the contents and the users of the demo, and the media folder with their images and documents. | bakerydemo/base/fixtures | `[{"at": "bakerydemo/base/management/commands/load_initial_data.py:27", "has": "bakerydemo.json"}]` |  |  |  |  |  |  |
| Theme preference | entità |  | Site | Browser | The visitor's light or dark theme choice stored in the browser's localStorage under key theme. | store:localStorage/theme | `[{"at": "bakerydemo/static/js/main.js:67", "has": "storage.set('theme', nextTheme)"}, {"at": "bakerydemo/templates/base.html:46", "has": "localStorage.getItem(\"theme\")"}]` |  |  |  |  |  |  |
| Page | entità |  | Database | Database | A page of Wagtail's tree: the framework's common table and the tables of the project's generic types (home, standard, gallery). | bakerydemo/base/models.py::HomePage, bakerydemo/base/models.py::StandardPage, bakerydemo/base/models.py::GalleryPage, store:database/wagtailcore_page, store:database/base_homepage, store:database/base_standardpage, store:database/base_gallerypage | `[{"at": "bakerydemo/base/management/commands/load_initial_data.py:37", "has": "Page.objects.filter"}]` |  |  |  |  |  |  |
| Blog post | entità |  | Database | Database | A blog post with its authors. | bakerydemo/blog/models.py::BlogPage, bakerydemo/blog/models.py::BlogPersonRelationship, store:database/blog_blogpage, store:database/blog_blogpersonrelationship | `[{"at": "bakerydemo/blog/models.py:53", "has": "class BlogPage(Page)"}]` |  |  |  |  |  |  |
| Tag | entità |  | Database | Database | A tag of the blog posts. | bakerydemo/blog/models.py::BlogPageTag, store:database/blog_blogpagetag, store:database/taggit_tag | `[{"at": "bakerydemo/blog/models.py:41", "has": "class BlogPageTag(TaggedItemBase)"}]` |  |  |  |  |  |  |
| Bread | entità |  | Database | Database | A bread with its origin, type and ingredients. | bakerydemo/breads/models.py::BreadPage, store:database/breads_breadpage, store:database/breads_breadpage_ingredients | `[{"at": "bakerydemo/breads/models.py:152", "has": "ingredients = ParentalManyToManyField(\"BreadIngredient\""}]` |  |  |  |  |  |  |
| Bread type | entità |  | Database | Database | A type of bread, with its revisions. | bakerydemo/breads/models.py::BreadType, store:database/breads_breadtype | `[{"at": "bakerydemo/breads/models.py:79", "has": "class BreadType(RevisionMixin, models.Model)"}]` |  |  |  |  |  |  |
| Bread ingredient | entità |  | Database | Database | An ingredient of the breads, with draft state and revisions. | bakerydemo/breads/models.py::BreadIngredient, store:database/breads_breadingredient | `[{"at": "bakerydemo/breads/models.py:42", "has": "class BreadIngredient("}]` |  |  |  |  |  |  |
| Country of origin | entità |  | Database | Database | A country of origin of the breads, also used as the place of a person. | bakerydemo/breads/models.py::Country, store:database/breads_country | `[{"at": "bakerydemo/breads/models.py:16", "has": "class Country(models.Model)"}]` |  |  |  |  |  |  |
| Location | entità |  | Database | Database | A location of the bakery with its address, coordinates, operating days and time slots. | bakerydemo/locations/models.py::LocationPage, bakerydemo/locations/models.py::LocationOperatingDay, bakerydemo/locations/models.py::LocationOperatingTimeSlot, store:database/locations_locationpage, store:database/locations_locationoperatingday, store:database/locations_locationoperatingtimeslot | `[{"at": "bakerydemo/locations/models.py:70", "has": "class LocationOperatingTimeSlot(Orderable)"}]` |  |  |  |  |  |  |
| Recipe | entità |  | Database | Database | A recipe with its authors. | bakerydemo/recipes/models.py::RecipePage, bakerydemo/recipes/models.py::RecipePersonRelationship, store:database/recipes_recipepage, store:database/recipes_recipepersonrelationship | `[{"at": "bakerydemo/recipes/models.py:19", "has": "class RecipePersonRelationship(Orderable, models.Model)"}]` |  |  |  |  |  |  |
| Person profile | entità |  | Database | Database | The page of a person with a country and social links. | bakerydemo/people/models.py::PersonPage, store:database/people_personpage | `[{"at": "bakerydemo/people/models.py:74", "has": "social_links = StreamField("}]` |  |  |  |  |  |  |
| Person | entità |  | Database | Database | A person of the bakery (name, job title, image), author of posts and recipes, with draft state, locking, revisions and an approval workflow. | bakerydemo/base/models.py::Person, store:database/base_person | `[{"at": "bakerydemo/base/models.py:46", "has": "class Person("}]` |  |  |  |  |  |  |
| Footer text | entità |  | Database | Database | The text of the footer, translatable, with draft state and revisions. | bakerydemo/base/models.py::FooterText, store:database/base_footertext | `[{"at": "bakerydemo/base/models.py:186", "has": "class FooterText("}]` |  |  |  |  |  |  |
| Form | entità |  | Database | Database | A form and its fields, defined by the editor. | bakerydemo/base/models.py::FormPage, bakerydemo/base/models.py::FormField, store:database/base_formpage, store:database/base_formfield | `[{"at": "bakerydemo/base/models.py:519", "has": "class FormField(AbstractFormField)"}]` |  |  |  |  |  |  |
| Form submission | entità |  | Database | Database | An answer a visitor sent, in the table of wagtail.contrib.forms; the admin shows it in the submissions panel. | store:database/wagtailforms_formsubmission | `[{"at": "bakerydemo/base/models.py:546", "has": "FormSubmissionsPanel()"}]` |  |  |  |  |  |  |
| Site setting | entità |  | Database | Database | The shared social links and the title suffix of each site. | bakerydemo/base/models.py::GenericSettings, bakerydemo/base/models.py::SiteSettings, store:database/base_genericsettings, store:database/base_sitesettings | `[{"at": "bakerydemo/base/models.py:602", "has": "class SiteSettings(BaseSiteSetting)"}]` |  |  |  |  |  |  |
| Approval task | entità |  | Database | Database | The approval task bound to one user, and its state. | bakerydemo/base/models.py::UserApprovalTask, bakerydemo/base/models.py::UserApprovalTaskState, store:database/base_userapprovaltask, store:database/base_userapprovaltaskstate | `[{"at": "bakerydemo/base/models.py:624", "has": "user = models.ForeignKey("}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | A user of the admin, in the table of django.contrib.auth; the fixture brings six. | store:database/auth_user | `[{"at": "bakerydemo/base/management/commands/reset_admin_password.py:9", "has": "User.objects.get(username=\"admin\")"}]` |  |  |  |  |  |  |
| Image | entità |  | Database | Database | An uploaded image, in the table of wagtail.images; the file is in the storage. | store:database/wagtailimages_image | `[{"at": "bakerydemo/base/templatetags/gallery_tags.py:10", "has": "Image.objects.filter(collection=gallery)"}]` |  |  |  |  |  |  |
| Document | entità |  | Database | Database | An uploaded document, in the table of wagtail.documents; the file is in the storage. | store:database/wagtaildocs_document | `[{"at": "bakerydemo/base/management/commands/reset_demo.py:28", "has": "get_document_model().objects.all().delete()"}]` |  |  |  |  |  |  |
| Search query | entità |  | Database | Database | The text of a search and the count of its uses, in the tables of wagtail.contrib.search_promotions. | store:database/wagtailsearchpromotions_query | `[{"at": "bakerydemo/search/views.py:43", "has": "Query.get(search_query)"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | Who opens the public pages, searches and sends the contact form. |  | `[{"at": "bakerydemo/urls.py:56", "has": "path(\"\", include(wagtail_urls))"}]` |  | bakerydemo/urls.py:56 |  |  |  |  |
| Editor | attore | external |  |  | Who signs in to the admin to write, approve and publish the contents; the demo has administrators, an editor and a moderator. |  | `[{"at": "bakerydemo/urls.py:18", "has": "wagtailadmin_urls"}]` |  | bakerydemo/urls.py:18, readme.md:233 |  |  |  |  |
| Developer | attore | external |  |  | Who prepares the environment, runs the manage.py commands and pushes the code. |  | `[{"at": "readme.md:169", "has": "./manage.py load_initial_data"}]` |  | readme.md:168, .github/workflows/ci.yml:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser the public pages and the admin run in. |  | `[{"at": "bakerydemo/templates/base.html:3", "has": "<!DOCTYPE html>"}]` |  | bakerydemo/templates/base.html:3 |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server: a container in the compose file, a service of the platform in production. |  | `[{"at": "docker-compose.yml:8", "has": "image: postgres:18.1"}, {"at": "bakerydemo/settings/base.py:131", "has": "startswith(\"postgres://\")"}]` |  | docker-compose.yml:8, bakerydemo/settings/base.py:131, requirements/production.txt:5 | postgresql | provider | database of the compose file and of production | connection to the address in the variable DATABASE_URL |
| SQLite | database | external |  |  | The SQLite file used when DATABASE_URL is absent; its name comes from DATABASE_NAME. |  | `[{"at": "bakerydemo/settings/base.py:138", "has": "os.environ.get(\"DATABASE_NAME\", \"bakerydemodb\")"}]` |  | bakerydemo/settings/base.py:136 | sqlite | provider | default database locally and in the CI tests | file bakerydemodb in the project root, opened by Django's engine |
| Redis | database | external |  |  | Django's cache and the cache of the image renditions; the compose file starts a Redis that the dev settings do not use. |  | `[{"at": "bakerydemo/settings/production.py:72", "has": "django_redis.cache.RedisCache"}]` |  | bakerydemo/settings/production.py:53, bakerydemo/settings/production.py:72, docker-compose.yml:14, requirements/production.txt:11 | redis | provider | server cache in production | connection to the address in REDIS_TLS_URL or REDIS_URL, with the production settings only |
| Elasticsearch | database | external |  |  | The search engine used only when ELASTICSEARCH_ENDPOINT is set; otherwise the search is in the database. |  | `[{"at": "bakerydemo/settings/production.py:99", "has": "wagtail.search.backends.elasticsearch5"}]` |  | bakerydemo/settings/production.py:92, bakerydemo/settings/production.py:99, requirements/production.txt:2 | elasticsearch | provider | search engine in production | Wagtail's search backend towards ELASTICSEARCH_ENDPOINT, with AWS request signing when the credentials are there |
| AWS S3 | database | external |  |  | The bucket that holds images and documents instead of the disk. |  | `[{"at": "bakerydemo/settings/production.py:151", "has": "storages.backends.s3boto3.S3Boto3Storage"}]` |  | bakerydemo/settings/production.py:147, bakerydemo/settings/production.py:151, requirements/production.txt:6 | aws.s3 | provider | storage of the uploaded files in production | storage backend of django-storages, when AWS_STORAGE_BUCKET_NAME is set |
| Cloud Storage | database | external |  |  | The Google Cloud bucket that holds images and documents instead of the disk. |  | `[{"at": "bakerydemo/settings/production.py:166", "has": "storages.backends.gcloud.GoogleCloudStorage"}]` |  | bakerydemo/settings/production.py:159, bakerydemo/settings/production.py:166, requirements/production.txt:7 | gcp.gcs | provider | storage of the uploaded files in production | storage backend of django-storages, when GS_BUCKET_NAME is set |
| Google Maps | servizio o API | external |  |  | The maps service the key GOOGLE_MAP_API_KEY is meant for: the location page receives it and loads no map. |  | `[{"at": "bakerydemo/locations/models.py:251", "has": "settings.GOOGLE_MAP_API_KEY"}]` |  | bakerydemo/settings/base.py:262, bakerydemo/locations/models.py:251 | gcp.maps | provider | map of a location | key in the settings passed to the context of the location page; no template uses it at this commit |
| Cloudflare | servizio o API | external |  |  | The CDN whose copies are purged when a page is published. |  | `[{"at": "bakerydemo/settings/production.py:200", "has": "wagtail.contrib.frontend_cache.backends.CloudflareBackend"}]` |  | bakerydemo/settings/production.py:197, bakerydemo/settings/production.py:200 | cloudflare | provider | cache in front of the site in production | cache purge API, from Wagtail's frontend_cache module, when a token is set |
| Heroku | servizio o API | external |  |  | The platform the demo is built and released on. |  | `[{"at": "heroku.yml:11", "has": "manage.py migrate --noinput"}, {"at": "Procfile:2", "has": "web: uwsgi ./etc/uwsgi.ini"}]` |  | Procfile:2, heroku.yml:1, runtime.txt:1, bakerydemo/settings/production.py:22 | heroku | provider | release platform | image built from heroku.yml, release and start commands of the Procfile |
| Github Actions | servizio o API | external |  |  | The service that runs the repository's workflows. |  | `[{"at": ".github/workflows/ci.yml:13", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml:1, .github/workflows/docker.yml:1, .github/workflows/nightly.yml:1 | github.actions | provider | continuous integration and nightly release | workflows started by a push, a pull request, a schedule and by hand |
| releases.wagtail.org | servizio o API | external |  |  | The site the image build takes the address of the latest nightly build of Wagtail from. |  | `[{"at": "Dockerfile:43", "has": "https://releases.wagtail.org/nightly/latest.json"}]` |  | Dockerfile:43 |  | provider | source of the nightly build of Wagtail | download with curl while the image is built, when NIGHTLY is 1 |

## 4. Flows

### Navigation from the site menu

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Site frame, Page, Footer text |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site frame | an item of the main menu |

**Effects**

| node | what |
| --- | --- |
| Site frame | menu, breadcrumbs and footer of the opened page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Site frame | the chosen menu item | attiva | bakerydemo/templates/tags/top_menu.html:6 | {% pageurl menuitem %} |
| 2 | Page | Site frame | the live child pages of the site root shown in menus | legge | bakerydemo/base/templatetags/navigation_tags.py:31 | parent.get_children().live().in_menu() |
| 3 | Page | Site frame | the ancestors of the page, for the breadcrumbs | legge | bakerydemo/base/templatetags/navigation_tags.py:56 | Page.objects.ancestor_of(self, inclusive=True) |
| 4 | Footer text | Site frame | the live footer text | legge | bakerydemo/base/templatetags/navigation_tags.py:72 | FooterText.objects.filter(live=True) |

### Theme switching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Site frame, Theme preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site frame | the theme toggle button in the header |

**Effects**

| node | what |
| --- | --- |
| Theme preference | the chosen theme saved in localStorage |
| Site frame | the page rendered in light or dark theme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Site frame | click on the theme toggle | attiva | bakerydemo/templates/includes/header.html:50 | data-theme-toggle |
| 2 | Site frame | Theme preference | the chosen theme (light or dark) | scrive | bakerydemo/static/js/main.js:67 | storage.set('theme', nextTheme) |
| 3 | Theme preference | Site frame | the stored theme preference on page load | legge | bakerydemo/templates/base.html:46 | localStorage.getItem("theme") |

### Home page opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Home page, Page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home page | GET / (Wagtail's route, which resolves the page from the tree) |

**Effects**

| node | what |
| --- | --- |
| Home page | the home page with its featured sections |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Home page | the address of the site root | attiva | bakerydemo/urls.py:56 | include(wagtail_urls) |
| 2 | Page | Home page | the first child pages of the featured sections | legge | bakerydemo/templates/base/home_page.html:33 | page.featured_section_1.specific.children |

### Blog reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Blog index page, Blog post page, Blog post, Tag, Person |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Blog index page | the blog page and its sub-routes tags/ and tags/<tag>/ |
| controllo dell'interfaccia | Blog post page | the pill of a tag |

**Effects**

| node | what |
| --- | --- |
| Blog post page | the post with its authors and tags |
| Blog index page | the posts, all or of one tag |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Blog index page | the address of the blog page | attiva | bakerydemo/urls.py:56 | include(wagtail_urls) |
| 2 | Blog post | Blog index page | the published posts, newest first | legge | bakerydemo/blog/models.py:204 | BlogPage.objects.descendant_of(self).live() |
| 3 | Tag | Blog index page | the tag of the sub-route tags/<tag>/ | legge | bakerydemo/blog/models.py:216 | Tag.objects.get(slug=tag) |
| 4 | Blog index page | Blog post page | the chosen post | attiva | bakerydemo/templates/includes/card/blog-listing-card.html:4 | {% pageurl blog %} |
| 5 | Person | Blog post page | the live authors of the post | legge | bakerydemo/blog/models.py:134 | self.blog_person_relationship.filter( |
| 6 | Blog post page | Blog index page | the tag chosen in the post | attiva | bakerydemo/templates/blog/blog_page.html:29 | {{ tag.url }} |

### Bread browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Bread index page, Bread page, Bread, Bread ingredient, Bread type, Country of origin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bread index page | a page number or the card of a bread |

**Effects**

| node | what |
| --- | --- |
| Bread page | the bread with its origin, type and ingredients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Bread index page | the page number | attiva | bakerydemo/templates/includes/pagination.html:19 | href="?page={{ i }}" |
| 2 | Bread | Bread index page | the published breads, newest first | legge | bakerydemo/breads/models.py:238 | BreadPage.objects.live().descendant_of(self) |
| 3 | Bread index page | Bread page | the chosen bread | attiva | bakerydemo/templates/includes/card/listing-card.html:4 | href="{{ page.url }}" |
| 4 | Country of origin | Bread page | the origin country of the bread | legge | bakerydemo/templates/breads/bread_page.html:29 | {{ page.origin }} |
| 5 | Bread type | Bread page | the type of the bread | legge | bakerydemo/templates/breads/bread_page.html:33 | {{ page.bread_type }} |
| 6 | Bread ingredient | Bread page | the ingredients in order | legge | bakerydemo/breads/models.py:199 | self.ingredients.order_by("sort_order", "name") |

### Location browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Location index page, Location page, Location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Location index page | the card of a location |

**Effects**

| node | what |
| --- | --- |
| Location page | address and opening hours of the location |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Location index page | the chosen location card | attiva | bakerydemo/templates/includes/card/picture-card.html:4 | href="{{ page.url }}" |
| 2 | Location | Location index page | the published locations in title order | legge | bakerydemo/locations/models.py:142 | LocationPage.objects.descendant_of(self).live().order_by("title") |
| 3 | Location index page | Location page | the address of the location | attiva | bakerydemo/templates/locations/locations_index_page.html:11 | includes/card/picture-card.html |
| 4 | Location | Location page | operating days and time slots | legge | bakerydemo/templates/locations/location_page.html:49 | page.operating_days.all |

### Opening status of a location

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Location page, API v3 preview, Location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Location page | the location-status custom element connects when the location page opens and asks GET /api/v3-preview/ page detail |

**Effects**

| node | what |
| --- | --- |
| Location page | «This location is currently open» or «closed» |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Location page | API v3 preview | the request for the page of the location | chiama | bakerydemo/static/js/location-status.js:20 | fetch(this.url) |
| 2 | Location | API v3 preview | the field is_open, worked out from days and time slots | legge | bakerydemo/locations/models.py:211 | APIField("is_open") |
| 3 | API v3 preview | Location page | the JSON response with is_open | trasferisce | bakerydemo/static/js/location-status.js:21 | .then((response) => response.json()) |

### Recipe browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Recipe index page, Recipe page, Recipe, Person |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe index page | the card of a recipe |

**Effects**

| node | what |
| --- | --- |
| Recipe page | the recipe with its authors and steps |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Recipe index page | the chosen recipe card | attiva | bakerydemo/templates/recipes/recipe_index_page.html:11 | blog-listing-card.html" with blog=recipe |
| 2 | Recipe | Recipe index page | the published recipes, newest first | legge | bakerydemo/recipes/models.py:181 | RecipePage.objects.descendant_of(self).live() |
| 3 | Recipe index page | Recipe page | the address of the recipe | attiva | bakerydemo/templates/includes/card/blog-listing-card.html:4 | {% pageurl blog %} |
| 4 | Person | Recipe page | the live authors of the recipe | legge | bakerydemo/recipes/models.py:137 | self.recipe_person_relationship.filter( |

### People browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, People index page, Person page, Person profile, Country of origin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | People index page | the card of a person |

**Effects**

| node | what |
| --- | --- |
| Person page | the person with the country and social links |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | People index page | the chosen person card | attiva | bakerydemo/templates/people/people_index_page.html:11 | listing-card.html" with page=person |
| 2 | Person profile | People index page | the published person pages, newest first | legge | bakerydemo/people/models.py:166 | PersonPage.objects.live() |
| 3 | People index page | Person page | the address of the person page | attiva | bakerydemo/templates/includes/card/listing-card.html:4 | href="{{ page.url }}" |
| 4 | Person profile | Person page | the social links of the person | legge | bakerydemo/people/models.py:124 | self.social_links |
| 5 | Country of origin | Person page | the country of the person | legge | bakerydemo/templates/people/person_page.html:29 | {{ page.location }} |

### Image gallery viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Gallery, Image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gallery | the gallery page, resolved by Wagtail |

**Effects**

| node | what |
| --- | --- |
| Gallery | the grid of images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Gallery | the address of the gallery page | attiva | bakerydemo/urls.py:56 | include(wagtail_urls) |
| 2 | Image | Gallery | the images of the chosen collection | legge | bakerydemo/base/templatetags/gallery_tags.py:10 | Image.objects.filter(collection=gallery) |

### Site search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Site frame, Search results, Blog post, Bread, Location, Recipe, Elasticsearch, Search query |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site frame | the box «Search the bakery» of the header |
| rotta | Search results | GET /search/ |

**Effects**

| node | what |
| --- | --- |
| Search results | the results, ten per page |
| Search query | the count of the search raised |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Site frame | the text searched for | attiva | bakerydemo/templates/includes/header.html:59 | name="q" |
| 2 | Site frame | Search results | the parameter q | chiama | bakerydemo/templates/includes/header.html:57 | <form action="/search" method="get" |
| 3 | Blog post | Search results | the published posts that match | legge | bakerydemo/search/views.py:26 | BlogPage.objects.live().search(search_query) |
| 4 | Bread | Search results | the published breads that match | legge | bakerydemo/search/views.py:29 | BreadPage.objects.live().search(search_query) |
| 5 | Location | Search results | the published locations that match | legge | bakerydemo/search/views.py:32 | LocationPage.objects.live().search(search_query) |
| 6 | Recipe | Search results | the published recipes that match | legge | bakerydemo/search/views.py:35 | RecipePage.objects.live().search(search_query) |
| 7 | Search results | Elasticsearch | the search over all pages, when the backend is Elasticsearch | chiama | bakerydemo/search/views.py:21 | Page.objects.live().search(search_query) |
| 8 | Elasticsearch | Search results | the matching live pages, when the backend is Elasticsearch | legge | bakerydemo/search/views.py:21 | Page.objects.live().search(search_query) |
| 9 | Search results | Search query | one more use of the text searched for | scrive | bakerydemo/search/views.py:46 | query.add_hit() |
| 10 | Search query | Search results | promoted pages or links when no search results are found | legge | bakerydemo/templates/search/search_results.html:48 | get_search_promotions search_query |

### Contact form submission

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Visitor, Contact form, Form, Form submission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Contact form | the submit button of the form |

**Effects**

| node | what |
| --- | --- |
| Form submission | the answer saved |
| Contact form | the thank-you page; the e-mail goes to the console |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Contact form | the filled fields | attiva | bakerydemo/templates/base/form_page.html:29 | <form action="{% pageurl page %}" method="POST"> |
| 2 | Form | Contact form | the fields the editor defined | legge | bakerydemo/base/models.py:529 | related_name="form_fields" |
| 3 | Contact form | Form submission | the answer sent | scrive | bakerydemo/base/models.py:532 | class FormPage(AbstractEmailForm) |

### Admin sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Editor, Wagtail admin, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wagtail admin | the sign-in form under admin/ |

**Effects**

| node | what |
| --- | --- |
| Wagtail admin | the user's session opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Wagtail admin | user name and password | attiva | bakerydemo/urls.py:18 | path("admin/", include(wagtailadmin_urls)) |
| 2 | User | Wagtail admin | the user of the session | legge | bakerydemo/settings/base.py:95 | django.contrib.auth.middleware.AuthenticationMiddleware |

### Editing of bread ingredients, types and countries

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Editor, Breads (admin menu), Bread, Bread ingredient, Bread type, Country of origin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Breads (admin menu) | the item «Breads» of the admin menu |

**Effects**

| node | what |
| --- | --- |
| Bread ingredient | ingredients updated |
| Bread type | bread types updated |
| Country of origin | countries updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Breads (admin menu) | the menu item and the chosen list | attiva | bakerydemo/breads/wagtail_hooks.py:112 | register_snippet(BreadMenuGroup) |
| 2 | Bread | Breads (admin menu) | the bread pages filtered by origin, type and ingredients | legge | bakerydemo/breads/wagtail_hooks.py:79 | model = BreadPage |
| 3 | Breads (admin menu) | Bread ingredient | the ingredient created or changed | scrive | bakerydemo/breads/wagtail_hooks.py:26 | model = BreadIngredient |
| 4 | Breads (admin menu) | Bread type | the bread type created or changed | scrive | bakerydemo/breads/wagtail_hooks.py:41 | model = BreadType |
| 5 | Breads (admin menu) | Country of origin | the country created, changed or reordered | scrive | bakerydemo/breads/wagtail_hooks.py:48 | model = Country |

### Editing of people and footer text

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Editor, Bakery Misc (admin menu), Person, Footer text |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bakery Misc (admin menu) | the item «Bakery Misc» of the admin menu |

**Effects**

| node | what |
| --- | --- |
| Person | people updated |
| Footer text | footer text updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Bakery Misc (admin menu) | the menu item and the chosen list | attiva | bakerydemo/base/wagtail_hooks.py:94 | register_snippet(BakerySnippetViewSetGroup) |
| 2 | Bakery Misc (admin menu) | Person | the person created or changed | scrive | bakerydemo/base/wagtail_hooks.py:63 | model = Person |
| 3 | Bakery Misc (admin menu) | Footer text | the text created or changed | scrive | bakerydemo/base/wagtail_hooks.py:80 | model = FooterText |

### Editing of the site settings

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Editor, Settings (admin), Site setting, Site frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings (admin) | the settings forms of the admin |

**Effects**

| node | what |
| --- | --- |
| Site frame | title and social links updated on every page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Settings (admin) | the social links and the title suffix | attiva | bakerydemo/base/models.py:580 | @register_setting(icon="cog") |
| 2 | Settings (admin) | Site setting | the saved values | scrive | bakerydemo/base/models.py:602 | class SiteSettings(BaseSiteSetting) |
| 3 | Site setting | Site frame | the title suffix of every page | legge | bakerydemo/templates/base.html:16 | settings.base.SiteSettings.title_suffix |
| 4 | Site setting | Site frame | the social links of the footer | legge | bakerydemo/templates/includes/footer.html:6 | settings.base.GenericSettings.github_url |

### Content approval by the assigned user

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Editor, User approval task, Approval task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User approval task | the actions of the approval workflow in the admin |

**Effects**

| node | what |
| --- | --- |
| Approval task | the task approved or rejected, or the workflow cancelled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | User approval task | the chosen action: approve, reject or cancel | attiva | bakerydemo/base/models.py:647 | ("approve", "Approve", False) |
| 2 | Approval task | User approval task | the task states in progress the user may moderate | legge | bakerydemo/base/models.py:663 | TaskState.objects.filter( |
| 3 | User approval task | Approval task | the approval, rejection or cancellation of the task state | scrive | bakerydemo/base/models.py:656 | task_state.workflow_state.cancel(user=user) |

### Content reading from API v2

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Content API v2, Page, Image, Document, Person |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Content API v2 | GET /api/v2/ and its five groups |

**Effects**

| node | what |
| --- | --- |
| Content API v2 | the contents as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page | Content API v2 | the published pages and their fields | legge | bakerydemo/api.py:16 | register_endpoint("pages", PagesAPIViewSet) |
| 2 | Image | Content API v2 | the images, filterable by collection | legge | bakerydemo/api.py:17 | register_endpoint("images", ImagesAPIViewSet) |
| 3 | Document | Content API v2 | the documents | legge | bakerydemo/api.py:18 | register_endpoint("documents", DocumentsAPIViewSet) |
| 4 | Person | Content API v2 | the persons | legge | bakerydemo/base/api.py:7 | model = Person |

### Site protection with basic auth

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Visitor, Site basic auth |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Site basic auth | every request, when BASIC_AUTH_ENABLED is true |

**Effects**

| node | what |
| --- | --- |
| Site basic auth | the page «Authentication Required», or the site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Site basic auth | the basic auth credentials | attiva | bakerydemo/settings/production.py:232 | MIDDLEWARE.insert(0, "baipw.middleware.BasicAuthIPWhitelistMiddleware") |

### Loading of the demo data

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Developer, Packaging and release, Demo data load, Demo data fixture, Uploaded files, AWS S3, Cloud Storage, Page, User, Elasticsearch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Demo data load | ./manage.py load_initial_data |
| avvio di un processo | Packaging and release | docker-entrypoint.sh with DJANGO_LOAD_INITIAL_DATA set to on |

**Effects**

| node | what |
| --- | --- |
| Page | demo pages loaded |
| User | demo users loaded |
| Uploaded files | fixture media copied to disk |
| AWS S3 | fixture media copied to S3 when configured |
| Cloud Storage | fixture media copied to Cloud Storage when configured |
| Elasticsearch | search index rebuilt when Elasticsearch is configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Demo data load | the command load_initial_data | attiva | readme.md:169 | ./manage.py load_initial_data |
| 2 | Packaging and release | Demo data load | the container start with DJANGO_LOAD_INITIAL_DATA set to on | attiva | docker-entrypoint.sh:16 | manage.py load_initial_data |
| 3 | Demo data fixture | Demo data load | images and documents of the fixture | legge | bakerydemo/base/management/commands/load_initial_data.py:30 | FileSystemStorage(os.path.join(fixtures_dir, "media")) |
| 4 | Demo data load | Uploaded files | the files copied to the default storage | scrive | bakerydemo/base/management/commands/load_initial_data.py:23 | default_storage.save(path + file_name, file_) |
| 5 | Demo data load | AWS S3 | the same files, when the storage is S3 | trasferisce | bakerydemo/base/management/commands/load_initial_data.py:23 | default_storage.save |
| 6 | Demo data load | Cloud Storage | the same files, when the storage is Cloud Storage | trasferisce | bakerydemo/base/management/commands/load_initial_data.py:23 | default_storage.save |
| 7 | Demo data load | Page | the welcome page removed and the contents of the fixture | scrive | bakerydemo/base/management/commands/load_initial_data.py:40 | call_command("loaddata", fixture_file |
| 8 | Demo data load | User | the users of the demo | scrive | bakerydemo/base/management/commands/load_initial_data.py:40 | loaddata |
| 9 | Demo data load | Elasticsearch | the search index rebuilt, when the backend is Elasticsearch | scrive | bakerydemo/base/management/commands/load_initial_data.py:41 | call_command("update_index" |

### Reset of the demo

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Demo reset, AWS S3, Image, Document, Postgres, Redis, Demo data load, Admin password reset |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Demo reset | manage.py reset_demo |

**Effects**

| node | what |
| --- | --- |
| Postgres | schema reset and migrated |
| AWS S3 | bucket emptied when storage is S3 |
| Image | images deleted when storage is not S3 |
| Document | documents deleted when storage is not S3 |
| Redis | caches cleared |
| Demo data load | initial demo data reloaded |
| Admin password reset | admin password reset |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Demo reset | AWS S3 | the deletion of every file of the bucket, when the storage is S3 | scrive | bakerydemo/base/management/commands/reset_demo.py:22 | default_storage.bucket.objects.all().delete() |
| 2 | Demo reset | Image | the deletion of every image | scrive | bakerydemo/base/management/commands/reset_demo.py:25 | get_image_model().objects.all().delete() |
| 3 | Demo reset | Document | the deletion of every document | scrive | bakerydemo/base/management/commands/reset_demo.py:28 | get_document_model().objects.all().delete() |
| 4 | Demo reset | Postgres | the schema reset and the migrations run again | scrive | bakerydemo/base/management/commands/reset_demo.py:32 | call_command("reset_schema", interactive=False) |
| 5 | Demo reset | Redis | the clearing of every cache, on Redis when the production settings have its address | scrive | bakerydemo/base/management/commands/reset_demo.py:39 | cache.clear() |
| 6 | Demo reset | Demo data load | the request to load the data again | chiama | bakerydemo/base/management/commands/reset_demo.py:42 | call_command("load_initial_data") |
| 7 | Demo reset | Admin password reset | the request to reset the password | chiama | bakerydemo/base/management/commands/reset_demo.py:45 | call_command("reset_admin_password") |

### Reset of the admin password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | Admin password reset, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Admin password reset | manage.py reset_admin_password |

**Effects**

| node | what |
| --- | --- |
| User | the password of admin changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Admin password reset | the user admin | legge | bakerydemo/base/management/commands/reset_admin_password.py:9 | User.objects.get(username="admin") |
| 2 | Admin password reset | User | the new password, taken from ADMIN_PASSWORD | scrive | bakerydemo/base/management/commands/reset_admin_password.py:14 | admin_user.save(update_fields=["password"]) |

### Generation of random data

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Random data generation, Demo data fixture, Image, Uploaded files, Country of origin, Bread ingredient, Bread type, Person, Footer text, Bread, Location, Blog post, Page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Random data generation | manage.py create_random_data <pages> <snippets> <images> |

**Effects**

| node | what |
| --- | --- |
| Image | random images created |
| Uploaded files | random image files saved |
| Country of origin | random countries created |
| Bread ingredient | random bread ingredients created |
| Bread type | random bread types created |
| Person | random people created |
| Footer text | random footer texts created |
| Bread | random bread pages created |
| Location | random location pages created |
| Blog post | random blog posts created |
| Page | random standard pages created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Demo data fixture | Random data generation | the original images to pick from | legge | bakerydemo/base/management/commands/create_random_data.py:23 | base/fixtures/media/original_images |
| 2 | Random data generation | Image | the images created | scrive | bakerydemo/base/management/commands/create_random_data.py:163 | Image.objects.create( |
| 3 | Random data generation | Uploaded files | the saved image files | scrive | bakerydemo/base/management/commands/create_random_data.py:170 | image.file.save( |
| 4 | Random data generation | Country of origin | the countries created | scrive | bakerydemo/base/management/commands/create_random_data.py:131 | Country.objects.create( |
| 5 | Random data generation | Bread ingredient | the ingredients created | scrive | bakerydemo/base/management/commands/create_random_data.py:135 | BreadIngredient.objects.create( |
| 6 | Random data generation | Bread type | the bread types created | scrive | bakerydemo/base/management/commands/create_random_data.py:139 | BreadType.objects.create( |
| 7 | Random data generation | Person | the people created | scrive | bakerydemo/base/management/commands/create_random_data.py:143 | Person.objects.create( |
| 8 | Random data generation | Footer text | the footer texts created | scrive | bakerydemo/base/management/commands/create_random_data.py:152 | FooterText.objects.create( |
| 9 | Random data generation | Bread | the bread pages created | scrive | bakerydemo/base/management/commands/create_random_data.py:60 | breads_index.add_child( |
| 10 | Random data generation | Location | the location pages created | scrive | bakerydemo/base/management/commands/create_random_data.py:76 | locations_index.add_child( |
| 11 | Random data generation | Blog post | the blog posts created | scrive | bakerydemo/base/management/commands/create_random_data.py:92 | blog_index.add_child( |
| 12 | Random data generation | Page | the standard pages created under the home page | scrive | bakerydemo/base/management/commands/create_random_data.py:107 | homepage.add_child( |

### Server cache on Redis

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Site, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Site | the production settings with REDIS_TLS_URL or REDIS_URL |

**Effects**

| node | what |
| --- | --- |
| Redis | the cache kept outside the process; without Redis it stays in memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site | Redis | the entries of the default cache | usa | bakerydemo/settings/production.py:73 | REDIS_URL + "/0" |
| 2 | Site | Redis | the image renditions | usa | bakerydemo/settings/production.py:78 | REDIS_URL + "/1" |

### Storage of uploaded files

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Wagtail admin, Uploaded files, AWS S3, Cloud Storage, Packaging and release |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wagtail admin | the upload of an image or a document |

**Effects**

| node | what |
| --- | --- |
| Packaging and release | disk files served under /media/ by uWSGI |
| AWS S3 | the file saved in S3 when configured |
| Cloud Storage | the file saved in Cloud Storage when configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wagtail admin | Uploaded files | uploaded images and documents, with the storage on disk | scrive | bakerydemo/settings/base.py:201 | django.core.files.storage.FileSystemStorage |
| 2 | Wagtail admin | AWS S3 | the same files, when AWS_STORAGE_BUCKET_NAME is set | trasferisce | bakerydemo/settings/production.py:151 | storages.backends.s3boto3.S3Boto3Storage |
| 3 | Wagtail admin | Cloud Storage | the same files, when GS_BUCKET_NAME is set | trasferisce | bakerydemo/settings/production.py:166 | storages.backends.gcloud.GoogleCloudStorage |
| 4 | Uploaded files | Packaging and release | the files under /media/ served by uWSGI | legge | etc/uwsgi.ini:11 | static-map=/media/=/code/bakerydemo/media/ |

### Cloudflare cache purge on publish

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Wagtail admin, Cloudflare |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Wagtail admin | the publication of a page, when a Cloudflare token is set |

**Effects**

| node | what |
| --- | --- |
| Cloudflare | the cached copy of the page removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wagtail admin | Cloudflare | the addresses of the published pages to purge | chiama | bakerydemo/settings/production.py:200 | wagtail.contrib.frontend_cache.backends.CloudflareBackend |

### Site name kept in several places

| field | value |
| --- | --- |
| area | amministrazione |
| types | dati |
| nodes | Site, Site setting, Site frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Site setting | the title suffix changed in the admin: the logo and WAGTAIL_SITE_NAME stay written in the code |

**Effects**

| node | what |
| --- | --- |
| Site frame | the name in the logo and in the title of the pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site | Site setting | the name «The Wagtail Bakery» | stessa informazione | bakerydemo/base/models.py:607 | default="The Wagtail Bakery" |
| 2 | Site | Site frame | the name «The Wagtail Bakery» | stessa informazione | bakerydemo/templates/includes/header.html:9 | class="navigation__logo">The Wagtail Bakery</a> |
| 3 | Site setting | Site frame | the title suffix of every page | legge | bakerydemo/templates/base.html:16 | settings.base.SiteSettings.title_suffix |

### Checks and tests on every push

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Continuous integration, Github Actions, Site, Packaging and release, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | a push or a pull request |

**Effects**

| node | what |
| --- | --- |
| Github Actions | the lint and test jobs executed |
| Site | Django checks, migration check and tests completed |
| Postgres | compose database migrations, data load and tests completed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Continuous integration | the push or the pull request | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Continuous integration | Github Actions | the lint and test jobs | usa | .github/workflows/ci.yml:31 | runs-on: ubuntu-latest |
| 3 | Continuous integration | Site | Django's checks, the migration check and the tests | chiama | .github/workflows/ci.yml:41 | uv run ./manage.py test |
| 4 | Continuous integration | Packaging and release | the image build and the tests inside the compose | chiama | .github/workflows/docker.yml:17 | docker compose build && docker compose pull |
| 5 | Packaging and release | Postgres | the database of the compose, waited for before every command | usa | docker-entrypoint.sh:4 | until psql $DATABASE_URL |

### Nightly release with the latest Wagtail build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Continuous integration, Packaging and release, Heroku, releases.wagtail.org |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Continuous integration | every day at 2 UTC |
| evento del repository | Continuous integration | a push to main, or a start by hand |

**Effects**

| node | what |
| --- | --- |
| Heroku | the branch nightly updated, from which the platform builds the image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Continuous integration | Packaging and release | NIGHTLY set to 1 in heroku.yml, on the branch nightly | scrive | .github/workflows/nightly.yml:27 | s/NIGHTLY: 0/NIGHTLY: 1/ |
| 2 | Packaging and release | Heroku | the Dockerfile to build and the argument NIGHTLY | trasferisce | heroku.yml:4 | dockerfile: Dockerfile |
| 3 | Packaging and release | releases.wagtail.org | the request for the address of the latest nightly build | chiama | Dockerfile:43 | curl -s https://releases.wagtail.org/nightly/latest.json |
| 4 | releases.wagtail.org | Packaging and release | the address of the latest Wagtail nightly build | trasferisce | Dockerfile:43 | curl -s https://releases.wagtail.org/nightly/latest.json |

### Schema migration at release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Heroku, Packaging and release, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Packaging and release | the release phase of heroku.yml or of the Procfile, or the container start |

**Effects**

| node | what |
| --- | --- |
| Database | the schema brought to the last migration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Heroku | Packaging and release | the release phase | attiva | heroku.yml:8 | release: |
| 2 | Packaging and release | Database | the schema migrations | scrive | heroku.yml:11 | /venv/bin/python manage.py migrate --noinput |
| 3 | Packaging and release | Database | the migrations at container start, only when the first argument is /venv/bin/uwsgi | scrive | docker-entrypoint.sh:12 | manage.py migrate --noinput |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | requirements.txt |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | requirement_files | languages | toolchains | technologies | start | test | lint | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | pip | requirements.txt |  | requirements/production.txt, requirements/base.txt, requirements/development.txt | python, markup, css, javascript, shell | `[{"tool": "python", "version": "3.12", "declared_in": ".python-version"}, {"tool": "python", "version": "3.12.1", "declared_in": "runtime.txt"}, {"tool": "python", "version": "3.12-slim", "declared_in": "Dockerfile"}, {"tool": "python", "version": "py312", "declared_in": "ruff.toml"}, {"tool": "uv", "version": "0.11.16", "declared_in": "Dockerfile"}]` | django, wagtail, bootstrap, whitenoise, uwsgi, python-dotenv, dj-database-url, django-debug-toolbar, django-extensions, django-csp, wagtail-font-awesome-svg, django-storages, django-redis, psycopg, boto3, google-cloud-storage, elasticsearch, aws-requests-auth, django-basic-auth-ip-whitelist, djangorestframework, django-modelcluster, django-taggit, django-filter, willow, pillow, django-tasks, ruff, curlylint, djhtml, pre-commit, prek, uv, docker, docker-compose, vagrant | `{"command": "uwsgi /code/etc/uwsgi.ini", "declared_in": "Dockerfile", "port": 8000}` | `{"command": "uv run ./manage.py test", "declared_in": ".github/workflows/ci.yml"}` | `{"command": "make lint-server", "declared_in": "Makefile"}` | Wagtail demo site of a fictional bakery on Django, with its page models, content fixture, search and admin. |
| bakerydemo | support | tooling |  | no | . | npm | package.json | package-lock.json |  | javascript, css | `[{"tool": "node", "version": "24", "declared_in": ".nvmrc"}, {"tool": "npm", "version": null, "declared_in": "package.json"}]` | eslint, stylelint, prettier |  |  | `{"command": "npm run lint", "declared_in": "package.json"}` | npm manifest that carries the ESLint, Stylelint and Prettier scripts that lint and format the site's JavaScript and CSS. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| build-dependency | .@pip | bakerydemo | Makefile:26, .github/workflows/ci.yml:29 | Makefile:14 | make lint-client and format-client call the npm scripts that lint and format the CSS and JavaScript of the site |

## 8. External services and projects

| name | type | declared_in | registry | role | used_by | url |
| --- | --- | --- | --- | --- | --- | --- |
|  | database | docker-compose.yml:8, requirements/production.txt:5, bakerydemo/settings/base.py:129 | postgresql | database of the compose file and of production, when DATABASE_URL is set | bakerydemo/settings/base.py:130, docker-entrypoint.sh:4, bakerydemo/base/management/commands/reset_demo.py:14, vagrant/provision.sh:59 |  |
|  | database | bakerydemo/settings/base.py:136 | sqlite | default database, a file in the project root, when DATABASE_URL is absent | bakerydemo/settings/base.py:134 |  |
|  | database | docker-compose.yml:14, requirements/production.txt:11, bakerydemo/settings/production.py:53 | redis | server cache and image renditions cache, production settings only | bakerydemo/settings/production.py:72, bakerydemo/settings/production.py:77, bakerydemo/base/management/commands/reset_demo.py:38 |  |
|  | database | requirements/production.txt:2, requirements/production.txt:10, bakerydemo/settings/production.py:92 | elasticsearch | search backend, production settings only, when ELASTICSEARCH_ENDPOINT is set | bakerydemo/settings/production.py:99, bakerydemo/search/views.py:17, bakerydemo/base/management/commands/load_initial_data.py:41 |  |
|  | database | requirements/production.txt:6, requirements/production.txt:8, bakerydemo/settings/production.py:147 | aws.s3 | storage of uploaded files, production settings only, when AWS_STORAGE_BUCKET_NAME is set | bakerydemo/settings/production.py:151, bakerydemo/base/management/commands/reset_demo.py:22, bakerydemo/base/management/commands/load_initial_data.py:23 |  |
|  | database | requirements/production.txt:7, requirements/production.txt:8, bakerydemo/settings/production.py:159 | gcp.gcs | storage of uploaded files, production settings only, when GS_BUCKET_NAME is set | bakerydemo/settings/production.py:166, bakerydemo/base/management/commands/load_initial_data.py:23 |  |
|  | servizio o API | bakerydemo/settings/base.py:262 | gcp.maps | map of a location: a key in the settings, passed to the page context and used by no template | bakerydemo/locations/models.py:251 |  |
|  | servizio o API | bakerydemo/settings/production.py:193 | cloudflare | front-end cache purged when a page is published, production settings only, when a token is set | bakerydemo/settings/production.py:200 |  |
|  | servizio o API | Procfile, heroku.yml, runtime.txt, bakerydemo/settings/production.py:22 | heroku | release platform |  |  |
|  | servizio o API | .github/workflows/ci.yml, .github/workflows/docker.yml, .github/workflows/nightly.yml | github.actions | continuous integration and the nightly release |  |  |
|  | servizio o API | package.json:4, .github/workflows/nightly.yml:35 | github | Git repository remote that the nightly workflow force-pushes the nightly branch to | .github/workflows/nightly.yml:35 |  |
| releases.wagtail.org | servizio o API | Dockerfile:43 |  | source of the nightly build of Wagtail, at image build time when NIGHTLY is 1 | Dockerfile:43 | https://releases.wagtail.org/nightly/latest.json |

## 9. Entry points

### route

| name | kind | module | method | path | literal | includes | at | handler | when | template | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | framework include | .@pip | ANY | /django-admin/ | django-admin/ | django.contrib.admin.site.urls | bakerydemo/urls.py:17 |  |  |  |  |
|  | framework include | .@pip | ANY | /admin/ | admin/ | wagtail.admin.urls | bakerydemo/urls.py:18 |  |  |  |  |
|  | framework include | .@pip | GET | /documents/ | documents/ | wagtail.documents.urls | bakerydemo/urls.py:19 |  |  |  |  |
| wagtailimages_serve | framework view | .@pip | GET | /images/{signature}/{id}/{filter}/{filename} | ^images/ | wagtail.images.views.serve.ServeView | bakerydemo/urls.py:21 |  |  |  |  |
| search |  | .@pip | GET | /search/ | search/ |  | bakerydemo/urls.py:25 | bakerydemo/search/views.py::search |  |  |  |
|  | framework view | .@pip | GET | /sitemap.xml | sitemap.xml | wagtail.contrib.sitemaps.views.sitemap | bakerydemo/urls.py:26 |  |  |  |  |
|  | framework router | .@pip | GET | /api/v2/ | api/v2/ | bakerydemo.api.api_router | bakerydemo/urls.py:27 |  |  |  |  |
|  | framework viewset | .@pip | GET | /api/v2/pages/ | "pages" | wagtail.api.v2.views.PagesAPIViewSet | bakerydemo/api.py:16 |  |  |  |  |
|  | framework viewset | .@pip | GET | /api/v2/images/ | "images" | wagtail.images.api.v2.views.ImagesAPIViewSet | bakerydemo/api.py:17 |  |  |  |  |
|  | framework viewset | .@pip | GET | /api/v2/documents/ | "documents" | wagtail.documents.api.v2.views.DocumentsAPIViewSet | bakerydemo/api.py:18 |  |  |  |  |
|  | framework viewset | .@pip | GET | /api/v2/redirects/ | "redirects" | wagtail.contrib.redirects.api.RedirectsAPIViewSet | bakerydemo/api.py:19 |  |  |  |  |
|  |  | .@pip | GET | /api/v2/persons/ | "persons" |  | bakerydemo/api.py:20 | bakerydemo/base/api.py::PersonApiViewSet |  |  |  |
|  | framework include | .@pip | ANY | /api/v3-preview/ | api/v3-preview/ | wagtail.api.v3.urls.api | bakerydemo/urls.py:28 |  |  |  |  |
|  | framework include | .@pip | ANY | /__debug__/ | __debug__/ | debug_toolbar.urls | bakerydemo/urls.py:29 |  |  |  |  |
|  | framework include | .@pip | GET | /static/* | staticfiles_urlpatterns() |  | bakerydemo/urls.py:40 |  | settings.DEBUG |  |  |
|  | framework include | .@pip | GET | /media/* | settings.MEDIA_URL |  | bakerydemo/urls.py:41 |  | settings.DEBUG |  |  |
|  | redirect to the static favicon | .@pip | GET | /favicon.ico | favicon.ico |  | bakerydemo/urls.py:44 |  | settings.DEBUG |  |  |
|  | template view | .@pip | GET | /test404/ | test404/ |  | bakerydemo/urls.py:51 |  | settings.DEBUG | bakerydemo/templates/404.html |  |
|  | template view | .@pip | GET | /test500/ | test500/ |  | bakerydemo/urls.py:52 |  | settings.DEBUG | bakerydemo/templates/500.html |  |
|  | framework include: Wagtail resolves the page from the tree in the database and calls its serve | .@pip | ANY | /* | wagtail_urls | wagtail.urls | bakerydemo/urls.py:56 |  |  |  |  |
| tag_archive | routable page sub-route | .@pip | GET | {blog index page}/tags/ | ^tags/$ |  | bakerydemo/blog/models.py:212 | bakerydemo/blog/models.py::BlogIndexPage.tag_archive |  |  |  |
| tag_archive | routable page sub-route | .@pip | GET | {blog index page}/tags/{tag}/ | ^tags/([\w-]+)/$ |  | bakerydemo/blog/models.py:213 | bakerydemo/blog/models.py::BlogIndexPage.tag_archive |  |  |  |
|  | static file served by WhiteNoise from WHITENOISE_ROOT, not a Django route | .@pip | GET | /robots.txt | "public" |  | bakerydemo/settings/base.py:195 |  |  |  | public/robots.txt |
|  | uWSGI static-map, in the container | .@pip | GET | /media/* | static-map=/media/ |  | etc/uwsgi.ini:11 |  |  |  |  |

### page

| module | template | rendered_by | at | route | template_from | extends | includes | landing_template | title | also | scripts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| .@pip | bakerydemo/templates/base/home_page.html | bakerydemo/base/models.py::HomePage | bakerydemo/base/models.py:270 | /* (page tree) | Wagtail convention app/model_name.html | bakerydemo/templates/base.html |  |  |  |  |  |
| .@pip | bakerydemo/templates/base/standard_page.html | bakerydemo/base/models.py::StandardPage | bakerydemo/base/models.py:234 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  |  |  |  |  |
| .@pip | bakerydemo/templates/base/gallery_page.html | bakerydemo/base/models.py::GalleryPage | bakerydemo/base/models.py:467 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html | bakerydemo/templates/tags/gallery.html |  |  |  |  |
| .@pip | bakerydemo/templates/base/form_page.html | bakerydemo/base/models.py::FormPage | bakerydemo/base/models.py:532 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  | bakerydemo/templates/base/form_page_landing.html |  |  |  |
| .@pip | bakerydemo/templates/blog/blog_index_page.html | bakerydemo/blog/models.py::BlogIndexPage | bakerydemo/blog/models.py:160 | /* (page tree) | Wagtail convention, and written at bakerydemo/blog/models.py:225 | bakerydemo/templates/base.html |  |  | Blog | {blog index page}/tags/{tag}/, rendered at bakerydemo/blog/models.py:225 |  |
| .@pip | bakerydemo/templates/blog/blog_page.html | bakerydemo/blog/models.py::BlogPage | bakerydemo/blog/models.py:53 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  |  |  |  |  |
| .@pip | bakerydemo/templates/breads/breads_index_page.html | bakerydemo/breads/models.py::BreadsIndexPage | bakerydemo/breads/models.py:202 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html | bakerydemo/templates/includes/pagination.html |  |  |  |  |
| .@pip | bakerydemo/templates/breads/bread_page.html | bakerydemo/breads/models.py::BreadPage | bakerydemo/breads/models.py:116 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  |  |  |  |  |
| .@pip | bakerydemo/templates/locations/locations_index_page.html | bakerydemo/locations/models.py::LocationsIndexPage | bakerydemo/locations/models.py:112 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  |  |  |  |  |
| .@pip | bakerydemo/templates/locations/location_page.html | bakerydemo/locations/models.py::LocationPage | bakerydemo/locations/models.py:157 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  |  |  |  | bakerydemo/static/js/location-status.js |
| .@pip | bakerydemo/templates/people/people_index_page.html | bakerydemo/people/models.py::PeopleIndexPage | bakerydemo/people/models.py:132 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html | bakerydemo/templates/includes/pagination.html |  |  |  |  |
| .@pip | bakerydemo/templates/people/person_page.html | bakerydemo/people/models.py::PersonPage | bakerydemo/people/models.py:51 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  |  |  |  |  |
| .@pip | bakerydemo/templates/recipes/recipe_index_page.html | bakerydemo/recipes/models.py::RecipeIndexPage | bakerydemo/recipes/models.py:150 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  |  |  |  |  |
| .@pip | bakerydemo/templates/recipes/recipe_page.html | bakerydemo/recipes/models.py::RecipePage | bakerydemo/recipes/models.py:46 | /* (page tree) | Wagtail convention | bakerydemo/templates/base.html |  |  |  |  |  |
| .@pip | bakerydemo/templates/search/search_results.html | bakerydemo/search/views.py::search | bakerydemo/search/views.py:63 | /search/ |  | bakerydemo/templates/base.html |  |  | Search results |  |  |
| .@pip | bakerydemo/templates/404.html |  | bakerydemo/urls.py:51 | /test404/ with DEBUG, and Django's handler of a missing page |  |  |  |  | Page not found |  |  |
| .@pip | bakerydemo/templates/500.html |  | bakerydemo/urls.py:52 | /test500/ with DEBUG, and Django's handler of a server error |  |  |  |  | Internal server error |  |  |
| .@pip | bakerydemo/templates/base/basic_auth.html |  | bakerydemo/settings/production.py:248 | every path, as the answer of the basic auth middleware when BASIC_AUTH_ENABLED is true |  |  |  |  | Authentication Required |  |  |
| .@pip | bakerydemo/templates/base/preview/person.html | bakerydemo/base/models.py::Person.get_preview_template | bakerydemo/base/models.py:153 | admin preview of a Person snippet |  |  |  |  |  |  |  |
| .@pip | bakerydemo/templates/base/preview/static_embed_block.html |  | bakerydemo/base/blocks.py:174 | admin preview of the embed block |  |  |  |  |  |  |  |
| .@pip | bakerydemo/templates/wagtailcore/shared/block_preview.html |  | bakerydemo/templates/wagtailcore/shared/block_preview.html:1 | admin preview of a block: the file overrides Wagtail's template of the same path |  |  |  |  |  |  |  |

### action

| label | in | at | does | handler | form |
| --- | --- | --- | --- | --- | --- |
| Skip to main content | bakerydemo/templates/includes/header.html | bakerydemo/templates/includes/header.html:6 | jump to #main-content |  |  |
| The Wagtail Bakery (logo) | bakerydemo/templates/includes/header.html | bakerydemo/templates/includes/header.html:9 | GET the site root page |  |  |
| mobile navigation toggle | bakerydemo/templates/includes/header.html | bakerydemo/templates/includes/header.html:16 | open or close the mobile menu | bakerydemo/static/js/main.js:56 |  |
| Search (mobile) | bakerydemo/templates/includes/header.html | bakerydemo/templates/includes/header.html:31 | GET /search?q= |  | bakerydemo/templates/includes/header.html:29 |
| main menu item | bakerydemo/templates/tags/top_menu.html | bakerydemo/templates/tags/top_menu.html:6 | GET a live page under the site root that is shown in menus |  |  |
| Theme | bakerydemo/templates/includes/header.html | bakerydemo/templates/includes/header.html:50 | switch between light and dark and keep the choice in localStorage | bakerydemo/static/js/main.js:64 |  |
| Search | bakerydemo/templates/includes/header.html | bakerydemo/templates/includes/header.html:59 | GET /search?q= |  | bakerydemo/templates/includes/header.html:57 |
| breadcrumb | bakerydemo/templates/tags/breadcrumbs.html | bakerydemo/templates/tags/breadcrumbs.html:13 | GET an ancestor page |  |  |
| GitHub link | bakerydemo/templates/includes/footer.html | bakerydemo/templates/includes/footer.html:11 | open github_url of the generic settings in a new tab |  |  |
| Mastodon link | bakerydemo/templates/includes/footer.html | bakerydemo/templates/includes/footer.html:18 | open mastodon_url of the generic settings in a new tab |  |  |
| organisation link | bakerydemo/templates/includes/footer.html | bakerydemo/templates/includes/footer.html:25 | open organisation_url of the generic settings in a new tab |  |  |
| hero call to action | bakerydemo/templates/base/home_page.html | bakerydemo/templates/base/home_page.html:16 | GET the page chosen as hero_cta_link |  |  |
| featured section link | bakerydemo/templates/base/home_page.html | bakerydemo/templates/base/home_page.html:39 | GET the page of the first featured section |  |  |
| listing card | bakerydemo/templates/includes/card/listing-card.html | bakerydemo/templates/includes/card/listing-card.html:4 | GET the page of the card (a bread, a person, a child of a featured section) |  |  |
| blog listing card | bakerydemo/templates/includes/card/blog-listing-card.html | bakerydemo/templates/includes/card/blog-listing-card.html:4 | GET the blog post or the recipe of the card |  |  |
| picture card | bakerydemo/templates/includes/card/picture-card.html | bakerydemo/templates/includes/card/picture-card.html:4 | GET the page of the card (a location or a child of the third featured section) |  |  |
| location card | bakerydemo/templates/includes/card/location-card.html | bakerydemo/templates/includes/card/location-card.html:4 | GET the location of the card |  |  |
| tag pill (blog index) | bakerydemo/templates/blog/blog_index_page.html | bakerydemo/templates/blog/blog_index_page.html:32 | GET {blog index page}/tags/{tag}/ |  |  |
| tag pill (blog post) | bakerydemo/templates/blog/blog_page.html | bakerydemo/templates/blog/blog_page.html:29 | GET {blog index page}/tags/{tag}/ |  |  |
| previous | bakerydemo/templates/includes/pagination.html | bakerydemo/templates/includes/pagination.html:7 | GET the same page with ?page= |  |  |
| page number | bakerydemo/templates/includes/pagination.html | bakerydemo/templates/includes/pagination.html:19 | GET the same page with ?page= |  |  |
| next | bakerydemo/templates/includes/pagination.html | bakerydemo/templates/includes/pagination.html:25 | GET the same page with ?page= |  |  |
| submit | bakerydemo/templates/base/form_page.html | bakerydemo/templates/base/form_page.html:52 | POST the form to the page's own URL |  | bakerydemo/templates/base/form_page.html:29 |
| location-status element | bakerydemo/templates/locations/location_page.html | bakerydemo/templates/locations/location_page.html:40 | GET the page detail of the v3 API when the element is connected, no click | bakerydemo/static/js/location-status.js:20 |  |
| social link | bakerydemo/templates/people/person_page.html | bakerydemo/templates/people/person_page.html:35 | open the person's social profile in a new tab |  |  |
| search result | bakerydemo/templates/search/search_results.html | bakerydemo/templates/search/search_results.html:20 | GET the page found |  |  |
| search promotion | bakerydemo/templates/search/search_results.html | bakerydemo/templates/search/search_results.html:55 | GET the promoted page |  |  |
| search promotion, external link | bakerydemo/templates/search/search_results.html | bakerydemo/templates/search/search_results.html:78 | open the external link of the promotion |  |  |

### main

| module | symbol | how |
| --- | --- | --- |
| .@pip | manage.py | Django's command line: loads .env with python-dotenv, defaults DJANGO_SETTINGS_MODULE to bakerydemo.settings.dev, then runs the command given |
| .@pip | bakerydemo/wsgi.py::application | WSGI callable: uWSGI loads it (wsgi-file in etc/uwsgi.ini) and WSGI_APPLICATION names it for runserver |
| .@pip | docker-entrypoint.sh | ENTRYPOINT of the image: waits for Postgres, migrates only when the first argument is /venv/bin/uwsgi, loads the demo data when DJANGO_LOAD_INITIAL_DATA is on, then runs the command |

### command

| name | module | symbol | at | used_by | arguments |
| --- | --- | --- | --- | --- | --- |
| load_initial_data | .@pip | bakerydemo/base/management/commands/load_initial_data.py::Command.handle | bakerydemo/base/management/commands/load_initial_data.py:25 | docker-entrypoint.sh:16, .github/workflows/docker.yml:21, vagrant/provision.sh:68, bakerydemo/base/management/commands/reset_demo.py:42 |  |
| reset_demo | .@pip | bakerydemo/base/management/commands/reset_demo.py::Command.handle | bakerydemo/base/management/commands/reset_demo.py:13 |  |  |
| reset_admin_password | .@pip | bakerydemo/base/management/commands/reset_admin_password.py::Command.handle | bakerydemo/base/management/commands/reset_admin_password.py:7 | bakerydemo/base/management/commands/reset_demo.py:45 |  |
| create_random_data | .@pip | bakerydemo/base/management/commands/create_random_data.py::Command.handle | bakerydemo/base/management/commands/create_random_data.py:172 |  | page_count, snippet_count, image_count |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| .@pip | bakerydemo/base/wagtail_hooks.py::register_icons | bakerydemo/base/wagtail_hooks.py:27 | Wagtail hook register_icons: adds two Font Awesome icons to the admin |
| .@pip | bakerydemo/base/wagtail_hooks.py::replace_userbar_accessibility_item | bakerydemo/base/wagtail_hooks.py:39 | Wagtail hook construct_wagtail_userbar: replaces the accessibility checker item of the user bar on public pages |
| .@pip | bakerydemo/base/wagtail_hooks.py::BakerySnippetViewSetGroup | bakerydemo/base/wagtail_hooks.py:94 | register_snippet: admin menu Bakery Misc with the Person and FooterText viewsets |
| .@pip | bakerydemo/breads/wagtail_hooks.py::BreadMenuGroup | bakerydemo/breads/wagtail_hooks.py:112 | register_snippet: admin menu Breads with the bread page listing and the BreadIngredient, BreadType and Country viewsets |
| .@pip | bakerydemo/base/models.py::GenericSettings | bakerydemo/base/models.py:580 | register_setting: a settings form in the admin |
| .@pip | bakerydemo/base/models.py::SiteSettings | bakerydemo/base/models.py:601 | register_setting: a per-site settings form in the admin |
| .@pip | bakerydemo/base/models.py::UserApprovalTask | bakerydemo/base/models.py:619 | a workflow task type of Wagtail: found by the framework as a subclass of Task |
| .@pip | bakerydemo/settings/base.py | bakerydemo/settings/base.py:292 | appends the CSP middleware, report only, when CSP_DEFAULT_SRC is in the environment |
| .@pip | bakerydemo/settings/production.py | bakerydemo/settings/production.py:232 | puts the basic auth middleware first when BASIC_AUTH_ENABLED is true |

### template_tag

| module | symbol | at | used_by | template |
| --- | --- | --- | --- | --- |
| .@pip | bakerydemo/base/templatetags/navigation_tags.py::get_site_root | bakerydemo/base/templatetags/navigation_tags.py:11 | bakerydemo/templates/includes/header.html:3 |  |
| .@pip | bakerydemo/base/templatetags/navigation_tags.py::top_menu | bakerydemo/base/templatetags/navigation_tags.py:30 | bakerydemo/templates/includes/header.html:27, bakerydemo/templates/includes/header.html:43 | bakerydemo/templates/tags/top_menu.html |
| .@pip | bakerydemo/base/templatetags/navigation_tags.py::breadcrumbs | bakerydemo/base/templatetags/navigation_tags.py:50 | bakerydemo/templates/base.html:69 | bakerydemo/templates/tags/breadcrumbs.html |
| .@pip | bakerydemo/base/templatetags/navigation_tags.py::get_footer_text | bakerydemo/base/templatetags/navigation_tags.py:64 | bakerydemo/templates/includes/footer.html:33 | bakerydemo/templates/base/include/footer_text.html |
| .@pip | bakerydemo/base/templatetags/gallery_tags.py::gallery | bakerydemo/base/templatetags/gallery_tags.py:9 | bakerydemo/templates/base/gallery_page.html:16 | bakerydemo/templates/tags/gallery.html |

### scheduled

| what | at | every | runs_in |
| --- | --- | --- | --- |
| Deploy nightly build: sets NIGHTLY to 1 in heroku.yml and force-pushes the branch nightly | .github/workflows/nightly.yml:5 | 0 2 * * *, every day at 02:00 UTC | Github Actions |

### event

| what | at | runs_in |
| --- | --- | --- |
| CI, on every push and pull request: lint-server, lint-client, test-server | .github/workflows/ci.yml:4 | Github Actions |
| Docker build, on every push and pull request: builds the compose images, migrates, loads the demo data and runs the tests in the app container | .github/workflows/docker.yml:4 | Github Actions |
| Deploy nightly build, also on a push to main and by hand | .github/workflows/nightly.yml:6 | Github Actions |
| release phase: migrate before the new version starts | heroku.yml:8 | Heroku |
| release process of the Procfile: migrate | Procfile:1 | Heroku |
| container start: the entrypoint script runs before the command | Dockerfile:71 | Docker |
| vagrant up: the provisioning script installs, migrates and loads the demo data | Vagrantfile:72 | Vagrant |

### test

| module | at | runner |
| --- | --- | --- |
| .@pip | bakerydemo/base/tests/test_home_page.py:9 | django test |
| .@pip | bakerydemo/base/tests/test_seo.py:21 | django test |
| .@pip | bakerydemo/base/tests/test_seo.py:102 | django test |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | note | built_at | at | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | GET | /search/ | . | bakerydemo/templates/includes/header.html:57 | bakerydemo/search/views.py::search | /search | the form writes /search without the final slash: the route is search/ and Django's CommonMiddleware redirects to it |  |  |  |
| . | GET | /search/ | . | bakerydemo/templates/includes/header.html:29 | bakerydemo/search/views.py::search | /search | the mobile form, same address |  |  |  |
| . | GET | /api/v3-preview/ | . | bakerydemo/static/js/location-status.js:20 |  | {% url 'wagtailapi_v3:detail_page' page.pk %} | the page detail route is inside wagtail.api.v3: the project mounts the prefix only | bakerydemo/templates/locations/location_page.html:40 | bakerydemo/urls.py:28 |  |
| . | POST | /* | . | bakerydemo/templates/base/form_page.html:29 | bakerydemo/base/models.py::FormPage | {% pageurl page %} | served by AbstractEmailForm.serve of Wagtail |  | bakerydemo/urls.py:56 |  |
| . | GET | {blog index page}/tags/{tag}/ | . | bakerydemo/templates/blog/blog_index_page.html:32 | bakerydemo/blog/models.py::BlogIndexPage.tag_archive | {{ tag.url }} |  | bakerydemo/blog/models.py:149 |  |  |
| . | GET | {blog index page}/tags/{tag}/ | . | bakerydemo/templates/blog/blog_page.html:29 | bakerydemo/blog/models.py::BlogIndexPage.tag_archive | {{ tag.url }} |  | bakerydemo/blog/models.py:149 |  |  |
| . | GET | /* | . | bakerydemo/blog/models.py:221 | bakerydemo/blog/models.py::BlogIndexPage | redirect(self.url) | back to the blog index when the tag does not exist |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/header.html:9 |  | {% pageurl site_root %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/header.html:24 |  | {% pageurl site_root %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/tags/top_menu.html:6 |  | {% pageurl menuitem %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/tags/breadcrumbs.html:13 |  | {% pageurl ancestor %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/base/home_page.html:16 |  | {% pageurl page.hero_cta_link %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/base/home_page.html:39 |  | {% pageurl page.featured_section_1 %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/card/blog-listing-card.html:4 |  | {% pageurl blog %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/card/listing-card.html:4 |  | {{ page.url }} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/card/picture-card.html:4 |  | {{ page.url }} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/card/location-card.html:4 |  | {{page.url}} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/search/search_results.html:20 |  | {% pageurl result.specific %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/search/search_results.html:55 |  | {% pageurl search_promotion.page.specific %} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/pagination.html:19 |  | ?page={{ i }} | the same index page; the number is read by BreadsIndexPage.paginate and PeopleIndexPage.paginate |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/base/tests/test_home_page.py:44 | bakerydemo/base/models.py::HomePage | self.home.url |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/base/tests/test_seo.py:45 | bakerydemo/base/models.py::HomePage | self.home.url |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/pagination.html:7 |  | ?page={{ subpages.previous_page_number }} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/templates/includes/pagination.html:25 |  | ?page={{ subpages.next_page_number }} |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/base/tests/test_seo.py:67 | bakerydemo/base/models.py::HomePage | self.home.url |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/base/tests/test_seo.py:81 | bakerydemo/base/models.py::HomePage | page.url |  |  | bakerydemo/urls.py:56 |  |
| . | GET | /* | . | bakerydemo/base/tests/test_seo.py:97 | bakerydemo/base/models.py::HomePage | page.url |  |  | bakerydemo/urls.py:56 |  |
| . | POST | /admin/ | . | bakerydemo/base/tests/test_home_page.py:68 |  | assertCanCreate(self.root, HomePage, home_page_data) | Wagtail's test helper posts the form of a new page to the admin's add-page view, inside the framework |  | bakerydemo/urls.py:18 |  |
| . | GET | /robots.txt | . | bakerydemo/base/tests/test_seo.py:104 |  | /robots.txt | answered by the WhiteNoise middleware, not by a route |  | bakerydemo/settings/base.py:195 | public/robots.txt |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| postgresql | the database connection from DATABASE_URL (dj_database_url.config, connections kept 500 seconds); any engine the URL names, Postgres in the compose file | bakerydemo/settings/base.py:130 |
| postgresql | psql $DATABASE_URL -c '\q' in a loop until the server answers, at container start | docker-entrypoint.sh:4 |
| postgresql | reset_schema of django-extensions, then migrate: the command refuses any other engine | bakerydemo/base/management/commands/reset_demo.py:32 |
| sqlite | the default database, a file in BASE_DIR named by DATABASE_NAME | bakerydemo/settings/base.py:136 |
| redis | cache default, database 0 of REDIS_TLS_URL or REDIS_URL | bakerydemo/settings/production.py:72 |
| redis | cache renditions, database 1 | bakerydemo/settings/production.py:77 |
| redis | cache.clear() on every configured cache | bakerydemo/base/management/commands/reset_demo.py:39 |
| elasticsearch | search backend elasticsearch5 on ELASTICSEARCH_ENDPOINT and ELASTICSEARCH_PORT | bakerydemo/settings/production.py:99 |
| elasticsearch | requests signed for the AWS service es, with the keys or with the credentials boto finds | bakerydemo/settings/production.py:118 |
| elasticsearch | one search over all live pages, only when the backend name holds elasticsearch | bakerydemo/search/views.py:21 |
| elasticsearch | update_index, on the configured search backend: the database unless Elasticsearch is set | bakerydemo/base/management/commands/load_initial_data.py:41 |
| aws.s3 | default file storage S3Boto3Storage on AWS_STORAGE_BUCKET_NAME | bakerydemo/settings/production.py:151 |
| aws.s3 | deletes every object of the bucket, when the default storage is S3 | bakerydemo/base/management/commands/reset_demo.py:22 |
| aws.s3 | default_storage.save of every fixture media file when S3 is configured | bakerydemo/base/management/commands/load_initial_data.py:23 |
| gcp.gcs | default file storage GoogleCloudStorage on GS_BUCKET_NAME | bakerydemo/settings/production.py:166 |
| gcp.gcs | default_storage.save of every fixture media file when Cloud Storage is configured | bakerydemo/base/management/commands/load_initial_data.py:23 |
| cloudflare | front-end cache backend CloudflareBackend with the zone id: Wagtail purges the URLs of a page when it is published | bakerydemo/settings/production.py:200 |
| releases.wagtail.org | GET https://releases.wagtail.org/nightly/latest.json with curl at image build time, when NIGHTLY is 1 | Dockerfile:43 |
| github | git push --force origin nightly, from the workflow | .github/workflows/nightly.yml:35 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/base_person | table of the Django model base.Person | bakerydemo/base/models.py:46, bakerydemo/base/migrations/0010_rename_people_person.py | entità | bakerydemo/base/management/commands/create_random_data.py:143, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/base/wagtail_hooks.py::PersonViewSet | bakerydemo/blog/models.py::BlogPage.authors, bakerydemo/recipes/models.py::RecipePage.authors, bakerydemo/base/api.py::PersonApiViewSet, bakerydemo/base/wagtail_hooks.py::PersonFilterSet |
| database/base_footertext | table of the Django model base.FooterText | bakerydemo/base/models.py:186, bakerydemo/base/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/create_random_data.py:152, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/base/wagtail_hooks.py::FooterTextViewSet | bakerydemo/base/templatetags/navigation_tags.py::get_footer_text |
| database/wagtailcore_page | table of Wagtail's Page model, the tree every page type extends | bakerydemo/settings/base.py:66 | entità | bakerydemo/base/management/commands/load_initial_data.py:38, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/base/management/commands/create_random_data.py::Command.create_pages | bakerydemo/base/templatetags/navigation_tags.py::top_menu, bakerydemo/base/templatetags/navigation_tags.py::breadcrumbs, bakerydemo/search/views.py::search, bakerydemo/api.py:16 |
| database/base_homepage | table of the page model base.HomePage | bakerydemo/base/models.py:270, bakerydemo/base/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/base/tests/test_home_page.py:32, bakerydemo/base/tests/test_seo.py:41 | bakerydemo/base/management/commands/create_random_data.py:104 |
| database/base_standardpage | table of the page model base.StandardPage | bakerydemo/base/models.py:234, bakerydemo/base/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/create_random_data.py:107, bakerydemo/base/management/commands/load_initial_data.py:40 |  |
| database/base_gallerypage | table of the page model base.GalleryPage | bakerydemo/base/models.py:467, bakerydemo/base/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40 |  |
| database/base_formpage | tables of the page model base.FormPage and of its fields base.FormField | bakerydemo/base/models.py:532, bakerydemo/base/models.py:519, bakerydemo/base/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40 |  |
| database/wagtailforms_formsubmission | table of wagtail.contrib.forms, one row per submitted form | bakerydemo/settings/base.py:57 | entità | bakerydemo/base/models.py::FormPage, bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/base/models.py:546 |
| database/base_genericsettings | table of the setting base.GenericSettings | bakerydemo/base/models.py:581, bakerydemo/base/migrations/0018_add_genericsettings_and_sitesettings.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/templates/includes/footer.html:6 |
| database/base_sitesettings | table of the per-site setting base.SiteSettings | bakerydemo/base/models.py:602, bakerydemo/base/migrations/0018_add_genericsettings_and_sitesettings.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/templates/base.html:16 |
| database/base_userapprovaltask | tables of the workflow task base.UserApprovalTask and of its state | bakerydemo/base/models.py:619, bakerydemo/base/models.py:615, bakerydemo/base/migrations/0019_userapprovaltask.py | entità |  | bakerydemo/base/models.py::UserApprovalTask.get_task_states_user_can_moderate |
| database/blog_blogpage | tables of the page model blog.BlogPage and of its authors blog.BlogPersonRelationship | bakerydemo/blog/models.py:53, bakerydemo/blog/models.py:18, bakerydemo/blog/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/create_random_data.py:92, bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/blog/models.py::BlogIndexPage.get_context, bakerydemo/blog/models.py::BlogIndexPage.get_posts, bakerydemo/search/views.py:26, bakerydemo/base/models.py::Person.get_preview_context |
| database/blog_blogindexpage | table of the page model blog.BlogIndexPage | bakerydemo/blog/models.py:160, bakerydemo/blog/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/base/management/commands/create_random_data.py:89 |
| database/taggit_tag | table of django-taggit, joined to blog posts by blog.BlogPageTag | bakerydemo/blog/models.py:41, bakerydemo/settings/base.py:69 | entità | bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/blog/models.py::BlogIndexPage.tag_archive, bakerydemo/blog/models.py::BlogPage.get_tags |
| database/breads_breadpage | table of the page model breads.BreadPage and the join table of its ingredients | bakerydemo/breads/models.py:116, bakerydemo/breads/models.py:152, bakerydemo/breads/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/create_random_data.py:60, bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/breads/models.py::BreadsIndexPage.get_breads, bakerydemo/breads/models.py::BreadPage.ordered_ingredients, bakerydemo/search/views.py:29, bakerydemo/breads/wagtail_hooks.py::BreadPageListingViewSet |
| database/breads_breadsindexpage | table of the page model breads.BreadsIndexPage | bakerydemo/breads/models.py:202, bakerydemo/breads/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/base/management/commands/create_random_data.py:57 |
| database/breads_breadtype | table of the Django model breads.BreadType | bakerydemo/breads/models.py:79, bakerydemo/breads/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/create_random_data.py:139, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/breads/wagtail_hooks.py::BreadTypeSnippetViewSet | bakerydemo/breads/wagtail_hooks.py::BreadPageFilterSet, bakerydemo/base/management/commands/create_random_data.py:65 |
| database/breads_breadingredient | table of the Django model breads.BreadIngredient | bakerydemo/breads/models.py:42, bakerydemo/breads/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/create_random_data.py:135, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/breads/wagtail_hooks.py::BreadIngredientSnippetViewSet | bakerydemo/breads/models.py::BreadPage.ordered_ingredients, bakerydemo/breads/wagtail_hooks.py::BreadPageFilterSet |
| database/breads_country | table of the Django model breads.Country | bakerydemo/breads/models.py:16, bakerydemo/breads/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/create_random_data.py:131, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/breads/wagtail_hooks.py::CountryModelViewSet | bakerydemo/breads/wagtail_hooks.py::BreadPageFilterSet, bakerydemo/templates/people/person_page.html:29, bakerydemo/templates/breads/bread_page.html:29, bakerydemo/base/management/commands/create_random_data.py:67 |
| database/locations_locationpage | tables of the page model locations.LocationPage, of its operating days and of their time slots | bakerydemo/locations/models.py:157, bakerydemo/locations/models.py:19, bakerydemo/locations/models.py:70, bakerydemo/locations/migrations/0009_locationoperatingday_locationoperatingtimeslot.py | entità | bakerydemo/base/management/commands/create_random_data.py:76, bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/locations/models.py::LocationsIndexPage.get_context, bakerydemo/locations/models.py::LocationPage.is_open, bakerydemo/search/views.py:32, bakerydemo/templates/locations/location_page.html:49 |
| database/locations_locationsindexpage | table of the page model locations.LocationsIndexPage | bakerydemo/locations/models.py:112, bakerydemo/locations/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/base/management/commands/create_random_data.py:73 |
| database/people_personpage | tables of the page models people.PersonPage and people.PeopleIndexPage | bakerydemo/people/models.py:51, bakerydemo/people/models.py:132, bakerydemo/people/migrations/0001_initial.py | entità |  | bakerydemo/people/models.py::PeopleIndexPage.get_people |
| database/recipes_recipepage | tables of the page models recipes.RecipePage and recipes.RecipeIndexPage and of the authors recipes.RecipePersonRelationship | bakerydemo/recipes/models.py:46, bakerydemo/recipes/models.py:150, bakerydemo/recipes/models.py:19, bakerydemo/recipes/migrations/0001_initial.py | entità | bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/recipes/models.py::RecipeIndexPage.get_context, bakerydemo/recipes/models.py::RecipePage.authors, bakerydemo/search/views.py:35 |
| database/auth_user | table of django.contrib.auth | bakerydemo/settings/base.py:75 | entità | bakerydemo/base/management/commands/reset_admin_password.py:14, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/base/tests/test_home_page.py:38 | bakerydemo/base/management/commands/reset_admin_password.py:9, bakerydemo/base/models.py::UserApprovalTask |
| database/wagtailcore_site | table of Wagtail's Site model | bakerydemo/settings/base.py:47 | entità | bakerydemo/base/management/commands/load_initial_data.py:36, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/base/tests/test_home_page.py:20, bakerydemo/base/tests/test_seo.py:25 | bakerydemo/base/templatetags/navigation_tags.py::get_site_root |
| database/wagtailimages_image | table of wagtail.images; the file is in the default storage | bakerydemo/settings/base.py:51 | entità | bakerydemo/base/management/commands/create_random_data.py:163, bakerydemo/base/management/commands/reset_demo.py:25, bakerydemo/base/management/commands/load_initial_data.py:40, bakerydemo/base/tests/test_seo.py::make_image | bakerydemo/base/templatetags/gallery_tags.py::gallery, bakerydemo/api.py:17, bakerydemo/base/management/commands/create_random_data.py:68 |
| database/wagtaildocs_document | table of wagtail.documents; the file is in the default storage | bakerydemo/settings/base.py:50 | entità | bakerydemo/base/management/commands/reset_demo.py:28, bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/api.py:18 |
| database/wagtailsearchpromotions_query | tables of wagtail.contrib.search_promotions: the query text and its daily hits | bakerydemo/settings/base.py:62 | entità | bakerydemo/search/views.py:46, bakerydemo/search/views.py:43, bakerydemo/base/management/commands/load_initial_data.py:40 | bakerydemo/templates/search/search_results.html:48 |
| media/files | default file storage: the folder bakerydemo/media on disk, an S3 or Cloud Storage bucket in production | bakerydemo/settings/base.py:190, bakerydemo/settings/base.py:201, bakerydemo/media/.gitignore | filesystem | bakerydemo/base/management/commands/load_initial_data.py::Command._copy_files, bakerydemo/base/management/commands/create_random_data.py:170, bakerydemo/base/management/commands/reset_demo.py:22, Dockerfile:65 | etc/uwsgi.ini:11, bakerydemo/urls.py:41 |
| fixtures/bakerydemo.json | tracked fixture read at run time by a management command, with its media folder | bakerydemo/base/fixtures/bakerydemo.json, bakerydemo/base/fixtures/media | filesystem |  | bakerydemo/base/management/commands/load_initial_data.py::Command.handle, bakerydemo/base/management/commands/create_random_data.py:23 |
| static/collect_static | folder bakerydemo/collect_static, written by collectstatic and served by WhiteNoise; ignored by git | bakerydemo/settings/base.py:187 | filesystem | Dockerfile:62 | bakerydemo/settings/base.py:91 |
| cache/default | Django caches default and renditions: Redis with the production settings and a Redis URL, local memory otherwise | bakerydemo/settings/production.py:70, bakerydemo/settings/production.py:84, bakerydemo/settings/test.py:22 | entità | bakerydemo/base/management/commands/reset_demo.py:39, bakerydemo/templates/blog/blog_index_page.html:40 | bakerydemo/settings/production.py:291, bakerydemo/templates/blog/blog_index_page.html:40 |
| localStorage/theme | browser localStorage key theme: light or dark | bakerydemo/static/js/main.js:67 | entità | bakerydemo/static/js/main.js:67 | bakerydemo/templates/base.html:46 |
| database/blog_blogpersonrelationship | table of the Django model base.Person | bakerydemo/blog/models.py:53 | entità |  |  |
| database/blog_blogpagetag | table of the Django model base.Person | bakerydemo/blog/models.py:41 | entità |  |  |
| database/breads_breadpage_ingredients | table of the Django model base.Person | bakerydemo/breads/models.py:152 | entità |  |  |
| database/locations_locationoperatingday | table of the Django model base.Person | bakerydemo/locations/models.py:70 | entità |  |  |
| database/locations_locationoperatingtimeslot | table of the Django model base.Person | bakerydemo/locations/models.py:70 | entità |  |  |
| database/recipes_recipepersonrelationship | table of the Django model base.Person | bakerydemo/recipes/models.py:19 | entità |  |  |
| database/base_formfield | table of the Django model base.Person | bakerydemo/base/models.py:519 | entità |  |  |
| database/base_userapprovaltaskstate | table of the Django model base.Person | bakerydemo/base/models.py:624 | entità |  |  |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
|  | docker-compose.yml:23, Dockerfile:59, .github/workflows/ci.yml:33, vagrant/provision.sh:40 | DJANGO_SETTINGS_MODULE | manage.py:10, bakerydemo/wsgi.py:17 |
|  | docker-compose.yml:21, Dockerfile:62 | DATABASE_URL | bakerydemo/settings/base.py:129, bakerydemo/settings/base.py:131, docker-entrypoint.sh:4 |
|  |  | DATABASE_NAME | bakerydemo/settings/base.py:138 |
|  |  | ADMIN_PASSWORD | bakerydemo/settings/base.py:285, bakerydemo/base/management/commands/reset_admin_password.py:13 |
|  | .env.example:12 | CSP_DEFAULT_SRC | bakerydemo/settings/base.py:291, bakerydemo/settings/base.py:300 |
|  | .env.example:13 | CSP_SCRIPT_SRC | bakerydemo/settings/base.py:301 |
|  | .env.example:14 | CSP_STYLE_SRC | bakerydemo/settings/base.py:303 |
|  | .env.example:15 | CSP_IMG_SRC | bakerydemo/settings/base.py:305 |
|  | .env.example:16 | CSP_CONNECT_SRC | bakerydemo/settings/base.py:307 |
|  |  | CSP_FONT_SRC | bakerydemo/settings/base.py:309 |
|  |  | CSP_BASE_URI | bakerydemo/settings/base.py:311 |
|  |  | CSP_OBJECT_SRC | bakerydemo/settings/base.py:313 |
|  | .env.example:17 | CSP_FRAME_SRC | bakerydemo/settings/base.py:315 |
|  |  | CSP_REPORT_URI | bakerydemo/settings/base.py:317 |
|  | docker-compose.yml:20 | DJANGO_SECRET_KEY | bakerydemo/settings/production.py:11, bakerydemo/settings/production.py:12 |
|  |  | DJANGO_ALLOWED_HOSTS | bakerydemo/settings/production.py:28 |
|  |  | PRIMARY_HOST | bakerydemo/settings/production.py:34, bakerydemo/settings/production.py:35 |
|  |  | AWS_ACCESS_KEY_ID | bakerydemo/settings/production.py:38 |
|  |  | AWS_SECRET_ACCESS_KEY | bakerydemo/settings/production.py:39 |
|  |  | AWS_REGION | bakerydemo/settings/production.py:40 |
|  |  | AWS_SESSION_TOKEN | bakerydemo/settings/production.py:121 |
|  |  | REDIS_TLS_URL | bakerydemo/settings/production.py:53 |
|  | docker-compose.yml:22, Dockerfile:62 | REDIS_URL | bakerydemo/settings/production.py:53 |
|  |  | ELASTICSEARCH_ENDPOINT | bakerydemo/settings/production.py:92 |
|  |  | ELASTICSEARCH_PORT | bakerydemo/settings/production.py:103 |
|  |  | ELASTICSEARCH_USE_SSL | bakerydemo/settings/production.py:104 |
|  |  | ELASTICSEARCH_VERIFY_CERTS | bakerydemo/settings/production.py:105 |
|  |  | AWS_STORAGE_BUCKET_NAME | bakerydemo/settings/production.py:147, bakerydemo/settings/production.py:148 |
|  |  | AWS_S3_CUSTOM_DOMAIN | bakerydemo/settings/production.py:154, bakerydemo/settings/production.py:155 |
|  |  | AWS_S3_REGION_NAME | bakerydemo/settings/production.py:156, bakerydemo/settings/production.py:157 |
|  |  | GS_BUCKET_NAME | bakerydemo/settings/production.py:159, bakerydemo/settings/production.py:160 |
|  |  | GS_PROJECT_ID | bakerydemo/settings/production.py:161 |
|  |  | DJANGO_LOG_LEVEL | bakerydemo/settings/production.py:179 |
|  |  | FRONTEND_CACHE_CLOUDFLARE_TOKEN | bakerydemo/settings/production.py:194, bakerydemo/settings/production.py:205, bakerydemo/settings/production.py:214 |
|  |  | FRONTEND_CACHE_CLOUDFLARE_BEARER_TOKEN | bakerydemo/settings/production.py:195, bakerydemo/settings/production.py:223 |
|  |  | FRONTEND_CACHE_CLOUDFLARE_ZONEID | bakerydemo/settings/production.py:201 |
|  |  | FRONTEND_CACHE_CLOUDFLARE_EMAIL | bakerydemo/settings/production.py:213 |
|  |  | BASIC_AUTH_ENABLED | bakerydemo/settings/production.py:229 |
|  |  | BASIC_AUTH_LOGIN | bakerydemo/settings/production.py:235 |
|  |  | BASIC_AUTH_PASSWORD | bakerydemo/settings/production.py:236 |
|  |  | BASIC_AUTH_WHITELISTED_HTTP_HOSTS | bakerydemo/settings/production.py:243, bakerydemo/settings/production.py:244 |
|  |  | SECURE_SSL_REDIRECT | bakerydemo/settings/production.py:253 |
|  |  | SECURE_HSTS_SECONDS | bakerydemo/settings/production.py:267 |
|  |  | SECURE_REFERRER_POLICY | bakerydemo/settings/production.py:286 |
|  |  | DJANGO_LOAD_INITIAL_DATA | docker-entrypoint.sh:15 |
|  | Dockerfile:55 | PORT | etc/uwsgi.ini:2 |
|  | Dockerfile:28 | VIRTUAL_ENV | etc/uwsgi.ini:7, Dockerfile:47 |
| Docker build argument | Dockerfile:5, heroku.yml:6, .github/workflows/nightly.yml:27 | NIGHTLY | Dockerfile:42 |
| Docker build argument | Dockerfile:1 | UV_VERSION | Dockerfile:2 |
| set in the image, read by no file of the project | Dockerfile:59 | DJANGO_DEBUG |  |
| environment of the postgres container | docker-compose.yml:4 | POSTGRES_DB |  |
| environment of the postgres container | docker-compose.yml:5 | POSTGRES_USER |  |
| environment of the postgres container | docker-compose.yml:6 | POSTGRES_PASSWORD |  |
| variable of the Vagrant provisioning script |  | USE_POSTGRESQL | vagrant/provision.sh:42 |
| variable of the Vagrant provisioning script, /vagrant by default | vagrant/provision.sh:5 | PROJECT_DIR | vagrant/provision.sh:31 |
| variable of the Vagrant provisioning script, vagrant by default | vagrant/provision.sh:6 | DEV_USER | vagrant/provision.sh:7 |
| read by the external tool wagtail-cli, by no file of the project | .env.example:2, readme.md:200 | WAGTAIL_CLI_TOKEN |  |
| read by the external tool wagtail-cli, by no file of the project | .env.example:3, readme.md:201 | WAGTAIL_CLI_BASE_URL |  |
| literal setting, not an environment key | bakerydemo/settings/base.py:262 | GOOGLE_MAP_API_KEY | bakerydemo/locations/models.py:251 |
| literal setting in base.py; production.py takes it from DJANGO_SECRET_KEY or generates one | bakerydemo/settings/base.py:25, bakerydemo/settings/production.py:18 | SECRET_KEY |  |
| setting | bakerydemo/settings/base.py:265, bakerydemo/settings/production.py:97 | WAGTAILSEARCH_BACKENDS | bakerydemo/search/views.py:17 |
| setting, the console backend in both | bakerydemo/settings/dev.py:5, bakerydemo/settings/production.py:30 | EMAIL_BACKEND |  |
| setting | bakerydemo/settings/dev.py:8, bakerydemo/settings/test.py:29, bakerydemo/settings/production.py:35 | WAGTAILADMIN_BASE_URL |  |
| optional settings module, ignored by git, imported by the dev settings when it exists | bakerydemo/settings/local.py.example, vagrant/provision.sh:38 | bakerydemo.settings.local | bakerydemo/settings/dev.py:13 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | env | runner | scope | before | needs | note | in_daodan | from_docs | also_in | configured_in | port | port_in | surface | whole_system | ports | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | .@pip |  |  | . | uv, run, ./manage.py, test | ci | dichiarato | .github/workflows/ci.yml:41 | uv run ./manage.py test | Runs the project's Django tests in the CI job test-server. | `{"DJANGO_SETTINGS_MODULE": "bakerydemo.settings.test"}` | django test | unit | `[{"root": ".", "argv": ["uv", "venv"], "declared_in": ".github/workflows/ci.yml:37"}, {"root": ".", "argv": ["uv", "pip", "install", "-r", "requirements/development.txt"], "declared_in": ".github/workflows/ci.yml:38"}, {"root": ".", "argv": ["uv", "run", "./manage.py", "check"], "declared_in": ".github/workflows/ci.yml:39"}, {"root": ".", "argv": ["uv", "run", "./manage.py", "makemigrations", "--check", "--noinput"], "declared_in": ".github/workflows/ci.yml:40"}]` | `{"tools": [{"name": "uv", "at": ".github/workflows/ci.yml:36"}], "env": [{"name": "DJANGO_SETTINGS_MODULE", "at": ".github/workflows/ci.yml:33"}]}` | The variable is in the job's env block, not in front of the command; with these settings the database is the SQLite file and the cache is in memory. The tests use Django's test client, no browser. | not measured |  |  |  |  |  |  |  |  |  |
| tests | .@pip |  |  | . | docker, compose, run, app, /venv/bin/python, manage.py, test | ci | dichiarato | .github/workflows/docker.yml:23 | docker compose run app /venv/bin/python manage.py test | Runs the same tests inside the app container of the compose file, on the compose's Postgres. |  | django test | unit | `[{"root": ".", "argv": ["docker", "compose", "build", "&&", "docker", "compose", "pull"], "declared_in": ".github/workflows/docker.yml:17"}, {"root": ".", "argv": ["docker", "compose", "run", "app", "/venv/bin/python", "manage.py", "migrate"], "declared_in": ".github/workflows/docker.yml:19"}, {"root": ".", "argv": ["docker", "compose", "run", "app", "/venv/bin/python", "manage.py", "load_initial_data"], "declared_in": ".github/workflows/docker.yml:21"}]` | `{"services": [{"name": "db", "at": "docker-compose.yml:35"}, {"name": "redis", "at": "docker-compose.yml:36"}], "env": [{"name": "DATABASE_URL", "at": "docker-compose.yml:21"}, {"name": "DJANGO_SETTINGS_MODULE", "at": "docker-compose.yml:23"}], "tools": [{"name": "docker compose", "at": ".github/workflows/docker.yml:17"}]}` | These are the test files of the job test-server, so the scope is the same: here they run with the dev settings and on the database of the service db. | not measured |  |  |  |  |  |  |  |  |  |
| tests | .@pip |  |  | . | ./manage.py, test | project | dichiarato | CONTRIBUTING.md:37 | ./manage.py test | Runs the Django tests locally, with the default dev settings. |  | django test | unit |  | `{"commands": [{"name": "pip install -r requirements/development.txt", "at": "readme.md:154"}]}` |  | not measured | yes | AGENTS.md:22 | manage.py:10 |  |  |  |  |  |  |
| tests | .@pip |  |  | . | ./manage.py, test | project | dichiarato | AGENTS.md:29 | env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test ./manage.py test | Runs the Django tests locally with the test settings, advised for the tests that render templates. | `{"DJANGO_SETTINGS_MODULE": "bakerydemo.settings.test"}` | django test | unit |  | `{"env": [{"name": "DJANGO_SETTINGS_MODULE", "at": "AGENTS.md:29"}]}` | The line begins with env: the assignment is in the field env. | not measured | yes |  | bakerydemo/settings/test.py:1 |  |  |  |  |  |  |
| starts | .@pip | Site |  | . | uwsgi, /code/etc/uwsgi.ini | project | dichiarato | Dockerfile:74 | CMD ["uwsgi", "/code/etc/uwsgi.ini"] | Starts the site with uWSGI in the Docker image, after the entrypoint script. |  |  |  |  | `{"services": [{"name": "postgres", "at": "docker-entrypoint.sh:4"}], "env": [{"name": "DATABASE_URL", "at": "docker-entrypoint.sh:4"}, {"name": "PORT", "at": "etc/uwsgi.ini:2"}, {"name": "VIRTUAL_ENV", "at": "etc/uwsgi.ini:7"}, {"name": "DJANGO_SETTINGS_MODULE", "at": "Dockerfile:59"}], "commands": [{"name": "/venv/bin/python manage.py migrate --noinput", "at": "docker-entrypoint.sh:12"}], "files": [{"name": "/code/docker-entrypoint.sh", "at": "Dockerfile:71"}]}` | The entrypoint waits for Postgres but migrates only when the first argument is /venv/bin/uwsgi: with this CMD it does not. The image sets the production settings, which redirect to HTTPS until SECURE_SSL_REDIRECT is false; the compose file replaces them with dev. The same server offers the Wagtail admin under /admin/ and Django's admin under /django-admin/. | not measured |  |  |  | 8000 | Dockerfile:55 | web |  |  |  |
| starts | .@pip | Site |  | . | uwsgi, ./etc/uwsgi.ini | project | dichiarato | Procfile:2 | web: uwsgi ./etc/uwsgi.ini | Starts the site with uWSGI as the web process of a platform that reads the Procfile. |  |  |  |  | `{"env": [{"name": "PORT", "at": "etc/uwsgi.ini:2"}, {"name": "VIRTUAL_ENV", "at": "etc/uwsgi.ini:7"}], "commands": [{"name": "yes \"yes\" \| python manage.py migrate", "at": "Procfile:1"}]}` | The port is that of the variable PORT, which the platform gives: no file writes it for this start. | not measured |  |  |  |  | etc/uwsgi.ini:2 | web |  |  |  |
| starts | .@pip | Site |  | . | ./manage.py, runserver | project | dichiarato | readme.md:170 | ./manage.py runserver | Starts Django's development server locally, with SQLite and the dev settings. |  |  |  |  | `{"commands": [{"name": "pip install -r requirements/development.txt", "at": "readme.md:154"}, {"name": "./manage.py migrate", "at": "readme.md:168"}, {"name": "./manage.py load_initial_data", "at": "readme.md:169"}], "files": [{"name": "bakerydemo/settings/local.py", "at": "readme.md:161"}, {"name": ".env", "at": "readme.md:162"}]}` | The two files are optional: the project starts without them. The command names no port: 8000 is runserver's default, which the dev settings write as the address of the admin. | not measured | yes |  | manage.py:10 | 8000 | bakerydemo/settings/dev.py:8 | web |  |  |  |
| starts | .@pip | Site |  | . | ./manage.py, runserver, 0.0.0.0:8000 | project | dichiarato | readme.md:58 | ./manage.py runserver 0.0.0.0:8000 | Starts the development server inside the Vagrant machine, listening on every interface. |  |  |  |  | `{"commands": [{"name": "vagrant up", "at": "readme.md:55"}], "tools": [{"name": "vagrant", "at": "Vagrantfile:8"}]}` | The provisioning script also makes an alias of it, djrun (vagrant/provision.sh:93). | not measured | yes |  | Vagrantfile:26 | 8000 | readme.md:58 | web |  |  |  |
| starts |  | Site |  | . | docker, compose, up, --build, -d | project | dichiarato | readme.md:82 | docker compose up --build -d | Builds and starts the whole system in the background: the app, Postgres and Redis. |  |  |  |  | `{"tools": [{"name": "docker compose", "at": "readme.md:73"}], "commands": [{"name": "docker compose exec app /venv/bin/python manage.py migrate", "at": "readme.md:88"}, {"name": "docker compose exec app /venv/bin/python manage.py load_initial_data", "at": "readme.md:89"}]}` | The compose file has no command: it starts the CMD of the image. Migrations and demo data are run afterwards, by hand, in the app container. The database credentials are written in the compose file. | not measured | yes |  | docker-compose.yml:18 | 8000 | docker-compose.yml:33 | web | yes | `[{"service": "app", "port": 8000, "port_in": "docker-compose.yml:33"}]` |  |
| starts |  | Site |  | . | docker, compose, up | project | dichiarato | readme.md:94 | docker compose up | Starts the whole system in the foreground, after the migrations and the demo data. |  |  |  |  |  |  | not measured | yes |  | docker-compose.yml:18 | 8000 | docker-compose.yml:33 | web | yes | `[{"service": "app", "port": 8000, "port_in": "docker-compose.yml:33"}]` |  |
| builds |  |  |  | . | docker, compose, build, &&, docker, compose, pull | ci | dichiarato | .github/workflows/docker.yml:17 | docker compose build && docker compose pull | Builds the image of the app and pulls the images of Postgres and Redis. |  |  |  |  | `{"tools": [{"name": "docker compose", "at": ".github/workflows/docker.yml:17"}]}` | The image build installs the production dependencies and collects the static files (Dockerfile:48 and :62). | not measured |  |  |  |  |  |  | yes |  | yes |
| prepares | .@pip |  |  | . | uv, venv | ci | dichiarato | .github/workflows/ci.yml:17 | uv venv | Creates the Python virtual environment with uv. |  |  |  |  | `{"tools": [{"name": "uv", "at": ".github/workflows/ci.yml:16"}]}` |  | not measured |  | .github/workflows/ci.yml:37 |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | uv, pip, install, -r, requirements/development.txt | ci | dichiarato | .github/workflows/ci.yml:18 | uv pip install -r requirements/development.txt | Installs the base and development dependencies into the virtual environment. |  |  |  |  | `{"tools": [{"name": "uv", "at": ".github/workflows/ci.yml:16"}], "commands": [{"name": "uv venv", "at": ".github/workflows/ci.yml:17"}]}` | The documentation writes the same words (readme.md:156). | not measured |  | .github/workflows/ci.yml:38 |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | python, -m, venv, .venv | project | dichiarato | readme.md:128 | python -m venv .venv | Creates the virtual environment with Python's venv. |  |  |  |  |  | The documentation gives uv venv .venv as the alternative (readme.md:130); the environment is then activated. | not measured | yes |  |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | pip, install, -r, requirements/development.txt | project | dichiarato | readme.md:154 | pip install -r requirements/development.txt | Installs the base and development dependencies with pip. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | cp, bakerydemo/settings/local.py.example, bakerydemo/settings/local.py | project | dichiarato | readme.md:161 | cp bakerydemo/settings/local.py.example bakerydemo/settings/local.py | Creates the local settings file from its example. |  |  |  |  |  | Optional: the dev settings import it only when it exists. The Vagrant script makes the same copy (vagrant/provision.sh:38). | not measured | yes |  | bakerydemo/settings/dev.py:13 |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | cp, .env.example, .env | project | dichiarato | readme.md:162 | cp .env.example .env | Creates the .env file from the template, which python-dotenv reads at start. |  |  |  |  |  | Optional. The template carries the variables of wagtail-cli and, commented out, those of the CSP. | not measured | yes |  | manage.py:8 |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | ./manage.py, migrate | project | dichiarato | readme.md:168 | ./manage.py migrate | Creates or updates the schema of the local database. |  |  |  |  |  |  | not measured | yes |  | manage.py:10 |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | ./manage.py, load_initial_data | project | dichiarato | readme.md:169 | ./manage.py load_initial_data | Loads the contents, the users and the files of the demo from the fixture. |  |  |  |  | `{"commands": [{"name": "./manage.py migrate", "at": "readme.md:168"}]}` | It creates the accounts of the demo, the administrator admin among them. | not measured | yes |  | bakerydemo/base/management/commands/load_initial_data.py:25 |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | docker, compose, run, app, /venv/bin/python, manage.py, migrate | ci | dichiarato | .github/workflows/docker.yml:19 | docker compose run app /venv/bin/python manage.py migrate | Migrates the database of the compose file from an app container. |  |  |  |  | `{"services": [{"name": "db", "at": "docker-compose.yml:35"}], "commands": [{"name": "docker compose build && docker compose pull", "at": ".github/workflows/docker.yml:17"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | docker, compose, run, app, /venv/bin/python, manage.py, load_initial_data | ci | dichiarato | .github/workflows/docker.yml:21 | docker compose run app /venv/bin/python manage.py load_initial_data | Loads the demo data into the database of the compose file from an app container. |  |  |  |  | `{"services": [{"name": "db", "at": "docker-compose.yml:35"}], "commands": [{"name": "docker compose run app /venv/bin/python manage.py migrate", "at": ".github/workflows/docker.yml:19"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | docker, compose, exec, app, /venv/bin/python, manage.py, migrate | project | dichiarato | readme.md:88 | docker compose exec app /venv/bin/python manage.py migrate | Migrates the database in the app container that is already running. |  |  |  |  | `{"commands": [{"name": "docker compose up --build -d", "at": "readme.md:82"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | docker, compose, exec, app, /venv/bin/python, manage.py, load_initial_data | project | dichiarato | readme.md:89 | docker compose exec app /venv/bin/python manage.py load_initial_data | Loads the demo data in the app container that is already running. |  |  |  |  | `{"commands": [{"name": "docker compose exec app /venv/bin/python manage.py migrate", "at": "readme.md:88"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |
| prepares | .@pip |  | docker-entrypoint.sh | . | /venv/bin/python, manage.py, migrate, --noinput | project | dichiarato | docker-entrypoint.sh:12 | /venv/bin/python manage.py migrate --noinput | Migrates the database: in the entrypoint script of the image and in the release phase of heroku.yml. |  |  |  |  |  | In the script it runs only when the first argument is /venv/bin/uwsgi (docker-entrypoint.sh:11), which the CMD of the image does not give. | not measured |  | heroku.yml:11 |  |  |  |  |  |  |  |
| prepares | .@pip |  | docker-entrypoint.sh | . | /venv/bin/python, manage.py, load_initial_data | project | dichiarato | docker-entrypoint.sh:16 | /venv/bin/python manage.py load_initial_data | Loads the demo data at container start, when DJANGO_LOAD_INITIAL_DATA is on. |  |  |  |  | `{"env": [{"name": "DJANGO_LOAD_INITIAL_DATA", "at": "docker-entrypoint.sh:15"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | yes, "yes", \|, python, manage.py, migrate | project | dichiarato | Procfile:1 | release: yes "yes" \| python manage.py migrate | Migrates the database in the release process of the Procfile, answering yes to the questions. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |
| prepares | .@pip |  |  | . | uv, pip, install, --no-cache, -r, /requirements/production.txt | project | dichiarato | Dockerfile:48 | uv pip install --no-cache -r /requirements/production.txt | Installs the production dependencies into the virtual environment of the image. |  |  |  | `[{"root": ".", "argv": ["uv", "venv", "${VIRTUAL_ENV}"], "declared_in": "Dockerfile:47"}]` | `{"env": [{"name": "VIRTUAL_ENV", "at": "Dockerfile:47"}, {"name": "NIGHTLY", "at": "Dockerfile:42"}]}` | It is one step of a RUN that first installs and then removes the build packages; with NIGHTLY at 1 it replaces Wagtail with the nightly build. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | .@pip |  |  | . | python, manage.py, collectstatic, --noinput | project | dichiarato | Dockerfile:62 | python manage.py collectstatic --noinput | Collects the static files in the image, with dummy values for the database and the cache. |  |  |  |  | `{"env": [{"name": "DATABASE_URL", "at": "Dockerfile:62"}, {"name": "REDIS_URL", "at": "Dockerfile:62"}, {"name": "DJANGO_SETTINGS_MODULE", "at": "Dockerfile:59"}]}` | The Dockerfile writes DATABASE_URL and REDIS_URL in front of the command with placeholder values, so that the settings load without a database or a cache. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | bakerydemo |  |  | . | npm, ci | ci | dichiarato | .github/workflows/ci.yml:27 | npm ci | Installs the lint and format tools of the front end. |  |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:24"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | vagrant, up | project | dichiarato | readme.md:55 | vagrant up | Creates the virtual machine and prepares it with the provisioning script. |  |  |  |  | `{"tools": [{"name": "vagrant", "at": "readme.md:45"}, {"name": "virtualbox", "at": "readme.md:46"}]}` | It does not start the server: that is started afterwards, by hand, inside the machine. | not measured | yes |  | Vagrantfile:72 |  |  |  | yes |  |  |
| prepares | .@pip |  | vagrant/provision.sh | . | su, -, $DEV_USER, -c, cd $PROJECT_DIR && $PIP install -r requirements/base.txt | project | dichiarato | vagrant/provision.sh:31 | $PIP install -r requirements/base.txt | Installs the base dependencies into the virtual environment of the Vagrant machine. |  |  |  |  | `{"env": [{"name": "DEV_USER", "at": "vagrant/provision.sh:6"}, {"name": "PROJECT_DIR", "at": "vagrant/provision.sh:5"}]}` |  | not measured |  |  |  |  |  |  |  |  | yes |
| prepares | .@pip |  | vagrant/provision.sh | . | su, -, $DEV_USER, -c, $PYTHON $PROJECT_DIR/manage.py migrate --noinput && $PYTHON $PROJECT_DIR/manage.py load_initial_data && $PYTHON $PROJECT_DIR/manage.py update_index | project | dichiarato | vagrant/provision.sh:67 | $PYTHON $PROJECT_DIR/manage.py migrate --noinput | Migrates, loads the demo data and updates the search index in the Vagrant machine. |  |  |  |  | `{"env": [{"name": "DEV_USER", "at": "vagrant/provision.sh:6"}, {"name": "PROJECT_DIR", "at": "vagrant/provision.sh:5"}]}` | In the file the command spans three lines joined by &&. | not measured |  |  |  |  |  |  |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | before | surface | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | .@pip | Site | . | python, -m, debugpy, --listen, 5678, manage.py, runserver, --noreload | proposal | proposto | Starts the development server under debugpy, listening for a debugger on port 5678. | The project declares no debug configuration; the module is Python and starts with manage.py runserver, and debugpy is the documented way to attach a debugger to a Python process. | manage.py:7, readme.md:170, .python-version:1 | `[{"root": ".", "argv": ["pip", "install", "debugpy"]}]` | web | debugpy is not among the project's dependencies; --noreload avoids the second process of the reloader. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DJANGO_SETTINGS_MODULE | Chooses the settings module: dev by default, test in the CI, production in the image. | no | .@pip | tests, starts, prepares, builds | manage.py:10, bakerydemo/wsgi.py:17 | no | manage.py:10 | `[{"where": "ci", "at": ".github/workflows/ci.yml:33", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:23", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:59", "how": "literal"}, {"where": "script", "at": "vagrant/provision.sh:40", "how": "literal"}, {"where": "docs", "at": "AGENTS.md:29", "how": "literal"}]` |  |
| DATABASE_URL | Address of the database; without it the site uses SQLite. The entrypoint of the image uses it to wait for Postgres, so the container needs it. | yes | .@pip | tests, starts, prepares, builds | bakerydemo/settings/base.py:129, docker-entrypoint.sh:4 | no |  | `[{"where": "compose", "at": "docker-compose.yml:21", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:62", "how": "literal"}]` | database from an address, instead of the SQLite file |
| DATABASE_NAME | Name of the SQLite file in the project root. | no | .@pip | tests, starts, prepares | bakerydemo/settings/base.py:138 | no | bakerydemo/settings/base.py:138 |  |  |
| ADMIN_PASSWORD | Password that reset_admin_password gives the user admin. | yes | .@pip | prepares | bakerydemo/settings/base.py:285 | no | bakerydemo/settings/base.py:285 |  |  |
| CSP_DEFAULT_SRC | Turns the CSP middleware on and gives its default policy; commented out in the template. | no | .@pip | starts | bakerydemo/settings/base.py:291 | no |  | `[{"where": "template", "at": ".env.example:12", "how": "literal"}]` | report-only Content-Security-Policy headers |
| CSP_SCRIPT_SRC | Sources allowed for scripts, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:301 | no |  | `[{"where": "template", "at": ".env.example:13", "how": "literal"}]` | report-only Content-Security-Policy headers |
| CSP_STYLE_SRC | Sources allowed for styles, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:303 | no |  | `[{"where": "template", "at": ".env.example:14", "how": "literal"}]` | report-only Content-Security-Policy headers |
| CSP_IMG_SRC | Sources allowed for images, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:305 | no |  | `[{"where": "template", "at": ".env.example:15", "how": "literal"}]` | report-only Content-Security-Policy headers |
| CSP_CONNECT_SRC | Sources allowed for connections, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:307 | no |  | `[{"where": "template", "at": ".env.example:16", "how": "literal"}]` | report-only Content-Security-Policy headers |
| CSP_FONT_SRC | Sources allowed for fonts, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:309 | no |  |  | report-only Content-Security-Policy headers |
| CSP_BASE_URI | Values allowed for the base element, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:311 | no |  |  | report-only Content-Security-Policy headers |
| CSP_OBJECT_SRC | Sources allowed for embedded objects, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:313 | no |  |  | report-only Content-Security-Policy headers |
| CSP_FRAME_SRC | Sources allowed for frames, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:315 | no |  | `[{"where": "template", "at": ".env.example:17", "how": "literal"}]` | report-only Content-Security-Policy headers |
| CSP_REPORT_URI | Address the browser reports violations to, read only with CSP_DEFAULT_SRC. | no | .@pip | starts | bakerydemo/settings/base.py:317 | no |  |  | report-only Content-Security-Policy headers |
| DJANGO_SECRET_KEY | Django's secret key in production; without it one is generated at every start. The dev settings of the compose file do not read it. | yes | .@pip | starts | bakerydemo/settings/production.py:11 | no |  | `[{"where": "compose", "at": "docker-compose.yml:20", "how": "literal"}]` | a secret key that stays the same across restarts |
| DJANGO_ALLOWED_HOSTS | Host names accepted in production, separated by commas. | no | .@pip | starts | bakerydemo/settings/production.py:28 | no | bakerydemo/settings/production.py:28 |  |  |
| PRIMARY_HOST | Domain of the admin, from which WAGTAILADMIN_BASE_URL is made in production. | no | .@pip | starts | bakerydemo/settings/production.py:34 | no |  |  | absolute addresses in the admin's notification e-mails |
| AWS_ACCESS_KEY_ID | Identifier of the AWS key. | yes | .@pip | starts | bakerydemo/settings/production.py:38 | no | bakerydemo/settings/production.py:38 |  | signed requests to Elasticsearch and access to S3 |
| AWS_SECRET_ACCESS_KEY | AWS secret key. | yes | .@pip | starts | bakerydemo/settings/production.py:39 | no | bakerydemo/settings/production.py:39 |  | signed requests to Elasticsearch and access to S3 |
| AWS_REGION | AWS region of the search service. | no | .@pip | starts | bakerydemo/settings/production.py:40 | no | bakerydemo/settings/production.py:40 |  | signed requests to Elasticsearch |
| AWS_SESSION_TOKEN | AWS session token for the signature. | yes | .@pip | starts | bakerydemo/settings/production.py:121 | no | bakerydemo/settings/production.py:121 |  | signed requests to Elasticsearch |
| REDIS_TLS_URL | TLS address of Redis, preferred to REDIS_URL. | yes | .@pip | starts | bakerydemo/settings/production.py:53 | no |  |  | cache on Redis |
| REDIS_URL | Address of Redis for the cache in production; without it the cache is in memory. The dev settings of the compose file do not read it. | yes | .@pip | starts, builds | bakerydemo/settings/production.py:53 | no |  | `[{"where": "compose", "at": "docker-compose.yml:22", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:62", "how": "literal"}]` | cache on Redis |
| ELASTICSEARCH_ENDPOINT | Host of Elasticsearch; without it the search stays in the database. | no | .@pip | starts | bakerydemo/settings/production.py:92 | no | bakerydemo/settings/production.py:92 |  | search on Elasticsearch |
| ELASTICSEARCH_PORT | Port of Elasticsearch. | no | .@pip | starts | bakerydemo/settings/production.py:103 | no | bakerydemo/settings/production.py:103 |  |  |
| ELASTICSEARCH_USE_SSL | Set to on to reach Elasticsearch over TLS. | no | .@pip | starts | bakerydemo/settings/production.py:104 | no | bakerydemo/settings/production.py:104 |  |  |
| ELASTICSEARCH_VERIFY_CERTS | Set to on to verify the certificates of Elasticsearch. | no | .@pip | starts | bakerydemo/settings/production.py:105 | no | bakerydemo/settings/production.py:105 |  |  |
| AWS_STORAGE_BUCKET_NAME | S3 bucket of the uploaded files; without it they stay on the disk. | no | .@pip | starts, prepares | bakerydemo/settings/production.py:147 | no |  |  | uploaded files on S3 |
| AWS_S3_CUSTOM_DOMAIN | Domain the files of the bucket are served from. | no | .@pip | starts | bakerydemo/settings/production.py:154 | no |  |  |  |
| AWS_S3_REGION_NAME | Region of the S3 bucket. | no | .@pip | starts | bakerydemo/settings/production.py:156 | no |  |  |  |
| GS_BUCKET_NAME | Google Cloud Storage bucket of the uploaded files. | no | .@pip | starts, prepares | bakerydemo/settings/production.py:159 | no |  |  | uploaded files on Cloud Storage |
| GS_PROJECT_ID | Google Cloud project of the bucket. | no | .@pip | starts | bakerydemo/settings/production.py:161 | no |  |  |  |
| DJANGO_LOG_LEVEL | Level of Django's logs in production. | no | .@pip | starts | bakerydemo/settings/production.py:179 | no | bakerydemo/settings/production.py:179 |  |  |
| FRONTEND_CACHE_CLOUDFLARE_TOKEN | API key of the Cloudflare account; it also asks for the e-mail and the zone. | yes | .@pip | starts | bakerydemo/settings/production.py:194 | no |  |  | purge of the Cloudflare cache |
| FRONTEND_CACHE_CLOUDFLARE_BEARER_TOKEN | Cloudflare token with restricted access; it also asks for the zone. | yes | .@pip | starts | bakerydemo/settings/production.py:195 | no |  |  | purge of the Cloudflare cache |
| FRONTEND_CACHE_CLOUDFLARE_ZONEID | Cloudflare zone: the settings demand it as soon as one of the two tokens is set. | no | .@pip | starts | bakerydemo/settings/production.py:201 | no |  |  | purge of the Cloudflare cache |
| FRONTEND_CACHE_CLOUDFLARE_EMAIL | E-mail of the Cloudflare account, demanded with the account key. | no | .@pip | starts | bakerydemo/settings/production.py:213 | no |  |  | purge of the Cloudflare cache |
| BASIC_AUTH_ENABLED | Set to true to protect the whole site with basic auth. | no | .@pip | starts | bakerydemo/settings/production.py:229 | no | bakerydemo/settings/production.py:229 |  | basic auth on the whole site |
| BASIC_AUTH_LOGIN | User name of the basic auth. | no | .@pip | starts | bakerydemo/settings/production.py:235 | no | bakerydemo/settings/production.py:235 |  |  |
| BASIC_AUTH_PASSWORD | Password of the basic auth. | yes | .@pip | starts | bakerydemo/settings/production.py:236 | no | bakerydemo/settings/production.py:236 |  |  |
| BASIC_AUTH_WHITELISTED_HTTP_HOSTS | Hosts the site opens from without basic auth, separated by commas. | no | .@pip | starts | bakerydemo/settings/production.py:243 | no |  |  |  |
| SECURE_SSL_REDIRECT | Redirects to HTTPS in production; set it to false to open the image locally over HTTP. | no | .@pip | starts | bakerydemo/settings/production.py:253 | no | bakerydemo/settings/production.py:253 |  |  |
| SECURE_HSTS_SECONDS | Duration of the HSTS header in production. | no | .@pip | starts | bakerydemo/settings/production.py:267 | no | bakerydemo/settings/production.py:266 |  |  |
| SECURE_REFERRER_POLICY | Value of the Referrer-Policy header in production. | no | .@pip | starts | bakerydemo/settings/production.py:286 | no | bakerydemo/settings/production.py:286 |  |  |
| DJANGO_LOAD_INITIAL_DATA | Set to on to have the entrypoint script load the demo data. | no |  | prepares, starts | docker-entrypoint.sh:15 | no |  |  | demo data loaded at container start |
| PORT | Port uWSGI listens on: the image fixes it, with the Procfile the platform gives it. | no |  | starts | etc/uwsgi.ini:2 | yes |  | `[{"where": "dockerfile", "at": "Dockerfile:55", "how": "literal"}]` |  |
| VIRTUAL_ENV | Folder of the virtual environment uWSGI uses. | no |  | starts, builds | etc/uwsgi.ini:7, Dockerfile:47 | yes |  | `[{"where": "dockerfile", "at": "Dockerfile:28", "how": "literal"}]` |  |
| NIGHTLY | Build argument: at 1 the image installs the latest nightly build of Wagtail. heroku.yml passes 0 and the nightly workflow rewrites it to 1 on the branch nightly. | no |  | builds, release | Dockerfile:42 | no | Dockerfile:5 | `[{"where": "deployment", "at": "heroku.yml:6", "how": "literal"}, {"where": "ci", "at": ".github/workflows/nightly.yml:27", "how": "literal"}]` | build with the nightly version of Wagtail |
| UV_VERSION | Build argument: the version of the uv image the program is copied from. | no |  | builds | Dockerfile:2 | no | Dockerfile:1 |  |  |
| POSTGRES_DB | Name of the database the Postgres container of the compose file creates. | no |  | starts, tests | docker-compose.yml:4 | no |  | `[{"where": "compose", "at": "docker-compose.yml:4", "how": "literal"}]` |  |
| POSTGRES_USER | User the Postgres container of the compose file creates. | no |  | starts, tests | docker-compose.yml:5 | no |  | `[{"where": "compose", "at": "docker-compose.yml:5", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the user of the compose file's Postgres container. | yes |  | starts, tests | docker-compose.yml:6 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:6", "how": "literal"}]` |  |
| USE_POSTGRESQL | When not empty, the Vagrant script creates a PostgreSQL database and writes it into the local settings. | no |  | prepares | vagrant/provision.sh:42 | no |  |  | PostgreSQL in the Vagrant machine, instead of SQLite |
| PROJECT_DIR | Folder of the project in the Vagrant machine. | no |  | prepares | vagrant/provision.sh:31 | no | vagrant/provision.sh:5 |  |  |
| DEV_USER | User of the Vagrant machine the script works as. | no |  | prepares | vagrant/provision.sh:7 | no | vagrant/provision.sh:6 |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| .@pip | Wagtail admin | form | include(wagtailadmin_urls) | Sign-in to the Wagtail admin as the administrator of the demo, which load_initial_data creates from the fixture. | bakerydemo/urls.py:18 | bakerydemo/settings/base.py:95 | `{"from": "seed", "user": "admin", "env": [], "at": "bakerydemo/base/fixtures/bakerydemo.json:2736", "documented_in": "readme.md:239"}` | Admin sign-in, Editing of bread ingredients, types and countries, Editing of people and footer text, Editing of the site settings, Content approval by the assigned user, Storage of uploaded files, Cloudflare cache purge on publish | The password is in the fixture as a hash and in the documentation, never copied here; ADMIN_PASSWORD holds only after reset_admin_password. The form and the check belong to Wagtail and django.contrib.auth. The fixture also includes localized superuser accounts german (bakerydemo/base/fixtures/bakerydemo.json:2808) and arabic (:2826), plus a disabled account inactive (:2790). |
| .@pip | Wagtail admin | form | include(wagtailadmin_urls) | Sign-in to the Wagtail admin as the editor of the demo, of the group Editors, without the administrator's powers. | bakerydemo/urls.py:18 | bakerydemo/settings/base.py:95 | `{"from": "seed", "user": "editor", "env": [], "at": "bakerydemo/base/fixtures/bakerydemo.json:2754", "documented_in": "readme.md:240"}` | Editing of bread ingredients, types and countries, Editing of people and footer text |  |
| .@pip | Wagtail admin | form | include(wagtailadmin_urls) | Sign-in to the Wagtail admin as the moderator of the demo, of the group Moderators. | bakerydemo/urls.py:18 | bakerydemo/settings/base.py:95 | `{"from": "seed", "user": "moderator", "env": [], "at": "bakerydemo/base/fixtures/bakerydemo.json:2772", "documented_in": "readme.md:241"}` | Content approval by the assigned user |  |
| .@pip | Wagtail admin | form | include(wagtailadmin_urls) | The administrator the home page test creates and signs in with the test client, without going through the form. | bakerydemo/urls.py:18 | bakerydemo/settings/base.py:95 | `{"from": "fixture", "user": "testadmin", "env": [], "at": "bakerydemo/base/tests/test_home_page.py:38"}` | tests of . | The test signs in at bakerydemo/base/tests/test_home_page.py:41 and then creates a page through the admin (line 68). |
| .@pip | Django admin | form | path("django-admin/", admin.site.urls) | Sign-in to Django's admin as the administrator of the demo. | bakerydemo/urls.py:17 | bakerydemo/settings/base.py:95 | `{"from": "seed", "user": "admin", "env": [], "at": "bakerydemo/base/fixtures/bakerydemo.json:2736", "documented_in": "readme.md:239"}` |  |  |
| .@pip |  | token | path("api/v3-preview/", api.urls) | Token of the v3 API of a demo user: the token rows are in the fixture and wagtail.api.v3 checks them. | bakerydemo/urls.py:28 |  | `{"from": "seed", "user": "admin", "env": [], "at": "bakerydemo/base/fixtures/bakerydemo.json:15074", "documented_in": "readme.md:239"}` | writing pages through the v3 API | The template .env.example and the documentation write the administrator's token for the external tool wagtail-cli; it is not copied here. |
| .@pip | Site | basic | baipw.middleware.BasicAuthIPWhitelistMiddleware | Basic auth in front of the whole site, only with the production settings and BASIC_AUTH_ENABLED true; name and password come from the two variables, each with a default in the code. | bakerydemo/settings/production.py:232 | bakerydemo/settings/production.py:232 | `{"from": "seed", "user": "wagtail", "env": ["BASIC_AUTH_LOGIN", "BASIC_AUTH_PASSWORD"], "at": "bakerydemo/settings/production.py:235"}` | Site protection with basic auth |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The addresses of the public pages are not in the code: one route (urls.py:56) hands over to Wagtail, which resolves the page from the tree stored in the database; the slugs are in the fixture. | The public screens are named by page type (model and template), not by address; which pages exist depends on the data. |
| The screens of the Wagtail admin and of Django's admin, their sign-in forms and their routes. | They are code of the framework, outside the project: here are only the route that mounts them and the customisations (menus, filters, previews, settings). |
| Google Maps is not called: the key reaches the context of the location page (locations/models.py:251) and no template or script uses it. | The node stays as a service the settings declare; no arrow can be cited. |
| The write of the form submission and the e-mail sent after the contact form. | AbstractEmailForm of Wagtail does both; the project declares the class only. The e-mail goes to the console (EMAIL_BACKEND in dev.py:5 and production.py:30): there is no mail service. |
| Who starts reset_demo, and how often. | No file of the repository calls it: no schedule, no Procfile entry, no workflow. |
| The link between the push to the branch nightly and the build on Heroku. | It is configured on the platform, outside the repository; here are the workflow that pushes the branch and heroku.yml. |
| The routes of the v3 API, the check of the token and the write of pages through the API. | They belong to wagtail.api.v3; the project mounts them (urls.py:28) and the documentation shows their use with an external tool, wagtail-cli. The demo tokens are rows of the fixture. |
| The oEmbed calls of the embed block (to YouTube, for example), Gravatar avatar requests and Wagtail admin upgrade checks to releases.wagtail.org. | wagtail.embeds makes oEmbed calls when an editor inserts an address, and Wagtail's admin fetches avatars from Gravatar and upgrade info from releases.wagtail.org (hosts named only in the commented CSP lines of .env.example:15-17); the project's code names none as a service. |
| The call to Cloudflare and the reads and writes on Redis, S3, Cloud Storage and Elasticsearch. | The project chooses the backends in the production settings; the calls are in the libraries. The arrows cite the line that chooses the backend, or the call to the framework's storage or search. |
| The Redis of the compose file is not used by the app. | The compose file sets bakerydemo.settings.dev (docker-compose.yml:23) and only production.py:53 reads REDIS_URL. |
| The migrations at container start do not run with the default command. | docker-entrypoint.sh:11 compares the first argument with /venv/bin/uwsgi while the CMD of the Dockerfile passes uwsgi: the documentation has a person run them. |
| Sentry is named in a comment of the settings (base.py:213) and is not configured. | No dependency and no setting binds it: it is not a node. |
| The folder .agents and the file AGENTS.md. | Instructions for coding assistants: tooling, not a part of the product. |
| Vagrantfile and the folder vagrant. | Tooling of a development virtual machine: they prepare the environment and are not a part of the system. |
| The folder requirements and the lint and format configuration files in the root (ruff.toml, eslint.config.mjs, stylelint.config.mjs, .pre-commit-config.yaml, Makefile, package.json, package-lock.json). | Manifests and development tooling: the manifests are in packages, the rest has no node. |
| The folder bakerydemo/collect_static, where collectstatic gathers the static files, and the SQLite file bakerydemodb. | They are made at build time or at run time and ignored by git: they have no file in the checkout. |

### Of the graph

| what | class |
| --- | --- |
| the public pages have no route in the code: urls.py:56 hands every other path to Wagtail, which finds the page in the tree stored in the database (slugs are in base/fixtures/bakerydemo.json) and calls the serve of its model. The pages are listed in entry_points.page by model, with the route written as /* (page tree) | framework_data |
| a page model names no template: Wagtail takes app_label/model_name.html (base/home_page.html for HomePage). Only blog/models.py:225, base/models.py:153, :224 and :598, and the block Meta classes write a template name | framework_wiring |
| the routes of the Wagtail admin, of Django's admin, of the documents, of the image serve view, of the sitemap and of both APIs are inside the framework: the project writes the prefix (urls.py:17-29) and, for the v2 API, the endpoint names (api.py:16-20) | framework_wiring |
| the page models, the snippets and the settings are written by Wagtail's admin views and by the v3 API: no line of the project writes them outside the management commands and the tests. The viewsets of wagtail_hooks.py name the model they edit | framework_wiring |
| the contact form is saved and mailed by AbstractEmailForm of wagtail.contrib.forms: the project's FormPage adds fields and panels only. EMAIL_BACKEND is the console backend in dev.py and production.py, so no mail leaves | framework_wiring |
| the search forms submit via GET to /search (header.html:29 and :57) and the route is search/: the join holds through Django's APPEND_SLASH redirect | redirect |
| the address location-status.js fetches is an attribute of the element, written by the template with {% url 'wagtailapi_v3:detail_page' page.pk %}: a route name of wagtail.api.v3, resolved at render time | dynamic_target |
| every link between pages is {% pageurl page %} or {{ page.url }}: the target is a page object, known only with the data | dynamic_target |
| Google Maps: GOOGLE_MAP_API_KEY is a literal in base.py:262 and reaches the context of LocationPage (locations/models.py:251), but no template and no script reads google_map_api_key, lat or long: no call to the service exists at this commit | declared_not_used |
| Redis, Elasticsearch, S3, Cloud Storage, the Cloudflare cache and the basic auth exist only with bakerydemo.settings.production and their environment variables; the compose file sets bakerydemo.settings.dev, so its Redis container is started and never used, and its database is Postgres only because DATABASE_URL is set | conditional_settings |
| rest_framework, modelcluster, taggit, django_filters, willow, PIL and django_tasks are imported or named in settings and come with wagtail and Django: no requirements file lists them. requirements.txt only includes requirements/production.txt, which includes base.txt | undeclared_dependency |
| wagtail.embeds fetches an oEmbed answer from the provider of the address an editor inserts (the help text gives a YouTube address), and the Wagtail admin asks releases.wagtail.org for upgrades and Gravatar for avatars: the commented CSP lines of .env.example name those hosts, no code of the project calls them | framework_behaviour |
| the Wagtail admin, Django's admin and the writes of the v3 API ask for a login; the demo accounts and their API tokens are rows of the fixture, loaded by load_initial_data | needs_credentials |
| docker-entrypoint.sh:11 migrates only when the first argument is /venv/bin/uwsgi; the image's CMD is uwsgi, so the default start does not migrate and the readme has a person run migrate and load_initial_data | note |
| DJANGO_DEBUG is set in the Dockerfile and read nowhere; DEBUG is a literal of each settings module | note |
| reset_demo is called by no file of the repository (no schedule, no workflow, no Procfile entry); stellar.yaml configures a database snapshot tool that no requirements file lists | note |
| two manifests share the root: the requirements files (no name: the module is its root) and package.json, named bakerydemo, which holds only eslint, stylelint and prettier | note |
| credentials are written in tracked files and are never copied here: bakerydemo/settings/base.py:25 (SECRET_KEY), :262 (the Maps key) and :285 (ADMIN_PASSWORD default), bakerydemo/settings/production.py:235-236 (basic auth defaults), docker-compose.yml:6, :20 and :21, .env.example:2, readme.md:64, :100, :173, :200 and :239-244 (API tokens and the demo password), bakerydemo/base/tests/test_home_page.py:39-41, and the password hashes and token rows of the fixture | secret_in_source |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| bakerydemo | Scripts of package.json that are none of the five kinds: lint:js, lint:css, lint:format, lint, fix:js, fix:css, format. | They are lint and format (package.json:20-26). | other_kind |
| .@pip | Declared commands that are none of the five kinds: the Makefile targets lint-server, lint-client, lint, format-server, format-client, format; in the CI uv run make lint-server, make lint-client, the prek hooks, uv run ./manage.py check and uv run ./manage.py makemigrations --check --noinput; the nightly workflow that pushes the branch nightly; in the documentation prek install, dumpdata to regenerate the fixture and docker compose logs -f. | They are lint, format, checks, release, data maintenance and log reading (Makefile:7-29, .github/workflows/ci.yml:19, :28, :29, :39 and :40, .github/workflows/nightly.yml:29, CONTRIBUTING.md:31 and :45, readme.md:109). | other_kind |
| .@pip | The site and the Wagtail admin have no interface tests. | The three test cases use Django's test client (bakerydemo/base/tests): no browser drives the pages. | no_ui_tests |
| .@pip | The port of the Procfile start. | uWSGI listens on $(PORT) (etc/uwsgi.ini:2) and only the Dockerfile gives PORT a value: with the Procfile the platform gives it. | port_not_declared |
| .@pip | Django's secret key is written in the base settings (bakerydemo/settings/base.py:25). | It holds for every start with the dev and test settings; only production.py takes it from a variable. | secret_in_source |
| .@pip | The Google Maps key is written in the settings (bakerydemo/settings/base.py:262). | It is a literal value, not an environment variable. | secret_in_source |
| .@pip | Default passwords in the code: ADMIN_PASSWORD (bakerydemo/settings/base.py:285) and the basic auth credentials (bakerydemo/settings/production.py:235 and :236). | They are the second argument of os.environ.get. | secret_in_source |
|  | The database credentials and the secret key in the compose file (docker-compose.yml:6, :20 and :21). | They are literal values of the file, meant for the local trial only. | secret_in_source |
| .@pip | API tokens and passwords of the demo users: in the template .env.example:2, in the documentation (readme.md:64, :100, :173, :200 and :239-244), in the user and token rows of the fixture (bakerydemo/base/fixtures/bakerydemo.json) and in the test (bakerydemo/base/tests/test_home_page.py:39-41). | They are public demonstration accounts written in tracked files; the values are not copied into this reference. | secret_in_source |
|  | WAGTAIL_CLI_TOKEN and WAGTAIL_CLI_BASE_URL (.env.example:2 and :3) are not among the variables. | The external tool wagtail-cli reads them, no file of the project does. | outside_repository |
|  | The build and the release on Heroku, its variables and the link with the branch nightly. | heroku.yml says which Dockerfile to build and which release command to run, but no build or deploy command is in the repository: the platform runs them. | outside_repository |
| .@pip | Who runs reset_demo, reset_admin_password and create_random_data. | They are manage.py commands of the project that no file, script or document of the repository calls, except reset_demo, which calls reset_admin_password. | not_established |
| .@pip | Whether the local start needs collectstatic. | The base settings use ManifestStaticFilesStorage and the documentation does not have it run before runserver; AGENTS.md:32 reports manifest problems with the dev settings in the tests. Only a run can tell. | not_established |
